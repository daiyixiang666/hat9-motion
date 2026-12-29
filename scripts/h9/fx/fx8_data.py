"""fx8 data · figures as real matter (engine: h9/stage3d.py, scenes: runtime/fx8_data.js, guide: references/stage3d.md).

liquid_tubes   2–5 measuring cylinders of the same bore fill at the same flow; height of the liquid = value, the largest stops last
data_terrain   a time series is the crest of a mountain range; the camera flies along it and then shows the whole line
night_city     3–60 values stand as towers in a city at night: same plan for all, height = value, so many units per floor;
               the camera starts between them on the wet street and cranes up to the asked one, which lights floor by floor
globe_flow     a globe of studs on land; great-circle arcs carry the values (thickness = value), the asked one lands on the word
real_volume    a mass or a volume piled up in metres beside a person, a car, a court, a house
core_sample    shares as the layers of a drill core, thickness = share; the asked layer slides out
million_dots   one ball is one of (or `per` of) the thing that is counted; the camera pulls back from the first to the last
               one, the counter shows how many are in the picture, then the crowd parts into its shares

Everything that stands for a value (heights, floors, counts, volumes, distances) is computed here from the numbers given and
never adjusted for looks; every effect prints the scale it used on the page.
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
from h9 import aefx
from h9 import fit as FT
from h9 import stage3d

# pictures that fill the whole frame: header, footer and caption of the page get the light-on-photo treatment
FULL = ("night_city", "data_terrain", "real_volume")
aefx.PHOTO.update(FULL)

RUNTIME = pathlib.Path(__file__).resolve().parents[3] / "runtime" / "fx8_data.js"

CSS = r"""
.d8-lab { position:absolute; font-family:var(--f-display); font-weight:900; line-height:1.18; color:var(--fg); white-space:nowrap; }
.d8-lab .sl { display:block; }
.d8-lab .d8-sc { display:block; font-family:var(--f-body); font-weight:600; line-height:1.3; margin-top:.35em; opacity:.82; }
"""


# ------------------------------------------------------------------------------------------------ shared small parts
def _err(fx, msg):
    raise SystemExit(f"{fx}：{msg}")


def _js(name):
    """the scene `name` of runtime/fx8_data.js with the shared helpers in front."""
    src = RUNTIME.read_text(encoding="utf-8")
    out = []
    for part in ("common", name):
        m = re.search(rf"^//#scene {part}\n(.*?)^//#end$", src, re.S | re.M)
        if not m:
            raise SystemExit(f"runtime/fx8_data.js: scene {part} is missing")
        out.append(m.group(1))
    return "".join(out)


def _num(fx, v, what):
    if isinstance(v, bool) or v is None or v == "":
        _err(fx, f"{what} 要是一个数字")
    if isinstance(v, str):
        try:
            v = float(v.replace(",", "").replace("%", "").strip())
        except ValueError:
            _err(fx, f"{what} 要是一个数字，现在是「{v}」（单位写进 `unit`，要显示的写法写进 `show`）")
    v = float(v)
    if not math.isfinite(v):
        _err(fx, f"{what} 要是一个数字")
    return v


def _items(fx, p, key, lo, hi, positive=True):
    """[{label, value, show, …}] from dicts, [label, value] pairs or {label: value}."""
    raw = p.get(key)
    if isinstance(raw, dict):
        raw = [[k, v] for k, v in raw.items()]
    if not isinstance(raw, (list, tuple)) or not raw:
        _err(fx, f"缺少 `{key}`：{lo}–{hi} 项，每项写 {{\"label\": \"名字\", \"value\": 数字}} 或 [\"名字\", 数字]")
    out = []
    for i, it in enumerate(raw):
        if isinstance(it, dict):
            row = dict(it)
        elif isinstance(it, (list, tuple)) and len(it) >= 2:
            row = {"label": it[0], "value": it[1]}
        elif isinstance(it, (int, float)):
            row = {"label": "", "value": it}
        else:
            _err(fx, f"`{key}` 第 {i + 1} 项写成 {{\"label\": \"名字\", \"value\": 数字}} 或 [\"名字\", 数字]")
        row["label"] = str(row.get("label") or row.get("name") or "").strip()
        row["value"] = _num(fx, row.get("value"), f"`{key}` 第 {i + 1} 项「{row['label']}」的 value")
        if positive and row["value"] <= 0:
            _err(fx, f"`{key}` 第 {i + 1} 项「{row['label']}」是 {row['value']:g}：这里只能画大于 0 的数")
        out.append(row)
    if not lo <= len(out) <= hi:
        _err(fx, f"`{key}` 要 {lo}–{hi} 项，现在有 {len(out)} 项")
    return out


def _short(v, dec=None):
    """a number as people say it: 145846.76 → 14.58 万, 140828 → 14.08 万, 3031.9 → 3,032."""
    a = abs(v)
    for k, s in ((1e12, "万亿"), (1e8, "亿"), (1e4, "万")):
        if a >= k:
            x = v / k
            d = 0 if abs(x) >= 1000 else 1 if abs(x) >= 100 else 2
            t = f"{x:,.{d if dec is None else dec}f}"
            return (t.rstrip("0").rstrip(".") if "." in t else t) + " " + s
    d = 0 if a >= 100 or abs(v - round(v)) < 1e-9 else 1 if a >= 10 else 2
    t = f"{v:,.{d if dec is None else dec}f}"
    return t.rstrip("0").rstrip(".") if "." in t else t


def _show(v, unit):
    """value + unit without 万万亿: 145846.76, 亿元 → 14.58 万亿元; 140828, 万人 → 14.08 亿人."""
    m = re.match(r"^(万亿|亿|万)(.*)$", unit or "")
    if m:
        return _short(v * {"万": 1e4, "亿": 1e8, "万亿": 1e12}[m.group(1)]) + m.group(2)
    s = _short(v)
    if unit in ("%", "％", "°"):
        return s + unit
    return s + (unit if re.search(r"[万亿]$", s) else " " + unit) if unit else s


def _nice(x):
    """the next round number at or above x: 1, 2, 2.5, 5 × 10^k."""
    if x <= 0:
        return 1.0
    m = 10 ** math.floor(math.log10(x))
    for k in (1, 2, 2.5, 5, 10):
        if k * m >= x * (1 - 1e-9):
            return k * m
    return 10 * m


def _hit(X, p, t, d, say, share, lo, hi_back=1.2, cap=4.0):
    """the landing, in seconds inside the beat: `cue` ("@词" or seconds), else when the narration says it, else share of the beat."""
    dflt = t + max(lo, min(d * share, cap))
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


def _label(X, cid, t, p, scale="", at=0.2, color=None, shade=None, big=None, wide=None, x=None):
    """the page text at the top: `label` (≤ 2 lines) and under it the scale the picture is drawn to → html."""
    text = str(p.get("label") or p.get("title") or "").strip()
    if not text and not scale:
        return ""
    X.css("fx-d8", CSS)
    f = A.frame(X, p)
    hi, lo, sc = (88, 54, 46) if X.portrait else (58, 36, 34)
    if big:
        hi = big
    w = min(f["w"], X.W - 128 if X.portrait else X.W * 0.5, wide or 9999)
    lines, px = "", hi
    if text:
        ft = FT.fit_text(text, w, hi * 2.6, hi, lo, lh=1.18, max_lines=2)
        px = ft.px
        lines = "".join(f'<span class="sl">{K.hl_html(X, ln)}</span>' for ln in ft.lines)
    if scale:
        sf = FT.fit_text(scale, w, sc * 1.4, sc, 28, lh=1.3, max_lines=1)
        lines += f'<span class="sl d8-sc" style="font-size:{sf.px:.0f}px">{sf.lines[0]}</span>'
    top = max(f["y0"], 204) if X.portrait else f["y0"]
    st = f"left:{x or f['x0']:.0f}px; top:{top:.0f}px; font-size:{px:.0f}px"
    if color:
        st += f"; color:{color}"
    if shade:
        st += f"; text-shadow:0 0 .5em {shade}, 0 0 .12em {shade}"
    X.tw(f'tl.fromTo("#{cid} .d8-lab .sl", {{clipPath:"inset(0 100% -20% -10%)", x:-22}}, {{clipPath:"inset(-20% -10% -20% -10%)", x:0, duration:0.55, ease:"power3.out", stagger:0.12, immediateRender:true}}, {t + at:.3f});')
    return f'<div class="d8-lab" style="{st}">{lines}</div>'


def _page(X, cid, p):
    """what the page around the picture gets: the label is set by the effect at the top, so for the page it is the title (in
    9:16 the channel row then moves to the foot), and the page does not print it a second time in the footer."""
    if p.get("fx") in FULL:      # these draw their own shade under their text; the page's one would lie above it
        X.css(f"d8-sc-{cid}", f"#root #{cid}c.ctx .scrim {{ display:none; }}")
        if not p.get("theme_over_photo"):      # light styles: the frame's rule for 3D pages would print the source in the style's dark text colour
            shade = "0 0 3px rgba(0,0,0,.8), 0 0 10px rgba(0,0,0,.65)"
            X.css(f"d8-ft-{cid}", f"#root #{cid}c.ctx .ft {{ color:#fff; opacity:1; text-shadow:{shade}; }}")
    text = str(p.get("label") or p.get("title") or "").strip()
    return {**p, "title": text, "label": ""} if text else p


def _under(X, p, text, scale="", big=None, gap=14, wide=None):
    """y where the picture's own text may start: below the title (1 or 2 lines) and the scale line that _label sets."""
    f = A.frame(X, {**p, "label": text})
    hi, lo, sc = (88, 54, 46) if X.portrait else (58, 36, 34)
    hi = big or hi
    w = min(f["w"], X.W - 128 if X.portrait else X.W * 0.5, wide or 9999)
    y = max(f["y0"], 204) if X.portrait else f["y0"]
    if text:
        ft = FT.fit_text(text, w, hi * 2.6, hi, lo, lh=1.18, max_lines=2)
        y += ft.px * 1.18 * len(ft.lines)
    if scale:
        px = FT.fit_text(scale, w, sc * 1.4, sc, 28, lh=1.3, max_lines=1).px
        y += px * 1.65
    return y + (gap if text or scale else 0)


