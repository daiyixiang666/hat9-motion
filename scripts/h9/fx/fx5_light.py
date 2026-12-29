"""fx5 light · six effects whose appeal is light, material and surface, all drawn procedurally (SVG filters, canvas):
blueprint_draw · xray_scan · spotlight_stage · glass_number · emboss_foil · heat_map.

blueprint_draw   a technical drawing builds itself: grid paper, construction lines, the outline (box / SVG path / a
                 picture's silhouette) at the true proportions of the user's measurements, dimension arrows carrying the
                 user's numbers; then a light sweep turns the outline into a solid, lit object
xray_scan        a scan bar passes over an object; behind the bar the surface becomes its inside — bands sized by the
                 true shares of 1–6 components, each labelled as the bar reaches it; on the cue the bar parks on one
spotlight_stage  a dark stage; a hard-edged spot with a volumetric cone and drifting dust searches, then lands on the
                 subject; its floor shadow swings with the light; secondary lights come up on the supporting items
glass_number     a huge number of thick refractive glass over a moving field: edge refraction with chromatic split,
                 bevel highlights from an orbiting light, a caustic thrown on the ground behind; exact count-up optional
emboss_foil      a brass die comes down on paper / leather / metal and lifts: the words are left debossed, filled with
                 foil that catches a travelling light; registration marks in the corners
heat_map         a thermal field: values diffuse in from the data to a true colour scale with a legend; the hottest cell
                 pulses and gets a callout on the cue; grid · points over a picture · a 52 × 7 calendar

Every effect has its own 16:9 and 9:16 composition (1:1 / 4:5 / 3:4 reuse the 9:16 one). Motion is one pure function of
the time inside the beat (a proxy tween whose onUpdate redraws from the timeline time), so any frame renders on its own;
noise is seeded. Colours come only from the style tokens (--bg --fg --muted --accent --card --card-fg and --k-*).
"""
import hashlib
import importlib.util
import json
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

CSS = r"""
.l5-root { position:absolute; inset:0; overflow:hidden; }
.l5-root .abs { position:absolute; left:0; top:0; }
.l5-root svg.l5-svg, .l5-root canvas.l5-cv { position:absolute; left:0; top:0; overflow:visible; }
.l5-root .lbl { position:absolute; font-family:var(--f-body); font-weight:800; color:var(--fg); white-space:nowrap; line-height:1.25; }
.l5-root .ttl { position:absolute; font-family:var(--f-display); font-weight:900; color:var(--fg); line-height:1.18; }
.l5-root .ttl .sl, .l5-root .lbl .sl { display:block; white-space:nowrap; }
.l5-root .num { font-family:var(--f-num, var(--f-display)); font-weight:900; font-variant-numeric:tabular-nums; line-height:1; white-space:nowrap; }
.l5-root .mono { font-family:var(--f-mono, var(--f-body)); font-variant-numeric:tabular-nums; }
"""

FRAME = 1.0 / 30


def _css(X, key, text):
    X.css("fx-l5", CSS)
    X.css(key, text)


def _warn(msg):
    print(f"warning: {msg}", file=sys.stderr)


def _err(fx, msg):
    raise SystemExit(f"{fx}：{msg}")


def _hex(c):
    """'#abc' / '#aabbcc' / 'rgb(…)' → (r, g, b) ints; None when unreadable."""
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
    """colour a mixed toward b by w (0 → a, 1 → b), as #rrggbb."""
    ca = _hex(a) or (128, 128, 128)
    cb = _hex(b) or (128, 128, 128)
    r = [int(round(ca[i] + (cb[i] - ca[i]) * w)) for i in range(3)]
    return f"#{r[0]:02x}{r[1]:02x}{r[2]:02x}"


def _lum(c):
    rgb = _hex(c) or (128, 128, 128)
    out = []
    for v in rgb:
        v = v / 255.0
        out.append(v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4)
    return 0.2126 * out[0] + 0.7152 * out[1] + 0.0722 * out[2]


def _contrast(a, b):
    la = _lum(a)
    lb = _lum(b)
    hi = max(la, lb)
    lo = min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def _colors(X, p):
    """(palette, mark): the palette of the style tokens and the stressed colour that reads ≥ 3:1 on the ground."""
    pal = A.pal(X, p)
    mark = pal.get("accent", "#e2321f")
    for key in ("accent", "fg"):
        c = pal.get(key)
        if c and _contrast(c, pal.get("bg", "#ffffff")) >= 3.0:
            mark = c
            break
    return pal, mark


def _accent2(X, pal):
    tok = X.S.get("tokens", {})
    c = tok.get("accent2")
    if c and _hex(c) and _hex(c) != _hex(pal.get("accent")):
        return c
    return _mix(pal.get("accent", "#e2321f"), "#ffd25a", 0.55)


def _fit(text, w, max_px, min_px, lines=1, lh=1.2):
    f = FT.fit_text(A.strip(text), w, max_px * lh * lines + 1, max_px, min_px, lh=lh, max_lines=lines)
    return f.px, f.lines


def _tw(text, px):
    """rendered width (px) of a line of text at px."""
    return FT.width(A.strip(text)) * px


def _lines(X, lines):
    out = ""
    for ln in lines:
        out += f'<span class="sl">{X.rich(ln)}</span>'
    return out


def _esc(s):
    return str(s).replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")


def _num(fx, v, key):
    """a number from 12 · "12.5" · "1,234" · "¥29.9" · "15.2 cm" · "40%" (the first number in the text); None if none."""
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
    return len(m.group(1)) if m else 0


def _cue(X, p, key, t, dflt):
    """an absolute time from p[key] ("@词" → when it is said, a number → seconds into the beat), else dflt."""
    return K.U.when(X, p.get(key), t, dflt)


def _seed(*parts):
    h = hashlib.md5("|".join(str(x) for x in parts).encode("utf-8")).hexdigest()
    return int(h[:8], 16)


def _driver(X, s, t, d, js):
    """one proxy tween over the whole beat; `js` is the body of draw(T) (T = seconds into the beat), with R = the stage
    root element and q(sel) = R.querySelector(sel). Every frame is a pure function of T."""
    code = ("(()=>{const R=document.querySelector(\"" + s + "\"); if(!R) return; const q=c=>R.querySelector(c); const qa=c=>Array.from(R.querySelectorAll(c));"
            "const cl=(x,a,b)=>Math.max(a,Math.min(b,x)); const c01=x=>cl(x,0,1); const lerp=(a,b,u)=>a+(b-a)*u;"
            "const ss=(a,b,x)=>{const u=c01((x-a)/(b-a)); return u*u*(3-2*u);}; const eo=u=>1-Math.pow(1-c01(u),3); const e5=u=>1-Math.pow(1-c01(u),5);"
            "const ei=u=>{u=c01(u); return u<.5?4*u*u*u:1-Math.pow(-2*u+2,3)/2;}; const bo=u=>{u=c01(u); const c=1.70158*1.4; return 1+(c+1)*Math.pow(u-1,3)+c*Math.pow(u-1,2);};"
            "const hs=(i)=>{let x=Math.sin(i*127.1+311.7)*43758.5453; return x-Math.floor(x);};"
            + js +
            f"const V={{ph:0}}; draw(0); tl.fromTo(V,{{ph:0}},{{ph:{d:.3f},duration:{d:.3f},ease:\"none\",immediateRender:false,onUpdate:()=>draw(V.ph)}},{t:.3f});}})();")
    X.tw(code)


def _media_still(X, src):
    """project url of a still for a picture or clip param (first frame of a clip / animated picture)."""
    M = A.load("_media")
    its = M.items(X, {"media": src})
    if not its:
        return None
    it = its[0]
    return M.still(X, it)


def _img_size(X, url):
    from PIL import Image
    try:
        with Image.open(X.out / url) as im:
            return im.size
    except Exception:
        return (1600, 1000)


# ================================================================================================ glass_number
GLASS_CSS = r"""
.l5-root .gn-cap { position:absolute; font-family:var(--f-body); font-weight:800; color:var(--gn-ink); line-height:1.25; text-align:center; }
.l5-root .gn-cap .sl { display:block; white-space:nowrap; }
.l5-root .gn-cap .k { font-family:var(--f-mono, var(--f-body)); font-weight:700; letter-spacing:.14em; color:var(--gn-ink); opacity:.72; }
.l5-root svg.gn text { font-family:var(--f-num, var(--f-display)); font-weight:900; font-variant-numeric:tabular-nums; }
"""


def _field_png(X, pal, a2, w, h, seed):
    """the moving field behind the glass: soft blobs of the style colours over the ground, a fine grid of lines on top
    (lines are what show the refraction bending). Rendered once at build time."""
    from PIL import Image, ImageDraw, ImageFilter
    import random
    key = hashlib.md5(f"{pal}|{a2}|{w}|{h}|{seed}".encode()).hexdigest()[:10]
    dst = X.out / "assets" / "img" / f"gn_field_{key}.jpg"
    url = f"assets/img/{dst.name}"
    if dst.exists():
        return url
    dst.parent.mkdir(parents=True, exist_ok=True)
    bg = pal.get("bg", "#111111")
    dark = _lum(bg) < 0.25
    base = _mix(bg, "#000000", 0.25) if dark else _mix(bg, "#ffffff", 0.1)
    sw, sh = w // 2, h // 2
    im = Image.new("RGB", (sw, sh), _hex(base))
    dr = ImageDraw.Draw(im)
    rng = random.Random(seed)
    cols = [pal.get("accent", "#e2321f"), a2, _mix(pal.get("accent", "#e2321f"), pal.get("fg", "#ffffff"), 0.35),
            _mix(a2, bg, 0.3), pal.get("accent", "#e2321f"), _mix(pal.get("fg", "#ffffff"), bg, 0.55)]
    for k in range(9):
        r = rng.uniform(0.16, 0.34) * sw
        x = rng.uniform(0.0, 1.0) * sw
        y = rng.uniform(0.0, 1.0) * sh
        c = _mix(cols[k % len(cols)], base, 0.15 if dark else 0.05)
        dr.ellipse([x - r, y - r, x + r, y + r], fill=_hex(c))
    im = im.filter(ImageFilter.GaussianBlur(sw * 0.07))
    im = im.resize((w, h), Image.BICUBIC)
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    lc = (255, 255, 255, 46) if dark else (0, 0, 0, 34)
    step = 64
    for x in range(0, w, step):
        od.line([(x, 0), (x, h)], fill=lc, width=2)
    for y in range(0, h, step):
        od.line([(0, y), (w, y)], fill=lc, width=2)
    im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
    im.save(dst, quality=90)
    return url


def glass_number(X, cid, t, d, p):
    """玻璃数字 Glass Number: a huge number of thick refractive glass over a moving field (the user's picture, or soft
    blobs of the style colours under a fine grid). The glass bends the field at its edges (displacement from the glyph's
    own bevel, split into red / green / blue for a chromatic edge), its bevel catches an orbiting light, and it throws a
    caustic on the ground behind. It condenses out of the field, the light flashes across it on the cue, and it can
    count up exactly. 16:9: number centred on the frame, caption under it. 9:16: caption on top, the number standing on
    a glass floor with its reflection running down to the bottom edge."""
    F_ = "glass_number"
    P = X.portrait
    W, H = X.W, X.H
    G = A.frame(X, p)
    pal, mark = _colors(X, p)
    a2 = _accent2(X, pal)
    raw = p.get("value")
    txt = p.get("text")
    if raw is None and not txt:
        A.need(F_, t, p, ["value（要显示的数字，如 128 或 \"3.5\"）或 text（一个很短的词）"])
        raw = 0
    unit = str(p.get("unit") or "")
    label = str(p.get("label") or p.get("note") or "")
    kicker = str(p.get("kicker") or "")
    val = None
    dec = 0
    if txt:
        shown = A.strip(str(txt))
        if len(shown) > 8:
            _err(F_, f"`text` 最多 8 个字（玻璃字要够大才读得清），现在是 {len(shown)} 个：{shown!r}")
    else:
        val = _num(F_, raw, "value")
        if val is None:
            _err(F_, f"`value` 应该是数字，现在是 {raw!r}；不是数字的话请用 `text`")
        dec = int(p["dec"]) if p.get("dec") is not None else _dec_of(raw)
        shown = A.fmt(val, dec)
    frm = None
    if val is not None and p.get("from") is not None:
        frm = _num(F_, p.get("from"), "from")
        if frm is None:
            _err(F_, f"`from` 应该是数字（从几开始数），现在是 {p.get('from')!r}")

    # ---- the number: as big as the frame allows (glyph height ≤ 46 % of the frame height in 16:9, 30 % in 9:16)
    from h9 import fit as _f
    chars = shown
    num_em = 0.0
    for ch in chars:
        if ch.isdigit():
            num_em += 0.62
        elif ch in ",.":
            num_em += 0.3
        elif ch in "+-%":
            num_em += 0.6
        else:
            num_em += _f.width(ch)
    upx_ratio = 0.34
    unit_em = (_f.width(unit) * upx_ratio + 0.08) if unit else 0.0
    if P:
        # 9:16: the number alone spans x 120–960 (centred on 540, clear of the right-hand buttons below y 960);
        # the unit stands in glass above its right end
        fs = min(600.0, 840.0 / max(0.6, num_em))
        ufs = max(72.0, min(fs * 0.3, 840.0 / max(0.5, _f.width(unit)))) if unit else 0.0
    else:
        max_w = 1640
        fs = 520
        if fs * (num_em + unit_em) > max_w:
            fs = max_w / (num_em + unit_em)
        ufs = fs * upx_ratio
        if unit and ufs < 34:
            ufs = 34
    cx = W / 2
    if P:
        base_y = 1010.0                         # glyph baseline: the glass floor
        lab_top = 300.0
    else:
        base_y = 470 + fs * 0.36                # optical centre of the digits near y 470
        lab_top = base_y + fs * 0.12 + 40
    glyph_h = fs * 0.72
    top_y = base_y - glyph_h

    # ---- caption
    cap_html = ""
    if label or kicker:
        lpx_max = 64 if P else 46
        lpx_min = 56 if P else 34
        cw = 900 if P else 1400
        lpx, ll = _fit(label, cw, lpx_max, lpx_min, 2, lh=1.25) if label else (lpx_max, [])
        kpx = 32 if P else 30
        inner = ""
        if kicker:
            inner += f'<span class="sl k" style="font-size:{kpx}px">{X.rich(kicker)}</span>'
        inner += _lines(X, ll).replace('class="sl"', f'class="sl" style="font-size:{lpx}px"')
        hh = (kpx * 1.5 if kicker else 0) + lpx * 1.25 * len(ll)
        if P:
            top = max(lab_top, top_y - (ufs * 1.05 if unit else 0) - 90 - hh)
        else:
            top = min(lab_top, G["y1"] - hh)
        cap_html = f'<div class="gn-cap" style="left:{cx - cw / 2:.0f}px; width:{cw:.0f}px; top:{top:.0f}px">{inner}</div>'

    # ---- the field
    seed = _seed(F_, cid, shown)
    media = p.get("media") or p.get("image")
    fw, fh = int(W * 1.3), int(H * 1.3)
    if media:
        furl = _media_still(X, media)
        par = "xMidYMid slice"
    else:
        furl = _field_png(X, pal, a2, fw, fh, seed)
        par = "none"
    fx0, fy0 = -(fw - W) / 2, -(fh - H) / 2

    bg = pal.get("bg", "#111")
    dark = _lum(bg) < 0.3
    ink = "#ffffff" if (media or dark) else pal.get("fg", "#111")
    ink2 = _mix(ink, bg, 0.35)
    # the glass: edge refraction scale, bevel blur and light height scale with the glyph size
    bev = max(6.0, fs * 0.035)
    disp = fs * 0.16
    fid = f"gnf_{cid}"
    tx_attr = f'x="{cx:.1f}" y="{base_y:.1f}" text-anchor="middle" font-size="{fs:.1f}"'
    if P and unit:
        unit_ts = f'<tspan font-size="{ufs:.1f}" x="{cx + 420:.1f}" y="{top_y - ufs * 0.2:.1f}" text-anchor="end">{_esc(unit)}</tspan>'
    else:
        unit_ts = f'<tspan font-size="{ufs:.1f}" dx="{fs * 0.06:.1f}">{_esc(unit)}</tspan>' if unit else ""
    start_txt = A.fmt(frm, dec) if frm is not None else shown
    num_t = f'<tspan class="gn-v">{_esc(start_txt)}</tspan>{unit_ts}'
    sobel_x = "-1 0 1 -2 0 2 -1 0 1"
    sobel_y = "-1 -2 -1 0 0 0 1 2 1"
    chans = ""
    comp = []
    for i, (sc, row) in enumerate(((1.0, "1 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0"), (1.1, "0 0 0 0 0  0 1 0 0 0  0 0 0 0 0  0 0 0 1 0"), (1.22, "0 0 0 0 0  0 0 0 0 0  0 0 1 0 0  0 0 0 1 0"))):
        chans += (f'<feDisplacementMap class="gn-dm" data-k="{sc}" in="fieldb" in2="nmap" scale="{disp * sc:.1f}" xChannelSelector="R" yChannelSelector="G" result="d{i}"/>'
                  f'<feColorMatrix in="d{i}" type="matrix" values="{row}" result="c{i}"/>')
        comp.append(f"c{i}")
    filt = (f'<filter id="{fid}" x="-8%" y="-25%" width="116%" height="150%" color-interpolation-filters="sRGB">'
            f'<feGaussianBlur in="SourceAlpha" stdDeviation="{bev:.1f}" result="bl"/>'
            f'<feColorMatrix in="bl" type="matrix" values="0 0 0 1 0  0 0 0 1 0  0 0 0 1 0  0 0 0 0 1" result="h"/>'
            f'<feConvolveMatrix in="h" order="3" kernelMatrix="{sobel_x}" divisor="{0.5:.2f}" bias="0.5" preserveAlpha="true" edgeMode="duplicate" result="gx"/>'
            f'<feConvolveMatrix in="h" order="3" kernelMatrix="{sobel_y}" divisor="{0.5:.2f}" bias="0.5" preserveAlpha="true" edgeMode="duplicate" result="gy"/>'
            f'<feColorMatrix in="gx" type="matrix" values="1 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 0 1" result="rx"/>'
            f'<feColorMatrix in="gy" type="matrix" values="0 0 0 0 0  0 1 0 0 0  0 0 0 0 0  0 0 0 0 1" result="ry"/>'
            f'<feComposite in="rx" in2="ry" operator="arithmetic" k1="0" k2="1" k3="1" k4="0" result="nmap0"/>'
            f'<feComposite in="nmap0" in2="h" operator="arithmetic" k2="1" k3="0.16" k4="-0.08" result="nmap1"/>'
            f'<feColorMatrix in="nmap1" type="matrix" values="1 0 0 0 0  0 1 0 0 0  0 0 0 0 0.5  0 0 0 0 1" result="nmap"/>'
            f'<feImage class="gn-fi" href="{furl}" x="{fx0:.1f}" y="{fy0:.1f}" width="{fw}" height="{fh}" preserveAspectRatio="{par}" result="field"/>'
            f'<feGaussianBlur in="field" stdDeviation="{max(1.5, fs * 0.004):.1f}" result="fieldb"/>'
            + chans +
            f'<feComposite in="c0" in2="c1" operator="arithmetic" k2="1" k3="1" result="c01"/>'
            f'<feComposite in="c01" in2="c2" operator="arithmetic" k2="1" k3="1" result="refr"/>'
            # thick glass: a little brighter and cooler than what is behind it, so the shape reads on any field
            f'<feColorMatrix in="refr" type="matrix" values="1.0 0 0 0 0.09  0 1.0 0 0 0.10  0 0 1.02 0 0.13  0 0 0 1 0" result="tint"/>'
            f'<feComposite in="tint" in2="SourceAlpha" operator="in" result="body"/>'
            # bevel light: specular off the blurred alpha (the glyph's rounded edge), from a light that orbits
            f'<feSpecularLighting in="bl" surfaceScale="{fs * 0.022:.1f}" specularConstant="1.25" specularExponent="22" lighting-color="#ffffff" result="sp">'
            f'<fePointLight class="gn-lt" x="{cx:.0f}" y="{top_y - 300:.0f}" z="{fs * 0.9:.0f}"/></feSpecularLighting>'
            f'<feComposite in="sp" in2="SourceAlpha" operator="in" result="spc"/>'
            # edges: a dark rim just inside the outline and a thin bright line on the outline itself
            f'<feMorphology in="SourceAlpha" operator="erode" radius="{max(2.0, fs * 0.008):.1f}" result="er"/>'
            f'<feComposite in="SourceAlpha" in2="er" operator="out" result="rim"/>'
            f'<feFlood flood-color="#0b0f1a" flood-opacity="0.55" result="rk"/><feComposite in="rk" in2="rim" operator="in" result="rimk"/>'
            f'<feGaussianBlur in="rimk" stdDeviation="{max(1.5, fs * 0.006):.1f}" result="rimb"/>'
            f'<feComposite in="rimb" in2="SourceAlpha" operator="in" result="rimc"/>'
            f'<feMorphology in="SourceAlpha" operator="dilate" radius="{max(1.5, fs * 0.004):.1f}" result="dl"/><feComposite in="dl" in2="SourceAlpha" operator="out" result="ol"/>'
            f'<feFlood flood-color="#ffffff" flood-opacity="0.75"/><feComposite in2="ol" operator="in" result="olw"/>'
            f'<feMerge result="glass"><feMergeNode in="body"/><feMergeNode in="rimc"/><feMergeNode in="olw"/></feMerge>'
            f'<feComposite in="spc" in2="glass" operator="arithmetic" k2="1" k3="1" result="lit"/>'
            f'</filter>')
    # caustic: light focused through the glass on to the ground, thrown away from the light; a soft shadow next to it
    cfid = f"gnc_{cid}"
    cfilt = (f'<filter id="{cfid}" x="-20%" y="-40%" width="140%" height="180%" color-interpolation-filters="sRGB">'
             f'<feMorphology in="SourceAlpha" operator="dilate" radius="{fs * 0.012:.1f}" result="dl"/>'
             f'<feMorphology in="SourceAlpha" operator="erode" radius="{fs * 0.012:.1f}" result="er"/>'
             f'<feComposite in="dl" in2="er" operator="out" result="ring"/>'
             f'<feGaussianBlur in="ring" stdDeviation="{fs * 0.01:.1f}" result="rb"/>'
             f'<feGaussianBlur in="SourceAlpha" stdDeviation="{fs * 0.04:.1f}" result="b"/>'
             f'<feFlood flood-color="#fff3d0" flood-opacity="0.9"/><feComposite in2="rb" operator="in" result="lines"/>'
             f'<feFlood flood-color="#fff3d0" flood-opacity="0.25"/><feComposite in2="b" operator="in" result="glow"/>'
             f'<feMerge><feMergeNode in="glow"/><feMergeNode in="lines"/></feMerge>'
             f'</filter>')
    sfid = f"gns_{cid}"
    sfilt = (f'<filter id="{sfid}" x="-20%" y="-40%" width="140%" height="180%">'
             f'<feGaussianBlur in="SourceAlpha" stdDeviation="{fs * 0.035:.1f}" result="b"/>'
             f'<feFlood flood-color="#000000" flood-opacity="{0.42 if not media else 0.5}"/><feComposite in2="b" operator="in"/></filter>')
    rfid = f"gnr_{cid}"
    defs = f'<defs>{filt}{cfilt}{sfilt}<linearGradient id="{rfid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".34"/><stop offset=".55" stop-color="#fff" stop-opacity="0"/></linearGradient>'
    defs += f'<mask id="{rfid}m"><rect x="0" y="{base_y:.0f}" width="{W}" height="{H - base_y:.0f}" fill="url(#{rfid})"/></mask></defs>'
    field_el = f'<image class="gn-bg" href="{furl}" x="{fx0:.1f}" y="{fy0:.1f}" width="{fw}" height="{fh}" preserveAspectRatio="{par}"/>'
    dim = ""
    if media:
        dim = f'<rect x="0" y="0" width="{W}" height="{H}" fill="#000" opacity=".38"/>'
    # a soft dark halo behind the number so the bright edges read on a busy field
    halo = (f'<radialGradient id="{fid}h" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#000" stop-opacity="{0.34 if (media or dark) else 0.12}"/>'
            f'<stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>')
    hw = fs * (num_em + (0 if P else unit_em)) * 0.7 + 200
    halo_el = f'<ellipse cx="{cx:.0f}" cy="{base_y - glyph_h / 2:.0f}" rx="{hw:.0f}" ry="{glyph_h * 0.95:.0f}" fill="url(#{fid}h)"/>'
    floor = ""
    if P:
        floor = (f'<line x1="0" y1="{base_y + 4:.0f}" x2="{W}" y2="{base_y + 4:.0f}" stroke="{ink}" stroke-opacity=".35" stroke-width="2"/>'
                 f'<rect x="0" y="{base_y + 4:.0f}" width="{W}" height="{H - base_y:.0f}" fill="#000" opacity=".16"/>')
    shadow = f'<g class="gn-sh"><text {tx_attr} filter="url(#{sfid})" fill="#000">{num_t}</text></g>'
    caus = f'<g class="gn-ca" style="mix-blend-mode:screen"><text {tx_attr} filter="url(#{cfid})" fill="#fff">{num_t}</text></g>'
    glass = f'<g class="gn-gl"><text class="gn-t" {tx_attr} filter="url(#{fid})" fill="#fff">{num_t}</text></g>'
    refl = ""
    if P:
        mirrored = num_t.replace("<tspan", '<tspan data-safe="ignore"')
        refl = (f'<g mask="url(#{rfid}m)" data-safe="ignore" aria-hidden="true"><g transform="translate(0 {2 * base_y + 8:.1f}) scale(1 -1)" opacity=".9" data-safe="ignore">'
                f'<text {tx_attr} filter="url(#{fid})" fill="#fff" data-safe="ignore">{mirrored}</text></g></g>')
    svg = (f'<svg class="l5-svg gn" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{defs}<defs>{halo}</defs>'
           f'<g class="gn-fieldg">{field_el}</g>{dim}{halo_el}{floor}{shadow}{caus}{refl}{glass}</svg>')
    _css(X, "fx-l5-glass", GLASS_CSS)
    body = f'<div class="f2-body l5-root gnr" style="--gn-ink:{ink}; --gn-ink2:{ink2}">{svg}{cap_html}</div>'
    s, _k = A.stage(X, cid, t, d, p, body)
    sv = f"{s} .gnr"

    # ---- timing: condense (0 → land), flash on the cue, count-up, hold with an orbiting light and a drifting field
    land = _cue(X, p, "at", t, t + min(0.9, d * 0.22))
    land = max(land, t + 0.45)
    land = min(land, t + d - 0.6)
    cnt0 = cnt1 = None
    if frm is not None:
        cnt0 = land - 0.05
        dur = max(0.9, min(2.2, d * 0.35))
        if cnt0 + dur > t + d - 0.5:
            dur = max(0.5, t + d - 0.5 - cnt0)
        cnt1 = cnt0 + dur
    T0 = land - t
    Tc0 = (cnt0 - t) if cnt0 is not None else -1
    Tc1 = (cnt1 - t) if cnt1 is not None else -1
    js = (f"const fi=qa('.gn-fi'), bgi=q('.gn-bg'), lt=q('.gn-lt'), dms=qa('.gn-dm'), gl=q('.gn-gl'), sh=q('.gn-sh'), ca=q('.gn-ca'), cap=q('.gn-cap'), vs=qa('.gn-v');"
          f"const T0={T0:.3f}, D={d:.3f}, cx={cx:.1f}, ty={top_y:.1f}, gh={glyph_h:.1f}, fs={fs:.1f}, fx0={fx0:.1f}, fy0={fy0:.1f}, disp={disp:.1f}, P={1 if P else 0};"
          f"const Tc0={Tc0:.3f}, Tc1={Tc1:.3f}, A0={frm if frm is not None else 0}, A1={val if val is not None else 0}, DEC={dec};"
          "const draw=(T)=>{"
          # field drifts on a slow Lissajous, never repeating within a beat
          "const dx=Math.sin(T*0.31)*70+T*9, dy=Math.cos(T*0.23)*44; const fx=(fx0+dx).toFixed(1), fy=(fy0+dy).toFixed(1);"
          "bgi.setAttribute('x',fx); bgi.setAttribute('y',fy); fi.forEach(e=>{e.setAttribute('x',fx); e.setAttribute('y',fy);});"
          # condense: refraction strength and body opacity grow, the glass sinks from 1.06 to 1
          "const u=ss(0, T0, T), k=e5((T-T0+0.5)/0.7);"
          "dms.forEach(e=>e.setAttribute('scale',(disp*parseFloat(e.dataset.k)*(0.25+0.75*u)).toFixed(1)));"
          "const sc=1+0.06*(1-eo(T/Math.max(0.3,T0)))-0.012*Math.sin(Math.PI*c01((T-T0)/0.35));"
          "const tilt=Math.sin(T*0.55)*3.2;"
          "gl.setAttribute('opacity',(0.15+0.85*u).toFixed(3));"
          "gl.style.transformOrigin=cx+'px '+(ty+gh/2)+'px'; gl.style.transform='scale('+sc.toFixed(4)+') skewX('+(tilt*0.35).toFixed(2)+'deg)';"
          # the light: sweeps hard across on the cue (the flash), then orbits slowly above the glyphs
          "let lx, ly; const fl=c01((T-T0+0.15)/0.55);"
          "if(T<T0-0.15){ lx=cx-fs*2.2; ly=ty-fs*0.6; } else if(fl<1){ lx=cx+lerp(-fs*2.2, fs*2.2, ei(fl)); ly=ty-fs*0.25; }"
          "else { const a=(T-T0-0.4)*0.9; lx=cx+fs*2.2*Math.cos(a)*-1; ly=ty+gh*0.2-fs*0.75*Math.abs(Math.sin(a*0.7+0.6)); }"
          "lt.setAttribute('x',lx.toFixed(0)); lt.setAttribute('y',ly.toFixed(0));"
          # caustic + shadow land on the ground away from the light; the caustic pattern swims
          "const ax=(cx-lx)/(fs*2.2), off=fs*0.12;"
          "sh.setAttribute('transform','translate('+(ax*off*1.4).toFixed(1)+' '+(off*0.8).toFixed(1)+')'); sh.setAttribute('opacity',(u*0.9).toFixed(3));"
          "ca.setAttribute('transform','translate('+(ax*off*0.9).toFixed(1)+' '+(off*0.55).toFixed(1)+')'); ca.setAttribute('opacity',(u*(0.55+0.25*Math.sin(T*1.7))).toFixed(3));"
          
          "if(cap){ const cu=eo((T-T0-0.1)/0.5); cap.style.opacity=cu.toFixed(3); cap.style.transform='translateY('+((1-cu)*24).toFixed(1)+'px)'; }"
          "if(Tc0>=0){ let v; if(T<=Tc0) v=A0; else if(T>=Tc1) v=A1; else { const w=1-Math.pow(1-(T-Tc0)/(Tc1-Tc0),3); v=A0+(A1-A0)*w; }"
          " const s=(Math.round(v*Math.pow(10,DEC))/Math.pow(10,DEC)).toLocaleString('en-US',{minimumFractionDigits:DEC,maximumFractionDigits:DEC}); vs.forEach(e=>{ if(e.textContent!==s) e.textContent=s; }); }"
          "};")
    _driver(X, s, t, d, js)
    X.sfx(land + 0.12, "whoosh_soft", 0.35, at="hit")         # the flash crosses the middle of the number
    if cnt0 is not None:
        _ticks(X, cnt0, cnt1)
        X.sfx(cnt1, "pop", 0.4, at="hit")


