"""fx5 · physics and material: things with weight, simulated in Python (or as closed-form motion of time) so every frame
is a pure function of timeline time and any frame can be seeked.

shatter_swap   the old number is a solid slab: it cracks from an impact point along the real fracture lines, shatters
               into its own pieces (each shard carries its part of the text, with thickness) that fly, spin in 3D,
               bounce once and come to rest as rubble; the new number rises from behind and lands on the cue word
coin_pile      coins / boxes / people fall and stack into columns (or heaps) whose heights ARE the values; 1–3 piles
               race, each with a riding counter; the camera tilts as they grow; 9:16 piles grow from the bottom edge
balance_scale  a beam balance: weights of true value drop one by one on to two pans, the beam swings with damped
               oscillation to the true ratio angle, the difference is stated at the end
paper_fold     an accordion sheet (letter / list / map / contract) opens fold by fold in real 3D (nested hinges, hinge
               shading, paper back colour); 9:16 hangs downward past the bottom edge, 16:9 stands like a folding screen
rope_pull      a tug of war over a ground ruler: the centre marker is dragged with strain and slip to each step's true
               share (2021 → 2024 …), the teams lean and their feet kick up dust
domino_cost    a causal chain of dominoes whose heights are the true values; each knocks the next, the camera tracks
               and zooms out as they grow, the last and tallest lands on the cue word

Every effect has its own 16:9 and 9:16 composition. Colours / fonts come only from the style tokens (--bg --fg --muted
--accent --card --card-fg --line and the --k-* skin variables); proportions that stand for values are computed from them.
"""
import importlib.util
import math
import pathlib
import random
import sys

if "h9fx__fx2" not in sys.modules:
    _s = importlib.util.spec_from_file_location("h9fx__fx2", pathlib.Path(__file__).with_name("_fx2.py"))
    sys.modules["h9fx__fx2"] = importlib.util.module_from_spec(_s)
    _s.loader.exec_module(sys.modules["h9fx__fx2"])
A = sys.modules["h9fx__fx2"]
K = A.K
from h9 import fit as FT

FPS = 60.0

CSS = r"""
.f5-root { position:absolute; inset:0; }
.f5-root .abs { position:absolute; left:0; top:0; }
.f5-root .lbl { position:absolute; font-family:var(--f-body); font-weight:800; color:var(--fg); white-space:nowrap; line-height:1.2; }
.f5-root .mut { color:var(--muted); }
.f5-root .num { font-family:var(--f-num, var(--f-display)); font-weight:900; font-variant-numeric:tabular-nums; letter-spacing:-.02em; line-height:1; white-space:nowrap; }
.f5-root .dsp { font-family:var(--f-display); font-weight:900; line-height:1.12; }
.f5-root .sl { display:block; white-space:nowrap; }
.f5-root svg.f5-svg { position:absolute; left:0; top:0; overflow:visible; }

/* shatter_swap */
.f5-root .ss-cam { position:absolute; inset:0; perspective:1900px; }
.f5-root .ss-slab, .f5-root .ss-new, .f5-root .ss-sh { position:absolute; }
.f5-root .ss-face { position:absolute; inset:0; box-sizing:border-box; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; overflow:hidden;
  border-radius:min(var(--k-rs), 14px); }
.f5-root .ss-old .ss-face { background:var(--card); color:var(--card-fg);
  background-image:linear-gradient(160deg, color-mix(in srgb, #fff 16%, transparent), transparent 45%, color-mix(in srgb, #000 10%, transparent)); }
.f5-root .ss-edge { position:absolute; inset:0; border-radius:min(var(--k-rs), 14px); background:color-mix(in srgb, var(--card) 55%, #000); }
.f5-root .ss-new .ss-face { background:var(--mark); color:var(--on-mark);
  background-image:linear-gradient(160deg, color-mix(in srgb, #fff 18%, transparent), transparent 50%, color-mix(in srgb, #000 14%, transparent)); }
.f5-root .ss-new .ss-edge { background:color-mix(in srgb, var(--mark) 55%, #000); }
.f5-root .ss-tag { position:absolute; left:28px; top:22px; font-family:var(--f-body); font-weight:800; white-space:nowrap; opacity:.72; }
.f5-root .ss-dim { position:absolute; inset:0; background:#000; border-radius:min(var(--k-rs), 14px); }
.f5-root .ss-sweep { position:absolute; top:-10%; height:120%; width:28%; background:linear-gradient(90deg, transparent, color-mix(in srgb, #fff 34%, transparent), transparent);
  transform:skewX(-18deg); }
.f5-root .ss-sh { transform-style:preserve-3d; opacity:0; }
.f5-root .ss-sh > .ss-edge { transform:translateZ(-16px); }
.f5-root .ss-sh .ss-shade { position:absolute; inset:0; background:#000; opacity:0; }
.f5-root .ss-crack line { stroke:color-mix(in srgb, var(--card-fg) 78%, transparent); stroke-linecap:round; }
.f5-root .ss-flash { position:absolute; border-radius:50%; background:radial-gradient(circle, color-mix(in srgb, #fff 90%, transparent), transparent 65%); opacity:0; }
.f5-root .ss-ring { position:absolute; border-radius:50%; border:5px solid var(--mark); opacity:0; }
.f5-root .ss-floor { position:absolute; left:0; right:0; bottom:0; background:linear-gradient(180deg, color-mix(in srgb, var(--fg) 10%, var(--bg)), color-mix(in srgb, var(--fg) 4%, var(--bg))); border-top:3px solid color-mix(in srgb, var(--fg) 30%, transparent); }
.f5-root .ss-note, .f5-root .ss-lab { z-index:3; }
.f5-root .ss-mote { position:absolute; width:8px; height:8px; border-radius:50%; background:color-mix(in srgb, var(--fg) 45%, transparent); opacity:0; }
.f5-root .ss-shadow { position:absolute; border-radius:50%; background:radial-gradient(closest-side, rgba(0,0,0,.34), transparent); }

/* paper_fold */
.f5-root .pf-cam { position:absolute; inset:0; perspective:2300px; }
.f5-root .pf-move { position:absolute; left:0; top:0; transform-style:preserve-3d; }
.f5-root .pf-p { position:absolute; transform-style:preserve-3d; }
.f5-root .pf-f { position:absolute; inset:0; backface-visibility:hidden; -webkit-backface-visibility:hidden; overflow:hidden; box-sizing:border-box; }
.f5-root .pf-f.fr { background:var(--card); color:var(--card-fg); }
.f5-root .pf-f.bk { transform:rotateX(180deg); background:color-mix(in srgb, var(--card) 84%, #8a6a3a);
  background-image:repeating-linear-gradient(45deg, transparent 0 22px, color-mix(in srgb, var(--card-fg) 7%, transparent) 22px 24px); }
.f5-root .pf-f.fr { box-shadow:inset 0 0 0 2px color-mix(in srgb, var(--card-fg) 10%, transparent); }
.f5-root .pf-h .pf-f.bk { transform:rotateY(180deg); }
.f5-root .pf-sh { position:absolute; inset:0; background:#000; opacity:0; pointer-events:none; }
.f5-root .pf-crease { position:absolute; background:linear-gradient(var(--pf-cd), color-mix(in srgb, #000 16%, transparent), transparent); pointer-events:none; }
.f5-root .pf-ttl { position:absolute; font-family:var(--f-display); font-weight:900; color:var(--card-fg); line-height:1.18; }
.f5-root .pf-ln { position:absolute; font-family:var(--f-body); font-weight:700; color:var(--card-fg); line-height:1.32; }
.f5-root .pf-row { position:absolute; display:flex; align-items:baseline; font-family:var(--f-body); font-weight:800; color:var(--card-fg); white-space:nowrap; }
.f5-root .pf-row .dots { flex:1; border-bottom:3px dotted color-mix(in srgb, var(--card-fg) 40%, transparent); margin:0 .35em; transform:translateY(-.25em); }
.f5-root .pf-row .v { font-family:var(--f-num, var(--f-display)); font-weight:900; color:var(--mark-card); }
.f5-root .pf-idx { position:absolute; font-family:var(--f-mono, var(--f-body)); font-weight:800; color:var(--mark-card); letter-spacing:.08em; white-space:nowrap; }
.f5-root .pf-img { position:absolute; object-fit:cover; border-radius:min(var(--k-rs), 10px); }
.f5-root .pf-seal { position:absolute; border-radius:50%; border:6px solid var(--mark-card); color:var(--mark-card); display:flex; align-items:center; justify-content:center;
  font-family:var(--f-display); font-weight:900; text-align:center; line-height:1.1; transform:rotate(-14deg); opacity:.85; }
.f5-root .pf-sign { position:absolute; height:3px; background:color-mix(in srgb, var(--card-fg) 50%, transparent); }
.f5-root .pf-desk { position:absolute; left:0; right:0; bottom:0; }
.f5-root .pf-cast { position:absolute; left:0; top:0; background:rgba(0,0,0,.42); filter:blur(18px); border-radius:14px; transform-origin:0 0; }
.f5-root .pf-pool { position:absolute; border-radius:50%; background:radial-gradient(closest-side, color-mix(in srgb, var(--bg) 78%, var(--fg)), transparent); }
"""


# ------------------------------------------------------------------------------------------------ shared helpers
def _css(X):
    X.css("fx-f5-phys", CSS)


def _fail(F, msg):
    raise SystemExit(f"{F}：{msg}")


def _need(F, t, p, missing):
    """missing content is a build error (never an empty skeleton), in Chinese, naming the parameter."""
    if not missing:
        return False
    if p.get("skeleton") is True:
        return True
    raise SystemExit(f"{F}（{t:.2f} 秒）缺内容：" + "；".join(missing) + "。补上再构建（确实要空架子才写 skeleton: true）")


def _warn(msg):
    print(f"warning: {msg}", file=sys.stderr)


def _str(v):
    if v is None or v is False:
        return ""
    return str(v).strip()


def _num(F, p, key, dflt=None, lo=None, hi=None):
    v = p.get(key)
    if v is None or v == "":
        return dflt
    if isinstance(v, bool):
        _fail(F, f"`{key}` 要写数字，现在是 {v!r}")
    if isinstance(v, str):
        s = v.replace(",", "").replace("，", "").replace("%", "").strip()
        try:
            v = float(s)
        except ValueError:
            _fail(F, f"`{key}` 要写数字，现在是 {p.get(key)!r}")
    if not isinstance(v, (int, float)) or v != v:
        _fail(F, f"`{key}` 要写数字")
    v = float(v)
    if lo is not None and v < lo:
        _fail(F, f"`{key}` 不能小于 {lo:g}（现在是 {v:g}）")
    if hi is not None and v > hi:
        _fail(F, f"`{key}` 不能大于 {hi:g}（现在是 {v:g}）")
    return v


def _val(F, where, v):
    """an item value: number or numeric string → float."""
    if isinstance(v, bool) or v is None or v == "":
        _fail(F, f"{where} 缺数值 `value`")
    if isinstance(v, str):
        s = v.replace(",", "").replace("，", "").replace("%", "").strip()
        try:
            return float(s)
        except ValueError:
            _fail(F, f"{where} 的 `value` 要写数字，现在是 {v!r}")
    return float(v)


def _dec(v):
    s = str(v).replace("%", "")
    if "." in s:
        return len(s.split(".")[1])
    return 0


def _fmt(v, dec=0):
    return f"{v:,.{dec}f}"


def _colors(X, p):
    """(palette, mark, on_mark, mark_card): the stressed colour on the page ground and on cards (accent when it reads
    ≥ 3:1 there, else the next token that does) and the text colour on the mark."""
    from h9.aefx import _contrast
    pal = A.pal(X, p)

    def pick(ground):
        for key in ("accent", "fg", "card-fg", "bg"):
            c = pal.get(key)
            if c and ground and _contrast(c, ground) >= 3.0:
                return c
        return pal.get("accent", "#e2321f")
    mark = pick(pal.get("bg"))
    mark_card = pick(pal.get("card"))
    return pal, mark, K._on(mark), mark_card


def _fit(text, w, max_px, min_px, lines=1, lh=1.2):
    f = FT.fit_text(A.strip(text), w, max_px * lh * lines + 1, max_px, min_px, lh=lh, max_lines=lines)
    return f.px, f.lines


def _isnum(s):
    s = A.strip(s).strip()
    if not s:
        return False
    for ch in s:
        if not (ch.isdigit() or ch in ".,%+-−$¥€£×x:：/ "):
            if ch not in "万亿千百元倍":
                return False
    return any(ch.isdigit() for ch in s)


def _lines_html(X, lines):
    out = ""
    for ln in lines:
        out += f'<span class="sl">{K.hl_html(X, ln)}</span>'
    return out


def _cue(X, p, key, t, d, say, dflt):
    """absolute time of the key moment: p[key] ("@词" / seconds into the beat) first, then when the narration says
    `say`, else `dflt`."""
    v = p.get(key)
    if v is not None:
        r = K.U.when(X, v, t, None)
        if r is not None:
            return float(r)
    if say and getattr(X, "chars", None):
        hit = X.spoken_at(A.strip(say), t, t + d)
        if hit is not None:
            return float(hit)
    return dflt


def _drive(X, s, t, d, pre, body):
    """one driver tween over the whole beat: `body` (JS) runs on every seek with T = seconds since the beat start and
    R = the stage root. All motion in this file is computed from T, never from frame-to-frame state."""
    X.tw('(()=>{const R=document.querySelector("' + s + '"); if(!R) return; const q=c=>R.querySelector(c), qa=c=>Array.from(R.querySelectorAll(c));'
         + 'const cl=(v,a,b)=>Math.max(a,Math.min(b,v)), eo=u=>1-Math.pow(1-cl(u,0,1),3), ei=u=>Math.pow(cl(u,0,1),2), eio=u=>{u=cl(u,0,1); return u<.5?4*u*u*u:1-Math.pow(-2*u+2,3)/2;};'
         + pre + ' const V={u:0}; const draw=()=>{const T=V.u; ' + body + ' }; draw();'
         + f'tl.fromTo(V,{{u:0}},{{u:{d:.3f},duration:{d:.3f},ease:"none",immediateRender:false,onUpdate:draw}},{t:.3f});}})();')


def _clip_poly(poly, a, b, c):
    """keep the part of convex polygon `poly` where a·x + b·y ≤ c."""
    out = []
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        in1 = a * x1 + b * y1 <= c + 1e-9
        in2 = a * x2 + b * y2 <= c + 1e-9
        if in1:
            out.append((x1, y1))
        if in1 != in2:
            den = a * (x2 - x1) + b * (y2 - y1)
            if abs(den) > 1e-12:
                k = (c - a * x1 - b * y1) / den
                out.append((x1 + (x2 - x1) * k, y1 + (y2 - y1) * k))
    return out


def _area(poly):
    s = 0.0
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        s += x1 * y2 - x2 * y1
    return s / 2.0


def _centroid(poly):
    a = _area(poly)
    if abs(a) < 1e-9:
        xs = [q[0] for q in poly]
        ys = [q[1] for q in poly]
        return sum(xs) / len(xs), sum(ys) / len(ys)
    cx = cy = 0.0
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        f = x1 * y2 - x2 * y1
        cx += (x1 + x2) * f
        cy += (y1 + y2) * f
    return cx / (6 * a), cy / (6 * a)


def _voronoi(seeds, w, h):
    """cells of `seeds` clipped to the w×h rectangle (O(n²) half-plane clipping; n ≤ 40)."""
    cells = []
    for i, (xi, yi) in enumerate(seeds):
        poly = [(0.0, 0.0), (w, 0.0), (w, h), (0.0, h)]
        for j, (xj, yj) in enumerate(seeds):
            if i == j:
                continue
            a = xj - xi
            b = yj - yi
            c = (xj * xj + yj * yj - xi * xi - yi * yi) / 2.0
            poly = _clip_poly(poly, a, b, c)
            if len(poly) < 3:
                break
        if len(poly) >= 3 and abs(_area(poly)) > 40:
            cells.append(poly)
    return cells


