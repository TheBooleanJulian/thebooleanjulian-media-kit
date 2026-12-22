"""Build every downloadable logo file and public/index.html.

    python -m pip install -r tools/requirements.txt
    python tools/build.py

Reads source/*.svg (clean masters, one path per colour) and tools/page.html.
Writes public/logos/, public/thebooleanjulian-media-kit.zip, public/og.png,
public/favicon.svg and public/index.html.
"""
import io
import re
import shutil
import zipfile
from html import escape
from pathlib import Path

import resvg_py
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
OUT = PUBLIC / "logos"
ZIP = PUBLIC / "thebooleanjulian-media-kit.zip"
HEX = {"black": "#000000", "white": "#ffffff"}
INK_NAME = {"colour": "Full colour", "black": "Black", "white": "White"}

# source, title, description, transparent PNG width, solid canvas (w, h),
# logo width as a share of the canvas, (ink, background) versions
COLOUR = [("colour", None), ("colour", "black")]
WHITE = [("white", None), ("white", "black")]
BLACK = [("black", None), ("black", "white")]
SOLID = [("colour", "black"), ("white", "black"), ("black", "white")]
LOCKUPS = [
    ("full", "badge", "Full logo",
     "The main logo, in its frame. Use it for websites, sponsor rows and slides.", 3000, (3200, 2200), 0.82, COLOUR + WHITE + BLACK),
    ("frameless", "open", "Without the frame",
     "For layouts that already have a box or border around the logo.", 3000, (3200, 2000), 0.80, COLOUR + WHITE + BLACK),
    ("monogram", "monogram", "Monogram",
     "The letters on their own. For app tiles, profile pictures (safe in a round crop) and small sizes.", 2400, (2400, 2400), 0.76, COLOUR + WHITE + BLACK),
    ("square", "badge", "Square",
     "The full logo on a square, for social posts and profile pictures. Safe in a round crop.", None, (2400, 2400), 0.74, SOLID),
    ("name", "wordmark", "Name",
     "The name on its own, for thin strips and single-line rows.", 3000, (3200, 640), 0.86, COLOUR + WHITE + BLACK),
    ("screen", "badge", "Screen, 16:9",
     "A full 4K slide with the logo centred. For event screens and video end cards.", None, (3840, 2160), 0.50, SOLID),
]


def load(name):
    text = (ROOT / "source" / f"{name}.svg").read_text(encoding="utf-8")
    w, h = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', text).groups())
    return w, h, re.findall(r'fill="(#\w+)" fill-rule="evenodd" d="([^"]+)"', text)


def svg(paths, size, canvas, scale, ink, background):
    w, h = canvas
    x, y = (w - size[0] * scale) / 2, (h - size[1] * scale) / 2
    rect = f'<rect width="{w:g}" height="{h:g}" fill="{HEX[background]}"/>' if background else ""
    if ink != "colour":  # one ink is one path, easy to recolour or cut
        paths = [(HEX[ink], "".join(d for _, d in paths))]
    shapes = "".join(f'<path fill="{fill}" d="{d}"/>' for fill, d in paths)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {h:g}" width="{w:g}" height="{h:g}">'
            f'<title>TheBooleanJulian</title>{rect}<g fill-rule="evenodd" '
            f'transform="translate({x:.3f} {y:.3f}) scale({scale:.5f})">{shapes}</g></svg>\n')


def trace(path):
    """SVG path data (absolute M L H V C Q Z) as PDF path operators."""
    ops, cx, cy = [], 0.0, 0.0
    count = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "Q": 4, "Z": 0}
    for cmd, args in re.findall(r"([A-Za-z])([^A-Za-z]*)", path):
        n = [float(v) for v in re.findall(r"-?\d*\.?\d+", args)]
        step = count[cmd]  # an unknown command is a KeyError, not a silently broken logo
        if not step:
            ops.append("h")
            continue
        for i in range(0, len(n), step):
            a = n[i:i + step]
            if cmd == "H":
                a = [a[0], cy]
            elif cmd == "V":
                a = [cx, a[0]]
            elif cmd == "Q":
                a = [cx + 2 / 3 * (a[0] - cx), cy + 2 / 3 * (a[1] - cy),
                     a[2] + 2 / 3 * (a[0] - a[2]), a[3] + 2 / 3 * (a[1] - a[3]), a[2], a[3]]
            op = "m" if cmd == "M" and i == 0 else "c" if cmd in "CQ" else "l"
            ops.append(" ".join(f"{v:.3f}" for v in a) + f" {op}")
            cx, cy = a[-2:]
    return ops