def _ticks(X, a, b, n=None):
    """rhythmic ticks for a count-up from a to b with an ease-out: dense first, sparse at the end (as the digits slow)."""
    if b - a < 0.25:
        return
    if n is None:
        n = max(3, min(9, int((b - a) / 0.16)))
    for i in range(n):
        u = i / n
        w = 1 - (1 - u) ** (1 / 3.0)          # inverse of the cubic ease-out: equal value steps → times
        X.sfx(a + (b - a) * w, "tick", 0.22, at="hit")


# ================================================================================================ emboss_foil
EMB_CSS = r"""
.l5-root .ef-persp { position:absolute; inset:0; perspective:2200px; }
.l5-root .ef-plate { position:absolute; transform-style:preserve-3d; }
.l5-root .ef-plate svg { position:absolute; left:0; top:0; overflow:visible; }
.l5-root .ef-die { position:absolute; box-sizing:border-box; border-radius:10px;
  background:linear-gradient(160deg, #f3d692 0%, #c8a04e 34%, #8d6a26 62%, #d9b462 100%);
  box-shadow:inset 0 3px 0 rgba(255,250,225,.75), inset 0 -6px 0 rgba(70,45,10,.55), inset 0 0 0 2px rgba(60,40,8,.35); }
.l5-root .ef-die::before { content:""; position:absolute; inset:7%; border-radius:6px;
  background:repeating-linear-gradient(90deg, rgba(255,255,255,.07) 0 2px, rgba(0,0,0,.05) 2px 5px); box-shadow:inset 0 2px 8px rgba(0,0,0,.35); }
.l5-root .ef-die::after { content:""; position:absolute; left:36%; right:36%; top:-46%; height:46%; border-radius:8px 8px 0 0;
  background:linear-gradient(90deg, #6b5020, #e2c070 40%, #f6e2a6 50%, #b38a3a 70%, #5a4218); }
.l5-root .ef-dsh { position:absolute; border-radius:14px; background:#000; }
"""

FOILS = {
    "gold": ("#7a5410", "#c9952e", "#f7dc8a", "#fff6d6"),
    "silver": ("#5d6168", "#a9aeb6", "#e4e7ec", "#ffffff"),
    "copper": ("#5e2a12", "#b0603a", "#f0a77c", "#ffe2cf"),
    "rose": ("#6e3440", "#c07c88", "#f1c2c8", "#fff0f2"),
}
MATERIALS = ("paper", "leather", "metal")


