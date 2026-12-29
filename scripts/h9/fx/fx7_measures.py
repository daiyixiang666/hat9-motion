"""fx7 measures (度量 · 地图): seven effects where every mark is measured from the user's numbers.

cut_line       a vertical ruler with a lit threshold line; cards fall to the height of their value — the ones whose
               value is under the line hit it and crack apart, the rest land on their own shelf; then the line turns
               into a starting line, the survivors line up, crouch and sprint off, and the pass count stamps
signal_trace   a live trace sweeps a dark panel (phosphor fading behind the pen, an erase gap ahead of it); heights are
               measured from the zero line, so the one-cycle spike is exactly peak / value times the normal wave; the
               readout rolls to the peak and locks, a badge drops on the spike
arc_progress   a dashed sunrise-to-sunset arc; a sun travels along it by angle to the value (passed arc turns solid),
               the sky behind changes with the position (warm at the ends, deep blue at noon); the readout rolls in sync
phase_disc     a share shown as a moon phase: the terminator is an ellipse whose x-radius gives an illuminated area of
               exactly value × the disc; it sweeps from new moon to the value, the percentage counts in step, a rim
               light closes around the lit limb; a moon glade on the water below widens with the share
cluster_zoom   points on a map sit in numbered bubbles (area ∝ count); the camera zooms toward a target and the bubbles
               split continuously (children slide out of their parent, the parent's count rolls down, gooey necks)
               until single pins; names fade in, the target pulses and its card opens
hex_cartogram  regions as equal hexagons in a rough geographic layout (31 Chinese provinces built in, or a custom
               grid); tiles assemble, flip one by one to their colour on a true sequential scale, the top k lift and
               grow callouts; a value strip (heights ∝ value) fills the bottom in 9:16, a ranking the right in 16:9
voronoi_split  seeds pop in and territories grow from them until the fronts meet; the layout is a power diagram whose
               weights are solved at build time so every cell's area is its share; borders flash where fronts collide,
               live shares count up, the biggest (or named) cell floods with the accent and its share becomes the hero

Every frame is a pure function of the time inside the beat (one proxy tween whose onUpdate redraws), so any frame
renders on its own; layouts (fracture lines, clusters, hex grid, power diagram) are computed in Python at build time,
deterministically. Colours come only from the style tokens (--bg --fg --muted --accent --card --card-fg); 16:9 and
9:16 are composed separately (1:1 / 4:5 / 3:4 reuse the 9:16 one).
"""
import hashlib
import importlib.util
import json
import math
import pathlib
import random
import re
import sys

if "h9fx__fx2" not in sys.modules:
    _s = importlib.util.spec_from_file_location("h9fx__fx2", pathlib.Path(__file__).with_name("_fx2.py"))
    sys.modules["h9fx__fx2"] = importlib.util.module_from_spec(_s)
    _s.loader.exec_module(sys.modules["h9fx__fx2"])
A = sys.modules["h9fx__fx2"]
K = A.K
from h9 import fit as FT

CSS = r"""
.m7-root { position:absolute; inset:0; overflow:hidden; }
.m7-root svg.m7-svg, .m7-root canvas.m7-cv { position:absolute; left:0; top:0; overflow:visible; }
.m7-root .m7-ttl { position:absolute; font-family:var(--f-display); font-weight:900; color:var(--fg); line-height:1.15; }
.m7-root .m7-ttl .sl { display:block; white-space:nowrap; }
.m7-root .m7-lbl { position:absolute; font-family:var(--f-body); font-weight:800; color:var(--fg); white-space:nowrap; line-height:1.2; }
.m7-root .m7-num { position:absolute; font-family:var(--f-num, var(--f-display)); font-weight:900; font-variant-numeric:tabular-nums; line-height:1; white-space:nowrap; }
.m7-root svg text { font-variant-numeric:tabular-nums; }
.m7-root .tb { font-family:var(--f-body); font-weight:800; }
.m7-root .tn { font-family:var(--f-num, var(--f-display)); font-weight:900; }
.m7-root .tm { font-family:var(--f-mono, var(--f-body)); font-weight:700; }
"""


# ------------------------------------------------------------------------------------------------ shared helpers
P_TOP = 264.0        # 9:16: the first text line stands clear below the header row (its rule is at y 240)
L_TOP = 96.0         # 16:9: the same, below the header rule at y ≈ 83; timed captions stand at y 936–1015


def _css(X, key, text):
    X.css("fx-m7", CSS)
    if key:
        X.css(key, text)


def _warn(msg):
    print(f"warning: {msg}", file=sys.stderr)


def _err(fx, msg):
    raise SystemExit(f"{fx}：{msg}")


def _hex(c):
    if not c:
        return None
    s = str(c).strip()
    m = re.fullmatch(r"#([0-9a-fA-F]{3})", s)
    if m:
        return tuple(int(ch * 2, 16) for ch in m.group(1))
    m = re.fullmatch(r"#([0-9a-fA-F]{6})([0-9a-fA-F]{2})?", s)
    if m:
        h = m.group(1)
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    m = re.match(r"rgba?\(\s*([\d.]+)[ ,]+([\d.]+)[ ,]+([\d.]+)", s)
    if m:
        return (int(float(m.group(1))), int(float(m.group(2))), int(float(m.group(3))))
    return None


def _mix(a, b, w):
    ca = _hex(a) or (128, 128, 128)
    cb = _hex(b) or (128, 128, 128)
    r = [int(round(ca[i] + (cb[i] - ca[i]) * w)) for i in range(3)]
    return f"#{r[0]:02x}{r[1]:02x}{r[2]:02x}"


def _lum(c):
    rgb = _hex(c) or (128, 128, 128)
    out = []
    for v in rgb:
        v = v / 255.0
        if v <= 0.03928:
            out.append(v / 12.92)
        else:
            out.append(((v + 0.055) / 1.055) ** 2.4)
    return 0.2126 * out[0] + 0.7152 * out[1] + 0.0722 * out[2]


def _contrast(a, b):
    la = _lum(a)
    lb = _lum(b)
    hi = max(la, lb)
    lo = min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def _ink_on(c):
    """readable text colour on a fill."""
    if _contrast(c, "#ffffff") >= _contrast(c, "#111111"):
        best = "#ffffff"
    else:
        best = "#111111"
    if _contrast(c, best) < 4.5:
        best = "#000000"        # mid tones: pure black always reaches 4.5 where neither of the two does
    return best


def _tone_on(c, col):
    """the colour `col` made light (or dark) enough to read on the fill `c`: at least 4.5 : 1."""
    end = _ink_on(c)
    for k in range(0, 10):
        out = _mix(col, end, k / 10)
        if _contrast(out, c) >= 4.5:
            return out
    return end


def _colors(X, p):
    pal = A.pal(X, p)
    mark = pal.get("accent", "#e2321f")
    for key in ("accent", "fg"):
        c = pal.get(key)
        if c and _contrast(c, pal.get("bg", "#ffffff")) >= 3.0:
            mark = c
            break
    return pal, mark


def _dark(pal):
    return _lum(pal.get("bg", "#ffffff")) < 0.2


def _fit(text, w, max_px, min_px, lines=1, lh=1.2):
    f = FT.fit_text(A.strip(str(text)), w, max_px * lh * lines + 1, max_px, min_px, lh=lh, max_lines=lines)
    return f.px, f.lines


def _tw(text, px):
    return FT.width(A.strip(str(text))) * px


def _esc(s):
    return str(s).replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")


def _reg(X, s):
    """register the glyphs of a text drawn in SVG (fonts are subset to the text used) and escape it."""
    s = str(s)
    X.used_text.update(s)
    return _esc(s)


def _num(fx, v, key):
    if v is None or v == "":
        return None
    if isinstance(v, bool):
        _err(fx, f"`{key}` 应该是数字，现在是 {v!r}")
    if isinstance(v, (int, float)):
        return float(v)
    m = re.search(r"[-+]?\d[\d,]*(?:\.\d+)?", str(v))
    if not m:
        return None
    return float(m.group(0).replace(",", ""))


def _dec_of(v):
    m = re.search(r"\d[\d,]*\.(\d+)", str(v))
    if m:
        return len(m.group(1))
    return 0


def _cue(X, p, key, t, dflt):
    return K.U.when(X, p.get(key), t, dflt)


def _seed(*parts):
    h = hashlib.md5("|".join(str(x) for x in parts).encode("utf-8")).hexdigest()
    return int(h[:8], 16)


def _cmp(v):
    """a compact axis label: 84834 → 8.5万, 2.3e8 → 2.3亿."""
    a = abs(v)
    if a >= 1e8:
        s = f"{v / 1e8:.1f}".rstrip("0").rstrip(".")
        return s + "亿"
    if a >= 1e4:
        s = f"{v / 1e4:.1f}".rstrip("0").rstrip(".")
        return s + "万"
    if abs(v - round(v)) < 1e-9:
        return f"{int(round(v)):,}"
    return f"{v:g}"


def _nice_step(vmax, n=4):
    raw = vmax / max(1, n)
    mag = 10 ** math.floor(math.log10(raw)) if raw > 0 else 1
    for m in (1, 2, 2.5, 5, 10):
        if raw <= m * mag:
            return m * mag
    return 10 * mag


def _items(fx, p, key, lo, hi, need_value=True):
    """p[key] → [{label, value, raw, at}] ; strings "名字|数值" are read too."""
    raw = p.get(key)
    if raw is None:
        return None
    if not isinstance(raw, list):
        _err(fx, f"`{key}` 应该是列表，如 [{{\"label\": \"上海\", \"value\": 84834}}, …]")
    out = []
    for i, it in enumerate(raw):
        if isinstance(it, str):
            if "|" in it:
                a, b = it.split("|", 1)
                it = {"label": a.strip(), "value": b.strip()}
            else:
                it = {"label": it}
        if not isinstance(it, dict):
            _err(fx, f"`{key}` 第 {i + 1} 项应该是 {{\"label\": …, \"value\": …}}，现在是 {it!r}")
        lab = it.get("label") or it.get("name") or it.get("text")
        if lab is None or str(lab).strip() == "":
            _err(fx, f"`{key}` 第 {i + 1} 项缺 `label`")
        v = _num(fx, it.get("value"), f"{key}[{i}].value")
        if need_value and v is None:
            _err(fx, f"`{key}` 第 {i + 1} 项（{lab}）缺数字 `value`")
        d = dict(it)
        d["label"] = str(lab)
        d["value"] = v
        d["raw"] = it.get("value")
        out.append(d)
    if len(out) < lo:
        _err(fx, f"`{key}` 至少要 {lo} 项，现在 {len(out)} 项")
    if len(out) > hi:
        _err(fx, f"`{key}` 最多 {hi} 项（再多就看不清了），现在 {len(out)} 项")
    return out


def _driver(X, s, t, d, js):
    """one proxy tween over the whole beat; `js` defines draw(T) (T = seconds into the beat); R = the stage root,
    q / qa query inside it. Every frame is a pure function of T."""
    code = ("(()=>{const R=document.querySelector(\"" + s + "\"); if(!R) return; const q=c=>R.querySelector(c); const qa=c=>Array.from(R.querySelectorAll(c));"
            "const cl=(x,a,b)=>Math.max(a,Math.min(b,x)); const c01=x=>cl(x,0,1); const lerp=(a,b,u)=>a+(b-a)*u;"
            "const ss=(a,b,x)=>{const u=c01((x-a)/(b-a)); return u*u*(3-2*u);}; const eo=u=>1-Math.pow(1-c01(u),3); const e5=u=>1-Math.pow(1-c01(u),5);"
            "const ei=u=>{u=c01(u); return u<.5?4*u*u*u:1-Math.pow(-2*u+2,3)/2;}; const ein=u=>{u=c01(u); return u*u*u;};"
            "const bo=u=>{u=c01(u); const c=1.70158; return 1+(c+1)*Math.pow(u-1,3)+c*Math.pow(u-1,2);};"
            "const hs=(i)=>{let x=Math.sin(i*127.1+311.7)*43758.5453; return x-Math.floor(x);};"
            "const fmt=(v,dec)=>{const k=Math.pow(10,dec); return (Math.round(v*k)/k).toLocaleString('en-US',{minimumFractionDigits:dec,maximumFractionDigits:dec});};"
            "const hx=(c)=>[parseInt(c.slice(1,3),16),parseInt(c.slice(3,5),16),parseInt(c.slice(5,7),16)];"
            "const mixc=(a,b,u)=>{const A_=hx(a),B_=hx(b); return 'rgb('+A_.map((x,i)=>Math.round(x+(B_[i]-x)*c01(u))).join(',')+')';};"
            + js +
            f"const V={{ph:0}}; draw(0); tl.fromTo(V,{{ph:0}},{{ph:{d:.3f},duration:{d:.3f},ease:\"none\",immediateRender:false,onUpdate:()=>draw(V.ph)}},{t:.3f});}})();")
    X.tw(code)


