"""fx7 photo · six treatments of a real photo or clip, done as real image operations on canvas at full resolution
(no blur-plus-gradient fakes): slit_time · spiral_engrave · cinemagraph · ascii_pass · divider_reveal · redact_lift.

slit_time       the picture cut into strips (seeded widths ±20%); each strip shows a different moment of the clip
                (strip i = frame t - i*k) or, for a still, a different offset; k decays to 0, the strips lock, and a
                fine line flashes along every seam for one frame
spiral_engrave  one continuous Archimedean spiral draws outward from the subject; its width follows the photo's
                darkness (capped below the pitch so turns never merge), so the portrait emerges like an engraving;
                on landing the paper warms and the photo shows through underneath at 15%
cinemagraph     a still where only one feathered region moves: a looping flow-map displacement along `dir`
                (2-6 px, fading to 0 toward the mask edge), or a clip region looped with a cross-fade seam
ascii_pass      the picture rendered as glyphs by brightness (ramp measured from the real font), cells shrink
                28 -> 10 px, then the real frame comes through a luminance-keyed dissolve
divider_reveal  a hand-dragged divider sweeps across before -> after (aligned pictures, or a computed treatment of
                the same photo: edges / gray), settling at each stop with a 4 px overshoot while a label pops
redact_lift     a document page whose lines get black marker bars (rough ends, uneven lengths); on the cue the bars
                over the key sentence peel up and away, a highlighter wipes it and the camera pushes in

Pictures are cover-fitted to the full frame with a focal point (`focus`), so faces are not cropped away. Clips work
wherever the spec says footage (slit_time, ascii_pass, cinemagraph `video`): the frames the canvas needs are cut once
at build time with ffmpeg (cropped exactly like the clip's object-fit: cover), the playing clip sits underneath and
takes over on the landing frame. Overlaid text sits on its own local scrim whose opacity is computed so the text
reads >= 4.5:1 over any photo. Every frame is a pure function of the time inside the beat (one proxy tween redraws
from the timeline time); pseudo-random values are seeded. Colours come from the style tokens.
"""
import hashlib
import importlib.util
import json
import math
import os
import pathlib
import re
import subprocess
import sys

if "h9fx__fx2" not in sys.modules:
    _s = importlib.util.spec_from_file_location("h9fx__fx2", pathlib.Path(__file__).with_name("_fx2.py"))
    sys.modules["h9fx__fx2"] = importlib.util.module_from_spec(_s)
    _s.loader.exec_module(sys.modules["h9fx__fx2"])
A = sys.modules["h9fx__fx2"]
K = A.K
from h9 import fit as FT

VIDEO_EXT = (".mp4", ".mov", ".webm", ".m4v")
FPS = 30

CSS = r"""
.p7-root { position:absolute; inset:0; overflow:hidden; }
.p7-root canvas.p7-cv { position:absolute; left:0; top:0; }
.p7-root .p7-pic { position:absolute; inset:0; overflow:hidden; }
.p7-root .p7-vw { position:absolute; inset:0; }
.p7-root .p7-vw video { position:absolute; left:0; top:0; width:100%; height:100%; }
.p7-root img.p7-im { position:absolute; left:0; top:0; width:8px; height:8px; opacity:0; pointer-events:none; }
.p7-root .p7-fl { position:absolute; left:0; top:0; opacity:0; white-space:nowrap; pointer-events:none; font-size:12px; }
.p7-root .p7-ov { position:absolute; display:flex; flex-direction:column; gap:14px; }
.p7-root .p7-chip { width:max-content; border-radius:16px; opacity:0; }
.p7-root .p7-ti { font-family:var(--f-display); font-weight:900; line-height:1.16; padding:.16em .42em .22em; }
.p7-root .sl { display:block; white-space:nowrap; }
.p7-root .p7-nb { padding:20px 36px 26px; }
.p7-root .p7-n { font-family:var(--f-num, var(--f-display)); font-weight:900; line-height:1; white-space:nowrap; font-variant-numeric:tabular-nums; letter-spacing:-.02em; }
.p7-root .p7-n .u { font-family:var(--f-display); font-weight:900; letter-spacing:0; margin-left:.14em; }
.p7-root .p7-lb { font-family:var(--f-body); font-weight:800; line-height:1.25; margin-top:12px; }
.p7-root .p7-t { position:absolute; font-family:var(--f-display); font-weight:900; line-height:1.16; white-space:nowrap; }
.p7-root .p7-l { position:absolute; font-family:var(--f-body); font-weight:800; line-height:1.25; white-space:nowrap; }
.p7-root .p7-nn { position:absolute; font-family:var(--f-num, var(--f-display)); font-weight:900; line-height:1; white-space:nowrap; font-variant-numeric:tabular-nums; letter-spacing:-.02em; }
.p7-root .p7-nn .u { font-family:var(--f-display); font-weight:900; letter-spacing:0; margin-left:.14em; }
"""


# ------------------------------------------------------------------------------------------------ small helpers
def _css(X, key=None, text=""):
    X.css("fx-p7", CSS)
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
        out.append(v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4)
    return 0.2126 * out[0] + 0.7152 * out[1] + 0.0722 * out[2]


def _contrast(a, b):
    la = _lum(a)
    lb = _lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def _rgba(c, a):
    r = _hex(c) or (0, 0, 0)
    return f"rgba({r[0]},{r[1]},{r[2]},{a:.2f})"


def _colour(F_, p, key, dflt):
    v = p.get(key)
    if v is None or v == "":
        return dflt
    if not _hex(v):
        _err(F_, f"`{key}` 写一个颜色，例如 \"#1a1a1a\"，现在是 {v!r}")
    return str(v)


def _style_bits(X, p):
    pal = A.pal(X, p)
    bg = pal.get("bg", "#111111")
    dark = _lum(bg) < 0.3
    return pal, bg, dark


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


def _split(text, w, max_px, min_px, lines=2, lh=1.18):
    """text with optional "|" line breaks → (px, [lines]); see fit.page_lines."""
    s = str(text or "").strip()
    if not s:
        return max_px, []
    px, out = FT.page_lines(s, w, max_px, min_px, lines, lh)
    return px, _ellipsize(out, w, px)


def _esc(s):
    return str(s).replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")


def _cue(X, p, t, dflt):
    v = p.get("at")
    if v is None:
        v = p.get("cue")
    return K.U.when(X, v, t, dflt)


def _seed(*parts):
    h = hashlib.md5("|".join(str(x) for x in parts).encode("utf-8")).hexdigest()
    return int(h[:8], 16)


def _rand(seed, n):
    out = []
    x = seed % 2147483647 or 1
    for _ in range(n):
        x = (x * 48271) % 2147483647
        out.append(x / 2147483647.0)
    return out


def _num_param(fx, p, key, dflt, lo, hi):
    v = A.number(fx, p, key, dflt)
    if v < lo or v > hi:
        _warn(f"{fx}: `{key}` = {v:g} is outside {lo:g}–{hi:g}; clamped")
        v = max(lo, min(hi, v))
    return v


def _bool(p, key, dflt):
    v = p.get(key)
    if v is None or v == "":
        return dflt
    if isinstance(v, str):
        return v.strip().lower() not in ("0", "false", "no", "off")
    return bool(v)


def _key(*parts):
    return hashlib.sha1("|".join(map(str, parts)).encode()).hexdigest()[:12]


def _path(X, F_, src, key):
    """absolute path of a picture / clip param ($H9_MEDIA and ~ expanded); a clear error when it is missing."""
    if isinstance(src, dict):
        src = src.get("src") or src.get("video") or src.get("image")
    if isinstance(src, (list, tuple)):
        src = src[0] if src else None
    if not src or not isinstance(src, str):
        _err(F_, f"`{key}` 写一个图片或视频的路径")
    s = src.strip()
    if s[:1] in ("$", "~"):
        s = os.path.expandvars(os.path.expanduser(s))
        if "$" in s:
            _err(F_, f"`{key}` 用了 $H9_MEDIA，但没有设置这个环境变量（素材库目录）：{src!r}")
    pth = pathlib.Path(s)
    if not pth.is_absolute():
        pth = pathlib.Path(X.src) / s
    if not pth.exists():
        _err(F_, f"`{key}` 找不到文件：{src!r}")
    return pth


def _is_vid(pth):
    return pth.suffix.lower() in VIDEO_EXT


def _probe(pth):
    """(w, h, duration) of a clip."""
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration",
                              "-of", "json", str(pth)], capture_output=True, text=True, encoding="utf-8", errors="replace", check=True).stdout
        j = json.loads(out)
        st = j["streams"][0]
        return int(st["width"]), int(st["height"]), float(j.get("format", {}).get("duration") or 0)
    except Exception as e:  # noqa: BLE001
        raise SystemExit(f"读不了视频 {pth}（{e}）")


def _img_size(pth):
    from PIL import Image
    with Image.open(pth) as im:
        return im.size


def _cover(sw, sh, W, H, fx, fy):
    s = max(W / sw, H / sh)
    dw, dh = sw * s, sh * s
    return s, (W - dw) * fx, (H - dh) * fy, dw, dh


def _focus(F_, p, dflt=(0.5, 0.4)):
    """`focus` → (fx, fy) in 0–1: {"x": .5, "y": .3}, [50, 30] (percent) or "50% 30%"."""
    f = p.get("focus")
    if f is None or f == "":
        return dflt
    try:
        if isinstance(f, dict):
            x, y = float(f.get("x", dflt[0])), float(f.get("y", dflt[1]))
        elif isinstance(f, (list, tuple)):
            x, y = float(f[0]), float(f[1])
        else:
            parts = str(f).replace("%", "").split()
            x, y = float(parts[0]), float(parts[1])
            x, y = x / 100, y / 100
    except Exception:  # noqa: BLE001
        _err(F_, "`focus` 写 {\"x\": 0.5, \"y\": 0.3}（照片上要保住的位置，0–1）")
    if x > 1 or y > 1:
        x, y = x / 100, y / 100
    return max(0.0, min(1.0, x)), max(0.0, min(1.0, y))


def _pt(F_, p, key, dflt=None):
    v = p.get(key)
    if v is None:
        return dflt
    try:
        if isinstance(v, dict):
            x, y = float(v["x"]), float(v["y"])
        else:
            x, y = float(v[0]), float(v[1])
    except Exception:  # noqa: BLE001
        _err(F_, f"`{key}` 写 {{\"x\": 0.5, \"y\": 0.3}}（照片上的位置，0–1）")
    if not (0 <= x <= 1 and 0 <= y <= 1):
        _err(F_, f"`{key}` 的 x、y 要在 0–1 之间（照片比例），现在是 {x}, {y}")
    return [x, y]


def _frames(X, pth, W, H, fx, fy, t0, n, cap):
    """n frames of a clip from t0 at FPS, cropped exactly like object-fit: cover + object-position fx fy, at the
    clip's own resolution (at most cap × the frame size). → ([urls], frame w, frame h)."""
    vw, vh, dur = _probe(pth)
    s, dx, dy, dw, dh = _cover(vw, vh, W, H, fx, fy)
    cw, ch = W / s, H / s
    cx, cy = -dx / s, -dy / s
    ow = min(cw, W * cap)
    oh = ow * ch / cw
    ow, oh = max(2, int(round(ow / 2)) * 2), max(2, int(round(oh / 2)) * 2)
    t0 = max(0.0, t0)
    k = _key(pth.resolve(), pth.stat().st_mtime, W, H, round(fx, 4), round(fy, 4), round(t0, 3), n, ow, FPS)
    d = pathlib.Path(X.out) / "assets" / "img" / f"p7_{k}"
    last = d / f"f{n:04d}.jpg"
    if not last.exists():
        d.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-i", str(pth), "-frames:v", str(n),
                        "-vf", f"fps={FPS},crop={cw:.2f}:{ch:.2f}:{cx:.2f}:{cy:.2f},scale={ow}:{oh}:flags=lanczos",
                        "-q:v", "3", str(d / "f%04d.jpg")], check=True)
    have = sorted(d.glob("f*.jpg"))
    if not have:
        raise SystemExit(f"没能从 {pth} 取出画面")
    urls = []
    for i in range(n):
        f = have[min(i, len(have) - 1)]
        urls.append(f"assets/img/{d.name}/{f.name}")
    return urls, ow, oh


