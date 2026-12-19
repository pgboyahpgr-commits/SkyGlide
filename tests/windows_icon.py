"""Verify the actual icon resources inside the shipped portable executable (stdlib only)."""
from pathlib import Path
from struct import unpack_from
import re
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def packaged_icons(image):
    pe, = unpack_from("<I", image, 0x3c)
    assert image[pe:pe+4] == b"PE\0\0"
    count, = unpack_from("<H", image, pe+6)
    optional, = unpack_from("<H", image, pe+20)
    opt = pe+24
    assert unpack_from("<H", image, opt)[0] == 0x20b, "expected a PE32+ Windows binary"
    resource_rva, = unpack_from("<I", image, opt+112+8*2)
    sections = [unpack_from("<4I", image, opt+optional+i*40+8) for i in range(count)]
    def file_offset(rva):
        for vsize, start, rawsize, filepos in sections:
            if start <= rva < start+min(rawsize, vsize):
                return filepos+rva-start
        raise ValueError("resource RVA outside file-backed section")
    base = file_offset(resource_rva)
    def entries(offset):
        named, ids = unpack_from("<HH", image, offset+12)
        return [unpack_from("<II", image, offset+16+8*i) for i in range(named+ids)]
    def descend(key, offset):
        pos = dict(entries(offset))[key]
        assert pos & 0x80000000
        return base+(pos & 0x7fffffff)
    def payload(kind, key):
        lang_dir = descend(key, descend(kind, base))
        language, pos = entries(lang_dir)[0]
        assert not pos & 0x80000000
        rva, length = unpack_from("<II", image, base+pos)
        off = file_offset(rva)
        return image[off:off+length]
    group = payload(14, 1)
    zero, kind, count = unpack_from("<3H", group)
    assert (zero, kind) == (0, 1)
    resources = {}
    for i in range(count):
        w, h, _, _, planes, bits, length, identity = unpack_from("<BBBBHHIH", group, 6+14*i)
        content = payload(3, identity)
        assert w == h and bits == 32 and len(content) == length
        resources[w or 256] = content
    return resources


def check_panel_icon():
    panel = (ROOT / "ui/index.html").read_text(encoding="utf-8")
    mark = re.search(r'<div id="brand">(<svg\b.*?</svg>)SkyGlide</div>', panel, re.S)
    assert mark, "missing SkyGlide panel brand"
    packed = ET.parse(ROOT / "windows/skyglide.svg").getroot()
    inline = ET.fromstring(mark.group(1))
    assert packed.attrib["viewBox"] == inline.attrib["viewBox"]
    def shape(el):
        return el.tag, el.attrib, tuple(shape(child) for child in el)
    assert tuple(map(shape, packed)) == tuple(map(shape, inline)), "panel and app brand disagree"


def check_taskbar_size(dib):
    # Read actual 16px premultiplied-resampled artwork, not just ICO metadata.
    # The pearl silhouette and the two eye pixels must survive on the blue tile.
    assert unpack_from("<Iii", dib) == (40, 16, 32)
    def pixel(x, y):
        return unpack_from("4B", dib, 40 + 4 * ((15 - y) * 16 + x))
    for x, y in ((2, 6), (12, 12)):
        blue, green, red, alpha = pixel(x, y)
        assert blue - red > 85 and alpha > 235, "blue tile missing at 16px"
    assert min(pixel(7, 6)[:3]) > 165, "white cursor lost at tray size"
    for x in (6, 8):
        assert max(pixel(x, 7)[:3]) < 110, "small companion eye disappeared"
    assert pixel(0, 0)[3] < 24, "tile corners must composite on either taskbar"


def main():
    check_panel_icon()
    ico = (ROOT / "windows/skyglide.ico").read_bytes()
    source = {}
    for i in range(unpack_from("<H", ico, 4)[0]):
        w, h, _, _, planes, bits, size, off = unpack_from("<BBBBHHII", ico, 6+i*16)
        assert w == h and bits == 32
        source[w or 256] = ico[off:off+size]
    assert set(source) == {16, 20, 24, 32, 40, 48, 64, 128, 256}
    check_taskbar_size(source[16])
    with zipfile.ZipFile(ROOT / "dist/SkyGlide-Windows-x64.zip") as archive:
        exe = archive.read("Windows/SkyGlide.exe")
        assert source == packaged_icons(exe)
        packed_panel = re.search(r'<div id="brand">.*?SkyGlide</div>',
                                 (ROOT / "ui/index.html").read_text(encoding="utf-8"), re.S)
        assert packed_panel and packed_panel[0].encode("utf-8") in exe, "stale embedded UI emblem"
    print("PASS: the ZIP's actual Windows executable contains nine exact source icon images, 16–256 px.")


if __name__ == "__main__":
    main()
