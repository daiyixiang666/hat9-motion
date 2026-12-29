"""fx7 ambient · six living backgrounds that carry one foreground message (a title + a key number, or one sentence):
aurora_band · constellation_form · rising_dust · geo_drift · marble_flow · orb_tunnel.

aurora_band         one tilted band of soft light (pre-blurred once, only moved) with curtain streaks drifting through it,
                    a fainter second band lagging 30 %; it swells once when the number lands
constellation_form  a drifting field of dots joined by proximity lines; on the cue the dots migrate to the outline of the
                    key number (or an SVG icon), the contour lines brighten and the solid shape fills in
rising_dust         dust / bokeh rising through soft light at three depths (near: large and soft, far: tiny and sharp);
                    the light swells and the air lifts once on the cue; dimmed inside the text pockets
geo_drift           two layers of huge thin geometric outlines (rings, arcs, polar grid or the user's mark) turning slowly in
                    opposite directions, cropped by the frame; on the cue a rotation kick and the accent arc closes
marble_flow         a slow domain-warped marble in the style colours (computed per pixel at a third of the resolution);
                    a ripple runs out from the number when it lands
orb_tunnel          in darkness a point blooms into nested glowing outlines; a bright orb leads the camera through them;
                    the last layer opens like an iris on the headline, which then holds

The system fills the whole frame from the first frame and keeps moving calmly (nothing changes faster than ~2 Hz);
foreground text sits on a soft plate of the style's paper colour whose strength is computed so the text reads at
>= 4.5:1 over the brightest colour the system can put behind it. Every frame is a pure function of the time inside the
beat (one proxy tween redraws from the timeline time); all randomness is seeded. Colours come only from the style tokens.
"""
import hashlib
import importlib.util
import json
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

CSS = r"""
.a7-root { position:absolute; inset:0; overflow:hidden; }
.a7-root canvas.a7-cv { position:absolute; left:0; top:0; }
.a7-root .a7-t { position:absolute; font-family:var(--f-display); font-weight:900; line-height:1.18; text-align:center; white-space:nowrap; }
.a7-root .a7-s { position:absolute; font-family:var(--f-display); font-weight:900; line-height:1.2; text-align:center; white-space:nowrap; }
.a7-root .a7-l { position:absolute; font-family:var(--f-body); font-weight:700; line-height:1.25; text-align:center; white-space:nowrap; }
.a7-root .a7-t .sl, .a7-root .a7-s .sl, .a7-root .a7-l .sl { display:block; white-space:nowrap; }
.a7-root .a7-n { position:absolute; font-family:var(--f-num, var(--f-display)); font-weight:900; line-height:1; text-align:center; white-space:nowrap; font-variant-numeric:tabular-nums; letter-spacing:-.02em; transform-origin:50% 60%; }
.a7-root .a7-n .u { font-family:var(--f-display); font-weight:900; letter-spacing:0; }
.a7-root .a7-fl { position:absolute; left:0; top:0; opacity:0; white-space:nowrap; pointer-events:none; font-size:12px; }
.a7-root svg.a7-path { position:absolute; left:0; top:0; width:10px; height:10px; opacity:0; pointer-events:none; }
"""


def _css(X):
    X.css("fx-a7", CSS)


def _warn(msg):
    print(f"warning: {msg}", file=sys.stderr)


def _err(fx, msg):
    raise SystemExit(f"{fx}：{msg}")


# ------------------------------------------------------------------------------------------------ colour helpers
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


def _hx(c, dflt="#808080"):
    """any readable colour → '#rrggbb'."""
    rgb = _hex(c)
    if rgb is None:
        rgb = _hex(dflt)
    return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"


def _mix(a, b, w):
    ca = _hex(a) or (128, 128, 128)
    cb = _hex(b) or (128, 128, 128)
    r = []
    for i in range(3):
        r.append(int(round(ca[i] + (cb[i] - ca[i]) * w)))
    return f"#{r[0]:02x}{r[1]:02x}{r[2]:02x}"


def _screen(a, b, w):
    """colour b laid over a with blend 'screen' at opacity w."""
    ca = _hex(a) or (0, 0, 0)
    cb = _hex(b) or (0, 0, 0)
    r = []
    for i in range(3):
        x = ca[i] / 255.0
        y = cb[i] / 255.0
        s = 1 - (1 - x) * (1 - y)
        r.append(int(round(255 * (x + (s - x) * w))))
    return f"#{r[0]:02x}{r[1]:02x}{r[2]:02x}"


def _add(a, b, w):
    """colour b added (blend 'lighter') over a at opacity w."""
    ca = _hex(a) or (0, 0, 0)
    cb = _hex(b) or (0, 0, 0)
    r = []
    for i in range(3):
        r.append(min(255, int(round(ca[i] + cb[i] * w))))
    return f"#{r[0]:02x}{r[1]:02x}{r[2]:02x}"


def _multiply(a, b, w):
    ca = _hex(a) or (255, 255, 255)
    cb = _hex(b) or (255, 255, 255)
    r = []
    for i in range(3):
        m = ca[i] * cb[i] / 255.0
        r.append(int(round(ca[i] + (m - ca[i]) * w)))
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
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def _plate_alpha(ink, paper, worsts, target=4.8):
    """the least opacity of a `paper` plate that makes `ink` read at >= target over every colour in `worsts`
    (the brightest / most saturated colours the system can put behind the text)."""
    for k in range(0, 41):
        a = k / 40.0
        ok = True
        for w in worsts:
            if _contrast(ink, _mix(w, paper, a)) < target:
                ok = False
                break
        if ok:
            return round(a, 3)
    return 1.0


def _style(X, p):
    """(palette dict with bg fg muted accent accent2 card, dark?)."""
    pal = dict(A.pal(X, p))
    tok = X.S.get("tokens", {})
    a2 = tok.get("accent2")
    if not a2 or _hex(a2) is None or _hex(a2) == _hex(pal.get("accent")) or _hex(a2) == _hex(pal.get("fg")):
        a2 = _mix(pal.get("accent", "#e2321f"), "#ffd25a", 0.55)
    out = {}
    for key in ("bg", "fg", "muted", "accent", "card"):
        out[key] = _hx(pal.get(key), {"bg": "#f0ece3", "fg": "#111111", "muted": "#625d56", "accent": "#e2321f", "card": "#fbfaf6"}[key])
    out["accent2"] = _hx(a2)
    dark = _lum(out["bg"]) < 0.25
    return out, dark


def _colors_param(F_, p, key, n, dflt):
    """a list of n colours from p[key] (a list or one colour), else dflt; unreadable colours are an error."""
    v = p.get(key)
    if v is None or v == "" or v == []:
        return list(dflt)
    if isinstance(v, str):
        v = [v]
    if not isinstance(v, (list, tuple)):
        _err(F_, f"`{key}` 应该是颜色列表，如 [\"#e2321f\", \"#f5d63d\"]，现在是 {v!r}")
    out = []
    for c in v:
        if _hex(c) is None:
            _err(F_, f"`{key}` 里的 {c!r} 不是颜色（写 #rrggbb）")
        out.append(_hx(c))
    while len(out) < n:
        out.append(dflt[len(out) % len(dflt)])
    return out[:n]


def _num_param(F_, p, key, dflt, lo, hi):
    v = A.number(F_, p, key, dflt)
    if v < lo or v > hi:
        _warn(f"{F_}: `{key}` = {v:g} is outside {lo:g}–{hi:g}; clamped")
        v = max(lo, min(hi, v))
    return v


# ------------------------------------------------------------------------------------------------ text helpers
def _esc(s):
    return str(s).replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")


def _fit(text, w, max_px, min_px, lines=1, lh=1.18):
    f = FT.fit_text(A.strip(text), w, max_px * lh * lines + 1, max_px, min_px, lh=lh, max_lines=lines)
    return f.px, f.lines


def _ellipsize(lines, w, px):
    out = []
    for ln in lines:
        if FT.width(A.strip(ln)) * px <= w + 1:
            out.append(ln)
            continue
        cut = ln
        while cut and FT.width(A.strip(cut) + "…") * px > w:
            cut = cut[:-1]
        _warn(f"text too long, shortened: {ln!r} → {cut + '…'!r}")
        out.append(cut + "…")
    return out


def _split(text, w, max_px, min_px, lines=3, lh=1.18):
    """text with optional "|" line breaks → (px, [lines]); see fit.page_lines."""
    s = str(text or "").strip()
    if not s:
        return max_px, []
    px, out = FT.page_lines(s, w, max_px, min_px, lines, lh)
    return px, _ellipsize(out, w, px)


def _lines(X, lines):
    out = ""
    for ln in lines:
        out += f'<span class="sl">{X.rich(ln)}</span>'
    return out


def _numem(s):
    """width of a number string in em of the number face."""
    em = 0.0
    for ch in str(s):
        if ch.isdigit():
            em += 0.62
        elif ch in ",.":
            em += 0.3
        elif ch in "+-%":
            em += 0.6
        elif ch == " ":
            em += 0.28
        else:
            em += FT.width(ch)
    return em


def _fmt_value(F_, raw):
    if isinstance(raw, bool):
        _err(F_, f"`value` 应该是数字或很短的文字，现在是 {raw!r}")
    if isinstance(raw, (int, float)):
        v = float(raw)
        if abs(v) >= 10000:
            return A.fmt(v)
        if abs(v - round(v)) < 1e-9:
            return str(int(round(v)))
        return A.fmt(v)
    return str(raw).strip()


def _fonts_html(texts):
    """invisible spans that make the browser load the faces the canvas text uses (render waits for document.fonts)."""
    out = ""
    joined = _esc("".join(sorted(set("".join(str(t) for t in texts if t)))))[:400]
    for fam in ("var(--f-display)", "var(--f-num, var(--f-display))"):
        out += f'<span class="a7-fl" aria-hidden="true" data-safe="ignore" style="font-family:{fam}; font-weight:900">{joined or "0123456789"}</span>'
    return out


def _seed(*parts):
    h = hashlib.md5("|".join(str(x) for x in parts).encode("utf-8")).hexdigest()
    return int(h[:8], 16)


def _cue(X, p, t, d, val, dflt_off, lo_off, hi_back=0.8):
    """the landing moment: p.at / p.cue ("@词" or seconds into the beat), else when the narration says the value,
    else t + dflt_off; kept inside [t + lo_off, t + d - hi_back]."""
    v = p.get("at")
    if v is None:
        v = p.get("cue")
    dflt = t + dflt_off
    if v is None and val:
        try:
            s = X.spoken_at(str(val), t, t + d)
        except Exception:  # noqa: BLE001
            s = None
        if s is not None:
            dflt = s
    land = K.U.when(X, v, t, dflt)
    land = max(t + lo_off, min(land, t + d - hi_back))
    return land