def _video_still(X, pth, at):
    """a full-resolution still of a clip at `at` s (project url, w, h)."""
    vw, vh, dur = _probe(pth)
    at = max(0.0, min(at, max(0.0, dur - 0.1)))
    dst = pathlib.Path(X.out) / "assets" / "img" / f"p7s_{_key(pth.resolve(), at)}.jpg"
    if not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{at:.3f}", "-i", str(pth), "-frames:v", "1", "-q:v", "2", str(dst)], check=True)
    return f"assets/img/{dst.name}", vw, vh


def _vtag(X, pth, t, d, ms, fx, fy, extra=""):
    """a timed <video> (HyperFrames seeks it frame by frame), cover-fitted with the same focal point as the canvas."""
    url = X.asset(str(pth), "video")
    FT._TRACK[0] += 1
    n = FT._TRACK[0]
    return (f'<video id="p7v{n}" class="clip" src="{url}" muted playsinline data-start="{t:.3f}" data-duration="{d:.3f}" '
            f'data-track-index="{n}" data-media-start="{ms:.3f}" style="object-fit:cover; object-position:{fx * 100:.2f}% {fy * 100:.2f}%{extra}"></video>')


def _fonts_html(texts, mono=False):
    out = ""
    joined = _esc("".join(sorted(set("".join(str(t) for t in texts if t)))))[:400]
    fams = ["var(--f-display)", "var(--f-body)", "var(--f-num, var(--f-display))"]
    if mono:
        fams.append("var(--f-mono)")
    for fam in fams:
        out += f'<span class="p7-fl" aria-hidden="true" data-safe="ignore" style="font-family:{fam}; font-weight:900">{joined or "Aa"}</span>'
    return out


def _scrim(pal, dark):
    """(scrim colour, text colour, alpha): a dark scrim with white text on dark styles, the style's card colour with its
    ink on light ones; alpha is the smallest that keeps the text >= 4.6:1 over pure black AND pure white photo pixels."""
    if dark:
        scr, ink = "#0b0b0d", "#ffffff"
    else:
        scr = pal.get("card", "#fbfaf6")
        ink = pal.get("card-fg", pal.get("fg", "#111111"))
        if _contrast(scr, ink) < 7:
            scr, ink = "#f7f5ef", "#111111"
    a = 0.5
    while a < 0.97:
        over_b = _mix("#000000", scr, a)
        over_w = _mix("#ffffff", scr, a)
        if _contrast(ink, over_b) >= 4.6 and _contrast(ink, over_w) >= 4.6:
            break
        a += 0.02
    return scr, ink, round(max(a, 0.62), 2)


def _overlay(F_, p, P, pal, dark, place=None, value_key="value"):
    """the title chip and the number chip (value + unit + label) on local scrims → (html, has_title, has_number).
    9:16: bottom-left, ending at y 1340, x <= 960 (title >= 96 px, number >= 260 px, label >= 56 px).
    16:9: `place` bl / br / tl / tr (title >= 64, number >= 160, label >= 36)."""
    title = str(p.get("title") or "").strip()
    value = p.get(value_key)
    vtxt = "" if value is None or value == "" else str(value).strip()
    unit = str(p.get("unit") or "").strip()
    label = str(p.get("label") or "").strip()
    if FT.text_size(title) > 30:
        _err(F_, f"`title` 最多 30 个字，现在是 {FT.text_size(title)} 个（两个英文字母算一个）")
    if len(vtxt) > 8:
        _err(F_, f"`value` 最多 8 个字符（要放大到 260 px），现在是 {vtxt!r}")
    if FT.text_size(label) > 36:
        _err(F_, f"`label` 最多 36 个字，现在是 {FT.text_size(label)} 个（两个英文字母算一个）")
    if not (title or vtxt or label):
        return "", False, False
    scr, ink, al = _scrim(pal, dark)
    bgc = _rgba(scr, al)
    shadow = f"box-shadow:0 0 34px 10px {_rgba(scr, al * 0.55)}"
    if P:
        cw = 828
        tpx, tl = _split(title, cw, 110, 96, 2) if title else (0, [])
        nmax, nmin = 300, 260
        lpx, ll = _split(label, cw, 60, 56, 2, 1.25) if label else (0, [])
        pos = "left:60px; bottom:580px; align-items:flex-start"
    else:
        cw = 700
        tpx, tl = _split(title, cw, 84, 64, 2) if title else (0, [])
        nmax, nmin = 220, 160
        lpx, ll = _split(label, cw, 44, 36, 2, 1.25) if label else (0, [])
        pl = place or "bl"
        if pl not in ("bl", "br", "tl", "tr"):
            _err(F_, f"`place` 只能是 bl / br / tl / tr，现在是 {pl!r}")
        v = "bottom:160px" if pl[0] == "b" else "top:120px"             # above the subtitle
        h = "left:80px; align-items:flex-start" if pl[1] == "l" else "right:80px; align-items:flex-end"
        pos = f"{v}; {h}"
    html = f'<div class="p7-ov" style="{pos}">'
    if tl:
        html += (f'<div class="p7-chip p7-ti" style="font-size:{tpx:.0f}px; color:{ink}; background:{bgc}; {shadow}">'
                 + "".join(f'<span class="sl">{_esc(x)}</span>' for x in tl) + "</div>")
    if vtxt or ll:
        inner = ""
        if vtxt:
            npx = nmax
            upr = 0.32
            nw = FT.width(vtxt) * npx + (FT.width(unit) * npx * upr + npx * 0.05 if unit else 0)
            if nw > cw:
                npx = npx * cw / nw
            if npx < nmin:
                _warn(f"{F_}: value {vtxt!r}{unit} is long; key number drawn at {npx:.0f}px (< {nmin}px)")
            upx = max(64 if P else 40, npx * upr)
            inner += (f'<div class="p7-n" style="font-size:{npx:.0f}px">{_esc(vtxt)}'
                      + (f'<span class="u" style="font-size:{upx:.0f}px">{_esc(unit)}</span>' if unit else "") + "</div>")
        if ll:
            inner += (f'<div class="p7-lb" style="font-size:{lpx:.0f}px">' + "".join(f'<span class="sl">{_esc(x)}</span>' for x in ll) + "</div>")
        html += f'<div class="p7-chip p7-nb" style="color:{ink}; background:{bgc}; {shadow}">{inner}</div>'
    html += "</div>"
    return html, bool(tl), bool(vtxt or ll)


# the shared JS prelude: easing, seeded hash, cover-fit, canvas factory, overlay animation
PRE = (
    "const cl=(x,a,b)=>Math.max(a,Math.min(b,x)); const c01=x=>cl(x,0,1); const lerp=(a,b,u)=>a+(b-a)*u;"
    "const ss=(a,b,x)=>{const u=c01((x-a)/(b-a)); return u*u*(3-2*u);}; const eo=u=>1-Math.pow(1-c01(u),3); const e5=u=>1-Math.pow(1-c01(u),5);"
    "const ei=u=>{u=c01(u); return u<.5?4*u*u*u:1-Math.pow(-2*u+2,3)/2;};"
    "const hs=(i)=>{let x=Math.sin(i*127.1+311.7)*43758.5453; return x-Math.floor(x);};"
    "const CS=getComputedStyle(R); const FAM=(r)=>{const v=CS.getPropertyValue('--f-'+r).trim(); return v||CS.getPropertyValue('--f-display').trim()||'sans-serif';};"
    "const imok=(im)=>!!(im&&im.complete&&im.naturalWidth);"
    "const cover=(g,im,x,y,w,h,z,fx,fy)=>{ if(!imok(im)) return false; const iw=im.naturalWidth, ih=im.naturalHeight; const s=Math.max(w/iw,h/ih)*(z||1);"
    " const dw=iw*s, dh=ih*s; const dx=x+(w-dw)*(fx==null?0.5:fx), dy=y+(h-dh)*(fy==null?0.5:fy); g.drawImage(im,dx,dy,dw,dh); return [dx,dy,s]; };"
    "const mk=(w,h)=>{ const c=document.createElement('canvas'); c.width=Math.max(1,Math.round(w)); c.height=Math.max(1,Math.round(h)); return c; };"
    "const OT=q('.p7-ti'), ON=q('.p7-nb');"
    "const ovA=(T,ta,tb)=>{ if(OT){ const u=eo((T-ta)/0.45); OT.style.opacity=u.toFixed(3); OT.style.transform='translateY('+((1-u)*20).toFixed(1)+'px)'; }"
    " if(ON){ const u=eo((T-tb)/0.45); ON.style.opacity=u.toFixed(3); ON.style.transform='translateY('+((1-u)*26).toFixed(1)+'px)'; } };"
)


def _driver(X, s, t, d, js):
    code = ("(()=>{const R=document.querySelector(\"" + s + "\"); if(!R) return; const q=c=>R.querySelector(c); const qa=c=>Array.from(R.querySelectorAll(c));"
            + PRE + js +
            f"const V={{ph:0}}; try{{draw(0);}}catch(e){{}} tl.fromTo(V,{{ph:0}},{{ph:{d:.3f},duration:{d:.3f},ease:\"none\",immediateRender:false,onUpdate:()=>draw(V.ph)}},{t:.3f});}})();")
    X.tw(code)


def _cfg(C):
    return "const C=" + json.dumps(C, ensure_ascii=False) + ";"


CANVAS = "const cv=q('.p7-cv'); cv.width=C.W; cv.height=C.H; cv.style.width=C.W+'px'; cv.style.height=C.H+'px'; const g=cv.getContext('2d');"


