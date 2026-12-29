"""fx7 science (科普图解): six diagram effects whose geometry is the relation they explain. Every curve, position and
speed is computed from the real equation at build time (Python) or as a closed-form function of time in the page, so
any frame renders on its own and the picture is never a hand-drawn approximation. Diagrams accumulate: what has been
drawn stays and updates in place.

sequence_lanes     actors as lifelines; each message draws across as an arrow with a travelling packet, the receiver's
                   activation bar grows, earlier arrows dim; a round-trip counter counts the replies; the last reply
                   comes home to the first actor in the accent
loop_flow          a flow chart with a loop: a cursor token runs the path at constant speed, pauses at nodes (each lights
                   and can show the value it computes), takes the "no" branch back on its own return lane, the round
                   counter steps, then passes and the end node fills with the result
gravity_lens       a background grid seen through a point mass: every grid point is drawn where the point-lens equation
                   β = θ − θE²/θ puts its images, so lines bend round the mass, brighten with the magnification and a
                   source right behind it becomes an Einstein ring (mode "pull": a 1/r² inward pull instead)
wave_interference  point sources start one after another; the field is the real superposition Σ aᵢ·sin(k·rᵢ − ωt) with
                   fronts moving at v = λ/T, exposure turns it into the time-averaged pattern; the bright lines are
                   the hyperbolas |r₁ − r₂| = mλ (drawn and counted)
paper_puppet       a paper-cut figure on rivet pivots acts the analogy on twos (12 poses/s): anticipation → action →
                   reaction, the arm reaches by inverse kinematics; with the magnet prop the paperclips jump when the
                   force law F ∝ 1/x⁷ beats friction (simulated at build time)
voxel_resolve      cubes fly in on staggered arcs into a coarse voxel model of a solid, split 1 → 8 twice with a visible
                   gap, then a light sweep turns the staircase into the smooth solid; the readout is the true filled
                   share of the bounding box at each resolution, converging to the exact one (sphere π/6 …)

Colours and fonts come only from the style tokens; 16:9 and 9:16 are composed separately (other aspects reuse them).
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
.s7-root { position:absolute; inset:0; overflow:hidden; }
.s7-root svg.s7-svg, .s7-root canvas.s7-cv { position:absolute; left:0; top:0; overflow:visible; pointer-events:none; }
.s7-root .s7-t { position:absolute; font-family:var(--f-display); font-weight:900; line-height:1.15; color:var(--fg); }
.s7-root .s7-t .sl, .s7-root .sl { display:block; white-space:nowrap; }
.s7-root .s7-l { position:absolute; font-family:var(--f-body); font-weight:800; line-height:1.2; white-space:nowrap; color:var(--fg); }
.s7-root .s7-n { position:absolute; font-family:var(--f-num, var(--f-display)); font-weight:900; line-height:1; white-space:nowrap;
  font-variant-numeric:tabular-nums; letter-spacing:-.02em; color:var(--mark); }
.s7-root .s7-n .u { font-family:var(--f-display); letter-spacing:0; }
.s7-root .s7-vl { position:absolute; font-family:var(--f-body); font-weight:800; line-height:1.2; color:var(--muted); }
.s7-root .s7-pocket { position:absolute; pointer-events:none; }
.s7-root .s7-fl { position:absolute; left:0; top:0; opacity:0; white-space:nowrap; pointer-events:none; font-size:12px; }
"""


# ------------------------------------------------------------------------------------------------ shared helpers
def _css(X, key=None, text=None):
    X.css("fx-s7", CSS)
    if key:
        X.css(key, text)


def _warn(msg):
    print(f"warning: {msg}", file=sys.stderr)


def _err(F, msg):
    raise SystemExit(f"{F}：{msg}")


def _str(v):
    if v is None or v is False:
        return ""
    return str(v).strip()


def _esc(s):
    return str(s).replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")


def _seed(*parts):
    h = hashlib.md5("|".join(str(x) for x in parts).encode("utf-8")).hexdigest()
    return int(h[:8], 16)


def _num(F, p, key, dflt, lo, hi):
    v = p.get(key)
    if v is None or v == "":
        return dflt
    if isinstance(v, bool) or not isinstance(v, (int, float, str)):
        _err(F, f"`{key}` 应该是数字，现在是 {v!r}")
    try:
        f = float(str(v).replace(",", ""))
    except ValueError:
        _err(F, f"`{key}` 应该是数字，现在是 {v!r}")
    if f < lo or f > hi:
        _err(F, f"`{key}` 要在 {lo}–{hi} 之间，现在是 {f:g}")
    return f


def _hex(c):
    m = re.fullmatch(r"#?([0-9a-fA-F]{6})([0-9a-fA-F]{2})?", str(c or "").strip())
    if m:
        return "#" + m.group(1).lower()
    m = re.fullmatch(r"#?([0-9a-fA-F]{3})", str(c or "").strip())
    if m:
        return "#" + "".join(ch * 2 for ch in m.group(1)).lower()
    m = re.match(r"rgba?\(\s*([\d.]+)[ ,]+([\d.]+)[ ,]+([\d.]+)", str(c or ""))
    if m:
        return "#%02x%02x%02x" % tuple(int(float(m.group(i))) for i in (1, 2, 3))
    return None


def _rgb(c):
    h = _hex(c) or "#808080"
    return int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)


def _mix(a, b, w):
    ca = _rgb(a)
    cb = _rgb(b)
    out = []
    for i in range(3):
        out.append(int(round(ca[i] + (cb[i] - ca[i]) * w)))
    return "#%02x%02x%02x" % tuple(out)


def _lum(c):
    vals = []
    for v in _rgb(c):
        v = v / 255.0
        if v <= 0.03928:
            vals.append(v / 12.92)
        else:
            vals.append(((v + 0.055) / 1.055) ** 2.4)
    return 0.2126 * vals[0] + 0.7152 * vals[1] + 0.0722 * vals[2]


def _contrast(a, b):
    la = _lum(a)
    lb = _lum(b)
    if la < lb:
        la, lb = lb, la
    return (la + 0.05) / (lb + 0.05)


def _style(X, p):
    """resolved style colours: bg fg muted accent card card_fg line, mark (accent, or fg when the accent is too
    weak on the ground), dark (bool), on (text on the mark)."""
    pal = A.pal(X, p)
    S = {}
    for key in ("bg", "fg", "muted", "accent", "card", "card-fg", "line"):
        S[key.replace("-", "_")] = _hex(pal.get(key)) or {"bg": "#f0ece3", "fg": "#111111", "muted": "#625d56", "accent": "#e2321f",
                                                          "card": "#fbfaf6", "card-fg": "#111111", "line": "#d3ccbf"}[key]
    S["dark"] = _lum(S["bg"]) < 0.2
    mark = S["accent"]
    if _contrast(mark, S["bg"]) < 2.6:
        mark = S["fg"]
    S["mark"] = mark
    if _contrast(mark, "#ffffff") >= _contrast(mark, "#111111"):
        S["on"] = "#ffffff"
    else:
        S["on"] = "#111111"
    return S


def _fit(text, w, max_px, min_px, lines=1, lh=1.18):
    f = FT.fit_text(A.strip(str(text)), w, max_px * lh * lines + 1, max_px, min_px, lh=lh, max_lines=lines)
    return f.px, f.lines


def _tw(text, px):
    return FT.width(A.strip(str(text))) * px


def _lines(X, lines):
    out = ""
    for ln in lines:
        out += f'<span class="sl">{X.rich(ln)}</span>'
    return out


def _cue(X, p, key, t, dflt):
    return K.U.when(X, p.get(key), t, dflt)


def _fonts_html(texts):
    """hidden spans that make the page load the glyphs of texts drawn later (fonts are subset to the text used)."""
    joined = _esc("".join(sorted(set("".join(str(s) for s in texts if s)))))[:800]
    out = ""
    for fam, wt in (("var(--f-display)", 900), ("var(--f-num, var(--f-display))", 900), ("var(--f-body)", 800)):
        out += f'<span class="s7-fl" aria-hidden="true" data-safe="ignore" style="font-family:{fam}; font-weight:{wt}">{joined or "0123456789"}</span>'
    return out


def _r(v, n=1):
    return round(float(v), n)


PRE = r"""
const cl=(x,a,b)=>Math.max(a,Math.min(b,x)), c01=x=>cl(x,0,1), lerp=(a,b,u)=>a+(b-a)*u;
const ss=(a,b,x)=>{const u=c01((x-a)/(b-a)); return u*u*(3-2*u);};
const eo=u=>1-Math.pow(1-c01(u),3), e5=u=>1-Math.pow(1-c01(u),5), ein=u=>Math.pow(c01(u),2);
const eio=u=>{u=c01(u); return u<.5?4*u*u*u:1-Math.pow(-2*u+2,3)/2;};
const bo=u=>{u=c01(u); const c=1.4; return 1+(c+1)*Math.pow(u-1,3)+c*Math.pow(u-1,2);};
const HS=(i)=>{let x=Math.imul((i|0)^0x9E3779B9,0x85EBCA6B); x^=x>>>13; x=Math.imul(x,0xC2B2AE35); x^=x>>>16; return (x>>>0)/4294967296;};
const rgb=(h)=>{ h=String(h).replace('#',''); if(h.length===3) h=h.split('').map(x=>x+x).join(''); return [parseInt(h.slice(0,2),16),parseInt(h.slice(2,4),16),parseInt(h.slice(4,6),16)]; };
const rgba=(h,a)=>{ const c=rgb(h); return 'rgba('+c[0]+','+c[1]+','+c[2]+','+(+cl(a,0,1)).toFixed(3)+')'; };
const mixc=(a,b,u)=>{ const A_=rgb(a),B_=rgb(b); u=c01(u); return 'rgb('+Math.round(A_[0]+(B_[0]-A_[0])*u)+','+Math.round(A_[1]+(B_[1]-A_[1])*u)+','+Math.round(A_[2]+(B_[2]-A_[2])*u)+')'; };
const op=(e,v)=>{ if(e) e.style.opacity=(+cl(v,0,1)).toFixed(3); };
const fmt=(v,dec)=>{const k=Math.pow(10,dec); return (Math.round(v*k)/k).toLocaleString('en-US',{minimumFractionDigits:dec,maximumFractionDigits:dec});};
const mk=(w,h)=>{ const c=document.createElement('canvas'); c.width=Math.max(1,Math.round(w)); c.height=Math.max(1,Math.round(h)); return c; };
"""


def _driver(X, s, t, d, C, js):
    """one proxy tween over the whole beat; `js` defines draw(T) (T = seconds into the beat). Every frame is a pure
    function of T."""
    code = ("(()=>{const R=document.querySelector(\"" + s + "\"); if(!R) return; const q=c=>R.querySelector(c); const qa=c=>Array.from(R.querySelectorAll(c));"
            + "const C=" + json.dumps(C, ensure_ascii=False, separators=(",", ":")) + ";" + PRE + js +
            f"const PXY={{ph:0}}; try{{draw(0);}}catch(e){{}} tl.fromTo(PXY,{{ph:0}},{{ph:{d:.3f},duration:{d:.3f},ease:\"none\",immediateRender:false,onUpdate:()=>draw(PXY.ph)}},{t:.3f});}})();")
    X.tw(code)


def _stage(X, cid, t, d, p, cls, inner, S):
    _css(X)
    sv = f"--mark:{S['mark']}; --on:{S['on']}"
    body = f'<div class="f2-body s7-root {cls}" style="{sv}">{inner}</div>'
    s, _k = A.stage(X, cid, t, d, p, body)
    return s


def _title(X, text, x, y, w, align="left", lines=2, most=None, least=None):
    """the beat's title: 9:16 ≥ 96 px (84 when long), 16:9 64→48 px → (html, height). `most` / `least`: other sizes, for a crowded page."""
    text = _str(text)
    if not text:
        return "", 0.0
    P = X.portrait
    px, ll = _fit(text, w, most or (100 if P else 64), least or (84 if P else 46), lines, 1.15)
    html = f'<div class="s7-t" style="left:{x:.0f}px; top:{y:.0f}px; width:{w:.0f}px; font-size:{px:.0f}px; text-align:{align}">{_lines(X, ll)}</div>'
    return html, px * 1.15 * len(ll)


def _value_block(X, F, value, label, x, y, w, align="left", side=False, nmax=None, nmin=None):
    """the key value (9:16 ≥ 200 px, 16:9 ≥ 160 px) with its label under it (or beside it when `side`) →
    (html, height, number px). The number sits in .s7-vn > .s7-vv (its text can be rolled by the driver)."""
    value = _str(value)
    if not value:
        return "", 0.0, 0
    P = X.portrait
    nmax = nmax or (260 if P else 210)
    nmin = nmin or (200 if P else 160)
    lmax = 52 if P else 38
    lmin = 48 if P else 34
    em = FT.width(value) * 0.98 + 0.05
    npx = min(nmax, w / max(0.5, em))
    if npx < nmin:
        npx = nmin
        _warn(f"{F}：数值 {value!r} 太长，按 {nmin}px 排会超出 {w:.0f}px 宽，建议缩短")
    X.used_text.update(value + "0123456789.,%-+×/")
    nw = em * npx
    h = npx
    lab = ""
    if side and label and (w - nw - 30) < 230:
        side = False
    if label:
        if side:
            lw = w - nw - 30
            lpx, ll = _fit(label, lw, lmax, lmin, 3, 1.2)
            lh = lpx * 1.2 * len(ll)
            lab = (f'<div class="s7-vl" style="left:{x + nw + 30:.0f}px; top:{y + npx * 0.88 - lh:.0f}px; width:{lw:.0f}px; font-size:{lpx:.0f}px">'
                   f'{_lines(X, ll)}</div>')
        else:
            lpx, ll = _fit(label, w, lmax, lmin, 2, 1.2)
            plain = A.strip(str(label))
            if any("…" in ln for ln in ll) and _tw(plain, lmin) <= w * 1.9:      # one unbreakable phrase: halve it instead of cutting it
                half = (len(plain) + 1) // 2
                lpx, ll = lmin, [plain[:half], plain[half:]]
            lab = (f'<div class="s7-vl" style="left:{x:.0f}px; top:{y + npx + 14:.0f}px; width:{w:.0f}px; font-size:{lpx:.0f}px; text-align:{align}">'
                   f'{_lines(X, ll)}</div>')
            h = npx + 14 + lpx * 1.2 * len(ll)
    html = (f'<div class="s7-vn" style="position:absolute; left:{x:.0f}px; top:{y:.0f}px; width:{w:.0f}px; height:{npx:.0f}px">'
            f'<div class="s7-n" style="left:0; top:0; width:{w:.0f}px; font-size:{npx:.0f}px; text-align:{align}"><span class="s7-vv">{_esc(value)}</span></div></div>'
            + lab)
    return html, h, npx


def _pocket(x, y, w, h, color, alpha=0.86):
    """a soft ground-coloured pocket behind text that sits on a busy field."""
    r, g, b = _rgb(color)
    return (f'<div class="s7-pocket" style="left:{x:.0f}px; top:{y:.0f}px; width:{w:.0f}px; height:{h:.0f}px; '
            f'background:radial-gradient(closest-side, rgba({r},{g},{b},{alpha}) 62%, rgba({r},{g},{b},0) 100%)"></div>')


def _actor_list(F, raw, lo, hi, key):
    if raw is None:
        return None
    if not isinstance(raw, (list, tuple)):
        _err(F, f"`{key}` 要写成列表，如 [\"浏览器\", \"服务器\"]")
    out = []
    for i, a in enumerate(raw):
        if isinstance(a, dict):
            lab = _str(a.get("label") or a.get("name") or a.get("text"))
        else:
            lab = _str(a)
        if not lab:
            _err(F, f"`{key}` 第 {i + 1} 项是空的")
        out.append(lab)
    if len(out) < lo or len(out) > hi:
        _err(F, f"`{key}` 要 {lo}–{hi} 项，现在 {len(out)} 项")
    return out


# ================================================================================================ sequence_lanes
SEQ_CSS = r"""
.s7-root .sl-h { position:absolute; box-sizing:border-box; border-radius:calc(var(--k-r, 14px) * .8); background:var(--card); color:var(--card-fg);
  border:3px solid color-mix(in srgb, var(--fg) 70%, transparent); display:flex; align-items:center; justify-content:center;
  font-family:var(--f-body); font-weight:900; white-space:nowrap; box-shadow:0 10px 26px -14px rgba(0,0,0,.45); }
.s7-root .sl-lb { position:absolute; font-family:var(--f-body); font-weight:800; white-space:nowrap; line-height:1.2; color:var(--fg); text-align:center; }
.s7-root .sl-lb > span { background:color-mix(in srgb, var(--bg) 88%, transparent); padding:0 .18em; border-radius:.2em; }
.s7-root .sl-cam { position:absolute; inset:0; transform-origin:50% 40%; }
"""


def _who(F, v, actors, i):
    if isinstance(v, bool):
        _err(F, f"`messages` 第 {i + 1} 条的 from/to 写法不对：{v!r}")
    if isinstance(v, (int, float)):
        k = int(v)
        if k < 1 or k > len(actors):
            _err(F, f"`messages` 第 {i + 1} 条的角色序号 {k} 超出范围（1–{len(actors)}）")
        return k - 1
    s = _str(v)
    if s in actors:
        return actors.index(s)
    if re.fullmatch(r"\d+", s):
        return _who(F, int(s), actors, i)
    _err(F, f"`messages` 第 {i + 1} 条的角色「{s}」不在 actors 里（有：{'、'.join(actors)}）")


