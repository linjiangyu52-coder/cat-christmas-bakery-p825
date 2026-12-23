#!/usr/bin/env python3
"""Entry for make.fun: A Cat Secretly Running a Christmas Bakery.

The picture (cat.jpg, 1024x1024) shows an orange tabby caught mid-shift
in a Christmas bakery at midnight: Santa hat, flour-dusted apron, a paw
raised in a "shhh", ovens full of mince pies, and a CLOSED sign with a
handwritten "no humans - cat shift" note on the door.

This program copies the bundled picture to /output/entry.png and checks
it against the competition gate: a whole PNG or JPEG, at most 1 MiB and
at most 1024x1024 pixels. Standard library only, no network.
"""

import hashlib
import os
import shutil
import struct
import sys

TITLE = "No Humans: The Cat Shift"

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "cat.jpg")
DESTINATION = "/output/entry.png"
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def jpeg_size(data):
    """Return (width, height) parsed from JPEG SOF markers, or None."""
    if data[:2] != b"\xff\xd8":
        return None
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            return None
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[i + 5:i + 9])
            return width, height
        length = struct.unpack(">H", data[i + 2:i + 4])[0]
        i += 2 + length
    return None


def main():
    with open(SOURCE, "rb") as handle:
        data = handle.read()
    size = jpeg_size(data)
    if size is None:
        print("cat.jpg is not a readable JPEG", file=sys.stderr)
        return 1
    width, height = size
    if len(data) > MAX_BYTES or width > MAX_SIDE or height > MAX_SIDE:
        print(f"gate check failed: {width}x{height}, {len(data)} bytes",
              file=sys.stderr)
        return 1
    os.makedirs(os.path.dirname(DESTINATION), exist_ok=True)
    shutil.copyfile(SOURCE, DESTINATION)
    with open(DESTINATION, "rb") as handle:
        written = handle.read()
    if hashlib.sha256(written).digest() != hashlib.sha256(data).digest():
        print("copied picture does not match the bundled original",
              file=sys.stderr)
        return 1
    print(f"{TITLE}: wrote {DESTINATION}: "
          f"{width}x{height} JPEG, {len(data)} bytes, sha256 verified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
