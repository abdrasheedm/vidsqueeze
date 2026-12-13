"""Shared paths and tool locations."""
import os
import shutil

APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Everything the app keeps — originals, compressed copies, logs, thumbnails —
# lives here. Defaults to a folder inside the checkout so a batch stays next to
# the app; set VIDSQUEEZE_DATA_DIR to put it elsewhere (an external drive, or
# the ~/VideoCompressor location used by earlier versions).
DATA_DIR = os.path.abspath(os.path.expanduser(
    os.environ.get("VIDSQUEEZE_DATA_DIR") or os.path.join(APP_DIR, "VideoCompressor")))
LIBRARY_DIR = os.path.join(DATA_DIR, "library")
THUMB_DIR = os.path.join(DATA_DIR, "thumbs")
LOG_DIR = os.path.join(DATA_DIR, "logs")
# Sample encodes for the "Compare tests" tab: index.json plus <clip-id>/<key>.mp4.
EXPERIMENTS_DIR = os.path.join(DATA_DIR, "experiments")
# Legacy dirs from v1; kept so old data stays reachable, no longer written to.
BACKUP_DIR = os.path.join(DATA_DIR, "backup")
WORK_IN_DIR = os.path.join(DATA_DIR, "work", "in")
WORK_OUT_DIR = os.path.join(DATA_DIR, "work", "out")
LEDGER_PATH = os.path.join(DATA_DIR, "ledger.json")
PIDFILE = os.path.join(DATA_DIR, "server.pid")

# Roots on the phone to scan (recursively) for videos.
PHONE_VIDEO_DIRS = ["/sdcard/DCIM", "/sdcard/Movies", "/sdcard/Pictures", "/sdcard/Download"]

VIDEO_EXTENSIONS = (".mp4", ".mov", ".mkv", ".avi", ".3gp")

HOST = "127.0.0.1"
PORT = 8765

# index.html is read from disk on every request, so a long-running server can
# serve a newer page than the code it is running. The page checks this number
# and warns instead of silently misbehaving. Bump it whenever the API changes.
API_VERSION = 5


def _find_tool(name):
    path = shutil.which(name) or shutil.which(name, path="/opt/homebrew/bin:/usr/local/bin")
    return path or name


FFMPEG = _find_tool("ffmpeg")
FFPROBE = _find_tool("ffprobe")
EXIFTOOL = _find_tool("exiftool")
ADB = _find_tool("adb")


def missing_tools():
    """Names of required tools that could not be located."""
    return [n for n, p in (("ffmpeg", FFMPEG), ("ffprobe", FFPROBE),
                           ("exiftool", EXIFTOOL))
            if not os.path.isfile(p) and shutil.which(p) is None]


def ensure_data_dirs():
    for d in (LIBRARY_DIR, THUMB_DIR, LOG_DIR):
        os.makedirs(d, exist_ok=True)