def emboss_foil(X, cid, t, d, p):
    """压印烫金 Emboss Foil: a plate of material (paper, leather, metal) under a brass die. The die comes down (its shadow
    sharpening as it nears), presses — the plate gives, the frame jolts — and lifts; the words are left debossed into
    the material, under a foil carrier sheet that peels away to show the foil. The foil then catches a light that keeps
    travelling while the plate tilts slowly. Registration marks sit in the plate corners. 16:9: a landscape plate in
    the middle of the frame. 9:16: a tall plate from under the header down past the bottom edge, the words in its upper
    half."""
    F_ = "emboss_foil"
    P = X.portrait
    W, H = X.W, X.H
    G = A.frame(X, p)
    pal, mark = _colors(X, p)
    text = str(p.get("text") or p.get("value") or "").strip()
    if not text:
        A.need(F_, t, p, ["text（压进去的字：标题、价格、结论）"])
        text = "—"
    if len(A.strip(text).replace("|", "")) > 24:
        _err(F_, f"`text` 最多 24 个字（压印要字大才有质感），现在是 {len(A.strip(text))} 个")
    sub = str(p.get("sub") or "")
    mat = A.choice(F_, p, "material", MATERIALS, "paper")
    foil = p.get("foil") or "gold"
    if foil not in tuple(FOILS) + ("accent", "none"):
        _err(F_, f"`foil` 只能是 gold / silver / copper / rose / accent / none，现在是 {foil!r}")
    marks = p.get("marks") is not False

    # ---- plate
    if P:
        px0, py0, pw, ph = 70.0, 300.0, 940.0, 1720.0
        tx0, tw_, ty_c = 130.0, 820.0, 760.0
        max_px, min_px = 190.0, 72.0
    else:
        px0, py0, pw, ph = 230.0, 140.0, 1460.0, 760.0
        tx0, tw_, ty_c = 330.0, 1260.0, 470.0
        max_px, min_px = 210.0, 64.0
    lines = [ln for ln in A.strip(text).split("|") if ln.strip()] or [A.strip(text)]
    f = FT.fit_text(" ".join(lines) if len(lines) == 1 else "|".join(lines), tw_, max_px * 1.15 * 3 + 2, max_px, min_px, lh=1.12, max_lines=3)
    fs = f.px
    tl_ = f.lines
    spx = 0
    sl = []
    if sub:
        spx, sl = _fit(sub, tw_, 52 if P else 46, 40 if P else 34, 1)
    blk = fs * 1.12 * len(tl_) + (spx * 1.9 if sub else 0)
    top = ty_c - blk / 2
    # local plate coordinates
    lx = tx0 - px0 + tw_ / 2
    ly0 = top - py0
    pal_bg = pal.get("bg", "#f0ece3")
    card = pal.get("card", "#fbfaf6")
    if mat == "paper":
        base = card if _lum(card) > 0.45 else "#efe9dc"
        freq, octv, surf, tone = "0.05 0.07", 5, 0.75, 1.18
        ink_dark, ink_light = "#3b2f1e", "#ffffff"
    elif mat == "leather":
        base = _mix("#5b3622", pal.get("accent", "#e2321f"), 0.12)
        freq, octv, surf, tone = "0.13", 3, 2.6, 1.0
        ink_dark, ink_light = "#120804", "#d9a77f"
    else:
        base = "#aeb3ba"
        freq, octv, surf, tone = "0.0018 0.42", 2, 1.4, 0.95
        ink_dark, ink_light = "#1e232b", "#ffffff"
    if foil == "accent":
        acc = pal.get("accent", "#e2321f")
        fc = (_mix(acc, "#000", 0.5), _mix(acc, "#000", 0.12), _mix(acc, "#fff", 0.22), _mix(acc, "#fff", 0.5))
    elif foil == "none":
        fc = None
    else:
        fc = FOILS[foil]
    seed = _seed(F_, cid, text)
    fid = f"ef_{cid}"
    # material: turbulence lit from the top left, multiplied over the base colour
    mfilt = (f'<filter id="{fid}m" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">'
             f'<feTurbulence type="fractalNoise" baseFrequency="{freq}" numOctaves="{octv}" seed="{seed % 89}" result="n"/>'
             f'<feDiffuseLighting in="n" surfaceScale="{surf}" diffuseConstant="{tone}" lighting-color="#ffffff" result="li"><feDistantLight azimuth="225" elevation="52"/></feDiffuseLighting>'
             f'<feFlood flood-color="{base}" result="b"/><feBlend in="li" in2="b" mode="multiply" result="m"/>'
             f'<feComposite in="m" in2="SourceAlpha" operator="in"/></filter>')
    # deboss: inner shadow on the edges facing the light, inner highlight on the far edges (depth animated)
    d_full = max(3.0, fs * 0.035)
    dfilt = (f'<filter id="{fid}d" x="-5%" y="-10%" width="110%" height="120%" color-interpolation-filters="sRGB">'
             f'<feOffset class="ef-o1" in="SourceAlpha" dx="0" dy="0" result="o1"/><feComposite in="SourceAlpha" in2="o1" operator="out" result="e1"/>'
             f'<feGaussianBlur in="e1" stdDeviation="{d_full * 0.5:.1f}" result="e1b"/><feFlood flood-color="{ink_dark}" flood-opacity=".75"/><feComposite in2="e1b" operator="in" result="sh"/>'
             f'<feOffset class="ef-o2" in="SourceAlpha" dx="0" dy="0" result="o2"/><feComposite in="SourceAlpha" in2="o2" operator="out" result="e2"/>'
             f'<feGaussianBlur in="e2" stdDeviation="{d_full * 0.35:.1f}" result="e2b"/><feFlood flood-color="{ink_light}" flood-opacity=".8"/><feComposite in2="e2b" operator="in" result="hi"/>'
             f'<feMerge result="edges"><feMergeNode in="sh"/><feMergeNode in="hi"/></feMerge>'
             f'<feComposite in="edges" in2="SourceAlpha" operator="in" result="ec"/>'
             # the outer lip: material pushed down around the letters
             f'<feMorphology in="SourceAlpha" operator="dilate" radius="{d_full * 0.6:.1f}" result="lip"/><feComposite in="lip" in2="SourceAlpha" operator="out" result="lipo"/>'
             f'<feGaussianBlur in="lipo" stdDeviation="{d_full * 0.8:.1f}" result="lipb"/><feFlood flood-color="#000" flood-opacity=".18"/><feComposite in2="lipb" operator="in" result="lips"/>'
             f'<feMerge><feMergeNode in="lips"/><feMergeNode in="ec"/></feMerge></filter>')
    # foil face: the gradient fill, crinkle, and a specular glint from a travelling light
    ffilt = (f'<filter id="{fid}f" x="-5%" y="-10%" width="110%" height="120%" color-interpolation-filters="sRGB">'
             f'<feGaussianBlur in="SourceAlpha" stdDeviation="{max(1.5, fs * 0.012):.1f}" result="bl"/>'
             f'<feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="1" seed="{seed % 41}" result="cr"/>'
             f'<feColorMatrix in="cr" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.12 0.12 0.12 0 -0.1" result="cra"/>'
             f'<feComposite in="bl" in2="cra" operator="arithmetic" k2="1" k3="0.6" result="bump"/>'
             f'<feSpecularLighting in="bump" surfaceScale="{fs * 0.03:.1f}" specularConstant="2.2" specularExponent="14" lighting-color="#ffffff" result="sp">'
             f'<fePointLight class="ef-lt" x="0" y="0" z="{fs * 1.4:.0f}"/></feSpecularLighting>'
             f'<feComposite in="sp" in2="SourceAlpha" operator="in" result="spc"/>'
             f'<feComposite in="SourceGraphic" in2="spc" operator="arithmetic" k2="1" k3="0.65" result="lit"/>'
             f'<feComposite in="lit" in2="SourceAlpha" operator="in"/></filter>')
    grad = ""
    if fc:
        grad = (f'<linearGradient id="{fid}g" class="ef-g" gradientUnits="userSpaceOnUse" x1="0" y1="{ly0:.0f}" x2="{pw:.0f}" y2="{ly0 + blk:.0f}">'
                f'<stop offset="0" stop-color="{fc[1]}"/><stop offset=".3" stop-color="{fc[2]}"/><stop offset=".45" stop-color="{fc[0]}"/>'
                f'<stop offset=".62" stop-color="{fc[2]}"/><stop offset=".78" stop-color="{fc[3]}"/><stop offset="1" stop-color="{fc[1]}"/></linearGradient>')
    # text runs (local coordinates)
    runs = ""
    yy = ly0
    for ln in tl_:
        yy += fs * 1.12
        runs += f'<tspan x="{lx:.1f}" y="{yy - fs * 0.24:.1f}">{_esc(ln)}</tspan>'
    sub_y = yy + spx * 1.45
    sub_run = f'<tspan x="{lx:.1f}" y="{sub_y:.1f}" font-size="{spx}" font-weight="700">{_esc(sl[0])}</tspan>' if sub else ""
    tattr = f'text-anchor="middle" font-size="{fs:.1f}" style="font-family:var(--f-display); font-weight:900"'
    face = f'url(#{fid}g)' if fc else _mix(base, "#000", 0.08)
    ffx = f' filter="url(#{fid}f)"' if fc else ""
    glyphs = (f'<g class="ef-txt" opacity="0"><text {tattr} fill="{face}"{ffx}>{runs}</text>'
              f'<text {tattr} fill="#000" filter="url(#{fid}d)">{runs}</text></g>')
    subg = ""
    if sub:
        sub_ink = _mix(base, "#000", 0.62) if mat != "leather" else _mix(base, "#fff", 0.55)
        subg = (f'<g class="ef-sub" opacity="0"><text text-anchor="middle" style="font-family:var(--f-body)" fill="{sub_ink}">{sub_run}</text>'
                f'<text text-anchor="middle" style="font-family:var(--f-body)" fill="#000" filter="url(#{fid}d)">{sub_run}</text></g>')
    # registration marks + crop marks
    mk = ""
    mcol = _mix(base, "#000", 0.55) if mat != "leather" else _mix(base, "#fff", 0.35)
    if marks:
        inset = 46
        vis_h = min(ph, (H - py0) - 40) if P else ph
        for (mx, my) in ((inset, inset), (pw - inset, inset), (inset, vis_h - inset), (pw - inset, vis_h - inset)):
            mk += (f'<g class="ef-mk" stroke="{mcol}" stroke-width="1.6" fill="none" opacity=".75"><circle cx="{mx}" cy="{my}" r="11"/>'
                   f'<line x1="{mx - 20}" y1="{my}" x2="{mx + 20}" y2="{my}"/><line x1="{mx}" y1="{my - 20}" x2="{mx}" y2="{my + 20}"/></g>')
        # tick rows along the top edge (a scale), centre marks on the sides
        tk = ""
        for i in range(0, 21):
            xx = pw / 2 - 200 + i * 20
            hh = 14 if i % 5 == 0 else 7
            tk += f'<line x1="{xx:.0f}" y1="18" x2="{xx:.0f}" y2="{18 + hh}"/>'
        mk += f'<g stroke="{mcol}" stroke-width="1.4" opacity=".6">{tk}</g>'
    # the foil carrier sheet over the words: peels away from the top-right corner after the lift
    sheet = ""
    if fc:
        sx0, sy0 = 20.0, ly0 - fs * 0.25
        sw_, sh_ = pw - 40, blk + fs * 0.5
        sheet = (f'<g class="ef-sheet" opacity="0"><polygon class="ef-shp" points="" fill="{fc[2]}" opacity=".88"/>'
                 f'<polygon class="ef-curl" points="" fill="{fc[3]}" opacity=".95"/></g>')
        sheet_box = (sx0, sy0, sw_, sh_)
    else:
        sheet_box = (0, 0, 0, 0)
    svg = (f'<svg width="{pw:.0f}" height="{ph:.0f}" viewBox="0 0 {pw:.0f} {ph:.0f}"><defs>{mfilt}{dfilt}{ffilt}{grad}</defs>'
           f'<rect x="0" y="0" width="{pw:.0f}" height="{ph:.0f}" rx="6" fill="{base}" filter="url(#{fid}m)"/>'
           f'<rect class="ef-sheen" x="0" y="0" width="{pw:.0f}" height="{ph:.0f}" rx="6" fill="url(#{fid}s)" style="mix-blend-mode:soft-light"/>'
           f'<defs><linearGradient id="{fid}s" class="ef-sg" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{pw:.0f}" y2="{ph * 0.4:.0f}">'
           f'<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop class="ef-s1" offset=".45" stop-color="#fff" stop-opacity="0"/>'
           f'<stop class="ef-s2" offset=".5" stop-color="#fff" stop-opacity=".55"/><stop class="ef-s3" offset=".55" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>'
           f'{mk}{glyphs}{subg}{sheet}</svg>')
    # die: covers the words with a margin; its shadow on the plate
    dw = min(pw - 60, max(_tw(max(tl_, key=len), fs), _tw(sl[0], spx) if sub else 0) + 140)
    dh = blk + 110
    dx_ = px0 + pw / 2 - dw / 2
    dy_ = top - 55
    die = (f'<div class="ef-dsh" style="left:{dx_:.0f}px; top:{dy_:.0f}px; width:{dw:.0f}px; height:{dh:.0f}px; opacity:0"></div>'
           f'<div class="ef-die" style="left:{dx_:.0f}px; top:{dy_:.0f}px; width:{dw:.0f}px; height:{dh:.0f}px; opacity:0"></div>')
    plate_sh = "0 40px 90px rgba(0,0,0,.35), 0 8px 18px rgba(0,0,0,.25)"
    body = (f'<div class="f2-body l5-root efr"><div class="ef-persp"><div class="ef-plate" style="left:{px0:.0f}px; top:{py0:.0f}px; width:{pw:.0f}px; height:{ph:.0f}px; '
            f'box-shadow:{plate_sh}; border-radius:6px">{svg}</div></div>{die}</div>')
    _css(X, "fx-l5-emboss", EMB_CSS)
    s, _k = A.stage(X, cid, t, d, p, body)
    sv = f"{s} .efr"

    hit = _cue(X, p, "at", t, t + min(1.1, d * 0.28))
    hit = max(t + 0.6, min(hit, t + d - 1.4))
    Th = hit - t
    sx0, sy0, sw_, sh_ = sheet_box
    js = (f"const plate=q('.ef-plate'), die=q('.ef-die'), dsh=q('.ef-dsh'), txt=q('.ef-txt'), sub=q('.ef-sub'), o1=q('.ef-o1'), o2=q('.ef-o2'), lt=q('.ef-lt'),"
          f"sg=q('.ef-sg'), sht=q('.ef-sheet'), shp=q('.ef-shp'), crl=q('.ef-curl'), gr=q('.ef-g');"
          f"const Th={Th:.3f}, D={d:.3f}, df={d_full:.2f}, pw={pw:.1f}, ph={ph:.1f}, ly={ly0:.1f}, blk={blk:.1f}, fs={fs:.1f}, P={1 if P else 0};"
          f"const SX={sx0:.1f}, SY={sy0:.1f}, SW={sw_:.1f}, SH={sh_:.1f};"
          "const draw=(T)=>{"
          # plate: settles in, then tilts slowly so the foil catches the light; a jolt on the press
          "const ent=eo(T/0.5); let ry=Math.sin(T*0.7)*3.2*ss(Th,Th+1.2,T), rx=6*(1-ent)+Math.sin(T*0.5+1)*2.2*ss(Th,Th+1.2,T);"
          "let jy=0; const j=T-Th; if(j>0&&j<0.3){ jy=10*Math.exp(-j*14)*Math.cos(j*60); }"
          "plate.style.opacity=ent.toFixed(3); plate.style.transform='translateY('+(jy+(1-ent)*40).toFixed(1)+'px) rotateX('+rx.toFixed(2)+'deg) rotateY('+ry.toFixed(2)+'deg) scale('+(1-0.004*Math.max(0,1-Math.abs(j)/0.08)).toFixed(4)+')';"
          # die: falls with gravity over 0.55 s, presses 0.22 s, lifts and leaves
          "const f0=Th-0.55; let dz, dop;"
          "if(T<f0-0.25){ dz=1; dop=0; } else if(T<f0){ dz=1; dop=c01((T-f0+0.25)/0.25); }"
          "else if(T<Th){ const u=(T-f0)/0.55; dz=1-u*u; dop=1; } else if(T<Th+0.22){ dz=0; dop=1; }"
          "else { const u=c01((T-Th-0.22)/0.6); dz=eo(u)*1.2; dop=1-ss(0.35,1,u); }"
          "const sq=(T>=Th&&T<Th+0.07)?0.985:1;"
          "die.style.opacity=dop.toFixed(3); die.style.transform='translateY('+(-dz*70).toFixed(1)+'px) scale('+((1+dz*0.2)*sq).toFixed(4)+')';"
          "dsh.style.opacity=(dop*(0.55-0.3*Math.min(1,dz))).toFixed(3); dsh.style.filter='blur('+(4+dz*38).toFixed(1)+'px)';"
          "dsh.style.transform='translate('+(dz*60).toFixed(1)+'px,'+(14+dz*90).toFixed(1)+'px) scale('+(1+dz*0.18).toFixed(3)+')';"
          # deboss depth: 0 before contact, full within 3 frames of it
          "const dep=df*c01((T-Th)/0.1); const ox=(dep*0.9).toFixed(2), oy=(dep).toFixed(2);"
          "o1.setAttribute('dx',ox); o1.setAttribute('dy',oy); o2.setAttribute('dx',(-dep*0.7).toFixed(2)); o2.setAttribute('dy',(-dep*0.8).toFixed(2));"
          "const vis=T>=Th?1:0; txt.setAttribute('opacity',vis); if(sub) sub.setAttribute('opacity',vis);"
          # foil carrier sheet: on during the press, peels from the top-right corner after the lift
          "if(sht){ const pu=c01((T-Th-0.3)/0.75); const e=ei(pu); sht.setAttribute('opacity',(T>=Th&&pu<1)?1:0);"
          " const k=e*(SW+SH)*1.02; const fn=(x,y)=>(SX+SW-x)+(y-SY)-k;"
          " const rc=[[SX,SY],[SX+SW,SY],[SX+SW,SY+SH],[SX,SY+SH]]; const out=[];"
          " for(let i=0;i<4;i++){ const a=rc[i], b=rc[(i+1)%4], fa=fn(a[0],a[1]), fb=fn(b[0],b[1]); if(fa>=0) out.push(a); if((fa>=0)!==(fb>=0)){ const u=fa/(fa-fb); out.push([a[0]+(b[0]-a[0])*u, a[1]+(b[1]-a[1])*u]); } }"
          " shp.setAttribute('points', out.map(p=>p[0].toFixed(1)+','+p[1].toFixed(1)).join(' '));"
          " const cw=Math.min(70,k*0.3); const lo=[]; for(let i=0;i<4;i++){ const a=rc[i], b=rc[(i+1)%4], fa=fn(a[0],a[1]), fb=fn(b[0],b[1]); if((fa>=0)!==(fb>=0)){ const u=fa/(fa-fb); lo.push([a[0]+(b[0]-a[0])*u, a[1]+(b[1]-a[1])*u]); } }"
          " crl.setAttribute('points', (lo.length==2&&pu>0&&pu<1)?[lo[0],lo[1],[lo[1][0]+cw*0.7,lo[1][1]-cw*0.7],[lo[0][0]+cw*0.7,lo[0][1]-cw*0.7]].map(p=>p[0].toFixed(1)+','+p[1].toFixed(1)).join(' '):''); }"
          # the light: a fast pass right after the peel, then slow passes back and forth
          "const lp=T-Th-0.9; let lx; if(lp<0) lx=-0.3*pw; else { const per=2.6; const c=Math.floor(lp/per), u=ei((lp%per)/per); lx=(c%2==0)?lerp(-0.2*pw,1.2*pw,u):lerp(1.2*pw,-0.2*pw,u); }"
          "lt.setAttribute('x',(lx+ry*30).toFixed(0)); lt.setAttribute('y',(ly-fs*0.6+rx*20).toFixed(0));"
          "if(gr){ const g=(lx/pw-0.5)*pw*0.5; gr.setAttribute('x1',(g).toFixed(0)); gr.setAttribute('x2',(pw+g).toFixed(0)); }"
          "const so=c01(lx/pw); sg.children[1].setAttribute('offset',cl(so-0.06,0,1).toFixed(3)); sg.children[2].setAttribute('offset',cl(so,0,1).toFixed(3)); sg.children[3].setAttribute('offset',cl(so+0.06,0,1).toFixed(3));"
          "};")
    _driver(X, s, t, d, js)
    X.sfx(hit, "slam", 0.5, at="hit")
    if fc:
        X.sfx(hit + 0.55, "paper", 0.3, at="hit")
    X.sfx(hit + 0.9 + 1.3, "whoosh_soft", 0.2, at="hit")


# ================================================================================================ spotlight_stage
SPOT_CSS = r"""
.l5-root .sp-cam { position:absolute; inset:0; }
.l5-root .sp-el { position:absolute; }
.l5-root .sp-hero { position:absolute; text-align:center; white-space:nowrap; color:var(--sp-face); }
.l5-root .sp-hero .num { display:inline-block; }
.l5-root .sp-hero .u { font-family:var(--f-display); font-weight:900; }
.l5-root .sp-card { position:absolute; box-sizing:border-box; background:var(--sp-card); color:var(--sp-cardfg); border-radius:min(var(--k-rs), 14px);
  font-family:var(--f-body); font-weight:800; line-height:1.22; text-align:center; overflow:hidden; display:flex; flex-direction:column; justify-content:center; }
.l5-root .sp-card img { display:block; width:100%; object-fit:cover; }
.l5-root .sp-card .tx { padding:0 .5em; }
.l5-root .sp-card .tx .sl { display:block; white-space:nowrap; }
.l5-root .sp-photo { position:absolute; box-sizing:border-box; background:#111; border:10px solid var(--sp-card); border-radius:4px; overflow:hidden; }
.l5-root .sp-photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }
.l5-root .sp-shadow { position:absolute; background:#000; filter:blur(10px); transform-origin:50% 100%; border-radius:40%; opacity:0; }
.l5-root .sp-title { position:absolute; font-family:var(--f-display); font-weight:900; color:var(--sp-face); line-height:1.2; text-align:center; }
.l5-root .sp-title .sl { display:block; white-space:nowrap; }
"""