# ------------------------------------------------------------------------------------------------ the foreground
def _fore(X, F_, t, p, ink, numcol, opt=None):
    """layout of the foreground message → dict(html, boxes, info). Title (>= 96 px in 9:16), then the key number
    (>= 260 px in 9:16, >= 160 px in 16:9) or one sentence (>= 96 px), then a label (>= 44 px / 34 px).
    opt: cy (centre of the block), tw (text width), num_canvas (the number is drawn by the system, not the DOM),
    ylo / yhi (vertical limits), fmax (largest number size)."""
    opt = opt or {}
    P = X.portrait
    W, H = X.W, X.H
    title = str(p.get("title") or p.get("kicker") or "").strip()
    text = str(p.get("text") or "").strip()
    label = str(p.get("label") or p.get("note") or "").strip()
    unit = str(p.get("unit") or "").strip()
    raw = p.get("value")
    if raw is None:
        raw = p.get("number")
    val = ""
    if raw is not None and str(raw).strip() != "":
        val = _fmt_value(F_, raw)
        if len(val) > 8:
            _err(F_, f"`value` 最多 8 个字符（它是画面主角，要够大），现在是 {val!r}；长的说法请用 `text`")
    if not opt.get("allow_empty"):
        if not (val or text or title):
            A.need(F_, t, p, ["value（关键数字，如 55）或 text（一句话），可加 title（标题）"])
    if val and text:
        _err(F_, "`value` 和 `text` 二选一：一个关键数字，或者一句话")
    if FT.text_size(text) > 36:
        _err(F_, f"`text` 最多 36 个字（背景上的一句话要够大），现在是 {FT.text_size(text)} 个（两个英文字母算一个）")
    if FT.text_size(title) > 24:
        _err(F_, f"`title` 最多 24 个字，现在是 {FT.text_size(title)} 个（两个英文字母算一个）")
    tw = opt.get("tw", 840 if P else 1400)
    cx = opt.get("cx", W / 2)
    gap = 40 if P else 28
    blocks = []
    if title:
        tpx, tl = _split(title, tw, opt.get("tmax", 104 if P else 80), 96 if P else 56, 2, 1.18)
        blocks.append(("t", tpx * 1.18 * len(tl), (tpx, tl)))
    if val:
        em = _numem(val)
        uem = (FT.width(unit) * 0.34 + 0.07) if unit else 0.0
        fmax = opt.get("fmax", 380 if P else 340)
        fmin = 260 if P else 160
        fs = min(fmax, tw / ((em + uem) * 1.08))
        below = False
        if unit and (fs < fmin or opt.get("num_canvas")):
            below = True
            fs = min(fmax, tw / (em * 1.08))
        if fs < (200 if P else 130):
            _err(F_, f"`value` {val!r} 太长，放不下够大的字号；最多约 5 位数字，单位写进 `unit`")
        if fs < fmin:
            _warn(f"{F_}: value {val!r} is long; the number is {fs:.0f} px (wanted ≥ {fmin})")
        ufs = max(72 if P else 48, fs * 0.34)
        hgt = fs
        if below:
            ufs = min(96 if P else 64, tw / max(0.5, FT.width(unit)))
            hgt = fs + gap * 0.4 + ufs * 1.2
        blocks.append(("n", hgt, (fs, ufs, below, em)))
    if text:
        spx, sl = _split(text, tw, opt.get("smax", 132 if P else 112), 96 if P else 72, 3, 1.2)
        blocks.append(("s", spx * 1.2 * len(sl), (spx, sl)))
    if label:
        lpx, ll = _split(label, tw, 56 if P else 46, 44 if P else 34, 2, 1.25)
        blocks.append(("l", lpx * 1.25 * len(ll), (lpx, ll)))
    total = 0.0
    for b in blocks:
        total += b[1]
    total += gap * max(0, len(blocks) - 1)
    ylo = opt.get("ylo", 300 if P else 110)
    yhi = opt.get("yhi", 1300 if P else 990)
    cy = opt.get("cy", 790 if P else 540)
    y = cy - total / 2
    if y + total > yhi:
        y = yhi - total
    if y < ylo:
        y = ylo
    html = ""
    boxes = []
    info = {"val": val, "unit": unit, "fs": 0, "num_box": None, "text": text, "title": title, "label": label}
    for kind, hgt, dat in blocks:
        if kind == "t":
            tpx, tl = dat
            lw = 10.0
            for ln in tl:
                lw = max(lw, FT.width(A.strip(ln)) * tpx)
            html += (f'<div class="a7-t" style="left:{cx - tw / 2:.0f}px; top:{y:.0f}px; width:{tw:.0f}px; font-size:{tpx:.0f}px; color:{ink}">'
                     f'{_lines(X, tl)}</div>')
            boxes.append([round(cx - lw / 2), round(y), round(lw), round(hgt)])
            info["title_px"] = round(tpx)
        elif kind == "n":
            fs, ufs, below, em = dat
            info["fs"] = round(fs, 1)
            nw = fs * em * 1.08
            if unit and not below:
                nw += ufs * FT.width(unit) + fs * 0.07
            nw = min(nw, tw)
            info["num_box"] = [round(cx - nw / 2), round(y), round(nw), round(fs)]
            info["num_cx"] = round(cx, 1)
            info["num_base"] = round(y + fs * 0.86, 1)
            if not opt.get("num_canvas"):
                us = ""
                if unit and not below:
                    us = f'<span class="u" style="font-size:{ufs:.0f}px; margin-left:{fs * 0.07:.0f}px">{X.rich(unit)}</span>'
                html += (f'<div class="a7-n" style="left:{cx - nw / 2:.0f}px; top:{y:.0f}px; width:{nw:.0f}px; height:{fs:.0f}px; font-size:{fs:.0f}px; color:{numcol}">'
                         f'{_esc(val)}{us}</div>')
            boxes.append([round(cx - nw / 2), round(y), round(nw), round(fs)])
            if unit and below:
                uy = y + fs + gap * 0.4
                uw = FT.width(A.strip(unit)) * ufs
                html += (f'<div class="a7-l a7-ub" style="left:{cx - tw / 2:.0f}px; top:{uy:.0f}px; width:{tw:.0f}px; font-size:{ufs:.0f}px; color:{numcol}; font-family:var(--f-display); font-weight:900">'
                         f'<span class="sl">{X.rich(unit)}</span></div>')
                boxes.append([round(cx - uw / 2), round(uy), round(uw), round(ufs * 1.2)])
            info["unit_px"] = round(ufs)
        elif kind == "s":
            spx, sl = dat
            lw = 10.0
            for ln in sl:
                lw = max(lw, FT.width(A.strip(ln)) * spx)
            html += (f'<div class="a7-s" style="left:{cx - tw / 2:.0f}px; top:{y:.0f}px; width:{tw:.0f}px; font-size:{spx:.0f}px; color:{ink}">'
                     f'{_lines(X, sl)}</div>')
            boxes.append([round(cx - lw / 2), round(y), round(lw), round(hgt)])
            info["text_px"] = round(spx)
        else:
            lpx, ll = dat
            lw = 10.0
            for ln in ll:
                lw = max(lw, FT.width(A.strip(ln)) * lpx)
            html += (f'<div class="a7-l" style="left:{cx - tw / 2:.0f}px; top:{y:.0f}px; width:{tw:.0f}px; font-size:{lpx:.0f}px; color:{ink}">'
                     f'{_lines(X, ll)}</div>')
            boxes.append([round(cx - lw / 2), round(y), round(lw), round(hgt)])
            info["label_px"] = round(lpx)
        y += hgt + gap
    info["top"] = round(boxes[0][1]) if boxes else round(cy)
    info["bottom"] = round(y - gap) if boxes else round(cy)
    return {"html": html, "boxes": boxes, "info": info}


def _numcol(pal, behind, ink):
    """the accent for the key number when it reads >= 4.5:1 on everything that can be behind it (one colour or a
    list), else the ink."""
    if isinstance(behind, str):
        behind = [behind]
    for c in (pal["accent"], pal["accent2"]):
        ok = True
        for b in behind:
            if _contrast(c, b) < 4.5:
                ok = False
                break
        if ok:
            return c
    return ink


# ------------------------------------------------------------------------------------------------ JS plumbing
PRE = r"""
const cl=(x,a,b)=>Math.max(a,Math.min(b,x)); const c01=x=>cl(x,0,1); const lerp=(a,b,u)=>a+(b-a)*u;
const ss=(a,b,x)=>{const u=c01((x-a)/(b-a)); return u*u*(3-2*u);};
const eo=u=>1-Math.pow(1-c01(u),3); const e5=u=>1-Math.pow(1-c01(u),5);
const ei=u=>{u=c01(u); return u<.5?4*u*u*u:1-Math.pow(-2*u+2,3)/2;};
const bump=(T,a,up,down)=>{ if(T<a) return 0; const x=T-a; if(x<up) return ss(0,up,x); return Math.exp(-(x-up)/down); };
const RNG=(s)=>{ let a=s>>>0; return ()=>{ a=(a+0x6D2B79F5)>>>0; let t=a; t=Math.imul(t^(t>>>15),t|1); t^=t+Math.imul(t^(t>>>7),t|61); return ((t^(t>>>14))>>>0)/4294967296; }; };
const mk=(w,h)=>{ const c=document.createElement('canvas'); c.width=Math.max(1,Math.round(w)); c.height=Math.max(1,Math.round(h)); return c; };
const rgb=(h)=>{ h=String(h).replace('#',''); if(h.length===3) h=h.split('').map(x=>x+x).join(''); return [parseInt(h.slice(0,2),16),parseInt(h.slice(2,4),16),parseInt(h.slice(4,6),16)]; };
const rgba=(h,a)=>{ const c=rgb(h); return 'rgba('+c[0]+','+c[1]+','+c[2]+','+(+cl(a,0,1)).toFixed(3)+')'; };
const CS=getComputedStyle(R); const FAM=(r)=>{ const v=CS.getPropertyValue('--f-'+r).trim(); return v||CS.getPropertyValue('--f-display').trim()||'sans-serif'; };
const cv=q('.a7-cv'); cv.width=C.W; cv.height=C.H; cv.style.width=C.W+'px'; cv.style.height=C.H+'px'; const g=cv.getContext('2d');
const GR=(()=>{ const c=mk(256,256), x=c.getContext('2d'), id=x.createImageData(256,256), r=RNG((C.SEED^40503)>>>0); for(let i=0;i<65536;i++){ const v=Math.floor(r()*255); id.data[i*4]=v; id.data[i*4+1]=v; id.data[i*4+2]=v; id.data[i*4+3]=255; } x.putImageData(id,0,0); return c; })();
const GRP=g.createPattern(GR,'repeat');
const grain=(T,a)=>{ if(!(a>0)) return; g.save(); g.globalAlpha=a; g.globalCompositeOperation='overlay'; g.translate(-((T*9)%256), -((T*5)%256)); g.fillStyle=GRP; g.fillRect(0,0,C.W+256,C.H+256); g.restore(); };
const PL=(()=>{ if(!C.PA||!C.BOX||!C.BOX.length) return null; const pd=C.PPAD, tmp=mk(C.W,C.H), y=tmp.getContext('2d'); y.fillStyle=C.PAPER;
 for(const b of C.BOX){ y.beginPath(); y.roundRect(b[0]-pd*1.15,b[1]-pd*0.8,b[2]+pd*2.3,b[3]+pd*1.6,pd*0.9); y.fill(); }
 const c=mk(C.W,C.H), x=c.getContext('2d'); x.filter='blur('+(pd*0.42).toFixed(1)+'px)'; x.drawImage(tmp,0,0); x.filter='none'; return c; })();
const plate=(a)=>{ if(!PL||!(a>0)) return; g.save(); g.globalAlpha=cl(C.PA*a,0,1); g.drawImage(PL,0,0); g.restore(); };
const ET=q('.a7-t'), EN=q('.a7-n'), ES=q('.a7-s'), ELs=qa('.a7-l');
const st=(e,u,dy,sc)=>{ if(!e) return; e.style.opacity=u.toFixed(3); e.style.transform='translateY('+((1-u)*dy).toFixed(1)+'px)'+(sc?' scale('+sc.toFixed(4)+')':''); };
const fore=(T)=>{ const ut=eo((T-C.T0)/0.55); st(ET, ut, 26); const un=eo((T-(C.TC+(C.FD||0)-0.42))/0.55); st(EN, un, 44, 1.05-0.05*un); st(ES, un, 34);
 const ul=eo((T-(C.TC+(C.FD||0)+0.08))/0.5); for(const e of ELs) st(e, ul, 20); return Math.max(ET?ut:0, un); };
"""