def pdf(paths, size, canvas, scale, ink, background):
    """A one-page vector PDF, 1000pt wide. Black and white use DeviceGray, the colour logo uses DeviceRGB."""
    k = 1000 / canvas[0]
    w, h = 1000, canvas[1] * k
    s = scale * k
    ox, oy = (w - size[0] * s) / 2, (h - size[1] * s) / 2
    ops = []
    if background:
        ops.append(f"{int(background == 'white')} g 0 0 {w:.3f} {h:.3f} re f")
    ops.append(f"{s:.6f} 0 0 {-s:.6f} {ox:.3f} {h - oy:.3f} cm")
    for fill, path in paths:
        rgb = " ".join(f"{int(fill[i:i + 2], 16) / 255:.4f}" for i in (1, 3, 5))
        ops.append(f"{rgb} rg" if ink == "colour" else f"{int(ink == 'white')} g")
        ops += trace(path)
        ops.append("f*")
    body = "\n".join(ops).encode()
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {w} {h:.3f}] /Resources << >> /Contents 4 0 R >>".encode(),
        b"<< /Length %d >>\nstream\n%s\nendstream" % (len(body), body),
    ]
    data, offsets = b"%PDF-1.4\n", []
    for i, obj in enumerate(objects, 1):
        offsets.append(len(data))
        data += b"%d 0 obj\n%s\nendobj\n" % (i, obj)
    start = len(data)
    data += b"xref\n0 5\n0000000000 65535 f \n" + b"".join(b"%010d 00000 n \n" % o for o in offsets)
    return data + b"trailer << /Size 5 /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % start


def png(svg_text):
    return Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg_text))))


def human(n):
    return f"{n / 1024:.0f} KB" if n < 1024 * 1024 else f"{n / 1048576:.1f} MB"


def build_lockup(key, source, title, about, clear_width, solid, share, jobs):
    w, h, paths = load(source)
    tiles = []
    for ink, background in jobs:
        if background:
            canvas, scale = solid, solid[0] * share / w
            if h * scale > canvas[1] * 0.8:  # tall marks are limited by height
                scale = canvas[1] * 0.8 / h
        else:
            scale = clear_width / w
            canvas = (clear_width, round(h * scale))
        stem = f"tbj-{key}-{ink}-" + (f"on-{background}" if background else "transparent")
        args = (paths, (w, h), canvas, scale, ink, background)
        text = svg(*args)
        (OUT / f"{stem}.svg").write_text(text, encoding="utf-8", newline="\n")
        (OUT / f"{stem}.pdf").write_bytes(pdf(*args))
        image = png(text)
        formats = ["png", "svg", "pdf"]
        if background:
            image = image.convert("RGB" if ink == "colour" else "L")
            image.save(OUT / f"{stem}.jpg", quality=94, subsampling=0, optimize=True)
            formats.insert(1, "jpg")
        image.save(OUT / f"{stem}.png", optimize=True)
        name = f"{INK_NAME[ink]} on {background or 'transparent'}"
        links = "".join(
            f'<a href="logos/{stem}.{f}" download aria-label="Download {escape(title)}, {name.lower()}, {f.upper()}, '
            f'{human((OUT / f"{stem}.{f}").stat().st_size)}">{f.upper()}</a>' for f in formats)
        backdrop = f"on-{background}" if background else f"clear-{'light' if ink == 'black' else 'dark'}"
        tiles.append(
            f'<li class="tile"><div class="view {backdrop}"><img src="logos/{stem}.svg" alt="TheBooleanJulian, {escape(title.lower())}, '
            f'{name.lower()}" width="{canvas[0]}" height="{canvas[1]}" loading="lazy"></div>'
            f'<div class="meta"><h3>{name}</h3><p class="dim">{canvas[0]} × {canvas[1]} px</p>'
            f'<div class="get">{links}</div></div></li>')
    return (f'<section class="set set-{key}" id="{key}"><div class="set-head"><h2>{escape(title)}</h2>'
            f'<p>{escape(about)}</p></div><ul class="tiles">{"".join(tiles)}</ul></section>')


def main():
    shutil.rmtree(OUT, ignore_errors=True)  # generated files only
    OUT.mkdir(parents=True)
    sections = "\n".join(build_lockup(*lockup) for lockup in LOCKUPS)

    files = sorted(OUT.iterdir())
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            info = zipfile.ZipInfo(f"thebooleanjulian-media-kit/{f.name.split('-')[1]}/{f.name}", (2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, f.read_bytes())

    w, h, paths = load("badge")
    png(svg(paths, (w, h), (1200, 630), 760 / w, "colour", "black")).convert("RGB").save(PUBLIC / "og.png", optimize=True)
    w, h, paths = load("monogram")
    (PUBLIC / "favicon.svg").write_text(svg(paths, (w, h), (64, 64), 60 / w, "colour", "black"),
                                        encoding="utf-8", newline="\n")

    page = (ROOT / "tools" / "page.html").read_text(encoding="utf-8")
    for key, value in {"SECTIONS": sections, "COUNT": str(len(files)), "ZIP_SIZE": human(ZIP.stat().st_size)}.items():
        page = page.replace("{{" + key + "}}", value)
    (PUBLIC / "index.html").write_text(page, encoding="utf-8", newline="\n")
    print(f"{len(files)} files, zip {human(ZIP.stat().st_size)}")


if __name__ == "__main__":
    main()