# ================================================================================================ slit_time
def slit_time(X, cid, t, d, p):
    """狭缝时间 Slit time: the photo / clip cut into `strips` strips of seeded width (±20%, an analogue slit, not a
    grid). For a clip, strip i shows the frame from i·k frames earlier, so motion smears down the strips in order; for
    a still, strip i slides sin(i·phase + drift)·amp along its length. Over `dur` s, k (or amp) decays to 0 and lands
    on the cue: the strips lock and a fine line flashes along every seam for one frame. The clip then plays on clean
    (a still pushes in slowly). 9:16: horizontal strips stacked down the tall frame; 16:9: vertical strips."""
    F_ = "slit_time"
    P = X.portrait
    W, H = X.W, X.H
    pal, bg, dark = _style_bits(X, p)
    src = p.get("video") or p.get("image") or p.get("media")
    if not src:
        A.need(F_, t, p, ["video 或 image（一段视频或一张照片）"])
    pth = _path(X, F_, src, "video" if p.get("video") else "image")
    vid = _is_vid(pth)
    strips = int(round(_num_param(F_, p, "strips", 24, 6, 60)))
    dr = A.choice(F_, p, "dir", ("h", "v"), "h" if P else "v")
    fx, fy = _focus(F_, p)
    dur = _num_param(F_, p, "dur", 1.2, 0.4, 3.0)
    k0 = _num_param(F_, p, "k", 2, 0.5, 6)
    amp = _num_param(F_, p, "amp", 0.14, 0.02, 0.4)
    land = _cue(X, p, t, t + min(2.4, max(1.6, d * 0.4)))
    land = max(t + min(dur + 0.3, d * 0.5), min(land, t + d - 1.0))
    TC = land - t
    AX = W if dr == "v" else H
    rnd = _rand(_seed(F_, cid, pth.name), strips * 2)
    ws = [1 + 0.4 * (rnd[i] - 0.5) for i in range(strips)]
    tot = sum(ws)
    bnd = [0.0]
    for w_ in ws:
        bnd.append(bnd[-1] + w_ / tot * AX)
    bnd = [int(round(b)) for b in bnd]
    C = {"W": W, "H": H, "P": 1 if P else 0, "N": strips, "B": bnd, "DIR": dr, "TC": round(TC, 3), "DUR": round(dur, 3),
         "D": round(d, 3), "FX": fx, "FY": fy, "A": amp, "PH": 0.85, "SD": [round(x, 3) for x in rnd[strips:]],
         "K0": k0, "FPS": FPS, "VID": 1 if vid else 0, "FT0": 0}
    ov, has_t, has_n = _overlay(F_, p, P, pal, dark, p.get("place"))
    if vid:
        lag = (strips - 1) * k0 / FPS
        ft0 = -lag - 1.0 / FPS
        n = int(math.ceil((TC + 0.15 - ft0) * FPS)) + 1
        vw, vh, vdur = _probe(pth)
        start = float(p.get("start", 0) or 0)
        ms = max(start, lag + 0.05)
        if vdur and ms + d > vdur:
            _warn(f"{F_}: clip {pth.name} ({vdur:.1f}s) is shorter than start + smear lag + beat ({ms + d:.1f}s); its last frame holds")
            ms = max(0.0, min(ms, vdur - d))
        frames, fw, fh = _frames(X, pth, W, H, fx, fy, ms + ft0, n, 1.0 if P else 0.75)
        C["FT0"] = round(ft0, 4)
        media = (f'<div class="p7-vw">{_vtag(X, pth, t, d, ms, fx, fy)}</div>'
                 + "".join(f'<img class="p7-im fr" src="{u}" alt="">' for u in frames))
    else:
        url = X.asset(str(pth))
        media = f'<img class="p7-im ph" src="{url}" alt="">'
    body = f'<div class="f2-body p7-root st">{media}<canvas class="p7-cv"></canvas>{ov}{_fonts_html([p.get("title"), p.get("label"), p.get("value"), p.get("unit")])}</div>'
    _css(X)
    s, _k = A.stage(X, cid, t, d, p, body)
    C["TA"] = 0.25
    C["TB"] = round(TC + 0.04, 3)
    js = (_cfg(C) + CANVAS +
          "const ims=qa('.fr'), im=q('.ph'); const vert=(C.DIR==='v'); let EXT=null, M=0;"
          "const ext=()=>{ if(EXT) return EXT; if(!imok(im)) return null; M=Math.ceil(C.A*(vert?C.H:C.W)*1.1)+6;"
          " const ew=vert?C.W:C.W+2*M, eh=vert?C.H+2*M:C.H; EXT=mk(ew,eh); const x=EXT.getContext('2d');"
          " const iw=im.naturalWidth, ih=im.naturalHeight; const s=Math.max(C.W/iw,C.H/ih); const dw=iw*s, dh=ih*s;"
          " const dx=(C.W-dw)*C.FX+(vert?0:M), dy=(C.H-dh)*C.FY+(vert?M:0); x.drawImage(im,dx,dy,dw,dh);"
          # the picture beyond its own edge (only where the photo itself runs out) is a mirror of it
          " if(!vert){ if(dx>0){ x.save(); x.translate(2*dx,0); x.scale(-1,1); x.drawImage(im,dx,dy,dw,dh); x.restore(); } const r=dx+dw; if(r<ew){ x.save(); x.translate(2*r,0); x.scale(-1,1); x.drawImage(im,dx,dy,dw,dh); x.restore(); } }"
          " else { if(dy>0){ x.save(); x.translate(0,2*dy); x.scale(1,-1); x.drawImage(im,dx,dy,dw,dh); x.restore(); } const b=dy+dh; if(b<eh){ x.save(); x.translate(0,2*b); x.scale(1,-1); x.drawImage(im,dx,dy,dw,dh); x.restore(); } }"
          " return EXT; };"
          "const env=(T)=>{ const s0=C.TC-C.DUR; if(T<=s0) return 1; if(T>=C.TC) return 0; return 1-ei((T-s0)/C.DUR); };"
          "const seam=(col,a,w)=>{ g.fillStyle=col.replace('A',a.toFixed(3)); for(let i=1;i<C.N;i++){ const x=Math.round(C.B[i]); if(vert) g.fillRect(x-w/2,0,w,C.H); else g.fillRect(0,x-w/2,C.W,w); } };"
          "const draw=(T)=>{ g.setTransform(1,0,0,1,0,0); const e=env(T); const live=T<C.TC;"
          " if(C.VID&&!live){ g.clearRect(0,0,C.W,C.H); }"
          " else { g.fillStyle='#000'; g.fillRect(0,0,C.W,C.H); g.save();"
          "  if(!C.VID){ const z=1+0.035*c01(T/C.D); g.translate(C.W/2,C.H/2); g.scale(z,z); g.translate(-C.W/2,-C.H/2); }"
          "  for(let i=0;i<C.N;i++){ const a=C.B[i], len=C.B[i+1]-a+0.6;"
          "   if(C.VID){ const kk=C.K0*e; const j=cl(Math.round((T-i*kk/C.FPS-C.FT0)*C.FPS),0,ims.length-1); const fr=ims[j]; if(!imok(fr)) continue;"
          "    const sx=fr.naturalWidth/C.W, sy=fr.naturalHeight/C.H;"
          "    if(vert) g.drawImage(fr,a*sx,0,len*sx,fr.naturalHeight,a,0,len,C.H); else g.drawImage(fr,0,a*sy,fr.naturalWidth,len*sy,0,a,C.W,len); }"
          "   else { const E=ext(); if(!E) break; if(e<=0){ if(vert) g.drawImage(E,0,M,C.W,C.H,0,0,C.W,C.H); else g.drawImage(E,M,0,C.W,C.H,0,0,C.W,C.H); break; } const off=Math.sin(i*C.PH+T*2.1+C.SD[i]*0.9)*C.A*(vert?C.H:C.W)*e;"
          "    if(vert) g.drawImage(E,a,M-off,len,C.H,a,0,len,C.H); else g.drawImage(E,M-off,a,C.W,len,0,a,C.W,len); } }"
          "  if(e>0.01) seam('rgba(0,0,0,A)',0.3*e,2);"
          "  g.restore(); }"
          # the lock: one frame of fine bright line on every seam
          " if(T>=C.TC){ const f=Math.exp(-(T-C.TC)/0.03); if(f>0.03) seam('rgba(255,255,255,A)',0.92*f,2); }"
          " ovA(T,C.TA,C.TB); };")
    _driver(X, s, t, d, js)
    X.sfx(t + 0.1, "whoosh_soft", 0.25, at="hit")
    X.sfx(land, "shutter", 0.45, at="hit")


