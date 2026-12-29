"""fx7 optical · six effects whose appeal is an optical surface between the viewer and the content, drawn per strip /
per column / per pixel on canvas (no blur-plus-gradient fakes):
reeded_glass · lenticular · wind_poster · silver_ribbon · moire_lens · photo_ripple.

reeded_glass   the headline or photo seen through fluted glass: every 1 px column samples the picture through its reed's
               cylinder (squeezed, offset, faintly tinted per reed); a clear window travels across and, on the cue,
               widens to the full frame while each reed edge flashes a specular line
lenticular     two pictures interleaved in lenticules; a tilt wave turns each lenticule's A face edge-on while its B face
               opens (each face foreshortened and shaded as it turns), a rainbow sheen rides the wave front
wind_poster    a poster cut into slices that ripple like paper in a breeze (travelling sine, z tilt, slope shading, a
               shadow that lags 3 frames), the swing decays and the poster snaps taut on the cue
silver_ribbon  a liquid-metal ribbon spirals in around the words, closes into an ellipse, then splits at 12 o'clock into
               two brackets either side of the key word; its mirror bands slide along it at their own speed
moire_lens     two hairline fields beat against each other; the word is hidden in the phase of one field; a lens glides
               in, magnifies 1.8x and cancels the rotation so the word decodes, then sharpens
photo_ripple   a drop lands on a photo; 2-4 refractive rings spread (per-pixel radial displacement from the height
               field's slope, specular leading edge, dark trailing edge) and the key subject brightens as the last passes

Every effect has its own 16:9 and 9:16 composition (other aspects reuse the 9:16 one). Each frame is a pure function of
the time inside the beat (one proxy tween redraws from the timeline time); pseudo-random values are seeded. Colours come
from the style tokens (--bg --fg --muted --accent --card --card-fg); fonts from --f-display / --f-body / --f-num.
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
.o7-root { position:absolute; inset:0; overflow:hidden; }
.o7-root canvas.o7-cv { position:absolute; left:0; top:0; }
.o7-root img.o7-im { position:absolute; left:0; top:0; width:8px; height:8px; opacity:0; pointer-events:none; }
.o7-root .o7-fl { position:absolute; left:0; top:0; opacity:0; white-space:nowrap; pointer-events:none; font-size:12px; }
.o7-root .o7-t { position:absolute; font-family:var(--f-display); font-weight:900; line-height:1.16; white-space:nowrap; }
.o7-root .o7-t .sl { display:block; white-space:nowrap; }
.o7-root .o7-l { position:absolute; font-family:var(--f-body); font-weight:800; line-height:1.25; white-space:nowrap; }
.o7-root .o7-l .sl { display:block; white-space:nowrap; }
.o7-root .o7-n { position:absolute; font-family:var(--f-num, var(--f-display)); font-weight:900; line-height:1; white-space:nowrap; font-variant-numeric:tabular-nums; letter-spacing:-.02em; }
.o7-root .o7-n .u { font-family:var(--f-display); font-weight:900; letter-spacing:0; }
"""

IMG_RX = re.compile(r"\.(jpe?g|png|webp|gif|avif|bmp|mp4|mov|webm|m4v)$", re.I)


def _css(X, key, text):
    X.css("fx-o7", CSS)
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


def _colors(X, p):
    """(palette, mark): style colours, and the stressed colour that reads >= 3:1 on the ground."""
    pal = A.pal(X, p)
    bg = pal.get("bg", "#ffffff")
    mark = pal.get("accent", "#e2321f")
    for key in ("accent", "fg"):
        c = pal.get(key)
        if c and _contrast(c, bg) >= 3.0:
            mark = c
            break
    return pal, mark


def _on(c):
    return "#111111" if _lum(c) > 0.35 else "#ffffff"


def _fit(text, w, max_px, min_px, lines=1, lh=1.18):
    f = FT.fit_text(A.strip(text), w, max_px * lh * lines + 1, max_px, min_px, lh=lh, max_lines=lines)
    return f.px, f.lines


def _split(text, w, max_px, min_px, lines=3, lh=1.18):
    """text with optional "|" line breaks → (px, [lines]); see fit.page_lines."""
    s = str(text or "").strip()
    if not s:
        return max_px, []
    px, out = FT.page_lines(s, w, max_px, min_px, lines, lh)
    return px, _ellipsize(out, w, px)


def _ellipsize(lines, w, px):
    """lines that still do not fit at the smallest size are shortened with an ellipsis (never overflow the frame)."""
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
    """n seeded values in [0, 1)."""
    out = []
    x = seed % 2147483647 or 1
    for _ in range(n):
        x = (x * 48271) % 2147483647
        out.append(x / 2147483647.0)
    return out


def _media_url(X, fx, src, key):
    """project url of a still for a picture param; a clear error when the file cannot be used."""
    M = A.load("_media")
    if isinstance(src, str) and src[:1] in ("$", "~"):          # "$H9_MEDIA/…" library paths
        import os
        src = os.path.expandvars(os.path.expanduser(src))
        if "$" in src:
            _err(fx, f"`{key}` 用了 $H9_MEDIA，但没有设置这个环境变量（素材库目录）：{src!r}")
    try:
        its = M.items(X, {"media": src})
    except SystemExit:
        raise
    except Exception as e:  # noqa: BLE001
        _err(fx, f"`{key}` 读不了：{src!r}（{e}）")
    if not its:
        _err(fx, f"`{key}` 找不到图片：{src!r}（写图片路径，或 $H9_MEDIA/... 素材库路径）")
    url = M.still(X, its[0])
    if not url:
        _err(fx, f"`{key}` 不是能用的图片：{src!r}")
    return url


def _is_pic(v):
    return isinstance(v, str) and (bool(IMG_RX.search(v.strip())) or v.strip().startswith("$H9_MEDIA"))


def _fonts_html(texts):
    """invisible spans that make the browser load the faces the canvas text uses (render waits for document.fonts)."""
    out = ""
    joined = _esc("".join(sorted(set("".join(str(t) for t in texts if t)))))[:400]
    for fam in ("var(--f-display)", "var(--f-body)", "var(--f-num, var(--f-display))"):
        out += f'<span class="o7-fl" aria-hidden="true" data-safe="ignore" style="font-family:{fam}; font-weight:900">{joined or "Aa"}</span>'
    return out


# the shared JS prelude for every draw(T): easing, seeded hash, picture cover-fit, canvas text with a stressed word
PRE = (
    "const cl=(x,a,b)=>Math.max(a,Math.min(b,x)); const c01=x=>cl(x,0,1); const lerp=(a,b,u)=>a+(b-a)*u;"
    "const ss=(a,b,x)=>{const u=c01((x-a)/(b-a)); return u*u*(3-2*u);}; const eo=u=>1-Math.pow(1-c01(u),3); const e5=u=>1-Math.pow(1-c01(u),5);"
    "const ei=u=>{u=c01(u); return u<.5?4*u*u*u:1-Math.pow(-2*u+2,3)/2;}; const ex=u=>{u=c01(u); return u===0?0:u===1?1:u<.5?Math.pow(2,20*u-10)/2:(2-Math.pow(2,-20*u+10))/2;};"
    "const hs=(i)=>{let x=Math.sin(i*127.1+311.7)*43758.5453; return x-Math.floor(x);};"
    "const CS=getComputedStyle(R); const FAM=(r)=>{const v=CS.getPropertyValue('--f-'+r).trim(); return v||CS.getPropertyValue('--f-display').trim()||'sans-serif';};"
    "const imok=(im)=>!!(im&&im.complete&&im.naturalWidth);"
    "const cover=(g,im,x,y,w,h,z,fx,fy)=>{ if(!imok(im)) return false; const iw=im.naturalWidth, ih=im.naturalHeight; const s=Math.max(w/iw,h/ih)*(z||1);"
    " const dw=iw*s, dh=ih*s; const dx=x+(w-dw)*(fx==null?0.5:fx), dy=y+(h-dh)*(fy==null?0.5:fy); g.drawImage(im,dx,dy,dw,dh); return [dx,dy,s]; };"
    "const lines=(g,L,o)=>{ if(!L||!L.length) return 0; g.save(); g.textBaseline='alphabetic'; let px=o.px; const f=()=>(o.wt||900)+' '+px.toFixed(1)+'px '+o.fam; g.font=f();"
    " let mw=0; for(const s of L){ mw=Math.max(mw,g.measureText(s).width); } if(o.maxW&&mw>o.maxW){ px=px*o.maxW/mw; g.font=f(); }"
    " if(o.shadow){ g.shadowColor=o.shadow; g.shadowBlur=px*0.22; g.shadowOffsetY=px*0.03; }"
    " for(let i=0;i<L.length;i++){ const s=L[i]; const y=o.y+px*(0.88+i*(o.lh||1.18)); const w=g.measureText(s).width; let x=o.align==='center'?o.x-w/2:(o.align==='right'?o.x-w:o.x);"
    "  const k=o.hl?s.indexOf(o.hl):-1; if(k>=0){ const ps=[s.slice(0,k),o.hl,s.slice(k+o.hl.length)]; for(let j=0;j<3;j++){ g.fillStyle=j===1?o.hc:o.col; g.fillText(ps[j],x,y); x+=g.measureText(ps[j]).width; } }"
    "  else { g.fillStyle=o.col; g.fillText(s,x,y); } }"
    " g.restore(); return px; };"
    "const mk=(w,h)=>{ const c=document.createElement('canvas'); c.width=Math.max(1,Math.round(w)); c.height=Math.max(1,Math.round(h)); return c; };"
)


def _driver(X, s, t, d, js):
    """one proxy tween over the whole beat; `js` defines draw(T) (T = seconds into the beat) using R (stage root),
    q(sel), qa(sel), C (the config) and the prelude helpers. Every frame is a pure function of T."""
    code = ("(()=>{const R=document.querySelector(\"" + s + "\"); if(!R) return; const q=c=>R.querySelector(c); const qa=c=>Array.from(R.querySelectorAll(c));"
            + PRE + js +
            f"const V={{ph:0}}; try{{draw(0);}}catch(e){{}} tl.fromTo(V,{{ph:0}},{{ph:{d:.3f},duration:{d:.3f},ease:\"none\",immediateRender:false,onUpdate:()=>draw(V.ph)}},{t:.3f});}})();")
    X.tw(code)


def _cfg(C):
    return "const C=" + json.dumps(C, ensure_ascii=False) + ";"


def _canvas(cls="o7-cv"):
    return f'<canvas class="{cls}"></canvas>'


def _num_param(fx, p, key, dflt, lo, hi):
    v = A.number(fx, p, key, dflt)
    if v < lo or v > hi:
        _warn(f"{fx}: `{key}` = {v:g} is outside {lo:g}–{hi:g}; clamped")
        v = max(lo, min(hi, v))
    return v


def _style_bits(X, p):
    pal, mark = _colors(X, p)
    bg = pal.get("bg", "#111111")
    dark = _lum(bg) < 0.3
    return pal, mark, bg, dark