def _focus(fx, p, items, dflt):
    v = p.get("focus")
    if v is None or v == "":
        return dflt
    if isinstance(v, int) and not isinstance(v, bool):
        if 0 <= v < len(items):
            return v
        _err(fx, f"`focus` 是 {v}，要在 0–{len(items) - 1} 之间，或写名字")
    for i, it in enumerate(items):
        if it["label"] == str(v).strip():
            return i
    _err(fx, f"`focus`「{v}」不在 items 里：{'、'.join(it['label'] for it in items[:12])}")


# ================================================================================================ night_city
def night_city(X, cid, t, d, p):
    """items (8–60 [名字, 数值]) · unit · focus · label · per_floor · cue"""
    fx = "night_city"
    items = _items(fx, p, "items", 3, 60)
    unit = str(p.get("unit") or "")
    top = max(range(len(items)), key=lambda i: items[i]["value"])
    foc = _focus(fx, p, items, top)
    vmax = items[top]["value"]
    per = _num(fx, p["per_floor"], "`per_floor`") if p.get("per_floor") not in (None, "") else _nice(vmax / 170)
    if per <= 0 or not 12 <= vmax / per <= 220:
        _err(fx, f"`per_floor` {per:g} 会让最高的楼有 {vmax / max(per, 1e-12):.0f} 层，要在 12–220 层之间，建议 {_nice(vmax / 170):g}")
    if d < 4:
        _err(fx, f"这一拍只有 {d:.1f} 秒，镜头从街面升到楼顶至少要 4 秒")
    HTOP = 9.4      # world height of the tallest value; a floor is that height / number of floors, the same for every tower
    fh = HTOP / (vmax / per)
    hit = _hit(X, p, t, d, p.get("say") or items[foc]["label"], 0.52, 2.4, 1.6, 4.4)
    order = sorted(range(len(items)), key=lambda i: -items[i]["value"])
    more = [i for i in order if i != foc and items[i]["label"]][:14]
    towers = [{"h": it["value"] / per, "label": it["label"], "show": str(it.get("show") or _show(it["value"], unit)), "focus": i == foc, "tag": i in more} for i, it in enumerate(items)]
    if p.get("focus_show"):
        towers[foc]["show"] = str(p["focus_show"])
    scale = f"1 层楼 = {_show(per, unit)}"
    lab = str(p.get("label") or p.get("title") or "").strip()
    wide = None if X.portrait else 640
    stage3d.scene(X, cid, t, d, js=_js("night_city"), cfg={"towers": towers, "floor": fh, "top": HTOP, "tb": _under(X, p, lab, scale, None, 8, wide), "tr": 96 + 640}, cues={"hit": hit}, transparent=False,
                  inner=_label(X, cid, t, p, scale, 0.15, color="#fff", shade="rgba(4,6,14,.7)", wide=wide), p=_page(X, cid, p))
    X.sfx(t + 0.05, "whoosh_soft", 0.4)
    for k in range(5):
        X.sfx(t + hit - 1.25 + k * 0.24, f"tap_{k % 3 + 1}", 0.22 + 0.05 * k)
    X.sfx(t + hit, "bell", 0.6, at="hit")


