"""Rebuild the checked-in Windows icon: python tools/make_windows_icon.py.
Build-time artwork tooling only: Inkscape and Pillow. No app dependency.
"""
import os
import struct
import subprocess
import tempfile
from io import BytesIO
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SIZES = (16, 20, 24, 32, 40, 48, 64, 128, 256)


def build():
    with tempfile.TemporaryDirectory() as tmp:
        png = Path(tmp) / "wing.png"
        subprocess.run([
            os.environ.get("INKSCAPE", "inkscape"), str(ROOT / "windows/skyglide.svg"),
            "--export-type=png", "--export-width=1024", "--export-height=1024",
            "--export-filename=" + str(png),
        ], check=True)
        with Image.open(png) as source:
            master = source.convert("RGBA")
    entries = []
    for size in SIZES:
        raster = master.resize((size, size), Image.Resampling.LANCZOS)
        if size == 256:
            out = BytesIO()
            raster.save(out, format="PNG", optimize=False, compress_level=9)
            entries.append(out.getvalue())
            continue
        # Use standard 32-bit DIBs plus AND masks at smaller sizes for Shell
        # extensions, installer tools and legacy GDI icon consumers.
        flipped = raster.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        xor = flipped.tobytes("raw", "BGRA")
        stride = ((size + 31) // 32) * 4
        mask = bytearray(stride * size)
        for row in range(size):
            for col in range(size):
                if flipped.getpixel((col, row))[3] == 0:
                    mask[row * stride + col // 8] |= 0x80 >> (col % 8)
        dib = struct.pack("<IiiHHIIiiII", 40, size, 2 * size, 1, 32, 0, len(xor), 0, 0, 0, 0)
        entries.append(dib + xor + mask)
    offset = 6 + 16 * len(entries)
    header = bytearray(struct.pack("<HHH", 0, 1, len(entries)))
    for size, data in zip(SIZES, entries):
        header.extend(struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0, 1, 32, len(data), offset))
        offset += len(data)
    (ROOT / "windows/skyglide.ico").write_bytes(bytes(header) + b"".join(entries))


if __name__ == "__main__":
    build()