def _driver(X, s, t, d, C, js):
    """one proxy tween over the whole beat; `js` defines draw(T) (T = seconds into the beat)."""
    code = ("(()=>{const R=document.querySelector(\"" + s + "\"); if(!R) return; const q=c=>R.querySelector(c); const qa=c=>Array.from(R.querySelectorAll(c));"
            + "const C=" + json.dumps(C, ensure_ascii=False) + ";" + PRE + js +
            f"const V={{ph:0}}; try{{draw(0);}}catch(e){{}} tl.fromTo(V,{{ph:0}},{{ph:{d:.3f},duration:{d:.3f},ease:\"none\",immediateRender:false,onUpdate:()=>draw(V.ph)}},{t:.3f});}})();")
    X.tw(code)


def _base_cfg(X, F_, cid, t, d, land, fore, paper, pa, seed_extra=""):
    P = X.portrait
    return {"W": X.W, "H": X.H, "P": 1 if P else 0, "D": round(d, 3), "TC": round(land - t, 3), "T0": 0.05,
            "SEED": _seed(F_, cid, seed_extra), "BOX": fore["boxes"], "PAPER": paper, "PA": pa,
            "PPAD": 64 if P else 52}


def _stage(X, cid, t, d, p, cls, inner, fore):
    _css(X)
    body = f'<div class="f2-body a7-root {cls}"><canvas class="a7-cv"></canvas>{inner}<div class="a7-fg">{fore["html"]}</div></div>'
    s, _k = A.stage(X, cid, t, d, p, body)
    return s


# ================================================================================================ aurora_band
def aurora_band(X, cid, t, d, p):
    """极光带 Aurora band: one tilted elliptical band of soft light (pre-blurred once, then only moved) lies across the
    upper frame; curtain streaks drift through it, a fainter second band lags 30 % lower down. The band travels
    −14 → +14 px and tilts 2° over the beat and stretches a little; when the key number lands it swells once and
    settles. Grain 0.05 on top. 9:16: band in the top third behind the title, the second band low in the frame.
    16:9: across the top half."""
    F_ = "aurora_band"
    P = X.portrait
    W, H = X.W, X.H
    pal, dark = _style(X, p)
    bg, fg = pal["bg"], pal["fg"]
    cols = _colors_param(F_, p, "colors", 2, [pal["accent"], pal["accent2"]])
    inten = _num_param(F_, p, "intensity", 0.35, 0.1, 0.8)
    yb = _num_param(F_, p, "y", 0.25 if P else 0.3, 0.1, 0.6)
    # the strongest colour the bands can put behind the text (core of band 1 at the swell)
    peak = min(1.0, inten * 1.9 * 1.45)
    worsts = []
    for c in cols:
        if dark:
            worsts.append(_screen(bg, c, peak))
        else:
            worsts.append(_multiply(bg, c, peak))
    ink = fg
    pa = _plate_alpha(ink, bg, worsts)
    behind = _mix(worsts[0], bg, pa)
    numcol = _numcol(pal, [_mix(w, bg, pa) for w in worsts] + [bg], ink)
    fore = _fore(X, F_, t, p, ink, numcol, {"cy": 800 if P else 560})
    land = _cue(X, p, t, d, fore["info"]["val"] or fore["info"]["text"], min(1.3, d * 0.28), 0.5)
    C = _base_cfg(X, F_, cid, t, d, land, fore, bg, pa)
    C.update({"BG": bg, "FG": fg, "C1": cols[0], "C2": cols[1], "DARK": 1 if dark else 0, "I": round(inten, 3),
              "Y1": round(yb * H, 1), "Y2": round((0.7 if P else 0.66) * H, 1),
              "BH": round((0.34 if P else 0.5) * H, 1), "BL": 46 if P else 40,
              "CREST": _mix(cols[0], "#ffffff" if dark else fg, 0.45 if dark else 0.25)})
    s = _stage(X, cid, t, d, p, "ab", "", fore)
    js = r"""
const BW=Math.round(C.W*1.9), BH=Math.round(C.BH), PADB=C.BL*3;
const mkBand=(cA,cB,crest)=>{ const c=mk(BW+PADB*2, BH+PADB*2), x=c.getContext('2d'); x.filter='blur('+C.BL+'px)';
 const cx=c.width/2, cy=c.height/2; x.save(); x.translate(cx,cy); x.scale(1,BH/BW);
 const gr=x.createRadialGradient(0,0,0,0,0,BW/2); gr.addColorStop(0,rgba(cA,0.95)); gr.addColorStop(0.38,rgba(cA,0.75)); gr.addColorStop(0.62,rgba(cB,0.42)); gr.addColorStop(0.85,rgba(cB,0.12)); gr.addColorStop(1,rgba(cB,0));
 x.fillStyle=gr; x.beginPath(); x.arc(0,0,BW/2,0,Math.PI*2); x.fill(); x.restore();
 x.save(); x.translate(cx,cy+BH*0.16); x.scale(1,0.09); const g2=x.createRadialGradient(0,0,0,0,0,BW*0.42); g2.addColorStop(0,rgba(crest,0.8)); g2.addColorStop(0.6,rgba(crest,0.3)); g2.addColorStop(1,rgba(crest,0));
 x.fillStyle=g2; x.beginPath(); x.arc(0,0,BW*0.42,0,Math.PI*2); x.fill(); x.restore(); return c; };
const B1=mkBand(C.C1,C.C2,C.CREST), B2=mkBand(C.C2,C.C1,C.CREST);
// curtain streaks: a tile of soft vertical rays, cut out of the band so the band reads as hanging light
const RT=(()=>{ const c=mk(C.W, B1.height), x=c.getContext('2d'), r=RNG(C.SEED); x.filter='blur(7px)';
 for(let i=0;i<70;i++){ const w=6+r()*34, px=r()*C.W, a=0.18+r()*0.55, top=c.height*(0.12+r()*0.25), bot=c.height*(0.62+r()*0.3);
  const gr=x.createLinearGradient(0,top,0,bot); gr.addColorStop(0,'rgba(0,0,0,0)'); gr.addColorStop(0.5,'rgba(0,0,0,'+a.toFixed(2)+')'); gr.addColorStop(1,'rgba(0,0,0,0)'); x.fillStyle=gr;
  x.fillRect(px,top,w,bot-top); if(px+w>C.W) x.fillRect(px-C.W,top,w,bot-top); }
 return c; })();
const BUF1=mk(B1.width,B1.height), bx1=BUF1.getContext('2d'), BUF2=mk(B2.width,B2.height), bx2=BUF2.getContext('2d');
const BGG=(()=>{ const c=mk(C.W,C.H), x=c.getContext('2d'); x.fillStyle=C.BG; x.fillRect(0,0,C.W,C.H);
 const gr=x.createLinearGradient(0,0,0,C.H); if(C.DARK){ gr.addColorStop(0,rgba(C.C1,0.10)); gr.addColorStop(0.45,rgba(C.BG,0)); gr.addColorStop(1,rgba(C.C2,0.08)); }
 else { gr.addColorStop(0,rgba(C.C1,0.05)); gr.addColorStop(0.5,rgba(C.BG,0)); gr.addColorStop(1,rgba(C.C2,0.06)); }
 x.fillStyle=gr; x.fillRect(0,0,C.W,C.H); return c; })();
const band=(B,BUF,bx,T,ray,cx,cy,rot,sx,alpha)=>{ bx.globalCompositeOperation='copy'; bx.globalAlpha=1; bx.drawImage(B,0,0);
 bx.globalCompositeOperation='destination-out'; bx.globalAlpha=0.55; const off=((T*ray)%C.W+C.W)%C.W; for(let k=-1;k<4;k++) bx.drawImage(RT, -off+k*C.W, 0);
 bx.globalCompositeOperation='source-over'; bx.globalAlpha=1;
 g.save(); g.globalCompositeOperation=C.DARK?'screen':'multiply'; g.globalAlpha=cl(alpha,0,1); g.translate(cx,cy); g.rotate(rot); g.scale(sx,1); g.drawImage(BUF,-BUF.width/2,-BUF.height/2); g.restore(); };
const draw=(T)=>{ g.setTransform(1,0,0,1,0,0); g.globalAlpha=1; g.globalCompositeOperation='source-over'; g.drawImage(BGG,0,0);
 const u=ss(0,C.D,T), u2=ss(0,C.D,T-0.3*C.D); const k=1+0.45*bump(T,C.TC-0.25,0.5,1.2);
 const dg=Math.PI/180;
 band(B2,BUF2,bx2,T,-15,C.W/2+lerp(14,-14,u2)+Math.sin(T*0.21)*10,C.Y2+Math.sin(T*0.17+1)*8,(9-2*u2)*dg,0.94+0.08*u2,C.I*1.9*0.55*(1+0.25*(k-1)));
 band(B1,BUF1,bx1,T,22,C.W/2+lerp(-14,14,u)+Math.sin(T*0.26)*12,C.Y1+Math.sin(T*0.19)*10,(-12+2*u)*dg,0.92+0.1*u,C.I*1.9*k);
 grain(T,0.05);
 const fa=fore(T); plate(Math.max(fa,ss(0,0.5,T)));
};
"""
    _driver(X, s, t, d, C, js)
    X.sfx(land, "whoosh_soft", 0.3, at="hit")