# ------------------------------------------------------------------------------------------------ shatter_swap
def shatter_swap(X, cid, t, d, p):
    """碎裂换数 Shatter Swap: the old number is a slab of material. An impact cracks it (the cracks run along the real
    fracture lines, outward from the impact point), a second impact shatters it: every shard carries its own piece of
    the old text, has thickness, flies off with gravity, spins in 3D, bounces once and comes to rest as rubble on the
    floor. The new number rises from behind on its own plate and lands on the cue word."""
    F = "shatter_swap"
    old = _str(p.get("from"))
    new = _str(p.get("to"))
    miss = []
    if not old:
        miss.append("`from`（旧的数字或说法，会被打碎的那块）")
    if not new:
        miss.append("`to`（新的数字或说法，从后面升起来的那块）")
    _need(F, t, p, miss)
    old = old or "—"
    new = new or "—"
    label = _str(p.get("label"))
    note = _str(p.get("note"))
    from_label = _str(p.get("from_label"))
    to_label = _str(p.get("to_label"))
    imp = p.get("impact", "auto")
    if isinstance(imp, (list, tuple)) and len(imp) == 2:
        try:
            fx_, fy_ = float(imp[0]), float(imp[1])
        except (TypeError, ValueError):
            _fail(F, f"`impact` 写 left / center / right / top / bottom，或 [横向比例, 纵向比例]（0–1），现在是 {imp!r}")
        fx_ = min(0.9, max(0.1, fx_))
        fy_ = min(0.9, max(0.1, fy_))
    else:
        named = {"auto": (0.62, 0.40), "center": (0.5, 0.5), "left": (0.24, 0.45), "right": (0.76, 0.45), "top": (0.5, 0.2), "bottom": (0.5, 0.8)}
        if imp not in named:
            _fail(F, f"`impact` 写 left / center / right / top / bottom，或 [横向比例, 纵向比例]，现在是 {imp!r}")
        fx_, fy_ = named[imp]
    pal, mark, on_mark, mark_card = _colors(X, p)
    P = X.portrait
    W, H = X.W, X.H
    G = A.frame(X, p)
    hh = 0
    head = ""
    if p.get("title"):
        head, hh = A.head(X, {"title": p.get("title")}, G["x0"], G["y0"], G["w"], align="center" if P else "left")
    y = G["y0"] + hh
    # ---- geometry
    if P:
        sw, sh = 980.0, 500.0
        sx = (W - sw) / 2
        lab_px, lab_l = _fit(label, G["w"] - 40, 56, 40, 2) if label else (0, [])
        lab_top = y + 24
        lab_h = lab_px * 1.25 * len(lab_l)
        sy = max(lab_top + lab_h + 40, 510.0)
        if sy + sh > 1060:
            sh = max(420.0, 1060 - sy)
        floor = H - 110.0
        rub = (1400.0, 1890.0)              # rubble lies scattered over the floor from y 1400 to the bottom edge
        note_top = sy + sh + 50
        note_w = 880.0
        note_x = (W - note_w) / 2
    else:
        sw, sh = 1200.0, 600.0
        lab_px, lab_l = _fit(label, sw, 48, 34, 1) if label else (0, [])
        lab_top = y + 4
        lab_h = lab_px * 1.3 * len(lab_l)
        sy = max(lab_top + lab_h + 24, 190.0)
        if sy + sh > 860:
            sh = max(420.0, 860 - sy)
        sx = (W - sw) / 2
        floor = H - 44.0
        rub = (925.0, 1066.0)
        note_top = sy + sh + 22
        note_w = sw
        note_x = sx
    tag_px = 40 if P else 34
    big_lines = 1 if (_isnum(old) and _isnum(new)) else 3
    ofs_top = (tag_px * 1.6) if (from_label or to_label) else 0

    def face(text, tag, cls_num):
        num = _isnum(text)
        if num:
            px, ls = _fit(text, sw - 110, 440 if P else 460, 60, 1, 1.0)
            body = f'<div class="num" style="font-size:{px:.0f}px; margin-top:{ofs_top * 0.5:.0f}px">{X.rich(ls[0])}</div>'
        else:
            px, ls = _fit(text, sw - 110, 130 if P else 120, 48 if P else 40, big_lines, 1.15)
            body = f'<div class="dsp" style="font-size:{px:.0f}px; margin-top:{ofs_top * 0.5:.0f}px">{_lines_html(X, ls)}</div>'
        tg = ""
        if tag:
            tpx, tl_ = _fit(tag, sw - 80, tag_px, 28, 1)
            tg = f'<div class="ss-tag" style="font-size:{tpx:.0f}px">{X.rich(tl_[0])}</div>'
        return tg + body
    old_face = face(old, from_label, "o")
    new_face = face(new, to_label, "n")
    rng = random.Random(f"{F}|{old}|{new}|{sw:.0f}")
    # ---- fracture: Voronoi cells around the impact point, denser near it (radial glass break)
    ix, iy = fx_ * sw, fy_ * sh
    seeds = [(ix + rng.uniform(-6, 6), iy + rng.uniform(-6, 6))]
    rings = [(0.06, 4), (0.14, 6), (0.25, 8), (0.38, 10), (0.53, 12), (0.7, 13), (0.88, 14), (1.06, 15)]
    diag = math.hypot(max(ix, sw - ix), max(iy, sh - iy))
    a0 = rng.uniform(0, math.pi)
    for rr, cnt in rings:
        for k in range(cnt):
            ang = a0 + (k + rng.uniform(-0.3, 0.3)) * 2 * math.pi / cnt
            rad = rr * diag * rng.uniform(0.86, 1.14)
            qx = ix + rad * math.cos(ang)
            qy = iy + rad * math.sin(ang) * 0.9
            if -40 < qx < sw + 40 and -40 < qy < sh + 40:
                seeds.append((min(sw - 2, max(2, qx)), min(sh - 2, max(2, qy))))
        a0 += 0.37
    cells = _voronoi(seeds, sw, sh)
    # crack lines: the inner edges of the cells, drawn outward from the impact
    seen = set()
    cracks = []
    for poly in cells:
        for i in range(len(poly)):
            x1, y1 = poly[i]
            x2, y2 = poly[(i + 1) % len(poly)]
            on_border = False
            for (u1, u2, lim) in ((x1, x2, 0.0), (x1, x2, sw), (y1, y2, 0.0), (y1, y2, sh)):
                if abs(u1 - lim) < 1.0 and abs(u2 - lim) < 1.0:
                    on_border = True
            if on_border or math.hypot(x2 - x1, y2 - y1) < 3:
                continue
            key = tuple(sorted([(round(x1), round(y1)), (round(x2), round(y2))]))
            if key in seen:
                continue
            seen.add(key)
            d1 = math.hypot(x1 - ix, y1 - iy)
            d2 = math.hypot(x2 - ix, y2 - iy)
            if d2 < d1:
                x1, y1, x2, y2, d1, d2 = x2, y2, x1, y1, d2, d1
            cracks.append([round(x1, 1), round(y1, 1), round(x2, 1), round(y2, 1), round(d1 / diag, 3), round(math.hypot(x2 - x1, y2 - y1), 1)])
    crack_svg = (f'<svg class="ss-crack f5-svg" width="{sw:.0f}" height="{sh:.0f}" viewBox="0 0 {sw:.0f} {sh:.0f}">'
                 + "".join(f'<line x1="{c[0]}" y1="{c[1]}" x2="{c[2]}" y2="{c[3]}" stroke-width="{3.2 if c[4] < 0.35 else 2.2}" stroke-dasharray="{c[5]:.1f}" stroke-dashoffset="{c[5]:.1f}"/>' for c in cracks)
                 + '</svg>')
    crack_full = (f'<svg class="f5-svg ss-crack" width="{sw:.0f}" height="{sh:.0f}" viewBox="0 0 {sw:.0f} {sh:.0f}">'
                  + "".join(f'<line x1="{c[0]}" y1="{c[1]}" x2="{c[2]}" y2="{c[3]}" stroke-width="2.4"/>' for c in cracks if c[4] < 0.5)
                  + '</svg>')
    # ---- timing: the new number lands on the cue; the shatter is 0.38 s before; the first crack 0.55 s before that
    cue = _cue(X, p, "at", t, d, new, t + d * 0.5)
    lo = t + 1.45
    hi = t + d - 0.9
    if hi < lo:
        hi = lo = t + max(0.9, d * 0.6)
    cue = min(max(cue, lo), hi)
    hit = cue - 0.38
    crack0 = hit - 0.55
    drop_land = min(t + 0.42, crack0 - 0.15)
    # ---- shards: closed-form ballistics with one bounce and a slide (all in stage px, s)
    g = 4300.0
    sh_data = []
    floor_hits = []
    for poly in cells:
        cx, cy = _centroid(poly)
        r = max(math.hypot(q[0] - cx, q[1] - cy) for q in poly)
        dx, dy = cx - ix, cy - iy
        dist = math.hypot(dx, dy) or 1.0
        near = max(0.0, 1.0 - dist / diag)
        sp = 260 + 820 * near + rng.uniform(0, 160)
        vx = dx / dist * sp + rng.uniform(-60, 60)
        vy = dy / dist * sp * 0.7 - rng.uniform(250, 620) * (0.5 + near)
        vz = rng.uniform(-260, 140) * (0.4 + near)
        wx = rng.choice((-1, 1)) * rng.uniform(160, 520)
        wy = rng.choice((-1, 1)) * rng.uniform(120, 440)
        wz = rng.choice((-1, 1)) * rng.uniform(60, 380)
        x0 = sx + cx
        y0 = sy + cy
        yc = rng.uniform(rub[0], rub[1]) - r * 0.12
        # the new number must be clear of every shard 0.25 s after the cue: anything still over the plate then is
        # given enough downward speed to be below the plate's bottom edge by that moment
        tc = (cue + 0.25) - hit
        xc = x0 + vx * tc
        if sx - r * 1.15 < xc < sx + sw + r * 1.15:
            vy_need = (sy + sh + r * 1.15 - y0 - 0.5 * g * tc * tc) / tc
            if vy < vy_need:
                vy = vy_need
        tf = (-vy + math.sqrt(vy * vy + 2 * g * max(1.0, yc - y0))) / g
        floor_hits.append(hit + tf)
        pts = " ".join(f"{q[0]:.1f}px {q[1]:.1f}px" for q in poly)
        sh_data.append({"poly": pts, "c": [round(cx, 1), round(cy, 1)], "v": [round(x0, 1), round(y0, 1), round(vx, 1), round(vy, 1), round(vz, 1),
                        round(wx, 1), round(wy, 1), round(wz, 1), round(yc, 1), round(tf, 4), round(rng.uniform(80, 86), 1)]})
    # ---- html
    html = [head]
    html.append(f'<div class="ss-floor" style="top:{floor:.0f}px"></div>')
    if label:
        html.append(f'<div class="lbl ss-lab" style="left:{(G["x0"] if P else sx):.0f}px; top:{lab_top:.0f}px; width:{(G["w"] if P else sw):.0f}px; text-align:center; font-size:{lab_px:.0f}px; line-height:1.25">{_lines_html(X, lab_l)}</div>')
    html.append(f'<div class="ss-cam" style="perspective-origin:50% {floor - 520:.0f}px"><div class="ss-push abs" style="width:100%; height:100%; transform-style:preserve-3d">')
    html.append(f'<div class="ss-shadow" style="left:{sx + sw * 0.08:.0f}px; top:{floor - 26:.0f}px; width:{sw * 0.84:.0f}px; height:52px"></div>')
    geo = f"left:{sx:.1f}px; top:{sy:.1f}px; width:{sw:.0f}px; height:{sh:.0f}px"
    html.append(f'<div class="ss-new" style="{geo}"><div class="ss-edge" style="transform:translate(0,14px)"></div><div class="ss-face">{new_face}<i class="ss-sweep"></i></div><i class="ss-dim"></i></div>')
    html.append(f'<div class="ss-slab ss-old" style="{geo}"><div class="ss-edge" style="transform:translate(0,14px)"></div><div class="ss-face">{old_face}{crack_svg}</div></div>')
    for i, sd in enumerate(sh_data):
        cp = f"clip-path:polygon({sd['poly']}); -webkit-clip-path:polygon({sd['poly']})"
        html.append(f'<div class="ss-sh ss-old sh{i}" data-layout-ignore data-safe="ignore" style="{geo}; transform-origin:{sd["c"][0]}px {sd["c"][1]}px">'
                    f'<div class="ss-edge" style="{cp}"></div><div class="ss-face" style="{cp}">{old_face}{crack_full}<i class="ss-shade"></i></div></div>')
    html.append(f'<i class="ss-flash" style="left:{sx + ix - 160:.0f}px; top:{sy + iy - 160:.0f}px; width:320px; height:320px"></i>')
    html.append(f'<i class="ss-ring" style="left:{sx + ix - 60:.0f}px; top:{sy + iy - 60:.0f}px; width:120px; height:120px"></i>')
    for k in range(12):
        html.append(f'<i class="ss-mote m{k}" style="left:{sx + sw * (0.04 + 0.92 * ((k * 7) % 12) / 11):.0f}px; top:{floor - 8:.0f}px"></i>')
    html.append('</div></div>')
    if note:
        npx, nl = _fit(note, note_w, 46 if P else 38, 40 if P else 34, 2, 1.3)
        html.append(f'<div class="lbl mut ss-note" style="left:{note_x:.0f}px; top:{note_top:.0f}px; width:{note_w:.0f}px; text-align:center; font-size:{npx:.0f}px; line-height:1.3">{_lines_html(X, nl)}</div>')
    _css(X)
    sv = f"--mark:{mark}; --on-mark:{on_mark}; --mark-card:{mark_card}"
    s, k_ = A.stage(X, cid, t, d, p, f'<div class="f2-body f5-root" style="{sv}">{"".join(html)}</div>')
    if head:
        A.head_in(X, s, t, k_)
    X.used_text.update(old + new + from_label + to_label)
    r0 = t
    data = [sd["v"] for sd in sh_data]
    crk = [[c[4]] for c in cracks]
    pre = (f'const D={A.js(data)}, C={A.js(crk)}, g={g}, hit={hit - r0:.3f}, cue={cue - r0:.3f}, c0={crack0 - r0:.3f}, land={drop_land - r0:.3f}, sy={sy:.1f}, fl={floor:.1f};'
           'const slab=q(".ss-slab"), nw=q(".ss-new"), dim=q(".ss-new .ss-dim"), sw_=q(".ss-new .ss-sweep"), fla=q(".ss-flash"), ring=q(".ss-ring"), sha=q(".ss-shadow");'
           'const SH=qa(".ss-sh"), SD=SH.map(e=>e.querySelector(".ss-shade")), LN=qa(".ss-slab .ss-crack line"), MO=qa(".ss-mote");'
           'const near=(a,b)=>{let k=Math.round((a-b)/360); return b+360*k;};')
    body = (
        # the slab falls in with weight (gravity, squash) and waits; cracks run out from the impact
        'let fy=0, sq=1, sc=1; if(T<land){const u=cl(T/Math.max(.05,land),0,1); fy=-(fl+200)*(1-u*u);} else {const v=T-land; sq=1-.07*Math.exp(-9*v)*Math.cos(18*v); fy=-7*Math.sin(Math.min(v,hit-land)*2.4); sc=1+.018*Math.min(v,hit-land);}'
        'let jx=0, jy=0; if(T>=c0 && T<hit){const v=T-c0; jx=6*Math.exp(-14*v)*Math.sin(v*90); jy=3*Math.exp(-14*v)*Math.cos(v*70);}'
        'slab.style.transform="translate("+jx.toFixed(1)+"px,"+(fy+jy).toFixed(1)+"px) scale("+sc.toFixed(4)+") scaleY("+sq.toFixed(3)+")"; slab.style.transformOrigin="50% 100%";'
        'slab.style.opacity=T<hit?1:0; nw.style.opacity=T<hit-.02?0:1;'
        'sha.style.opacity=(T<land?cl(T/Math.max(.05,land),0,1):1).toFixed(2);'
        'const cp=cl((T-c0)/(hit-c0-.04),0,1); for(let i=0;i<LN.length;i++){const s0=C[i][0]*.75, u=cl((cp-s0)/.25,0,1); const L=+LN[i].getAttribute("stroke-dasharray"); LN[i].setAttribute("stroke-dashoffset",(L*(1-u)).toFixed(1));}'
        # impact flashes
        'const fa=Math.max(T>=c0?Math.exp(-(T-c0)*16):0, T>=hit?Math.exp(-(T-hit)*10):0); fla.style.opacity=fa.toFixed(3); fla.style.transform="scale("+(0.4+1.6*(1-fa)).toFixed(3)+")";'
        'if(T>=hit){const v=T-hit; ring.style.opacity=cl(1-v/.5,0,1).toFixed(3); ring.style.transform="scale("+(1+v*9).toFixed(2)+")";} else {ring.style.opacity=0;}'
        # shards: flight, one bounce, slide, settle flat on the floor
        'for(let i=0;i<SH.length;i++){const e=SH[i], b=D[i]; if(T<hit){e.style.opacity=0; continue;} e.style.opacity=1;'
        'const tau=T-hit, x0=b[0], y0=b[1], vx=b[2], vy=b[3], vz=b[4], yc=b[8], tf=b[9]; let x, yy, z, rx, ry, rz, sh=0;'
        'if(tau<tf){x=x0+vx*tau; yy=y0+vy*tau+.5*g*tau*tau; z=vz*tau; rx=b[5]*tau; ry=b[6]*tau; rz=b[7]*tau;}'
        'else {const u=tau-tf, vl=vy+g*tf, vb=-.26*vl, tb=2*(-vb)/g, xl=x0+vx*tf, vs=vx*.45; z=vz*tf;'
        'if(u<tb){yy=yc+vb*u+.5*g*u*u; x=xl+vs*u;} else {yy=yc; const ts=Math.abs(vs)/1500, u2=Math.min(u-tb,ts); x=xl+vs*tb+vs*u2-.5*Math.sign(vs)*1500*u2*u2;}'
        'const k=Math.exp(-u*7), ax=b[5]*tf, ay=b[6]*tf, az=b[7]*tf, tx=near(ax,b[10]), ty=near(ay,0); rx=tx+(ax-tx)*k; ry=ty+(ay-ty)*k; rz=az+b[7]*.15*(1-k);}'
        'sh=.5*(1-Math.cos(rx*Math.PI/180)*Math.cos(ry*Math.PI/180));'
        'const ox=x-x0, oy=yy-y0; e.style.transform="translate3d("+ox.toFixed(1)+"px,"+oy.toFixed(1)+"px,"+z.toFixed(1)+"px) rotateX("+rx.toFixed(1)+"deg) rotateY("+ry.toFixed(1)+"deg) rotateZ("+rz.toFixed(1)+"deg)";'
        'SD[i].style.opacity=(sh*.7).toFixed(3);}'
        # the new number: dim and set back behind the slab, rises after the shatter, lands on the cue
        'let ns=.9, ny=34, nd=.55; if(T>=hit){const u=(T-hit)/(cue-hit); if(u<1){const e=eo(u); ns=.9+.16*e; ny=34-46*e; nd=.55*(1-e);} else {const v=T-cue; ns=1+.06*Math.exp(-6*v)*Math.cos(15*v)-(v<.06?.08*(1-v/.06):0); ny=-12*Math.exp(-8*v); nd=0;}}'
        'nw.style.transform="translateY("+ny.toFixed(1)+"px) scale("+ns.toFixed(4)+")"; dim.style.opacity=nd.toFixed(3);'
        # after the landing the plate keeps living: a light sweep every 2.4 s, dust motes rising from the rubble
        'if(T>cue){const v=((T-cue)%2.4)/0.8; sw_.style.left=(v<1?(-35+150*v):150).toFixed(1)+"%";} else {sw_.style.left="-40%";}'
        'for(let k=0;k<MO.length;k++){const e=MO[k]; if(T<hit+.2){e.style.opacity=0; continue;} const ph=(T-hit-.2)*0.55+k*0.137, f=ph%1; e.style.opacity=(Math.sin(f*Math.PI)*.75).toFixed(3); e.style.transform="translate("+(14*Math.sin(ph*5+k)).toFixed(1)+"px,"+(-f*190).toFixed(1)+"px)";}'
    )
    _drive(X, s, t, d, pre, body)
    if label:
        X.tw(f'tl.fromTo("{s} .ss-lab", {{opacity:0, y:-18}}, {{opacity:1, y:0, duration:0.45, ease:"power3.out", immediateRender:true}}, {t + 0.1:.3f});')
    if note:
        X.tw(f'tl.fromTo("{s} .ss-note", {{opacity:0, y:16}}, {{opacity:1, y:0, duration:0.4, immediateRender:true}}, {cue + 0.15:.3f});')
    A.hold_push(X, f"{s} .ss-push", cue + 0.9, t + d, 1.03, "50% 55%")
    A.shake(X, f"{s} .f2-wrap", hit, amp=14, n=6)
    X.sfx(drop_land, "hit", 0.3, at="hit")
    X.sfx(crack0, "tick", 0.5, at="hit")
    X.sfx(hit, "slam", 0.55, at="hit")
    floor_hits.sort()
    for k, at in enumerate(floor_hits[:3]):
        if at < t + d - 0.1:
            X.sfx(at, "tap_1" if k % 2 == 0 else "tap_2", 0.22, at="hit")
    X.sfx(cue, "pop", 0.5, at="hit")