def spotlight_stage(X, cid, t, d, p):
    """聚光舞台 Spotlight Stage: a dark stage. A hard-edged spot with a volumetric cone and drifting dust strikes off to
    one side, searches across and lands on the subject (a number, a card or a picture on a plinth) on the cue; the
    subject's floor shadow swings with the light. Then smaller lights come up one by one on the supporting items, each
    with its own shadow. 16:9: subject centre stage, items standing on the floor left and right. 9:16: subject on a
    plinth upstage, items in a front row; the lit floor runs past the bottom edge."""
    F_ = "spotlight_stage"
    P = X.portrait
    W, H = X.W, X.H
    pal, mark = _colors(X, p)
    subj = p.get("subject")
    if subj is None:
        subj = {}
        for k in ("value", "text", "media", "image", "unit"):
            if p.get(k) is not None:
                subj[k] = p.get(k)
    if isinstance(subj, (str, int, float)):
        subj = {"text": str(subj)}
    if not isinstance(subj, dict):
        _err(F_, "`subject` 应该是一段字、一个数字，或 {\"text\"/\"value\", \"unit\", \"media\"}")
    s_text = subj.get("text") if subj.get("text") is not None else subj.get("value")
    s_media = subj.get("media") or subj.get("image")
    s_unit = str(subj.get("unit") or "")
    if s_text in (None, "") and not s_media:
        A.need(F_, t, p, ["subject（聚光灯找到的那一个：数字、一句短话或一张图）"])
        s_text = "—"
    items = A.texts(F_, p, "items", 0, 4, text_keys=("text", "label", "name", "title"))
    title = str(p.get("title") or "")

    bg = pal.get("bg", "#111")
    acc = pal.get("accent", "#e2321f")
    dark0 = _mix(_mix(bg, "#000", 0.82), acc, 0.04)
    wall = _mix(dark0, "#fff", 0.05)
    floorc = _mix(dark0, "#fff", 0.09)
    face = "#f4f1ea"
    cardc = pal.get("card", "#fbfaf6")
    if _lum(cardc) < 0.4:
        cardc = _mix(cardc, "#fff", 0.82)
    cardfg = "#151515"

    # ---- geometry
    if P:
        floor_y = 800.0
        hx, hbase = 540.0, 820.0
        hw_max, hh_max = 880.0, 330.0
        plinth = (300.0, 780.0, 820.0, 890.0)         # x0, x1, top, bottom: a low riser upstage
    else:
        floor_y = 640.0
        hx, hbase = 960.0, 660.0
        hw_max, hh_max = 900.0, 360.0
        plinth = (700.0, 1220.0, 660.0, 860.0)
    if not items:
        plinth = (300.0, 780.0, 1000.0, 1200.0) if P else (680.0, 1240.0, 700.0, 900.0)
        if P:
            floor_y, hbase, hh_max = 980.0, 1000.0, 400.0
        if not P:
            hbase = 700.0
    # hero
    hero_html = ""
    if s_media:
        url = _media_still(X, s_media)
        iw, ih = _img_size(X, url)
        ar = iw / max(1, ih)
        bw = min(hw_max * 0.8, (hh_max + 60) * ar)
        bh = bw / ar
        if bh > hh_max + 60:
            bh = hh_max + 60
            bw = bh * ar
        hb = (hx - bw / 2, hbase - bh, bw, bh)
        hero_html = f'<div class="sp-photo sp-el sp-h" style="left:{hb[0]:.0f}px; top:{hb[1]:.0f}px; width:{bw:.0f}px; height:{bh:.0f}px"><img src="{url}" alt=""></div>'
        if s_text not in (None, ""):
            lpx, ll = _fit(str(s_text), hw_max, 56 if P else 50, 40 if P else 34, 1)
            hero_html += (f'<div class="sp-hero sp-el sp-h2" style="left:{hx - hw_max / 2:.0f}px; width:{hw_max:.0f}px; top:{hb[1] - lpx * 1.5:.0f}px; '
                          f'font:900 {lpx}px/1.2 var(--f-display)">{X.rich(ll[0])}</div>')
    else:
        st = A.strip(str(s_text))
        isnum = bool(re.fullmatch(r"[-+¥$€£]?\s*\d[\d,]*(\.\d+)?\s*[%万亿千百KMBkmb]?", st))
        em = 0.0
        for ch in st:
            em += 0.62 if ch.isdigit() else (0.3 if ch in ",. " else FT.width(ch))
        uem = FT.width(s_unit) * 0.4 + 0.1 if s_unit else 0
        fs = min(hh_max / 0.74 if isnum else hh_max / 1.0, hw_max / max(0.6, em + uem))
        if not isnum and len(st) > 6:
            # a short line: up to two lines
            fsz, ll = _fit(st, hw_max, min(170 if P else 150, fs), 56 if P else 48, 2, lh=1.15)
            hh = fsz * 1.15 * len(ll)
            hero_html = (f'<div class="sp-hero sp-el sp-h" style="left:{hx - hw_max / 2:.0f}px; width:{hw_max:.0f}px; top:{hbase - hh - 6:.0f}px; '
                         f'font:900 {fsz:.0f}px/1.15 var(--f-display)">{_lines(X, ll)}</div>')
            hb = (hx - hw_max / 2, hbase - hh, hw_max, hh)
        else:
            gl = fs * (0.74 if isnum else 0.9)
            unit_html = f'<span class="u" style="font-size:{max(40 if P else 34, fs * 0.4):.0f}px; margin-left:.12em">{X.rich(s_unit)}</span>' if s_unit else ""
            ext = ",".join(f"{i * 1.2:.1f}px {i * 1.6:.1f}px 0 #6d6a64" for i in range(1, 7)) + ", 0 0 1px rgba(0,0,0,.3)"
            hero_html = (f'<div class="sp-hero sp-el sp-h" style="left:0px; width:{W}px; top:{hbase - fs * 0.86:.0f}px; line-height:1; text-shadow:{ext}">'
                         f'<span class="{"num" if isnum else "u"}" style="font-size:{fs:.0f}px">{X.rich(st)}</span>{unit_html}</div>')
            hb = (hx - fs * (em + uem) / 2, hbase - gl, fs * (em + uem), gl)
    # items
    n = len(items)
    item_html = ""
    ibox = []
    if n:
        if P:
            cols = 2 if n > 1 else 1
            cw = 430.0 if cols == 2 else 600.0
            chh = 170.0
            for i in range(n):
                r = i // 2
                c = i % 2
                if cols == 1:
                    x = 540 - cw / 2
                else:
                    x = 60 + c * (cw + 40)
                    if n == 3 and i == 2:
                        x = 540 - cw / 2
                y = 940 + r * (chh + 26) if n > 2 else 1010
                ibox.append((x, y, cw, chh))
        else:
            cw = 380.0 if n <= 2 else 270.0
            chh = 150.0
            xs = {1: [1420], 2: [150, 1390], 3: [70, 370, 1500], 4: [70, 370, 1280, 1580]}[n]
            for x in xs:
                ibox.append((float(x), 820.0 - chh, cw, chh))
        for i in range(n):
            x, y, cw, chh = ibox[i]
            it = items[i]
            med = it.get("media") or it.get("image")
            ipx_max = 44 if P else 38
            ipx_min = 40 if P else 34
            if med:
                url = _media_still(X, med)
                ipx, il = _fit(it["text"], cw - 30, ipx_max, ipx_min, 1)
                imh = chh - ipx * 1.5 - 8
                inner = f'<img src="{url}" alt="" style="height:{imh:.0f}px"><div class="tx" style="font-size:{ipx}px; padding-top:4px">{_lines(X, il)}</div>'
            else:
                ipx, il = _fit(it["text"], cw - 40, ipx_max + 6, ipx_min, 2, lh=1.22)
                inner = f'<div class="tx" style="font-size:{ipx}px">{_lines(X, il)}</div>'
            item_html += f'<div class="sp-card sp-el sp-i sp-i{i}" style="left:{x:.0f}px; top:{y:.0f}px; width:{cw:.0f}px; height:{chh:.0f}px">{inner}</div>'
    title_html = ""
    if title:
        tpx, tl_ = _fit(title, 900 if P else 1500, 60 if P else 52, 40 if P else 34, 2, lh=1.2)
        ty = 292 if P else 96
        title_html = f'<div class="sp-title" style="left:{(W - (900 if P else 1500)) / 2:.0f}px; width:{900 if P else 1500}px; top:{ty}px; font-size:{tpx}px">{_lines(X, tl_)}</div>'

    # shadows (one per element; the hero's swings with the moving spot)
    els = [("sp-h", hb)] + [(f"sp-i{i}", ibox[i]) for i in range(n)]
    sh_html = ""
    for k, (cls, b) in enumerate(els):
        x, y, w_, h_ = b
        sh_html += f'<div class="sp-shadow sh{k}" style="left:{x + w_ * 0.04:.0f}px; top:{y:.0f}px; width:{w_ * 0.92:.0f}px; height:{h_:.0f}px"></div>'
    px0, px1, ptop, pbot = plinth
    stage_svg = (f'<svg class="l5-svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>'
                 f'<linearGradient id="spw{cid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{_mix(wall, "#000", 0.5)}"/><stop offset="1" stop-color="{wall}"/></linearGradient>'
                 f'<linearGradient id="spf{cid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{floorc}"/><stop offset="1" stop-color="{_mix(floorc, "#000", 0.55)}"/></linearGradient>'
                 f'<linearGradient id="spp{cid}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#2a2826"/><stop offset=".5" stop-color="#5a5650"/><stop offset="1" stop-color="#1e1c1a"/></linearGradient></defs>'
                 f'<rect width="{W}" height="{floor_y:.0f}" fill="url(#spw{cid})"/>'
                 f'<rect y="{floor_y:.0f}" width="{W}" height="{H - floor_y:.0f}" fill="url(#spf{cid})"/>'
                 f'<line x1="0" y1="{floor_y:.0f}" x2="{W}" y2="{floor_y:.0f}" stroke="#000" stroke-opacity=".5" stroke-width="3"/>'
                 + "".join(f'<line x1="{W / 2 + (i - 8) * 60:.0f}" y1="{floor_y:.0f}" x2="{W / 2 + (i - 8) * 260:.0f}" y2="{H}" stroke="#000" stroke-opacity=".18" stroke-width="2"/>' for i in range(17)) +
                 f'<g class="sp-pl"><rect x="{px0:.0f}" y="{ptop:.0f}" width="{px1 - px0:.0f}" height="{pbot - ptop:.0f}" fill="url(#spp{cid})"/>'
                 f'<ellipse cx="{(px0 + px1) / 2:.0f}" cy="{ptop:.0f}" rx="{(px1 - px0) / 2:.0f}" ry="{(px1 - px0) * 0.06:.0f}" fill="#77726a"/></g></svg>')
    cv = f'<canvas class="l5-cv sp-cv" width="{W}" height="{H}" style="width:{W}px; height:{H}px; mix-blend-mode:screen"></canvas>'
    body = (f'<div class="f2-body l5-root spr" style="--sp-face:{face}; --sp-card:{cardc}; --sp-cardfg:{cardfg}; background:{dark0}"><div class="sp-cam">{stage_svg}{sh_html}'
            f'{hero_html}{item_html}{cv}</div>{title_html}</div>')
    _css(X, "fx-l5-spot", SPOT_CSS)
    s, _k = A.stage(X, cid, t, d, {**p, "_under": dark0}, body)

    # ---- timing
    land = _cue(X, p, "at", t, t + min(1.6, d * 0.32))
    land = max(t + 1.0, min(land, t + d - 0.8 - 0.5 * n))
    its = A.cues(X, p, items, land + 0.5, max(0.6, t + d - land - 0.5), start=0.05, end=0.7, gap=0.35) if n else []
    for i in range(len(its)):
        if its[i] < land + 0.45:
            its[i] = land + 0.45 + 0.35 * i
        lim = t + d - 0.9 - 0.3 * (len(its) - 1 - i)
        if its[i] > lim:
            its[i] = max(land + 0.3 + 0.2 * i, lim)
    Tl = land - t
    Ti = [x - t for x in its]
    hcx = hb[0] + hb[2] / 2
    lights = [{"x": hcx, "y": hbase, "rx": min(max(hb[2] * 0.52, 190), (plinth[1] - plinth[0]) / 2 + 40), "k": 1.0}]
    for i in range(n):
        x, y, w_, h_ = ibox[i]
        lights.append({"x": x + w_ / 2, "y": y + h_ + 6, "rx": w_ * 0.62, "k": 0.62})
    elsj = [{"c": c, "x": b[0] + b[2] / 2, "y": b[1] + b[3], "h": b[3]} for (c, b) in els]
    tint = _mix("#fff1d6", acc, 0.22)
    js = ("qa('.sp-el, .sp-el *').forEach(e=>e.setAttribute('data-layout-allow-occlusion',''));"   # dark until lit: the light canvas over them is the design
          f"const cv=q('.sp-cv'), g=cv.getContext('2d'); const cam=q('.sp-cam'); const W={W}, H={H}, P={1 if P else 0};"
          f"const L={json.dumps(lights)}, E={json.dumps(elsj)}, Tl={Tl:.3f}, Ti={json.dumps([round(x, 3) for x in Ti])}, FY={floor_y:.0f};"
          f"const TINT='{tint}'; const els=E.map(e=>qa('.'+e.c)); const shs=E.map((e,k)=>q('.sh'+k)); const pl=q('.sp-pl');"
          "const rgb=(h)=>[parseInt(h.slice(1,3),16),parseInt(h.slice(3,5),16),parseInt(h.slice(5,7),16)]; const TC=rgb(TINT);"
          "const draw=(T)=>{"
          # hero light: strikes at 0.2 s off stage left, searches past the target, lands with a small overshoot on the cue
          "const st=0.2; const tx=L[0].x; let hx; const x0=P?-260:-380;"
          "if(T<Tl-0.9){ const u=c01((T-st)/Math.max(0.2,Tl-0.9-st)); hx=lerp(x0, tx+(P?300:520), ei(u)); }"
          "else if(T<Tl){ const u=c01((T-Tl+0.9)/0.9); hx=lerp(tx+(P?300:520), tx, eo(u)); }"
          "else { const j=T-Tl; hx=tx+Math.sin(j*18)*Math.exp(-j*7)*14; }"
          "let on0=T<st?0:(T<st+0.12?((Math.floor((T-st)/0.033)%2)?0.35:1):1);"
          "const Ls=[{x:hx, y:L[0].y, rx:L[0].rx, k:on0*(T>=Tl?1:0.92), w:1}];"
          "for(let i=1;i<L.length;i++){ const a=Ti[i-1]; let k=0; if(T>=a){ const j=T-a; k=j<0.14?((Math.floor(j/0.035)%2)?0.3:0.9):1; k*=L[i].k*(1+0.03*Math.sin(T*3+i)); } Ls.push({x:L[i].x, y:L[i].y, rx:L[i].rx, k:k, w:0}); }"
          "g.clearRect(0,0,W,H); g.globalCompositeOperation='lighter';"
          "for(let i=0;i<Ls.length;i++){ const l=Ls[i]; if(l.k<=0) continue; const ry=l.rx*(P?0.2:0.17), sx=l.x+(i==0?(l.x-W/2)*-0.15:0), sy=-140;"
          # cone
          " const cg=g.createLinearGradient(0,sy,0,l.y); cg.addColorStop(0,`rgba(${TC[0]},${TC[1]},${TC[2]},${0.02*l.k})`); cg.addColorStop(1,`rgba(${TC[0]},${TC[1]},${TC[2]},${(i?0.12:0.2)*l.k})`);"
          " g.fillStyle=cg; g.beginPath(); g.moveTo(sx-10,sy); g.lineTo(sx+10,sy); g.lineTo(l.x+l.rx,l.y); g.ellipse(l.x,l.y,l.rx,ry,0,0,Math.PI,false); g.closePath(); g.fill();"
          # pool: hard edge, bright core
          " g.save(); g.translate(l.x,l.y); g.scale(1,ry/l.rx); const pg=g.createRadialGradient(0,0,0,0,0,l.rx); pg.addColorStop(0,`rgba(${TC[0]},${TC[1]},${TC[2]},${0.55*l.k})`); pg.addColorStop(0.8,`rgba(${TC[0]},${TC[1]},${TC[2]},${0.4*l.k})`);"
          " pg.addColorStop(0.97,`rgba(${TC[0]},${TC[1]},${TC[2]},${0.34*l.k})`); pg.addColorStop(1,'rgba(0,0,0,0)'); g.fillStyle=pg; g.beginPath(); g.arc(0,0,l.rx,0,Math.PI*2); g.fill(); g.restore();"
          # glossy floor: the pool's reflection streaks toward the camera
          " const rg=g.createLinearGradient(0,l.y,0,H); rg.addColorStop(0,`rgba(${TC[0]},${TC[1]},${TC[2]},${0.16*l.k})`); rg.addColorStop(1,'rgba(0,0,0,0)');"
          " g.fillStyle=rg; g.beginPath(); g.moveTo(l.x-l.rx*0.5,l.y); g.lineTo(l.x+l.rx*0.5,l.y); g.lineTo(l.x+l.rx*0.9,H); g.lineTo(l.x-l.rx*0.9,H); g.closePath(); g.fill();"
          # dust inside the cone
          " const nd=i?26:70; for(let k=0;k<nd;k++){ const hh=(hs(k*3.1+i*17)+T*0.035*(0.5+hs(k+i*9)))%1; const yy=lerp(sy,l.y,hh); const half=lerp(10,l.rx,hh);"
          "  const xx=lerp(sx,l.x,hh)+(hs(k*7.7+i)*2-1)*half*0.92+Math.sin(T*0.7+k)*6; const a=(0.25+0.6*hs(k*1.3+i))*l.k*(0.5+0.5*Math.sin(T*2+k*1.7));"
          "  g.fillStyle=`rgba(255,250,235,${a.toFixed(3)})`; g.beginPath(); g.arc(xx,yy,0.8+1.8*hs(k*5.1+i),0,Math.PI*2); g.fill(); } }"
          # light on the elements and their shadows
          "for(let k=0;k<E.length;k++){ const e=E[k]; let b=0.16, best=null, bi=0;"
          " for(let i=0;i<Ls.length;i++){ const l=Ls[i]; const dd=Math.abs(e.x-l.x)/(l.rx*1.15); const f=l.k*Math.max(0,1-dd*dd); if(f>bi){bi=f; best=l;} b+=f*(i==0||i==k?1:0.3); }"
          " b=Math.min(1.08,b); els[k].forEach(el=>{ el.style.filter='brightness('+b.toFixed(3)+')'; });"
          " const sh=shs[k]; if(best&&bi>0.02){ const sk=cl((e.x-best.x)/Math.max(200,e.h*2.2)*-48,-60,60); sh.style.opacity=(0.78*bi).toFixed(3);"
          "  sh.style.transform='skewX('+sk.toFixed(1)+'deg) scaleY(-0.38)'; } else sh.style.opacity=0; }"
          "if(pl){ const l=Ls[0]; const dd=Math.abs(L[0].x-l.x)/(l.rx*1.4); pl.style.filter='brightness('+(0.35+0.85*l.k*Math.max(0,1-dd*dd)).toFixed(3)+')'; }"
          "const pu=ss(Tl, D_END, T); cam.style.transformOrigin=L[0].x+'px '+(FY-100)+'px'; cam.style.transform='scale('+(1+0.035*pu).toFixed(4)+')';"
          "};").replace("D_END", f"{d:.3f}")
    _driver(X, s, t, d, js)
    X.sfx(t + 0.2, "click", 0.4, at="hit")
    X.sfx(land, "hit", 0.45, at="hit")
    for a in its:
        X.sfx(a, "click", 0.3, at="hit")


# ================================================================================================ xray_scan
XR_CSS = r"""
.l5-root .xr-obj { position:absolute; }
.l5-root .xr-surf { position:absolute; inset:0; overflow:hidden; }
.l5-root .xr-surf img { position:absolute; inset:0; width:100%; height:100%; object-fit:fill; display:block; }
.l5-root .xr-card { position:absolute; inset:0; box-sizing:border-box; background:var(--card); color:var(--card-fg); border-radius:min(var(--k-r), 22px);
  box-shadow:var(--k-sh); border:var(--k-bw) solid color-mix(in srgb, var(--card-fg) 14%, transparent); overflow:hidden; }
.l5-root .xr-card .nm { position:absolute; left:0; right:0; text-align:center; font-family:var(--f-display); font-weight:900; line-height:1.15; }
.l5-root .xr-card .nm .sl { display:block; white-space:nowrap; }
.l5-root .xr-card .tot { position:absolute; left:0; right:0; text-align:center; font-family:var(--f-num, var(--f-display)); font-weight:900; color:var(--mark); line-height:1; white-space:nowrap; }
.l5-root .xr-card .rule { position:absolute; left:10%; right:10%; height:3px; background:color-mix(in srgb, var(--card-fg) 15%, transparent); }
.l5-root .xr-in { position:absolute; inset:0; overflow:hidden; border-radius:inherit; }
.l5-root .xr-in svg { position:absolute; left:0; top:0; }
.l5-root .xr-bar { position:absolute; left:-30px; right:-30px; height:0; }
.l5-root .xr-bar i { position:absolute; left:0; right:0; display:block; }
.l5-root .xr-bar .ln { top:-3px; height:6px; background:var(--xr-hot); box-shadow:0 0 18px 4px var(--xr-glow), 0 0 60px 10px var(--xr-glow); border-radius:3px; }
.l5-root .xr-bar .tr { bottom:0; height:140px; background:linear-gradient(to top, var(--xr-glow), transparent); opacity:.5; }
.l5-root .xr-lab { position:absolute; font-family:var(--f-body); font-weight:800; color:var(--fg); line-height:1.2; white-space:nowrap; }
.l5-root .xr-lab .v { font-family:var(--f-num, var(--f-display)); font-weight:900; color:var(--mark); }
.l5-root .xr-lab .pc { font-family:var(--f-mono, var(--f-body)); font-weight:700; color:var(--muted); }
.l5-root .xr-lab .sl { display:block; white-space:nowrap; }
.l5-root .xr-head { position:absolute; white-space:nowrap; line-height:1.05; color:var(--fg); font-family:var(--f-body); font-weight:800; }
.l5-root .xr-head b { font-family:var(--f-num, var(--f-display)); font-weight:900; color:var(--mark); }
.l5-root .xr-head .hn { color:var(--fg); }
"""

XR_PAT = ["diag", "dots", "cross", "hlines", "grid", "wave"]


def _xr_pattern(pid, kind, col):
    if kind == "diag":
        return f'<pattern id="{pid}" width="16" height="16" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="16" stroke="{col}" stroke-width="3"/></pattern>'
    if kind == "dots":
        return f'<pattern id="{pid}" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="9" cy="9" r="3.2" fill="{col}"/></pattern>'
    if kind == "cross":
        return (f'<pattern id="{pid}" width="22" height="22" patternUnits="userSpaceOnUse" patternTransform="rotate(30)">'
                f'<line x1="0" y1="11" x2="22" y2="11" stroke="{col}" stroke-width="2"/><line x1="11" y1="0" x2="11" y2="22" stroke="{col}" stroke-width="2"/></pattern>')
    if kind == "hlines":
        return f'<pattern id="{pid}" width="12" height="12" patternUnits="userSpaceOnUse"><line x1="0" y1="6" x2="12" y2="6" stroke="{col}" stroke-width="2.4"/></pattern>'
    if kind == "grid":
        return f'<pattern id="{pid}" width="26" height="26" patternUnits="userSpaceOnUse"><rect x="2" y="2" width="22" height="22" fill="none" stroke="{col}" stroke-width="2"/></pattern>'
    return (f'<pattern id="{pid}" width="40" height="16" patternUnits="userSpaceOnUse"><path d="M0 8 Q10 0 20 8 T40 8" fill="none" stroke="{col}" stroke-width="2.4"/></pattern>')