# ================================================================================================ million_dots
def million_dots(X, cid, t, d, p):
    """total · unit · per · groups (2–4 [名字, 数值]) · focus · label · cue · split"""
    fx = "million_dots"
    if p.get("total") in (None, ""):
        _err(fx, "缺少 `total`：要数的总数，例如 140828（单位写进 `unit`，例如「万人」）")
    total = _num(fx, p["total"], "`total`")
    unit = str(p.get("unit") or "")
    per = _num(fx, p["per"], "`per`") if p.get("per") not in (None, "") else (1.0 if 300 <= total <= 150000 else _nice(total / 150000))
    n = int(round(total / per)) if per > 0 else 0
    if not 300 <= n <= 1000000:
        _err(fx, f"`total` {total:g} ÷ `per` {per:g} = {n:,} 个点，要在 300–1,000,000 之间" + ("；数太少时用 coin_pile 或 seat_swarm" if total < 300 else f"，建议 per = {_nice(total / 150000):g}"))
    groups, foc = [], -1
    if p.get("groups"):
        groups = _items(fx, p, "groups", 2, 4)
        s = sum(g["value"] for g in groups)
        if abs(s - total) > total * 0.006:
            if s < total * 0.994 and len(groups) < 4:
                groups.append({"label": str(p.get("rest") or "其余"), "value": total - s})
                s = total
            else:
                _err(fx, f"`groups` 加起来是 {s:g}，和 `total` {total:g} 对不上")
        foc = _focus(fx, p, groups, 0)
        raw = [g["value"] / s * n for g in groups]
        cnt = [int(v) for v in raw]
        for i in sorted(range(len(raw)), key=lambda i: cnt[i] - raw[i])[: n - sum(cnt)]:
            cnt[i] += 1
        if min(cnt) < 1:
            _err(fx, "有一组连一个点都不到，把 `per` 调小或去掉这一组")
    if d < (6.5 if groups else 4):
        _err(fx, f"这一拍只有 {d:.1f} 秒，{'带 groups 至少要 6.5 秒' if groups else '至少要 4 秒'}")
    hit = _hit(X, p, t, d, None, 0.42 if groups else 0.62, 2.2, 3.4 if groups else 1.3, 4.2)
    split = None
    if groups:
        split = K.U.when(X, p.get("split"), t, t + hit + 0.9) - t
        split = max(hit + 0.3, min(split, d - 2.6))
    f = A.frame(X, p)
    y0 = max(f["y0"], 204) if X.portrait else f["y0"]
    lab = str(p.get("label") or p.get("title") or "").strip()
    html = ""
    if lab:
        html = _label(X, cid, t, {**p, "label": lab}, "", 0.1, big=60 if X.portrait else 44)
        y0 = _under(X, p, lab, "", 60 if X.portrait else 44, 10)
    share = [f"{g['value'] / total * 100:.1f}".rstrip("0").rstrip(".") + "%" for g in groups]
    one = _show(per, unit) if unit else f"{per:g}"
    cfg = {"n": n, "nText": f"{n:,}", "firstLine": f"个点 = {one}", "unitLine": f"个点 · 1 个点 = {one}", "x0": f["x0"], "y0": y0,
           "groups": [{"n": cnt[i], "label": g["label"], "share": str(g.get("show") or share[i]), "show": _show(g["value"], unit) if unit else "", "focus": i == foc, "hole": 1.0 if g["value"] / total > 0.12 else 0.92} for i, g in enumerate(groups)]}
    stage3d.scene(X, cid, t, d, js=_js("million_dots"), cfg=cfg, cues={"hit": hit, "split": split}, transparent=False, inner=html, p=_page(X, cid, p))
    X.sfx(t + 0.05, "tap_1", 0.5)
    X.sfx(t + 0.35, "whoosh_soft", 0.45)
    X.sfx(t + hit, "bell", 0.55, at="hit")
    if groups:
        X.sfx(t + split + 0.1, "whoosh_soft", 0.5)
        X.sfx(t + split + 1.55, "tap_2", 0.6, at="hit")


# ================================================================================================ core_sample
CORE_KINDS = {"sand": "砂岩 沙 sandstone", "coal": "煤 煤炭", "basalt": "玄武岩", "marble": "大理石", "granite": "花岗岩", "malachite": "孔雀石", "lapis": "青金石", "clay": "黏土 红土 泥土",
              "salt": "盐 岩盐", "wood": "木 木头", "concrete": "水泥 混凝土", "copper": "铜", "gold": "金 黄金", "steel": "钢 铁", "ice": "冰", "glass": "玻璃"}


def _kind(fx, name):
    n = str(name).strip().lower()
    for k, words in CORE_KINDS.items():
        if n == k or n in words.split():
            return k
    _err(fx, f"不认识的 material「{name}」，可以写：{'、'.join(w.split()[0] for w in CORE_KINDS.values())}")


