"""fx8 matter · words and numbers made of a material (engine: h9/stage3d.py, scenes: runtime/fx8_matter.js, guide: references/stage3d.md).

liquid_metal   mercury drops fall into a pool; the pool climbs up into the characters, the last thread between them tears on `cue`
fur_type       characters of dense soft fur; a gust runs through it, then an unseen hand strokes the other colour out of the pile
ice_melt       a number of clear ice melts from the top down to exactly to / from; the new number comes up out of the melt water
neon_tube      bent glass tubes on a real wall: two starts that fail, then the gas runs through and lights wall and wet street
brick_type     toy bricks fly out of a heap and click down course by course; the last one is pressed home on `cue`

Python reads and checks the parameters and places label and sound; every picture is a pure function of the time in the beat.
"""
import importlib.util
import math
import pathlib
import re
import sys

if "h9fx__fx2" not in sys.modules:
    _s = importlib.util.spec_from_file_location("h9fx__fx2", pathlib.Path(__file__).with_name("_fx2.py"))
    sys.modules["h9fx__fx2"] = importlib.util.module_from_spec(_s)
    _s.loader.exec_module(sys.modules["h9fx__fx2"])
A = sys.modules["h9fx__fx2"]
K = A.K
from h9 import fit as FT
from h9 import stage3d

SCENES = pathlib.Path(__file__).resolve().parents[3] / "runtime" / "fx8_matter.js"
CSS = r"""
.m8-lab { position:absolute; font-family:var(--f-display); font-weight:900; line-height:1.18; color:var(--fg); white-space:nowrap; }
.m8-lab .sl { display:block; }
"""


# ------------------------------------------------------------------------------------------------ shared small parts
def _err(fx, msg):
    raise SystemExit(f"{fx}：{msg}")


def _js(name):
    """the shared helpers + one scene of runtime/fx8_matter.js"""
    parts = dict(re.findall(r"// ==== (\w+)\n(.*?)(?=\n// ==== |\Z)", SCENES.read_text(encoding="utf-8"), re.S))
    if name not in parts:
        raise SystemExit(f"fx8_matter：runtime/fx8_matter.js 里没有场景「{name}」")
    return parts["shared"] + "\n" + parts[name]


def _word(fx, p, key="text", cjk=4, other=6):
    """the characters to build: 1–`cjk` Chinese characters or up to `other` digits / letters."""
    raw = p.get(key)
    if raw is None or not str(raw).strip():
        _err(fx, f"缺少 `{key}`：1–{cjk} 个汉字，或最多 {other} 个数字 / 字母")
    s = re.sub(r"\s+", "", str(raw))
    wide = sum(1 for c in s if ord(c) >= 0x2e80)
    if wide + (len(s) - wide) * cjk / other > cjk + 1e-6:
        _err(fx, f"`{key}`「{s}」太长：最多 {cjk} 个汉字或 {other} 个数字 / 字母，把其余的话放进 `label`")
    return s


def _rows(X, s):
    """a tall frame sets four Chinese characters as two lines of two, so that they stay big."""
    if X.portrait and len(s) == 4 and all(ord(c) >= 0x2e80 for c in s):
        return [s[:2], s[2:]]
    return [s]


def _colour(fx, p, key):
    v = p.get(key)
    if v is None or v == "":
        return None
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", str(v)):
        _err(fx, f"`{key}` 要写成 #rrggbb，收到「{v}」；不写就用默认的颜色")
    return str(v)


def _colours(fx, p, most):
    v = p.get("colors")
    if v is None or v == "" or v == []:
        return []
    v = [v] if isinstance(v, str) else list(v)
    if len(v) > most:
        _err(fx, f"`colors` 最多 {most} 个，收到 {len(v)} 个")
    for c in v:
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", str(c)):
            _err(fx, f"`colors` 里每个都要写成 #rrggbb，收到「{c}」")
    return [str(c) for c in v]


def _num(fx, p, key):
    """(the number, the digits as written) of a parameter that may be 2590 or "2,590"."""
    v = p.get(key)
    if v is None or isinstance(v, bool) or not str(v).strip():
        _err(fx, f"缺少 `{key}`：写一个数字，比如 100")
    s = str(v).strip()
    try:
        x = float(s.replace(",", "").replace("，", ""))
    except ValueError:
        _err(fx, f"`{key}`「{s}」不是数字；单位写进 `unit`")
    if not math.isfinite(x) or x < 0:
        _err(fx, f"`{key}`「{s}」要是 0 或更大的数字")
    return x, s


def _hit(X, p, t, d, say, share, lo, hi_back=1.0, most=2.8):
    """the landing, in seconds inside the beat: `cue` ("@词" or seconds), else when the narration says it, else share of the beat."""
    dflt = t + max(lo, min(d * share, most))
    v = p.get("cue") if p.get("cue") is not None else p.get("at")
    if v is None and say:
        try:
            s = X.spoken_at(str(say), t, t + d)
        except Exception:  # noqa: BLE001
            s = None
        if s is not None:
            dflt = s
    land = K.U.when(X, v, t, dflt) - t
    return max(lo, min(land, max(lo, d - hi_back)))