def sequence_lanes(X, cid, t, d, p):
    """时序泳道 Sequence Lanes: 2–5 actors as lifelines (9:16 ≤ 4); messages draw across in order with a travelling
    packet (a short fading dash trail behind it), the receiver's activation bar grows, the label appears mid-arrow,
    earlier arrows dim to 50 %. Replies are dashed; a counter counts the round trips (replies) as they arrive. The
    landing: the last message (or `hl`) turns accent as it arrives — usually the reply coming home to the first actor."""
    F = "sequence_lanes"
    P = X.portrait
    W, H = X.W, X.H
    S = _style(X, p)
    actors = _actor_list(F, p.get("actors"), 2, 5, "actors")
    raw = p.get("messages")
    if not actors or not raw:
        A.need(F, t, p, ["actors（2–5 个角色，如 [\"浏览器\", \"服务器\"]）", "messages（[{\"from\": \"浏览器\", \"to\": \"服务器\", \"label\": \"请求\"}, …]）"])
        actors = actors or ["A", "B"]
        raw = raw or [{"from": 1, "to": 2, "label": "请求"}, {"from": 2, "to": 1, "label": "响应", "reply": True}]
    if P and len(actors) > 4:
        _err(F, f"竖屏最多 4 个角色（横屏最多 5 个），现在 {len(actors)} 个：合并或删掉一个")
    if not isinstance(raw, (list, tuple)):
        _err(F, "`messages` 要写成列表")
    if len(raw) > 8:
        _err(F, f"`messages` 最多 8 条（再多泳道就挤了），现在 {len(raw)} 条")
    msgs = []
    for i, m in enumerate(raw):
        if not isinstance(m, dict):
            _err(F, f"`messages` 第 {i + 1} 条要写成 {{\"from\": …, \"to\": …, \"label\": …}}")
        a = _who(F, m.get("from"), actors, i)
        b = _who(F, m.get("to"), actors, i)
        lab = _str(m.get("label") or m.get("text"))
        msgs.append({"a": a, "b": b, "label": lab, "reply": bool(m.get("reply")), "at": m.get("at")})
    n = len(actors)
    nm = len(msgs)
    # rows: a message an actor sends to itself needs room for its loop before the next one
    slots = [0.0]
    for m in msgs[:-1]:
        slots.append(slots[-1] + (1.6 if m["a"] == m["b"] else 1.0))
    rows = slots[-1] + (0.6 if msgs[-1]["a"] == msgs[-1]["b"] else 0.0)
    hl = int(_num(F, p, "hl", nm, 1, nm)) - 1
    n_rep = sum(1 for m in msgs if m["reply"])
    counter = p.get("counter")
    if counter is None:
        counter = n_rep > 0
    clab = _str(p.get("counter_label")) or "次往返"
    title = _str(p.get("title"))

    # ---- layout
    html = []
    if P:
        top = 285.0
        yb = 1300.0
        hh = 108.0
        head = 104.0
        # every row needs 74 px (a label of 46 px and its arrow); title and count share what is left above
        over = yb - rows * 74.0 - hh - head - 34 - top
        th_html, th = _title(X, title, 60, top, 960)
        ch_html, ch, cpx = ("", 0.0, 0)
        gap_t = 24 if title else 0
        if th + (gap_t + 200 if counter else 0) > over:
            hh = 92.0
            head = 88.0
            over += 32
            th_html, th = _title(X, title, 60, top, 960, most=76, least=64)
        if counter:
            cy0 = top + th + gap_t
            big = max(104.0, min(260.0, over - th - gap_t))
            ch_html, ch, cpx = _value_block(X, F, str(n_rep), clab, 60, cy0, 900, "left", side=True, nmax=big, nmin=min(200.0, big))
            ch += cy0 - top
        band = max(th, ch)
        yh = max(430.0, top + band + 34)
        x0, x1 = 60.0, 1020.0
        ya = yh + hh + head
        lab_px, lab_min = 56, 42
        hpx = 58
        barw = 28.0
    else:
        top = 100.0
        th_html, th = _title(X, title, 110, top, 1340)
        ch_html, ch, cpx = ("", 0.0, 0)
        yh = (top + th + 30) if title else 116.0
        hh = 92.0
        x0, x1 = 80.0, 1830.0
        panel = None
        if counter:                                  # the round-trip tracks stand right of the lanes, the count inside them
            px0 = 1200.0 if n <= 3 else 1290.0
            x1 = px0 - 40
            panel = (px0, yh, 1850.0, 936.0)
        ya = yh + hh + 92
        yb = 940.0
        lab_px, lab_min = 46, 40
        hpx = 46
        barw = 24.0
    html.append(th_html)
    html.append(ch_html)
    lane = (x1 - x0) / n
    ax = [x0 + (i + 0.5) * lane for i in range(n)]
    gap = (yb - ya) / max(1.0, rows) if nm > 1 else 0.0
    gap = min(gap, 190.0 if P else 130.0)
    ys = [ya + slot * gap for slot in slots]
    if nm == 1:
        ys = [(ya + yb) / 2]
    if gap:                                          # a label never reaches up to the arrow above it
        lab_px = min(lab_px, max(lab_min, (gap - 18) / 1.2))
    # 9:16: under the messages every round trip is one big closed loop between its two lifelines (request going down one
    # side, reply coming up the other). 16:9: nested closed tracks right of the lanes, out along the top and back along
    # the bottom. A track fills while its round trip is under way, so the full tracks add up to the count.
    trips = []
    open_ = []
    for k, m in enumerate(msgs):
        if m["a"] == m["b"]:
            continue
        if not m["reply"]:
            open_.append(k)
            if n_rep == 0:
                trips.append((k, k))
            continue
        q0 = k
        for j in reversed(open_):
            if msgs[j]["a"] == m["b"] and msgs[j]["b"] == m["a"]:
                q0 = j
                open_.remove(j)
                break
        trips.append((q0, k))
    nt = len(trips)
    tracks = []
    if not P and panel:
        pitch = min(46.0, 138.0 / max(1, nt))
        lw = pitch * 0.7
        for j in range(nt):
            i_ = pitch * j + lw / 2
            xa, xb, y0_, y1_ = panel[0] + i_, panel[2] - i_, panel[1] + i_, panel[3] - i_
            r_ = max(24.0, 150.0 - i_)
            ym = (y0_ + y1_) / 2
            tracks.append(f"M{xa:.1f},{ym:.1f} L{xa:.1f},{y0_ + r_:.1f} Q{xa:.1f},{y0_:.1f} {xa + r_:.1f},{y0_:.1f} L{xb - r_:.1f},{y0_:.1f} "
                          f"Q{xb:.1f},{y0_:.1f} {xb:.1f},{y0_ + r_:.1f} L{xb:.1f},{y1_ - r_:.1f} Q{xb:.1f},{y1_:.1f} {xb - r_:.1f},{y1_:.1f} "
                          f"L{xa + r_:.1f},{y1_:.1f} Q{xa:.1f},{y1_:.1f} {xa:.1f},{y1_ - r_:.1f} Z")
        inset = pitch * nt + 8
        iw = panel[2] - panel[0] - 2 * inset
        ch_html, ch, cpx = _value_block(X, F, str(n_rep), clab, 0, 0, iw, "center", nmax=250)
        html.append(f'<div style="position:absolute; left:{panel[0] + inset:.0f}px; top:{(panel[1] + panel[3]) / 2 - ch / 2:.0f}px; width:{iw:.0f}px">{ch_html}</div>')
    # headers
    for i, a in enumerate(actors):
        px, ll = _fit(a, lane - 34, hpx, 40 if P else 34, 1)
        wbox = min(lane - 18, _tw(a, px) + (56 if P else 44))
        html.append(f'<div class="sl-h sl-h{i}" style="left:{ax[i] - wbox / 2:.0f}px; top:{yh:.0f}px; width:{wbox:.0f}px; height:{hh:.0f}px; font-size:{px:.0f}px">{X.rich(ll[0] if ll else a)}</div>')
    # messages
    svg = []
    for i in range(n):
        if not P:                                    # tinted lane columns: the ground is never bare
            svg.append(f'<rect x="{x0 + i * lane + 8:.1f}" y="{yh - 14:.1f}" width="{lane - 16:.1f}" height="{H - yh + 60:.1f}" rx="22" fill="{S["fg"]}" fill-opacity="{0.075 if i % 2 == 0 else 0.04}"/>')
        svg.append(f'<line class="sl-tr" x1="{ax[i]:.1f}" y1="{yh + hh:.1f}" x2="{ax[i]:.1f}" y2="{H + 20}" stroke="{S["fg"]}" stroke-opacity=".12" stroke-width="3"/>')
        svg.append(f'<line class="sl-ll sl-ll{i}" x1="{ax[i]:.1f}" y1="{yh + hh:.1f}" x2="{ax[i]:.1f}" y2="{yh + hh:.1f}" stroke="{S["fg"]}" stroke-opacity=".55" stroke-width="3" stroke-dasharray="12 12"/>')
    M = []
    bars = []
    labs = []
    for k, m in enumerate(msgs):
        y = ys[k]
        a, b = m["a"], m["b"]
        hb = barw / 2
        if a == b:                                   # a loop on the actor's own line, its label above it like all others
            way = -1 if a == n - 1 else 1            # the last lane has its room on the left
            xa = ax[a] + way * hb
            loopw = min(lane * 0.36, 120.0)
            lh = max(34.0, gap * 0.5) if gap else 60.0
            pts = [[xa, y], [xa + way * loopw, y], [xa + way * loopw, y + lh], [xa + way * 2, y + lh]]
            room = lane * 0.92 if n > 2 else lane * 0.7
            lpx, ll = _fit(m["label"], room, lab_px, min(lab_min, 40), 1) if m["label"] else (lab_px, [])
            labs.append((xa + way * 4, y - 14 - lpx * 1.2, lpx, ll, "left" if way > 0 else "right"))
        else:
            sgn = 1 if b > a else -1
            xa = ax[a] + sgn * hb
            xb = ax[b] - sgn * hb
            pts = [[xa, y], [xb, y]]
            span = abs(xb - xa)
            lpx, ll = _fit(m["label"], max(200.0, span - 30), lab_px, lab_min, 1) if m["label"] else (lab_px, [])
            labs.append(((xa + xb) / 2, y - 14 - lpx * 1.2, lpx, ll, "center"))
        # activation bar on the receiver: until it next sends, or half a gap
        y_end = y + max(44.0, gap * 0.55 if gap else 70.0)
        for j in range(k + 1, nm):
            if msgs[j]["a"] == b:
                y_end = ys[j] + 6
                break
        bars.append((ax[b] - hb, y - 6, y_end))
        L = 0.0
        for q in range(1, len(pts)):
            L += math.hypot(pts[q][0] - pts[q - 1][0], pts[q][1] - pts[q - 1][1])
        M.append({"pts": [[_r(x), _r(yy)] for x, yy in pts], "len": _r(L), "reply": m["reply"], "recv": b, "y": _r(y)})
    for k, (bx, by1, by2) in enumerate(bars):
        svg.append(f'<rect class="sl-bar sl-bar{k}" x="{bx:.1f}" y="{by1:.1f}" width="{barw:.0f}" height="0" rx="4" fill="{S["card"]}" stroke="{S["fg"]}" stroke-width="3"/>')
        M[k]["bar"] = [_r(by1), _r(by2)]
    for k, m in enumerate(M):
        dash = ' stroke-dasharray="16 11"' if m["reply"] else ""
        svg.append(f'<polyline class="sl-ln sl-ln{k}" points="" fill="none" stroke="{S["fg"]}" stroke-width="{6 if P else 7}" stroke-linecap="round" stroke-linejoin="round"{dash}/>')
        svg.append(f'<polygon class="sl-ah sl-ah{k}" points="0,0 -32,-17 -32,17" fill="{S["fg"]}" opacity="0"/>')
    slots = []
    for m in M:
        ps = " ".join(f"{x:.1f},{yy:.1f}" for x, yy in m["pts"])
        slots.append(f'<polyline points="{ps}" fill="none" stroke="{S["fg"]}" stroke-opacity=".2" stroke-width="4" stroke-dasharray="3 13" stroke-linecap="round"/>')
    svg.insert(0, "".join(slots))
    for k in range(3):
        svg.append(f'<line class="sl-trl sl-trl{k}" x1="0" y1="0" x2="0" y2="0" stroke="{S["mark"]}" stroke-width="{7 - k * 1.5:.1f}" stroke-linecap="round" opacity="0"/>')
    svg.append(f'<circle class="sl-ring" cx="0" cy="0" r="10" fill="none" stroke="{S["mark"]}" stroke-width="4" opacity="0"/>')
    svg.append(f'<circle class="sl-pk" cx="0" cy="0" r="{14 if P else 15}" fill="{S["mark"]}" opacity="0"/>')
    lab_html = []
    for k, (lx, ly, lpx, ll, al) in enumerate(labs):
        if not ll:
            lab_html.append(f'<div class="sl-lb sl-lb{k}" style="display:none"></div>')
            continue
        w = _tw(ll[0], lpx) + 8
        if al == "center":
            left = lx - w / 2
        elif al == "right":
            left = lx - w
        else:
            left = lx
        right_lim = W - 40
        if P and ly + lpx > 960:
            right_lim = 960
        if left + w > right_lim:
            left = right_lim - w
        if left < 40:
            left = 40
        lab_html.append(f'<div class="sl-lb sl-lb{k}" style="left:{left:.0f}px; top:{ly:.0f}px; width:{w:.0f}px; font-size:{lpx:.0f}px; opacity:0"><span>{X.rich(ll[0])}</span></div>')
    if P:
        y_top = 1366.0
        dep = min(150.0, 400.0 / max(1, nt))
        lw = min(40.0, dep * 0.34)
        side = min(lane * 0.42, lw * 1.35 * nt)
        for j, (q0, q1) in enumerate(trips):
            xa, xb = ax[msgs[q0]["a"]], ax[msgs[q0]["b"]]
            off = 0.0
            if nt > 1:
                off = (j / (nt - 1) - 0.5) * side
            sg = 1 if xb > xa else -1
            x_a, x_b = xa - sg * off, xb + sg * off
            yb_ = y_top + 90 + (j + 1) * dep
            r_ = min(70.0, abs(x_b - x_a) / 2.2)
            dd = (f"M{x_a:.1f},{y_top:.1f} L{x_a:.1f},{yb_ - r_:.1f} Q{x_a:.1f},{yb_:.1f} {x_a + sg * r_:.1f},{yb_:.1f} "
                  f"L{x_b - sg * r_:.1f},{yb_:.1f} Q{x_b:.1f},{yb_:.1f} {x_b:.1f},{yb_ - r_:.1f} L{x_b:.1f},{y_top:.1f}")
            tracks.append(dd)
    for dd in tracks:
        svg.append(f'<path d="{dd}" fill="none" stroke="{S["bg"]}" stroke-width="{lw + 12:.0f}"/>'
                   f'<path d="{dd}" fill="none" stroke="{_mix(S["bg"], S["fg"], 0.16)}" stroke-width="{lw:.0f}" stroke-linecap="round"/>'
                   f'<path class="sl-lp" d="{dd}" fill="none" stroke="{S["mark"]}" stroke-width="{lw:.0f}" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1" opacity="0"/>'
                   f'<path class="sl-lf" d="{dd}" fill="none" stroke="{S["on"]}" stroke-opacity=".85" stroke-width="{max(5.0, lw * 0.2):.0f}" stroke-linecap="round" stroke-dasharray="2 46" opacity="0"/>')
    svg_html = f'<svg class="s7-svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + "".join(svg) + "</svg>"
    inner = '<div class="sl-cam">' + svg_html + "".join(html) + "".join(lab_html) + "</div>"
    s = _stage(X, cid, t, d, p, "sl", inner, S)
    _css(X, "fx-s7-seq", SEQ_CSS)

    # ---- timing: each message starts on its cue (its label spoken) or spread; arrival = start + travel
    items = [{"text": m["label"], "at": m["at"]} for m in msgs]
    tcs = A.cues(X, p, items, t, d, start=min(0.3, 0.75 / d), end=0.74, gap=0.42)
    starts = []
    for k in range(nm):
        starts.append(max(0.5, tcs[k] - t))
    starts[0] = -0.12                                   # frame 0 already shows the first message under way
    durs = []
    for m in M:
        durs.append(round(min(0.55, max(0.3, 0.3 + m["len"] / 3200.0)), 3))
    if p.get("at") is not None:
        want = _cue(X, p, "at", t, t + starts[-1] + durs[-1]) - t
        starts[-1] = max(starts[-1], want - durs[-1])
    for k in range(1, nm):
        if starts[k] < starts[k - 1] + durs[k - 1] + 0.12:
            starts[k] = starts[k - 1] + durs[k - 1] + 0.12
    land = starts[-1] + durs[-1]
    if land > d - 0.6:
        sh = land - (d - 0.6)
        _warn(f"{F}：{nm} 条消息在 {d:.1f} 秒里放不下，整体提前 {sh:.2f} 秒（建议每条 ≥ 0.7 秒）")
        for k in range(nm):
            starts[k] = max(-0.12 + k * 0.05, starts[k] - sh)
        land = starts[-1] + durs[-1]
    for k in range(nm):
        M[k]["s"] = round(starts[k], 3)
        M[k]["du"] = durs[k]
    C = {"M": M, "n": n, "P": P, "yl": _r(yh + hh), "H": H, "hl": hl, "fg": S["fg"], "mark": S["mark"], "muted": S["muted"],
         "ax": [_r(x) for x in ax], "counter": bool(counter), "land": round(land, 3), "trips": trips if tracks else []}
    js = r"""
const LL=qa('.sl-ll'), HD=qa('.sl-h'), LN=qa('.sl-ln'), AH=qa('.sl-ah'), BAR=qa('.sl-bar'), LB=qa('.sl-lb'), TRL=qa('.sl-trl');
const LP=qa('.sl-lp'), LF=qa('.sl-lf'); const PK=q('.sl-pk'), RING=q('.sl-ring'), VV=q('.s7-vv'), VN=q('.s7-vn');
const part=(pts,len,u)=>{ let want=len*u, out=[pts[0]]; for(let i=1;i<pts.length;i++){ const a=pts[i-1], b=pts[i], sl=Math.hypot(b[0]-a[0],b[1]-a[1]);
  if(want>=sl){ out.push(b); want-=sl; } else { const f=sl>0?want/sl:0; out.push([a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f]); return {p:out, dir:[(b[0]-a[0])/(sl||1),(b[1]-a[1])/(sl||1)]}; } }
  const a=pts[pts.length-2], b=pts[pts.length-1], sl=Math.hypot(b[0]-a[0],b[1]-a[1])||1; return {p:out, dir:[(b[0]-a[0])/sl,(b[1]-a[1])/sl]}; };
const draw=(T)=>{
  for(let i=0;i<C.n;i++){ const u=0.55+0.45*eo((T-i*0.06)/0.6); if(LL[i]) LL[i].setAttribute('y2',(C.yl+(C.H+20-C.yl)*u).toFixed(1));
    const h=eo((T-i*0.06)/0.4); if(HD[i]){ HD[i].style.opacity=(0.92+0.08*h).toFixed(3); HD[i].style.translate='0 '+((1-h)*-14).toFixed(1)+'px'; } }
  let pkOn=false, cur=-1, reps=0, lastRep=-9;
  for(let k=0;k<C.M.length;k++){ const m=C.M[k], arr=m.s+m.du, u=c01((T-m.s)/m.du);
    if(T<m.s){ LN[k].setAttribute('points',''); AH[k].setAttribute('opacity','0'); op(LB[k],0); BAR[k].setAttribute('height','0'); continue; }
    const pr=part(m.pts,m.len,u); LN[k].setAttribute('points',pr.p.map(v=>v[0].toFixed(1)+','+v[1].toFixed(1)).join(' '));
    const tip=pr.p[pr.p.length-1];
    const nxt=C.M[k+1]; const dim=nxt&&T>=nxt.s&&!(k===C.hl&&T>=arr);
    const isHl=(k===C.hl); const hc=isHl?c01((T-arr)/0.25):0;
    const col=mixc(C.fg,C.mark,hc); LN[k].setAttribute('stroke',col); AH[k].setAttribute('fill',col);
    const dimv=dim?lerp(1,0.5,c01((T-nxt.s)/0.3)):1; LN[k].setAttribute('opacity',dimv.toFixed(3));
    const ang=Math.atan2(pr.dir[1],pr.dir[0])*180/Math.PI; AH[k].setAttribute('transform','translate('+tip[0].toFixed(1)+','+tip[1].toFixed(1)+') rotate('+ang.toFixed(1)+')');
    AH[k].setAttribute('opacity',(u>=0.9?dimv*c01((u-0.9)/0.1):0).toFixed(3));
    const lu=eo((T-(m.s+m.du*0.45))/0.22); if(LB[k]){ LB[k].style.opacity=lu.toFixed(3); LB[k].style.translate='0 '+((1-lu)*10).toFixed(1)+'px';
      LB[k].style.color=dim?C.muted:(isHl&&T>=arr?C.mark:''); }
    const bu=eo((T-arr)/0.35); BAR[k].setAttribute('height',(Math.max(0,(m.bar[1]-m.bar[0])*bu)).toFixed(1)); BAR[k].setAttribute('opacity',(dim?0.7:1).toFixed(2));
    if(u<1){ pkOn=true; PK.setAttribute('cx',tip[0].toFixed(1)); PK.setAttribute('cy',tip[1].toFixed(1));
      for(let j=0;j<3;j++){ const a0=14+j*22, a1=a0+14; const e=TRL[j]; const back=m.len*u; if(back<a0){ e.setAttribute('opacity','0'); continue; }
        e.setAttribute('x1',(tip[0]-pr.dir[0]*a0).toFixed(1)); e.setAttribute('y1',(tip[1]-pr.dir[1]*a0).toFixed(1));
        e.setAttribute('x2',(tip[0]-pr.dir[0]*Math.min(back,a1)).toFixed(1)); e.setAttribute('y2',(tip[1]-pr.dir[1]*Math.min(back,a1)).toFixed(1));
        e.setAttribute('opacity',(0.75*(1-j/3)).toFixed(3)); } }
    if(T>=arr){ cur=k; if(m.reply){ reps++; lastRep=arr; } } }
  op(PK,pkOn?1:0); if(!pkOn) TRL.forEach(e=>e.setAttribute('opacity','0'));
  C.trips.forEach((tp,j)=>{ const a=C.M[tp[0]], b=C.M[tp[1]]; if(!LP[j]) return; let f;
    if(tp[0]===tp[1]) f=c01((T-a.s)/a.du); else { f=T<b.s?0.5*c01((T-a.s)/Math.max(0.1,b.s-a.s)):0.5+0.5*c01((T-b.s)/b.du); }
    LP[j].setAttribute('stroke-dashoffset',(1-f).toFixed(4)); LP[j].setAttribute('opacity',f>0?1:0);
    LF[j].setAttribute('opacity',(f>=1?0.9*c01((T-b.s-b.du)/0.3):0).toFixed(3)); LF[j].setAttribute('stroke-dashoffset',(-T*90).toFixed(1)); });
  if(cur>=0){ const m=C.M[cur], arr=m.s+m.du, f=((T-arr)%1.0)/1.0; const x=C.ax[m.recv], y=m.y;
    RING.setAttribute('cx',x.toFixed(1)); RING.setAttribute('cy',y.toFixed(1)); RING.setAttribute('r',(14+46*eo(f)).toFixed(1)); RING.setAttribute('opacity',(0.55*(1-f)).toFixed(3));
    if(cur===C.hl) RING.setAttribute('stroke',C.mark); } else op(RING,0);
  if(C.counter&&VV){ VV.textContent=String(reps); const k=T-lastRep; const sc=k>=0&&k<0.5?1+0.1*Math.exp(-k*9)*Math.cos(k*16):1; VN.style.scale=sc.toFixed(3); VN.style.transformOrigin=C.P?'0% 80%':'50% 60%'; }
};
"""
    _driver(X, s, t, d, C, js)
    A.hold_push(X, f"{s} .sl-cam", t + land + 0.25, t + d, 1.03, "50% 40%")
    if th_html:
        X.tw(f'tl.fromTo("{s} .s7-t .sl", {{y:20, opacity:0.8}}, {{y:0, opacity:1, duration:0.45, ease:"power3.out", stagger:0.07, immediateRender:true}}, {t + 0.02:.3f});')
    if counter:
        X.tw(f'tl.fromTo("{s} .s7-vl", {{opacity:0.8, y:12}}, {{opacity:1, y:0, duration:0.4, ease:"power3.out", immediateRender:true}}, {t + 0.02:.3f});')
    for k in range(nm):
        X.sfx(t + max(0.0, M[k]["s"]), "click", 0.18)
        if k != hl:
            X.sfx(t + M[k]["s"] + M[k]["du"], "tick", 0.22, at="hit")
    X.sfx(t + M[hl]["s"] + M[hl]["du"], "pop", 0.5, at="hit")


# ================================================================================================ loop_flow
LOOP_CSS = r"""
.s7-root .lf-cam { position:absolute; inset:0; transform-origin:50% 45%; }
.s7-root .lf-tx { position:absolute; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; box-sizing:border-box; }
.s7-root .lf-tx .lb { font-family:var(--f-body); font-weight:900; line-height:1.18; color:var(--card-fg); }
.s7-root .lf-tx .nt { font-family:var(--f-num, var(--f-body)); font-weight:800; line-height:1.2; color:var(--mark); white-space:nowrap; margin-top:.25em; }
.s7-root .lf-tx .vv { font-family:var(--f-num, var(--f-display)); font-weight:900; line-height:1; white-space:nowrap; font-variant-numeric:tabular-nums; color:var(--on); opacity:0; }
.s7-root .lf-tx .vq { position:absolute; left:50%; top:50%; translate:-50% -50%; font-family:var(--f-display); font-weight:900; line-height:1; color:var(--card-fg); opacity:.2; }
.s7-root .lf-br { position:absolute; font-family:var(--f-body); font-weight:900; white-space:nowrap; line-height:1.2; color:var(--muted); }
.s7-root .lf-ct { position:absolute; font-family:var(--f-body); font-weight:900; white-space:nowrap; line-height:1.2; color:var(--fg);
  padding:.12em .5em; border-radius:999px; background:var(--card); border:3px solid color-mix(in srgb, var(--fg) 40%, transparent); }
"""


