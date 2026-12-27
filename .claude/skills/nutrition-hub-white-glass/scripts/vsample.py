#!/usr/bin/env python3
"""Small sampled frames of a video, read once and reused (2026-12-27: the caption tools read the whole graded take three
times for every look, nine full reads for one look sheet). caption_colors.py, person_track.py and layout_plan.py ask here.

    read(video, vf, pix_fmt)            -> the raw bytes `ffmpeg -vf vf -f rawvideo -pix_fmt pix_fmt` would give
    warm(video, [(vf, pix_fmt), ...])   makes several in a single read of the video

The key is the file's path, size and time, so a video rendered again is read again. Kept in the temp folder, newest 9 files.
"""
import hashlib
import os
import subprocess
import tempfile
from pathlib import Path

KEEP = 9


def _path(video, vf, pix):
    st = os.stat(video)
    key = f"{os.path.realpath(video)}|{st.st_size}|{st.st_mtime_ns}|{vf}|{pix}"
    d = Path(tempfile.gettempdir()) / f"nh-vsample-{os.getuid() if hasattr(os, 'getuid') else 0}"
    d.mkdir(mode=0o700, exist_ok=True)
    return d / (hashlib.sha256(key.encode()).hexdigest()[:24] + ".raw")


def warm(video, specs):
    try:
        todo = [(vf, pix, _path(video, vf, pix)) for vf, pix in specs]
    except OSError:
        return
    todo = [t for t in todo if not t[2].exists()]
    if not todo:
        return
    cmd, parts = ["ffmpeg", "-v", "error", "-y", "-i", str(video)], []
    for vf, pix, p in todo:
        tmp = p.with_suffix(f".{os.getpid()}.part"); parts.append((tmp, p))
        cmd += ["-map", "0:v:0", "-vf", vf, "-pix_fmt", pix, "-f", "rawvideo", str(tmp)]
    ok = subprocess.run(cmd, capture_output=True).returncode == 0
    for tmp, p in parts:                       # whole files only: another run never sees a half-written one
        if ok and tmp.exists() and tmp.stat().st_size:
            tmp.replace(p)
        else:
            tmp.unlink(missing_ok=True)
    old = sorted(p.parent.glob("*.raw"), key=lambda q: q.stat().st_mtime, reverse=True)[KEEP:]
    for q in old:
        q.unlink(missing_ok=True)


def read(video, vf, pix):
    try:
        p = _path(video, vf, pix); warm(video, [(vf, pix)])
        if p.exists():
            data = p.read_bytes(); os.utime(p); return data
    except OSError:                            # no room or no right to write: read the video straight, as before
        pass
    return subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", vf, "-f", "rawvideo", "-pix_fmt", pix, "-"],
                          capture_output=True).stdout