# ================================================================================================ reeded_glass
def reeded_glass(X, cid, t, d, p):
    """条纹玻璃 Reeded glass: the headline / photo seen through fluted glass. Each output column samples the picture
    through its reed's cylinder (a slice `power` times wider squeezed into the reed, plus a seeded offset), each reed
    carries a lighter-top / darker-bottom gradient, a 1 px highlight on its left edge and a faint per-reed tint. A clear
    window travels across (16:9 left → right, 9:16 top → bottom), on the cue it widens to the full frame and every reed
    edge flashes a specular line that fades."""
    F_ = "reeded_glass"
    P = X.portrait
    W, H = X.W, X.H
    pal, mark, bg, dark = _style_bits(X, p)
    text = str(p.get("text") or p.get("title") or "").strip()
    sub = str(p.get("sub") or p.get("label") or "").strip()
    media = p.get("image") or p.get("media")
    if not text and not media:
        A.need(F_, t, p, ["text（隔着玻璃看的标题）或 image（一张照片）"])
    if FT.text_size(text) > 30:
        _err(F_, f"`text` 最多 30 个字（玻璃后面的字要大），现在是 {FT.text_size(text)} 个（两个英文字母算一个）")
    strips = int(round(_num_param(F_, p, "strips", 14 if P else 20, 12 if P else 14, 16 if P else 28)))
    offset = _num_param(F_, p, "offset", 0.06, 0.0, 0.3)
    window = _num_param(F_, p, "window", 0.22, 0.08, 0.6)
    power = _num_param(F_, p, "power", 2.4, 1.0, 4.0)
    dr = A.choice(F_, p, "dir", ("lr", "rl", "tb", "bt"), "tb" if P else "lr")
    hl = str(p.get("hl") or "")
    url = _media_url(X, F_, media, "image") if media else None

    # ---- text layout (drawn into the picture, so the glass refracts it)
    if P:
        tw, tmax, tmin, tx = 860, 150, 96, 100
    else:
        tw, tmax, tmin, tx = 1300, 150, 80, 140
    tpx, tl = _split(text, tw, tmax, tmin, 3) if text else (tmax, [])
    spx = 52 if P else 40
    sl = []
    if sub:
        spx, sl = _split(sub, tw, spx, 44 if P else 34, 2, 1.25)
    th = tpx * 1.18 * len(tl) + (spx * 1.25 * len(sl) + (spx * 0.8 if tl else 0) if sl else 0)
    if P:
        ty = 760 - th / 2 if not url else max(380, 1000 - th)
    else:
        ty = 540 - th / 2 if not url else max(160, 820 - th)
    sy = ty + tpx * 1.18 * len(tl) + (spx * 0.8 if tl else 0)
    ink = "#ffffff" if url else pal.get("fg", "#111")
    hc = pal.get("accent", "#e2321f") if not url else _mix(pal.get("accent", "#e2321f"), "#ffffff", 0.25)
    if not url and _contrast(hc, bg) < 3.0:
        hc = mark
    textw = max([FT.width(A.strip(ln)) * tpx for ln in tl] + [FT.width(A.strip(ln)) * spx for ln in sl] + [10])
    seed = _seed(F_, cid, text, url)
    rnd = _rand(seed, strips * 3)
    offs = []
    hues = []
    for k in range(strips):
        sign = -1 if rnd[k * 3] < 0.5 else 1
        offs.append(round(sign * (0.5 + 0.5 * rnd[k * 3 + 1]) * offset / 0.06 * 0.06, 4))
        hues.append(round(rnd[k * 3 + 2], 3))
    land = _cue(X, p, t, t + min(2.2, max(1.2, d * 0.42)))
    land = max(t + 0.9, min(land, t + d - 0.8))
    TC = land - t
    C = {"W": W, "H": H, "P": 1 if P else 0, "N": strips, "OFF": offs, "HUE": hues, "POW": power, "WIN": window, "DIR": dr,
         "TC": round(TC, 3), "D": round(d, 3), "BG": bg, "FG": pal.get("fg", "#111"), "ACC": pal.get("accent", "#e2321f"),
         "DARK": 1 if dark else 0, "IMG": 1 if url else 0,
         "TL": tl, "TPX": round(tpx, 1), "TX": tx, "TY": round(ty, 1), "TW": tw, "INK": ink, "HL": hl, "HC": hc,
         "THF": round(((th + 90) / H) if dr in ("tb", "bt") else ((textw + 120) / W), 3) if text else 0,
         "REST": round((ty + th / 2) / H if dr in ("tb", "bt") else (tx + textw / 2) / W, 3) if text else 0.5,
         "SL": sl, "SPX": round(spx, 1), "SY": round(sy, 1), "SINK": ("#ffffff" if url else pal.get("muted", "#666"))}
    imgs = f'<img class="o7-im" src="{url}" alt="">' if url else ""
    body = f'<div class="f2-body o7-root rg">{imgs}{_fonts_html([text, sub])}{_canvas()}</div>'
    _css(X, None, "")
    s, _k = A.stage(X, cid, t, d, p, body)
    js = (_cfg(C) +
          "const cv=q('.o7-cv'); cv.width=C.W; cv.height=C.H; cv.style.width=C.W+'px'; cv.style.height=C.H+'px'; const g=cv.getContext('2d');"
          "const im=q('.o7-im'); const src=mk(C.W,C.H), sg=src.getContext('2d'); const rw=C.W/C.N;"
          "const vert=(C.DIR==='lr'||C.DIR==='rl'); const AX=vert?C.W:C.H;"
          # the reed shading: one overlay canvas, drawn once
          "const ov=mk(C.W,C.H), og=ov.getContext('2d');"
          "for(let k=0;k<C.N;k++){ const x0=k*rw; const gv=og.createLinearGradient(0,0,0,C.H); gv.addColorStop(0,'rgba(255,255,255,'+(C.DARK?0.10:0.16)+')'); gv.addColorStop(0.5,'rgba(255,255,255,0)'); gv.addColorStop(1,'rgba(0,0,0,'+(C.DARK?0.22:0.16)+')');"
          " og.fillStyle=gv; og.fillRect(x0,0,rw,C.H);"
          " const gh=og.createLinearGradient(x0,0,x0+rw,0); gh.addColorStop(0,'rgba(255,255,255,0.20)'); gh.addColorStop(0.12,'rgba(255,255,255,0.07)'); gh.addColorStop(0.45,'rgba(255,255,255,0)'); gh.addColorStop(0.8,'rgba(0,0,0,0.06)'); gh.addColorStop(1,'rgba(0,0,0,0.24)');"
          " og.fillStyle=gh; og.fillRect(x0,0,rw,C.H);"
          " og.fillStyle='rgba(255,255,255,0.62)'; og.fillRect(Math.round(x0),0,1,C.H); og.fillStyle='rgba(0,0,0,0.22)'; og.fillRect(Math.round(x0)-1,0,1,C.H);"
          " const hh=200+C.HUE[k]*60; og.fillStyle='hsla('+hh.toFixed(0)+',70%,60%,0.05)'; og.fillRect(x0,0,rw,C.H); }"
          "const draw=(T)=>{"
          # 1. the picture behind the glass (slow push-in all beat long)
          " const z=1.0+0.045*c01(T/C.D);"
          " sg.setTransform(1,0,0,1,0,0); sg.fillStyle=C.BG; sg.fillRect(0,0,C.W,C.H);"
          " if(C.IMG){ cover(sg,im,0,0,C.W,C.H,z); const gr=sg.createLinearGradient(0,C.H*0.15,0,C.H); gr.addColorStop(0,'rgba(0,0,0,0.05)'); gr.addColorStop(0.6,'rgba(0,0,0,0.45)'); gr.addColorStop(1,'rgba(0,0,0,0.62)'); sg.fillStyle=gr; sg.fillRect(0,0,C.W,C.H); }"
          " else { const rg=sg.createRadialGradient(C.W*0.3,C.H*0.32,10,C.W*0.3,C.H*0.32,Math.max(C.W,C.H)*0.8); rg.addColorStop(0,C.ACC+'40'); rg.addColorStop(0.5,C.ACC+'12'); rg.addColorStop(1,C.BG+'00'); sg.fillStyle=rg; sg.fillRect(0,0,C.W,C.H);"
          "  sg.fillStyle=C.FG+'12'; for(let y=0;y<C.H;y+=72){ sg.fillRect(0,y,C.W,2);} }"
          " sg.save(); sg.translate(C.W/2,C.H/2); sg.scale(1+(z-1)*0.4,1+(z-1)*0.4); sg.translate(-C.W/2,-C.H/2);"
          " lines(sg,C.TL,{x:C.TX,y:C.TY,px:C.TPX,fam:FAM('display'),col:C.INK,hl:C.HL,hc:C.HC,maxW:C.TW,shadow:C.IMG?'rgba(0,0,0,0.45)':null});"
          " lines(sg,C.SL,{x:C.TX,y:C.SY,px:C.SPX,wt:700,lh:1.25,fam:FAM('body'),col:C.SINK,maxW:C.TW,shadow:C.IMG?'rgba(0,0,0,0.45)':null}); sg.restore();"
          # 2. glass state: offsets drift in, window travels, widens on the cue
          " const u0=eo(T/0.6), pw=lerp(1+(C.POW-1)*0.65,C.POW,u0); const lock=T>=C.TC?1:0;"
          " const Tl=Math.max(0.9,Math.min(1.8,C.TC-0.1)); const wv=ex(c01((T-0.6)/(Tl-0.6))); const half=Math.max(AX*C.WIN,AX*C.THF)/2;"
          " let wc=lerp(-half,AX*((C.DIR==='rl'||C.DIR==='bt')?1-C.REST:C.REST),wv)+Math.max(0,Math.min(T,C.TC)-Tl)*AX*0.006; const e=e5((T-C.TC)/0.45);"
          " let hw=lerp(half,AX*0.75,e); wc=lerp(wc,AX*0.5,e); if(C.DIR==='rl'||C.DIR==='bt'){ wc=AX-wc; }"
          " const a0=Math.max(0,wc-hw), a1=Math.min(AX,wc+hw);"
          " g.setTransform(1,0,0,1,0,0);"
          # 3. every column through its reed: x' = centre + offset + (rw/2) * pw * sin(u * pi/2)
          " const strength=1-e;"
          " if(strength>0.001){ for(let x=0;x<C.W;x++){ const k=Math.min(C.N-1,Math.floor(x/rw)); const c=(k+0.5)*rw; const u=(x+0.5-c)/(rw/2);"
          "   const sx=c+C.OFF[k]*rw*u0*(1-lock)+(rw/2)*pw*Math.sin(u*Math.PI/2); const sxx=cl(sx,0,C.W-1);"
          "   g.drawImage(src,sxx,0,1,C.H,x,0,1,C.H); } } else { g.drawImage(src,0,0); }"
          # 4. the clear window and the glass shading outside it
          " if(strength>0.001){ if(vert){ if(a1>a0) g.drawImage(src,a0,0,a1-a0,C.H,a0,0,a1-a0,C.H); } else { if(a1>a0) g.drawImage(src,0,a0,C.W,a1-a0,0,a0,C.W,a1-a0); }"
          "  g.save(); g.beginPath(); g.rect(0,0,C.W,C.H); if(vert) g.rect(a0,0,a1-a0,C.H); else g.rect(0,a0,C.W,a1-a0); g.clip('evenodd'); g.globalAlpha=strength; g.drawImage(ov,0,0); g.restore();"
          # the window's cut edges: a bright polished line and a soft shadow
          "  g.save(); g.globalAlpha=0.8*strength; g.fillStyle='rgba(255,255,255,0.85)'; if(vert){ if(a0>0) g.fillRect(a0-1,0,2,C.H); if(a1<C.W) g.fillRect(a1-1,0,2,C.H); } else { if(a0>0) g.fillRect(0,a0-1,C.W,2); if(a1<C.H) g.fillRect(0,a1-1,C.W,2); }"
          "  g.globalAlpha=0.35*strength; g.fillStyle='#000'; if(vert){ if(a0>0) g.fillRect(a0-7,0,6,C.H); if(a1<C.W) g.fillRect(a1+1,0,6,C.H); } else { if(a0>0) g.fillRect(0,a0-7,C.W,6); if(a1<C.H) g.fillRect(0,a1+1,C.W,6); } g.restore(); }"
          # 5. the lock: one frame of specular line on every reed edge, then it fades
          " if(T>=C.TC){ const f=Math.exp(-(T-C.TC)/0.14); if(f>0.01){ g.save(); for(let k=0;k<=C.N;k++){ const x=Math.round(k*rw); const gl=g.createLinearGradient(0,0,0,C.H); gl.addColorStop(0,'rgba(255,255,255,'+(0.95*f).toFixed(3)+')'); gl.addColorStop(0.5,'rgba(255,255,255,'+(0.55*f).toFixed(3)+')'); gl.addColorStop(1,'rgba(255,255,255,'+(0.85*f).toFixed(3)+')'); g.fillStyle=gl; g.fillRect(x-1,0,3,C.H); } g.restore(); } }"
          # 6. after the lock: a faint sheen keeps travelling over the clear picture
          " if(T>C.TC+0.3){ const sp=((T-C.TC-0.3)*0.22)%1.6-0.3; const gx=sp*C.W; const sh=g.createLinearGradient(gx-C.W*0.25,0,gx+C.W*0.25,C.H*0.3); sh.addColorStop(0,'rgba(255,255,255,0)'); sh.addColorStop(0.5,'rgba(255,255,255,0.07)'); sh.addColorStop(1,'rgba(255,255,255,0)'); g.fillStyle=sh; g.fillRect(0,0,C.W,C.H); }"
          "};")
    _driver(X, s, t, d, js)
    X.sfx(t + 0.6, "whoosh_soft", 0.3, at="hit")
    X.sfx(land, "click", 0.45, at="hit")