def _label(X, cid, t, p, at=0.25, max_lines=2):
    """the page text above the object: one or two lines, big enough to read on a phone → (html, its bottom edge in px or 0)."""
    text = str(p.get("label") or "").strip()
    if not text:
        return "", 0
    X.css("fx-m8", CSS)
    f = A.frame(X, p)
    big, small = (92, 52) if X.portrait else (64, 38)
    w = min(f["w"], X.W - 128 if X.portrait else X.W * 0.62)
    ft = FT.fit_text(text, w, big * 2.6, big, small, lh=1.18, max_lines=max_lines)
    top = max(f["y0"], 204) + (58 if p.get("line") else 0) if X.portrait else f["y0"] + (22 if p.get("line") else 0)      # below the page header
    lines = "".join(f'<span class="sl">{K.hl_html(X, ln)}</span>' for ln in ft.lines)
    X.tw(f'tl.fromTo("#{cid} .m8-lab .sl", {{clipPath:"inset(0 100% 0 0)", x:-22}}, {{clipPath:"inset(0 -3% 0 0)", x:0, duration:0.55, ease:"power3.out", stagger:0.1, immediateRender:true}}, {t + at:.3f});')
    return f'<div class="m8-lab" style="left:{f["x0"]:.0f}px; top:{top:.0f}px; font-size:{ft.px:.0f}px">{lines}</div>', top + ft.px * 1.18 * len(ft.lines)


def _light_page(X):
    c = re.fullmatch(r"#([0-9a-fA-F]{2})([0-9a-fA-F]{2})([0-9a-fA-F]{2}).*", str(X.S["tokens"].get("bg", "")))
    return bool(c) and sum(int(v, 16) * w for v, w in zip(c.groups(), (0.299, 0.587, 0.114))) > 128


def _page(p):
    """what the page around the picture gets: the label is already on the picture, so not a second time as the footnote."""
    return {k: v for k, v in p.items() if k != "label"}


# ================================================================================================ the five effects
def liquid_metal(X, cid, t, d, p):
    """text (1–4 汉字 / ≤ 6 数字) · tint (#rrggbb，不写 = 银) · label · cue"""
    fx = "liquid_metal"
    text = _word(fx, p)
    tint = _colour(fx, p, "tint")
    hit = _hit(X, p, t, d, text, 0.42, min(1.9, d * 0.6))
    lab, low = _label(X, cid, t, p)
    stage3d.scene(X, cid, t, d, js=_js(fx), cfg={"rows": _rows(X, text), "tint": tint, "top": low}, text=text, cues={"hit": hit}, inner=lab, p=_page(p))
    for i, k in enumerate((0.12, 0.45, 0.8, 1.1)):
        if t + k < t + hit - 1.0:
            X.sfx(t + k, f"pop_{i % 3 + 2}", 0.32)
    X.sfx(t + max(0.0, hit - 1.35), "whoosh_soft", 0.5)
    X.sfx(t + hit, "bell", 0.6, at="hit")


def fur_type(X, cid, t, d, p):
    """text (1–4 汉字 / ≤ 6 数字) · color · color2 · stroke (text 里被抚过的字，不写 = 全部) · label · cue"""
    fx = "fur_type"
    text = _word(fx, p)
    rows = _rows(X, text)
    part = re.sub(r"\s+", "", str(p.get("stroke") or ""))
    a, b = 0, len(text) - 1
    if part:
        if part not in text:
            _err(fx, f"`stroke`「{part}」要是 `text`「{text}」里连续的几个字")
        a = text.index(part)
        b = a + len(part) - 1
    hit = _hit(X, p, t, d, part or text, 0.46, min(1.75, d * 0.6))
    lab, low = _label(X, cid, t, p)
    stage3d.scene(X, cid, t, d, js=_js(fx), cfg={"rows": rows, "first": a, "last": b, "color": _colour(fx, p, "color"), "color2": _colour(fx, p, "color2"), "top": low},
                  text=text, cues={"hit": hit, "stroke": max(0.35, hit - 1.25)}, inner=lab, p=_page(p))
    X.sfx(t + 0.15, "whoosh_soft", 0.4)
    X.sfx(t + max(0.35, hit - 1.2), "brush", 0.55)
    X.sfx(t + hit, "pop", 0.45, at="hit")