def xray_scan(X, cid, t, d, p):
    """透视扫描 X-ray Scan: a scan bar passes down an object (the user's picture, or a card with its name and total);
    behind the bar the surface turns into its inside — an X-ray view cut into bands whose heights are the TRUE shares of
    1–6 components, each with its own hatching. Each component's label (value as given + computed share) pops out as
    the bar reaches it. On the cue the X-ray window narrows on to one component and the bar parks on it. 16:9: object
    left, labels in a column on the right with leaders. 9:16: object left 60 %, labels stacked on the right."""
    F_ = "xray_scan"
    P = X.portrait
    W, H = X.W, X.H
    G = A.frame(X, p)
    pal, mark = _colors(X, p)
    parts = A.texts(F_, p, "parts", 1, 6, text_keys=("label", "text", "name"))
    if not parts:
        parts = A.texts(F_, p, "items", 1, 6, text_keys=("label", "text", "name"))
    A.need(F_, t, p, [] if parts else ['parts（1–6 个 {"label": "原料", "value": 6.2}）'])
    if not parts:
        parts = [{"text": "—", "value": 1}]
    vals = []
    for it in parts:
        v = _num(F_, it.get("value"), "parts[].value")
        if v is None or v < 0:
            _err(F_, f"`parts` 里「{it['text']}」的 value 应该是不小于 0 的数字，现在是 {it.get('value')!r}")
        vals.append(v)
    tot = sum(vals)
    if tot <= 0:
        _err(F_, "`parts` 的 value 加起来是 0，画不出比例")
    unit = str(p.get("unit") or "")
    pct_mode = unit.strip() in ("%", "％")
    total_txt = str(p.get("total") or "")
    tnum = _num(F_, total_txt, "total") if total_txt else None
    if tnum and not pct_mode and abs(tnum - tot) > max(0.011, tot * 0.005):
        _warn(f"{F_} at {t:.2f}s: parts add up to {A.fmt(tot)} but total says {total_txt!r}; bands use the parts' own sum")
    if pct_mode and abs(tot - 100) > 0.6:
        _warn(f"{F_} at {t:.2f}s: shares add up to {A.fmt(tot)}%, not 100%; bands are scaled to their sum")
    focus = p.get("focus")
    fi = None
    if focus is not None:
        if isinstance(focus, (int, float)) and not isinstance(focus, bool):
            fi = int(focus) - 1
        else:
            for i in range(len(parts)):
                if parts[i]["text"] == str(focus):
                    fi = i
        if fi is None or not (0 <= fi < len(parts)):
            _err(F_, f"`focus` 应该是 1–{len(parts)} 的序号，或某个 parts 的 label，现在是 {focus!r}")
    name = str(p.get("title") or p.get("name") or "")
    media = p.get("media") or p.get("image")

    # ---- object box; the total becomes a headline (≥ 96 px) once the scan is done: 16:9 over the label column,
    # 9:16 above the object
    head_h = 0.0
    if total_txt:
        head_h = 118.0
    if P:
        rx0, ry0, rw, rh = 50.0, 300.0 + head_h, 560.0, 1240.0 - head_h
        cx0, cw_ = 620.0, 340.0
    else:
        rx0, ry0, rw, rh = 110.0, 120.0, 700.0, 770.0
        cx0, cw_ = 870.0, 940.0
    url = None
    if media:
        url = _media_still(X, media)
        iw, ih = _img_size(X, url)
        ar = iw / max(1, ih)
        if P and ar > 0.85:
            rx0, rw = 60.0, 960.0
            rh = min(rh, 480.0)
        if not P and ar > 1.1:
            rx0, rw = 100.0, 920.0
            cx0, cw_ = 1050.0, 760.0
        ow = rw
        oh = ow / ar
        if oh > rh:
            oh = rh
            ow = oh * ar
        ox, oy = rx0 + (rw - ow) / 2, ry0 + (rh - oh) / 2 if not P else ry0
    else:
        ow, oh = (rw, rh) if P else (min(rw, 680.0), rh)
        ox, oy = rx0 + (rw - ow) / 2, ry0
    # bands (top → bottom), true heights
    bands = []
    y = 0.0
    for i in range(len(parts)):
        h_ = oh * vals[i] / tot
        bands.append((y, h_))
        y += h_

    # ---- surface
    if url:
        surf = f'<div class="xr-surf"><img src="{url}" alt=""></div>'
    else:
        npx, nl = _fit(name or " ", ow - 80, 76 if P else 70, 40 if P else 34, 2, lh=1.15)
        tpx = 0
        inner = ""
        ny = oh * (0.18 if P else 0.2)
        if name:
            inner += f'<div class="nm" style="top:{ny:.0f}px; font-size:{npx}px">{_lines(X, nl)}</div>'
        if total_txt:
            tpx, tl_ = _fit(total_txt, ow - 80, 170 if P else 160, 60, 1)
            inner += f'<div class="rule" style="top:{ny + npx * 1.15 * len(nl) + 40:.0f}px"></div>'
            inner += f'<div class="tot" style="top:{ny + npx * 1.15 * len(nl) + 90:.0f}px; font-size:{tpx}px">{X.rich(tl_[0])}</div>'
        # receipt-like rows (no text): the card has a body
        for k in range(6):
            yy = oh * 0.62 + k * 46
            if yy > oh - 40:
                break
            inner += f'<div class="rule" style="top:{yy:.0f}px; right:{10 + (k * 13) % 30}%"></div>'
        surf = f'<div class="xr-surf"><div class="xr-card">{inner}</div></div>'
    # ---- inside (X-ray)
    xbase = "#08131d"
    xline = _mix("#8fe9ff", pal.get("accent", "#e2321f"), 0.18)
    hot = _mix("#d8fbff", pal.get("accent", "#e2321f"), 0.12)
    glow = "rgba(120,230,255,.55)"
    pats = ""
    rects = ""
    for i in range(len(parts)):
        pid = f"xp{cid}_{i}"
        col = _mix(xline, xbase, 0.15 + 0.1 * (i % 2))
        pats += _xr_pattern(pid, XR_PAT[i % len(XR_PAT)], col)
        by, bh = bands[i]
        rects += (f'<rect class="xr-b xb{i}" x="0" y="{by:.1f}" width="{ow:.1f}" height="{bh:.1f}" fill="url(#{pid})" opacity=".55"/>'
                  f'<line x1="0" y1="{by + bh:.1f}" x2="{ow:.1f}" y2="{by + bh:.1f}" stroke="{xline}" stroke-width="2.5" opacity=".9"/>')
        if P and ow > 700 and bh >= 22:
            npx_ = min(44.0, bh * 0.8)
            rects += f'<text x="{ow - 24:.1f}" y="{by + bh / 2 + npx_ * 0.36:.1f}" text-anchor="end" font-size="{npx_:.0f}" fill="{hot}" style="font-weight:800">{"①②③④⑤⑥"[i]}</text>'
        if bh >= 54:
            ipx = min(52.0, bh * 0.42)
            nm_ = parts[i]["text"]
            ipx = min(ipx, (ow - 60) / max(1.0, FT.width(nm_)))
            rects += (f'<text data-safe="ignore" x="28" y="{by + bh / 2 + ipx * 0.36:.1f}" font-size="{ipx:.0f}" fill="{hot}" opacity=".85" '
                      f'style="font-family:var(--f-mono, var(--f-body)); font-weight:700; letter-spacing:.06em">{_esc(nm_)}</text>')
    ximg = ""
    if url:
        ximg = f'<image href="{url}" x="0" y="0" width="{ow:.1f}" height="{oh:.1f}" preserveAspectRatio="none" style="filter:grayscale(1) invert(1) sepia(1) hue-rotate(160deg) saturate(2.6) brightness(.6) contrast(1.6)" opacity=".8"/>'
    grid = "".join(f'<line x1="{x:.0f}" y1="0" x2="{x:.0f}" y2="{oh:.0f}" stroke="{xline}" stroke-opacity=".12" stroke-width="1.5"/>' for x in range(0, int(ow), 40))
    inside = (f'<div class="xr-in"><svg width="{ow:.0f}" height="{oh:.0f}" viewBox="0 0 {ow:.0f} {oh:.0f}"><defs>{pats}</defs>'
              f'<rect width="{ow:.0f}" height="{oh:.0f}" fill="{xbase}"/>{grid}{ximg}{rects}'
              f'<rect x="1.5" y="1.5" width="{ow - 3:.0f}" height="{oh - 3:.0f}" fill="none" stroke="{xline}" stroke-width="3" rx="6"/>'
              f'<rect class="xr-win" x="0" y="0" width="{ow:.0f}" height="0" fill="none" stroke="{hot}" stroke-width="5"/></svg></div>')
    bar = '<div class="xr-bar"><i class="tr"></i><i class="ln"></i></div>'
    obj = f'<div class="xr-obj" style="left:{ox:.0f}px; top:{oy:.0f}px; width:{ow:.0f}px; height:{oh:.0f}px">{surf}{inside}{bar}</div>'

    # ---- labels: one row per part next to its band, pushed apart to stay readable
    below = P and ow > 700                     # a wide picture in 9:16: the labels are listed under it, numbered
    if below:
        cx0, cw_ = 60.0 - 30.0, 930.0
    lpx = 44
    vpx = 60 if P else 56
    ppx = 36
    rows = []
    for i in range(len(parts)):
        vtxt = (str(parts[i].get("value_text")) if parts[i].get("value_text") else (A.fmt(vals[i]) + unit))
        share = vals[i] / tot * 100
        pc = "" if pct_mode else f"{share:.1f}%" if share < 10 else f"{share:.0f}%"
        idx = "①②③④⑤⑥"[i] + " " if below else ""
        if below:
            lp, ll = _fit(f"{idx}{parts[i]['text']}", cw_ - 30 - _tw(f"  {vtxt}", vpx) - (_tw(f"  {pc}", ppx) if pc else 0), lpx, 34, 1)
            h_ = vpx * 1.22
            html = (f'<span class="sl"><span style="font-size:{lp}px">{X.rich(ll[0])}</span>&nbsp;&nbsp;<b class="v" style="font-size:{vpx}px">{X.rich(vtxt)}</b>'
                    + (f'&nbsp;&nbsp;<span class="pc" style="font-size:{ppx}px">{pc}</span>' if pc else "") + '</span>')
        else:
            tw2 = cw_ - 30
            one_w = _tw(parts[i]["text"], lpx) + _tw(f"  {vtxt}", vpx) + (_tw(f"  {pc}", ppx) if pc else 0)
            if not P and one_w <= tw2:
                h_ = vpx * 1.25
                html = (f'<span class="sl"><span style="font-size:{lpx}px">{X.rich(parts[i]["text"])}</span>&nbsp;&nbsp;<b class="v" style="font-size:{vpx}px">{X.rich(vtxt)}</b>'
                        + (f'&nbsp;&nbsp;<span class="pc" style="font-size:{ppx}px">{pc}</span>' if pc else "") + '</span>')
            else:
                lp, ll = _fit(parts[i]["text"], tw2, lpx, 34, 1)
                vp, vl = _fit(vtxt, tw2, vpx, 40, 1)
                if pc and _tw(vl[0], vp) + _tw(f"  {pc}", ppx) <= tw2:
                    h_ = lp * 1.2 + vp * 1.18
                    html = (f'<span class="sl" style="font-size:{lp}px">{X.rich(ll[0])}</span><span class="sl"><b class="v" style="font-size:{vp}px">{X.rich(vl[0])}</b>'
                            f'&nbsp;&nbsp;<span class="pc" style="font-size:{ppx}px">{pc}</span></span>')
                else:
                    h_ = lp * 1.2 + vp * 1.18 + (ppx * 1.2 if pc else 0)
                    html = (f'<span class="sl" style="font-size:{lp}px">{X.rich(ll[0])}</span><span class="sl"><b class="v" style="font-size:{vp}px">{X.rich(vl[0])}</b></span>'
                            + (f'<span class="sl pc" style="font-size:{ppx}px">{pc}</span>' if pc else ""))
        rows.append({"h": h_, "html": html, "want": oy + bands[i][0] + bands[i][1] / 2})
    lo_lim = (250.0 if P else 120.0) + (0 if P else head_h + 20)
    hi_lim = 1320.0 if P else 900.0
    gap = 14.0 if sum(r["h"] for r in rows) + 14 * len(rows) < hi_lim - lo_lim else 6.0
    ys = [r["want"] - r["h"] / 2 for r in rows]
    if below:
        y0b = oy + oh + 36
        ys = []
        for r in rows:
            ys.append(y0b)
            y0b += r["h"] + 6
    for i in range(len(ys)):
        if i and ys[i] < ys[i - 1] + rows[i - 1]["h"] + gap:
            ys[i] = ys[i - 1] + rows[i - 1]["h"] + gap
    over = ys[-1] + rows[-1]["h"] - hi_lim
    if over > 0:
        ys[-1] -= over
        for i in range(len(ys) - 2, -1, -1):
            if ys[i] + rows[i]["h"] + gap > ys[i + 1]:
                ys[i] = ys[i + 1] - gap - rows[i]["h"]
    if ys[0] < lo_lim:
        _warn(f"{F_} at {t:.2f}s: labels do not fit beside the object; they are packed from the top")
        ys[0] = lo_lim
        for i in range(1, len(ys)):
            ys[i] = max(ys[i], ys[i - 1] + rows[i - 1]["h"] + gap)
    labs = ""
    leads = ""
    for i in range(len(rows)):
        yy = ys[i]
        labs += f'<div class="xr-lab xl{i}" style="left:{cx0 + 30:.0f}px; top:{yy:.0f}px; width:{cw_ - 30:.0f}px; opacity:0">{rows[i]["html"]}</div>'
        ly = yy + rows[i]["h"] / 2
        wy = rows[i]["want"]
        if below:
            leads += f'<g class="xr-ld"></g><g class="xr-ld"></g>'
            continue
        leads += (f'<polyline class="xr-ld xd{i}" points="{ox + ow - 30:.0f},{wy:.0f} {ox + ow + 24:.0f},{wy:.0f} {cx0 + 4:.0f},{ly:.0f} {cx0 + 22:.0f},{ly:.0f}" '
                  f'fill="none" stroke="var(--mark)" stroke-width="3" opacity="0"/><circle class="xr-ld xd{i}" cx="{ox + ow - 30:.0f}" cy="{wy:.0f}" r="7" fill="var(--mark)" opacity="0"/>')
    lsvg = f'<svg class="l5-svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{leads}</svg>'
    head = ""
    if total_txt:
        hx0, hw0 = (60.0, 900.0) if P else (cx0 + 30, cw_ - 30)
        hy0 = 290.0 if P else 120.0
        nm2 = (name + "  ") if (name and not url) else ""
        hpx, hl = _fit(total_txt, hw0, 112 if P else 104, 96, 1)
        npx2 = 0
        nm_html = ""
        if nm2 and _tw(total_txt, hpx) + _tw(nm2, 44) <= hw0:
            nm_html = f'<span class="hn" style="font-size:44px">{X.rich(name)}&nbsp;&nbsp;</span>'
        head = (f'<div class="xr-head" style="left:{hx0:.0f}px; width:{hw0:.0f}px; top:{hy0:.0f}px; opacity:0">{nm_html}'
                f'<b style="font-size:{hpx}px">{X.rich(hl[0])}</b></div>')
    body = f'<div class="f2-body l5-root xrr" style="--mark:{mark}; --xr-hot:{hot}; --xr-glow:{glow}">{obj}{lsvg}{labs}{head}</div>'
    _css(X, "fx-l5-xray", XR_CSS)
    s, _k = A.stage(X, cid, t, d, p, body)

    # ---- timing: the bar enters, scans top → bottom at constant speed; each label when the bar passes its band centre
    T0 = 0.45
    T1 = max(T0 + 1.4, min(d * 0.55, T0 + 0.9 + 0.45 * len(parts)))
    if fi is not None:
        Tf = _cue(X, p, "at", t, t + T1 + 0.5) - t
        Tf = max(T1 + 0.3, min(Tf, d - 1.0))
    else:
        Tf = -1
    cross = [T0 + (T1 - T0) * (b[0] + b[1] / 2) / oh for b in bands]
    fb = bands[fi] if fi is not None else (0, 0)
    js = (f"const ob=q('.xr-obj'), bar=q('.xr-bar'), inn=q('.xr-in'), win=q('.xr-win'); const labs=qa('.xr-lab'); const lds=R.querySelectorAll('.xr-ld');"
          f"const T0={T0:.3f}, T1={T1:.3f}, Tf={Tf:.3f}, OH={oh:.1f}, OW={ow:.1f}, CR={json.dumps([round(c, 3) for c in cross])}, FI={fi if fi is not None else -1}, FY={fb[0]:.1f}, FH={fb[1]:.1f};"
          "const draw=(T)=>{"
          "const ent=eo(T/0.45); ob.style.opacity=ent.toFixed(3); ob.style.transform='translateY('+((1-ent)*30).toFixed(1)+'px)';"
          "let by, top=0, bot; const u=c01((T-T0)/(T1-T0));"
          "if(T<T0){ by=-10; bot=0; } else if(Tf<0||T<Tf){ by=u*OH; bot=by; if(T>T1){ by=OH+Math.sin((T-T1)*2.2)*0; } }"
          "else { const w=eo((T-Tf)/0.6); top=lerp(0,FY,w); bot=lerp(OH,FY+FH,w); by=lerp(OH, FY+FH, w)+Math.sin((T-Tf)*6)*Math.min(6,FH*0.1)*w; }"
          "if(Tf<0&&T>T1){ const k=(T-T1); by=OH; bot=OH; }"
          "inn.style.clipPath='inset('+top.toFixed(1)+'px 0 '+Math.max(0,OH-bot).toFixed(1)+'px 0)';"
          "const bv=(T<T0)?0:((Tf<0&&T>T1+0.2)?Math.max(0,1-(T-T1-0.2)/0.4):1); bar.style.top=by.toFixed(1)+'px'; bar.style.opacity=(bv*(0.85+0.15*Math.sin(T*40))).toFixed(3);"
          "if(Tf>=0&&T>=Tf){ win.setAttribute('y',top.toFixed(1)); win.setAttribute('height',Math.max(0,bot-top).toFixed(1)); win.setAttribute('opacity',ss(Tf,Tf+0.4,T).toFixed(3)); } else win.setAttribute('height',0);"
          "for(let i=0;i<labs.length;i++){ const a=eo((T-CR[i])/0.35); let k=a; let sc=1;"
          " if(Tf>=0&&T>=Tf){ const w=ss(Tf,Tf+0.5,T); if(i===FI){ sc=1+0.12*w; } else { k=a*(1-0.6*w); } }"
          " labs[i].style.opacity=k.toFixed(3); labs[i].style.transformOrigin='0% 50%'; labs[i].style.transform='translateX('+((1-a)*-24).toFixed(1)+'px) scale('+sc.toFixed(3)+')';"
          " lds[2*i].setAttribute('opacity',k.toFixed(3)); lds[2*i+1].setAttribute('opacity',k.toFixed(3)); }"
          # hold: a slow push so the settled frame keeps moving; the total lands as a headline when the scan is done
          "const pu=ss(T1, D_END, T); ob.style.transform+=' scale('+(1+0.02*pu).toFixed(4)+')';"
          "const hd=q('.xr-head'); if(hd){ const hu=bo((T-T1-0.1)/0.45); hd.style.opacity=c01((T-T1-0.1)/0.2).toFixed(3); hd.style.transformOrigin='0% 50%'; hd.style.transform='scale('+(0.7+0.3*Math.max(0,hu)).toFixed(4)+')'; }"
          "};").replace("D_END", f"{d:.3f}")
    _driver(X, s, t, d, js)
    X.sfx(t + T0, "whoosh_soft", 0.3, at="hit")
    for c in cross:
        X.sfx(t + c, "beep", 0.22, at="hit")
    if total_txt:
        X.sfx(t + T1 + 0.4, "pop", 0.35, at="hit")
    if Tf >= 0:
        X.sfx(t + Tf + 0.6, "click", 0.4, at="hit")


# ================================================================================================ blueprint_draw
BP_CSS = r"""
.l5-root .bp-lab { position:absolute; font-family:var(--f-mono, var(--f-body)); font-weight:700; color:var(--bp-dim); white-space:nowrap; line-height:1.15; font-variant-numeric:tabular-nums; }
.l5-root .bp-lab .sl { display:block; white-space:nowrap; }
.l5-root .bp-lab.rot { transform-origin:50% 50%; }
.l5-root .bp-ttl { position:absolute; font-family:var(--f-display); font-weight:900; color:var(--bp-ink); line-height:1.18; }
.l5-root .bp-ttl .sl { display:block; white-space:nowrap; }
.l5-root .bp-spec { position:absolute; font-family:var(--f-body); font-weight:800; color:var(--bp-ink); white-space:nowrap; line-height:1.2; }
.l5-root .bp-spec b { font-family:var(--f-mono, var(--f-body)); color:var(--bp-dim); font-weight:700; }
.l5-root .bp-spec i { font-style:normal; display:inline-block; width:.9em; color:var(--bp-ink2); font-family:var(--f-mono, var(--f-body)); }
"""


def _dimval(F_, p, key):
    """(number, shown text) of a measurement param: 15.2 · "15.2 cm" · {"value": 15.2, "text": "15.2 厘米", "label": "长"}."""
    v = p.get(key)
    if v is None or v == "":
        return None
    label = ""
    if isinstance(v, dict):
        label = str(v.get("label") or "")
        num = _num(F_, v.get("value"), key)
        txt = str(v.get("text") or (A.fmt(num) + str(p.get("unit") or "") if num is not None else ""))
    else:
        num = _num(F_, v, key)
        txt = str(v) if isinstance(v, str) else A.fmt(float(v)) + (" " + str(p.get("unit")) if p.get("unit") else "")
    if num is None or num <= 0:
        _err(F_, f"`{key}` 应该是大于 0 的尺寸（如 15.2 或 \"15.2 cm\"），现在是 {v!r}")
    return {"n": num, "txt": txt, "label": label}