# ================================================================================================ lenticular
def _side(X, F_, v, key, pal, P, which):
    """one face of the lenticular print → dict (picture url, text lines, sizes, colours)."""
    if v is None or v == "":
        return None
    if isinstance(v, str):
        v = {"image": v} if _is_pic(v) else {"text": v}
    if not isinstance(v, dict):
        _err(F_, f"`{key}` 写一张图片路径、一句话，或 {{\"text\": ..., \"image\": ...}}")
    img = v.get("image") or v.get("media")
    text = str(v.get("text") or v.get("title") or "").strip()
    sub = str(v.get("sub") or v.get("label") or "").strip()
    if not img and not text:
        _err(F_, f"`{key}` 需要 text 或 image")
    if FT.text_size(text) > 24:
        _err(F_, f"`{key}.text` 最多 24 个字，现在是 {FT.text_size(text)} 个（两个英文字母算一个）")
    url = _media_url(X, F_, img, key) if img else None
    if P:
        tw, tmax, tmin = 860, 132, 96
    else:
        tw, tmax, tmin = 980, 130, 80
    tpx, tl = _split(text, tw, tmax, tmin, 3) if text else (tmax, [])
    spx, sl = _split(sub, tw, 54 if P else 42, 44 if P else 34, 2, 1.25) if sub else (0, [])
    if url:
        bgc = "#000000"
        ink = "#ffffff"
        sink = "#ffffff"
    elif which == "a":
        bgc = pal.get("card", "#fbfaf6")
        ink = pal.get("card-fg", pal.get("fg", "#111"))
        sink = _mix(ink, bgc, 0.3)
    else:
        bgc = pal.get("accent", "#e2321f")
        ink = _on(bgc)
        sink = _mix(ink, bgc, 0.2)
    fx = v.get("fx", 0.5)
    fy = v.get("fy", 0.3 if P else 0.4)
    return {"img": url, "TL": tl, "TPX": round(tpx, 1), "SL": sl, "SPX": round(spx, 1), "BG": bgc, "INK": ink, "SINK": sink,
            "HL": str(v.get("hl") or ""), "FX": fx, "FY": fy, "TW": tw}


def lenticular(X, cid, t, d, p):
    """光栅双面 Lenticular: two full-frame pictures (photo or text card) interleaved in lenticules (2 × `strip` px).
    A tilt wave sweeps across (0.9 s, ending on the cue): every lenticule turns like a prism, its A face foreshortening
    and darkening as it goes edge-on while its B face opens and brightens; a rainbow sheen (hue ±20°, 8%) rides the wave
    front. Before and after, the print shimmers slightly as if held in the hand. 9:16: horizontal lenticules, the wave
    runs top → bottom; 16:9: vertical lenticules, left → right."""
    F_ = "lenticular"
    P = X.portrait
    W, H = X.W, X.H
    pal, mark, bg, dark = _style_bits(X, p)
    a = _side(X, F_, p.get("a"), "a", pal, P, "a")
    b = _side(X, F_, p.get("b"), "b", pal, P, "b")
    if not a or not b:
        A.need(F_, t, p, [k for k, v in (("a（第一面：图片或一句话）", a), ("b（转过去后的另一面）", b)) if not v])
        a = a or {"img": None, "TL": ["A"], "TPX": 120, "SL": [], "SPX": 0, "BG": bg, "INK": pal.get("fg"), "SINK": pal.get("fg"), "HL": "", "FX": .5, "FY": .5, "TW": 800}
        b = b or dict(a, TL=["B"])
    strip = _num_param(F_, p, "strip", 10, 6, 24)
    dr = A.choice(F_, p, "dir", ("tb", "bt", "lr", "rl"), "tb" if P else "lr")
    back = bool(p.get("back", False))
    land = _cue(X, p, t, t + min(2.0, max(1.2, d * 0.4)))
    land = max(t + 1.0, min(land, t + d - 0.7))
    tx = 90 if P else 120
    ty = 300 if P else 150
    C = {"W": W, "H": H, "S": strip, "DIR": dr, "BACK": 1 if back else 0, "TC": round(land - t, 3), "D": round(d, 3),
         "A": a, "B": b, "TX": tx, "TY": ty, "P": 1 if P else 0, "HC": pal.get("accent", "#e2321f")}
    imgs = ""
    if a["img"]:
        imgs += f'<img class="o7-im ia" src="{a["img"]}" alt="">'
    if b["img"]:
        imgs += f'<img class="o7-im ib" src="{b["img"]}" alt="">'
    body = f'<div class="f2-body o7-root lt">{imgs}{_fonts_html(a["TL"] + a["SL"] + b["TL"] + b["SL"])}{_canvas()}</div>'
    _css(X, None, "")
    # both faces fill the frame: the page prints in the ink of the lighter card, over pictures in that of the face that stays
    under = b["BG"]
    if not a["img"] and not b["img"] and _lum(a["BG"]) > _lum(b["BG"]):
        under = a["BG"]
    s, _k = A.stage(X, cid, t, d, {**p, "_under": under}, body)
    js = (_cfg(C) +
          "const cv=q('.o7-cv'); cv.width=C.W; cv.height=C.H; cv.style.width=C.W+'px'; cv.style.height=C.H+'px'; const g=cv.getContext('2d');"
          "const ia=q('.ia'), ib=q('.ib'); const ca=mk(C.W,C.H), cb=mk(C.W,C.H);"
          "const face=(c,S,im,z)=>{ const x=c.getContext('2d'); x.setTransform(1,0,0,1,0,0); x.fillStyle=S.BG; x.fillRect(0,0,C.W,C.H);"
          " if(S.img){ cover(x,im,0,0,C.W,C.H,z,S.FX,S.FY); const gr=C.P?x.createLinearGradient(0,0,0,C.H*0.62):x.createLinearGradient(0,0,C.W*0.7,0); gr.addColorStop(0,'rgba(0,0,0,0.62)'); gr.addColorStop(0.55,'rgba(0,0,0,0.3)'); gr.addColorStop(1,'rgba(0,0,0,0)'); x.fillStyle=gr; x.fillRect(0,0,C.W,C.H); }"
          " else { x.fillStyle=S.INK+'10'; for(let k=0;k<C.H;k+=64){ x.fillRect(0,k,C.W,2);} }"
          " const px=lines(x,S.TL,{x:C.TX,y:C.TY,px:S.TPX,fam:FAM('display'),col:S.INK,hl:S.HL,hc:C.HC,maxW:S.TW,shadow:S.img?'rgba(0,0,0,0.5)':null});"
          " lines(x,S.SL,{x:C.TX,y:C.TY+px*1.18*S.TL.length+S.SPX*0.7,px:S.SPX,wt:700,lh:1.25,fam:FAM('body'),col:S.SINK,maxW:S.TW,shadow:S.img?'rgba(0,0,0,0.5)':null}); };"
          "const vert=(C.DIR==='lr'||C.DIR==='rl'); const AX=vert?C.W:C.H; const L=C.S*2; const N=Math.ceil(AX/L);"
          "const W0=C.TC-0.9, FD=0.34;"
          "const prog=(T,f)=>{ const st=W0+f*(0.9-FD); let u=ss(0,1,(T-st)/FD);"
          " if(C.BACK){ const bt=T-(C.TC+0.4)-f*0.5; u=u-0.5*Math.sin(Math.PI*c01(bt/1.0)); }"
          " const sh=0.07*Math.pow(0.5+0.5*Math.sin(2*Math.PI*(f*1.4-T*0.42)),3); return u<0.5?Math.max(u,sh*(1-u)):Math.min(u,1-sh*u); };"
          "const blit=(c,s0,s1,d0,d1)=>{ if(d1-d0<0.25) return; if(vert) g.drawImage(c,s0,0,s1-s0,C.H,d0,0,d1-d0,C.H); else g.drawImage(c,0,s0,C.W,s1-s0,0,d0,C.W,d1-d0); };"
          "const band=(d0,d1,col,a)=>{ if(a<=0.003||d1-d0<0.25) return; g.globalAlpha=a; g.fillStyle=col; if(vert) g.fillRect(d0,0,d1-d0,C.H); else g.fillRect(0,d0,C.W,d1-d0); g.globalAlpha=1; };"
          "const draw=(T)=>{ const z=1.0+0.035*c01(T/C.D); face(ca,C.A,ia,z); face(cb,C.B,ib,z+0.01); g.setTransform(1,0,0,1,0,0);"
          " for(let i=0;i<N;i++){ const p0=i*L, p1=Math.min(AX,p0+L); let f=(p0+L/2)/AX; if(C.DIR==='rl'||C.DIR==='bt') f=1-f; const u=prog(T,f);"
          "  const k=0.5-0.5*Math.cos(Math.PI*u); const m=p0+(p1-p0)*(1-k);"
          "  blit(ca,p0,p1,p0,m); blit(cb,p0,p1,m,p1);"
          "  band(p0,m,'#000',0.55*Math.sin(Math.PI*u*0.5)); band(m,p1,'#000',0.55*Math.cos(Math.PI*u*0.5)*(u<1?1:0));"
          "  if(u>0.02&&u<0.98){ band(m-1,m+1,'#fff',0.55*Math.sin(Math.PI*u)); }"
          "  band(p0,p0+1,'#fff',0.07); band(p1-1,p1,'#000',0.08); }"
          # rainbow sheen riding the wave front (and a weak one while the print is held)
          " const fp=c01((T-W0)/0.9); const front=(C.DIR==='rl'||C.DIR==='bt')?(1-fp):fp; const live=(T>W0-0.1&&T<C.TC+0.25)?1:0;"
          " const ctr=live?front*AX:((T*0.18)%1.4-0.2)*AX; const wd=AX*0.2; const al=live?0.08:0.035;"
          " const gr=vert?g.createLinearGradient(ctr-wd,0,ctr+wd,0):g.createLinearGradient(0,ctr-wd,0,ctr+wd);"
          " gr.addColorStop(0,'hsla(190,90%,60%,0)'); gr.addColorStop(0.3,'hsla(190,90%,62%,'+al+')'); gr.addColorStop(0.5,'hsla(210,95%,70%,'+(al*1.4)+')'); gr.addColorStop(0.7,'hsla(230,90%,66%,'+al+')'); gr.addColorStop(1,'hsla(230,90%,60%,0)');"
          " g.save(); g.globalCompositeOperation='screen'; g.fillStyle=gr; g.fillRect(0,0,C.W,C.H); g.restore(); };")
    _driver(X, s, t, d, js)
    X.sfx(t + C["TC"] - 0.9, "whoosh_soft", 0.3, at="hit")
    X.sfx(land, "click", 0.45, at="hit")


