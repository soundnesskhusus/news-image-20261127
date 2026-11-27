#!/usr/bin/env python3
"""Entry point for news-image-20261127 (v1 daytime edition).

Takes the front-page image bundled in this repository and writes it to
the grader's output directory as /output/entry.png.

The run is fully deterministic and offline: the same input bytes always
produce the same output bytes, and no network access is needed.
"""
import os
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "entry.png"
OUT_DIR = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
OUT = OUT_DIR / "entry.png"

PNG_SIG = b"\x89PNG\r\n\x1a\n"
WANT = (1024, 1024)
MAX_BYTES = 1_048_576

def load_png(path):
    """Read a file and confirm it starts with the PNG signature."""
    blob = path.read_bytes()
    if blob[:8] != PNG_SIG:
        raise ValueError(f"{path} does not start with a PNG signature")
    return blob


def ihdr_size(blob):
    """Pull the width and height out of the PNG IHDR chunk."""
    if len(blob) < 24:
        raise ValueError("file too short to hold a PNG header")
    if blob[12:16] != b"IHDR":
        raise ValueError("first PNG chunk is not IHDR")
    size = struct.unpack(">I", blob[8:12])[0]
    if size != 13:
        raise ValueError(f"IHDR chunk is {size} bytes, expected 13")
    width, height = struct.unpack(">II", blob[16:24])
    return width, height


def check(blob):
    """Check the image is a 1024x1024 PNG under the 1 MiB cap."""
    if len(blob) > MAX_BYTES:
        raise ValueError(f"image is {len(blob)} bytes, over the 1 MiB cap")
    dims = ihdr_size(blob)
    if dims != WANT:
        raise ValueError(f"image is {dims[0]}x{dims[1]}, expected 1024x1024")
    if not blob.rstrip(b"\x00").endswith(b"IEND" + b"\xaeB`\x82"):
        raise ValueError("image has no IEND chunk at the end")
    return dims

def deliver():
    """Validate the bundled image, then copy it to the output directory."""
    blob = load_png(SRC)
    dims = check(blob)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SRC, OUT)
    # Re-read the copy so the check covers what was actually written.
    written = load_png(OUT)
    if written != blob:
        raise ValueError("output copy differs from the bundled image")
    print(f"wrote {OUT} ({len(blob)} bytes, valid "
          f"{dims[0]}x{dims[1]} PNG)")


if __name__ == "__main__":
    try:
        deliver()
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(1)