# ================================================================================================ constellation_form
def constellation_form(X, cid, t, d, p):
    """星点连线成形 Constellation form: a drifting field of dots (a smooth flow, ~6 px/s) joined by proximity lines whose
    opacity falls with distance squared; dots twinkle ±15 % on their own phases, a fainter layer of far dots fills the
    gaps. 1.2 s before the cue the dots migrate (power3.inOut) to points sampled along the outline of the key number
    (or of an SVG path in `shape`); the dots not needed fade back. On the cue the contour lines brighten and the solid
    number fills in. 9:16: the field fills the whole frame including the bottom; the shape sits mid-frame."""
    F_ = "constellation_form"
    P = X.portrait
    W, H = X.W, X.H
    pal, dark = _style(X, p)
    bg, fg = pal["bg"], pal["fg"]
    count = int(round(_num_param(F_, p, "count", 110 if P else 100, 60, 120)))
    color = p.get("color")
    if color is not None and _hex(color) is None:
        _err(F_, f"`color` 应该是颜色（#rrggbb），现在是 {color!r}")
    shape = str(p.get("shape") or "").strip()
    path = shape if re.match(r"^[Mm]\s*-?[\d.]", shape) else ""
    if shape and not path:
        if len(shape) > 6:
            _err(F_, f"`shape` 写一个 SVG 路径（以 M 开头）或最多 6 个字的短词，现在是 {shape!r}")
    dotc = _hx(color) if color else (_mix(fg, pal["accent"], 0.25) if dark else _mix(fg, pal["accent"], 0.2))
    form = pal["accent"] if _contrast(pal["accent"], bg) >= 2.2 else fg
    ink = fg
    worsts = [_mix(bg, dotc, 0.55)]
    pa = _plate_alpha(ink, bg, worsts)
    raw_val = p.get("value") if p.get("value") is not None else p.get("number")
    has_val = raw_val is not None and str(raw_val).strip() != ""
    word = "" if path else (shape if shape else "")
    if not has_val and not word and not path:
        A.need(F_, t, p, ["value（点连成的关键数字）或 shape（SVG 路径 / 一个短词）"])
    if path:
        # 9:16: the icon on top, the text under it; 16:9: the icon on the left, the text on the right
        if P:
            opt = {"cy": 1045, "fmax": 240, "ylo": 790, "yhi": 1300}
            shape_box = [190, 300, 700, 440]
        else:
            opt = {"cy": 540, "fmax": 240, "tw": 820, "cx": 1400, "ylo": 110, "yhi": 990}
            shape_box = [140, 150, 800, 760]
        fore = _fore(X, F_, t, p, ink, _numcol(pal, bg, ink), opt)
        low = max([b[1] + b[3] for b in fore["boxes"]] or [0])
        if P and low > 1285:           # a tall text pushes the icon up and makes it smaller, never the words into the subtitle
            up = min(180, low - 1285)
            opt["ylo"] -= up
            opt["yhi"] = 1285
            shape_box[3] -= up
            fore = _fore(X, F_, t, p, ink, _numcol(pal, bg, ink), opt)
    else:
        q = dict(p)
        if word and not has_val:
            q["value"] = word
        opt = {"cy": 800 if P else 540, "num_canvas": True, "fmax": 400 if P else 330}
        fore = _fore(X, F_, t, q, ink, form, opt)
        shape_box = None
    info = fore["info"]
    land = _cue(X, p, t, d, info["val"], min(2.4, d * 0.42), 1.6)
    C = _base_cfg(X, F_, cid, t, d, land, fore, bg, pa)
    C.update({"BG": bg, "FG": fg, "DOT": dotc, "FORM": form, "FILL": fg, "ACC": pal["accent"], "DARK": 1 if dark else 0,
              "N": count, "FAR": 150 if P else 140, "VAL": info["val"] if not path else "", "FS": info["fs"],
              "NX": info.get("num_cx", W / 2), "NY": info.get("num_base", H / 2), "PATH": 1 if path else 0,
              "SB": shape_box, "DF": round(0.17 * min(W, H) + (40 if P else 30), 1)})
    if path:
        # the icon replaces the number as the shape: plate under the text boxes only
        pass
    inner = _fonts_html([info["val"], info["title"], info["label"]])
    if path:
        inner += f'<svg class="a7-path" viewBox="0 0 10 10" aria-hidden="true"><path d="{_esc(path)}"/></svg>'
    s = _stage(X, cid, t, d, p, "cf", inner, fore)
    js = r"""
const r=RNG(C.SEED); const N=C.N, DOTS=[]; const colsN=Math.max(1,Math.round(Math.sqrt(N*C.W/C.H))), rowsN=Math.ceil(N/colsN);
for(let i=0;i<N;i++){ const gx=(i%colsN+0.12+0.76*r())/colsN*C.W, gy=(Math.floor(i/colsN)+0.12+0.76*r())/rowsN*C.H;
 DOTS.push({x:gx,y:gy,w1:0.6+r()*0.7,ph:r()*6.283,f:0.25+r()*0.6,sz:2.6+r()*2.6}); }
for(const o of DOTS){ o.dir=Math.sin(o.x*0.0031+1.3)*1.7+Math.cos(o.y*0.0027-0.4)*1.7; }
const FARD=[]; for(let i=0;i<C.FAR;i++){ FARD.push({x:r()*C.W,y:r()*C.H,ph:r()*6.283,f:0.2+r()*0.5,sz:0.8+r()*1.3,dir:r()*6.283}); }
const pos=(o,T)=>[o.x+Math.cos(o.dir)*6*T+Math.sin(T*0.35*o.w1+o.ph)*9, o.y+Math.sin(o.dir)*6*T+Math.cos(T*0.29*o.w1+o.ph*1.3)*9];
const TS=C.TC-1.2;
let TG=null;
const targets=()=>{ if(TG) return TG; const ready=!document.fonts||document.fonts.status==='loaded';
 const m=mk(C.W,C.H), x=m.getContext('2d'); x.fillStyle='#fff';
 if(C.PATH){ const pe=q('.a7-path path'); const p2=new Path2D(pe.getAttribute('d')); let bb={x:0,y:0,width:10,height:10}; try{ bb=pe.getBBox(); }catch(e){}
  const sb=C.SB, sc=Math.min(sb[2]/Math.max(1,bb.width), sb[3]/Math.max(1,bb.height)); x.save(); x.translate(sb[0]+(sb[2]-bb.width*sc)/2-bb.x*sc, sb[1]+(sb[3]-bb.height*sc)/2-bb.y*sc); x.scale(sc,sc); x.fill(p2); x.restore(); }
 else { x.font='900 '+C.FS+'px '+FAM('num'); x.textAlign='center'; x.textBaseline='alphabetic'; x.fillText(C.VAL,C.NX,C.NY); }
 const id=x.getImageData(0,0,C.W,C.H).data, Wd=C.W; const al=(px,py)=>id[(py*Wd+px)*4+3]>127; const E=[]; let cxs=0, cys=0;
 for(let y=2;y<C.H-2;y+=2){ for(let xx=2;xx<C.W-2;xx+=2){ if(!al(xx,y)) continue; if(!al(xx-2,y)||!al(xx+2,y)||!al(xx,y-2)||!al(xx,y+2)){ E.push([xx,y]); cxs+=xx; cys+=y; } } }
 const per=E.length*2; const M=Math.max(24,Math.min(N-6,Math.round(per/34))); const sp=Math.max(10,per/M*0.92);
 const cell=new Map(); const key=(a,b)=>a+','+b; const pick=[];
 for(const e of E){ const gx=Math.floor(e[0]/sp), gy=Math.floor(e[1]/sp); let ok=true;
  for(let a=-1;a<=1&&ok;a++) for(let b=-1;b<=1&&ok;b++){ const l=cell.get(key(gx+a,gy+b)); if(l) for(const o of l){ if((o[0]-e[0])**2+(o[1]-e[1])**2<sp*sp){ ok=false; break; } } }
  if(ok){ pick.push(e); const k2=key(gx,gy); if(!cell.has(k2)) cell.set(k2,[]); cell.get(k2).push(e); if(pick.length>=N-4) break; } }
 const mx=E.length?cxs/E.length:C.W/2, my=E.length?cys/E.length:C.H/2; pick.sort((a,b)=>Math.atan2(a[1]-my,a[0]-mx)-Math.atan2(b[1]-my,b[0]-mx));
 const at=DOTS.map(o=>pos(o,TS)); const used=new Array(N).fill(false); const asg=new Array(N).fill(-1);
 for(let j=0;j<pick.length;j++){ let best=-1, bd=1e18; for(let i=0;i<N;i++){ if(used[i]) continue; const dd=(at[i][0]-pick[j][0])**2+(at[i][1]-pick[j][1])**2; if(dd<bd){ bd=dd; best=i; } } if(best<0) break; used[best]=true; asg[best]=j; }
 const fc=mk(C.W,C.H), fx=fc.getContext('2d'); fx.drawImage(m,0,0); fx.globalCompositeOperation='source-in'; fx.fillStyle=C.FILL; fx.fillRect(0,0,C.W,C.H);
 const res={P:pick,A:asg,S:sp,F:fc}; if(ready) TG=res; return res; };
const GCY=C.PATH?(C.SB[1]+C.SB[3]/2):C.NY-C.FS*0.36;
const draw=(T)=>{ g.setTransform(1,0,0,1,0,0); g.globalAlpha=1; g.globalCompositeOperation='source-over'; g.fillStyle=C.BG; g.fillRect(0,0,C.W,C.H);
 const gx=C.W/2+Math.cos(T*0.42)*C.W*0.12, gy=GCY+Math.sin(T*0.33)*C.H*0.07, ga=(C.DARK?0.2:0.1)*(0.8+0.25*Math.sin(T*1.1)+0.35*bump(T,C.TC,0.3,1.2));
 const gr=g.createRadialGradient(gx,gy,10,gx,gy,Math.max(C.W,C.H)*0.62); gr.addColorStop(0,rgba(C.ACC,ga)); gr.addColorStop(1,rgba(C.ACC,0)); g.fillStyle=gr; g.fillRect(0,0,C.W,C.H);
 // far layer: no lines, slow, twinkles
 g.fillStyle=C.DOT; for(const o of FARD){ const x=o.x+Math.cos(o.dir)*5*T, y=o.y+Math.sin(o.dir)*5*T; g.globalAlpha=(C.DARK?0.32:0.26)*(1+0.15*Math.sin(6.283*o.f*T+o.ph)); g.beginPath(); g.arc(x,y,o.sz,0,6.283); g.fill(); }
 const tg=(T>=TS-0.05)?targets():null; const um=tg?ei((T-TS)/1.2):0;
 const X_=new Float32Array(N), Y_=new Float32Array(N), U_=new Float32Array(N), Al=new Float32Array(N);
 for(let i=0;i<N;i++){ const o=DOTS[i]; const pp=pos(o,T); let x=pp[0], y=pp[1], u=0;
  if(tg&&tg.A[i]>=0){ const tp=tg.P[tg.A[i]]; u=um; const wx=tp[0]+Math.sin(T*0.9+o.ph)*1.5, wy=tp[1]+Math.cos(T*0.8+o.ph)*1.5; x=lerp(x,wx,u); y=lerp(y,wy,u); }
  X_[i]=x; Y_[i]=y; U_[i]=u; Al[i]=(tg&&tg.A[i]<0)?lerp(1,0.45,um):1; }
 const DF=C.DF, DFm=tg?tg.S*1.55:DF; const lb=bump(T,C.TC,0.25,0.9);
 const lines=(pass)=>{ g.lineCap='round'; for(let i=0;i<N;i++){ for(let j=i+1;j<N;j++){ const w=U_[i]*U_[j]; if(pass===0&&w>=0.5) continue; if(pass===1&&w<0.5) continue;
   const thr=lerp(DF,DFm,w); const dx=X_[i]-X_[j], dy=Y_[i]-Y_[j]; const dd=dx*dx+dy*dy; if(dd>thr*thr) continue; const dn=Math.sqrt(dd)/thr; const fall=(1-dn)*(1-dn);
   const mixd=Math.max(U_[i],U_[j])-w; let a=fall*(1-0.88*mixd)*Math.min(Al[i],Al[j]);
   if(pass===1){ a=Math.min(1,a*(0.75+1.3*lb)+0.25); g.strokeStyle=rgba(C.FORM,a); g.lineWidth=2.6+1.6*lb; } else { g.strokeStyle=rgba(C.DOT,a*(C.DARK?1.0:0.9)); g.lineWidth=2; }
   g.beginPath(); g.moveTo(X_[i],Y_[i]); g.lineTo(X_[j],Y_[j]); g.stroke(); } } };
 lines(0);
 for(let i=0;i<N;i++){ if(U_[i]>=0.5) continue; const o=DOTS[i]; g.globalAlpha=Al[i]*(C.DARK?0.85:0.75)*(1+0.15*Math.sin(6.283*o.f*T+o.ph)); g.fillStyle=C.DOT; g.beginPath(); g.arc(X_[i],Y_[i],o.sz,0,6.283); g.fill(); }
 g.globalAlpha=1; grain(T,0.04);
 const fa=fore(T); plate(Math.max(fa,ss(0,0.5,T)));
 if(tg){ const fu=ss(C.TC-0.05,C.TC+0.6,T); if(fu>0){ g.save(); g.globalAlpha=C.PATH?0.3*fu:fu; g.drawImage(tg.F,0,0); g.restore(); } }
 lines(1);
 for(let i=0;i<N;i++){ if(U_[i]<0.5) continue; const o=DOTS[i]; g.globalAlpha=1; g.fillStyle=C.FORM; g.beginPath(); g.arc(X_[i],Y_[i],o.sz*(1+0.15*Math.sin(6.283*o.f*T+o.ph))+1.2*lb,0,6.283); g.fill(); }
 g.globalAlpha=1;
};
"""
    _driver(X, s, t, d, C, js)
    X.sfx(land - 1.2, "whoosh_soft", 0.25)
    X.sfx(land, "pop", 0.4, at="hit")