# ================================================================================================ spiral_engrave
def spiral_engrave(X, cid, t, d, p):
    """螺旋刻线 Spiral engrave: one continuous Archimedean spiral (pitch 4–6 px) draws outward from the subject over
    `dur` s at constant pen speed. Its width at every point = (1 − brightness) × pitch × 0.9, capped at 0.82 × pitch so
    neighbouring turns never touch — the photo emerges as an engraving. Computed per pixel (distance to the nearest
    turn, the turn's place along the spiral), so it is exact at full resolution and seek-safe. Landing: the paper
    takes a faint warm tint and the original photo fades in underneath at 15%. 9:16: a 4:5 plate across the full
    width running off the bottom edge, the title and number on the paper above; 16:9: a square plate on the left,
    caption on the right."""
    F_ = "spiral_engrave"
    P = X.portrait
    W, H = X.W, X.H
    pal, bg, dark = _style_bits(X, p)
    src = p.get("image") or p.get("media") or p.get("video")
    if not src:
        A.need(F_, t, p, ["image（一张照片，人像最好）"])
    pth = _path(X, F_, src, "image")
    if _is_vid(pth):
        url, iw, ih = _video_still(X, pth, float(p.get("start", 0) or 0))
    else:
        url = X.asset(str(pth))
        iw, ih = _img_size(pth)
    pitch = _num_param(F_, p, "pitch", 5, 3, 10)
    dur = _num_param(F_, p, "dur", 2.6, 1.2, 5.0)
    fx, fy = _focus(F_, p, (0.5, 0.3))
    paper = _colour(F_, p, "paper", pal.get("card", "#fbfaf6") if not dark else _mix(pal.get("bg", "#111"), "#ffffff", 0.04))
    ink = _colour(F_, p, "ink", pal.get("card-fg", pal.get("fg", "#111")) if not dark else pal.get("fg", "#f2f2f2"))
    if _contrast(ink, paper) < 4.5:
        _warn(f"{F_}: ink {ink} on paper {paper} is low contrast; using {_on(paper)}")
        ink = _on(paper)
    light_ink = _lum(ink) > _lum(paper)
    title = str(p.get("title") or "").strip()
    value = p.get("value")
    vtxt = "" if value is None or value == "" else str(value).strip()
    unit = str(p.get("unit") or "").strip()
    label = str(p.get("label") or "").strip()
    if len(vtxt) > 8:
        _err(F_, f"`value` 最多 8 个字符，现在是 {vtxt!r}")
    if FT.text_size(title) > 24:
        _err(F_, f"`title` 最多 24 个字，现在是 {FT.text_size(title)} 个（两个英文字母算一个）")
    muted = _mix(ink, paper, 0.25)
    html = ""
    if P:
        ty = 262
        tpx, tl = _split(title, 900, 110, 96, 1) if title else (0, [])
        if tl:
            html += f'<div class="p7-t se-ti" style="left:60px; top:{ty}px; font-size:{tpx:.0f}px; color:{ink}">{_esc(tl[0])}</div>'
        ny = ty + tpx * 1.22 if tl else 262
        npx = 250
        upx = 0
        nw = 0
        if vtxt:
            nw = FT.width(vtxt) * npx + (FT.width(unit) * npx * 0.34 + npx * 0.05 if unit else 0)
            if nw > 900:
                npx = max(200, npx * 900 / nw)
                nw = FT.width(vtxt) * npx + (FT.width(unit) * npx * 0.34 + npx * 0.05 if unit else 0)
            upx = max(64, npx * 0.34)
            html += (f'<div class="p7-nn se-n" style="left:56px; top:{ny:.0f}px; font-size:{npx:.0f}px; color:{ink}">{_esc(vtxt)}'
                     + (f'<span class="u" style="font-size:{upx:.0f}px">{_esc(unit)}</span>' if unit else "") + "</div>")
        py0 = (ny + npx + 34) if vtxt else (ny + 20)
        if label:
            lx = 60 + nw + 44
            lw = 1020 - lx
            if vtxt and lw >= 300:
                lpx, ll = _split(label, lw, 60, 56, 3, 1.25)
                lh = lpx * 1.25 * len(ll)
                ltop = ny + npx * 0.94 - lh
                html += (f'<div class="p7-l se-lb" style="left:{lx:.0f}px; top:{ltop:.0f}px; font-size:{lpx:.0f}px; color:{muted}">'
                         + "".join(f'<span class="sl" style="display:block">{_esc(x)}</span>' for x in ll) + "</div>")
            else:
                lpx, ll = _split(label, 900, 60, 56, 2, 1.25)
                ltop = py0 - 14
                html += (f'<div class="p7-l se-lb" style="left:60px; top:{ltop:.0f}px; font-size:{lpx:.0f}px; color:{muted}">'
                         + "".join(f'<span class="sl" style="display:block">{_esc(x)}</span>' for x in ll) + "</div>")
                py0 = ltop + lpx * 1.25 * len(ll) + 30
        py0 = max(560, min(py0, 820))
        PX, PY, PW, PH = 0, int(py0), W, int(round(W * 1.25))
    else:
        PX, PY, PW, PH = 0, 0, 1080, 1080
        cx0, cw = 1160, 680
        y = 230
        if title:
            tpx, tl = _split(title, cw, 84, 64, 2)
            html += (f'<div class="p7-t se-ti" style="left:{cx0}px; top:{y}px; font-size:{tpx:.0f}px; color:{ink}">'
                     + "".join(f'<span class="sl">{_esc(x)}</span>' for x in tl) + "</div>")
            y += tpx * 1.18 * len(tl) + 24
        if vtxt:
            npx = 220
            nw = FT.width(vtxt) * npx + (FT.width(unit) * npx * 0.34 + npx * 0.05 if unit else 0)
            if nw > cw:
                npx = max(150, npx * cw / nw)
            upx = max(44, npx * 0.34)
            html += (f'<div class="p7-nn se-n" style="left:{cx0 - 4}px; top:{y:.0f}px; font-size:{npx:.0f}px; color:{ink}">{_esc(vtxt)}'
                     + (f'<span class="u" style="font-size:{upx:.0f}px">{_esc(unit)}</span>' if unit else "") + "</div>")
            y += npx + 18
        if label:
            lpx, ll = _split(label, cw, 44, 36, 3, 1.25)
            html += (f'<div class="p7-l se-lb" style="left:{cx0}px; top:{y:.0f}px; font-size:{lpx:.0f}px; color:{muted}">'
                     + "".join(f'<span class="sl" style="display:block">{_esc(x)}</span>' for x in ll) + "</div>")
    # the spiral starts on the subject (centre param, default the focal point), in plate pixels
    cen = _pt(F_, p, "center", None) or [fx, fy]
    s_, dx_, dy_, dw_, dh_ = _cover(iw, ih, PW, PH, fx, fy)
    ccx = max(PW * 0.15, min(PW * 0.85, dx_ + cen[0] * dw_))
    ccy = max(PH * 0.12, min(PH * 0.88, dy_ + cen[1] * dh_))
    rmax = max(math.hypot(ccx - a, ccy - b) for a in (0, PW) for b in (0, min(PH, H - PY)))
    land = _cue(X, p, t, t + min(0.25 + dur, d - 1.4))
    land = max(t + 1.2, min(land, t + d - 0.9))
    TC = land - t
    T0 = 0.3 if TC - dur > 0.3 else max(0.05, TC - dur)     # a late cue stretches the draw instead of holding still
    tint = _mix(paper, "#d9c49b", 0.22) if not dark else _mix(paper, pal.get("accent", "#e2321f"), 0.06)
    C = {"W": W, "H": H, "P": 1 if P else 0, "PX": PX, "PY": PY, "PW": PW, "PH": PH, "CX": round(ccx, 1), "CY": round(ccy, 1),
         "PI": pitch, "CAP": 0.82, "THM": round(2 * math.pi * (rmax / pitch + 1.5), 2), "U0": 0.035, "T0": round(T0, 3),
         "TC": round(TC, 3), "D": round(d, 3), "FX": fx, "FY": fy, "PAPER": paper, "INK": ink, "INKRGB": list(_hex(ink)),
         "TINT": tint, "LIGHT": 1 if light_ink else 0, "DARK": 1 if dark else 0}
    body = (f'<div class="f2-body p7-root se"><img class="p7-im ph" src="{url}" alt=""><canvas class="p7-cv"></canvas>{html}'
            f'{_fonts_html([title, label, vtxt, unit])}</div>')
    _css(X)
    s, _k = A.stage(X, cid, t, d, p, body)
    js = (_cfg(C) + CANVAS +
          "const im=q('.ph'); const ti=q('.se-ti'), nn=q('.se-n'), lb=q('.se-lb');"
          "const pc=mk(C.PW,C.PH), pg=pc.getContext('2d'); let ID=null, S=null, AL=null, ready=false;"
          # the paper: flat colour, seeded fibres, a soft fall-off; drawn once
          "const PA=mk(C.W,C.H); (()=>{ const x=PA.getContext('2d'); x.fillStyle=C.PAPER; x.fillRect(0,0,C.W,C.H); x.strokeStyle=C.INK; x.lineWidth=1;"
          " for(let i=0;i<1600;i++){ const px=hs(i*3.1)*C.W, py=hs(i*7.7+1)*C.H, a=hs(i*1.3+2)*6.283, l=6+hs(i*5.9+3)*22; x.globalAlpha=0.018+0.03*hs(i*2.2+4);"
          "  x.beginPath(); x.moveTo(px,py); x.quadraticCurveTo(px+Math.cos(a+0.6)*l*0.5,py+Math.sin(a+0.6)*l*0.5,px+Math.cos(a)*l,py+Math.sin(a)*l); x.stroke(); }"
          " x.globalAlpha=1; const vg=x.createRadialGradient(C.W/2,C.H/2,Math.min(C.W,C.H)*0.3,C.W/2,C.H/2,Math.max(C.W,C.H)*0.75); vg.addColorStop(0,'rgba(0,0,0,0)'); vg.addColorStop(1,C.DARK?'rgba(0,0,0,0.25)':'rgba(60,40,10,0.07)'); x.fillStyle=vg; x.fillRect(0,0,C.W,C.H); })();"
          # per pixel: distance to the nearest turn → ink coverage from the photo's (levelled, softened) brightness
          "const prep=()=>{ if(ready) return true; if(!imok(im)) return false; const w=C.PW, h=C.PH, n=w*h;"
          " const lc=mk(w,h), lg=lc.getContext('2d',{willReadFrequently:true}); lg.filter='blur('+(C.PI*0.4).toFixed(2)+'px)'; cover(lg,im,0,0,w,h,1,C.FX,C.FY); lg.filter='none';"
          " const dd=lg.getImageData(0,0,w,h).data; const L=new Float32Array(n); const hg=new Uint32Array(256);"
          " for(let i=0,j=0;i<n;i++,j+=4){ const l=0.2126*dd[j]+0.7152*dd[j+1]+0.0722*dd[j+2]; L[i]=l; hg[l|0]++; }"
          " let acc=0, lo=0, hi=255; for(let k=0;k<256;k++){ acc+=hg[k]; if(acc<n*0.015) lo=k; if(acc<n*0.985) hi=k; } if(hi-lo<20){ lo=0; hi=255; }"
          " S=new Float32Array(n); AL=new Uint8ClampedArray(n); const p=C.PI, TW=2*Math.PI, inv=1/(hi-lo);"
          " for(let y=0;y<h;y++){ const dy=y+0.5-C.CY; for(let x=0;x<w;x++){ const i=y*w+x; const dx=x+0.5-C.CX; const r=Math.sqrt(dx*dx+dy*dy); let th=Math.atan2(dy,dx); if(th<0) th+=TW;"
          "  const u=r/p-th/TW; const n0=Math.round(u); const tt=n0+th/TW; if(tt<0){ S[i]=1e9; continue; } const dist=Math.abs(u-n0)*p;"
          "  let lv=(L[i]-lo)*inv; lv=lv<0?0:(lv>1?1:lv); let dens=C.LIGHT?lv:1-lv; dens=Math.pow(dens,0.92);"
          "  const wd=Math.max(0.1*p,Math.min(C.CAP*p,dens*p*0.9)); const a=wd*0.5-dist+0.5; AL[i]=a<=0?0:(a>=1?255:a*255); S[i]=tt*TW; } }"
          " ID=pg.createImageData(w,h); const od=ID.data; for(let j=0;j<od.length;j+=4){ od[j]=C.INKRGB[0]; od[j+1]=C.INKRGB[1]; od[j+2]=C.INKRGB[2]; od[j+3]=0; } ready=true; return true; };"
          "const draw=(T)=>{ g.setTransform(1,0,0,1,0,0); g.drawImage(PA,0,0); const ok=prep();"
          " const v=c01((T-C.T0)/(C.TC-C.T0)); const f=lerp(v,ei(v),0.35); const TH=lerp(Math.sqrt(C.U0),1,f)*C.THM; const land=c01((T-C.TC)/0.6); const z=1+0.025*ss(C.TC,C.D+0.5,T);"
          " g.save(); g.beginPath(); g.rect(C.PX,C.PY,C.PW,C.PH); g.clip(); const ox=C.PX+C.CX, oy=C.PY+C.CY; g.translate(ox,oy); g.scale(z,z); g.translate(-ox,-oy);"
          " if(land>0){ g.globalAlpha=0.6*land; g.fillStyle=C.TINT; g.fillRect(C.PX,C.PY,C.PW,C.PH); g.globalAlpha=1; }"
          " if(ok){ g.globalAlpha=lerp(0.05,0.15,land); cover(g,im,C.PX,C.PY,C.PW,C.PH,1,C.FX,C.FY); g.globalAlpha=1;"
          "  const od=ID.data; for(let i=0,j=3;i<S.length;i++,j+=4){ od[j]=S[i]<=TH?AL[i]:0; } pg.putImageData(ID,0,0); g.drawImage(pc,C.PX,C.PY);"
          "  if(T<C.TC){ const r=C.PI*TH/(2*Math.PI); const x=ox+r*Math.cos(TH), y=oy+r*Math.sin(TH); g.fillStyle=C.INK; g.beginPath(); g.arc(x,y,C.PI*0.75,0,6.2832); g.fill(); } }"
          " g.restore(); g.fillStyle=C.INK; g.globalAlpha=0.55; if(C.P) g.fillRect(0,C.PY-1,C.W,2); else g.fillRect(C.PW,0,2,C.H); g.globalAlpha=1;"
          " if(ti){ const a=eo((T-0.1)/0.45); ti.style.opacity=a.toFixed(3); ti.style.transform='translateY('+((1-a)*18).toFixed(1)+'px)'; }"
          " if(nn){ const a=eo((T-C.TC)/0.45); nn.style.opacity=a.toFixed(3); nn.style.transform='translateY('+((1-a)*26).toFixed(1)+'px)'; }"
          " if(lb){ const a=eo((T-C.TC-0.12)/0.45); lb.style.opacity=a.toFixed(3); lb.style.transform='translateY('+((1-a)*18).toFixed(1)+'px)'; } };")
    _driver(X, s, t, d, js)
    X.sfx(t + T0, "brush", 0.3, at="hit")
    X.sfx(land, "tap_2", 0.45, at="hit")


def _on(c):
    return "#111111" if _lum(c) > 0.35 else "#ffffff"


# ================================================================================================ cinemagraph
def _mask_png(X, F_, p, W, H, iw, ih, fx, fy, feather, P):
    """the moving region as a W×H greyscale PNG in frame pixels, feathered; → (project url, bbox)."""
    from PIL import Image, ImageDraw, ImageFilter
    m = p.get("mask")
    if m is None or m == "":
        m = "lower"
    s, dx, dy, dw, dh = _cover(iw, ih, W, H, fx, fy)
    img = Image.new("L", (W, H), 0)
    if isinstance(m, str) and m in ("lower", "upper", "full", "middle"):
        y0, y1 = {"lower": (0.52, 1.0), "upper": (0.0, 0.48), "full": (0.0, 1.0), "middle": (0.3, 0.75)}[m]
        rect = (0, y0 * H, W, y1 * H)
    elif isinstance(m, dict):
        try:
            x, y, w, h = float(m["x"]), float(m["y"]), float(m["w"]), float(m["h"])
        except Exception:  # noqa: BLE001
            _err(F_, "`mask` 写 {\"x\":0,\"y\":0.5,\"w\":1,\"h\":0.5}（照片比例的矩形），或 lower / upper / middle / full，或一张黑白 PNG")
        rect = (dx + x * dw, dy + y * dh, dx + (x + w) * dw, dy + (y + h) * dh)
    elif isinstance(m, str):
        mp = _path(X, F_, m, "mask")
        with Image.open(mp) as mi:
            mi = mi.convert("L").resize((max(1, int(round(dw))), max(1, int(round(dh)))), Image.LANCZOS)
            img.paste(mi, (int(round(dx)), int(round(dy))))
        rect = None
    else:
        _err(F_, "`mask` 写 lower / upper / middle / full、照片比例的矩形，或一张黑白 PNG")
    if rect is not None:
        x0, y0, x1, y1 = rect
        e = feather * 0.5
        # sides that touch the frame edge stay fully on to the edge
        x0 = -3 * feather if x0 <= 1 else x0 + e
        y0 = -3 * feather if y0 <= 1 else y0 + e
        x1 = W + 3 * feather if x1 >= W - 1 else x1 - e
        y1 = H + 3 * feather if y1 >= H - 1 else y1 - e
        if x1 - x0 < 20 or y1 - y0 < 20:
            _err(F_, "`mask` 太小（至少要几十像素宽高）")
        ImageDraw.Draw(img).rectangle([x0, y0, x1, y1], fill=255)
    img = img.filter(ImageFilter.GaussianBlur(feather / 2.4))
    bb = img.point(lambda v: 255 if v > 2 else 0).getbbox() or (0, 0, W, H)
    key = _key(json.dumps(m, sort_keys=True, default=str), W, H, iw, ih, fx, fy, feather)
    dst = pathlib.Path(X.out) / "assets" / "img" / f"p7m_{key}.png"
    dst.parent.mkdir(parents=True, exist_ok=True)
    img.save(dst)
    return f"assets/img/{dst.name}", bb


DIRS = {"up": -90, "down": 90, "left": 180, "right": 0}