def core_sample(X, cid, t, d, p):
    """items (3–7 [名字, 数值, 材质?]) · focus · label · cue"""
    fx = "core_sample"
    raw = p.get("items")
    if isinstance(raw, (list, tuple)):
        raw = [{"label": r[0], "value": r[1], "material": r[2]} if isinstance(r, (list, tuple)) and len(r) > 2 else r for r in raw]
    items = _items(fx, {**p, "items": raw}, "items", 2, 7)
    s = sum(it["value"] for it in items)
    if p.get("total") not in (None, ""):
        tot = _num(fx, p["total"], "`total`")
        if s > tot * 1.006:
            _err(fx, f"`items` 加起来是 {s:g}，比 `total` {tot:g} 还多")
        if s < tot * 0.994 and len(items) < 7:
            items.append({"label": str(p.get("rest") or "其余"), "value": tot - s})
            s = tot
    foc = _focus(fx, p, items, max(range(len(items)), key=lambda i: items[i]["value"]))
    small = min(items, key=lambda it: it["value"])
    if small["value"] / s < 0.008:
        _err(fx, f"「{small['label']}」只占 {small['value'] / s * 100:.2f}%，这么薄的一层看不见，和别的合并成「其余」")
    if d < 4:
        _err(fx, f"这一拍只有 {d:.1f} 秒，钻出岩芯至少要 4 秒")
    pool = iter(["sand", "basalt", "marble", "malachite", "granite", "lapis", "salt", "clay"])
    used = {_kind(fx, it["material"]) for it in items if it.get("material")}
    layers = []
    for i, it in enumerate(items):
        if it.get("material"):
            k = _kind(fx, it["material"])
        elif i == foc and "copper" not in used:
            k = "copper"
        else:
            k = next(q for q in pool if q not in used)
        used.add(k)
        pc = it["value"] / s * 100
        layers.append({"label": it["label"], "share": it["value"] / s, "show": str(it.get("show") or f"{pc:.1f}".rstrip("0").rstrip(".") + "%"), "kind": k, "focus": i == foc})
    # the list may be stacked from either end: the end is chosen that leaves the slab of the asked layer and all names the most room
    def tall(rows):
        k = next(i for i, q in enumerate(rows) if q["focus"])
        dn, below, above = len(rows) - 1 - k, sum(q["share"] for q in rows[k + 1:]), sum(q["share"] for q in rows[:k])
        if not X.portrait:
            return 922 if below >= above else 921
        h = 922 if not dn else min(922, (484 - (dn - 1) * 58) / max(0.05, 1 - below))
        return h if not k or above * h + 30 > (k - 1) * 58 else h * 0.8
    if tall(layers[::-1]) > tall(layers) + 0.5:
        layers.reverse()
    hit = _hit(X, p, t, d, items[foc]["label"], 0.6, 2.7, 1.3, 4.2)
    stage3d.scene(X, cid, t, d, js=_js("core_sample"), cfg={"layers": layers, "tall": max(520, tall(layers)), "y0": _under(X, p, str(p.get("label") or p.get("title") or "").strip(), "", 76, 8) if X.portrait else 0}, cues={"hit": hit}, inner=_label(X, cid, t, p, "" if X.portrait else "每层厚度 = 占比", 0.15, big=76 if X.portrait else None, x=None if X.portrait else 340), p=_page(X, cid, p))
    X.sfx(t + 0.02, "whoosh_deep", 0.4)
    X.sfx(t + hit - 0.95, "hit_2", 0.35)
    X.sfx(t + hit - 0.34, "whoosh_soft", 0.45)
    X.sfx(t + hit, "slam", 0.6, at="hit")


# ================================================================================================ real_volume
# name → (words, density in t/m³, shape). Grain is bulk density (with the air between the grains) and lies as a heap at 30°.
VOL_KINDS = {"gold": ("黄金 金", 19.3, "cube"), "steel": ("钢 钢铁 铁", 7.85, "cube"), "copper": ("铜", 8.96, "cube"), "aluminium": ("铝 aluminum", 2.70, "cube"), "concrete": ("水泥 混凝土", 2.4, "cube"),
             "wood": ("木 木头 木材", 0.6, "cube"), "water": ("水", 1.0, "cube"), "grain": ("粮食 小麦 稻谷 玉米", 0.75, "heap"), "other": ("其他", None, "cube")}
REPOSE = math.radians(30)


def _m(v):
    """a length in words: 0.37 → 37 厘米, 22.65 → 22.6 米 (rounded down is never used: 1 decimal)."""
    if v < 1:
        return f"{v * 100:.0f}", "厘米"
    if v < 1000:
        return (f"{v:.1f}" if v < 100 else f"{v:.0f}"), "米"
    return f"{v / 1000:.2f}", "公里"


def _tidy(v):
    """a quantity in a sentence, with its blank: 11616.6 → '11,617 ', 224200 → '224,200 ', 1.2e9 → '12 亿'."""
    if v >= 1e6:
        return _short(v)
    if v >= 100 or abs(v - round(v)) < 1e-9:
        return f"{v:,.0f} "
    return (f"{v:.1f}" if v >= 10 else f"{v:.2f}" if v >= 1 else f"{v:.3g}") + " "