# ================================================================================================ rising_dust
def rising_dust(X, cid, t, d, p):
    """浮尘上升 Rising dust: fine dust / bokeh rising slowly through soft light at three depths — far: tiny and sharp,
    mid: soft, near: large blurred discs. Rise 8–25 px/s by depth, sway ±10 px on long sines, never sideways streaks.
    Inside the text pockets the dust stays under 0.35 opacity. On the cue the light swells and the air lifts once.
    9:16: density concentrated in the bottom 40 % (the picture zone under the captions). 16:9: even."""
    F_ = "rising_dust"
    P = X.portrait
    W, H = X.W, X.H
    pal, dark = _style(X, p)
    bg, fg = pal["bg"], pal["fg"]
    dens = _num_param(F_, p, "density", 1.0, 0.3, 2.0)
    tone = A.choice(F_, p, "color", ("warm", "cool"), "warm")
    depth = int(round(_num_param(F_, p, "depth", 3, 1, 3)))
    if tone == "warm":
        base = pal["accent2"] if _lum(pal["accent2"]) > _lum(pal["accent"]) else pal["accent"]
        if dark:
            dust = _mix(base, "#fff2d6", 0.45)
            glow = _mix(base, "#ffb35c", 0.3)
        else:
            dust = _mix(pal["accent2"], fg, 0.22)
            glow = _mix(bg, pal["accent2"], 0.22)
    else:
        if dark:
            dust = _mix(pal["fg"], "#cfe3ff", 0.5)
            glow = _mix(pal["accent"], "#8fb6ff", 0.5)
        else:
            dust = _mix(pal["accent"], fg, 0.25)
            glow = _mix(bg, pal["accent"], 0.2)
    ink = fg
    if dark:
        worsts = [_add(bg, glow, 0.42), _add(_add(bg, glow, 0.3), dust, 0.35)]
    else:
        worsts = [_mix(glow, dust, 0.35)]
    pa = _plate_alpha(ink, bg, worsts)
    numcol = _numcol(pal, [_mix(w, bg, pa) for w in worsts] + [bg], ink)
    fore = _fore(X, F_, t, p, ink, numcol, {"cy": 720 if P else 500})
    land = _cue(X, p, t, d, fore["info"]["val"] or fore["info"]["text"], min(1.3, d * 0.28), 0.5)
    C = _base_cfg(X, F_, cid, t, d, land, fore, bg, pa)
    C.update({"BG": bg, "DUST": dust, "GLOW": glow, "DARK": 1 if dark else 0, "DENS": round(dens, 3), "DEPTH": depth,
              "LOWBIAS": 1 if P else 0, "DEEP": _mix(bg, fg, 0.07) if not dark else _mix(bg, "#000000", 0.25)})
    s = _stage(X, cid, t, d, p, "rd", "", fore)
    js = r"""
const r=RNG(C.SEED);
// sprites: far = crisp dot, mid = soft dot, near = bokeh disc with a faint rim
const spr=(kind)=>{ const S=128, c=mk(S,S), x=c.getContext('2d'); const gr=x.createRadialGradient(S/2,S/2,0,S/2,S/2,S/2);
 if(kind===0){ gr.addColorStop(0,rgba(C.DUST,1)); gr.addColorStop(0.5,rgba(C.DUST,1)); gr.addColorStop(0.72,rgba(C.DUST,0.25)); gr.addColorStop(1,rgba(C.DUST,0)); }
 else if(kind===1){ gr.addColorStop(0,rgba(C.DUST,1)); gr.addColorStop(0.35,rgba(C.DUST,0.7)); gr.addColorStop(1,rgba(C.DUST,0)); }
 else { gr.addColorStop(0,rgba(C.DUST,0.55)); gr.addColorStop(0.55,rgba(C.DUST,0.6)); gr.addColorStop(0.72,rgba(C.DUST,0.75)); gr.addColorStop(0.86,rgba(C.DUST,0.18)); gr.addColorStop(1,rgba(C.DUST,0)); }
 x.fillStyle=gr; x.fillRect(0,0,S,S); if(kind===2){ const t2=mk(S,S), y=t2.getContext('2d'); y.filter='blur(5px)'; y.drawImage(c,0,0); return t2; } return c; };
const SP=[spr(0),spr(1),spr(2)];
const LAY=[ {n:C.LOWBIAS?200:150, r0:1.4, r1:3.2, v0:8, v1:11, a:C.DARK?0.75:0.8, lift:0.7}, {n:C.LOWBIAS?84:62, r0:4, r1:8, v0:13, v1:17, a:C.DARK?0.5:0.55, lift:1.0}, {n:15, r0:20, r1:42, v0:20, v1:25, a:C.DARK?0.26:0.24, lift:1.35} ];
const PT=[]; for(let L=3-C.DEPTH;L<3;L++){ const ly=LAY[L]; const n=Math.round(ly.n*C.DENS); for(let i=0;i<n;i++){
 const low=C.LOWBIAS&&r()<0.62; const top=low?C.H*(0.5+r()*0.12):-80; const bot=C.H+80; const len=bot-top;
 PT.push({L:L, x:r()*C.W, off:r()*len, top:top, bot:bot, len:len, v:ly.v0+r()*(ly.v1-ly.v0), rad:ly.r0+r()*(ly.r1-ly.r0), a:ly.a*(0.6+0.4*r()), sw:4+r()*6, per:6+r()*6, ph:r()*6.283, lift:ly.lift}); } }
const BOXP=(C.BOX||[]).map(b=>[b[0]-50,b[1]-40,b[0]+b[2]+50,b[1]+b[3]+40]);
const pocket=(x,y)=>{ let m=0; for(const b of BOXP){ const dx=Math.max(b[0]-x,0,x-b[2]), dy=Math.max(b[1]-y,0,y-b[3]); const dd=Math.sqrt(dx*dx+dy*dy); m=Math.max(m,1-ss(0,70,dd)); } return m; };
const GLW=(()=>{ const c=mk(C.W,C.H), x=c.getContext('2d'); const gx=C.P?C.W*0.5:C.W*0.78, gy=C.P?C.H*0.98:C.H*0.05, rr=C.P?C.H*0.85:C.W*0.75;
 const gr=x.createRadialGradient(gx,gy,0,gx,gy,rr); gr.addColorStop(0,rgba(C.GLOW,C.DARK?0.55:1)); gr.addColorStop(0.45,rgba(C.GLOW,C.DARK?0.22:0.55)); gr.addColorStop(1,rgba(C.GLOW,0)); x.fillStyle=gr; x.fillRect(0,0,C.W,C.H);
 x.save(); x.translate(gx,gy); x.rotate(C.P?-0.26:0.6); const sh=x.createLinearGradient(-C.W*0.22,0,C.W*0.22,0); sh.addColorStop(0,rgba(C.GLOW,0)); sh.addColorStop(0.5,rgba(C.GLOW,C.DARK?0.16:0.4)); sh.addColorStop(1,rgba(C.GLOW,0));
 x.fillStyle=sh; x.fillRect(-C.W*0.22,-C.H*1.6,C.W*0.44,C.H*1.6); x.restore(); return c; })();
const draw=(T)=>{ g.setTransform(1,0,0,1,0,0); g.globalAlpha=1; g.globalCompositeOperation='source-over'; g.fillStyle=C.DEEP; g.fillRect(0,0,C.W,C.H);
 const sw=bump(T,C.TC-0.15,0.45,1.4); const lift=46*ei((T-C.TC+0.1)/1.7);
 g.save(); g.globalCompositeOperation=C.DARK?'screen':'source-over'; g.globalAlpha=cl(0.82+0.1*Math.sin(T*0.6)+0.3*sw,0,1);
 g.translate(Math.sin(T*0.13)*18, Math.cos(T*0.11)*12); g.drawImage(GLW,-20,-20,C.W+40,C.H+40); g.restore();
 g.globalCompositeOperation=C.DARK?'lighter':'source-over';
 for(const o of PT){ const trav=(o.off+o.v*T+lift*o.lift)%o.len; const y=o.bot-trav; const x=o.x+o.sw*Math.sin(6.283*T/o.per+o.ph);
  let a=o.a*ss(o.top,o.top+o.len*0.28,y); if(C.LOWBIAS) a*=lerp(0.55,1,ss(C.H*0.35,C.H*0.7,y)); const pk=pocket(x,y); if(pk>0) a=lerp(a,Math.min(a,0.3),pk);
  if(a<0.01) continue; g.globalAlpha=cl(a*(1+0.25*sw),0,1); const rr=o.rad; g.drawImage(SP[o.L],x-rr,y-rr,rr*2,rr*2); }
 g.globalCompositeOperation='source-over'; g.globalAlpha=1; grain(T,0.05);
 const fa=fore(T); plate(Math.max(fa,ss(0,0.5,T)));
};
"""
    _driver(X, s, t, d, C, js)
    X.sfx(land, "whoosh_soft", 0.22, at="hit")