def _fillet(pts, rad, nseg=8):
    """an orthogonal polyline with rounded corners, sampled → [[x, y]…]."""
    if len(pts) < 3:
        return [list(p) for p in pts]
    out = [list(pts[0])]
    for i in range(1, len(pts) - 1):
        ax_, ay_ = pts[i - 1]
        bx, by = pts[i]
        cx, cy = pts[i + 1]
        l1 = math.hypot(bx - ax_, by - ay_)
        l2 = math.hypot(cx - bx, cy - by)
        r = min(rad, l1 / 2, l2 / 2)
        if r < 1:
            out.append([bx, by])
            continue
        p1 = (bx + (ax_ - bx) / l1 * r, by + (ay_ - by) / l1 * r)
        p2 = (bx + (cx - bx) / l2 * r, by + (cy - by) / l2 * r)
        for k in range(nseg + 1):
            u = k / nseg
            # quadratic bezier p1 → corner → p2 (close to a circular fillet)
            x = (1 - u) ** 2 * p1[0] + 2 * (1 - u) * u * bx + u * u * p2[0]
            y = (1 - u) ** 2 * p1[1] + 2 * (1 - u) * u * by + u * u * p2[1]
            out.append([x, y])
    out.append(list(pts[-1]))
    return out


def _plen(pts):
    L = 0.0
    for i in range(1, len(pts)):
        L += math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])
    return L


def _ctr(b):
    """where the token rests inside a node."""
    if "px" in b:
        return [b["px"], b["py"]]
    return [b["cx"], b["cy"] + b["h"] / 2 - min(30.0, b["h"] * 0.16)]


def loop_flow(X, cid, t, d, p):
    """回环流程 Loop Flow: a flow chart with a loop. A cursor token runs `path` at one constant speed, pausing 0.3 s at
    each node (the node lights; a visit's `note` updates the node's value line in place). At a decision it turns round
    and goes back on its own return lane (offset, never overlapping the forward line), the round counter steps; on the
    last pass it reaches the end node, which fills with the accent, shows `value` and draws a check. The traversed
    route stays traced. 9:16: a column with the return lane on the right; 16:9: a row with the lane underneath."""
    F = "loop_flow"
    P = X.portrait
    W, H = X.W, X.H
    S = _style(X, p)
    raw = p.get("nodes")
    if not raw:
        A.need(F, t, p, ["nodes（3–6 个节点，如 [\"开始\", \"做实验\", \"证据够吗？\", \"通过\"]）"])
        raw = ["开始", "处理", "通过吗？", "完成"]
    if not isinstance(raw, (list, tuple)) or len(raw) < 3 or len(raw) > 6:
        _err(F, "`nodes` 要 3–6 个节点的列表")
    nodes = []
    ids = []
    for i, nd in enumerate(raw):
        if isinstance(nd, dict):
            lab = _str(nd.get("label") or nd.get("text") or nd.get("name"))
            nid = _str(nd.get("id")) or lab
            kind = _str(nd.get("kind"))
            note = _str(nd.get("note"))
        else:
            lab = _str(nd)
            nid = lab
            kind = ""
            note = ""
        if not lab:
            _err(F, f"`nodes` 第 {i + 1} 个缺 label")
        if nid in ids:
            _err(F, f"`nodes` 里 id「{nid}」重复了")
        if not kind:
            if i == 0:
                kind = "start"
            elif i == len(raw) - 1:
                kind = "end"
            elif lab.endswith("?") or lab.endswith("？"):
                kind = "decision"
            else:
                kind = "step"
        if kind not in ("start", "step", "decision", "end"):
            _err(F, f"`nodes` 第 {i + 1} 个的 kind 只能是 start / step / decision / end，现在是 {kind!r}")
        ids.append(nid)
        nodes.append({"id": nid, "label": lab, "kind": kind, "note": note})
    n = len(nodes)

    def idx(v, where):
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            k = int(v) - 1
            if 0 <= k < n:
                return k
        s_ = _str(v)
        if s_ in ids:
            return ids.index(s_)
        _err(F, f"{where}：节点「{v}」不在 nodes 里（有：{'、'.join(ids)}）")

    # ---- edges
    edges = {}
    for i in range(n - 1):
        lab = "是" if nodes[i]["kind"] == "decision" else ""
        edges[(i, i + 1)] = {"label": lab, "lane": False}
    for k, e in enumerate(p.get("edges") or []):
        if not isinstance(e, dict):
            _err(F, f"`edges` 第 {k + 1} 条要写成 {{\"from\": …, \"to\": …}}")
        a = idx(e.get("from"), f"`edges` 第 {k + 1} 条")
        b = idx(e.get("to"), f"`edges` 第 {k + 1} 条")
        if a == b:
            _err(F, f"`edges` 第 {k + 1} 条首尾是同一个节点")
        lane = (b != a + 1) or (_str(e.get("lane")) in ("return", "back", "lane"))
        dl = "否" if (nodes[a]["kind"] == "decision" and b < a) else ("是" if nodes[a]["kind"] == "decision" else "")
        edges[(a, b)] = {"label": _str(e.get("label")) or dl, "lane": lane}
    decs = [i for i in range(n) if nodes[i]["kind"] == "decision"]
    # ---- path
    praw = p.get("path")
    visits = []
    if praw:
        if not isinstance(praw, (list, tuple)) or len(praw) < 2:
            _err(F, "`path` 要写成至少 2 个节点的列表，如 [\"开始\", \"做实验\", \"证据够吗？\", \"做实验\", …]")
        for k, v in enumerate(praw):
            if isinstance(v, dict):
                visits.append({"i": idx(v.get("to") or v.get("node") or v.get("id"), f"`path` 第 {k + 1} 步"), "note": _str(v.get("note"))})
            else:
                visits.append({"i": idx(v, f"`path` 第 {k + 1} 步"), "note": ""})
    else:
        back = [(a, b) for (a, b), e in edges.items() if b < a]
        if not back and decs:
            dd = decs[0]
            edges[(dd, max(0, dd - 1))] = {"label": "否", "lane": True}
            back = [(dd, max(0, dd - 1))]
        seq = list(range(n))
        if back:
            a, b = back[0]
            seq = list(range(0, a + 1)) + list(range(b, n))
        visits = [{"i": i, "note": ""} for i in seq]
    for k in range(1, len(visits)):
        a = visits[k - 1]["i"]
        b = visits[k]["i"]
        if a == b:
            _err(F, f"`path` 第 {k} 步和第 {k + 1} 步是同一个节点")
        if (a, b) not in edges:
            dl = "否" if (nodes[a]["kind"] == "decision" and b < a) else ""
            edges[(a, b)] = {"label": dl, "lane": True}
    lanes = [key for key, e in edges.items() if e["lane"]]
    if len(lanes) > 3:
        _err(F, f"回环 / 跳转的边最多 3 条（现在 {len(lanes)} 条），多了泳道会挤在一起")
    lane_no = {}
    for k, key in enumerate(sorted(lanes, key=lambda kk: -abs(kk[0] - kk[1]))):
        lane_no[key] = k
    has_note = set()
    for v in visits:
        if v["note"]:
            has_note.add(v["i"])
    for i in range(n):
        if nodes[i]["note"]:
            has_note.add(i)
    value = _str(p.get("value"))
    vlabel = _str(p.get("value_label"))
    cursor = A.choice(F, p, "cursor", ["triangle", "circle"], "triangle")
    title = _str(p.get("title"))

    # ---- layout: node boxes {cx, cy, w, h}
    html = []
    box = []
    if P:
        th_html, th = _title(X, title, 60, 285, 960)
        y0 = (285 + th + 50) if title else 300.0
        y1 = 1056.0            # the end node is a panel from here past the bottom edge
        cx = 370.0
        hs = []
        ws = []
        for i, nd in enumerate(nodes):
            k = nd["kind"]
            if k == "decision":
                h, w = 184.0, 600.0
            elif k == "end":
                h, w = 0.0, 960.0
            elif k == "start":
                h, w = 104.0, 600.0
            else:
                h, w = 124.0, 600.0
            if i in has_note and k != "end":
                h += 66.0
            hs.append(h)
            ws.append(w)
        free = (y1 - 20 - y0) - sum(hs)
        gap = free / (n - 1)
        if gap < 44:
            sc = ((y1 - 20 - y0) - 44 * (n - 1)) / sum(hs)
            if sc < 0.34:
                _err(F, "竖屏放不下这么多节点：减少节点、去掉标题或少写 note")
            hs = [h * sc for h in hs]
            gap = 44.0
        gap = min(gap, 150.0)
        tot = sum(hs) + gap * (n - 1)
        y = y0 + max(0.0, (y1 - 20 - y0) - tot)
        for i in range(n):
            box.append({"cx": cx, "cy": y + hs[i] / 2, "w": ws[i], "h": hs[i]})
            y += hs[i] + gap
        pan = H + 60 - y1
        box[n - 1] = {"cx": 540.0, "cy": y1 + pan / 2, "w": 960.0, "h": pan, "px": cx, "py": y1 + 70}
        lane_pos = [920.0, 970.0, 1016.0]
        lab_px, lab_min, note_px = 52, 44, 48
        br_px = 48
    else:
        th_html, th = _title(X, title, 110, 100, 1700)
        cy = 470.0 if not title else max(470.0, 100 + th + 44 + 220)
        x0, x1 = 80.0, 1840.0
        ws = []
        hs = []
        for i, nd in enumerate(nodes):
            k = nd["kind"]
            if k == "decision":
                w, h = 400.0, 400.0
            elif k == "end":
                w, h = (440.0 if value else 320.0), (440.0 if value else 260.0)
            elif k == "start":
                w, h = 330.0, 240.0
            else:
                w, h = 340.0, 300.0
            if i in has_note and k != "end":
                h += 70.0
                w += 30.0
            ws.append(w)
            hs.append(h)
        free = (x1 - x0) - sum(ws)
        gap = free / (n - 1)
        if gap < 56:
            sc = ((x1 - x0) - 56 * (n - 1)) / sum(ws)
            if sc < 0.5:
                _err(F, "横屏放不下这么多节点：减少节点或少写 note")
            ws = [w * sc for w in ws]
            gap = 56.0
        gap = min(gap, 220.0)
        tot = sum(ws) + gap * (n - 1)
        x = x0 + ((x1 - x0) - tot) / 2
        for i in range(n):
            box.append({"cx": x + ws[i] / 2, "cy": cy, "w": ws[i], "h": hs[i]})
            x += ws[i] + gap
        lane0 = cy + max(hs) / 2 + 90
        lane_pos = [lane0, lane0 + 58, lane0 + 116]
        lab_px, lab_min, note_px = 40, 34, 36
        br_px = 36
    html.append(th_html)

    def anchor(i, side):
        b = box[i]
        if side == "in":
            return (b.get("px", b["cx"]), b["cy"] - b["h"] / 2) if P else (b["cx"] - b["w"] / 2, b["cy"])
        if side == "out":
            return (b["cx"], b["cy"] + b["h"] / 2) if P else (b["cx"] + b["w"] / 2, b["cy"])
        # the lane side: right (9:16) / bottom (16:9)
        return (b["cx"] + b["w"] / 2, b["cy"]) if P else (b["cx"], b["cy"] + b["h"] / 2)

    routes = {}
    for key, e in edges.items():
        a, b = key
        if not e["lane"]:
            pa = anchor(a, "out")
            pb = anchor(b, "in")
            routes[key] = [list(pa), list(pb)]
        else:
            ln = lane_pos[lane_no[key]]
            pa = anchor(a, "lane")
            pb = anchor(b, "lane")
            if P:
                pts = [pa, (ln, pa[1]), (ln, pb[1]), pb]
                if b == n - 1:                       # into the end panel: straight down through its top edge
                    pts = [pa, (ln, pa[1]), (ln, y1)]
                if a == n - 1:
                    pts = [(ln, y1), (ln, pb[1]), pb]
            else:
                pts = [pa, (pa[0], ln), (pb[0], ln), pb]
            routes[key] = _fillet(pts, 34)
    # ---- svg: dot ground, edges, nodes, trail, cursor
    svg = []
    svg.append(f'<defs><pattern id="lfdots-{cid}" width="48" height="48" patternUnits="userSpaceOnUse"><circle cx="24" cy="24" r="2.6" fill="{S["fg"]}" fill-opacity=".16"/></pattern></defs>')
    svg.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#lfdots-{cid})"/>')
    eb = box[n - 1]
    if not P:
        svg.append(f'<line x1="{eb["cx"] + eb["w"] / 2:.1f}" y1="{eb["cy"]:.1f}" x2="{W + 10}" y2="{eb["cy"]:.1f}" stroke="{S["fg"]}" stroke-opacity=".28" stroke-width="5" stroke-dasharray="4 14" stroke-linecap="round"/>')
    ekeys = list(edges.keys())
    for key in ekeys:
        pts = routes[key]
        ps = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        svg.append(f'<polyline points="{ps}" fill="none" stroke="{S["fg"]}" stroke-opacity="{0.42 if edges[key]["lane"] else 0.55}" stroke-width="{6 if P else 5}" stroke-linecap="round" stroke-linejoin="round"/>')
    # traversed route: one polyline per path step (drawn on as the token passes)
    segs = []
    for k in range(1, len(visits)):
        a = visits[k - 1]["i"]
        b = visits[k]["i"]
        r_ = routes[(a, b)]
        pts = [_ctr(box[a])] + [list(q) for q in r_] + [_ctr(box[b])]
        segs.append({"pts": [[_r(x), _r(y)] for x, y in pts], "len": _r(_plen(pts)), "a": a, "b": b, "lane": edges[(a, b)]["lane"]})
    for k, sg in enumerate(segs):
        ps = " ".join(f"{x:.1f},{y:.1f}" for x, y in sg["pts"])
        svg.append(f'<polyline class="lf-tr lf-tr{k}" points="{ps}" fill="none" stroke="{S["mark"]}" stroke-opacity=".75" stroke-width="{9 if P else 8}" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1"/>')
    for i, nd in enumerate(nodes):
        b = box[i]
        x, y, w, h = b["cx"] - b["w"] / 2, b["cy"] - b["h"] / 2, b["w"], b["h"]
        sw = 4 if P else 3.5
        if nd["kind"] == "decision":
            pts = f'{b["cx"]:.1f},{y:.1f} {x + w:.1f},{b["cy"]:.1f} {b["cx"]:.1f},{y + h:.1f} {x:.1f},{b["cy"]:.1f}'
            svg.append(f'<polygon class="lf-n lf-n{i}" points="{pts}" fill="{S["card"]}" stroke="{S["fg"]}" stroke-width="{sw}" stroke-linejoin="round"/>')
        else:
            rx = h / 2 if nd["kind"] == "start" else 24
            svg.append(f'<rect class="lf-n lf-n{i}" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx:.1f}" fill="{S["card"]}" stroke="{S["fg"]}" stroke-width="{sw + (2 if nd["kind"] == "end" else 0)}"/>')
    # 9:16: inside the end panel one big ring per round, drawn while the token runs that round
    if P:
        nr = 1
        for k in range(1, len(visits)):
            if visits[k]["i"] < visits[k - 1]["i"]:
                nr += 1
        step_r = min(110.0, 340.0 / nr)
        for k in range(nr):
            rr = 430.0 - k * step_r
            dd = f"M{540 - rr:.1f},1976 A{rr:.1f},{rr:.1f} 0 0 1 {540 + rr:.1f},1976"
            svg.append(f'<path d="{dd}" fill="none" stroke="{_mix(S["card"], S["card_fg"], 0.13)}" stroke-width="{step_r * 0.42:.0f}" class="lf-rt"/>')
            svg.append(f'<path class="lf-rg" d="{dd}" fill="none" stroke="{S["mark"]}" stroke-width="{step_r * 0.42:.0f}" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1" opacity="0"/>')
            svg.append(f'<path class="lf-rf" d="{dd}" fill="none" stroke="{S["on"]}" stroke-width="{max(5.0, step_r * 0.08):.0f}" stroke-linecap="round" stroke-dasharray="2 44" opacity="0"/>')
    # check mark on the end node
    ckx = eb["cx"] + eb["w"] / 2 - (66 if P else 44)
    cky = eb["cy"] - eb["h"] / 2 + (66 if P else 44)
    cr = 34 if P else 28
    svg.append(f'<circle class="lf-ckc" cx="{ckx:.1f}" cy="{cky:.1f}" r="{cr}" fill="{S["on"]}" opacity="0"/>')
    svg.append(f'<polyline class="lf-ck" points="{ckx - cr * 0.45:.1f},{cky + cr * 0.02:.1f} {ckx - cr * 0.1:.1f},{cky + cr * 0.36:.1f} {ckx + cr * 0.5:.1f},{cky - cr * 0.34:.1f}" fill="none" stroke="{S["mark"]}" stroke-width="{8 if P else 7}" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1"/>')
    if cursor == "triangle":
        sz = 1.25 if P else 1.0
        svg.append(f'<polygon class="lf-cur" points="{22 * sz:.1f},0 {-14 * sz:.1f},{-16 * sz:.1f} {-8 * sz:.1f},0 {-14 * sz:.1f},{16 * sz:.1f}" fill="{S["mark"]}" stroke="{S["bg"]}" stroke-width="3" stroke-linejoin="round"/>')
    else:
        svg.append(f'<circle class="lf-cur" cx="0" cy="0" r="{17 if P else 14}" fill="{S["mark"]}" stroke="{S["bg"]}" stroke-width="4"/>')
    # node texts
    notes0 = {}
    for i, nd in enumerate(nodes):
        b = box[i]
        tw_ = b["w"] * (0.56 if nd["kind"] == "decision" else 0.86)
        hmax = b["h"] * (0.42 if nd["kind"] == "decision" else (0.84 if i in has_note else 0.6)) - (note_px * 1.3 if (i in has_note and nd["kind"] != "end") else 0)
        if nd["kind"] == "end" and value:
            hmax = b["h"] * 0.3
        if nd["kind"] == "end" and P:
            tw_, hmax = 740.0, 200.0
        lmx = max(28.0, min(lab_px, hmax / 1.18))
        lpx, ll = _fit(nd["label"], tw_, lmx, min(lab_min, lmx), 2 if hmax > lmx * 2.2 else 1, 1.18)
        nt = ""
        if i in has_note and nd["kind"] != "end":
            nt = f'<div class="nt" style="font-size:{note_px}px">{X.rich(nd["note"] or " ")}</div>'
        vv = ""
        if nd["kind"] == "end" and value:
            npx = min(208.0 if P else 200.0, (b["w"] * 0.86) / max(0.5, FT.width(value) * 0.98))
            if npx < (200 if P else 160):
                _warn(f"{F}：value {value!r} 太长，结果字号只有 {npx:.0f}px")
            X.used_text.update(value)
            X.used_text.update("?")
            vv = (f'<div style="position:relative; margin-top:.02em"><div class="vv" style="font-size:{npx:.0f}px">{_esc(value)}</div>'
                  f'<div class="vq" style="font-size:{npx * 0.9:.0f}px">?</div></div>')
        html.append(f'<div class="lf-tx lf-tx{i}" style="left:{b["cx"] - b["w"] / 2:.0f}px; top:{b["cy"] - b["h"] / 2:.0f}px; width:{b["w"]:.0f}px; height:{(296 if (P and nd["kind"] == "end") else b["h"]):.0f}px">'
                    f'<div class="lb" style="font-size:{lpx:.0f}px">{_lines(X, ll)}</div>{nt}{vv}</div>')
        notes0[i] = nd["note"]
    # branch labels (是 / 否) and the round counter on the main return lane
    blabs = []
    for key in ekeys:
        e = edges[key]
        if not e["label"]:
            continue
        a, b = key
        r_ = routes[key]
        if e["lane"]:
            if P:
                bx_, by_ = r_[0][0] + 18, r_[0][1] - br_px * 1.25 - 6
            else:
                bx_, by_ = r_[0][0] + 16, r_[0][1] + 18
        else:
            if P:
                bx_, by_ = r_[0][0] + 22, (r_[0][1] + r_[-1][1]) / 2 - br_px * 0.6
            else:
                bx_, by_ = (r_[0][0] + r_[-1][0]) / 2 - _tw(e["label"], br_px) / 2, r_[0][1] - br_px * 1.25 - 12
        lim = (lane_pos[lane_no[key]] - 16) if (e["lane"] and P) else (W - 40)
        bpx, bl = _fit(e["label"], max(120.0, lim - bx_), br_px, 44 if P else 32, 2, 1.15)
        if e["lane"] and P and len(bl) > 1:
            by_ -= bpx * 1.15 * (len(bl) - 1)
        blabs.append((key, bx_, by_))
        html.append(f'<div class="lf-br lf-br-{a}-{b}" style="left:{bx_:.0f}px; top:{by_:.0f}px; font-size:{bpx:.0f}px">{_lines(X, bl)}</div>')
    back_keys = [key for key in ekeys if edges[key]["lane"] and key[1] < key[0]]
    ct_html = ""
    nrounds = 1
    for k in range(1, len(visits)):
        if (visits[k - 1]["i"], visits[k]["i"]) in back_keys:
            nrounds += 1
    if back_keys:
        mk_ = back_keys[0]
        r_ = routes[mk_]
        ctxt = f"第 {nrounds} 轮"
        cpx = 48 if P else 36
        cw_ = _tw(ctxt, cpx) + cpx * 1.0 + 8
        if P:
            yy = min(r_[-1][1], r_[0][1]) - cpx * 1.3 - 34
            xx = lane_pos[lane_no[mk_]] - cw_ + 30
            lim = 960 if yy + cpx > 960 else 1020
            xx = min(xx, lim - cw_)
        else:
            yy = lane_pos[lane_no[mk_]] + 18
            xx = (r_[0][0] + r_[-1][0]) / 2 - cw_ / 2
        X.used_text.update("第轮 0123456789")
        ct_html = f'<div class="lf-ct" style="left:{xx:.0f}px; top:{yy:.0f}px; font-size:{cpx}px">第 <span class="lf-cn">1</span> 轮</div>'
    svg_html = f'<svg class="s7-svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + "".join(svg[:-1 if True else 0]) + "</svg>"
    cur_svg = f'<svg class="s7-svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + svg[-1] + "</svg>"
    inner = '<div class="lf-cam">' + svg_html + "".join(html) + ct_html + cur_svg + "</div>"
    s = _stage(X, cid, t, d, p, "lf", inner, S)
    _css(X, "fx-s7-loop", LOOP_CSS)

    # ---- timing: one constant speed over the whole path, 0.3 s pause at every intermediate node
    t0 = 0.55
    nv = len(visits)
    pause = 0.3
    Ltot = sum(sg["len"] for sg in segs)
    land = min(d - 0.9, max(d * 0.78, t0 + 1.0))
    if p.get("at") is not None:
        land = min(d - 0.6, max(t0 + 1.0, _cue(X, p, "at", t, t + land) - t))
    move = land - t0 - pause * (nv - 2)
    if move < 0.4 * (nv - 1):
        _warn(f"{F}：这一拍 {d:.1f} 秒走不完 {nv} 步，指针会很快（建议每步 ≥ 0.8 秒）")
        move = max(0.25 * (nv - 1), move)
    speed = Ltot / move
    arr = [t0]
    dep = [t0]
    tt = t0
    for k, sg in enumerate(segs):
        tt += sg["len"] / speed
        arr.append(round(tt, 3))
        if k < len(segs) - 1:
            tt += pause
        dep.append(round(tt, 3))
    land = arr[-1]
    # notes over time per node, rounds over time
    notes = {}
    for i in range(n):
        notes[str(i)] = [[0, notes0[i] or ""]]
    for k, v in enumerate(visits):
        if v["note"]:
            notes[str(v["i"])].append([arr[k], v["note"]])
            X.used_text.update(v["note"])
    rounds = []
    for k in range(1, nv):
        if (visits[k - 1]["i"], visits[k]["i"]) in back_keys:
            rounds.append(arr[k])
    C = {"segs": segs, "arr": arr, "dep": dep, "speed": round(speed, 2), "vis": [v["i"] for v in visits], "n": n, "land": land,
         "fg": S["fg"], "mark": S["mark"], "card": S["card"], "on": S["on"], "bg": S["bg"], "cfg": S["card_fg"], "notes": notes, "rounds": rounds,
         "ends": n - 1, "br": [[f"lf-br-{a}-{b}", a, b] for (key, _x, _y) in blabs for (a, b) in [key]], "P": P}
    js = r"""
const RG=qa('.lf-rg'), RFL=qa('.lf-rf'), RT=qa('.lf-rt');
const ND=qa('.lf-n'), TX=qa('.lf-tx'), TR=qa('.lf-tr'), CUR=q('.lf-cur'), CK=q('.lf-ck'), CKC=q('.lf-ckc'), CN=q('.lf-cn');
const at=(sg,dist)=>{ let rem=dist; const P_=sg.pts; for(let i=1;i<P_.length;i++){ const a=P_[i-1], b=P_[i], l=Math.hypot(b[0]-a[0],b[1]-a[1]);
  if(rem<=l||i===P_.length-1){ const f=l>0?cl(rem/l,0,1):0; return [a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f, Math.atan2(b[1]-a[1],b[0]-a[0])]; } rem-=l; } return [P_[0][0],P_[0][1],0]; };
const endAng=(sg)=>{ const P_=sg.pts; let i=P_.length-1; while(i>0&&Math.hypot(P_[i][0]-P_[i-1][0],P_[i][1]-P_[i-1][1])<1) i--; return Math.atan2(P_[i][1]-P_[i-1][1],P_[i][0]-P_[i-1][0]); };
const startAng=(sg)=>{ const P_=sg.pts; let i=1; while(i<P_.length-1&&Math.hypot(P_[i][0]-P_[i-1][0],P_[i][1]-P_[i-1][1])<1) i++; return Math.atan2(P_[i][1]-P_[i-1][1],P_[i][0]-P_[i-1][0]); };
const angLerp=(a,b,u)=>{ let d_=b-a; while(d_>Math.PI) d_-=2*Math.PI; while(d_<-Math.PI) d_+=2*Math.PI; return a+d_*u; };
const VQ=q('.vq'); const NT=TX.map(e=>e.querySelector('.nt')), VV=q('.lf-tx'+C.ends+' .vv'), ELB=TX[C.ends]?TX[C.ends].querySelector('.lb'):null;
const lastNote={};
const draw=(T)=>{
  // first frame: the whole chart is there; nodes settle in reading order
  ND.forEach((e,i)=>{ const u=eo((T-i*0.07)/0.45); e.style.opacity=(0.9+0.1*u).toFixed(3); });
  // where is the token
  let x=0,y=0,ang=0,node=-1,seg=-1;
  const A_=C.arr, D_=C.dep, S_=C.segs;
  if(T<=D_[0]){ const s0=S_[0]; x=s0.pts[0][0]; y=s0.pts[0][1]; ang=startAng(s0); node=0; }
  else { for(let k=0;k<S_.length;k++){ if(T<A_[k+1]){ const dist=(T-D_[k])*C.speed; const r=at(S_[k],Math.max(0,dist)); x=r[0]; y=r[1]; ang=r[2]; seg=k; break; }
      if(T<D_[k+1]){ const sg=S_[k]; const e_=sg.pts[sg.pts.length-1]; x=e_[0]; y=e_[1]; node=k+1; const nx=S_[k+1];
        ang=nx?angLerp(endAng(sg),startAng(nx),eio((T-A_[k+1])/(D_[k+1]-A_[k+1]))):endAng(sg); break; }
      if(k===S_.length-1){ const e_=S_[k].pts[S_[k].pts.length-1]; x=e_[0]; y=e_[1]; node=k+1; ang=endAng(S_[k]); } } }
  // trail: each step's route drawn on as the token passes
  for(let k=0;k<S_.length;k++){ let f=0; if(T>=A_[k+1]) f=1; else if(T>D_[k]) f=c01((T-D_[k])*C.speed/S_[k].len); TR[k].setAttribute('stroke-dashoffset',(1-f).toFixed(4)); }
  // node lighting
  const lit=new Array(C.n).fill(0);
  for(let k=0;k<C.vis.length;k++){ const i=C.vis[k]; const a=A_[k]-0.06, b=(k<C.vis.length-1?D_[k]:A_[k]+9)+0.2; if(T>=a&&T<=b){ lit[i]=Math.max(lit[i], c01((T-a)/0.12)*(1-c01((T-b+0.2)/0.3))); } }
  for(let i=0;i<C.n;i++){ const e=ND[i]; if(!e) continue; const L=lit[i];
    if(i===C.ends&&T>=C.land){ const u=eo((T-C.land)/0.3); e.setAttribute('fill',mixc(C.card,C.mark,u)); e.setAttribute('stroke',C.mark); }
    else { e.setAttribute('fill',mixc(C.card,C.mark,0.16*L)); e.setAttribute('stroke',mixc(C.fg,C.mark,L)); } }
  // rounds as rings: ring k fills over round k and takes the panel's text colour when the panel fills
  if(RG.length){ const edge=[D_[0]].concat(C.rounds,[C.land]); const u=eo((T-C.land)/0.3);
    RG.forEach((e,k)=>{ const f=c01((T-edge[k])/((edge[k+1]-edge[k])||1)); e.setAttribute('stroke-dashoffset',(1-f).toFixed(4)); e.setAttribute('opacity',f>0?1:0); e.setAttribute('stroke',mixc(C.mark,C.on,u*0.86));
      RFL[k].setAttribute('opacity',(f>=1?0.8:0)); RFL[k].setAttribute('stroke',mixc(C.on,C.mark,u)); RFL[k].setAttribute('stroke-dashoffset',(-T*70*(k%2?-1:1)).toFixed(1)); RT[k].setAttribute('opacity',(1-u).toFixed(3)); }); }
  // notes update in place
  for(const key in C.notes){ const L_=C.notes[key]; let cur=L_[0]; for(const it of L_) if(T>=it[0]) cur=it; const e=NT[+key]; if(!e) continue;
    if(lastNote[key]!==cur[1]){ e.textContent=cur[1]||' '; lastNote[key]=cur[1]; }
    const u=eo((T-cur[0])/0.25); e.style.translate='0 '+(cur[0]>0?(1-u)*14:0).toFixed(1)+'px'; e.style.opacity=(cur[0]>0?0.4+0.6*u:1).toFixed(3); }
  // branch labels light while their branch is taken
  C.br.forEach(b=>{ const e=q('.'+b[0]); if(!e) return; let L=0; for(let k=0;k<S_.length;k++){ if(S_[k].a===b[1]&&S_[k].b===b[2]){ if(T>=D_[k]-0.05&&T<=A_[k+1]+0.3) L=1; } } e.style.color=L?C.mark:''; e.style.scale=(L?1.08:1).toFixed(3); });
  // rounds
  if(CN){ let r=1, last=-9; for(const tr of C.rounds) if(T>=tr){ r++; last=tr; } CN.textContent=String(r); const k=T-last; const pe=CN.parentElement; pe.style.scale=(k>=0&&k<0.5?1+0.12*Math.exp(-k*8):1).toFixed(3); pe.style.borderColor=k>=0&&k<0.6?C.mark:''; }
  // cursor
  const into=T>=C.land?eo((T-C.land)/0.25):0;
  CUR.setAttribute('transform','translate('+x.toFixed(1)+','+y.toFixed(1)+') rotate('+(ang*180/Math.PI).toFixed(1)+') scale('+(1-into*0.9).toFixed(3)+')');
  op(CUR,1-into);
  if(VQ) VQ.style.opacity=(0.2*(1-c01((T-C.land)/0.12))).toFixed(3);
  // landing: end node fills, its texts turn to the on-colour, value appears, check draws
  if(T>=C.land){ const u=eo((T-C.land)/0.3); if(ELB) ELB.style.color=mixc(C.cfg,C.on,u); if(VV){ VV.style.opacity=u.toFixed(3); VV.style.scale=(0.94+0.06*u).toFixed(3); }
    CKC.setAttribute('opacity',eo((T-C.land-0.12)/0.2).toFixed(3)); CK.setAttribute('stroke-dashoffset',(1-eo((T-C.land-0.18)/0.3)).toFixed(4)); }
  else { if(ELB) ELB.style.color=''; if(VV) VV.style.opacity='0'; CKC.setAttribute('opacity','0'); CK.setAttribute('stroke-dashoffset','1'); }
};
"""
    _driver(X, s, t, d, C, js)
    A.hold_push(X, f"{s} .lf-cam", t + land + 0.5, t + d, 1.03, "50% 50%")
    if th_html:
        X.tw(f'tl.fromTo("{s} .s7-t .sl", {{y:20, opacity:0.8}}, {{y:0, opacity:1, duration:0.45, ease:"power3.out", stagger:0.07, immediateRender:true}}, {t + 0.02:.3f});')
    for k in range(1, nv):
        X.sfx(t + arr[k], "tick", 0.2, at="hit")
    for tr in rounds:
        X.sfx(t + tr, "click", 0.3, at="hit")
    X.sfx(t + land, "pop", 0.5, at="hit")
    X.sfx(t + land + 0.25, "bell", 0.25, at="hit")


