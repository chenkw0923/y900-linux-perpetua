#!/usr/bin/env python3
"""Minimal flattened device-tree reader for handoff data verification.

Reads a stock .dtb (e.g. /sys/firmware/fdt dumped from the device) and prints
the properties needed by linux-perpetua's /chosen/fdt-handoff:
  - root compatible
  - root model
  - /chosen bootargs and linux,fdt-handoff
  - any node/property mentioning handoff, initrd or ramdisk

Usage: python3 parse-dtb-python.py STOCK.dtb
"""
import struct
import sys
from pathlib import Path

FDT_MAGIC = 0xD00DFEED
BEGIN_NODE, END_NODE, PROP, NOP, END = 1, 2, 3, 4, 9


def cstr(raw: bytes) -> str:
    return raw.split(b"\0", 1)[0].decode("utf-8", "replace")


def parse(path: Path):
    blob = path.read_bytes()
    if len(blob) < 40:
        raise ValueError("file too short to be a DTB")
    (magic, total, off_struct, off_strings, off_mem, version,
     last_comp, cpu, size_strings, size_struct) = struct.unpack_from(">10I", blob)
    if magic != FDT_MAGIC:
        raise ValueError(f"bad FDT magic 0x{magic:08x}")
    strings = blob[off_strings:off_strings + size_strings]
    pos = off_struct
    stack = []
    interesting = []
    while pos < off_struct + size_struct:
        tag = struct.unpack_from(">I", blob, pos)[0]
        pos += 4
        if tag == BEGIN_NODE:
            name = cstr(blob[pos:])
            pos += len(name) + 1
            pos = (pos + 3) & ~3
            stack.append(name)
        elif tag == END_NODE:
            stack.pop()
        elif tag == NOP:
            continue
        elif tag == PROP:
            length, nameoff = struct.unpack_from(">II", blob, pos)
            pos += 8
            data = blob[pos:pos + length]
            pos = (pos + length + 3) & ~3
            name = cstr(strings[nameoff:])
            node = "/" + "/".join(s for s in stack if s)
            if node in ("/", "/chosen") or any(
                key in name.lower() or key in node.lower()
                for key in ("handoff", "initrd", "ramdisk", "linux,cma", "memory@")
            ):
                interesting.append((node, name, data))
        elif tag == END:
            break
        else:
            raise ValueError(f"unknown FDT tag {tag} at 0x{pos - 4:x}")
    return version, interesting


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: parse-dtb-python.py STOCK.dtb")
    def text(data: bytes) -> str:
        if not data:
            return "<empty>"
        data = data.rstrip(b"\0")
        if any(b < 0x20 or b >= 0x7F for b in data):
            if len(data) in (4, 8):
                return f"0x{int.from_bytes(data, 'big'):x}"
            return "hex:" + data.hex()
        return data.decode("ascii")

    version, rows = parse(Path(sys.argv[1]))
    print(f"FDT version: {version}")
    print("=== root compatible / model / chosen ===")
    for node, name, data in rows:
        if node == "/" and name == "compatible":
            print(f"{node} compatible: {[cstr(x) for x in data.split(b'\0') if x]}")
        elif node == "/" and name == "model":
            print(f"{node} model: {text(data)}")
        elif node == "/chosen" or "handoff" in node.lower() or "handoff" in name.lower():
            print(f"{node} {name}: {text(data)}")
    print("=== all handoff / initrd / ramdisk related nodes ===")
    for node, name, data in rows:
        if "handoff" in node.lower() or "initrd" in name.lower() or "ramdisk" in name.lower():
            print(f"{node}: {name} = {text(data)}")
    print("=== memory nodes (check kernel / initrd containment) ===")
    for node, name, data in rows:
        if "memory@" in node.lower() and name == "reg":
            cells = [int.from_bytes(data[i:i + 4], "big") for i in range(0, len(data), 4)]
            for i in range(0, len(cells), 4):
                chunk = cells[i:i + 4]
                if len(chunk) == 4:
                    base = (chunk[0] << 32) | chunk[1]
                    size = (chunk[2] << 32) | chunk[3]
                    print(f"{node}: {base:#x}-{base + size - 1:#x}")


if __name__ == "__main__":
    main()