def cinemagraph(X, cid, t, d, p):
    """动态照片 Cinemagraph: a still photo where only one region moves — steam, smoke, water, a flag — and everything
    else is frozen. Inside a feathered mask (20–40 px) the picture flows along `dir`: a looping two-phase flow-map
    displacement (2–6 px, per-pixel phase from a seeded noise field, a faint perpendicular shimmer), its magnitude
    fading to 0 toward the mask edge so the frozen / moving boundary is invisible. With `video`, the still is that
    clip's frame and the region plays the clip itself, looped with a cross-fade at the seam. No landing: a quiet hold
    under narration (a very slow push keeps the frame alive). 9:16: the mask defaults to the lower half."""
    F_ = "cinemagraph"
    P = X.portrait
    W, H = X.W, X.H
    pal, bg, dark = _style_bits(X, p)
    isrc = p.get("image") or p.get("media")
    vsrc = p.get("video")
    if not isrc and not vsrc:
        A.need(F_, t, p, ["image（一张照片）或 video（一段视频：静帧取它的第一帧，动的区域播它）"])
    fx, fy = _focus(F_, p)
    vpth = _path(X, F_, vsrc, "video") if vsrc else None
    if vpth is not None and not _is_vid(vpth):
        _err(F_, f"`video` 要是视频文件（mp4 / mov / webm），现在是 {vsrc!r}")
    start = float(p.get("start", 0) or 0)
    if isrc:
        ipth = _path(X, F_, isrc, "image")
        if _is_vid(ipth):
            if vpth is None:
                vpth = ipth
            url, iw, ih = _video_still(X, ipth, start)
        else:
            url = X.asset(str(ipth))
            iw, ih = _img_size(ipth)
    else:
        url, iw, ih = _video_still(X, vpth, start)
    feather = _num_param(F_, p, "feather", 32, 8, 90)
    strength = _num_param(F_, p, "strength", 4, 1, 10)
    speed = _num_param(F_, p, "speed", 0.55, 0.1, 2.0)
    push = _num_param(F_, p, "push", 0.015, 0.0, 0.08)
    dv = p.get("dir", "up")
    if isinstance(dv, str) and dv in DIRS:
        ang = DIRS[dv]
    else:
        try:
            ang = float(dv)
        except Exception:  # noqa: BLE001
            _err(F_, f"`dir` 写 up / down / left / right 或角度（0 = 向右，90 = 向下），现在是 {dv!r}")
    murl, bb = _mask_png(X, F_, p, W, H, iw, ih, fx, fy, feather, P)
    ov, has_t, has_n = _overlay(F_, p, P, pal, dark, p.get("place") or ("tl" if not P else None))
    vids = ""
    if vpth is not None:
        vw, vh, vdur = _probe(vpth)
        seg = min(float(p.get("loop", 0) or 0) or 99.0, max(0.6, vdur - start - 0.05))
        xf = min(0.5, seg * 0.3)
        mstyle = (f"-webkit-mask-image:url({murl}); mask-image:url({murl}); -webkit-mask-size:100% 100%; mask-size:100% 100%; "
                  "-webkit-mask-repeat:no-repeat; mask-repeat:no-repeat;")
        parts = ""
        k = 0
        tt = 0.0
        while tt < d - 0.01 and k < 40:
            sd = min(seg, d - tt)
            parts += f'<div class="p7-vw cg-seg" data-k="{k}" style="opacity:{1 if k == 0 else 0}">{_vtag(X, vpth, t + tt, sd, start, fx, fy)}</div>'
            k += 1
            tt += seg - xf
        vids = f'<div class="p7-vw cg-mv" style="{mstyle}">{parts}</div>'
        segs = {"SEG": round(seg, 3), "XF": round(xf, 3), "NV": k}
    else:
        segs = {"SEG": 0, "XF": 0, "NV": 0}
    C = {"W": W, "H": H, "P": 1 if P else 0, "FX": fx, "FY": fy, "STR": strength, "SP": speed, "ANG": ang, "PUSH": push,
         "D": round(d, 3), "BB": list(bb), "VID": 1 if vpth is not None else 0, "TA": 0.3, "TB": 0.75, "SEED": _seed(F_, cid) % 997}
    C.update(segs)
    body = (f'<div class="f2-body p7-root cg"><img class="p7-im ph" src="{url}" alt=""><img class="p7-im mk" src="{murl}" alt="">'
            f'<div class="p7-pic"><canvas class="p7-cv"></canvas>{vids}</div>{ov}{_fonts_html([p.get("title"), p.get("label"), p.get("value")])}</div>')
    _css(X)
    s, _k = A.stage(X, cid, t, d, p, body)
    js = (_cfg(C) + CANVAS +
          "const im=q('.ph'), mki=q('.mk'), pic=q('.p7-pic'), sg_=qa('.cg-seg'); let SRC=null, OUT=null, MA=null, NZ=null, ready=false, still=false;"
          "const ux=Math.cos(C.ANG*Math.PI/180), uy=Math.sin(C.ANG*Math.PI/180), vx=-uy, vy=ux;"
          "const prep=()=>{ if(ready) return true; if(!imok(im)||!imok(mki)) return false; const sc=mk(C.W,C.H), sx=sc.getContext('2d',{willReadFrequently:true});"
          " sx.fillStyle='#000'; sx.fillRect(0,0,C.W,C.H); cover(sx,im,0,0,C.W,C.H,1,C.FX,C.FY); SRC=sx.getImageData(0,0,C.W,C.H); OUT=g.createImageData(C.W,C.H); OUT.data.set(SRC.data);"
          " const mc=mk(C.W,C.H), mx=mc.getContext('2d',{willReadFrequently:true}); mx.drawImage(mki,0,0,C.W,C.H); const md=mx.getImageData(0,0,C.W,C.H).data;"
          " const [x0,y0,x1,y1]=C.BB; const bw=x1-x0, bh=y1-y0; MA=new Float32Array(bw*bh); NZ=new Float32Array(bw*bh); const sd=C.SEED;"
          " for(let y=0;y<bh;y++){ for(let x=0;x<bw;x++){ const i=y*bw+x, X_=x+x0, Y_=y+y0; MA[i]=md[(Y_*C.W+X_)*4]/255;"
          "  NZ[i]=0.5+0.25*Math.sin(X_*0.0131+sd+Math.sin(Y_*0.0093+sd*0.7)*2.3)+0.25*Math.sin(Y_*0.0177-sd*1.3+Math.sin(X_*0.0071)*1.9); } }"
          " ready=true; return true; };"
          "const draw=(T)=>{ const z=1+C.PUSH*ss(0,C.D,T); if(pic){ pic.style.transformOrigin='50% 45%'; pic.style.transform='scale('+z.toFixed(5)+')'; }"
          " if(sg_.length){ for(const e of sg_){ const k=+e.dataset.k; const st=k*(C.SEG-C.XF); const a=k===0?1:c01((T-st)/C.XF); e.style.opacity=a.toFixed(3); } }"
          " if(!prep()){ g.fillStyle='#000'; g.fillRect(0,0,C.W,C.H); ovA(T,C.TA,C.TB); return; }"
          " if(C.VID){ if(!still){ g.putImageData(SRC,0,0); still=true; } ovA(T,C.TA,C.TB); return; }"
          " const s=SRC.data, o=OUT.data; const [x0,y0,x1,y1]=C.BB; const bw=x1-x0, bh=y1-y0; const W_=C.W, H_=C.H; const Lm=C.STR*2.2, Sh=C.STR*0.35;"
          " const smp=(sx,sy,oi,w)=>{ if(sx<0) sx=0; else if(sx>W_-1.001) sx=W_-1.001; if(sy<0) sy=0; else if(sy>H_-1.001) sy=H_-1.001; const xi=sx|0, yi=sy|0, fx=sx-xi, fy=sy-yi;"
          "  const a=(yi*W_+xi)*4, b=a+4, c=a+W_*4, dd=c+4; for(let ch=0;ch<3;ch++){ const v=(s[a+ch]*(1-fx)+s[b+ch]*fx)*(1-fy)+(s[c+ch]*(1-fx)+s[dd+ch]*fx)*fy; o[oi+ch]+=v*w; } };"
          " for(let y=0;y<bh;y++){ const Y_=y+y0; for(let x=0;x<bw;x++){ const i=y*bw+x; const m=MA[i]; if(m<0.004) continue; const X_=x+x0; const oi=(Y_*W_+X_)*4;"
          "  const nz=NZ[i]; let f1=T*C.SP+nz*1.7; f1-=Math.floor(f1); let f2=f1+0.5; f2-=Math.floor(f2); const w2=Math.abs(1-2*f1), w1=1-w2;"
          "  const L=Lm*m*(0.6+0.8*nz); const d1=(f1-0.5)*L, d2=(f2-0.5)*L; const sh=Sh*m*Math.sin((X_*ux+Y_*uy)*0.045-T*2.6+nz*6.283);"
          "  o[oi]=0; o[oi+1]=0; o[oi+2]=0; smp(X_-ux*d1+vx*sh,Y_-uy*d1+vy*sh,oi,w1); smp(X_-ux*d2+vx*sh,Y_-uy*d2+vy*sh,oi,w2); } }"
          " g.putImageData(OUT,0,0); ovA(T,C.TA,C.TB); };")
    _driver(X, s, t, d, js)
    X.sfx(t + 0.2, "whoosh_soft", 0.15, at="hit")


# ================================================================================================ ascii_pass
RAMPS = {
    "classic": " .'`^\",:;Il!i~+_-?][}{1)(|/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$",
    "digits": " .,:;-17423580969",
}