def blueprint_draw(X, cid, t, d, p):
    """图纸成真 Blueprint Draw: a technical drawing builds itself on grid paper — construction lines shoot across the
    sheet at the object's edges, the outline draws (a box, the user's SVG path, or a picture's silhouette) at the TRUE
    proportions of the user's measurements, dimension arrows grow and carry the user's numbers; then on the cue a
    light sweeps across and the outline becomes a solid, lit object casting a shadow on the paper. 16:9: drawing left,
    title and a spec list on the right. 9:16: title on top, the drawing below with the height written along its
    dimension line; the paper and construction lines run past the bottom edge."""
    F_ = "blueprint_draw"
    P = X.portrait
    W, H = X.W, X.H
    G = A.frame(X, p)
    pal, mark = _colors(X, p)
    dw = _dimval(F_, p, "width")
    dh = _dimval(F_, p, "height")
    dd = _dimval(F_, p, "depth")
    A.need(F_, t, p, [] if (dw and dh) else ["width 和 height（物体的真实尺寸，如 \"15.2 cm\"）"])
    if not dw:
        dw = {"n": 1.0, "txt": "", "label": ""}
    if not dh:
        dh = {"n": 1.0, "txt": "", "label": ""}
    shape = A.choice(F_, p, "shape", ("box", "path", "media"), "box")
    if shape == "box" and p.get("path"):
        shape = "path"
    if shape == "box" and (p.get("media") or p.get("image")) and not p.get("path"):
        shape = "media"
    if shape == "path" and not p.get("path"):
        _err(F_, "shape 是 path 时要给 `path`（SVG 路径 d，如 \"M0 0 L10 0 L5 8 Z\"）")
    if shape == "media" and not (p.get("media") or p.get("image")):
        _err(F_, "shape 是 media 时要给 `media`（一张带透明底的物体图最好）")
    if shape != "box" and dd:
        _warn(f"{F_} at {t:.2f}s: depth is drawn only for shape box; ignored for {shape}")
        dd = None
    mat = A.choice(F_, p, "material", ("matte", "metal", "glass"), "matte")
    paper = A.choice(F_, p, "paper", ("style", "blue"), "style")
    title = str(p.get("title") or "")
    rad = _num(F_, p.get("radius"), "radius") if p.get("radius") is not None else 0.0

    bg = pal.get("bg", "#f0ece3")
    if paper == "blue":
        pbg = "#174a86"
        ink = "#eaf2ff"
        dimc = "#ffd85a"
    else:
        pbg = bg
        ink = pal.get("fg", "#111")
        dimc = mark
    ink2 = _mix(ink, pbg, 0.45)
    fillc = p.get("color") or (pal.get("accent", "#e2321f") if mat == "matte" else ("#9aa3ad" if mat == "metal" else "#bfe6ff"))

    # ---- scale: the object (front face + oblique depth) fits the drawing area at true proportions
    lpx = 48 if P else 44
    # the drawing area: 16:9 x 180–1220 × y 170–880 (the title and spec list take the right column);
    # 9:16 x 150–960 × y 445 (340 without a title)–1300. Dimension labels sit ON their lines (drafting style).
    if P:
        ax0, ay0, ax1, ay1 = 150.0, (445.0 if title else 340.0), 960.0, 1300.0
    else:
        ax0, ay0, ax1, ay1 = 180.0, 170.0, 1220.0, 880.0
    AWv, AHv = ax1 - ax0, ay1 - ay0
    k_dep = 0.5
    cos_, sin_ = math.cos(math.radians(30)), math.sin(math.radians(30))
    Dn = dd["n"] if dd else 0.0
    ext_w = dw["n"] + Dn * k_dep * cos_
    ext_h = dh["n"] + Dn * k_dep * sin_
    if dd:
        AWv -= 40 if P else 80
    sc = min(AWv / ext_w, AHv / ext_h)
    fw, fh = dw["n"] * sc, dh["n"] * sc
    ddx, ddy = Dn * sc * k_dep * cos_, -Dn * sc * k_dep * sin_
    thin = []
    if fw < 24:
        thin.append("width")
        fw = 24.0
    if fh < 24:
        thin.append("height")
        fh = 24.0
    if thin:
        _warn(f"{F_} at {t:.2f}s: the proportions are extreme; {', '.join(thin)} drawn at the 24 px minimum (labels keep the true numbers)")
    totw, toth = fw + ddx, fh - ddy
    ox = ax0 + (AWv - totw) / 2
    oy = ay0 + (AHv - toth) / 2 - ddy
    rpx = min(rad * sc, fw / 2, fh / 2) if rad else 0.0

    # ---- outline geometry (local = frame coordinates)
    outl = []          # (d, length)
    faces = ""
    clip_d = ""
    if shape == "box":
        if rpx > 0:
            r_ = rpx
            dpath = (f"M{ox + r_:.1f} {oy:.1f} H{ox + fw - r_:.1f} A{r_:.1f} {r_:.1f} 0 0 1 {ox + fw:.1f} {oy + r_:.1f} V{oy + fh - r_:.1f} "
                     f"A{r_:.1f} {r_:.1f} 0 0 1 {ox + fw - r_:.1f} {oy + fh:.1f} H{ox + r_:.1f} A{r_:.1f} {r_:.1f} 0 0 1 {ox:.1f} {oy + fh - r_:.1f} "
                     f"V{oy + r_:.1f} A{r_:.1f} {r_:.1f} 0 0 1 {ox + r_:.1f} {oy:.1f} Z")
            ln = 2 * (fw + fh) - 8 * r_ + 2 * math.pi * r_
        else:
            dpath = f"M{ox:.1f} {oy:.1f} H{ox + fw:.1f} V{oy + fh:.1f} H{ox:.1f} Z"
            ln = 2 * (fw + fh)
        outl.append((dpath, ln))
        clip_d = dpath
        front = dpath
        if dd:
            top = f"M{ox + rpx:.1f} {oy:.1f} L{ox + rpx + ddx:.1f} {oy + ddy:.1f} H{ox + fw - rpx + ddx:.1f} L{ox + fw - rpx:.1f} {oy:.1f} Z"
            side = f"M{ox + fw:.1f} {oy + rpx:.1f} L{ox + fw + ddx:.1f} {oy + rpx + ddy:.1f} V{oy + fh - rpx + ddy:.1f} L{ox + fw:.1f} {oy + fh - rpx:.1f} Z"
            dl = math.hypot(ddx, ddy)
            outl.append((f"M{ox + rpx:.1f} {oy:.1f} L{ox + rpx + ddx:.1f} {oy + ddy:.1f} H{ox + fw - rpx + ddx:.1f} L{ox + fw - rpx:.1f} {oy:.1f}", dl * 2 + fw - 2 * rpx))
            outl.append((f"M{ox + fw - rpx + ddx:.1f} {oy + ddy:.1f} L{ox + fw + ddx:.1f} {oy + rpx + ddy:.1f} V{oy + fh - rpx + ddy:.1f} L{ox + fw:.1f} {oy + fh - rpx:.1f}", dl + fh))
            clip_d = (f"M{ox:.1f} {oy:.1f} L{ox + ddx:.1f} {oy + ddy:.1f} H{ox + fw + ddx:.1f} V{oy + fh + ddy:.1f} L{ox + fw:.1f} {oy + fh:.1f} H{ox:.1f} Z")
            faces = (f'<path d="{top}" fill="url(#bpt{cid})"/><path d="{side}" fill="url(#bps{cid})"/>')
        faces += f'<path d="{front}" fill="url(#bpf{cid})"/>'
    elif shape == "path":
        pd = str(p["path"])
        if not re.fullmatch(r"[MmLlHhVvCcSsQqTtAaZz0-9eE.,+\-\s]+", pd):
            _err(F_, "`path` 只能是 SVG 路径命令（M L H V C S Q T A Z 和数字）")
        outl.append(("PATH", 0))
        faces = ""
    murl = None
    if shape == "media":
        murl = _media_still(X, p.get("media") or p.get("image"))
        iw, ih = _img_size(X, murl)
        if abs((iw / ih) / (fw / fh) - 1) > 0.15:
            _warn(f"{F_} at {t:.2f}s: the picture's aspect {iw}x{ih} differs from width:height; it is stretched to the true proportions")

    # ---- paper
    grid = ""
    g1 = _mix(ink, pbg, 0.9)
    g2 = _mix(ink, pbg, 0.8)
    step = 40
    for x in range(0, W + 1, step):
        grid += f'<line x1="{x}" y1="0" x2="{x}" y2="{H}" stroke="{g2 if x % 200 == 0 else g1}" stroke-width="{2 if x % 200 == 0 else 1}"/>'
    for y in range(0, H + 1, step):
        grid += f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="{g2 if y % 200 == 0 else g1}" stroke-width="{2 if y % 200 == 0 else 1}"/>'
    # construction lines through the object's edges, across the whole sheet
    cons = []
    xs = [ox, ox + fw] + ([ox + fw + ddx] if dd else [])
    ys = [oy, oy + fh] + ([oy + ddy] if dd else [])
    for x in xs:
        cons.append(("v", x))
    for y in ys:
        cons.append(("h", y))
    cons_svg = ""
    for i, (kind, v) in enumerate(cons):
        if kind == "v":
            cons_svg += f'<line class="bp-c" data-k="v" data-v="{v:.1f}" x1="{v:.1f}" y1="{oy:.1f}" x2="{v:.1f}" y2="{oy:.1f}" stroke="{ink2}" stroke-width="1.6" stroke-dasharray="14 8"/>'
        else:
            cons_svg += f'<line class="bp-c" data-k="h" data-v="{v:.1f}" x1="{ox:.1f}" y1="{v:.1f}" x2="{ox:.1f}" y2="{v:.1f}" stroke="{ink2}" stroke-width="1.6" stroke-dasharray="14 8"/>'
    ccx, ccy = ox + fw / 2, oy + fh / 2
    cons_svg += (f'<line class="bp-cl" x1="{ccx:.1f}" y1="{oy - 40:.1f}" x2="{ccx:.1f}" y2="{oy + fh + 40:.1f}" stroke="{ink2}" stroke-width="1.4" stroke-dasharray="40 8 6 8" opacity="0"/>'
                 f'<line class="bp-cl" x1="{ox - 40:.1f}" y1="{ccy:.1f}" x2="{ox + fw + 40:.1f}" y2="{ccy:.1f}" stroke="{ink2}" stroke-width="1.4" stroke-dasharray="40 8 6 8" opacity="0"/>')
    for (cx_, cy_) in ((ox, oy), (ox + fw, oy), (ox, oy + fh), (ox + fw, oy + fh)):
        cons_svg += f'<circle class="bp-cc" cx="{cx_:.1f}" cy="{cy_:.1f}" r="9" fill="none" stroke="{ink2}" stroke-width="1.6" opacity="0"/>'

    # ---- dimensions: (key, x1, y1, x2, y2, extension direction, label box)
    dims = []
    labs = ""
    top_edge = oy + min(0.0, ddy)
    wy = top_edge - 52
    dims.append(("w", ox, wy, ox + fw, wy, (0, 1), dw))
    hx = ox - 56
    dims.append(("h", hx, oy, hx, oy + fh, (1, 0), dh))
    if dd:
        o = 44
        dims.append(("d", ox + fw + o * 0.6, oy + fh + o * 0.5, ox + fw + ddx + o * 0.6, oy + fh + ddy + o * 0.5, (-0.6, -0.5), dd))
    dim_svg = ""
    for i, (k_, x1, y1, x2, y2, ext, dv) in enumerate(dims):
        txt = (dv["label"] + " " if dv["label"] else "") + dv["txt"]
        ln_ = math.hypot(x2 - x1, y2 - y1)
        ux, uy = (x2 - x1) / ln_, (y2 - y1) / ln_
        a = 24
        e1 = f'<line x1="{x1 + ext[0] * 50:.1f}" y1="{y1 + ext[1] * 50:.1f}" x2="{x1 - ext[0] * 12:.1f}" y2="{y1 - ext[1] * 12:.1f}"/>'
        e2 = f'<line x1="{x2 + ext[0] * 50:.1f}" y1="{y2 + ext[1] * 50:.1f}" x2="{x2 - ext[0] * 12:.1f}" y2="{y2 - ext[1] * 12:.1f}"/>'
        nx, ny = -uy, ux
        ar1 = f'{x1:.1f},{y1:.1f} {x1 + ux * a + nx * 8:.1f},{y1 + uy * a + ny * 8:.1f} {x1 + ux * a - nx * 8:.1f},{y1 + uy * a - ny * 8:.1f}'
        ar2 = f'{x2:.1f},{y2:.1f} {x2 - ux * a + nx * 8:.1f},{y2 - uy * a + ny * 8:.1f} {x2 - ux * a - nx * 8:.1f},{y2 - uy * a - ny * 8:.1f}'
        dim_svg += (f'<g class="bp-d bd{i}" data-x1="{x1:.1f}" data-y1="{y1:.1f}" data-x2="{x2:.1f}" data-y2="{y2:.1f}" opacity="0">'
                    f'<g class="ex" stroke="{dimc}" stroke-width="2.4">{e1}{e2}</g>'
                    f'<line class="dl" x1="{(x1 + x2) / 2:.1f}" y1="{(y1 + y2) / 2:.1f}" x2="{(x1 + x2) / 2:.1f}" y2="{(y1 + y2) / 2:.1f}" stroke="{dimc}" stroke-width="3.4"/>'
                    f'<polygon class="a1" points="{ar1}" fill="{dimc}" opacity="0"/><polygon class="a2" points="{ar2}" fill="{dimc}" opacity="0"/></g>')
        if not txt.strip():
            continue
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
        if k_ == "h":
            ang = -90.0
        px_, ll = _fit(txt, max(ln_ - 70, 320), lpx, 40 if P else 34, 1)
        wl = _tw(ll[0], px_) + 28
        cxl = mx
        if k_ == "w":
            cxl = min(max(mx, 60 + wl / 2), (960 if P else 1250) - wl / 2)
        if k_ == "d" and P:
            # keep the slanted label clear of the right-hand buttons
            half_x = abs(math.cos(math.radians(ang))) * wl / 2 + abs(math.sin(math.radians(ang))) * px_ * 0.6
            cxl = min(mx, 960 - half_x)
        rot = f" transform:rotate({ang:.1f}deg);" if abs(ang) > 0.5 else ""
        labs += (f'<div class="bp-lab{" rot" if rot else ""} bl{i}" data-r="{ang:.1f}" style="left:{cxl - wl / 2:.0f}px; top:{my - px_ * 0.62:.0f}px; width:{wl:.0f}px; '
                 f'font-size:{px_}px; text-align:center; background:var(--bp-pbg); opacity:0;{rot}">{X.rich(ll[0])}</div>')

    # ---- object: outline strokes, the solid (revealed by the sweep), its shadow
    if shape == "path":
        out_svg = (f'<g class="bp-pg" data-box="{ox:.1f},{oy:.1f},{fw:.1f},{fh:.1f}"><path class="bp-o bp-po" d="{_esc(str(p["path"]))}" fill="none" stroke="{ink}" stroke-width="3.2" '
                   f'vector-effect="non-scaling-stroke" stroke-linejoin="round"/></g>')
        solid = (f'<g class="bp-pg2"><path class="bp-pf" d="{_esc(str(p["path"]))}" fill="url(#bpf{cid})" filter="url(#bpl{cid})"/></g>')
        shadow_shape = f'<g class="bp-pg3"><path d="{_esc(str(p["path"]))}" fill="#000"/></g>'
        ex_shape = f'<g class="bp-pg3"><path d="{_esc(str(p["path"]))}" fill="EXC"/></g>'
        edge_shape = (f'<g class="bp-pg3"><path d="{_esc(str(p["path"]))}" fill="none" stroke="url(#bpse{cid})" stroke-width="5" '
                      f'vector-effect="non-scaling-stroke" stroke-linejoin="round"/></g>')
    elif shape == "media":
        out_svg = (f'<g class="bp-mo" clip-path="url(#bpmc{cid})"><image href="{murl}" x="{ox:.1f}" y="{oy:.1f}" width="{fw:.1f}" height="{fh:.1f}" preserveAspectRatio="none" filter="url(#bpo{cid})"/></g>')
        solid = (f'<image href="{murl}" x="{ox:.1f}" y="{oy:.1f}" width="{fw:.1f}" height="{fh:.1f}" preserveAspectRatio="none"/>'
                 f'<image href="{murl}" x="{ox:.1f}" y="{oy:.1f}" width="{fw:.1f}" height="{fh:.1f}" preserveAspectRatio="none" filter="url(#bpl{cid})" style="mix-blend-mode:screen"/>')
        shadow_shape = f'<image href="{murl}" x="{ox:.1f}" y="{oy:.1f}" width="{fw:.1f}" height="{fh:.1f}" preserveAspectRatio="none" style="filter:brightness(0)"/>'
        ex_shape = f'<image href="{murl}" x="{ox:.1f}" y="{oy:.1f}" width="{fw:.1f}" height="{fh:.1f}" preserveAspectRatio="none" style="filter:brightness(.3)"/>'
        edge_shape = f'<image href="{murl}" x="{ox:.1f}" y="{oy:.1f}" width="{fw:.1f}" height="{fh:.1f}" preserveAspectRatio="none" filter="url(#bpow{cid})"/>'
    else:
        out_svg = ""
        for (dpp, ln) in outl:
            out_svg += f'<path class="bp-o" d="{dpp}" fill="none" stroke="{ink}" stroke-width="3.2" stroke-linejoin="round" stroke-dasharray="{ln + 2:.1f} {ln + 2:.1f}" stroke-dashoffset="{ln + 2:.1f}" data-l="{ln + 2:.1f}"/>'
        solid = faces
        shadow_shape = f'<path d="{clip_d}" fill="#000"/>'
        ex_shape = f'<path d="{clip_d}" fill="EXC"/>'
        edge_shape = f'<path d="{clip_d}" fill="none" stroke="url(#bpse{cid})" stroke-width="5" stroke-linejoin="round"/>'
    base = fillc
    if mat == "metal":
        st_f = [(0, _mix(base, "#fff", 0.55)), (0.35, base), (0.55, _mix(base, "#000", 0.25)), (0.7, _mix(base, "#fff", 0.35)), (1, _mix(base, "#000", 0.3))]
    elif mat == "glass":
        st_f = [(0, _mix(base, "#fff", 0.6)), (0.5, base), (1, _mix(base, "#000", 0.15))]
    else:
        st_f = [(0, _mix(base, "#fff", 0.28)), (0.6, base), (1, _mix(base, "#000", 0.22))]
    stops = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in st_f)
    gop = ' stop-opacity=".72"' if mat == "glass" else ""
    if gop:
        stops = stops.replace('"/>', f'"{gop}/>')
    defs = (f'<linearGradient id="bpf{cid}" x1="0" y1="0" x2="1" y2="1">{stops}</linearGradient>'
            f'<linearGradient id="bpt{cid}" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{_mix(base, "#fff", 0.45)}"/><stop offset="1" stop-color="{_mix(base, "#fff", 0.25)}"/></linearGradient>'
            f'<linearGradient id="bps{cid}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{_mix(base, "#000", 0.32)}"/><stop offset="1" stop-color="{_mix(base, "#000", 0.45)}"/></linearGradient>'
            f'<filter id="bpl{cid}" x="-5%" y="-5%" width="110%" height="110%" color-interpolation-filters="sRGB"><feGaussianBlur in="SourceAlpha" stdDeviation="10" result="b"/>'
            f'<feSpecularLighting in="b" surfaceScale="6" specularConstant="0.9" specularExponent="16" lighting-color="#fff" result="s"><feDistantLight azimuth="225" elevation="40"/></feSpecularLighting>'
            f'<feComposite in="s" in2="SourceAlpha" operator="in" result="sc"/><feComposite in="SourceGraphic" in2="sc" operator="arithmetic" k2="1" k3=".6"/></filter>'
            f'<filter id="bpo{cid}" x="-5%" y="-5%" width="110%" height="110%"><feMorphology in="SourceAlpha" operator="dilate" radius="2" result="d"/>'
            f'<feComposite in="d" in2="SourceAlpha" operator="out" result="o"/><feFlood flood-color="{ink}"/><feComposite in2="o" operator="in"/></filter>'
            f'<filter id="bpsh{cid}" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="18"/></filter>'
            f'<filter id="bpow{cid}" x="-5%" y="-5%" width="110%" height="110%"><feMorphology in="SourceAlpha" operator="erode" radius="3" result="e"/>'
            f'<feComposite in="SourceAlpha" in2="e" operator="out" result="o"/><feFlood flood-color="#ffffff"/><feComposite in2="o" operator="in"/></filter>'
            f'<linearGradient id="bpse{cid}" class="bp-seg" gradientUnits="userSpaceOnUse" x1="{ox:.0f}" y1="{oy + min(0.0, ddy):.0f}" x2="{ox + fw + ddx:.0f}" y2="{oy + fh:.0f}">'
            f'<stop offset="0" stop-color="#fff" stop-opacity=".95"/><stop class="bp-se1" offset=".35" stop-color="#fff" stop-opacity=".15"/>'
            f'<stop class="bp-se2" offset=".5" stop-color="#fff" stop-opacity=".9"/><stop class="bp-se3" offset=".65" stop-color="#fff" stop-opacity=".15"/>'
            f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<clipPath id="bpsw{cid}"><polygon class="bp-swp" points="0,0 0,0 0,0"/></clipPath>'
            f'<clipPath id="bpmc{cid}"><rect class="bp-mcr" x="{ox - 10:.1f}" y="{oy - 10:.1f}" width="0" height="{fh + 20:.1f}"/></clipPath>'
            f'<linearGradient id="bpb{cid}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
    band_w = max(fw, fh) * 0.35 + 80
    sweep = f'<polygon class="bp-band" points="0,0" fill="url(#bpb{cid})" opacity="0" style="mix-blend-mode:screen"/>'
    shadow = f'<g class="bp-sh" opacity="0" filter="url(#bpsh{cid})" transform="translate(16 20)">{shadow_shape}</g>'
    exc = _mix(base, "#000", 0.55)
    NEX = 12
    extr = "".join(f'<g class="bp-ex" data-k="{k / NEX:.3f}">{ex_shape.replace("EXC", exc)}</g>' for k in range(NEX, 0, -1))
    edge = f'<g class="bp-edge" opacity="0">{edge_shape}</g>'
    tblock = ""
    if P:
        bx0, by0, bx1, by1 = 60.0, 1560.0, 1020.0, 1960.0
        tblock = (f'<g class="bp-tb" stroke="{ink2}" fill="none" stroke-width="2.5"><rect x="{bx0}" y="{by0}" width="{bx1 - bx0}" height="{by1 - by0}"/>'
                  f'<line x1="{bx0}" y1="{by0 + 90}" x2="{bx1}" y2="{by0 + 90}"/><line x1="{bx0}" y1="{by0 + 180}" x2="{bx1}" y2="{by0 + 180}"/>'
                  f'<line x1="{bx0 + 360}" y1="{by0}" x2="{bx0 + 360}" y2="{by1}"/><line x1="{bx0 + 660}" y1="{by0}" x2="{bx0 + 660}" y2="{by0 + 180}"/>'
                  + "".join(f'<line x1="{bx0 + 380 + k * 24}" y1="{by0 + 210}" x2="{bx0 + 380 + k * 24}" y2="{by0 + (240 if k % 5 == 0 else 226)}"/>' for k in range(24)) + '</g>')
    svg = (f'<svg class="l5-svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>{defs}</defs>'
           f'<rect width="{W}" height="{H}" fill="{pbg}"/><g class="bp-grid">{grid}</g>{tblock}<g class="bp-cons">{cons_svg}</g>'
           f'{shadow}<g class="bp-out">{out_svg}</g><g class="bp-solid" clip-path="url(#bpsw{cid})"><g class="bp-lift">{extr}{solid}{edge}</g></g>{dim_svg}{sweep}</svg>')
    # ---- title + spec list (16:9 right column; 9:16 title on top)
    side = ""
    specs = [(dv[6]["label"] or {"w": "宽", "h": "高", "d": "深"}[dv[0]], dv[6]["txt"]) for dv in dims if dv[6]["txt"]]
    if P:
        if title:
            tpx, tl_ = _fit(title, 900, 72, 56, 1, lh=1.18)
            side += f'<div class="bp-ttl" style="left:90px; width:900px; top:270px; font-size:{tpx}px">{_lines(X, tl_)}</div>'
    else:
        cx0 = 1300.0
        cwid = W - 80 - cx0
        y = 220.0
        if title:
            tpx, tl_ = _fit(title, cwid, 72, 64, 3, lh=1.16)
            side += f'<div class="bp-ttl" style="left:{cx0:.0f}px; width:{cwid:.0f}px; top:{y:.0f}px; font-size:{tpx}px">{_lines(X, tl_)}</div>'
            y += tpx * 1.18 * len(tl_) + 40
        for i, (lab, val) in enumerate(specs):
            spx, sl_ = _fit(f"{lab}  {val}", cwid - 70, 48, 40, 1)
            ln_ = sl_[0]
            cut = ln_.find("  ")
            inner_s = (f'{X.rich(ln_[:cut])}&nbsp;&nbsp;<b>{X.rich(ln_[cut + 2:])}</b>' if cut >= 0 else f'<b>{X.rich(ln_)}</b>')
            side += (f'<div class="bp-spec bs{i}" style="left:{cx0:.0f}px; top:{y:.0f}px; font-size:{spx}px; opacity:.25"><i>{["①", "②", "③"][i]}</i>{inner_s}</div>')
            y += spx * 1.7
    body = (f'<div class="f2-body l5-root bpr" style="--bp-ink:{ink}; --bp-ink2:{ink2}; --bp-dim:{dimc}; --bp-pbg:{pbg}; background:{pbg}"><div class="bp-cam" style="position:absolute; inset:0">{svg}{labs}</div>{side}</div>')
    _css(X, "fx-l5-bp", BP_CSS)
    s, _k = A.stage(X, cid, t, d, p, body)

    # ---- timing
    T_out0, T_out1 = 0.55, 1.75
    real = _cue(X, p, "at", t, t + max(T_out1 + 0.4 + 0.45 * len(dims) + 0.3, d * 0.55)) - t
    real = max(T_out1 + 0.3, min(real, d - 1.5))
    dcue = A.cues(X, p, [{"text": dv[6]["txt"]} for dv in dims], t + T_out1 - 0.2, max(0.5, real - T_out1 + 0.2), start=0.0, end=0.85, gap=0.35)
    Td = [x - t for x in dcue]
    js = (f"const cons=qa('.bp-c'), cls=qa('.bp-cl'), ccs=qa('.bp-cc'), outs=qa('.bp-o'), ds=qa('.bp-d'), bls=qa('.bp-lab'), specs=qa('.bp-spec'), grid=q('.bp-grid'),"
          f"swp=q('.bp-swp'), band=q('.bp-band'), sh=q('.bp-sh'), outg=q('.bp-out'), cam=q('.bp-cam'), mcr=q('.bp-mcr'), lift=q('.bp-lift'), exs=qa('.bp-ex'), edge=q('.bp-edge'), seg=q('.bp-seg');"
          f"const W={W}, H={H}, OX={ox:.1f}, OY={oy + min(0.0, ddy):.1f}, OW={fw + ddx:.1f}, OHh={fh - ddy:.1f}, Ta={T_out0}, Tb={T_out1}, TR={real:.3f}, TD={json.dumps([round(x, 3) for x in Td])}, BW={band_w:.1f}, D={d:.3f};"
          "const pg=q('.bp-pg'); if(pg&&!pg.dataset.done){ const bx=pg.dataset.box.split(',').map(Number); const pths=[q('.bp-po'),q('.bp-pf')].filter(Boolean); const bb=pths[0].getBBox();"
          " const sx=bx[2]/Math.max(1e-6,bb.width), sy=bx[3]/Math.max(1e-6,bb.height); const tr='translate('+bx[0]+' '+bx[1]+') scale('+sx+' '+sy+') translate('+(-bb.x)+' '+(-bb.y)+')';"
          " qa('.bp-pg, .bp-pg2, .bp-pg3').forEach(g=>g.setAttribute('transform',tr)); const L=pths[0].getTotalLength(); const o=pths[0]; o.setAttribute('stroke-dasharray',(L+2)+' '+(L+2)); o.dataset.l=L+2; pg.dataset.done=1; }"
          "const draw=(T)=>{"
          "grid.setAttribute('opacity',(0.25+0.75*eo(T/0.5)).toFixed(3));"
          # construction lines shoot out both ways from the object across the sheet
          "cons.forEach((c,i)=>{ const u=e5((T-0.25-i*0.06)/0.7); const v=c.dataset.v; const fade=1-0.45*ss(TR+0.3,TR+1.2,T);"
          " if(c.dataset.k=='v'){ c.setAttribute('y1',lerp(OY+OHh/2,-20,u).toFixed(1)); c.setAttribute('y2',lerp(OY+OHh/2,H+20,u).toFixed(1)); }"
          " else { c.setAttribute('x1',lerp(OX+OW/2,-20,u).toFixed(1)); c.setAttribute('x2',lerp(OX+OW/2,W+20,u).toFixed(1)); } c.setAttribute('opacity',(u>0?fade:0).toFixed(3)); });"
          "cls.forEach(c=>c.setAttribute('opacity',(0.9*ss(0.8,1.2,T)*(1-0.6*ss(TR,TR+0.8,T))).toFixed(3)));"
          "ccs.forEach((c,i)=>{ const u=bo((T-0.5-i*0.08)/0.3); c.setAttribute('opacity',(u>0?1:0)); c.setAttribute('r',(9*Math.max(0,u)).toFixed(2)); });"
          # the outline draws
          "outs.forEach((o,i)=>{ const L=parseFloat(o.dataset.l||0); const u=ei((T-Ta-i*0.25)/(Tb-Ta)); if(L) o.setAttribute('stroke-dashoffset',(L*(1-u)).toFixed(1)); });"
          "if(mcr) mcr.setAttribute('width',((OW+20)*ei((T-Ta)/(Tb-Ta))).toFixed(1));"
          "outg.setAttribute('opacity',(1-0.55*ss(TR+0.2,TR+0.9,T)).toFixed(3));"
          # dimensions grow from their middle out to the arrows; the label lands with them
          "ds.forEach((g,i)=>{ const a=TD[i]; const u=e5((T-a)/0.45); g.setAttribute('opacity',(T>=a?1:0)); const x1=+g.dataset.x1, y1=+g.dataset.y1, x2=+g.dataset.x2, y2=+g.dataset.y2, mx=(x1+x2)/2, my=(y1+y2)/2;"
          " const l=g.querySelector('.dl'); l.setAttribute('x1',lerp(mx,x1,u).toFixed(1)); l.setAttribute('y1',lerp(my,y1,u).toFixed(1)); l.setAttribute('x2',lerp(mx,x2,u).toFixed(1)); l.setAttribute('y2',lerp(my,y2,u).toFixed(1));"
          " const ar=u>=0.98?1:0; g.querySelector('.a1').setAttribute('opacity',ar); g.querySelector('.a2').setAttribute('opacity',ar); g.querySelector('.ex').setAttribute('opacity',c01((T-a)/0.15).toFixed(3)); });"
          "bls.forEach((b,i)=>{ const a=(TD[i]||0)+0.3; const u=eo((T-a)/0.3); b.style.opacity=u.toFixed(3); const r=b.classList.contains('rot')?'rotate('+b.dataset.r+'deg) ':''; b.style.transform=r+'translateY('+((1-u)*10).toFixed(1)+'px)'; });"
          "specs.forEach((b,i)=>{ const a=(TD[i]||0)+0.3; b.style.opacity=(0.25+0.75*ss(a,a+0.3,T)).toFixed(3); });"
          # the light sweep: a diagonal band crosses the object; behind it the outline is solid
          "const su=ei((T-TR)/0.85); const MY=OY+OHh/2, kk=0.6; const x0=OX-BW-OHh*kk/2, x1=OX+OW+BW+OHh*kk/2; const fx=lerp(x0,x1,su); const xb=(y)=>fx-(y-MY)*kk;"
          "if(T<TR){ swp.setAttribute('points','0,0 0,0 0,0'); } else { swp.setAttribute('points','-100,-100 '+xb(-100).toFixed(1)+',-100 '+xb(H+100).toFixed(1)+','+(H+100)+' -100,'+(H+100)); }"
          "const ya=OY-30, yb=OY+OHh+30; band.setAttribute('points',(xb(ya)-BW/2).toFixed(1)+','+ya+' '+(xb(ya)+BW/2).toFixed(1)+','+ya+' '+(xb(yb)+BW/2).toFixed(1)+','+yb+' '+(xb(yb)-BW/2).toFixed(1)+','+yb);"
          "band.setAttribute('opacity',(T>=TR&&su<1?Math.sin(Math.PI*su)*0.9:0).toFixed(3));"
          # the payoff: the solid lifts off the paper — side walls (extrusion) appear under it, its edge catches the
          # light, the cast shadow grows and softens
          "const lu=eo((T-TR-0.55)/0.75); const LX=-12*lu, LY=-20*lu; lift.setAttribute('transform','translate('+LX.toFixed(2)+' '+LY.toFixed(2)+')');"
          "exs.forEach(e=>{ const k=+e.dataset.k; e.setAttribute('transform','translate('+(-LX*k).toFixed(2)+' '+(-LY*k).toFixed(2)+')'); e.setAttribute('opacity',(lu>0.01?1:0)); });"
          "edge.setAttribute('opacity',ss(TR+0.5,TR+1.0,T).toFixed(3)); const so=0.42+0.3*Math.sin((T-TR)*1.3); seg.children[1].setAttribute('offset',cl(so-0.15,0,1).toFixed(3)); seg.children[2].setAttribute('offset',cl(so,0,1).toFixed(3)); seg.children[3].setAttribute('offset',cl(so+0.15,0,1).toFixed(3));"
          "sh.setAttribute('opacity',(0.18*ss(TR+0.2,TR+0.8,T)+0.22*lu).toFixed(3));"
          # hold: a slow push in, the shadow drifts as if the light keeps moving
          "const pu=ss(TR, D, T); cam.style.transformOrigin=(OX+OW/2)+'px '+(OY+OHh/2)+'px'; cam.style.transform='scale('+(1+0.025*pu+0.03*(T/D)).toFixed(4)+')';"
          "sh.setAttribute('transform','translate('+(16+26*lu+Math.sin(T*0.6)*6).toFixed(1)+' '+(20+34*lu+Math.cos(T*0.5)*3).toFixed(1)+')');"
          "};")
    _driver(X, s, t, d, js)
    X.sfx(t + 0.3, "whoosh_soft", 0.25, at="hit")
    X.sfx(t + T_out0 + 0.2, "brush", 0.25, at="hit")
    for a in dcue:
        X.sfx(a + 0.4, "tick", 0.3, at="hit")
    X.sfx(t + real + 0.42, "whoosh", 0.35, at="hit")
    X.sfx(t + real + 1.0, "pop", 0.3, at="hit")


# ================================================================================================ heat_map
HM_CSS = r"""
.l5-root .hm-t { position:absolute; font-family:var(--f-display); font-weight:900; color:var(--fg); line-height:1.18; }
.l5-root .hm-t .sl { display:block; white-space:nowrap; }
.l5-root .hm-ax { position:absolute; font-family:var(--f-mono, var(--f-body)); font-weight:700; color:var(--muted); white-space:nowrap; line-height:1; }
.l5-root .hm-lg { position:absolute; }
.l5-root .hm-lg .bar { position:absolute; left:0; height:18px; border-radius:9px; }
.l5-root .hm-lg .tk { position:absolute; font-family:var(--f-mono, var(--f-body)); font-weight:700; color:var(--fg); white-space:nowrap; }
.l5-root .hm-lg .nm { position:absolute; font-family:var(--f-body); font-weight:700; color:var(--muted); white-space:nowrap; }
.l5-root .hm-co { position:absolute; box-sizing:border-box; background:var(--card); color:var(--card-fg); border-radius:min(var(--k-rs), 14px); box-shadow:var(--k-sh);
  border:var(--k-bw) solid color-mix(in srgb, var(--card-fg) 14%, transparent); padding:12px 22px; white-space:nowrap; font-family:var(--f-body); font-weight:800; line-height:1.15; }
.l5-root .hm-co b { font-family:var(--f-num, var(--f-display)); font-weight:900; color:var(--mark-card); }
.l5-root .hm-cv-t { position:absolute; text-align:center; font-family:var(--f-num, var(--f-display)); font-weight:900; white-space:nowrap; line-height:1.2; font-variant-numeric:tabular-nums; }
.l5-root .hm-co .sl { display:block; white-space:nowrap; }
.l5-root .hm-pl { position:absolute; font-family:var(--f-body); font-weight:800; color:var(--fg); white-space:nowrap; }
"""

RAMPS = {
    "thermal": ["#0d0829", "#3b0f70", "#8c2981", "#de4968", "#fe9f6d", "#fcfdbf"],
    "fire": ["#1a0a00", "#6b1500", "#c43a00", "#ff7a00", "#ffc13b", "#fff6c9"],
}


def _ramp(X, pal, name):
    if name == "style":
        bg = pal.get("bg", "#fff")
        acc = pal.get("accent", "#e2321f")
        return [_mix(bg, pal.get("fg", "#000"), 0.1), _mix(bg, acc, 0.35), _mix(bg, acc, 0.7), acc, _mix(acc, "#000", 0.35)]
    return RAMPS[name]


def _date(F_, s):
    import datetime
    m = re.fullmatch(r"\s*(\d{4})[-/.年](\d{1,2})[-/.月](\d{1,2})日?\s*", str(s))
    if not m:
        _err(F_, f"日期要写成 2026-03-14，现在是 {s!r}")
    try:
        return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        _err(F_, f"不存在的日期 {s!r}")


def _num_em(txt):
    w = 0.0
    for ch in str(txt):
        w += 0.62 if ch.isdigit() else (0.3 if ch in ",." else FT.width(ch))
    return w


def _ramp_at(ramp, u):
    u = max(0.0, min(1.0, u)) * (len(ramp) - 1)
    i = min(len(ramp) - 2, int(u))
    return _mix(ramp[i], ramp[i + 1], u - i)


def heat_map(X, cid, t, d, p):
    """热力图 Heat Map: a thermal field whose values diffuse in — they bloom out of a blur and settle on a TRUE colour
    scale with a legend (0 → max of the data). The hottest cell pulses and gets a callout on the cue. Three inputs:
    `values` (a grid, with row / column labels), `points` (heat sources at x / y over a picture or map: each spreads as
    it diffuses, its peak is its value), `days` (a calendar of 52 weeks × 7 days that fills week by week, with the
    weekly totals as a ridge under it). 16:9: field wide, legend and callout around it. 9:16: the calendar folds into
    two half-years; the weekly ridge runs off the bottom edge."""
    F_ = "heat_map"
    P = X.portrait
    W, H = X.W, X.H
    G = A.frame(X, p)
    pal, mark = _colors(X, p)
    from h9.aefx import _contrast as _c2
    card = pal.get("card", "#fff")
    mark_card = mark if _c2(mark, card) >= 3 else pal.get("card-fg", "#111")
    unit = str(p.get("unit") or "")
    title = str(p.get("title") or "")
    ramp_name = A.choice(F_, p, "scale", ("thermal", "fire", "style"), "thermal")
    ramp = _ramp(X, pal, ramp_name)
    mode = "grid" if p.get("values") is not None else ("points" if p.get("points") is not None else ("days" if p.get("days") is not None else None))
    if mode is None:
        A.need(F_, t, p, ["values（二维数字表）或 points（[{x, y, value}]）或 days（{\"2026-03-14\": 4, …}）"])
        mode = "grid"
        p = dict(p, values=[[0]])
    lpx = 40 if P else 36
    cells = []          # {x, y, w, h, v, lab}
    axes = ""
    extra = ""
    field = None        # points mode: list of (x, y, v)
    vtexts = []         # in-cell values (grid, big cells): (cell index, html)
    top0 = 292.0 if P else 100.0
    title_html = ""
    title_w = 900 if P else 1700
    if mode == "grid" and not P:
        title_w = 1700 - 520                      # the legend sits at the right end of the title row
    if title:
        tpx, tl_ = _fit(title, title_w, 72 if P else 64, 48 if P else 44, 2, lh=1.16)
        title_html = f'<div class="hm-t" style="left:{90 if P else 110}px; width:{title_w}px; top:{top0:.0f}px; font-size:{tpx}px">{_lines(X, tl_)}</div>'
        top0 += tpx * 1.16 * len(tl_) + (16 if P else 18)
    media_url = None
    lgw = 420.0
    lg_pos = None       # (x, y) of the legend
    ridge_dir = "x"
    rc_x0 = 0.0
    if mode == "grid":
        rows = p["values"]
        if not isinstance(rows, list) or not rows or not all(isinstance(r, list) and r for r in rows):
            _err(F_, "`values` 要写成二维列表，如 [[1, 2, 3], [4, 5, 6]]")
        R = len(rows)
        C = max(len(r) for r in rows)
        if R > 14 or C > 24:
            _err(F_, f"`values` 最多 14 行 × 24 列，现在是 {R} × {C}")
        rlab = [str(x) for x in (p.get("rows") or [])][:R]
        clab = [str(x) for x in (p.get("cols") or [])][:C]
        vals = []
        for i in range(R):
            for j in range(C):
                v = rows[i][j] if j < len(rows[i]) else None
                vals.append(None if v is None else _num(F_, v, f"values[{i}][{j}]"))
        apx = 32
        lw = 0.0
        if rlab:
            lw = max(_tw(x, apx) for x in rlab) + 22
            lw = min(lw, 300 if not P else 220)
        hdr = (apx + 14) if clab else 0
        # the grid fills the content box: 16:9 x 110–1810 down to y 880, 9:16 x 60–960 down to the legend (y ≈ 1200)
        if P:
            gx0, gx1, gy0, gy1 = 60 + lw, 960.0, top0 + hdr, 1190.0
            lg_pos = (60.0 + lw, 1210.0)
            lgw = min(600.0, 900.0 - lw)
        else:
            gx0, gx1, gy0, gy1 = 110 + lw, 1810.0, top0 + hdr, 880.0
            if not title:
                gy0 = max(gy0, 210.0)                 # the legend row above the grid
            lg_pos = (1810.0 - lgw, 100.0 + 34)
        cw_c = (gx1 - gx0) / C
        ch_c = (gy1 - gy0) / R
        gap = max(2.0, min(cw_c, ch_c) * 0.05)
        gw, gh = cw_c * C, ch_c * R
        for i in range(R):
            for j in range(C):
                v = vals[i * C + j]
                cells.append({"x": gx0 + j * cw_c + gap / 2, "y": gy0 + i * ch_c + gap / 2, "w": cw_c - gap, "h": ch_c - gap, "v": v,
                              "lab": " ".join(x for x in ((rlab[i] if i < len(rlab) else ""), (clab[j] if j < len(clab) else "")) if x)})
        rstep = max(1, int(math.ceil(apx * 1.15 / ch_c)))
        for i in range(0, len(rlab), rstep):
            fp, fl = _fit(rlab[i], lw - 18, apx, 30, 1)
            axes += f'<div class="hm-ax" style="left:{gx0 - lw:.0f}px; width:{lw - 18:.0f}px; text-align:right; top:{gy0 + i * ch_c + ch_c / 2 - fp * 0.5:.0f}px; font-size:{fp}px">{X.rich(fl[0])}</div>'
        if clab:
            stepc = max(1, int(math.ceil((max(_tw(x, apx) for x in clab) + 8) / cw_c)))
            for j in range(0, len(clab), stepc):
                axes += f'<div class="hm-ax" style="left:{gx0 + j * cw_c:.0f}px; width:{cw_c * stepc:.0f}px; text-align:{"center" if stepc == 1 else "left"}; top:{gy0 - 12 - apx:.0f}px; font-size:{apx}px">{X.rich(clab[j])}</div>'
        # values inside cells that are big enough (≥ 56 px), in a colour that reads on the cell's final colour
        if min(cw_c, ch_c) >= 56:
            for k_, c in enumerate(cells):
                if c["v"] is None:
                    continue
                txt = A.fmt(c["v"])
                vpx_ = min(56.0, (c["h"]) * 0.42, (c["w"] - 12) / max(0.6, _num_em(txt)))
                if vpx_ < 26:
                    continue
                vtexts.append((k_, txt, vpx_))
        box = (gx0, gy0, gw, gh)
    elif mode == "days":
        import datetime
        raw = p["days"]
        pairs = []
        if isinstance(raw, dict):
            pairs = list(raw.items())
        elif isinstance(raw, list):
            for it in raw:
                if isinstance(it, dict):
                    pairs.append((it.get("date"), it.get("value")))
                elif isinstance(it, (list, tuple)) and len(it) >= 2:
                    pairs.append((it[0], it[1]))
                else:
                    _err(F_, "`days` 里每一项写成 [\"2026-03-14\", 4] 或 {\"date\", \"value\"}")
        else:
            _err(F_, "`days` 写成 {\"2026-03-14\": 4, …} 或 [[\"2026-03-14\", 4], …]")
        if not pairs:
            _err(F_, "`days` 是空的")
        dv = {}
        for ds, v in pairs:
            dd_ = _date(F_, ds)
            n_ = _num(F_, v, "days[]")
            if n_ is None:
                _err(F_, f"`days` 里 {ds} 的值应该是数字，现在是 {v!r}")
            dv[dd_] = dv.get(dd_, 0) + n_
        last = max(dv)
        if p.get("end"):
            last = _date(F_, p.get("end"))
        first = last - datetime.timedelta(days=364)
        first = first - datetime.timedelta(days=first.weekday())          # weeks start on Monday
        nweeks = (last - first).days // 7 + 1
        dropped = [k for k in dv if k < first]
        if dropped:
            _warn(f"{F_} at {t:.2f}s: {len(dropped)} days before {first} are outside the 52-week window and not drawn")
        week_tot = [0.0] * nweeks
        for w_ in range(nweeks):
            for k_ in range(7):
                day = first + datetime.timedelta(days=w_ * 7 + k_)
                if day <= last and dv.get(day) is not None:
                    week_tot[w_] += dv[day]
        mxw = max(week_tot) if max(week_tot) > 0 else 1
        WK = "一二三四五六日"
        ridge = ""
        defs_r = (f'<linearGradient id="hmg{cid}" x1="0" y1="0" x2="{0 if not P else 1}" y2="{1 if not P else 0}"><stop offset="0" stop-color="{ramp[-2]}" stop-opacity=".9"/>'
                  f'<stop offset="1" stop-color="{ramp[1]}" stop-opacity=".3"/></linearGradient>')
        if not P:
            # one band, weeks left → right across x 110–1810; the weekly ridge directly under it
            cs = (1810.0 - 110.0) / nweeks
            bx, by = 110.0, top0 + 46
            gap = max(2.0, cs * 0.12)
            for w_ in range(nweeks):
                for k_ in range(7):
                    day = first + datetime.timedelta(days=w_ * 7 + k_)
                    if day > last:
                        continue
                    v = dv.get(day)
                    cells.append({"x": bx + w_ * cs + gap / 2, "y": by + k_ * cs + gap / 2, "w": cs - gap, "h": cs - gap, "v": v if v is not None else 0.0,
                                  "lab": f"{day.year}年{day.month}月{day.day}日", "wk": w_})
            lastx = -999.0
            for w_ in range(nweeks):
                for k_ in range(7):
                    day = first + datetime.timedelta(days=w_ * 7 + k_)
                    if (day.day == 1 or (w_ == 0 and k_ == 0)) and day <= last:
                        x = bx + w_ * cs
                        if x - lastx >= 3 * cs:
                            axes += f'<div class="hm-ax" style="left:{x:.0f}px; top:{by - 42:.0f}px; font-size:32px">{day.month}月</div>'
                            lastx = x
            for k_ in (0, 2, 4, 6):
                axes += f'<div class="hm-ax" style="left:62px; top:{by + k_ * cs + cs / 2 - 16:.0f}px; font-size:32px">{WK[k_]}</div>'
            box = (bx, by, nweeks * cs, 7 * cs)
            ry_top = by + 7 * cs + 20
            ry_base = ry_top + 240
            pts = []
            for w_ in range(nweeks):
                x = bx + (w_ + 0.5) * cs
                pts.append(f"{x:.1f},{ry_base - 240 * week_tot[w_] / mxw:.1f}")
            ridge = (f'<line x1="{bx:.0f}" y1="{ry_base:.1f}" x2="{bx + nweeks * cs:.0f}" y2="{ry_base:.1f}" stroke="var(--fg)" stroke-opacity=".25" stroke-width="2"/>'
                     f'<g clip-path="url(#hmr{cid})"><polygon points="{bx:.1f},{ry_base:.1f} {" ".join(pts)} {bx + nweeks * cs:.1f},{ry_base:.1f}" fill="url(#hmg{cid})"/>'
                     f'<polyline points="{" ".join(pts)}" fill="none" stroke="{ramp[-2]}" stroke-width="4"/></g>')
            rc_x0 = bx
            lg_pos = None                         # placed with the callout, under the ridge
            ridge_bottom = ry_base
        else:
            # 9:16: weeks run DOWN the frame — two blocks of ⌈weeks/2⌉ rows × 7 days side by side, each with its own
            # vertical ridge of weekly totals beside it; month names at the left of each block
            half = int(math.ceil(nweeks / 2))
            lab_w, rid_w, gsep = 78.0, 92.0, 14.0
            lg_pos = (60.0, top0)
            cal_top = top0 + 80                    # under the one-row legend
            hdr_h = 36.0
            cs = min(44.0, (1320.0 - cal_top - hdr_h) / half, (900.0 - 2 * (lab_w + rid_w + gsep) - 24) / 14)
            gap = max(2.0, cs * 0.12)
            blk_w = 7 * cs
            ridge_dir = "y"
            for b in range(2):
                x_lab = 60.0 + b * (lab_w + blk_w + gsep + rid_w + 24)
                bx = x_lab + lab_w
                by = cal_top + hdr_h
                for k_ in range(7):
                    if k_ % 2 == 0 or cs >= 34:
                        axes += f'<div class="hm-ax" style="left:{bx + k_ * cs:.0f}px; width:{cs:.0f}px; text-align:center; top:{cal_top + 2:.0f}px; font-size:{min(32, int(cs * 0.9))}px">{WK[k_]}</div>'
                lasty = -999.0
                w_lo = b * half
                w_hi = min(nweeks, (b + 1) * half)
                pts = []
                for w_ in range(w_lo, w_hi):
                    r_ = w_ - w_lo
                    for k_ in range(7):
                        day = first + datetime.timedelta(days=w_ * 7 + k_)
                        if day > last:
                            continue
                        v = dv.get(day)
                        cells.append({"x": bx + k_ * cs + gap / 2, "y": by + r_ * cs + gap / 2, "w": cs - gap, "h": cs - gap, "v": v if v is not None else 0.0,
                                      "lab": f"{day.year}年{day.month}月{day.day}日", "wk": w_})
                        if day.day == 1 or (w_ == 0 and k_ == 0):
                            yy = by + r_ * cs
                            if yy - lasty >= 2.2 * cs:
                                axes += f'<div class="hm-ax" style="left:{x_lab:.0f}px; top:{yy + cs / 2 - 16:.0f}px; font-size:32px">{day.month}月</div>'
                                lasty = yy
                    rx_ = bx + blk_w + gsep
                    pts.append(f"{rx_ + rid_w * week_tot[w_] / mxw:.1f},{by + (r_ + 0.5) * cs:.1f}")
                rx_ = bx + blk_w + gsep
                y_a, y_b = by, by + (w_hi - w_lo) * cs
                ridge += (f'<line x1="{rx_:.1f}" y1="{y_a:.0f}" x2="{rx_:.1f}" y2="{y_b:.0f}" stroke="var(--fg)" stroke-opacity=".25" stroke-width="2"/>'
                          f'<g clip-path="url(#hmr{cid})"><polygon points="{rx_:.1f},{y_a:.1f} {" ".join(pts)} {rx_:.1f},{y_b:.1f}" fill="url(#hmg{cid})"/>'
                          f'<polyline points="{" ".join(pts)}" fill="none" stroke="{ramp[-2]}" stroke-width="3"/></g>')
            box = (60.0 + lab_w, cal_top + hdr_h, 2 * (lab_w + blk_w + gsep + rid_w + 24) - lab_w - 24, half * cs)
            rc_x0 = cal_top + hdr_h
        clip = (f'<rect class="hm-rc" data-dir="{ridge_dir}" x="{rc_x0 if ridge_dir == "x" else 0:.0f}" y="{rc_x0 if ridge_dir == "y" else 0:.0f}" '
                f'width="{0 if ridge_dir == "x" else W}" height="{H if ridge_dir == "x" else 0}"/>')
        extra = (f'<svg class="l5-svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs><clipPath id="hmr{cid}">{clip}</clipPath>{defs_r}</defs>{ridge}</svg>')
    else:
        pts_raw = A.texts(F_, {"points": [dict(x, text=str(x.get("label") or x.get("text") or "·")) if isinstance(x, dict) else x for x in (p["points"] or [])]}, "points", 1, 24)
        if not pts_raw:
            _err(F_, "`points` 至少要一个 {x, y, value}")
        media = p.get("media") or p.get("image")
        if P:
            fx0, fy0, fw_, fh_ = 60.0, top0 + 100, 900.0, 1300.0 - top0 - 100
            lg_pos = (60.0, top0)
        else:
            fx0, fy0, fw_, fh_ = 110.0, top0, 1700.0 - 480, 880.0 - top0
            lg_pos = (1810.0 - lgw, top0 + 40)
        if media:
            media_url = _media_still(X, media)
            iw, ih = _img_size(X, media_url)
            ar = iw / ih
            if fw_ / fh_ > ar:
                nw = fh_ * ar
                fx0 += (fw_ - nw) / 2
                fw_ = nw
            else:
                nh = fw_ / ar
                fy0 += (fh_ - nh) / 2 if not P else 0
                fh_ = nh
        rad = _num(F_, p.get("radius"), "radius") if p.get("radius") is not None else 0.09
        field = []
        for it in pts_raw:
            x = _num(F_, it.get("x"), "points[].x")
            y = _num(F_, it.get("y"), "points[].y")
            v = _num(F_, it.get("value"), "points[].value")
            if x is None or y is None or v is None:
                _err(F_, f"`points` 每一项要有 x、y、value，「{it['text']}」缺了")
            if x > 1 or y > 1:
                x, y = x / 100.0, y / 100.0
            if not (0 <= x <= 1 and 0 <= y <= 1):
                _err(F_, f"`points` 的 x、y 是 0–1 或 0–100（百分比），「{it['text']}」超出了")
            cells.append({"x": fx0 + x * fw_ - 6, "y": fy0 + y * fh_ - 6, "w": 12, "h": 12, "v": v, "lab": it["text"] if it["text"] != "·" else ""})
            field.append((fx0 + x * fw_, fy0 + y * fh_, v))
        box = (fx0, fy0, fw_, fh_)
        R_px = rad * max(fw_, fh_)
    vs = [c["v"] for c in cells if c["v"] is not None]
    if not vs:
        _err(F_, "没有一个能读出的数字")
    lo = min(0.0, min(vs))
    hi = max(vs)
    if hi <= lo:
        hi = lo + 1
    hot = max(range(len(cells)), key=lambda i: (cells[i]["v"] if cells[i]["v"] is not None else -1e18))
    fsel = p.get("focus")
    if fsel is not None:
        found = None
        for i in range(len(cells)):
            if str(cells[i].get("lab")) == str(fsel):
                found = i
        if found is None:
            _err(F_, f"`focus` 没有对上任何格子的名字：{fsel!r}（不写就自动选最热的）")
        hot = found
    hc = cells[hot]

    # ---- callout: a card with the cell's name and its value in big type (72 px)
    vtxt = A.fmt(hc["v"]) + unit
    co_l = hc.get("lab") or ""
    vpx_c = 72
    cpx = 40 if P else 38
    maxw = 880.0 if P else 900.0
    vpx_c2, vl_c = _fit(vtxt, maxw - 40, vpx_c, 48, 1)
    cfit, cl = _fit(co_l, maxw - 40, cpx, 32, 1) if co_l else (cpx, [""])
    co_w = max(_tw(vl_c[0], vpx_c2) * 1.04, _tw(cl[0], cfit) if co_l else 0) + 44
    co_h = (cfit * 1.25 if co_l else 0) + vpx_c2 * 1.1 + 26
    hx_, hy_ = hc["x"] + hc["w"] / 2, hc["y"] + hc["h"] / 2
    xmax = 960.0 if P else W - 60.0
    if mode == "days" and not P:
        # under the ridge, below the hot column
        coy = ridge_bottom + 22
        cox = min(max(hx_ - co_w / 2, 60.0), xmax - co_w)
        lead_x1, lead_y1 = hx_, coy
        lgx = 110.0
        if cox < lgx + lgw + 40:
            lgx = 1810.0 - lgw
        lg_pos = (lgx, coy + 40)
    else:
        # beside / above / below the cell, inside the frame, over the map if it has to be
        cands = []
        gapc = 40.0
        cands.append((hx_ + hc["w"] / 2 + gapc, hy_ - co_h / 2, "r"))
        cands.append((hx_ - hc["w"] / 2 - gapc - co_w, hy_ - co_h / 2, "l"))
        cands.append((hx_ - co_w / 2, hc["y"] - gapc - co_h, "u"))
        cands.append((hx_ - co_w / 2, hc["y"] + hc["h"] + gapc, "d"))
        ylo = 220.0 if P else 110.0
        yhi = 1320.0 if P else 900.0
        pick = None
        for (cx_, cy_, side_) in cands:
            if cx_ >= 60 and cx_ + co_w <= xmax and cy_ >= ylo and cy_ + co_h <= yhi:
                pick = (cx_, cy_, side_)
                break
        if pick is None:
            cx_, cy_, side_ = cands[2]
            cx_ = min(max(cx_, 60.0), xmax - co_w)
            cy_ = min(max(cy_, ylo), yhi - co_h)
            pick = (cx_, cy_, side_)
        cox, coy, side_ = pick
        if side_ == "r":
            lead_x1, lead_y1 = cox, hy_
        elif side_ == "l":
            lead_x1, lead_y1 = cox + co_w, hy_
        elif side_ == "u":
            lead_x1, lead_y1 = hx_, coy + co_h
        else:
            lead_x1, lead_y1 = hx_, coy
        lead_x1 = min(max(lead_x1, cox), cox + co_w)
    co = (f'<div class="hm-co" style="left:{cox:.0f}px; top:{coy:.0f}px; opacity:0">'
          + (f'<span class="sl" style="font-size:{cfit}px">{X.rich(cl[0])}</span>' if co_l else "")
          + f'<b class="sl" style="font-size:{vpx_c2}px">{X.rich(vl_c[0])}</b></div>')
    lead = (f'<svg class="l5-svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><line class="hm-ld" x1="{hx_:.1f}" y1="{hy_:.1f}" x2="{hx_:.1f}" y2="{hy_:.1f}" data-y="{lead_y1:.1f}" data-x="{lead_x1:.1f}" '
            f'stroke="var(--mark)" stroke-width="4"/><circle class="hm-ring" cx="{hx_:.1f}" cy="{hy_:.1f}" r="0" fill="none" stroke="var(--mark)" stroke-width="4"/></svg>')
    # ---- legend (true scale lo … hi), 32 px type; 9:16 calendar / points: one row (name · bar · ticks)
    stops = ", ".join(f"{c} {i / (len(ramp) - 1) * 100:.0f}%" for i, c in enumerate(ramp))
    lname = str(p.get("legend") or unit or "").strip()
    lgx, lgy = lg_pos
    one_row = P and mode in ("days", "points")
    if one_row:
        nmw = (_tw(lname, 32) + 24) if lname else 0
        bw_ = min(420.0, 900.0 - nmw - 20)
        lg = (f'<div class="hm-lg" style="left:{lgx:.0f}px; top:{lgy:.0f}px; width:{nmw + bw_:.0f}px; height:80px">'
              + (f'<div class="nm" style="left:0; top:6px; font-size:32px">{X.rich(lname)}</div>' if lname else "")
              + f'<div class="bar" style="left:{nmw:.0f}px; top:16px; width:{bw_:.0f}px; background:linear-gradient(90deg, {stops})"></div>'
              f'<div class="tk" style="left:{nmw:.0f}px; top:40px; font-size:32px">{A.fmt(lo)}</div>'
              f'<div class="tk" style="left:{nmw + bw_ - 200:.0f}px; width:200px; top:40px; font-size:32px; text-align:right">{A.fmt(hi)}</div></div>')
    else:
        lg = (f'<div class="hm-lg" style="left:{lgx:.0f}px; top:{lgy:.0f}px; width:{lgw:.0f}px">'
              f'<div class="bar" style="top:0; width:{lgw:.0f}px; background:linear-gradient(90deg, {stops})"></div>'
              f'<div class="tk" style="left:0; top:26px; font-size:32px">{A.fmt(lo)}</div>'
              f'<div class="tk" style="right:0; top:26px; font-size:32px; text-align:right">{A.fmt(hi)}</div>'
              + (f'<div class="nm" style="left:0; top:-46px; font-size:32px">{X.rich(lname)}</div>' if lname else "") + '</div>')
    # in-cell values
    vhtml = ""
    for (k_, txt, vpx_) in vtexts:
        c = cells[k_]
        n_ = (c["v"] - lo) / (hi - lo)
        cc = _ramp_at(ramp, n_)
        fgc = "#111111" if _lum(cc) > 0.32 else "#ffffff"
        vhtml += (f'<div class="hm-cv-t" data-i="{k_}" style="left:{c["x"]:.0f}px; top:{c["y"] + c["h"] / 2 - vpx_ * 0.62:.0f}px; width:{c["w"]:.0f}px; '
                  f'font-size:{vpx_:.0f}px; color:{fgc}; opacity:0">{X.rich(txt)}</div>')
    plabs = ""
    if mode == "points" and len(cells) <= 10:
        for i, c in enumerate(cells):
            if i == hot or not c["lab"]:
                continue
            pp, pl_ = _fit(c["lab"], 300, lpx, 30, 1)
            plabs += f'<div class="hm-pl" style="left:{c["x"] + 22:.0f}px; top:{c["y"] - pp * 0.6 + 6:.0f}px; font-size:{pp}px; opacity:0" data-i="{i}">{X.rich(pl_[0])}</div>'
    if mode == "points" and not media_url:
        gl = ""
        for gx in range(0, int(box[2]) + 1, 60):
            gl += f'<line x1="{box[0] + gx:.0f}" y1="{box[1]:.0f}" x2="{box[0] + gx:.0f}" y2="{(H if P else box[1] + box[3]):.0f}"/>'
        for gy in range(0, int((H - box[1]) if P else box[3]) + 1, 60):
            gl += f'<line x1="{box[0]:.0f}" y1="{box[1] + gy:.0f}" x2="{box[0] + box[2]:.0f}" y2="{box[1] + gy:.0f}"/>'
        extra += f'<svg class="l5-svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><g stroke="var(--fg)" stroke-opacity=".08" stroke-width="1.5">{gl}</g></svg>'
    bgimg = f'<img src="{media_url}" alt="" style="position:absolute; left:{box[0]:.0f}px; top:{box[1]:.0f}px; width:{box[2]:.0f}px; height:{box[3]:.0f}px; object-fit:fill; filter:grayscale(.85) brightness(.7)">' if media_url else ""
    cv = f'<canvas class="l5-cv hm-cv" width="{W}" height="{H}" style="width:{W}px; height:{H}px"></canvas>'
    body = (f'<div class="f2-body l5-root hmr" style="--mark:{mark}; --mark-card:{mark_card}"><div class="hm-cam" style="position:absolute; inset:0">{bgimg}{extra}{cv}{vhtml}{axes}{lead}{plabs}{lg}{co}</div>{title_html}</div>')
    _css(X, "fx-l5-hm", HM_CSS)
    s, _k = A.stage(X, cid, t, d, p, body)

    # ---- timing: the field diffuses in over ~45 % of the beat; callout on the cue
    Tf0 = 0.35
    Tf1 = max(Tf0 + 1.2, min(d * 0.5, Tf0 + 2.4))
    cue = _cue(X, p, "at", t, t + Tf1 + 0.3) - t
    cue = max(Tf1, min(cue, d - 0.9))
    # delay order: grid → distance from the hottest cell; calendar → week index; points → all together (σ grows)
    order = []
    for i, c in enumerate(cells):
        if mode == "days":
            order.append(c["wk"] / max(1, max(cc["wk"] for cc in cells)))
        elif mode == "grid":
            order.append(math.hypot(c["x"] - hc["x"], c["y"] - hc["y"]))
        else:
            order.append(0.0)
    if mode == "grid":
        mo = max(order) or 1
        order = [o / mo for o in order]
    cj = [[round(c["x"], 1), round(c["y"], 1), round(c["w"], 1), round(c["h"], 1), (None if c["v"] is None else c["v"]), round(order[i], 3)] for i, c in enumerate(cells)]
    fj = [[round(a, 1), round(b, 1), v] for (a, b, v) in field] if field else []
    empty = _mix(pal.get("bg", "#fff"), pal.get("fg", "#000"), 0.08)
    js = (f"const cv=q('.hm-cv'), g=cv.getContext('2d'); const C={json.dumps(cj)}, F={json.dumps(fj)}, RAMP={json.dumps(ramp)}, LO={lo}, HI={hi}, MODE='{mode}';"
          f"const DD={d:.3f}, W={W}, H={H}, Tf0={Tf0}, Tf1={Tf1:.3f}, TC={cue:.3f}, HOT={hot}, EMPTY='{empty}', RPX={(R_px if mode == 'points' else 0):.1f}, BOX={json.dumps([round(x, 1) for x in box])};"
          "const ld=q('.hm-ld'), ring=q('.hm-ring'), co=q('.hm-co'), rc=q('.hm-rc'), pls=qa('.hm-pl'), cvt=qa('.hm-cv-t');"
          "const RC=RAMP.map(h=>[parseInt(h.slice(1,3),16),parseInt(h.slice(3,5),16),parseInt(h.slice(5,7),16)]);"
          "const col=(u)=>{ u=c01(u)*(RC.length-1); const i=Math.min(RC.length-2,Math.floor(u)), f=u-i; const a=RC[i], b=RC[i+1]; return [a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f, a[2]+(b[2]-a[2])*f]; };"
          "const nrm=(v)=>(v-LO)/(HI-LO);"
          "const off=document.createElement('canvas'); const fw=Math.ceil(BOX[2]/8), fh=Math.ceil(BOX[3]/8); off.width=Math.max(1,fw); off.height=Math.max(1,fh); const og=off.getContext('2d'); const img=og.createImageData(off.width,off.height);"
          "const draw=(T)=>{ g.clearRect(0,0,W,H);"
          "if(MODE==='points'){ const u=ss(Tf0,Tf1,T); const sg=RPX*(0.15+0.85*Math.sqrt(u))/8, amp=eo((T-Tf0)/(Tf1-Tf0)); const dat=img.data;"
          " for(let y=0;y<fh;y++){ for(let x=0;x<fw;x++){ let m=0; const px=BOX[0]/8+x, py=BOX[1]/8+y; for(let k=0;k<F.length;k++){ const dx=px-F[k][0]/8, dy=py-F[k][1]/8; const v=nrm(F[k][2])*Math.exp(-(dx*dx+dy*dy)/(2*sg*sg)); if(v>m) m=v; }"
          "  m*=amp*(0.96+0.04*Math.sin(T*2.1+x*0.15+y*0.1)); const c=col(m); const o=(y*fw+x)*4; dat[o]=c[0]; dat[o+1]=c[1]; dat[o+2]=c[2]; dat[o+3]=Math.round(255*Math.min(1,m*1.6)*0.85); } }"
          " og.putImageData(img,0,0); g.imageSmoothingEnabled=true; g.drawImage(off,BOX[0],BOX[1],fw*8,fh*8);"
          " for(let k=0;k<C.length;k++){ const c=C[k]; g.fillStyle='rgba(255,255,255,'+(0.9*ss(Tf0,Tf0+0.3,T))+')'; g.beginPath(); g.arc(c[0]+6,c[1]+6,5,0,Math.PI*2); g.fill(); } }"
          "else { const spread=Tf1-Tf0-0.5; const glow=[];"
          " for(let k=0;k<C.length;k++){ const c=C[k]; const a=Tf0+c[5]*spread; const u=eo((T-a)/0.5); if(c[4]===null||T<a){ g.fillStyle=EMPTY; g.fillRect(c[0],c[1],c[2],c[3]); continue; }"
          "  const n=nrm(c[4])*u; const cc=col(n); g.fillStyle=(c[4]===0&&MODE==='days')?EMPTY:`rgb(${cc[0]|0},${cc[1]|0},${cc[2]|0})`; g.fillRect(c[0],c[1],c[2],c[3]);"
          "  const fr=1-c01((T-a)/0.35); if(fr>0){ g.fillStyle=`rgba(255,240,210,${(0.55*fr).toFixed(3)})`; g.fillRect(c[0],c[1],c[2],c[3]); }"
          "  if(n>0.05) glow.push([c,cc,n,1-u]); }"
          # thermal bloom: hot cells glow, strongest while they are still arriving
          " g.save(); g.globalCompositeOperation='lighter'; for(const [c,cc,n,f] of glow){ const r=Math.max(c[2],c[3])*(0.9+2.2*f); const gr=g.createRadialGradient(c[0]+c[2]/2,c[1]+c[3]/2,0,c[0]+c[2]/2,c[1]+c[3]/2,r);"
          "  gr.addColorStop(0,`rgba(${cc[0]|0},${cc[1]|0},${cc[2]|0},${(0.18*n*(0.75+0.4*Math.sin(T*2.2+c[0]*0.013+c[1]*0.02))+0.35*f*n).toFixed(3)})`); gr.addColorStop(1,'rgba(0,0,0,0)'); g.fillStyle=gr; g.fillRect(c[0]+c[2]/2-r,c[1]+c[3]/2-r,2*r,2*r); } g.restore(); }"
          # hottest: pulse ring + leader + callout from the cue
          "const h=C[HOT]; const hx=h[0]+h[2]/2, hy=h[1]+h[3]/2; const k=T-TC;"
          "if(k>0){ const ph=(k%1.1)/1.1; ring.setAttribute('r',(Math.max(h[2],h[3])*0.72+Math.min(70,Math.max(24,h[2]*1.4))*eo(ph)).toFixed(1)); ring.setAttribute('opacity',(1-ph).toFixed(3));"
          " g.save(); g.strokeStyle='#fff'; g.lineWidth=3; g.globalAlpha=0.6+0.4*Math.sin(k*6); g.strokeRect(h[0]-2,h[1]-2,h[2]+4,h[3]+4); g.restore();"
          " const u=e5(k/0.4); ld.setAttribute('y2',lerp(hy,+ld.dataset.y,u).toFixed(1)); ld.setAttribute('x2',lerp(hx,+ld.dataset.x,u).toFixed(1)); co.style.opacity=eo((k-0.15)/0.3).toFixed(3); co.style.transform='translateY('+((1-eo((k-0.15)/0.3))*12).toFixed(1)+'px)'; }"
          "else { ring.setAttribute('opacity',0); ld.setAttribute('y2',hy); ld.setAttribute('x2',hx); co.style.opacity=0; }"
          "if(rc){ const ru=ei((T-Tf0-0.3)/(Tf1-Tf0+0.3)); if(rc.dataset.dir==='y') rc.setAttribute('height',(H*ru).toFixed(1)); else rc.setAttribute('width',(W*ru).toFixed(1)); }"
          "cvt.forEach(e=>{ const c=C[+e.dataset.i]; const a=Tf0+c[5]*(Tf1-Tf0-0.5); e.style.opacity=ss(a+0.2,a+0.6,T).toFixed(3); });"
          "pls.forEach(e=>{ e.style.opacity=ss(Tf1-0.3,Tf1+0.2,T).toFixed(3); });"
          "const hr=q('.hm-cam'); if(hr){ hr.style.transformOrigin=(BOX[0]+BOX[2]/2)+'px '+(BOX[1]+BOX[3]/2)+'px'; hr.style.transform='scale('+(1+0.035*ss(Tf0,DD,T)).toFixed(4)+')'; }"
          "};")
    _driver(X, s, t, d, js)
    X.sfx(t + Tf0, "whoosh_soft", 0.25, at="hit")
    X.sfx(t + cue, "pop", 0.4, at="hit")


FX = {"heat_map": heat_map, "blueprint_draw": blueprint_draw, "xray_scan": xray_scan, "spotlight_stage": spotlight_stage, "glass_number": glass_number, "emboss_foil": emboss_foil}