def real_volume(X, cid, t, d, p):
    """mass_t | volume_m3 | count + unit_m3 (or unit_size [x,y,z] in m) · material · density · label · cue"""
    fx = "real_volume"
    name = str(p.get("material") or "other").strip()
    kind = next((k for k, v in VOL_KINDS.items() if name.lower() == k or name in v[0].split()), None)
    if kind is None:
        if p.get("density") in (None, "") and p.get("mass_t") not in (None, ""):
            _err(fx, f"不认识的 material「{name}」：可以写 {'、'.join(v[0].split()[0] for v in VOL_KINDS.values())}，或自己给 `density`（吨/立方米）")
        kind = "other"
    rho = _num(fx, p["density"], "`density`") if p.get("density") not in (None, "") else VOL_KINDS[kind][1]
    word = name if name != "other" else ""
    given = [k for k in ("mass_t", "volume_m3", "count") if p.get(k) not in (None, "")]
    if len(given) != 1:
        _err(fx, "只写一个：`mass_t`（吨）、`volume_m3`（立方米）或 `count`（件数，再加 `unit_m3` 或 `unit_size` [长,宽,高] 米）" + (f"，现在写了 {'、'.join(given)}" if given else ""))
    lines = []
    if given[0] == "mass_t":
        mass = _num(fx, p["mass_t"], "`mass_t`")
        if not rho or rho <= 0:
            _err(fx, "知道重量还要知道密度：写 `material`（黄金、钢、水泥…）或 `density`（吨/立方米）")
        vol = mass / rho
        lines.append(f"{word} {_tidy(mass)}吨 ÷ {rho:g} 吨/m³ = {_tidy(vol)}m³".strip())
    elif given[0] == "volume_m3":
        vol = _num(fx, p["volume_m3"], "`volume_m3`")
        lines.append(f"{word} {_tidy(vol)}m³".strip() + (f"，约 {_tidy(vol * rho)}吨" if rho else ""))
    else:
        n = _num(fx, p["count"], "`count`")
        if p.get("unit_size"):
            dims = [_num(fx, v, "`unit_size`") for v in p["unit_size"]]
            one = math.prod(dims)
            what = " × ".join(f"{v:g}" for v in dims) + " 米"
        elif p.get("unit_m3") not in (None, ""):
            one = _num(fx, p["unit_m3"], "`unit_m3`")
            what = f"{one:g} m³"
        else:
            _err(fx, "`count` 要配 `unit_m3`（一件多少立方米）或 `unit_size` [长,宽,高]（米）")
        vol = n * one
        lines.append(f"{_tidy(n)}件，每件 {what}，共 {_tidy(vol)}m³")
    if not 1e-3 <= vol <= 6.4e7:
        _err(fx, f"体积是 {vol:g} 立方米，要在 0.001 到 6400 万之间，再大再小就没有东西能比了")
    shape = str(p.get("shape") or VOL_KINDS[kind][2])
    if shape not in ("cube", "heap"):
        _err(fx, "`shape` 写 cube（正方体）或 heap（堆成圆锥，坡度 30°）")
    if shape == "heap":
        r = (3 * vol / math.pi / math.tan(REPOSE)) ** (1 / 3)
        edge, h, w = 2 * r, r * math.tan(REPOSE), 2 * r
        hero = ("堆起来高", *_m(h))
        lines.append(f"底面直径 {' '.join(_m(2 * r))}，坡度 30°")
        kind = "grain"
    else:
        r, edge = 0.0, vol ** (1 / 3)
        h = w = edge
        hero = ("堆成一个正方体，边长", *_m(edge))
        if kind != "water":
            lines.append(f"图中 600 块，每块 {_tidy(vol / 600)}m³" if vol / 600 >= 0.1 else f"图中 600 块，每块 {_tidy(vol / 600 * 1000)}升")
    # references: always a person; larger bodies get a car, a court, ten-storey houses. Distances in metres, camera looks along −z.
    por, half = X.portrait, w * (0.70 if shape == "cube" else 0.5)
    refs = {"people": [], "labels": [], "span": h if shape == "cube" else max(h, w * (0.56 if por else 0.48))}
    if h < 3.2:
        x = -(w * 0.68 + 0.42)
        refs["people"], refs["plain"] = [[x, 0.15, 28, 0]], True
        refs["span"] = max(h, 1.70 * 1.02)
        refs["labels"].append({"text": "人 1.70 米", "at": [x, 0.0, 0.5], "dy": 0.035})
    else:
        z0 = half + max(1.2, h * 0.10)
        refs["people"] = [[-w * 0.16, z0, 160, 0.9], [-w * 0.16 - 1.9, z0 + 1.3, 40, 0]]
        if h > 12:
            refs["people"] += [[w * 0.30, z0 + 2.2, 200, 0.8]]
        refs["labels"].append({"text": "人 1.70 米", "at": [-w * 0.16, 1.75, z0], "dy": -0.034})
        if h < 16:
            refs["cars"], refs["span"] = [[w * 0.30 + 0.5, z0 + 1.0, 24, "#d8dade", 0]], max(refs["span"], 5.6)
            refs["labels"].append({"text": "汽车 4.6 米", "at": [w * 0.30 + 0.5, 1.5, z0 + 1.0], "dy": -0.034} if por else {"text": "汽车 4.6 米", "at": [w * 0.30 + 0.5, 0.0, z0 + 2.0], "dy": 0.03})
        if por and 9 < h <= 38:      # 9:16: beside the body, on the side the light comes from
            refs["court"] = [-(half + 3.5 + 9.5), 2.0, 78]
            refs["labels"].append({"text": "篮球场 28 × 15 米", "at": [-(half + 3.5 + 9.5), 0.0, 20.0], "dy": 0.0195})
        elif not por and 9 < h <= 60:
            refs["court"] = [1.5, z0 + 12.0]
            refs["labels"].append({"text": "篮球场 28 × 15 米", "at": [9.0, 0.0, z0 + 21.4], "dy": 0.019})
        if por and 9 < h <= 60:      # in 16:9 the road would lie below the picture
            rz = z0 + (55 if h <= 38 else 30)
            refs["road"], refs["cars"] = rz, [[8.0, rz - 2.1, 180, "#a3231c", 4.0], [-9.0, rz + 2.1, 0, "#d9dbdf", 5.0]] + refs.get("cars", [])
        if h > 38:
            refs["buildings"] = [[half + 15, 4.0, -14]] + ([[-(half + 20), -6.0, 12]] if h > 90 else [])
            refs["labels"].append({"text": "10 层楼 30 米", "at": [half + 13, 30, 4.0], "dy": -0.03, "dx": -0.05 if por else 0})
    if d < 4:
        _err(fx, f"这一拍只有 {d:.1f} 秒，堆完再拉远至少要 4 秒")
    hit = _hit(X, p, t, d, p.get("say"), 0.56, 2.6, 1.5, 4.0)
    f = A.frame(X, p)
    lab = str(p.get("label") or p.get("title") or "").strip()
    y0 = _under(X, p, lab, "", 76 if por else 52, 8)
    cfg = {"edge": edge, "height": h, "radius": r, "shape": shape, "kind": kind, "hero": hero, "lines": lines, "refs": refs, "x0": f["x0"], "y0": y0}
    stage3d.scene(X, cid, t, d, js=_js("real_volume"), cfg=cfg, cues={"hit": hit}, transparent=False,
                  inner=_label(X, cid, t, {**p, "label": lab}, "", 0.1, color="#fff", shade="rgba(8,10,22,.6)", big=76 if por else 52) if lab else "", p=_page(X, cid, p))
    X.sfx(t + 0.02, "whoosh_deep", 0.4)
    if shape == "cube" and kind != "water":
        for k in range(6):
            X.sfx(t + 0.25 + (hit - 0.8) * k / 6, f"hit_{k % 4 + 1}" if k % 4 else "hit", 0.22 + 0.03 * k)
    X.sfx(t + hit, "boom" if shape == "cube" else "slam", 0.6, at="hit")


# ================================================================================================ globe_flow
LAND = pathlib.Path(__file__).with_name("data") / "land-50m.topo.json"
FIB = 64000
_LAND = {}
# country points (lon, lat) as listed on https://developers.google.com/public-data/docs/canonical/countries_csv (read 2026-12-27);
# they only say where an arc starts or ends, any other place is given as [lon, lat]
PLACES = {"中国": (104.195397, 35.86166), "美国": (-95.712891, 37.09024), "日本": (138.252924, 36.204824), "韩国": (127.766922, 35.907757), "俄罗斯": (105.318756, 61.52401), "巴西": (-51.92528, -14.235004),
          "印度": (78.96288, 20.593684), "南非": (22.937506, -30.559482), "德国": (10.451526, 51.165691), "法国": (2.213749, 46.227638), "英国": (-3.435973, 55.378051), "意大利": (12.56738, 41.87194),
          "西班牙": (-3.74922, 40.463667), "荷兰": (5.291266, 52.132633), "波兰": (19.145136, 51.919438), "瑞典": (18.643501, 60.128161), "挪威": (8.468946, 60.472024), "乌克兰": (31.16558, 48.379433),
          "土耳其": (35.243322, 38.963745), "伊朗": (53.688046, 32.427908), "沙特": (45.079162, 23.885942), "沙特阿拉伯": (45.079162, 23.885942), "阿联酋": (53.847818, 23.424076), "埃及": (30.802498, 26.820553),
          "尼日利亚": (8.675277, 9.081999), "肯尼亚": (37.906193, -0.023559), "埃塞俄比亚": (40.489673, 9.145), "巴基斯坦": (69.345116, 30.375321), "孟加拉国": (90.356331, 23.684994), "哈萨克斯坦": (66.923684, 48.019573),
          "新加坡": (103.819836, 1.352083), "马来西亚": (101.975766, 4.210484), "泰国": (100.992541, 15.870032), "越南": (108.277199, 14.058324), "菲律宾": (121.774017, 12.879721), "印度尼西亚": (113.921327, -0.789275),
          "印尼": (113.921327, -0.789275), "澳大利亚": (133.775136, -25.274398), "新西兰": (174.885971, -40.900557), "加拿大": (-106.346771, 56.130366), "墨西哥": (-102.552784, 23.634501), "阿根廷": (-63.616672, -38.416097),
          "智利": (-71.542969, -35.675147), "秘鲁": (-75.015152, -9.189967), "哥伦比亚": (-74.297333, 4.570868)}