# ================================================================================================ wind_poster
def wind_poster(X, cid, t, d, p):
    """柔性海报 Wind poster: a poster (picture + headline) cut into slices that ripple like paper in a breeze — a
    travelling sine moves each slice across its length, tilts it (z ±4°), foreshortens and shades it by the surface
    slope, and each slice casts a soft shadow down-right that lags 3 frames. The swing decays exponentially over
    `settle` s, the poster snaps taut on the cue (1.004 → 1 in one frame). 9:16: a hanging banner (horizontal slices,
    pinned at the top rod, the swing grows downwards and the banner runs off the bottom edge); 16:9: a poster pinned
    at the top corners, vertical slices."""
    F_ = "wind_poster"
    P = X.portrait
    W, H = X.W, X.H
    pal, mark, bg, dark = _style_bits(X, p)
    media = p.get("image") or p.get("media")
    text = str(p.get("text") or p.get("title") or "").strip()
    sub = str(p.get("sub") or p.get("label") or "").strip()
    kicker = str(p.get("kicker") or "").strip()
    if not media and not text:
        A.need(F_, t, p, ["image（海报上的照片）和/或 text（海报标题）"])
    if FT.text_size(text) > 24:
        _err(F_, f"`text` 最多 24 个字，现在是 {FT.text_size(text)} 个（两个英文字母算一个）")
    url = _media_url(X, F_, media, "image") if media else None
    slices = int(round(_num_param(F_, p, "slices", 20, 8, 32)))
    amp = _num_param(F_, p, "amp", 0.03, 0.0, 0.08)
    settle = _num_param(F_, p, "settle", 1.2, 0.4, 3.0)
    if P:
        px0, py0, pw, ph = 70, 304, 940, 1692          # the rod hangs below the page's header line
        tw, tmax, tmin = 820, 150, 96
        tx_l, ty_bot = 60, 1330 - 304
    else:
        px0, py0, pw, ph = 250, 70, 1420, 950
        tw, tmax, tmin = 900, 140, 80
        tx_l, ty_bot = 70, 880
    tpx, tl = _split(text, tw, tmax, tmin, 3) if text else (tmax, [])
    spx, sl = _split(sub, tw, 52 if P else 40, 44 if P else 34, 2, 1.25) if sub else (0, [])
    kpx = 44 if P else 34
    blk = tpx * 1.18 * len(tl) + (spx * 0.6 + spx * 1.25 * len(sl) if sl else 0)
    ty = ty_bot - blk
    ky = ty - kpx * 1.9
    paper = pal.get("card", "#fbfaf6") if not dark else _mix(pal.get("card", "#222"), "#ffffff", 0.06)
    land = _cue(X, p, t, t + min(2.2, max(1.4, d * 0.45)))
    land = max(t + 0.8, min(land, t + d - 0.7))
    C = {"W": W, "H": H, "P": 1 if P else 0, "N": slices, "AMP": amp, "ST": settle, "TC": round(land - t, 3), "D": round(d, 3),
         "PX": px0, "PY": py0, "PW": pw, "PH": ph, "BG": bg, "PAPER": paper, "IMG": 1 if url else 0, "DARK": 1 if dark else 0,
         "TL": tl, "TPX": round(tpx, 1), "TX": tx_l, "TY": round(ty, 1), "TW": tw, "SL": sl, "SPX": round(spx, 1),
         "K": kicker, "KPX": kpx, "KY": round(ky, 1), "HL": str(p.get("hl") or ""), "HC": _mix(pal.get("accent", "#e2321f"), "#ffffff", 0.2),
         "INK": "#ffffff" if url else _on(pal.get("accent", "#e2321f")), "FG": pal.get("fg", "#111"), "ACC": pal.get("accent", "#e2321f"),
         "PH_": [round(x, 3) for x in _rand(_seed(F_, cid), slices)]}
    imgs = f'<img class="o7-im" src="{url}" alt="">' if url else ""
    body = f'<div class="f2-body o7-root wp">{imgs}{_fonts_html([text, sub, kicker])}{_canvas()}</div>'
    _css(X, None, "")
    s, _k = A.stage(X, cid, t, d, p, body)
    js = (_cfg(C) +
          "const cv=q('.o7-cv'); cv.width=C.W; cv.height=C.H; cv.style.width=C.W+'px'; cv.style.height=C.H+'px'; const g=cv.getContext('2d');"
          "const im=q('.o7-im'); const pc=mk(C.PW,C.PH), pg=pc.getContext('2d'); const shc=mk(C.W/2,C.H/2), shg=shc.getContext('2d');"
          "const poster=()=>{ pg.setTransform(1,0,0,1,0,0); pg.fillStyle=C.PAPER; pg.fillRect(0,0,C.PW,C.PH); const m=C.P?22:20;"
          " if(C.IMG){ cover(pg,im,m,m,C.PW-2*m,C.PH-2*m,1.0,0.5,C.P?0.25:0.45); const gr=pg.createLinearGradient(0,C.PH*(C.P?0.3:0.35),0,C.PH*(C.P?0.72:1)); gr.addColorStop(0,'rgba(0,0,0,0)'); gr.addColorStop(1,'rgba(0,0,0,0.72)'); pg.fillStyle=gr; pg.fillRect(m,m,C.PW-2*m,C.PH-2*m); }"
          " else { pg.fillStyle=C.ACC; pg.fillRect(m,m,C.PW-2*m,C.PH-2*m); pg.fillStyle='rgba(255,255,255,0.08)'; for(let k=0;k<12;k++){ pg.fillRect(m,m+k*C.PH/12,C.PW-2*m,2); } const gr=pg.createLinearGradient(0,0,C.PW,C.PH); gr.addColorStop(0,'rgba(255,255,255,0.12)'); gr.addColorStop(1,'rgba(0,0,0,0.18)'); pg.fillStyle=gr; pg.fillRect(m,m,C.PW-2*m,C.PH-2*m); }"
          " if(C.K){ pg.save(); pg.font='700 '+C.KPX+'px '+FAM('mono'); pg.fillStyle=C.IMG?'rgba(255,255,255,0.86)':C.INK; pg.textBaseline='alphabetic'; pg.fillText(C.K,C.TX,C.KY+C.KPX); pg.restore(); }"
          " const px=lines(pg,C.TL,{x:C.TX,y:C.TY,px:C.TPX,fam:FAM('display'),col:C.INK,hl:C.HL,hc:C.HC,maxW:C.TW,shadow:C.IMG?'rgba(0,0,0,0.45)':null});"
          " lines(pg,C.SL,{x:C.TX,y:C.TY+px*1.18*C.TL.length+C.SPX*0.6,px:C.SPX,wt:700,lh:1.25,fam:FAM('body'),col:C.IMG?'rgba(255,255,255,0.9)':C.INK,maxW:C.TW}); };"
          "const AX=C.P?C.PH:C.PW; const sw=AX/C.N; const LAM=AX*(C.P?0.55:0.62); const FREQ=0.9;"
          # amplitude envelope: a gust while entering, a steady breeze, then exponential decay ending exactly on the cue
          "const env=(T)=>{ const ds=C.TC-C.ST; let a=1; if(T>ds) a=Math.exp(-4*(T-ds)/C.ST)*(1-c01((T-C.TC)/0.04)); return a*(1+0.5*Math.exp(-T*2.5)); };"
          "const st=(T,i)=>{ const a=(i+0.5)*sw; const A0=C.AMP*C.H*env(T); const pf=C.P?(0.18+0.82*a/AX):(0.55+0.45*Math.sin(Math.PI*a/AX)); const ph=2*Math.PI*(a/LAM-FREQ*T)+C.PH_[i]*0.6;"
          " const dsp=A0*pf*Math.sin(ph); const sl=A0*pf*(2*Math.PI/LAM)*Math.cos(ph); const rot=cl(sl*0.9,-0.0698,0.0698); const zc=Math.cos(ph+0.8)*c01(A0/(C.AMP*C.H+1e-6));"
          " return {a:a,dsp:dsp,rot:rot,fs:1-0.05*Math.abs(zc)*pf,shade:zc*pf}; };"
          "const draw=(T)=>{ poster(); g.setTransform(1,0,0,1,0,0); g.fillStyle=C.BG; g.fillRect(0,0,C.W,C.H);"
          " const wl=g.createLinearGradient(0,0,0,C.H); wl.addColorStop(0,C.DARK?'rgba(255,255,255,0.05)':'rgba(255,255,255,0.35)'); wl.addColorStop(1,C.DARK?'rgba(0,0,0,0.25)':'rgba(0,0,0,0.06)'); g.fillStyle=wl; g.fillRect(0,0,C.W,C.H);"
          " const ent=eo(T/0.45); const oy=(1-ent)*(C.P?-90:-50); const cz=1+0.022*c01((T-C.TC)/Math.max(0.5,C.D-C.TC)); const snap=(T>=C.TC&&T<C.TC+1/30)?1.004:1;"
          " g.save(); g.translate(C.W/2,C.H/2); g.scale(cz*snap,cz*snap); g.translate(-C.W/2,-C.H/2+oy); g.globalAlpha=c01(T/0.2);"
          # shadow from the state 3 frames ago
          " shg.setTransform(1,0,0,1,0,0); shg.clearRect(0,0,shc.width,shc.height); shg.fillStyle='#000';"
          " for(let i=0;i<C.N;i++){ const S=st(T-0.1,i); shg.save(); shg.scale(0.5,0.5);"
          "  if(C.P){ shg.translate(C.PX+C.PW/2+S.dsp+20,C.PY+S.a+26); shg.rotate(S.rot); shg.fillRect(-C.PW/2,-sw*S.fs/2-0.5,C.PW,sw*S.fs+1); }"
          "  else { shg.translate(C.PX+S.a+20,C.PY+C.PH/2+S.dsp+26); shg.rotate(S.rot); shg.fillRect(-sw*S.fs/2-0.5,-C.PH/2,sw*S.fs+1,C.PH); } shg.restore(); }"
          " g.save(); g.filter='blur(9px)'; g.globalAlpha=(C.DARK?0.55:0.3)*c01(T/0.2); g.drawImage(shc,0,0,C.W,C.H); g.restore(); g.filter='none';"
          # the slices
          " for(let i=0;i<C.N;i++){ const S=st(T,i); const s0=i*sw; g.save();"
          "  if(C.P){ g.translate(C.PX+C.PW/2+S.dsp,C.PY+S.a); g.rotate(S.rot); g.scale(1,S.fs); g.drawImage(pc,0,s0,C.PW,sw+0.6,-C.PW/2,-sw/2,C.PW,sw+0.6);"
          "   g.fillStyle=S.shade>0?'rgba(255,255,255,'+(0.16*S.shade).toFixed(3)+')':'rgba(0,0,0,'+(-0.24*S.shade).toFixed(3)+')'; g.fillRect(-C.PW/2,-sw/2,C.PW,sw+0.6); }"
          "  else { g.translate(C.PX+S.a,C.PY+C.PH/2+S.dsp); g.rotate(S.rot); g.scale(S.fs,1); g.drawImage(pc,s0,0,sw+0.6,C.PH,-sw/2,-C.PH/2,sw+0.6,C.PH);"
          "   g.fillStyle=S.shade>0?'rgba(255,255,255,'+(0.16*S.shade).toFixed(3)+')':'rgba(0,0,0,'+(-0.24*S.shade).toFixed(3)+')'; g.fillRect(-sw/2,-C.PH/2,sw+0.6,C.PH); }"
          "  g.restore(); }"
          # after the snap: a light sweep across the taut paper
          " if(T>C.TC){ const u=c01((T-C.TC-0.05)/1.4); if(u>0&&u<1){ const gx=C.PX-C.PW*0.3+u*C.PW*1.6; const sh=g.createLinearGradient(gx-180,C.PY,gx+180,C.PY+260); sh.addColorStop(0,'rgba(255,255,255,0)'); sh.addColorStop(0.5,'rgba(255,255,255,0.16)'); sh.addColorStop(1,'rgba(255,255,255,0)'); g.fillStyle=sh; g.fillRect(C.PX,C.PY,C.PW,C.PH); } }"
          # the rod (9:16) or two pins (16:9)
          " g.globalAlpha=1; if(C.P){ const rg=g.createLinearGradient(0,C.PY-16,0,C.PY+6); rg.addColorStop(0,'#d9dde3'); rg.addColorStop(0.5,'#7d838c'); rg.addColorStop(1,'#3c4048'); g.fillStyle=rg; g.fillRect(C.PX-30,C.PY-16,C.PW+60,20); g.fillStyle='rgba(0,0,0,0.25)'; g.fillRect(C.PX-30,C.PY+4,C.PW+60,5); }"
          " else { for(const xx of [C.PX+40,C.PX+C.PW-40]){ const S=st(T,Math.min(C.N-1,Math.floor((xx-C.PX)/sw))); const yy=C.PY+C.PH/2+S.dsp-C.PH/2+30; const rg=g.createRadialGradient(xx-4,yy-4,1,xx,yy,13); rg.addColorStop(0,'#fff'); rg.addColorStop(0.4,C.ACC); rg.addColorStop(1,'#000'); g.fillStyle=rg; g.beginPath(); g.arc(xx,yy,12,0,Math.PI*2); g.fill(); } }"
          " g.restore(); };")
    _driver(X, s, t, d, js)
    X.sfx(t + 0.15, "whoosh_soft", 0.3, at="hit")
    X.sfx(land, "paper", 0.45, at="hit")


# ================================================================================================ silver_ribbon
TONES = {
    "silver": ("#2b3038", "#8b939e", "#f6f8fb", "#5c636d"),
    "gold": ("#4a300a", "#b7862c", "#fff2c8", "#7a5717"),
    "ink": ("#0c0c0e", "#4a4b50", "#d8d9de", "#26272b"),
}