def ascii_pass(X, cid, t, d, p):
    """字符画 ASCII pass: the photo or clip rendered live as glyphs by brightness. Each cell samples the picture
    (cover-fitted, cell aspect corrected) and picks one of 12–16 glyphs whose ink coverage was measured from the real
    font, so the ramp is truly ordered; a clip is sampled per frame. Cells shrink 28 → 10 px in visible steps over
    0.8 s; the glyphs are coloured by the source and dimmed in the shadows on a near-black ground. Then the real frame
    comes through a luminance-keyed dissolve (bright areas first) and lands clean on the cue."""
    F_ = "ascii_pass"
    P = X.portrait
    W, H = X.W, X.H
    pal, bg, dark = _style_bits(X, p)
    src = p.get("video") or p.get("image") or p.get("media")
    if not src:
        A.need(F_, t, p, ["video 或 image（一段视频或一张照片）"])
    pth = _path(X, F_, src, "video" if p.get("video") else "image")
    vid = _is_vid(pth)
    ramp = A.choice(F_, p, "ramp", ("classic", "blocks", "digits"), "classic")
    cend = _num_param(F_, p, "cell", 10 if P else 8, 10 if P else 6, 24)
    resolve = _bool(p, "resolve", True)
    color = A.choice(F_, p, "color", ("source", "mono"), "source")
    fx, fy = _focus(F_, p)
    land = _cue(X, p, t, t + min(3.2, max(2.2, d * 0.5)))
    land = max(t + 1.7, min(land, t + d - 1.0))
    TC = land - t if resolve else d + 5
    steps = []
    c = 28.0
    n_st = 6
    for i in range(n_st):
        steps.append(int(round(28 * (cend / 28) ** (i / (n_st - 1)))))
    ov, has_t, has_n = _overlay(F_, p, P, pal, dark, p.get("place"))
    C = {"W": W, "H": H, "P": 1 if P else 0, "FX": fx, "FY": fy, "ST": steps, "TC": round(TC, 3), "RD": 0.75, "RES": 1 if resolve else 0,
         "D": round(d, 3), "RAMP": ramp, "CH": RAMPS.get(ramp, ""), "COL": color, "VID": 1 if vid else 0, "FPS": FPS,
         "TA": 0.2, "TB": round(min(TC, d - 0.6) + 0.05, 3)}
    if color == "mono":
        C["GR"] = bg
        C["INK"] = pal.get("fg", "#eeeeee")
        C["INV"] = 0 if dark else 1
    else:
        C["GR"] = _mix("#09090a", bg, 0.06)
        C["INK"] = "#ffffff"
        C["INV"] = 0
    if vid:
        n = int(math.ceil(min(TC + 0.1, d) * FPS)) + 1
        start = float(p.get("start", 0) or 0)
        vw, vh, vdur = _probe(pth)
        if vdur and start + d > vdur:
            _warn(f"{F_}: clip {pth.name} ({vdur:.1f}s) is shorter than start + beat; its last frame holds")
        frames, fw, fh = _frames(X, pth, W, H, fx, fy, start, n, 0.25)
        media = (f'<div class="p7-vw">{_vtag(X, pth, t, d, start, fx, fy)}</div>'
                 + "".join(f'<img class="p7-im fr" src="{u}" alt="">' for u in frames))
    else:
        url = X.asset(str(pth))
        media = f'<img class="p7-im ph" src="{url}" alt="">'
    body = (f'<div class="f2-body p7-root ap">{media}<canvas class="p7-cv"></canvas>{ov}'
            f'{_fonts_html([p.get("title"), p.get("label"), p.get("value"), C["CH"]], mono=True)}</div>')
    _css(X)
    s, _k = A.stage(X, cid, t, d, p, body)
    js = (_cfg(C) + CANVAS +
          "const ims=qa('.fr'), im=q('.ph'); const AC=mk(C.W,C.H), ag=AC.getContext('2d'); const SM=mk(8,8), sm=SM.getContext('2d',{willReadFrequently:true});"
          "const KM=mk(8,8), km=KM.getContext('2d'); let QS=null; let RAMP=null, rk='';"
          # the ramp: glyph ink coverage measured from the real font, sorted, 14 picked evenly by coverage
          "const font=(px)=>'700 '+px+'px '+FAM('mono');"
          "const ramp=()=>{ if(C.RAMP==='blocks') return null; const k=font(40)+'|'+(document.fonts?document.fonts.check(font(40),'M'):1); if(k===rk&&RAMP) return RAMP; rk=k;"
          " const c=mk(40,56), x=c.getContext('2d',{willReadFrequently:true}); x.font=font(40); x.textBaseline='middle'; x.textAlign='center'; const sc=[];"
          " for(const ch of Array.from(new Set(C.CH.split('')))){ x.clearRect(0,0,40,56); x.fillStyle='#000'; x.fillText(ch,20,28); const d=x.getImageData(0,0,40,56).data; let s=0; for(let j=3;j<d.length;j+=4) s+=d[j]; sc.push([s,ch]); }"
          " sc.sort((a,b)=>a[0]-b[0]); const mx=sc[sc.length-1][0]||1; const out=[]; const N=14; for(let i=0;i<N;i++){ const want=mx*Math.pow(i/(N-1),1.15); let best=sc[0]; for(const e of sc){ if(Math.abs(e[0]-want)<Math.abs(best[0]-want)) best=e; } if(!out.length||out[out.length-1]!==best[1]) out.push(best[1]); }"
          " RAMP=out; return RAMP; };"
          "const ZM=(T)=>1+0.07*c01(T/C.D); const qsrc=(T)=>{ if(C.VID) return null; if(!imok(im)) return null; if(!QS) QS=mk(C.W/4,C.H/4); const x=QS.getContext('2d'); x.setTransform(1,0,0,1,0,0); x.fillStyle='#000'; x.fillRect(0,0,QS.width,QS.height); x.imageSmoothingQuality='high'; x.translate(QS.width/2,QS.height/2); const z=ZM(T); x.scale(z,z); x.translate(-QS.width/2,-QS.height/2); cover(x,im,0,0,QS.width,QS.height,1,C.FX,C.FY); return QS; };const photo=(T)=>{ g.fillStyle='#000'; g.fillRect(0,0,C.W,C.H); const z=ZM(T); g.save(); g.translate(C.W/2,C.H/2); g.scale(z,z); g.translate(-C.W/2,-C.H/2); cover(g,im,0,0,C.W,C.H,1,C.FX,C.FY); g.restore(); };"
          "const draw=(T)=>{ g.setTransform(1,0,0,1,0,0); const after=C.RES&&T>=C.TC;"
          " if(after){ if(C.VID){ g.clearRect(0,0,C.W,C.H); } else { photo(T); } ovA(T,C.TA,C.TB); return; }"
          " let src=null; if(C.VID){ const j=cl(Math.round(T*C.FPS),0,ims.length-1); if(imok(ims[j])) src=ims[j]; } else src=qsrc(T);"
          " const st=C.ST; const c=st[Math.min(st.length-1,Math.floor(c01(T/0.8)*st.length))]; const cw=c, ch=Math.round(c*1.62); const cols=Math.ceil(C.W/cw), rows=Math.ceil(C.H/ch);"
          " ag.setTransform(1,0,0,1,0,0); ag.globalCompositeOperation='source-over'; ag.fillStyle=C.GR; ag.fillRect(0,0,C.W,C.H);"
          " let dat=null; if(src){ if(SM.width!==cols||SM.height!==rows){ SM.width=cols; SM.height=rows; } sm.imageSmoothingQuality='high'; sm.drawImage(src,0,0,cols,rows); dat=sm.getImageData(0,0,cols,rows).data; }"
          " const R_=ramp(); const NR=R_?R_.length:13; ag.font=font(Math.round(ch*0.86)); ag.textBaseline='middle'; ag.textAlign='center';"
          " if(dat){ for(let r=0;r<rows;r++){ for(let k=0;k<cols;k++){ const j=(r*cols+k)*4; const R0=dat[j], G0=dat[j+1], B0=dat[j+2]; let L=(0.2126*R0+0.7152*G0+0.0722*B0)/255; L=c01((L-0.03)/0.94);"
          "  const lv=C.INV?1-L:L; const li=Math.round(lv*(NR-1)); if(li<=0) continue;"
          "  if(C.COL==='source'){ const m=Math.max(R0,G0,B0,1); const b=255*(0.4+0.6*Math.sqrt(L)); ag.fillStyle='rgb('+Math.round(R0/m*b)+','+Math.round(G0/m*b)+','+Math.round(B0/m*b)+')'; } else ag.fillStyle=C.INK;"
          "  const x=k*cw+cw/2, y=r*ch+ch/2;"
          "  if(R_) ag.fillText(R_[li],x,y); else { const sz=Math.sqrt(li/(NR-1))*cw*0.92; ag.fillRect(x-sz/2,y-sz*0.8,sz,sz*1.6); } } } }"
          # the dissolve: the real frame comes through where the picture is brighter than a falling threshold
          " if(C.RES&&T>C.TC-C.RD&&dat){ const thr=lerp(1.1,-0.1,ei((T-(C.TC-C.RD))/C.RD)); if(KM.width!==cols||KM.height!==rows){ KM.width=cols; KM.height=rows; } const kd=km.createImageData(cols,rows);"
          "  for(let i=0,j=0;i<cols*rows;i++,j+=4){ const L=(0.2126*dat[j]+0.7152*dat[j+1]+0.0722*dat[j+2])/255; kd.data[j+3]=255*(1-ss(thr-0.14,thr+0.14,L)); } km.putImageData(kd,0,0);"
          "  ag.globalCompositeOperation='destination-in'; ag.imageSmoothingEnabled=true; ag.drawImage(KM,0,0,C.W,C.H); ag.globalCompositeOperation='source-over';"
          "  if(C.VID) g.clearRect(0,0,C.W,C.H); else { photo(T); } g.drawImage(AC,0,0); }"
          " else { g.drawImage(AC,0,0); } ovA(T,C.TA,C.TB); };")
    _driver(X, s, t, d, js)
    X.sfx(t + 0.05, "glitch", 0.2, at="hit")
    if resolve:
        X.sfx(land - 0.7, "whoosh_soft", 0.25, at="hit")
        X.sfx(land, "click", 0.4, at="hit")