# ------------------------------------------------------------------------------------------------ paper_fold
def _panels(F, p):
    raw = p.get("panels")
    if raw is None:
        raw = p.get("items")
    if raw is None:
        return []
    if not isinstance(raw, (list, tuple)):
        _fail(F, "`panels` 要写成列表，每一折一项：字符串，或 {\"title\", \"lines\", \"media\"}")
    out = []
    for i, it in enumerate(raw):
        if isinstance(it, str):
            parts = [s.strip() for s in it.split("|") if s.strip()]
            if not parts:
                continue
            out.append({"title": parts[0], "lines": parts[1:], "media": None})
            continue
        if not isinstance(it, dict):
            _fail(F, f"`panels` 第 {i + 1} 项要写字符串或 {{\"title\", \"lines\"}}，现在是 {it!r}")
        title = _str(it.get("title") or it.get("label") or it.get("heading"))
        lines = it.get("lines")
        if lines is None:
            lines = it.get("text")
        if isinstance(lines, str):
            lines = [s.strip() for s in lines.split("|") if s.strip()]
        lines = [str(x).strip() for x in (lines or []) if str(x).strip()]
        media = it.get("media") or it.get("image")
        if not title and not lines and not media:
            _fail(F, f"`panels` 第 {i + 1} 项是空的：至少写 title、lines 或 media 之一")
        out.append({"title": title, "lines": lines, "media": media})
    return out


def _fold_spring(u):
    """0 → 1 opening of one fold with a little paper spring (overshoot ≈ 6 %, settles by u ≈ 1)."""
    if u <= 0:
        return 0.0
    if u >= 1.6:
        return 1.0
    return 1 - math.exp(-6.0 * u) * math.cos(5.2 * u)


