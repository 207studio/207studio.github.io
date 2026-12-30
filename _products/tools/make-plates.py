#!/usr/bin/env python3
import struct
import subprocess
import tempfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COMPARE = ROOT / "assets/apps/ttoryeot/compare"
SOURCES = {"hancom": "notice-hancom-12.30.0.pdf", "ttoryeot": "notice-ttoryeot-c534f93.pdf"}
PAGE = {"dpi": 300, "x": 0, "y": 0, "w": 2480, "h": 3508}
MARK = {"dpi": 2400, "x": 14700, "y": 13380, "w": 1600, "h": 600}


def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def gray_rows(png):
    data = png.read_bytes()
    width, height, depth, colour = struct.unpack(">IIBB", data[16:26])
    if (depth, colour) != (8, 0):
        raise SystemExit(f"{png}: expected 8-bit gray, got depth {depth} colour {colour}")
    body, at = b"", 8
    while at < len(data):
        size, kind = struct.unpack(">I4s", data[at:at + 8])
        if kind == b"IDAT":
            body += data[at + 8:at + 8 + size]
        at += size + 12
    raw, previous = zlib.decompress(body), bytearray(width)
    for y in range(height):
        start = y * (width + 1)
        mode, row = raw[start], bytearray(raw[start + 1:start + 1 + width])
        if mode == 1:
            for i in range(1, width):
                row[i] = (row[i] + row[i - 1]) & 255
        elif mode == 2:
            row = bytearray((a + b) & 255 for a, b in zip(row, previous))
        elif mode == 3:
            for i in range(width):
                row[i] = (row[i] + ((row[i - 1] if i else 0) + previous[i]) // 2) & 255
        elif mode == 4:
            for i in range(width):
                a, b, c = (row[i - 1] if i else 0), previous[i], (previous[i - 1] if i else 0)
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                row[i] = (row[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        previous = row
        yield row


def plate(source, region, name, work):
    flat = work / f"{name}.png"
    subprocess.run(["pdftocairo", "-png", "-gray", "-singlefile", "-f", "1", "-l", "1", "-r", str(region["dpi"]),
                    "-x", str(region["x"]), "-y", str(region["y"]), "-W", str(region["w"]), "-H", str(region["h"]),
                    str(COMPARE / source), str(flat.with_suffix(""))], check=True)
    invert = bytes(255 - v for v in range(256))
    rows = bytearray()
    for row in gray_rows(flat):
        line = bytearray(2 * len(row))
        line[1::2] = row.translate(invert)
        rows += b"\0" + line
    inked = work / f"{name}-ink.png"
    header = struct.pack(">IIBBBBB", region["w"], region["h"], 8, 4, 0, 0, 0)
    inked.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(bytes(rows), 6)) + chunk(b"IEND", b""))
    target = COMPARE / f"plate-{name}.webp"
    subprocess.run(["cwebp", "-quiet", "-lossless", "-z", "6", str(inked), "-o", str(target)], check=True)
    print("wrote", target.relative_to(ROOT), target.stat().st_size)


with tempfile.TemporaryDirectory() as folder:
    for key, pdf in SOURCES.items():
        plate(pdf, PAGE, f"page-{key}", Path(folder))
        plate(pdf, MARK, f"mark-{key}", Path(folder))