# ================================================================================================ divider_reveal
def divider_reveal(X, cid, t, d, p):
    """分割线揭示 Divider reveal: one picture with a divider (2 px line + round handle with a drop shadow). The divider
    sweeps across in steps, revealing `after` over `before`; at each stop it settles with a 4 px overshoot, the handle
    pulses once and a label chip pops at the changed region. Landing (the cue): the divider reaches the far edge, the
    full `after` holds and the handle fades. `after` is an aligned picture, or a treatment computed from `before` at
    full resolution: "edges" (Sobel contours as ink on paper) or "gray". 9:16: a horizontal divider sweeping top →
    bottom; 16:9: vertical, left → right."""
    F_ = "divider_reveal"
    P = X.portrait
    W, H = X.W, X.H
    pal, bg, dark = _style_bits(X, p)
    bsrc = p.get("before") or p.get("image")
    asrc = p.get("after")
    if not bsrc or not asrc:
        A.need(F_, t, p, [k for k, v in (("before（之前的图）", bsrc), ("after（对齐的之后的图，或 \"edges\" / \"gray\"）", asrc)) if not v])
    bp = _path(X, F_, bsrc, "before")
    if _is_vid(bp):
        burl, iw, ih = _video_still(X, bp, float(p.get("start", 0) or 0))
    else:
        burl = X.asset(str(bp))
        iw, ih = _img_size(bp)
    treat = ""
    aurl = ""
    if isinstance(asrc, str) and asrc.strip() in ("edges", "gray"):
        treat = asrc.strip()
    else:
        ap = _path(X, F_, asrc, "after")
        if _is_vid(ap):
            aurl, aw, ah = _video_still(X, ap, float(p.get("start", 0) or 0))
        else:
            aurl = X.asset(str(ap))
            aw, ah = _img_size(ap)
        if abs(aw / ah - iw / ih) > 0.02 * (iw / ih):
            _warn(f"{F_}: before ({iw}x{ih}) and after ({aw}x{ah}) have different aspect ratios; they will not line up")
    dr = A.choice(F_, p, "dir", ("tb", "lr"), "tb" if P else "lr")
    fx, fy = _focus(F_, p)
    s_, dx_, dy_, dw_, dh_ = _cover(iw, ih, W, H, fx, fy)
    stops = p.get("stops") or []
    if not isinstance(stops, list) or len(stops) > 4:
        _err(F_, "`stops` 写最多 4 个 [{\"x\":0.5,\"y\":0.3,\"label\":\"...\"}]（照片比例的位置 + 说明）")
    tags = p.get("labels", ["之前", "之后"])
    if tags is False or tags is None:
        tags = []
    if tags and (not isinstance(tags, list) or len(tags) != 2):
        _err(F_, "`labels` 写两个词 [\"之前\", \"之后\"]，或 false 不显示")
    vert = dr == "lr"
    AX = W if vert else H
    lpx = 56 if P else 38
    ch = lpx * 1.25 + 28
    items = []
    for i, st in enumerate(stops):
        if not isinstance(st, dict) or "label" not in st:
            _err(F_, f"`stops[{i}]` 写 {{\"x\":0.5,\"y\":0.3,\"label\":\"...\"}}")
        lab = str(st["label"]).strip()
        if len(A.strip(lab)) > 14:
            _err(F_, f"`stops[{i}].label` 最多 14 个字，现在是 {lab!r}")
        x = float(st.get("x", 0.5))
        y = float(st.get("y", 0.5))
        if not (0 <= x <= 1 and 0 <= y <= 1):
            _err(F_, f"`stops[{i}]` 的 x、y 要在 0–1 之间（照片比例）")
        fxp, fyp = dx_ + x * dw_, dy_ + y * dh_
        pos = fxp if vert else fyp
        pos = max(AX * 0.08, min(AX * 0.92, pos))
        items.append({"pos": pos, "x": fxp, "y": fyp, "label": lab})
    items.sort(key=lambda e: e["pos"])
    land = _cue(X, p, t, t + max(2.2, min(d * 0.72, d - 1.3)))
    land = max(t + 1.4 + 0.7 * len(items), min(land, t + d - 0.9))
    if land > t + d - 0.6:
        land = t + d - 0.6
    TC = land - t
    span = (TC - 0.55) - 0.35
    seg = span / max(1, len(items))
    trav = min(0.55, seg * 0.55)
    KS, KA, POS = [], [], []
    scr, ink, al = _scrim(pal, dark)
    chips = ""
    for k, it in enumerate(items):
        ks = 0.35 + seg * k
        KS.append(round(ks, 3))
        KA.append(round(ks + trav, 3))
        POS.append(round(it["pos"], 1))
        cw = FT.width(it["label"]) * lpx + 48
        if P:
            cx = it["x"] - cw - 50 if it["x"] - cw - 50 >= 60 else it["x"] + 50
            cx = max(60, min(960 - cw, cx))
            cy = max(300, min(1340 - ch, it["y"] - ch / 2))
        else:
            cx = max(60, min(W - 60 - cw, it["x"] - cw - 40))
            cy = max(60, min(1020 - ch, it["y"] - ch / 2))
        chips += (f'<div class="dv-ch" style="position:absolute; left:{cx:.0f}px; top:{cy:.0f}px; font-family:var(--f-body); font-weight:800; font-size:{lpx}px; line-height:1.25;'
                  f' padding:14px 24px; border-radius:14px; color:{ink}; background:{_rgba(scr, al)}; box-shadow:0 8px 26px rgba(0,0,0,.28); white-space:nowrap; opacity:0">{_esc(it["label"])}</div>'
                  f'<div class="dv-mk" style="position:absolute; left:{it["x"] - 16:.0f}px; top:{it["y"] - 16:.0f}px; width:24px; height:24px; border-radius:50%;'
                  f' border:4px solid #fff; box-shadow:0 0 0 2px rgba(0,0,0,.35), 0 4px 12px rgba(0,0,0,.4); opacity:0"></div>')
    tag_html = ""
    TG = []
    if tags:
        tpx = 56 if P else 40
        for j, tg in enumerate(tags):
            tg = str(tg)
            tw = FT.width(tg) * tpx + 44
            if P:
                tx, ty = 60, 1240
            else:
                tx, ty = (60, 120) if j == 1 else (W - 60 - tw, 120)
            TG.append([round(ty if not vert else tx, 1), round((ty + tpx * 1.25 + 20) if not vert else (tx + tw), 1)])
            tag_html += (f'<div class="dv-tg" style="position:absolute; left:{tx:.0f}px; top:{ty:.0f}px; font-family:var(--f-display); font-weight:900; font-size:{tpx}px;'
                         f' line-height:1.25; padding:10px 22px; border-radius:12px; color:{ink}; background:{_rgba(scr, al)}; opacity:0">{_esc(tg)}</div>')
    ov, has_t, has_n = _overlay(F_, p, P, pal, dark, p.get("place"))
    paper_e = "#f4f1ea" if not dark else "#121316"
    ink_e = "#17181c" if not dark else "#e9e6df"
    C = {"W": W, "H": H, "P": 1 if P else 0, "VERT": 1 if vert else 0, "FX": fx, "FY": fy, "TR": treat, "KS": KS, "KA": KA, "POS": POS,
         "TC": round(TC, 3), "D": round(d, 3), "P0": round(AX * 0.06, 1), "AX": AX, "HX": (W - 96) if not vert else 0, "HY": (H - 120) if vert else 0,
         "PE": list(_hex(paper_e)), "IE": list(_hex(ink_e)), "TG": TG, "OV": 1 if (has_t or has_n) else 0, "TA": round(TC + 0.1, 3), "TB": round(TC + 0.2, 3)}
    aimg = f'<img class="p7-im af" src="{aurl}" alt="">' if aurl else ""
    body = (f'<div class="f2-body p7-root dv"><img class="p7-im bf" src="{burl}" alt="">{aimg}<canvas class="p7-cv"></canvas>{chips}{tag_html}{ov}'
            f'{_fonts_html([s.get("label", "") for s in stops] + list(tags or []) + [p.get("title"), p.get("label")])}</div>')
    _css(X)
    s, _k = A.stage(X, cid, t, d, p, body)
    js = (_cfg(C) + CANVAS +
          "const bi=q('.bf'), ai=q('.af'); const chs=qa('.dv-ch'), mks=qa('.dv-mk'), tgs=qa('.dv-tg'); let BF=null, AF=null;"
          "const prep=()=>{ if(BF&&AF) return true; if(!imok(bi)) return false; if(!C.TR&&!imok(ai)) return false;"
          " BF=mk(C.W,C.H); const bx=BF.getContext('2d',{willReadFrequently:true}); bx.fillStyle='#000'; bx.fillRect(0,0,C.W,C.H); cover(bx,bi,0,0,C.W,C.H,1,C.FX,C.FY);"
          " AF=mk(C.W,C.H); const ax=AF.getContext('2d');"
          " if(!C.TR){ ax.fillStyle='#000'; ax.fillRect(0,0,C.W,C.H); cover(ax,ai,0,0,C.W,C.H,1,C.FX,C.FY); return true; }"
          " const W_=C.W, H_=C.H, n=W_*H_; const sd=bx.getImageData(0,0,W_,H_).data; const Gy=new Float32Array(n); for(let i=0,j=0;i<n;i++,j+=4) Gy[i]=0.2126*sd[j]+0.7152*sd[j+1]+0.0722*sd[j+2];"
          " const od=ax.createImageData(W_,H_); const o=od.data;"
          " if(C.TR==='gray'){ for(let i=0,j=0;i<n;i++,j+=4){ o[j]=o[j+1]=o[j+2]=Gy[i]; o[j+3]=255; } ax.putImageData(od,0,0); return true; }"
          # edges: 3×3 box blur, Sobel magnitude, normalised by the 96th percentile, drawn as ink on paper
          " const Bl=new Float32Array(n); for(let y=1;y<H_-1;y++){ for(let x=1;x<W_-1;x++){ const i=y*W_+x; Bl[i]=(Gy[i-W_-1]+Gy[i-W_]+Gy[i-W_+1]+Gy[i-1]+Gy[i]+Gy[i+1]+Gy[i+W_-1]+Gy[i+W_]+Gy[i+W_+1])/9; } }"
          " const Mg=new Float32Array(n); const hg=new Uint32Array(512); for(let y=2;y<H_-2;y++){ for(let x=2;x<W_-2;x++){ const i=y*W_+x;"
          "  const gx=-Bl[i-W_-1]-2*Bl[i-1]-Bl[i+W_-1]+Bl[i-W_+1]+2*Bl[i+1]+Bl[i+W_+1]; const gy=-Bl[i-W_-1]-2*Bl[i-W_]-Bl[i-W_+1]+Bl[i+W_-1]+2*Bl[i+W_]+Bl[i+W_+1];"
          "  const m=Math.sqrt(gx*gx+gy*gy); Mg[i]=m; hg[Math.min(511,m|0)]++; } }"
          " let acc=0, p96=255; for(let k=0;k<512;k++){ acc+=hg[k]; if(acc>=n*0.96){ p96=Math.max(24,k); break; } }"
          " for(let i=0,j=0;i<n;i++,j+=4){ const e=Math.pow(c01(Mg[i]/p96),0.85); o[j]=C.PE[0]+(C.IE[0]-C.PE[0])*e; o[j+1]=C.PE[1]+(C.IE[1]-C.PE[1])*e; o[j+2]=C.PE[2]+(C.IE[2]-C.PE[2])*e; o[j+3]=255; }"
          " ax.putImageData(od,0,0); return true; };"
          # divider position: steps with a 4 px settle, then the final run to the far edge on the cue
          "const ov4=(u,dirn)=>dirn*4*Math.sin(Math.PI*c01((u-0.55)/0.45));"
          "const pos=(T)=>{ let p=C.P0; for(let k=0;k<C.POS.length;k++){ if(T<C.KS[k]) return p; const u=c01((T-C.KS[k])/(C.KA[k]-C.KS[k])); const a=p, b=C.POS[k];"
          "  if(u<1){ return a+(b-a)*e5(u)+ov4(u,Math.sign(b-a)); } p=b; }"
          " const s0=C.TC-0.55; if(T<s0) return p; return lerp(p,C.AX+60,ei((T-s0)/0.55)); };"
          "const draw=(T)=>{ g.setTransform(1,0,0,1,0,0); if(!prep()){ g.fillStyle='#000'; g.fillRect(0,0,C.W,C.H); return; }"
          " const z=1+0.045*c01(T/C.D); const p=pos(T);"
          " g.save(); g.translate(C.W/2,C.H/2); g.scale(z,z); g.translate(-C.W/2,-C.H/2); g.drawImage(BF,0,0);"
          " g.save(); g.beginPath(); if(C.VERT) g.rect(0,0,p,C.H); else g.rect(0,0,C.W,p); g.clip(); g.drawImage(AF,0,0); g.restore(); g.restore();"
          " const ha=1-c01((T-C.TC)/0.32); if(ha>0.003){ g.save(); g.globalAlpha=ha;"
          "  g.fillStyle='rgba(0,0,0,0.35)'; if(C.VERT) g.fillRect(p-2,0,4,C.H); else g.fillRect(0,p-2,C.W,4); g.fillStyle='#fff'; if(C.VERT) g.fillRect(p-1,0,2,C.H); else g.fillRect(0,p-1,C.W,2);"
          "  let pu=0, ring=-1; for(let k=0;k<C.KA.length;k++){ const u=(T-C.KA[k])/0.36; if(u>=0&&u<=1){ pu=Math.sin(Math.PI*u); ring=u; } }"
          "  const hx=C.VERT?p:C.HX, hy=C.VERT?C.HY:p; const rr=34*(1+0.16*pu);"
          "  if(ring>=0){ g.strokeStyle='rgba(255,255,255,'+(0.7*(1-ring)).toFixed(3)+')'; g.lineWidth=3; g.beginPath(); g.arc(hx,hy,34+44*ring,0,6.2832); g.stroke(); }"
          "  g.save(); g.shadowColor='rgba(0,0,0,0.45)'; g.shadowBlur=18; g.shadowOffsetY=6; g.fillStyle='#fff'; g.beginPath(); g.arc(hx,hy,rr,0,6.2832); g.fill(); g.restore();"
          "  g.strokeStyle='#23252b'; g.lineWidth=4; g.lineCap='round'; g.lineJoin='round'; g.beginPath(); const a=9, o=8;"
          "  if(C.VERT){ g.moveTo(hx-o,hy-a); g.lineTo(hx-o-a,hy); g.lineTo(hx-o,hy+a); g.moveTo(hx+o,hy-a); g.lineTo(hx+o+a,hy); g.lineTo(hx+o,hy+a); }"
          "  else { g.moveTo(hx-a,hy-o); g.lineTo(hx,hy-o-a); g.lineTo(hx+a,hy-o); g.moveTo(hx-a,hy+o); g.lineTo(hx,hy+o+a); g.lineTo(hx+a,hy+o); } g.stroke(); g.restore(); }"
          " const fade=C.OV?1-c01((T-C.TC)/0.35):1;"
          " chs.forEach((e,k)=>{ const u=eo((T-C.KA[k]+0.06)/0.26); const sc=0.94+0.06*u; e.style.opacity=(u*fade).toFixed(3); e.style.transform='scale('+sc.toFixed(4)+')'; });"
          " mks.forEach((e,k)=>{ const u=eo((T-C.KA[k]+0.1)/0.22); e.style.opacity=(u*fade).toFixed(3); });"
          " tgs.forEach((e,j)=>{ const r=C.TG[j]; let a; if(j===1){ a=c01((p-r[1]-10)/90); } else { a=(T<0.2?eo(T/0.2):1)*(1-c01((p-r[0]+60)/70)); } if(T>=C.TC) a=j===1?1:0; e.style.opacity=a.toFixed(3); });"
          " ovA(T,C.TA,C.TB); };")
    _driver(X, s, t, d, js)
    for ka in KA:
        X.sfx(t + ka, "click", 0.35, at="hit")
    X.sfx(land - 0.5, "whoosh_soft", 0.25, at="hit")


# ================================================================================================ redact_lift
RD_CSS = r"""
.p7-root .rd-cam { position:absolute; inset:0; }
.p7-root .rd-pg { position:absolute; box-shadow:0 30px 80px rgba(0,0,0,.35), 0 2px 0 rgba(0,0,0,.08); }
.p7-root .rd-row { position:absolute; white-space:pre; line-height:1; }
.p7-root .rd-hl { position:absolute; overflow:hidden; }
.p7-root .rd-hl i { position:absolute; left:0; top:0; bottom:0; width:0; }
.p7-root .rd-b { position:absolute; transform-origin:50% 0; }
.p7-root .rd-b i { position:absolute; left:0; top:0; bottom:0; width:0; }
.p7-root .rd-hd { position:absolute; white-space:nowrap; }
"""


def _wrap(text, wpx, px, mono):
    """greedy wrap of one line to wpx (words for Latin, characters for CJK)."""
    s = str(text).strip()
    if FT.width(s, mono) * px <= wpx:
        return [s]
    toks = re.findall(r"[A-Za-z0-9'’.,;:!?()\-\"]+\s*|\s+|.", s)
    rows, cur = [], ""
    for tk in toks:
        if FT.width((cur + tk).rstrip(), mono) * px <= wpx or not cur:
            cur += tk
        else:
            rows.append(cur.rstrip())
            cur = tk.lstrip()
    if cur.strip():
        rows.append(cur.rstrip())
    return rows


