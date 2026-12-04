#!/usr/bin/env python3
"""Entry program: copy the committed front page to /output/entry.png.

Standard library only. The image is the repository's own entry.png; this
program reads it, checks the gate limits on stderr, copies it byte for byte
to the output directory, and verifies the copy matches. Two runs therefore
always write the same bytes.
"""
import hashlib
import os
import struct
import sys

MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def png_size(data):
    """Width and height from a PNG IHDR chunk, or None when not a PNG."""
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if data[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    with open(src, "rb") as fh:
        data = fh.read()

    problems = []
    if len(data) > MAX_BYTES:
        problems.append(
            f"picture cap: entry.png is {len(data)} bytes (max {MAX_BYTES})"
        )
    size = png_size(data)
    if size is None:
        problems.append("picture: entry.png is not a PNG whose size can be read")
    elif size[0] > MAX_SIDE or size[1] > MAX_SIDE:
        problems.append(
            f"picture cap: entry.png is {size[0]}x{size[1]} pixels "
            f"(max {MAX_SIDE}x{MAX_SIDE})"
        )
    for line in problems:
        print(line, file=sys.stderr)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    with open(dest, "wb") as fh:
        fh.write(data)

    with open(dest, "rb") as fh:
        written = fh.read()
    if hashlib.sha256(written).digest() != hashlib.sha256(data).digest():
        print("error: copied entry.png does not match the committed file",
              file=sys.stderr)
        return 1
    print(f"copied entry.png ({len(data)} bytes, {size[0]}x{size[1]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
