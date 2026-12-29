"""fx7 toys · toy physics and delight: seven effects whose motion is worked out in Python at build time (seeded,
sampled into tables) or written as closed-form functions of time, so every frame is a pure function of the
timeline time and any frame can be seeked. The celebration in each one is earned by the real numbers passed in.

sand_away         an element (a row of a list, a claim card) turns into sand of its own colours: grains leave in a
                  ragged front, the wind and gravity carry them off, the ones that reach the floor pile into a heap
                  whose size is the share of the total that vanished; the rows below glide up into the gap
confetti_fall     one burst of two-sided paper from party poppers when the number lands: pieces tumble (the darker back
                  shows mid-flip), drag and flutter, and come to rest on the floor; how many = result ÷ goal
badge_unlock      a grey medal hangs on its ribbon while the day tiles on the floor light one by one; when the last
                  real day lights, the medal turns edge-on, comes round in colour with one sheen pass and six sparks,
                  and swings on its ribbon
arc_collect       reward pills pop mid-frame, fly a real ballistic arc into a glass jar and land as layers whose
                  thickness is their amount; the counter bumps and rolls on each landing, the final total glows once
pinball_path      a ball bounces from bumper to bumper on true parabolas (slowest at the tops), each bumper lights and
                  rings; the ball drops to the floor and bounces to rest while the last bumper opens into the result
coin_spin_settle  a coin spins on its edge like a settling disc: the tilt falls on the real finite-time law while the
                  wobble gets faster, then it drops flat, bounces twice, rings, and the camera rises to read the face
vinyl_drop        an album cover slides aside, the record slides out, spins up to 33⅓ rpm, the tonearm swings over and
                  drops on to the lead-in groove with a 1° bounce; the light wedges stay fixed while the record turns

Every effect has its own 16:9 and 9:16 composition (9:16: readable text inside y 200–1350, the floor at y ≥ 1750 so
things land in the lower part of the frame). Colours and fonts come only from the style tokens.
"""
import base64
import hashlib
import importlib.util
import json
import math
import pathlib
import random
import re
import struct
import sys

if "h9fx__fx2" not in sys.modules:
    _s = importlib.util.spec_from_file_location("h9fx__fx2", pathlib.Path(__file__).with_name("_fx2.py"))
    sys.modules["h9fx__fx2"] = importlib.util.module_from_spec(_s)
    _s.loader.exec_module(sys.modules["h9fx__fx2"])
A = sys.modules["h9fx__fx2"]
K = A.K
from h9 import fit as FT

CSS = r"""
.y7-root { position:absolute; inset:0; overflow:hidden; }
.y7-root canvas.y7-cv { position:absolute; left:0; top:0; pointer-events:none; }
.y7-root .y7-t { position:absolute; font-family:var(--f-display); font-weight:900; line-height:1.16; white-space:nowrap; color:var(--fg); }
.y7-root .y7-l { position:absolute; font-family:var(--f-body); font-weight:800; line-height:1.25; white-space:nowrap; color:var(--muted); }
.y7-root .y7-n { position:absolute; font-family:var(--f-num, var(--f-display)); font-weight:900; line-height:1; white-space:nowrap; font-variant-numeric:tabular-nums; letter-spacing:-.02em; }
.y7-root .y7-n .u { font-family:var(--f-display); letter-spacing:0; }
.y7-root .sl { display:block; white-space:nowrap; }
.y7-root .fit-in { display:inline-block; white-space:nowrap; }
.y7-root .y7-floor { position:absolute; left:-40px; right:-40px; bottom:-40px;
  background:linear-gradient(180deg, color-mix(in srgb, var(--fg) 7%, var(--bg)) 0%, color-mix(in srgb, var(--fg) 3%, var(--bg)) 45%, color-mix(in srgb, var(--fg) 9%, var(--bg)) 100%);
  border-top:2px solid color-mix(in srgb, var(--fg) 22%, transparent); }
.y7-root .y7-floor::after { content:""; position:absolute; inset:0; background:repeating-linear-gradient(90deg, transparent 0 46px, color-mix(in srgb, var(--fg) 3%, transparent) 46px 48px); opacity:.8; }
.y7-root .y7-fl { position:absolute; left:0; top:0; opacity:0; white-space:nowrap; pointer-events:none; font-size:12px; }
"""


def _css(X, key=None, text=None):
    X.css("fx-y7", CSS)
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


def _num(F, p, key, dflt, lo, hi, clamp=True):
    """a number parameter: wrong type is an error; out of range is clamped with a warning (or an error)."""
    v = p.get(key)
    if v is None or v == "":
        return dflt
    if isinstance(v, bool):
        _err(F, f"`{key}` 要写数字，现在是 {v!r}")
    if isinstance(v, str):
        s = v.replace(",", "").replace("，", "").strip()
        try:
            v = float(s)
        except ValueError:
            _err(F, f"`{key}` 要写数字，现在是 {p.get(key)!r}")
    if not isinstance(v, (int, float)) or v != v:
        _err(F, f"`{key}` 要写数字")
    v = float(v)
    if v < lo or v > hi:
        if not clamp:
            _err(F, f"`{key}` 要在 {lo:g}–{hi:g} 之间，现在是 {v:g}")
        _warn(f"{F}: `{key}` = {v:g} is outside {lo:g}–{hi:g}; clamped")
        v = max(lo, min(hi, v))
    return v


def _amount(F, where, v):
    """'¥4,000' / 4000 / '12.5%' → (number, prefix, suffix, decimals). Non-numbers are an error."""
    if isinstance(v, bool) or v is None or v == "":
        _err(F, f"{where} 缺数值")
    if isinstance(v, (int, float)):
        dec = 0
        if abs(v - round(v)) > 1e-9:
            dec = min(2, len(repr(float(v)).split(".")[1]))
        return float(v), "", "", dec
    s = str(v).strip()
    m = re.fullmatch(r"([^\d+\-−.]*)([+\-−]?[\d,，]*\.?\d+)(.*)", s)
    if not m:
        _err(F, f"{where} 要写数字（可带 ¥ / % / 万 这样的前后缀），现在是 {v!r}")
    body = m.group(2).replace(",", "").replace("，", "").replace("−", "-")
    dec = len(body.split(".")[1]) if "." in body else 0
    return float(body), m.group(1).strip(), m.group(3).strip(), dec


def _fmtn(v, dec=0, pre="", suf=""):
    s = f"{v:,.{dec}f}"
    return f"{pre}{s}{suf}"


def _hex(c):
    s = str(c or "").strip()
    m = re.fullmatch(r"#?([0-9a-fA-F]{6}|[0-9a-fA-F]{3})", s)
    if not m:
        return None
    h = m.group(1)
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    return "#" + h.lower()


def _rgb(c):
    h = _hex(c) or "#808080"
    return int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)


def _mix(a, b, w):
    ra = _rgb(a)
    rb = _rgb(b)
    out = []
    for i in range(3):
        out.append(round(ra[i] * (1 - w) + rb[i] * w))
    return "#%02x%02x%02x" % tuple(out)


def _lum(c):
    vals = []
    for x in _rgb(c):
        x = x / 255.0
        if x <= 0.03928:
            vals.append(x / 12.92)
        else:
            vals.append(((x + 0.055) / 1.055) ** 2.4)
    return 0.2126 * vals[0] + 0.7152 * vals[1] + 0.0722 * vals[2]


def _contrast(a, b):
    la = _lum(a)
    lb = _lum(b)
    if la < lb:
        la, lb = lb, la
    return (la + 0.05) / (lb + 0.05)


def _style(X, p):
    """resolved style colours: bg fg muted accent accent2 card cardfg line, plus mark (stress on the page) and
    mark_card (stress on a card), each chosen to read ≥ 3:1 on its ground; and whether the page is dark."""
    pal = dict(A.pal(X, p))
    tok = X.S.get("tokens", {})
    out = {}
    dflt = {"bg": "#f0ece3", "fg": "#111111", "muted": "#625d56", "accent": "#e2321f", "card": "#fbfaf6", "card-fg": "#111111", "line": "#d3ccbf"}
    for key in dflt:
        out[key] = _hex(pal.get(key)) or dflt[key]
    a2 = _hex(tok.get("accent2"))
    if not a2 or a2 == out["accent"] or a2 == out["fg"]:
        a2 = _mix(out["accent"], "#ffd25a", 0.55)
    out["accent2"] = a2

    def pick(ground):
        for key in ("accent", "accent2", "fg", "card-fg"):
            if _contrast(out[key], ground) >= 3.0:
                return out[key]
        return out["fg"]
    out["mark"] = pick(out["bg"])
    out["mark_card"] = pick(out["card"])
    out["dark"] = _lum(out["bg"]) < 0.22
    return out


def _fit(text, w, max_px, min_px, lines=1, lh=1.18):
    f = FT.fit_text(A.strip(text), w, max_px * lh * lines + 1, max_px, min_px, lh=lh, max_lines=lines)
    return f.px, f.lines


def _split(text, w, max_px, min_px, lines=2, lh=1.18):
    """text with optional "|" breaks → (px, [lines]); an overlong line is shortened with … and a warning."""
    s = _str(text)
    if not s:
        return max_px, []
    px, parts = FT.page_lines(s, w, max_px, min_px, lines, lh)
    out = []
    for ln in parts:
        if FT.width(A.strip(ln)) * px <= w + 1:
            out.append(ln)
            continue
        cut = ln
        while cut and FT.width(A.strip(cut) + "…") * px > w:
            cut = cut[:-1]
        _warn(f"text too long, shortened: {ln!r} → {cut + '…'!r}")
        out.append(cut + "…")
    return px, out


def _numw(s):
    """width of a number string in em of the number face."""
    em = 0.0
    for ch in str(s):
        if ch.isdigit():
            em += 0.6
        elif ch in ",.":
            em += 0.3
        elif ch in "+-%−":
            em += 0.6
        elif ch in "¥$€£":
            em += 0.58
        elif ch == " ":
            em += 0.28
        else:
            em += FT.width(ch)
    return em


def _lines(X, lines):
    out = ""
    for ln in lines:
        out += f'<span class="sl">{X.rich(ln)}</span>'
    return out


def _cue(X, p, t, d, say, dflt, lo, hi_back):
    """the landing moment: p.at ("@词" or seconds into the beat), else when the narration says `say`, else dflt;
    kept inside [t + lo, t + d - hi_back]."""
    v = p.get("at")
    if v is None:
        v = p.get("cue")
    if v is None and say:
        try:
            s = X.spoken_at(A.strip(str(say)), t, t + d)
        except Exception:  # noqa: BLE001
            s = None
        if s is not None:
            dflt = s
    r = K.U.when(X, v, t, dflt)
    if r is None:
        r = dflt
    lo_t = t + lo
    hi_t = max(lo_t, t + d - hi_back)
    if r < lo_t or r > hi_t:
        if v is not None:
            _warn(f"cue at {r - t:.2f}s moved into the beat ({lo:.2f}…{d - hi_back:.2f}s)")
        r = max(lo_t, min(r, hi_t))
    return float(r)


def _title_html(X, text, x, y, w, max_px, min_px, align="left", lines=2, cls="y7-t", color=None, extra=""):
    """→ (html, height, px)."""
    if not _str(text):
        return "", 0, 0
    px, ls = _split(text, w, max_px, min_px, lines, 1.16)
    col = f" color:{color};" if color else ""
    html = (f'<div class="{cls} {extra}" style="left:{x:.0f}px; top:{y:.0f}px; width:{w:.0f}px; font-size:{px:.0f}px; text-align:{align};{col}">'
            f'{_lines(X, ls)}</div>')
    return html, px * 1.16 * len(ls), px


def _fonts_html(texts):
    """invisible spans that make the browser load the faces the canvas draws with (render waits for document.fonts)."""
    joined = _esc("".join(sorted(set("".join(str(t) for t in texts if t)))))[:600]
    out = ""
    for fam, wt in (("var(--f-display)", 900), ("var(--f-num, var(--f-display))", 900), ("var(--f-body)", 800)):
        out += f'<span class="y7-fl" aria-hidden="true" data-safe="ignore" style="font-family:{fam}; font-weight:{wt}">{joined or "0123456789"}</span>'
    return out


PRE = r"""
const cl=(x,a,b)=>Math.max(a,Math.min(b,x)), c01=x=>cl(x,0,1), lerp=(a,b,u)=>a+(b-a)*u;
const ss=(a,b,x)=>{const u=c01((x-a)/(b-a)); return u*u*(3-2*u);};
const eo=u=>1-Math.pow(1-c01(u),3), e5=u=>1-Math.pow(1-c01(u),5), ein=u=>Math.pow(c01(u),2);
const eio=u=>{u=c01(u); return u<.5?4*u*u*u:1-Math.pow(-2*u+2,3)/2;};
const HS=(i)=>{let x=Math.imul((i|0)^0x9E3779B9,0x85EBCA6B); x^=x>>>13; x=Math.imul(x,0xC2B2AE35); x^=x>>>16; return (x>>>0)/4294967296;};
const spr=(x,k,z)=>{ if(x<=0) return 0; const w=k, d=z*w, wd=w*Math.sqrt(Math.max(1e-4,1-z*z)); return 1-Math.exp(-d*x)*(Math.cos(wd*x)+d/wd*Math.sin(wd*x)); };
const sq=(x,amp)=>{ if(x<0) return 0; return amp*Math.exp(-x/0.075)*Math.cos(x*2*Math.PI/0.2); };
const rgb=(h)=>{ h=String(h).replace('#',''); if(h.length===3) h=h.split('').map(x=>x+x).join(''); return [parseInt(h.slice(0,2),16),parseInt(h.slice(2,4),16),parseInt(h.slice(4,6),16)]; };
const rgba=(h,a)=>{ const c=rgb(h); return 'rgba('+c[0]+','+c[1]+','+c[2]+','+(+cl(a,0,1)).toFixed(3)+')'; };
const mk=(w,h)=>{ const c=document.createElement('canvas'); c.width=Math.max(1,Math.round(w)); c.height=Math.max(1,Math.round(h)); return c; };
const CS=getComputedStyle(R); const FAM=(r)=>{ const v=CS.getPropertyValue('--f-'+r).trim(); return v||CS.getPropertyValue('--f-display').trim()||'sans-serif'; };
const tabAt=(A,n,fps,T)=>{ const f=cl(T*fps,0,A.length/n-1), i=Math.floor(f), u=f-i, j=Math.min(i+1,A.length/n-1), o=[]; for(let k=0;k<n;k++) o.push(A[i*n+k]+(A[j*n+k]-A[i*n+k])*u); return o; };
const I16=(b)=>{ const z=atob(b), u=new Uint8Array(z.length); for(let i=0;i<z.length;i++) u[i]=z.charCodeAt(i); return new Int16Array(u.buffer); };
const op=(e,v)=>{ if(e) e.style.opacity=(+cl(v,0,1)).toFixed(3); };
let FITS=null; const fitAll=()=>{ const st=document.fonts?document.fonts.status:'x'; if(FITS===st) return; FITS=st;
 for(const e of R.querySelectorAll('[data-fitw]')){ const w=+e.dataset.fitw, inn=e.querySelector('.fit-in'); if(!inn) continue; if(!e.dataset.fs0) e.dataset.fs0=parseFloat(e.style.fontSize);
  const fs0=+e.dataset.fs0; e.style.fontSize=fs0+'px'; const v=e.querySelector('.fit-v'); let keep=null; if(v&&e.dataset.final){ keep=v.textContent; v.textContent=e.dataset.final; }
  const sw=inn.offsetWidth; if(sw>w) e.style.fontSize=(fs0*w/sw).toFixed(1)+'px'; if(keep!==null) v.textContent=keep; } };
"""


def _driver(X, s, t, d, C, js):
    """one proxy tween over the whole beat; `js` defines draw(T) (T = seconds into the beat)."""
    code = ("(()=>{const R=document.querySelector(\"" + s + "\"); if(!R) return; const q=c=>R.querySelector(c); const qa=c=>Array.from(R.querySelectorAll(c));"
            + "const C=" + json.dumps(C, ensure_ascii=False, separators=(",", ":")) + ";" + PRE + js +
            f"const PXY={{ph:0}}; const drawF=(T)=>{{ try{{fitAll();}}catch(e){{}} draw(T); }}; try{{drawF(0);}}catch(e){{}} tl.fromTo(PXY,{{ph:0}},{{ph:{d:.3f},duration:{d:.3f},ease:\"none\",immediateRender:false,onUpdate:()=>drawF(PXY.ph)}},{t:.3f});}})();")
    X.tw(code)


def _stage(X, cid, t, d, p, cls, inner, S):
    _css(X)
    sv = (f"--mark:{S['mark']}; --mark-card:{S['mark_card']}; --acc2:{S['accent2']}")
    body = f'<div class="f2-body y7-root {cls}" style="{sv}">{inner}</div>'
    pp = dict(p)
    pp.pop("label", None)
    s, _k = A.stage(X, cid, t, d, pp, body)
    return s


def _b64(vals):
    """int16 table → base64 (little endian), read in the page with I16()."""
    clipped = []
    for v in vals:
        clipped.append(max(-32768, min(32767, int(round(v)))))
    return base64.b64encode(struct.pack(f"<{len(clipped)}h", *clipped)).decode("ascii")


def _hs(i):
    """the same integer hash as HS() in the page script, so Python and the page agree on every grain."""
    m = 0xFFFFFFFF
    x = (((i & m) ^ 0x9E3779B9) * 0x85EBCA6B) & m
    x ^= x >> 13
    x = (x * 0xC2B2AE35) & m
    x ^= x >> 16
    return x / 4294967296.0


def _r(v, n=1):
    return round(float(v), n)


# ================================================================================================ sand_away
SAND_CSS = r"""
.y7-root .sa-tot { position:absolute; }
.y7-root .sa-ghost { position:absolute; border:4px dashed color-mix(in srgb, var(--fg) 30%, transparent); opacity:0; box-sizing:border-box; }
.y7-root .sa-note { position:absolute; font-family:var(--f-display); font-weight:900; color:var(--fg); line-height:1.18; text-align:center; opacity:0; }
"""


def _rows(F, p):
    """items for list effects: strings, {label, value}, or [label, value] → [{label, raw}]."""
    raw = p.get("items")
    if raw is None:
        return []
    if not isinstance(raw, (list, tuple)):
        _err(F, "`items` 要写成列表，每项 {\"label\": 名字, \"value\": 数} 或一句话")
    out = []
    for i, it in enumerate(raw):
        if isinstance(it, dict):
            lab = _str(it.get("label") or it.get("text") or it.get("name"))
            v = it.get("value")
        elif isinstance(it, (list, tuple)) and len(it) >= 1:
            lab = _str(it[0])
            v = it[1] if len(it) > 1 else None
        elif isinstance(it, (str, int, float)) and not isinstance(it, bool):
            lab, v = _str(it), None
        else:
            _err(F, f"`items` 第 {i + 1} 项写法不对：{it!r}")
        if not lab and (v is None or v == ""):
            _err(F, f"`items` 第 {i + 1} 项是空的")
        out.append({"label": lab, "raw": v})
    return out