# ================================================================================================ geo_drift
def geo_drift(X, cid, t, d, p):
    """几何慢转 Geo drift: two layers of huge thin geometric outlines (concentric rings with a tick ring, arc segments,
    a polar grid, or the user's SVG mark nested three times) turn very slowly in opposite directions — layer A one turn
    per 30 s, layer B the other way per 40 s — breathe 1 ↔ 1.04 on a 10 s cycle, with 1.5 % parallax between them.
    The shapes are 120 % of the frame height (9:16) / width (16:9) and always cropped by the edges. On the cue the
    layers take a small rotation kick, the accent arc closes into a full ring and one ring pulse runs outward."""
    F_ = "geo_drift"
    P = X.portrait
    W, H = X.W, X.H
    pal, dark = _style(X, p)
    bg, fg = pal["bg"], pal["fg"]
    shape = p.get("shapes") or p.get("shape") or "circles"
    path = ""
    if isinstance(shape, str) and re.match(r"^[Mm]\s*-?[\d.]", shape.strip()):
        path = shape.strip()
        kind = "svg"
    else:
        kind = str(shape)
        if kind not in ("circles", "arcs", "grid", "svg"):
            _err(F_, f"`shapes` 应该是 circles / arcs / grid，或一条 SVG 路径（以 M 开头），现在是 {shape!r}")
        if kind == "svg":
            _err(F_, "`shapes` 写 svg 时请直接给 SVG 路径（以 M 开头）")
    color = p.get("color")
    if color is not None and _hex(color) is None:
        _err(F_, f"`color` 应该是颜色（#rrggbb），现在是 {color!r}")
    line = _hx(color) if color else fg
    op = _num_param(F_, p, "opacity", 0.24 if dark else 0.16, 0.04, 0.4)
    acc = pal["accent"]
    ink = fg
    worsts = [_mix(bg, acc, 0.6), _mix(bg, line, min(1.0, op * 2.2))]
    pa = _plate_alpha(ink, bg, worsts)
    numcol = _numcol(pal, [_mix(w, bg, pa) for w in worsts] + [bg], ink)
    fore = _fore(X, F_, t, p, ink, numcol, {"cy": 790 if P else 540})
    land = _cue(X, p, t, d, fore["info"]["val"] or fore["info"]["text"], min(1.3, d * 0.28), 0.5)
    S = round(1.2 * (H if P else W))
    C = _base_cfg(X, F_, cid, t, d, land, fore, bg, pa)
    C.update({"BG": bg, "LINE": line, "ACC": acc, "DARK": 1 if dark else 0, "OP": round(op, 3), "KIND": kind, "S": S,
              "AX": round(W * (0.74 if P else 0.68), 1), "AY": round(H * (0.4 if P else 0.46), 1),
              "BX": round(W * (0.22 if P else 0.3), 1), "BY": round(H * (0.7 if P else 0.6), 1)})
    inner = f'<svg class="a7-path" viewBox="0 0 10 10" aria-hidden="true"><path d="{_esc(path)}"/></svg>' if path else ""
    s = _stage(X, cid, t, d, p, "gd", inner, fore)
    js = r"""
const S=C.S, Rr=S/2, r=RNG(C.SEED);
const lay=(kind,which)=>{ const c=mk(S+8,S+8), x=c.getContext('2d'); x.translate((S+8)/2,(S+8)/2); x.strokeStyle='#fff'; x.fillStyle='#fff'; x.lineCap='round';
 const ring=(rad,w,dash)=>{ x.lineWidth=w; x.setLineDash(dash||[]); x.beginPath(); x.arc(0,0,rad,0,6.2832); x.stroke(); x.setLineDash([]); };
 const ticks=(rad,n,l1,l2,w)=>{ x.lineWidth=w; for(let i=0;i<n;i++){ const a=i/n*6.2832, l=(i%10===0)?l2:l1; x.beginPath(); x.moveTo(Math.cos(a)*rad,Math.sin(a)*rad); x.lineTo(Math.cos(a)*(rad-l),Math.sin(a)*(rad-l)); x.stroke(); } };
 if(kind==='circles'){ const R=[1,0.93,0.8,0.62,0.47,0.3,0.16]; R.forEach((k,i)=>ring(Rr*k*0.98, i%3===0?3:(i%3===1?1.6:2.2))); ticks(Rr*0.87,120,14,34,2); ring(Rr*0.7,2,[4,12]);
  for(let i=0;i<6;i++){ const a=i/6*6.2832+0.3; x.beginPath(); x.arc(Math.cos(a)*Rr*0.62*0.98,Math.sin(a)*Rr*0.62*0.98,7,0,6.2832); x.fill(); }
  x.lineWidth=1.4; x.beginPath(); x.moveTo(-Rr*0.3,0); x.lineTo(Rr*0.3,0); x.moveTo(0,-Rr*0.3); x.lineTo(0,Rr*0.3); x.stroke(); }
 else if(kind==='arcs'){ for(let i=0;i<13;i++){ const rad=Rr*(0.25+0.73*r()), a0=r()*6.2832, sw=0.5+r()*1.9; x.lineWidth=1.4+r()*2.2; x.beginPath(); x.arc(0,0,rad,a0,a0+sw); x.stroke();
   for(const a of [a0,a0+sw]){ x.beginPath(); x.arc(Math.cos(a)*rad,Math.sin(a)*rad,5,0,6.2832); x.fill(); } }
  for(let i=0;i<48;i++){ const a=i/48*6.2832; x.beginPath(); x.arc(Math.cos(a)*Rr*0.97,Math.sin(a)*Rr*0.97,3,0,6.2832); x.fill(); } }
 else if(kind==='grid'){ for(let k=1;k<=10;k++) ring(Rr*k/10*0.99, k%5===0?2.6:1.3); x.lineWidth=1.3; for(let i=0;i<24;i++){ const a=i/24*6.2832; x.beginPath(); x.moveTo(Math.cos(a)*Rr*0.1,Math.sin(a)*Rr*0.1); x.lineTo(Math.cos(a)*Rr*0.99,Math.sin(a)*Rr*0.99); x.stroke(); } }
 else { const pe=q('.a7-path path'); const p2=new Path2D(pe.getAttribute('d')); let bb={x:0,y:0,width:10,height:10}; try{ bb=pe.getBBox(); }catch(e){}
  for(const k of [0.95,0.7,0.46]){ const sc=(S*k)/Math.max(bb.width,bb.height,1); x.save(); x.scale(sc,sc); x.translate(-bb.x-bb.width/2,-bb.y-bb.height/2); x.lineWidth=2.4/sc; x.stroke(p2); x.restore(); } ring(Rr*0.99,1.6); }
 // tint the white drawing with the line colour
 x.setTransform(1,0,0,1,0,0); x.globalCompositeOperation='source-in'; x.fillStyle=C.LINE; x.fillRect(0,0,c.width,c.height); return c; };
const KB=C.KIND==='circles'?'arcs':(C.KIND==='arcs'?'circles':(C.KIND==='grid'?'arcs':'circles'));
const LA=lay(C.KIND,0), LB=lay(KB,1);
const VG=(()=>{ const c=mk(C.W,C.H), x=c.getContext('2d'); x.fillStyle=C.BG; x.fillRect(0,0,C.W,C.H); const gr=x.createRadialGradient(C.W/2,C.H*0.45,C.W*0.1,C.W/2,C.H*0.45,Math.max(C.W,C.H)*0.75);
 if(C.DARK){ gr.addColorStop(0,rgba(C.ACC,0.07)); gr.addColorStop(1,'rgba(0,0,0,0.35)'); } else { gr.addColorStop(0,'rgba(255,255,255,0.35)'); gr.addColorStop(1,rgba(C.LINE,0.06)); }
 x.fillStyle=gr; x.fillRect(0,0,C.W,C.H); return c; })();
const draw=(T)=>{ g.setTransform(1,0,0,1,0,0); g.globalAlpha=1; g.globalCompositeOperation='source-over'; g.drawImage(VG,0,0);
 { const gx=C.W*(0.5+0.14*Math.sin(T*0.31)), gy=C.H*(0.45+0.08*Math.cos(T*0.26)); const gr=g.createRadialGradient(gx,gy,10,gx,gy,Math.max(C.W,C.H)*0.5);
   gr.addColorStop(0,C.DARK?rgba(C.ACC,0.13):'rgba(255,255,255,0.45)'); gr.addColorStop(1,C.DARK?rgba(C.ACC,0):'rgba(255,255,255,0)'); g.fillStyle=gr; g.fillRect(0,0,C.W,C.H); }
 const br=1+0.02*(1-Math.cos(6.2832*T/10)); const kick=ei((T-C.TC+0.05)/1.4); const pan=C.W*0.015*Math.sin(T*0.33);
 const rA=6.2832*T/30+kick*8*Math.PI/180, rB=-6.2832*T/40-kick*5*Math.PI/180;
 g.save(); g.globalAlpha=C.OP*0.85; g.translate(C.BX-pan*0.5,C.BY); g.rotate(rB); g.scale(br*0.98,br*0.98); g.drawImage(LB,-LB.width/2,-LB.height/2); g.restore();
 g.save(); g.globalAlpha=C.OP; g.translate(C.AX+pan,C.AY); g.rotate(rA); g.scale(br,br); g.drawImage(LA,-LA.width/2,-LA.height/2);
 // the accent arc on layer A: 70° that closes to a full ring on the cue; a bead rides its head
 const sweep=lerp(1.22,6.2832,e5((T-C.TC+0.1)/1.2)); g.globalAlpha=C.DARK?0.6:0.5; g.strokeStyle=C.ACC; g.lineWidth=4; g.lineCap='round'; g.beginPath(); g.arc(0,0,Rr*0.8*0.98,-1.2,-1.2+sweep); g.stroke();
 g.fillStyle=C.ACC; g.globalAlpha=C.DARK?0.85:0.75; g.beginPath(); g.arc(Math.cos(-1.2+sweep)*Rr*0.8*0.98,Math.sin(-1.2+sweep)*Rr*0.8*0.98,9,0,6.2832); g.fill(); g.restore();
 const pu=c01((T-C.TC+0.05)/1.5); if(pu>0&&pu<1){ g.save(); g.globalAlpha=(C.DARK?0.5:0.4)*(1-pu); g.strokeStyle=C.ACC; g.lineWidth=3+5*(1-pu); g.beginPath(); g.arc(C.AX+pan,C.AY,Rr*lerp(0.3,1.05,eo(pu)),0,6.2832); g.stroke(); g.restore(); }
 grain(T,0.04);
 const fa=fore(T); plate(Math.max(fa,ss(0,0.5,T)));
};
"""
    _driver(X, s, t, d, C, js)
    X.sfx(land, "whoosh_deep", 0.25, at="hit")