def ice_melt(X, cid, t, d, p):
    """from · to (数字，to 小于 from) · unit (% 或 人、元…) · label · cue"""
    fx = "ice_melt"
    a, sa = _num(fx, p, "from")
    b, sb = _num(fx, p, "to")
    if a <= 0 or b >= a * 0.98:
        _err(fx, f"冰只会变少：`to`（{sb}）要小于 `from`（{sa}），至少少 2%")
    unit = re.sub(r"\s+", "", str(p.get("unit") or ""))
    if len(unit) > 4:
        _err(fx, f"`unit`「{unit}」太长：最多 4 个字，把其余的话放进 `label`")
    solid = re.sub(r"[,，]", "", sa) + (unit if unit in ("%", "％") else "")      # no commas in the ice: they would hang below the line it stands on
    if len(solid) > 6:
        _err(fx, f"冰里的数字「{solid}」太长：最多 6 个字符，大数换单位，比如 from 120、unit 万")
    tail = "" if unit in ("%", "％") or not unit else " " + unit
    whole = [sa + (tail or unit), sb + (tail or unit)]
    hit = _hit(X, p, t, d, sb, 0.5, min(2.0, d * 0.62), 1.3, 3.0)
    lab, low = _label(X, cid, t, p)
    cfg = {"text": solid, "ratio": b / a, "fromText": whole[0], "toText": whole[1], "num": sb + ("" if tail else unit), "unit": tail.strip(), "top": low}
    stage3d.scene(X, cid, t, d, js=_js(fx), cfg=cfg, text=solid + sb + unit, cues={"hit": hit}, inner=lab, p=_page(p))
    for i, k in enumerate((0.9, 1.45, 1.9)):
        if k < hit - 0.3:
            X.sfx(t + k, f"pop_{i % 3 + 2}", 0.25)
    X.sfx(t + hit, "pop", 0.6, at="hit")
    X.sfx(t + hit + 0.05, "whoosh_soft", 0.45)


SURFACES = ("brick", "tile", "concrete")


def neon_tube(X, cid, t, d, p):
    """text (1–4 汉字 / ≤ 6 字母数字) · sub (≤ 10 字) · colors [灯管, 小字] · surface (brick tile concrete) · label · cue"""
    fx = "neon_tube"
    colors = _colours(fx, p, 2)
    text = _word(fx, p)
    sub = re.sub(r"\s+", " ", str(p.get("sub") or "")).strip()
    if len(sub) > 10:
        _err(fx, f"`sub`「{sub}」太长：最多 10 个字")
    surface = str(p.get("surface") or "brick")
    if surface not in SURFACES:
        _err(fx, f"`surface` 只能是 {' '.join(SURFACES)}，收到「{surface}」")
    if not p.get("theme") and _light_page(X):      # a neon sign needs the night: on a light style the beat stands on the dark page, the gas keeps the style's accent
        p = {**p, "theme": "ink"}
        colors = colors or [str(X.S["tokens"]["accent"])]
    hit = _hit(X, p, t, d, text, 0.42, min(1.75, d * 0.6))
    lab, low = _label(X, cid, t, p)
    stage3d.scene(X, cid, t, d, js=_js(fx), cfg={"rows": _rows(X, text), "sub": sub, "colors": colors, "surface": surface, "top": low},
                  text=text + sub.replace(" ", ""), cues={"hit": hit}, inner=lab, p=_page(p))
    if hit > 1.5:
        X.sfx(t + hit - 1.45, "tick", 0.35)
    if hit > 0.8:
        X.sfx(t + hit - 0.72, "glitch", 0.3)
    X.sfx(t + hit, "glitch_2", 0.5, at="hit")
    X.sfx(t + hit + 0.02, "bell", 0.3)


def brick_type(X, cid, t, d, p):
    """text (1–4 汉字 / ≤ 6 数字) · unit_value (每块代表多少，text 要是数字) · unit · colors (每个字一个) · label · cue"""
    fx = "brick_type"
    text = _word(fx, p)
    bricks, note = 0, ""
    per = p.get("unit_value")
    if per is not None and per != "":
        value, shown = _num(fx, {"text": re.sub(r"[%％]$", "", text)}, "text")
        n, ps = _num(fx, p, "unit_value")
        k = value / n if n else 0
        low, top = 16 * len(text), min(900, 260 * len(text))
        if n <= 0 or abs(k - round(k)) > 1e-6:
            _err(fx, f"`text`（{shown}）要能被 `unit_value`（{ps}）整除，这样每一块才是真的")
        if not low <= round(k) <= top:
            _err(fx, f"{shown} ÷ {ps} = {round(k)} 块，这几个字要用 {low}–{top} 块拼：把 `unit_value` 改到 {value / top:.4g}–{value / low:.4g} 之间")
        bricks = round(k)
        unit = str(p.get("unit") or "").strip()
        note = f"1 块 = {ps}{' ' + unit if unit else ''} · 共 {bricks} 块"
    hit = _hit(X, p, t, d, text, 0.46, min(2.0, d * 0.62))
    lab, low = _label(X, cid, t, p)
    stage3d.scene(X, cid, t, d, js=_js(fx), cfg={"rows": _rows(X, text), "colors": _colours(fx, p, 6), "bricks": bricks, "note": note, "top": low},
                  text=text, cues={"hit": hit}, inner=lab, p=_page(p))
    end = hit - 0.62      # clicks that come closer and closer, as the bricks do
    for i in range(12):
        s = end * math.log(1 + (i + 0.5) / 12 * (math.exp(2.6) - 1)) / 2.6
        X.sfx(t + max(0.0, s), f"tap_{i % 3 + 1}" if i % 2 else f"click_{i % 3 + 2}", 0.26 + 0.012 * i)
    X.sfx(t + hit, "hit", 0.6, at="hit")


FX = {"liquid_metal": liquid_metal, "fur_type": fur_type, "ice_melt": ice_melt, "neon_tube": neon_tube, "brick_type": brick_type}
