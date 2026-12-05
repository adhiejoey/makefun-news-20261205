#!/usr/bin/env python3
"""Entry point for make.fun news-image-20261205 (Python 3.13, stdlib only).

The entry image is the entry.png shipped beside this file; this program
copies it to the output directory (MAKEFUN_OUTPUT_DIR, or /output) as
entry.png, byte for byte, so both runs write identical bytes.

It also prints the gate limits it can check locally (file size and pixel
dimensions) to stderr when the picture is past them, so a local run shows
the problem before submitting.
"""

import os
import shutil
import struct
import sys

MAX_BYTES = 1048576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024


def picture_size(head):
    """(width, height) of a PNG or JPEG from its first bytes, else None."""
    if head[:8] == b"\x89PNG\r\n\x1a\n" and len(head) >= 24:
        width, height = struct.unpack(">II", head[16:24])
        return width, height
    if head[:2] == b"\xff\xd8":
        # Walk the JPEG segments to the frame header.
        i = 2
        while i + 9 < len(head):
            if head[i] != 0xFF:
                break
            marker = head[i + 1]
            if marker in (0xC0, 0xC1, 0xC2):
                height, width = struct.unpack(">HH", head[i + 5:i + 9])
                return width, height
            size = struct.unpack(">H", head[i + 2:i + 4])[0]
            i += 2 + size
    return None


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    dst = os.path.join(out_dir, "entry.png")
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, dst)

    with open(src, "rb") as f:
        head = f.read(4096)
    size = os.path.getsize(src)
    dims = picture_size(head)
    problems = []
    if size > MAX_BYTES:
        problems.append(
            f"picture cap: entry.png is {size:,} bytes (max {MAX_BYTES:,})")
    if dims is None:
        problems.append(
            "picture: entry.png is neither a PNG nor a JPEG whose size "
            "can be read (by its first bytes, whatever its name says)")
    elif dims[0] > MAX_WIDTH or dims[1] > MAX_HEIGHT:
        problems.append(
            f"picture cap: entry.png is {dims[0]}x{dims[1]} pixels "
            f"(max {MAX_WIDTH}x{MAX_HEIGHT})")
    if problems:
        facts = f"{size:,} bytes"
        if dims:
            facts += f", {dims[0]}x{dims[1]} pixels"
        print(f"main.py: copied entry.png ({facts}), but the gate "
              f"refuses it:", file=sys.stderr)
        for line in problems:
            print(f"  {line}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