# ================================================================================================ marble_flow
def marble_flow(X, cid, t, d, p):
    """流体大理石 Marble flow: a slow domain-warped colour fluid with marble veins in 2–3 style colours, computed per pixel
    (value-noise fbm, two levels of warping) at a third of the frame resolution and upscaled; the motion is a closed
    loop over the beat. When the number lands a ripple runs out from it once. A 2 % grain and a soft radial
    darkening (lightening on paper styles) behind the text pocket keep it from reading as a screensaver."""
    F_ = "marble_flow"
    P = X.portrait
    W, H = X.W, X.H
    pal, dark = _style(X, p)
    bg, fg = pal["bg"], pal["fg"]
    if dark:
        dflt = [_mix(bg, pal["accent"], 0.55), _mix(bg, pal["accent2"], 0.5), _mix(bg, pal["accent2"], 0.85)]
    else:
        dflt = [_mix(bg, pal["accent"], 0.32), _mix(bg, pal["accent2"], 0.36), _mix(bg, fg, 0.5)]
    cols = _colors_param(F_, p, "colors", 3, dflt)
    speed = _num_param(F_, p, "speed", 0.03, 0.01, 0.1)
    scale = _num_param(F_, p, "scale", 1.0, 0.5, 2.0)
    ink = fg
    worsts = [cols[0], cols[1], _mix(bg, cols[2], 0.75)]
    pa = _plate_alpha(ink, bg, worsts)
    numcol = _numcol(pal, [_mix(w, bg, pa) for w in worsts] + [bg], ink)
    fore = _fore(X, F_, t, p, ink, numcol, {"cy": 780 if P else 540})
    land = _cue(X, p, t, d, fore["info"]["val"] or fore["info"]["text"], min(1.3, d * 0.28), 0.5)
    C = _base_cfg(X, F_, cid, t, d, land, fore, bg, pa)
    nb = fore["info"].get("num_box") or (fore["boxes"][0] if fore["boxes"] else [W / 2 - 10, H / 2 - 10, 20, 20])
    C.update({"BG": bg, "C1": cols[0], "C2": cols[1], "VEIN": cols[2], "DARK": 1 if dark else 0,
              "SPD": round(speed, 4), "SCL": round(scale, 3), "RS": 3,
              "PX": round(nb[0] + nb[2] / 2, 1), "PY": round(nb[1] + nb[3] / 2, 1),
              "PKY": round((fore["info"]["top"] + fore["info"]["bottom"]) / 2, 1),
              "PKR": round(max(300.0, (fore["info"]["bottom"] - fore["info"]["top"]) * 0.75 + 160), 1)})
    s = _stage(X, cid, t, d, p, "mf", "", fore)
    js = r"""
const RW=Math.round(C.W/C.RS), RH=Math.round(C.H/C.RS); const SM=mk(RW,RH), sx=SM.getContext('2d'); const IMG=sx.createImageData(RW,RH); const DAT=IMG.data;
const PM=new Uint8Array(512); (()=>{ const r=RNG(C.SEED), a=[]; for(let i=0;i<256;i++) a.push(i); for(let i=255;i>0;i--){ const j=Math.floor(r()*(i+1)); const t=a[i]; a[i]=a[j]; a[j]=t; } for(let i=0;i<512;i++) PM[i]=a[i&255]; })();
const vn=(x,y)=>{ const xi=Math.floor(x), yi=Math.floor(y); const xf=x-xi, yf=y-yi; const X0=xi&255, Y0=yi&255;
 const a=PM[PM[X0]+Y0], b=PM[PM[X0+1]+Y0], c=PM[PM[X0]+Y0+1], d=PM[PM[X0+1]+Y0+1]; const u=xf*xf*(3-2*xf), v=yf*yf*(3-2*yf);
 return (a+(b-a)*u+(c-a+(a-b+d-c)*u)*v)*0.00392157; };
const fbm=(x,y)=>{ let f=0.5*vn(x,y); x=x*2.03+17.1; y=y*2.03+9.2; f+=0.25*vn(x,y); x=x*2.03+17.1; y=y*2.03+9.2; f+=0.125*vn(x,y); return f*1.142857; };
// palette LUT: ground → colour 1 → ground → colour 2 (veins are added separately)
const LUT=new Uint8Array(256*3); (()=>{ const st=[[0,C.BG],[0.3,C.C1],[0.5,C.BG],[0.72,C.C2],[1,C.C1]].map(s=>[s[0],rgb(s[1])]);
 for(let i=0;i<256;i++){ const u=i/255; let k=0; while(k<st.length-2&&u>st[k+1][0]) k++; const a=st[k], b=st[k+1]; let w=(u-a[0])/(b[0]-a[0]); w=w*w*(3-2*w); for(let c=0;c<3;c++) LUT[i*3+c]=Math.round(a[1][c]+(b[1][c]-a[1][c])*w); } })();
const VC=rgb(C.VEIN);
const PK=(()=>{ const c=mk(C.W,C.H), x=c.getContext('2d'); const gr=x.createRadialGradient(C.W/2,C.PKY,10,C.W/2,C.PKY,C.PKR*1.25);
 if(C.DARK){ gr.addColorStop(0,'rgba(0,0,0,0.42)'); gr.addColorStop(0.6,'rgba(0,0,0,0.25)'); gr.addColorStop(1,'rgba(0,0,0,0)'); } else { gr.addColorStop(0,rgba(C.BG,0.5)); gr.addColorStop(0.6,rgba(C.BG,0.3)); gr.addColorStop(1,rgba(C.BG,0)); }
 x.fillStyle=gr; x.fillRect(0,0,C.W,C.H); return c; })();
const asp=RW/RH, SC=1.5*C.SCL;
const draw=(T)=>{ g.setTransform(1,0,0,1,0,0); g.globalAlpha=1; g.globalCompositeOperation='source-over';
 const ang=6.2832*T/C.D, RAD=C.SPD*16, ox=Math.cos(ang)*RAD, oy=Math.sin(ang)*RAD;
 const rT=T-C.TC+0.1, rip=rT>0&&rT<2.6, rR=rT*520/C.RS, rA=0.3*Math.exp(-rT/0.9), px0=C.PX/C.RS, py0=C.PY/C.RS, rw=90/C.RS;
 let k=0; for(let j=0;j<RH;j++){ for(let i=0;i<RW;i++){ let nx=i/RW*SC*(asp<1?1:asp), ny=j/RH*SC*(asp<1?1/asp:1);
   if(rip){ const dx=i-px0, dy=j-py0, rr=Math.sqrt(dx*dx+dy*dy)+0.001; const e=rA*Math.exp(-((rr-rR)*(rr-rR))/(rw*rw)); nx+=dx/rr*e; ny+=dy/rr*e; }
   const q1=fbm(nx+ox,ny+oy), q2=fbm(nx+5.2-oy,ny+1.3+ox);
   const r1=fbm(nx+3.6*q1+1.7+ox*0.5,ny+3.6*q2+9.2), r2=fbm(nx+3.6*q1+8.3,ny+3.6*q2+2.8-oy*0.5);
   const v=fbm(nx+3.2*r1,ny+3.2*r2);
   let li=Math.round(cl((v-0.22)/0.56,0,1)*255);
   const vf=r1*7.0+v*3.0; const fr=vf-Math.floor(vf); let vein=1-Math.abs(2*fr-1); vein=vein*vein; vein=vein*vein; vein=vein*vein*0.85;
   const sh=0.86+0.28*q1;
   for(let c=0;c<3;c++){ let col=LUT[li*3+c]*(C.DARK?sh:(0.94+0.12*q1)); col=col+(VC[c]-col)*vein; DAT[k+c]=col<0?0:(col>255?255:col); }
   DAT[k+3]=255; k+=4; } }
 sx.putImageData(IMG,0,0); g.imageSmoothingEnabled=true; g.imageSmoothingQuality='high'; g.drawImage(SM,0,0,C.W,C.H);
 g.drawImage(PK,0,0); grain(T,0.06);
 const fa=fore(T); plate(Math.max(fa,ss(0,0.5,T)));
};
"""
    _driver(X, s, t, d, C, js)
    X.sfx(land, "whoosh_soft", 0.28, at="hit")