SR_CSS = r"""
.o7-root .sr-txt { position:absolute; text-align:center; font-family:var(--f-display); font-weight:900; line-height:1.16; color:var(--sr-ink); }
.o7-root .sr-txt .sl { display:block; white-space:nowrap; }
.o7-root .sr-txt .kw { display:inline-block; color:var(--sr-hl); margin:0 .6em; }
"""


def silver_ribbon(X, cid, t, d, p):
    """流银缎带 Silver ribbon: a thick liquid-metal ribbon (5-band mirror gradient across its width, brightness from its
    tangent against a light, bands that slide along it at their own speed) spirals in around the words while twisting
    (0–1 s), contracts into a closed ellipse (1–1.4 s), and on the cue splits at 12 o'clock — the halves slide apart into
    two brackets either side of the key word. 9:16: a tall ellipse around a 2–3-line stack, its reflection on a glossy
    floor to the bottom edge; 16:9: a wide ellipse around one line."""
    F_ = "silver_ribbon"
    P = X.portrait
    W, H = X.W, X.H
    pal, mark, bg, dark = _style_bits(X, p)
    text = str(p.get("text") or "").strip()
    if not text:
        A.need(F_, t, p, ["text（缎带围住的话，竖屏可用 | 分 2–3 行）"])
        text = "—"
    hl = str(p.get("hl") or "").strip()
    if hl and hl not in text.replace("|", ""):
        _err(F_, f"`hl` = {hl!r} 不在 text 里；写 text 里的一个词")
    if FT.text_size(text) > 24:
        _err(F_, f"`text` 最多 24 个字，现在是 {FT.text_size(text)} 个（两个英文字母算一个）")
    tone = A.choice(F_, p, "tone", tuple(TONES), "silver")
    if P:
        px, tl = _split(text, 560, 132, 96, 3)
        if len(A.strip(text).replace("|", "")) > 15:
            px, tl = _fit(text.replace("|", ""), 620, 110, 96, 4)
            tl = _ellipsize(tl, 620, px)
        cy = 800.0
    else:
        if "|" in text:
            px, tl = _split(text, 1300, 150, 100, 3)
        else:
            px, tl = _split(text, 1300, 170, 100, 1 if len(A.strip(text)) <= 12 else 2)
        cy = 520.0
    if hl and not any(hl in ln for ln in tl):
        # the key word was broken across lines by the fit: put it on its own line
        full = "".join(tl).replace("…", "")
        k = full.find(hl)
        if k < 0:
            full = A.strip(text).replace("|", "")
            k = full.find(hl)
        wrap = (620 if len(full) > 15 else 560) if P else 1300
        pre = full[:k].strip()
        post = full[k + len(hl):].strip()
        rebuilt = []
        for part in (pre, None, post):
            if part is None:
                rebuilt.append(hl)
            elif part:
                rebuilt += FT.fit_text(part, wrap, 9999, px, px, lh=1.16, max_lines=4).lines
        tl = _ellipsize(rebuilt[:5] if P else ["".join(rebuilt)], wrap, px)
    kwpx = px
    if P:
        # 9:16: the key word gets its own, larger line (≥ 150 px when it fits 660 px); the rest stays at px
        if hl:
            rows = []
            for ln in tl:
                if hl in ln and ln.strip() != hl:
                    k = ln.index(hl)
                    if ln[:k].strip():
                        rows.append(ln[:k].strip())
                    rows.append(hl)
                    if ln[k + len(hl):].strip():
                        rows.append(ln[k + len(hl):].strip())
                else:
                    rows.append(ln)
            tl = rows[:5]
            kwpx = max(px, min(170.0, 660.0 / max(0.5, FT.width(A.strip(hl)))))
        if len(tl) >= 4:
            px = min(px, 104.0)
    heights = [(kwpx if (hl and ln.strip() == hl and P) else px) * 1.16 for ln in tl]
    tw = max(FT.width(A.strip(ln)) * (kwpx if (hl and ln.strip() == hl and P) else px) + ((1.2 * px) if (hl and hl in ln and not P) else 0) for ln in tl)
    th = sum(heights)
    rib = 0.075 * min(W, H)
    if P:
        cy = 860.0
        rx = 480 - rib / 2
        ry = 440 - rib / 2
    else:
        rx = min(W / 2 - 60 - rib / 2, max(tw / 2 + 220, 560))
        ry = min(H / 2 - 50 - rib / 2, max(th / 2 + 170, 330))
    ink = pal.get("fg", "#111")
    hlc = mark
    html_lines = ""
    for ln in tl:
        if P and hl and ln.strip() == hl:
            html_lines += f'<span class="sl" style="font-size:{kwpx:.0f}px"><span class="kw" style="margin:0">{_esc(hl)}</span></span>'
        elif hl and hl in ln:
            k = ln.index(hl)
            html_lines += f'<span class="sl">{_esc(ln[:k])}<span class="kw">{_esc(hl)}</span>{_esc(ln[k + len(hl):])}</span>'
        else:
            html_lines += f'<span class="sl">{_esc(ln)}</span>'
    box_w = int(tw + 40)
    txt = (f'<div class="sr-txt" style="left:{W / 2 - box_w / 2:.0f}px; top:{cy - th / 2:.0f}px; width:{box_w}px; font-size:{px:.0f}px">{html_lines}</div>')
    # light grounds get a harder chrome: near-black and pure-white bands, plus a thin warm band from the accent
    tones = list(TONES[tone])
    if not dark and tone != "ink":
        tones = [_mix(tones[0], "#000000", 0.35), tones[1], "#ffffff", tones[3]]
    warm = _mix(pal.get("accent", "#e2321f"), "#ffffff", 0.35)
    land = _cue(X, p, t, t + min(2.0, max(1.6, d * 0.4)))
    land = max(t + 1.5, min(land, t + d - 0.8))
    C = {"W": W, "H": H, "P": 1 if P else 0, "CX": W / 2, "CY": cy, "RX": round(rx, 1), "RY": round(ry, 1), "RW": round(rib, 1),
         "TONE": tones, "WARM": warm, "TC": round(land - t, 3), "D": round(d, 3), "DARK": 1 if dark else 0, "BG": bg,
         "ACC": pal.get("accent", "#e2321f"), "FLOOR": round(cy + ry + rib * 0.9, 1) if not P else 1380.0, "TW": round(tw, 1), "TH": round(th, 1)}
    _css(X, "fx-o7-sr", SR_CSS)
    body = (f'<div class="f2-body o7-root sr" style="--sr-ink:{ink}; --sr-hl:{hlc}">'
            f'<canvas class="o7-cv sr-bg"></canvas>{txt}<canvas class="o7-cv sr-fg"></canvas></div>')
    s, _k = A.stage(X, cid, t, d, p, body)
    js = (_cfg(C) +
          "const cb=q('.sr-bg'), cf=q('.sr-fg'); for(const c of [cb,cf]){ c.width=C.W; c.height=C.H; c.style.width=C.W+'px'; c.style.height=C.H+'px'; }"
          "const gb=cb.getContext('2d'), g=cf.getContext('2d'); const tx=q('.sr-txt'), kw=q('.kw'), sls=qa('.sr-txt .sl'); const shc=mk(C.W/2,C.H/2), shg=shc.getContext('2d');"
          "const TN=C.TONE; const hx=(h)=>[parseInt(h.slice(1,3),16),parseInt(h.slice(3,5),16),parseInt(h.slice(5,7),16)];"
          "const DK=hx(TN[0]), MD=hx(TN[1]), BR=hx(TN[2]), BK=hx(TN[3]);"
          "const mixc=(a,b,u)=>'rgb('+Math.round(a[0]+(b[0]-a[0])*u)+','+Math.round(a[1]+(b[1]-a[1])*u)+','+Math.round(a[2]+(b[2]-a[2])*u)+')';"
          # a ribbon along an ellipse arc: centre, radii, angle range, width, twist(phi) → width factor (sign = front/back), spiral factor
          "const WM=hx(C.WARM);"
          "const strip=(ctx,pts,w,tw,tex,sil)=>{ const n=pts.length-1;"
          " for(let i=0;i<n;i++){ const A0=pts[i], A1=pts[i+1]; let dx=A1[0]-A0[0], dy=A1[1]-A0[1]; const dl=Math.hypot(dx,dy)||1; dx/=dl; dy/=dl; const nx=-dy, ny=dx;"
          "  const tf=tw(A0[2]); const hw=(A0[4]==null?w:w*A0[4])/2*Math.max(0.12,Math.abs(tf)); const ex=dx*0.8, ey=dy*0.8;"
          "  const p0=[A0[0]+nx*hw-ex,A0[1]+ny*hw-ey], p1=[A1[0]+nx*hw+ex,A1[1]+ny*hw+ey], p2=[A1[0]-nx*hw+ex,A1[1]-ny*hw+ey], p3=[A0[0]-nx*hw-ex,A0[1]-ny*hw-ey];"
          "  ctx.beginPath(); ctx.moveTo(p0[0],p0[1]); ctx.lineTo(p1[0],p1[1]); ctx.lineTo(p2[0],p2[1]); ctx.lineTo(p3[0],p3[1]); ctx.closePath();"
          "  if(sil){ ctx.fill(); continue; }"
          "  const ang=Math.atan2(dy,dx); const env=0.5+0.5*Math.cos(2*(ang-0.6)); const bands=0.5+0.5*Math.cos(2*Math.PI*(A0[3]*2.2-tex)); const Lm=c01(0.2+0.5*env+0.45*bands);"
          "  const back=tf<0; const D=back?BK:DK, M=back?DK:MD, B=back?MD:BR;"
          "  const gr=ctx.createLinearGradient(A0[0]+nx*hw,A0[1]+ny*hw,A0[0]-nx*hw,A0[1]-ny*hw);"
          "  gr.addColorStop(0,mixc(D,M,0.25*Lm)); gr.addColorStop(0.17,mixc(M,B,0.55+0.45*Lm)); gr.addColorStop(0.34,mixc(D,D,0)); gr.addColorStop(0.5,mixc(D,M,0.6)); gr.addColorStop(0.6,mixc(M,B,0.35+0.65*Lm)); gr.addColorStop(0.7,mixc(WM,B,0.25*(1-Lm))); gr.addColorStop(0.78,mixc(D,M,0.3)); gr.addColorStop(1,mixc(D,M,0.5*Lm));"
          "  ctx.fillStyle=gr; ctx.fill(); } };"
          "const rib=(ctx,cx,cy,rx,ry,a0,a1,w,tw,rf,tex,sil)=>{ const len=Math.abs(a1-a0)*(rx+ry)/2; const n=Math.max(16,Math.ceil(len/7)); const pts=[];"
          " for(let i=0;i<=n;i++){ const ph=a0+(a1-a0)*i/n; const f=rf(ph); pts.push([cx+rx*f*Math.cos(ph),cy+ry*f*Math.sin(ph),ph,i/n]); } strip(ctx,pts,w,tw,tex,sil); };"
          "const tail=(ctx,px,py,dx,dy,side,u,T,w,tex,sil)=>{ if(u<=0.001) return; const ex=px+side*(70+30*Math.sin(T*0.9)), ey=C.H+140; const c1x=px+dx*160, c1y=py+dy*160, c2x=ex-side*40*Math.sin(T*1.3), c2y=lerp(py,ey,0.55);"
          " const n=40, m=Math.max(2,Math.round(n*u)); const pts=[]; for(let i=0;i<=m;i++){ const v=i/n; const a=(1-v)*(1-v)*(1-v), b=3*(1-v)*(1-v)*v, c=3*(1-v)*v*v, e=v*v*v;"
          "  pts.push([a*px+b*c1x+c*c2x+e*ex, a*py+b*c1y+c*c2y+e*ey, v*9+T*1.4, 0.5+v*0.8, 1-0.25*v]); }"
          " strip(ctx,pts,w,(ph)=>Math.cos(ph*0.5),tex,sil); };"
          "const PI=Math.PI;"
          "const draw=(T)=>{ gb.setTransform(1,0,0,1,0,0); gb.clearRect(0,0,C.W,C.H); g.setTransform(1,0,0,1,0,0); g.clearRect(0,0,C.W,C.H);"
          # the ground: a soft pool of light behind the words, a glossy floor in 9:16
          " const rg=gb.createRadialGradient(C.CX,C.CY,20,C.CX,C.CY,Math.max(C.RX,C.RY)*1.5); rg.addColorStop(0,C.DARK?'rgba(255,255,255,0.09)':'rgba(255,255,255,0.55)'); rg.addColorStop(1,'rgba(255,255,255,0)'); gb.fillStyle=rg; gb.fillRect(0,0,C.W,C.H);"
          " if(C.P){ const fl=gb.createLinearGradient(0,C.FLOOR,0,C.H); fl.addColorStop(0,C.DARK?'rgba(255,255,255,0.07)':'rgba(0,0,0,0.07)'); fl.addColorStop(1,C.DARK?'rgba(0,0,0,0.3)':'rgba(0,0,0,0.02)'); gb.fillStyle=fl; gb.fillRect(0,C.FLOOR,C.W,C.H-C.FLOOR); gb.fillStyle=C.DARK?'rgba(255,255,255,0.18)':'rgba(0,0,0,0.12)'; gb.fillRect(0,C.FLOOR,C.W,2); }"
          # text entrance and the key word frame
          " sls.forEach((e,i)=>{ const u=eo((T-0.15-i*0.07)/0.55); e.style.opacity=u.toFixed(3); e.style.transform='translateY('+((1-u)*26).toFixed(1)+'px)'; });"
          " const sp=e5((T-C.TC)/0.55); if(kw){ const pu=Math.sin(PI*c01((T-C.TC-0.15)/0.4)); kw.style.transform='scale('+(1+0.05*pu).toFixed(4)+')'; }"
          " const tex=T*0.42+0.25*ss(C.TC,C.TC+3,T)*(T-C.TC); const cam=1+0.035*ss(C.TC,C.D,T); const body=R.querySelector('.sr'); if(body){ body.style.transformOrigin='50% '+(C.CY/C.H*100).toFixed(1)+'%'; body.style.transform='scale('+cam.toFixed(4)+')'; }"
          " const segs=[], tails=[];"
          " if(T<C.TC){ const u1=c01(T/1.0), u2=ss(1.0,1.4,T); const head=PI+2.5*PI*ei(u1); const len=lerp(0.45*PI,2*PI,ss(0,1.4,T)); let a1=head, a0=Math.max(PI,head-len); if(u2>0){ a1=lerp(head,3.5*PI,u2); a0=lerp(a0,1.5*PI,u2); }"
          "  const rf=(ph)=>1+0.42*(1-c01((ph-PI)/(2.5*PI)))*(1-u2)+0.012*Math.sin(T*3+ph*2); const tw=(ph)=>lerp(Math.cos(0.9*(ph-PI)-T*2.2),1,u2*0.9+0.1*u2);"
          "  const ent=c01(T/0.12); if(a1>a0+0.01) segs.push([C.CX,C.CY,C.RX,C.RY,a0,a1,C.RW*ent,tw,rf]); }"
          " else { let kx0=C.CX-60, kx1=C.CX+60, ky=C.CY, kh=120; if(!kw){ kx0=C.CX-C.TW/2; kx1=C.CX+C.TW/2; ky=C.CY; kh=Math.min(C.TH,C.RY*1.2); } if(kw&&tx){ kx0=tx.offsetLeft+kw.offsetLeft+(kw.offsetParent===tx?0:kw.parentElement.offsetLeft); kx1=kx0+kw.offsetWidth; ky=tx.offsetTop+kw.offsetTop+(kw.offsetParent===tx?0:kw.parentElement.offsetTop)+kw.offsetHeight/2; kh=kw.offsetHeight; }"
          "  const br_=1+0.04*Math.sin((T-C.TC)*2.4)*ss(C.TC+0.5,C.TC+1.2,T); const th=lerp(PI/2,C.P?1.0:1.0,sp); const one=(ph)=>1; const flat=(ph)=>1;"
          "  if(C.P){ const bry=(C.RY+C.RW*0.1)/Math.sin(1.0)*br_, brx=210, w=lerp(C.RW,C.RW*0.82,sp); const lx=60+C.RW*0.41+brx, rx_=C.W-60-C.RW*0.41-brx;"
          "   const L=[lerp(C.CX,lx,sp),C.CY,lerp(C.RX,brx,sp),lerp(C.RY,bry,sp)], Rr=[lerp(C.CX,rx_,sp),C.CY,lerp(C.RX,brx,sp),lerp(C.RY,bry,sp)];"
          "   segs.push([L[0],L[1],L[2],L[3],PI-th,PI+th,w,flat,one]); segs.push([Rr[0],Rr[1],Rr[2],Rr[3],-th,th,w,flat,one]);"
          "   const tu=e5((T-C.TC-0.15)/0.9); const a=PI-th; const bxL=L[0]+L[2]*Math.cos(a), byL=L[1]+L[3]*Math.sin(a); const bxR=Rr[0]+Rr[2]*Math.cos(th), byR=Rr[1]+Rr[3]*Math.sin(th);"
          "   tails.push([bxL,byL,0.35,0.94,1,tu,w]); tails.push([bxR,byR,-0.35,0.94,-1,tu,w]); }"
          "  else { const brx=kh*0.3, bry=kh*0.66*br_, gap=kh*0.22*br_, w=lerp(C.RW,Math.max(14,C.RW*0.58),sp);"
          "  segs.push([lerp(C.CX,kx0-gap+brx*0.2,sp),lerp(C.CY,ky,sp),lerp(C.RX,brx,sp),lerp(C.RY,bry,sp),PI-th,PI+th,w,flat,one]);"
          "  segs.push([lerp(C.CX,kx1+gap-brx*0.2,sp),lerp(C.CY,ky,sp),lerp(C.RX,brx,sp),lerp(C.RY,bry,sp),-th,th,w,flat,one]); } }"
          # shadow, reflection, ribbon
          " shg.setTransform(0.5,0,0,0.5,0,0); shg.clearRect(0,0,C.W,C.H); shg.fillStyle='#000'; for(const S of segs) rib(shg,...S,tex,true); for(const Q of tails) tail(shg,Q[0],Q[1],Q[2],Q[3],Q[4],Q[5],T,Q[6],tex,true);"
          " g.save(); g.filter='blur(10px)'; g.globalAlpha=C.DARK?0.6:0.28; g.drawImage(shc,0,C.RW*0.35,C.W,C.H); g.restore(); g.filter='none';"
          " for(const Q of tails) tail(g,Q[0],Q[1],Q[2],Q[3],Q[4],Q[5],T,Q[6],tex,false); for(const S of segs) rib(g,...S,tex,false);"
          " if(C.P){ gb.save(); gb.beginPath(); gb.rect(0,C.FLOOR,C.W,C.H-C.FLOOR); gb.clip(); gb.translate(0,2*C.FLOOR); gb.scale(1,-1); gb.globalAlpha=C.DARK?0.24:0.2; for(const S of segs) rib(gb,...S,tex,false); gb.restore();"
          "  const fm=gb.createLinearGradient(0,C.FLOOR,0,C.H); fm.addColorStop(0,C.BG+'00'); fm.addColorStop(1,C.BG+'99'); gb.fillStyle=fm; gb.fillRect(0,C.FLOOR+2,C.W,C.H-C.FLOOR); }"
          # the split flash at 12 o'clock
          " const fl=Math.exp(-Math.max(0,T-C.TC)/0.12)*(T>=C.TC?1:0); if(fl>0.02){ const top=C.CY-C.RY; const rg2=g.createRadialGradient(C.CX,top,2,C.CX,top,C.RW*1.1); rg2.addColorStop(0,'rgba(255,255,255,'+(0.75*fl).toFixed(3)+')'); rg2.addColorStop(1,'rgba(255,255,255,0)'); g.fillStyle=rg2; g.fillRect(C.CX-C.RW*3,top-C.RW*3,C.RW*6,C.RW*6); }"
          "};")
    _driver(X, s, t, d, js)
    X.sfx(t + 0.1, "whoosh", 0.3, at="hit")
    X.sfx(t + 1.35, "whoosh_soft", 0.25, at="hit")
    X.sfx(land, "click", 0.45, at="hit")