def sand_away(X, cid, t, d, p):
    """化沙消散 Sand Away: one row of a list (or one claim card) breaks into grains of its own colours. They leave in a ragged
    front starting at the downwind edge, are pushed by the wind and fall under gravity; the ones that reach the floor
    build a heap grain by grain: each lands where its flight ends and rolls down until the slope is 34° or less
    (worked out in Python, in landing order), so the heap grows while the sand arrives and shows the card's and the
    text's own colours in the layers they fell in. Its height is the vanished share of the total. The rows below
    glide up into the gap, the total counts down by exactly the vanished value."""
    F = "sand_away"
    rows = _rows(F, p)
    text = _str(p.get("text"))
    if not rows and text:
        rows = [{"label": text, "raw": p.get("value")}]
    if not rows:
        A.need(F, t, p, ["`items`（2–4 行清单，每行 {\"label\", \"value\"}，其中一行会化沙）或 `text`（一句会化沙的说法）"])
        rows = [{"label": "—", "raw": None}]
    if len(rows) > 4:
        _err(F, f"`items` 最多 4 行（现在 {len(rows)} 行）——拆成两拍")
    n = len(rows)
    tg = p.get("target", 1)
    ti = None
    if isinstance(tg, bool):
        _err(F, "`target` 写第几行（从 1 数）或那一行的 label")
    if isinstance(tg, (int, float)):
        ti = int(tg) - 1
        if ti < 0 or ti >= n:
            _err(F, f"`target` = {tg} 超出范围：一共 {n} 行，写 1–{n}")
    else:
        for i, r in enumerate(rows):
            if r["label"] == _str(tg):
                ti = i
        if ti is None:
            _err(F, f"`target` {tg!r} 不是任何一行的 label；写第几行（从 1 数）或 label 原文")
    have_vals = all(r["raw"] is not None and r["raw"] != "" for r in rows)
    vals = []
    pre = suf = ""
    dec = 0
    if have_vals:
        for i, r in enumerate(rows):
            v, a_, b_, dc = _amount(F, f"`items` 第 {i + 1} 行", r["raw"])
            vals.append(v)
            if i == 0:
                pre, suf = a_, b_
            dec = max(dec, dc)
    elif any(r["raw"] not in (None, "") for r in rows):
        _err(F, "`items` 要么每行都写 value，要么都不写（只写 label）")
    show_total = have_vals and n >= 2 and p.get("total") is not False
    tot = sum(vals) if have_vals else 0.0
    lost = vals[ti] if have_vals else 0.0
    if show_total and tot <= 0:
        _err(F, "各行 value 加起来要大于 0")
    share = (lost / tot) if (show_total and tot > 0) else 1.0
    share = max(0.0, min(1.0, share))
    sweep = _num(F, p, "dur", 1.2, 0.4, 2.0)
    dirn = _str(p.get("dir") or "auto")
    if dirn not in ("auto", "right", "left", "up", "down"):
        _err(F, f"`dir` 写 auto / right / left / up / down，现在是 {dirn!r}")
    S = _style(X, p)
    if S["dark"]:
        ccol = _mix(_mix(S["card"], S["fg"], 0.26), S["accent2"], 0.42)
    else:
        ccol = _mix(S["card"], S["accent2"], 0.34)
    cfg = S["card-fg"]
    if _contrast(cfg, ccol) < 4.5:
        cfg = "#ffffff" if _contrast("#ffffff", ccol) > _contrast("#111111", ccol) else "#111111"
    cmark = S["mark_card"] if _contrast(S["mark_card"], ccol) >= 3.0 else cfg
    P = X.portrait
    W, H = X.W, X.H
    title = _str(p.get("title"))
    note = _str(p.get("note"))
    tot_label = _str(p.get("total_label")) or "合计"
    html = []
    # ---- layout
    if P:
        x0, cw = 60.0, 960.0
        ty0 = max(220.0, A.frame(X, p)["y0"] + 16)
        th_html, th, tpx = _title_html(X, title, x0, ty0, cw, 108, 96, "left", 1 if (n >= 3 and have_vals) else 2)
        top = ty0 + th + (44 if th else 60)
        floor = 1764.0
        if show_total:
            npx = 300.0 if n < 4 else 250.0
            tstr = _fmtn(tot, dec, pre, suf)
            npx = min(npx, cw / max(1.0, _numw(tstr) * 1.0))
            if npx < 260:
                _warn(f"{F}: total {tstr!r} is long; number {npx:.0f}px")
            lpx = 52
            tb_top = 1340 - npx - lpx * 1.3
            cards_bot = tb_top - 46
        else:
            cards_bot = 1330.0 if (n == 1 or not note) else 1180.0
        gap = 24.0
        if n == 1:
            ch = min(900.0, cards_bot - top)
        else:
            ch = min(232.0, (cards_bot - top - gap * (n - 1)) / n)
    else:
        title_w = 1680.0
        th_html, th, tpx = _title_html(X, title, 120, 84, title_w, 84, 60, "left", 1)
        top = 84 + th + (40 if th else 60)
        floor = 1012.0
        x0, cw = (150.0, 940.0) if show_total else (360.0, 1200.0)
        cards_bot = 900.0
        gap = 22.0
        if n == 1:
            ch = min(620.0, cards_bot - top)
            top = top + max(0.0, (cards_bot - top - ch) / 2)
        else:
            ch = min(250.0, (cards_bot - top - gap * (n - 1)) / n)
        if show_total:
            tstr = _fmtn(tot, dec, pre, suf)
            npx = min(230.0, 660 / max(1.0, _numw(tstr) * 1.04))
            lpx = 40
    if ch < 96:
        _err(F, "放不下：标题太长或行太多，减少行数或缩短标题")
    html.append(th_html)
    # ---- card drawing ops (drawn on canvas so the grains carry the real pixels)
    cards = []
    texts = [title, note]
    for i, r in enumerate(rows):
        y = top + i * (ch + gap)
        ops = []
        padx = 40.0 if P else 36.0
        if n == 1:
            # one claim card: the sentence big and centred, the value (if any) under it
            if have_vals:
                vs = _str(r["raw"]) if isinstance(r["raw"], str) else _fmtn(vals[0], dec)
                vpx = min(ch * 0.42, (cw - 2 * padx) / max(1.0, _numw(vs) * 1.04), 280.0 if P else 200.0)
                lpx_, ll = _split(r["label"], cw - 2 * padx, 72 if P else 60, 44 if P else 34, 2, 1.2)
                blk = lpx_ * 1.2 * len(ll) + 24 + vpx
                yy = (ch - blk) / 2
                for k, ln in enumerate(ll):
                    ops.append([A.strip(ln), "body", 800, round(lpx_), cw / 2, yy + lpx_ * 1.2 * (k + 0.5), "center", "cfg2"])
                ops.append([vs, "num", 900, round(vpx), cw / 2, yy + lpx_ * 1.2 * len(ll) + 24 + vpx * 0.5, "center", "mark"])
                texts += [r["label"], vs]
            else:
                spx, sl = _split(r["label"], cw - 2 * padx, 170 if P else 140, 96 if P else 64, 3, 1.18)
                blk = spx * 1.18 * len(sl)
                yy = (ch - blk) / 2
                for k, ln in enumerate(sl):
                    ops.append([A.strip(ln), "display", 900, round(spx), cw / 2, yy + spx * 1.18 * (k + 0.5), "center", "cfg"])
                texts.append(r["label"])
        else:
            vs = ""
            if have_vals:
                vs = _str(r["raw"]) if isinstance(r["raw"], str) else _fmtn(vals[i], dec)
            vpx = min(ch * 0.46, 104.0 if P else 88.0)
            vw = _numw(vs) * vpx if vs else 0
            lpx_, ll = _split(r["label"], cw - 2 * padx - vw - 30, min(60.0 if P else 52.0, ch * 0.34), 44 if P else 34, 2, 1.2)
            yy = ch / 2 - lpx_ * 1.2 * len(ll) / 2
            for k, ln in enumerate(ll):
                ops.append([A.strip(ln), "body", 800, round(lpx_), padx, yy + lpx_ * 1.2 * (k + 0.5), "left", "cfg"])
            if vs:
                ops.append([vs, "num", 900, round(vpx), cw - padx, ch / 2, "right", "mark"])
            texts += [r["label"], vs]
        for o in ops:
            o[4] = _r(o[4])
            o[5] = _r(o[5])
        cards.append({"x": _r(x0), "y": _r(y), "w": _r(cw), "h": _r(ch), "ops": ops})
    X.used_text.update("".join(texts))
    # ---- the cue: when the grains start to leave
    a = _cue(X, p, t, d, None, t + d * 0.27, 0.55, sweep + 1.6)
    # ---- flight law (the page uses the same formulas and the same hash per grain)
    if dirn == "auto":
        dirn = "right"
    tc = cards[ti]
    ccx = tc["x"] + tc["w"] / 2
    fall = dirn != "up"
    g = 1900.0
    gust = 0.0
    xc = ccx
    if dirn == "right":
        gust = 170.0
        xc = 630.0 if P else (ccx + 270.0)
    elif dirn == "left":
        gust = -170.0
        xc = 450.0 if P else (ccx - 270.0)
    keep = 0.22
    sig = 85.0
    cell = 6.0 if n == 1 else 4.0
    nx = int(tc["w"] // cell)
    ny = int(tc["h"] // cell)
    ncell = nx * ny
    hs = 6.0 if P else 5.0
    unit = 0.62 * hs
    peak_h = (40.0 + 190.0 * share) if P else (30.0 + 170.0 * share)
    heap = []
    pk_x = xc
    land_end = a - t + sweep
    if fall:
        limit = min(ncell // 2, 5200)
        want = int(peak_h * (peak_h / math.tan(math.radians(34))) / (hs * unit))
        # the pile is worked out a few times until its real peak is the height its share asks for
        for attempt in range(10):
            want = max(60, min(want, limit))
            rng = random.Random(_seed(F, cid, n, ti))
            heap = []
            picks = rng.sample(range(ncell), want)
            flights = []
            for k in picks:
                i_, j_ = k % nx, k // nx
                h1, h2, h3, h4, h5 = (_hs(k * 7 + q) for q in (1, 2, 3, 4, 5))
                fx_ = i_ / max(1, nx - 1)
                if dirn == "left":
                    fx_ = 1 - fx_
                if dirn == "down":
                    dep = (1 - j_ / max(1, ny - 1)) * sweep + 0.22 * h1
                else:
                    dep = (1 - fx_) * sweep + 0.06 * j_ / max(1, ny - 1) + 0.22 * h1
                vy0 = -20 - 110 * h4
                y0c = tc["y"] + j_ * cell
                tf = (-vy0 + math.sqrt(vy0 * vy0 + 2 * g * (floor - y0c))) / g
                xl = xc + keep * (tc["x"] + i_ * cell - ccx) + sig * (h2 + h3 + h5 - 1.5) * 1.6 + 70 * math.sin(5.2 * dep)
                flights.append((dep + tf, k, xl))
            flights.sort()
            ncol = int(W / hs) + 1
            hgt = [0] * ncol
            for tl_, k, xl in flights:
                c = max(1, min(ncol - 2, int(xl / hs)))
                c0 = c
                h0 = hgt[c]
                hold = 1 + (1 if rng.random() < 0.30 else 0)
                for _ in range(400):
                    left = hgt[c] - hgt[c - 1] if c > 1 else -9
                    right = hgt[c] - hgt[c + 1] if c < ncol - 2 else -9
                    if max(left, right) < hold:
                        break
                    if left == right:
                        c += 1 if rng.random() < 0.5 else -1
                    else:
                        c += -1 if left > right else 1
                hgt[c] += 1
                rx = c * hs + rng.uniform(-1.6, 1.6)
                dist = abs(c - c0) * hs
                heap += [k, (a - t + tl_) * 1000, c0 * hs, floor - (h0 + 1) * unit, rx, floor - hgt[c] * unit, 90 + dist / 0.42]
            real = max(hgt) * unit
            if abs(real - peak_h) < 0.06 * peak_h or (want >= limit and real < peak_h):
                break
            want = int(want * (peak_h / real) ** 1.8)
        land_end = a - t + flights[-1][0]
        # after the pour: single grains let go near the top and roll down the slope to its foot
        top = 0
        for q in range(ncol):
            if hgt[q] > hgt[top]:
                top = q
        pk_x = top * hs
        for q in range(46):
            side = 1 if q % 2 else -1
            c = top
            while 1 < c < ncol - 2 and hgt[c] > 0:
                c += side
            c0 = top + side * rng.randrange(0, 9)
            tl_ = land_end + 0.05 + rng.random() * max(0.4, min(2.6, d - land_end - 0.7))
            foot = c * hs + side * rng.uniform(0, 26)
            heap += [rng.randrange(ncell), tl_ * 1000, c0 * hs, floor - (hgt[max(0, min(ncol - 1, c0))] + 1) * unit, foot, floor - unit, 420 + abs(foot - c0 * hs) / 0.36]
    # ---- total block / note / ghost
    tot_html = ""
    if show_total:
        tstr = _fmtn(tot, dec, pre, suf)
        X.used_text.update("0123456789,.-" + pre + suf + tot_label + _fmtn(tot - lost, dec, pre, suf))
        if P:
            lab_y = 1340 - npx - lpx * 1.3
            tot_html = (f'<div class="y7-l" style="left:{x0:.0f}px; top:{lab_y:.0f}px; font-size:{lpx}px">{X.rich(tot_label)}</div>'
                        f'<div class="y7-n sa-num" data-fitw="{cw - 60:.0f}" data-final="{_esc(tstr)}" style="left:{x0:.0f}px; top:{1340 - npx:.0f}px; font-size:{npx:.0f}px; color:var(--mark)"><span class="fit-in"><span class="fit-v">{_esc(tstr)}</span></span></div>')
        else:
            bx = 1160.0
            by = 540 - (npx + lpx * 1.3) / 2
            tot_html = (f'<div class="y7-l" style="left:{bx:.0f}px; top:{by:.0f}px; font-size:{lpx}px">{X.rich(tot_label)}</div>'
                        f'<div class="y7-n sa-num" data-fitw="660" data-final="{_esc(tstr)}" style="left:{bx:.0f}px; top:{by + lpx * 1.3:.0f}px; font-size:{npx:.0f}px; color:var(--mark)"><span class="fit-in"><span class="fit-v">{_esc(tstr)}</span></span></div>')
    html.append(tot_html)
    if n == 1:
        html.append(f'<div class="sa-ghost" style="left:{tc["x"]:.0f}px; top:{tc["y"]:.0f}px; width:{tc["w"]:.0f}px; height:{tc["h"]:.0f}px; border-radius:24px"></div>')
    if note:
        npx_, nl = _split(note, 840 if P else 1080, (124 if P else 104) if n == 1 else (96 if P else 72), 60 if P else 48, 2, 1.18)
        ny_ = (tc["y"] + tc["h"] / 2 - npx_ * 1.18 * len(nl) / 2) if n == 1 else (top + n * (ch + gap) - (ch + gap) + 20)
        if P:
            ny_ = min(ny_, 1340 - npx_ * 1.18 * len(nl))
        html.append(f'<div class="sa-note" style="left:{(W - (840 if P else 1200)) / 2:.0f}px; top:{ny_:.0f}px; width:{840 if P else 1200:.0f}px; font-size:{npx_:.0f}px">{_lines(X, nl)}</div>')
    html.append(_fonts_html(texts))
    inner = (f'<div class="y7-floor" style="top:{floor:.0f}px"></div><canvas class="y7-cv"></canvas>' + "".join(html))
    _css(X, "fx-y7-sand", SAND_CSS)
    s = _stage(X, cid, t, d, p, "sa", inner, S)
    g0 = (a - t) + sweep + 0.45
    C = {"W": W, "H": H, "P": 1 if P else 0, "cards": cards, "ti": ti, "a": _r(a - t, 3), "sw": sweep, "dir": dirn, "g": g, "gust": gust, "xc": _r(xc), "ccx": _r(ccx), "keep": keep, "sig": sig, "hs": hs,
         "floor": floor, "cell": cell, "heap": _b64(heap), "fall": 1 if fall else 0, "bg": S["bg"], "card": ccol, "cfg": cfg,
         "cfg2": _mix(cfg, ccol, 0.15), "mark": cmark, "line": S["line"], "fg": S["fg"], "dark": 1 if S["dark"] else 0,
         "tot": tot, "lost": lost, "dec": dec, "pre": pre, "suf": suf, "show": 1 if show_total else 0, "g0": _r(g0, 3), "n": n,
         "gap": gap, "pk": _r(pk_x), "ch": _r(ch), "single": 1 if n == 1 else 0}
    js = r"""
const cv=q('.y7-cv'); cv.width=C.W; cv.height=C.H; cv.style.width=C.W+'px'; cv.style.height=C.H+'px'; const g=cv.getContext('2d');
const NUM=q('.sa-num .fit-v'), GH=q('.sa-ghost'), NOTE=q('.sa-note');
let CACHE=null;
const build=()=>{ const out=[]; for(const cd of C.cards){ const c=mk(cd.w,cd.h), x=c.getContext('2d'); x.fillStyle=C.card; x.beginPath(); x.roundRect(0,0,cd.w,cd.h,Math.min(26,cd.h*0.18)); x.fill();
  x.strokeStyle=rgba(C.cfg,0.10); x.lineWidth=2; x.stroke();
  const gr=x.createLinearGradient(0,0,0,cd.h); gr.addColorStop(0,'rgba(255,255,255,0.10)'); gr.addColorStop(1,'rgba(0,0,0,0.05)'); x.fillStyle=gr; x.beginPath(); x.roundRect(0,0,cd.w,cd.h,Math.min(26,cd.h*0.18)); x.fill();
  for(const o of cd.ops){ x.fillStyle=C[o[7]]||C.cfg; x.font=o[2]+' '+o[3]+'px '+FAM(o[1]==='num'?'num':o[1]); x.textAlign=o[6]; x.textBaseline='middle'; x.fillText(o[0],o[4],o[5]); }
  out.push(c); }
  const tc=C.cards[C.ti], cv0=out[C.ti], id=cv0.getContext('2d').getImageData(0,0,cv0.width,cv0.height).data, cs=C.cell, nx=Math.floor(tc.w/cs), ny=Math.floor(tc.h/cs), P=[];
  const HP=I16(C.heap), stay=new Set(); for(let i=0;i<HP.length;i+=7) stay.add(HP[i]); const bg=rgb(C.card);
  const cAt=(i,j)=>{ const px=Math.min(cv0.width-1,Math.floor(i*cs+cs/2)), py=Math.min(cv0.height-1,Math.floor(j*cs+cs/2)), o=(py*cv0.width+px)*4; return [id[o],id[o+1],id[o+2],id[o+3]]; };
  const ink=(c)=>Math.abs(c[0]-bg[0])+Math.abs(c[1]-bg[1])+Math.abs(c[2]-bg[2])>120;
  const st=(c,k)=>'rgb('+Math.min(255,Math.round(c[0]*k))+','+Math.min(255,Math.round(c[1]*k))+','+Math.min(255,Math.round(c[2]*k))+')';
  for(let j=0;j<ny;j++) for(let i=0;i<nx;i++){ const c=cAt(i,j); if(c[3]<20) continue;
   const k=j*nx+i, h1=HS(k*7+1), h2=HS(k*7+2), h3=HS(k*7+3), h4=HS(k*7+4), h5=HS(k*7+5);
   let fx=i/Math.max(1,nx-1); if(C.dir==='left') fx=1-fx; const fy=j/Math.max(1,ny-1);
   let dep; if(C.dir==='up') dep=(fy*0.75+(1-fx)*0.25)*C.sw+0.18*h1; else if(C.dir==='down') dep=(1-fy)*C.sw+0.22*h1; else dep=(1-fx)*C.sw+0.06*fy+0.22*h1;
   const x0=tc.x+i*cs, y0=tc.y+j*cs, vy=-20-110*h4; const tf=C.fall?(-vy+Math.sqrt(vy*vy+2*C.g*(C.floor-y0)))/C.g:0.75+0.4*h2; const xl=C.xc+C.keep*(x0-C.ccx)+C.sig*(h2+h3+h5-1.5)*1.6+70*Math.sin(5.2*dep);
   P.push({i:i,j:j,x:x0,y:y0,c:st(c,(C.dark?0.92:0.80)+0.24*h2),dep:dep,tf:tf,xl:xl,vy:vy,ph:h5*6.283,h:h3,stay:stay.has(k)}); }
  // the heap grains take the colour of the cell they came from (a stroke of the text pulls near-by grains to its colour)
  const H=[]; for(let i=0;i<HP.length;i+=7){ const k=HP[i], ci=k%nx, cj=Math.floor(k/nx); let c=cAt(ci,cj); if(c[3]<20) c=[bg[0],bg[1],bg[2],255]; if(!ink(c)&&HS(k*3+11)<0.42){ for(let w=1;w<9;w++){ const e=cAt(Math.min(nx-1,ci+w),cj); if(e[3]>200&&ink(e)){ c=e; break; } } }
   const side=1.04-0.26*ss(-150,190,HP[i+4]-C.pk+30*HS(k*3+2)); const hh=HS(k*5+9); H.push({t:HP[i+1]/1000,x0:HP[i+2],y0:HP[i+3],x1:HP[i+4],y1:HP[i+5],r:HP[i+6]/1000,c:st(c,(0.80+0.30*hh)*side),s:C.hs*(0.92+0.42*HS(k*5+7))}); }
  return {cards:out, P:P, H:H, fonts:document.fonts?document.fonts.status:'x'}; };
const draw=(T)=>{ if(!CACHE||CACHE.fonts!==(document.fonts?document.fonts.status:'x')) CACHE=build();
 g.clearRect(0,0,C.W,C.H); const a=C.a, tc=C.cards[C.ti]; const bob=4*Math.sin(T*2.2)*(1-ss(a-0.4,a,T)); g.save(); g.translate(0,bob);
 // rows below the target glide up into the gap (soft spring) once the grains have gone
 const lift=C.single?0:(C.ch+C.gap)*spr(T-C.g0,11,0.78);
 // contact shadows + the intact rows
 for(let i=0;i<C.cards.length;i++){ if(i===C.ti) continue; const cd=C.cards[i], dy=i>C.ti?-lift:0; g.save(); g.shadowColor='rgba(0,0,0,'+(C.dark?0.5:0.16)+')'; g.shadowBlur=26; g.shadowOffsetY=10; g.fillStyle=C.card; g.beginPath(); g.roundRect(cd.x+6,cd.y+dy+8,cd.w-12,cd.h-10,20); g.fill(); g.restore(); g.drawImage(CACHE.cards[i],cd.x,cd.y+dy); }
 // the target: intact cells straight from its picture, departed cells as grains
 const P=CACHE.P, cs=C.cell, src=CACHE.cards[C.ti];
 const intactShare=1-c01((T-a)/(C.sw+0.18));
 if(intactShare>0.001){ g.save(); g.globalAlpha=intactShare; g.shadowColor='rgba(0,0,0,'+(C.dark?0.5:0.16)+')'; g.shadowBlur=26; g.shadowOffsetY=10; g.fillStyle=C.card; g.beginPath(); g.roundRect(tc.x+6,tc.y+8,tc.w-12,tc.h-10,20); g.fill(); g.restore(); }
 if(T<a){ g.drawImage(src,tc.x,tc.y); }
 else {
  // background cells (transparent corners) are skipped; draw the not-yet-departed cells
  for(let k=0;k<P.length;k++){ const pt=P[k]; const tau=T-a-pt.dep; if(tau<0){ g.globalAlpha=1; g.drawImage(src,pt.i*cs,pt.j*cs,cs,cs,pt.x,pt.y,cs+0.8,cs+0.8); continue; }
   if(tau>pt.tf) continue; const u=tau/pt.tf; let x, y;
   if(C.fall){ x=pt.x+(pt.xl-pt.x)*Math.pow(u,1.8)+C.gust*(0.35+0.65*pt.h)*4*u*(1-u)*(1-0.4*u)+Math.sin(pt.ph+tau*9)*16*u*(1-u)*4; y=pt.y+pt.vy*tau+0.5*C.g*tau*tau; }
   else { x=pt.x+(60+140*pt.h)*tau+450*tau*tau; y=pt.y+pt.vy*tau-1250*tau*tau+Math.cos(pt.ph+tau*8)*14*tau; }
   if(pt.stay){ g.globalAlpha=1; const sz=lerp(cs,C.hs,u); g.fillStyle=pt.c; g.fillRect(x,y,sz,sz); } else { const sz=cs*(1-0.7*u); g.globalAlpha=1-u*u; g.fillStyle=pt.c; g.fillRect(x,y,sz,sz); } }
  g.globalAlpha=1; }
 g.restore();
 // the heap: every grain that has landed, in landing order, each with its own small shadow
 if(C.fall){ const HH=CACHE.H; let n=0; while(n<HH.length&&HH[n].t<=T) n++; if(n>0){ const w=cl(n/HH.length*1.2,0,1), pk=C.pk; const gr=g.createRadialGradient(0,0,0,0,0,1); gr.addColorStop(0,'rgba(0,0,0,'+((C.dark?0.6:0.30)*Math.min(1,w*3)).toFixed(3)+')'); gr.addColorStop(1,'rgba(0,0,0,0)'); g.save(); g.translate(pk+18,C.floor+6); g.scale((C.P?430:300)*Math.sqrt(w)+1,26); g.fillStyle=gr; g.fillRect(-1,-1,2,2); g.restore(); }
  for(const e of HH){ if(T<e.t) continue; const k=T-e.t; let x=e.x1, y=e.y1; if(k<e.r){ const u=k/e.r, v=u*(1.6-0.6*u); x=lerp(e.x0,e.x1,v); y=lerp(e.y0,e.y1,v)-Math.abs(Math.sin(u*9))*4*(1-u); }
   g.fillStyle='rgba(0,0,0,0.30)'; g.fillRect(x+1.2,y+1.8,e.s,e.s); g.fillStyle=e.c; g.fillRect(x,y,e.s,e.s); } }
 // the total counts down by exactly the vanished value
 if(NUM&&C.show){ const f=c01((T-a)/(C.sw+0.25)); const v=C.tot-C.lost*eio(f); NUM.textContent=C.pre+v.toLocaleString('en-US',{minimumFractionDigits:C.dec,maximumFractionDigits:C.dec})+C.suf; }
 if(GH){ op(GH, 0.9*ss(a+C.sw*0.6,a+C.sw+0.6,T)); GH.style.borderStyle='dashed'; GH.style.transform='scale('+(1-0.006*Math.sin(T*1.7))+')'; }
 if(NOTE){ const u=eo((T-(a+C.sw+0.55))/0.5); op(NOTE,u); NOTE.style.transform='translateY('+((1-u)*18).toFixed(1)+'px)'; }
};
"""
    _driver(X, s, t, d, C, js)
    X.tw(f'tl.fromTo("{s} .y7-t", {{y:22}}, {{y:0, duration:0.45, ease:"power3.out", immediateRender:true}}, {t + 0.02:.3f});')
    end_settle = a + sweep + 1.3
    A.hold_push(X, f"{s} .y7-root", t + 0.5, a - 0.05, 1.02, "50% 13%")
    X.tw(f'tl.to("{s} .y7-root", {{scale:1, duration:0.3, ease:"power2.out"}}, {a - 0.05:.3f});')
    A.hold_push(X, f"{s} .y7-root", end_settle, t + d, 1.035, "50% 13%")
    X.sfx(a, "brush", 0.5, at="hit")
    X.sfx(a + sweep * 0.5, "whoosh_soft", 0.35, at="hit")
    if n > 1 and ti < n - 1:
        X.sfx(t + g0 + 0.2, "tap_1", 0.3, at="hit")


# ================================================================================================ confetti_fall
CONF_CSS = r"""
.y7-root .cf-pop { position:absolute; width:0; height:0; }
.y7-root .cf-pop i { position:absolute; display:block; }
.y7-root .cf-pop .cone { left:-76px; top:0; width:152px; height:300px; clip-path:polygon(50% 100%, 0 0, 100% 0);
  background:repeating-linear-gradient(-35deg, var(--c1) 0 34px, var(--c2) 34px 68px); }
.y7-root .cf-pop .rim { left:-82px; top:-17px; width:164px; height:36px; border-radius:50%; background:color-mix(in srgb, var(--c2) 70%, #000); box-shadow:inset 0 4px 0 color-mix(in srgb, #fff 30%, transparent); }
.y7-root .cf-sh { position:absolute; width:160px; height:34px; border-radius:50%; background:radial-gradient(closest-side, rgba(0,0,0,.34), transparent); }
.y7-root .cf-numwrap { position:absolute; }
"""


def _palette_param(F, p, S):
    v = p.get("colors")
    if v is None or v == "" or v == []:
        cols = [S["accent"], S["accent2"], _mix(S["accent"], S["bg"], 0.42), _mix(S["accent"], S["accent2"], 0.5)]
        return cols
    if isinstance(v, str):
        v = [v]
    if not isinstance(v, (list, tuple)):
        _err(F, "`colors` 写颜色列表，如 [\"#e2321f\", \"#f5d63d\"]（最多 4 个）")
    out = []
    for c in v[:4]:
        h = _hex(c)
        if not h:
            _err(F, f"`colors` 里的 {c!r} 不是颜色（写 #rrggbb）")
        out.append(h)
    if len(v) > 4:
        _warn(f"{F}: only the first 4 colours are used")
    return out


def _confetti_sim(origins, count, floor, depth, W, H, seed, P, rect):
    """the burst, integrated at 120 Hz and sampled at 20 fps. Three depth layers (0 far, 1 middle, 2 near the lens),
    three shapes (0 rectangle, 1 curl, 2 streamer). Drag is weak while the paper leaves the popper as a clump and
    reaches its full value once it opens; then every piece falls at its terminal speed and slips sideways with its own
    flutter. Landed pieces raise the floor under them, so later ones come to rest on top: the drift is a real pile.
    rect = the number block: after 0.7 s nothing is drawn in front of it."""
    rng = random.Random(seed)
    g = 1900.0 if P else 1700.0
    dt = 1.0 / 120.0
    nstream = max(2, round(count * 0.035))
    out = []

    def fly(layer, kind, ox, oy, ang):
        spread = 25 if P else 30
        a = math.radians(ang + max(-46.0, min(46.0, rng.gauss(0, spread * 0.72))))
        top = (4300.0 if P else 3100.0) * rng.uniform(0.35, 1.0)
        if layer == 2:
            top *= 0.95
        vx = math.sin(a) * top
        vy = -math.cos(a) * top
        if layer == 0:
            vt = rng.uniform(470, 700)
        elif layer == 1:
            vt = rng.uniform(520, 860)
        else:
            vt = rng.uniform(1000, 1500)
        if kind == 2:
            vt = rng.uniform(560, 760)
        if not P:
            vt *= 0.72
        z = rng.random() * (0.45 if layer == 0 else 1.0)
        if kind == 2:
            z = 0.25 + 0.7 * rng.random()
        ground = floor + z * depth if layer < 2 else H + 120.0
        fw = rng.uniform(1.3, 2.7)
        ph = rng.uniform(0, 6.283)
        slip = rng.uniform(700, 1500) * (0.6 if layer == 0 else 1.0)
        x, y = ox + rng.uniform(-22, 22), oy
        xy = []
        tt = 0.0
        land = -1.0
        step = 0
        while tt < 6.0:
            if step % 6 == 0:
                xy.append((x, y))
            open_ = max(0.0, min(1.0, (tt - 0.08) / 0.55))
            open_ = open_ * open_ * (3 - 2 * open_)
            kd = g / (vt * vt) * (0.10 + 0.90 * open_)
            sp = math.hypot(vx, vy)
            w = 6.283 * fw * tt + ph
            ax = -kd * sp * vx + slip * open_ * math.cos(w)
            ay = g * (0.35 + 0.65 * open_) - kd * sp * vy - 0.30 * g * open_ * math.sin(w) ** 2
            vx += ax * dt
            vy += ay * dt
            x += vx * dt
            y += vy * dt
            tt += dt
            step += 1
            if y >= ground and vy > 0:
                land = tt
                break
        return {"xy": xy, "land": land, "end": (x, ground), "z": z, "ground": ground, "fw": fw, "ph": ph}

    def crosses(p, pad):
        for i in range(14, len(p["xy"])):
            x, y = p["xy"][i]
            if rect[0] - pad < x < rect[2] + pad and rect[1] - pad < y < rect[3] + pad:
                return True
        return False
    for k in range(count):
        if k < nstream:
            layer, kind = 1, 2
        else:
            u = (k * 0.61803) % 1.0
            layer = 0 if u < 0.27 else (1 if u < 0.84 else 2)
            kind = 1 if layer == 1 and k % 6 == 0 else 0
        ox, oy, ang = origins[k % len(origins)]
        for _ in range(12):
            p = fly(layer, kind, ox, oy, ang)
            if layer == 2:
                if not crosses(p, 60):
                    break
            elif -30 <= p["end"][0] <= W + 30 and p["land"] > 0:
                break
        size = rng.uniform(*((8, 12), (18, 30), (40, 70))[layer])
        front = 1
        if layer < 2:
            front = 1 if (rng.random() < 0.55 and not crosses(p, 20)) else 0
        elif crosses(p, 60):
            front = 0
        p.update({"layer": layer, "kind": kind, "size": size, "front": front, "c": rng.randrange(4),
                  "r0": rng.uniform(0, 360), "wr": rng.uniform(-420, 420)})
        out.append(p)
    # the pile: in landing order, each piece lifts the floor a little where it lies
    bw = 12.0
    lift = [0.0] * (int(W / bw) + 12)
    landed = [p for p in out if p["land"] > 0 and p["layer"] < 2]
    landed.sort(key=lambda p: p["land"])
    for p in landed:
        b = int(p["end"][0] / bw) + 5
        b = max(2, min(len(lift) - 3, b))
        rest = p["ground"] - lift[b]
        while len(p["xy"]) > 2 and p["xy"][-1][1] >= rest - 1:
            p["xy"].pop()
        n = len(p["xy"]) - 1
        lx, ly = p["xy"][-1]
        full = max(0.2, p["land"] * 20 - n)
        frac = max(0.05, min(1.0, (rest - ly) / max(1.0, p["ground"] - ly)))
        p["land"] = (n + full * frac) / 20.0
        p["end"] = (lx + (p["end"][0] - lx) * frac, rest)
        add = p["size"] * p["size"] * (0.0042 if P else 0.0030)
        for j in (-2, -1, 0, 1, 2):
            lift[b + j] = min(74.0 if P else 40.0, lift[b + j] + add * (3 - abs(j)) / 2)
    return out


def confetti_fall(X, cid, t, d, p):
    """彩纸飘落 Confetti Fall: the number counts up and lands; on that frame two party poppers kick back, smoke and throw one
    dense burst in three depth layers (far 8–12 px, middle 18–30 px, near 40–70 px past the lens) of two-sided paper,
    curls and long streamers. They tumble light side / dark side, flutter down at their terminal speed with a side
    slip, and pile up as a drift on the floor. Pieces = 520 × value ÷ goal (40–640). After 0.7 s nothing passes in
    front of the number."""
    F = "confetti_fall"
    raw = p.get("value")
    text = _str(p.get("text"))
    if (raw is None or raw == "") and not text:
        A.need(F, t, p, ["`value`（庆祝的那个真实结果，如 12000）或 `text`（一句结果）"])
        raw = 0
    val = 0.0
    pre = suf = ""
    dec = 0
    if raw is not None and raw != "":
        val, pre, suf, dec = _amount(F, "`value`", raw)
    unit = _str(p.get("unit"))
    goal = p.get("goal")
    if goal is not None:
        gv, _a, _b, _c = _amount(F, "`goal`", goal)
        if gv <= 0:
            _err(F, "`goal` 要大于 0")
        ratio = val / gv
        count = int(round(max(40, min(640, 520 * ratio))))
    else:
        ratio = None
        count = int(_num(F, p, "count", 520, 60, 700))
    S = _style(X, p)
    cols = _palette_param(F, p, S)
    while len(cols) < 4:
        cols.append(cols[len(cols) % max(1, len(cols))])
    P = X.portrait
    W, H = X.W, X.H
    title = _str(p.get("title"))
    label = _str(p.get("label"))
    # ---- layout: the number block sits in the text zone; poppers on the floor
    html = []
    if P:
        floor, depth = 1700.0, 200.0
        th_html, th, tpx = _title_html(X, title, 60, max(230.0, A.frame(X, p)["y0"] + 16), 960, 108, 96, "center", 2)
        cy = 780.0
        tw = 960.0
        nmax, nmin = 330.0, 260.0
        lmax, lmin = 60, 44
        origins = [(380.0, 1412.0, -11.0), (700.0, 1412.0, 11.0)]
        pops = origins
    else:
        floor, depth = 960.0, 110.0
        th_html, th, tpx = _title_html(X, title, 160, 100, 1600, 84, 60, "center", 1)
        cy = 520.0
        tw = 1400.0
        nmax, nmin = 300.0, 160.0
        lmax, lmin = 46, 34
        origins = [(330.0, 740.0, 24.0), (1590.0, 740.0, -24.0)]
        pops = origins
    html.append(th_html)
    vs = ""
    if raw is not None and raw != "":
        vs = _str(raw) if isinstance(raw, str) else _fmtn(val, dec)
    blk = ""
    nb_top = cy
    npx = 0
    if vs:
        uem = (FT.width(unit) * 0.36 + 0.06) if unit else 0
        npx = min(nmax, tw / ((_numw(vs) + uem) * 1.0))
        if npx < nmin:
            _warn(f"{F}: value {vs!r} is long; number {npx:.0f}px")
        upx = max(60 if P else 44, npx * 0.36)
        nb_top = cy - npx / 2
        us = f'<span class="u" style="font-size:.36em; margin-left:.06em">{X.rich(unit)}</span>' if unit else ""
        blk = (f'<div class="cf-numwrap" style="left:0; top:{nb_top:.0f}px; width:{W}px; height:{npx:.0f}px">'
               f'<div class="y7-n cf-num" data-fitw="{tw:.0f}" data-final="{_esc(vs)}" style="left:0; width:{W}px; text-align:center; font-size:{npx:.0f}px; color:var(--mark)">'
               f'<span class="fit-in"><span class="cf-v fit-v">{_esc(_fmtn(0, dec, pre, suf))}</span>{us}</span></div></div>')
        X.used_text.update("0123456789,.-" + pre + suf + vs + unit)
        bot = nb_top + npx
    else:
        spx, sl = _split(text, tw, 132 if P else 110, 96 if P else 64, 3, 1.18)
        hh = spx * 1.18 * len(sl)
        nb_top = cy - hh / 2
        blk = f'<div class="y7-t cf-txt" style="left:{(W - tw) / 2:.0f}px; top:{nb_top:.0f}px; width:{tw:.0f}px; font-size:{spx:.0f}px; text-align:center">{_lines(X, sl)}</div>'
        bot = nb_top + hh
    lab_html = ""
    if label:
        lw_ = 840.0 if P else tw
        lpx, ll = _split(label, lw_, lmax, lmin, 2, 1.25)
        lab_html = f'<div class="y7-l cf-lab" style="left:{(W - lw_) / 2:.0f}px; top:{bot + (34 if P else 22):.0f}px; width:{lw_:.0f}px; font-size:{lpx:.0f}px; text-align:center">{_lines(X, ll)}</div>'
        bot += (34 if P else 22) + lpx * 1.25 * len(ll)
    if P and bot > 1350:
        _err(F, "文字放不下：标题、数字和标签加起来超出竖屏的读字区，缩短标题或标签")
    # ---- the burst
    land = _cue(X, p, t, d, vs or text, t + min(1.8, d * 0.38), 1.0, 2.6)
    half = tw / 2 if not vs else min(tw, npx * (_numw(vs) + 0.4)) / 2
    rect = (W / 2 - half, min(nb_top, 230.0 if P else 100.0), W / 2 + half, bot)
    sims = _confetti_sim(origins, count, floor, depth, W, H, _seed(F, cid, count), P, rect)
    pop_html = ""
    tips = []
    for i, (px_, py_, ang) in enumerate(pops):
        c1, c2 = cols[i % len(cols)], cols[(i + 1) % len(cols)]
        tipx = px_ - math.sin(math.radians(ang)) * 300
        tipy = py_ + math.cos(math.radians(ang)) * 300
        tips.append(tipy)
        pop_html += (f'<i class="cf-sh" style="left:{tipx - 80:.0f}px; top:{max(tipy, floor) - 16:.0f}px"></i>'
                     f'<div class="cf-pop cf-p{i}" data-a="{ang:.1f}" style="left:{tipx:.0f}px; top:{tipy - 300:.0f}px; --c1:{c1}; --c2:{c2}; transform-origin:0 300px; transform:rotate({ang:.1f}deg)">'
                     f'<i class="cone"></i><i class="rim"></i></div>')
    inner = (f'<div class="y7-floor" style="top:{floor:.0f}px"></div><canvas class="y7-cv cf-back"></canvas>'
             + "".join(html) + blk + lab_html + pop_html + '<canvas class="y7-cv cf-front"></canvas>')
    _css(X, "fx-y7-conf", CONF_CSS)
    s = _stage(X, cid, t, d, p, "cf", inner, S)
    tab = []
    meta = []
    for sm in sims:
        n0 = len(tab) // 2
        for x_, y_ in sm["xy"]:
            tab += [x_, y_]
        tab += [sm["end"][0], sm["end"][1]]
        meta.append([n0, len(sm["xy"]) + 1, _r(sm["land"], 3), sm["kind"], sm["layer"], _r(sm["size"]), sm["c"], round(sm["r0"]), round(sm["wr"]),
                     _r(sm["ph"], 2), _r(sm["fw"], 2), sm["front"]])
    C = {"W": W, "H": H, "P": 1 if P else 0, "L": _r(land - t, 3), "tab": _b64(tab), "m": meta, "cols": cols, "val": val, "dec": dec,
         "pre": pre, "suf": suf, "org": [[o[0], o[1], o[2]] for o in origins], "tip": _r(max(tips)), "dark": 1 if S["dark"] else 0,
         "bk": [round(v * 0.42) for v in _rgb(S["accent"])]}
    js = r"""
// the paper canvas in front of the text is transparent except where a piece is; pieces crossing the text for 0.7 s are the design
qa('.y7-t, .y7-t *, .y7-n, .y7-n *, .y7-l, .y7-l *, .cf-numwrap').forEach(e=>e.setAttribute('data-layout-allow-occlusion',''));
const cb=q('.cf-back'), cf=q('.cf-front'); for(const c of [cb,cf]){ c.width=C.W; c.height=C.H; c.style.width=C.W+'px'; c.style.height=C.H+'px'; }
const gb=cb.getContext('2d'), gf=cf.getContext('2d'); const V=q('.cf-v'), NW=q('.cf-numwrap'), LB=q('.cf-lab'), TX=q('.cf-txt'), POPS=qa('.cf-pop');
const TB=I16(C.tab), NQ=10;
const mixc=(h,to,w)=>{ const a=rgb(h); return 'rgb('+a.map(v=>Math.round(v+(to-v)*w)).join(',')+')'; };
// light side flashes towards white, dark side sinks towards black, as the piece turns
const LIT=C.cols.map(c=>{ const o=[]; for(let i=0;i<=NQ;i++){ const k=i/NQ; o.push(mixc(c,255,0.04+0.52*Math.pow(k,3))); } return o; });
const DRK=C.cols.map(c=>{ const o=[]; for(let i=0;i<=NQ;i++){ const k=i/NQ; const a=rgb(c), w=0.60-0.20*k; o.push('rgb('+a.map((v,q)=>Math.round(v+(C.bk[q]-v)*w)).join(',')+')'); } return o; });
const col=(c,fl)=>(fl>=0?LIT:DRK)[c][Math.round(Math.abs(fl)*NQ)];
// out-of-focus sprites for the pieces that pass the lens
const SPR=C.cols.map(c=>[0.12,-1].map(sd=>{ const k=mk(120,80), x=k.getContext('2d'); x.filter='blur(5px)'; x.fillStyle=sd>0?mixc(c,255,0.22):mixc(c,0,0.40); x.fillRect(20,20,80,40); return k; }));
const REST=C.m.map((m,i)=>i).filter(i=>C.m[i][2]>0&&C.m[i][4]<2&&C.m[i][3]!==2).sort((a,b)=>TB[2*(C.m[a][0]+C.m[a][1]-1)+1]-TB[2*(C.m[b][0]+C.m[b][1]-1)+1]);
const at=(m,u)=>{ const n=m[1], o=m[0]; const P=(i)=>{ const j=o+cl(i,0,n-1); return [TB[2*j],TB[2*j+1]]; }; if(u<=0) return P(0);
  const last=n-2; const f=u*20; if(m[2]>0&&u>=m[2]) return P(n-1);
  if(f>=last){ const span=m[2]>0?Math.max(0.05,m[2]*20-last):1; const w=c01((f-last)/span), a=P(last), b=P(n-1); return [lerp(a[0],b[0],w),lerp(a[1],b[1],w)]; }
  const i=Math.floor(f), w=f-i, a=P(i-1), b=P(i), c=P(i+1), d=P(i+2<=last?i+2:i+1), r=[]; for(let k=0;k<2;k++) r.push(0.5*(2*b[k]+(c[k]-a[k])*w+(2*a[k]-5*b[k]+4*c[k]-d[k])*w*w+(3*b[k]-a[k]-3*c[k]+d[k])*w*w*w)); return r; };
const D2R=Math.PI/180;
const drawCurl=(g,w,c,fl)=>{ const L=w*1.9; g.lineWidth=w*0.30; g.lineCap='butt'; for(let i=0;i<12;i++){ const p=(j)=>[(j/12-0.5)*L, Math.sin(j*1.15+fl*2)*w*0.38]; const a=p(i), b=p(i+1.15); g.strokeStyle=Math.cos(i*1.15+fl*2)>=0?col(c,0.75):col(c,-0.6); g.beginPath(); g.moveTo(a[0],a[1]); g.lineTo(b[0],b[1]); g.stroke(); } };
const flipAt=(m,u)=>Math.cos(m[9]+6.283*m[10]*u);
const drawRest=(g,m)=>{ const e=2*(m[0]+m[1]-1), x=TB[e], y=TB[e+1], w=m[5]*(m[4]?1.12:1.2), fl=flipAt(m,m[2])>=0?0.55:-0.55, a=(m[7]+m[8]*m[2]*0.6)*D2R, ca=Math.cos(a), sa=Math.sin(a), k=0.56;
  if(m[3]===1){ g.save(); g.translate(x,y); g.scale(1,k); g.rotate(a); drawCurl(g,w,m[6],fl); g.restore(); return; }
  const h=w*0.58; g.setTransform(ca,sa*k,-sa,ca*k,x+2.5,y+4); g.fillStyle='rgba(0,0,0,'+(C.dark?0.45:0.24)+')'; g.fillRect(-w/2,-h/2,w,h);
  g.setTransform(ca,sa*k,-sa,ca*k,x,y); g.fillStyle=col(m[6],fl); g.fillRect(-w/2,-h/2,w,h); g.setTransform(1,0,0,1,0,0); };
const drawAir=(g,m,u)=>{ const w=m[5], fl=flipAt(m,u), a=(m[7]+m[8]*u*0.6)*D2R;
  if(m[4]===2){ // near the lens: grows as it comes, soft, smeared along its path
    const sc=(0.35+0.65*ss(0,0.6,u))*w/80, sp=SPR[m[6]][fl>=0?0:1], ky=Math.max(0.16,Math.abs(fl)); for(let j=0;j<5;j++){ const q0=at(m,u-j*0.009); g.save(); g.globalAlpha=j===0?0.55:0.26; g.translate(q0[0],q0[1]); g.rotate(a); g.scale(sc,sc*ky*1.15); g.drawImage(sp,-60,-40); g.restore(); } return; }
  const q0=at(m,u); if(q0[1]>C.H+60) return; if(m[3]===1){ g.save(); g.translate(q0[0],q0[1]); g.rotate(a); drawCurl(g,w,m[6],m[9]+u*5); g.restore(); return; }
  const h=w*0.58*Math.max(0.10,Math.abs(fl)), ca=Math.cos(a), sa=Math.sin(a); g.setTransform(ca,sa,-sa,ca,q0[0],q0[1]); g.fillStyle=col(m[6],fl); g.fillRect(-w/2,-h/2,w,h); g.setTransform(1,0,0,1,0,0); };
const drawStream=(g,m,u)=>{ const N=30, lag=0.021, pts=[], e=2*(m[0]+m[1]-1), tl=m[2]>0?m[2]:99; for(let k=0;k<N;k++){ const uk=u-k*lag, p=at(m,uk); const w=ss(tl-0.35,tl+0.05,uk); const wob=(1-w)*Math.min(1,Math.max(0,uk)*2.5)*(8+k*0.5);
   pts.push([p[0]+wob*Math.sin(k*0.62+u*9+m[9])+w*((k-N/2)*7.5), p[1]+wob*0.4*Math.cos(k*0.5+m[9])+w*(Math.sin(k*0.75+m[9])*13)]); }
  g.lineCap='round'; g.lineJoin='round'; for(let k=0;k<N-1;k++){ const s1=Math.sin(k*0.62+u*(u<tl?9:0)+m[9]); g.lineWidth=(C.P?11:9)*(0.45+0.55*Math.abs(s1)); g.strokeStyle=s1>=0?col(m[6],0.25+0.6*s1):col(m[6],s1); g.beginPath(); g.moveTo(pts[k][0],pts[k][1]); g.lineTo(pts[k+1][0],pts[k+1][1]); g.stroke(); } };
const smoke=(g,tt)=>{ C.org.forEach((o,oi)=>{ const dx=Math.sin(o[2]*D2R), dy=-Math.cos(o[2]*D2R);
  if(tt<0.12){ const f=1-tt/0.12, R=(C.P?250:200)*(0.6+0.4*tt/0.12); const gr=g.createRadialGradient(o[0]+dx*30,o[1]+dy*30,0,o[0]+dx*30,o[1]+dy*30,R); gr.addColorStop(0,'rgba(255,250,225,'+(0.95*f).toFixed(3)+')'); gr.addColorStop(0.4,'rgba(255,225,140,'+(0.5*f).toFixed(3)+')'); gr.addColorStop(1,'rgba(255,210,120,0)'); g.fillStyle=gr; g.fillRect(o[0]-R*1.3,o[1]-R*1.3,R*2.6,R*2.6); }
  for(let k=0;k<11;k++){ const h1=HS(oi*50+k*3+1), h2=HS(oi*50+k*3+2), h3=HS(oi*50+k*3+3), life=0.75+0.42*h1, u=tt/life; if(u>=1) continue; const go=eo(u)*(150+260*h2), x=o[0]+dx*go+(h3-0.5)*190*eo(u), y=o[1]+dy*go-70*u*u, R=30+(75+55*h1)*eo(u); const al=(C.dark?0.26:0.46)*(1-u)*(1-u)*Math.min(1,tt/0.03), t0=C.dark?'205,205,210,':'140,134,126,';
   const gr=g.createRadialGradient(x,y,0,x,y,R); gr.addColorStop(0,'rgba('+t0+al.toFixed(3)+')'); gr.addColorStop(0.55,'rgba('+t0+(al*0.6).toFixed(3)+')'); gr.addColorStop(1,'rgba('+t0+'0)'); g.fillStyle=gr; g.fillRect(x-R,y-R,2*R,2*R); } }); };
const draw=(T)=>{ gb.clearRect(0,0,C.W,C.H); gf.clearRect(0,0,C.W,C.H); const L=C.L, tt=T-L;
 if(V){ const u=c01((T-(L-1.25))/1.25); const v=C.val*(1-Math.pow(1-u,3)); V.textContent=C.pre+v.toLocaleString('en-US',{minimumFractionDigits:C.dec,maximumFractionDigits:C.dec})+C.suf; }
 const ui=eo(T/0.5); if(NW){ const b=tt>0?0.07*Math.exp(-tt*7)*Math.cos(tt*18):0; NW.style.translate='0 '+((1-ui)*30).toFixed(1)+'px'; NW.style.scale=(1+b).toFixed(4); }
 if(TX) TX.style.translate='0 '+((1-ui)*30).toFixed(1)+'px'; if(LB){ const u=eo((T-0.05)/0.5); LB.style.translate='0 '+((1-u)*22).toFixed(1)+'px'; }
 // poppers: they brace just before the shot, then kick back on their tips
 POPS.forEach((e,i)=>{ const a=+e.dataset.a, sg=a>=0?1:-1; let da=0, sq=0; if(tt<0){ const w=ss(-0.28,-0.04,tt); da=3*w; sq=0.05*w; } else { da=-17*Math.exp(-tt*5.5)*Math.cos(tt*13); sq=0.16*Math.exp(-tt*8)*Math.cos(tt*20); }
  e.style.transform='translateY('+((1-ui)*26).toFixed(1)+'px) rotate('+(a+da*sg).toFixed(2)+'deg) scale('+(1+sq*0.5).toFixed(4)+','+(1-sq).toFixed(4)+')'; });
 if(tt<0) return; if(tt<1.2) smoke(gf,tt);
 for(const i of REST){ const m=C.m[i]; if(tt>=m[2]) drawRest(TB[2*(m[0]+m[1]-1)+1]>C.tip?gf:gb,m); }
 for(let ly=0;ly<3;ly++) for(const m of C.m){ if(m[4]!==ly) continue; const g=m[11]?gf:gb; if(m[3]===2){ drawStream(tt>m[2]&&m[2]>0?gb:g,m,tt); continue; } if(m[2]>0&&tt>=m[2]) continue; drawAir(g,m,tt); }
};
"""
    _driver(X, s, t, d, C, js)
    X.tw(f'tl.fromTo("{s} .y7-t:not(.cf-txt)", {{y:22}}, {{y:0, duration:0.45, ease:"power3.out", immediateRender:true}}, {t + 0.02:.3f});')
    A.hold_push(X, f"{s} .y7-root", land + 0.8, t + d, 1.035, "50% 13%")
    X.sfx(land - 1.25, "tick", 0.3)
    X.sfx(land, "pop", 0.55, at="hit")
    X.sfx(land + 0.05, "paper", 0.35, at="hit")


# ================================================================================================ badge_unlock
BADGE_CSS = r"""
.y7-root .bu-pend { position:absolute; width:0; height:0; }
.y7-root .bu-rib { position:absolute; left:0; top:0; overflow:visible; }
.y7-root .bu-med { position:absolute; perspective:1400px; }
.y7-root .bu-flip { position:absolute; inset:0; transform-style:preserve-3d; }
.y7-root .bu-face { position:absolute; inset:0; border-radius:50%; overflow:hidden; display:flex; flex-direction:column; align-items:center; justify-content:center; }
.y7-root .bu-face .rim { position:absolute; inset:0; border-radius:50%; background:conic-gradient(from 200deg, var(--g1), var(--g2), var(--g1), var(--g2), var(--g1)); }
.y7-root .bu-face .disc { position:absolute; inset:7%; border-radius:50%; background:radial-gradient(circle at 38% 30%, color-mix(in srgb, var(--d1) 70%, #fff), var(--d1) 55%, color-mix(in srgb, var(--d1) 70%, #000));
  box-shadow:inset 0 0 0 6px color-mix(in srgb, var(--g2) 80%, #000), inset 0 18px 30px color-mix(in srgb, #fff 18%, transparent); }
.y7-root .bu-face .dots { position:absolute; inset:10%; border-radius:50%; border:4px dotted color-mix(in srgb, var(--ink) 35%, transparent); }
.y7-root .bu-face .n { position:relative; font-family:var(--f-num, var(--f-display)); font-weight:900; line-height:.92; color:var(--ink); letter-spacing:-.03em; font-variant-numeric:tabular-nums;
  text-shadow:0 3px 0 color-mix(in srgb, #000 22%, transparent); }
.y7-root .bu-face .u { position:relative; font-family:var(--f-display); font-weight:900; line-height:1; color:var(--ink); }
.y7-root .bu-face .ic { position:relative; width:15%; height:10%; margin-bottom:1%; }
.y7-root .bu-grey { filter:saturate(0) brightness(1.05); }
.y7-root .bu-sheen { position:absolute; inset:-20%; background:linear-gradient(115deg, transparent 40%, color-mix(in srgb, #fff 75%, transparent) 50%, transparent 60%); opacity:0; mix-blend-mode:screen; }
.y7-root .bu-ring { position:absolute; overflow:visible; }
.y7-root .bu-sp { position:absolute; left:0; top:0; width:44px; height:12px; margin:-6px 0 0 -22px; border-radius:6px; background:var(--acc2); opacity:0; }
.y7-root .bu-cap { position:absolute; text-align:center; }
.y7-root .bu-gridcam { position:absolute; left:0; right:0; bottom:0; perspective:2600px; perspective-origin:50% 0%; overflow:hidden; }
.y7-root .bu-grid { position:absolute; left:50%; top:0; transform-origin:50% 0; display:grid; }
.y7-root .bu-tile { border-radius:10px; background:color-mix(in srgb, var(--fg) 12%, var(--bg)); box-shadow:inset 0 -5px 0 color-mix(in srgb, #000 12%, transparent); }
.y7-root .bu-tile.on { background:var(--mark); }
"""

ICONS = {
    "star": "M50 6 L62 38 L96 38 L68 58 L79 92 L50 71 L21 92 L32 58 L4 38 L38 38 Z",
    "check": "M14 52 L38 76 L88 22 L98 32 L38 94 L4 62 Z",
    "flame": "M50 4 C62 26 84 38 80 66 C77 86 62 96 50 96 C36 96 20 86 20 64 C20 48 32 40 36 26 C44 40 46 48 50 52 C54 40 56 24 50 4 Z",
    "bolt": "M58 4 L18 56 L46 56 L38 96 L82 40 L54 40 Z",
    "crown": "M6 30 L28 54 L50 18 L72 54 L94 30 L86 86 L14 86 Z",
}


def badge_unlock(X, cid, t, d, p):
    """成就解锁 Badge Unlock: a grey medal hangs on its ribbon (idle sway on the pendulum law) while one floor tile per
    real unit (day, order …) lights and the ring round the medal fills to value ÷ goal. When the last tile lights and
    value ≥ goal, the medal turns edge-on (0 → 90°), switches to colour exactly there, comes round (−90 → 0°) with one
    115° sheen pass and six sparks at 60°, and the ribbon swings with a damped pendulum; the caption rises 8 px.
    Below the goal it stays grey and says what is missing."""
    F = "badge_unlock"
    raw = p.get("value")
    if raw is None or raw == "":
        A.need(F, t, p, ["`value`（达到的真实数，如 30）"])
        raw = 1
    val, pre, suf, dec = _amount(F, "`value`", raw)
    goal = val
    if p.get("goal") not in (None, ""):
        goal, _a, _b, _c = _amount(F, "`goal`", p.get("goal"))
    if goal <= 0 or val < 0:
        _err(F, "`value` 不能是负数，`goal` 要大于 0")
    unit = _str(p.get("unit"))
    title = _str(p.get("title"))
    sub = _str(p.get("sub"))
    icon = _str(p.get("icon") or "star")
    if icon in ICONS:
        ipath = ICONS[icon]
    elif re.fullmatch(r"[MmLlHhVvCcSsQqTtAaZz0-9 ,.\-]+", icon) and icon[:1] in "Mm":
        ipath = icon
    else:
        _err(F, f"`icon` 写 star / check / flame / bolt / crown，或一条 SVG 路径（viewBox 0 0 100 100），现在是 {icon!r}")
    unlocked = val >= goal - 1e-9
    if not unlocked and not sub:
        sub = f"还差 {_fmtn(goal - val, dec)}{unit}"
    S = _style(X, p)
    P = X.portrait
    W, H = X.W, X.H
    # tiles: one per unit up to 140, else one per a nice step
    per = 1.0
    if goal > 140:
        per = 1.0
        for m in (2, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000, 2000, 5000, 10000):
            if goal / m <= 140:
                per = float(m)
                break
        else:
            per = goal / 140.0
    ntile = int(math.ceil(goal / per - 1e-9))
    nlit = int(math.floor(val / per + 1e-9))
    nlit = min(nlit, ntile)
    dayish = any(ch in unit for ch in "天日")
    if dayish and ntile <= 84:
        cols = 7
    elif P:
        cols = max(4, min(13, int(math.ceil(math.sqrt(ntile * 1.2)))))
    else:
        cols = 10
    rows = int(math.ceil(ntile / cols))
    # geometry
    if P:
        R = 280.0
        mcx, mcy = 540.0, 712.0
        pivot = (540.0, -146.0)
        cap_top = 1046.0          # title and sub end above y 1290, where the spoken line starts
        grid_top = 1390.0
        tw = 960.0
    else:
        R = 300.0
        mcx, mcy = 560.0, 600.0
        pivot = (560.0, -120.0)
        cap_top = 0
        grid_top = 0
        tw = 760.0
    L = mcy - pivot[1]
    vs = _fmtn(val, dec, pre, suf) if unlocked else _fmtn(val, dec, pre, suf)
    nem = _numw(vs)
    npx = min(290.0, (2 * R * 0.70) / max(0.6, nem))
    if P and npx < 260:
        _warn(f"{F}: value {vs!r} is long; badge number {npx:.0f}px")
    upx = max(56.0 if P else 52.0, npx * 0.22) if unit else 0
    X.used_text.update("0123456789,.-" + vs + unit + pre + suf)
    ring_r = R + 26
    # colours
    gold1, gold2 = _mix(S["accent2"], "#fff2c4", 0.35), _mix(S["accent2"], "#7a5a10", 0.35)
    disc = S["accent"]
    ink = "#ffffff" if _lum(disc) < 0.35 else "#1a1408"
    face = (f'<i class="rim"></i><i class="disc"></i><i class="dots"></i>'
            f'<svg class="ic" viewBox="0 0 100 100"><path d="{ipath}" fill="{ink}" opacity=".85"/></svg>'
            f'<span class="n" style="font-size:{npx:.0f}px">{_esc(_fmtn(0, dec, pre, suf))}</span>'
            + (f'<span class="u" style="font-size:{upx:.0f}px">{X.rich(unit)}</span>' if unit else ""))
    fv = f"--g1:{gold1}; --g2:{gold2}; --d1:{disc}; --ink:{ink}"
    rib_w = 150.0
    rib = (f'<svg class="bu-rib" width="10" height="10"><g>'
           f'<path d="M{-rib_w * 0.9:.0f} 0 L{-rib_w * 0.9 + rib_w * 0.62:.0f} 0 L{rib_w * 0.30:.0f} {L - R + 30:.0f} L{-rib_w * 0.30:.0f} {L - R + 30:.0f} Z" fill="{S["accent"]}"/>'
           f'<path d="M{rib_w * 0.9:.0f} 0 L{rib_w * 0.9 - rib_w * 0.62:.0f} 0 L{-rib_w * 0.30:.0f} {L - R + 30:.0f} L{rib_w * 0.30:.0f} {L - R + 30:.0f} Z" fill="{_mix(S["accent"], "#000", 0.25)}"/>'
           f'<path d="M{-rib_w * 0.9 + rib_w * 0.25:.0f} 0 L{-rib_w * 0.9 + rib_w * 0.37:.0f} 0 L{rib_w * 0.02:.0f} {L - R + 30:.0f} L{-rib_w * 0.08:.0f} {L - R + 30:.0f} Z" fill="{S["accent2"]}" opacity=".9"/>'
           f'<rect x="{-rib_w * 0.36:.0f}" y="{L - R + 4:.0f}" width="{rib_w * 0.72:.0f}" height="40" rx="10" fill="{gold2}"/></g></svg>')
    circ = 2 * math.pi * ring_r
    ring = (f'<svg class="bu-ring" style="left:{-ring_r - 12:.0f}px; top:{L - ring_r - 12:.0f}px" width="{2 * ring_r + 24:.0f}" height="{2 * ring_r + 24:.0f}">'
            f'<circle cx="{ring_r + 12:.0f}" cy="{ring_r + 12:.0f}" r="{ring_r:.0f}" fill="none" stroke="{_mix(S["fg"], S["bg"], 0.82)}" stroke-width="12"/>'
            f'<circle class="bu-prog" cx="{ring_r + 12:.0f}" cy="{ring_r + 12:.0f}" r="{ring_r:.0f}" fill="none" stroke="{S["mark"]}" stroke-width="12" stroke-linecap="round"'
            f' stroke-dasharray="{circ:.1f}" stroke-dashoffset="{circ:.1f}" transform="rotate(-90 {ring_r + 12:.0f} {ring_r + 12:.0f})"/></svg>')
    sparks = ""
    for k in range(6):
        sparks += f'<i class="bu-sp" style="transform:translate(0px,{L:.0f}px) rotate({k * 60 - 90}deg)"></i>'
    med = (f'<div class="bu-med" style="left:{-R:.0f}px; top:{L - R:.0f}px; width:{2 * R:.0f}px; height:{2 * R:.0f}px"><div class="bu-flip">'
           f'<div class="bu-face bu-grey" style="{fv}">{face}</div>'
           f'<div class="bu-face bu-col" style="{fv}; opacity:0">{face}<i class="bu-sheen"></i></div></div></div>')
    shadow = f'<i style="position:absolute; left:{-R * 0.9:.0f}px; top:{L + R * 0.86:.0f}px; width:{R * 1.8:.0f}px; height:{R * 0.3:.0f}px; border-radius:50%; background:radial-gradient(closest-side, rgba(0,0,0,{0.28 if not S["dark"] else 0.5}), transparent); filter:blur(6px)"></i>'
    pend = f'<div class="bu-pend" style="left:{pivot[0]:.0f}px; top:{pivot[1]:.0f}px">{rib}{shadow}{ring}{med}{sparks}</div>'
    # caption + grid
    cap = ""
    if P:
        y = cap_top
        if title:
            tpx, tl = _split(title, 840, 108, 96, 1, 1.16)
            cap += f'<div class="y7-t bu-cap bu-c1" style="left:120px; top:{y:.0f}px; width:840px; font-size:{tpx:.0f}px">{_lines(X, tl)}</div>'
            y += tpx * 1.16 + 14
        if sub:
            spx, sl = _split(sub, 840, 56, 44, 2, 1.25)
            cap += f'<div class="y7-l bu-cap bu-c2" style="left:120px; top:{y:.0f}px; width:840px; font-size:{spx:.0f}px">{_lines(X, sl)}</div>'
            y += spx * 1.25 * len(sl)
        if y > 1350:
            _err(F, "标题 / 副标题太长，竖屏放不下")
        cell = min(190.0, 770.0 / cols, 760.0 / max(1, rows))
        gap_ = cell * 0.14
        grid = (f'<div class="bu-gridcam" style="top:{grid_top:.0f}px"><div class="bu-grid" style="grid-template-columns:repeat({cols}, {cell - gap_:.0f}px); gap:{gap_:.0f}px; '
                f'margin-left:{-(cols * cell - gap_) / 2:.0f}px; transform:rotateX(54deg) translateY(44px)">'
                + "".join(f'<i class="bu-tile tl{k}" style="height:{cell - gap_:.0f}px"></i>' for k in range(ntile)) + '</div></div>')
        floor_html = f'<div class="y7-floor" style="top:{grid_top - 10:.0f}px"></div>'
    else:
        x_ = 1000.0
        y = 220.0
        if title:
            tpx, tl = _split(title, 820, 84, 56, 2, 1.16)
            cap += f'<div class="y7-t bu-cap bu-c1" style="left:{x_:.0f}px; top:{y:.0f}px; width:820px; font-size:{tpx:.0f}px; text-align:left">{_lines(X, tl)}</div>'
            y += tpx * 1.16 * len(tl) + 14
        if sub:
            spx, sl = _split(sub, 820, 46, 34, 2, 1.25)
            cap += f'<div class="y7-l bu-cap bu-c2" style="left:{x_:.0f}px; top:{y:.0f}px; width:820px; font-size:{spx:.0f}px; text-align:left">{_lines(X, sl)}</div>'
            y += spx * 1.25 * len(sl)
        cell = min(78.0, 800.0 / cols, 380.0 / max(1, rows))
        gap_ = cell * 0.16
        grid = (f'<div class="bu-grid" style="left:{x_:.0f}px; top:{max(y + 40, 600):.0f}px; transform:none; grid-template-columns:repeat({cols}, {cell - gap_:.0f}px); gap:{gap_:.0f}px">'
                + "".join(f'<i class="bu-tile tl{k}" style="height:{cell - gap_:.0f}px"></i>' for k in range(ntile)) + '</div>')
        floor_html = '<div class="y7-floor" style="top:1000px"></div>'
    X.used_text.update(title + sub)
    U = _cue(X, p, t, d, unit and vs, t + min(2.8, d * 0.5), 1.4, 2.0)
    inner = floor_html + grid + pend + cap
    _css(X, "fx-y7-badge", BADGE_CSS)
    s = _stage(X, cid, t, d, p, "bu", inner, S)
    C = {"U": _r(U - t, 3), "nt": ntile, "nl": nlit, "per": per, "val": val, "goal": goal, "dec": dec, "pre": pre, "suf": suf, "ok": 1 if unlocked else 0,
         "circ": _r(circ, 1), "L": L, "R": R, "w": 3.2, "fin": vs}
    js = r"""
const PEND=q('.bu-pend'), FLIP=q('.bu-flip'), GREY=q('.bu-grey'), COL=q('.bu-col'), SH=q('.bu-sheen'), PROG=q('.bu-prog'), NS=qa('.bu-face .n'), SP=qa('.bu-sp'), C1=q('.bu-c1'), C2=q('.bu-c2'), TL=qa('.bu-tile');
const fmt=(v)=>C.pre+v.toLocaleString('en-US',{minimumFractionDigits:C.dec,maximumFractionDigits:C.dec})+C.suf;
const draw=(T)=>{ const U=C.U, t0=0.35;
 // tiles light one by one, accelerating (a streak building up), the last real one exactly at U
 let lit=0; if(T>t0){ const u=c01((T-t0)/(U-t0)); lit=Math.floor(C.nl*(0.25*u+0.75*u*u)+1e-6); if(T>=U) lit=C.nl; }
 for(let k=0;k<TL.length;k++){ const on=k<lit; const e=TL[k]; if(on!==e.classList.contains('on')) e.classList.toggle('on',on); }
 const cnt=Math.min(C.val, lit*C.per); const txt=(T>=U)?C.fin:fmt(cnt); for(const n of NS) n.textContent=txt;
 if(PROG) PROG.setAttribute('stroke-dashoffset',(C.circ*(1-Math.min(1,cnt/C.goal))).toFixed(1));
 // the pendulum: idle sway, a damped swing after the unlock kick
 let th=0.7*Math.sin(C.w*T); const k=T-U; if(C.ok&&k>0) th+=-5.5*Math.exp(-0.45*k)*Math.sin(C.w*k);
 PEND.style.transform='rotate('+th.toFixed(3)+'deg)';
 // the flip: 0→90 (grey), colour switches edge-on, −90→0 with scale .92→1
 let ry=0, sc=1, col=0; if(C.ok&&k>0){ if(k<0.2){ ry=90*ein(k/0.2); } else { const u=eo((k-0.2)/0.45); ry=-90*(1-u); sc=0.92+0.08*u; col=1; } }
 if(C.ok&&k>=0.2) col=1; FLIP.style.transform='rotateY('+ry.toFixed(2)+'deg) scale('+sc.toFixed(4)+')';
 op(GREY,col?0:0.55+0.0); op(COL,col);
 if(SH){ const u=c01((k-0.62)/0.5); SH.style.opacity=(C.ok&&k>0.62&&u<1)?Math.sin(u*Math.PI).toFixed(3):'0'; SH.style.transform='translateX('+(-70+140*u).toFixed(1)+'%)'; }
 SP.forEach((e,i)=>{ const u=(k-0.62)/0.6; if(!C.ok||u<0||u>1){ e.style.opacity=0; return; } const a=i*60-90, r=C.R+30+150*eo(u); e.style.opacity=(1-u).toFixed(3);
  e.style.transform='translate('+(r*Math.cos(a*Math.PI/180)).toFixed(1)+'px,'+(C.L+r*Math.sin(a*Math.PI/180)).toFixed(1)+'px) rotate('+a+'deg) scaleX('+(1-0.6*u).toFixed(3)+')'; });
 const cu=eo((k-0.75)/0.5); for(const [e,dl] of [[C1,0],[C2,0.12]]){ if(!e) continue; const v=C.ok?eo((k-0.75-dl)/0.5):eo((T-U-dl)/0.5); if(e===C1){ const w=eo(T/0.45); const b=C.ok&&k>0.62?0.06*Math.exp(-(k-0.62)*5)*Math.sin((k-0.62)*14):0; e.style.transform='translateY('+((1-w)*18).toFixed(1)+'px) scale('+(1+b).toFixed(4)+')'; continue; } op(e,v); e.style.transform='translateY('+((1-v)*8).toFixed(1)+'px)'; }
};
"""
    _driver(X, s, t, d, C, js)
    X.sfx(t + 0.4, "tick", 0.25)
    if unlocked:
        X.sfx(U + 0.2, "whoosh_soft", 0.3, at="hit")
        X.sfx(U + 0.62, "bell", 0.45, at="hit")
    A.hold_push(X, f"{s} .y7-root", U + 0.8, t + d, 1.035, "50% 13%")


# ================================================================================================ arc_collect
ARC_CSS = r"""
.y7-root .ac-jar { position:absolute; box-sizing:border-box; border:6px solid color-mix(in srgb, var(--fg) 26%, transparent); border-top:none; border-radius:0 0 70px 70px;
  background:linear-gradient(90deg, color-mix(in srgb, var(--fg) 6%, transparent), transparent 30%, transparent 70%, color-mix(in srgb, var(--fg) 8%, transparent)); }
.y7-root .ac-rim { position:absolute; border-radius:50%; border:6px solid color-mix(in srgb, var(--fg) 30%, transparent); box-sizing:border-box; }
.y7-root .ac-glint { position:absolute; width:22px; border-radius:11px; background:linear-gradient(180deg, color-mix(in srgb, #fff 55%, transparent), transparent); }
.y7-root .ac-sh { position:absolute; border-radius:50%; background:radial-gradient(closest-side, rgba(0,0,0,.30), transparent); }
.y7-root .ac-pill { position:absolute; left:0; top:0; border-radius:999px; display:flex; align-items:center; justify-content:center; white-space:nowrap; opacity:0;
  font-family:var(--f-num, var(--f-display)); font-weight:900; box-shadow:0 10px 24px rgba(0,0,0,.18); transform-origin:50% 50%; }
.y7-root .ac-pill b { font-weight:900; }
.y7-root .ac-cnt { position:absolute; text-align:right; }
.y7-root .ac-num { transform-origin:100% 85%; }
"""


def arc_collect(X, cid, t, d, p):
    """飞入计数 Arc Collect: each reward pill (+¥300) pops mid-frame (0.85 → 1, hold 0.3 s), then flies a true
    ballistic arc (constant gravity, the apex 14 % of the travel above the start) into a glass jar, stretching along
    its path, and lands as a layer whose thickness is its amount (the full jar = the total). Each landing squashes the
    layer and bumps the counter (1.12 / 0.9) while its digits roll; the final total glows once."""
    F = "arc_collect"
    raw = p.get("items")
    if not isinstance(raw, (list, tuple)) or not raw:
        A.need(F, t, p, ["`items`（每次进账的真实金额列表，如 [300, 300, 450]）"])
        raw = [1]
    if len(raw) > 12:
        _err(F, f"`items` 最多 12 项（现在 {len(raw)} 项）——合并成几笔或拆成两拍")
    items = []
    pre = suf = ""
    dec = 0
    for i, it in enumerate(raw):
        lab = ""
        v = it
        if isinstance(it, dict):
            v = it.get("value")
            lab = _str(it.get("label"))
        a_, p_, s_, dc = _amount(F, f"`items` 第 {i + 1} 项", v)
        if a_ <= 0:
            _err(F, f"`items` 第 {i + 1} 项要大于 0")
        if i == 0:
            pre, suf = p_, s_
        dec = max(dec, dc)
        items.append({"v": a_, "lab": lab})
    unit = _str(p.get("unit"))
    if not pre and p.get("prefix"):
        pre = _str(p.get("prefix"))
    start = 0.0
    if p.get("start") not in (None, ""):
        start, _a, _b, _c = _amount(F, "`start`", p.get("start"))
    total = sum(it["v"] for it in items)
    final = start + total
    label = _str(p.get("label")) or "合计"
    title = _str(p.get("title"))
    S = _style(X, p)
    P = X.portrait
    W, H = X.W, X.H
    n = len(items)
    # ---- layout
    if P:
        G = A.frame(X, p)
        ty = max(220.0, G["y0"] + 10)
        cnt_r = 1020.0
        cw = 960.0
        lpx = 52
        fin_s = _fmtn(final, dec, pre, suf) + (unit if unit else "")
        npx = min(300.0, cw / max(1.0, _numw(fin_s)))
        cnt_top = ty
        th_html = ""
        if title:
            th_html, th, _tp = _title_html(X, title, 60, ty, 960, 100, 96, "left", 1)
            cnt_top = ty + th + 20
        num_top = cnt_top + lpx * 1.3
        pop = (250.0, 930.0)
        jx0, jx1 = 330.0, 990.0
        rim_y = 1130.0
        floor = 1762.0
        jbot = floor - 6
        pill_px = 92.0
    else:
        cnt_r = 1840.0
        cw = 760.0
        lpx = 40
        fin_s = _fmtn(final, dec, pre, suf) + (unit if unit else "")
        npx = min(240.0, cw / max(1.0, _numw(fin_s)))
        th_html = ""
        if title:
            th_html, th, _tp = _title_html(X, title, 110, 96, 900, 84, 60, "left", 2)
        cnt_top = 96.0
        num_top = cnt_top + lpx * 1.3
        pop = (330.0, 560.0)
        jx0, jx1 = 700.0, 1400.0
        rim_y = 440.0
        floor = 1030.0
        jbot = floor - 6
        pill_px = 76.0
    if P and num_top + npx > 1000:
        _err(F, "标题太长：计数器被挤得太低")
    jw = jx1 - jx0
    jcx = (jx0 + jx1) / 2
    fill_h = (jbot - rim_y - 40) * 0.86
    # layer thickness ∝ amount; the full stack = the total (min 10 px each, then rescaled)
    th_ = [max(10.0, it["v"] / total * fill_h) for it in items]
    sc_ = fill_h / sum(th_)
    th_ = [x * sc_ for x in th_]
    tops = []
    acc = 0.0
    for x in th_:
        acc += x
        tops.append(jbot - 6 - acc)
    # ---- timing: pops spaced so the last lands on the cue
    cue = _cue(X, p, t, d, None, t + d - 1.5, 1.6, 1.0)
    g = 3400.0 if P else 3000.0
    flights = []
    for i in range(n):
        x0, y0 = pop
        x1, y1 = jcx, tops[i] + th_[i] / 2
        rise = 0.14 * math.hypot(x1 - x0, y1 - y0)
        vy0 = -math.sqrt(2 * g * rise)
        tf = (-vy0 + math.sqrt(vy0 * vy0 + 2 * g * (y1 - y0))) / g
        flights.append([x0, y0, (x1 - x0) / tf, vy0, tf, x1, y1])
    hold = 0.3
    popd = 0.25
    first = t - 0.12
    span = cue - first - (popd + hold + flights[-1][4])
    gap = span / (n - 1) if n > 1 else 0
    if n > 1 and gap < 0.32:
        _warn(f"{F}: {n} items in {d:.1f}s are tight (gap {gap:.2f}s)")
    if n > 1:
        gap = max(0.25, gap)
    sched = []
    for i in range(n):
        tp = first + i * gap
        sched.append([_r(tp - t, 3), _r(tp - t + popd + hold, 3), _r(tp - t + popd + hold + flights[i][4], 3)])
    # ---- html
    X.used_text.update("0123456789,.-+" + pre + suf + unit + label + title + fin_s)
    cols = [S["accent"], S["accent2"], _mix(S["accent"], S["bg"], 0.35), _mix(S["accent2"], S["fg"], 0.25)]
    html = [th_html]
    html.append(f'<div class="y7-floor" style="top:{floor:.0f}px"></div>')
    html.append(f'<i class="ac-sh" style="left:{jx0 - 40:.0f}px; top:{floor - 22:.0f}px; width:{jw + 80:.0f}px; height:44px"></i>')
    for i in range(n):
        html.append(f'<i class="ac-lay al{i}" style="position:absolute; left:{jx0 + 10:.0f}px; top:{tops[i]:.1f}px; width:{jw - 20:.0f}px; height:{th_[i] + 0.5:.1f}px; '
                    f'background:{cols[i % 4]}; border-radius:{min(14, th_[i] / 2):.0f}px; box-shadow:inset 0 -4px 0 rgba(0,0,0,.14), inset 0 3px 0 rgba(255,255,255,.22); opacity:0; transform-origin:50% 100%"></i>')
    html.append(f'<div class="ac-jar" style="left:{jx0:.0f}px; top:{rim_y:.0f}px; width:{jw:.0f}px; height:{jbot - rim_y:.0f}px"></div>')
    html.append(f'<i class="ac-rim" style="left:{jx0 - 14:.0f}px; top:{rim_y - 22:.0f}px; width:{jw + 28:.0f}px; height:44px"></i>')
    html.append(f'<i class="ac-glint" style="left:{jx0 + 26:.0f}px; top:{rim_y + 40:.0f}px; height:{(jbot - rim_y) * 0.6:.0f}px"></i>')
    pills = []
    for i, it in enumerate(items):
        txt = "+" + _fmtn(it["v"], dec, pre, suf) + (unit if unit and len(unit) <= 2 else "")
        pw = _numw(txt) * pill_px * 1.12 + pill_px * 1.0
        ph = pill_px * 1.45
        bgc = cols[i % 4]
        fgc = "#ffffff" if _lum(bgc) < 0.4 else "#141414"
        pills.append([round(pw), round(ph)])
        html.append(f'<div class="ac-pill ap{i}" style="width:{pw:.0f}px; height:{ph:.0f}px; font-size:{pill_px:.0f}px; background:{bgc}; color:{fgc}"><b>{_esc(txt)}</b></div>')
    html.append(f'<div class="y7-l ac-cnt" style="left:{cnt_r - cw:.0f}px; top:{cnt_top:.0f}px; width:{cw:.0f}px; font-size:{lpx}px">{X.rich(label)}</div>')
    html.append(f'<div class="y7-n ac-num ac-cnt" data-fitw="{cw:.0f}" data-final="{_esc(fin_s)}" style="left:{cnt_r - cw:.0f}px; top:{num_top:.0f}px; width:{cw:.0f}px; font-size:{npx:.0f}px; color:var(--mark)">'
                f'<span class="fit-in"><span class="fit-v">{_esc(_fmtn(start, dec, pre, suf) + unit)}</span></span></div>')
    _css(X, "fx-y7-arc", ARC_CSS)
    s = _stage(X, cid, t, d, p, "ac", "".join(html), S)
    C = {"g": g, "fl": [[_r(v, 2) for v in f] for f in flights], "sch": sched, "pills": pills, "px": pill_px, "th": [_r(x, 1) for x in th_], "jw": jw - 20,
         "vals": [it["v"] for it in items], "start": start, "dec": dec, "pre": pre, "suf": suf + unit, "cue": _r(cue - t, 3)}
    js = r"""
const PL=qa('.ac-pill'), LY=qa('.ac-lay'), NUM=q('.ac-num'), NV=q('.ac-num .fit-v');
const fmt=(v)=>C.pre+v.toLocaleString('en-US',{minimumFractionDigits:C.dec,maximumFractionDigits:C.dec})+C.suf;
const draw=(T)=>{ let run=C.start, bump=0, rolling=null;
 for(let i=0;i<PL.length;i++){ const e=PL[i], s=C.sch[i], f=C.fl[i], pw=C.pills[i][0], ph=C.pills[i][1];
  if(T<s[0]){ e.style.opacity=0; } else if(T<s[1]){ // pop + hold
   const k=T-s[0]; const sc=0.85+0.15*spr(k,22,0.45); e.style.opacity=c01(k/0.08).toFixed(3); e.style.width=pw+'px'; e.style.height=ph+'px'; e.style.fontSize=C.px+'px';
   e.style.transform='translate('+(f[0]-pw/2).toFixed(1)+'px,'+(f[1]-ph/2).toFixed(1)+'px) scale('+sc.toFixed(4)+')'; e.firstChild.style.opacity=1; }
  else if(T<s[2]){ // ballistic flight
   const k=T-s[1], u=k/f[4]; const x=f[0]+f[2]*k, y=f[1]+f[3]*k+0.5*C.g*k*k; const vx=f[2], vy=f[3]+C.g*k; const ang=Math.atan2(vy,vx)*180/Math.PI;
   const m=ss(0.72,1,u); const sc=1-0.45*Math.min(1,u/0.72); const st=Math.sin(Math.PI*Math.min(1,u/0.85));
   const w=lerp(pw*sc,C.jw,m), h=lerp(ph*sc,C.th[i],m); e.style.width=w.toFixed(1)+'px'; e.style.height=h.toFixed(1)+'px'; e.style.fontSize=(C.px*sc*(1-m)+1).toFixed(1)+'px'; e.firstChild.style.opacity=(1-m*1.6).toFixed(3); e.style.opacity=1;
   const rot=ang*(1-m)*(Math.abs(ang)>90?0:1); e.style.transform='translate('+(x-w/2).toFixed(1)+'px,'+(y-h/2).toFixed(1)+'px) rotate('+(rot*0.5).toFixed(1)+'deg) scale('+(1+0.14*st*(1-m)).toFixed(3)+','+(1-0.12*st*(1-m)).toFixed(3)+')'; }
  else { e.style.opacity=0; }
  // the layer in the jar
  const l=LY[i]; if(T>=s[2]){ const k=T-s[2]; l.style.opacity=1; l.style.transform='scaleY('+(1-sq(k,0.12)).toFixed(4)+') scaleX('+(1+sq(k,0.05)).toFixed(4)+')';
   run+=C.vals[i]; if(k<0.35){ rolling=[run-C.vals[i],run,k/0.35]; } bump=Math.max(bump, k<0.6?1:0)*0+bump; if(k<0.6) bump=Math.max(bump, sq(k,0.12)); } else l.style.opacity=0; }
 let shown=run; if(rolling){ shown=lerp(rolling[0],rolling[1],eo(rolling[2])); } if(NV) NV.textContent=fmt(shown);
 if(NUM){ NUM.style.transform='translateY('+(20*(1-eo(c01((T-0.02)/0.45)))).toFixed(1)+'px) scale('+(1+bump).toFixed(4)+','+(1-bump*0.83).toFixed(4)+')';
  const gk=T-C.cue-0.35; const gl=gk>0?Math.sin(Math.PI*c01(gk/0.9)):0; NUM.style.textShadow=gl>0.01?('0 0 '+(36*gl).toFixed(0)+'px currentColor'):'none'; }
};
"""
    _driver(X, s, t, d, C, js)
    X.tw(f'tl.fromTo("{s} .y7-l.ac-cnt, {s} .y7-t", {{y:20}}, {{y:0, duration:0.45, ease:"power3.out", immediateRender:true}}, {t + 0.02:.3f});')
    for i, sc in enumerate(sched):
        X.sfx(t + max(0.0, sc[0]), "pop" if i % 2 == 0 else "pop_2", 0.3, at="hit")
        X.sfx(t + sc[2], "tick" if i % 2 == 0 else "tick_2", 0.4, at="hit")
    X.sfx(cue + 0.35, "bell", 0.35, at="hit")
    A.hold_push(X, f"{s} .y7-root", cue + 0.4, t + d, 1.035, "50% 13%")


# ================================================================================================ pinball_path
PIN_CSS = r"""
.y7-root .pb-node { position:absolute; border-radius:50%; box-sizing:border-box; transform-origin:50% 50%;
  background:radial-gradient(circle at 36% 30%, color-mix(in srgb, var(--card) 85%, #fff), var(--card) 60%, color-mix(in srgb, var(--card) 80%, #000));
  border:7px solid color-mix(in srgb, var(--fg) 30%, var(--bg)); box-shadow:0 14px 24px rgba(0,0,0,.18); }
.y7-root .pb-node .lit { position:absolute; inset:-7px; border-radius:50%; background:radial-gradient(circle at 36% 30%, color-mix(in srgb, var(--mark) 60%, #fff), var(--mark) 60%, color-mix(in srgb, var(--mark) 75%, #000)); opacity:0; }
.y7-root .pb-node .ix { position:absolute; inset:0; display:flex; align-items:center; justify-content:center; font-family:var(--f-num, var(--f-display)); font-weight:900; color:var(--card-fg); }
.y7-root .pb-post { position:absolute; overflow:hidden; background:linear-gradient(90deg, color-mix(in srgb, var(--fg) 24%, var(--bg)), color-mix(in srgb, var(--fg) 7%, var(--bg)) 38%, color-mix(in srgb, var(--fg) 28%, var(--bg))); }
.y7-root .pb-post .pf { position:absolute; inset:0; transform-origin:50% 0; transform:scaleY(0); background:linear-gradient(90deg, color-mix(in srgb, var(--mark) 75%, #000), color-mix(in srgb, var(--mark) 70%, #fff) 38%, color-mix(in srgb, var(--mark) 70%, #000)); }
.y7-root .pb-foot { position:absolute; border-radius:15px; background:linear-gradient(180deg, color-mix(in srgb, var(--fg) 20%, var(--bg)), color-mix(in srgb, var(--fg) 42%, var(--bg))); box-shadow:0 12px 18px rgba(0,0,0,.2); }
.y7-root .pb-ring { position:absolute; border-radius:50%; border:6px solid var(--mark); opacity:0; box-sizing:border-box; }
.y7-root .pb-ball { position:absolute; left:0; top:0; border-radius:50%; background:radial-gradient(circle at 34% 30%, #fff, color-mix(in srgb, var(--fg) 30%, #ccc) 40%, color-mix(in srgb, var(--fg) 80%, #000)); }
.y7-root .pb-bsh { position:absolute; left:0; top:0; border-radius:50%; background:radial-gradient(closest-side, rgba(0,0,0,.35), transparent); }
.y7-root .pb-lab { position:absolute; }
.y7-root .pb-lab .v { display:block; font-family:var(--f-num, var(--f-display)); font-weight:900; color:var(--mark); line-height:1.05; }
.y7-root .pb-card { position:absolute; box-sizing:border-box; background:var(--card); border-radius:30px; border:12px solid color-mix(in srgb, var(--fg) 34%, var(--bg)); box-shadow:0 26px 44px rgba(0,0,0,.25); }
.y7-root .pb-card .glow { position:absolute; inset:-12px; border-radius:30px; border:12px solid var(--mark); box-shadow:0 0 46px color-mix(in srgb, var(--mark) 60%, transparent), inset 0 0 30px color-mix(in srgb, var(--mark) 24%, transparent); opacity:0; }
.y7-root .pb-card .in { position:absolute; inset:0; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; }
.y7-root .pb-card .res { transform-origin:50% 60%; }
.y7-root .pb-slot { position:absolute; height:30px; border-radius:15px; background:#0c0c0c; box-shadow:0 0 0 8px color-mix(in srgb, var(--fg) 34%, var(--bg)); }
.y7-root .pb-bulb { position:absolute; width:14px; height:14px; margin:-7px 0 0 -7px; border-radius:50%; background:color-mix(in srgb, var(--acc2) 80%, #fff); opacity:.25; }
.y7-root .pb-card .cl { font-family:var(--f-body); font-weight:800; color:color-mix(in srgb, var(--card-fg) 70%, var(--card)); line-height:1.25; white-space:nowrap; }
.y7-root .pb-card .cn { font-family:var(--f-num, var(--f-display)); font-weight:900; color:var(--mark-card); line-height:1; white-space:nowrap; }
.y7-root .pb-card .ct { font-family:var(--f-display); font-weight:900; color:var(--card-fg); line-height:1.15; }
.y7-root svg.pb-trail { position:absolute; left:0; top:0; overflow:visible; }
"""


def pinball_path(X, cid, t, d, p):
    """弹球接力 Pinball Path: a ball rolls off a ledge and bounces from bumper to bumper on true parabolas (constant
    gravity, so it is slowest at the tops and fastest at the contacts); each contact squashes the ball (≤ 12 %), the
    bumper bumps 1.1, lights and sends a ring, and light runs down its post. After the last bumper the ball drops
    into the slot of the result box, which lights and shows the result; the ball comes out underneath, bounces
    (restitution 0.45) and rolls to rest. The whole course stays visible; labels sit where no arc passes.
    Bumper area ∝ node value when values are given."""
    F = "pinball_path"
    raw = p.get("nodes")
    if not isinstance(raw, (list, tuple)) or len(raw) < 2:
        A.need(F, t, p, ["`nodes`（2–5 个环节，每个 {\"label\": 名字, \"value\": 可选的数}）"])
        raw = [{"label": "—"}, {"label": "—"}]
    if len(raw) > 5:
        _err(F, f"`nodes` 最多 5 个（现在 {len(raw)} 个）")
    nodes = []
    for i, it in enumerate(raw):
        if isinstance(it, dict):
            lab = _str(it.get("label") or it.get("text"))
            v = it.get("value")
        else:
            lab, v = _str(it), None
        if not lab:
            _err(F, f"`nodes` 第 {i + 1} 个缺 label")
        nv = None
        disp = ""
        if v not in (None, ""):
            nv, _a, _b, _c = _amount(F, f"`nodes` 第 {i + 1} 个的 value", v)
            disp = _str(v) if isinstance(v, str) else _fmtn(nv, _c)
        nodes.append({"label": lab, "v": nv, "disp": disp})
    res = p.get("result")
    if res in (None, ""):
        A.need(F, t, p, ["`result`（最后打开的结果：{\"value\": 数, \"label\": 说明} 或一句话）"])
        res = "—"
    if isinstance(res, dict):
        rv = _str(res.get("value"))
        rl = _str(res.get("label"))
        rt = _str(res.get("text"))
    else:
        rv, rl, rt = "", "", _str(res)
    title = _str(p.get("title"))
    S = _style(X, p)
    P = X.portrait
    W, H = X.W, X.H
    n = len(nodes)
    have_v = all(nd["v"] is not None for nd in nodes)
    vmax = max([nd["v"] for nd in nodes if nd["v"] is not None] or [1.0])
    rb = 25.0 if P else 24.0
    html = []
    if P:
        G = A.frame(X, p)
        ty = max(220.0, G["y0"] + 10)
        th_html, th, _tp = _title_html(X, title, 60, ty, 960, 100, 96, "left", 1)
        y_top = ty + th + 222
        y_bot = 945.0
        floor = 1762.0
        rmin, rmax = 44.0, 74.0
    else:
        th_html, th, _tp = _title_html(X, title, 110, 80, 1500, 80, 60, "left", 1)
        y_top = 0
        floor = 1010.0
        rmin, rmax = 62.0, 104.0
    html.append(th_html)
    pos = []
    for i, nd in enumerate(nodes):
        if have_v and vmax > 0:
            r = rmin + (rmax - rmin) * math.sqrt(max(0.0, nd["v"]) / vmax)
        else:
            r = (rmin + rmax) / 2
        if P:
            if n >= 5:
                r *= 0.84
            y = y_top + (y_bot - y_top) * (i / (n - 1))
            x = 350.0 if i % 2 == 0 else 690.0
        else:
            x = 230.0 + (1010.0 - 230.0) * (i / (n - 1))
            y = 440.0 if i % 2 == 0 else 610.0
        pos.append((x, y, r))
    # ---- path: ledge → contacts → floor bounces → roll
    start = (pos[0][0] - (190 if P else 150), pos[0][1] - pos[0][2] - rb - 34)
    if P:
        cx0, cy0, cwid, chei = 60.0, 1040.0, 900.0, 310.0
    else:
        cx0, cy0, cwid, chei = 1300.0, 420.0, 540.0, 440.0
    slot = (cx0 + cwid / 2, cy0)
    contacts = []
    prev = start
    for i, (x, y, r) in enumerate(pos):
        dx = prev[0] - x
        dirx = 0.42 * (1 if dx > 0 else -1)
        diry = -1.0
        m = math.hypot(dirx, diry)
        cx_ = x + (r + rb) * dirx / m
        cy_ = y + (r + rb) * diry / m
        contacts.append((cx_, cy_, dirx / m, diry / m))
        prev = (x, y)
    # gravity chosen so the ball enters the box exactly on the cue
    land = _cue(X, p, t, d, rv or rt, t + d * 0.62, 2.4, 1.6)
    seg_pts = [start] + [(c[0], c[1]) for c in contacts] + [slot]
    apex = [26.0] + [74.0 if P else 96.0] * n
    if not P:
        apex[-1] = 150.0

    def hop(p0, p1, h):
        """time up and down for one hop under g = 1 (both scale with 1/√g)"""
        top = min(p0[1], p1[1]) - h
        return math.sqrt(2 * max(1.0, p0[1] - top)), math.sqrt(2 * max(1.0, p1[1] - top))
    total = 0.0
    for k in range(len(seg_pts) - 1):
        total += sum(hop(seg_pts[k], seg_pts[k + 1], apex[k]))
    wait = 0.3
    g = (total / max(0.5, land - t - wait)) ** 2
    if g < 700.0:
        g = 700.0
        wait = land - t - total / math.sqrt(g)
    if g > 9000.0:
        _warn(f"{F}: {n} nodes before {land - t:.1f}s is hurried (gravity {g:.0f}px/s²); give the beat more time")
    fps = 60
    samp = []
    hits = []
    segs = []
    tcur = wait
    for k in range(len(seg_pts) - 1):
        up, dn = hop(seg_pts[k], seg_pts[k + 1], apex[k])
        up /= math.sqrt(g)
        dn /= math.sqrt(g)
        segs.append((tcur, seg_pts[k], (seg_pts[k + 1][0] - seg_pts[k][0]) / (up + dn), -g * up))
        tcur += up + dn
        c = contacts[k] if k < n else (0, 0, 0.0, -1.0)
        hits.append([round(tcur, 3), round(c[2], 3), round(c[3], 3)])
    t_in = tcur
    for q in range(int(t_in * fps)):
        tt = q / fps
        if tt < wait:
            samp += [round(start[0] - 14 * (1 - tt / wait) ** 2, 1), round(start[1], 1)]
            continue
        cur = segs[0]
        for sg in segs:
            if tt >= sg[0]:
                cur = sg
        u = tt - cur[0]
        samp += [round(cur[1][0] + cur[2] * u, 1), round(cur[1][1] + cur[3] * u + 0.5 * g * u * u, 1)]
    # through the box (hidden) and out underneath, down to the floor, bounces, roll
    y_out = cy0 + chei - rb
    for q in range(1, 13):
        samp += [round(slot[0], 1), round(slot[1] + (y_out - slot[1]) * q / 12, 1)]
    t_out = len(samp) / 2 / fps
    x_, y_ = slot[0], y_out
    vx = -210.0 if P else 170.0
    vy = 160.0
    gf = 3000.0
    fy = floor - rb
    bounces = 0
    dt = 1.0 / fps
    while bounces < 5:
        vy += gf * dt
        y_ += vy * dt
        x_ += vx * dt
        if y_ >= fy and vy > 0:
            y_ = fy
            hits.append([round(len(samp) / 2 / fps, 3), 0.0, -1.0])
            vy = -vy * 0.45
            vx *= 0.8
            bounces += 1
        samp += [round(x_, 1), round(y_, 1)]
    for k in range(int(1.4 * fps)):
        u = k / (1.4 * fps)
        x_ += vx * dt * (1 - u)
        samp += [round(x_, 1), round(fy, 1)]
    # cumulative length (for the trail)
    cum = [0.0]
    for k in range(1, len(samp) // 2):
        cum.append(cum[-1] + math.hypot(samp[2 * k] - samp[2 * k - 2], samp[2 * k + 1] - samp[2 * k - 1]))
    pts = " ".join(f"{samp[2 * k]:.0f},{samp[2 * k + 1]:.0f}" for k in range(0, len(samp) // 2, 2))
    trail_len = cum[-1]
    html.append(f'<svg class="pb-trail" width="10" height="10"><polyline points="{pts}" fill="none" stroke="{S["mark"]}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" '
                f'stroke-dasharray="0 {trail_len + 10:.0f}" opacity="0" class="pb-tr"/></svg>')
    html.append(f'<div class="y7-floor" style="top:{floor:.0f}px"></div>')
    # posts: every bumper stands on the floor, so the whole height of the frame is one machine
    for i, (x, y, r) in enumerate(pos):
        x += (-15 if (i // 2) % 2 else 15) * (1 if i % 2 else -1) if P else 0
        pw_ = 26.0 if P else r * 0.42
        html.append(f'<div class="pb-post" style="left:{x - pw_ / 2:.0f}px; top:{y:.0f}px; width:{pw_:.0f}px; height:{floor + 14 - y:.0f}px"><i class="pf"></i></div>'
                    f'<i class="pb-foot" style="left:{x - 50:.0f}px; top:{floor - 10:.0f}px; width:100px; height:30px"></i>')
    # ledge
    html.append(f'<i style="position:absolute; left:{start[0] - 90:.0f}px; top:{start[1] + rb:.0f}px; width:150px; height:16px; border-radius:8px; background:color-mix(in srgb, var(--fg) 30%, var(--bg))"></i>')
    texts = [title, rv, rl, rt]
    for i, ((x, y, r), nd) in enumerate(zip(pos, nodes)):
        html.append(f'<i class="pb-ring pr{i}" style="left:{x - r:.0f}px; top:{y - r:.0f}px; width:{2 * r:.0f}px; height:{2 * r:.0f}px"></i>')
        ixt = nd["disp"] if (have_v and nd["disp"]) else str(i + 1)
        inside = 1.5 * r / max(0.6, _numw(ixt)) >= (40 if P else 34)
        if not inside:
            ixt = str(i + 1)
        ix_px = min(r * 0.9, 1.5 * r / max(0.6, _numw(ixt)))
        html.append(f'<div class="pb-node pn{i}" style="left:{x - r:.0f}px; top:{y - r:.0f}px; width:{2 * r:.0f}px; height:{2 * r:.0f}px"><i class="lit"></i>'
                    f'<span class="ix" style="font-size:{ix_px:.0f}px">{_esc(ixt)}</span></div>')
        lpx_max = 52 if P else 44
        lpx_min = 44 if P else 34
        if P:
            if x < 540:
                lx, al = 40.0, "right"
                lw = x - r - 22 - lx
            else:
                lx, al = x + r + 22, "left"
                lw = (1040.0 if y < 900 else 960.0) - lx
        else:
            lw = min(400.0, (1300.0 - 24 - x if i == n - 1 else 780.0 / (n - 1)) - r * 0.42 - 34)
            lx = x + r * 0.21 + 22
            al = "left"
        lpx, ll = _split(nd["label"], lw, lpx_max, lpx_min, 2, 1.22)
        vh = ""
        vpx = 0
        if nd["disp"] and (not have_v or not inside):
            vpx = min(64.0 if P else 60.0, lw / max(0.6, _numw(nd["disp"])))
            vh = f'<span class="v" style="font-size:{vpx:.0f}px">{_esc(nd["disp"])}</span>'
        blk = lpx * 1.22 * len(ll) + vpx * 1.05
        if P:
            ly = y - blk / 2
        else:
            ly = 732.0
        html.append(f'<div class="y7-l pb-lab pl{i}" style="left:{lx:.0f}px; top:{ly:.0f}px; width:{lw:.0f}px; font-size:{lpx:.0f}px; text-align:{al}; color:var(--fg)">{vh}{_lines(X, ll)}</div>')
        texts += [nd["label"], nd["disp"]]
    # the result box: there from the first frame, dark; the ball in its slot lights it
    iw = cwid - (60 if P else 70)
    if rv:
        lab_h = 0
        inner_c = ""
        if rl:
            lpx, ll = _split(rl, iw, 52 if P else 44, 44 if P else 34, 1 if P else 2, 1.2)
            lab_h = lpx * 1.2 * len(ll)
            inner_c += f'<div class="cl" style="font-size:{lpx:.0f}px">{_lines(X, ll)}</div>'
        npx = min(250.0, chei - 24 - 16 - lab_h, iw / max(0.6, _numw(rv)))
        if re.search(r"[gjpqy,]", rv):
            npx = min(npx, (chei - 24 - lab_h) / 1.14)
        inner_c += f'<div class="cn res" data-fitw="{iw:.0f}" style="font-size:{npx:.0f}px"><span class="fit-in">{_esc(rv)}</span></div>'
    else:
        spx, sl = _split(rt, iw, 130 if P else 110, 96 if P else 56, 2 if P else 3, 1.1)
        inner_c = f'<div class="ct res" style="font-size:{spx:.0f}px; line-height:1.1">{_lines(X, sl)}</div>'
    bulbs = ""
    nb = 0
    step = 75.0
    for q in range(1, int(cwid / step)):
        for yy in (6.0, chei - 18.0):
            if yy < 10 and abs(q * step - cwid / 2) < 90:
                continue
            bulbs += f'<i class="pb-bulb" data-k="{q}" style="left:{q * step - 12:.0f}px; top:{yy - 12 + 6:.0f}px"></i>'
            nb += 1
    for lx_ in (cx0 + 90, cx0 + cwid - 120):
        html.append(f'<i class="pb-post" style="left:{lx_:.0f}px; top:{cy0 + chei - 30:.0f}px; width:30px; height:{floor + 14 - cy0 - chei + 30:.0f}px"></i>')
    html.append(f'<div class="pb-card" style="left:{cx0:.0f}px; top:{cy0:.0f}px; width:{cwid:.0f}px; height:{chei:.0f}px"><i class="glow"></i>{bulbs}<div class="in">{inner_c}</div></div>')
    html.append(f'<i class="pb-slot" style="left:{slot[0] - 62:.0f}px; top:{slot[1] - 9:.0f}px; width:124px"></i>')
    html.append(f'<i class="pb-bsh" style="width:{rb * 3:.0f}px; height:{rb * 0.8:.0f}px"></i><i class="pb-ball" style="width:{2 * rb:.0f}px; height:{2 * rb:.0f}px"></i>')
    X.used_text.update("".join(texts) + "12345")
    _css(X, "fx-y7-pin", PIN_CSS)
    s = _stage(X, cid, t, d, p, "pb", "".join(html), S)
    open_t = t_in
    # the number on a lit bumper: white while it reads on the lightest part of the lamp, near-black otherwise
    lamp = _mix(S["mark"], "#ffffff", 0.3)
    ink = "#ffffff" if _contrast("#ffffff", lamp) >= 3.2 else "#141210"
    C = {"S": samp, "cum": [_r(x, 0) for x in cum], "len": _r(trail_len, 0), "hits": hits, "n": n, "rb": rb, "fy": floor, "ink": ink, "ot": _r(open_t, 3), "to": _r(t_out, 3)}
    js = r"""
const B=q('.pb-ball'), BS=q('.pb-bsh'), TR=q('.pb-tr'), ND=qa('.pb-node'), RG=qa('.pb-ring'), LB=qa('.pb-lab'), CARD=q('.pb-card'), GLOW=q('.pb-card .glow'), RES=q('.pb-card .res'), BL=qa('.pb-bulb'), PF=qa('.pb-post .pf');
const NF=C.S.length/2;
const draw=(T)=>{ const f=cl(T*60,0,NF-1), i=Math.floor(f), u=f-i, j=Math.min(i+1,NF-1);
 const x=C.S[2*i]+(C.S[2*j]-C.S[2*i])*u, y=C.S[2*i+1]+(C.S[2*j+1]-C.S[2*i+1])*u;
 // squash on the nearest contact, oriented along its normal (≤ 12 %)
 let sqa=0, nx=0, ny=-1; for(const h of C.hits){ const dt=T-h[0]; if(Math.abs(dt)<0.07){ const a=0.12*Math.exp(-Math.abs(dt)/0.022); if(a>sqa){ sqa=a; nx=h[1]; ny=h[2]; } } }
 const ang=Math.atan2(ny,nx)*180/Math.PI+90;
 B.style.transform='translate('+(x-C.rb).toFixed(1)+'px,'+(y-C.rb).toFixed(1)+'px) rotate('+ang.toFixed(1)+'deg) scale('+(1+sqa).toFixed(3)+','+(1-sqa).toFixed(3)+') rotate('+(-ang).toFixed(1)+'deg)';
 B.style.opacity=(T>C.ot-0.01&&T<C.to)?0:1;
 const hgt=Math.max(0,C.fy-(y+C.rb)); const k=1/(1+hgt/260); BS.style.transform='translate('+(x-C.rb*1.5).toFixed(1)+'px,'+(C.fy-C.rb*0.4).toFixed(1)+'px) scale('+(0.4+0.6*k).toFixed(3)+')'; BS.style.opacity=T<C.to?0:(0.2+0.8*k).toFixed(3);
 if(TR){ const L=C.cum[i]+(C.cum[j]-C.cum[i])*u; TR.style.opacity=(0.45*ss(0.3,0.6,T)).toFixed(3); TR.setAttribute('stroke-dasharray', L.toFixed(0)+' '+(C.len+10).toFixed(0)); }
 for(let n=0;n<C.n;n++){ const h=C.hits[n][0], dt=T-h; const e=ND[n]; const b=dt>=0?Math.exp(-dt/0.12)*Math.cos(dt*20)*0.1:0; e.style.transform='scale('+(1+b).toFixed(4)+')';
  e.firstChild.style.opacity=dt>=0?Math.min(1,dt/0.06).toFixed(3):'0'; e.children[1].style.color=dt>=0.03?C.ink:''; const r=RG[n], uu=c01(dt/0.55); r.style.opacity=(dt>=0&&uu<1)?(0.8*(1-uu)).toFixed(3):'0'; r.style.transform='scale('+(1+0.9*eo(uu)).toFixed(3)+')';
  PF[n].style.transform='scaleY('+(dt>0?eio(dt/0.45):0).toFixed(4)+')'; const lu=eo((T-n*0.05)/0.5); LB[n].style.translate='0 '+((1-lu)*20).toFixed(1)+'px'; }
 // lamps: after the hit the lit bumpers and the bulbs of the box run a slow chase
 const k2=T-C.ot; for(let n=0;n<C.n;n++){ if(k2>0.4){ const w=0.5+0.5*Math.sin(k2*7-n*1.3); ND[n].firstChild.style.opacity=(0.78+0.22*w).toFixed(3); } }
 const on=k2>0?Math.min(1,k2/0.08):0; op(GLOW,on*(0.78+0.22*Math.cos(Math.max(0,k2)*6))); BL.forEach(e=>{ const w=0.5+0.5*Math.sin(k2*11-(+e.dataset.k)*1.1); e.style.opacity=(k2>0?0.35+0.65*w:0.25).toFixed(3); });
 const jl=k2>0?0.05*Math.exp(-k2/0.10)*Math.cos(k2*26):0; CARD.style.transform='translateY('+(jl*160).toFixed(1)+'px) scale('+(1+jl*0.4).toFixed(4)+','+(1-jl).toFixed(4)+')';
 if(RES){ const s=k2>0?0.72+0.28*spr(k2,15,0.5):1; op(RES,k2>0?1:0.13); RES.style.filter=k2>0?'none':'grayscale(1)'; RES.style.transform='scale('+s.toFixed(4)+')'; }
};
"""
    _driver(X, s, t, d, C, js)
    X.tw(f'tl.fromTo("{s} .y7-t", {{y:20}}, {{y:0, duration:0.45, ease:"power3.out", immediateRender:true}}, {t + 0.02:.3f});')
    for k, h in enumerate(hits):
        if k < n:
            X.sfx(t + h[0], "tap_1" if k % 2 == 0 else "tap_2", 0.4, at="hit")
        elif k == n + 1:
            X.sfx(t + h[0], "tap_3", 0.3, at="hit")
    X.sfx(t + open_t, "bell", 0.45, at="hit")
    A.hold_push(X, f"{s} .y7-root", t + open_t + 0.5, t + d, 1.012, "50% 70%")


# ================================================================================================ coin_spin_settle
COIN_CSS = r"""
.y7-root .cs-cam { position:absolute; inset:0; perspective:1500px; overflow:hidden; }
.y7-root .cs-world { position:absolute; left:0; top:0; width:0; height:0; transform-style:preserve-3d; }
.y7-root .cs-floor { position:absolute; left:-1700px; top:-1700px; width:3400px; height:3400px; border-radius:50%;
  background:radial-gradient(circle, color-mix(in srgb, var(--fg) 13%, var(--bg)) 0%, color-mix(in srgb, var(--fg) 6%, var(--bg)) 30%, var(--bg) 60%); }
.y7-root .cs-floor::after { content:""; position:absolute; inset:0; border-radius:50%; background:repeating-radial-gradient(circle, transparent 0 118px, color-mix(in srgb, var(--fg) 7%, transparent) 118px 121px); }
.y7-root .cs-shadow { position:absolute; left:0; top:0; border-radius:50%; background:radial-gradient(closest-side, rgba(0,0,0,.42), rgba(0,0,0,.18) 70%, transparent); filter:blur(10px); }
.y7-root .cs-ripple { position:absolute; border-radius:50%; border:5px solid color-mix(in srgb, var(--fg) 40%, transparent); opacity:0; box-sizing:border-box; }
.y7-root .cs-contact { position:absolute; left:0; top:0; width:0; height:0; transform-style:preserve-3d; }
.y7-root .cs-disc { position:absolute; transform-style:preserve-3d; transform-origin:50% 100%; }
.y7-root .cs-lay { position:absolute; inset:0; border-radius:50%; }
.y7-root .cs-face { position:absolute; inset:0; border-radius:50%; overflow:hidden; backface-visibility:hidden; -webkit-backface-visibility:hidden; }
.y7-root .cs-face .bg { position:absolute; inset:0; border-radius:50%; background:radial-gradient(circle at 40% 35%, var(--m1), var(--m2) 75%); box-shadow:inset 0 0 0 14px var(--m3), inset 0 0 0 20px var(--m2); }
.y7-root .cs-face .txt { position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center; color:var(--mi); }
.y7-root .cs-face .txt b { font-family:var(--f-num, var(--f-display)); font-weight:900; line-height:1; white-space:nowrap; letter-spacing:-.02em; text-shadow:0 -2px 0 color-mix(in srgb, #fff 45%, transparent), 0 3px 2px color-mix(in srgb, #000 30%, transparent); }
.y7-root .cs-face .txt s { text-decoration:none; font-family:var(--f-body); font-weight:800; white-space:nowrap; opacity:.85; }
.y7-root .cs-face .spec { position:absolute; inset:-10%; background:linear-gradient(var(--sa, 30deg), transparent 35%, color-mix(in srgb, #fff 70%, transparent) 50%, transparent 65%); mix-blend-mode:screen; opacity:.5; }
.y7-root .cs-back .bg { background:repeating-radial-gradient(circle, var(--m2) 0 10px, var(--m1) 10px 20px); }
"""

MATS = {"gold": ("#f7dd8a", "#c7962f", "#9a6e1c", "#6a4a10"), "silver": ("#f2f4f6", "#aab1ba", "#7f8790", "#3b4047")}


def _euler_disk(Ts, total, a0=70.0, fps=60):
    """settling disc: tilt α(t) = α0·((Ts − t)/Ts)^(1/3) (finite-time law), precession rate Ω ∝ 1/√sin α (rises as it
    falls, capped for the frame rate), face roll ψ' = Ω(1 − cos α); after Ts two small bounces (3 px, 1 px).
    → flat table [α°, φ°, ψ°, z px] at fps, and the ψ offset that leaves the face upright when it lies flat."""
    out = []
    phi = 0.0
    psi = 0.0
    om0 = 2 * math.pi * 0.85
    cap = 2 * math.pi * 6.5
    dt = 1.0 / fps
    n = int(total * fps) + 2
    for k in range(n):
        tt = k * dt
        if tt < Ts:
            a = a0 * ((Ts - tt) / Ts) ** (1.0 / 3.0)
        else:
            a = 0.0
        ar = math.radians(max(a, 0.6))
        om = min(cap, om0 * math.sqrt(math.sin(math.radians(a0)) / math.sin(ar)))
        if tt >= Ts:
            om = 0.0
        z = 0.0
        if tt >= Ts:
            u = tt - Ts
            if u < 0.16:
                z = 3.0 * math.sin(math.pi * u / 0.16)
            elif u < 0.26:
                z = 1.0 * math.sin(math.pi * (u - 0.16) / 0.10)
        out += [round(a, 3), round(math.degrees(phi) % 360, 2), round(math.degrees(psi), 2), round(z, 2)]
        phi += om * dt
        psi -= om * (1 - math.cos(ar)) * dt
    k_end = min(n - 1, int(Ts * fps) + 1)
    phi_end = out[4 * k_end + 1]
    psi_end = out[4 * k_end + 2]
    off = -(phi_end + psi_end)
    return out, off


def coin_spin_settle(X, cid, t, d, p):
    """尘埃落定 Coin Spin Settle: a coin spins on its edge like a settling disc — the tilt falls on the finite-time law
    α ∝ (Ts − t)^⅓ while the wobble (precession) gets faster, a specular band sweeps the face each half-turn, the
    shadow follows the footprint. On the cue it lies flat, bounces 3 px then 1 px, rings the floor, and the camera
    rises to look down on the face."""
    F = "coin_spin_settle"
    face = _str(p.get("face") or p.get("value"))
    if not face:
        A.need(F, t, p, ["`face`（硬币正面的数字或短词，如 243 / MIT）"])
        face = "—"
    if len(A.strip(face)) > 6:
        _err(F, f"`face` 最多 6 个字符（要刻在硬币上），现在是 {face!r}")
    face_sub = _str(p.get("face_sub"))
    mat = _str(p.get("material") or "gold")
    S = _style(X, p)
    if mat in MATS:
        m1, m2, m3, mi = MATS[mat]
    elif mat == "ink":
        m1, m2, m3, mi = _mix(S["card"], "#ffffff", 0.2), S["card"], _mix(S["card"], S["fg"], 0.3), S["card-fg"]
    elif mat == "accent":
        m1, m2, m3 = _mix(S["accent"], "#ffffff", 0.35), S["accent"], _mix(S["accent"], "#000", 0.3)
        mi = "#ffffff" if _lum(S["accent"]) < 0.4 else "#141414"
    else:
        _err(F, f"`material` 写 gold / silver / ink / accent，现在是 {mat!r}")
    P = X.portrait
    W, H = X.W, X.H
    title = _str(p.get("title"))
    label = _str(p.get("label"))
    note = _str(p.get("note"))
    land = _cue(X, p, t, d, face, t + min(3.2, d * 0.55), 1.6, 1.8)
    Ts = land - t
    tab, off = _euler_disk(Ts, d + 0.2)
    if P:
        R = 400.0
        o0 = (540.0, 1330.0)
        o1 = (540.0, 1080.0)
        tw = 960.0
        G = A.frame(X, p)
        ty = max(220.0, G["y0"] + 10)
    else:
        R = 340.0
        ox = 1330.0 if title or label or note else 960.0   # no words beside it: the coin in the middle
        o0 = (ox, 780.0)
        o1 = (ox, 550.0)
        tw = 760.0
        ty = 150.0
    html = []
    y = ty
    tx = 60.0 if P else 110.0
    if title:
        tpx, tl = _split(title, tw, 108 if P else 84, 96 if P else 60, 2, 1.16)
        html.append(f'<div class="y7-t cs-t" style="left:{tx:.0f}px; top:{y:.0f}px; width:{tw:.0f}px; font-size:{tpx:.0f}px; text-align:{"center" if P else "left"}">{_lines(X, tl)}</div>')
        y += tpx * 1.16 * len(tl) + 16
    if label:
        lpx, ll = _split(label, tw, 56 if P else 46, 44 if P else 34, 2, 1.25)
        html.append(f'<div class="y7-l cs-t" style="left:{tx:.0f}px; top:{y:.0f}px; width:{tw:.0f}px; font-size:{lpx:.0f}px; text-align:{"center" if P else "left"}">{_lines(X, ll)}</div>')
        y += lpx * 1.25 * len(ll)
    if note:
        nw_ = 840.0 if P else tw
        npx_, nl = _split(note, nw_, 72 if P else 56, 44 if P else 34, 1 if P else 2, 1.2)
        ny_ = (y + 26) if P else (y + 40)
        y = ny_ + npx_ * 1.2 * len(nl)
        html.append(f'<div class="y7-t cs-note" style="left:{(W - nw_) / 2 if P else tx:.0f}px; top:{ny_:.0f}px; width:{nw_:.0f}px; font-size:{npx_:.0f}px; text-align:{"center" if P else "left"}; opacity:0">{_lines(X, nl)}</div>')
    if P and y > o1[1] - R - 10:
        _err(F, "标题、标签和 note 太长，压到硬币上了")
    fem = _numw(face) if re.fullmatch(r"[\d,.%+\-]+", face) else FT.width(A.strip(face)) * 1.05
    fpx = min(360.0 if P else 300.0, (2 * R * 0.78) / max(0.6, fem))
    if P and fpx < 260 and re.search(r"\d", face):
        _warn(f"{F}: face {face!r} is long; {fpx:.0f}px")
    spx = max(40.0, fpx * 0.2)
    X.used_text.update(title + label + note + face + face_sub)
    th = 22.0 if P else 18.0
    nl_ = 9
    lays = ""
    for k in range(1, nl_):
        z = th * k / nl_
        lays += f'<i class="cs-lay" style="background:{m3 if k % 2 else _mix(m3, "#000", 0.15)}; transform:translateZ({z:.1f}px)"></i>'
    mv = f"--m1:{m1}; --m2:{m2}; --m3:{m3}; --mi:{mi}"
    txt = f'<b style="font-size:{fpx:.0f}px">{_esc(face)}</b>' + (f'<s style="font-size:{spx:.0f}px">{X.rich(face_sub)}</s>' if face_sub else "")
    disc = (f'<div class="cs-disc" style="left:{-R:.0f}px; top:{-2 * R:.0f}px; width:{2 * R:.0f}px; height:{2 * R:.0f}px; {mv}">'
            f'<div class="cs-face cs-back" style="transform:rotateY(180deg)"><i class="bg"></i></div>{lays}'
            f'<div class="cs-face cs-front" style="transform:translateZ({th:.1f}px)"><div class="cs-fr" style="position:absolute; inset:0"><i class="bg"></i><div class="txt">{txt}</div></div><i class="spec"></i></div></div>')
    world = (f'<div class="cs-cam"><div class="cs-world"><i class="cs-floor"></i>'
             f'<i class="cs-shadow" style="width:{2 * R:.0f}px; height:{2 * R:.0f}px"></i>'
             f'<i class="cs-ripple r1" style="left:{-R:.0f}px; top:{-R:.0f}px; width:{2 * R:.0f}px; height:{2 * R:.0f}px"></i>'
             f'<i class="cs-ripple r2" style="left:{-R:.0f}px; top:{-R:.0f}px; width:{2 * R:.0f}px; height:{2 * R:.0f}px"></i>'
             f'<div class="cs-contact">{disc}</div></div></div>')
    _css(X, "fx-y7-coin", COIN_CSS)
    s = _stage(X, cid, t, d, p, "cs", world + "".join(html), S)
    C = {"tab": tab, "off": _r(off, 2), "Ts": _r(Ts, 3), "R": R, "o0": o0, "o1": o1, "c0": 64.0 if P else 60.0, "c1": 6.0}
    js = r"""
const WD=q('.cs-world'), CT=q('.cs-contact'), DS=q('.cs-disc'), FR=q('.cs-fr'), SP=q('.cs-front .spec'), SH=q('.cs-shadow'), R1=q('.cs-ripple.r1'), R2=q('.cs-ripple.r2'), NOTE=q('.cs-note');
const draw=(T)=>{ const fr=tabAt(C.tab,4,60,T); const a=fr[0], ph=fr[1], ps=fr[2], z=fr[3]; const R=C.R;
 // camera: oblique while it spins, rises to look down on the face after it settles
 const cu=eio((T-C.Ts-0.1)/0.65); const cx=lerp(C.o0[0],C.o1[0],cu), cy=lerp(C.o0[1],C.o1[1],cu), tilt=lerp(C.c0,C.c1,cu);
 WD.style.transform='translate('+cx.toFixed(1)+'px,'+cy.toFixed(1)+'px) rotateX('+tilt.toFixed(2)+'deg)';
 const ar=a*Math.PI/180, pr=ph*Math.PI/180; const ccx=-R*Math.cos(ar)*Math.sin(pr), ccy=R*Math.cos(ar)*Math.cos(pr);
 CT.style.transform='translate3d('+ccx.toFixed(2)+'px,'+ccy.toFixed(2)+'px,'+z.toFixed(2)+'px) rotateZ('+ph.toFixed(2)+'deg)';
 DS.style.transform='rotateX('+(-a).toFixed(3)+'deg)';
 FR.style.transform='rotate('+((ps+C.off)%360).toFixed(2)+'deg)';
 if(SP){ SP.style.setProperty('--sa', ((ph*2)%360).toFixed(1)+'deg'); const settle=T>C.Ts?0.25+0.25*Math.max(0,Math.sin((T-C.Ts)*2.6)):0.55; SP.style.opacity=settle.toFixed(3); }
 // the footprint shadow (light from above): ellipse 2R × 2R·cos α, turned with the contact
 SH.style.transform='translate('+(-R).toFixed(1)+'px,'+(-R*Math.cos(ar)).toFixed(1)+'px) rotateZ('+ph.toFixed(2)+'deg) scaleY('+Math.max(0.04,Math.cos(ar)).toFixed(3)+')';
 SH.style.transformOrigin='50% '+(R*Math.cos(ar)).toFixed(1)+'px'; SH.style.translate='0 0';
 SH.style.height=(2*R).toFixed(0)+'px'; SH.style.opacity=(0.5+0.5*Math.cos(ar)).toFixed(3);
 for(const [e,dl] of [[R1,0],[R2,0.16]]){ const u=c01((T-C.Ts-dl)/0.8); e.style.opacity=(T>C.Ts+dl&&u<1)?(0.7*(1-u)).toFixed(3):'0'; e.style.transform='scale('+(1+0.75*eo(u)).toFixed(3)+')'; }
 if(NOTE){ const u=eo((T-C.Ts-0.7)/0.5); op(NOTE,u); NOTE.style.transform='translateY('+((1-u)*12).toFixed(1)+'px)'; }
};
"""
    _driver(X, s, t, d, C, js)
    X.tw(f'tl.fromTo("{s} .cs-t", {{y:20}}, {{y:0, duration:0.45, stagger:0.1, ease:"power3.out", immediateRender:true}}, {t + 0.02:.3f});')
    X.sfx(t + 0.1, "whoosh_soft", 0.2)
    X.sfx(land, "hit", 0.45, at="hit")
    X.sfx(land + 0.05, "bell", 0.3, at="hit")
    A.hold_push(X, f"{s} .cs-cam", land + 0.8, t + d, 1.035, "50% 50%")


# ================================================================================================ vinyl_drop
VINYL_CSS = r"""
.y7-root .vd-rec { position:absolute; left:0; top:0; border-radius:50%; }
.y7-root .vd-spin { position:absolute; inset:0; border-radius:50%;
  background:repeating-radial-gradient(circle, #121212 0 2px, #1c1c1c 2px 4px, #151515 4px 5px); box-shadow:0 30px 60px rgba(0,0,0,.35); }
.y7-root .vd-spin .band { position:absolute; border-radius:50%; border:3px solid #2a2a2a; }
.y7-root .vd-spin .lab { position:absolute; left:33%; top:33%; width:34%; height:34%; border-radius:50%; display:flex; flex-direction:column; align-items:center; justify-content:center;
  background:radial-gradient(circle, var(--l1) 0 60%, var(--l2) 61%); color:var(--lf); text-align:center; overflow:hidden; }
.y7-root .vd-spin .lab b { font-family:var(--f-display); font-weight:900; line-height:1.05; white-space:nowrap; }
.y7-root .vd-spin .lab s { text-decoration:none; font-family:var(--f-body); font-weight:800; opacity:.8; white-space:nowrap; }
.y7-root .vd-spin .hole { position:absolute; left:48.6%; top:48.6%; width:2.8%; height:2.8%; border-radius:50%; background:#0b0b0b; box-shadow:0 0 0 3px #888; }
.y7-root .vd-spin .dust { position:absolute; width:5px; height:5px; border-radius:50%; background:#3a3a3a; }
.y7-root .vd-sheen { position:absolute; inset:0; border-radius:50%; pointer-events:none;
  background:conic-gradient(from 0deg, transparent 0deg, rgba(255,255,255,.16) 30deg, transparent 58deg, transparent 180deg, rgba(255,255,255,.12) 210deg, transparent 238deg, transparent 360deg);
  -webkit-mask:radial-gradient(circle, transparent 0 17%, #000 18%); mask:radial-gradient(circle, transparent 0 17%, #000 18%); }
.y7-root .vd-cover { position:absolute; left:0; top:0; border-radius:8px; overflow:hidden; box-shadow:0 30px 60px rgba(0,0,0,.32); }
.y7-root .vd-cover img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }
.y7-root .vd-cover .gen { position:absolute; inset:0; background:linear-gradient(150deg, var(--c1), var(--c2)); }
.y7-root .vd-cover .gen i { position:absolute; border-radius:50%; border:10px solid color-mix(in srgb, var(--c3) 70%, transparent); }
.y7-root .vd-cover .ct { position:absolute; left:8%; bottom:8%; right:8%; white-space:nowrap; font-family:var(--f-display); font-weight:900; color:var(--c3); line-height:1.08; }
.y7-root .vd-arm { position:absolute; left:0; top:0; width:0; height:0; }
.y7-root .vd-arm svg { position:absolute; overflow:visible; left:0; top:0; }
"""


def vinyl_drop(X, cid, t, d, p):
    """黑胶落针 Vinyl Drop: the album cover slides aside; the record slides out from behind it growing 0.6 → 1 (slight
    spring), spins up to the real speed (33⅓ rpm unless `rpm` says 45 / 78) over 0.8 s; the tonearm swings 25° in
    0.4 s and drops on to the lead-in groove with a 1° bounce on the cue. Two light wedges stay fixed while the
    record turns under them; the title and number land with the needle."""
    F = "vinyl_drop"
    title = _str(p.get("title"))
    sub = _str(p.get("sub"))
    raw = p.get("value")
    unit = _str(p.get("unit"))
    label = _str(p.get("label"))
    if not title and (raw is None or raw == ""):
        A.need(F, t, p, ["`title`（歌名 / 节目名 / 一句话）或 `value`（关键数字）"])
        title = "—"
    rpm = _num(F, p, "rpm", 33.333, 16, 78, clamp=False)
    cover = p.get("cover")
    S = _style(X, p)
    P = X.portrait
    W, H = X.W, X.H
    vs = ""
    if raw is not None and raw != "":
        vv, pre, suf, dec = _amount(F, "`value`", raw) if not isinstance(raw, str) or re.search(r"\d", raw) else (None, "", "", 0)
        vs = _str(raw) if isinstance(raw, str) else _fmtn(vv, dec)
    html = []
    if P:
        G = A.frame(X, p)
        ty = max(220.0, G["y0"] + 10)
        tw = 960.0
        tx = 60.0
        cs = 440.0
        c0 = (540 - cs / 2, 1130 - cs / 2)
        c1 = (70.0, 800.0)
        Rr = 450.0
        o_fin = (600.0, 1540.0)
    else:
        ty = 150.0
        tw = 690.0
        tx = 110.0
        cs = 460.0
        c0 = (1340 - cs / 2, 540 - cs / 2)
        c1 = (820.0, 360.0)
        Rr = 390.0
        o_fin = (1435.0, 560.0)
    o0 = (c0[0] + cs / 2, c0[1] + cs / 2)
    y = ty
    if title:
        tpx, tl = _split(title, tw, 108 if P else 84, 96 if P else 60, 1 if (vs and P) else 2, 1.16)
        html.append(f'<div class="y7-t vd-t" style="left:{tx:.0f}px; top:{y:.0f}px; width:{tw:.0f}px; font-size:{tpx:.0f}px">{_lines(X, tl)}</div>')
        y += tpx * 1.16 * len(tl) + 12
    if vs:
        uem = (FT.width(unit) * 0.36 + 0.06) if unit else 0
        npx = min(280.0 if P else 230.0, tw / ((_numw(vs) + uem) * 1.0))
        if P:
            lab_h = 0
            if label:
                lab_h = _split(label, tw, 56, 44, 2, 1.25)[0] * 1.25 * len(_split(label, tw, 56, 44, 2, 1.25)[1])
            npx = min(npx, max(160.0, (c1[1] - 20 - y - lab_h - 10) / 1.02))
        us = f'<span class="u" style="font-size:.36em; margin-left:.06em">{X.rich(unit)}</span>' if unit else ""
        html.append(f'<div class="y7-n vd-n" data-fitw="{tw:.0f}" style="left:{tx:.0f}px; top:{y:.0f}px; font-size:{npx:.0f}px; color:var(--mark)"><span class="fit-in">{_esc(vs)}{us}</span></div>')
        y += npx * 1.02 + 10
    if label:
        lpx, ll = _split(label, tw, 56 if P else 46, 44 if P else 34, 2, 1.25)
        html.append(f'<div class="y7-l vd-l" style="left:{tx:.0f}px; top:{y:.0f}px; width:{tw:.0f}px; font-size:{lpx:.0f}px">{_lines(X, ll)}</div>')
        y += lpx * 1.25 * len(ll)
    if P and y > c1[1] - 20:
        _err(F, "标题 / 数字 / 标签太长，竖屏放不下（压到封面了）")
    X.used_text.update(title + sub + vs + unit + label)
    # record
    l1 = S["accent"]
    l2 = _mix(S["accent"], "#000", 0.25)
    lf = "#ffffff" if _lum(l1) < 0.4 else "#141414"
    lab_t = A.strip(title or vs)[:10]
    lpx_ = min(0.34 * 2 * Rr * 0.7 / max(1.0, FT.width(lab_t)), 54)
    bands = "".join(f'<i class="band" style="inset:{k}%"></i>' for k in (8, 15, 22))
    rng = random.Random(_seed(F, cid))
    dust = ""
    for k in range(7):
        a_ = rng.uniform(0, 6.283)
        rr = rng.uniform(0.2, 0.46)
        dust += f'<i class="dust" style="left:{50 + rr * 100 * math.cos(a_):.1f}%; top:{50 + rr * 100 * math.sin(a_):.1f}%"></i>'
    rec = (f'<div class="vd-rec" style="width:{2 * Rr:.0f}px; height:{2 * Rr:.0f}px; --l1:{l1}; --l2:{l2}; --lf:{lf}"><div class="vd-spin">{bands}{dust}'
           f'<div class="lab" data-safe="ignore"><b style="font-size:{lpx_:.0f}px">{_esc(lab_t)}</b>' + (f'<s style="font-size:{max(20, lpx_ * 0.5):.0f}px">{_esc(A.strip(sub)[:14])}</s>' if sub else "")
           + '</div><i class="hole"></i></div><i class="vd-sheen"></i></div>')
    # cover
    if cover:
        src = X.asset(cover)
        cov_inner = f'<img src="{src}" alt="">'
    else:
        c_1, c_2, c_3 = S["accent2"], _mix(S["accent"], S["accent2"], 0.4), "#ffffff" if _lum(_mix(S["accent"], S["accent2"], 0.5)) < 0.45 else "#141414"
        ct = A.strip(sub or title or vs)[:12]
        cpx = min(cs * 0.79 / max(1.0, FT.width(ct)), cs * 0.2)          # one line, with a little air: the cover is 84 % wide inside
        cov_inner = (f'<div class="gen" style="--c1:{c_1}; --c2:{c_2}; --c3:{c_3}">'
                     f'<i style="left:-30%; top:-30%; width:90%; height:90%"></i><i style="left:-10%; top:-10%; width:50%; height:50%"></i>'
                     f'<div class="ct" style="font-size:{cpx:.0f}px">{_esc(ct)}</div></div>')
    cov = f'<div class="vd-cover" style="width:{cs:.0f}px; height:{cs:.0f}px">{cov_inner}</div>'
    # tonearm: pivot outside the record, the needle on the 0.93 R groove at the cue
    if P:
        piv = (o_fin[0] + 1.22 * Rr * math.cos(math.radians(-58)), o_fin[1] + 1.22 * Rr * math.sin(math.radians(-58)))
    else:
        piv = (o_fin[0] + 1.18 * Rr * math.cos(math.radians(-38)), o_fin[1] + 1.18 * Rr * math.sin(math.radians(-38)))
    La = 1.0 * Rr
    rg = 0.93 * Rr
    dx, dy = o_fin[0] - piv[0], o_fin[1] - piv[1]
    dd = math.hypot(dx, dy)
    a_ = (La * La - rg * rg + dd * dd) / (2 * dd)
    h_ = math.sqrt(max(0.0, La * La - a_ * a_))
    mx, my = piv[0] + a_ * dx / dd, piv[1] + a_ * dy / dd
    cand = [(mx + h_ * dy / dd, my - h_ * dx / dd), (mx - h_ * dy / dd, my + h_ * dx / dd)]
    tip = min(cand, key=lambda q: q[1])
    play = math.degrees(math.atan2(tip[1] - piv[1], tip[0] - piv[0]))
    best = -1.0
    rest = play + 25
    ccx, ccy = c1[0] + cs / 2, c1[1] + cs / 2
    for sgn in (1, -1):
        ra = play + sgn * 25
        tx_ = piv[0] + La * math.cos(math.radians(ra))
        ty_ = piv[1] + La * math.sin(math.radians(ra))
        sc_ = math.hypot(tx_ - o_fin[0], ty_ - o_fin[1]) + math.hypot(tx_ - ccx, ty_ - ccy)
        if sc_ > best:
            best = sc_
            rest = ra
    arm_col = "#d9d9d9" if not S["dark"] else "#c8c8c8"
    arm = (f'<div class="vd-arm" style="left:{piv[0]:.0f}px; top:{piv[1]:.0f}px"><svg width="10" height="10">'
           f'<circle cx="0" cy="0" r="{Rr * 0.13:.0f}" fill="{_mix(S["fg"], S["bg"], 0.55)}"/><circle cx="0" cy="0" r="{Rr * 0.07:.0f}" fill="{arm_col}" stroke="#777" stroke-width="3"/>'
           f'<g class="vd-armg"><line x1="0" y1="0" x2="{La - 40:.0f}" y2="0" stroke="#000" stroke-opacity=".22" stroke-width="16" class="vd-ash" transform="translate(10,16)"/>'
           f'<line x1="{-Rr * 0.18:.0f}" y1="0" x2="{La - 40:.0f}" y2="0" stroke="{arm_col}" stroke-width="12" stroke-linecap="round"/>'
           f'<rect x="{-Rr * 0.28:.0f}" y="-16" width="{Rr * 0.12:.0f}" height="32" rx="6" fill="#555"/>'
           f'<rect x="{La - 60:.0f}" y="-18" width="70" height="36" rx="6" fill="#2b2b2b"/></g></svg></div>')
    floor_y = 1764.0 if P else 1020.0
    inner = f'<div class="y7-floor" style="top:{floor_y:.0f}px"></div>' + rec + cov + arm + "".join(html)
    cue = _cue(X, p, t, d, vs or title, t + min(2.3, d * 0.42), 1.6, 1.4)
    _css(X, "fx-y7-vinyl", VINYL_CSS)
    s = _stage(X, cid, t, d, p, "vd", inner, S)
    C = {"c0": c0, "c1": c1, "cs": cs, "cz": 1.7 if P else 1.5, "o0": o0, "o1": o_fin, "R": Rr, "cue": _r(cue - t, 3), "rest": _r(rest, 2), "play": _r(play, 2), "w": rpm * 6.0}
    js = r"""
const CV=q('.vd-cover'), RC=q('.vd-rec'), SPN=q('.vd-spin'), ARM=q('.vd-armg'), ASH=q('.vd-ash'), VT=q('.vd-t'), VN=q('.vd-n'), VL=q('.vd-l');
const draw=(T)=>{ const k=spr(T-0.25,9,0.8); // cover slides aside (heavy spring)
 const cx=lerp(C.c0[0],C.c1[0],k), cy=lerp(C.c0[1],C.c1[1],k); CV.style.transform='translate('+cx.toFixed(1)+'px,'+cy.toFixed(1)+'px) scale('+lerp(C.cz,1,k).toFixed(4)+')';
 const r=spr(T-0.35,10,0.62); const sc=0.6+0.4*r; const ox=lerp(C.o0[0],C.o1[0],r), oy=lerp(C.o0[1],C.o1[1],r);
 RC.style.transform='translate('+(ox-C.R).toFixed(1)+'px,'+(oy-C.R).toFixed(1)+'px) scale('+sc.toFixed(4)+')';
 // spin: ramps to the real speed over 0.8 s from 0.55 s
 const s0=0.55, tr=0.8; let ang=0; if(T>s0){ const u=T-s0; ang=u<tr?0.5*(C.w/tr)*u*u:0.5*C.w*tr+C.w*(u-tr); } SPN.style.transform='rotate('+(ang%360).toFixed(2)+'deg)';
 // tonearm: 25° in 0.4 s, 1° bounce on contact
 const a0=C.cue-0.4; let aa=C.rest; if(T>a0){ const u=eio((T-a0)/0.4); aa=lerp(C.rest,C.play,u); } if(T>C.cue){ const v=T-C.cue; aa=C.play+(C.rest>C.play?1:-1)*1.0*Math.exp(-v/0.08)*Math.sin(v*Math.PI/0.11); }
 ARM.setAttribute('transform','rotate('+aa.toFixed(3)+')'); const AW=ARM.parentNode.parentNode; AW.style.opacity=ss(0.45,0.8,T).toFixed(3); const lift=T<C.cue?1:Math.max(0,1-(T-C.cue)/0.12); if(ASH) ASH.setAttribute('transform','translate('+(4+10*lift).toFixed(1)+','+(6+14*lift).toFixed(1)+')');
 if(VT){ const u=eo(T/0.5); VT.style.transform='translateY('+((1-u)*16).toFixed(1)+'px)'; }
 if(VN){ const u=eo((T-C.cue+0.1)/0.45); op(VN,u); VN.style.transform='translateY('+((1-u)*26).toFixed(1)+'px)'; }
 if(VL){ const u=eo((T-C.cue+0.0)/0.5); op(VL,u); VL.style.transform='translateY('+((1-u)*14).toFixed(1)+'px)'; }
};
"""
    _driver(X, s, t, d, C, js)
    X.sfx(t + 0.25, "paper", 0.3)
    X.sfx(t + 0.4, "whoosh_soft", 0.3)
    X.sfx(cue, "click", 0.45, at="hit")
    X.sfx(cue + 0.05, "tape", 0.2, at="hit")
    A.hold_push(X, f"{s} .y7-root", cue + 0.3, t + d, 1.035, "50% 13%")


FX = {"sand_away": sand_away, "confetti_fall": confetti_fall, "badge_unlock": badge_unlock, "arc_collect": arc_collect,
      "pinball_path": pinball_path, "coin_spin_settle": coin_spin_settle, "vinyl_drop": vinyl_drop}