# ================================================================================================ orb_tunnel
def orb_tunnel(X, cid, t, d, p):
    """光球穿层 Orb tunnel: in darkness one point of light blooms into 6–10 nested glowing outlines (thin gradient strokes
    with a glow, each with a gap and beads so their slow alternating rotation reads); a small bright orb — the only
    sharp fast thing — leads the camera through layer after layer; on the cue the last layer opens like an iris on the
    headline, which then holds while the remaining layers keep turning and the orb circles the rim. The ground is the
    style's dark: its own background on dark styles, its ink colour on paper styles."""
    F_ = "orb_tunnel"
    P = X.portrait
    W, H = X.W, X.H
    pal, dark = _style(X, p)
    bg, fg = pal["bg"], pal["fg"]
    shape = p.get("shape") or "ring"
    path = ""
    if isinstance(shape, str) and re.match(r"^[Mm]\s*-?[\d.]", shape.strip()):
        path = shape.strip()
        kind = "svg"
    else:
        kind = str(shape)
        if kind not in ("ring", "rounded-square"):
            _err(F_, f"`shape` 应该是 ring / rounded-square，或一条 SVG 路径（以 M 开头），现在是 {shape!r}")
    layers = int(round(_num_param(F_, p, "layers", 8, 6, 10)))
    color = p.get("color")
    if color is not None and _hex(color) is None:
        _err(F_, f"`color` 应该是颜色（#rrggbb），现在是 {color!r}")
    if dark:
        ground = _mix(bg, "#000000", 0.2)
        portal = _mix(bg, fg, 0.1)
        ink = fg
    else:
        ground = _mix(fg, "#000000", 0.35)
        portal = bg
        ink = fg
    c1 = _hx(color) if color else pal["accent"]
    if _contrast(c1, ground) < 2.5:
        c1 = _mix(c1, "#ffffff", 0.45)
    c2 = pal["accent2"]
    if _contrast(c2, ground) < 2.5:
        c2 = _mix(c2, "#ffffff", 0.5)
    numcol = _numcol(pal, portal, ink)
    tw = 760 if P else 1160
    cy = 0.45 * H
    fore = _fore(X, F_, t, p, ink, numcol, {"cy": cy, "tw": tw, "ylo": 260 if P else 90, "yhi": 1300 if P else 1000,
                                             "fmax": 340 if P else 280, "tmax": 100 if P else 76, "smax": 116 if P else 100})
    info = fore["info"]
    # the portal: the smallest circle (ellipse in 16:9) around every text box
    ax = 1.0 if P else 1.5
    rp = 120.0
    bcy = (info["top"] + info["bottom"]) / 2
    for b in fore["boxes"]:
        for (x, y) in ((b[0], b[1]), (b[0] + b[2], b[1]), (b[0], b[1] + b[3]), (b[0] + b[2], b[1] + b[3])):
            dx = (x - W / 2) / ax
            dy = y - bcy
            rp = max(rp, (dx * dx + dy * dy) ** 0.5)
    rp += 46 if P else 40
    land = _cue(X, p, t, d, info["val"] or info["text"], min(2.6, max(1.6, d * 0.45)), 1.6)
    C = _base_cfg(X, F_, cid, t, d, land, fore, portal, 0)
    C.update({"T0": round(land - t + 0.12, 3), "FD": 0.32, "GROUND": ground, "PORTAL": portal, "C1": c1, "C2": c2, "ORB": _mix(c2, "#ffffff", 0.7),
              "N": layers, "KIND": kind, "CX": round(W / 2, 1), "CY": round(bcy, 1), "AXS": ax,
              "R0": round(0.55 * H if P else 0.62 * H, 1), "RP": round(rp, 1), "DARK": 1 if dark else 0})
    inner = f'<svg class="a7-path" viewBox="0 0 10 10" aria-hidden="true"><path d="{_esc(path)}"/></svg>' if path else ""
    s = _stage(X, cid, t, d, {**p, "_under": ground}, "ot", inner, fore)
    js = r"""
const N=C.N+3, DZ=0.42, ZL=1+(N-1)*DZ, CZE=ZL-C.R0/C.RP, K=C.TC/2.6, TA=0.5*K, TB=1.2*K;
let P2=null, PB=null; if(C.KIND==='svg'){ const pe=q('.a7-path path'); P2=new Path2D(pe.getAttribute('d')); try{ PB=pe.getBBox(); }catch(e){ PB={x:0,y:0,width:10,height:10}; } }
const r=RNG(C.SEED); const GAP=[], BEAD=[]; for(let i=0;i<N;i++){ GAP.push(r()*6.283); BEAD.push(r()*6.283); }
const shapePath=(rad)=>{ g.beginPath(); if(C.KIND==='ring'){ g.arc(0,0,rad,0,6.2832); } else if(C.KIND==='rounded-square'){ g.roundRect(-rad,-rad,rad*2,rad*2,rad*0.34); } };
const layer=(i,rad,rot,alpha)=>{ if(rad<2||alpha<=0.004) return; g.save(); g.translate(C.CX,C.CY); g.scale(C.AXS,1); g.rotate(rot);
 const gr=g.createLinearGradient(-rad,-rad,rad,rad); gr.addColorStop(0,C.C1); gr.addColorStop(1,C.C2);
 const passes=[[16,0.05],[7,0.13],[2.6,1]];
 for(const ps of passes){ g.globalAlpha=alpha*ps[1]; g.strokeStyle=gr; g.lineWidth=ps[0]/C.AXS;
  if(C.KIND==='svg'){ const sc=rad*2/Math.max(PB.width,PB.height,1); g.save(); g.scale(sc,sc); g.translate(-PB.x-PB.width/2,-PB.y-PB.height/2); g.lineWidth=ps[0]/sc/C.AXS; g.stroke(P2); g.restore(); }
  else if(C.KIND==='ring'){ g.beginPath(); g.arc(0,0,rad,GAP[i]+0.22,GAP[i]+6.283-0.22); g.stroke(); }
  else { shapePath(rad); g.stroke(); } }
 g.globalAlpha=alpha; g.fillStyle=C.ORB; for(let k=0;k<3;k++){ const a=BEAD[i]+k*2.094; const bx=Math.cos(a)*rad, by=Math.sin(a)*rad; if(C.KIND!=='svg'){ g.beginPath(); g.arc(bx,by,Math.max(1.5,3.2*Math.min(1,rad/400)),0,6.2832); g.fill(); } }
 g.restore(); };
const BGV=(()=>{ const c=mk(C.W,C.H), x=c.getContext('2d'); x.fillStyle=C.GROUND; x.fillRect(0,0,C.W,C.H); const gr=x.createRadialGradient(C.CX,C.CY,0,C.CX,C.CY,Math.max(C.W,C.H)*0.7); gr.addColorStop(0,rgba(C.C1,0.10)); gr.addColorStop(1,'rgba(0,0,0,0.3)'); x.fillStyle=gr; x.fillRect(0,0,C.W,C.H); return c; })();
const orb=(x,y,sz,a)=>{ g.save(); g.globalCompositeOperation='lighter'; const gr=g.createRadialGradient(x,y,0,x,y,sz*4); gr.addColorStop(0,rgba(C.ORB,0.9*a)); gr.addColorStop(0.18,rgba(C.C2,0.45*a)); gr.addColorStop(1,rgba(C.C2,0)); g.fillStyle=gr; g.fillRect(x-sz*4,y-sz*4,sz*8,sz*8);
 g.globalCompositeOperation='source-over'; g.globalAlpha=a; g.fillStyle='#ffffff'; g.beginPath(); g.arc(x,y,sz*0.55,0,6.2832); g.fill(); g.restore(); };
const draw=(T)=>{ g.setTransform(1,0,0,1,0,0); g.globalAlpha=1; g.globalCompositeOperation='source-over'; g.drawImage(BGV,0,0);
 const trav=ei((T-TB)/Math.max(0.3,C.TC-TB)); const cz=CZE*trav+0.018*Math.max(0,T-C.TC);
 for(let i=N-1;i>=0;i--){ const zi=1+i*DZ, rel=zi-cz; if(rel<0.1) continue;
  const bl=e5((T-TA-(N-1-i)*0.05)/Math.max(0.3,TB-TA)); const grow=lerp(0.3,1,bl); const rad=C.R0/rel*grow;
  let a=lerp(0.24,1,bl)*ss(0.1,0.42,rel); if(i===N-1) a=Math.max(a,0.35);
  const rot=(i%2?1:-1)*(T*0.11+0.6*bl)+i*0.4; layer(i,rad,rot,a); }
 // the portal: the deepest layer opens like an iris on the cue
 const io=e5((T-C.TC+0.18)/0.65); const relL=ZL-cz, radL=C.R0/relL;
 if(io>0){ g.save(); g.translate(C.CX,C.CY); g.scale(C.AXS,1); g.fillStyle=rgba(C.C1,0.18*io); g.beginPath(); g.arc(0,0,radL*0.985,0,6.2832); g.fill();
  const nb=8, ro=radL*0.985*io, tw=(1-io)*0.9; g.fillStyle=C.PORTAL; g.beginPath(); for(let k=0;k<=nb*4;k++){ const a=k/(nb*4)*6.2832+tw; const wob=1-(1-io)*0.12*Math.abs(Math.cos(a*nb/2)); const rr=ro*wob; if(k===0) g.moveTo(Math.cos(a)*rr,Math.sin(a)*rr); else g.lineTo(Math.cos(a)*rr,Math.sin(a)*rr); } g.closePath(); g.fill();
  if(io<1){ g.strokeStyle=rgba(C.C2,0.5*(1-io)); g.lineWidth=2/C.AXS; for(let k=0;k<nb;k++){ const a=k/nb*6.2832+tw; g.beginPath(); g.moveTo(Math.cos(a)*ro,Math.sin(a)*ro); g.lineTo(Math.cos(a+1.1)*radL*0.985,Math.sin(a+1.1)*radL*0.985); g.stroke(); } }
  g.restore(); }
 // the orb: the point at the start, then it swings ahead on a spiral, then circles the rim
 let ox=C.CX, oy=C.CY, osz=C.H*0.012*(0.5+0.5*eo(T/Math.max(0.2,TA)));
 if(T>TB&&T<C.TC){ const u=c01((T-TB)/(C.TC-TB)); const rr=Math.sin(Math.PI*u)*C.H*0.2; const th=0.6+u*5.4; ox=C.CX+Math.cos(th)*rr*C.AXS; oy=C.CY+Math.sin(th)*rr*0.8; osz=C.H*lerp(0.012,0.02,Math.sin(Math.PI*u)); }
 else if(T>=C.TC){ const u=eo((T-C.TC)/0.6); const th=0.6+5.4+(T-C.TC)*0.7; const rr=lerp(0,radL*1.02,u); ox=C.CX+Math.cos(th)*rr*C.AXS; oy=C.CY+Math.sin(th)*rr; osz=C.H*0.011; }
 orb(ox,oy,osz,1);
 grain(T,0.04); fore(T);
};
"""
    _driver(X, s, t, d, C, js)
    X.sfx(t + C["TC"] * 1.2 / 2.6, "whoosh_soft", 0.25)
    X.sfx(land, "whoosh_deep", 0.4, at="hit")


FX = {"aurora_band": aurora_band, "constellation_form": constellation_form, "rising_dust": rising_dust,
      "geo_drift": geo_drift, "marble_flow": marble_flow, "orb_tunnel": orb_tunnel}
