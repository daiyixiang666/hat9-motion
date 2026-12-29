#!/usr/bin/env python3
"""Draws the phone pages of this demo from the repository itself: real effect names out of docs/effects.md with their preview pictures.

  python3 examples/fx8_machine/make_pages.py            → assets/page_*.png (1080 px wide, taller than a phone screen, so that they scroll)
"""
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from h9 import fonts  # noqa: E402


def face(px, bold=True):
    f = ImageFont.truetype(str(fonts.find(fonts.REG["noto-sans-sc"]["file"])), px)
    try:
        f.set_variation_by_axes([800 if bold else 450])
    except OSError:
        pass
    return f


def effects():
    """{id: gallery entry} of every effect in gallery/effects.json, first entry of each"""
    out = {}
    for e in json.loads((ROOT / "gallery/effects.json").read_text())["effects"]:
        out.setdefault(e["id"], e)
    return out


def chinese(text):
    """the Chinese name at the start of a gallery title: '行遮罩上移 (…)' -> 行遮罩上移, '穿梭长廊 Fly Through' -> 穿梭长廊"""
    m = re.match(r"[^A-Za-z(（·]+", text or "")
    return m.group(0).strip() if m else ""


def rounded(im, r):
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, im.width - 1, im.height - 1], r, fill=255)
    return mask


def page(name, title, rows, bg, fg, sub, card, accent, two=False):
    W = 1080
    pad = 56
    cols = 2 if two else 1
    cw = (W - pad * 2 - (cols - 1) * 36) // cols
    ph = int(cw * 9 / 16)
    row_h = ph + (118 if two else 150)
    n = (len(rows) + cols - 1) // cols
    H = 420 + n * (row_h + 36) + 80
    im = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(im)
    d.text((pad, 190), title, font=face(92), fill=fg)
    d.text((pad, 312), f"节选 {len(rows)} 个", font=face(40, False), fill=sub)
    for i, (fx, zh) in enumerate(rows):
        x = pad + (i % cols) * (cw + 36)
        y = 420 + (i // cols) * (row_h + 36)
        d.rounded_rectangle([x, y, x + cw, y + row_h], 36, fill=card)
        src = ROOT / "assets/previews/fx" / f"{fx}.webp"
        pic = Image.open(src)
        pic.seek(int(getattr(pic, "n_frames", 1) * 0.62))
        pw, qh = pic.size
        pic = pic.convert("RGB").crop((int(pw * 0.035), 0, int(pw * 0.965), int(qh * 0.93)))      # without the small print of the preview's footer
        pic = pic.resize((cw, ph), Image.LANCZOS)
        im.paste(pic, (x, y), rounded(pic, 36))
        big = 40 if two else 54
        d.text((x + 28, y + ph + 22), zh, font=face(big), fill=fg)
        d.text((x + 28, y + ph + 22 + int(big * 1.35)), fx, font=face(28 if two else 34, False), fill=accent)
    (HERE / "assets").mkdir(exist_ok=True)
    im.save(HERE / "assets" / name)
    print(name, im.size, len(rows), "rows")


def main():
    have = effects()
    name = lambda e: chinese(e["title"]) or re.sub(r"^#\d+\s*", "", e["label"]).split(" · ")[0]  # noqa: E731
    pick = lambda ids: [(i, name(have[i])) for i in ids]  # noqa: E731
    page("page_list.png", "字效", pick(["scramble", "impact", "neon", "word_mosaic", "vertical_title", "shine"]), "#f5f5f7", "#15161a", "#6e7078", "#ffffff", "#d0402a")
    page("page_grid.png", "镜头和光影", pick(["glass_number", "crane_reveal", "emboss_foil", "stack_explode", "depth_split", "heat_map", "xray_scan", "scale_ladder", "blueprint_draw", "fly_through"]), "#101216", "#f3f4f6", "#8b9099", "#1c1f26", "#ffb02e", True)
    page("page_data.png", "数据图表", pick(["stacked_bars", "then_now", "icon_unit", "funnel", "small_multiples", "bars_csv"]), "#fbf6ec", "#1d1b18", "#7a7267", "#ffffff", "#2f5bff")


if __name__ == "__main__":
    main()