# ================================================================================================ moire_lens
def moire_lens(X, cid, t, d, p):
    """摩尔纹透镜 Moiré lens: two fields of hairlines (one ink at 30–45% on a tinted ground) beat against each other — B is
    rotated `angle`° and drifts 0.2°/s. The word is hidden in field A: inside its glyphs the lines are shifted half a
    pitch, so out of the lens it only shows as a faint kink in the interference. A lens glides in on an S path (1.6 s,
    landing on the cue); inside it everything is magnified 1.8× and B's rotation is cancelled, so the two fields lock
    and the word decodes; on landing the rim brightens once and the word sharpens from 0.6 to 1. 9:16: the field fills
    the frame below the title to the bottom edge and the lens rises through it; 16:9: lateral travel."""
    F_ = "moire_lens"
    P = X.portrait
    W, H = X.W, X.H
    pal, mark, bg, dark = _style_bits(X, p)
    word = str(p.get("text") or p.get("word") or p.get("value") or "").strip()
    if not word:
        A.need(F_, t, p, ["text（藏在纹里、被透镜放大的词或数字，≤ 6 个字）"])
        word = "?"
    if len(A.strip(word)) > 6:
        _err(F_, f"`text` 最多 6 个字（要放进透镜里），现在是 {len(A.strip(word))} 个：{word!r}")
    title = str(p.get("title") or "").strip()
    label = str(p.get("label") or p.get("unit") or "").strip()
    pitch = _num_param(F_, p, "pitch", 6, 4, 14)
    angle = _num_param(F_, p, "angle", 4, 1, 12)
    lens = _num_param(F_, p, "lens", 0.72 if P else 0.46, 0.25, 0.76 if P else 0.6)
    path = A.choice(F_, p, "path", ("s", "arc"), "s")
    D = lens * min(W, H)
    MAG = 1.8
    # the word, magnified, fills ~78% of the lens width and ≤ 46% of its height
    ww = 0.0
    for ch in word:
        ww += 0.6 if ch.isdigit() else (0.3 if ch in ".,:" else FT.width(ch))
    fmag = min(D * 0.84 / max(0.6, ww), D * 0.5 / 0.75)
    fbase = fmag / MAG
    if P:
        lx, ly = 540.0, 790.0          # lens and label end above y 1272: a two-line caption starts at 1300
        field_top = 0.0
        x0s, y0s = 420.0, 2150.0
        title_box = (60, 236, 900)
    else:
        lx, ly = 1180.0, 580.0
        field_top = 250.0
        x0s, y0s = 230.0, 880.0
        title_box = (120, 98, 1400)
    title_html = ""
    if title:
        tpx, tls = _split(title, title_box[2], 110 if P else 84, 96 if P else 60, 2, 1.18)
        plate = "background:var(--bg); padding:8px 22px 12px; box-shadow:0 6px 24px rgba(0,0,0,.18);" if P else ""
        title_html = (f'<div class="o7-t mt-ti" style="left:{title_box[0]}px; top:{title_box[1]}px; font-size:{tpx:.0f}px; color:var(--fg); {plate}">'
                      + "".join(f'<span class="sl">{_esc(x)}</span>' for x in tls) + "</div>")
    label_html = ""
    if label:
        lw = 900 if P else 760
        lpx, lls = _split(label, lw, 56 if P else 42, 44 if P else 34, 2, 1.25)
        ltop = ly + D / 2 + (22 if P else 24)
        lim = 1272 if P else 930
        ltop = min(ltop, lim - lpx * 1.25 * len(lls))
        lplate = ' style="background:var(--bg); padding:2px 18px 6px; display:inline-block"' if P else ""
        label_html = (f'<div class="o7-l mt-lb" style="left:{lx - lw / 2:.0f}px; width:{lw}px; text-align:center; top:{ltop:.0f}px; font-size:{lpx:.0f}px; color:var(--fg)">'
                      + "".join(f'<span class="sl"><span{lplate}>{_esc(x)}</span></span>' for x in lls) + "</div>")
    ground = _mix(bg, pal.get("accent", "#e2321f"), 0.07 if not dark else 0.1)
    ink = pal.get("fg", "#111")
    land = _cue(X, p, t, t + min(2.4, max(1.9, d * 0.45)))
    land = max(t + (2.3 if P else 1.9), min(land, t + d - 0.8))
    C = {"W": W, "H": H, "P": 1 if P else 0, "PI": pitch, "ANG": angle, "D": round(D, 1), "MAG": MAG, "LX": lx, "LY": ly,
         "X0": x0s, "Y0": y0s, "PATH": path, "FT": round(field_top, 1), "WORD": word, "FB": round(fbase, 1),
         "GR": ground, "BG": bg, "INK": ink, "IA": 0.34 if dark else 0.42, "ACC": mark, "TC": round(land - t, 3), "DUR": round(d, 3),
         "DARK": 1 if dark else 0}
    body = (f'<div class="f2-body o7-root ml">{_fonts_html([word])}{_canvas()}{title_html}{label_html}</div>')
    _css(X, None, "")
    s, _k = A.stage(X, cid, t, d, p, body)
    js = (_cfg(C) +
          "const cv=q('.o7-cv'); cv.width=C.W; cv.height=C.H; cv.style.width=C.W+'px'; cv.style.height=C.H+'px'; const g=cv.getContext('2d');"
          "const lb=q('.mt-lb'), ti=q('.mt-ti'); const FH=C.H-C.FT;"
          "let A0=null, A1=null, MK=null, key=''; const MG=520, FH2=FH+2*MG;"
          "const font=()=>'900 '+C.FB+'px '+FAM('num');"
          # field A (with the word hidden in its phase) and field A1 (plain lines): built once the font is ready
          "const build=()=>{ const k=font()+'|'+(document.fonts?document.fonts.check(font(),C.WORD):1); if(k===key&&A0) return; key=k;"
          " A1=mk(C.W,FH2); const a1=A1.getContext('2d'); a1.fillStyle=C.INK; for(let y=0;y<FH2;y+=C.PI){ a1.fillRect(0,y,C.W,C.PI/2); }"
          " const A2=mk(C.W,FH2), a2=A2.getContext('2d'); a2.fillStyle=C.INK; for(let y=C.PI/2;y<FH2;y+=C.PI){ a2.fillRect(0,y,C.W,C.PI/2); }"
          " MK=mk(C.W,FH2); const m=MK.getContext('2d'); m.font=font(); m.textAlign='center'; m.textBaseline='middle'; m.fillStyle='#000'; m.fillText(C.WORD,C.LX,C.LY-C.FT+MG);"
          " a2.globalCompositeOperation='destination-in'; a2.drawImage(MK,0,0);"
          " A0=mk(C.W,FH2); const a0=A0.getContext('2d'); a0.drawImage(A1,0,0); a0.globalCompositeOperation='destination-out'; a0.drawImage(MK,0,0); a0.globalCompositeOperation='source-over'; a0.drawImage(A2,0,0); };"
          "const fieldB=(ctx,ang,off,pitch,cx,cy)=>{ ctx.save(); ctx.translate(cx,cy); ctx.rotate(ang); const Rr=Math.hypot(C.W,C.H); ctx.fillStyle=C.INK; for(let y=-Rr+off%pitch;y<Rr;y+=pitch){ ctx.fillRect(-Rr,y,2*Rr,pitch/2); } ctx.restore(); };"
          "const TRV=C.P?2.2:1.6;"
          "const lensPos=(T)=>{ const st=C.TC-TRV; const u=ei(c01((T-st)/TRV)); let x, y;"
          " if(C.P){ y=C.Y0+(C.LY-C.Y0)*u-Math.sin(u*Math.PI)*900*(1-u*0.2); const sw=Math.sin(u*Math.PI*(C.PATH==='s'?2:1))*(C.PATH==='s'?1:-1); x=lerp(C.X0,C.LX,u)+sw*150*(1-u*0.5); }"
          " else { x=lerp(C.X0,C.LX,u); y=lerp(C.Y0,C.LY,u); const sw=Math.sin(u*Math.PI*(C.PATH==='s'?2:1))*(C.PATH==='s'?1:-1); y+=sw*150*(1-u*0.3); }"
          # after landing the lens keeps floating a few pixels: the word slides against the rim like in a real one
          " const a=c01((T-C.TC)/1.2), w=T-C.TC; x+=16*a*Math.sin(w*1.1); y+=9*a*Math.sin(w*0.8); return [x,y,T<st?0:1]; };"
          "const draw=(T)=>{ build(); g.setTransform(1,0,0,1,0,0); g.fillStyle=C.BG; g.fillRect(0,0,C.W,C.H); g.fillStyle=C.GR; g.fillRect(0,C.FT,C.W,FH);"
          " const fe=c01(T/0.4); const ang=(C.ANG+0.2*T+0.35*Math.sin(T*0.7))*Math.PI/180; const off=T*7;"
          " g.save(); g.beginPath(); g.rect(0,C.FT,C.W,FH); g.clip(); g.globalAlpha=C.IA*fe; g.drawImage(A0,0,C.FT-MG); fieldB(g,ang,off,C.PI,C.W/2,C.FT+FH/2); g.restore();"
          # fade the field into the ground at its top edge
          " if(C.FT>0){ const fg=g.createLinearGradient(0,C.FT,0,C.FT+90); fg.addColorStop(0,C.BG); fg.addColorStop(1,C.BG+'00'); g.fillStyle=fg; g.fillRect(0,C.FT,C.W,90); }"
          # the lens
          " const lp=lensPos(T); const r=C.D/2; const st=C.TC-TRV; const lin=eo((T-st)/0.35); if(lin>0.001){ const cx=lp[0], cy=lp[1]; const rr=r*(0.9+0.1*lin);"
          "  g.save(); g.globalAlpha=0.35*lin; g.fillStyle='#000'; g.filter='blur(16px)'; g.beginPath(); g.arc(cx+14,cy+22,rr,0,Math.PI*2); g.fill(); g.restore(); g.filter='none';"
          "  g.save(); g.beginPath(); g.arc(cx,cy,rr,0,Math.PI*2); g.clip(); g.globalAlpha=lin; g.fillStyle=C.GR; g.fillRect(cx-rr,cy-rr,2*rr,2*rr);"
          "  g.translate(cx,cy); g.scale(C.MAG,C.MAG); g.translate(-cx,-cy); g.globalAlpha=C.IA*1.5*lin; g.drawImage(A0,0,C.FT-MG); g.drawImage(A1,0,C.FT-MG);"
          "  const sh=c01((T-C.TC)/0.3); g.globalAlpha=lin*(0.6+0.4*sh)*(c01(1-Math.hypot(cx-C.LX,cy-C.LY)/(r*1.2))*0.55+0.45*sh);"
          "  g.font=font(); g.textAlign='center'; g.textBaseline='middle'; g.fillStyle=C.ACC; g.fillText(C.WORD,C.LX,C.LY); g.restore();"
          # inner shadow, glass highlight, 2 px rim (brightens once on landing)
          "  g.save(); const ig=g.createRadialGradient(cx,cy,rr*0.72,cx,cy,rr); ig.addColorStop(0,'rgba(0,0,0,0)'); ig.addColorStop(1,'rgba(0,0,0,'+(0.3*lin).toFixed(3)+')'); g.fillStyle=ig; g.beginPath(); g.arc(cx,cy,rr,0,Math.PI*2); g.fill();"
          "  const hg=g.createLinearGradient(cx-rr,cy-rr,cx,cy); hg.addColorStop(0,'rgba(255,255,255,'+(0.22*lin).toFixed(3)+')'); hg.addColorStop(1,'rgba(255,255,255,0)'); g.fillStyle=hg; g.beginPath(); g.arc(cx,cy,rr*0.94,Math.PI*1.05,Math.PI*1.65); g.arc(cx,cy,rr*0.7,Math.PI*1.65,Math.PI*1.05,true); g.closePath(); g.fill();"
          "  const fl=T>=C.TC?Math.exp(-(T-C.TC)/0.25):0; g.lineWidth=2+3*fl; g.strokeStyle='rgba(255,255,255,'+((0.75+0.25*fl)*lin).toFixed(3)+')'; g.beginPath(); g.arc(cx,cy,rr,0,Math.PI*2); g.stroke();"
          "  if(fl>0.02){ g.lineWidth=10; g.strokeStyle='rgba(255,255,255,'+(0.25*fl).toFixed(3)+')'; g.beginPath(); g.arc(cx,cy,rr+5,0,Math.PI*2); g.stroke(); }"
          "  g.lineWidth=1.5; g.strokeStyle='rgba(0,0,0,'+(0.35*lin).toFixed(3)+')'; g.beginPath(); g.arc(cx,cy,rr+2,0,Math.PI*2); g.stroke(); g.restore(); }"
          " if(ti){ const u=eo(T/0.5); ti.style.opacity=u.toFixed(3); ti.style.transform='translateY('+((1-u)*20).toFixed(1)+'px)'; }"
          " if(lb){ const u=eo((T-C.TC-0.1)/0.45); lb.style.opacity=u.toFixed(3); lb.style.transform='translateY('+((1-u)*18).toFixed(1)+'px)'; } };")
    _driver(X, s, t, d, js)
    X.sfx(t + C["TC"] - (2.2 if P else 1.6), "whoosh_soft", 0.3, at="hit")
    X.sfx(land, "click", 0.45, at="hit")


