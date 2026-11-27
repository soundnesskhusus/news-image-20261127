#!/usr/bin/env python3
"""Deliver the 27 November 2026 front page to the grader.

The picture itself lives next to this file as entry.png, drawn once at
build time. This script does not draw anything: it reads those bytes,
walks the PNG chunk by chunk to make sure the file is a complete
1024-by-1024 picture that ends with a proper IEND chunk, and only then
copies it into the output directory (MAKEFUN_OUTPUT_DIR, or /output
when that variable is unset). The copy is read back and compared byte
for byte, so what the grader receives is exactly what was bundled.

No network, no randomness, no clock: two runs write identical bytes.
"""

from pathlib import Path
import os
import struct
import sys
import zlib
import shutil

MAGIC = b"\x89PNG\r\n\x1a\n"
WANT_W = 1024
WANT_H = 1024
CAP = 1_048_576


class BadPicture(Exception):
    """Raised when the bundled image fails any structural check."""


def fail(message):
    print("main.py: " + message, file=sys.stderr)
    raise SystemExit(1)

def bundled_image():
    here = Path(__file__).resolve().parent
    return here / "entry.png"


def read_image():
    path = bundled_image()
    try:
        data = path.read_bytes()
    except OSError as exc:
        fail("cannot read %s: %s" % (path, exc))
    if len(data) > CAP:
        fail("bundled image is %d bytes, over the 1 MiB cap" % len(data))
    if data[:8] != MAGIC:
        fail("bundled image does not start with the PNG signature")
    return data


def walk_chunks(data):
    """Walk every chunk; return the list of chunk kinds seen.

    Checks each chunk's CRC, requires IHDR first with the right size,
    and requires the file to end exactly at the IEND chunk.
    """
    pos = 8
    kinds = []
    width = height = None
    saw_data = False
    first = True
    while pos + 8 <= len(data):
        size, kind = struct.unpack(">I4s", data[pos:pos + 8])
        body_start = pos + 8
        body_end = body_start + size
        if body_end + 4 > len(data):
            raise BadPicture("chunk %r overruns the file" % kind)
        body = data[body_start:body_end]
        crc = struct.unpack(">I", data[body_end:body_end + 4])[0]
        if zlib.crc32(kind + body) & 0xFFFFFFFF != crc:
            raise BadPicture("chunk %r has a bad CRC" % kind)
        kinds.append(kind.decode("ascii", "replace"))
        if first and kind != b"IHDR":
            raise BadPicture("first chunk is not IHDR")
        first = False
        if kind == b"IDAT":
            saw_data = True
        if kind == b"IHDR":
            if size != 13:
                raise BadPicture("IHDR is %d bytes, expected 13" % size)
            width, height = struct.unpack(">II", body[:8])
        if kind == b"IEND":
            if size != 0:
                raise BadPicture("IEND carries %d bytes" % size)
            if body_end + 4 != len(data):
                raise BadPicture("bytes follow the IEND chunk")
            break
        pos = body_end + 4
    else:
        raise BadPicture("no IEND chunk found")
    if not saw_data:
        raise BadPicture("no IDAT chunk: the file carries no image data")
    if width != WANT_W or height != WANT_H:
        raise BadPicture("image is %sx%s, expected 1024x1024"
                         % (width, height))
    return kinds

def deliver(data):
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / "entry.png"
    shutil.copyfile(bundled_image(), dest)
    back = dest.read_bytes()
    if back != data:
        fail("the written copy differs from the bundled image")
    return dest


def main():
    data = read_image()
    try:
        kinds = walk_chunks(data)
    except BadPicture as exc:
        fail(str(exc))
    dest = deliver(data)
    print("wrote %s (%d bytes, %dx%d PNG, %d chunks: %s)"
          % (dest, len(data), WANT_W, WANT_H, len(kinds),
             ", ".join(kinds)))


if __name__ == "__main__":
    main()