def _cfg(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def _title(X, p, x, y, w, align="left"):
    """the beat's own title (≥ 96 px in 9:16) → (html, height)."""
    title = p.get("title")
    if not title:
        return "", 0.0
    P = X.portrait
    mx = 96 if P else 64
    mn = 84 if P else 44
    px, ll = _fit(title, w, mx, mn, 2, lh=1.15)
    inner = ""
    for ln in ll:
        inner += f'<span class="sl">{X.rich(ln)}</span>'
    html = f'<div class="m7-ttl" style="left:{x:.0f}px; top:{y:.0f}px; width:{w:.0f}px; font-size:{px:.0f}px; text-align:{align}">{inner}</div>'
    return html, px * 1.15 * len(ll)


def _title_in(X, s, t):
    """the title is on the first frame at full strength; it only settles by a few pixels."""
    X.tw(f'tl.fromTo("{s} .m7-ttl .sl", {{y:12}}, {{y:0, duration:0.5, ease:"power3.out", stagger:0.06, immediateRender:true}}, {t:.3f});')


def _ticks(X, a, b, n=None):
    if b - a < 0.25:
        return
    if n is None:
        n = max(3, min(9, int((b - a) / 0.16)))
    for i in range(n):
        u = i / n
        w = 1 - (1 - u) ** (1 / 3.0)
        X.sfx(a + (b - a) * w, "tick", 0.2, at="hit")


# ================================================================================================ cut_line
def _fracture(w, h, seed, k):
    """k pieces of a w × h card cracked from a contact point on its bottom edge: rays to points on the other three
    sides. → (pieces [[(x, y)…]], rays [(x1, y1, x2, y2)…])."""
    rng = random.Random(seed)
    ox = w * rng.uniform(0.36, 0.64)
    oy = h
    per = 2 * h + w                      # left side (bottom→top) + top + right side (top→bottom)
    cuts = sorted(rng.uniform(0.12, 0.88) * per for _ in range(k - 1))
    # spread the cuts out a little
    for i in range(1, len(cuts)):
        if cuts[i] - cuts[i - 1] < per * 0.12:
            cuts[i] = cuts[i - 1] + per * 0.12
    cuts = [min(c, per * 0.95) for c in cuts]

    def at(s):
        if s <= h:
            return (0.0, h - s)
        if s <= h + w:
            return (s - h, 0.0)
        return (w, s - h - w)

    corners = [(h, (0.0, 0.0)), (h + w, (w, 0.0))]
    marks = [0.0] + cuts + [per]
    pts = [(0.0, h)] + [at(c) for c in cuts] + [(w, h)]
    pieces = []
    for i in range(len(marks) - 1):
        a = marks[i]
        b = marks[i + 1]
        poly = [(ox, oy), pts[i]]
        for cs, cp in corners:
            if a < cs < b:
                poly.append(cp)
        poly.append(pts[i + 1])
        pieces.append(poly)
    rays = []
    for c in cuts:
        x, y = at(c)
        # a slightly broken line: one kink
        mx = (ox + x) / 2 + rng.uniform(-0.06, 0.06) * w
        my = (oy + y) / 2 + rng.uniform(-0.06, 0.06) * h
        rays.append((ox, oy, mx, my, x, y))
    return pieces, rays


CUT_CSS = r"""
.m7-root .cl-stp { position:absolute; text-align:center; transform-origin:50% 50%; }
.m7-root .cl-stp .n { font-family:var(--f-num, var(--f-display)); font-weight:900; line-height:.92; font-variant-numeric:tabular-nums; }
.m7-root .cl-stp .s { font-family:var(--f-body); font-weight:900; line-height:1.15; white-space:nowrap; }
.m7-root .cl-lab { position:absolute; font-family:var(--f-body); font-weight:800; white-space:nowrap; line-height:1.2; }
"""


def cut_line(X, cid, t, d, p):
    """斩杀线 Cut Line: a vertical value ruler with a lit threshold line. Cards fall to the height of their value: those
    whose value is under the line hit it and crack apart (only at the moment of contact) and the pieces fall into the
    zone below, a dashed ghost marks where they would have stood; the rest bounce once onto a shelf at their true height.
    Then the line becomes a starting line — a perspective track swings up from it, the survivors line up in lanes,
    crouch and sprint off toward the horizon — and the pass count stamps. Heights: shelf y ∝ value (0 at the floor)."""
    F_ = "cut_line"
    P = X.portrait
    W, H = X.W, X.H
    pal, mark = _colors(X, p)
    thr = _num(F_, p.get("threshold"), "threshold")
    items = _items(F_, p, "items", 1, 6)
    if thr is None or not items:
        A.need(F_, t, p, ["threshold（那条线的数值，如 39218）", "items（[{\"label\": \"上海\", \"value\": 84834}, …]，1–6 项）"])
        thr = thr if thr is not None else 50
        items = items or [{"label": "A", "value": 80, "raw": 80}, {"label": "B", "value": 30, "raw": 30}]
    if thr < 0:
        _err(F_, f"`threshold` 不能是负数，现在是 {thr}")
    for it in items:
        if it["value"] < 0:
            _err(F_, f"`items` 里 {it['label']} 的数值是负数（{it['value']}），刻度从 0 开始，不能画负数")
    unit = str(p.get("unit") or "")
    then = A.choice(F_, p, "then", ["start", "none"], "start")
    n = len(items)
    surv = [i for i in range(n) if items[i]["value"] >= thr]
    m = len(surv)
    if m == 0 and then == "start":
        then = "none"
    dec_t = _dec_of(p.get("threshold"))
    line_label = str(p.get("line_label") or f"{A.fmt(thr, dec_t)}{unit}")
    stamp_txt = str(p.get("stamp") or "过线")

    # ---- timing (seconds into the beat)
    T1 = 0.25                                       # the first card is already falling on frame 0 and lands about here
    stg = 0.6
    fixed = T1 + 0.75 + 1.5 + 0.75                  # first contact, pieces settle, the start sequence, hold
    if then == "none":
        fixed = T1 + 0.55 + 1.0
    if n > 1:
        stg = max(0.12, min(0.6, (d - fixed) / (n - 1)))
    if then == "start" and T1 + (n - 1) * stg + 0.75 + 1.5 > d - 0.6:
        _warn(f"{F_}：这一拍只有 {d:.1f} 秒，放不下「起跑」那一段，改成 then: none（建议 ≥ 6 秒）")
        then = "none"
    auto = []
    for i in range(n):
        auto.append(t + T1 + i * stg)
    cue_items = []
    for it in items:
        cue_items.append({"text": it["label"], "at": it.get("at")})
    tcs = A.cues(X, p, cue_items, t, d, start=T1 / d, end=min(0.75, (T1 + (n - 1) * stg) / d), gap=0.12)
    tc_rel = []
    for i in range(n):
        tc_rel.append(max(T1 if i == 0 else T1 + 0.25, tcs[i] - t))
    last = max(tc_rel)
    if then == "start":
        land = last + 0.75 + 1.5
    else:
        land = last + 0.55
    cue = p.get("at")
    if cue is not None:
        land = max(land, _cue(X, p, "at", t, t + land) - t)
    land = min(land, d - 0.6)
    tS = land - 1.5

    # ---- layout
    top = P_TOP if P else L_TOP
    th_html, th_h = _title(X, p, 60 if P else 120, top, 900 if P else 1500)
    lab_px = 44 if P else 34
    val_px = 50 if P else 40
    ch = lab_px * 1.25 + val_px * 1.05 + (34 if P else 28)
    s_px = 72.0 if P else 52.0
    n_px = 340.0 if P else 250.0
    side = f"/ {n}"
    stamp_w = _tw(str(m), n_px * 0.62) + _tw(side, s_px) + 100
    box_w = max(stamp_w, _tw(stamp_txt, s_px) + 60) + 60
    box_h = n_px * 0.95 + s_px * 1.3 + 50
    if P:
        plot_top = top + th_h + (40 if th_h else 40)
        if then == "none":
            plot_top += box_h + 40
        floor_y = H - 40.0
        xR = 178.0                                   # room for a tick label like 7.5万 left of the ruler
        x0c, x1c = 234.0, 960.0
    else:
        plot_top = top + th_h + (28 if th_h else 10)
        floor_y = H - 30.0
        xR = 200.0
        x0c = 290.0
        x1c = 1800.0 if then == "start" else 1340.0
    shelf_top = plot_top + ch + 10
    vmax = max([it["value"] for it in items] + [thr]) or 1.0

    def yv(v):
        return floor_y - v / vmax * (floor_y - shelf_top)

    if P:
        # the line's label stands under it and above the caption (y ≈ 1328): raise the zero of the ruler if it must
        q_ = thr / vmax
        if q_ < 0.999:
            floor_y = min(floor_y, max(shelf_top + 200.0, (1226.0 - q_ * shelf_top) / (1.0 - q_)))
    y_line = yv(thr)
    cw = (x1c - x0c) / n
    card_w = min(300.0 if P else 280.0, max(cw - (14 if P else 22), 200.0 if P else 190.0))
    if n > 1:
        cw = (x1c - x0c - card_w) / (n - 1)          # card centres evenly from the first to the last column
    x0c = x0c + card_w / 2 - cw / 2
    xa = xR - 30
    xb = W - (60 if P else 90)
    # ruler ticks
    step = _nice_step(vmax, 4)
    ticks = []
    v = 0.0
    while v <= vmax * 1.001:
        ticks.append(v)
        v += step
    g = 9200.0 if P else 7000.0
    y0 = -30.0                                       # card bottom before the drop: just above the frame

    cards = []
    defs = ""
    pieces_svg = ""
    cards_svg = ""
    cracks_svg = ""
    shelves_svg = ""
    ghosts_svg = ""
    guides_svg = ""
    card_fill = pal.get("card", "#fbfaf6")
    card_ink = pal.get("card-fg", "#111111")
    if _contrast(card_fill, pal.get("bg", "#ffffff")) < 1.25:
        card_fill = _mix(card_fill, pal.get("fg", "#111"), 0.1)
    edge = _mix(card_fill, card_ink, 0.25)
    if items[0].get("at") is None:
        # frame 0: the first card is in the frame, on its way down
        con0 = yv(items[0]["value"]) if items[0]["value"] >= thr else y_line
        fall0 = math.sqrt(2 * max(40.0, con0 - y0) / g)
        seen = math.sqrt(2 * (top - 16.0 - y0) / g)
        tc_rel[0] = max(0.06, fall0 - seen)
    for i, it in enumerate(items):
        cx = x0c + cw * (i + 0.5)
        x = cx - card_w / 2
        passed = it["value"] >= thr
        contact = yv(it["value"]) if passed else y_line
        fall = math.sqrt(2 * max(40.0, contact - y0) / g)
        tc = tc_rel[i]
        lab_fit, _l = _fit(it["label"], card_w - 20, lab_px, max(28, lab_px - 14), 1)
        dec = _dec_of(it["raw"])
        vtxt = A.fmt(it["value"], dec)
        vfit = val_px
        if _tw(vtxt, val_px * 0.95) + (_tw(unit, val_px * 0.5) if unit else 0) > card_w - 18:
            vfit = max(26.0, (card_w - 18) / max(0.5, (FT.width(vtxt) * 0.95 + (FT.width(unit) * 0.5 if unit else 0))))
        gid = f"clc_{cid}_{i}"
        utxt = ""
        if unit:
            utxt = f'<tspan data-safe="ignore" font-size="{vfit * 0.5:.0f}" dx="4">{_reg(X, unit)}</tspan>'
        content = (f'<g id="{gid}" data-safe="ignore"><rect x="0" y="0" width="{card_w:.1f}" height="{ch:.1f}" rx="10" fill="{card_fill}" stroke="{edge}" stroke-width="2"/>'
                   f'<text class="tb" data-safe="ignore" x="{card_w / 2:.1f}" y="{16 + lab_fit * 0.98:.1f}" text-anchor="middle" font-size="{lab_fit:.0f}" fill="{card_ink}">{_reg(X, it["label"])}</text>'
                   f'<text class="tn" data-safe="ignore" x="{card_w / 2:.1f}" y="{ch - 18:.1f}" text-anchor="middle" font-size="{vfit:.0f}" fill="{card_ink}">{_reg(X, vtxt)}{utxt}</text></g>')
        defs += content
        cards_svg += (f'<g class="cl-cd" data-i="{i}" transform="translate({x:.1f} {y0 - ch:.1f})"><g class="cl-sq">'
                      f'<use href="#{gid}"/><rect class="cl-top" x="0" y="0" width="{card_w:.1f}" height="8" rx="4" fill="{mark}" opacity="0"/></g></g>')
        c = {"x": round(x, 1), "w": round(card_w, 1), "h": round(ch, 1), "contact": round(contact, 1), "pass": passed,
             "tc": round(tc, 3), "ts": round(tc - fall, 3), "g": g, "y0": y0}
        if passed:
            shelves_svg += (f'<rect class="cl-sh" data-i="{i}" x="{x - 12:.1f}" y="{contact:.1f}" width="{card_w + 24:.1f}" height="6" rx="3" fill="{mark}" '
                            f'style="transform-box:fill-box; transform-origin:50% 50%; transform:scaleX(0)"/>')
            guides_svg += (f'<line class="cl-gd" data-i="{i}" x1="{xR:.1f}" y1="{contact + 3:.1f}" x2="{x - 12:.1f}" y2="{contact + 3:.1f}" '
                           f'stroke="{pal.get("fg")}" stroke-opacity=".28" stroke-width="2" stroke-dasharray="6 8" opacity="0"/>')
        else:
            gy = yv(it["value"])
            ghosts_svg += (f'<rect class="cl-gh" data-i="{i}" x="{x:.1f}" y="{gy - ch:.1f}" width="{card_w:.1f}" height="{ch:.1f}" rx="10" fill="none" '
                           f'stroke="{pal.get("fg")}" stroke-opacity=".45" stroke-width="2.5" stroke-dasharray="10 9" opacity="0" data-safe="ignore"/>'
                           f'<rect class="cl-gh2" data-i="{i}" x="{x - 12:.1f}" y="{gy:.1f}" width="{card_w + 24:.1f}" height="5" rx="2" fill="{pal.get("fg")}" opacity="0"/>')
            k = 4 if card_w > 150 else 3
            pcs, rays = _fracture(card_w, ch, _seed(cid, i, it["label"]), k)
            pc_cfg = []
            rng = random.Random(_seed("pc", cid, i))
            for kk, poly in enumerate(pcs):
                pid = f"clp_{cid}_{i}_{kk}"
                pts = " ".join(f"{a:.1f},{b:.1f}" for a, b in poly)
                defs += f'<clipPath id="{pid}"><polygon points="{pts}"/></clipPath>'
                pcx = sum(a for a, b in poly) / len(poly)
                pcy = sum(b for a, b in poly) / len(poly)
                pmax = max(b for a, b in poly)
                dirx = (pcx - card_w * 0.5) / max(1.0, card_w * 0.5)
                pieces_svg += (f'<g class="cl-pc" data-i="{i}" data-k="{kk}" opacity="0" data-safe="ignore"><g clip-path="url(#{pid})">'
                               f'<use href="#{gid}"/><rect x="0" y="0" width="{card_w:.1f}" height="{ch:.1f}" fill="{pal.get("accent")}" opacity=".16"/></g>'
                               f'<polygon points="{pts}" fill="none" stroke="{_mix(card_fill, "#000000", 0.35)}" stroke-width="1.5"/></g>')
                pc_cfg.append({"cx": round(pcx, 1), "cy": round(pcy, 1), "vx": round(dirx * rng.uniform(150, 260) + rng.uniform(-40, 40), 1),
                               "wr": round((1 if dirx >= 0 else -1) * rng.uniform(120, 300), 1),
                               "dmax": round(H - (40.0 if P else 30.0) - 4 - (y_line - ch + pmax) - rng.uniform(0, 26), 1)})
            c["pieces"] = pc_cfg
            rl = ""
            for (x1, y1, mx, my, x2, y2) in rays:
                rl += f'<polyline points="{x1:.1f},{y1:.1f} {mx:.1f},{my:.1f} {x2:.1f},{y2:.1f}" pathLength="1"/>'
            cracks_svg += (f'<g class="cl-ck" data-i="{i}" transform="translate({x:.1f} {y_line - ch:.1f})" fill="none" stroke="{_mix(card_fill, "#000000", 0.6)}" '
                           f'stroke-width="3" stroke-dasharray="1 1" stroke-dashoffset="1" opacity="0">{rl}</g>')
        cards.append(c)

    # ---- the ruler, the lit line, the zone under it
    fg = pal.get("fg", "#111")
    acc = pal.get("accent", "#e2321f")
    bg = pal.get("bg", "#fff")
    hot = _mix(acc, "#ffffff", 0.55)
    ru = (f'<line class="cl-ru" x1="{xR:.1f}" y1="{floor_y:.1f}" x2="{xR:.1f}" y2="{shelf_top - 24:.1f}" stroke="{fg}" stroke-width="4" '
          f'stroke-linecap="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1"/>')
    tk = ""
    tick_px = 44 if P else 34
    for v in ticks:
        y = yv(v)
        tk += f'<line class="cl-tk" x1="{xR - 18:.1f}" y1="{y:.1f}" x2="{xR:.1f}" y2="{y:.1f}" stroke="{fg}" stroke-width="3" opacity="0"/>'
        if v > 0 and (not P or y <= 1340) and abs(y - y_line) > tick_px * 0.9:
            tk += (f'<text class="tm cl-tk" x="{xR - 26:.1f}" y="{y + tick_px * 0.36:.1f}" text-anchor="end" font-size="{tick_px}" fill="{pal.get("muted", fg)}" opacity="0">'
                   f'{_reg(X, _cmp(v))}</text>')
    hid = f"clh_{cid}"
    zone = (f'<defs><linearGradient id="{hid}z" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{_mix(bg, acc, 0.2 if not _dark(pal) else 0.24)}"/>'
            f'<stop offset="1" stop-color="{_mix(bg, acc, 0.05)}"/></linearGradient>'
            f'<pattern id="{hid}p" width="26" height="26" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="26" stroke="{acc}" stroke-opacity=".14" stroke-width="6"/></pattern>'
            f'<linearGradient id="{hid}l" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{hot}"/><stop offset=".07" stop-color="{acc}"/>'
            f'<stop offset=".5" stop-color="{_mix(acc, "#ffffff", 0.18)}"/><stop offset=".93" stop-color="{acc}"/><stop offset="1" stop-color="{hot}"/></linearGradient>'
            f'<filter id="{hid}b" x="-5%" y="-300%" width="110%" height="700%"><feGaussianBlur stdDeviation="9"/></filter>'
            f'<clipPath id="{hid}c"><rect class="cl-c0" x="{xa:.1f}" y="{y_line - 40:.1f}" width="0" height="80"/><rect class="cl-c1" x="{xb:.1f}" y="{y_line - 40:.1f}" width="0" height="80"/></clipPath>'
            f'<radialGradient id="{hid}r"><stop offset="0" stop-color="#fff"/><stop offset=".4" stop-color="{hot}" stop-opacity=".9"/><stop offset="1" stop-color="{acc}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="{hid}t" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{_mix(bg, fg, 0.14)}"/><stop offset="1" stop-color="{bg}" stop-opacity="0"/></linearGradient></defs>'
            f'<g class="cl-zone" opacity="0"><rect x="0" y="{y_line:.1f}" width="{W}" height="{H - y_line + 4:.1f}" fill="url(#{hid}z)"/>'
            f'<rect x="0" y="{y_line:.1f}" width="{W}" height="{H - y_line + 4:.1f}" fill="url(#{hid}p)"/></g>')
    line_svg = (f'<g class="cl-ln" clip-path="url(#{hid}c)"><rect x="{xa:.1f}" y="{y_line - 13:.1f}" width="{xb - xa:.1f}" height="26" fill="{acc}" opacity=".55" filter="url(#{hid}b)"/>'
                f'<rect x="{xa:.1f}" y="{y_line - 5:.1f}" width="{xb - xa:.1f}" height="10" rx="5" fill="url(#{hid}l)"/>'
                f'<rect x="{xa:.1f}" y="{y_line - 1.5:.1f}" width="{xb - xa:.1f}" height="3" fill="#ffffff" opacity=".55"/></g>'
                f'<circle class="cl-sweep" cx="{xa:.1f}" cy="{y_line:.1f}" r="40" fill="url(#{hid}r)" opacity="0"/>'
                f'<g class="cl-rv"><circle cx="{xa:.1f}" cy="{y_line:.1f}" r="11" fill="{hot}" stroke="{_mix(acc, "#000", .3)}" stroke-width="2"/>'
                f'<circle cx="{xb:.1f}" cy="{y_line:.1f}" r="11" fill="{hot}" stroke="{_mix(acc, "#000", .3)}" stroke-width="2"/></g>'
                f'<g class="cl-gl" opacity="0"><circle cx="{xa:.1f}" cy="{y_line:.1f}" r="46" fill="url(#{hid}r)"/><circle cx="{xb:.1f}" cy="{y_line:.1f}" r="46" fill="url(#{hid}r)"/></g>')

    # ---- the start sequence: a perspective track swings up from the line
    track = ""
    lanes = []
    vpx = (xa + xb) / 2
    vpy = max(260.0, plot_top - 120) if P else max(120.0, plot_top - 160)
    if then == "start":
        top_y = plot_top - 20
        u_top = (y_line - top_y) / max(1.0, (y_line - vpy))
        lx0 = xa + 10
        lx1 = xb - 10

        def toward(xq):
            return xq + (vpx - xq) * u_top

        trap = f"{lx0:.1f},{y_line:.1f} {lx1:.1f},{y_line:.1f} {toward(lx1):.1f},{top_y:.1f} {toward(lx0):.1f},{top_y:.1f}"
        lane_svg = ""
        for k in range(m + 1):
            xq = lx0 + (lx1 - lx0) * k / max(1, m)
            lane_svg += f'<line x1="{xq:.1f}" y1="{y_line:.1f}" x2="{toward(xq):.1f}" y2="{top_y:.1f}" stroke="{fg}" stroke-opacity=".35" stroke-width="3"/>'
        dash_svg = ""
        for k in range(m):
            xq = lx0 + (lx1 - lx0) * (k + 0.5) / max(1, m)
            dash_svg += (f'<line class="cl-dash" x1="{xq:.1f}" y1="{y_line:.1f}" x2="{toward(xq):.1f}" y2="{top_y:.1f}" stroke="{fg}" stroke-opacity=".22" '
                         f'stroke-width="3" stroke-dasharray="26 34"/>')
            lanes.append(round(xq, 1))
        track = (f'<g class="cl-trk" style="transform-origin:0px {y_line:.1f}px; transform:scaleY(0)" opacity="0">'
                 f'<polygon points="{trap}" fill="url(#{hid}t)"/>{lane_svg}{dash_svg}</g>')
    lane_w = (xb - xa - 20) / max(1, m)

    # ---- the stamp
    if P:
        if then == "start":
            st_cx = W / 2
            st_cy = (plot_top + y_line) / 2 - 30
        else:
            st_cx = W / 2
            st_cy = plot_top - 210
    else:
        if then == "start":
            st_cx = W / 2 + 120
            st_cy = (plot_top + y_line) / 2 - 10
        else:
            st_cx = 1620.0
            st_cy = H / 2
    lo_y = (215.0 if P else 70.0) + box_h / 2
    hi_y = (1345.0 if P else H - 60.0) - box_h / 2
    st_cy = max(lo_y, min(st_cy, hi_y))
    if P and then == "none":
        st_cy = top + th_h + 30 + box_h / 2
    stamp = (f'<div class="cl-stp" style="left:{st_cx - box_w / 2:.0f}px; top:{st_cy - box_h / 2:.0f}px; width:{box_w:.0f}px; height:{box_h:.0f}px; '
             f'border:8px solid {mark}; border-radius:18px; opacity:0; color:{mark}; box-sizing:border-box; padding-top:22px; background:{_mix(bg, mark, 0.06)}">'
             f'<div><span class="n" style="font-size:{n_px:.0f}px">{m}</span><span class="s" style="font-size:{s_px * 1.2:.0f}px; color:{fg}; margin-left:14px">{_esc(side)}</span></div>'
             f'<div class="s" style="font-size:{s_px:.0f}px; color:{fg}">{X.rich(stamp_txt)}</div></div>')
    X.used_text.update(side + str(m))

    # line label: under the line at the left, above it when there is no room below (9:16 text zone ends at y 1350)
    ll_px = 44 if P else 34
    ll_px, _ = _fit(line_label, 560 if P else 640, ll_px, 30, 1)
    ly = y_line + 22
    if P and ly + ll_px * 1.2 > 1305:                # the caption line starts at about y 1328
        ly = y_line - 22 - ll_px * 1.2
    if P and ly + ll_px * 1.2 > 1305:                # the caption line starts at about y 1328
        ly = 1305 - ll_px * 1.2
    if not P and p.get("line") and ly + ll_px * 1.2 > 936:      # 16:9: the caption line starts at about y 946
        ly = y_line - 22 - ll_px * 1.2
    lab = (f'<div class="cl-lab" style="left:{xR + 24:.0f}px; top:{ly:.0f}px; font-size:{ll_px:.0f}px; color:{mark}; opacity:0">{X.rich(line_label)}</div>')

    svg = (f'<svg class="m7-svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>{defs}</defs>{zone}{ru}{tk}{guides_svg}{ghosts_svg}{track}{line_svg}'
           f'{shelves_svg}{pieces_svg}{cards_svg}{cracks_svg}</svg>')
    _css(X, "fx-m7-cut", CUT_CSS)
    body = f'<div class="f2-body m7-root clr">{svg}{th_html}{lab}{stamp}</div>'
    s, _k = A.stage(X, cid, t, d, p, body)
    sv = f"{s} .clr"
    if th_html:
        _title_in(X, sv, t)
    cfg = {"cards": cards, "yL": round(y_line, 1), "xa": round(xa, 1), "xb": round(xb, 1), "floor": round(floor_y, 1), "then": then,
           "tS": round(tS, 3), "land": round(land, 3), "surv": surv, "lanes": lanes, "laneW": round(lane_w, 1),
           "vpx": round(vpx, 1), "vpy": round(vpy, 1), "plotTop": round(plot_top, 1)}
    js = ("const C=" + _cfg(cfg) + ";"
          "const ru=q('.cl-ru'), tks=qa('.cl-tk'), zone=q('.cl-zone'), c0=q('.cl-c0'), c1=q('.cl-c1'), gl=q('.cl-gl'), sw=q('.cl-sweep'), lab=q('.cl-lab'), trk=q('.cl-trk'), stp=q('.cl-stp');"
          "const cds=qa('.cl-cd'), sqs=qa('.cl-cd .cl-sq'), dashes=qa('.cl-dash');"
          "const by=(sel,i)=>qa(sel+'[data-i=\"'+i+'\"]');"
          "const L=C.xb-C.xa;"
          "const draw=(T)=>{"
          "ru.setAttribute('stroke-dashoffset','0');"
          "tks.forEach((e,k)=>{e.setAttribute('opacity','1');});"
          "const ul=0.86+0.14*eo(T/0.4); c0.setAttribute('width',(L/2*ul+1).toFixed(1)); c1.setAttribute('x',(C.xb-L/2*ul-1).toFixed(1)); c1.setAttribute('width',(L/2*ul+1).toFixed(1));"
          "gl.setAttribute('opacity',(Math.max(0,1-Math.abs(T-0.1)/0.4)).toFixed(3));"
          "zone.setAttribute('opacity',(0.6+0.4*eo(T/0.5)).toFixed(3));"
          "lab.style.opacity='1';"
          # a highlight runs along the lit line every 2.2 s (keeps the line alive in the holds)
          "{const ph=((T-1.0)%2.2+2.2)%2.2/1.1; if(T>1.0&&ph<1){sw.setAttribute('cx',(C.xa+L*ph).toFixed(1)); sw.setAttribute('opacity',(Math.sin(Math.PI*ph)*0.9).toFixed(3));} else sw.setAttribute('opacity','0');}"
          "C.cards.forEach((c,i)=>{"
          " const el=cds[i], sq=sqs[i]; let y, sy=1, vis=1;"
          " if(T<c.ts){ y=c.y0; vis=0; }"
          " else if(T<c.tc){ const u=T-c.ts; y=Math.min(c.contact, c.y0+0.5*c.g*u*u); }"
          " else if(c.pass){ const u=T-c.tc, tb=0.26, hb=Math.min(34,(c.contact-c.y0)*0.03);"
          "  y=c.contact-(u<tb?4*hb*(u/tb)*(1-u/tb):0);"
          "  sy=1-0.13*Math.max(0,1-u/0.07)*(u<0.07?1:0)-0.05*Math.max(0,1-Math.abs(u-tb)/0.06);"
          "  by('.cl-sh',i).forEach(e=>e.style.transform='scaleX('+eo(u/0.25).toFixed(3)+')');"
          "  by('.cl-gd',i).forEach(e=>e.setAttribute('opacity',eo((u-0.1)/0.3).toFixed(3)));"
          " }"
          " else { y=c.contact; vis=0; }"
          " if(!c.pass){ const u=T-c.tc;"
          "  by('.cl-ck',i).forEach(e=>{ e.setAttribute('opacity', (u>=0&&u<0.11)?'1':'0'); e.setAttribute('stroke-dashoffset',(1-eo(u/0.06)).toFixed(3)); });"
          "  if(u>=0&&u<0.08){ vis=1; sy=1-0.06*u/0.08; }"
          "  const pcs=by('.cl-pc',i); const v0=Math.sqrt(2*c.g*Math.max(40,c.contact-c.y0))*0.3;"
          "  pcs.forEach((e,k)=>{ const pc=c.pieces[k]; const tau=u-0.08; if(tau<0){ e.setAttribute('opacity','0'); e.style.display='none'; return; } e.style.display='';"
          "   const ts=(-v0+Math.sqrt(v0*v0+2*c.g*Math.max(1,pc.dmax)))/c.g; const tt=Math.min(tau,ts);"
          "   let dy=v0*tt+0.5*c.g*tt*tt; let dx=pc.vx*tt; if(tau>ts){ dx+=pc.vx*0.14*(1-Math.exp(-(tau-ts)/0.14)); dy=pc.dmax; }"
          "   const rot=pc.wr*tt;"
          "   e.setAttribute('opacity','1'); e.setAttribute('transform','translate('+(c.x+dx).toFixed(1)+' '+(C.yL-c.h+dy).toFixed(1)+') rotate('+rot.toFixed(1)+' '+pc.cx+' '+pc.cy+')'); });"
          "  by('.cl-gh',i).forEach(e=>e.setAttribute('opacity',(eo((u-0.25)/0.4)).toFixed(3)));"
          "  by('.cl-gh2',i).forEach(e=>e.setAttribute('opacity',(0.5*eo((u-0.25)/0.4)).toFixed(3)));"
          " }"
          " let x=c.x, sc=1, op=vis;"
          # the start sequence for the survivors
          " if(c.pass && C.then==='start' && T>C.tS+0.3){ const k=C.surv.indexOf(i); const lx=C.lanes[k]; const scl=Math.min(1,(C.laneW-16)/c.w);"
          "  const ug=ei((T-C.tS-0.35)/0.45); const bx=lerp(c.x+c.w/2, lx, ug), byy=lerp(c.contact, C.yL, ug); sc=lerp(1,scl,ug);"
          "  if(T>C.tS+0.8&&T<C.tS+0.95){ sy=1-0.1*Math.sin(Math.PI*c01((T-C.tS-0.8)/0.15)); }"
          "  let fx=bx, fy=byy; if(T>=C.tS+0.95){ const s_=ein((T-C.tS-0.95)/0.55); fx=lerp(lx, C.vpx+(lx-C.vpx)*0.2, s_); fy=lerp(C.yL, C.vpy+60, s_); sc=scl*(1-0.82*s_); sy=1+0.08*s_; op=1-ss(0.4,0.75,s_); }"
          "  x=fx-c.w*sc/2; y=fy; }"
          " el.setAttribute('transform','translate('+x.toFixed(1)+' '+(y-c.h*sc).toFixed(1)+') scale('+sc.toFixed(4)+')');"
          " el.setAttribute('opacity',op.toFixed(3)); el.style.display=op<0.01?'none':'';"
          " sq.setAttribute('transform','translate('+(c.w/2)+' '+c.h+') scale('+(2-sy).toFixed(4)+' '+sy.toFixed(4)+') translate('+(-c.w/2)+' '+(-c.h)+')');"
          " const top_=el.querySelector('.cl-top'); if(top_) top_.setAttribute('opacity', (c.pass&&T>=c.tc)?'1':'0');"
          "});"
          "if(trk){ const ur=ei((T-C.tS)/0.5); trk.style.transform='scaleY('+ur.toFixed(4)+')'; trk.setAttribute('opacity',c01(ur*1.5).toFixed(3));"
          " const fade=1-0.7*ss(C.tS,C.tS+0.5,T); ru.setAttribute('opacity',fade.toFixed(3)); tks.forEach(e=>e.style.opacity=fade.toFixed(3));"
          " qa('.cl-sh,.cl-gd').forEach(e=>e.style.opacity=(1-ss(C.tS+0.3,C.tS+0.7,T)).toFixed(3));"
          " dashes.forEach(e=>e.setAttribute('stroke-dashoffset',(Math.max(0,T-C.tS-0.9)*160).toFixed(1))); }"
          "if(stp){ const u=T-C.land; if(u<0){ stp.style.opacity='0'; } else { const k=e5(u/0.18); stp.style.opacity=c01(u/0.06).toFixed(3);"
          " stp.style.transform='scale('+(1.35-0.35*k+0.012*Math.sin(Math.max(0,u-0.3)*2.4)).toFixed(4)+') rotate('+(-7+3*k).toFixed(2)+'deg)'; } }"
          "};")
    _driver(X, s, t, d, js)
    X.sfx(t + 0.05, "whoosh_soft", 0.3, at="hit")
    for c in cards:
        if c["pass"]:
            X.sfx(t + c["tc"], "hit", 0.25, at="hit")
        else:
            X.sfx(t + c["tc"], "glitch", 0.3, at="hit")
    if then == "start":
        X.sfx(t + tS + 0.95, "whoosh", 0.35)
    X.sfx(t + land, "slam", 0.45, at="hit")
    A.hold_push(X, sv, t + land + 0.2, t + d, 1.03 if P else 1.04, origin=("70% 11%" if P else "50% 10%"))



# ================================================================================================ signal_trace
TRACE_CSS = r"""
.m7-root .st-ro { position:absolute; }
.m7-root .st-ro .nm { font-family:var(--f-body); font-weight:800; line-height:1.22; }
.m7-root .st-ro .nm .sl { display:block; white-space:nowrap; }
.m7-root .st-ro .vv { font-family:var(--f-num, var(--f-display)); font-weight:900; line-height:1; white-space:nowrap; font-variant-numeric:tabular-nums; transform-origin:0% 80%; }
.m7-root .st-ro .vv .u { font-family:var(--f-body); font-weight:900; }
.m7-root .st-ro .bl { font-family:var(--f-body); font-weight:700; white-space:nowrap; line-height:1.2; }
.m7-root .st-bd { position:absolute; font-family:var(--f-body); font-weight:900; white-space:nowrap; line-height:1; border-radius:10px; padding:12px 18px 14px; }
.m7-root .st-pn { position:absolute; overflow:hidden; }
"""


def _token_color(X, pal, v, dflt):
    if not v:
        return dflt
    s = str(v)
    if _hex(s):
        return s
    tok = X.S.get("tokens", {})
    if s in tok and _hex(tok[s]):
        return tok[s]
    if s in pal and _hex(pal[s]):
        return pal[s]
    return dflt


def signal_trace(X, cid, t, d, p):
    """实时波形 Signal Trace: a live trace sweeps a dark panel at constant speed — a three-layer glowing line that fades
    (phosphor, 1.2 s) behind the pen, a 4 % erase gap ahead of it, a strictly periodic wave. Heights are measured up from
    the zero line: the normal wave peaks at `value`, and for one cycle at the cue the wave peaks at `peak` (so the spike
    is exactly peak / value times the normal height). The readout rolls from value to peak and locks with one flash;
    a badge with the multiple drops on the spike. 9:16: readout on top, the panel runs full width to the bottom edge.
    16:9: a wide panel, readout on the right."""
    F_ = "signal_trace"
    P = X.portrait
    W, H = X.W, X.H
    pal, mark = _colors(X, p)
    pts = p.get("points")
    kind = A.choice(F_, p, "kind", ["ecg", "seismo", "tick", "points"], "points" if pts else "tick")
    peak = _num(F_, p.get("peak"), "peak")
    value = _num(F_, p.get("value"), "value")
    if peak is None or value is None:
        A.need(F_, t, p, ["peak（尖峰那一刻的读数，如 8.19）", "value（平时的读数，如 2.35；波形高度按它和 peak 的比例画）"])
        peak = peak or 3.0
        value = value or 1.0
    if value <= 0 or peak <= 0:
        _err(F_, f"`value` 和 `peak` 都要大于 0（高度从零线往上量），现在 value={value}，peak={peak}")
    if peak < value:
        _err(F_, f"`peak`（{peak}）比 `value`（{value}）还小——这个效果画的是向上的尖峰；下跌请换 `then_now` 或 `stamp_compare`")
    plist = None
    if kind == "points":
        if not isinstance(pts, list) or len(pts) < 3:
            _err(F_, "`points` 要一列至少 3 个数字（一个周期的读数，循环播放）")
        plist = []
        for i, v in enumerate(pts):
            fv = _num(F_, v, f"points[{i}]")
            if fv is None or fv < 0:
                _err(F_, f"`points` 第 {i + 1} 个不是非负数字：{v!r}")
            plist.append(fv)
        mx = max(plist) or 1.0
        plist = [round(v / mx, 4) for v in plist]          # the cycle's own peak reads as `value`
    unit = str(p.get("unit") or "")
    dec = int(p["dec"]) if p.get("dec") is not None else max(_dec_of(p.get("peak")), _dec_of(p.get("value")))
    name = str(p.get("name") or "")
    peak_label = str(p.get("peak_label") or "")
    base_label = str(p.get("base_label") or f"平时 {A.fmt(value, dec)}{unit}")
    ratio = peak / value
    col = _token_color(X, pal, p.get("color"), pal.get("accent", "#e2321f"))
    bg = pal.get("bg", "#111")
    fg = pal.get("fg", "#fff")
    if _dark(pal):
        panel = _mix(bg, "#000000", 0.4)
    else:
        panel = _mix(fg, bg, 0.06) if _lum(fg) < 0.1 else "#14161b"
    if _contrast(col, panel) < 3.2:
        col = _mix(col, "#ffffff", 0.45)
    hot = _mix(col, "#ffffff", 0.6)

    # ---- layout
    if P:
        y = P_TOP
        th_html, th_h = _title(X, p, 60, y, 900)
        if th_h:
            y += th_h + 18
        nm_px, nm_l = (_fit(name, 900, 60, 44, 2, lh=1.22) if name else (60, []))
        nm_h = nm_px * 1.22 * len(nm_l)
        v_txt_max = A.fmt(peak, dec)
        n_px = min(330.0, 860.0 / max(0.6, FT.width(v_txt_max) * 1.05 + (FT.width(unit) * 0.4 + 0.1 if unit else 0)))
        bl_px = 44
        ro_x = 60.0
        ro_y = y
        ro_w = 920.0
        ro_h = nm_h + 14 + n_px * 0.22 + n_px * 0.96 + 16 + bl_px * 1.2
        pan_y0 = max(ro_y + ro_h + 36, 900.0)
        pan = (0.0, pan_y0, float(W), float(H))
        yZ = H - 110.0
        a_top = pan_y0 + 120
    else:
        th_html, th_h = _title(X, p, 70, L_TOP, 1250)
        pan_y0 = (L_TOP + th_h + 20) if th_h else 100.0
        pan = (60.0, max(110.0, pan_y0), 1330.0, H - 50.0)
        yZ = pan[3] - 70
        a_top = pan[1] + 110
        nm_px, nm_l = (_fit(name, 480, 46, 34, 3, lh=1.22) if name else (46, []))
        nm_h = nm_px * 1.22 * len(nm_l)
        v_txt_max = A.fmt(peak, dec)
        n_px = min(230.0, 440.0 / max(0.6, FT.width(v_txt_max) * 1.05 + (FT.width(unit) * 0.4 + 0.1 if unit else 0)))
        bl_px = 36
        ro_x = 1390.0
        ro_w = 490.0
        ro_h = nm_h + 14 + n_px * 0.22 + n_px * 0.96 + 16 + bl_px * 1.2
        ro_y = max(pan[1] + 40, (pan[1] + pan[3]) / 2 - ro_h / 2 - 60)
    amax = yZ - a_top
    a0 = min(amax / ratio, amax * 0.42)
    clipped = False
    if a0 < 14:
        a0 = 14.0
        clipped = True
        _warn(f"{F_}：peak 是 value 的 {ratio:.0f} 倍，平时的波形只剩 14 px 高、尖峰顶部被截断（画面上标了截断号）")
    ap = min(a0 * ratio, amax)

    # ---- timing
    pc = {"ecg": 0.8, "seismo": 0.42, "tick": 0.6, "points": 0.9}[kind]
    t_pk = _cue(X, p, "at", t, t + d * 0.45) - t
    t_pk = max(1.0, min(t_pk, d - 1.3))
    t_lock = t_pk + 0.5
    sweep = 2.8

    # ---- svg: graticule, zero line, the two reference levels
    px0, py0, px1, py1 = pan
    pw = px1 - px0
    ph_ = py1 - py0
    grid = ""
    gstep = 90
    gx = px0 + (pw % gstep) / 2
    while gx <= px1:
        grid += f'<line x1="{gx:.1f}" y1="{py0:.1f}" x2="{gx:.1f}" y2="{py1:.1f}"/>'
        gx += gstep
    gy = yZ
    while gy >= py0:
        grid += f'<line x1="{px0:.1f}" y1="{gy:.1f}" x2="{px1:.1f}" y2="{gy:.1f}"/>'
        gy -= gstep
    rad = 0 if P else 18
    sid = f"st_{cid}"
    svg = (f'<svg class="m7-svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>'
           f'<radialGradient id="{sid}g"><stop offset="0" stop-color="#fff"/><stop offset=".35" stop-color="{hot}" stop-opacity=".85"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
           f'<linearGradient id="{sid}v" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{_mix(panel, col, 0.10)}"/><stop offset="1" stop-color="{panel}"/></linearGradient></defs>'
           f'<rect x="{px0:.1f}" y="{py0:.1f}" width="{pw:.1f}" height="{ph_:.1f}" rx="{rad}" fill="url(#{sid}v)"/>'
           f'<g stroke="{_mix(panel, "#ffffff", 0.11)}" stroke-width="1.5">{grid}</g>'
           f'<line x1="{px0:.1f}" y1="{yZ:.1f}" x2="{px1:.1f}" y2="{yZ:.1f}" stroke="{_mix(panel, "#ffffff", 0.35)}" stroke-width="3"/>'
           f'<line class="st-base" x1="{px0:.1f}" y1="{yZ - a0:.1f}" x2="{px1:.1f}" y2="{yZ - a0:.1f}" stroke="{_mix(panel, "#ffffff", 0.45)}" stroke-width="2" stroke-dasharray="10 10"/>'
           f'<line class="st-pk" x1="{px0:.1f}" y1="{yZ - ap:.1f}" x2="{px1:.1f}" y2="{yZ - ap:.1f}" stroke="{col}" stroke-width="2.5" stroke-dasharray="12 10" opacity="0"/>'
           f'<circle class="st-hd" r="44" fill="url(#{sid}g)"/><circle class="st-hd2" r="7" fill="#ffffff"/></svg>')
    cv = f'<canvas class="m7-cv st-cv" width="{int(pw)}" height="{int(ph_)}" style="left:{px0:.0f}px; top:{py0:.0f}px; width:{pw:.0f}px; height:{ph_:.0f}px"></canvas>'

    # ---- readout + badge
    inner = ""
    if nm_l:
        inner += '<div class="nm" style="font-size:%dpx; color:%s">' % (nm_px, fg)
        for ln in nm_l:
            inner += f'<span class="sl">{X.rich(ln)}</span>'
        inner += "</div>"
    u_html = f'<span class="u" style="font-size:{n_px * 0.34:.0f}px; margin-left:{n_px * 0.05:.0f}px">{X.rich(unit)}</span>' if unit else ""
    X.used_text.update(A.fmt(value, dec) + A.fmt(peak, dec) + "0123456789,.")
    inner += (f'<div class="vv" style="font-size:{n_px:.0f}px; color:{mark}; margin-top:{14 + n_px * 0.22:.0f}px"><span class="st-v">{A.fmt(value, dec)}</span>{u_html}</div>'
              f'<div class="bl" style="font-size:{bl_px}px; color:{pal.get("muted", fg)}; margin-top:16px">{X.rich(base_label)}</div>')
    ro = f'<div class="st-ro" style="left:{ro_x:.0f}px; top:{ro_y:.0f}px; width:{ro_w:.0f}px">{inner}</div>'
    bd_txt = (peak_label + "  " if peak_label else "") + f"×{ratio:.1f}"
    bd_px = 48 if P else 38
    bd_w = _tw(bd_txt, bd_px) + 40
    bd = f'<div class="st-bd" style="font-size:{bd_px}px; background:{col}; color:{_ink_on(col)}; opacity:0">{X.rich(bd_txt)}</div>'
    brk = ""
    if clipped:
        brk = f'<div class="st-bd st-brk" style="font-size:{bd_px}px; background:transparent; color:{col}; opacity:0">≈</div>'

    _css(X, "fx-m7-trace", TRACE_CSS)
    body = f'<div class="f2-body m7-root str">{svg}{cv}{th_html}{ro}{bd}{brk}</div>'
    s, _k = A.stage(X, cid, t, d, p, body)
    sv = f"{s} .str"
    if th_html:
        _title_in(X, sv, t)
    # the spike's x: the pen stands at 52 % of the panel at the peak moment
    xs_frac = 0.52
    cfg = {"kind": kind, "pts": plist, "pc": pc, "tpk": round(t_pk, 3), "tlock": round(t_lock, 3), "sweep": sweep,
           "px0": px0, "py0": py0, "pw": pw, "yZ": round(yZ, 1), "a0": round(a0, 2), "ap": round(ap, 2), "xs": xs_frac,
           "col": col, "hot": hot, "v0": value, "v1": peak, "dec": dec, "bdw": round(bd_w, 1), "bdh": round(bd_px + 26, 1),
           "P": 1 if P else 0, "clip": clipped, "W": W}
    js = ("const C=" + _cfg(cfg) + ";"
          "const cv=q('.st-cv'), cx=cv.getContext('2d'), hd=q('.st-hd'), hd2=q('.st-hd2'), pk=q('.st-pk'), vv=q('.st-v'), vbox=q('.vv'), bd=q('.st-bd'), brk=q('.st-brk');"
          "const spd=C.pw/C.sweep, gap=C.pw*0.04;"
          "const g=(x)=>Math.exp(-x*x);"
          "const base=(ph)=>{ const k=C.kind;"
          " if(k==='ecg'){ return 0.13*g((ph-0.2)/0.035)-0.10*g((ph-0.375)/0.012)+1.0*g((ph-0.42)/0.014)-0.22*g((ph-0.455)/0.012)+0.26*g((ph-0.66)/0.05)+0.02; }"
          " if(k==='seismo'){ return 0.32+0.2*Math.abs(Math.cos(2*Math.PI*7*(ph-0.5)))*(0.6+0.4*Math.cos(2*Math.PI*(ph-0.5)))+0.08*Math.cos(2*Math.PI*3*(ph-0.5)); }"
          " if(k==='points'){ const n=C.pts.length, f=ph*n, i=Math.floor(f)%n, j=(i+1)%n, u=f-Math.floor(f); return lerp(C.pts[i],C.pts[j],u); }"
          " return 0.6+0.3*Math.cos(2*Math.PI*(ph-0.5))+0.1*Math.cos(6*Math.PI*(ph-0.5)); };"
          "const bump=(ph)=>{ const k=C.kind; if(k==='ecg') return g((ph-0.42)/0.014);"
          " if(k==='seismo') return g((ph-0.5)/0.13)*Math.abs(Math.cos(2*Math.PI*9*(ph-0.5)));"
          " return g((ph-0.5)/0.085); };"
          "const pkph=(C.kind==='ecg')?0.42:(C.kind==='points'?(C.pts.indexOf(Math.max.apply(null,C.pts))/C.pts.length):0.5);"
          "const cyc0=C.tpk-pkph*C.pc;"
          "const h=(tx)=>{ const r=(tx-cyc0)/C.pc, k=Math.floor(r), ph=r-k; let v=C.a0*base(ph); if(k===0) v+=(C.ap-C.a0*base(pkph))*(C.kind==='points'?g((ph-pkph)/0.05):bump(ph)); return v; };"
          "const penx=(T)=>{ let u=(C.xs*C.pw+(T-C.tpk)*spd)%C.pw; if(u<0) u+=C.pw; return u; };"
          "const draw=(T)=>{"
          " cx.clearRect(0,0,cv.width,cv.height); const xp=penx(T); const oy=C.py0;"
          " const layers=[[7,0.25,C.col],[2.8,1,C.col],[1.1,1,C.hot]];"
          " cx.lineCap='round'; cx.lineJoin='round';"
          " const step=2; const pts=[];"
          " for(let x=0;x<=C.pw;x+=step){ let back=(xp-x)%C.pw; if(back<0) back+=C.pw; if(back>C.pw-gap){ pts.push(null); continue; }"
          "  const age=back/spd; const tx=T-age; const a=Math.max(0.26,1-age/1.2); pts.push([x, C.yZ-oy-h(tx), a]); }"
          " cx.fillStyle=C.col; const zy=C.yZ-oy; for(let i=1;i<pts.length;i++){ const p0=pts[i-1], p1=pts[i]; if(!p0||!p1) continue; cx.globalAlpha=0.13*p1[2]; cx.beginPath(); cx.moveTo(p0[0],zy); cx.lineTo(p0[0],p0[1]); cx.lineTo(p1[0],p1[1]); cx.lineTo(p1[0],zy); cx.closePath(); cx.fill(); }"
          " for(const [lw,la,lc] of layers){ cx.strokeStyle=lc; cx.lineWidth=lw;"
          "  for(let i=1;i<pts.length;i++){ const p0=pts[i-1], p1=pts[i]; if(!p0||!p1) continue; if(Math.abs(p1[0]-p0[0])>step*1.5) continue;"
          "   cx.globalAlpha=la*p1[2]; cx.beginPath(); cx.moveTo(p0[0],p0[1]); cx.lineTo(p1[0],p1[1]); cx.stroke(); } }"
          " cx.globalAlpha=1;"
          " const hy=C.yZ-h(T); hd.setAttribute('cx',(C.px0+xp).toFixed(1)); hd.setAttribute('cy',hy.toFixed(1)); hd2.setAttribute('cx',(C.px0+xp).toFixed(1)); hd2.setAttribute('cy',hy.toFixed(1));"
          # readout: base value until the peak, rolls to the peak, locks with one flash
          " const ur=c01((T-C.tpk)/(C.tlock-C.tpk)); const v=lerp(C.v0,C.v1,1-Math.pow(1-ur,3)); const s_=fmt(v,C.dec); if(vv.textContent!==s_) vv.textContent=s_;"
          " const fl=Math.max(0,1-Math.abs(T-C.tlock)/0.18); vbox.style.transform='scale('+(1+0.06*fl).toFixed(4)+')'; vbox.style.filter='brightness('+(1+0.7*fl).toFixed(3)+')';"
          " pk.setAttribute('opacity',(0.85*eo((T-C.tpk)/0.3)).toFixed(3));"
          # the badge drops on the spike's column
          " const sx=C.px0+C.xs*C.pw, sy=C.yZ-C.ap; const ub=T-C.tlock+0.1;"
          " let bx=sx-C.bdw/2; const lim=C.P?(960-C.bdw):(C.px0+C.pw-C.bdw-20); bx=Math.min(Math.max(bx,C.px0+20),lim);"
          " if(ub<0){ bd.style.opacity='0'; } else { const k=bo(ub/0.35); bd.style.opacity=c01(ub/0.08).toFixed(3); bd.style.left=bx.toFixed(1)+'px'; bd.style.top=(sy-C.bdh-28-60*(1-k)).toFixed(1)+'px'; }"
          " if(brk){ brk.style.opacity=bd.style.opacity; brk.style.left=(sx+30).toFixed(1)+'px'; brk.style.top=(sy+10).toFixed(1)+'px'; }"
          "};")
    _driver(X, s, t, d, js)
    X.sfx(t + t_pk, "hit", 0.4, at="hit")
    _ticks(X, t + t_pk, t + t_lock, 4)
    X.sfx(t + t_lock, "pop", 0.4, at="hit")
    A.hold_push(X, sv, t, t + d, 1.04 if P else 1.05, origin=("70% 11%" if P else "50% 10%"))



# ================================================================================================ arc_progress
ARC_CSS = r"""
.m7-root .ap-t { position:absolute; text-align:center; white-space:nowrap; }
.m7-root .ap-t .sl { display:block; white-space:nowrap; }
.m7-root .ap-v { position:absolute; text-align:center; font-family:var(--f-num, var(--f-display)); font-weight:900; line-height:1; white-space:nowrap; font-variant-numeric:tabular-nums; }
.m7-root .ap-v .u { font-family:var(--f-body); font-weight:900; }
.m7-root .ap-e { position:absolute; font-family:var(--f-body); font-weight:800; white-space:nowrap; line-height:1.2; }
"""

DAY = {"dawn": ("#26336e", "#ff9f6e"), "noon": ("#0c3a8f", "#7cbcf2"), "dusk": ("#352665", "#ff7657")}


def arc_progress(X, cid, t, d, p):
    """日弧进度 Arc Progress: a dashed semicircle from sunrise to sunset; a glowing sun travels along it BY ANGLE to the
    value (angle = 180° × (value − from) / (to − from)), the passed arc turning solid, its halo lighting the arc under it.
    The sky behind follows the sun (warm at both ends, deep blue at noon) and the hills below take the light; the
    readout inside the arc rolls in step with the sun. 9:16: the arc spans the width with the hills running to the
    bottom edge. 16:9: centred, labels under its ends."""
    F_ = "arc_progress"
    P = X.portrait
    W, H = X.W, X.H
    pal, mark = _colors(X, p)
    value = _num(F_, p.get("value"), "value")
    if value is None:
        A.need(F_, t, p, ["value（走到哪里，如 40.9；from/to 默认 0–100）"])
        value = 50.0
    frm = _num(F_, p.get("from"), "from")
    to = _num(F_, p.get("to"), "to")
    if frm is None:
        frm = 0.0
    if to is None:
        to = 100.0
    if to == frm:
        _err(F_, f"`from` 和 `to` 不能相等（现在都是 {frm}）")
    u = (value - frm) / (to - frm)
    if u < 0 or u > 1:
        _warn(f"{F_}：value {value} 不在 {frm}–{to} 之间，太阳停在弧的端点")
        u = max(0.0, min(1.0, u))
    unit = str(p.get("unit") or "")
    dec = int(p["dec"]) if p.get("dec") is not None else _dec_of(p.get("value"))
    labels = p.get("labels")
    if labels is None:
        labels = [f"{A.fmt(frm, _dec_of(p.get('from')))}{unit}", f"{A.fmt(to, _dec_of(p.get('to')))}{unit}"]
    if not isinstance(labels, list) or len(labels) != 2:
        _err(F_, "`labels` 要两项：[起点的字, 终点的字]，如 [\"日出\", \"日落\"]")
    name = str(p.get("name") or "")
    palette = A.choice(F_, p, "palette", ["day", "style"], "day")
    bg = pal.get("bg", "#111")
    fg = pal.get("fg", "#fff")
    acc = pal.get("accent", "#e2321f")
    if palette == "day":
        keys = DAY
        ink = "#ffffff"
    else:
        keys = {"dawn": (_mix(bg, acc, 0.5), _mix(bg, acc, 0.2)), "noon": (bg, _mix(bg, fg, 0.1)), "dusk": (_mix(bg, acc, 0.6), _mix(bg, acc, 0.3))}
        ink = fg
    sun = "#fff4cf" if palette == "day" else _mix(acc, "#ffffff", 0.35)

    if P:
        cx, cy, R = W / 2, 1200.0, 450.0
        y = P_TOP
        th_html, th_h = _title(X, p, 60, y, 900)
        if th_h:
            y += th_h + 16
        nm_px, nm_l = (_fit(name, 900, 60, 44, 2, lh=1.2) if name else (60, []))
        n_px = min(310.0, 2 * R * 0.76 / max(0.6, FT.width(A.fmt(value, dec)) * 0.95 + (FT.width(unit) * 0.4 if unit else 0)))
        n_base = cy - 64
        e_px = 44
        e_y = cy + 22
        ex = (60.0, 960.0)
    else:
        cx, cy, R = W / 2, 850.0, 560.0
        th_html, th_h = _title(X, p, 80, L_TOP, 1300)
        y = L_TOP + th_h + (14 if th_h else 6)
        nm_px, nm_l = (_fit(name, 1400, 48, 34, 1, lh=1.2) if name else (48, []))
        n_px = min(240.0, 2 * R * 0.62 / max(0.6, FT.width(A.fmt(value, dec)) * 0.95 + (FT.width(unit) * 0.4 if unit else 0)))
        n_base = cy - 60
        e_px = 36
        e_y = cy + 20
        ex = (cx - R - 40, cx + R + 40)
    th_html = th_html.replace('style="', f'style="color:{ink}; ', 1)      # on the sky, like the name
    nm_html = ""
    if nm_l:
        inner = "".join(f'<span class="sl">{X.rich(ln)}</span>' for ln in nm_l)
        nm_html = (f'<div class="ap-t ap-nm" style="left:{60 if P else 80}px; text-align:left; width:{W - 160}px; top:{y:.0f}px; font-family:var(--f-body); font-weight:800; font-size:{nm_px:.0f}px; '
                   f'line-height:1.2; color:{ink}; text-shadow:0 2px 14px rgba(0,0,0,.35)">{inner}</div>')
    u_html = f'<span class="u" style="font-size:{n_px * 0.36:.0f}px; margin-left:{n_px * 0.04:.0f}px">{X.rich(unit)}</span>' if unit else ""
    X.used_text.update("0123456789,.-" + A.fmt(value, dec))
    val_html = (f'<div class="ap-v" style="left:{cx - R:.0f}px; width:{2 * R:.0f}px; top:{n_base - n_px * 0.8:.0f}px; font-size:{n_px:.0f}px; color:{ink}; '
                f'text-shadow:0 4px 26px rgba(0,0,0,.28)"><span class="ap-n">{A.fmt(frm, dec)}</span>{u_html}</div>')
    e_html = (f'<div class="ap-e" style="left:{ex[0]:.0f}px; top:{e_y:.0f}px; font-size:{e_px}px; color:{ink}; opacity:0">{X.rich(labels[0])}</div>'
              f'<div class="ap-e" style="left:{ex[1] - _tw(labels[1], e_px) - 4:.0f}px; top:{e_y:.0f}px; font-size:{e_px}px; color:{ink}; opacity:0">{X.rich(labels[1])}</div>')

    # hills: three seeded silhouettes under the horizon (their colour follows the sky)
    rng = random.Random(_seed(F_, cid))
    hills = ""
    for k in range(3):
        y0 = cy + (k * 0.22 + 0.02) * (H - cy)
        ptsx = []
        n = 14
        ph1 = rng.uniform(0, 6.28)
        ph2 = rng.uniform(0, 6.28)
        amp = (H - cy) * (0.10 + 0.05 * k)
        for i in range(n + 1):
            x = -20 + (W + 40) * i / n
            yy = y0 - amp * (0.5 + 0.35 * math.sin(i * 0.9 + ph1) + 0.15 * math.sin(i * 2.3 + ph2))
            ptsx.append((x, yy))
        dpath = f"M -20 {H + 10} L " + " L ".join(f"{a:.1f} {b:.1f}" for a, b in ptsx) + f" L {W + 20} {H + 10} Z"
        hills += f'<path class="ap-h" data-k="{k}" d="{dpath}"/>'
    aid = f"ap_{cid}"
    # ticks every 10 % of the range
    tk = ""
    for i in range(11):
        th = math.pi * (1 - i / 10)
        r1 = R + 14
        r2 = R + (34 if i % 5 == 0 else 26)
        tk += f'<line x1="{cx + r1 * math.cos(th):.1f}" y1="{cy - r1 * math.sin(th):.1f}" x2="{cx + r2 * math.cos(th):.1f}" y2="{cy - r2 * math.sin(th):.1f}"/>'
    arc_d = f"M {cx - R:.1f} {cy:.1f} A {R:.1f} {R:.1f} 0 0 1 {cx + R:.1f} {cy:.1f}"
    clouds = ""
    for k in range(4):
        cw_ = rng.uniform(180, 320) * (1 if P else 1.3)
        cy_ = rng.uniform(0.18, 0.5) * cy
        clouds += f'<ellipse class="ap-cl" data-x="{rng.uniform(0, W):.0f}" data-s="{rng.uniform(8, 18):.1f}" cx="0" cy="{cy_:.0f}" rx="{cw_:.0f}" ry="{cw_ * 0.16:.0f}" fill="#ffffff" opacity=".12"/>'
    svg = (f'<svg class="m7-svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>'
           f'<linearGradient id="{aid}s" x1="0" y1="0" x2="0" y2="1"><stop class="ap-s0" offset="0" stop-color="{keys["dawn"][0]}"/><stop class="ap-s1" offset="1" stop-color="{keys["dawn"][1]}"/></linearGradient>'
           f'<radialGradient id="{aid}g"><stop offset="0" stop-color="#ffffff" stop-opacity=".95"/><stop offset=".25" stop-color="{sun}" stop-opacity=".6"/><stop offset="1" stop-color="{sun}" stop-opacity="0"/></radialGradient>'
           f'<filter id="{aid}b" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4"/></filter>'
           f'<filter id="{aid}c" x="-50%" y="-200%" width="200%" height="500%"><feGaussianBlur stdDeviation="22"/></filter>'
           f'<mask id="{aid}m"><path class="ap-mk" d="{arc_d}" fill="none" stroke="#fff" stroke-width="40" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1"/></mask></defs>'
           f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#{aid}s)"/>'
           f'<g filter="url(#{aid}c)">{clouds}</g>'
           f'<circle class="ap-hz" cx="0" cy="{cy:.0f}" r="{R * 0.9:.0f}" fill="url(#{aid}g)" opacity=".35"/>'
           f'<g mask="url(#{aid}m)"><path d="{arc_d}" fill="none" stroke="{ink}" stroke-opacity=".6" stroke-width="5" stroke-dasharray="3 15" stroke-linecap="round"/>'
           f'<g stroke="{ink}" stroke-opacity=".6" stroke-width="3">{tk}</g></g>'
           f'<path class="ap-pass" d="M {cx - R:.1f} {cy:.1f}" fill="none" stroke="{ink}" stroke-width="7" stroke-linecap="round"/>'
           f'<path class="ap-lit" d="M 0 0" fill="none" stroke="#ffffff" stroke-width="12" stroke-linecap="round" filter="url(#{aid}b)" opacity="0"/>'
           f'<g class="ap-hl">{hills}</g>'
           f'<line x1="0" y1="{cy:.1f}" x2="{W}" y2="{cy:.1f}" stroke="{ink}" stroke-opacity=".35" stroke-width="2"/>'
           f'<circle class="ap-halo" r="130" fill="url(#{aid}g)" opacity="0"/><circle class="ap-dot" r="27" fill="{sun}" stroke="#ffffff" stroke-width="4" opacity="0"/></svg>')
    _css(X, "fx-m7-arc", ARC_CSS)
    body = f'<div class="f2-body m7-root apr">{svg}{th_html}{nm_html}{val_html}{e_html}</div>'
    s, _k = A.stage(X, cid, t, d, {**p, "_under": keys["noon"][0]}, body)
    sv = f"{s} .apr"
    if th_html:
        _title_in(X, sv, t)
    land = _cue(X, p, "at", t, t + min(2.0, d * 0.45)) - t
    land = max(1.5, min(land, d - 0.6))
    m0 = land - 1.2
    hk = [_mix(keys["dawn"][1], "#000000", 0.42), _mix(keys["dawn"][1], "#000000", 0.6), _mix(keys["dawn"][1], "#000000", 0.76)]
    cfg = {"cx": cx, "cy": cy, "R": R, "u": u, "m0": round(m0, 3), "land": round(land, 3), "v0": frm, "v1": value, "dec": dec,
           "dawn": keys["dawn"], "noon": keys["noon"], "dusk": keys["dusk"], "W": W, "dark": [0.42, 0.6, 0.76]}
    js = ("const C=" + _cfg(cfg) + ";"
          "const s0=q('.ap-s0'), s1=q('.ap-s1'), mk=q('.ap-mk'), pas=q('.ap-pass'), lit=q('.ap-lit'), dot=q('.ap-dot'), halo=q('.ap-halo'), hz=q('.ap-hz'), num=q('.ap-n'), hs_=qa('.ap-h'), es=qa('.ap-e'), cls=qa('.ap-cl'), nm=q('.ap-nm');"
          "const pt=(u)=>{const th=Math.PI*(1-u); return [C.cx+C.R*Math.cos(th), C.cy-C.R*Math.sin(th)];};"
          "const sky=(u)=>{ const w=Math.sin(Math.PI*u); const e=u<0.5?C.dawn:C.dusk; return [mixc(e[0],C.noon[0],w), mixc(e[1],C.noon[1],w), e[1], C.noon[1], w]; };"
          "const draw=(T)=>{"
          " mk.setAttribute('stroke-dashoffset',(1-ei((T-0.1)/0.55)).toFixed(4));"
          " es.forEach((e,k)=>{ e.style.opacity=eo((T-0.45-k*0.1)/0.35).toFixed(3); });"
          ""
          " const k_=1-Math.pow(1-c01((T-C.m0)/(C.land-C.m0)),2.2); const uu=C.u*k_;"
          " const sk=sky(uu); s0.setAttribute('stop-color',sk[0]); s1.setAttribute('stop-color',sk[1]);"
          " { const e=uu<0.5?C.dawn[1]:C.dusk[1]; const A_=hx(e), B_=hx(C.noon[1]); hs_.forEach((el,k)=>{ const dk=C.dark[k]*(1-0.2*sk[4]); el.setAttribute('fill','rgb('+A_.map((x,i)=>Math.round((x+(B_[i]-x)*sk[4]*0.75)*(1-dk))).join(',')+')'); }); }"
          " const [x,y]=pt(uu);"
          " const th=Math.PI*(1-uu); pas.setAttribute('d','M '+(C.cx-C.R)+' '+C.cy+' A '+C.R+' '+C.R+' 0 0 1 '+x.toFixed(1)+' '+y.toFixed(1));"
          " pas.setAttribute('opacity', T<C.m0?'0':'1');"
          " const a1=Math.max(0,uu-0.045), a2=Math.min(1,uu+0.045); const [x1,y1]=pt(a1), [x2,y2]=pt(a2);"
          " lit.setAttribute('d','M '+x1.toFixed(1)+' '+y1.toFixed(1)+' A '+C.R+' '+C.R+' 0 0 1 '+x2.toFixed(1)+' '+y2.toFixed(1));"
          " const on=eo((T-C.m0+0.35)/0.35); lit.setAttribute('opacity',(0.75*on).toFixed(3));"
          " const pulse=Math.max(0,1-Math.abs(T-C.land)/0.3); const grow=1+0.15*ss(C.land-0.05,C.land+0.2,T);"
          " dot.setAttribute('cx',x.toFixed(1)); dot.setAttribute('cy',y.toFixed(1)); dot.setAttribute('r',(27*grow).toFixed(1)); dot.setAttribute('opacity',on.toFixed(3));"
          " halo.setAttribute('cx',x.toFixed(1)); halo.setAttribute('cy',y.toFixed(1)); halo.setAttribute('r',(130*grow*(1+0.25*pulse)+6*Math.sin(T*2.1)).toFixed(1)); halo.setAttribute('opacity',(on*(0.85+0.15*pulse)).toFixed(3));"
          " hz.setAttribute('cx',x.toFixed(1)); hz.setAttribute('opacity',(0.18+0.3*(1-sk[4])).toFixed(3));"
          " const v=lerp(C.v0,C.v1,k_); const s_=fmt(v,C.dec); if(num.textContent!==s_) num.textContent=s_;"
          " cls.forEach(e=>{ const x0=parseFloat(e.dataset.x), sp=parseFloat(e.dataset.s); let xx=(x0+T*sp)%(C.W+700); e.setAttribute('cx',(xx-350).toFixed(1)); });"
          "};")
    _driver(X, s, t, d, js)
    X.sfx(t + m0, "whoosh_soft", 0.3)
    _ticks(X, t + m0, t + land, 5)
    X.sfx(t + land, "bell", 0.35, at="hit")
    A.hold_push(X, sv, t + land + 0.1, t + d, 1.035 if P else 1.05, origin=("70% 11%" if P else "50% 10%"))


# ================================================================================================ phase_disc
PHASE_CSS = r"""
.m7-root .pd-nm { position:absolute; font-family:var(--f-body); font-weight:800; line-height:1.22; }
.m7-root .pd-nm .sl { display:block; white-space:nowrap; }
.m7-root .pd-v { position:absolute; font-family:var(--f-num, var(--f-display)); font-weight:900; line-height:1; white-space:nowrap; font-variant-numeric:tabular-nums; }
.m7-root .pd-v .u { font-weight:900; }
.m7-root .pd-no { position:absolute; font-family:var(--f-body); font-weight:700; line-height:1.25; white-space:nowrap; }
"""


def phase_disc(X, cid, t, d, p):
    """月相比例 Phase Disc: a share drawn as a moon phase. The lit part is the right half-disc plus or minus a half-
    ellipse whose x-radius is r·|1 − 2f|, so the illuminated AREA is exactly f of the disc. The disc condenses with faint
    craters, the soft terminator (8 px) sweeps from new moon to the value while the percentage counts in step, and a
    rim light closes around the lit limb on the landing. 9:16: the disc at about 40 % height, the number large below
    it, a moon glade on the water to the bottom edge whose width follows the share. 16:9: disc left, number right."""
    F_ = "phase_disc"
    P = X.portrait
    W, H = X.W, X.H
    pal, mark = _colors(X, p)
    raw = p.get("value")
    f = _num(F_, raw, "value")
    if f is None:
        A.need(F_, t, p, ["value（比例：0.88 或 \"88%\"）"])
        f = 0.5
    if (isinstance(raw, str) and "%" in raw) or f > 1:
        f = f / 100.0
    if f < 0 or f > 1:
        _err(F_, f"`value` 要在 0–1（或 0%–100%）之间，现在是 {raw!r}")
    dec = int(p["dec"]) if p.get("dec") is not None else max(0, _dec_of(raw) - (0 if (isinstance(raw, str) and "%" in raw) or (_num(F_, raw, "value") or 0) > 1 else 2))
    name = str(p.get("name") or "")
    note = str(p.get("note") or "")
    tone = A.choice(F_, p, "tone", ["moon", "accent"], "moon")
    bg = pal.get("bg", "#111")
    fg = pal.get("fg", "#fff")
    acc = pal.get("accent", "#e2321f")
    dark = _dark(pal)
    if tone == "moon":
        lit0, lit1 = "#ffffff", "#c9cfda"
    else:
        lit0, lit1 = _mix(acc, "#ffffff", 0.55), acc
    unlit = _mix(bg, "#ffffff", 0.09) if dark else _mix(fg, bg, 0.22)
    hot = _mix(lit0, acc, 0.15)

    if P:
        y = P_TOP
        th_html, th_h = _title(X, p, 60, y, 900)
        if th_h:
            y += th_h + 16
        nm_px, nm_l = (_fit(name, 900, 60, 44, 2, lh=1.22) if name else (60, []))
        nm_y = y
        y += nm_px * 1.22 * len(nm_l) + (10 if nm_l else 0)
        no_px = 44
        no_y = y
        if note:
            y += no_px * 1.25 + 10
        n_px = 300.0
        # digits end at about 0.97 em below the top of their line (0.24 em of it is empty); captions start near y 1335
        avail = 1300 - (y + 30) + 30 - 0.97 * 262
        r = max(190.0, min(300.0, avail / 2))
        cy = max(y + 30 + r, 760.0 if r >= 300 else y + 30 + r)
        cx = W / 2
        v_x, v_w = 60.0, 900.0
        v_top = cy + r - 30
        if v_top + n_px * 0.97 > 1300:
            n_px = max(200.0, (1300 - v_top) / 0.97)
        nm_x, nm_w, align, v_al = 60.0, 900.0, "left", "center"
    else:
        th_html, th_h = _title(X, p, 100, L_TOP, 1700)
        r = 370.0
        cx, cy = 600.0, 560.0 + th_h * 0.3
        nm_px, nm_l = (_fit(name, 760, 50, 34, 3, lh=1.22) if name else (50, []))
        no_px = 34
        n_px = 250.0
        block = nm_px * 1.22 * len(nm_l) + 20 + n_px * 0.9 + (no_px * 1.3 + 16 if note else 0)
        nm_y = cy - block / 2
        v_x, v_w = 1080.0, 780.0
        v_top = nm_y + nm_px * 1.22 * len(nm_l) + 20
        no_y = v_top + n_px * 0.9 + 16
        nm_x, nm_w, align, v_al = 1080.0, 780.0, "left", "left"
    pct = A.fmt(f * 100, dec)
    X.used_text.update("0123456789.%" + pct)
    nm_html = ""
    if nm_l:
        inner = "".join(f'<span class="sl">{X.rich(ln)}</span>' for ln in nm_l)
        nm_html = f'<div class="pd-nm" style="left:{nm_x:.0f}px; width:{nm_w:.0f}px; top:{nm_y:.0f}px; font-size:{nm_px:.0f}px; color:{fg}; text-align:{align}">{inner}</div>'
    no_html = ""
    if note:
        npx, _nl = _fit(note, nm_w, no_px, 30, 1)
        no_html = f'<div class="pd-no" style="left:{nm_x:.0f}px; width:{nm_w:.0f}px; top:{no_y:.0f}px; font-size:{npx:.0f}px; color:{pal.get("muted", fg)}; text-align:{align}">{X.rich(note)}</div>'
    v_html = (f'<div class="pd-v" style="left:{v_x:.0f}px; width:{v_w:.0f}px; top:{v_top:.0f}px; font-size:{n_px:.0f}px; color:{mark}; text-align:{v_al}">'
              f'<span class="pd-n">{A.fmt(0, dec)}</span><span class="u" style="font-size:{n_px * 0.5:.0f}px">%</span></div>')
    # craters
    rng = random.Random(_seed(F_, cid))
    cr = ""
    for k in range(10):
        a = rng.uniform(0, 6.283)
        rr = math.sqrt(rng.uniform(0.02, 0.8)) * r
        cs = rng.uniform(0.05, 0.16) * r
        x = cx + rr * math.cos(a)
        y_ = cy + rr * math.sin(a)
        cr += (f'<circle cx="{x:.1f}" cy="{y_:.1f}" r="{cs:.1f}" fill="#000" opacity=".09"/>'
               f'<circle cx="{x + cs * 0.12:.1f}" cy="{y_ + cs * 0.12:.1f}" r="{cs * 0.86:.1f}" fill="none" stroke="#fff" stroke-opacity=".08" stroke-width="2"/>')
    did = f"pd_{cid}"

    def cres(ko, ki):
        ro = r * ko
        return f"M {cx:.1f} {cy - ro:.1f} A {ro:.1f} {ro:.1f} 0 0 1 {cx:.1f} {cy + ro:.1f} A {r * ki:.1f} {ro:.1f} 0 0 0 {cx:.1f} {cy - ro:.1f} Z"

    rim_d = f"M {cx:.1f} {cy - r:.1f} A {r:.1f} {r:.1f} 0 0 1 {cx:.1f} {cy + r:.1f}"
    water = ""
    if P:
        hz = 1372.0
        rows = ""
        nrow = 24
        for k in range(nrow):
            yk = hz + 14 + (H - hz - 20) * (k / (nrow - 1)) ** 1.25
            rows += f'<rect class="pd-g" data-k="{k}" x="{cx:.0f}" y="{yk:.1f}" width="0" height="{3 + 6 * k / nrow:.1f}" rx="3" fill="{lit0}"/>'
        water = (f'<rect x="0" y="{hz:.0f}" width="{W}" height="{H - hz + 2:.0f}" fill="url(#{did}w)"/>'
                 f'<line x1="0" y1="{hz:.0f}" x2="{W}" y2="{hz:.0f}" stroke="{lit1}" stroke-opacity=".35" stroke-width="2"/><g class="pd-gl">{rows}</g>')
    svg = (f'<svg class="m7-svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>'
           f'<clipPath id="{did}c"><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}"/></clipPath>'
           f'<radialGradient id="{did}l" cx="{cx + r * 0.42:.1f}" cy="{cy - r * 0.25:.1f}" r="{r * 1.5:.1f}" gradientUnits="userSpaceOnUse">'
           f'<stop offset="0" stop-color="{lit0}"/><stop offset=".55" stop-color="{_mix(lit0, lit1, 0.6)}"/><stop offset="1" stop-color="{_mix(lit1, unlit, 0.35)}"/></radialGradient>'
           f'<radialGradient id="{did}h"><stop offset=".55" stop-color="{lit0}" stop-opacity=".35"/><stop offset="1" stop-color="{lit0}" stop-opacity="0"/></radialGradient>'
           f'<radialGradient id="{did}u" cx="{cx - r * 0.3:.1f}" cy="{cy - r * 0.3:.1f}" r="{r * 1.4:.1f}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{_mix(unlit, "#ffffff", 0.08)}"/><stop offset="1" stop-color="{_mix(unlit, "#000000", 0.25)}"/></radialGradient>'
           f'<linearGradient id="{did}w" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{_mix(bg, "#000000", 0.25) if dark else _mix(bg, fg, 0.16)}"/><stop offset="1" stop-color="{_mix(bg, "#000000", 0.5) if dark else _mix(bg, fg, 0.3)}"/></linearGradient>'
           f'<filter id="{did}b" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="4.5"/></filter>'
           f'<filter id="{did}r" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3"/></filter></defs>'
           f'{water}'
           f'<circle class="pd-halo" cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 1.45:.1f}" fill="url(#{did}h)" opacity="0"/>'
           f'<g class="pd-disc" style="transform-origin:{cx:.1f}px {cy:.1f}px"><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="url(#{did}u)"/>'
           f'<g clip-path="url(#{did}c)"><path class="pd-lit" d="M {cx} {cy}" fill="url(#{did}l)" filter="url(#{did}b)"/>{cr}</g>'
           f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" stroke="{lit1}" stroke-opacity=".18" stroke-width="2"/>'
           # frame 0: a rim light on the right limb, a crescent that thins out to nothing at both poles
           f'<g class="pd-r0"><g filter="url(#{did}b)" fill="#ffffff"><path d="{cres(0.985, 0.82)}" opacity=".2"/><path d="{cres(0.985, 0.87)}" opacity=".3"/><path d="{cres(0.985, 0.92)}" opacity=".6"/></g>'
           f'<path d="{cres(0.99, 0.955)}" fill="#ffffff"/></g>'
           f'<path class="pd-rim" d="{rim_d}" fill="none" stroke="{hot}" stroke-width="7" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1" filter="url(#{did}r)"/>'
           f'<path class="pd-rim2" d="{rim_d}" fill="none" stroke="#ffffff" stroke-width="2.5" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1"/></g></svg>')
    _css(X, "fx-m7-phase", PHASE_CSS)
    body = f'<div class="f2-body m7-root pdr">{svg}{th_html}{nm_html}{no_html}{v_html}</div>'
    s, _k = A.stage(X, cid, t, d, p, body)
    sv = f"{s} .pdr"
    if th_html:
        _title_in(X, sv, t)
    land = _cue(X, p, "at", t, t + min(2.0, d * 0.42)) - t
    land = max(1.6, min(land, d - 0.6))
    s0 = land - 1.4
    cfg = {"cx": cx, "cy": cy, "r": r, "f": f, "s0": round(s0, 3), "land": round(land, 3), "dec": dec, "P": 1 if P else 0}
    js = ("const C=" + _cfg(cfg) + ";"
          "const lit=q('.pd-lit'), rim=q('.pd-rim'), rim2=q('.pd-rim2'), r0=q('.pd-r0'), disc=q('.pd-disc'), halo=q('.pd-halo'), num=q('.pd-n'), gs=qa('.pd-g'), nm=q('.pd-nm'), no=q('.pd-no'), vv=q('.pd-v');"
          "const path=(f)=>{ if(f<=0.0005) return 'M '+C.cx+' '+C.cy; const rx=C.r*Math.abs(1-2*f); const sw=f<0.5?0:1;"
          " return 'M '+C.cx+' '+(C.cy-C.r)+' A '+C.r+' '+C.r+' 0 0 1 '+C.cx+' '+(C.cy+C.r)+' A '+rx.toFixed(2)+' '+C.r+' 0 0 '+sw+' '+C.cx+' '+(C.cy-C.r)+' Z'; };"
          "const draw=(T)=>{"
          " const a=0.9+0.1*eo(T/0.45); disc.style.opacity=a.toFixed(3); disc.style.transform='scale('+(1.04-0.04*eo(T/0.6)).toFixed(4)+')';"
          " vv.style.opacity=eo((T-0.3)/0.3).toFixed(3);"
          " const k=1-Math.pow(1-c01((T-C.s0)/(C.land-C.s0)),2.4); const f=C.f*k;"
          " lit.setAttribute('d',path(f)); r0.setAttribute('opacity',(1-ss(0.1,0.35,f)).toFixed(3));"
          " const s_=fmt(f*100,C.dec); if(num.textContent!==s_) num.textContent=s_;"
          " const ur=ei((T-C.land+0.05)/0.55); rim.setAttribute('stroke-dashoffset',(1-ur).toFixed(4)); rim2.setAttribute('stroke-dashoffset',(1-ur).toFixed(4));"
          " rim.setAttribute('opacity',(0.9+0.1*Math.sin(T*2.4)).toFixed(3));"
          " halo.setAttribute('opacity',(f*(0.8+0.12*Math.sin(T*1.7))).toFixed(3));"
          " const fl=Math.max(0,1-Math.abs(T-C.land)/0.2); vv.style.filter='brightness('+(1+0.5*fl).toFixed(3)+')';"
          " gs.forEach((e,i)=>{ const n=gs.length, z=i/(n-1); const w=(30+C.r*1.25*f)*(0.35+0.65*z)*(0.55+0.45*Math.abs(Math.sin(T*1.9+i*1.7))); const sx=Math.sin(T*1.3+i*0.8)*10*z;"
          "  e.setAttribute('x',(C.cx-w/2+sx).toFixed(1)); e.setAttribute('width',w.toFixed(1)); e.setAttribute('opacity',((0.2+0.7*f)*(1-0.45*z)*a).toFixed(3)); });"
          "};")
    _driver(X, s, t, d, js)
    X.sfx(t + s0, "whoosh_soft", 0.3)
    _ticks(X, t + s0, t + land, 5)
    X.sfx(t + land, "bell", 0.35, at="hit")
    A.hold_push(X, sv, t + land + 0.1, t + d, 1.035 if P else 1.05, origin=("70% 11%" if P else "50% 10%"))



# ================================================================================================ cluster_zoom
_CHINA = None
_DASH = []


def _china_rings():
    """the province outlines of the bundled China topojson as [(name, [ring [(lon, lat)…]…])…] (decoded once)."""
    global _CHINA
    if _CHINA is not None:
        return _CHINA
    d = json.loads((pathlib.Path(__file__).parent / "data" / "china-provinces-ne.topo.json").read_text(encoding="utf-8-sig"))
    sc = d["transform"]["scale"]
    tr = d["transform"]["translate"]
    arcs = []
    for a in d["arcs"]:
        x = 0
        y = 0
        pts = []
        for q in a:
            x += q[0]
            y += q[1]
            pts.append((x * sc[0] + tr[0], y * sc[1] + tr[1]))
        arcs.append(pts)

    def ring(ids):
        out = []
        for i in ids:
            if i >= 0:
                seg = arcs[i]
            else:
                seg = list(reversed(arcs[~i]))
            if out:
                seg = seg[1:]
            out.extend(seg)
        return out

    res = []
    dashes = []
    for g in d["objects"].get("ninedash", {}).get("geometries", []):
        if g.get("type") == "LineString":
            dashes.append(ring(g["arcs"]))
        elif g.get("type") == "MultiLineString":
            for ln in g["arcs"]:
                dashes.append(ring(ln))
    res_d = dashes
    for g in d["objects"]["provinces"]["geometries"]:
        rings = []
        if g["type"] == "Polygon":
            for r in g["arcs"]:
                rings.append(ring(r))
        elif g["type"] == "MultiPolygon":
            for poly in g["arcs"]:
                for r in poly:
                    rings.append(ring(r))
        res.append((g.get("properties", {}).get("name", ""), rings))
    _CHINA = res
    global _DASH
    _DASH = res_d
    return res


ZOOM_CSS = r"""
.m7-root .cz-card { position:absolute; border-radius:14px; padding:18px 24px 20px; box-sizing:border-box; white-space:nowrap; transform-origin:0% 100%; }
.m7-root .cz-card .a { font-family:var(--f-display); font-weight:900; line-height:1.1; }
.m7-root .cz-card .b { font-family:var(--f-body); font-weight:700; line-height:1.25; margin-top:6px; }
.m7-root .cz-nm { position:absolute; font-family:var(--f-body); font-weight:800; line-height:1.2; }
.m7-root .cz-nm .sl { display:block; white-space:nowrap; }
"""


def cluster_zoom(X, cid, t, d, p):
    """缩放聚散 Cluster Zoom: points on a map (the bundled China provinces when points carry lon/lat) sit in numbered
    bubbles whose AREA is proportional to their count. The camera zooms toward the target; positions are centre +
    offset × zoom, and at each level boundary the children slide out of their parent continuously (the parent's count
    rolls down as they leave, gooey necks while they part) until single pins, whose names fade in. The target pulses
    and its card opens. Clusters are single-linkage at a fixed on-screen radius per zoom level (nested by construction),
    computed at build time."""
    F_ = "cluster_zoom"
    P = X.portrait
    W, H = X.W, X.H
    pal, mark = _colors(X, p)
    raw = p.get("points")
    if not raw:
        A.need(F_, t, p, ["points（[{\"label\": \"上海\", \"lon\": 121.47, \"lat\": 31.23}, …] 或 x/y 取 0–1）"])
        raw = [{"label": "A", "x": 0.3, "y": 0.3}, {"label": "B", "x": 0.35, "y": 0.32}, {"label": "C", "x": 0.7, "y": 0.6}]
    if not isinstance(raw, list) or len(raw) < 3:
        _err(F_, "`points` 至少要 3 个点")
    if len(raw) > 200:
        _err(F_, f"`points` 最多 200 个，现在 {len(raw)} 个")
    geo = all(isinstance(q, dict) and q.get("lon") is not None and q.get("lat") is not None for q in raw)
    mp = A.choice(F_, p, "map", ["china", "none"], "china" if geo else "none")
    if mp == "china" and not geo:
        _err(F_, "`map: china` 要每个点都写 lon / lat（经纬度）")
    levels = int(A.number(F_, p, "levels", 3, 2, 4))
    unit = str(p.get("unit") or "个")
    name = str(p.get("name") or "")
    # ---- world coordinates (px at zoom 1)
    if geo:
        lat0 = 33.0
        kx = math.cos(math.radians(lat0))
        if P:
            k = W * 1.02 / (62 * kx)
        else:
            k = H * 0.86 / 36.0

        def proj(lon, lat):
            return ((lon - 104.0) * kx * k, -(lat - lat0) * k)
    else:
        def proj(x, y):
            return ((x - 0.5) * W, (y - 0.5) * H)
    pts = []
    for i, q in enumerate(raw):
        if not isinstance(q, dict) or not (q.get("label") or q.get("name")):
            _err(F_, f"`points` 第 {i + 1} 项要有 label")
        if geo:
            lon = _num(F_, q.get("lon"), "lon")
            lat = _num(F_, q.get("lat"), "lat")
            wx, wy = proj(lon, lat)
        else:
            x = _num(F_, q.get("x"), "x")
            y = _num(F_, q.get("y"), "y")
            if x is None or y is None:
                _err(F_, f"`points` 第 {i + 1} 项要 lon/lat 或 x/y（0–1）")
            wx, wy = proj(x, y)
        pts.append({"label": str(q.get("label") or q.get("name")), "x": wx, "y": wy})
    n = len(pts)
    labels = [q["label"] for q in pts]
    tgt = p.get("target")
    if tgt is None:
        # the densest point: most neighbours within a tenth of the spread
        span = max(max(q["x"] for q in pts) - min(q["x"] for q in pts), 1.0)
        best = 0
        bc = -1
        for i in range(n):
            c = sum(1 for j in range(n) if math.hypot(pts[i]["x"] - pts[j]["x"], pts[i]["y"] - pts[j]["y"]) < span * 0.1)
            if c > bc:
                bc = c
                best = i
        ti = best
    else:
        if str(tgt) not in labels:
            _err(F_, f"`target` {tgt!r} 不在 points 的 label 里（有：{'、'.join(labels[:12])}…）")
        ti = labels.index(str(tgt))
    # the region the camera lands on: `focus` labels, else the target and its nearest n/3 neighbours
    foc = p.get("focus")
    if foc:
        if not isinstance(foc, list):
            _err(F_, "`focus` 要是 label 列表")
        S = []
        for f_ in foc:
            if str(f_) not in labels:
                _err(F_, f"`focus` 里的 {f_!r} 不在 points 里")
            S.append(labels.index(str(f_)))
        if ti not in S:
            S.append(ti)
    else:
        kk = max(3, min(12, int(round(n / 3.0))))
        order = sorted(range(n), key=lambda j: math.hypot(pts[j]["x"] - pts[ti]["x"], pts[j]["y"] - pts[ti]["y"]))
        S = order[:kk]
    sx0 = min(pts[j]["x"] for j in S)
    sx1 = max(pts[j]["x"] for j in S)
    sy0 = min(pts[j]["y"] for j in S)
    sy1 = max(pts[j]["y"] for j in S)
    fx = (sx0 + sx1) / 2
    fy = (sy0 + sy1) / 2
    if P:
        z0 = 0.95 if mp == "china" else 1.12      # the opening frame holds the whole country, edge to edge
        zmax = min(0.70 * W / max(1.0, sx1 - sx0), 0.40 * H / max(1.0, sy1 - sy0))
        scr = (W / 2, 830.0)
        scr0 = (W / 2, 900.0)
    else:
        z0 = 1.0
        zmax = min(0.62 * W / max(1.0, sx1 - sx0), 0.62 * H / max(1.0, sy1 - sy0))
        scr = (W / 2, H / 2 + 30)
        scr0 = (W / 2, H / 2 + 40)
    zmax = max(z0 * 1.3, min(z0 * 16, zmax))
    if p.get("zoom") is not None:
        zmax = max(z0 * 1.5, A.number(F_, p, "zoom", zmax, 1.2, 40))
    if geo:
        c0 = proj(104.5, 35.5) if P else proj(104.0, 35.8)
    else:
        c0 = (0.0, 0.0)
    zs = [z0 * (zmax / z0) ** (lv / (levels - 1)) for lv in range(levels)]
    rpx = 120.0 if P else 100.0
    # ---- nested single-linkage clusters per level
    lev = []
    for lv in range(levels):
        thr = 0.0 if lv == levels - 1 else rpx / zs[lv]
        par = list(range(n))

        def find(a):
            while par[a] != a:
                par[a] = par[par[a]]
                a = par[a]
            return a
        for i in range(n):
            for j in range(i + 1, n):
                if math.hypot(pts[i]["x"] - pts[j]["x"], pts[i]["y"] - pts[j]["y"]) < thr:
                    par[find(i)] = find(j)
        groups = {}
        for i in range(n):
            groups.setdefault(find(i), []).append(i)
        lev.append(sorted(groups.values(), key=lambda g: (-len(g), min(g))))
    nodes = []          # every cluster at every level: {lv, members, x, y, parent}
    idx = {}
    for lv in range(levels):
        for g in lev[lv]:
            key = (lv, tuple(sorted(g)))
            idx[key] = len(nodes)
            nodes.append({"lv": lv, "m": sorted(g), "n": len(g), "x": sum(pts[i]["x"] for i in g) / len(g), "y": sum(pts[i]["y"] for i in g) / len(g), "par": -1})
    for nd in nodes:
        if nd["lv"] == 0:
            continue
        for pk, pi in idx.items():
            if pk[0] == nd["lv"] - 1 and set(nd["m"]) <= set(pk[1]):
                nd["par"] = pi
                break
    # children order inside each parent: biggest first (it stays and carries the remaining count)
    kids = {}
    for i, nd in enumerate(nodes):
        if nd["par"] >= 0:
            kids.setdefault(nd["par"], []).append(i)
    for pi, ks in kids.items():
        ks.sort(key=lambda i: (-nodes[i]["n"], min(nodes[i]["m"])))
        for j, i in enumerate(ks):
            nodes[i]["j"] = j
            nodes[i]["nk"] = len(ks)
    # ---- timing
    tz0 = 0.35
    land = _cue(X, p, "at", t, t + min(d - 1.4, max(3.0, d * 0.62))) - t
    land = max(2.0, min(land, d - 0.7))
    tz1 = land - 0.25
    # ---- final view: which pins get a name (greedy, inside the text zone)
    zf = zmax

    def at_end(wx, wy):
        return (scr[0] + (wx - fx) * zf, scr[1] + (wy - fy) * zf)
    r1 = 26.0 if P else 20.0
    lab_px = 44 if P else 34
    placed = []
    lab_cfg = []
    occupied = []
    bg = pal.get("bg", "#fff")
    fg = pal.get("fg", "#111")
    nm_html = ""
    th_html, th_h = _title(X, p, 60 if P else 80, P_TOP if P else L_TOP, 900 if P else 1300)
    if name:
        npx, nl = _fit(name, 900 if P else 1300, 56 if P else 40, 44 if P else 34, 2, lh=1.2)
        inner = "".join(f'<span class="sl">{X.rich(ln)}</span>' for ln in nl)
        ny = (P_TOP if P else L_TOP) + th_h + (12 if th_h else 0)
        nm_html = (f'<div class="cz-nm" style="left:{60 if P else 80}px; top:{ny:.0f}px; font-size:{npx:.0f}px; color:{fg}; '
                   f'text-shadow:0 0 12px {bg}, 0 0 4px {bg}">{inner}</div>')
    hx0 = 60.0 if P else 80.0
    hy0 = P_TOP if P else L_TOP
    if th_h:
        placed.append((hx0, hy0, hx0 + min(900.0 if P else 1300.0, _wide(str(p.get("title"))) * 96), hy0 + th_h))
    if name:
        placed.append((hx0, ny, hx0 + max(_wide(ln) for ln in nl) * npx, ny + npx * 1.2 * len(nl)))
    for i in range(n):
        x, y = at_end(pts[i]["x"], pts[i]["y"])
        occupied.append((x - 16, y - 16, x + 16, y + 16))
    order = [ti] + [i for i in range(n) if i != ti]
    for i in order:
        x, y = at_end(pts[i]["x"], pts[i]["y"])
        w_ = _tw(pts[i]["label"], lab_px) + 8
        h_ = lab_px * 1.2
        ok = None
        for (dx, dy, anc) in ((20, -h_ / 2, "l"), (-20 - w_, -h_ / 2, "r"), (-w_ / 2, -22 - h_, "c"), (-w_ / 2, 22, "c"), (16, -h_ - 6, "l"), (-16 - w_, 6, "r")):
            bx0, by0 = x + dx, y + dy
            bx1, by1 = bx0 + w_, by0 + h_
            if bx0 < 40 or bx1 > W - 40:
                continue
            if P and (by0 < 215 or by1 > 1300 or (by1 > 960 and bx1 > 960)):
                continue
            if not P and (by0 < 120 or by1 > H - 120):
                continue
            hit = False
            for (a0, b0, a1, b1) in placed:
                if bx0 < a1 + 6 and bx1 > a0 - 6 and by0 < b1 + 4 and by1 > b0 - 4:
                    hit = True
                    break
            if not hit:
                for k2, (a0, b0, a1, b1) in enumerate(occupied):
                    if k2 != i and bx0 < a1 and bx1 > a0 and by0 < b1 and by1 > b0:
                        hit = True
                        break
            if not hit:
                ok = (dx, dy)
                placed.append((bx0, by0, bx1, by1))
                break
        if ok:
            lab_cfg.append({"i": i, "dx": round(ok[0], 1), "dy": round(ok[1], 1)})
    in_view = 0
    for i in range(n):
        x, y = at_end(pts[i]["x"], pts[i]["y"])
        if 0 <= x <= W and 0 <= y <= H:
            in_view += 1
    note = str(p.get("note") or f"这一片 {len(S)} {unit}")
    # ---- svg
    bg = pal.get("bg", "#fff")
    fg = pal.get("fg", "#111")
    acc = pal.get("accent", "#e2321f")
    land_c = _mix(bg, fg, 0.09 if not _dark(pal) else 0.17)
    edge = _mix(bg, fg, 0.32)
    mapsvg = ""
    if mp == "china":
        ds = []
        for (_nm, rings) in _china_rings():
            dd = ""
            for rg in rings:
                last = None
                seg = []
                for (lon, lat) in rg:
                    x, y = proj(lon, lat)
                    if last is not None and abs(x - last[0]) + abs(y - last[1]) < 0.45:
                        continue
                    seg.append(f"{x:.1f} {y:.1f}")
                    last = (x, y)
                if len(seg) < 3:
                    # a tiny unit (Macao, Hong Kong, a reef): keep every point rather than drop it
                    seg = [f"{proj(lon, lat)[0]:.2f} {proj(lon, lat)[1]:.2f}" for (lon, lat) in rg]
                if len(seg) >= 2:
                    dd += "M" + " L".join(seg) + "Z"
            ds.append(f'<path class="cz-u" data-n="{_esc(_nm)}" d="{dd}"/>')
        mapsvg = "".join(ds)
        for ln in _DASH:
            dl = " L".join(f"{proj(lon, lat)[0]:.1f} {proj(lon, lat)[1]:.1f}" for (lon, lat) in ln)
            mapsvg += f'<path class="cz-dash" d="M{dl}" fill="none" stroke-width="2.2"/>'
        paths = mapsvg.replace("<path ", '<path vector-effect="non-scaling-stroke" ')
        mapsvg = f'<g class="cz-map" fill="{land_c}" stroke="{edge}" stroke-width="1.6" stroke-linejoin="round" vector-effect="non-scaling-stroke">{paths}</g>'
    else:
        grid = ""
        for k in range(-20, 21):
            grid += f'<line x1="{k * 120}" y1="-3000" x2="{k * 120}" y2="3000"/><line x1="-3000" y1="{k * 120}" x2="3000" y2="{k * 120}"/>'
        lines = grid.replace("<line ", '<line vector-effect="non-scaling-stroke" ')
        mapsvg = f'<g class="cz-map" stroke="{edge}" stroke-opacity=".9" stroke-width="1.6">{lines}</g>'
    zid = f"cz_{cid}"
    blobs = ""
    texts = ""
    for i, nd in enumerate(nodes):
        single = nd["n"] == 1
        r = (17.0 if P else 13.0) if single else r1 * math.sqrt(nd["n"])
        blobs += f'<circle class="cz-b" data-i="{i}" r="{r:.1f}" cx="-999" cy="-999" fill="{acc}"/>'
        if not single:
            fs = max(lab_px, min(r * 0.95, 96))
            texts += (f'<text class="tn cz-t" data-i="{i}" x="-999" y="-999" text-anchor="middle" font-size="{fs:.0f}" fill="{_ink_on(acc)}" data-r="{fs:.0f}" opacity="0">{nd["n"]}</text>')
    X.used_text.update("0123456789")
    pins = ""
    for i in range(n):
        pins += f'<circle class="cz-p" data-i="{i}" r="{8 if P else 6}" cx="-999" cy="-999" fill="#ffffff" opacity="0"/>'
    labs = ""
    for lc in lab_cfg:
        i = lc["i"]
        labs += (f'<text class="tb cz-l" data-safe="ignore" data-i="{i}" x="-999" y="-999" font-size="{lab_px}" fill="{fg}" stroke="{bg}" stroke-width="8" paint-order="stroke" '
                 f'stroke-linejoin="round" opacity="0">{_reg(X, pts[i]["label"])}</text>')
    svg = (f'<svg class="m7-svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>'
           f'<filter id="{zid}g" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="9" result="b"/>'
           f'<feColorMatrix in="b" type="matrix" values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 24 -10" result="g"/><feComposite in="SourceGraphic" in2="g" operator="atop"/></filter></defs>'
           f'<rect x="0" y="0" width="{W}" height="{H}" fill="{bg}"/>{mapsvg}'
           f'<g class="cz-rings"><circle class="cz-r0" r="20" fill="none" stroke="{acc}" stroke-width="5" opacity="0"/><circle class="cz-r1" r="20" fill="none" stroke="{acc}" stroke-width="5" opacity="0"/></g>'
           f'<g filter="url(#{zid}g)" opacity=".94">{blobs}</g>{pins}{texts}{labs}</svg>')
    # target card
    c_px = 60 if P else 46
    nb_px = 44 if P else 34
    card_w = max(_tw(pts[ti]["label"], c_px), _tw(note, nb_px)) + 52
    card_h = c_px * 1.1 + nb_px * 1.25 + 46
    tx_, ty_ = at_end(pts[ti]["x"], pts[ti]["y"])
    lim_r = (960 if P else W - 60) - card_w
    lim_b = (1300 if P else H - 130) - card_h
    # every position on a 14 px lattice: cover no name and no pin if there is free ground, then stay near the target
    best = None
    own = (tx_ - 34, ty_ - 34, tx_ + 34, ty_ + 34)
    cy_ = 230.0 if P else 120.0
    while cy_ <= lim_b:
        cx_ = 60.0
        while cx_ <= lim_r:
            cost = 0.0
            for (a0, b0, a1, b1) in placed + occupied + [own]:
                ix = max(0.0, min(cx_ + card_w + 12, a1) - max(cx_ - 12, a0))
                iy = max(0.0, min(cy_ + card_h + 12, b1) - max(cy_ - 12, b0))
                cost += ix * iy * 4
            qx = max(cx_, min(tx_, cx_ + card_w))
            qy = max(cy_, min(ty_, cy_ + card_h))
            cost += math.hypot(qx - tx_, qy - ty_)
            if best is None or cost < best[0]:
                best = (cost, cx_, cy_)
            cx_ += 14
        cy_ += 14
    if best is None:
        best = (0.0, 60.0, 230.0 if P else 120.0)
    cxp, cyp = best[1], best[2]
    card = (f'<div class="cz-card" style="left:{cxp:.0f}px; top:{cyp:.0f}px; background:{fg}; color:{bg}; opacity:0">'
            f'<div class="a" style="font-size:{c_px}px">{X.rich(pts[ti]["label"])}</div><div class="b" style="font-size:{nb_px}px">{X.rich(note)}</div></div>')
    if th_html:
        th_html = th_html.replace('class="m7-ttl"', f'class="m7-ttl" data-bg="1"').replace("text-align:left", f"text-align:left; text-shadow:0 0 14px {bg}, 0 0 4px {bg}")
    _css(X, "fx-m7-zoom", ZOOM_CSS)
    body = f'<div class="f2-body m7-root czr">{svg}{th_html}{nm_html}{card}</div>'
    s, _k = A.stage(X, cid, t, d, p, body)
    sv = f"{s} .czr"
    if th_html:
        _title_in(X, sv, t)
    ncfg = []
    for nd in nodes:
        ncfg.append([nd["lv"], round(nd["x"], 1), round(nd["y"], 1), nd["par"], nd.get("j", 0), nd.get("nk", 1), nd["n"]])
    cfg = {"nodes": ncfg, "L": levels, "z0": z0, "zm": zmax, "c0": [round(c0[0], 1), round(c0[1], 1)], "f": [round(fx, 1), round(fy, 1)],
           "scr": scr, "scr0": scr0, "tz0": tz0, "tz1": round(tz1, 3), "land": round(land, 3), "ti": ti,
           "pts": [[round(q["x"], 1), round(q["y"], 1)] for q in pts], "labs": lab_cfg, "W": W, "H": H}
    js = ("const C=" + _cfg(cfg) + ";"
          "const mapg=q('.cz-map'), bs=qa('.cz-b'), ts=qa('.cz-t'), ps=qa('.cz-p'), ls=qa('.cz-l'), card=q('.cz-card'), r0=q('.cz-r0'), r1=q('.cz-r1'), nm=q('.cz-nm');"
          "const tmap={}; ts.forEach(e=>tmap[e.dataset.i]=e); const lmap={}; ls.forEach(e=>lmap[e.dataset.i]=e); const L=C.L;"
          "const ND=C.nodes;"
          "const leaf=[]; ND.forEach((nd,i)=>{ if(nd[0]===L-1) leaf.push(i); });"
          "const draw=(T)=>{"
          " const e=ei((T-C.tz0)/(C.tz1-C.tz0)); let Z=C.z0*Math.pow(C.zm/C.z0,e); Z*=1+0.025*Math.max(0,T-C.tz1);"
          " const g=(1-C.z0/Z)/(1-C.z0/C.zm); const gg=c01(g);"
          " const cx=lerp(C.c0[0],C.f[0],gg), cy=lerp(C.c0[1],C.f[1],gg); const sx=lerp(C.scr0[0],C.scr[0],gg), sy=lerp(C.scr0[1],C.scr[1],gg);"
          " mapg.setAttribute('transform','translate('+(sx-cx*Z).toFixed(2)+' '+(sy-cy*Z).toFixed(2)+') scale('+Z.toFixed(4)+')');"
          " const S=(wx,wy)=>[sx+(wx-cx)*Z, sy+(wy-cy)*Z];"
          " const lz=e*(L-1);"
          # per node: split progress of its own level (s) and the moment its children take over
          " const prog=(lv,j,nk)=>{ if(lv===0) return 1; const w=c01((lz-(lv-1)-0.12)/0.8); if(j===0) return ss(0,1,w); const a=0.55*(j-1)/Math.max(1,nk-2); return ss(a,a+0.45,w); };"
          " const wpos={};"
          " const pos=(i)=>{ if(wpos[i]) return wpos[i]; const nd=ND[i]; let r; if(nd[3]<0) r=[nd[1],nd[2]]; else { const pp=pos(nd[3]); const s_=prog(nd[0],nd[4],nd[5]); r=[lerp(pp[0],nd[1],s_), lerp(pp[1],nd[2],s_)]; } wpos[i]=r; return r; };"
          " ND.forEach((nd,i)=>{ const lv=nd[0]; const b=bs[i];"
          "  const born=(lv===0)||(lz>lv-1+0.12); const nextGo=(lv<L-1)&&(lz>lv+0.12);"
          "  const vis=born&&!nextGo; const [wx,wy]=pos(i); const [x,y]=S(wx,wy);"
          "  b.setAttribute('cx',vis?x.toFixed(1):'-999'); b.setAttribute('cy',vis?y.toFixed(1):'-999');"
          "  const t_=tmap[i]; if(t_){ let cnt=nd[6]; let show=vis; if(lv>0&&nd[4]>0&&prog(lv,nd[4],nd[5])<0.5) show=false;"
          "   if(lv<L-1 && vis){} "
          "   if(lv>0&&nd[4]===0&&vis){ cnt=nd[6]; ND.forEach((m,k)=>{ if(m[3]===nd[3]&&m[4]>0&&prog(lv,m[4],m[5])<0.5) cnt+=m[6]; }); }"
          "   t_.textContent=cnt; t_.setAttribute('x',x.toFixed(1)); t_.setAttribute('y',(y+parseFloat(t_.dataset.r)*0.35).toFixed(1)); t_.setAttribute('opacity',show?'1':'0'); }"
          " });"
          " leaf.forEach((ni)=>{ const nd=ND[ni]; const pi=ND.findIndex((m,k)=>k===ni); });"
          # pins + names follow the leaf nodes
          " ND.forEach((nd,i)=>{ if(nd[0]!==L-1) return; if(nd[6]!==1) return; const pidx=C.pts.findIndex(q=>q[0]===nd[1]&&q[1]===nd[2]);"
          "  const s_=prog(L-1,nd[4],nd[5]); const [wx,wy]=pos(i); const [x,y]=S(wx,wy); const on=(lz>L-2+0.12)?ss(0.5,1,s_):0;"
          "  const pe=ps[pidx]; if(pe){ pe.setAttribute('cx',x.toFixed(1)); pe.setAttribute('cy',y.toFixed(1)); pe.setAttribute('opacity',on.toFixed(3)); }"
          "  const le=lmap[pidx]; const lc=C.labs.find(l=>l.i===pidx); if(le&&lc){ le.setAttribute('x',(x+lc.dx).toFixed(1)); le.setAttribute('y',(y+lc.dy+parseFloat(le.getAttribute('font-size'))*0.95).toFixed(1)); le.setAttribute('opacity',(on*ss(C.tz1-0.6,C.tz1,T)).toFixed(3)); }"
          "  if(pidx===C.ti){ [r0,r1].forEach((rr,k)=>{ const u=((T-C.land)/1.2+k*0.5)%1; if(T<C.land){ rr.setAttribute('opacity','0'); return; } rr.setAttribute('cx',x.toFixed(1)); rr.setAttribute('cy',y.toFixed(1)); rr.setAttribute('r',(16+70*u).toFixed(1)); rr.setAttribute('opacity',(0.9*(1-u)).toFixed(3)); }); }"
          " });"
          ""
          " const uc=T-C.land; card.style.opacity=c01(uc/0.12).toFixed(3); card.style.transform='scale('+(uc<0?0.9:(0.9+0.1*bo(uc/0.35))).toFixed(4)+')';"
          "};")
    _driver(X, s, t, d, js)
    X.sfx(t + tz0, "whoosh_deep", 0.35)
    for lv in range(1, levels):
        X.sfx(t + tz0 + (tz1 - tz0) * ((lv - 1 + 0.5) / (levels - 1)), "pop", 0.3)
    X.sfx(t + land, "pop", 0.45, at="hit")



# ================================================================================================ hex_cartogram
# all 34 province-level units on an odd-row-offset pointy-top hex grid, roughly
# where they sit on the map: name → (col, row, short name)
CHINA_HEX = {
    "黑龙江": (8, 0, "黑"), "内蒙古": (6, 1, "蒙"), "吉林": (7, 1, "吉"),
    "北京": (6, 2, "京"), "天津": (7, 2, "津"), "辽宁": (8, 2, "辽"),
    "新疆": (2, 3, "新"), "甘肃": (3, 3, "甘"), "宁夏": (4, 3, "宁"), "山西": (5, 3, "晋"), "河北": (6, 3, "冀"), "山东": (7, 3, "鲁"),
    "青海": (3, 4, "青"), "陕西": (4, 4, "陕"), "河南": (5, 4, "豫"), "安徽": (6, 4, "皖"), "江苏": (7, 4, "苏"),
    "西藏": (2, 5, "藏"), "四川": (3, 5, "川"), "重庆": (4, 5, "渝"), "湖北": (5, 5, "鄂"), "浙江": (6, 5, "浙"), "上海": (7, 5, "沪"),
    "云南": (3, 6, "云"), "贵州": (4, 6, "贵"), "湖南": (5, 6, "湘"), "江西": (6, 6, "赣"), "福建": (7, 6, "闽"),
    "广西": (4, 7, "桂"), "广东": (5, 7, "粤"), "台湾": (7, 7, "台"),
    "海南": (4, 8, "琼"), "澳门": (5, 8, "澳"), "香港": (6, 8, "港"),
}
CHINA_EN = {"heilongjiang": "黑龙江", "inner mongolia": "内蒙古", "inner mongol": "内蒙古", "jilin": "吉林", "beijing": "北京", "tianjin": "天津",
            "liaoning": "辽宁", "xinjiang": "新疆", "gansu": "甘肃", "ningxia": "宁夏", "shanxi": "山西", "hebei": "河北", "shandong": "山东",
            "qinghai": "青海", "shaanxi": "陕西", "henan": "河南", "anhui": "安徽", "jiangsu": "江苏", "tibet": "西藏", "xizang": "西藏",
            "sichuan": "四川", "chongqing": "重庆", "hubei": "湖北", "zhejiang": "浙江", "shanghai": "上海", "yunnan": "云南", "guizhou": "贵州",
            "hunan": "湖南", "jiangxi": "江西", "fujian": "福建", "guangxi": "广西", "guangdong": "广东", "taiwan": "台湾", "hainan": "海南",
            "macao": "澳门", "macau": "澳门", "hong kong": "香港"}
MAINLAND31 = [k for k in CHINA_HEX if k not in ("台湾", "香港", "澳门")]


def _china_key(name):
    s = str(name).strip()
    low = s.lower()
    if low in CHINA_EN:
        return CHINA_EN[low]
    for suf in ("特别行政区", "维吾尔自治区", "壮族自治区", "回族自治区", "自治区", "省", "市"):
        if s.endswith(suf) and len(s) > len(suf):
            s = s[: -len(suf)]
            break
    if s in CHINA_HEX:
        return s
    for k, v in CHINA_HEX.items():
        if v[2] == s:
            return k
    return None


def _ramp(pal):
    bg = pal.get("bg", "#fff")
    fg = pal.get("fg", "#111")
    acc = pal.get("accent", "#e2321f")
    card = pal.get("card", "#fbfaf6")
    if _dark(pal):
        return [_mix(bg, acc, 0.24), _mix(bg, acc, 0.52), acc, _mix(acc, "#ffffff", 0.38), _mix(acc, "#ffffff", 0.7)]
    return [_mix(card, acc, 0.10), _mix(card, acc, 0.36), _mix(card, acc, 0.7), acc, _mix(acc, "#000000", 0.42)]


def _ramp_at(stops, u):
    u = max(0.0, min(1.0, u))
    f = u * (len(stops) - 1)
    i = min(len(stops) - 2, int(f))
    return _mix(stops[i], stops[i + 1], f - i)


HEX_CSS = r"""
.m7-root .hx-co { position:absolute; border-radius:12px; padding:10px 18px 12px; white-space:nowrap; box-sizing:border-box; line-height:1.15; }
.m7-root .hx-co .a { font-family:var(--f-body); font-weight:900; }
.m7-root .hx-co .b { font-family:var(--f-num, var(--f-display)); font-weight:900; font-variant-numeric:tabular-nums; }
.m7-root .hx-lg { position:absolute; font-family:var(--f-body); font-weight:800; white-space:nowrap; line-height:1.2; }
.m7-root .hx-rk { position:absolute; white-space:nowrap; line-height:1.1; }
.m7-root .hx-rk .k { font-family:var(--f-num, var(--f-display)); font-weight:900; display:inline-block; }
.m7-root .hx-rk .a { font-family:var(--f-body); font-weight:900; display:inline-block; }
.m7-root .hx-rk .b { font-family:var(--f-num, var(--f-display)); font-weight:900; font-variant-numeric:tabular-nums; display:inline-block; }
"""


def _hex_stagger(breaks, dec, block, px):
    """do the class limits need two rows (a printed limit is wider than its block)?"""
    if not breaks:
        return False
    return max(_tw(A.fmt(v, dec), px) for v in breaks) > block - 14


def hex_cartogram(X, cid, t, d, p):
    """六边形地图 Hex Cartogram: regions as EQUAL hexagons in a rough geographic layout (all 34 province-level units built in;
    or a custom grid of {label, col, row}). Tiles assemble from a scatter, then flip one by one (lowest value first) to
    their colour on a sequential scale — colour = position of the value between the minimum and the maximum; equal tiles
    so the eye counts regions, not land area. The top k lift by 8 px and grow callouts with their numbers. 9:16: the
    grid mid-frame, legend above it, and a strip of every value as a bar (height ∝ value) running to the bottom edge.
    16:9: grid left, the top-k ranking (bars ∝ value) and the value strip on the right."""
    F_ = "hex_cartogram"
    P = X.portrait
    W, H = X.W, X.H
    pal, mark = _colors(X, p)
    raw = p.get("values")
    if not raw:
        A.need(F_, t, p, ["values（{\"上海\": 84834, \"北京\": 81752, …} 或 [{\"label\":…, \"value\":…}]）"])
        raw = {k: 10 + i for i, k in enumerate(MAINLAND31)}
    vals = {}
    if isinstance(raw, dict):
        for k, v in raw.items():
            fv = _num(F_, v, f"values[{k}]")
            if fv is None:
                _err(F_, f"`values` 里 {k} 的值不是数字：{v!r}")
            vals[str(k)] = fv
    elif isinstance(raw, list):
        for it in _items(F_, p, "values", 1, 200):
            vals[it["label"]] = it["value"]
    else:
        _err(F_, "`values` 要是 {名字: 数值} 或 [{label, value}]")
    layout = p.get("layout") or "china"
    tiles = []          # {key, label, short, col, row, v}
    if layout == "china":
        seen = {}
        bad = []
        for k, v in vals.items():
            ck = _china_key(k)
            if ck is None:
                bad.append(k)
                continue
            seen[ck] = v
        if bad:
            _err(F_, f"认不出这些省份名：{'、'.join(bad)}（写「上海」「上海市」「Shanghai」或「沪」都行）")
        keys = list(CHINA_HEX.keys())           # all 34 province-level units, always
        miss = [k for k in MAINLAND31 if k not in seen]
        if miss and len(miss) < 31:
            _warn(f"{F_}：这些省份没给数值，画成「无数据」格子：{'、'.join(miss)}")
        for k in keys:
            c, r, sh = CHINA_HEX[k]
            tiles.append({"key": k, "label": k, "short": sh, "col": c, "row": r, "v": seen.get(k)})
    elif isinstance(layout, list):
        for i, it in enumerate(layout):
            if not isinstance(it, dict) or it.get("label") is None or it.get("col") is None or it.get("row") is None:
                _err(F_, f"`layout` 第 {i + 1} 项要 {{\"label\", \"col\", \"row\"}}（odd-r 六边形网格）")
            lab = str(it["label"])
            tiles.append({"key": lab, "label": lab, "short": str(it.get("short") or lab[:2]), "col": int(it["col"]), "row": int(it["row"]), "v": vals.get(lab)})
        unk = [k for k in vals if k not in [tl["key"] for tl in tiles]]
        if unk:
            _err(F_, f"`values` 里的 {'、'.join(unk)} 不在 `layout` 里")
    else:
        _err(F_, "`layout` 是 \"china\" 或 [{\"label\", \"col\", \"row\"}, …]")
    have = [tl for tl in tiles if tl["v"] is not None]
    if len(have) < 2:
        _err(F_, "至少要 2 个区域有数值")
    vmin = min(tl["v"] for tl in have)
    vmax = max(tl["v"] for tl in have)
    if vmax <= vmin:
        vmax = vmin + 1
    topk = int(A.number(F_, p, "top", 3, 0, 6))
    unit = str(p.get("unit") or "")
    name = str(p.get("name") or "")
    dec = int(p["dec"]) if p.get("dec") is not None else 0
    stops = _ramp(pal)
    sc = p.get("scale")
    mode = "quantile"
    if sc in ("linear", "quantile"):
        mode = sc
        sc = None
    elif sc is not None and not isinstance(sc, list):
        _err(F_, f"`scale` 是 \"quantile\"（默认，5 档）、\"linear\"，或一列颜色；现在是 {sc!r}")
    if isinstance(sc, list) and len(sc) >= 2:
        stops = [str(c) for c in sc if _hex(str(c))]
        if len(stops) < 2:
            _err(F_, "`scale` 要至少两个 #rrggbb 颜色（从小到大）")
    bg = pal.get("bg", "#fff")
    fg = pal.get("fg", "#111")
    front = _mix(bg, fg, 0.10 if not _dark(pal) else 0.13)
    ranked = sorted(have, key=lambda tl: -tl["v"])
    asc = sorted(tl["v"] for tl in have)
    # class limits: each is the smallest value of its class; tied limits merge, so no class is empty
    breaks = []
    for k in range(1, len(stops)):
        bv = asc[min(len(asc) - 1, int(round(k * len(asc) / len(stops))))]
        if bv > asc[0] and bv not in breaks:
            breaks.append(bv)
    ncls = len(breaks) + 1
    if ncls == len(stops):
        cls_col = list(stops)
    else:
        cls_col = [_ramp_at(stops, k / max(1, ncls - 1)) for k in range(ncls)]

    def colour_of(v):
        if mode == "linear":
            return _ramp_at(stops, (v - vmin) / (vmax - vmin))
        c = 0
        for b in breaks:
            if v >= b:
                c += 1
        return cls_col[c]
    top = ranked[:topk]
    # ---- geometry
    xs = [tl["col"] + 0.5 * (tl["row"] % 2) for tl in tiles]
    rows = [tl["row"] for tl in tiles]
    gx0, gx1 = min(xs), max(xs)
    gr0, gr1 = min(rows), max(rows)
    sq3 = math.sqrt(3)
    if P:
        y = P_TOP
        th_html, th_h = _title(X, p, 60, y, 900)
        if th_h:
            y += th_h + 14
        lg_y = y
        lg_h = (44 * 1.2 + 10 if name else 0) + 22 + 44 * 1.2 + 6
        if mode == "quantile":
            lg_h += 44 * 1.2 + 4 + (44 * 1.2 if _hex_stagger(breaks, dec, 900.0 / ncls, 44) else 0)
        g_top = lg_y + lg_h + 28
        g_bot = 1288.0      # the caption line starts at about y 1328 and the hold push adds up to 30 px
        box = (60.0, g_top, 1020.0, g_bot)
    else:
        th_html, th_h = _title(X, p, 80, L_TOP, 1000)
        g_top = L_TOP + th_h + (24 if th_h else 10)
        box = (60.0, g_top, 1020.0, 905.0)      # the caption line starts at y 936
    bw = box[2] - box[0]
    bh = box[3] - box[1]
    s_w = bw / ((gx1 - gx0 + 1) * sq3)
    s_h = bh / ((gr1 - gr0) * 1.5 + 2)
    hs = min(s_w, s_h)
    hw = sq3 * hs
    slack = bw - (gx1 - gx0 + 1) * hw
    # with callouts the grid stands to the left and the free column on its right takes them
    ox = box[0] + (slack / 2 if topk == 0 else min(slack / 2, 10.0)) + hw / 2 - gx0 * hw
    oy = box[1] + (bh - ((gr1 - gr0) * 1.5 + 2) * hs) / 2 + hs - gr0 * 1.5 * hs
    gap = 1.6
    rr = hs - gap
    hexpts = " ".join(f"{rr * math.cos(math.radians(60 * k - 90)):.1f},{rr * math.sin(math.radians(60 * k - 90)):.1f}" for k in range(6))
    bev = f"{rr * math.cos(math.radians(150)):.1f},{rr * math.sin(math.radians(150)) - 2:.1f} {0:.1f},{-rr + 3:.1f} {rr * math.cos(math.radians(30)):.1f},{rr * math.sin(math.radians(30)) - 2:.1f}"
    bev = f"{-rr * 0.866 + 3:.1f},{-rr * 0.5 + 2:.1f} 0,{-rr + 3:.1f} {rr * 0.866 - 3:.1f},{-rr * 0.5 + 2:.1f}"
    s_px = max(30.0, min(rr * 0.62, 60.0)) if P else max(34.0, min(rr * 0.6, 50.0))
    if P:
        s_px = max(44.0, s_px)
    rng = random.Random(_seed(F_, cid))
    flip_order = sorted(range(len(tiles)), key=lambda i: (tiles[i]["v"] is None, tiles[i]["v"] if tiles[i]["v"] is not None else 0))
    n_t = len(tiles)
    f0 = 0.85
    stg = min(0.07, 1.6 / max(1, n_t))
    land = f0 + (n_t - 1) * stg + 0.45
    land = max(land, _cue(X, p, "at", t, t + land) - t)
    land = min(land, d - 0.8)
    if f0 + (n_t - 1) * stg + 0.35 > land:
        stg = max(0.015, (land - 0.35 - f0) / max(1, n_t - 1))
    tiles_svg = ""
    tcfg = []
    hid = f"hx_{cid}"
    mid_x = ox + (gx0 + gx1) / 2 * hw
    mid_y = oy + (gr0 + gr1) / 2 * 1.5 * hs
    for i, tl in enumerate(tiles):
        cx = ox + (tl["col"] + 0.5 * (tl["row"] % 2)) * hw
        cy = oy + tl["row"] * 1.5 * hs
        tl["cx"] = cx
        tl["cy"] = cy
        if tl["v"] is None:
            col = front
            u = -1
        else:
            u = (tl["v"] - vmin) / (vmax - vmin)
            col = colour_of(tl["v"])
        ink = _ink_on(col)
        k = flip_order.index(i)
        tf = f0 + k * stg
        # the grid flies in blown apart from its middle, so no tile hides another even on the first frame
        dx = (cx - mid_x) * (0.85 if P else 0.6) + (540.0 - mid_x if P else 60.0) + rng.uniform(-1, 1) * 45
        dy = (cy - mid_y) * (0.3 if P else 0.12) + rng.uniform(-1, 1) * 40
        tcfg.append({"cx": round(cx, 1), "cy": round(cy, 1), "dx": round(dx, 1), "dy": round(dy, 1), "rot": round(rng.uniform(-34, 34), 1),
                     "a": round(0.05 + 0.4 * (abs(dx) + abs(dy)) / 600, 3), "tf": round(tf, 3) if tl["v"] is not None else -1,
                     "top": 1 if tl in top else 0, "c": col, "ink": ink})
        hatch = f' fill="url(#{hid}m)"' if tl["v"] is None else ""
        nd_px = max(18.0, min(26.0, rr * 0.3))
        nodata = (f'<text class="tb" x="0" y="{s_px * 0.36 + nd_px * 1.15:.1f}" text-anchor="middle" font-size="{nd_px:.0f}" fill="{_ink_on(front)}" '
                  f'opacity=".75" data-safe="ignore">{_reg(X, "无数据")}</text>') if tl["v"] is None else ""
        tiles_svg += (f'<g class="hx-t" data-i="{i}" transform="translate({cx:.1f} {cy:.1f})"><g class="hx-f">'
                      f'<polygon class="hx-p" points="{hexpts}" fill="{front}" stroke="{_mix(front, fg, 0.18)}" stroke-width="1.2"/>'
                      + (f'<polygon points="{hexpts}"{hatch}/>' if hatch else "") +
                      f'<polyline class="hx-bv" points="{bev}" fill="none" stroke="#ffffff" stroke-opacity=".38" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
                      f'<text class="tb hx-s" x="0" y="{(s_px * 0.36 - (nd_px * 0.55 if tl["v"] is None else 0)):.1f}" text-anchor="middle" font-size="{s_px:.0f}" fill="{_ink_on(front)}">{_reg(X, tl["short"])}</text>{nodata}</g></g>')
    # ---- the value strip (every region as a bar, sorted, heights ∝ value from zero)
    strip = ""
    if P:
        st_box = (60.0, 1400.0, 1020.0, float(H))
    else:
        # above the caption line; shorter when the ranking needs the room
        st_box = (1080.0, 900.0 - (180.0 if topk <= 4 else 110.0), 1840.0, 900.0)
    nb = len(ranked)
    bwid = (st_box[2] - st_box[0]) / nb
    for j, tl in enumerate(ranked):
        hh = (st_box[3] - st_box[1] - 10) * tl["v"] / vmax
        col = colour_of(tl["v"])
        i = tiles.index(tl)
        strip += (f'<rect class="hx-bar" data-i="{i}" x="{st_box[0] + j * bwid + 2:.1f}" y="{st_box[3] - hh:.1f}" width="{bwid - 4:.1f}" height="{hh:.1f}" '
                  f'fill="{col}" style="transform-box:fill-box; transform-origin:50% 100%; transform:scaleY(0)"'
                  + (f' stroke="{fg}" stroke-width="3"' if tl in top else "") + '/>')
    strip_base = f'<line x1="{st_box[0]:.1f}" y1="{st_box[3]:.1f}" x2="{st_box[2]:.1f}" y2="{st_box[3]:.1f}" stroke="{fg}" stroke-opacity=".4" stroke-width="2"/>' if not P else ""
    # ---- legend
    lg_html = ""
    lg_svg = ""
    gid = f"{hid}g"
    stops_svg = "".join(f'<stop offset="{k / (len(stops) - 1):.3f}" stop-color="{c}"/>' for k, c in enumerate(stops))
    lpx = 44 if P else 34
    lo_t = A.fmt(vmin, dec) + unit
    hi_t = A.fmt(vmax, dec) + unit
    if P:
        yy = lg_y
        if name:
            npx, _nl = _fit(name, 900, 44, 34, 1)
            lg_html += f'<div class="hx-lg" style="left:60px; top:{yy:.0f}px; font-size:{npx:.0f}px; color:{fg}">{X.rich(name)}</div>'
            yy += 44 * 1.2 + 10
        rx0, rx1, ry = 60.0, 960.0, yy
        lg_html += (f'<div class="hx-lg hx-lgt" style="left:60px; top:{ry + 30:.0f}px; font-size:{lpx}px; color:{pal.get("muted", fg)}">{X.rich(lo_t)}</div>'
                    f'<div class="hx-lg hx-lgt" style="left:{960 - _tw(hi_t, lpx) - 4:.0f}px; top:{ry + 30:.0f}px; font-size:{lpx}px; color:{pal.get("muted", fg)}">{X.rich(hi_t)}</div>')
    else:
        yy = g_top
        if name:
            npx, nl = _fit(name, 760, 40, 34, 2)
            inner = "".join(f'<div>{X.rich(ln)}</div>' for ln in nl)
            lg_html += f'<div class="hx-lg" style="left:1080px; top:{yy:.0f}px; font-size:{npx:.0f}px; color:{fg}">{inner}</div>'
            yy += npx * 1.2 * len(nl) + 14
        rx0, rx1, ry = 1080.0, 1840.0, yy
        lg_html += (f'<div class="hx-lg hx-lgt" style="left:1080px; top:{ry + 28:.0f}px; font-size:{lpx}px; color:{pal.get("muted", fg)}">{X.rich(lo_t)}</div>'
                    f'<div class="hx-lg hx-lgt" style="left:{1840 - _tw(hi_t, lpx) - 4:.0f}px; top:{ry + 28:.0f}px; font-size:{lpx}px; color:{pal.get("muted", fg)}">{X.rich(hi_t)}</div>')
    if mode == "quantile":
        # one block per class; above it the smallest and largest value, below it the class limits at the joins
        lg_html = re.sub(r'<div class="hx-lg hx-lgt".*?</div>', "", lg_html)
        mut = pal.get("muted", fg)

        def lg_text(x, y, txt):
            return f'<div class="hx-lg hx-lgt" style="left:{x:.0f}px; top:{y:.0f}px; font-size:{lpx}px; color:{mut}">{X.rich(txt)}</div>'
        lg_html += lg_text(rx0, ry, lo_t)
        if vmax > vmin:
            lg_html += lg_text(rx1 - _tw(hi_t, lpx) - 4, ry, hi_t)
        ry += lpx * 1.2 + 4
        blocks = ""
        bw_ = (rx1 - rx0) / ncls
        for k in range(ncls):
            blocks += f'<rect x="{rx0 + k * bw_ + 1:.1f}" y="{ry:.1f}" width="{bw_ - 2:.1f}" height="20" fill="{cls_col[k]}"/>'
        lg_svg = (f'<g class="hx-ramp" style="transform-box:fill-box; transform-origin:0% 50%; transform:scaleX(0)">{blocks}</g>')
        two = _hex_stagger(breaks, dec, bw_, lpx)
        for k, v in enumerate(breaks):
            txt = A.fmt(v, dec)
            xl = rx0 + (k + 1) * bw_ - _tw(txt, lpx) / 2
            lg_html += lg_text(xl, ry + 28 + (lpx * 1.2 if two and k % 2 else 0), txt)
        if two:
            ry += lpx * 1.2
    else:
        lg_svg = (f'<rect class="hx-ramp" x="{rx0:.1f}" y="{ry:.1f}" width="{rx1 - rx0:.1f}" height="20" rx="10" fill="url(#{gid})" '
                  f'style="transform-box:fill-box; transform-origin:0% 50%; transform:scaleX(0)"/>')
    # ---- callouts (top k) / ranking (16:9)
    co_html = ""
    co_svg = ""
    acc_ = pal.get("accent", "#e2321f")
    rk_html = ""
    co_px = (44 if topk < 6 else 36) if P else 34
    placed = []
    for rank, tl in enumerate(top):
        vt = A.fmt(tl["v"], dec) + unit
        cw_ = max(_tw(f"{rank + 1} · {tl['label']}", co_px) + 12, _tw(vt, co_px * 1.1)) + 44
        chh = co_px * 1.15 + co_px * 1.1 * 1.15 + 24
        # every position on a 14 px lattice: never hide a tile if there is free ground, then stay near the own tile
        best = None
        rx_ = 960.0 if P else 1050.0
        y0c = max(215.0, g_top - 10) if P else 110.0
        y_end = (1304.0 if P else 936.0) - chh             # the number (12 px above the box's edge) ends above the subtitle
        while y0c <= y_end:
            x0c = 40.0
            while x0c <= rx_ - cw_:
                cost = 0.0
                for (a0, b0, a1, b1) in placed:
                    ix = max(0.0, min(x0c + cw_ + 10, a1) - max(x0c - 10, a0))
                    iy = max(0.0, min(y0c + chh + 10, b1) - max(y0c - 10, b0))
                    cost += ix * iy * 12
                for t2 in tiles:
                    ix = max(0.0, min(x0c + cw_, t2["cx"] + hw / 2) - max(x0c, t2["cx"] - hw / 2))
                    iy = max(0.0, min(y0c + chh, t2["cy"] + rr * 0.86) - max(y0c, t2["cy"] - rr * 0.86))
                    cost += ix * iy * (2.0 if t2 in top else 1.0)
                qx = max(x0c, min(tl["cx"], x0c + cw_))
                qy = max(y0c, min(tl["cy"], y0c + chh))
                cost += 0.6 * math.hypot(qx - tl["cx"], qy - tl["cy"])
                if best is None or cost < best[0]:
                    best = (cost, x0c, y0c, qx, qy)
                x0c += 14
            y0c += 14
        if best is None:
            best = (0.0, 40.0, g_top, 40.0, g_top)
        far = math.hypot(best[3] - tl["cx"], best[4] - tl["cy"])
        if far > rr * 1.05:
            ux = (best[3] - tl["cx"]) / far
            uy = (best[4] - tl["cy"]) / far
            co_svg += (f'<line class="hx-ln" data-r="{rank}" x1="{tl["cx"] + ux * rr * 0.72:.1f}" y1="{tl["cy"] - 8 + uy * rr * 0.72:.1f}" x2="{best[3]:.1f}" y2="{best[4]:.1f}" '
                       f'stroke="{fg}" stroke-width="{5 if P else 4}" stroke-linecap="round" opacity="0"/>')
        placed.append((best[1], best[2], best[1] + cw_, best[2] + chh))
        co_html += (f'<div class="hx-co" data-r="{rank}" style="left:{best[1]:.0f}px; top:{best[2]:.0f}px; background:{fg}; color:{bg}; opacity:0">'
                    f'<div class="a" style="font-size:{co_px}px">{rank + 1} · {X.rich(tl["label"])}</div><div class="b" style="font-size:{co_px * 1.1:.0f}px; color:{_tone_on(fg, acc_)}">{X.rich(vt)}</div></div>')
    if not P and top:
        y0r = ry + 28 + lpx * 1.2 + 40
        avail = st_box[1] - 10 - y0r
        rh = min(96.0, avail / max(1, len(top)))
        r_px = max(34.0, min(40.0, (rh - 16) / 1.15))
        for rank, tl in enumerate(top):
            vt = A.fmt(tl["v"], dec) + unit
            bwv = 700 * tl["v"] / vmax
            col = colour_of(tl["v"])
            rk_html += (f'<div class="hx-rk" data-r="{rank}" style="left:1080px; top:{y0r + rank * rh:.0f}px; opacity:0">'
                        f'<span class="k" style="font-size:{r_px}px; color:{mark}; width:{r_px * 1.2:.0f}px">{rank + 1}</span>'
                        f'<span class="a" style="font-size:{r_px}px; color:{fg}; width:{r_px * 3.4:.0f}px">{X.rich(tl["label"])}</span>'
                        f'<span class="b" style="font-size:{r_px}px; color:{fg}">{X.rich(vt)}</span>'
                        f'<div class="hx-rb" style="height:12px; width:{bwv:.0f}px; background:{col}; margin-top:10px; border-radius:6px; transform-origin:0 50%; transform:scaleX(0)"></div></div>')
    X.used_text.update("0123456789,.· ")
    svg = (f'<svg class="m7-svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0">{stops_svg}</linearGradient>'
           f'<pattern id="{hid}m" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="14" stroke="{fg}" stroke-opacity=".18" stroke-width="4"/></pattern>'
           f'<filter id="{hid}s" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" dy="10" stdDeviation="8" flood-color="#000" flood-opacity=".35"/></filter></defs>'
           f'{lg_svg}<g class="hx-g">{tiles_svg}</g>{co_svg}{strip_base}{strip}</svg>')
    _css(X, "fx-m7-hex", HEX_CSS)
    body = f'<div class="f2-body m7-root hxr">{svg}{th_html}{lg_html}{co_html}{rk_html}</div>'
    s, _k = A.stage(X, cid, t, d, p, body)
    sv = f"{s} .hxr"
    if th_html:
        _title_in(X, sv, t)
    cfg = {"t": tcfg, "land": round(land, 3), "f0": f0, "front": front, "fink": _ink_on(front), "sh": f"url(#{hid}s)"}
    js = ("const C=" + _cfg(cfg) + ";"
          "const tg=qa('.hx-t'), fs=qa('.hx-t .hx-f'), ps=qa('.hx-t .hx-p'), txs=qa('.hx-t .hx-s'), bars=qa('.hx-bar'), ramp=q('.hx-ramp'), lgt=qa('.hx-lgt'), cos=qa('.hx-co'), lns=qa('.hx-ln'), rks=qa('.hx-rk');"
          "const bmap={}; bars.forEach(b=>bmap[b.dataset.i]=b);"
          "const draw=(T)=>{"
          " C.t.forEach((c,i)=>{ const u=0.6+0.4*e5((T-c.a*0.35)/0.75); const x=c.cx+c.dx*(1-u), y=c.cy+c.dy*(1-u); const rot=c.rot*(1-u); const sc0=1.1-0.1*u;"
          "  let lift=0; if(c.top){ const ul=eo((T-C.land)/0.35); lift=-8*ul+(T>C.land+0.35?-2*Math.sin((T-C.land)*2.2):0); }"
          "  tg[i].setAttribute('transform','translate('+x.toFixed(1)+' '+(y+lift).toFixed(1)+') rotate('+rot.toFixed(1)+') scale('+sc0.toFixed(3)+')');"
          "  tg[i].setAttribute('opacity',(0.85+0.15*u).toFixed(3)); if(c.top) tg[i].setAttribute('filter', T>C.land?C.sh:'');"
          "  let sx=1, col=C.front, ink=C.fink; if(c.tf>=0){ const uf=c01((T-c.tf)/0.3); sx=Math.abs(Math.cos(Math.PI*uf)); if(uf>=0.5){ col=c.c; ink=c.ink; }"
          "   const b=bmap[i]; if(b) b.style.transform='scaleY('+eo((T-c.tf-0.1)/0.4).toFixed(4)+')'; }"
          "  fs[i].setAttribute('transform','scale('+Math.max(0.02,sx).toFixed(4)+' 1)'); ps[i].setAttribute('fill',col); txs[i].setAttribute('fill',ink); });"
          " ramp.style.transform='scaleX('+ei((T-C.f0+0.2)/0.6).toFixed(4)+')'; lgt.forEach(e=>e.style.opacity=eo((T-C.f0)/0.4).toFixed(3));"
          " cos.forEach((e,k)=>{ const u=T-C.land-k*0.12; e.style.opacity=c01(u/0.12).toFixed(3); e.style.transform='translateY('+((1-eo(u/0.3))*14).toFixed(1)+'px)'; });"
          " lns.forEach(e=>{ const u=T-C.land-parseInt(e.dataset.r)*0.12; e.setAttribute('opacity',c01(u/0.12).toFixed(3)); });"
          " rks.forEach((e,k)=>{ const u=T-C.land-k*0.12; e.style.opacity=c01(u/0.12).toFixed(3); const bb=e.querySelector('.hx-rb'); if(bb) bb.style.transform='scaleX('+eo(u/0.45).toFixed(4)+')'; });"
          "};")
    _driver(X, s, t, d, js)
    X.sfx(t + 0.1, "whoosh_soft", 0.3)
    X.sfx(t + f0, "tick", 0.2)
    X.sfx(t + land, "pop", 0.45, at="hit")
    A.hold_push(X, sv, t + land + 0.2, t + d, 1.03 if P else 1.04, origin=("70% 11%" if P else "50% 10%"))



# ================================================================================================ voronoi_split
def _herow(num, unit, px, uratio=0.5):
    """a conservative rendered width of a heavy display number + its small unit (digits ≈ 0.64 em, % ≈ 0.86 em)."""
    w = 0.0
    for ch in str(num):
        if ch.isdigit():
            w += 0.64
        elif ch in ",.":
            w += 0.3
        else:
            w += FT.width(ch)
    uw = 0.0
    for ch in str(unit):
        uw += 0.86 if ch == "%" else max(FT.width(ch), 0.6)
    return w * px + uw * px * uratio + 0.05 * px


def _clip_half(poly, a, b, c):
    """keep the part of a convex polygon where a·x + b·y ≤ c."""
    out = []
    n = len(poly)
    for k in range(n):
        p1 = poly[k]
        p2 = poly[(k + 1) % n]
        v1 = a * p1[0] + b * p1[1] - c
        v2 = a * p2[0] + b * p2[1] - c
        if v1 <= 0:
            out.append(p1)
        if (v1 < 0 < v2) or (v2 < 0 < v1):
            u = v1 / (v1 - v2)
            out.append((p1[0] + (p2[0] - p1[0]) * u, p1[1] + (p2[1] - p1[1]) * u))
    return out


def _power_cells(S, w, box):
    x0, y0, x1, y1 = box
    cells = []
    for i in range(len(S)):
        poly = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        for j in range(len(S)):
            if i == j or not poly:
                continue
            a = 2 * (S[j][0] - S[i][0])
            b = 2 * (S[j][1] - S[i][1])
            c = (S[j][0] ** 2 + S[j][1] ** 2) - (S[i][0] ** 2 + S[i][1] ** 2) - w[j] + w[i]
            poly = _clip_half(poly, a, b, c)
        cells.append(poly)
    return cells


def _area(poly):
    a = 0.0
    for k in range(len(poly)):
        x1, y1 = poly[k]
        x2, y2 = poly[(k + 1) % len(poly)]
        a += x1 * y2 - x2 * y1
    return abs(a) / 2


def _centroid(poly):
    a = 0.0
    cx = 0.0
    cy = 0.0
    for k in range(len(poly)):
        x1, y1 = poly[k]
        x2, y2 = poly[(k + 1) % len(poly)]
        c = x1 * y2 - x2 * y1
        a += c
        cx += (x1 + x2) * c
        cy += (y1 + y2) * c
    if abs(a) < 1e-9:
        return poly[0]
    return (cx / (3 * a), cy / (3 * a))


def _border(poly, si, sj, wi, wj):
    """length of the side a cell shares with cell j."""
    a = 2 * (sj[0] - si[0])
    b = 2 * (sj[1] - si[1])
    c = (sj[0] ** 2 + sj[1] ** 2) - (si[0] ** 2 + si[1] ** 2) - wj + wi
    nrm = math.hypot(a, b) or 1.0
    on = [q for q in poly if abs(a * q[0] + b * q[1] - c) / nrm < 0.01]
    if len(on) < 2:
        return 0.0
    return max(math.hypot(q[0] - r[0], q[1] - r[1]) for q in on for r in on)


def _lin_solve(M, v):
    """Gaussian elimination with pivoting for a small dense system."""
    n = len(v)
    R = [list(M[i]) + [v[i]] for i in range(n)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(R[r][c]))
        if abs(R[piv][c]) < 1e-12:
            return None
        R[c], R[piv] = R[piv], R[c]
        for r in range(c + 1, n):
            f = R[r][c] / R[c][c]
            for k in range(c, n + 1):
                R[r][k] -= f * R[c][k]
    out = [0.0] * n
    for r in range(n - 1, -1, -1):
        acc = R[r][n]
        for k in range(r + 1, n):
            acc -= R[r][k] * out[k]
        out[r] = acc / R[r][r]
    return out


def _weights_for(S, target, box, steps=40):
    """damped Newton on the weights until every cell area equals its target (exact polygons, deterministic)."""
    n = len(S)
    w = [0.0] * n
    cells = _power_cells(S, w, box)
    ar = [_area(c) if c else 0.0 for c in cells]
    tot = sum(target)
    floor = 0.4 * min(min(target), min(ar))
    for _ in range(steps):
        err = max(abs(ar[i] - target[i]) for i in range(n))
        if err < 0.0005 * tot:
            break
        M = [[0.0] * n for _i in range(n)]
        for i in range(n):
            for j in range(n):
                if i == j:
                    continue
                dist = math.hypot(S[i][0] - S[j][0], S[i][1] - S[j][1]) or 1.0
                g = _border(cells[i], S[i], S[j], w[i], w[j]) / (2 * dist)
                M[i][j] -= g
                M[i][i] += g
        sub = [row[: n - 1] for row in M[: n - 1]]
        dw = _lin_solve(sub, [target[i] - ar[i] for i in range(n - 1)])
        if dw is None:
            break
        dw.append(0.0)
        k = 1.0
        moved = False
        while k > 1e-4:
            w2 = [w[i] + k * dw[i] for i in range(n)]
            c2 = _power_cells(S, w2, box)
            a2 = [_area(c) if c else 0.0 for c in c2]
            e2 = max(abs(a2[i] - target[i]) for i in range(n))
            if min(a2) >= floor and e2 <= (1 - k / 2) * err:
                w, cells, ar = w2, c2, a2
                moved = True
                break
            k /= 2
        if not moved:
            break
    mw = sum(w) / n
    return [v - mw for v in w], cells


def _solve_power(shares, box, seeds_fixed, seed0, keep=None, relax=40):
    """weights (and, for auto seeds, positions) of a power diagram whose cells have the given area shares: solve the
    weights exactly, move each seed part of the way to the centre of its cell, repeat."""
    n = len(shares)
    tot = (box[2] - box[0]) * (box[3] - box[1])
    target = [sh * tot for sh in shares]
    S = [tuple(q) for q in seed0]
    if not seeds_fixed:
        for _ in range(relax):
            _w, cells = _weights_for(S, target, box, steps=6)
            nxt = []
            for i in range(n):
                x, y = S[i]
                if cells[i]:
                    gx, gy = _centroid(cells[i])
                    x += 0.35 * (gx - x)
                    y += 0.35 * (gy - y)
                if keep:
                    kb = keep[i] if isinstance(keep[0], (list, tuple)) else keep
                    x = max(kb[0], min(kb[2], x))
                    y = max(kb[1], min(kb[3], y))
                nxt.append((x, y))
            S = nxt
    w, cells = _weights_for(S, target, box)
    return S, w, cells


def _pip(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-9) + xi:
            inside = not inside
        j = i
    return inside


VOR_CSS = r"""
.m7-root .vo-l { position:absolute; text-align:center; white-space:nowrap; line-height:1.05; }
.m7-root .vo-l .a { font-family:var(--f-body); font-weight:900; }
.m7-root .vo-l .b { font-family:var(--f-num, var(--f-display)); font-weight:900; font-variant-numeric:tabular-nums; }
.m7-root .vo-l.vo-on div { text-shadow:var(--vo-halo); }
"""


VOR_MIN = 0.03        # the smallest share whose cell still holds its own name and number at a readable size


def _wide(text):
    """a generous width in em for a heavy name: some display faces set Latin letters much wider than the estimate."""
    w = 0.0
    for ch in text:
        if ord(ch) < 0x2e80:
            w += FT.width(ch) * 1.32
        else:
            w += 1.04
    return w


def _vor_name_lines(name, k):
    """the name in k lines of about equal width."""
    if k <= 1:
        return [name]
    tot = FT.width(name)
    out = []
    cur = ""
    for ch in name:
        cur += ch
        if len(out) < k - 1 and FT.width(cur) >= tot / k:
            out.append(cur)
            cur = ""
    if cur:
        out.append(cur)
    return out


def _vor_place(poly, zone, P, bw, bh, pad=12.0):
    """where the centre of a bw × bh box may stand so that the whole box is inside the convex cell and the text zone.
    Every edge is moved inwards by the half-extent of the box along its normal, so the test is exact.
    Returns the middle of that region, or None."""
    gx = sum(q[0] for q in poly) / len(poly)
    gy = sum(q[1] for q in poly) / len(poly)
    planes = []
    for k in range(len(poly)):
        x1, y1 = poly[k]
        x2, y2 = poly[(k + 1) % len(poly)]
        nx = y2 - y1
        ny = x1 - x2
        ln = math.hypot(nx, ny)
        if ln < 1e-6:
            continue
        nx /= ln
        ny /= ln
        c = nx * x1 + ny * y1
        if nx * gx + ny * gy > c:
            nx, ny, c = -nx, -ny, -c
        planes.append((nx, ny, c - pad - abs(nx) * bw / 2 - abs(ny) * bh / 2))
    planes.append((-1.0, 0.0, -(zone[0] + bw / 2)))
    planes.append((1.0, 0.0, zone[2] - bw / 2))
    planes.append((0.0, -1.0, -(zone[1] + bh / 2)))
    planes.append((0.0, 1.0, zone[3] - bh / 2))
    options = [[]]
    if P:
        # 9:16: below y 960 text ends at x 960, so either the box ends above 960 or it ends left of 960
        options = [[(1.0, 0.0, 960.0 - bw / 2)], [(0.0, 1.0, 960.0 - bh / 2)]]
    best = None
    for extra in options:
        reg = list(poly)
        for (a, b, c) in planes + extra:
            reg = _clip_half(reg, a, b, c)
            if not reg:
                break
        if not reg:
            continue
        ar = _area(reg)
        if best is None or ar > best[0]:
            best = (ar, sum(q[0] for q in reg) / len(reg), sum(q[1] for q in reg) / len(reg))
    if best is None:
        return None
    return (best[1], best[2])


def _vor_label(poly, zone, P, name, st, unit, hero):
    """the largest name + number block that fits inside the cell: {f, npx, lines, x, y, w, h} or None."""
    if len(poly) < 3:
        return None
    if hero:
        top_f, min_f = (330, 56) if P else (260, 44)
    else:
        top_f, min_f = (120, 56) if P else (100, 44)
    n_lo, n_hi = (44.0, 68.0) if P else (34.0, 56.0)
    cand = []
    for k in (1, 2, 3):
        lines = _vor_name_lines(name, k)
        if len(lines) < k:
            continue
        f = top_f
        while f >= min_f:
            npx = (n_lo + 4 if P else n_lo + 2) if hero else max(n_lo, min(n_hi, f * 0.58))
            nw = max(_wide(ln) for ln in lines) * npx
            w = max(_herow(st, unit, f), nw)
            h = npx * 1.1 * len(lines) + f * 1.05
            grow = 1.07 if hero else 1.0        # the hero swells by 6% on the landing
            pos = _vor_place(poly, zone, P, w * grow, h * grow)
            if pos is not None:
                cand.append({"f": float(f), "npx": npx, "lines": lines, "x": pos[0], "y": pos[1], "w": w, "h": h})
                break
            f -= 4
    if not cand:
        return None
    big = max(c["f"] for c in cand)
    for c in cand:
        if c["f"] >= 0.8 * big:
            return c
    return cand[0]


def _vor_layout(P, W, H, top_r, seeds, wts, shares, hi, unit, dec):
    """the partition and its labels: (box, zone, seeds, weights, cells, labels)."""
    n = len(seeds)
    box = (0.0, float(top_r), float(W), float(H))
    if P:
        zone = (60.0, top_r + 20, 1020.0, 1290.0)      # the caption line starts at about y 1328
    else:
        zone = (60.0, top_r + 20, 1860.0, 900.0)
    fixed = all(sd.get("x") is not None and sd.get("y") is not None for sd in seeds)
    if fixed:
        seed0 = []
        for sd in seeds:
            fx_ = _num("voronoi_split", sd.get("x"), "x")
            fy_ = _num("voronoi_split", sd.get("y"), "y")
            seed0.append((box[0] + (box[2] - box[0]) * fx_, box[1] + (box[3] - box[1]) * fy_))
    else:
        order = [hi] + sorted([i for i in range(n) if i != hi], key=lambda i: -wts[i])
        seed0 = [None] * n
        zx = (zone[0] + zone[2]) / 2
        zy = (zone[1] + min(zone[3], box[3])) / 2
        rx = (zone[2] - zone[0]) * 0.36
        ry = (zone[3] - zone[1]) * 0.40
        for k, i in enumerate(order):
            a = k * 2.39996 + 0.6
            rr = math.sqrt((k + 0.5) / n)
            seed0[i] = (zx + rx * rr * math.cos(a), zy + ry * rr * math.sin(a))
    lloyd = not fixed
    if P and not fixed:
        # 9:16: two rows — the bigger shares in the lower row (their cells run to the bottom edge), the highlighted
        # one in its middle; no relaxation, so every cell keeps its seed inside the writable zone
        rest = sorted([i for i in range(n) if i != hi], key=lambda i: -wts[i])
        sides = rest[:2] if n >= 3 else rest[:1]
        upp = [i for i in rest if i not in sides]
        ylo = zone[3] - 120
        yh = zone[3] - 600 if n >= 4 else zone[3] - 480
        seed0[hi] = (540.0, yh)
        if len(sides) == 2:
            seed0[sides[0]] = (150.0, ylo + 60)
            seed0[sides[1]] = (930.0, ylo + 60)
        elif sides:
            seed0[sides[0]] = (540.0, min(box[3] - 120, ylo + 300))
        yup = zone[1] + 90
        k_ = len(upp)
        for j, i in enumerate(upp):
            xx = 540 + (j - (k_ - 1) / 2) * (900.0 / max(1, k_))
            seed0[i] = (xx, yup + (30 if j % 2 else 0) * (1 if k_ > 2 else 0))
        lloyd = True
    keep = None
    if P and not fixed:
        keep = []
        for i in range(n):
            mx_, my_ = (40.0, 60.0) if i == hi else (12.0, 12.0)
            keep.append((max(80.0, seed0[i][0] - mx_), max(zone[1] + 60, seed0[i][1] - my_), min(1000.0, seed0[i][0] + mx_), min(box[3] - 60, seed0[i][1] + my_)))
    elif P:
        keep = (150.0, zone[1] + 110, 930.0, zone[3] - 190)
    else:
        keep = (180.0, zone[1] + 90, W - 180.0, zone[3] - 110)
    def labels_of(cells):
        labs = []
        for i in range(n):
            st = A.fmt(shares[i] * 100 if unit == "%" else wts[i], dec)
            labs.append(_vor_label(cells[i], zone, P, seeds[i]["label"], st, unit, i == hi))
        return labs

    def score(labs):
        """how many names fit first, then the hero size, then the smallest of the other numbers."""
        fit = [lb for lb in labs if lb is not None]
        hero = labs[hi]["f"] if labs[hi] is not None else 0.0
        rest = [labs[i]["f"] for i in range(n) if i != hi and labs[i] is not None]
        return len(fit) * 1000.0 + min(hero, 280.0 if P else 200.0) + (min(rest) * 0.6 if rest else 0.0)

    atot = (box[2] - box[0]) * (box[3] - box[1])

    def area_err(cells):
        return max(abs((_area(cells[i]) if cells[i] else 0.0) / atot - shares[i]) for i in range(n))

    S, wv, cells = _solve_power(shares, box, not lloyd, seed0, keep=keep)
    labs = labels_of(cells)
    good = area_err(cells) < 0.004 and all(lb is not None for lb in labs) and labs[hi]["f"] >= (230.0 if P else 150.0)
    fits = area_err(cells) < 0.02 and all(lb is not None for lb in labs)
    if fixed and not fits:
        # hand-placed seeds that leave a name without room: keep the arrangement but pull it up towards the text zone
        _warn("voronoi_split：给的 x / y 会让某一块放不下名字，已在保持相对位置的前提下微调")
        for c in (0.9, 0.8, 0.7, 0.6, 0.5):
            start = [(q[0], zone[1] + 60 + (q[1] - box[1]) * c * 0.95) for q in seed0]
            S2, w2, c2 = _solve_power(shares, box, True, start)
            l2 = labels_of(c2)
            if area_err(c2) < 0.004 and all(lb is not None for lb in l2):
                S, wv, cells, labs = S2, w2, c2, l2
                fits = True
                break
    if (not fixed and not good) or not fits:
        # the standard arrangement leaves a name without room: try others (seeded, so always the same) and keep the best
        best = (score(labs) if area_err(cells) < 0.004 else -1.0, S, wv, cells, labs)
        rng = random.Random(_seed("voronoi_split", n, hi, *[round(v, 4) for v in shares]))
        x0, x1 = zone[0] + 60, zone[2] - 60
        y0, y1 = zone[1] + 60, zone[3] - (60 if P else 90)
        by_size = sorted(range(n), key=lambda i: shares[i])
        for k in range(90):
            start = [None] * n
            for rank, i in enumerate(by_size):
                # bigger shares tend to start lower, where the picture runs on below the text zone
                bias = (rank + 0.5) / n
                mix = 0.75 if k % 3 == 0 else (0.4 if k % 3 == 1 else 0.0)
                if not P:
                    mix = 0.0
                u = mix * bias + (1 - mix) * rng.random()
                start[i] = (x0 + (x1 - x0) * rng.random(), y0 + (y1 - y0) * u)
            room = (x0, y0, x1, y1 + (260 if P and k % 2 else 0))
            S2, w2, c2 = _solve_power(shares, box, False, start, keep=room, relax=(3, 8, 16)[k % 3 if P else 2])
            if area_err(c2) > 0.004:
                continue
            l2 = labels_of(c2)
            sc = score(l2)
            if sc > best[0]:
                best = (sc, S2, w2, c2, l2)
        _sc, S, wv, cells, labs = best
    err = area_err(cells)
    if err > 0.01:
        _warn(f"voronoi_split：面积和份额最多差 {err * 100:.1f} 个百分点（种子位置太挤时会这样；去掉 x/y 让它自动排）")
    return box, zone, S, wv, cells, labs


def voronoi_split(X, cid, t, d, p):
    """势力划分 Voronoi Split: seeds pop in, then territories grow out of them until the fronts meet and partition the
    frame. The partition is a power diagram (weighted Voronoi) whose weights are solved at build time so that each
    cell's AREA equals its share of the total; a cell's front is the circle of power P + w, so neighbouring fronts meet
    exactly on their border, which flashes bright at the moment they collide. Live shares count up with the covered
    area; on the landing the biggest (or `hl`) cell floods with the accent and its share becomes the hero number."""
    F_ = "voronoi_split"
    P = X.portrait
    W, H = X.W, X.H
    pal, mark = _colors(X, p)
    seeds = _items(F_, p, "seeds", 2, 8, need_value=False)
    if not seeds:
        A.need(F_, t, p, ["seeds（[{\"label\": \"vivo\", \"weight\": 17}, …]，2–8 家）"])
        seeds = [{"label": "A", "weight": 60, "raw": 60}, {"label": "B", "weight": 40, "raw": 40}]
    wts = []
    for sd in seeds:
        wv = _num(F_, sd.get("weight", sd.get("value")), "weight")
        if wv is None or wv <= 0:
            _err(F_, f"`seeds` 里 {sd['label']} 要一个大于 0 的 `weight`（份额或数量）")
        wts.append(wv)
    tw_ = sum(wts)
    shares = [v / tw_ for v in wts]
    n = len(seeds)
    unit = str(p.get("unit") if p.get("unit") is not None else "%")
    dec = int(p["dec"]) if p.get("dec") is not None else 0
    hl = p.get("hl")
    if hl is None:
        hi = max(range(n), key=lambda i: wts[i])
    else:
        labs = [sd["label"] for sd in seeds]
        if str(hl) not in labs:
            _err(F_, f"`hl` {hl!r} 不在 seeds 里（有：{'、'.join(labs)}）")
        hi = labs.index(str(hl))
    if P:
        th_html, th_h = _title(X, p, 60, P_TOP, 900)
        top_r = P_TOP + (th_h + 26 if th_h else 10)
    else:
        th_html, th_h = _title(X, p, 80, L_TOP, 1500)
        top_r = (L_TOP + th_h + 18) if th_h else 100.0
    least = 0.04 if n <= 3 else VOR_MIN     # with two or three seeds a small cell is a bare corner, which wastes room
    small = [seeds[i]["label"] for i in range(n) if shares[i] < least - 1e-9]
    if small:
        _err(F_, f"{'、'.join(small)} 的份额不到 {least * 100:.0f}%，格子小得放不下名字和数字；请把小份额合并成「其他」")
    box, zone, S, wv, cells, labs_ = _vor_layout(P, W, H, top_r, seeds, wts, shares, hi, unit, dec)
    pmax_all = 0.0
    for i in range(n):
        for (vx, vy) in cells[i]:
            pmax_all = max(pmax_all, (vx - S[i][0]) ** 2 + (vy - S[i][1]) ** 2 - wv[i])
    p0 = -max(wv)
    # live area: share of the cell covered at power P, sampled
    NS = 32
    curves = []
    for i in range(n):
        poly = cells[i]
        pds = []
        if poly:
            xs = [q[0] for q in poly]
            ys = [q[1] for q in poly]
            stp = 18
            yy = min(ys) + stp / 2
            while yy < max(ys):
                xx = min(xs) + stp / 2
                while xx < max(xs):
                    if _pip(xx, yy, poly):
                        pds.append((xx - S[i][0]) ** 2 + (yy - S[i][1]) ** 2 - wv[i])
                    xx += stp
                yy += stp
        pds.sort()
        cv = []
        for k in range(NS + 1):
            pp = p0 + (pmax_all - p0) * k / NS
            c = 0
            for v in pds:
                if v <= pp:
                    c += 1
                else:
                    break
            cv.append(round(c / max(1, len(pds)), 4))
        curves.append(cv)
    # shared borders: vertices of cell i lying on the bisector with j
    edges = []
    for i in range(n):
        for j in range(i + 1, n):
            a = 2 * (S[j][0] - S[i][0])
            b = 2 * (S[j][1] - S[i][1])
            c = (S[j][0] ** 2 + S[j][1] ** 2) - (S[i][0] ** 2 + S[i][1] ** 2) - wv[j] + wv[i]
            nrm = math.hypot(a, b) or 1
            on = [q for q in cells[i] if abs(a * q[0] + b * q[1] - c) / nrm < 0.8]
            uniq = []
            for q in on:
                if all(math.hypot(q[0] - u[0], q[1] - u[1]) > 1 for u in uniq):
                    uniq.append(q)
            if len(uniq) >= 2:
                q1, q2 = uniq[0], uniq[1]
                # the power at which the two fronts first touch this border
                best = 1e30
                for k in range(41):
                    u = k / 40
                    x = q1[0] + (q2[0] - q1[0]) * u
                    y = q1[1] + (q2[1] - q1[1]) * u
                    best = min(best, (x - S[i][0]) ** 2 + (y - S[i][1]) ** 2 - wv[i])
                edges.append({"i": i, "a": [round(q1[0], 1), round(q1[1], 1)], "b": [round(q2[0], 1), round(q2[1], 1)], "ph": round(best, 1)})
    # ---- svg
    bg = pal.get("bg", "#fff")
    fg = pal.get("fg", "#111")
    acc = pal.get("accent", "#e2321f")
    dark = _dark(pal)
    tints = [0.10, 0.20, 0.14, 0.25, 0.08, 0.17, 0.22, 0.12]
    vid = f"vo_{cid}"
    defs = ""
    cells_svg = ""
    for i in range(n):
        pts = " ".join(f"{q[0]:.1f},{q[1]:.1f}" for q in cells[i]) or "0,0"
        defs += f'<clipPath id="{vid}c{i}"><polygon points="{pts}"/></clipPath>'
        col = _mix(bg, fg, tints[i % len(tints)] * (1.0 if not dark else 1.15))
        rflood = max([math.hypot(q[0] - S[i][0], q[1] - S[i][1]) for q in cells[i]] or [10])
        cells_svg += (f'<g clip-path="url(#{vid}c{i})"><circle class="vo-c" data-i="{i}" cx="{S[i][0]:.1f}" cy="{S[i][1]:.1f}" r="0" fill="{col}"/>'
                      f'<circle class="vo-c2" data-i="{i}" cx="{S[i][0]:.1f}" cy="{S[i][1]:.1f}" r="0" fill="none" stroke="{_mix(col, fg, 0.35)}" stroke-width="3" opacity=".7"/>'
                      + (f'<circle class="vo-fl" cx="{S[i][0]:.1f}" cy="{S[i][1]:.1f}" r="0" fill="{acc}" data-r="{rflood:.1f}"/>' if i == hi else "") + '</g>')
    edge_col = _mix(bg, fg, 0.75) if dark else _mix(fg, bg, 0.15)
    # the territories to come, as a faint dashed plan under the seeds (the first frame is never empty)
    ghost = "".join(f'<polygon points="{" ".join(f"{q[0]:.1f},{q[1]:.1f}" for q in cells[i])}" fill="{_mix(bg, fg, tints[i % len(tints)] * 0.45)}" stroke="{edge_col}" stroke-opacity=".7" stroke-width="3" stroke-dasharray="10 12"/>' for i in range(n) if cells[i])
    edges_svg = "".join(f'<line class="vo-e" x1="0" y1="0" x2="0" y2="0" stroke="{edge_col}" stroke-width="2" stroke-linecap="round"/>' for _e in edges)
    seeds_svg = ""
    for i in range(n):
        seeds_svg += (f'<g class="vo-s" transform="translate({S[i][0]:.1f} {S[i][1]:.1f})"><circle r="22" fill="none" stroke="{fg}" stroke-width="3" opacity=".5"/>'
                      f'<circle r="10" fill="{fg}"/></g>')
    # labels
    lab_html = ""
    lcfg = []
    for i in range(n):
        name = seeds[i]["label"]
        lb = labs_[i]
        if lb is None:
            _err(F_, f"{name} 的格子放不下名字和数字：名字写短一点（现在 {len(name)} 个字），或去掉 `x` / `y` 让它自动排")
        npx = lb["npx"]
        vpx = lb["f"]
        lw = lb["w"]
        lx = lb["x"] - lw / 2
        ly = lb["y"] - lb["h"] / 2
        # a label standing on its own seed takes the dot's place
        nh = npx * 1.1 * len(lb["lines"])
        off = 1 if (lx - 26 < S[i][0] < lx + lw + 26 and ly - 26 < S[i][1] < ly + lb["h"] + 26) else 0
        if off and S[i][1] < ly + nh + 26:
            off = 2                             # on the name itself, which stands from frame 0: no dot at all
        ink = _ink_on(acc) if i == hi else fg
        halo = ""
        if i == hi:
            sh = ", ".join(f"{math.cos(a_ * math.pi / 4) * 7:.1f}px {math.sin(a_ * math.pi / 4) * 7:.1f}px 0 {acc}" for a_ in range(8))
            halo = f" --vo-halo:{sh};"
        lab_html += (f'<div class="vo-l{" vo-hl" if i == hi else ""}" data-i="{i}" style="left:{lx:.0f}px; top:{ly:.0f}px; width:{lw:.0f}px;{halo}">'
                     f'<div class="a" style="font-size:{npx:.0f}px; color:{fg}">{"<br>".join(X.rich(ln) for ln in lb["lines"])}</div>'
                     f'<div class="b" style="font-size:{vpx:.0f}px; color:{fg}"><span class="vo-v">{A.fmt(0, dec)}</span><span style="font-size:{vpx * 0.5:.0f}px">{X.rich(unit)}</span></div></div>')
        lcfg.append({"v": round(shares[i] * 100 if unit == "%" else wts[i], 4), "ink": ink, "off": off})
    X.used_text.update("0123456789.,")
    svg = (f'<svg class="m7-svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>{defs}</defs>'
           f'<rect x="{box[0]}" y="{box[1]}" width="{box[2] - box[0]}" height="{box[3] - box[1]}" fill="{_mix(bg, fg, 0.03)}"/>'
           f'<g class="vo-gh">{ghost}</g>{cells_svg}{edges_svg}{seeds_svg}</svg>')
    _css(X, "fx-m7-vor", VOR_CSS)
    body = f'<div class="f2-body m7-root vor">{svg}{th_html}{lab_html}</div>'
    s, _k = A.stage(X, cid, t, d, p, body)
    sv = f"{s} .vor"
    if th_html:
        _title_in(X, sv, t)
    g0 = 0.15 + 0.07 * n + 0.15
    g1 = g0 + 1.2
    land = _cue(X, p, "at", t, t + g1 + 0.5) - t
    land = max(g1 + 0.2, min(land, d - 0.7))
    if g1 + 0.2 > d - 0.7:
        g0 = max(0.3, d - 0.9 - 1.2)
        g1 = g0 + 1.2
        land = d - 0.7
    # front power as a function of time: P(T) = p0 + (pmax − p0)·ease(u); border flash times from the inverse
    def p_inv(pp):
        u = (pp - p0) / (pmax_all - p0)
        u = max(0.0, min(1.0, u))
        k = 1 - (1 - u) ** (1 / 2.0)            # ease = 1 − (1 − x)²
        return g0 + (g1 - g0) * k
    for e in edges:
        e["th"] = round(p_inv(e["ph"]), 3)
    cfg = {"S": [[round(a, 1), round(b, 1)] for a, b in S], "w": [round(v, 1) for v in wv], "p0": round(p0, 1), "p1": round(pmax_all, 1),
           "g0": round(g0, 3), "g1": round(g1, 3), "land": round(land, 3), "cv": curves, "E": edges, "L": lcfg, "hi": hi, "dec": dec, "n": n,
           "acc": acc, "edge": edge_col}
    js = ("const C=" + _cfg(cfg) + ";"
          "const cs=qa('.vo-c'), c2=qa('.vo-c2'), es=qa('.vo-e'), ss_=qa('.vo-s'), ls=qa('.vo-l'), fl=q('.vo-fl');"
          "const area=(i,P)=>{ const k=(P-C.p0)/(C.p1-C.p0)*(C.cv[i].length-1); if(k<=0) return C.cv[i][0]; if(k>=C.cv[i].length-1) return 1; const a=Math.floor(k); return lerp(C.cv[i][a],C.cv[i][a+1],k-a); };"
          "const draw=(T)=>{"
          " const u=c01((T-C.g0)/(C.g1-C.g0)); const Pw=C.p0+(C.p1-C.p0)*(1-Math.pow(1-u,2)); const gh=q('.vo-gh'); if(gh) gh.setAttribute('opacity',(1-u).toFixed(3));"
          " ss_.forEach((e,i)=>{ const k=bo((T-0.15-i*0.07)/0.3); const sc=T<0.15+i*0.07?0.35:k; e.setAttribute('transform','translate('+C.S[i][0]+' '+C.S[i][1]+') scale('+sc.toFixed(3)+')'); e.setAttribute('opacity',(T<0.15+i*0.07?0.5:1).toFixed(2)); });"
          " cs.forEach((e,i)=>{ const r=Math.sqrt(Math.max(0,Pw+C.w[i])); e.setAttribute('r',r.toFixed(1)); c2[i].setAttribute('r',r.toFixed(1)); c2[i].setAttribute('opacity',(0.7*(1-u)).toFixed(3)); });"
          " C.E.forEach((ed,k)=>{ const e=es[k]; const s=C.S[ed.i], wi=C.w[ed.i]; const dx=ed.b[0]-ed.a[0], dy=ed.b[1]-ed.a[1]; const ax=ed.a[0]-s[0], ay=ed.a[1]-s[1];"
          "  const A_=dx*dx+dy*dy, B_=2*(ax*dx+ay*dy), C_=ax*ax+ay*ay-wi-Pw; const D_=B_*B_-4*A_*C_;"
          "  if(D_<0||A_<=0){ e.setAttribute('opacity','0'); return; } const r1=(-B_-Math.sqrt(D_))/(2*A_), r2=(-B_+Math.sqrt(D_))/(2*A_); const t1=Math.max(0,r1), t2=Math.min(1,r2);"
          "  if(t2<=t1){ e.setAttribute('opacity','0'); return; }"
          "  e.setAttribute('x1',(ed.a[0]+dx*t1).toFixed(1)); e.setAttribute('y1',(ed.a[1]+dy*t1).toFixed(1)); e.setAttribute('x2',(ed.a[0]+dx*t2).toFixed(1)); e.setAttribute('y2',(ed.a[1]+dy*t2).toFixed(1));"
          "  const fl_=Math.max(0,1-(T-ed.th)/0.4)*(T>=ed.th?1:0); e.setAttribute('opacity','1'); e.setAttribute('stroke-width',(2+5*fl_).toFixed(2)); e.setAttribute('stroke',fl_>0.05?mixc(C.edge,'#ffffff',fl_):C.edge); });"
          " ls.forEach((e,i)=>{ const a=area(i,Pw); const on=ss(0.35,0.7,a); const vb=e.querySelector('.b'); vb.style.opacity=on.toFixed(3); const gone=Math.max(ss(C.g1-0.15,C.g1+0.2,T), C.L[i].off?on:0, C.L[i].off===2?1:0); ss_[i].setAttribute('opacity',(parseFloat(ss_[i].getAttribute('opacity'))*(1-gone)).toFixed(3)); const v=C.L[i].v*a; const s_=fmt(v,C.dec); const vv=e.querySelector('.vo-v'); if(vv.textContent!==s_) vv.textContent=s_;"
          "  if(i===C.hi){ const k=c01((T-C.land)/0.5); e.querySelectorAll('div').forEach(d=>d.style.color=k>0.3?C.L[i].ink:''); e.classList.toggle('vo-on', k>0.3); e.style.transform='scale('+(1+0.06*Math.max(0,1-Math.abs(T-C.land-0.4)/0.25)).toFixed(4)+')'; } });"
          " if(fl){ const k=e5((T-C.land)/0.5); fl.setAttribute('r',(parseFloat(fl.dataset.r)*k).toFixed(1)); fl.setAttribute('opacity',(T<C.land?0:(0.92+0.06*Math.sin((T-C.land)*2.5))).toFixed(3)); }"
          "};")
    _driver(X, s, t, d, js)
    X.sfx(t + 0.15, "pop", 0.25)
    X.sfx(t + g0, "whoosh_soft", 0.3)
    hits = sorted(e["th"] for e in edges)[:3]
    for h_ in hits:
        X.sfx(t + h_, "tick", 0.25, at="hit")
    X.sfx(t + land, "hit", 0.45, at="hit")
    A.hold_push(X, sv, t + land + 0.3, t + d, 1.03 if P else 1.04, origin=("70% 11%" if P else "50% 10%"))


FX = {"cut_line": cut_line, "signal_trace": signal_trace, "arc_progress": arc_progress, "phase_disc": phase_disc,
      "cluster_zoom": cluster_zoom, "hex_cartogram": hex_cartogram, "voronoi_split": voronoi_split}