# ================================================================================================ photo_ripple
def photo_ripple(X, cid, t, d, p):
    """照片涟漪 Photo ripple: a drop lands on the photo and 2–4 refractive rings spread (radius 0 → 80% of the
    diagonal, 1.4 s, ease-out). Every pixel is displaced along the radius by the slope of the rings' height field;
    the leading edge of each ring gets a thin specular highlight and the trailing edge darkens (both from that slope),
    strength decays with radius and time. When the last ring passes the key subject it stays brightened +6% for
    0.5 s; the number and label land then. 9:16: drop in the upper third; 16:9: centre-left."""
    F_ = "photo_ripple"
    P = X.portrait
    W, H = X.W, X.H
    pal, mark, bg, dark = _style_bits(X, p)
    media = p.get("image") or p.get("media")
    if not media:
        A.need(F_, t, p, ["image（一张照片，涟漪在它上面荡开）"])
    url = _media_url(X, F_, media, "image") if media else None
    rings = int(round(_num_param(F_, p, "rings", 3, 1, 4)))
    strength = _num_param(F_, p, "strength", 0.025, 0.005, 0.08)
    focus = p.get("focus") or {}
    if not isinstance(focus, dict):
        _err(F_, "`focus` 写 {\"x\": 0.5, \"y\": 0.3}（照片裁切时对准的位置，0–1）")
    fx = float(focus.get("x", 0.5))
    fy = float(focus.get("y", 0.4))
    # drop point and subject: in picture coordinates (0–1 of the photo), so the same spot works in both aspects
    def _pt(key, dflt):
        v = p.get(key)
        if v is None:
            return None
        if isinstance(v, dict):
            v = (v.get("x"), v.get("y"))
        try:
            x, y = float(v[0]), float(v[1])
        except Exception:  # noqa: BLE001
            _err(F_, f"`{key}` 写 {{\"x\": 0.5, \"y\": 0.3}}（照片上的位置，0–1）")
        if not (0 <= x <= 1 and 0 <= y <= 1):
            _err(F_, f"`{key}` 的 x、y 要在 0–1 之间，现在是 {x}, {y}")
        return [x, y]
    drop = None
    if p.get("x") is not None or p.get("y") is not None:
        drop = _pt("xy", None) if False else [float(p.get("x", 0.5)), float(p.get("y", 0.3))]
        if not (0 <= drop[0] <= 1 and 0 <= drop[1] <= 1):
            _err(F_, f"`x`、`y` 要在 0–1 之间（照片上的位置），现在是 {drop}")
    subj = _pt("subject", None)
    value = p.get("value")
    unit = str(p.get("unit") or "")
    label = str(p.get("label") or "").strip()
    title = str(p.get("title") or "").strip()
    vtxt = ""
    if value is not None and value != "":
        vtxt = str(value)
        if len(A.strip(vtxt)) > 7:
            _err(F_, f"`value` 最多 7 个字符，现在是 {vtxt!r}")
    html = ""
    if title:
        tpx, tls = _split(title, 880 if P else 1100, 110 if P else 84, 96 if P else 60, 2)
        html += (f'<div class="o7-t pr-ti" style="left:{80 if P else 120}px; top:{250 if P else 90}px; font-size:{tpx:.0f}px; color:#fff; text-shadow:0 3px 18px rgba(0,0,0,.55)">'
                 + "".join(f'<span class="sl">{_esc(x)}</span>' for x in tls) + "</div>")
    lpx, lls = (_split(label, 860 if P else 640, 54 if P else 42, 44 if P else 34, 2, 1.25) if label else (0, []))
    if vtxt:
        npx = 230 if P else 200
        nw = FT.width(vtxt) * npx + (FT.width(unit) * npx * 0.36 if unit else 0)
        room = 860 if P else W - 90 - 1150
        if nw > room:
            npx = max(150, npx * room / nw)
            if npx < (200 if P else 160):
                _warn(f"{F_}: value {vtxt!r} is long; key number drawn at {npx:.0f}px")
        upx = max(56 if P else 44, npx * 0.32)
        if P:
            nleft, nbot = 80, 1330 - (lpx * 1.25 * len(lls) + 20 if lls else 0)
        else:
            nleft, nbot = 1150, 640
        ntop = nbot - npx * 0.98
        html += (f'<div class="o7-n pr-n" style="left:{nleft}px; top:{ntop:.0f}px; font-size:{npx:.0f}px; color:#fff; text-shadow:0 4px 24px rgba(0,0,0,.5)">'
                 f'{_esc(vtxt)}<span class="u" style="font-size:{upx:.0f}px; margin-left:{upx * 0.2:.0f}px">{_esc(unit)}</span></div>')
        if lls:
            html += (f'<div class="o7-l pr-lb" style="left:{nleft}px; top:{nbot + 14:.0f}px; font-size:{lpx:.0f}px; color:#fff; text-shadow:0 2px 12px rgba(0,0,0,.6)">'
                     + "".join(f'<span class="sl">{_esc(x)}</span>' for x in lls) + "</div>")
    elif lls:
        top = (1330 - lpx * 1.25 * len(lls)) if P else 860
        html += (f'<div class="o7-l pr-lb" style="left:{80 if P else 120}px; top:{top:.0f}px; font-size:{lpx:.0f}px; color:#fff; text-shadow:0 2px 12px rgba(0,0,0,.6)">'
                 + "".join(f'<span class="sl">{_esc(x)}</span>' for x in lls) + "</div>")
    # soft dark patches right behind the number and behind its label: white type stays readable on a bright part of the
    # photo, and a face next to it stays bright
    patches = []

    def patch(x, y, w, h, rx, ry):
        patches.append(f"radial-gradient(ellipse {w / 2 + rx:.0f}px {h / 2 + ry:.0f}px at {x + w / 2:.0f}px {y + h / 2:.0f}px, "
                       "rgba(0,0,0,.6), rgba(0,0,0,.48) 45%, rgba(0,0,0,.18) 75%, transparent)")

    if vtxt:
        num_w = FT.width(vtxt) * npx + (FT.width(unit) * upx * 1.2 if unit else 0)
        patch(nleft, ntop, num_w, npx, 100, 80)
    if lls:
        lab_w = max(FT.width(x) * lpx for x in lls)
        lab_h = lpx * 1.25 * len(lls)
        if vtxt:
            patch(nleft, nbot + 14, lab_w, lab_h, 150, 80)
        else:
            patch(80 if P else 120, top, lab_w, lab_h, 150, 80)
    shade = "background:" + ", ".join(patches) if patches else ""
    t_drop = _cue(X, p, t, t + min(0.8, d * 0.15))
    t_drop = max(t + 0.3, min(t_drop, t + d - 2.2))
    C = {"W": W, "H": H, "P": 1 if P else 0, "N": rings, "STR": strength, "FX": fx, "FY": fy, "DROP": drop, "SUBJ": subj,
         "TD": round(t_drop - t, 3), "D": round(d, 3), "BG": bg, "DARK": 1 if dark else 0}
    imgs = f'<img class="o7-im" src="{url}" alt="">' if url else ""
    body = f'<div class="f2-body o7-root pr">{imgs}{_canvas()}<div class="pr-shade" style="position:absolute; inset:0; pointer-events:none; opacity:0; {shade}"></div>{html}</div>'
    _css(X, None, "")
    s, _k = A.stage(X, cid, t, d, p, body)
    js = (_cfg(C) +
          "const cv=q('.o7-cv'); cv.width=C.W; cv.height=C.H; cv.style.width=C.W+'px'; cv.style.height=C.H+'px'; const g=cv.getContext('2d');"
          "const im=q('.o7-im'); const sc=mk(C.W,C.H), sg=sc.getContext('2d',{willReadFrequently:true}); let SRC=null, OUT=null, geo=null;"
          "const nn=q('.pr-n'), lb=q('.pr-lb'), ti=q('.pr-ti'), shd=q('.pr-shade');"
          "const prep=(z)=>{ sg.setTransform(1,0,0,1,0,0); sg.fillStyle=C.BG; sg.fillRect(0,0,C.W,C.H); const r=cover(sg,im,0,0,C.W,C.H,z,C.FX,C.FY); if(!r) return false;"
          " const top=sg.createLinearGradient(0,0,0,C.H); if(C.P){ top.addColorStop(0,'rgba(0,0,0,0.25)'); top.addColorStop(0.45,'rgba(0,0,0,0)'); top.addColorStop(0.62,'rgba(0,0,0,0.12)'); top.addColorStop(1,'rgba(0,0,0,0.62)'); }"
          " else { top.addColorStop(0,'rgba(0,0,0,0.25)'); top.addColorStop(0.5,'rgba(0,0,0,0.05)'); top.addColorStop(1,'rgba(0,0,0,0.35)'); } sg.fillStyle=top; sg.fillRect(0,0,C.W,C.H);"
          " if(!C.P){ const rt=sg.createLinearGradient(C.W*0.45,0,C.W,0); rt.addColorStop(0,'rgba(0,0,0,0)'); rt.addColorStop(1,'rgba(0,0,0,0.5)'); sg.fillStyle=rt; sg.fillRect(0,0,C.W,C.H); }"
          " geo=r; SRC=sg.getImageData(0,0,C.W,C.H); if(!OUT) OUT=g.createImageData(C.W,C.H); return true; };"
          "const toF=(pt)=>[geo[0]+pt[0]*im.naturalWidth*geo[2], geo[1]+pt[1]*im.naturalHeight*geo[2]];"
          "const DIAG=Math.hypot(C.W,C.H); const NR=Math.ceil(DIAG)+2; const DT=new Float32Array(NR), SH=new Float32Array(NR);"
          "const draw=(T)=>{ const z=1.0+0.03*c01(T/C.D); if(!prep(z)){ g.fillStyle=C.BG; g.fillRect(0,0,C.W,C.H); return; }"
          " const dp=C.DROP?toF(C.DROP):(C.P?[C.W*0.62,C.H*0.2]:[C.W*0.34,C.H*0.5]); const sp=C.SUBJ?toF(C.SUBJ):[C.W*0.5,C.H*0.32];"
          " const Rmax=0.8*DIAG; const t0=C.TD; let act=false; DT.fill(0); SH.fill(0);"
          " for(let k=0;k<C.N;k++){ const tk=t0+k*0.24; const u=(T-tk)/1.4; if(u<=0||u>1.35) continue; act=true; const Rk=Rmax*(1-Math.pow(1-c01(u),3))+Rmax*0.08*Math.max(0,u-1);"
          "  const sg_=18+Rk*0.035; const amp=Math.exp(-2.2*c01(u))*(1/(1+Rk/(DIAG*0.35)))*(k===0?1:0.75); const lo=Math.max(0,Math.floor(Rk-4*sg_)), hi=Math.min(NR-1,Math.ceil(Rk+4*sg_));"
          "  for(let r=lo;r<=hi;r++){ const x=(r-Rk)/sg_; const e=Math.exp(-x*x); const slope=-2*x*e*Math.cos(1.7*x)-1.7*e*Math.sin(1.7*x); DT[r]+=amp*slope*C.STR*DIAG*0.5; SH[r]+=amp*slope; } }"
          " const s=SRC.data, o=OUT.data; o.set(s);"
          " if(act){ const W_=C.W, H_=C.H; for(let y=0;y<H_;y++){ const dy=y-dp[1]; for(let x=0;x<W_;x++){ const dx=x-dp[0]; const rr=Math.sqrt(dx*dx+dy*dy); const ri=rr|0; const dd=DT[ri]; const sh=SH[ri]; if(dd===0&&sh===0) continue;"
          "   const inv=rr>0.5?1/rr:0; let sx=x-dx*inv*dd, sy=y-dy*inv*dd; if(sx<0) sx=0; else if(sx>W_-1.001) sx=W_-1.001; if(sy<0) sy=0; else if(sy>H_-1.001) sy=H_-1.001;"
          "   const x0=sx|0, y0=sy|0, fx=sx-x0, fy=sy-y0; const i00=(y0*W_+x0)*4, i10=i00+4, i01=i00+W_*4, i11=i01+4; const oi=(y*W_+x)*4;"
          "   const hl=sh<0?(-sh*38+Math.pow(-sh,3)*120):(-sh*60);"
          "   for(let c=0;c<3;c++){ const v=(s[i00+c]*(1-fx)+s[i10+c]*fx)*(1-fy)+(s[i01+c]*(1-fx)+s[i11+c]*fx)*fy; o[oi+c]=v+hl; } } } }"
          " g.putImageData(OUT,0,0);"
          # the drop: a small bead that lands (0.12 s) at the drop point, then is gone with the first ring
          " const bu=c01((T-(t0-0.12))/0.12), bo=1-c01((T-t0-0.05)/0.2); if(bu>0&&bo>0){ const br=12*bu; const bg_=g.createRadialGradient(dp[0]-br*0.35,dp[1]-br*0.4,1,dp[0],dp[1],br); bg_.addColorStop(0,'rgba(255,255,255,'+(0.95*bo)+')'); bg_.addColorStop(0.6,'rgba(220,235,255,'+(0.45*bo)+')'); bg_.addColorStop(1,'rgba(0,0,0,'+(0.25*bo)+')'); g.fillStyle=bg_; g.beginPath(); g.arc(dp[0],dp[1],br,0,Math.PI*2); g.fill(); }"
          # the subject brightens (+6%) for 0.5 s once the last ring has passed it
          " const dS=Math.hypot(sp[0]-dp[0],sp[1]-dp[1]); const uS=1-Math.cbrt(1-Math.min(0.999,dS/Rmax)); const tS=t0+(C.N-1)*0.24+uS*1.4; const bw=ss(tS,tS+0.15,T)*(1-ss(tS+0.5,tS+0.8,T));"
          " if(bw>0.001){ const rg=g.createRadialGradient(sp[0],sp[1],10,sp[0],sp[1],Math.min(C.W,C.H)*0.32); rg.addColorStop(0,'rgba(255,255,255,'+(0.12*bw).toFixed(3)+')'); rg.addColorStop(1,'rgba(255,255,255,0)'); g.save(); g.globalCompositeOperation='soft-light'; g.fillStyle=rg; g.fillRect(0,0,C.W,C.H); g.globalCompositeOperation='screen'; g.globalAlpha=0.5; g.fillRect(0,0,C.W,C.H); g.restore(); }"
          " if(ti){ const u=eo(T/0.5); ti.style.opacity=u.toFixed(3); ti.style.transform='translateY('+((1-u)*20).toFixed(1)+'px)'; }"
          " if(nn){ const u=eo((T-tS+0.1)/0.5); nn.style.opacity=u.toFixed(3); nn.style.transform='translateY('+((1-u)*24).toFixed(1)+'px)'; }"
          " if(shd) shd.style.opacity=eo((T-tS+0.15)/0.6).toFixed(3);"
          " if(lb){ const u=eo((T-tS)/0.5); lb.style.opacity=u.toFixed(3); lb.style.transform='translateY('+((1-u)*18).toFixed(1)+'px)'; } };")
    _driver(X, s, t, d, js)
    X.sfx(t_drop, "tap_1", 0.45, at="hit")
    X.sfx(t_drop + 0.05, "whoosh_soft", 0.22, at="hit")


FX = {"reeded_glass": reeded_glass, "lenticular": lenticular, "wind_poster": wind_poster, "silver_ribbon": silver_ribbon,
      "moire_lens": moire_lens, "photo_ripple": photo_ripple}
