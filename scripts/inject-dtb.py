#!/usr/bin/env python3
"""Replace the built-in DTB inside a prebuilt arm64 Image with a verified one.

The kernel image keeps its built-in DTB in a fixed-size slot: __dtb_start and
__dtb_end are link-time constants.  Therefore the replacement FDT must fit in
the original slot.  We pad the new FDT with trailing zero bytes and keep the
original totalsize so libfdt and the kernel see the same bounds.

Usage: inject-dtb.py IMAGE NEW_DTB OUTPUT_IMAGE
"""
import hashlib
import struct
import sys
from pathlib import Path

MAGIC = b"\xd0\x0d\xfe\xed"


def find_dtb(blob: bytes):
    pos = 0
    while True:
        i = blob.find(MAGIC, pos)
        if i < 0:
            raise SystemExit("no flattened device tree found in Image")
        if i + 40 <= len(blob):
            total = struct.unpack_from(">I", blob, i + 4)[0]
            if 10000 < total < 2_000_000 and i + total <= len(blob):
                return i, total
        pos = i + 1


def main():
    if len(sys.argv) != 4:
        sys.exit("usage: inject-dtb.py IMAGE NEW_DTB OUTPUT_IMAGE")
    image, new_dtb, output = (Path(p) for p in sys.argv[1:])
    blob = bytearray(image.read_bytes())
    new = bytearray(new_dtb.read_bytes())
    off, old_size = find_dtb(blob)
    new_size = struct.unpack_from(">I", new, 4)[0]
    if new_size > old_size:
        sys.exit(f"new DTB ({new_size} B) does not fit old slot ({old_size} B)")
    padded = bytearray(old_size)
    padded[:new_size] = new
    struct.pack_into(">I", padded, 4, old_size)
    blob[off:off + old_size] = padded
    output.write_bytes(blob)
    print(f"image: {image} ({len(blob)} B)")
    print(f"old DTB slot: offset {off:#x}, {old_size} B")
    print(f"new DTB: {new_size} B, padded with {old_size - new_size} B")
    print(f"output: {output} ({output.stat().st_size} B)")
    print("sha256(image):  " + hashlib.sha256(image.read_bytes()).hexdigest())
    print("sha256(output): " + hashlib.sha256(output.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