# ================================================================================================ gravity_lens
def _amount(v):
    """"1.75″" → (1.75, "", "″", 2); "约 6" → (6, "约 ", "", 0); None when there is no number."""
    s = _str(v)
    m = re.search(r"[-+]?\d[\d,]*(?:\.(\d+))?", s)
    if not m:
        return None
    num = float(m.group(0).replace(",", ""))
    dec = len(m.group(1)) if m.group(1) else 0
    return num, s[:m.start()], s[m.end():], dec


LENS_CSS = r"""
.s7-root .gl-mass { position:absolute; border-radius:50%; display:flex; align-items:center; justify-content:center; text-align:center;
  font-family:var(--f-body); font-weight:900; color:var(--on); white-space:nowrap; line-height:1.1; }
.s7-root .gl-chip { position:absolute; left:0; top:0; font-family:var(--f-body); font-weight:800; white-space:nowrap; line-height:1.2; color:var(--fg);
  padding:.08em .4em; border-radius:.35em; background:color-mix(in srgb, var(--bg) 82%, transparent); }
.s7-root .gl-dot { position:absolute; left:0; top:0; border-radius:50%; background:var(--fg); }
"""


def gravity_lens(X, cid, t, d, p):
    """引力透镜 Gravity Lens: a background grid (and optional satellites / a source right behind) is drawn through a point
    mass with the point-lens equation β = θ − θE²/θ: every background point at β appears at θ± = β(1 ± √(1 + 4θE²/β²))/2,
    so grid lines bend round the mass, brighten with the magnification μ± = (u² + 2)/(2u√(u² + 4)) ± ½ (u = β/θE) and
    thin slightly; a source behind the mass becomes arcs and then the Einstein ring at radius θE. The mass appears
    (0.4 s, from 0.96), θE grows (0.8 s); the background keeps drifting slowly so the lensed lines keep flowing.
    mode "pull" replaces the optics by a pull toward the mass of k/r² (a metaphor, not light)."""
    F = "gravity_lens"
    P = X.portrait
    W, H = X.W, X.H
    S = _style(X, p)
    mass = p.get("mass")
    if isinstance(mass, dict):
        mass = mass.get("label") or mass.get("text")
    mass = _str(mass)
    if not mass:
        A.need(F, t, p, ["mass（中间那个大质量的名字，如 \"太阳\"）"])
        mass = "M"
    mode = A.choice(F, p, "mode", ["lens", "pull"], "lens")
    grid = A.choice(F, p, "grid", ["lines", "dots"], "lines")
    strength = _num(F, p, "strength", 0.2 if P else 0.17, 0.05, 0.35)
    value = _str(p.get("value"))
    vlabel = _str(p.get("value_label"))
    title = _str(p.get("title"))
    sats = []
    for k, it in enumerate(p.get("satellites") or []):
        if isinstance(it, str):
            it = {"label": it}
        if not isinstance(it, dict) or not _str(it.get("label")):
            _err(F, f"`satellites` 第 {k + 1} 项要写成 {{\"label\": \"…\", \"x\": 0.3, \"y\": 0.4}}")
        sats.append(it)
    if len(sats) > 4:
        _err(F, f"`satellites` 最多 4 个，现在 {len(sats)} 个")
    src = p.get("source")
    if isinstance(src, str):
        src = {"label": src}
    if src is not None and not isinstance(src, dict):
        _err(F, "`source` 要写成 \"背景星系\" 或 {\"label\": \"背景星系\", \"offset\": 0.15}")
    if src is not None and mode == "pull":
        _warn(f"{F}：mode pull 不画背景光源，`source` 不用")
        src = None

    # ---- layout
    html = []
    te = strength * min(W, H)
    if P:
        cx, cy = 540.0, 940.0
        th_html, th = _title(X, title, 60, 285, 960)
        vy = 285 + th + (20 if title else 0)
        vh_html, vh, vpx = _value_block(X, F, value, vlabel, 60, vy, 960, "left")
        top_h = vy + vh - 285
        if top_h > 0:
            html.append(_pocket(-120, 140, 1320, top_h + 170, S["bg"], 0.9))
        lab_px = 48
    else:
        cx, cy = 1290.0, 540.0
        tw_ = 640.0
        th_html, th = _title(X, title, 110, 0, tw_)
        vh_html, vh, vpx = _value_block(X, F, value, vlabel, 110, 0, tw_, "left")
        tot = th + (30 if title and value else 0) + vh
        y0 = max(110.0, 520 - tot / 2)
        th_html, th = _title(X, title, 110, y0, tw_)
        vh_html, vh, vpx = _value_block(X, F, value, vlabel, 110, y0 + th + (30 if title else 0), tw_, "left")
        if tot > 0:
            html.append(_pocket(-60, y0 - 90, tw_ + 260, tot + 180, S["bg"], 0.9))
        lab_px = 36
    html.append(th_html)
    html.append(vh_html)
    rm = max(52.0, te * 0.36)
    mpx, ml = _fit(mass, rm * 1.45, 52 if P else 40, 30, 1, 1.1)
    m_out = ""
    if mpx < (40 if P else 32) or _tw(mass, mpx) > rm * 1.5:
        opx, ol = _fit(mass, 600 if P else 500, 48 if P else 36, 44 if P else 34, 1)
        ow = _tw(ol[0], opx) + opx * 0.8
        m_out = (f'<div class="gl-chip gl-mo" style="left:0; top:0; translate:{cx - ow / 2:.0f}px {cy + rm + 18:.0f}px; font-size:{opx:.0f}px">{X.rich(ol[0])}</div>')
        ml = []
    # satellites: background positions (0–1 of the frame), default spread around the mass
    sat_c = []
    dflt = [(-1.7, -0.9), (1.8, 0.7), (-1.4, 1.5), (1.5, -1.6)]
    if P:
        dflt = [(-1.45, -0.42), (1.35, 0.72), (-1.15, 1.15), (1.5, 0.12)]
    for k, it in enumerate(sats):
        if it.get("x") is not None and it.get("y") is not None:
            bx = float(it["x"]) * W
            by = float(it["y"]) * H
        else:
            bx = cx + dflt[k][0] * te
            by = cy + dflt[k][1] * te
        sat_c.append([_r(bx), _r(by), 1 if bx < cx else -1])
        X.used_text.update(_str(it["label"]))
    chip = []
    for k, it in enumerate(sats):
        chip.append(f'<i class="gl-dot gl-d{k}" style="width:{16 if P else 13}px; height:{16 if P else 13}px; margin:-{8 if P else 6.5}px 0 0 -{8 if P else 6.5}px"></i>'
                    f'<div class="gl-chip gl-c{k}" style="font-size:{lab_px}px">{X.rich(_str(it["label"]))}</div>')
    src_c = None
    if src is not None:
        off = float(src.get("offset", 0.12) or 0.12)
        if off < 0 or off > 1.5:
            _err(F, "`source.offset` 要在 0–1.5 之间（单位：爱因斯坦半径）")
        ang = math.radians(-35)
        src_c = [_r(off * te * math.cos(ang), 2), _r(off * te * math.sin(ang), 2), _r(te * 0.2, 2)]
        slab = _str(src.get("label"))
        if slab:
            X.used_text.update(slab)
            chip.append(f'<div class="gl-chip gl-src" style="font-size:{lab_px}px">{X.rich(slab)}</div>')
    svg = (f'<svg class="s7-svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
           + "".join(f'<line class="gl-ld gl-ld{k}" x1="0" y1="0" x2="0" y2="0" stroke="{S["fg"]}" stroke-width="3" stroke-opacity=".7"/>' for k in range(len(sats)))
           + (f'<line class="gl-lds" x1="0" y1="0" x2="0" y2="0" stroke="{S["mark"]}" stroke-width="3"/>' if src_c and _str(src.get("label")) else "")
           + "</svg>")
    grad = f"radial-gradient(circle at 36% 32%, {_mix(S['mark'], '#ffffff', 0.35)} 0%, {S['mark']} 55%, {_mix(S['mark'], '#000000', 0.35)} 100%)"
    mass_html = (f'<div class="gl-mass" style="left:{cx - rm:.0f}px; top:{cy - rm:.0f}px; width:{2 * rm:.0f}px; height:{2 * rm:.0f}px; font-size:{mpx:.0f}px; '
                 f'background:{grad}; box-shadow:0 0 {rm * 0.9:.0f}px {rm * 0.2:.0f}px {_mix(S["mark"], S["bg"], 0.4)}">{_lines(X, ml)}</div>' + m_out)
    inner = (f'<canvas class="s7-cv gl-cv" width="{W}" height="{H}"></canvas>' + svg + mass_html + "".join(chip) + "".join(html))
    s = _stage(X, cid, t, d, p, "gl", inner, S)
    _css(X, "fx-s7-lens", LENS_CSS)

    # ---- timing
    land = min(d - 0.6, max(1.55, d * 0.42))
    if p.get("at") is not None:
        land = min(d - 0.6, max(1.3, _cue(X, p, "at", t, t + land) - t))
    tm = land - 1.2
    amt = _amount(value) if value else None
    rng = random.Random(_seed(F, cid, mass))
    stars = []
    for _k in range(230 if P else 210):              # background stars: they are lensed like every other point
        stars.append([_r(rng.uniform(-0.1, 1.1) * W), _r(rng.uniform(-0.1, 1.1) * H), round(1.2 + 3.6 * rng.random() ** 3, 2), round(rng.uniform(0.3, 0.95), 2)])
    C = {"W": W, "H": H, "cx": cx, "cy": cy, "te": _r(te), "rm": _r(rm), "tm": round(tm, 3), "land": round(land, 3), "mode": mode,
         "grid": grid, "g": 72 if P else 70, "fg": S["fg"], "mark": S["mark"], "bg": S["bg"], "dark": S["dark"], "sats": sat_c, "src": src_c,
         "amt": list(amt) if amt else None, "P": P, "tb": round(285 + top_h) if P else 0, "stars": stars}      # tb: the lower edge of the text on top
    js = r"""
const cv=q('.gl-cv'), g=cv.getContext('2d'); const MS=q('.gl-mass'), VV=q('.s7-vv');
const DOTS=qa('.gl-dot'), CHIPS=qa('.gl-chip:not(.gl-src):not(.gl-mo)'), LDS=qa('.gl-ld'), SRC=q('.gl-src'), LDSRC=q('.gl-lds');
const fc=rgb(C.fg), mc=rgb(C.mark);
const off=document.createElement('canvas'); let og=null;
// background point (bx,by) → its images with magnification; te = current Einstein radius
const img=(bx,by,te,out)=>{ const dx=bx-C.cx, dy=by-C.cy, b=Math.hypot(dx,dy);
  if(te<0.5||b<1e-3){ out[0]=bx; out[1]=by; out[2]=1; out[3]=NaN; return; }
  if(C.mode==='pull'){ const k=0.32*te*te*te, dd=Math.min(0.8*b,k/(b*b)); const f=(b-dd)/b; out[0]=C.cx+dx*f; out[1]=C.cy+dy*f; out[2]=1+Math.min(2.5,dd/Math.max(30,b)*2.2); out[3]=NaN; return; }
  const u=b/te, sq=Math.sqrt(1+4/(u*u)); const fp=(1+sq)/2, fm=(1-sq)/2;
  out[0]=C.cx+dx*fp; out[1]=C.cy+dy*fp; const mu0=(u*u+2)/(2*u*Math.sqrt(u*u+4)); out[2]=mu0+0.5;
  out[3]=C.cx+dx*fm; out[4]=C.cy+dy*fm; out[5]=Math.max(0,mu0-0.5); };
const NB=7; const paths=new Array(NB);
const strokeLines=(te,dx0,dy0)=>{ const G=C.g, pad=G*2, o=[0,0,0,0,0,0];
  const lines=[]; for(let x=-pad+((dx0%G)+G)%G; x<C.W+pad; x+=G) lines.push([x,-pad,x,C.H+pad]); for(let y=-pad+((dy0%G)+G)%G; y<C.H+pad; y+=G) lines.push([-pad,y,C.W+pad,y]);
  const base=C.dark?0.36:0.3, bw=C.P?2.6:2.2;
  for(let pass=0; pass<(C.mode==='lens'?2:1); pass++){
    for(let b=0;b<NB;b++) paths[b]=[];
    for(const L of lines){ const len=Math.hypot(L[2]-L[0],L[3]-L[1]); const n=Math.ceil(len/7); let px=null,py=null;
      for(let i=0;i<=n;i++){ const bx=L[0]+(L[2]-L[0])*i/n, by=L[1]+(L[3]-L[1])*i/n; img(bx,by,te,o);
        const x=pass?o[3]:o[0], y=pass?o[4]:o[1], mu=pass?o[5]:o[2]; if(isNaN(x)){ px=null; continue; }
        if(px!==null&&Math.hypot(x-px,y-py)<40){ const bk=Math.min(NB-1,Math.max(0,Math.floor((pass?mu*3:(mu-1)*1.6)))); paths[bk].push(px,py,x,y); }
        px=x; py=y; } }
    for(let b=0;b<NB;b++){ const P_=paths[b]; if(!P_.length) continue; const lvl=b/(NB-1);
      const a=pass?Math.min(0.5,0.08+lvl*0.35):Math.min(0.85,base*(1+lvl*2.6)); const col=lvl>0.45?[Math.round(fc[0]+(mc[0]-fc[0])*(lvl-0.45)),Math.round(fc[1]+(mc[1]-fc[1])*(lvl-0.45)),Math.round(fc[2]+(mc[2]-fc[2])*(lvl-0.45))]:fc;
      g.strokeStyle='rgba('+col[0]+','+col[1]+','+col[2]+','+a.toFixed(3)+')'; g.lineWidth=bw*(1-0.32*lvl); g.beginPath();
      for(let i=0;i<P_.length;i+=4){ g.moveTo(P_[i],P_[i+1]); g.lineTo(P_[i+2],P_[i+3]); } g.stroke(); } } };
const strokeDots=(te,dx0,dy0)=>{ const G=C.g, pad=G*2, o=[0,0,0,0,0,0];
  for(let x=-pad+((dx0%G)+G)%G; x<C.W+pad; x+=G) for(let y=-pad+((dy0%G)+G)%G; y<C.H+pad; y+=G){ img(x,y,te,o);
    const mu=Math.min(4,o[2]); g.fillStyle='rgba('+fc.join(',')+','+Math.min(0.85,0.22*(0.6+mu*0.5)).toFixed(3)+')'; g.beginPath(); g.arc(o[0],o[1],(C.P?3.6:3)*Math.sqrt(mu),0,7); g.fill();
    if(C.mode==='lens'&&!isNaN(o[3])&&o[5]>0.02){ g.fillStyle='rgba('+fc.join(',')+','+Math.min(0.5,0.3*o[5]).toFixed(3)+')'; g.beginPath(); g.arc(o[3],o[4],(C.P?3:2.6)*Math.sqrt(o[5]),0,7); g.fill(); } } };
// a Gaussian source behind the lens, ray-traced: each pixel θ looks back to β = θ(1 − te²/|θ|²)
const drawSrc=(te)=>{ if(!C.src||te<2) return; const R_=Math.ceil(te+C.src[2]*3+30), S_=2*R_; if(off.width!==S_){ off.width=S_; off.height=S_; og=off.getContext('2d'); }
  const im=og.createImageData(S_,S_), D=im.data, sx=C.src[0], sy=C.src[1], rs2=C.src[2]*C.src[2], te2=te*te;
  for(let j=0;j<S_;j++){ const y=j-R_+0.5; for(let i=0;i<S_;i++){ const x=i-R_+0.5, r2=x*x+y*y; if(r2<1) continue; const f=1-te2/r2; const bx=x*f-sx, by=y*f-sy; const I=Math.exp(-(bx*bx+by*by)/rs2);
    if(I<0.01) continue; const k=(j*S_+i)*4; D[k]=mc[0]; D[k+1]=mc[1]; D[k+2]=mc[2]; D[k+3]=Math.round(255*Math.min(1,I*1.15)); } }
  og.putImageData(im,0,0); g.drawImage(off,C.cx-R_,C.cy-R_); };
const tew=(T)=>C.te*ss(0,1,(T-0.15)/Math.max(0.6,C.land-0.3));   // grows from the first moment, settled just before the landing
const draw=(T)=>{ g.clearRect(0,0,C.W,C.H); const te=Math.max(0,tew(T)); const dx0=T*9, dy0=T*3.5;
  if(C.grid==='dots') strokeDots(te,dx0,dy0); else strokeLines(te,dx0,dy0);
  { const o=[0,0,0,0,0,0]; for(const st of C.stars){ img(st[0]+dx0*0.6,st[1]+dy0*0.6,te,o); const m=Math.min(5,o[2]); g.fillStyle=rgba(C.fg,st[3]*(C.dark?0.9:0.62)); g.beginPath(); g.arc(o[0],o[1],st[2]*Math.sqrt(m),0,7); g.fill();
      if(C.mode==='lens'&&!isNaN(o[3])&&o[5]>0.03){ g.fillStyle=rgba(C.fg,st[3]*0.6); g.beginPath(); g.arc(o[3],o[4],st[2]*Math.sqrt(o[5]),0,7); g.fill(); } } }
  // where a labelled star really is (hollow) and how far the bending moves it
  if(C.mode==='lens'&&te>4){ const o=[0,0,0,0,0,0]; for(const s of C.sats){ img(s[0],s[1],te,o); const ax=o[0]-s[0], ay=o[1]-s[1], l=Math.hypot(ax,ay); if(l<26) continue; const ux=ax/l, uy=ay/l; g.strokeStyle=rgba(C.fg,0.9); g.lineWidth=C.P?4:3; g.beginPath(); g.arc(s[0],s[1],C.P?11:9,0,7); g.stroke();
      const x0=s[0]+ux*16,y0=s[1]+uy*16,x1=o[0]-ux*20,y1=o[1]-uy*20; g.strokeStyle=C.mark; g.beginPath(); g.moveTo(x0,y0); g.lineTo(x1,y1); g.stroke(); g.fillStyle=C.mark; g.beginPath(); g.moveTo(x1+ux*10,y1+uy*10); g.lineTo(x1-ux*8-uy*9,y1-uy*8+ux*9); g.lineTo(x1-ux*8+uy*9,y1-uy*8-ux*9); g.fill(); } }
  drawSrc(te);
  // the Einstein ring glows once the field has settled
  const rg=eo((T-C.land)/0.6); if(rg>0&&C.mode==='lens'){ g.save(); g.shadowColor=C.mark; g.shadowBlur=36; g.strokeStyle=rgba(C.mark,0.32*rg); g.lineWidth=C.P?10:8; g.beginPath(); g.arc(C.cx,C.cy,te,0,7); g.stroke(); g.restore(); }
  if(rg>0&&C.mode==='pull'){ g.save(); g.shadowColor=C.mark; g.shadowBlur=40; g.strokeStyle=rgba(C.mark,0.25*rg); g.lineWidth=8; g.beginPath(); g.arc(C.cx,C.cy,C.rm*1.6,0,7); g.stroke(); g.restore(); }
  // the mass: 0.4 s from 0.96
  const mu=eo((T-C.tm)/0.4); MS.style.opacity='1'; MS.style.scale=(0.96+0.04*mu).toFixed(3);
  // satellites ride their images; labels sit radially outside on a short leader, never on the subtitle
  const o=[0,0,0,0,0,0];
  C.sats.forEach((s,k)=>{ img(s[0]+dx0*0.0,s[1],te,o); const x=o[0], y=o[1]; const D=DOTS[k], CH=CHIPS[k], L=LDS[k]; if(!D) return;
    D.style.translate=x.toFixed(1)+'px '+y.toFixed(1)+'px'; D.style.scale=Math.sqrt(Math.min(3,o[2])).toFixed(3);
    const ax=x-C.cx, ay=y-C.cy, r=Math.hypot(ax,ay)||1, ux=ax/r, uy=ay/r, lx=x+ux*46, ly=y+uy*46;
    const w=CH.offsetWidth, h=CH.offsetHeight, low=C.P?1290:924; let left=ux<0?lx-w:lx; let ty=ly-h/2; if(C.P){ left=x-w/2; ty=uy<0||y+26+h>low?y-26-h:y+26; if(y>C.tb&&ty<C.tb) ty=y+26; }
    const top=Math.max(C.P?264:40,Math.min(low-h,ty)); const rl=(C.P&&top+h>960)?960:C.W-40; left=Math.max(40,Math.min(rl-w,left));
    CH.style.translate=left.toFixed(1)+'px '+top.toFixed(1)+'px'; L.setAttribute('opacity',C.P?0:1); L.setAttribute('x1',(x+ux*12).toFixed(1)); L.setAttribute('y1',(y+uy*12).toFixed(1)); L.setAttribute('x2',lx.toFixed(1)); L.setAttribute('y2',(C.P?ly:Math.min(ly,top+h)).toFixed(1)); });
  if(SRC&&C.src){ const ang=Math.atan2(C.src[1],C.src[0]); const r=Math.max(te,C.rm)+(C.P?70:56); const x=C.cx+Math.cos(ang)*(te+8), y=C.cy+Math.sin(ang)*(te+8);
    const lx=C.cx+Math.cos(ang)*(r+40), ly=C.cy+Math.sin(ang)*(r+40); const w=SRC.offsetWidth, h=SRC.offsetHeight; const u=eo((T-C.land+0.1)/0.4);
    SRC.style.translate=(lx).toFixed(1)+'px '+(ly-h).toFixed(1)+'px'; op(SRC,u); LDSRC.setAttribute('x1',x.toFixed(1)); LDSRC.setAttribute('y1',y.toFixed(1)); LDSRC.setAttribute('x2',lx.toFixed(1)); LDSRC.setAttribute('y2',(ly-h*0.35).toFixed(1)); op(LDSRC,u); }
  // the value grows with the mass: deflection ∝ M ∝ θE²
  if(VV&&C.amt){ const f=C.te>0?Math.pow(te/C.te,2):1; VV.textContent=C.amt[1]+fmt(C.amt[0]*f,C.amt[3])+C.amt[2]; }
};
"""
    _driver(X, s, t, d, C, js)
    if th_html:
        X.tw(f'tl.fromTo("{s} .s7-t .sl", {{y:20, opacity:0.8}}, {{y:0, opacity:1, duration:0.45, ease:"power3.out", stagger:0.07, immediateRender:true}}, {t + 0.02:.3f});')
    if vh_html:
        X.tw(f'tl.fromTo("{s} .s7-vl", {{opacity:0.8, y:12}}, {{opacity:1, y:0, duration:0.4, ease:"power3.out", immediateRender:true}}, {t + 0.02:.3f});')
    X.sfx(t + tm, "whoosh_soft", 0.3)
    X.sfx(t + land, "hit", 0.45, at="hit")


