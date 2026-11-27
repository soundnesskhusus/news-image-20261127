#!/usr/bin/env python3
"""THE WORLD TODAY — EVENING EDITION (27 Nov 2026) — entrypoint.

Reads the entry image (entry.png, next to this file), proves it is a
well-formed 1024x1024 RGB PNG by decoding its scanlines, then places a
verified copy in MAKEFUN_OUTPUT_DIR (default /output). Deterministic:
the same input always produces the same report and the same copy.

Usage:  MAKEFUN_OUTPUT_DIR=out python3 main.py
"""
import hashlib
import os
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
EXPECT_W, EXPECT_H = 1024, 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


class EntryFault(Exception):
    """Raised when the entry image fails any structural check."""


def sha256_hex(blob):
    return hashlib.sha256(blob).hexdigest()


def read_source(path):
    try:
        with open(path, "rb") as handle:
            return handle.read()
    except OSError as exc:
        raise EntryFault(f"cannot read {path}: {exc}") from exc


def split_chunks(blob):
    """Yield (kind, payload, offset) for every chunk after the magic."""
    if blob[:8] != PNG_MAGIC:
        raise EntryFault("bad PNG signature: first 8 bytes are not the PNG magic")
    pos = 8
    seen = []
    while pos < len(blob):
        if pos + 8 > len(blob):
            raise EntryFault(f"truncated chunk header at byte {pos}")
        size, kind = struct.unpack(">I4s", blob[pos:pos + 8])
        payload_start = pos + 8
        payload_end = payload_start + size
        if payload_end + 4 > len(blob):
            raise EntryFault(f"chunk {kind.decode('ascii', 'replace')} "
                             f"overruns the file at byte {pos}")
        payload = blob[payload_start:payload_end]
        stored_crc, = struct.unpack(">I", blob[payload_end:payload_end + 4])
        actual_crc = zlib.crc32(kind + payload) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            raise EntryFault(f"CRC mismatch in {kind.decode('ascii', 'replace')} "
                             f"chunk at byte {pos}")
        seen.append(kind.decode("ascii"))
        yield kind.decode("ascii"), payload, pos
        pos = payload_end + 4
        if kind == b"IEND":
            break
    if pos != len(blob):
        raise EntryFault(f"{len(blob) - pos} trailing bytes after IEND")
    return seen


def parse_header(payload):
    """Decode the IHDR payload and demand a 1024x1024 RGB image."""
    if len(payload) != 13:
        raise EntryFault(f"IHDR must be 13 bytes, got {len(payload)}")
    width, height, depth, colour, comp, filt, interlace = struct.unpack(
        ">IIBBBBB", payload)
    if (width, height) != (EXPECT_W, EXPECT_H):
        raise EntryFault(f"expected {EXPECT_W}x{EXPECT_H}, "
                         f"found {width}x{height}")
    if depth != 8:
        raise EntryFault(f"expected 8-bit samples, found {depth}-bit")
    if colour != 2:
        raise EntryFault(f"expected colour type 2 (truecolour RGB), "
                         f"found {colour}")
    if comp != 0 or filt != 0:
        raise EntryFault("expected compression 0 and filter method 0")
    if interlace != 0:
        raise EntryFault("interlaced PNGs are not accepted here")
    return width, height


def decode_scanlines(blob, width, height):
    """Decompress the IDAT payloads and check every scanline's shape."""
    chunks = list(split_chunks(blob))
    kinds = [kind for kind, _, _ in chunks]
    if not kinds or kinds[0] != "IHDR":
        raise EntryFault("first chunk is not IHDR")
    if kinds[-1] != "IEND":
        raise EntryFault("last chunk is not IEND")
    if "IDAT" not in kinds:
        raise EntryFault("no IDAT pixel data found")
    parse_header(dict((k, p) for k, p, _ in chunks)["IHDR"])
    packed = b"".join(p for k, p, _ in chunks if k == "IDAT")
    try:
        raw = zlib.decompress(packed)
    except zlib.error as exc:
        raise EntryFault(f"IDAT data does not decompress: {exc}") from exc
    stride = 1 + width * 3
    if len(raw) != stride * height:
        raise EntryFault(f"decoded {len(raw)} bytes, expected "
                         f"{stride * height} for {width}x{height} RGB")
    for row in range(height):
        marker = raw[row * stride]
        if marker > 4:
            raise EntryFault(f"scanline {row} has filter byte {marker}")
    return kinds, raw


def unfilter_rows(raw, width, height):
    """Undo PNG scanline filters, returning plain RGB rows as bytes."""
    stride = 1 + width * 3
    bpp = 3
    rows = []
    prev = bytearray(width * 3)
    for row in range(height):
        marker = raw[row * stride]
        line = bytearray(raw[row * stride + 1:(row + 1) * stride])
        if marker == 0:
            pass
        elif marker == 1:
            for i in range(bpp, len(line)):
                line[i] = (line[i] + line[i - bpp]) & 0xFF
        elif marker == 2:
            for i in range(len(line)):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif marker == 3:
            for i in range(len(line)):
                left = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif marker == 4:
            for i in range(len(line)):
                a = line[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pred = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pred) & 0xFF
        else:
            raise EntryFault(f"scanline {row} has filter byte {marker}")
        rows.append(bytes(line))
        prev = line
    return rows


def sample_pixels(raw, width, height):
    """Read a few pixels from the unfiltered rows to prove the picture
    is not blank or uniform."""
    rows = unfilter_rows(raw, width, height)
    spots = [(0, 0), (width - 1, 0), (0, height - 1),
             (width - 1, height - 1), (width // 2, height // 2),
             (width // 2, 60)]
    found = []
    for col, row in spots:
        off = col * 3
        found.append((col, row, tuple(rows[row][off:off + 3])))
    if len({px for _, _, px in found}) < 2:
        raise EntryFault("sampled pixels are all identical: image looks blank")
    return found


def deliver_copy(blob, digest):
    """Write the copy to MAKEFUN_OUTPUT_DIR and re-verify its digest."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    with open(target, "wb") as handle:
        handle.write(blob)
    with open(target, "rb") as handle:
        again = handle.read()
    if sha256_hex(again) != digest:
        raise EntryFault("copy in output dir does not match the source digest")
    return target


def run():
    blob = read_source(SOURCE)
    digest = sha256_hex(blob)
    kinds, raw = decode_scanlines(blob, EXPECT_W, EXPECT_H)
    spots = sample_pixels(raw, EXPECT_W, EXPECT_H)
    tally = {}
    for kind in kinds:
        tally[kind] = tally.get(kind, 0) + 1
    summary = ", ".join(f"{k}x{v}" for k, v in sorted(tally.items()))
    target = deliver_copy(blob, digest)
    print(f"OK  entry.png {EXPECT_W}x{EXPECT_H} RGB, "
          f"{len(blob)} bytes, sha256 {digest}")
    print(f"OK  chunks: {summary}")
    print("OK  sampled pixels: " +
          ", ".join(f"({c},{r})=#{p[0]:02x}{p[1]:02x}{p[2]:02x}"
                    for c, r, p in spots))
    print(f"OK  verified copy written to {target}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(run())
    except EntryFault as problem:
        print(f"FAIL  {problem}", file=sys.stderr)
        sys.exit(1)