def paper_fold(X, cid, t, d, p):
    """折纸展开 Paper Fold: a folded packet (paper back colour showing) arrives and flips to its cover panel, the folds
    drop open into a hanging zig-zag (9:16, downward past the bottom edge) or a standing folding screen (16:9, to the
    right), then each fold flattens in turn on its cue, revealing that panel's content; hinge shading follows each
    panel's real angle. Nested hinges: every panel turns about the edge of the one before it."""
    F = "paper_fold"
    panels = _panels(F, p)
    _need(F, t, p, [] if len(panels) >= 2 else ["`panels`（2–6 折，每折一项：标题 + 几行字，可加图片）"])
    while len(panels) < 2:
        panels.append({"title": "—", "lines": [], "media": None})
    if len(panels) > 6:
        _fail(F, f"`panels` 最多 6 折，现在 {len(panels)} 折——拆成两拍")
    kind = p.get("kind") or "letter"
    if kind not in ("letter", "list", "map", "contract"):
        _fail(F, f"`kind` 写 letter（信）/ list（价目单）/ map（地图）/ contract（合同），现在是 {kind!r}")
    fold_back = bool(p.get("fold_back"))
    seal = _str(p.get("seal"))
    n = len(panels)
    pal, mark, on_mark, mark_card = _colors(X, p)
    P = X.portrait
    W, H = X.W, X.H
    G = A.frame(X, p)
    hh = 0
    head = ""
    if p.get("title"):
        head, hh = A.head(X, {"title": p.get("title"), "note": p.get("note")}, G["x0"], G["y0"], G["w"])
    top = G["y0"] + hh
    # ---- geometry: panel size, sheet origin, camera shift per opened state
    if P:
        pw = 920.0
        ph = 400.0
        ox = (W - pw) / 2 - 20
        oy = max(top + 20, 290.0)
        shifts = []
        for k in range(n):
            shifts.append(max(0.0, oy + k * ph + ph - 1345))
        last_top = oy + (n - 1) * ph - shifts[-1]
        sizes = [ph] * (n - 1) + [max(ph, H + 80 - last_top)]
    else:
        oy = max(top + 10, 150.0)
        ph = max(720.0, min(780.0, 1060 - oy))
        pw = max(380.0, 1600.0 / n)
        ox = 160.0
        shifts = []
        for k in range(n):
            shifts.append(max(0.0, ox + (k + 1) * pw - 1760))
        sizes = [pw] * n
    pad = 44 if P else 36
    t_px = 76 if P else 68
    l_px = 48 if P else 44
    # ---- panel content
    faces = []
    route_y = []
    rng = random.Random(f"{F}|{n}|{kind}")
    for i in range(n + 1):
        route_y.append(rng.uniform(0.3, 0.8))
    for i, pn in enumerate(panels):
        pw_i = pw
        ph_i = sizes[i] if P else ph
        inner_w = pw_i - 2 * pad
        parts = []
        cy = pad - 4
        has_img = bool(pn["media"])
        txt_w = inner_w * (0.56 if has_img else 1.0)
        parts.append(f'<div class="pf-idx" style="left:{pw_i - pad - 120:.0f}px; top:{pad - 18:.0f}px; width:120px; text-align:right; font-size:{24 if P else 22}px">{i + 1:02d}/{n:02d}</div>')
        if pn["title"]:
            tpx, tl_ = _fit(pn["title"], txt_w - (0 if has_img else 110), t_px, 72 if P else 64, 2, 1.18)
            parts.append(f'<div class="pf-ttl" style="left:{pad}px; top:{cy:.0f}px; width:{txt_w:.0f}px; font-size:{tpx:.0f}px">{_lines_html(X, tl_)}</div>')
            cy += tpx * 1.18 * len(tl_) + (16 if P else 12)
        room = (min(ph_i, ph) if P else ph) - cy - pad + 6
        if kind == "list":
            rows = pn["lines"]
            if rows:
                rh = min(l_px * 1.5, room / len(rows))
                rpx = max(46 if P else 42, min(l_px, rh / 1.4))
                for j, row in enumerate(rows):
                    a_, _, b_ = row.partition("|") if "|" in row else row.rpartition(" ")
                    if not a_:
                        a_, b_ = row, ""
                    apx, al = _fit(a_, txt_w * (0.62 if b_ else 1.0), rpx, 42 if P else 38, 1)
                    vb = f'<span class="dots"></span><span class="v">{X.rich(b_.strip())}</span>' if b_.strip() else ""
                    parts.append(f'<div class="pf-row" style="left:{pad}px; top:{cy + j * rh:.0f}px; width:{txt_w:.0f}px; font-size:{apx:.0f}px"><span>{K.hl_html(X, al[0])}</span>{vb}</div>')
        else:
            if pn["lines"]:
                txt = "\n".join(pn["lines"])
                max_lines = max(1, int(room // (l_px * 1.32)))
                lpx, ll = 0, []
                f_ = FT.fit_text("\n".join(A.strip(x) for x in pn["lines"]), txt_w, room, l_px, 46 if P else 42, lh=1.32, max_lines=max_lines)
                lpx, ll = f_.px, f_.lines
                parts.append(f'<div class="pf-ln" style="left:{pad}px; top:{cy:.0f}px; width:{txt_w:.0f}px; font-size:{lpx:.0f}px">{_lines_html(X, ll)}</div>')
                X.used_text.update(txt)
        if has_img:
            src = X.asset(pn["media"], "img")
            iw = inner_w * 0.4
            ih = min((min(ph_i, ph) if P else ph) - 2 * pad - 30, iw * 0.9)
            parts.append(f'<img class="pf-img" src="{src}" style="left:{pw_i - pad - iw:.0f}px; top:{pad + 26:.0f}px; width:{iw:.0f}px; height:{ih:.0f}px">')
        # kind decoration (behind the text)
        deco = ""
        if kind == "letter":
            deco = (f'<div class="abs" style="width:100%; height:100%; background:repeating-linear-gradient(180deg, transparent 0 {l_px * 1.32 - 2:.0f}px, '
                    f'color-mix(in srgb, var(--card-fg) 10%, transparent) {l_px * 1.32 - 2:.0f}px {l_px * 1.32:.0f}px); background-position:0 {pad + t_px * 1.3:.0f}px"></div>')
        elif kind == "map":
            deco = ('<div class="abs" style="width:100%; height:100%; background-image:linear-gradient(color-mix(in srgb, var(--card-fg) 8%, transparent) 2px, transparent 2px),'
                    'linear-gradient(90deg, color-mix(in srgb, var(--card-fg) 8%, transparent) 2px, transparent 2px); background-size:60px 60px"></div>')
            if P:
                ya, yb = route_y[i] * pw_i, route_y[i + 1] * pw_i
                deco += (f'<svg class="f5-svg" width="{pw_i:.0f}" height="{ph_i:.0f}"><path d="M {ya:.0f} 0 C {ya:.0f} {ph * 0.5:.0f}, {yb:.0f} {ph * 0.5:.0f}, {yb:.0f} {ph:.0f}" fill="none" '
                         f'stroke="var(--mark-card)" stroke-width="7" stroke-dasharray="18 14" opacity=".55"/></svg>')
            else:
                ya, yb = route_y[i] * ph, route_y[i + 1] * ph
                deco += (f'<svg class="f5-svg" width="{pw_i:.0f}" height="{ph:.0f}"><path d="M 0 {ya:.0f} C {pw_i * 0.5:.0f} {ya:.0f}, {pw_i * 0.5:.0f} {yb:.0f}, {pw_i:.0f} {yb:.0f}" fill="none" '
                         f'stroke="var(--mark-card)" stroke-width="7" stroke-dasharray="18 14" opacity=".55"/></svg>')
        elif kind == "list":
            deco = f'<div class="abs" style="left:{pad}px; top:{pad - 22:.0f}px; width:{pw_i - 2 * pad:.0f}px; height:6px; background:var(--mark-card); opacity:.85"></div>'
        extra = ""
        if kind == "contract" and i == n - 1:
            base_y = (min(ph_i, ph) if P else ph) - pad - 20
            extra += f'<i class="pf-sign" style="left:{pad}px; top:{base_y:.0f}px; width:{inner_w * 0.5:.0f}px"></i>'
            if seal:
                spx, sl_ = _fit(seal, 150, 40, 22, 2, 1.1)
                extra += f'<div class="pf-seal" style="left:{pw_i - pad - 190:.0f}px; top:{base_y - 170:.0f}px; width:170px; height:170px; font-size:{spx:.0f}px">{_lines_html(X, sl_)}</div>'
        faces.append(deco + "".join(parts) + extra)
    # ---- nested panels (innermost last): panel i+1 hangs on panel i's far edge
    cd = "180deg" if P else "90deg"
    nest = ""
    for i in range(n - 1, -1, -1):
        if P:
            w_i, h_i = pw, sizes[i]
            pos = f"left:0; top:{(sizes[i - 1] if i > 0 else 0):.0f}px" if i > 0 else "left:0; top:0"
            org = "50% 0%"
            crease = f'<i class="pf-crease" style="left:0; top:0; width:100%; height:26px; --pf-cd:{cd}"></i>' if i > 0 else ""
        else:
            w_i, h_i = pw, ph
            pos = f"left:{pw:.0f}px; top:0" if i > 0 else "left:0; top:0"
            org = "0% 50%"
            crease = f'<i class="pf-crease" style="left:0; top:0; width:26px; height:100%; --pf-cd:{cd}"></i>' if i > 0 else ""
        nest = (f'<div class="pf-p pp{i}{"" if P else " pf-h"}" style="{pos}; width:{w_i:.0f}px; height:{h_i:.0f}px; transform-origin:{org}">'
                f'<div class="pf-f fr"><div class="pf-ct abs" style="width:100%; height:100%">{faces[i]}</div>{crease}<i class="pf-sh"></i></div><div class="pf-f bk"><i class="pf-sh"></i></div>{nest}</div>')
    html = [head]
    if P:
        html.append(f'<div class="pf-desk" style="top:0; background:linear-gradient(180deg, transparent 40%, color-mix(in srgb, var(--fg) 7%, transparent))"></div>')
    if P:
        html.append(f'<i class="pf-pool" style="left:-200px; top:{oy - 100:.0f}px; width:{W + 400}px; height:{H - oy + 300:.0f}px"></i>')
    else:
        html.append(f'<i class="pf-pool" style="left:0; top:{oy - 120:.0f}px; width:{W}px; height:{ph + 260:.0f}px"></i>')
    html.append(f'<div class="pf-cam" data-layout-allow-overflow><div class="pf-cast pf-cs" style="width:{pw:.0f}px; height:{(sizes[0] if P else ph):.0f}px"></div>'
                f'<div class="pf-move" style="left:{ox:.0f}px; top:{oy:.0f}px; width:{pw:.0f}px; height:{(sizes[0] if P else ph):.0f}px">{nest}</div></div>')
    _css(X)
    # the sheet is always paper: warm light front, a second tone on the back, dark ink — in every style
    from h9.aefx import _contrast
    paper, paper_ink = "#f6f0e3", "#2a251f"
    mark_paper = pal.get("accent", "#b0301c")
    if _contrast(mark_paper, paper) < 3.0:
        mark_paper = "#b0301c"
    sv = f"--mark:{mark}; --on-mark:{on_mark}; --card:{paper}; --card-fg:{paper_ink}; --mark-card:{mark_paper}"
    s, k_ = A.stage(X, cid, t, d, p, f'<div class="f2-body f5-root" style="{sv}">{"".join(html)}</div>')
    if head:
        A.head_in(X, s, t, k_)
    # ---- timing: arrive + flip (0.7 s), drop into the zig-zag (0.6 s), then one fold per cue
    arrive = t + 0.05
    flip_end = t + min(0.75, d * 0.14)
    drop0 = flip_end + 0.05
    drop1 = drop0 + 0.55
    raw_p = p.get("panels") if p.get("panels") is not None else p.get("items")
    items = []
    for i, pn in enumerate(panels):
        at_ = None
        if isinstance(raw_p, (list, tuple)) and i < len(raw_p) and isinstance(raw_p[i], dict):
            at_ = raw_p[i].get("at")
        items.append({"text": pn["title"] or (pn["lines"][0] if pn["lines"] else ""), "at": at_})
    end_open = t + d - (1.4 if fold_back else 0.9)
    cs = A.cues(X, p, items[1:], t, d, start=(drop1 - t + 0.5) / d, end=min(0.86, (end_open - t) / d), gap=0.55)
    opens = []
    for k_i, c in enumerate(cs):
        opens.append(max(c, drop1 + 0.15 + 0.55 * k_i))   # the moment the fold is flat (lands on its cue)
    dur_open = 0.62
    zig = 62.0 if P else 64.0
    fb0 = t + d - 1.0 if fold_back else 1e9
    pre = (f'const n={n}, P={1 if P else 0}, OP={A.js([round(o - t, 3) for o in opens])}, du={dur_open}, Z={zig}, fl={flip_end - t:.3f}, ar={arrive - t:.3f}, d0={drop0 - t:.3f}, d1={drop1 - t:.3f}, fb={fb0 - t:.3f},'
           f' SHF={A.js([round(v, 1) for v in shifts])}, oy={oy:.1f}, ox={ox:.1f}, TOPS={A.js([round(sum(sizes[:i]), 1) for i in range(n)])}, SZ={A.js([round(v, 1) for v in (sizes if P else [pw] * n)])}, CH={(ph * 0.85 if P else 0):.1f};'
           'const PP=[]; for(let i=0;i<n;i++){PP.push(q(".pp"+i));} const SHD=PP.map(e=>Array.from(e.children).filter(c=>c.classList.contains("pf-f")).map(f=>f.querySelector(".pf-sh")));'
           'const mv=q(".pf-move"), cs=q(".pf-cs"); const CT=PP.map(e=>e.querySelector(":scope > .pf-f.fr > .pf-ct"));'
           'const spring=u=>u<=0?0:(u>=1.6?1:1-Math.exp(-6*u)*Math.cos(5.2*u));')
    body = (
        # absolute fold angle of every panel: folded flat (±176) → hanging zig-zag (±Z) → flat (0) on its cue
        'const ab=[0]; const dz=spring((T-d0)/(d1-d0)*1.25); for(let i=1;i<n;i++){const odd=(i%2)===1; const Zs=Z*(1+.08*Math.sin(2.4*T+i)); let a=odd?176+(Zs-176)*dz:-Zs*dz;'
        'const o=OP[i-1]; let e=0; if(T>=o){const v=T-o; e=1+.07*Math.exp(-7*v)*Math.sin(16*v);} else if(T>o-du){const u=(T-(o-du))/du; e=u*u;} a=a*(1-e);'
        'if(T>fb){const e2=eio((T-fb)/.8); a=a+((odd?176:0)-a)*e2;}'
        'ab.push(a);}'
        'let shift=SHF[0]; for(let k=0;k<OP.length;k++){shift+=(SHF[k+1]-SHF[k])*eio((T-(OP[k]-du))/(du+.3));}'
        'if(T>fb){shift=shift*(1-eio((T-fb)/.8));}'
        # arrival: slides up and flips over from its back (paper back colour) to the cover panel
        'const ua=cl((T-ar)/(fl-ar),0,1), ea=eo(ua); const fly=(1-ea)*(P?520:380); const flip=180*(1-eio(ua));'
        'mv.style.transform=(P?"translate3d(0,"+(fly-shift).toFixed(1)+"px,0)":"translate3d("+(-shift).toFixed(1)+"px,"+fly.toFixed(1)+"px,0)")+(P?" rotateY(":" rotateX(")+flip.toFixed(1)+"deg)";'
        'let ext=SZ[0]; for(let i=1;i<n;i++){ext+=SZ[i]*Math.abs(Math.cos(ab[i]*Math.PI/180));}'
        'const cx_=P?ox+26:ox-shift+26, cy_=P?oy+fly-shift+30:oy+fly+30; cs.style.transform="translate("+cx_.toFixed(1)+"px,"+cy_.toFixed(1)+"px) scale("+(P?1:ext/SZ[0]).toFixed(4)+","+(P?ext/SZ[0]:1).toFixed(4)+")";'
        'cs.style.opacity=(ea*.95).toFixed(2);'
        'if(P){for(let i=0;i<n;i++){const top=oy+TOPS[i]-shift+fly; const op=cl((top-190)/70,0,1)*cl((Math.cos(ab[i]*Math.PI/180)-.6)/.3,0,1); CT[i].style.opacity=op.toFixed(3);}}'
        'for(let i=0;i<n;i++){const rel=i?ab[i]-ab[i-1]:0; PP[i].style.transform=(P?"rotateX(":"rotateY(")+(P?-rel:rel).toFixed(2)+"deg)";'
        'const A_=ab[i]*Math.PI/180; const lit=P?(ab[i]>0?.10:.32):(ab[i]>0?.26:.08); const s_=cl((1-Math.cos(A_))*.32+Math.abs(Math.sin(A_))*lit,0,.6);'
        'for(const sh of SHD[i]){if(sh) sh.style.opacity=s_.toFixed(3);}}'
    )
    _drive(X, s, t, d, pre, body)
    A.hold_push(X, f"{s} .pf-cam", opens[-1] + 0.5, min(t + d, fb0), 1.025, "40% 45%")
    X.sfx(flip_end, "paper", 0.35, at="hit")
    X.sfx(drop1 - 0.25, "paper_2", 0.3, at="hit")
    for k, o in enumerate(opens):
        X.sfx(o, "paper_3" if k % 2 else "paper", 0.4, at="hit")
    if fold_back:
        X.sfx(fb0 + 0.5, "paper_2", 0.35, at="hit")


CSS2 = r"""
/* coin_pile */
.f5-root .cp-cam { position:absolute; inset:0; perspective:1700px; }
.f5-root .cp-tilt { position:absolute; inset:0; transform-origin:50% 100%; }
.f5-root .cp-u { position:absolute; left:0; top:0; will-change:transform; }
.f5-root .cp-u .side { position:absolute; left:0; right:0; bottom:0; }
.f5-root .cp-u .top { position:absolute; left:0; right:0; top:0; }
.f5-root .cp-coin .side { border-radius:50% / var(--ry); background:var(--c-dk);
  background-image:repeating-linear-gradient(90deg, transparent 0 7px, color-mix(in srgb, #000 16%, transparent) 7px 9px); }
.f5-root .cp-coin .top { border-radius:50%; background:var(--c-lt); box-shadow:inset 0 0 0 calc(var(--ry) * .16) color-mix(in srgb, var(--c-dk) 70%, transparent); }
.f5-root .cp-box .side { background:var(--c-dk); border-radius:4px; }
.f5-root .cp-box .top { background:var(--c-lt); border-radius:4px 4px 0 0; box-shadow:inset 0 -3px 0 color-mix(in srgb, #000 18%, transparent); }
.f5-root .cp-box .side::after { content:""; position:absolute; left:46%; width:8%; top:0; bottom:0; background:color-mix(in srgb, var(--c-lt) 60%, transparent); }
.f5-root .cp-per svg { position:absolute; inset:0; overflow:visible; }
.f5-root .cp-lab { position:absolute; text-align:center; }
.f5-root .cp-lab .nm { display:block; font-family:var(--f-body); font-weight:800; color:var(--fg); white-space:nowrap; line-height:1.2; }
.f5-root .cp-lab .num { display:block; color:var(--fg); }
.f5-root .cp-lab.hl .num { color:var(--mark); }
.f5-root .cp-lead { position:absolute; width:0; border-left:3px dashed color-mix(in srgb, var(--fg) 40%, transparent); }
.f5-root .cp-leg { position:absolute; font-family:var(--f-body); font-weight:800; white-space:nowrap; color:var(--fg); padding:.25em .7em; border-radius:min(var(--k-rs), 14px);
  border:3px solid color-mix(in srgb, var(--fg) 30%, transparent); background:color-mix(in srgb, var(--bg) 85%, var(--fg)); }
.f5-root .cp-ground { position:absolute; left:-10%; right:-10%; bottom:-200px; background:color-mix(in srgb, var(--fg) 9%, var(--bg)); border-top:4px solid color-mix(in srgb, var(--fg) 35%, transparent); }

/* balance_scale */
.f5-root .bs-beam { position:absolute; border-radius:12px; background:var(--fg); }
.f5-root .bs-post { position:absolute; background:color-mix(in srgb, var(--fg) 80%, var(--bg)); border-radius:10px 10px 0 0; }
.f5-root .bs-base { position:absolute; background:color-mix(in srgb, var(--fg) 72%, var(--bg)); clip-path:polygon(18% 0, 82% 0, 100% 100%, 0 100%); }
.f5-root .bs-hub { position:absolute; border-radius:50%; background:var(--mark); border:8px solid var(--fg); box-sizing:border-box; }
.f5-root .bs-needle { position:absolute; background:var(--mark); border-radius:4px; transform-origin:50% 100%; }
.f5-root .bs-dial { position:absolute; overflow:visible; }
.f5-root .bs-pan { position:absolute; height:26px; border-radius:0 0 50% 50% / 0 0 100% 100%; background:color-mix(in srgb, var(--fg) 85%, var(--bg)); }
.f5-root .bs-it { position:absolute; box-sizing:border-box; border-radius:min(var(--k-rs), 10px); display:flex; flex-direction:column; align-items:center; justify-content:center; overflow:hidden;
  background:var(--card); color:var(--card-fg); border:var(--k-bw) solid color-mix(in srgb, var(--card-fg) 18%, transparent); box-shadow:inset 0 -10px 0 color-mix(in srgb, #000 12%, transparent); }
.f5-root .bs-it.b { background:color-mix(in srgb, var(--mark) 88%, var(--card)); color:var(--on-mark); }
.f5-root .bs-it .il { font-family:var(--f-body); font-weight:800; white-space:nowrap; line-height:1.15; }
.f5-root .bs-it .iv { font-family:var(--f-num, var(--f-display)); font-weight:900; white-space:nowrap; line-height:1.05; opacity:.85; }
.f5-root .bs-rd { position:absolute; }
.f5-root .bs-rd .nm { display:block; font-family:var(--f-body); font-weight:800; color:var(--fg); white-space:nowrap; line-height:1.2; }
.f5-root .bs-rd .num { display:block; color:var(--fg); }
.f5-root .bs-rd.b .num { color:var(--mark); }
.f5-root .bs-res { position:absolute; text-align:center; font-family:var(--f-display); font-weight:900; color:var(--on-mark); background:var(--mark); border-radius:min(var(--k-rs), 16px);
  padding:.18em .55em; white-space:nowrap; line-height:1.2; box-sizing:border-box; }
.f5-root .bs-floor { position:absolute; left:0; right:0; bottom:0; background:color-mix(in srgb, var(--fg) 8%, var(--bg)); border-top:4px solid color-mix(in srgb, var(--fg) 30%, transparent); }

/* rope_pull */
.f5-root .rp-rd { position:absolute; }
.f5-root .rp-rd .nm { display:block; font-family:var(--f-body); font-weight:800; color:var(--fg); white-space:nowrap; line-height:1.2; }
.f5-root .rp-rd .num { display:block; }
.f5-root .rp-step { position:absolute; text-align:center; font-family:var(--f-num, var(--f-display)); font-weight:900; color:var(--fg); white-space:nowrap; line-height:1; }
.f5-root .rp-ground { position:absolute; left:0; right:0; bottom:0; background:linear-gradient(180deg, color-mix(in srgb, var(--fg) 12%, var(--bg)), color-mix(in srgb, var(--fg) 5%, var(--bg)));
  border-top:4px solid color-mix(in srgb, var(--fg) 40%, transparent); overflow:hidden; }
.f5-root .rp-tl { position:absolute; font-family:var(--f-mono, var(--f-body)); font-weight:800; color:var(--muted); white-space:nowrap; text-align:center; transform:translateX(-50%); }
.f5-root .rp-side { position:absolute; font-family:var(--f-body); font-weight:800; white-space:nowrap; }
.f5-root .rp-dust { position:absolute; width:46px; height:46px; margin:-23px 0 0 -23px; border-radius:50%; background:color-mix(in srgb, var(--fg) 30%, transparent); opacity:0; }

/* domino_cost */
.f5-root .dm-view { position:absolute; left:0; top:0; width:100%; overflow:hidden; }
.f5-root .dmw { position:absolute; left:0; top:0; transform-origin:0 0; }
.f5-root .dm { position:absolute; transform-origin:100% 100%; box-sizing:border-box; border-radius:calc(var(--k-rs) * .6); display:flex; align-items:center; justify-content:center;
  background:var(--card); color:var(--card-fg); border:var(--k-bw) solid color-mix(in srgb, var(--card-fg) 20%, transparent);
  background-image:linear-gradient(90deg, color-mix(in srgb, #fff 12%, transparent), transparent 40%, color-mix(in srgb, #000 16%, transparent)); }
.f5-root .dm.last { background-color:var(--mark); color:var(--on-mark); }
.f5-root .dm span { display:block; white-space:nowrap; transform:rotate(-90deg); font-family:var(--f-num, var(--f-display)); font-weight:900; line-height:1; }
.f5-root .dm-ball { position:absolute; border-radius:50%; background:var(--mark); box-shadow:inset -8px -10px 0 color-mix(in srgb, #000 24%, transparent); }
.f5-root .dm-floor { position:absolute; left:0; right:0; bottom:0; overflow:hidden; background:color-mix(in srgb, var(--fg) 9%, var(--bg)); border-top:5px solid var(--fg); }
.f5-root .dm-mir { position:absolute; left:0; width:100%; opacity:.22; }
.f5-root .dm-tk { position:absolute; }
.f5-root .dm-big { position:absolute; color:var(--mark); }
.f5-root .dm-tot { position:absolute; font-family:var(--f-display); font-weight:900; color:var(--fg); line-height:1.2; }
.f5-root .dm-tk .pv { display:block; font-family:var(--f-body); font-weight:700; color:var(--muted); white-space:nowrap; line-height:1.25; }
.f5-root .dm-tk .cu { display:block; font-family:var(--f-display); font-weight:900; color:var(--fg); white-space:nowrap; line-height:1.18; }
.f5-root .dm-tk .cu b { color:var(--mark); font-family:var(--f-num, var(--f-display)); }
"""


def _css2(X):
    X.css("fx-f5-phys", CSS)
    X.css("fx-f5-phys2", CSS2)


def _nice_per(v, cap):
    """the value one unit stands for, from 1 / 2 / 5 × 10ⁿ, so that v needs at most `cap` units."""
    if v <= cap:
        return 1.0
    k = 0
    while True:
        for m in (1, 2, 5):
            per = m * (10 ** k)
            if v / per <= cap:
                return float(per)
        k += 1


def _items(F, p, key, lo, hi, need_value=True):
    raw = p.get(key)
    if raw is None:
        return []
    if not isinstance(raw, (list, tuple)):
        _fail(F, f"`{key}` 要写成列表，每项 {{\"label\": 名字, \"value\": 数}}")
    out = []
    for i, it in enumerate(raw):
        if isinstance(it, dict):
            lab = _str(it.get("label") or it.get("text") or it.get("name"))
            v = it.get("value")
            at_ = it.get("at")
            shown = it.get("shown")
        elif isinstance(it, (list, tuple)) and len(it) >= 2:
            lab, v, at_, shown = _str(it[0]), it[1], None, None
        else:
            _fail(F, f"`{key}` 第 {i + 1} 项要写 {{\"label\", \"value\"}}，现在是 {it!r}")
        if need_value:
            vv = _val(F, f"`{key}` 第 {i + 1} 项", v)
        else:
            vv = None
        out.append({"text": lab, "value": vv, "raw": v, "at": at_, "shown": shown})
    if len(out) > hi:
        _fail(F, f"`{key}` 最多 {hi} 项，现在 {len(out)} 项——拆成两拍")
    return out


# ------------------------------------------------------------------------------------------------ coin_pile
def coin_pile(X, cid, t, d, p):
    """堆币成山 Coin Pile: units (coins / boxes / people) fall with gravity and stack into 1–3 piles whose heights ARE the
    values (one unit = `per`, stated in a legend chip; a remainder is a thinner last unit). The piles race at the same
    pace, so the biggest finishes last — on the cue word. Each pile's counter rides on its top; every landing jolts
    the stack; the camera tilts back a little as the piles grow. 9:16: the piles stand on the bottom edge."""
    F = "coin_pile"
    piles = _items(F, p, "piles", 1, 3)
    _need(F, t, p, [] if piles else ["`piles`（1–3 堆，每堆 {\"label\": \"名字\", \"value\": 数}）"])
    if not piles:
        piles = [{"text": "—", "value": 1.0, "raw": 1, "at": None, "shown": None}]
    for i, pl in enumerate(piles):
        if pl["value"] < 0:
            _fail(F, f"`piles` 第 {i + 1} 项的 value 不能是负数")
    icon = p.get("icon") or "coin"
    if icon not in ("coin", "box", "person"):
        _fail(F, f"`icon` 写 coin（硬币）/ box（箱子）/ person（人），现在是 {icon!r}")
    grid = icon == "person"
    per_row = 4 if grid else 1
    unit = _str(p.get("unit"))
    vmax = max(pl["value"] for pl in piles)
    if vmax <= 0:
        _fail(F, "`piles` 至少要有一堆大于 0")
    cap = 160 if grid else 40
    per = _num(F, p, "per", None, 1e-12)
    if per is None:
        per = _nice_per(vmax, cap)
    if vmax / per > (240 if grid else 60):
        _fail(F, f"一个单位 = {per:g} 时最大一堆要 {vmax / per:.0f} 个，太多了——把 `per` 调大（最多 {240 if grid else 60} 个）")
    dec = max([_dec(pl["raw"]) for pl in piles] + [0])
    names = {"coin": "枚", "box": "箱", "person": "人"}
    legend = _str(p.get("legend")) or (f"1 {names[icon]} = {_fmt(per, _dec(per) if per < 1 else 0)} {unit}".strip())
    hl = p.get("hl")
    if hl is None:
        hl_i = max(range(len(piles)), key=lambda i: piles[i]["value"])
    else:
        hl_i = -1
        for i, pl in enumerate(piles):
            if hl == i or hl == pl["text"]:
                hl_i = i
    pal, mark, on_mark, mark_card = _colors(X, p)
    P = X.portrait
    W, H = X.W, X.H
    G = A.frame(X, p)
    hh = 0
    head = ""
    if p.get("title"):
        head, hh = A.head(X, {"title": p.get("title")}, G["x0"], G["y0"], G["w"])
    top0 = G["y0"] + hh
    n = len(piles)
    leg_px = 38 if P else 36
    if P:
        floor = H + 6.0
        xs = {1: [540], 2: [310, 770], 3: [190, 540, 890]}[n]
        span = {1: 520, 2: 400, 3: 300}[n]
        leg_y = top0 + 6
        lab_min = leg_y + leg_px * 2.2
        lab_max = 1330.0
        nm_px, num_px = 44, (116 if n < 3 else 90)
    else:
        floor = 1004.0
        xs = {1: [960], 2: [700, 1220], 3: [520, 960, 1400]}[n]
        span = {1: 520, 2: 440, 3: 380}[n]
        leg_y = max(G["y0"], top0 - 64) if hh else G["y0"]
        lab_min = top0 + 8
        lab_max = 900.0
        nm_px, num_px = 40, (100 if n < 3 else 84)
    lab_h = nm_px * 1.25 + num_px * 1.02
    tallest_top = lab_min + lab_h + 30
    cw = min(span * 0.82, 300.0 if not grid else 340.0)
    counts = []
    for pl in piles:
        q = pl["value"] / per
        full = int(math.floor(q + 1e-9))
        frac = q - full
        if frac < 1e-6:
            frac = 0.0
        counts.append((full, frac))
    if grid:          # people per row chosen so the cells stay roughly square at the tallest pile's height
        ntot = max(full + frac for full, frac in counts)
        per_row = max(2, min(14, int(math.ceil(math.sqrt(ntot * cw / max(1.0, floor - tallest_top) / 1.2)))))
    nmax_lv = max(max(math.ceil((full + frac) / per_row - 1e-9) if grid else (full + frac) for full, frac in counts), 1e-9)
    if grid:
        cell = cw / per_row
        th = min(cell * 1.25, (floor - tallest_top) / max(1.0, nmax_lv))
        ry = 0
    else:
        ry = cw * (0.17 if icon == "coin" else 0.12)
        th = min(cw * ((0.2 if P else 0.16) if icon == "coin" else 0.85), (floor - tallest_top - 2 * ry) / max(1.0, nmax_lv))
    rng = random.Random(f"{F}|{n}|{vmax}")
    # ---- units: per pile, bottom-up; landing schedule shared by all piles (same pace → the biggest ends last)
    total_units = max(full + (1 if frac > 0 else 0) for full, frac in counts)
    cue = _cue(X, p, "at", t, d, None, t + d * 0.8)
    cue = min(max(cue, t + 1.4), t + d - 0.7)
    a = t + 0.45
    sched = []
    for k in range(total_units):
        x_ = k / (total_units - 1) if total_units > 1 else 1.0
        sched.append(a + (cue - a) * (0.4 * x_ + 0.6 * (1 - (1 - x_) ** 2)))
    U = []          # [pile, x_left, y_bottom, w, h, land, fall_h, spin, frac]
    html_u = []
    fall_h = 760.0 if P else 640.0
    for i, (full, frac) in enumerate(counts):
        nu = full + (1 if frac > 0 else 0)
        cx = xs[i]
        cls = "hl" if i == hl_i else ""
        lt = "var(--mark)" if i == hl_i else "color-mix(in srgb, var(--fg) 62%, var(--bg))"
        dk = f"color-mix(in srgb, {lt} 62%, #000)"
        for k in range(nu):
            f_ = frac if (k == nu - 1 and frac > 0) else 1.0
            if grid:
                row, col = divmod(k, per_row)
                ux = cx - cw / 2 + col * cell + cell * 0.06
                yb = floor - row * th
                uw = cell * 0.88 * (f_ if f_ < 1 else 1)
                uh = th * 0.92
                svg = (f'<svg viewBox="0 0 40 48" preserveAspectRatio="xMidYMax meet" style="width:100%; height:100%"><circle cx="20" cy="11" r="9" fill="{lt}"/>'
                       f'<path d="M4 48 V34 C4 25 11 21 20 21 C29 21 36 25 36 34 V48 Z" fill="{lt}"/></svg>')
                html_u.append(f'<div class="cp-u cp-per u{len(U)}" style="width:{uw:.1f}px; height:{uh:.1f}px; overflow:hidden">{svg}</div>')
                U.append([i, round(ux, 1), round(yb, 1), round(uw, 1), round(uh, 1), 0, fall_h, 0, f_])
            else:
                hk = th * f_
                lev_b = floor - sum(th * (frac if (j == nu - 1 and frac > 0) else 1.0) for j in range(k))
                jit = rng.uniform(-4, 4) if icon == "coin" else rng.uniform(-2, 2)
                ux = cx - cw / 2 + jit
                uh = hk + 2 * ry if icon == "coin" else max(6.0, hk - 5) + 14
                kind = "cp-coin" if icon == "coin" else "cp-box"
                top_h = 2 * ry if icon == "coin" else 14
                html_u.append(f'<div class="cp-u {kind} u{len(U)}" style="width:{cw:.0f}px; height:{uh:.1f}px; --ry:{ry:.1f}px; --c-lt:{lt}; --c-dk:{dk}">'
                              f'<i class="side" style="top:{top_h / 2:.1f}px"></i><i class="top" style="height:{top_h:.1f}px"></i></div>')
                U.append([i, round(ux, 1), round(lev_b, 1), round(cw, 1), round(uh, 1), 0, fall_h, round(rng.uniform(9, 16) * rng.choice((-1, 1)), 2), f_])
    # landing times
    per_pile_k = {}
    for u in U:
        k = per_pile_k.get(u[0], 0)
        per_pile_k[u[0]] = k + 1
        u[5] = round(sched[min(k, len(sched) - 1)], 3)
    # final tops (for label positions) and level tops per unit
    tops_final = []
    for i in range(n):
        us = [u for u in U if u[0] == i]
        if not us:
            tops_final.append(floor)
        elif grid:
            tops_final.append(min(u[2] - u[4] for u in us))
        else:
            tops_final.append(min(u[2] - u[4] + (ry if icon == "coin" else 0) for u in us))
    # ---- labels (ride on the pile tops, clamped into the text zone)
    html = [head, f'<div class="cp-cam"><div class="cp-tilt"><div class="cp-ground" style="top:{floor:.0f}px"></div>{"".join(html_u)}</div></div>']
    labs = []
    for i, pl in enumerate(piles):
        lw = min(span - 16, 420.0)
        lx = xs[i] - lw / 2
        if P:
            lx = max(36.0, min(lx, 960 - lw))
        else:
            lx = max(G["x0"], min(lx, G["x1"] - lw))
        npx, nl = _fit(pl["text"] or " ", lw, nm_px, 40, 1)
        shown = _str(pl["shown"]) or _fmt(pl["value"], dec)
        fin = shown + (unit if (not pl["shown"] and len(unit) <= 2) else "")
        vpx, _ = _fit(fin, lw, num_px, 60 if P else 52, 1, 1.0)
        X.used_text.update("0123456789.,-" + fin + unit)
        html.append(f'<i class="cp-lead ld{i}" style="left:{xs[i]:.0f}px; top:0; height:0"></i>')
        html.append(f'<div class="cp-lab lb{i} {"hl" if i == hl_i else ""}" style="left:{lx:.0f}px; width:{lw:.0f}px; top:0"><span class="nm" style="font-size:{npx:.0f}px">{K.hl_html(X, nl[0])}</span>'
                    f'<span class="num" style="font-size:{vpx:.0f}px">0</span></div>')
        labs.append({"fin": fin, "v": pl["value"], "h": npx * 1.2 + vpx * 1.02, "suf": unit if (not pl["shown"] and len(unit) <= 2) else ""})
    lpx, ll = _fit(legend, (G["w"] * 0.5) if not P else G["w"], leg_px, 34, 1)
    if P:
        html.append(f'<div class="cp-leg" style="left:{G["x0"]:.0f}px; top:{leg_y:.0f}px; font-size:{lpx:.0f}px">{X.rich(ll[0])}</div>')
    else:
        html.append(f'<div class="cp-leg" style="right:{W - G["x1"]:.0f}px; top:{leg_y:.0f}px; font-size:{lpx:.0f}px">{X.rich(ll[0])}</div>')
    _css2(X)
    sv = f"--mark:{mark}; --on-mark:{on_mark}; --mark-card:{mark_card}"
    s, k_ = A.stage(X, cid, t, d, p, f'<div class="f2-body f5-root" style="{sv}">{"".join(html)}</div>')
    if head:
        A.head_in(X, s, t, k_)
    X.tw(f'tl.fromTo("{s} .cp-leg", {{opacity:0, y:-12}}, {{opacity:1, y:0, duration:0.4, immediateRender:true}}, {t + 0.15:.3f});')
    L = [[round(lb["v"], 6), round(lb["h"], 1), dec, lb["suf"], lb["fin"]] for lb in labs]
    pre = (f'const U={A.js(U)}, L={A.js(L)}, per={per}, g=5200, fl={floor:.1f}, lmin={lab_min:.1f}, lmax={lab_max:.1f}, n={n}, grid={1 if grid else 0}, ry={ry:.1f}, a0={a - t:.3f}, cu={cue - t:.3f}, r0={t:.3f};'
           'const E=qa(".cp-u"), LB=[], LD=[], LN=[]; for(let i=0;i<n;i++){LB.push(q(".lb"+i)); LD.push(q(".ld"+i)); LN.push(q(".lb"+i+" .num"));} const tilt=q(".cp-tilt");'
           'const LAND={}; U.forEach((u,j)=>{(LAND[u[0]]=LAND[u[0]]||[]).push(u[5]-r0);});')
    body = (
        'const top=[], cnt=[]; for(let i=0;i<n;i++){top.push(fl); cnt.push(0);}'
        # sway of each pile: the sum of decaying wobbles started by its landings
        'const sway=[]; for(let i=0;i<n;i++){let s=0; const ls=LAND[i]||[]; for(const l of ls){if(T>=l){const v=T-l; s+=Math.exp(-5*v)*Math.sin(11*v);}} sway.push(s);}'
        'for(let j=0;j<U.length;j++){const u=U[j], e=E[j], land=u[5]-r0, ft=Math.sqrt(2*u[6]/g); let y=0, sy=1, op=1, x=0;'
        'if(T<land-ft){op=0;} else if(T<land){const v=T-(land-ft); y=-u[6]+.5*g*v*v; sy=grid?1:(.35+.65*Math.abs(Math.cos(u[7]*v)));}'
        'else {const v=T-land; y=-10*Math.exp(-14*v)*Math.abs(Math.sin(20*v)); sy=1-.06*Math.exp(-16*v); cnt[u[0]]+=u[8];'
        'const tp=u[2]-u[4]*(grid?1:1)+(grid?0:ry); if(tp<top[u[0]]) top[u[0]]=tp;}'
        'const lv=(fl-u[2])/Math.max(1,(fl-lmin)); x=sway[u[0]]*10*lv;'
        'e.style.opacity=op; e.style.transform="translate("+(u[1]+x).toFixed(1)+"px,"+(u[2]-u[4]+y).toFixed(1)+"px) scaleY("+sy.toFixed(3)+")"; e.style.transformOrigin="50% 100%";}'
        'let prog=0; for(let i=0;i<n;i++){const lb=L[i]; const done=Math.abs(cnt[i]*per-lb[0])<per*1e-6||cnt[i]*per>=lb[0]-1e-9;'
        'const v=Math.min(cnt[i]*per, lb[0]); LN[i].textContent=(done&&T>a0)?lb[4]:(v.toLocaleString("en-US",{minimumFractionDigits:lb[2],maximumFractionDigits:lb[2]})+lb[3]);'
        'const want=top[i]-40-lb[1]; const ly=cl(want,lmin,lmax-lb[1]); LB[i].style.top=ly.toFixed(1)+"px";'
        'const gap=top[i]-(ly+lb[1]); LD[i].style.top=(ly+lb[1]+6).toFixed(1)+"px"; LD[i].style.height=Math.max(0,gap-14).toFixed(1)+"px"; LD[i].style.opacity=gap>40?1:0;'
        'prog=Math.max(prog,(fl-top[i])/Math.max(1,fl-lmin));}'
        'const tl_=Math.min(5,prog*5)+(T>cu?.6*Math.sin((T-cu)*1.4):0); tilt.style.transform="rotateX("+tl_.toFixed(2)+"deg) scale("+(1-.025*prog).toFixed(4)+")";'
    )
    _drive(X, s, t, d, pre, body)
    # the finished numbers keep breathing: a pop on the cue, then a slow push
    X.tw(f'tl.fromTo("{s} .cp-lab.hl .num", {{scale:1}}, {{keyframes:[{{scale:1.12, duration:0.1}}, {{scale:1, duration:0.4, ease:"back.out(3)"}}], transformOrigin:"50% 80%", immediateRender:false}}, {cue:.3f});')
    A.hold_push(X, f"{s} .cp-cam", cue + 0.3, t + d, 1.03, "50% 80%")
    lands = sorted(set(u[5] for u in U))
    step = max(1, len(lands) // 14)
    for k in range(0, len(lands), step):
        X.sfx(lands[k], "tick" if k % 2 == 0 else "tick_2", 0.28, at="hit")
    X.sfx(cue, "hit", 0.5, at="hit")


# ------------------------------------------------------------------------------------------------ balance_scale
def balance_scale(X, cid, t, d, p):
    """天平称重 Balance Scale: a beam balance. Weights of true value (block area ∝ value) drop one by one on to the two
    pans; every landing kicks the beam, which swings with damped oscillation to the angle of the true ratio
    (tilt = 16° × (b − a) / (a + b)); a needle on the dial reads it. At the end the difference is stated."""
    F = "balance_scale"
    la, lb = _str(p.get("a")), _str(p.get("b"))
    ia = _items(F, p, "a_items", 0, 5)
    ib = _items(F, p, "b_items", 0, 5)
    if not ia and p.get("a_value") is not None:
        ia = [{"text": la, "value": _val(F, "`a_value`", p.get("a_value")), "raw": p.get("a_value"), "at": p.get("a_at"), "shown": None}]
    if not ib and p.get("b_value") is not None:
        ib = [{"text": lb, "value": _val(F, "`b_value`", p.get("b_value")), "raw": p.get("b_value"), "at": p.get("b_at"), "shown": None}]
    miss = []
    if not la or not lb:
        miss.append("`a` 和 `b`（左右两边的名字）")
    if not ia or not ib:
        miss.append("两边的重量：`a_items` / `b_items`（每边 1–5 个 {\"label\", \"value\"}），或 `a_value` / `b_value`")
    _need(F, t, p, miss)
    la, lb = la or "A", lb or "B"
    if not ia:
        ia = [{"text": "", "value": 1.0, "raw": 1, "at": None, "shown": None}]
    if not ib:
        ib = [{"text": "", "value": 1.0, "raw": 1, "at": None, "shown": None}]
    for it in ia + ib:
        if it["value"] <= 0:
            _fail(F, "每个重量的 value 都要大于 0")
    unit = _str(p.get("unit"))
    dec = max([_dec(it["raw"]) for it in ia + ib] + [0])
    Wa = sum(it["value"] for it in ia)
    Wb = sum(it["value"] for it in ib)
    maxA = 16.0
    res = _str(p.get("result"))
    if not res:
        diff = abs(Wa - Wb)
        if diff < 1e-9:
            res = "两边一样重"
        else:
            heavy, light = (lb, Wa) if Wb > Wa else (la, Wb)
            res = f"{heavy} 多 {_fmt(diff, dec)}{unit}"
            if light > 0 and max(Wa, Wb) / light >= 1.1:
                res += f" · {max(Wa, Wb) / light:.1f} 倍"
    pal, mark, on_mark, mark_card = _colors(X, p)
    P = X.portrait
    W, H = X.W, X.H
    G = A.frame(X, p)
    hh = 0
    head = ""
    if p.get("title"):
        head, hh = A.head(X, {"title": p.get("title")}, G["x0"], G["y0"], G["w"])
    top0 = G["y0"] + hh
    if P:
        maxA = 16.0
        cx, Lb, Ls, pwid, smax, smin = 540.0, 440.0, 190.0, 210.0, 118.0, 92.0
        Lh = 400.0                                   # pans hang at ±400 (the beam overhangs to ±460)
        dr = 190.0                                   # dial radius: the pointer stands up from the pivot
        rise = Lb * math.sin(math.radians(maxA))
        py = max(top0 + 40 + dr, 600.0)
        nm_px, num_px, res_px = 42, 122, 72
        rd_top = py + Ls + rise + 50
        res_top = rd_top + nm_px * 1.25 + num_px + 30
        base_top = H - 260.0
        rd_boxes = [(60.0, 420.0, "left"), (540.0, 420.0, "right")]
        rw_max = 880.0
    else:
        maxA = 12.0
        cx, Lb, Ls, pwid, smax, smin = 960.0, 600.0, 200.0, 330.0, 135.0, 90.0
        Lh = Lb
        dr = 150.0
        rise = Lb * math.sin(math.radians(maxA))
        py = max(top0 + 210, dr + top0 + 10, 300.0)
        nm_px, num_px, res_px = 40, 112, 72
        rd_top = py + Ls + rise + 40
        res_top = rd_top + 10
        base_top = 1000.0
        rd_boxes = [(G["x0"], cx - 370 - G["x0"], "left"), (cx + 370, G["x1"] - cx - 370, "right")]
        rw_max = 860.0
    # ---- the stated result; a tall one lifts the whole balance (then shortens its strings), so its words end above the subtitle
    rpx, rl = _fit(res, rw_max - 50, res_px, 72, 2, 1.2)
    if any(x.endswith("…") for x in rl) and " · " in res:      # keep 72 px: break the stated result at its " · "
        head_, _, tail_ = res.partition(" · ")
        rl = [head_, "· " + tail_]
        rpx = res_px
    if len(rl) > 1:
        over = res_top + rpx * (0.18 + 1.2 * len(rl) + 0.15) - (1275.0 if P else 910.0)
        if over > 0:
            up = min(over, max(0.0, py - (top0 + 10 + dr)))
            py -= up
            Ls -= min(over - up, 60.0)
            rd_top -= over
            res_top -= over
    # ---- blocks: area ∝ value, laid in rows on the pan
    vmax_it = max(it["value"] for it in ia + ib)

    def layout(items):
        out = []
        x = 0.0
        row_y = 0.0
        row_h = 0.0
        rows = [[]]
        for it in items:
            sz = max(smin, smax * math.sqrt(it["value"] / vmax_it))
            if x + sz > pwid - 16 and rows[-1]:
                row_y += row_h + 4
                x = 0.0
                row_h = 0.0
                rows.append([])
            out.append([x, row_y, sz])
            rows[-1].append(len(out) - 1)
            x += sz + 6
            row_h = max(row_h, sz)
        for r in rows:          # centre each row on the pan
            if not r:
                continue
            wsum = out[r[-1]][0] + out[r[-1]][2]
            for j in r:
                out[j][0] += -wsum / 2
        return out
    pa, pb = layout(ia), layout(ib)
    # ---- drop order (interleaved) and cue times
    order = []
    for k in range(max(len(ia), len(ib))):
        if k < len(ia):
            order.append(("a", k))
        if k < len(ib):
            order.append(("b", k))
    seq = [(ia if sd == "a" else ib)[k] for sd, k in order]
    cs = A.cues(X, p, seq, t, d, start=0.14, end=0.62, gap=0.42)
    # ---- beam dynamics (deg), 60 fps from the beat start
    nfr = int(d * FPS) + 2
    ang = []
    th, om = 0.0, 0.0
    wa = wb = 0.0
    tgt = 0.0
    events = sorted(zip([c - t for c in cs], order), key=lambda q: q[0])
    ei = 0
    kk, cc = 34.0, 3.6
    for f in range(nfr):
        T_ = f / FPS
        while ei < len(events) and events[ei][0] <= T_:
            sd, k = events[ei][1]
            w = (ia if sd == "a" else ib)[k]["value"]
            if sd == "a":
                wa += w
                om -= 40.0 * w / max(Wa + Wb, 1e-9) * 2
            else:
                wb += w
                om += 40.0 * w / max(Wa + Wb, 1e-9) * 2
            tgt = maxA * (wb - wa) / (wa + wb) if (wa + wb) > 0 else 0.0
            ei += 1
        for _ in range(4):
            dt = 1 / (FPS * 4)
            acc = -kk * (th - tgt) - cc * om
            om += acc * dt
            th += om * dt
        ang.append(round(th, 3))
    last = max(cs)
    res_at = min(t + d - 0.8, last + 1.1)
    # ---- html
    html = [head, f'<div class="bs-floor" style="top:{base_top + (200 if P else 40):.0f}px"></div>']
    html.append(f'<div class="bs-base" style="left:{cx - (260 if P else 200):.0f}px; top:{base_top:.0f}px; width:{520 if P else 400}px; height:{(H - base_top + 40) if P else 50:.0f}px"></div>')
    html.append(f'<div class="bs-post" style="left:{cx - 18:.0f}px; top:{py:.0f}px; width:36px; height:{base_top - py:.0f}px"></div>')
    a40 = math.radians(40)
    ticks = ""
    for dg in (-40, -20, 0, 20, 40):
        r_ = math.radians(dg)
        ticks += (f'<line x1="{cx + (dr - 6) * math.sin(r_):.1f}" y1="{py - (dr - 6) * math.cos(r_):.1f}" x2="{cx + (dr + 16) * math.sin(r_):.1f}" y2="{py - (dr + 16) * math.cos(r_):.1f}" '
                  f'stroke="var(--fg)" stroke-width="{6 if dg == 0 else 4}" opacity=".7"/>')
    html.append(f'<svg class="bs-dial f5-svg" width="{W}" height="{H}"><path d="M {cx - dr * math.sin(a40):.1f} {py - dr * math.cos(a40):.1f} A {dr} {dr} 0 0 1 {cx + dr * math.sin(a40):.1f} {py - dr * math.cos(a40):.1f}" '
                f'fill="none" stroke="var(--fg)" stroke-width="6" opacity=".5"/>{ticks}'
                f'<path class="bs-str" d="" fill="none" stroke="color-mix(in srgb, var(--fg) 70%, transparent)" stroke-width="4"/></svg>')
    html.append(f'<i class="bs-needle" style="left:{cx - 5:.0f}px; top:{py - dr + 14:.0f}px; width:10px; height:{dr - 14:.0f}px"></i>')
    html.append(f'<div class="bs-beam" style="left:{cx - Lb - 20:.0f}px; top:{py - 13:.0f}px; width:{2 * Lb + 40:.0f}px; height:26px"></div>')
    html.append(f'<i class="bs-hub" style="left:{cx - 36:.0f}px; top:{py - 36:.0f}px; width:72px; height:72px"></i>')
    for side in ("a", "b"):
        html.append(f'<div class="bs-pan pan{side}" style="left:0; top:0; width:{pwid:.0f}px"></div>')
    blocks = []
    for side, items, lay in (("a", ia, pa), ("b", ib, pb)):
        for k, (it, (bx, by, sz)) in enumerate(zip(items, lay)):
            inner = ""
            lpx, ll = _fit(it["text"], sz - 10, 36, 34, 1) if it["text"] else (0, [""])
            vtxt = _str(it["shown"]) or (_fmt(it["value"], dec) + (unit if len(unit) <= 2 else ""))
            vpx, vl = _fit(vtxt, sz - 10, 34, 28, 1, 1.05)
            if it["text"]:
                inner += f'<span class="il" style="font-size:{lpx:.0f}px">{K.hl_html(X, ll[0])}</span>'
            inner += f'<span class="iv" style="font-size:{vpx:.0f}px">{X.rich(vl[0])}</span>'
            html.append(f'<div class="bs-it {side} it{side}{k}" style="left:0; top:0; width:{sz:.0f}px; height:{sz:.0f}px">{inner}</div>')
            blocks.append([side, k, round(bx, 1), round(by, 1), round(sz, 1)])
    for j, (bx, bw, al) in enumerate(rd_boxes):
        side = "a" if j == 0 else "b"
        nm = la if j == 0 else lb
        tot = Wa if j == 0 else Wb
        npx, nl = _fit(nm, bw, nm_px, 34, 1)
        fin = _fmt(tot, dec) + unit
        vpx, _ = _fit(fin, bw, num_px, 110, 1, 1.0)
        X.used_text.update("0123456789.,-" + fin)
        html.append(f'<div class="bs-rd {side} rd{side}" style="left:{bx:.0f}px; top:{rd_top:.0f}px; width:{bw:.0f}px; text-align:{al}"><span class="nm" style="font-size:{npx:.0f}px">{K.hl_html(X, nl[0])}</span>'
                    f'<span class="num" style="font-size:{vpx:.0f}px">0</span></div>')
    rw = min(rw_max, max(FT.width(A.strip(x)) for x in rl) * rpx + 60)
    rx = cx - rw / 2
    if P:
        rx = max(40.0, min(rx, 960 - rw))
    html.append(f'<div class="bs-res" style="left:{rx:.0f}px; top:{res_top:.0f}px; width:{rw:.0f}px; font-size:{rpx:.0f}px">{_lines_html(X, rl)}</div>')
    _css2(X)
    sv = f"--mark:{mark}; --on-mark:{on_mark}; --mark-card:{mark_card}"
    s, k_ = A.stage(X, cid, t, d, p, f'<div class="f2-body f5-root" style="{sv}">{"".join(html)}</div>')
    if head:
        A.head_in(X, s, t, k_)
    land = {}
    for (sd, k), c in zip(order, cs):
        land[f"{sd}{k}"] = round(c - t, 3)
    B = [[b[0], b[1], b[2], b[3], b[4], land[f"{b[0]}{b[1]}"], (ia if b[0] == "a" else ib)[b[1]]["value"]] for b in blocks]
    pre = (f'const AN={A.js(ang)}, B={A.js(B)}, cx={cx}, py={py:.1f}, Lb={Lh}, Ls={Ls}, pw={pwid}, dec={dec}, un={A.js(unit)}, fall={700 if P else 560}, ytop={215 if P else 16};'
           'const beam=q(".bs-beam"), nd=q(".bs-needle"), st=q(".bs-str"), PA=q(".pana"), PB=q(".panb"), NA=q(".rda .num"), NB=q(".rdb .num");'
           'const BE=B.map(b=>q(".it"+b[0]+b[1]));'
           'const angAt=T=>{const f=T*60, i=Math.floor(f), u=f-i; const a=AN[Math.min(AN.length-1,Math.max(0,i))], b=AN[Math.min(AN.length-1,Math.max(0,i+1))]; return a+(b-a)*u;};'
           'const panAt=(T,side)=>{const th=angAt(T)*Math.PI/180, s=side==="a"?-1:1; const ex=cx+s*Lb*Math.cos(th), ey=py+s*Lb*Math.sin(th); const om=(angAt(T+1/60)-angAt(T-1/60))*30, sw=cl(-om*.01,-.12,.12); return [ex+Ls*Math.sin(sw), ey+Ls*Math.cos(sw), ex, ey];};')
    body = (
        'const th=angAt(T); beam.style.transform="rotate("+th.toFixed(3)+"deg)"; nd.style.transform="rotate("+(th*2.2).toFixed(3)+"deg)";'
        'let d_="", tot={a:0,b:0}; for(const side of ["a","b"]){const pp=panAt(T,side), el=side==="a"?PA:PB; el.style.transform="translate("+(pp[0]-pw/2).toFixed(1)+"px,"+pp[1].toFixed(1)+"px)";'
        'd_+="M "+pp[2].toFixed(1)+" "+pp[3].toFixed(1)+" L "+(pp[0]-pw/2+8).toFixed(1)+" "+(pp[1]+2).toFixed(1)+" M "+pp[2].toFixed(1)+" "+pp[3].toFixed(1)+" L "+(pp[0]+pw/2-8).toFixed(1)+" "+(pp[1]+2).toFixed(1)+" ";}'
        'st.setAttribute("d",d_);'
        'for(let j=0;j<B.length;j++){const b=B[j], e=BE[j], ld=b[5]; const p0=panAt(ld,b[0]); const fh=Math.max(60,Math.min(fall,p0[1]-b[3]-b[4]-ytop)); const ft=Math.sqrt(2*fh/4800); if(T<ld-ft){e.style.opacity=0; continue;} e.style.opacity=1;'
        'let pp, y=0, sq=1; if(T<ld){pp=p0; const v=T-(ld-ft); y=-fh+.5*4800*v*v;} else {pp=panAt(T,b[0]); const v=T-ld; sq=1-.12*Math.exp(-14*v)*Math.cos(20*v); tot[b[0]]+=b[6];}'
        'e.style.transform="translate("+(pp[0]+b[2]).toFixed(1)+"px,"+(pp[1]-b[3]-b[4]+y).toFixed(1)+"px) scaleY("+sq.toFixed(3)+")"; e.style.transformOrigin="50% 100%";}'
        'NA.textContent=tot.a.toLocaleString("en-US",{minimumFractionDigits:dec,maximumFractionDigits:dec})+un; NB.textContent=tot.b.toLocaleString("en-US",{minimumFractionDigits:dec,maximumFractionDigits:dec})+un;'
    )
    _drive(X, s, t, d, pre, body)
    X.tw(f'tl.fromTo("{s} .bs-res", {{opacity:0, scale:0.6}}, {{opacity:1, scale:1, duration:0.45, ease:"back.out(2.4)", immediateRender:true}}, {res_at - 0.1:.3f});')
    A.hold_push(X, f"{s} .f2-body", res_at + 0.4, t + d, 1.03, "50% 40%")
    for c in cs:
        X.sfx(c, "hit", 0.4, at="hit")
    X.sfx(res_at, "pop", 0.45, at="hit")


# ------------------------------------------------------------------------------------------------ rope_pull
def rope_pull(X, cid, t, d, p):
    """拔河比例 Rope Pull: a tug of war over a ground ruler. The rope's centre flag is dragged — strain (the rope
    trembles, nobody gains), then a pull with a slip past the mark and back — to each step's true share; the ruler
    reads a's share to the left of 50 and b's to the right. Teams lean harder while they gain, their feet slide and
    kick up dust. With `steps` (2021 → 2024 …) it is pulled back and forth to each year's value."""
    F = "rope_pull"
    la, lb = _str(p.get("a")), _str(p.get("b"))
    steps = []
    raw = p.get("steps")
    if raw is not None:
        if not isinstance(raw, (list, tuple)):
            _fail(F, "`steps` 要写成列表：[{\"label\": \"2021\", \"share\": 58}, …]")
        for i, it in enumerate(raw):
            if not isinstance(it, dict):
                _fail(F, f"`steps` 第 {i + 1} 项要写 {{\"label\", \"share\"}}")
            sh = _val(F, f"`steps` 第 {i + 1} 项的 share", it.get("share", it.get("value")))
            if not 0 <= sh <= 100:
                _fail(F, f"`steps` 第 {i + 1} 项的 share 要在 0–100 之间（a 占的百分比），现在是 {sh:g}")
            steps.append({"text": _str(it.get("label")), "share": sh, "raw": it.get("share", it.get("value")), "at": it.get("at")})
    elif p.get("share") is not None:
        sh = _num(F, p, "share", None, 0, 100)
        steps.append({"text": _str(p.get("step_label")), "share": sh, "raw": p.get("share"), "at": p.get("at")})
    miss = []
    if not la or not lb:
        miss.append("`a` 和 `b`（左右两队的名字）")
    if not steps:
        miss.append("`share`（a 占的百分比，0–100），或 `steps`（每年一项 {\"label\", \"share\"}）")
    _need(F, t, p, miss)
    la, lb = la or "A", lb or "B"
    if not steps:
        steps = [{"text": "", "share": 50.0, "raw": 50, "at": None}]
    if len(steps) > 6:
        _fail(F, f"`steps` 最多 6 步，现在 {len(steps)} 步")
    dec = max([_dec(st["raw"]) for st in steps] + [0])
    pal, mark, on_mark, mark_card = _colors(X, p)
    P = X.portrait
    W, H = X.W, X.H
    G = A.frame(X, p)
    hh = 0
    head = ""
    if p.get("title"):
        head, hh = A.head(X, {"title": p.get("title")}, G["x0"], G["y0"], G["w"])
    top0 = G["y0"] + hh
    if P:
        cx, half = 540.0, 400.0
        nf = 2                                   # 2 vs 2: figures ≥ 330 px tall and the rope spans x 40…1040
        sc = 1.2
        g0 = 250.0
        rd_top = max(top0 + 10, 290.0)
        nm_px, num_px = 42, 184
        step_px = 64
        step_top = rd_top + nm_px * 1.25 + 40
        rd_b_top = rd_top + nm_px * 1.25 + num_px + 12
        gy = max(1100.0, rd_b_top + nm_px * 1.25 + num_px + 318)      # the heads come up to just under the second figure
        tick_y = gy + 36
        lab_y = tick_y + 26
        side_y = lab_y + 42                                          # ends above the caption (y 1330)
        rd_w = G["w"]
    else:
        cx, half = 960.0, 470.0
        nf = 3
        sc = 1.36
        g0 = 150 * 1.36
        rd_top = top0 + 10
        nm_px, num_px = 38, 160
        step_px = 64
        step_top = rd_top + 50
        rd_b_top = rd_top
        gy = 820.0
        tick_y = gy + 26
        lab_y = tick_y + 18
        side_y = lab_y
        rd_w = 560.0
    Lg, Lt, Rh = 120 * sc, 116 * sc, 30 * sc
    ry = gy - (Lg + Lt) * 0.62
    # ---- marker motion (offset from centre, px; left = a gains), 60 fps
    cs = A.cues(X, p, steps, t, d, start=0.3, end=0.78, gap=1.1)
    nfr = int(d * FPS) + 2
    xs = []
    x, v = 0.0, 0.0
    tgt = 0.0
    switch = [c - t - 0.62 for c in cs]
    k = -1
    rng = random.Random(f"{F}|{la}|{lb}")
    ph = [rng.uniform(0, 6.28) for _ in range(4)]
    for f in range(nfr):
        T_ = f / FPS
        while k + 1 < len(switch) and T_ >= switch[k + 1]:
            k += 1
            tgt = -(steps[k]["share"] - 50.0) / 50.0 * half
        for _ in range(4):
            dt = 1 / (FPS * 4)
            strain = 26 * (math.sin(17 * T_ + ph[0]) + 0.6 * math.sin(29 * T_ + ph[1]) + 0.4 * math.sin(7.3 * T_ + ph[2]))
            acc = 30.0 * (tgt - x) - 6.2 * v + strain
            v += acc * dt
            x += v * dt
        xs.append(round(x, 2))
    # ---- html
    lanes = ""
    vy = gy - (700 if P else 900)
    for k3 in range(-9, 10):
        bxp = cx + k3 * (260 if P else 300)
        lanes += f'<line x1="{cx + (bxp - cx) * (gy - vy) / (H + 400 - vy):.0f}" y1="0" x2="{bxp:.0f}" y2="{H + 400 - gy:.0f}" stroke="var(--fg)" stroke-width="3" opacity=".1"/>'
    for k3 in range(1, 7):
        yy = (H - gy) * (k3 / 6.0) ** 1.7
        lanes += f'<line x1="0" y1="{yy:.0f}" x2="{W}" y2="{yy:.0f}" stroke="var(--fg)" stroke-width="2" opacity=".08"/>'
    terr = ""
    ground_safe = ""
    if P:
        ground_safe = ' data-safe="ignore"'        # a floor without text: transitions must not take it for the main shape
        # 9:16: the ground itself is the share, all the way down to the bottom edge — a's colour left of the flag, b's
        # right of it, split along the lane the flag stands on; it moves with the rope. Pale round the ruler, full below.
        stops = ""
        for off, op_ in ((0, 0.06), (16, 0.14), (30, 0.55), (52, 0.92), (100, 1)):
            stops += f'<stop offset="{off}%" stop-color="#fff" stop-opacity="{op_}"/>'
        terr = (f'<defs><linearGradient id="{cid}rpg" x1="0" y1="0" x2="0" y2="1">{stops}</linearGradient>'
                f'<mask id="{cid}rpm" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H - gy:.0f}"><rect width="{W}" height="{H - gy:.0f}" fill="url(#{cid}rpg)"/></mask></defs>'
                f'<g mask="url(#{cid}rpm)"><path class="rp-ta" d="" fill="var(--mark)"/><path class="rp-tb" d="" fill="color-mix(in srgb, var(--fg) 82%, var(--bg))"/></g>'
                f'<path class="rp-tl0" d="M {cx} {side_y + 60 - gy:.0f} L {cx} {H - gy:.0f}" stroke="var(--bg)" stroke-width="7" stroke-dasharray="34 26" opacity=".55" fill="none"/>'
                f'<path class="rp-tm" d="" stroke="var(--bg)" stroke-width="12" fill="none"/>')
        lanes = lanes.replace('stroke="var(--fg)"', 'stroke="var(--bg)"').replace('opacity=".1"', 'opacity=".5"').replace('opacity=".08"', 'opacity=".4"')
    html = [head, f'<div class="rp-ground"{ground_safe} style="top:{gy:.0f}px"><svg class="f5-svg" width="{W}" height="{H}">{terr}{lanes}</svg></div>']
    for j, (nm, ky) in enumerate(((la, "a"), (lb, "b"))):
        al = "left" if j == 0 else "right"
        bx = G["x0"] if j == 0 else G["x1"] - rd_w
        ty_ = rd_top if j == 0 else rd_b_top
        nw_ = rd_w * (0.55 if P and j == 0 else 1.0)
        npx, nl = _fit(nm, nw_, nm_px, 30, 1)
        col = "var(--mark)" if j == 0 else "var(--fg)"
        sample = max([_fmt(st["share"] if j == 0 else 100 - st["share"], _dec(st["raw"])) + "%" for st in steps], key=len)
        vpx, _ = _fit(sample, rd_w * (0.6 if P else 1.0), num_px, 90, 1, 1.0)
        X.used_text.update("0123456789.%" + sample)
        html.append(f'<div class="rp-rd rd{ky}" style="left:{bx:.0f}px; top:{ty_:.0f}px; width:{rd_w:.0f}px; text-align:{al}"><span class="nm" style="font-size:{npx:.0f}px">{K.hl_html(X, nl[0])}</span>'
                    f'<span class="num" style="font-size:{vpx:.0f}px; color:{col}">&nbsp;</span></div>')
    labels = [st["text"] for st in steps]
    if any(labels):
        sw_ = 340.0 if P else 520.0
        spx, _ = _fit(max(labels, key=len) or " ", sw_, step_px, 56, 1, 1.0)
        X.used_text.update("".join(labels))
        sx_ = (G["x1"] - sw_) if P else cx - sw_ / 2
        html.append(f'<div class="rp-step" style="left:{sx_:.0f}px; top:{step_top:.0f}px; width:{sw_:.0f}px; text-align:{"right" if P else "center"}; font-size:{spx:.0f}px">&nbsp;</div>')
    # ruler on the ground
    tk = []
    for sv_ in range(0, 101, 10):
        xx = cx - (sv_ - 50) / 50.0 * half
        big = sv_ in (0, 50, 100)
        tk.append(f'<line x1="{xx:.1f}" y1="{tick_y - (22 if big else 12):.0f}" x2="{xx:.1f}" y2="{tick_y + (22 if big else 12):.0f}" stroke="var(--fg)" stroke-width="{5 if big else 3}" opacity=".7"/>')
        lab = sv_ if sv_ >= 50 else 100 - sv_
        if sv_ % 20 == 10 and sv_ != 50:
            continue
        tcol = "; color:var(--fg)" if P else ""
        html.append(f'<div class="rp-tl" style="left:{xx:.1f}px; top:{lab_y:.0f}px; font-size:32px{tcol}">{lab}{"%" if big else ""}</div>')
    side_px = 34 if P else 32
    for j, nm in enumerate((la, lb)):
        txt = f"← {nm} 的份额" if j == 0 else f"{nm} 的份额 →"
        X.used_text.update(txt)
        if P:            # under the ruler, one half each
            bw = half - 24
            bx = cx - half if j == 0 else cx + 24
        else:            # beside the ruler ends, on the label row
            bw = (cx - half - 80) - G["x0"]
            bx = G["x0"] if j == 0 else cx + half + 80
        fpx, fl_ = _fit(txt, bw, side_px, 24, 1)
        al = ("left" if j == 0 else "right") if P else ("right" if j == 0 else "left")
        colr = "color:var(--mark)" if j == 0 else "color:var(--muted)"
        if P:                              # 9:16: printed on the coloured ground, where only the text colour reads on both halves
            colr = "color:var(--fg)"
        html.append(f'<div class="rp-side" style="left:{bx:.0f}px; width:{bw:.0f}px; text-align:{al}; top:{side_y:.0f}px; font-size:{fpx:.0f}px; {colr}">{X.rich(fl_[0])}</div>')
    figs = ""
    for side in ("a", "b"):
        col = "var(--mark)" if side == "a" else "var(--fg)"
        for i in range(nf):
            figs += f'<ellipse class="sh{side}{i}" cx="0" cy="{gy + 4:.0f}" rx="{70 * sc:.0f}" ry="{12 * sc:.0f}" fill="rgba(0,0,0,.18)"/>'
            figs += (f'<g class="fg{side}{i}" stroke="{col}" stroke-linecap="round" stroke-linejoin="round" fill="none">'
                     f'<path class="lg" stroke-width="{20 * sc:.0f}" d=""/><path class="bd" stroke-width="{30 * sc:.0f}" d=""/><path class="ar" stroke-width="{16 * sc:.0f}" d=""/>'
                     f'<circle class="hd" r="{Rh:.0f}" fill="{col}" stroke="none" cx="0" cy="0"/></g>')
    html.append(f'<svg class="f5-svg" width="{W}" height="{H}"><g>{"".join(tk)}<line x1="{cx - half:.0f}" y1="{tick_y:.0f}" x2="{cx + half:.0f}" y2="{tick_y:.0f}" stroke="var(--fg)" stroke-width="4" opacity=".6"/></g>'
                f'<path class="rp-ptr" d="" fill="var(--mark)"/><line class="rp-drop" x1="0" y1="0" x2="0" y2="0" stroke="var(--mark)" stroke-width="4" stroke-dasharray="10 8"/>'
                f'<line class="rp-rope0" x1="0" y1="{ry:.0f}" x2="0" y2="{ry:.0f}" stroke="color-mix(in srgb, var(--fg) 55%, var(--bg))" stroke-width="{13 * sc:.0f}" stroke-linecap="round"/>'
                f'<line class="rp-rope1" x1="0" y1="{ry:.0f}" x2="0" y2="{ry:.0f}" stroke="color-mix(in srgb, var(--fg) 85%, var(--bg))" stroke-width="{13 * sc:.0f}" stroke-dasharray="7 11"/>'
                f'{figs}<path class="rp-flag" d="" fill="var(--mark)"/><circle class="rp-knot" r="{13 * sc:.0f}" fill="var(--fg)"/></svg>')
    for i in range(6):
        html.append(f'<i class="rp-dust du{i}"></i>')
    _css2(X)
    sv = f"--mark:{mark}; --on-mark:{on_mark}; --mark-card:{mark_card}"
    s, k_ = A.stage(X, cid, t, d, p, f'<div class="f2-body f5-root" style="{sv}">{"".join(html)}</div>')
    if head:
        A.head_in(X, s, t, k_)
    ST = [[round(sw_, 3), _fmt(st["share"], _dec(st["raw"])) + "%", _fmt(100 - st["share"], _dec(st["raw"])) + "%", st["text"]] for sw_, st in zip(switch, steps)]
    gap0 = g0
    pre = (f'const XS={A.js(xs)}, ST={A.js(ST)}, cx={cx}, ry={ry:.1f}, gy={gy:.1f}, Lg={Lg:.1f}, Lt={Lt:.1f}, Rh={Rh:.1f}, g0={gap0:.1f}, sp={118 * sc:.1f}, tk={tick_y:.1f}, W={W}, sc={sc}, NF={nf}, TS={0.45 if P else 1.0}, VY={vy:.1f}, FH={H - gy:.1f};'
           'const at=T=>{const f=T*60, i=Math.floor(f), u=f-i; const a=XS[Math.min(XS.length-1,Math.max(0,i))], b=XS[Math.min(XS.length-1,Math.max(0,i+1))]; return a+(b-a)*u;};'
           'const NA=q(".rda .num"), NB=q(".rdb .num"), SL=q(".rp-step"), r0=q(".rp-rope0"), r1=q(".rp-rope1"), fl=q(".rp-flag"), kn=q(".rp-knot"), pt=q(".rp-ptr"), dr=q(".rp-drop");'
           'const IX=[...Array(NF).keys()]; const FG={a:IX.map(i=>q(".fga"+i)), b:IX.map(i=>q(".fgb"+i))}, DU=qa(".rp-dust"), TA=q(".rp-ta"), TB=q(".rp-tb"), TM=q(".rp-tm");')
    body = (
        'const x=at(T), vel=(at(T+1/60)-at(T-1/60))*30; const mx=cx+x, tx=cx+x*TS;'
        'let si=-1; for(let i=0;i<ST.length;i++){if(T>=ST[i][0]) si=i;}'
        'if(si>=0){NA.textContent=ST[si][1]; NB.textContent=ST[si][2]; if(SL) SL.textContent=ST[si][3]||" ";}'
        'const tr=Math.sin(T*47)*1.6; const lend=tx-g0-(NF-1)*sp-90*sc, rend=tx+g0+(NF-1)*sp+90*sc;'
        'for(const r of [r0,r1]){r.setAttribute("x1",lend.toFixed(1)); r.setAttribute("x2",rend.toFixed(1)); r.setAttribute("y1",(ry+tr).toFixed(1)); r.setAttribute("y2",(ry-tr).toFixed(1));}'
        'r1.setAttribute("stroke-dashoffset",(-x).toFixed(1));'
        'kn.setAttribute("cx",mx.toFixed(1)); kn.setAttribute("cy",ry.toFixed(1)); const fw=Math.sin(T*9)*6-vel*.03;'
        'fl.setAttribute("d","M "+(mx-4)+" "+ry+" L "+(mx+4)+" "+ry+" L "+(mx+fw+2).toFixed(1)+" "+(ry+70*sc).toFixed(1)+" L "+(mx+fw-26*sc).toFixed(1)+" "+(ry+46*sc).toFixed(1)+" Z");'
        'dr.setAttribute("x1",mx.toFixed(1)); dr.setAttribute("x2",mx.toFixed(1)); dr.setAttribute("y1",(ry+74*sc).toFixed(1)); dr.setAttribute("y2",(tk-26).toFixed(1));'
        'pt.setAttribute("d","M "+mx.toFixed(1)+" "+(tk-4)+" l -16 -26 l 32 0 Z");'
        'if(TA){const bx=(cx+x*(gy+FH-VY)/(gy-VY)).toFixed(1), m=mx.toFixed(1), h=FH.toFixed(1);'
        'TA.setAttribute("d","M 0 0 L "+m+" 0 L "+bx+" "+h+" L 0 "+h+" Z"); TB.setAttribute("d","M "+m+" 0 L "+W+" 0 L "+W+" "+h+" L "+bx+" "+h+" Z");'
        'TM.setAttribute("d","M "+m+" 0 L "+bx+" "+h);}'
        'let dj=0; for(const side of ["a","b"]){const dir=side==="a"?1:-1; const gain=cl(-dir*vel/260,-1,1);'
        'for(let i=0;i<NF;i++){const g=FG[side][i]; const hx=tx-dir*(g0+i*sp); const lean=.42+.2*gain+.05*Math.sin(T*13+i*1.7+(side==="a"?0:2));'
        'const fx=hx-dir*(Lt*Math.sin(lean)*.55+Lg*Math.sin(lean*.8)), fy=gy;'
        'const hpx=fx+dir*Lg*Math.sin(lean*.8)*.2-dir*Lg*Math.sin(lean*.8), hpy=fy-Lg*Math.cos(lean*.8);'
        'const shx=hpx-dir*Lt*Math.sin(lean), shy=hpy-Lt*Math.cos(lean);'
        'const kx=(fx+hpx)/2+dir*18*sc, ky=(fy+hpy)/2; const bfx=fx-dir*52*sc;'
        'const shd=q(".sh"+side+i); if(shd) shd.setAttribute("cx",((fx+bfx)/2).toFixed(1));'
        'g.querySelector(".lg").setAttribute("d","M "+fx.toFixed(1)+" "+fy+" L "+kx.toFixed(1)+" "+ky.toFixed(1)+" L "+hpx.toFixed(1)+" "+hpy.toFixed(1)+" L "+bfx.toFixed(1)+" "+fy);'
        'g.querySelector(".bd").setAttribute("d","M "+hpx.toFixed(1)+" "+hpy.toFixed(1)+" L "+shx.toFixed(1)+" "+shy.toFixed(1));'
        'g.querySelector(".ar").setAttribute("d","M "+shx.toFixed(1)+" "+shy.toFixed(1)+" L "+((shx+hx)/2).toFixed(1)+" "+((shy+ry)/2+10).toFixed(1)+" L "+hx.toFixed(1)+" "+ry.toFixed(1));'
        'const hd=g.querySelector(".hd"); hd.setAttribute("cx",(shx-dir*Rh*.7*Math.sin(lean)).toFixed(1)); hd.setAttribute("cy",(shy-Rh*1.15).toFixed(1));'
        'if(i===NF-1 || i===0){const du=DU[dj++]; if(du){const sp_=Math.abs(vel); const ph=(T*3+i*.37+(side==="a"?0:.5))%1; du.style.left=(bfx-dir*ph*40).toFixed(1)+"px"; du.style.top=(fy-ph*30).toFixed(1)+"px";'
        'du.style.opacity=(cl(sp_/220,0,1)*(1-ph)*.8).toFixed(3); du.style.transform="scale("+(0.5+ph*1.6).toFixed(2)+")";}}}}'
    )
    _drive(X, s, t, d, pre, body)
    X.tw(f'tl.fromTo("{s} .rp-rd", {{opacity:0, y:-14}}, {{opacity:1, y:0, duration:0.4, immediateRender:true}}, {cs[0] - 0.65:.3f});')
    for k2, c in enumerate(cs):
        X.tw(f'tl.fromTo("{s} .rp-rd .num", {{scale:1.14}}, {{scale:1, duration:0.35, ease:"back.out(3)", transformOrigin:"50% 80%", immediateRender:false}}, {c - 0.62:.3f});')
        if any(labels):
            X.tw(f'tl.fromTo("{s} .rp-step", {{rotationX:-90, opacity:0}}, {{rotationX:0, opacity:1, duration:0.3, ease:"power2.out", immediateRender:false}}, {c - 0.62:.3f});')
        X.sfx(c - 0.62, "whoosh_soft", 0.3, at="hit")
        X.sfx(c, "hit", 0.4, at="hit")


# ------------------------------------------------------------------------------------------------ domino_cost
def _domino_sim(xs, ws, hs, kick=2.4):
    """dominoes of different sizes: domino i pivots on its bottom-right corner at xs[i]; its top corner meets the next
    one's front face and tips it; a domino leaning on its neighbour never passes through it. Angular gravity scales
    with 1/height (tall ones fall slower). → per domino, angle (deg) per 1/60 s."""
    n = len(xs)
    dt = 1 / 60.0
    th = [0.0] * n
    om = [0.0] * n
    on = [False] * n
    landed = [False] * n
    bounced = [False] * n
    hist = [[] for _ in range(n)]
    on[0] = True
    om[0] = kick
    rad = math.radians

    def allowed(i, phi):
        px, qx = xs[i], xs[i + 1]
        h, w2, h2 = hs[i], ws[i + 1], hs[i + 1]
        f = rad(phi)
        blx, bly = qx - w2 * math.cos(f), -w2 * math.sin(f)
        tlx, tly = qx - w2 * math.cos(f) + h2 * math.sin(f), -w2 * math.sin(f) - h2 * math.cos(f)
        ex, ey = tlx - blx, tly - bly
        L = math.hypot(ex, ey)

        def ok(psi):
            ps = rad(psi)
            cx, cy = px + h * math.sin(ps), -h * math.cos(ps)
            rx, ry = cx - blx, cy - bly
            along = (rx * ex + ry * ey) / L
            if along > L or along < 0:
                return True
            return ex * ry - ey * rx <= 0
        if ok(90.0):
            return 90.0
        lo, hi_ = 0.0, 90.0
        for _ in range(28):
            mid = (lo + hi_) / 2
            if ok(mid):
                lo = mid
            else:
                hi_ = mid
        return lo
    steps = 0
    while steps < 1500:
        steps += 1
        for i in range(n):
            if not on[i] or (landed[i] and bounced[i] and abs(om[i]) < 1e-3):
                hist[i].append(th[i])
                continue
            a = (11500.0 / hs[i]) * (math.sin(rad(th[i])) + 0.1)
            om[i] += a * dt
            th[i] += math.degrees(om[i] * dt)
            if th[i] >= 90.0:
                th[i] = 90.0
                if not bounced[i]:
                    om[i] = -abs(om[i]) * 0.16
                    bounced[i] = True
                else:
                    om[i] = 0.0
                landed[i] = True
            if th[i] < 0:
                th[i] = 0.0
            hist[i].append(th[i])
        for i in range(n - 1):
            if not on[i]:
                continue
            lim = allowed(i, th[i + 1])
            if th[i] > lim:
                th[i] = lim
                hist[i][-1] = lim
                if not on[i + 1]:
                    on[i + 1] = True
                    om[i + 1] = max(om[i] * 0.85 * math.sqrt(hs[i] / hs[i + 1]), 1.4)
                else:
                    om[i + 1] = max(om[i + 1], om[i] * 0.5 * hs[i] / hs[i + 1])
                om[i] = min(om[i], om[i + 1] * hs[i + 1] / hs[i])
                landed[i] = landed[i] or lim < 89.9 and on[i + 1] and landed[i + 1]
        if on[n - 1] and landed[n - 1] and bounced[n - 1] and abs(om[n - 1]) < 1e-3 and th[n - 1] >= 89.9:
            break
    return hist


def domino_cost(X, cid, t, d, p):
    """连锁代价 Domino Cost: a causal chain of dominoes whose heights are the true values (each labelled with its value
    on the face). A ball tips the first; each knocks the next (a real chain: every domino leans on its neighbour, tall
    ones fall slower); the camera tracks the falling one and zooms out as they grow, a ticker names the link
    (前一环 → 这一环). The last and tallest lands on the cue word, then the camera pulls back over the whole chain."""
    F = "domino_cost"
    items = _items(F, p, "items", 2, 7)
    _need(F, t, p, [] if len(items) >= 2 else ["`items`（2–7 环，每环 {\"label\": \"原因或结果\", \"value\": 数}，按因果顺序）"])
    while len(items) < 2:
        items.append({"text": "—", "value": 1.0, "raw": 1, "at": None, "shown": None})
    for i, it in enumerate(items):
        if it["value"] <= 0:
            _fail(F, f"`items` 第 {i + 1} 项的 value 要大于 0（高度按数值画）")
    unit = _str(p.get("unit"))
    dec = max([_dec(it["raw"]) for it in items] + [0])
    n = len(items)
    pal, mark, on_mark, mark_card = _colors(X, p)
    P = X.portrait
    W, H = X.W, X.H
    G = A.frame(X, p)
    hh = 0
    head = ""
    if p.get("title"):
        head, hh = A.head(X, {"title": p.get("title")}, G["x0"], G["y0"], G["w"])
    top0 = G["y0"] + hh
    # ---- world: heights ∝ values; the smallest is h0 px tall at zoom 1
    vmin = min(it["value"] for it in items)
    vmax = max(it["value"] for it in items)
    h0 = 230.0
    hs = [h0 * it["value"] / vmin for it in items]
    if max(hs) > 9000:
        k_ = 9000 / max(hs)
        hs = [h * k_ for h in hs]
    ws = [max(h * 0.22, 4.0) for h in hs]
    xs = [0.0]
    for i in range(1, n):
        xs.append(xs[-1] + 0.58 * hs[i - 1] + ws[i])
    hist = _domino_sim(xs, ws, hs)
    nf = max(len(hh_) for hh_ in hist)
    starts = []
    lands = []
    for i in range(n):
        sq = hist[i]
        st_ = 0
        while st_ < len(sq) and sq[st_] <= 0.0:
            st_ += 1
        starts.append(st_ / 60.0)
        ld = None
        for k in range(len(sq)):
            if sq[k] >= 89.9 or (i < n - 1 and k > st_ and sq[k] > 1 and k + 1 < len(sq) and abs(sq[k + 1] - sq[k]) < 1e-4 and sq[k] > 40):
                ld = k / 60.0
                break
        lands.append(ld if ld is not None else nf / 60.0)
    sim_end = lands[-1]
    # ---- timing: the last lands on the cue; time-scale the sim (= a different g) to fit the beat
    cue = _cue(X, p, "at", t, d, items[-1]["text"], t + d * 0.8)
    cue = min(max(cue, t + 1.6), t + d - 0.9)
    push_min = t + min(2.0, max(1.3, 0.3 * d))
    push = max(push_min, cue - sim_end * 1.6)
    push = min(push, cue - 0.3 * sim_end)
    scale = (cue - push) / sim_end
    # ---- screen geometry
    total = _str(p.get("total"))
    if P:
        yf = 1280.0                       # chain floor; the glossy reflection fills the rest down to the bottom edge
        tk_top = max(top0 + 10, 250.0)
        tk_w = G["w"]
        tk_x = G["x0"]
        pv_px, cu_px = 40, 60
        tk_lines = 1
        top_lim = tk_top + pv_px * 1.3 + cu_px * 1.18 + 20
        Hs = max(0.45 * H + 2, yf - top_lim - 20)
        sx0 = W * 0.5
        big_px, tot_px = 230, 52
        big_top = tk_top + pv_px * 1.3 + cu_px * 1.18 + 70
        right_lim = 1010.0
    else:
        yf = 880.0
        tk_top = top0 + 6
        tk_w = G["w"]
        tk_x = G["x0"]
        pv_px, cu_px = 34, 50
        tk_lines = 1
        top_lim = tk_top + pv_px * 1.3 + cu_px * 1.18 + 20
        Hs = max(0.5 * H, min(640.0, yf - top_lim - 10))
        sx0 = W * 0.52
        big_px, tot_px = 210, 46
        big_top = tk_top + pv_px * 1.3 + cu_px * 1.18 + 40
        right_lim = W - 80.0
    chain_len = xs[-1] + hs[-1]
    x_first = xs[0] - ws[0]
    z_all = min(1.2, (W - 160) / (chain_len - x_first), (yf - top_lim) / max(hs))
    all_view = (x_first + chain_len) / 2
    if P:
        z_all = min(z_all, 860.0 / (chain_len - x_first))
        all_view = chain_len - (940.0 - sx0) / z_all
    # the final shot: the last (tallest) tile lying flat fills ≥ 62 % of the frame width, the one before it leaning on it
    z_fin = 0.62 * W / hs[-1]
    fin_view = xs[-1] + hs[-1] - (right_lim - sx0) / z_fin
    # camera keyframes (sim-scaled real time from the beat start): whole chain → follow the falling tile → final shot
    nfr = int(d * 30) + 2
    cam = []
    cxv, zv = all_view, z_all * 0.92
    for f in range(nfr):
        T_ = f / 30.0
        tt = t + T_
        sim_t = (tt - push) / scale
        fi = 0
        for i in range(n):
            if sim_t >= starts[i] - 0.15:
                fi = i
        if sim_t > sim_end - 0.05:
            tx, tz = fin_view, z_fin
        elif tt < push - 0.9:
            tx, tz = all_view, z_all * 0.92 + 0.08 * z_all * (T_ / max(0.1, push - 0.9 - t))
        else:
            tx = xs[fi] - ws[fi] + hs[fi] * 0.55
            tz = Hs / hs[fi]
        a_x = 1 - math.exp(-(1 / 30.0) / 0.16)
        a_z = 1 - math.exp(-(1 / 30.0) / 0.34)
        cxv += (tx - cxv) * a_x
        zv = math.exp(math.log(zv) + (math.log(tz) - math.log(zv)) * a_z)
        cam.append([round(cxv, 1), round(zv, 4)])
    # ---- html (world drawn twice in 9:16: the reflection in the glossy floor)
    def world(cls):
        out = [f'<div class="dmw {cls}" data-layout-ignore data-safe="ignore">']
        for i, it in enumerate(items):
            vt = _str(it["shown"]) or (_fmt(it["value"], _dec(it["raw"])) + (unit if len(unit) <= 2 else ""))
            fpx = min(ws[i] * 0.62, hs[i] * 0.8 / max(1.0, len(vt) * 0.62))
            sp = f'<span style="font-size:{fpx:.1f}px">{X.rich(vt)}</span>' if fpx * Hs / hs[i] >= 16 else ""
            out.append(f'<div class="dm d{i}{" last" if i == n - 1 else ""}" style="left:{xs[i] - ws[i]:.1f}px; top:{-hs[i]:.1f}px; width:{ws[i]:.1f}px; height:{hs[i]:.1f}px">{sp}</div>')
        bd = ws[0] * 0.9
        out.append(f'<i class="dm-ball" style="left:{xs[0] - ws[0] - bd - 4:.1f}px; top:{-bd:.1f}px; width:{bd:.1f}px; height:{bd:.1f}px"></i>')
        out.append('</div>')
        return "".join(out)
    html = [head]
    html.append(f'<div class="dm-floor" style="top:{yf:.0f}px">' + (f'<div class="dm-mir" style="top:0; height:{H - yf:.0f}px; transform:scaleY(-1); transform-origin:50% 0">{world("mir")}</div>' if P else "") + '</div>')
    html.append(f'<div class="dm-view" style="height:{yf:.0f}px">{world("main")}</div>')
    tkp = []
    for i, it in enumerate(items):
        vt = _str(it["shown"]) or (_fmt(it["value"], _dec(it["raw"])) + unit)
        ptxt = (items[i - 1]["text"] + " →") if i > 0 else ""
        ppx, pl_ = _fit(ptxt or " ", tk_w, pv_px, 32 if P else 28, 1)
        cpx, cl_ = _fit(f"{it['text']}  {vt}", tk_w, cu_px, 52 if P else 46, tk_lines, 1.18)
        X.used_text.update(it["text"] + vt)
        body = _lines_html(X, cl_).replace(X.rich(vt), f"<b>{X.rich(vt)}</b>") if vt in "".join(cl_) else _lines_html(X, cl_)
        tkp.append(f'<div class="dm-tk tk{i}" style="left:{tk_x:.0f}px; top:{tk_top:.0f}px; width:{tk_w:.0f}px; opacity:0"><span class="pv" style="font-size:{ppx:.0f}px">{X.rich(pl_[0]) if ptxt else "&nbsp;"}</span>'
                   f'<div class="cu" style="font-size:{cpx:.0f}px">{body}</div></div>')
    html += tkp
    vt_last = _str(items[-1]["shown"]) or (_fmt(items[-1]["value"], _dec(items[-1]["raw"])) + unit)
    bpx, bl_ = _fit(vt_last, G["w"] if P else G["w"] * 0.7, big_px, 120, 1, 1.0)
    X.used_text.update(vt_last + "0123456789.,")
    bw_ = G["w"] if P else G["w"] * 0.7
    bx_ = G["x0"] if P else G["x1"] - bw_
    bal = "left" if P else "right"
    html.append(f'<div class="dm-big num" style="left:{bx_:.0f}px; top:{big_top:.0f}px; width:{bw_:.0f}px; text-align:{bal}; font-size:{bpx:.0f}px; opacity:0">{X.rich(bl_[0])}</div>')
    if total:
        tpx, tl2 = _fit(total, bw_, tot_px, 36, 2, 1.2)
        html.append(f'<div class="dm-tot" style="left:{bx_:.0f}px; top:{big_top + bpx * 1.02 + 16:.0f}px; width:{bw_:.0f}px; text-align:{bal}; font-size:{tpx:.0f}px; opacity:0">{_lines_html(X, tl2)}</div>')
    _css2(X)
    sv = f"--mark:{mark}; --on-mark:{on_mark}; --mark-card:{mark_card}"
    s, k_ = A.stage(X, cid, t, d, p, f'<div class="f2-body f5-root" style="{sv}">{"".join(html)}</div>')
    if head:
        A.head_in(X, s, t, k_)
    HI = []
    for i in range(n):
        sq = hist[i]
        HI.append([round(v, 1) for v in sq[::2]])         # 30 fps of sim time
    ball_x = xs[0] + 40
    pre = (f'const HI={A.js(HI)}, CAM={A.js(cam)}, n={n}, push={push - t:.3f}, sc={scale:.4f}, sx0={sx0:.1f}, bx={ball_x:.1f};'
           'const WS=qa(".dmw"), DM=WS.map(w=>Array.from(w.querySelectorAll(".dm"))), BA=WS.map(w=>w.querySelector(".dm-ball"));')
    body = (
        'const cf=Math.min(CAM.length-1,Math.max(0,T*30)), ci=Math.floor(cf), cu_=cf-ci, c0=CAM[ci], c1=CAM[Math.min(CAM.length-1,ci+1)];'
        'const cx=c0[0]+(c1[0]-c0[0])*cu_, z=c0[1]+(c1[1]-c0[1])*cu_;'
        'const st=(T-push)/sc;'
        'for(let w=0;w<WS.length;w++){WS[w].style.transform="translate("+(sx0-cx*z).toFixed(1)+"px,"+(WS[w].classList.contains("main")?{yf}:0)+"px) scale("+z.toFixed(4)+")";'
        'for(let i=0;i<n;i++){const h=HI[i]; let a=0; if(st>0){const f=st*30, k=Math.floor(f), u=f-k; const a0=h[Math.min(h.length-1,k)], a1=h[Math.min(h.length-1,k+1)]; a=a0+(a1-a0)*u;} DM[w][i].style.transform="rotate("+a.toFixed(2)+"deg)";}'
        'const bt=T-(push-.55); let bxx=-bx-300, br=-360; if(bt>0&&bt<.55){const u=bt/.55; bxx=(-bx-300)*(1-u*u); br=-360*(1-u);} else if(bt>=.55){const v=bt-.55; bxx=-30*(1-Math.exp(-5*v)); br=-40*(1-Math.exp(-5*v));}'
        'BA[w].style.transform="translateX("+bxx.toFixed(1)+"px) rotate("+br.toFixed(1)+"deg)";}'
    ).replace("{yf}", f"{yf:.1f}")
    _drive(X, s, t, d, pre, body)
    hits = [push + starts[i] * scale for i in range(n)]
    for i in range(n):
        a_ = max(t + 0.05, hits[i] - 0.1)
        X.tw(f'tl.fromTo("{s} .tk{i}", {{opacity:0, y:22}}, {{opacity:1, y:0, duration:0.25, ease:"power2.out", immediateRender:false}}, {a_:.3f});')
        if i + 1 < n:
            X.tw(f'tl.to("{s} .tk{i}", {{opacity:0, y:-18, duration:0.18}}, {max(t + 0.1, hits[i + 1] - 0.12):.3f});')
        if i > 0:
            X.sfx(hits[i], "click" if i % 2 else "click_2", 0.45, at="hit")
    X.sfx(push, "tick", 0.4, at="hit")
    A.shake(X, f"{s} .f2-wrap", cue, amp=16, n=6)
    A.hold_push(X, f"{s} .f2-body", cue + 0.6, t + d, 1.05, "50% 70%")
    X.sfx(cue, "slam", 0.55, at="hit")
    X.tw(f'tl.fromTo("{s} .dm-big", {{opacity:0, y:40, scale:0.7}}, {{opacity:1, y:0, scale:1, duration:0.45, ease:"back.out(2.2)", transformOrigin:"{"0%" if P else "100%"} 80%", immediateRender:false}}, {cue + 0.12:.3f});')
    if total:
        X.tw(f'tl.fromTo("{s} .dm-tot", {{opacity:0, y:16}}, {{opacity:1, y:0, duration:0.4, immediateRender:false}}, {cue + 0.45:.3f});')
    X.tw(f'tl.fromTo("{s} .tk{n - 1} .cu b", {{scale:1}}, {{keyframes:[{{scale:1.15, duration:0.1}}, {{scale:1, duration:0.4, ease:"back.out(3)"}}], immediateRender:false}}, {cue:.3f});')
    X.tw(f'tl.set("{s} .tk{n - 1} .cu b", {{display:"inline-block"}}, {t:.3f});')


FX = {"shatter_swap": shatter_swap, "coin_pile": coin_pile, "balance_scale": balance_scale, "paper_fold": paper_fold,
      "rope_pull": rope_pull, "domino_cost": domino_cost}