# ================================================================================================ wave_interference
WAVE_CSS = r"""
.s7-root canvas.wi-cv { image-rendering:auto; }
.s7-root.wi .s7-vl { color:var(--fg); }
.s7-root .wi-chip { position:absolute; font-family:var(--f-body); font-weight:900; white-space:nowrap; line-height:1.2; color:var(--fg);
  padding:.1em .45em; border-radius:.35em; background:color-mix(in srgb, var(--bg) 88%, transparent); border:3px solid color-mix(in srgb, var(--fg) 35%, transparent); }
.s7-root .wi-chip.mx { border-color:var(--mark); color:var(--mark); }
"""


def _chip_spot(a, w, h, sources, others, placed, area, P):
    """the free place for a label chip nearest to its anchor: no source dot, other anchor or chip under it, and a
    leader line that passes no source → (left, top, leader end x, leader end y)."""
    best = None
    y = area[1]
    while y + h <= area[3]:
        x = area[0]
        right = area[2]
        if P and y + h > 960:
            right = 960.0
        while x + w <= right:
            ex = min(max(a[0], x + 12), x + w - 12)
            ey = min(max(a[1], y), y + h)
            gap = math.hypot(a[0] - ex, a[1] - ey)
            cost = abs(gap - 60) + 0.15 * abs(x + w / 2 - a[0])
            if gap < 34:
                cost += 4000
            for sx, sy in sources:
                dx = max(x - sx, 0.0, sx - x - w)
                dy = max(y - sy, 0.0, sy - y - h)
                if math.hypot(dx, dy) < 46:
                    cost += 9000
                L2 = max(1.0, (ex - a[0]) ** 2 + (ey - a[1]) ** 2)
                u = max(0.0, min(1.0, ((sx - a[0]) * (ex - a[0]) + (sy - a[1]) * (ey - a[1])) / L2))
                if math.hypot(sx - a[0] - u * (ex - a[0]), sy - a[1] - u * (ey - a[1])) < 34:
                    cost += 3000
            for ox, oy in others:
                if x - 24 < ox < x + w + 24 and y - 24 < oy < y + h + 24:
                    cost += 3000
            for qx, qy, qw, qh in placed:
                if x < qx + qw + 20 and qx < x + w + 20 and y < qy + qh + 20 and qy < y + h + 20:
                    cost += 6000
            if best is None or cost < best[0]:
                best = (cost, x, y, ex, ey)
            x += 10.0
        y += 10.0
    if best is None:                                 # a chip wider than the area: pinned to its left edge
        return area[0], area[1], area[0] + 12, area[1] + h
    return best[1:]


