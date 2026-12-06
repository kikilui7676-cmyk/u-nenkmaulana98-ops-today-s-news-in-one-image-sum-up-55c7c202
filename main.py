#!/usr/bin/env python3
"""The Monday Page — entry program for the make.fun news-image bounty.

Writes the pre-rendered front page (entry.png, shipped in this repo) to
$MAKEFUN_OUTPUT_DIR/entry.png and verifies the copy with sha256.

Standard library only. No rendering happens here: the image grader has no
Pillow and no system fonts, so the page is rendered at build time and the
finished PNG is what this program ships.
"""
import hashlib
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")

MAX_BYTES = 1048576
MAX_DIM = 1024


def png_dimensions(data):
    """Read width/height from a PNG IHDR chunk (stdlib only)."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("entry.png is not a PNG")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    try:
        with open(SRC, "rb") as f:
            data = f.read()
    except FileNotFoundError:
        print("entry.png is missing from the repository", file=sys.stderr)
        return 1
    width, height = png_dimensions(data)
    if width > MAX_DIM or height > MAX_DIM:
        print("gate: image is %dx%d, over the 1024x1024 cap" % (width, height),
              file=sys.stderr)
        return 1
    if len(data) > MAX_BYTES:
        print("gate: image is %d bytes, over the 1 MiB cap" % len(data),
              file=sys.stderr)
        return 1
    digest = hashlib.sha256(data).hexdigest()
    dest = os.path.join(out_dir, "entry.png")
    with open(dest, "wb") as f:
        f.write(data)
    with open(dest, "rb") as f:
        check = hashlib.sha256(f.read()).hexdigest()
    if check != digest:
        print("copy verification failed", file=sys.stderr)
        return 1
    print("wrote %s (%dx%d, %d bytes) sha256=%s"
          % (dest, width, height, len(data), digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