def _land_bits():
    """one bit for each of FIB evenly spread points on the sphere: 1 = on land (even-odd over the land outlines, row by row)."""
    if "b64" in _LAND:
        return _LAND["b64"]
    import base64
    W3 = K.load("_w3") if hasattr(K, "load") else None
    if W3 is None:
        s = importlib.util.spec_from_file_location("h9fx__w3", pathlib.Path(__file__).with_name("_w3.py"))
        W3 = sys.modules.get("h9fx__w3") or importlib.util.module_from_spec(s)
        if "h9fx__w3" not in sys.modules:
            sys.modules["h9fx__w3"] = W3
            s.loader.exec_module(W3)
    rows = 1440
    cross = [[] for _ in range(rows)]
    for ft in W3.topo(LAND):
        for poly in ft["polys"]:
            for ring in poly:
                for (x0, y0), (x1, y1) in zip(ring, ring[1:]):
                    if y0 == y1:
                        continue
                    lo, hi = (y0, y1) if y0 < y1 else (y1, y0)
                    r0, r1 = math.ceil((lo + 90) / 180 * rows - 0.5), math.ceil((hi + 90) / 180 * rows - 0.5)
                    for r in range(max(0, r0), min(rows, r1)):
                        y = (r + 0.5) / rows * 180 - 90
                        cross[r].append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
    from bisect import bisect_right
    for c in cross:
        c.sort()
    out, ga = bytearray((FIB + 7) // 8), math.pi * (3 - math.sqrt(5))
    for i in range(FIB):
        z = 1 - 2 * (i + 0.5) / FIB
        lat, lon = math.degrees(math.asin(z)), math.degrees(i * ga) % 360
        lon = lon - 360 if lon > 180 else lon
        if bisect_right(cross[min(rows - 1, int((lat + 90) / 180 * rows))], lon) % 2:
            out[i >> 3] |= 1 << (i & 7)
    _LAND["b64"] = base64.b64encode(bytes(out)).decode()
    return _LAND["b64"]


def _place(fx, v, what):
    """a name of PLACES, [lon, lat] or {"name", "lon", "lat"} → (name, (lon, lat))."""
    if isinstance(v, dict):
        name, ll = str(v.get("name") or "").strip(), (v.get("lon"), v.get("lat"))
        if ll[0] is None or ll[1] is None:
            return _place(fx, name, what)
    elif isinstance(v, (list, tuple)):
        name, ll = (str(v[0]), v[1:3]) if len(v) == 3 else ("", v[:2])
    else:
        name = str(v or "").strip()
        if name not in PLACES:
            _err(fx, f"{what}「{name}」不在地名表里，写成 {{\"name\": \"{name or '地名'}\", \"lon\": 经度, \"lat\": 纬度}}（东经、北纬为正）；表里有：{'、'.join(list(PLACES)[:14])}…")
        ll = PLACES[name]
    lon, lat = _num(fx, ll[0], f"{what} 的经度"), _num(fx, ll[1], f"{what} 的纬度")
    if not (-180 <= lon <= 180 and -90 <= lat <= 90):
        _err(fx, f"{what}「{name}」的坐标 {lon:g}, {lat:g} 不对：先写经度（−180–180），再写纬度（−90–90）")
    return name, (lon, lat)


def globe_flow(X, cid, t, d, p):
    """routes [{from, to, value, show?}] (1–24) · unit · focus (index or the name of the place) · label · cue"""
    fx = "globe_flow"
    raw = p.get("routes")
    if not isinstance(raw, (list, tuple)) or not raw:
        _err(fx, "缺少 `routes`：1–24 条，每条写 {\"from\": \"中国\", \"to\": \"巴西\", \"value\": 数字}")
    if len(raw) > 24:
        _err(fx, f"`routes` 最多 24 条，现在有 {len(raw)} 条")
    unit, routes = str(p.get("unit") or ""), []
    for i, r in enumerate(raw):
        if isinstance(r, (list, tuple)):
            r = {"from": r[0], "to": r[1], "value": r[2] if len(r) > 2 else 1}
        a, la = _place(fx, r.get("from", p.get("from")), f"`routes` 第 {i + 1} 条的 from")
        b, lb = _place(fx, r.get("to", p.get("to")), f"`routes` 第 {i + 1} 条的 to")
        v = _num(fx, r.get("value", 1), f"`routes` 第 {i + 1} 条的 value")
        if v <= 0:
            _err(fx, f"`routes` 第 {i + 1} 条的 value 是 {v:g}，要大于 0")
        if math.dist(la, lb) < 1:
            _err(fx, f"`routes` 第 {i + 1} 条的起点和终点几乎在同一个地方")
        routes.append({"from": a, "to": b, "a": la, "b": lb, "value": v, "show": str(r.get("show") or _show(v, unit)), "label": b})
    foc = p.get("focus")
    if isinstance(foc, str) and foc:
        m = [i for i, r in enumerate(routes) if foc in (r["to"], r["from"])]
        far = [i for i in m if routes[i]["to"] == foc] or m
        if not far:
            _err(fx, f"`focus`「{foc}」不是任何一条线的起点或终点")
        fi = far[0]
    elif foc is None or foc == "":
        fi = max(range(len(routes)), key=lambda i: routes[i]["value"])
    else:
        fi = _focus(fx, {**p, "focus": foc}, routes, 0)
    if d < 4:
        _err(fx, f"这一拍只有 {d:.1f} 秒，绕过去再落地至少要 4 秒")
    hit = _hit(X, p, t, d, routes[fi]["to"], 0.58, 2.6, 1.4, 4.2)
    order = [i for i in sorted(range(len(routes)), key=lambda i: -routes[i]["value"]) if i != fi]
    for k, i in enumerate(order):      # the others leave one after another and are down before the asked one arrives
        a = 0.2 + (hit - 2.0) * (k / max(1, len(order)))
        routes[i].update(t0=round(a, 3), t1=round(min(hit - 0.25, a + 1.35), 3))
    routes[fi].update(t0=0.3, t1=round(hit, 3), focus=True)
    f = A.frame(X, p)
    lab = str(p.get("label") or p.get("title") or "").strip()
    big = 76 if X.portrait else 52
    vmax = max(r["value"] for r in routes)
    note = f"线越粗数值越大" if len(routes) > 1 and min(r["value"] for r in routes) < vmax else ""
    wide = None if X.portrait else 720
    y0 = _under(X, p, lab, note, big, wide=wide)
    a, b = (dict(lon=r[0], lat=r[1]) for r in (routes[fi]["a"], routes[fi]["b"]))
    cfg = {"routes": routes, "n": FIB, "land": _land_bits(), "x0": f["x0"], "y0": y0, "far": 4.05}
    if X.portrait:      # the globe runs on under the footer of the page, on light pages too
        X.css(f"d8-ft-{cid}", f"#root #{cid}c.ctx .ft {{ color:#fff; text-shadow:0 0 4px rgba(8,10,18,.9), 0 0 12px rgba(8,10,18,.8); }}")
    stage3d.scene(X, cid, t, d, js=_js("globe_flow"), cfg=cfg, cues={"hit": hit}, inner=_label(X, cid, t, {**p, "label": lab}, note, 0.1, big=big, wide=wide), p=_page(X, cid, p))
    X.sfx(t + 0.3, "whoosh_soft_2", 0.45)
    for k, i in enumerate(order[:5]):
        X.sfx(t + routes[i]["t1"], f"tick_{k % 4 + 1}" if k % 4 else "tick", 0.3)
    X.sfx(t + hit, "bell_2", 0.6, at="hit")


# ================================================================================================ data_terrain
def _series(X, fx, v):
    """[[label, value], …], [numbers], {label: value} or a CSV/TSV file (label in the first column, value in the second or in `col`)."""
    if isinstance(v, str):
        import csv
        pth = pathlib.Path(v).expanduser()
        if not pth.is_absolute():
            pth = pathlib.Path(X.src) / v
        if not pth.exists():
            _err(fx, f"找不到数据文件 {v}（从 video.json 所在的文件夹找）")
        txt = pth.read_text(encoding="utf-8-sig")
        rows = [r for r in csv.reader(txt.splitlines(), delimiter="\t" if txt.split("\n", 1)[0].count("\t") else ",") if len(r) >= 2]
        out = []
        for k, r in enumerate(rows):
            try:
                out.append((r[0].strip(), float(r[1].replace(",", "").replace("%", ""))))
            except ValueError:
                if k:
                    _err(fx, f"{v} 第 {k + 1} 行的「{r[1]}」不是数字（第一列写名称，第二列写数值）")
        return out
    if isinstance(v, dict):
        v = [[a, b] for a, b in v.items()]
    if not isinstance(v, (list, tuple)) or not v:
        _err(fx, "缺少 `data`：12–400 个点，写 [[\"1949\", 1934.5], …]、[数字, …] 或 CSV 文件名")
    out = []
    for i, r in enumerate(v):
        if isinstance(r, dict):
            r = [r.get("label", i + 1), r.get("value")]
        a, b = (r[0], r[1]) if isinstance(r, (list, tuple)) else (i + 1, r)
        out.append((str(a).strip(), _num(fx, b, f"`data` 第 {i + 1} 个点「{a}」")))
    return out


def data_terrain(X, cid, t, d, p):
    """data (12–400 points) · unit · flags [label | {at, label, show}] · focus (label, "max", "min", "last") · base · label · cue"""
    fx = "data_terrain"
    data = _series(X, fx, p.get("data"))
    n, unit = len(data), str(p.get("unit") or "")
    if not 12 <= n <= 400:
        _err(fx, f"`data` 要 12–400 个点，现在有 {n} 个" + ("；这么少的点用 bars 或 line_draw 更清楚" if n < 12 else "，先按周或按月合并"))
    vals = [v for _, v in data]
    hi, lo = max(vals), min(vals)
    if hi == lo:
        _err(fx, "所有数值都一样，没有山可以画")
    if p.get("base") not in (None, ""):
        base = _num(fx, p["base"], "`base`")
    elif lo >= 0 and lo <= hi * 0.72:
        base = 0.0
    else:
        step = _nice((hi - lo) / 10)
        base = math.floor((lo - (hi - lo) * 0.25) / step) * step
    if base > lo:
        _err(fx, f"`base` {base:g} 比最小的数 {lo:g} 还大")
    names = [a for a, _ in data]

    def at(v, what):
        if v in ("max", "最高"):
            return vals.index(hi)
        if v in ("min", "最低"):
            return vals.index(lo)
        if v in ("last", "最后"):
            return n - 1
        if v in ("first", "最初"):
            return 0
        if str(v).strip() in names:
            return names.index(str(v).strip())
        if isinstance(v, int) and not isinstance(v, bool) and 0 <= v < n:
            return v
        _err(fx, f"{what}「{v}」不在数据里：写数据里的名称（例如「{names[0]}」），或 max、min、last")

    fi = at(p.get("focus") if p.get("focus") not in (None, "") else "max", "`focus`")
    marks = {}
    for m in p.get("flags") or [k for k in ("max", "last") if at(k, "") != fi]:
        m = m if isinstance(m, dict) else {"at": m}
        i = at(m.get("at"), "`flags`")
        marks[i] = {"i": i, "label": str(m.get("label") or names[i]), "show": str(m.get("show") or _show(vals[i], unit)), "focus": False}
    if len(marks) > 5:
        _err(fx, f"`flags` 最多 5 个，现在有 {len(marks)} 个")
    marks[fi] = {"i": fi, "label": str(p.get("focus_label") or (marks.get(fi) or {}).get("label") or names[fi]), "show": str(p.get("focus_show") or (marks.get(fi) or {}).get("show") or _show(vals[fi], unit)), "focus": True}
    if d < 5:
        _err(fx, f"这一拍只有 {d:.1f} 秒，沿山脊飞完再拉远至少要 5 秒")
    hit = _hit(X, p, t, d, p.get("say"), 0.62, 3.4, 1.4, 5.0)
    qs = sorted(vals)
    cfg = {"values": [round((v - base) / (hi - base), 6) for v in vals], "marks": sorted(marks.values(), key=lambda m: m["i"]), "snow": (qs[int(n * 0.70)] - base) / (hi - base), "ends": [names[0], names[-1]]}
    f = A.frame(X, p)
    por = X.portrait
    lab = str(p.get("label") or p.get("title") or "").strip()
    big = 76 if por else 52
    note = f"山的高度 = {p.get('what') or '数值'}，从 {_show(base, unit) if base else '0'} 起"
    cfg["x0"], cfg["y0"] = f["x0"], _under(X, p, lab, note, big)
    cfg["titleW"] = max(len(lab) * big, len(note) * (44 if por else 34)) * 1.02
    stage3d.scene(X, cid, t, d, js=_js("data_terrain"), cfg=cfg, cues={"hit": hit}, transparent=False,
                  inner=_label(X, cid, t, {**p, "label": lab}, note, 0.1, color="#fff", shade="rgba(10,16,34,.6)", big=big), p=_page(X, cid, p))
    X.sfx(t + 0.02, "whoosh_deep_2", 0.4)
    X.sfx(t + hit - 1.0, "whoosh_soft_3", 0.4)
    X.sfx(t + hit, "bell", 0.55, at="hit")


# ================================================================================================ liquid_tubes
def _em(s):
    """width of a text in em, close enough to lay out numbers and short names."""
    return sum(1.0 if ord(c) > 0x2E80 else 0.3 if c in ".,·: " else 0.62 for c in str(s))


def liquid_tubes(X, cid, t, d, p):
    """items (2–5 [名字, 数值, 颜色?]) · unit · max · focus · label · cue"""
    fx = "liquid_tubes"
    raw = p.get("items")
    if isinstance(raw, (list, tuple)):
        raw = [dict(label=r[0], value=r[1], color=r[2]) if isinstance(r, (list, tuple)) and len(r) == 3 else r for r in raw]
    items = _items(fx, {**p, "items": raw}, "items", 2, 5)
    unit, por = str(p.get("unit") or ""), X.portrait
    vals = [it["value"] for it in items]
    top = max(range(len(items)), key=lambda i: vals[i])
    foc = _focus(fx, p, items, top)
    vmax = _num(fx, p["max"], "`max`") if p.get("max") not in (None, "") else vals[top]
    if vmax < vals[top]:
        _err(fx, f"`max` {vmax:g} 比最大的数 {vals[top]:g} 还小，液体会溢出来")
    small = [it for it in items if it["value"] < vmax * 0.015]
    if small:
        _err(fx, f"「{small[0]['label']}」只有最大值的 {small[0]['value'] / vmax:.1%}，液柱薄到看不见；换 real_volume 或 million_dots")
    if d < 4:
        _err(fx, f"这一拍只有 {d:.1f} 秒，从开始倒到最后一管停下至少要 4 秒")
    step = _nice(vmax / 6)
    ticks = math.ceil(vmax / step - 1e-9)
    cap = step * ticks      # what the top graduation stands for
    dec = 0 if vals[top] >= 100 else 1 if vals[top] >= 10 else 2
    if all(abs(v - round(v)) < 1e-9 for v in vals):
        dec = 0

    def num(v):
        return f"{v:,.{dec}f}"

    n = len(items)
    f = A.frame(X, p)
    lab = str(p.get("label") or p.get("title") or "").strip()
    big = 76 if por else 52
    note = f"管上一大格 = {f'{step:,.0f}' if step >= 10 else f'{step:g}'}{' ' + unit if unit else ''}"
    wide = None if por else 640
    y0 = _under(X, p, lab, note, big, 10 if por else 64, wide)
    show = str(items[foc].get("show") or num(vals[foc]))
    name = 54 if por else 46
    size = min(230, 940 / (_em(show) + 0.36 * _em(unit) + 0.16)) if por else min(190, 600 / max(1.0, _em(show)))
    hero = name * 1.2 + size
    pitch = (1080 if por else 1130) / n
    rows = []
    for i, it in enumerate(items):
        lw = min(pitch * 0.62, 300) if not por else (128 if n > 4 else 168 if n == 4 else 230)      # room for a name on the paper label
        word = it["label"] or str(i + 1)
        lines, fs = [word], min(52 if por else 40, lw / max(1.0, _em(word)))
        for m in (2, 3):      # a long name goes on two or three lines before it gets small
            if fs >= (40 if por else 32) or len(word) <= m:
                break
            step_, cut = _em(word) / m, [""]
            for c in word:
                if len(cut) < m and _em(cut[-1]) >= step_ - 0.45 and cut[-1]:
                    cut.append("")
                cut[-1] += c
            lines = [w.strip() for w in cut if w.strip()]
            fs = min(40 if por else 32, lw / max(_em(w) for w in lines))
        if fs < (30 if por else 24):
            _err(fx, f"「{word}」太长，贴在 {n} 根量筒上看不清，缩到 {int(lw / 32) * 3} 个字以内，或少放几根")
        rows.append({"label": word, "lines": lines, "fs": round(fs, 1), "lw": max(_em(w) for w in lines) * fs, "v": it["value"] / vmax, "num": str(it.get("num") or num(it["value"])), "show": show if i == foc else "", "color": it.get("color") or "", "focus": i == foc})
    hit = _hit(X, p, t, d, p.get("say") or items[foc]["label"], 0.6, 2.6, 1.3, 4.6)
    cfg = {"items": rows, "vmax": vmax, "full": vmax / cap, "ticks": ticks, "dec": dec, "unit": unit, "x0": f["x0"], "y0": y0, "heroH": hero, "numS": size, "nameS": name, "capS": min(name, (930 if por else 600) / max(1.0, _em(items[foc]["label"])))}
    # full: the heights are value / cap of the graduated part, so the paint marks can be read
    cfg["scaleTop"] = cap
    stage3d.scene(X, cid, t, d, js=_js("liquid_tubes"), cfg=cfg, cues={"hit": hit}, transparent=False, inner=_label(X, cid, t, {**p, "label": lab}, note, 0.1, big=big, wide=wide), p=_page(X, cid, p))
    X.sfx(t + 0.05, "whoosh_soft_2", 0.35)
    vm, tau = max(r["v"] for r in rows), 0.42
    for i, r in enumerate(rows):
        s = r["v"] * (hit + tau) / vm - tau
        if i != top and 0.2 < s < hit - 0.1:
            X.sfx(t + s, f"tap_{i % 3 + 1}", 0.4)
    X.sfx(t + hit, "boing", 0.45, at="hit")


FX = {"liquid_tubes": liquid_tubes, "data_terrain": data_terrain, "night_city": night_city, "globe_flow": globe_flow, "real_volume": real_volume, "core_sample": core_sample, "million_dots": million_dots}
