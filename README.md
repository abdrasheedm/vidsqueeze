# VidSqueeze

Shrink the videos on your Android phone from your Mac — **without changing anything
the gallery cares about**. Same filename, recording date, GPS location and file
timestamps, so your gallery timeline stays exactly as it was. Only the file sizes drop.

Nothing is ever written back to the phone until **you** approve it.

## How it works

The workflow is split into three phases, so the phone only needs to be connected
for the first and last one:

| Phase | Phone needed? | What happens |
|---|---|---|
| **1 · Select & pull** | Yes | Browse videos by folder with thumbnails, pick what you want, copy originals to the Mac |
| **2 · Compress** | No | Encode everything offline — leave it running for hours, unplugged |
| **3 · Review & approve** | Only to push | Compare original vs compressed side by side, approve what you like, push back |

Because compressing happens offline, a 500-video batch doesn't mean 8 hours tethered
to a cable. Pull in the morning, compress during the day, approve and push whenever.

## Setup

**Mac (once):**

```bash
./setup.sh        # installs ffmpeg, exiftool and adb via Homebrew, creates the venv
```

**Phone (once):**

1. Settings → About phone → Software information → tap **Build number** 7 times.
2. Settings → Developer options → enable **USB debugging**.
3. Connect the cable, tap **Allow** ("Always allow from this computer").

## Usage

```bash
./run.sh          # opens http://127.0.0.1:8765
```

**Folder mode** works with no phone at all: point it at any folder on your Mac,
compress, and write the results to an output folder of your choice.

While pulling, compressing or pushing, the progress card shows how far into the
current file it is, its speed, and roughly how long the whole batch has left.

On long runs you can set **Rest every N files / Rest for N seconds** (under the
compress options) so the Mac gets a cool-down pause between batches. It is off by
default.

### Comparing quality

Click **Compare** on any compressed video to open the A/B viewer:

- **Split** — drag the divider across the frame to see the exact same pixels before and after.
- **Side by side** — both videos playing in sync, at equal size.
- Audio toggle so you can hear the original vs the compressed track (one at a time).
- Frame-step buttons and keyboard shortcuts: `space` play/pause, `←`/`→` step a frame,
  `A`/`B` switch audio, `esc` to close.

## Safety

- **Nothing is deleted unless you ask.** Both the original and the compressed copy
  stay in `VideoCompressor/library/<item>/` until you delete them yourself.
- The cleanup buttons (**Delete originals of pushed videos**, **Delete everything**)
  say what they will remove and need a second click. They remove only the video
  files: each item's record, thumbnail and the space it saved are kept.
- A file on the phone is only replaced after you approve it, and only if the compressed
  version passed verification (duration matches, file is actually smaller).
- If compressing would make a file *bigger*, it's marked "kept original" and the phone
  copy is left alone.
- Quitting the app or unplugging mid-batch loses nothing — state is stored per item on
  disk and picked up where it left off.
- Before a pull starts, free space is checked for **both** copies plus headroom, and
  the batch is refused rather than half-run.

## Encoder profiles

- **Quality (x265)** — best picture for the size, slow. This is what turned 32 GB into ~2 GB.
  Default quality level is CRF 28 (x265's own default). Lower = better and bigger.
- **Fast (hardware)**, the default — Apple's VideoToolbox encoder, about 15× faster.
  Default hardware quality is 45, which gives files about the size of x265 at CRF 30
  with a little less detail. Matching x265's picture takes files about 1.6–1.8× larger.

4K is downscaled to 1080p by default (long edge 1920, portrait stays portrait), and
60fps is reduced to 30fps. Both can be turned off under Advanced settings. Slow-motion
videos (100fps and up) keep their frame rate. HDR / 10-bit videos are detected and re-encoded in 10-bit
with their color metadata preserved.

## Layout

Data lives in `VideoCompressor/` next to the app, or wherever `VIDSQUEEZE_DATA_DIR`
points:

```
VideoCompressor/
  library/<item-id>/original.mp4     # your original, kept
  library/<item-id>/compressed.mp4   # the result, kept
  library/<item-id>/meta.json        # state, sizes, probe data
  logs/                              # per-run ffmpeg logs
```

A batch holds both copies of everything, so budget roughly **2.2×** the size of the
videos you plan to pull. Point `VIDSQUEEZE_DATA_DIR` at an external drive for large
batches.

> Upgrading from an older version? Data used to live in `~/VideoCompressor`. Either move
> that folder next to the app, or set `VIDSQUEEZE_DATA_DIR=~/VideoCompressor`.

## Tests

```bash
.venv/bin/python tests/test_pipeline.py      # metadata, HDR, portrait, GPS preservation
.venv/bin/python tests/test_review_flow.py   # approval gate, resume, folder mode
```

## License

MIT — see [LICENSE](LICENSE).

This tool drives `ffmpeg`, `exiftool` and `adb` as external command-line programs;
each carries its own license and is installed separately by `setup.sh`.