def wave_interference(X, cid, t, d, p):
    """波的叠加 Wave Interference: 2–3 coherent point sources start one after another; the field drawn is the real
    superposition s = Σ aᵢ·sin(k·rᵢ − ωt) (k = 2π/λ, aᵢ = 1/√(1 + rᵢ/2.5λ), fronts move at v = λ/T), shown as soft
    luminance on a tinted ground. As the exposure builds the picture becomes the stable time-averaged amplitude
    |Σ aᵢ·e^{ik·rᵢ}|, whose bright lines are the hyperbolas |r₁ − r₂| = mλ (drawn dashed for two sources, counted:
    every integer m with |m|λ < d). Landing: the constructive and destructive zones get labels on leader lines."""
    F = "wave_interference"
    P = X.portrait
    W, H = X.W, X.H
    S = _style(X, p)
    lam = _num(F, p, "wavelength", 96.0 if P else 86.0, 40, 220)
    sep = _num(F, p, "separation", 3.5, 0.5, 8)
    raw = p.get("sources")
    pts = []
    if raw is not None:
        if not isinstance(raw, (list, tuple)) or not (2 <= len(raw) <= 3):
            _err(F, "`sources` 要写 2–3 个点，如 [[0.5, 0.4], [0.5, 0.6]]（画面比例 0–1）")
        for k, it in enumerate(raw):
            if not isinstance(it, (list, tuple)) or len(it) != 2:
                _err(F, f"`sources` 第 {k + 1} 个要写成 [x, y]")
            x, y = float(it[0]), float(it[1])
            if not (0 <= x <= 1 and 0 <= y <= 1):
                _err(F, f"`sources` 第 {k + 1} 个要在 0–1 之间（画面比例）")
            pts.append([x * W, y * H])
    else:
        cnt = int(_num(F, p, "count", 2, 2, 3))
        dd = sep * lam
        if P:
            cx, cy = 540.0, 960.0
            if cnt == 2:
                pts = [[cx, cy - dd / 2], [cx, cy + dd / 2]]
            else:
                pts = [[cx, cy - dd / 2], [cx - dd * 0.43, cy + dd / 4], [cx + dd * 0.43, cy + dd / 4]]
        else:
            cx, cy = 1190.0, 540.0
            if cnt == 2:
                pts = [[cx - dd / 2, cy], [cx + dd / 2, cy]]
            else:
                pts = [[cx - dd / 2, cy + dd * 0.29], [cx + dd / 2, cy + dd * 0.29], [cx, cy - dd * 0.58]]
    ns = len(pts)
    cols = p.get("colors")
    bright = S["mark"]
    if cols:
        if not isinstance(cols, (list, tuple)) or not _hex(cols[0]):
            _err(F, "`colors` 要写成颜色列表，如 [\"#2456c8\"]")
        bright = _hex(cols[0])
    labels = p.get("labels")
    if labels is None:
        labels = {"max": "叠加放大", "min": "相互抵消"}
    if isinstance(labels, (list, tuple)):
        labels = {"max": labels[0] if labels else "", "min": labels[1] if len(labels) > 1 else ""}
    if labels is False:
        labels = {}
    if not isinstance(labels, dict):
        _err(F, "`labels` 要写成 {\"max\": \"叠加放大\", \"min\": \"相互抵消\"}")
    dsrc = math.hypot(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1])
    value = _str(p.get("value"))
    vlabel = _str(p.get("value_label"))
    if not value and ns == 2 and p.get("value") is not False:
        mmax = int(math.ceil(dsrc / lam - 1e-9)) - 1
        value = str(2 * mmax + 1)
        vlabel = vlabel or f"条加强线，波源相距 {dsrc / lam:.3g} 个波长"
    title = _str(p.get("title"))

    # ---- text layout
    html = []
    if P:
        th_html, th = _title(X, title, 60, 285, 960)
        vy = 285 + th + (20 if title else 0)
        vh_html, vh, vpx = _value_block(X, F, value, vlabel, 60, vy, 960, "left", side=bool(vlabel))
        top_h = vy + vh - 285
        if top_h > 0:
            html.append(_pocket(-140, 200, 1360, top_h + 200, _mix(S["bg"], bright, 0.10 if S["dark"] else 0.08), 0.92))
        lab_px = 48
    else:
        tw_ = 600.0
        th_html, th = _title(X, title, 110, 0, tw_)
        vh_html, vh, vpx = _value_block(X, F, value, vlabel, 110, 0, tw_, "left")
        tot = th + (30 if title and value else 0) + vh
        y0 = max(110.0, 520 - tot / 2)
        th_html, th = _title(X, title, 110, y0, tw_)
        vh_html, vh, vpx = _value_block(X, F, value, vlabel, 110, y0 + th + (30 if title else 0), tw_, "left")
        if tot > 0:
            html.append(_pocket(-80, y0 - 100, tw_ + 280, tot + 200, _mix(S["bg"], bright, 0.10 if S["dark"] else 0.08), 0.92))
        lab_px = 36
    html.append(th_html)
    html.append(vh_html)

    # ---- geometry of the pattern: hyperbolas |r1 − r2| = mλ (two sources) and label anchors
    svg = []
    k_ = 2 * math.pi / lam

    def amp(x, y):
        re_ = 0.0
        im_ = 0.0
        for sx, sy in pts:
            r = math.hypot(x - sx, y - sy)
            a = 1 / math.sqrt(1 + r / (2.5 * lam))
            re_ += a * math.cos(k_ * r)
            im_ += a * math.sin(k_ * r)
        return math.hypot(re_, im_)

    anchors = {}
    if ns == 2:
        f1, f2 = pts
        c = dsrc / 2
        eu = ((f2[0] - f1[0]) / dsrc, (f2[1] - f1[1]) / dsrc)
        ev = (-eu[1], eu[0])
        mid = ((f1[0] + f2[0]) / 2, (f1[1] + f2[1]) / 2)

        def hyp(m, v):
            """the point of |r1 − r2| = mλ (signed m) at perpendicular offset v."""
            a = abs(m) * lam / 2
            if a < 1e-6:
                u = 0.0
            else:
                b = math.sqrt(max(1e-6, c * c - a * a))
                u = math.copysign(a * math.cosh(math.asinh(v / b)), m)
            return (mid[0] + eu[0] * u + ev[0] * v, mid[1] + eu[1] * u + ev[1] * v)

        mmax = int(math.ceil(dsrc / lam - 1e-9)) - 1
        for m in range(-mmax, mmax + 1):
            ps = []
            v = -2600.0
            while v <= 2600.0:
                ps.append(hyp(m, v))
                v += 12.0
            st = " ".join(f"{x:.1f},{y:.1f}" for x, y in ps)
            colr = S["mark"] if m == 0 else S["fg"]
            svg.append(f'<polyline class="wi-hy" data-m="{abs(m)}" points="{st}" fill="none" stroke="{colr}" stroke-opacity="{0.75 if m == 0 else 0.4}" stroke-width="{4 if m == 0 else 3}" stroke-dasharray="14 12" opacity="0"/>')
        # anchors in the text-safe zone
        if P:
            anchors["max"] = hyp(0, mid[0] - 230)
            anchors["min"] = hyp(0.5, -260.0)
        else:
            anchors["max"] = hyp(0, -250.0)
            anchors["min"] = hyp(0.5, 230.0)
    else:
        best = None
        worst = None
        y_lo, y_hi = (520.0, 1300.0) if P else (140.0, 900.0)
        x_lo, x_hi = (120.0, 940.0) if P else (780.0, 1800.0)
        y = y_lo
        while y <= y_hi:
            x = x_lo
            while x <= x_hi:
                ok = all(math.hypot(x - sx, y - sy) > 1.5 * lam for sx, sy in pts)
                if ok:
                    a = amp(x, y)
                    if best is None or a > best[0]:
                        best = (a, x, y)
                    if worst is None or a < worst[0]:
                        worst = (a, x, y)
                x += 10.0
            y += 10.0
        anchors["max"] = (best[1], best[2])
        anchors["min"] = (worst[1], worst[2])
    chips = []
    placed = []
    for key, dy, cls in (("max", -1, "mx"), ("min", 1, "mn")):
        txt = _str(labels.get(key))
        if not txt or key not in anchors:
            continue
        ax_, ay_ = anchors[key]
        lpx, ll = _fit(txt, 520 if P else 460, lab_px, 44 if P else 34, 1)
        w = _tw(ll[0], lpx) + lpx * 0.9 + 6
        h = lpx * 1.2 + lpx * 0.2 + 6
        other = [q for kk, q in anchors.items() if kk != key]
        cx_, cy_, ex, ey = _chip_spot((ax_, ay_), w, h, pts, other, placed, (40.0, max(300.0, 285 + top_h + 30), 1040.0, 1340.0) if P else (740.0, 110.0, 1880.0, 890.0), P)
        placed.append((cx_, cy_, w, h))
        svg.append(f'<line class="wi-ld wi-ld-{key}" x1="{ax_:.1f}" y1="{ay_:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{S["bg"]}" stroke-width="11" opacity="0"/>')
        svg.append(f'<line class="wi-ld wi-ld-{key}" x1="{ax_:.1f}" y1="{ay_:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{S["mark"] if key == "max" else S["fg"]}" stroke-width="4" opacity="0"/>')
        svg.append(f'<circle class="wi-ad wi-ad-{key}" cx="{ax_:.1f}" cy="{ay_:.1f}" r="10" fill="{S["mark"] if key == "max" else S["bg"]}" stroke="{S["bg"] if key == "max" else S["fg"]}" stroke-width="4" opacity="0"/>')
        chips.append(f'<div class="wi-chip {cls} wi-chip-{key}" style="left:{cx_:.0f}px; top:{cy_:.0f}px; font-size:{lpx:.0f}px; opacity:0">{X.rich(ll[0])}</div>')
    for i, (sx, sy) in enumerate(pts):
        svg.append(f'<circle class="wi-sg" cx="{sx:.1f}" cy="{sy:.1f}" r="{26 if P else 22}" fill="none" stroke="{S["fg"]}" stroke-opacity=".45" stroke-width="3" stroke-dasharray="6 7"/>')
        svg.append(f'<circle class="wi-s wi-s{i}" cx="{sx:.1f}" cy="{sy:.1f}" r="{15 if P else 13}" fill="{S["fg"] if S["dark"] else S["mark"]}" stroke="{S["bg"]}" stroke-width="4" opacity="0"/>')
    svg_html = f'<svg class="s7-svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + "".join(svg) + "</svg>"
    # the style's page row (channel, page number) stays readable over the bright bands: the top fades into the ground
    r0, g0, b0 = _rgb(_mix(S["bg"], bright, 0.10 if S["dark"] else 0.08))
    sh_h, sh_f = (380, 70) if P else (170, 55)
    shade = (f'<div style="position:absolute; left:0; top:0; width:{W}px; height:{sh_h}px; pointer-events:none; '
             f'background:linear-gradient(rgba({r0},{g0},{b0},.88) {sh_f}%, rgba({r0},{g0},{b0},0))"></div>')
    q_ = 2
    inner = (f'<canvas class="s7-cv wi-cv" width="{W // q_}" height="{H // q_}" style="width:{W}px; height:{H}px"></canvas>'
             + shade + svg_html + "".join(chips) + "".join(html))
    s = _stage(X, cid, t, d, p, "wi", inner, S)
    _css(X, "fx-s7-wave", WAVE_CSS)

    # ---- timing
    period = 0.32
    starts = [-2.3] + [-0.9 + 0.6 * i for i in range(ns - 1)]     # frame 0: the first wave is out, the second starts
    land = min(d - 0.7, max(2.4, d * 0.6))
    if p.get("at") is not None:
        land = min(d - 0.6, max(1.6, _cue(X, p, "at", t, t + land) - t))
    chip0 = max(0.6, min(d - 1.7, max(2.1, d * 0.4)))     # the steady pattern stands from 2.0 s on
    chip1 = min(d - 0.7, chip0 + 0.8)
    ground = _mix(S["bg"], bright, 0.10 if S["dark"] else 0.08)
    if S["dark"]:
        stops = [ground, _mix(ground, bright, 0.55), bright, _mix(bright, "#ffffff", 0.55)]
    else:
        stops = [ground, _mix(ground, bright, 0.45), bright, _mix(bright, "#000000", 0.25)]
    C = {"W": W // q_, "H": H // q_, "q": q_, "pts": [[_r(x / q_), _r(y / q_)] for x, y in pts], "lam": _r(lam / q_, 3), "T": period,
         "st": starts, "ct": [round(chip0, 3), round(chip1, 3)], "land": round(land, 3), "stops": stops, "bg": S["bg"], "P": P}
    js = r"""
const cv=q('.wi-cv'), g=cv.getContext('2d'); const W_=C.W, H_=C.H, N=W_*H_, NS=C.pts.length; const k=2*Math.PI/C.lam, v=C.lam/C.T, om=2*Math.PI/C.T;
const SN=[], CS=[], AM=[], RR=[]; for(let s=0;s<NS;s++){ SN.push(new Float32Array(N)); CS.push(new Float32Array(N)); AM.push(new Float32Array(N)); RR.push(new Float32Array(N)); }
const VG=new Float32Array(N);
for(let j=0;j<H_;j++) for(let i=0;i<W_;i++){ const p_=j*W_+i; for(let s=0;s<NS;s++){ const dx=i+0.5-C.pts[s][0], dy=j+0.5-C.pts[s][1], r=Math.hypot(dx,dy);
  RR[s][p_]=r; SN[s][p_]=Math.sin(k*r); CS[s][p_]=Math.cos(k*r); AM[s][p_]=1/Math.sqrt(1+r/(2.5*C.lam)); }
  const ex=Math.min(i,W_-1-i)/(W_*0.16), ey=Math.min(j,H_-1-j)/(H_*0.12); VG[p_]=Math.min(1,ex)*Math.min(1,ey); }
const LUT=new Uint8ClampedArray(256*3); { const st=C.stops.map(rgb); for(let i=0;i<256;i++){ const u=i/255*(st.length-1), a=Math.min(st.length-2,Math.floor(u)), f=u-a; for(let c=0;c<3;c++) LUT[i*3+c]=st[a][c]+(st[a+1][c]-st[a][c])*f; } }
const im=g.createImageData(W_,H_), D=im.data; for(let i=0;i<N;i++) D[i*4+3]=255;
const SRC=qa('.wi-s'), HY=qa('.wi-hy'), CH=qa('.wi-chip'), LD=qa('.wi-ld'), AD=qa('.wi-ad'); const ctOf=e=>/-min/.test(e.getAttribute('class'))?C.ct[1]:C.ct[0];
const draw=(T)=>{ const sw=Math.sin(om*T), cw=Math.cos(om*T); const fr=C.st.map(s=>Math.max(0,(T-s)*v)); const soft=0.6*C.lam;
  const w=0.8*eio((T-0.5)/1.5); const norm=1/NS;
  for(let p_=0;p_<N;p_++){ let sv=0, re=0, imv=0;
    for(let s=0;s<NS;s++){ const r=RR[s][p_]; const f=fr[s]-r; if(f<=0) continue; const m=f>=soft?1:f/soft; const a=AM[s][p_]*m;
      const sn=SN[s][p_], cs=CS[s][p_]; sv+=a*(sn*cw-cs*sw); re+=a*cs; imv+=a*sn; }
    const env=Math.sqrt(re*re+imv*imv); let b=(Math.abs(sv)*(1-w)+env*w)*norm; b=Math.min(1,Math.pow(b*1.25,0.8))*VG[p_];
    const li=(b*255)|0, o=p_*4; D[o]=LUT[li*3]; D[o+1]=LUT[li*3+1]; D[o+2]=LUT[li*3+2]; }
  g.putImageData(im,0,0);
  SRC.forEach((e,i)=>{ const u=eo((T-C.st[i])/0.3); e.setAttribute('opacity',u.toFixed(3)); const r0=+e.getAttribute('data-r0')||+e.getAttribute('r'); e.setAttribute('data-r0',r0); e.setAttribute('r',(r0*(0.96+0.04*u)).toFixed(2)); });
  HY.forEach(e=>{ const m=+e.getAttribute('data-m'); e.setAttribute('opacity',eo((T-(m===0?C.ct[0]-0.2:C.land-0.5+m*0.1))/0.4).toFixed(3)); });
  CH.forEach((e,i)=>{ const u=eo((T-ctOf(e))/0.35); e.style.opacity=u.toFixed(3); e.style.translate='0 '+((1-u)*12).toFixed(1)+'px'; });
  LD.forEach(e=>{ e.setAttribute('opacity',eo((T-ctOf(e))/0.3).toFixed(3)); }); AD.forEach(e=>{ e.setAttribute('opacity',eo((T-ctOf(e))/0.2).toFixed(3)); });
};
"""
    _driver(X, s, t, d, C, js)
    if th_html:
        X.tw(f'tl.fromTo("{s} .s7-t .sl", {{y:20, opacity:0.8}}, {{y:0, opacity:1, duration:0.45, ease:"power3.out", stagger:0.07, immediateRender:true}}, {t + 0.02:.3f});')
    if vh_html:
        X.tw(f'tl.fromTo("{s} .s7-pocket", {{opacity:{1 if th_html else 0}}}, {{opacity:1, duration:0.5, ease:"power2.out", immediateRender:true}}, {t + land - 0.7:.3f});')
        X.tw(f'tl.fromTo("{s} .s7-vn, {s} .s7-vl", {{opacity:0, y:16}}, {{opacity:1, y:0, duration:0.45, ease:"power3.out", stagger:0.08, immediateRender:true}}, {t + land - 0.4:.3f});')
    for st in starts[1:]:
        X.sfx(t + max(0.0, st), "pop", 0.3, at="hit")
    if chips:
        X.sfx(t + chip0, "tick", 0.3, at="hit")
    if len(chips) > 1:
        X.sfx(t + chip1, "tick", 0.3, at="hit")
    X.sfx(t + land, "hit", 0.4, at="hit")


# ================================================================================================ paper_puppet
PUP_CSS = r"""
.s7-root .pp-cam { position:absolute; inset:0; transform-origin:40% 60%; }
"""
LU = 150.0          # upper arm
LF = 140.0          # forearm (to the hand)
LTIP = 250.0        # forearm pivot → magnet pole tip
SH_R = (70.0, -250.0)
SH_L = (-70.0, -250.0)
NECK = (0.0, -290.0)
POSES = {
    "idle": {"torso": 0, "head": 0, "uR": 14, "fR": 12, "uL": -8, "fL": 14},
    "anticipate": {"torso": -6, "head": 9, "uR": -30, "fR": 42, "uL": 12, "fL": 24},
    "reach": {"torso": 18, "head": 12, "uR": 80, "fR": 8, "uL": -22, "fL": 30},
    "lift": {"torso": 4, "head": -4, "uR": 120, "fR": 28, "uL": -12, "fL": 20},
    "tilt": {"torso": -4, "head": 16, "uR": 118, "fR": 26, "uL": -16, "fL": 30},
    "point": {"torso": 6, "head": 4, "uR": 88, "fR": 2, "uL": -10, "fL": 16},
    "wave": {"torso": -2, "head": -6, "uR": 155, "fR": 30, "uL": -8, "fL": 14},
    "cheer": {"torso": -5, "head": -10, "uR": 165, "fR": 10, "uL": -165, "fL": -10},
    "shrug": {"torso": 0, "head": 10, "uR": 40, "fR": -95, "uL": -40, "fL": 95},
}
JOINTS = ("torso", "head", "uR", "fR", "uL", "fL")


def _rot(x, y, deg):
    a = math.radians(deg)
    return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)


def _tip(hip, sc, pose):
    """world position of the magnet pole tip (same transforms as the SVG groups)."""
    ex, ey = _rot(0.0, LTIP, -pose["fR"])
    ex, ey = ex + 0.0, ey + LU
    ex, ey = _rot(ex, ey, -pose["uR"])
    ex, ey = ex + SH_R[0], ey + SH_R[1]
    ex, ey = _rot(ex, ey, pose["torso"])
    return hip[0] + ex * sc, hip[1] + ey * sc


def _ik(hip, sc, torso, target):
    """two-link inverse kinematics for the front arm (upper LU, forearm + magnet LTIP) → (uR, fR), elbow up."""
    sx, sy = _rot(SH_R[0], SH_R[1], torso)
    S_ = (hip[0] + sx * sc, hip[1] + sy * sc)
    dx = (target[0] - S_[0]) / sc
    dy = (target[1] - S_[1]) / sc
    dist = math.hypot(dx, dy)
    dist = max(abs(LU - LTIP) + 1, min(LU + LTIP - 0.5, dist))
    th = math.atan2(dx, dy)                  # from straight down, toward +x
    cb = (LU * LU + dist * dist - LTIP * LTIP) / (2 * LU * dist)
    b = math.acos(max(-1.0, min(1.0, cb)))
    best = None
    for sgn in (1, -1):
        au = th + sgn * b
        el = (math.sin(au) * LU, math.cos(au) * LU)
        if best is None or el[1] < best[1][1]:
            best = (au, el)
    au, el = best
    af = math.atan2(dx - el[0], dy - el[1])
    a_u = math.degrees(au) + torso
    a_f = math.degrees(af) - math.degrees(au)
    return a_u, a_f


def _rig_svg(rig, S, cid, paper):
    """the figure as nested SVG groups; pivots at the rivets. Returns svg markup (inside the hip group)."""
    if paper == "kraft":
        body = _mix(S["card"], "#c49a5c", 0.62)
        body2 = _mix(body, "#000000", 0.14)
    else:
        body = _mix(S["card"], S["fg"], 0.15) if not S["dark"] else _mix(S["card"], "#ffffff", 0.22)
        body2 = _mix(body, "#000000", 0.16)
    acc = S["mark"]
    edge = _mix(body, "#ffffff", 0.6)
    edge2 = _mix(acc, "#ffffff", 0.5)
    riv = _mix(S["fg"], S["bg"], 0.25) if not S["dark"] else _mix(S["bg"], "#000000", 0.3)
    fib = f'filter="url(#ppfib-{cid})"'
    sw = 'stroke-width="4" stroke-linejoin="round"'

    def piece(dpath, fill, ed):
        return f'<path d="{dpath}" fill="{fill}" stroke="{ed}" {sw} {fib}/>'

    def rivet(x, y):
        return f'<circle cx="{x}" cy="{y}" r="9" fill="{riv}" stroke="{edge}" stroke-width="2.5"/>'

    if rig == "person":
        leg = "M-30,0 L30,0 L34,300 L-26,300 Z"
        foot = "M-34,286 L66,290 Q76,318 60,322 L-34,322 Z"
        torso = "M-112,-10 L112,-10 L128,-262 Q100,-298 0,-298 Q-100,-298 -128,-262 Z"
        chest = "M-20,-292 L20,-292 L32,-170 L0,-140 L-32,-170 Z"
        head = "M-86,-110 Q-96,-210 2,-214 Q98,-212 96,-110 Q92,-28 2,-26 Q-84,-28 -86,-110 Z"
        hair = "M-92,-120 Q-96,-226 6,-228 Q104,-226 100,-136 Q60,-176 -10,-170 Q-60,-160 -92,-120 Z"
        upper = "M-24,-10 L24,-10 L22,154 L-22,154 Z"
        fore = "M-20,0 L20,0 L18,144 L-18,144 Z"
        hcol = _mix(body, "#e7b48f", 0.7)
        face = f'<circle cx="52" cy="-108" r="10" class="pp-eye" fill="{S["fg"] if not S["dark"] else "#111"}"/><path d="M40,-66 Q60,-58 76,-70" fill="none" stroke="{S["fg"] if not S["dark"] else "#111"}" stroke-width="5" stroke-linecap="round"/>'
        head_g = piece(head, hcol, _mix(hcol, "#ffffff", 0.6)) + piece(hair, _mix(S["fg"], acc, 0.25) if not S["dark"] else "#2a2420", edge) + face
        neck = piece("M-22,-36 L22,-36 L22,4 L-22,4 Z", hcol, _mix(hcol, "#ffffff", 0.6))
        hand_fill = hcol
    else:
        leg = "M-28,0 L28,0 L28,296 L-28,296 Z"
        foot = "M-36,280 L70,280 Q82,280 82,300 L82,322 L-36,322 Z"
        torso = "M-120,-14 Q-120,-292 -92,-292 L92,-292 Q120,-292 120,-264 L120,-14 Q120,8 96,8 L-96,8 Q-120,8 -120,-14 Z"
        chest = "M-74,-232 L52,-232 L52,-128 L-74,-128 Z"
        head = "M-100,-160 Q-100,-196 -64,-196 L80,-196 Q112,-196 112,-160 L112,-60 Q112,-30 82,-30 L-70,-30 Q-100,-30 -100,-60 Z"
        upper = "M-24,-12 Q-24,-26 0,-26 Q24,-26 24,-12 L22,156 L-22,156 Z"
        fore = "M-20,0 L20,0 L19,144 L-19,144 Z"
        face = (f'<g class="pp-eyes"><circle cx="34" cy="-116" r="15" fill="{S["bg"] if S["dark"] else "#ffffff"}" stroke="{edge}" stroke-width="3"/><circle cx="84" cy="-116" r="15" fill="{S["bg"] if S["dark"] else "#ffffff"}" stroke="{edge}" stroke-width="3"/>'
                f'<circle class="pp-eye" cx="38" cy="-114" r="7" fill="{S["fg"] if not S["dark"] else "#111"}"/><circle class="pp-eye" cx="88" cy="-114" r="7" fill="{S["fg"] if not S["dark"] else "#111"}"/></g>'
                f'<path d="M30,-66 L92,-66" stroke="{body2}" stroke-width="7" stroke-linecap="round"/>')
        ant = f'<path d="M0,-196 L0,-246" stroke="{body2}" stroke-width="8" stroke-linecap="round"/><circle cx="0" cy="-252" r="15" fill="{acc}" stroke="{edge2}" stroke-width="3"/>'
        head_g = ant + piece(head, body, edge) + face
        neck = piece("M-24,-36 L24,-36 L24,4 L-24,4 Z", body2, edge)
        hand_fill = body2
    magnet = (f'<g class="pp-mag"><path d="M-40,250 L-40,192 Q-40,150 0,150 Q40,150 40,192 L40,250 L18,250 L18,194 Q18,174 0,174 Q-18,174 -18,194 L-18,250 Z" '
              f'fill="{acc}" stroke="{edge2}" stroke-width="4" {fib}/>'
              f'<rect x="-40" y="216" width="22" height="34" fill="{_mix(S["fg"], S["bg"], 0.55)}" stroke="{edge}" stroke-width="3"/>'
              f'<rect x="18" y="216" width="22" height="34" fill="{_mix(S["fg"], S["bg"], 0.55)}" stroke="{edge}" stroke-width="3"/></g>')
    hand = f'<circle cx="0" cy="146" r="28" fill="{hand_fill}" stroke="{edge}" stroke-width="4" {fib}/>'

    def arm(cls, sh, with_mag):
        inner = (f'<g class="{cls}u" transform="translate({sh[0]},{sh[1]})">' + piece(upper, body2 if cls == "ppL" else body, edge)
                 + f'<g class="{cls}f" transform="translate(0,{LU:.0f})">' + piece(fore, body2 if cls == "ppL" else body, edge)
                 + (magnet if with_mag else "") + hand + rivet(0, 0) + "</g>" + rivet(0, 0) + "</g>")
        return inner

    legs = (f'<g transform="translate(-34,0)">' + piece(leg, body2, edge) + piece(foot, body2, edge) + rivet(0, 0) + "</g>")
    legs_f = (f'<g transform="translate(34,0)">' + piece(leg, body, edge) + piece(foot, body, edge) + rivet(0, 0) + "</g>")
    torso_g = (f'<g class="ppT">' + arm("ppL", SH_L, False) + piece(torso, body, edge) + piece(chest, acc, edge2)
               + rivet(-50, -200) + rivet(30, -160)
               + f'<g class="ppH" transform="translate({NECK[0]},{NECK[1]})">' + neck + head_g + rivet(0, 0) + "</g>"
               + "{FRONT_ARM}" + "</g>")
    return legs + legs_f + torso_g.replace("{FRONT_ARM}", arm("ppR", SH_R, True))


