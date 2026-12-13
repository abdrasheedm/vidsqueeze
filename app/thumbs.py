"""Thumbnail generation, both for phone files (pre-pull) and local files."""
import hashlib
import os
import shlex
import struct
import subprocess
import tempfile

from .config import ADB, FFMPEG, THUMB_DIR, ensure_data_dirs

# How much of the start of a remote file to read: enough for the first frame.
REMOTE_HEAD_MB = 4
MB = 1024 * 1024
THUMB_WIDTH = 320


def cache_key(source_path, mtime, size):
    raw = f"{source_path}|{mtime}|{size}".encode()
    return hashlib.sha1(raw).hexdigest()


def cached_thumb(key):
    p = os.path.join(THUMB_DIR, f"{key}.jpg")
    return p if os.path.exists(p) else None


def _extract_frame(input_arg, out_path, seek=None):
    """Run ffmpeg to write a single JPEG. Returns True on success."""
    cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error"]
    if seek:
        cmd += ["-ss", str(seek)]
    cmd += ["-i", input_arg, "-frames:v", "1",
            "-vf", f"scale={THUMB_WIDTH}:-2", "-q:v", "5", out_path]
    try:
        r = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, timeout=90)
    except subprocess.TimeoutExpired:
        return False
    return r.returncode == 0 and os.path.exists(out_path) and os.path.getsize(out_path) > 0


def from_local(video_path, out_path, duration=None):
    """Poster frame from a local video: prefer ~10% in, fall back to the first frame."""
    ensure_data_dirs()
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    seek = round(duration * 0.1, 2) if duration and duration > 3 else None
    if seek and _extract_frame(video_path, out_path, seek=seek):
        return out_path
    return out_path if _extract_frame(video_path, out_path) else None


def _read_remote(path, skip_mb=0, count_mb=None):
    """Bytes of a phone file from skip_mb on; None if the read failed."""
    count = f" count={count_mb}" if count_mb else ""
    # exec-out gives raw binary on stdout (no line-ending translation).
    cmd = [ADB, "exec-out",
           f"dd if={shlex.quote(path)} bs=1048576 skip={skip_mb}{count} 2>/dev/null"]
    try:
        r = subprocess.run(cmd, capture_output=True, timeout=120)
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return None
    return r.stdout if r.returncode == 0 and r.stdout else None


def _index_offset(head, size):
    """Where the index (moov) starts if it lies beyond `head`, else None.

    The phone's camera writes the index after the video data, so it has to be
    fetched separately; no frame can be decoded without it.
    """
    pos = 0
    while pos + 16 <= len(head):
        length, kind = struct.unpack(">I4s", head[pos:pos + 8])
        if kind == b"moov":
            return None
        if length == 1:
            length = struct.unpack(">Q", head[pos + 8:pos + 16])[0]
        if length < 8:
            return None
        pos += length
    return pos if len(head) <= pos < size else None


def from_phone(remote_path, mtime, size):
    """Extract the first frame of a phone file without copying all of it. Cached."""
    ensure_data_dirs()
    key = cache_key(remote_path, mtime, size)
    out_path = os.path.join(THUMB_DIR, f"{key}.jpg")
    if os.path.exists(out_path):
        return out_path

    head = _read_remote(remote_path, count_mb=REMOTE_HEAD_MB)
    if not head:
        return None
    # Rebuild the file with only the parts ffmpeg needs, each at its real offset.
    # The gap in between is never written, so it takes no disk space.
    with tempfile.NamedTemporaryFile(suffix=".mp4") as tmp:
        tmp.write(head)
        offset = _index_offset(head, size)
        if offset is not None:
            skip_mb = offset // MB
            tail = _read_remote(remote_path, skip_mb=skip_mb)
            if not tail:
                return None
            tmp.seek(skip_mb * MB)
            tmp.write(tail)
        tmp.flush()
        return out_path if _extract_frame(tmp.name, out_path) else None
