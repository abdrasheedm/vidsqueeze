# Compression controls: status

Noted 13 Dec 2026. **Nothing here is started.** Do not begin while a compression is running.

## Goal
Let the user pause a long compression, trust the progress shown, see how busy the Mac is,
and keep some CPU free for other work.

## 1. Pause and resume
**Asked for:** pause a run of several videos and continue later from where it stopped.
Restarting the video that was in progress is fine.

**Today (from reading the code, not tested on a live run):** Cancel stops the current
video, deletes its partial output and puts it back to "pulled". Finished videos are kept.
"Compress pulled videos" then picks up everything still pulled. Quitting the app behaves
the same way. So the behaviour mostly exists, but the "Cancel" label hides it.

**To do:** real Pause and Resume buttons that remember the run's settings and total count.

## 2. Progress and time remaining
**Today**
- Percentage = files finished / total files, plus the current file's share. Size and
  length are ignored.
- Time left = video seconds remaining / speed so far, plus 2 s per remaining file. It
  ignores resolution and frame rate.

**Measured on run 20261213-225512 (first 254 of 381 files), replaying the formula**

| After | Predicted left | Actual |
|---|---|---|
| 25 files | 1248 s | 1470 s |
| 63 files | 1056 s | 1239 s |
| 127 files | 713 s | 902 s |
| 190 files | 393 s | 381 s |

Cause: 4K took about 1.04 s per second of video, 1080p about 0.21 s (roughly 5x).

**To do:** weight each video by length x resolution x frame rate, and use that same weight
for both the percentage and the time left.

## 3. Show CPU and video chip usage
**Known:** CPU use is easy to read. **Unconfirmed:** whether macOS exposes video chip use
without an admin password. Check before promising it.

## 4. Limit CPU cores
**Known**
- Apple M5: 10 cores (4 "Super" + 6 "Efficiency").
- One reading during the run above: ffmpeg used about 396% CPU, so about 4 of 10 cores,
  even in video chip mode. The chip only does the encoding; decoding, resizing and the
  frame rate change run on the CPU (no `-hwaccel` in `app/encoder.py`).
- macOS does not let an app pick exact cores. It can limit threads, or run at low priority.

**To do**
- A "CPU cores to use" setting (ffmpeg threads, and x265 `pools` for the CPU profile).
- Test decoding on the video chip too. It may cut CPU use and speed up 4K. Untested.

## Open questions for the user
1. Should Pause finish the current video first, or stop at once and redo it later?
2. CPU limit: pick a number of cores, or a simple "keep my Mac responsive" switch?

## Next step
Wait for the user to say start, then settle the open questions. Suggested order: 1, 2, 4, 3.