def _clip_svg(S, k):
    metal = _mix(S["fg"], S["bg"], 0.35) if not S["dark"] else _mix(S["fg"], S["bg"], 0.15)
    d_ = "M-30,-9 L22,-9 Q32,-9 32,0 Q32,9 22,9 L-22,9 Q-30,9 -30,2 Q-30,-4 -22,-4 L16,-4"
    return (f'<g class="pp-clip pp-clip{k}"><path d="{d_}" fill="none" stroke="{_mix(metal, "#000000", 0.35)}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d_}" fill="none" stroke="{metal}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></g>')


def paper_puppet(X, cid, t, d, p):
    """纸偶表演 Paper Puppet: a paper-cut figure (robot / person) made of separate pieces pinned at rivets acts the line on
    twos (12 poses per second): anticipation → action → reaction, then holds the reaction 0.4 s. Joints rotate round
    their rivets; the reaching arm is placed by two-link inverse kinematics. With the magnet act the paperclips on the
    crate are simulated at build time: a clip at distance x from the pole feels a pull a = μg·(x₀/x)⁷ (soft iron in a
    dipole field: B ∝ 1/x³, induced m ∝ B, F ∝ d(B²)/dx ∝ 1/x⁷) and only moves once that beats friction (x < x₀),
    so they snap up one by one and hang from the pole. Fixed-seed fibre texture, pale cut edges, a hard shadow."""
    F = "paper_puppet"
    P = X.portrait
    W, H = X.W, X.H
    S = _style(X, p)
    rig = A.choice(F, p, "rig", ["robot", "person"], "robot")
    paper = A.choice(F, p, "paper", ["card", "kraft"], "card")
    act = A.choice(F, p, "act", ["magnet", "point", "wave"], "magnet")
    props = p.get("props")
    if props is None:
        props = "magnet" if act == "magnet" else "none"
    if isinstance(props, (list, tuple)):
        props = "magnet" if any(_str(x) in ("magnet", "clips", "磁铁", "回形针") for x in props) else "none"
    props = _str(props)
    if props not in ("magnet", "none"):
        _err(F, f"`props` 只能是 \"magnet\"（磁铁 + 回形针）或 \"none\"，现在是 {props!r}")
    nclips = int(_num(F, p, "clips", 3, 1, 5))
    value = _str(p.get("value"))
    vlabel = _str(p.get("value_label"))
    title = _str(p.get("title"))
    D = max(d, 3.2)
    vs = D / d
    if vs > 1:
        _warn(f"{F}：这一拍只有 {d:.1f} 秒，纸偶表演按 3.2 秒排好再压缩（会很快，建议 ≥ 4 秒）")

    # ---- layout
    html = []
    if P:
        sc = 1.0
        floor = 1580.0
        hip = (290.0, floor - 322 * sc)
        box = (500.0, 1352.0, 900.0, floor)
        th_html, th = _title(X, title, 60, 285, 960)
        vy = 285 + th + (20 if title else 0)
        vh_html, vh, vpx = _value_block(X, F, value, vlabel, 60, vy, 960, "left", side=bool(vlabel))
        if vh_html and vy + vh > 690:
            _warn(f"{F}：标题和数值太高，压到纸偶头顶了，缩短标题")
    else:
        sc = 0.95
        floor = 960.0
        hip = (500.0, floor - 322 * sc)
        box = (700.0, 742.0, 1120.0, floor)
        tw_ = 600.0
        th_html, th = _title(X, title, 1240, 110, tw_)
        vh_html, vh, vpx = _value_block(X, F, value, vlabel, 1240, 110 + th + (24 if title else 0), tw_, "left")
    html.append(th_html)
    html.append(vh_html)
    clips0 = []
    if props == "magnet":
        bx0, by0, bx1, _by1 = box
        span = min((bx1 - bx0) - 140, 200.0 * sc)          # all within the arm's reach
        for k in range(nclips):
            u = 0.5 if nclips == 1 else k / (nclips - 1)
            clips0.append((bx0 + 56 + span * u, by0 - 10, (-1) ** k * 8.0))

    # ---- choreography: key poses (time, pose) → angles per 1/12 s step
    land = min(D - 0.9, max(2.9, D * 0.66))
    if p.get("at") is not None:
        land = min(D - 0.6, max(2.6, (_cue(X, p, "at", t, t + land / vs) - t) * vs))
    keys = []

    def pose_of(name_or_dict, where):
        if isinstance(name_or_dict, dict):
            base = dict(POSES["idle"])
            for kk, vv in name_or_dict.items():
                if kk not in JOINTS:
                    _err(F, f"{where}：关节只能是 {' / '.join(JOINTS)}，现在有 {kk!r}")
                base[kk] = float(vv)
            return base
        nm = _str(name_or_dict)
        if nm not in POSES:
            _err(F, f"{where}：动作 {nm!r} 没有（有：{'、'.join(POSES)}）")
        return dict(POSES[nm])

    def ik_pose(base, target):
        q = dict(base)
        q["uR"], q["fR"] = _ik(hip, sc, q["torso"], target)
        return q

    actions = p.get("actions")
    if actions:
        if not isinstance(actions, (list, tuple)) or len(actions) < 2:
            _err(F, "`actions` 要写成至少 2 个 {\"t\": 秒或 \"@词\", \"pose\": \"reach\"} 的列表")
        for k, a in enumerate(actions):
            if not isinstance(a, dict):
                _err(F, f"`actions` 第 {k + 1} 项要写成 {{\"t\": 1.2, \"pose\": \"reach\"}}")
            tt = K.U.when(X, a.get("t"), t, None)
            if tt is None:
                _err(F, f"`actions` 第 {k + 1} 项缺 `t`")
            keys.append((max(0.0, min(D, (tt - t) * vs)), pose_of(a.get("pose"), f"`actions` 第 {k + 1} 项")))
        keys.sort(key=lambda kv: kv[0])
        land = keys[-1][0]
    elif act == "magnet" and clips0:
        cxs = [c[0] for c in clips0]
        cy_ = clips0[0][1]
        A_ = (cxs[0] - 30 * sc, cy_ - 175 * sc)
        B1 = (cxs[0] - 10 * sc, cy_ - 58 * sc)
        B2 = (cxs[-1] + 10 * sc, cy_ - 58 * sc)
        sxw, syw = _rot(SH_R[0], SH_R[1], 4)
        Cc = (hip[0] + sxw * sc + 345 * sc, hip[1] + syw * sc - 90 * sc)
        Cc2 = (Cc[0] + 10 * sc, Cc[1] - 24 * sc)
        reach = POSES["reach"]
        sweep0 = 1.65
        keys = [(0.0, POSES["idle"]), (0.4, dict(POSES["idle"], torso=1.5, head=-3)), (0.85, POSES["anticipate"]),
                (1.35, ik_pose(dict(reach, torso=20), A_)), (sweep0, ik_pose(dict(reach, torso=24, head=16), B1)),
                (max(sweep0 + 0.4, land - 0.75), ik_pose(dict(reach, torso=24, head=18), B2)),
                (land - 0.32, ik_pose(dict(POSES["lift"], torso=2), Cc)),
                (land, ik_pose(dict(POSES["tilt"]), Cc2)), (min(D, land + 0.4), ik_pose(dict(POSES["tilt"]), Cc2))]
    elif act == "point":
        tgt = (hip[0] + 520 * sc, hip[1] - 220 * sc)
        keys = [(0.0, POSES["idle"]), (0.45, dict(POSES["idle"], torso=1.5, head=-3)), (max(0.9, land - 1.1), POSES["anticipate"]),
                (land - 0.35, ik_pose(dict(POSES["point"], torso=8), (tgt[0] + 20, tgt[1] - 6))),
                (land, ik_pose(dict(POSES["point"], head=14, torso=4), tgt)), (min(D, land + 0.4), ik_pose(dict(POSES["point"], head=14, torso=4), tgt))]
    else:
        keys = [(0.0, POSES["idle"]), (0.45, dict(POSES["idle"], torso=1.5, head=-3)), (max(0.9, land - 1.4), POSES["anticipate"])]
        tw0 = max(1.2, land - 1.0)
        k = 0
        tt = tw0
        while tt < land:
            keys.append((tt, dict(POSES["wave"], fR=30 if k % 2 == 0 else -20)))
            tt += 0.28
            k += 1
        keys.append((land, dict(POSES["wave"], head=12, fR=10)))
        keys.append((min(D, land + 0.4), dict(POSES["wave"], head=12, fR=10)))
    # held reaction, then a stepped breathing so the frame never freezes
    hold = keys[-1][1]
    tt = keys[-1][0] + 0.5
    k = 0
    while tt < D + 0.5:
        b = dict(hold)
        b["torso"] = hold["torso"] + (1.6 if k % 2 == 0 else -0.6)
        b["head"] = hold["head"] + (-3 if k % 2 == 0 else 2)
        keys.append((tt, b))
        tt += 0.5
        k += 1

    def ease(u):
        u = max(0.0, min(1.0, u))
        return u * u * (3 - 2 * u)

    def pose_at(T):
        if T <= keys[0][0]:
            return dict(keys[0][1])
        for i in range(1, len(keys)):
            if T <= keys[i][0]:
                a, b = keys[i - 1], keys[i]
                u = ease((T - a[0]) / max(1e-6, b[0] - a[0]))
                return {j: a[1][j] + (b[1][j] - a[1][j]) * u for j in JOINTS}
        return dict(keys[-1][1])

    fps = 12
    nst = int(math.ceil(d * fps)) + 1
    steps = []
    for k in range(nst):
        q = pose_at(k / fps * vs)
        steps.append([round(q[j], 1) for j in JOINTS])
    # ---- the clips: simulated against the continuous pole position, shown on the same twos
    clip_tab = []
    snaps = []
    if clips0:
        g_ = 2400.0
        mug = 900.0
        x0 = 118.0 * sc
        st = []
        for (cx_, cy_, rot) in clips0:
            st.append({"x": cx_, "y": cy_, "vx": 0.0, "vy": 0.0, "mode": 0, "slot": -1, "rot": rot})
        attached = 0
        dt = 1 / 600.0
        tt = 0.0
        frames = {}
        k_next = 0
        while tt <= D + 1e-9:
            tipx, tipy = _tip(hip, sc, pose_at(tt))
            for c in st:
                if c["mode"] == 2:
                    continue
                dx = tipx - c["x"]
                dy = tipy - c["y"]
                dist = max(1.0, math.hypot(dx, dy))
                a = mug * (x0 / dist) ** 7
                if c["mode"] == 0:
                    if a > mug:
                        c["mode"] = 1
                    else:
                        continue
                a = min(a, 60000.0)
                c["vx"] += (a * dx / dist) * dt
                c["vy"] += (a * dy / dist + g_) * dt
                sp = math.hypot(c["vx"], c["vy"])
                if sp > 5000:
                    c["vx"] *= 5000 / sp
                    c["vy"] *= 5000 / sp
                damp = max(0.0, 1.0 - 9.0 * dt)          # air + eddy drag: a clip never orbits the pole
                c["vx"] *= damp
                c["vy"] *= damp
                c["x"] += c["vx"] * dt
                c["y"] += c["vy"] * dt
                rest = floor - 10
                if box[0] <= c["x"] <= box[2]:
                    rest = box[1] - 10
                if c["y"] >= rest:                       # lands on the crate (or the floor) and may be picked up again
                    c["y"] = rest
                    c["vx"] = 0.0
                    c["vy"] = 0.0
                    c["mode"] = 0
                c["rot"] += (math.degrees(math.atan2(dy, dx)) - c["rot"]) * min(1.0, dt * 14)
                if dist < 40 * sc:
                    c["mode"] = 2
                    c["slot"] = attached
                    attached += 1
                    snaps.append(round(tt / vs, 3))
            if tt >= k_next / fps * vs - 1e-9:
                frames[k_next] = [(c["mode"], c["x"], c["y"], c["rot"], c["slot"]) for c in st]
                k_next += 1
            tt += dt
        for k in range(nst):
            fr = frames.get(k) or frames[max(frames)]
            q = steps[k]
            pz = dict(zip(JOINTS, q))
            tipx, tipy = _tip(hip, sc, pz)
            row = []
            for i, (mode, x, y, rot, slot) in enumerate(fr):
                if mode == 2:
                    sway = (3.0 if (k + i) % 2 == 0 else -3.0)
                    row += [_r(tipx + sway * 0.6), _r(tipy + (14 + slot * 30) * sc), round(90 + sway, 1)]
                else:
                    row += [_r(x), _r(y), round(rot, 1)]
            clip_tab.append(row)
    if clips0 and len(snaps) < len(clips0) and act == "magnet" and not actions:
        _warn(f"{F}：{len(clips0)} 根回形针只吸起 {len(snaps)} 根（时间太短，拉长这一拍）")
    # ---- svg
    fib = (f'<filter id="ppfib-{cid}" x="-6%" y="-6%" width="112%" height="112%"><feTurbulence type="fractalNoise" baseFrequency="0.028 0.75" numOctaves="2" seed="7" result="n"/>'
           f'<feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -1.6 0.95" result="na"/>'
           f'<feComposite in="na" in2="SourceAlpha" operator="in" result="m"/><feFlood flood-color="#000000" flood-opacity="0.18"/>'
           f'<feComposite in2="m" operator="in" result="fib"/><feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="fib"/></feMerge></filter>')
    shd = (f'<filter id="ppsh-{cid}" x="-10%" y="-10%" width="130%" height="130%"><feOffset in="SourceAlpha" dx="{12 * sc:.0f}" dy="{14 * sc:.0f}" result="o"/>'
           f'<feFlood flood-color="#000000" flood-opacity="{0.42 if S["dark"] else 0.24}"/><feComposite in2="o" operator="in" result="s"/>'
           f'<feMerge><feMergeNode in="s"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
    floor_c = _mix(S["bg"], "#c49a5c", 0.35) if paper == "kraft" else (_mix(S["bg"], S["fg"], 0.1) if not S["dark"] else _mix(S["bg"], "#ffffff", 0.08))
    box_c = _mix(S["card"], "#c49a5c", 0.45) if paper == "kraft" else (_mix(S["card"], S["fg"], 0.1) if not S["dark"] else _mix(S["card"], "#ffffff", 0.14))
    svg = [f'<defs>{fib}{shd}</defs>']
    svg.append(f'<rect x="-20" y="{floor:.0f}" width="{W + 40}" height="{H - floor + 20:.0f}" fill="{floor_c}" filter="url(#ppfib-{cid})"/>')
    svg.append(f'<path d="M-20,{floor:.0f} L{W + 20},{floor:.0f}" stroke="{_mix(floor_c, "#ffffff", 0.5)}" stroke-width="4"/>')
    # the climb of the number as eight bars: v^(i/7), linear heights (for ×128 = seven doublings)
    amt = _amount(value) if value else None
    if amt and (amt[0] <= 1 or amt[3] > 0):
        amt = None
    if amt:
        gx, gy, gw, gh = (60.0, 1890.0, 960.0, 270.0) if P else (1240.0, 930.0, 600.0, 330.0)
        bw_ = gw / 8
        for i in range(8):
            v = amt[0] ** (i / 7.0)
            hb = max(8.0, gh * v / amt[0])
            for cls, col in (("pp-bt", _mix(S["bg"], S["fg"], 0.24)), ("pp-bar", S["mark"])):
                svg.append(f'<rect class="{cls}" x="{gx + i * bw_ + bw_ * 0.1:.1f}" y="{gy - hb:.1f}" width="{bw_ * 0.8:.1f}" height="{hb:.1f}" rx="4" fill="{col}"/>')
    if props == "magnet":
        bx0, by0, bx1, by1 = box
        svg.append(f'<g filter="url(#ppsh-{cid})"><path d="M{bx0:.0f},{by0:.0f} L{bx1:.0f},{by0:.0f} L{bx1:.0f},{by1:.0f} L{bx0:.0f},{by1:.0f} Z" fill="{box_c}" stroke="{_mix(box_c, "#ffffff", 0.55)}" stroke-width="4" filter="url(#ppfib-{cid})"/>'
                   f'<path d="M{bx0 + 24:.0f},{by0 + 40:.0f} L{bx1 - 24:.0f},{by0 + 40:.0f}" stroke="{_mix(box_c, "#000000", 0.18)}" stroke-width="5" stroke-dasharray="18 14"/></g>')
    svg.append(f'<g filter="url(#ppsh-{cid})"><g class="ppRoot" transform="translate({hip[0]:.1f},{hip[1]:.1f}) scale({sc})">' + _rig_svg(rig, S, cid, paper) + "</g></g>")
    if clips0:
        svg.append(f'<g filter="url(#ppsh-{cid})">' + "".join(_clip_svg(S, k) for k in range(len(clips0))) + "</g>")
    svg_html = f'<svg class="s7-svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + "".join(svg) + "</svg>"
    inner = '<div class="pp-cam">' + svg_html + "</div>" + "".join(html)
    s = _stage(X, cid, t, d, p, "pp", inner, S)
    _css(X, "fx-s7-pup", PUP_CSS)
    land = land / vs
    blinks = [round(0.95 / vs, 2), round(land + 0.9 / vs, 2)]
    C = {"amt": list(amt) if amt else None, "r0": round(min(0.85 / vs, land * 0.5), 3), "land": round(land, 3), "steps": steps, "clips": clip_tab, "n": len(clips0), "sh": list(SH_R), "shl": list(SH_L), "lu": LU, "hip": [_r(hip[0]), _r(hip[1])], "sc": sc,
         "blinks": blinks, "neck": list(NECK)}
    js = r"""
const VV=q('.s7-vv'), PB=qa('.pp-bar'); const T_=q('.ppT'), HD=q('.ppH'), RU=q('.ppRu'), RF=q('.ppRf'), LU_=q('.ppLu'), LF_=q('.ppLf'), CL=qa('.pp-clip'), EY=qa('.pp-eye');
const draw=(T)=>{ const k=Math.max(0,Math.min(C.steps.length-1,Math.floor(T*12+1e-6))); const s=C.steps[k];
  T_.setAttribute('transform','rotate('+s[0]+')'); HD.setAttribute('transform','translate('+C.neck[0]+','+C.neck[1]+') rotate('+s[1]+')');
  RU.setAttribute('transform','translate('+C.sh[0]+','+C.sh[1]+') rotate('+(-s[2])+')'); RF.setAttribute('transform','translate(0,'+C.lu+') rotate('+(-s[3])+')');
  LU_.setAttribute('transform','translate('+C.shl[0]+','+C.shl[1]+') rotate('+(-s[4])+')'); LF_.setAttribute('transform','translate(0,'+C.lu+') rotate('+(-s[5])+')');
  if(C.n){ const r=C.clips[Math.min(k,C.clips.length-1)]; for(let i=0;i<C.n;i++){ CL[i].setAttribute('transform','translate('+r[i*3]+','+r[i*3+1]+') rotate('+r[i*3+2]+')'); } }
  if(VV&&C.amt){ const u=c01((k/12-C.r0)/(C.land-C.r0)); VV.textContent=C.amt[1]+fmt(Math.pow(C.amt[0],u),0)+C.amt[2]; PB.forEach((e,i)=>e.setAttribute('opacity',u>=i/7-1e-6?1:0)); }
  let bl=false; for(const b of C.blinks) if(T>=b&&T<b+1/6) bl=true; EY.forEach(e=>{ e.style.transformBox='fill-box'; e.style.transformOrigin='50% 50%'; e.style.scale=bl?'1 0.15':'1 1'; });
};
"""
    _driver(X, s, t, d, C, js)
    if th_html:
        X.tw(f'tl.fromTo("{s} .s7-t .sl", {{y:20, opacity:0.8}}, {{y:0, opacity:1, duration:0.45, ease:"steps(5)", stagger:0.08, immediateRender:true}}, {t + 0.02:.3f});')
    if vh_html:
        X.tw(f'tl.fromTo("{s} .s7-vn, {s} .s7-vl", {{opacity:{0.85 if amt else 0}, y:{8 if amt else 18}}}, {{opacity:1, y:0, duration:0.34, ease:"steps(4)", stagger:0.08, immediateRender:true}}, {t + (0.02 if amt else land - 0.08):.3f});')
    X.sfx(t + 0.85, "paper", 0.3)
    for sn in snaps:
        X.sfx(t + sn, "click", 0.35, at="hit")
    X.sfx(t + land, "pop", 0.45, at="hit")


# ================================================================================================ voxel_resolve
SOLIDS = {
    # name: (inside test on [-1, 1]³ with y up, exact share of the bounding box, label, exact formula text)
    "sphere": (lambda x, y, z: x * x + y * y + z * z <= 1.0, math.pi / 6, "球占外接立方体", "π/6"),
    "cylinder": (lambda x, y, z: x * x + z * z <= 1.0, math.pi / 4, "圆柱占外接立方体", "π/4"),
    "cone": (lambda x, y, z: math.hypot(x, z) <= (1.0 - y) / 2, math.pi / 12, "圆锥占外接立方体", "π/12"),
    "pyramid": (lambda x, y, z: max(abs(x), abs(z)) <= (1.0 - y) / 2, 1.0 / 3, "四棱锥占外接立方体", "1/3"),
}


def _vox(inside, n):
    cells = set()
    for i in range(n):
        x = -1 + (i + 0.5) * 2 / n
        for j in range(n):
            y = -1 + (j + 0.5) * 2 / n
            for k in range(n):
                z = -1 + (k + 0.5) * 2 / n
                if inside(x, y, z):
                    cells.add((i, j, k))
    return cells


def _mesh(shape):
    """the smooth solid as convex faces [[(x, y, z)…], (nx, ny, nz)] on [-1, 1]³ (the sphere is meshed in the page)."""
    faces = []
    if shape in ("cylinder", "cone", "pyramid"):
        seg = 4 if shape == "pyramid" else 56
        top_r = 1.0 if shape == "cylinder" else 0.0
        ring0 = []
        ring1 = []
        for a in range(seg):
            th = 2 * math.pi * a / seg + (math.pi / 4 if shape == "pyramid" else 0)
            rr = math.sqrt(2) if shape == "pyramid" else 1.0
            ring0.append((rr * math.cos(th), -1.0, rr * math.sin(th)))
            ring1.append((top_r * rr * math.cos(th), 1.0, top_r * rr * math.sin(th)))
        for a in range(seg):
            b = (a + 1) % seg
            vs = [ring0[a], ring0[b], ring1[b], ring1[a]]
            mx = (ring0[a][0] + ring0[b][0]) / 2
            mz = (ring0[a][2] + ring0[b][2]) / 2
            ln = math.hypot(mx, mz) or 1
            ny = 0.0 if shape == "cylinder" else 0.5
            nl = math.sqrt(1 + ny * ny)
            faces.append([vs, (mx / ln / nl, ny / nl, mz / ln / nl)])
        faces.append([list(reversed(ring0)), (0.0, -1.0, 0.0)])
        if shape == "cylinder":
            faces.append([ring1, (0.0, 1.0, 0.0)])
    return [[[[_r(c, 4) for c in v] for v in vs], [_r(c, 4) for c in nrm]] for vs, nrm in faces]


def voxel_resolve(X, cid, t, d, p):
    """体素成形 Voxel Resolve: 40–80 cubes fly in on staggered arcs and lock into a coarse voxel model of a solid
    (every voxel is a grid cell whose centre lies inside the solid); then the resolution doubles 1–2 times — each cube
    splits into 8 with a 2-frame gap ("click") before closing, cells outside the solid drop away — and a light sweep
    turns the staircase into the smooth solid with a rim light. The readout is the real filled share of the bounding
    box at each resolution (voxels / n³), converging on the exact share (sphere π/6 ≈ 52.4 %)."""
    F = "voxel_resolve"
    P = X.portrait
    W, H = X.W, X.H
    S = _style(X, p)
    shape = A.choice(F, p, "target", list(SOLIDS), "sphere")
    steps = int(_num(F, p, "steps", 2, 1, 2))
    inside, exact, slabel, sform = SOLIDS[shape]
    base = S["mark"]
    cols = p.get("colors")
    if cols:
        if not isinstance(cols, (list, tuple)) or not _hex(cols[0]):
            _err(F, "`colors` 要写成颜色列表，如 [\"#2456c8\"]")
        base = _hex(cols[0])
    # coarse level: 40–80 cubes, closest to 60
    best = None
    for n0 in range(3, 9):
        c = len(_vox(inside, n0))
        score = abs(c - 60) + (0 if 40 <= c <= 80 else 100)
        if best is None or score < best[0]:
            best = (score, n0)
    n0 = best[1]
    levels = []
    for L in range(steps + 1):
        n = n0 * (2 ** L)
        cells = _vox(inside, n)
        flat = []
        for (i, j, k) in sorted(cells):
            m = 0
            for bit, (di, dj, dk) in enumerate(((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))):
                if (i + di, j + dj, k + dk) not in cells:
                    m |= 1 << bit
            flat += [i, j, k, m]
        removed = []
        if L > 0:
            prev = levels[-1]["set"]
            for (i, j, k) in prev:
                for di in (0, 1):
                    for dj in (0, 1):
                        for dk in (0, 1):
                            ch = (2 * i + di, 2 * j + dj, 2 * k + dk)
                            if ch not in cells:
                                removed += list(ch)
        levels.append({"n": n, "set": cells, "flat": flat, "rm": removed, "count": len(cells), "share": len(cells) / n ** 3})
    value_txt = _str(p.get("value"))
    vlabel = _str(p.get("value_label")) or slabel
    title = _str(p.get("title"))

    # ---- layout
    html = []
    if P:
        cx, cy = 540.0, 1165.0
        R = 325.0
        th_html, th = _title(X, title, 60, 285, 960)
        vy = 285 + th + (16 if title else 0)
        sh0 = f"{levels[0]['share'] * 100:.1f}%"
        vh_html, vh, vpx = _value_block(X, F, "00.0%", vlabel, 60, vy, 960, "left")
        sub_y = vy + vh + 10
        sub_px = 48
    else:
        cx, cy = 1260.0, 545.0
        R = 322.0
        tw_ = 600.0
        th_html, th = _title(X, title, 110, 0, tw_)
        vh_html, vh, vpx = _value_block(X, F, "00.0%", vlabel, 110, 0, tw_, "left")
        tot = th + (30 if title else 0) + vh + 70
        y0 = max(110.0, 520 - tot / 2)
        th_html, th = _title(X, title, 110, y0, tw_)
        vy = y0 + th + (30 if title else 0)
        vh_html, vh, vpx = _value_block(X, F, "00.0%", vlabel, 110, vy, tw_, "left")
        sub_y = vy + vh + 18
        sub_px = 36
    html.append(th_html)
    html.append(vh_html)
    X.used_text.update("0123456789.%/³ 个体素格精确值" + sform + "≈")
    html.append(f'<div class="s7-l vx-sub" style="left:{60 if P else 110}px; top:{sub_y:.0f}px; font-size:{sub_px}px; color:var(--muted)"></div>')
    inner = (f'<canvas class="s7-cv vx-fl" width="{W}" height="{H}"></canvas><canvas class="s7-cv vx-cv" width="{W}" height="{H}"></canvas>' + "".join(html))
    s = _stage(X, cid, t, d, p, "vx", inner, S)

    # ---- timing
    land = min(d - 0.7, max(3.5, d * 0.72))
    if p.get("at") is not None:
        land = min(d - 0.6, max(3.0, _cue(X, p, "at", t, t + land) - t))
    fly0 = -0.5                    # frame 0: the cubes are already on their way in
    t_sw = land - 0.6
    ts = []
    span = (t_sw - 0.35) - 1.3
    for L in range(steps):
        ts.append(round(1.3 + span * L / max(1, steps), 3))
    if steps == 1:
        ts = [round(max(1.3, (1.3 + t_sw - 0.35) / 2), 3)]
    rng = random.Random(_seed(F, cid, shape))
    fly = []
    for q in range(levels[0]["count"]):
        if P:
            ang = rng.uniform(-0.15 * math.pi, 1.15 * math.pi)          # sides and below, clear of the readout
        else:
            ang = rng.uniform(-0.62 * math.pi, 0.62 * math.pi)          # right half, clear of the text column
        rad = rng.uniform(0.75, 1.15) * (math.hypot(W, H) / 2)
        sx = cx + math.cos(ang) * rad
        sy = cy + math.sin(ang) * rad * 0.8
        fly.append([_r(sx), _r(sy), round(rng.uniform(0.0, 0.32), 3), round(rng.uniform(-260, -60), 1), round(rng.uniform(-90, 90), 1)])
    shares = [round(lv["share"] * 100, 1) for lv in levels]
    subs = [f"{lv['count']} 个体素 / {lv['n']}³ 格" for lv in levels]
    exact_txt = value_txt or f"{exact * 100:.1f}%"
    subs.append(f"精确值 {sform} ≈ {exact * 100:.2f}%")
    X.used_text.update("".join(subs) + exact_txt)
    dark_face = _mix(base, "#000000", 0.55)
    lite_face = _mix(base, "#ffffff", 0.35)
    C = {"W": W, "H": H, "cx": cx, "cy": cy, "R": R, "lv": [{"n": lv["n"], "f": lv["flat"], "rm": lv["rm"]} for lv in levels], "fly": fly, "fly0": fly0,
         "ts": ts, "tsw": round(t_sw, 3), "land": round(land, 3), "mesh": [] if shape == "sphere" else _mesh(shape), "shares": shares, "subs": subs, "exact": exact_txt,
         "base": base, "dk": dark_face, "lt": lite_face, "fg": S["fg"], "bg": S["bg"], "mark": S["mark"], "dark": S["dark"], "P": P}
    js = r"""
const cf=q('.vx-fl'), gf=cf.getContext('2d'), cv=q('.vx-cv'), g=cv.getContext('2d'); const VV=q('.s7-vv'), VN=q('.s7-vn'), SUB=q('.vx-sub');
const off=mk(C.W,C.H), go=off.getContext('2d');
const dk=rgb(C.dk), lt=rgb(C.lt), fgc=rgb(C.fg);
const NRM=[[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]];
const FACEV=[[[1,-1,-1],[1,1,-1],[1,1,1],[1,-1,1]],[[-1,-1,1],[-1,1,1],[-1,1,-1],[-1,-1,-1]],[[-1,1,-1],[-1,1,1],[1,1,1],[1,1,-1]],[[-1,-1,1],[-1,-1,-1],[1,-1,-1],[1,-1,1]],[[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]],[[1,-1,-1],[-1,-1,-1],[-1,1,-1],[1,1,-1]]];
const L0=[-0.45,0.72,0.52]; { const l=Math.hypot(...L0); L0[0]/=l; L0[1]/=l; L0[2]/=l; }
if(!C.mesh.length){ const nu=120, nv=60, pt=(a,b)=>[Math.cos(b)*Math.cos(a),Math.sin(b),Math.cos(b)*Math.sin(a)]; const A2=2*Math.PI/nu, B2=Math.PI/nv;
  for(let a=0;a<nu;a++) for(let b=0;b<nv;b++){ const a0=a*A2, b0=b*B2-Math.PI/2; C.mesh.push([[pt(a0,b0),pt(a0+A2,b0),pt(a0+A2,b0+B2),pt(a0,b0+B2)],pt(a0+A2/2,b0+B2/2)]); } }
let cam=null;
const setCam=(T)=>{ const yw=(-34+6.5*T)*Math.PI/180, pt=24*Math.PI/180; cam={cy:Math.cos(yw),sy:Math.sin(yw),cp:Math.cos(pt),sp:Math.sin(pt)}; };
const tr=(x,y,z)=>{ const x1=x*cam.cy+z*cam.sy, z1=-x*cam.sy+z*cam.cy; const y2=y*cam.cp-z1*cam.sp, z2=y*cam.sp+z1*cam.cp; return [x1,y2,z2]; };
const shade=(n,rim)=>{ const d_=Math.max(0,n[0]*L0[0]+n[1]*L0[1]+n[2]*L0[2]); const k=0.25+0.75*d_; let c=[dk[0]+(lt[0]-dk[0])*k, dk[1]+(lt[1]-dk[1])*k, dk[2]+(lt[2]-dk[2])*k];
  if(rim>0){ const r=Math.pow(1-Math.max(0,n[2]),2.2)*rim; c=c.map(v=>v+(255-v)*r); } return 'rgb('+(c[0]|0)+','+(c[1]|0)+','+(c[2]|0)+')'; };
// the three visible faces of a cube at the current camera: offsets (unit half-size) + colours
const cubeFaces=()=>{ const out=[]; for(let f=0;f<6;f++){ const n=tr(...NRM[f]); if(n[2]<=1e-4) continue; out.push({f, col:shade(n,0), edge:'rgba('+dk.map(v=>v*0.6|0).join(',')+',', v:FACEV[f].map(p=>tr(...p))}); } return out; };
const drawCube=(F_,sx,sy,hs,mask,ew)=>{ for(const fc of F_){ if(mask!==undefined&&!(mask&(1<<fc.f))) continue; g.beginPath();
    for(let i=0;i<4;i++){ const v=fc.v[i]; const x=sx+v[0]*hs, y=sy-v[1]*hs; if(i) g.lineTo(x,y); else g.moveTo(x,y); } g.closePath(); g.fillStyle=fc.col; g.fill();
    if(ew>0){ g.strokeStyle=fc.edge+ew.toFixed(2)+')'; g.lineWidth=C.P?2:1.6; g.stroke(); } } };
const cell=(n,i,j,k)=>{ const s=2/n; return [-1+(i+0.5)*s,-1+(j+0.5)*s,-1+(k+0.5)*s]; };
const floor=(T)=>{ gf.clearRect(0,0,C.W,C.H); const yb=-1.04; gf.lineWidth=C.P?2:1.6;
  for(let a=-8;a<=8;a++){ for(const dir of [0,1]){ gf.beginPath(); let first=true;
      for(let b=-80;b<=80;b++){ const u=b/10; const x=dir?a*0.5:u, z=dir?u:a*0.5; const p_=tr(x,yb,z); const sx=C.cx+p_[0]*C.R, sy=C.cy-p_[1]*C.R; if(first){ gf.moveTo(sx,sy); first=false; } else gf.lineTo(sx,sy); }
      const fade=Math.max(0,1-Math.abs(a)/9); gf.strokeStyle='rgba('+fgc.join(',')+','+((C.P?0.3:0.2)*fade).toFixed(3)+')'; gf.stroke(); } }
  const sh=gf.createRadialGradient(C.cx,C.cy+C.R*1.0,10,C.cx,C.cy+C.R*1.0,C.R*1.25); sh.addColorStop(0,'rgba(0,0,0,'+(C.dark?0.55:0.22)+')'); sh.addColorStop(1,'rgba(0,0,0,0)');
  gf.save(); gf.translate(C.cx,C.cy+C.R*0.98); gf.scale(1,0.36); gf.translate(-C.cx,-(C.cy+C.R*0.98)); gf.fillStyle=sh; gf.beginPath(); gf.arc(C.cx,C.cy+C.R*0.98,C.R*1.25,0,7); gf.fill(); gf.restore();
  // dashed bounding box, the frame the shares are measured against
  const E=[[-1,-1,-1],[1,-1,-1],[1,-1,1],[-1,-1,1],[-1,1,-1],[1,1,-1],[1,1,1],[-1,1,1]].map(p=>{ const q_=tr(...p); return [C.cx+q_[0]*C.R*1.04, C.cy-q_[1]*C.R*1.04]; });
  gf.setLineDash([10,10]); gf.strokeStyle='rgba('+fgc.join(',')+',0.38)'; gf.lineWidth=C.P?2.5:2; gf.beginPath();
  for(const e of [[0,1],[1,2],[2,3],[3,0],[4,5],[5,6],[6,7],[7,4],[0,4],[1,5],[2,6],[3,7]]){ gf.moveTo(...E[e[0]]); gf.lineTo(...E[e[1]]); } gf.stroke(); gf.setLineDash([]); };
const smooth=(gx,rim)=>{ const fs=[]; for(const fc of C.mesh){ const n=tr(...fc[1]); if(n[2]<=0) continue; const vs=fc[0].map(p=>tr(...p)); let z=0; for(const v of vs) z+=v[2]; fs.push([z/vs.length,vs,n]); }
  fs.sort((a,b)=>a[0]-b[0]); for(const f_ of fs){ gx.beginPath(); f_[1].forEach((v,i)=>{ const x=C.cx+v[0]*C.R, y=C.cy-v[1]*C.R; if(i) gx.lineTo(x,y); else gx.moveTo(x,y); }); gx.closePath();
    const col=shade(f_[2],rim); gx.fillStyle=col; gx.strokeStyle=col; gx.lineWidth=1.2; gx.fill(); gx.stroke(); } };
let lastLv=-1;
const draw=(T)=>{ setCam(T); floor(T); g.clearRect(0,0,C.W,C.H); const F_=cubeFaces();
  let lv=0; for(let i=0;i<C.ts.length;i++) if(T>=C.ts[i]) lv=i+1;
  const n=C.lv[lv].n, hs=C.R/n, list=C.lv[lv].f, cnt=list.length/4;
  const items=[];
  if(lv===0){ for(let q_=0;q_<cnt;q_++){ const c=cell(n,list[q_*4],list[q_*4+1],list[q_*4+2]); const p_=tr(...c); const fx=C.fly[q_]; const u=e5((T-C.fly0-fx[2])/0.58);
      const tx=C.cx+p_[0]*C.R, ty=C.cy-p_[1]*C.R; const mx=(fx[0]+tx)/2, my=(fx[1]+ty)/2+fx[3]; const a=1-u;
      const x=a*a*fx[0]+2*a*u*mx+u*u*tx, y=a*a*fx[1]+2*a*u*my+u*u*ty; items.push([p_[2]+(1-u)*3, x, y, hs*(0.62+0.38*u), u<1?undefined:list[q_*4+3], u]); } }
  else { const u=T-C.ts[lv-1]; const gap=u<0.067?0.34:0.34*(1-eio((u-0.067)/0.233)); const pn=C.lv[lv-1].n; const pset=new Set(); const pl=C.lv[lv-1].f; for(let i=0;i<pl.length;i+=4) pset.add(pl[i]+','+pl[i+1]+','+pl[i+2]);
    for(let q_=0;q_<cnt;q_++){ const i=list[q_*4], j=list[q_*4+1], k=list[q_*4+2]; const c=cell(n,i,j,k); const pi=i>>1, pj=j>>1, pk=k>>1; const has=pset.has(pi+','+pj+','+pk);
      let pos=c, sc=1; if(has){ const pc=cell(pn,pi,pj,pk); pos=[pc[0]+(c[0]-pc[0])*(1+gap*2), pc[1]+(c[1]-pc[1])*(1+gap*2), pc[2]+(c[2]-pc[2])*(1+gap*2)]; } else sc=eo(u/0.2);
      const p_=tr(...pos); items.push([p_[2], C.cx+p_[0]*C.R, C.cy-p_[1]*C.R, hs*sc, gap>0.01?undefined:list[q_*4+3], 1]); }
    const rm=C.lv[lv].rm, sr=1-eo(u/0.16); if(sr>0) for(let q_=0;q_<rm.length;q_+=3){ const c=cell(n,rm[q_],rm[q_+1],rm[q_+2]); const pc=cell(pn,rm[q_]>>1,rm[q_+1]>>1,rm[q_+2]>>1);
      const pos=[pc[0]+(c[0]-pc[0])*(1+gap*2), pc[1]+(c[1]-pc[1])*(1+gap*2)-(1-sr)*0.15, pc[2]+(c[2]-pc[2])*(1+gap*2)]; const p_=tr(...pos); items.push([p_[2], C.cx+p_[0]*C.R, C.cy-p_[1]*C.R, hs*sr, undefined, 1]); } }
  items.sort((a,b)=>a[0]-b[0]); const ew=lv===0?0.9:(lv===1?0.55:0.3);
  for(const it of items){ if(it[3]<0.5) continue; drawCube(F_,it[1],it[2],it[3],it[4],ew); }
  // the light sweep: left of it the staircase is gone and the smooth solid shows, rim-lit
  const sw=eio((T-C.tsw)/0.6); if(T>=C.tsw){ const x0=C.cx-C.R*1.8, x1=C.cx+C.R*1.8, xs=x0+(x1-x0)*sw; g.clearRect(0,0,xs,C.H);
    go.clearRect(0,0,C.W,C.H); const rim=0.55*Math.exp(-Math.max(0,T-C.land)*1.6)+0.12; smooth(go,rim); g.drawImage(off,0,0,xs,C.H,0,0,xs,C.H);
    if(sw<1){ const gr=g.createLinearGradient(xs-90,0,xs+20,0); gr.addColorStop(0,'rgba(255,255,255,0)'); gr.addColorStop(0.8,'rgba(255,255,255,0.55)'); gr.addColorStop(1,'rgba(255,255,255,0)');
      g.save(); g.globalCompositeOperation='source-atop'; g.fillStyle=gr; g.fillRect(xs-90,0,110,C.H); g.restore(); } }
  // readout: share of the box at this resolution, rolling from the previous value; exact at the landing
  const stage=T>=C.land?C.shares.length:lv; let txt, k_=0;
  if(stage>=C.shares.length){ txt=C.exact; k_=T-C.land; }
  else { const t0=lv===0?C.fly0+0.6:C.ts[lv-1]; const prev=lv===0?0:C.shares[lv-1]; const u=eo((T-t0)/0.3); txt=fmt(prev+(C.shares[lv]-prev)*u,1)+'%'; k_=T-t0; }
  if(VV){ VV.textContent=txt; const b=k_>=0&&k_<0.4?Math.exp(-k_*9):0; VN.style.translate='0 '+(-b*10).toFixed(1)+'px'; }
  if(SUB) SUB.textContent=C.subs[Math.min(stage,C.subs.length-1)];
};
"""
    _driver(X, s, t, d, C, js)
    if th_html:
        X.tw(f'tl.fromTo("{s} .s7-t .sl", {{y:20, opacity:0.8}}, {{y:0, opacity:1, duration:0.45, ease:"power3.out", stagger:0.07, immediateRender:true}}, {t + 0.02:.3f});')
    X.sfx(t, "whoosh_soft", 0.3)
    X.sfx(t + 0.3, "tick", 0.3, at="hit")
    for tt in ts:
        X.sfx(t + tt, "click", 0.4, at="hit")
    X.sfx(t + land, "hit", 0.45, at="hit")


FX = {"sequence_lanes": sequence_lanes, "loop_flow": loop_flow, "gravity_lens": gravity_lens,
      "wave_interference": wave_interference, "paper_puppet": paper_puppet, "voxel_resolve": voxel_resolve}
