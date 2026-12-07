#!/usr/bin/env python3
"""The Monday Page v2 — entrypoint.

Ships the pre-rendered front page (entry.png, Monday 7 December 2026) to
$MAKEFUN_OUTPUT_DIR/entry.png. Standard library only: no rendering here, no
fonts, no third-party packages — the image is built at authoring time and
bundled in this repository. The copy is verified byte-for-byte against the
sha256 recorded when the page was rendered.
"""
import hashlib
import os
import struct
import sys

PAGE_SHA256 = "ff1bf044fd07a9368d398ce5d2b7cf2d92a62698aa01440d1d95b996d8b0f108"
MAX_SIDE = 1024
MAX_BYTES = 1048576
HERE = os.path.dirname(os.path.abspath(__file__))


def _png_dimensions(path):
    with open(path, "rb") as fh:
        head = fh.read(33)
    if head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        raise ValueError("entry.png is not a PNG file")
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def _sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _deliver_monday_page():
    source = os.path.join(HERE, "entry.png")
    width, height = _png_dimensions(source)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError("entry.png exceeds 1024x1024: %dx%d" % (width, height))
    size = os.path.getsize(source)
    if size > MAX_BYTES:
        raise ValueError("entry.png exceeds 1 MiB: %d bytes" % size)
    if _sha256_file(source) != PAGE_SHA256:
        raise ValueError("entry.png sha256 does not match the rendered page")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        raise ValueError("MAKEFUN_OUTPUT_DIR is not set")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    copied = 0
    with open(source, "rb") as src, open(target, "wb") as dst:
        while True:
            chunk = src.read(65536)
            if not chunk:
                break
            dst.write(chunk)
            copied += len(chunk)
    if copied != size:
        raise ValueError("copied %d bytes, expected %d" % (copied, size))
    if _sha256_file(target) != PAGE_SHA256:
        raise ValueError("copied entry.png failed sha256 verification")
    return target, width, height, size


def main():
    target, width, height, size = _deliver_monday_page()
    print("gate ok: %dx%d, %d bytes (caps 1024x1024, 1 MiB)" % (width, height, size))
    print("wrote %s (sha256 %s)" % (target, PAGE_SHA256))
    return 0


if __name__ == "__main__":
    sys.exit(main())