def redact_lift(X, cid, t, d, p):
    """涂黑揭开 Redact lift: a document page whose lines get black marker bars drawn over them left → right (0.4 s
    each, staggered) — bars with rough, uneven ends and lengths, a line split into 1–3 strokes. On the cue the bars over
    the `reveal` lines peel up and away (rotateX −70°, y −12 px, fade, 0.3 s each, 50 ms apart), a highlighter wipes
    the revealed sentence and the camera pushes 1.5% toward it; everything else stays redacted. 9:16: the page is 85%
    of the width, cropped to the relevant section and running past the frame edges; 16:9: page on the left, the
    `callout` (e.g. a translation or the point) on the right."""
    F_ = "redact_lift"
    P = X.portrait
    W, H = X.W, X.H
    pal, bg, dark = _style_bits(X, p)
    lines = p.get("lines")
    if isinstance(lines, str):
        lines = [x for x in lines.split("|") if x.strip()]
    if not lines:
        A.need(F_, t, p, ["lines（文件里的句子，一行一句）"])
    if not isinstance(lines, list) or len(lines) > 24:
        _err(F_, "`lines` 写最多 24 行文字的列表")
    rev = p.get("reveal")
    if rev is None:
        A.need(F_, t, p, ["reveal（揭开第几行，从 0 数，如 [3, 4]）"])
    if isinstance(rev, int):
        rev = [rev]
    try:
        rev = sorted(set(int(x) for x in rev))
    except Exception:  # noqa: BLE001
        _err(F_, "`reveal` 写行号列表（从 0 数），如 [3, 4]")
    for r in rev:
        if r < 0 or r >= len(lines):
            _err(F_, f"`reveal` 里的 {r} 超出了行数（0–{len(lines) - 1}）")
    if rev != list(range(rev[0], rev[-1] + 1)):
        _err(F_, "`reveal` 要是连续的几行（一句话），如 [3, 4]")
    asc = sum(1 for ch in "".join(lines) if ord(ch) < 128) / max(1, len("".join(lines)))
    font = A.choice(F_, p, "font", ("mono", "serif", "sans"), "mono" if asc > 0.8 else "sans")
    mono = font == "mono"
    fam = {"mono": "var(--f-mono)", "serif": "var(--f-display)", "sans": "var(--f-body)"}[font]
    paper_k = A.choice(F_, p, "paper", ("auto", "cream", "white", "style"), "auto")
    if paper_k == "style" or (paper_k == "auto" and not dark):
        paper = pal.get("card", "#fbfaf6")
        if _lum(paper) < 0.5:
            paper = "#efe9dc"
    elif paper_k == "white":
        paper = "#fbfbf8"
    else:
        paper = "#efe9dc"
    tink = "#16171a"
    if P:
        fs, pgx, pgw, padx = 50, 81, 918, 46
        yc = 800
    else:
        fs, pgx, pgw, padx = 40, 90, 900, 56
        yc = 520
        if not str(p.get("callout") or "").strip():
            # nothing stands beside the page: larger, in the middle of the frame
            fs, pgw, padx = 50, 1180, 72
            pgx = (W - pgw) // 2
    tw = pgw - 2 * padx
    rh = fs * 1.6
    rows = []
    for li, ln in enumerate(lines):
        for r in _wrap(ln, tw, fs, mono):
            rows.append((li, r))
    rrows = [i for i, (li, _) in enumerate(rows) if li in rev]
    first = yc - ((rrows[0] + rrows[-1] + 1) / 2) * rh
    kicker = str(p.get("kicker") or "").strip()
    title = str(p.get("title") or "").strip()
    hd_h = (fs * 0.62 * 1.4 if kicker else 0) + (fs * 1.15 * 1.3 if title else 0) + (fs * 0.6 if (kicker or title) else 0)
    top_min = 302 if P else 142                         # the document header stays below the page chrome (the page drifts up 22 px)
    bot_max = 1180 if P else H - 160                    # ... as long as the revealed sentence still sits in the readable band
    if P and rows and top_min + hd_h + (rrows[-1] + 1) * rh > bot_max:      # too many rows above the sentence: closer rows, then fewer
        rh = max(fs * 1.34, (bot_max - top_min - hd_h) / (rrows[-1] + 1))
        spare = 0
        while spare < rrows[0] - 1 and top_min + hd_h + (rrows[-1] + 1 - spare) * rh > bot_max:
            spare += 1
        rows = rows[spare:]
        rrows = [i - spare for i in rrows]
        first = yc - ((rrows[0] + rrows[-1] + 1) / 2) * rh
    if first - hd_h < top_min:
        first = max(first, min(top_min + hd_h, bot_max - (rrows[-1] + 1) * rh))
    pg_top = first - hd_h - fs * 1.2
    pg_bot = max(first + len(rows) * rh + fs * 1.2, H + 60)
    pg_top = min(pg_top, -40.0) if P else min(pg_top, -30.0)
    seed = _seed(F_, cid, "".join(lines))
    rnd = _rand(seed, 4000)
    ri = [0]

    def R():
        ri[0] += 1
        return rnd[ri[0] % len(rnd)]

    html = ""
    y = first - hd_h - fs * 0.2
    if kicker:
        kpx = fs * 0.62
        html += (f'<div class="rd-hd" data-safe="ignore" style="left:{padx}px; top:{y - pg_top:.0f}px; font-family:var(--f-mono); font-weight:700; font-size:{kpx:.0f}px;'
                 f' letter-spacing:.08em; color:{_mix(tink, paper, 0.45)}">{_esc(kicker)}</div>')
        y += kpx * 1.4
    if title:
        tpx = fs * 1.15
        html += (f'<div class="rd-hd" data-safe="ignore" style="left:{padx}px; top:{y - pg_top:.0f}px; font-family:var(--f-display); font-weight:900; font-size:{tpx:.0f}px; color:{tink}">{_esc(title)}</div>')
    bars = []
    hlc = _mix(pal.get("accent", "#ffd400"), "#fff3a0", 0.55)
    for i, (li, r) in enumerate(rows):
        ry = first + i * rh
        top = ry - pg_top
        is_rev = li in rev
        safe = "" if is_rev else ' data-safe="ignore"'      # words under a bar are never read
        if is_rev:
            wpx = FT.width(r, mono) * fs
            html += (f'<div class="rd-hl" style="left:{padx - 10}px; top:{top - fs * 0.12:.0f}px; width:{wpx + 20:.0f}px; height:{fs * 1.2:.0f}px">'
                     f'<i style="background:{hlc}; border-radius:6px 18px 10px 4px"></i></div>')
        # redaction hides text on purpose: the layout checker's occlusion rule is waived for the page rows
        html += f'<div class="rd-row" data-layout-ignore{safe} style="left:{padx}px; top:{top:.0f}px; font-family:{fam}; font-weight:500; font-size:{fs}px; color:{tink}">{_esc(r)}</div>'
        # the marker strokes over this row: split at spaces into 1–3 strokes, ends rough and uneven
        words = [(m.start(), m.end()) for m in re.finditer(r"\S+", r)]
        if not words:
            continue
        ns = 1 if len(words) < 3 else (1 + int(R() * 2.6))
        ns = min(ns, len(words))
        cuts = sorted(set(int(1 + R() * (len(words) - 1)) for _ in range(ns - 1))) if ns > 1 else []
        groups = []
        prev = 0
        for c in cuts + [len(words)]:
            if c > prev:
                groups.append((words[prev][0], words[c - 1][1]))
                prev = c
        for (a, b) in groups:
            x0 = padx + FT.width(r[:a], mono) * fs - fs * (0.12 + 0.2 * R())
            x1 = padx + FT.width(r[:b], mono) * fs + fs * (0.1 + 0.35 * R())
            x1 = min(x1, pgw - padx * 0.4)
            bh = fs * (1.02 + 0.12 * R())
            btop = top + fs * 0.5 - bh / 2 + fs * (R() - 0.5) * 0.08
            bw = x1 - x0
            pts = []
            n_e = 7
            for k in range(n_e + 1):
                pts.append((bw - fs * 0.05 - R() * fs * 0.28, k / n_e * bh))
            for k in range(n_e, -1, -1):
                pts.append((R() * fs * 0.26, k / n_e * bh))
            poly = ", ".join(f"{x:.1f}px {yy:.1f}px" for x, yy in pts)
            bars.append({"rev": is_rev, "html": f'<div class="rd-b{" rv" if is_rev else ""}" style="left:{x0:.0f}px; top:{btop:.0f}px; width:{bw:.0f}px; height:{bh:.0f}px; clip-path:polygon({poly})">'
                                                 f'<i style="background:linear-gradient(180deg,#141414,#050505 45%,#1b1b1b); box-shadow:inset 0 0 0 1px rgba(255,255,255,.03)"></i></div>'})
    html += "".join(b["html"] for b in bars)
    nb = len(bars)
    stag = min(0.06, 0.9 / max(1, nb))
    land = _cue(X, p, t, t + min(max(2.4, 0.3 + nb * stag + 1.0), d - 1.6))
    land = max(t + min(1.6, d * 0.4), min(land, t + d - 1.0))
    TC = land - t
    rev_mid = first + ((rrows[0] + rrows[-1] + 1) / 2) * rh
    callout = str(p.get("callout") or "").strip()
    csrc = str(p.get("source") or "").strip()
    side = ""
    scr, ink, al = _scrim(pal, dark)
    if callout:
        if FT.text_size(callout) > 40:
            _err(F_, f"`callout` 最多 40 个字，现在是 {FT.text_size(callout)} 个（两个英文字母算一个）")
        if P:
            cpx, cl_ = _split(callout, 840, 64, 56, 2, 1.25)
            ctop = first + (rrows[-1] + 1) * rh + 40
            chh = cpx * 1.25 * len(cl_) + 40
            ctop = min(ctop, 1310 - chh)
            side = (f'<div class="rd-co" style="position:absolute; left:60px; top:{ctop:.0f}px; padding:18px 30px 22px; border-radius:16px; background:{_rgba(scr, 0.96)};'
                    f' color:{ink}; font-family:var(--f-display); font-weight:900; font-size:{cpx:.0f}px; line-height:1.25; box-shadow:0 10px 30px rgba(0,0,0,.3); opacity:0">'
                    + "".join(f'<span class="sl">{_esc(x)}</span>' for x in cl_) + "</div>")
        else:
            cpx, cl_ = _split(callout, 740, 64, 48, 4, 1.3)
            cx = 1080
            ch_ = cpx * 1.3 * len(cl_)
            ctop = max(160, min(1000 - ch_ - 80, rev_mid - ch_ / 2))
            side = (f'<div class="rd-co" style="position:absolute; left:{cx}px; top:{ctop:.0f}px; width:760px; color:{pal.get("fg", "#111")}; opacity:0">'
                    f'<div style="font-family:var(--f-display); font-weight:900; font-size:150px; line-height:.6; height:70px; color:{pal.get("accent", "#e2321f")}">“</div>'
                    f'<div style="font-family:var(--f-display); font-weight:900; font-size:{cpx:.0f}px; line-height:1.3">'
                    + "".join(f'<span class="sl">{_esc(x)}</span>' for x in cl_) + "</div>"
                    + (f'<div style="font-family:var(--f-body); font-weight:700; font-size:36px; margin-top:24px; color:{pal.get("muted", "#777")}">{_esc(csrc)}</div>' if csrc else "")
                    + "</div>")
    C = {"W": W, "H": H, "P": 1 if P else 0, "TC": round(TC, 3), "D": round(d, 3), "ST": round(stag, 4), "OY": round(rev_mid, 1)}
    page = (f'<div class="rd-cam"><div class="rd-pg" style="left:{pgx}px; top:{pg_top:.0f}px; width:{pgw}px; height:{pg_bot - pg_top:.0f}px; background:{paper};'
            f' background-image:repeating-linear-gradient(0deg, rgba(0,0,0,.012) 0 2px, transparent 2px 5px)">{html}</div></div>')
    body = f'<div class="f2-body p7-root rd">{page}{side}{_fonts_html(lines + [title, kicker, callout], mono=True)}</div>'
    _css(X, "fx-p7-rd", RD_CSS)
    s, _k = A.stage(X, cid, t, d, {**p, "_under": paper} if P else p, body)      # 9:16: the header and the caption stand on the sheet
    js = (_cfg(C) +
          "const cam=q('.rd-cam'), bs=qa('.rd-b'), hls=qa('.rd-hl i'), co=q('.rd-co'); const rv=bs.filter(e=>e.classList.contains('rv'));"
          "const draw=(T)=>{"
          " bs.forEach((e,k)=>{ const u=e5((T-0.3-k*C.ST)/0.4); e.firstChild.style.width=(u*100).toFixed(2)+'%'; });"
          " rv.forEach((e,k)=>{ const u=c01((T-C.TC-k*0.05)/0.3); const v=u*u*(3-2*u); e.style.transform='perspective(700px) translateY('+(-12*v).toFixed(2)+'px) rotateX('+(-70*v).toFixed(2)+'deg)'; e.style.opacity=(1-v).toFixed(3); });"
          " hls.forEach((e,k)=>{ const u=ei((T-C.TC-0.14-k*0.12)/0.45); e.style.width=(u*100).toFixed(2)+'%'; });"
          " const z=1+0.015*eo((T-C.TC)/1.2)+0.012*ss(C.TC+1.2,C.D+0.5,T); const dy=-22*c01(T/C.D);"
          " if(cam){ cam.style.transformOrigin='50% '+C.OY+'px'; cam.style.transform='translateY('+dy.toFixed(2)+'px) scale('+z.toFixed(5)+')'; }"
          " if(co){ const u=eo((T-C.TC-0.45)/0.5); co.style.opacity=u.toFixed(3); co.style.transform='translateY('+((1-u)*22).toFixed(1)+'px)'; } };")
    _driver(X, s, t, d, js)
    X.sfx(t + 0.3, "brush", 0.3, at="hit")
    X.sfx(land, "paper", 0.45, at="hit")
    X.sfx(land + 0.14, "brush_2", 0.25, at="hit")


FX = {"slit_time": slit_time, "spiral_engrave": spiral_engrave, "cinemagraph": cinemagraph, "ascii_pass": ascii_pass,
      "divider_reveal": divider_reveal, "redact_lift": redact_lift}
