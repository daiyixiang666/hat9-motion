"""fx7 cards · seven card-choreography effects. Cards are real objects: a face with real content (picture and/or title +
number), a thickness edge under the face, a contact shadow that is wide and soft while a card is in the air and
tightens as it lands, a seeded rotation variance per card and a strict overlap order:
fan_deal · cover_flow · stack_cover · shuffle_deck · filter_collapse · pack_up · condense_card.

fan_deal         a squared deck (large, on screen from frame 0) fans out about a pivot below the cards like a hand;
                 one card is pulled up out of the fan and comes forward; its caption panel drops in on the landing
cover_flow       a ring carousel (16:9 horizontal with floor reflections, 9:16 vertical): front card flat, neighbours
                 angled away and receding; steps to each item on its cue, the front caption mask-rises
stack_cover      cards rise one by one from the bottom edge, each covering the last; covered cards shrink, step up and
                 dim, leaving a countable stack of edges; after the last one the whole stack tips back 4 degrees
shuffle_deck     the top card of a pile lifts, swings out sideways, goes under the pile at the midpoint of its path and
                 settles at the bottom while the others step up; the final card stays on top, highlighted
filter_collapse  a grid of many tiles; 1-3 filter chips light one by one, the tiles each one fails leave (16:9 fade
                 toward it, 9:16 drop into a counted tray), the survivors slide together, the count falls N -> k
pack_up          scattered pieces fly in arcs into an open 3D box (behind its front wall), the box squashes on each
                 arrival, the flaps close, the box turns to its label face and the label stamps
condense_card    a full-frame gradient field narrows, rounding its corners as it goes, into one card; the card tilts
                 toward the camera with a gloss sweep and its text fades in

Every effect has its own 16:9 and 9:16 composition (other aspects reuse the 9:16 one). Every frame is a pure function
of the time inside the beat (one proxy tween redraws from the timeline time); variation comes from seeded hashes.
Landings use the spring feels of scripts/h9/spring.py (soft / bounce / heavy, exits at 65 % of the entrance time).
Colours come from the style tokens (--bg --fg --muted --accent --card --card-fg); fonts from --f-display / --f-body /
--f-num.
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
from h9 import spring as SP

# ------------------------------------------------------------------------------------------------ shared CSS
CSS = r"""
.c7-root { position:absolute; inset:0; overflow:hidden; }
.c7-root .c7-k { position:absolute; left:0; top:0; transform-origin:50% 50%; }
.c7-root .c7-sh { position:absolute; left:3%; right:3%; top:3%; bottom:-1%; border-radius:var(--c7r); background:#000; opacity:.4; }
.c7-root .c7-ed { position:absolute; inset:0; border-radius:var(--c7r); background:var(--c7e); }
.c7-root .c7-fc { position:absolute; inset:0; border-radius:var(--c7r); overflow:hidden; background:var(--card); color:var(--card-fg);
  }
.c7-root .c7-rm { position:absolute; inset:0; border-radius:var(--c7r); pointer-events:none;
  box-shadow: inset 0 0 0 1px var(--c7rim, rgba(0,0,0,.10)), inset 0 1px 0 var(--c7lit, rgba(255,255,255,.55)); }
.c7-root .c7-im { position:absolute; display:block; object-fit:cover; }
.c7-root .c7-gr { position:absolute; left:0; right:0; bottom:0; pointer-events:none; }
.c7-root .c7-dim { position:absolute; inset:0; background:#000; opacity:0; pointer-events:none; }
.c7-root .c7-gl { position:absolute; inset:-20% -60%; pointer-events:none; opacity:0;
  background:linear-gradient(105deg, rgba(255,255,255,0) 38%, rgba(255,255,255,.55) 50%, rgba(255,255,255,0) 62%); }
.c7-root .c7-n { position:absolute; font-family:var(--f-num, var(--f-display)); font-weight:900; line-height:1; white-space:nowrap;
  font-variant-numeric:tabular-nums; letter-spacing:-.03em; }
.c7-root .c7-n .u { font-family:var(--f-display); font-weight:900; letter-spacing:0; }
.c7-root .c7-t { position:absolute; font-family:var(--f-display); font-weight:900; line-height:1.14; white-space:nowrap; }
.c7-root .c7-t .sl { display:block; }
.c7-root .c7-s { position:absolute; font-family:var(--f-body); font-weight:700; line-height:1.25; white-space:nowrap; }
.c7-root .c7-kk { position:absolute; font-family:var(--f-body); font-weight:800; line-height:1.1; white-space:nowrap; letter-spacing:.04em; }
.c7-root .c7-mask { position:absolute; overflow:hidden; }
.c7-root .c7-in { position:absolute; left:0; top:0; width:100%; height:100%; }
.c7-root .c7-fl { position:absolute; left:0; top:0; opacity:0; white-space:nowrap; pointer-events:none; font-size:12px; }
.c7-root .c7-rf { position:absolute; left:0; width:100%; overflow:hidden; pointer-events:none; opacity:.32;
  -webkit-mask-image:linear-gradient(to bottom, rgba(0,0,0,.9), rgba(0,0,0,0) 85%); mask-image:linear-gradient(to bottom, rgba(0,0,0,.9), rgba(0,0,0,0) 85%); }
.c7-root .c7-vi { position:absolute; writing-mode:vertical-rl; text-orientation:upright; font-weight:900; line-height:1; white-space:nowrap; letter-spacing:.02em; }
"""

IMG_RX = re.compile(r"\.(jpe?g|png|webp|gif|avif|bmp|mp4|mov|webm|m4v)$", re.I)


def _css(X):
    X.css("fx-c7", CSS)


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


def _on(c):
    return "#111111" if _lum(c) > 0.35 else "#ffffff"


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


def _num_param(fx, p, key, dflt, lo, hi):
    v = A.number(fx, p, key, dflt)
    if v < lo or v > hi:
        _warn(f"{fx}: `{key}` = {v:g} is outside {lo:g}–{hi:g}; clamped")
        v = max(lo, min(hi, v))
    return v


def _media_url(X, fx, src, key):
    """project url of a still for a picture param; a clear error when the file cannot be used."""
    M = A.load("_media")
    if isinstance(src, str) and src[:1] in ("$", "~"):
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


def _w(text):
    return FT.width(A.strip(text))


def _px(text, w, max_px, min_px):
    """the largest size <= max_px at which `text` fits one line of width w (never below min_px)."""
    wd = _w(text)
    if wd <= 0:
        return max_px
    return max(min_px, min(max_px, w / wd))


def _clip_text(fx, text, w, px):
    """shorten a line that does not fit at px (with a warning), never overflow the card."""
    if _w(text) * px <= w + 1:
        return text
    cut = text
    while cut and _w(cut + "…") * px > w:
        cut = cut[:-1]
    _warn(f"{fx}: text too long, shortened: {text!r} → {cut + '…'!r}")
    return cut + "…"


def _style(X, p):
    """colours of the scene: palette, dark ground?, card colour, ink on the card, edge colour, stressed colour on the card."""
    pal = A.pal(X, p)
    bg = pal.get("bg", "#f0ece3")
    card = pal.get("card", "#fbfaf6")
    ink = pal.get("card-fg", pal.get("fg", "#111111"))
    if _contrast(card, ink) < 4.5:
        ink = _on(card)
    dark = _lum(bg) < 0.2
    if _contrast(card, bg) < 1.25:            # card would vanish on the ground: lift it a step towards the ink
        card = _mix(card, ink, 0.08)
    acc = pal.get("accent", "#e2321f")
    mark = acc if _contrast(acc, card) >= 3.0 else ink
    tint = pal.get("card-accent") or acc      # the accent on a card: large glyphs, plates, bars, rims
    if _contrast(tint, card) < 1.7:
        tint = mark
    edge = _mix(card, "#000000", 0.32 if not dark else 0.5)
    return {"pal": pal, "bg": bg, "dark": dark, "card": card, "ink": ink, "acc": acc, "tint": tint, "mark": mark, "edge": edge,
            "muted": _mix(ink, card, 0.38), "fg": pal.get("fg", "#111111"), "on": _on(acc)}


def _root_vars(S, r=18):
    rim = "rgba(255,255,255,.24)" if S["dark"] else "rgba(0,0,0,.10)"
    lit = "rgba(255,255,255,.72)" if S["dark"] else "rgba(255,255,255,.6)"     # 1 px lit top edge, above pictures
    return f"--c7r:{r}px; --c7e:{S['edge']}; --card:{S['card']}; --card-fg:{S['ink']}; --c7rim:{rim}; --c7lit:{lit}"


def _radius(X):
    try:
        r = int(K.skin(X).get("r", 18))
    except Exception:  # noqa: BLE001
        r = 18
    return max(8, min(30, r))


# ------------------------------------------------------------------------------------------------ items
def _items(X, F_, p, lo, hi, need=("title", "image"), tmax=14, key="items"):
    """`items` (list of strings / dicts) → [{url, title, num, unit, sub, kicker, at, raw}]; strings are a picture path
    or a title. Each item needs at least one of `need`."""
    raw = p.get(key)
    if raw in (None, "", []):
        raw = p.get("cards")
    if raw in (None, "", []):
        A.need(F_, 0, p, [f"{key}（{lo}–{hi} 张卡：每张写 title / number / image）"])
        return []
    if isinstance(raw, str):
        raw = [s.strip() for s in raw.split("|") if s.strip()]
    if not isinstance(raw, (list, tuple)):
        _err(F_, f"`{key}` 要写成列表")
    out = []
    for i, it in enumerate(raw):
        if isinstance(it, str):
            it = {"image": it} if _is_pic(it) else {"title": it}
        if not isinstance(it, dict):
            _err(F_, f"`{key}[{i}]` 要写成一句话、一张图片路径，或 {{title, number, image}}")
        img = it.get("image") or it.get("media") or it.get("photo")
        title = str(it.get("title") or it.get("text") or it.get("label") or it.get("name") or "").strip()
        num = it.get("number")
        if num is None:
            num = it.get("value")
        if num is None:
            num = it.get("num")
        num = "" if num is None else str(num).strip()
        if not title and not img and not num:
            _err(F_, f"`{key}[{i}]` 是空的：至少写 title、number 或 image")
        if "title" in need and "image" in need and not title and not img:
            _err(F_, f"`{key}[{i}]` 需要 title 或 image")
        if len(A.strip(title)) > tmax:
            _err(F_, f"`{key}[{i}].title` 最多 {tmax} 个字（卡上的字要大），现在是 {len(A.strip(title))} 个：{title!r}")
        if len(num) > 8:
            _err(F_, f"`{key}[{i}].number` 最多 8 个字符，现在是 {num!r}")
        sub = str(it.get("sub") or it.get("note") or it.get("caption") or "").strip()
        if len(A.strip(sub)) > 24:
            _err(F_, f"`{key}[{i}].sub` 最多 24 个字，现在是 {len(A.strip(sub))} 个")
        url = _media_url(X, F_, img, f"{key}[{i}].image") if img else None
        out.append({"url": url, "title": title, "num": num, "unit": str(it.get("unit") or "").strip(), "sub": sub,
                    "kicker": str(it.get("kicker") or "").strip(), "at": it.get("at"), "raw": it,
                    "fx": it.get("fx", 0.5), "fy": it.get("fy", 0.35), "pass": it.get("pass")})
    if len(out) < lo:
        _err(F_, f"`{key}` 至少 {lo} 张，现在只有 {len(out)} 张")
    if len(out) > hi:
        _err(F_, f"`{key}` 最多 {hi} 张，现在是 {len(out)} 张——拆成两拍")
    return out


def _pick(F_, p, key, items, dflt):
    """an item chosen by index (0-based) or by its title."""
    v = p.get(key)
    if v is None or v == "":
        return dflt
    if isinstance(v, bool):
        _err(F_, f"`{key}` 写第几张（从 0 数）或那张卡的 title")
    if isinstance(v, (int, float)):
        i = int(v)
        if i < 0 or i >= len(items):
            _err(F_, f"`{key}` = {v} 超出范围（0–{len(items) - 1}）")
        return i
    s = str(v).strip()
    if s.lstrip("-").isdigit():
        return _pick(F_, {key: int(s)}, key, items, dflt)
    for i, it in enumerate(items):
        if it["title"] == s or A.strip(it["title"]) == A.strip(s):
            return i
    _err(F_, f"`{key}` = {s!r} 不是任何一张卡的 title（可写 0–{len(items) - 1}）")


def _plate(S, x, y, w, h, it, cls="", cap=520, unit=False):
    """the picture area of a card without a picture: a tinted plate carrying the item's number (or first glyph) as a
    giant graphic — real content, never stripes or skeleton bars."""
    g = it["num"] or (A.strip(it["title"])[:1] if it["title"] else "")
    un = it["unit"] if unit and it["num"] else ""
    px = min(h * 0.86, cap, (w - 40) / max(0.5, _w(g) * 1.04 + (_w(un) * 0.3 + 0.06 if un else 0))) if g else 0
    if un:
        un = f'<span class="u" style="font-size:{px * 0.3:.0f}px; margin-left:{px * 0.06:.0f}px">{_esc(un)}</span>'
    out = (f'<div style="position:absolute; left:{x:.0f}px; top:{y:.0f}px; width:{w:.0f}px; height:{h:.0f}px; border-radius:10px; overflow:hidden; '
           f'background:linear-gradient(160deg, {_mix(S["card"], S["tint"], 0.10)}, {_mix(S["card"], S["tint"], 0.22)})">')
    if g:
        out += (f'<div class="c7-n {cls}" aria-hidden="true" data-safe="ignore" style="right:{w * 0.06:.0f}px; top:{max(4, min(h - px - 4, h * 0.05)):.0f}px; font-size:{px:.0f}px; '
                f'color:{S["tint"]}; opacity:.9">{_esc(g)}{un}</div>')
    return out + "</div>"


def _numhtml(it, px, upx=None):
    n = _esc(it["num"])
    if it.get("unit"):
        up = upx or px * 0.4
        n += f'<span class="u" style="font-size:{up:.0f}px; margin-left:{up * 0.18:.0f}px">{_esc(it["unit"])}</span>'
    return n


def _num_w(it, px, upx=None):
    w = _w(it["num"]) * px * 1.02
    if it.get("unit"):
        up = upx or px * 0.4
        w += _w(it["unit"]) * up + up * 0.18
    return w


def _fonts_html(texts):
    joined = _esc("".join(sorted(set("".join(str(t) for t in texts if t)))))[:400]
    out = ""
    for fam in ("var(--f-display)", "var(--f-body)", "var(--f-num, var(--f-display))"):
        out += f'<span class="c7-fl" aria-hidden="true" data-safe="ignore" style="font-family:{fam}; font-weight:900">{joined or "Aa"}</span>'
    return out


def _img(url, x, y, w, h, fx=0.5, fy=0.35, cls="c7-im"):
    return (f'<img class="{cls}" src="{url}" alt="" style="left:{x:.0f}px; top:{y:.0f}px; width:{w:.0f}px; height:{h:.0f}px; '
            f'object-position:{fx * 100:.0f}% {fy * 100:.0f}%">')


def _card_shell(i, w, h, face, extra_cls="", extra=""):
    """one physical card: contact shadow, thickness edge, face (content inside)."""
    return (f'<div class="c7-k {extra_cls}" data-i="{i}" style="width:{w:.0f}px; height:{h:.0f}px">'
            f'<div class="c7-sh"></div><div class="c7-ed"></div><div class="c7-fc">{face}<div class="c7-dim"></div><div class="c7-gl"></div><div class="c7-rm"></div></div>{extra}</div>')


# ------------------------------------------------------------------------------------------------ JS prelude
def _spring_js():
    parts = []
    for name in ("snap", "soft", "bounce", "heavy"):
        f = SP.feel(name)
        parts.append(f"{name}:[{f.ease},{f.dur:.3f}]")
    return "const SPF={" + ",".join(parts) + "};"


def _land(name, frac=0.985):
    """seconds after a spring starts until it first reaches `frac` of the way (the frame a landing sound goes on)."""
    f = SP.feel(name)
    xs = SP.simulate(*SP.FEELS[name][:3])
    for i in range(len(xs)):
        if xs[i] >= frac:
            return min(f.dur, i * SP.DT)
    return f.dur


PRE = (
    "const cl=(x,a,b)=>Math.max(a,Math.min(b,x)); const c01=x=>cl(x,0,1); const lerp=(a,b,u)=>a+(b-a)*u;"
    "const ss=(a,b,x)=>{const u=c01((x-a)/(b-a)); return u*u*(3-2*u);}; const eo=u=>1-Math.pow(1-c01(u),3);"
    "const eio=u=>{u=c01(u); return u<.5?4*u*u*u:1-Math.pow(-2*u+2,3)/2;};"
    "const sp=(n,x)=>{const f=SPF[n]; if(x<=0) return 0; if(x>=f[1]) return 1; return f[0](x/f[1]);};"
    "const exi=(x,d)=>Math.pow(c01(x/d),2.4);"
    "const hs=(i)=>{let x=Math.sin(i*127.1+311.7)*43758.5453; return x-Math.floor(x);};"
    "const f2=v=>(+v).toFixed(2);"
    # put(el,o): place a card. o = {x,y (centre), w,h, r (deg), s (scale), lift (px above the table), z, op, rx, ry, tz}.
    # The contact shadow is offset straight down the screen by the lift (counter-rotated into the card's frame), grows
    # soft and faint in the air and tight and dark on the table; the edge sits TH px below the face.
    "const put=(el,o)=>{ const r=o.r||0, lift=Math.max(0,o.lift||0), s=(o.s==null?1:o.s)*(1+lift*0.00045);"
    " let tr='translate3d('+f2(o.x-o.w/2)+'px,'+f2(o.y-o.h/2)+'px,'+f2(o.tz||0)+'px)';"
    " if(o.rx) tr+=' rotateX('+f2(o.rx)+'deg)'; if(o.ry) tr+=' rotateY('+f2(o.ry)+'deg)';"
    " tr+=' rotate('+(+r).toFixed(3)+'deg) scale('+s.toFixed(4)+')'; el.style.transform=tr; el.style.zIndex=String(Math.round(o.z||0));"
    " el.style.opacity=(o.op==null?1:c01(o.op)).toFixed(3);"
    " if(!el._p){ el._p=1; el._sh=el.querySelector(':scope>.c7-sh'); el._ed=el.querySelector(':scope>.c7-ed'); el._dm=el.querySelector('.c7-dim'); el._gl=el.querySelector('.c7-gl'); }"
    " const rr=r*Math.PI/180; const dd=(4+lift*0.34)/s;"
    " if(el._sh){ el._sh.style.transform='translate('+f2(dd*Math.sin(rr))+'px,'+f2(dd*Math.cos(rr))+'px) scale('+(1+lift*0.0005).toFixed(4)+')';"
    "  el._sh.style.filter='blur('+(5+lift*0.24).toFixed(1)+'px)'; el._sh.style.opacity=(C.SHA*(o.sha==null?1:o.sha)*(1-Math.min(0.62,lift/300))).toFixed(3); }"
    " if(el._ed){ const th=C.TH/s; el._ed.style.transform='translate('+f2(th*Math.sin(rr)*0.6)+'px,'+f2(th*Math.cos(rr))+'px)'; }"
    " if(el._dm) el._dm.style.opacity=(o.dim||0).toFixed(3); };"
    "const gloss=(el,u)=>{ const g=el._gl||el.querySelector('.c7-gl'); if(!g) return; if(u<=0||u>=1){ g.style.opacity='0'; return; }"
    " g.style.opacity=(Math.sin(Math.PI*u)).toFixed(3); g.style.transform='translateX('+((u*2-1)*70).toFixed(1)+'%)'; };"
)


def _driver(X, s, t, d, js):
    """one proxy tween over the whole beat; `js` defines draw(T) (T = seconds into the beat) using R (stage root),
    q(sel), qa(sel), C (the config) and the prelude. Every frame is a pure function of T."""
    code = ("(()=>{const R=document.querySelector(\"" + s + "\"); if(!R) return; const q=c=>R.querySelector(c); const qa=c=>Array.from(R.querySelectorAll(c));"
            + _spring_js() + js.split("/*PRE*/")[0] + PRE + js.split("/*PRE*/")[-1] +
            f"const V={{ph:0}}; try{{draw(0);}}catch(e){{}} tl.fromTo(V,{{ph:0}},{{ph:{d:.3f},duration:{d:.3f},ease:\"none\",immediateRender:false,onUpdate:()=>draw(V.ph)}},{t:.3f});}})();")
    X.tw(code)


def _cfg(C):
    return "const C=" + json.dumps(C, ensure_ascii=False) + ";/*PRE*/"


def _stage(X, cid, t, d, p, S, inner, cls):
    _css(X)
    if S["dark"]:                       # a faint pool of light on the ground, or black shadows cannot show on a near-black page
        lit = _mix(S["bg"], S["fg"], 0.13)
        inner = (f'<div aria-hidden="true" style="position:absolute; inset:0; background:radial-gradient(70% 62% at 50% 56%, {lit}, {_mix(S["bg"], S["fg"], 0.07)} 55%, {S["bg"]})"></div>') + inner
    body = f'<div class="f2-body c7-root {cls}" style="{_root_vars(S, _radius(X))}">{inner}</div>'
    s, _k = A.stage(X, cid, t, d, p, body)
    return s


def _common_C(X, S, d):
    return {"W": X.W, "H": X.H, "P": 1 if X.portrait else 0, "D": round(d, 3),
            "SHA": 0.9 if S["dark"] else 0.42, "TH": 7 if X.portrait else 5}


# ================================================================================================ fan_deal
def fan_deal(X, cid, t, d, p):
    """扇形发牌 Fan deal: a squared deck (already on the table at frame 0) fans out about a pivot 125 % down the card
    — a hand of cards, not a pinwheel: card k turns k × spread, shifts and drops a little, 25 ms apart on the soft
    spring, starting at once; an optional title is on screen from frame 0. Each fanned card shows its index (number + title, upright, down the left margin). On the cue the
    chosen card slides up out of the hand, straightens and comes forward on the heavy spring (it passes in front of its
    neighbours only once clear of them) while the rest close a little and dim; on the landing its caption panel drops
    in from the card's top edge (big number, title, sub) and the picture makes room. 9:16: 620 x 1160 cards from y 560,
    the chosen card about 770 px wide; 16:9: centred."""
    F_ = "fan_deal"
    P = X.portrait
    W, H = X.W, X.H
    S = _style(X, p)
    items = _items(X, F_, p, 3, 7, tmax=10)
    n = len(items)
    pick = _pick(F_, p, "pick", items, n // 2)
    # 9:16: the outer cards stay on the frame when the whole hand turns at most +-8 degrees
    smax_ = min(8.0, 16.0 / (n - 1)) if P else 14.0
    spread = _num_param(F_, p, "spread", min(5.0, smax_) if P else 9.0, 2.0 if P else 3.0, smax_)
    head = str(p.get("title") or "").strip()
    if len(A.strip(head)) > 16:
        _err(F_, f"`title` 最多 16 个字，现在是 {len(A.strip(head))} 个")
    if P:
        w, h, hs = 620, 1160, 1.24
        cx, top = 540, 560
        hx, hy = 540, 1152
        dx, drop = 8, 6
        ipx = 44
    else:
        w, h, hs = 430, 620, 1.24
        cx, top = 960, 380
        hx, hy = 960, 475
        dx, drop = 26, 4
        ipx = 34
    piv = top + 1.25 * h
    dp = 0.75 * h
    # ---- faces
    col = 16 + ipx + 8                  # index column width
    ix0, iy0 = col, 16                  # picture inset
    nmax = math.ceil((206 if P else 164) / hs)
    tmax_ = math.ceil((68 if P else 46) / hs)
    smax = math.ceil((46 if P else 36) / hs)
    pw = w - col - 16
    faces = []
    texts = []
    for i, it in enumerate(items):
        npx = min(nmax, pw / max(0.5, _w(it["num"]) * 1.02 + (_w(it["unit"]) * 0.4 if it["unit"] else 0))) if it["num"] else 0
        tpx = _px(it["title"], pw, tmax_, 34 / hs) if it["title"] else 0
        title = _clip_text(F_, it["title"], pw, tpx) if it["title"] else ""
        spx = _px(it["sub"], pw, smax, 30 / hs) if it["sub"] else 0
        sub = _clip_text(F_, it["sub"], pw, spx) if it["sub"] else ""
        panel_h = (npx * 1.0 + 10 if npx else 0) + (tpx * 1.18 + 6 if tpx else 0) + (spx * 1.3 if spx else 0) + 18
        img_h = h - iy0 - 16 - panel_h - 8 if i == pick else h - iy0 - 16
        html = ""
        if it["url"]:
            html += _img(it["url"], ix0, iy0, pw, h - iy0 - 16, it["fx"], it["fy"], "c7-im fd-im")
        else:
            html += _plate(S, ix0, iy0, pw, h - iy0 - 16, it).replace("<div style=", '<div class="fd-im" style=', 1)
        # index: number then title, upright, down the left margin
        idx = ""
        if it["num"]:
            idx += f'<span style="font-family:var(--f-num, var(--f-display)); color:{S["mark"]}">{_esc(it["num"])}</span>'
        if it["title"]:
            room = int((h - 60) / (ipx * 1.25)) - len(it["num"])
            ttl = A.strip(it["title"])[:max(1, room)]
            gap_ = ipx * 0.4 if it["num"] else 0
            idx += f'<span style="display:inline-block; margin-top:{gap_:.0f}px; font-family:var(--f-display); color:{S["ink"]}">{_esc(ttl)}</span>'
        idx = f'<div class="c7-vi fd-ix" style="left:14px; top:18px; font-size:{ipx}px">{idx}</div>'
        html += idx
        if i == pick:
            # the caption panel (rises on the landing): a card-coloured sheet over the lower picture
            ph = panel_h + 8 + iy0          # full card width: it covers the index column too
            inner = ""
            yy = 12 + iy0
            pl = 30
            if npx:
                inner += f'<div class="c7-n" style="left:{pl}px; top:{yy}px; font-size:{npx:.1f}px; color:{S["mark"]}">{_numhtml(it, npx)}</div>'
                yy += npx * 1.0 + 10
            if tpx:
                inner += f'<div class="c7-t" style="left:{pl}px; top:{yy:.0f}px; font-size:{tpx:.1f}px; color:{S["ink"]}">{_esc(title)}</div>'
                yy += tpx * 1.18 + 6
            if spx:
                inner += f'<div class="c7-s" style="left:{pl}px; top:{yy:.0f}px; font-size:{spx:.1f}px; color:{S["muted"]}">{_esc(sub)}</div>'
            html += (f'<div class="c7-mask fd-pn" data-ph="{ph:.0f}" style="left:0; top:0; width:{w}px; height:{ph:.0f}px">'
                     f'<div class="c7-in fd-pi" style="background:{S["card"]}">{inner}</div></div>')
        faces.append(_card_shell(i, w, h, html))
        texts += [it["title"], it["num"], it["unit"], it["sub"]]
    seed = _seed(F_, cid, n)
    rnd = _rand(seed, n * 2)
    jit = [round((rnd[2 * i] - 0.5) * (1.0 if P else 2.0), 3) for i in range(n)]
    land = _cue(X, p, t, t + min(2.2, max(1.4, d * 0.36)))
    land = max(t + 1.2, min(land, t + d - 1.4))
    TP = land - t - 0.55            # the pull starts so that the caption lands on the cue
    C = _common_C(X, S, d)
    C.update({"N": n, "w": w, "h": h, "HS": hs, "CX": cx, "PIV": piv, "DP": dp, "TOP": top, "SPR": spread, "DX": dx,
              "DROP": drop, "JIT": jit, "PK": pick, "HX": hx, "HY": hy, "TP": round(TP, 3), "IX": ix0, "IW": pw})
    hdh = ""
    if head:
        hw = 960 if P else 530
        hpx = _px(head, hw, 104 if P else 76, 96 if P else 56)
        hx0, hy0 = (60, 272) if P else (110, 150)
        lines = [head] if _w(head) * hpx <= hw + 1 else [A.strip(head)[:math.ceil(len(A.strip(head)) / 2)], A.strip(head)[math.ceil(len(A.strip(head)) / 2):]]
        if P and len(lines) > 1:
            hpx = min(hpx, 84)          # two lines end at y 464: the chosen card stops just under them
            C["HY"] = hy + 66
        hdh = (f'<div class="c7-t fd-hd" style="left:{hx0}px; top:{hy0}px; font-size:{hpx:.0f}px; color:{S["fg"]}">'
               + "".join(f'<span class="sl">{_esc(x)}</span>' for x in lines) + "</div>")
        texts.append(head)
    inner = _fonts_html(texts) + hdh + '<div class="fd-hand" style="position:absolute; inset:0">' + "".join(faces) + "</div>"
    s = _stage(X, cid, t, d, p, S, inner, "fd")
    js = (_cfg(C) +
          "const K=qa('.c7-k'); const IX=K.map(k=>Array.from(k.querySelectorAll('.fd-ix'))); const IM=K.map(k=>k.querySelector('.fd-im'));"
          "const pn=q('.fd-pn'), pi=q('.fd-pi'), hd=q('.fd-hd'); const PH=pn?+pn.dataset.ph:0;"
          "const pose=(i,T,close)=>{ const k=i-(C.N-1)/2; const f=sp('soft',T-0.06-i*0.025);"
          " const u0=sp('heavy',T); const dk=(1-u0)*100;"
          " const spr=C.SPR*(1-0.24*close); const sway=0.5*Math.sin(2*Math.PI*(T*0.33+i*0.17))*c01((T-1.0)/0.6);"
          " const r=(k*spr+C.JIT[i])*f+C.JIT[i]*0.35*(1-f)+sway;"
          " const px=C.CX+k*C.DX*f*(1-0.2*close), py=C.PIV+Math.abs(k)*C.DROP*f+dk+70*close;"
          " const rr=r*Math.PI/180; return {x:px+C.DP*Math.sin(rr), y:py-C.DP*Math.cos(rr), r:r, lift:(1-u0)*80+6*(1-f)*f}; };"
          "const draw=(T)=>{ const close=sp('soft',T-C.TP-0.05);"
          " if(hd){ const u=eo(T/0.35); hd.style.opacity=(0.85+0.15*u).toFixed(3); hd.style.transform='translateY('+((1-u)*18).toFixed(1)+'px)'; }"
          " for(let i=0;i<C.N;i++){ const el=K[i]; let o=pose(i,T,i===C.PK?0:close); o.w=C.w; o.h=C.h; o.z=i+1; o.s=1; o.dim=i===C.PK?0:0.28*close; o.sha=i===0?1:lerp(0.12,1,sp('soft',T-0.06-i*0.025));"
          "  let ixo=1-c01((close-0.1)/0.4);"
          "  if(i===C.PK){ const te=sp('snap',T-(C.TP-0.4))*(1-c01((T-C.TP)/0.2)); o.y-=24*te;"
          "   const ua=eo((T-C.TP)/0.24); const ub=sp('heavy',T-C.TP-0.14);"
          "   o.y-=0.34*C.h*ua*(1-ub); o.r=o.r*(1-0.5*ua);"
          "   if(ub>0){ const fl=Math.sin(2*Math.PI*(T-C.TP)/2.8)*c01((T-C.TP-0.9)/0.5);"
          "    o.x=lerp(o.x,C.HX,ub); o.y=lerp(o.y,C.HY+6*fl,ub); o.r=lerp(o.r,C.JIT[i]*0.12+0.45*fl,ub); o.s=lerp(1,C.HS,ub); o.z=60; o.lift=lerp(o.lift,52,c01(ub*1.4)); }"
          "   ixo=1-c01((T-C.TP-0.45)/0.15);"
          "   if(pi){ const u=sp('soft',T-C.TP-0.5); pi.style.transform='translateY('+((u-1)*104).toFixed(2)+'%)'; }"
          "   if(IM[i]){ const u=sp('soft',T-C.TP-0.5); const kb=1+0.05*c01((T-C.TP)/Math.max(1,C.D-C.TP)); IM[i].style.left=f2(lerp(C.IX,16,u))+'px'; IM[i].style.width=f2(lerp(C.IW,C.w-32,u))+'px'; IM[i].style.transform='translateY('+(u*PH*0.85).toFixed(1)+'px) scale('+kb.toFixed(4)+')'; IM[i].style.transformOrigin='50% 40%'; } }"
          "  put(el,o); for(const e of IX[i]) e.style.opacity=ixo.toFixed(3); } };")
    _driver(X, s, t, d, js)
    X.sfx(t + 0.06 + 0.025 * (n - 1) + _land("soft"), "paper", 0.35, at="hit")
    X.sfx(t + TP + 0.14, "whoosh_soft", 0.3, at="hit")
    X.sfx(t + TP + 0.5 + _land("soft"), "pop", 0.45, at="hit")


# ================================================================================================ cover_flow
def _telling_chars(titles):
    """one character per title that tells the cards apart: the first one, else the last one, else none."""
    first = [title[:1] for title in titles]
    last = [title[-1:] for title in titles]
    if len(set(first)) == len(titles):
        return first
    if len(set(last)) == len(titles):
        numerals = "一二三四五六七八九"
        if all(ch and ch in numerals for ch in last):        # 一 二 三 enlarged are only bars; digits read as numbers
            return [str(numerals.index(ch) + 1) for ch in last]
        return last
    return [""] * len(titles)


def cover_flow(X, cid, t, d, p):
    """环形轮播 Cover flow: a ring carousel. Slots by ring distance: front (scale 1, flat), ±1 (76 % of a card out,
    scale 0.85, turned 16° away, 72 % opacity), ±2 (scale 0.7, 35 %). It steps to each item on its cue (0.45 s on the
    soft spring) and the front card's caption (number, title, sub) mask-rises on every landing. 16:9: a horizontal
    ring, each card standing on a floor with a blurred reflection fading out under it; 9:16: a vertical ring
    (neighbours above and below, turned about X), the next cards running off the bottom edge."""
    F_ = "cover_flow"
    P = X.portrait
    S = _style(X, p)
    items = _items(X, F_, p, 2, 8, tmax=10)
    n = len(items)
    seq = p.get("seq")
    if seq is None:
        seq = list(range(n))
    if not isinstance(seq, (list, tuple)) or not seq:
        _err(F_, "`seq` 写成序号列表，例如 [0, 1, 2]")
    for v in seq:
        if not isinstance(v, int) or v < 0 or v >= n:
            _err(F_, f"`seq` 里的 {v!r} 不是 0–{n - 1} 的序号")
    if P:
        w, h = 920, 930
        fx_, fy_ = 540, 775
        gap = 0.76 * h
        npx_max, tpx_max, spx_max = 210, 70, 46
    else:
        w, h = 560, 690
        fx_, fy_ = 960, 445
        gap = 0.76 * w
        npx_max, tpx_max, spx_max = 170, 56, 38
    pad = 44 if P else 34
    cw = w - 2 * pad
    faces = []
    texts = []
    marks = _telling_chars([it["title"] for it in items])
    for i, it in enumerate(items):
        html = ""
        onimg = bool(it["url"])
        ink = "#ffffff" if onimg else S["ink"]
        mk = _mix(S["acc"], "#ffffff", 0.2) if onimg else S["mark"]
        if onimg and _contrast(mk, "#222222") < 3:
            mk = "#ffffff"
        if onimg:
            html += _img(it["url"], 0, 0, w, h, it["fx"], it["fy"], "c7-im cf-im")
            html += f'<div class="c7-gr" style="top:30%; background:linear-gradient(to bottom, rgba(0,0,0,0), rgba(0,0,0,.42) 35%, rgba(0,0,0,.82))"></div>'
        else:
            html += f'<div style="position:absolute; inset:0; background:linear-gradient(170deg, {S["card"]}, {_mix(S["card"], S["tint"], 0.18)})"></div>'
            big = min(h * 0.44, w * 0.62)
            html += (f'<div class="c7-t" data-safe="ignore" style="left:0; width:{w}px; top:{h * 0.06:.0f}px; font-size:{big:.0f}px; line-height:1.15; text-align:center; '
                     f'color:{_mix(S["card"], S["tint"], 0.42)}">{_esc(marks[i])}</div>')
        npx = min(npx_max, cw / max(0.5, _num_w(it, 1))) if it["num"] else 0
        tpx = _px(it["title"], cw, tpx_max, 44 if P else 34) if it["title"] else 0
        title = _clip_text(F_, it["title"], cw, tpx) if it["title"] else ""
        spx = _px(it["sub"], cw, spx_max, 44 if P else 34) if it["sub"] else 0
        sub = _clip_text(F_, it["sub"], cw, spx) if it["sub"] else ""
        capH = (npx + 8 if npx else 0) + (tpx * 1.18 + 4 if tpx else 0) + (spx * 1.3 if spx else 0) + 8
        inner = ""
        yy = 0
        if tpx:
            inner += f'<div class="c7-t" style="left:0; top:{yy:.0f}px; font-size:{tpx:.1f}px; color:{ink}">{_esc(title)}</div>'
            yy += tpx * 1.18 + 4
        if npx:
            inner += f'<div class="c7-n" style="left:0; top:{yy:.0f}px; font-size:{npx:.1f}px; color:{mk}">{_numhtml(it, npx)}</div>'
            yy += npx + 8
        if spx:
            inner += f'<div class="c7-s" style="left:0; top:{yy:.0f}px; font-size:{spx:.1f}px; color:{ink if onimg else S["muted"]}">{_esc(sub)}</div>'
        html += (f'<div class="c7-mask cf-cap" style="left:{pad}px; top:{h - pad - capH:.0f}px; width:{cw}px; height:{capH:.0f}px">'
                 f'<div class="c7-in cf-ci">{inner}</div></div>')
        rf = ""
        if not P:
            if it["url"]:
                rf = (f'<div class="c7-rf" data-safe="ignore" style="top:{h + 10}px; height:{h * 0.42:.0f}px; border-radius:var(--c7r); filter:blur(2px)">'
                      f'<img src="{it["url"]}" alt="" style="position:absolute; left:0; top:{-h * 0.58:.0f}px; width:{w}px; height:{h}px; object-fit:cover; '
                      f'object-position:{it["fx"] * 100:.0f}% {it["fy"] * 100:.0f}%; transform:scaleY(-1)"></div>')
            else:
                rf = (f'<div class="c7-rf" data-safe="ignore" style="top:{h + 10}px; height:{h * 0.42:.0f}px; border-radius:var(--c7r); filter:blur(2px); '
                      f'background:linear-gradient(to top, {S["card"]}, {_mix(S["card"], S["tint"], 0.18)})"></div>')
        faces.append(_card_shell(i, w, h, html, "", rf))
        texts += [it["title"], it["num"], it["unit"], it["sub"], marks[i]]
    # step times: item seq[k] arrives in front at its cue (its own at, or when the narration says its title)
    steps = [items[j] for j in seq]
    times = A.cues(X, p, [{"text": s_["title"], "at": s_["at"]} for s_ in steps], t, d, start=0.1, end=0.82, gap=0.6)
    ST = []
    for k in range(1, len(seq)):
        ST.append([round(times[k] - t - _land("soft"), 3), seq[k] - seq[k - 1]])
    seed = _seed(F_, cid, n)
    rnd = _rand(seed, n)
    jit = [round((v - 0.5) * 1.6, 3) for v in rnd]
    C = _common_C(X, S, d)
    C.update({"N": n, "w": w, "h": h, "FX": fx_, "FY": fy_, "G": gap, "S0": seq[0], "ST": ST, "JIT": jit,
              "LS": round(_land("soft"), 3)})
    floor = ""
    if not P:
        floor = (f'<div style="position:absolute; left:0; right:0; top:{fy_ + h / 2 + 4:.0f}px; bottom:0; '
                 f'background:linear-gradient(to bottom, {_mix(S["bg"], S["fg"], 0.06)}, {S["bg"]} 70%)"></div>')
    persp = 2400 if P else 2000
    inner = (_fonts_html(texts) + floor +
             f'<div class="cf-ring" style="position:absolute; inset:0; perspective:{persp}px; perspective-origin:{fx_}px {fy_}px">'
             + "".join(faces) + "</div>")
    s = _stage(X, cid, t, d, p, S, inner, "cf")
    js = (_cfg(C) +
          "const K=qa('.c7-k'); const CI=K.map(k=>k.querySelector('.cf-ci')); const IM=K.map(k=>k.querySelector('.cf-im'));"
          "const posAt=(T)=>{ let ps=C.S0; for(const s of C.ST){ ps+=s[1]*sp('soft',T-s[0]); } return ps; };"
          "const lastLand=(T,i)=>{ let tl=-1; if(C.S0===i) tl=-0.2; let ps=C.S0; for(const s of C.ST){ ps+=s[1]; if(ps===i&&T>=s[0]+C.LS-0.05) tl=s[0]+C.LS; } return tl; };"
          "const draw=(T)=>{ const ps=posAt(T); const ex=sp('heavy',T+0.12); const breathe=0.025*Math.sin(2*Math.PI*T/3.4)*c01((T-0.8)/0.5);"
          " for(let i=0;i<C.N;i++){ const el=K[i]; let dd=(i-ps); dd=((dd%C.N)+C.N*1.5)%C.N-C.N/2; dd+=breathe; const a=Math.abs(dd); const sg=dd<0?-1:1; const seam=C.N<5?c01((C.N/2-a)/0.3):1;"
          "  let off=(a<=1?a:1+(a-1)*0.72)*C.G*(0.62+0.38*ex)*sg; const sc=a<=1?1-0.15*a:(a<=2?0.85-0.15*(a-1):0.7-0.1*(a-2));"
          "  const op=a<=1?1-0.28*a:(a<=2?0.72-0.37*(a-1):Math.max(0,0.35-0.35*(a-2)));"
          "  const tilt=16*Math.min(1,a)*sg; let o={w:C.w,h:C.h,s:sc*(0.94+0.06*ex),op:op*seam,z:100-Math.round(a*10),lift:26+18*Math.min(1,a),r:C.JIT[i]*Math.min(1,a)};"
          "  if(C.P){ o.x=C.FX; o.y=C.FY+off; o.rx=-tilt; o.tz=-a*90; } else { o.x=C.FX+off; o.y=C.FY+(1-sc)*C.h*0.5; o.ry=tilt; o.tz=-a*90; }"
          "  put(el,o); el.style.filter=a>0.05?'brightness('+(1-0.22*Math.min(1,a)).toFixed(3)+')':'none';"
          "  const tl=lastLand(T,i); let cu=0; if(tl>-1){ cu=eo((T-tl-0.02)/0.4); } cu*=c01(1-a*2.2);"
          "  if(CI[i]){ CI[i].style.transform='translateY('+((1-cu)*102).toFixed(2)+'%)'; CI[i].style.opacity=c01(1-a*2.2).toFixed(3); }"
          "  if(IM[i]){ IM[i].style.transform='scale('+(1.02+0.04*c01(T/C.D)-0.02*Math.min(1,a)).toFixed(4)+')'; } } };")
    _driver(X, s, t, d, js)
    for k, (st, _dk) in enumerate(ST):
        X.sfx(t + st, "whoosh_soft", 0.26, at="hit")
        X.sfx(t + st + _land("soft"), "click", 0.4, at="hit")


# ================================================================================================ stack_cover
def stack_cover(X, cid, t, d, p):
    """叠卡覆盖 Stack cover: cards arrive one by one, each rising from the bottom edge on the heavy spring (its shadow
    tightening as it lands) to cover the last; a covered card scales to 0.94, steps up and dims (the one before to
    0.89), so the edges of everything before stay visible and countable (≥ 26 px apart, each with its own index tab).
    After the last card the whole stack tips 4° back and returns. 9:16: tall cards from y 470 running past the bottom
    edge (number + title on top, picture below); 16:9: wide cards (text left, picture right), edges stacked above."""
    F_ = "stack_cover"
    P = X.portrait
    S = _style(X, p)
    items = _items(X, F_, p, 2, 6, tmax=12)
    n = len(items)
    mv = int(round(_num_param(F_, p, "max_visible", 3, 2, 5)))
    if P:
        w, h, cx, top0, step = 940, 1540, 540, 470, 34
    else:
        w, h, cx, top0, step = 1240, 1000, 960, 262, 28
    band = 84 if P else 64
    faces = []
    texts = []
    for i, it in enumerate(items):
        tab = f"{i + 1:02d}"
        kk = it["kicker"] or f"{i + 1} / {n}"
        bc = S["acc"] if i % 2 == 0 else _mix(S["acc"], S["ink"], 0.35)
        html = (f'<div style="position:absolute; left:0; top:0; right:0; height:{band}px; background:{bc}"></div>'
                f'<div class="c7-kk sc-tx" style="left:{36 if P else 32}px; top:{(band - (44 if P else 34)) / 2:.0f}px; font-size:{44 if P else 34}px; color:{_on(bc)}">{_esc(tab)}'
                f'<span style="margin-left:{22 if P else 18}px; font-weight:700; opacity:.9">{_esc(kk)}</span></div>')
        if P:
            pad = 48
            cw = w - 2 * pad
            npx = min(220, cw / max(0.5, _num_w(it, 1))) if (it["num"] and it["url"]) else 0   # without a photo the plate carries the number
            tpx = _px(it["title"], cw, 96 if it["url"] else 132, 64) if it["title"] else 0
            title = _clip_text(F_, it["title"], cw, tpx) if it["title"] else ""
            spx = _px(it["sub"], cw, 50, 44) if it["sub"] else 0
            sub = _clip_text(F_, it["sub"], cw, spx) if it["sub"] else ""
            yy = band + 34
            if npx:
                html += f'<div class="c7-n sc-tx" style="left:{pad}px; top:{yy}px; font-size:{npx:.1f}px; color:{S["mark"]}">{_numhtml(it, npx)}</div>'
                yy += npx + 18
            if tpx:
                html += f'<div class="c7-t sc-tx" style="left:{pad}px; top:{yy:.0f}px; font-size:{tpx:.1f}px; color:{S["ink"]}">{_esc(title)}</div>'
                yy += tpx * 1.18 + 10
            if spx:
                html += f'<div class="c7-s sc-tx" style="left:{pad}px; top:{yy:.0f}px; font-size:{spx:.1f}px; color:{S["muted"]}">{_esc(sub)}</div>'
                yy += spx * 1.3
            iy = max(yy + 34, 640 if it["url"] else 400)
            if it["url"]:
                html += _img(it["url"], 18, iy, w - 36, h - iy - 18, it["fx"], it["fy"], "c7-im sc-im")
            else:
                html += _plate(S, 18, iy, w - 36, h - iy - 18, it, cap=760, unit=True)
        else:
            pad = 44
            cw = 560
            npx = min(180, cw / max(0.5, _num_w(it, 1))) if (it["num"] and it["url"]) else 0
            tpx = _px(it["title"], cw, 72, 40) if it["title"] else 0
            title = _clip_text(F_, it["title"], cw, tpx) if it["title"] else ""
            spx = _px(it["sub"], cw, 40, 34) if it["sub"] else 0
            sub = _clip_text(F_, it["sub"], cw, spx) if it["sub"] else ""
            yy = band + 34
            if npx:
                html += f'<div class="c7-n sc-tx" style="left:{pad}px; top:{yy}px; font-size:{npx:.1f}px; color:{S["mark"]}">{_numhtml(it, npx)}</div>'
                yy += npx + 18
            if tpx:
                html += f'<div class="c7-t sc-tx" style="left:{pad}px; top:{yy:.0f}px; font-size:{tpx:.1f}px; color:{S["ink"]}">{_esc(title)}</div>'
                yy += tpx * 1.18 + 10
            if spx:
                html += f'<div class="c7-s sc-tx" style="left:{pad}px; top:{yy:.0f}px; font-size:{spx:.1f}px; color:{S["muted"]}">{_esc(sub)}</div>'
            ix = pad + cw + 36
            if it["url"]:
                html += _img(it["url"], ix, band + 18, w - ix - 18, h - band - 36, it["fx"], it["fy"], "c7-im sc-im")
            else:
                html += _plate(S, ix, band + 18, w - ix - 18, h - band - 36, it, unit=True)
        faces.append(_card_shell(i, w, h, html))
        texts += [it["title"], it["num"], it["unit"], it["sub"], kk, tab]
    times = A.cues(X, p, [{"text": it["title"], "at": it["at"]} for it in items], t, d, start=0.08, end=0.72, gap=0.7)
    LH = _land("heavy")
    TA = [round(times[i] - t - LH, 3) for i in range(n)]
    TA[0] = min(TA[0], -0.3)
    seed = _seed(F_, cid, n)
    rnd = _rand(seed, n)
    jit = [round((v - 0.5) * 1.8, 3) for v in rnd]
    C = _common_C(X, S, d)
    C.update({"N": n, "w": w, "h": h, "CX": cx, "TOP": top0, "STEP": step, "MV": mv, "TA": TA, "JIT": jit,
              "LH": round(LH, 3), "RISE": 1250 if P else 900})
    inner = (_fonts_html(texts) +
             f'<div class="sc-st" style="position:absolute; inset:0; perspective:2400px; perspective-origin:50% 30%">'
             f'<div class="sc-in" style="position:absolute; inset:0; transform-origin:50% 100%; transform-style:preserve-3d">' + "".join(faces) + "</div></div>")
    s = _stage(X, cid, t, d, p, S, inner, "sc")
    js = (_cfg(C) +
          "const K=qa('.c7-k'); const TX=K.map(k=>Array.from(k.querySelectorAll('.sc-tx'))); const IM=K.map(k=>k.querySelector('.sc-im')); const ST=q('.sc-in');"
          "const draw=(T)=>{ const pr=C.TA.map(a=>sp('heavy',T-a));"
          " for(let i=0;i<C.N;i++){ const el=K[i]; const u=pr[i]; let L=0; for(let j=i+1;j<C.N;j++) L+=pr[j];"
          "  const sc=1-0.06*L+0.0*L*L; const top=C.TOP-C.STEP*L; const hh=C.h*sc;"
          "  const y=top+hh/2+(1-u)*C.RISE; const r=C.JIT[i]*(0.4+0.6*(1-Math.min(1,L)))+(1-u)*5*(i%2?1:-1);"
          "  const op=u<=0?0:1-c01(L-(C.MV-1));"
          "  put(el,{x:C.CX,y:y,w:C.w,h:C.h,s:sc,r:r,lift:(1-u)*110,z:i+1,op:op,dim:Math.min(0.55,0.2*L)});"
          "  const to=1-c01((L-0.25)/0.35); for(const e of TX[i]) e.style.opacity=to.toFixed(3);"
          "  if(IM[i]) IM[i].style.transform='scale('+(1.0+0.05*c01((T-C.TA[i])/4)).toFixed(4)+')'; }"
          " const tl=C.TA[C.N-1]+C.LH+0.25; const b=Math.sin(Math.PI*c01((T-tl)/0.75)); const push=0.012*c01((T-tl-0.75)/3);"
          " if(ST) ST.style.transform='rotateX('+(4*b).toFixed(3)+'deg) scale('+(1+push).toFixed(4)+')'; };")
    _driver(X, s, t, d, js)
    for i in range(n):
        if TA[i] + LH > 0.05:
            X.sfx(t + TA[i] + LH, "paper", 0.38, at="hit")
    X.sfx(t + TA[-1] + LH + 0.25 + 0.37, "whoosh_soft", 0.2, at="hit")


# ================================================================================================ shuffle_deck
def shuffle_deck(X, cid, t, d, p):
    """洗牌 Shuffle deck: a messy pile (each card its own seeded tilt). Per cycle the top card lifts 8 % (0.15 s), swings
    out sideways on a curve (x out and back, rotate up to 10°), passes under the pile at the midpoint of its path (the
    overlap order swaps there, never a jump) and settles at the bottom, while the remaining cards step up one by one
    (30 ms apart, soft spring). The final card ends on top with an accent rim and a gloss sweep. 9:16: a tall pile from
    y 400 running past the bottom edge, the swing goes off the right side; 16:9: a wide pile in the centre."""
    F_ = "shuffle_deck"
    P = X.portrait
    S = _style(X, p)
    items = _items(X, F_, p, 2, 7, tmax=10)
    n = len(items)
    fin = _pick(F_, p, "final", items, n - 1)
    order = [i for i in range(n) if i != fin] + [fin]      # pile top → bottom; the final card surfaces after n−1 cycles
    cycle = _num_param(F_, p, "cycle", 0.7, 0.45, 1.4)
    if P:
        w, h, cx, cy = 920, 1500, 540, 400 + 750
        dstep, sw = 15, 0.68 * X.W
    else:
        w, h, cx, cy = 1120, 650, 960, 548
        dstep, sw = 11, 0.64 * X.W
    faces = []
    texts = []
    for pos, i in enumerate(order):
        it = items[i]
        html = ""
        pad = 50 if P else 44
        if P:
            cw = w - 2 * pad
            kpx = 46
            yy = 44
            if it["kicker"]:
                html += f'<div class="c7-kk sh-tx" style="left:{pad}px; top:{yy}px; font-size:{kpx}px; color:{S["muted"]}">{_esc(it["kicker"])}</div>'
                yy += kpx + 18
            tpx = _px(it["title"], cw, 92 if it["url"] else 132, 64) if it["title"] else 0
            title = _clip_text(F_, it["title"], cw, tpx) if it["title"] else ""
            spx = _px(it["sub"], cw, 50, 44) if it["sub"] else 0
            sub = _clip_text(F_, it["sub"], cw, spx) if it["sub"] else ""
            if True:   # picture or plate below the text
                npx = min(250, cw / max(0.5, _num_w(it, 1))) if (it["num"] and it["url"]) else 0
                if npx:
                    html += f'<div class="c7-n sh-tx" style="left:{pad}px; top:{yy}px; font-size:{npx:.1f}px; color:{S["mark"]}">{_numhtml(it, npx)}</div>'
                    yy += npx + 14
                if tpx:
                    html += f'<div class="c7-t sh-tx" style="left:{pad}px; top:{yy:.0f}px; font-size:{tpx:.1f}px; color:{S["ink"]}">{_esc(title)}</div>'
                    yy += tpx * 1.18 + 8
                if spx:
                    html += f'<div class="c7-s sh-tx" style="left:{pad}px; top:{yy:.0f}px; font-size:{spx:.1f}px; color:{S["muted"]}">{_esc(sub)}</div>'
                    yy += spx * 1.3
                iy = max(yy + 30, 720 if it["url"] else 400)
                if it["url"]:
                    html += _img(it["url"], 18, iy, w - 36, h - iy - 18, it["fx"], it["fy"], "c7-im sh-im")
                else:
                    html += _plate(S, 18, iy, w - 36, h - iy - 18, it, cap=760, unit=True)
        else:
            cw = 520
            kpx = 34
            yy = 40
            if it["kicker"]:
                html += f'<div class="c7-kk sh-tx" style="left:{pad}px; top:{yy}px; font-size:{kpx}px; color:{S["muted"]}">{_esc(it["kicker"])}</div>'
                yy += kpx + 14
            npx = min(200, cw / max(0.5, _num_w(it, 1))) if (it["num"] and it["url"]) else 0
            tpx = _px(it["title"], cw, 70, 40) if it["title"] else 0
            title = _clip_text(F_, it["title"], cw, tpx) if it["title"] else ""
            spx = _px(it["sub"], cw, 40, 34) if it["sub"] else 0
            sub = _clip_text(F_, it["sub"], cw, spx) if it["sub"] else ""
            if npx:
                html += f'<div class="c7-n sh-tx" style="left:{pad}px; top:{yy}px; font-size:{npx:.1f}px; color:{S["mark"]}">{_numhtml(it, npx)}</div>'
                yy += npx + 14
            if tpx:
                html += f'<div class="c7-t sh-tx" style="left:{pad}px; top:{yy:.0f}px; font-size:{tpx:.1f}px; color:{S["ink"]}">{_esc(title)}</div>'
                yy += tpx * 1.18 + 8
            if spx:
                html += f'<div class="c7-s sh-tx" style="left:{pad}px; top:{yy:.0f}px; font-size:{spx:.1f}px; color:{S["muted"]}">{_esc(sub)}</div>'
            ix = pad + cw + 30
            if it["url"]:
                html += _img(it["url"], ix, 18, w - ix - 18, h - 36, it["fx"], it["fy"], "c7-im sh-im")
            else:
                html += _plate(S, ix, 18, w - ix - 18, h - 36, it, unit=True)
        hl = f'<div class="sh-hl" style="position:absolute; inset:0; border-radius:var(--c7r); box-shadow:inset 0 0 0 {8 if P else 6}px {S["tint"]}; opacity:0"></div>'
        faces.append(_card_shell(pos, w, h, html + hl))
        texts += [it["title"], it["num"], it["unit"], it["sub"], it["kicker"]]
    # cycle starts: the card that surfaces after cycle k is order[k + 1] — it lands when the narration says it
    surf = [items[order[k + 1]] for k in range(n - 1)]
    times = A.cues(X, p, [{"text": s_["title"], "at": s_["at"]} for s_ in surf], t, d, start=0.18, end=0.74, gap=cycle + 0.05)
    CY = [round(times[k] - t - cycle * 0.62, 3) for k in range(n - 1)]
    CY[0] = max(0.25, CY[0])
    for k in range(1, n - 1):
        CY[k] = max(CY[k], CY[k - 1] + cycle + 0.05)
    seed = _seed(F_, cid, n)
    rnd = _rand(seed, n)
    jit = [round((v - 0.5) * 3.2, 3) for v in rnd]
    C = _common_C(X, S, d)
    C.update({"N": n, "w": w, "h": h, "CX": cx, "CY": cy, "DS": dstep, "SW": sw, "CYC": CY, "CL": cycle, "JIT": jit})
    inner = _fonts_html(texts) + '<div class="sh-pile" style="position:absolute; inset:0">' + "".join(faces) + "</div>"
    s = _stage(X, cid, t, d, p, S, inner, "sh")
    js = (_cfg(C) +
          "const K=qa('.c7-k'); const TX=K.map(k=>Array.from(k.querySelectorAll('.sh-tx'))); const HL=K.map(k=>k.querySelector('.sh-hl')); const IM=K.map(k=>k.querySelector('.sh-im'));"
          "const step=(k,dd,T)=>sp('soft',T-C.CYC[k]-C.CL*0.34-0.03*dd);"
          "const draw=(T)=>{ const N=C.N; const fin=N-1; const tf=C.CYC[N-2]+C.CL+0.05;"
          " for(let j=0;j<N;j++){ const el=K[j]; let dpt=j; for(let k=0;k<N-1;k++){ if(k===j) continue; dpt-=step(k,Math.max(0,(k<j?j-k-1:N-1-(k-j))),T); }"
          "  let x=C.CX, y, r, lift=0, z, tvis=1;"
          "  if(j<N-1&&T>=C.CYC[j]){ const u=c01((T-C.CYC[j])/C.CL);"
          "   if(u<1){ const sw=Math.sin(Math.PI*c01((u-0.12)/0.8)); const lif=eo(u/0.2)*(1-ss(0.55,1,u));"
          "    const d1=(N-1)-0; const db=lerp(0,d1,ss(0.45,1,u)); x=C.CX+C.SW*sw; y=C.CY+C.DS*db-0.08*C.h*lif; r=C.JIT[j]*0.3+10*sw; lift=70*Math.sin(Math.PI*u)+8;"
          "    z=u<0.5?300:1; tvis=u<0.5?1:0; dpt=db; }"
          "   else { dpt+= (N-1); } }"
          "  if(y===undefined){ y=C.CY+C.DS*dpt; r=C.JIT[j]*(dpt<0.5?0.25+0.75*dpt*2:1); z=100-Math.round(dpt*10); tvis=1-c01((dpt-0.2)/0.3); }"
          "  const fl=(j===fin)?Math.sin(2*Math.PI*(T-tf)/3)*c01((T-tf-0.4)/0.5):0;"
          "  put(el,{x:x+2*fl,y:y-3*fl,w:C.w,h:C.h,r:r+0.3*fl,s:1-0.012*Math.max(0,dpt),lift:lift,z:z,dim:Math.min(0.4,0.07*Math.max(0,dpt))});"
          "  for(const e of TX[j]) e.style.opacity=tvis.toFixed(3);"
          "  if(IM[j]) IM[j].style.transform='scale('+(1.02+0.04*c01((T-tf)/3)*(j===fin?1:0)).toFixed(4)+')';"
          "  if(j===fin){ const hu=sp('bounce',T-tf); if(HL[j]) HL[j].style.opacity=c01(hu).toFixed(3); gloss(el,c01((T-tf-0.1)/0.8)); } } };")
    _driver(X, s, t, d, js)
    for k in range(n - 1):
        X.sfx(t + CY[k] + cycle * 0.3, "whoosh_soft", 0.24, at="hit")
        X.sfx(t + CY[k] + cycle, "paper", 0.3, at="hit")
    tf = CY[n - 2] + cycle + 0.05
    X.sfx(t + tf + _land("bounce", 1.0) * 0.6, "pop", 0.45, at="hit")


# ================================================================================================ filter_collapse
def filter_collapse(X, cid, t, d, p):
    """筛选合拢 Filter collapse: a grid of 6–40 tiles (each a small card with its label). 1–3 filter chips light one by
    one and the tiles each fails leave in its window, nearest first (after a chip the rest close up) — 16:9: scale 0.96, slide 12 px toward the
    filter and fade (0.25 s); 9:16: shrink and drop in arcs into the tray at the bottom of the frame, where they pile up
    greyed under a live counter (label and 0 on screen from frame 0). On the cue the survivors slide (FLIP) into a tight
    group that recentres and grows; the count has fallen from N to k. Leavers leave, stayers slide, nothing new fades in."""
    F_ = "filter_collapse"
    P = X.portrait
    S = _style(X, p)
    raw = p.get("items")
    if raw in (None, "", []):
        A.need(F_, t, p, ["items（6–40 个 {label, pass}）"])
    if not isinstance(raw, (list, tuple)):
        _err(F_, "`items` 要写成列表：[{\"label\": \"阿波罗 11\", \"pass\": true}, ...]")
    its = []
    for i, it in enumerate(raw):
        if isinstance(it, str):
            it = {"label": it}
        if not isinstance(it, dict):
            _err(F_, f"`items[{i}]` 写成 {{label, pass}}")
        lab = str(it.get("label") or it.get("title") or it.get("text") or "").strip()
        if not lab:
            _err(F_, f"`items[{i}]` 没有 label")
        if len(A.strip(lab)) > 8:
            _err(F_, f"`items[{i}].label` 最多 8 个字，现在是 {lab!r}")
        its.append({"label": lab, "pass": bool(it.get("pass")), "sub": str(it.get("sub") or "").strip(), "fail": it.get("fail")})
    n = len(its)
    if n < 6 or n > 40:
        _err(F_, f"`items` 要 6–40 个，现在是 {n} 个")
    k = sum(1 for it in its if it["pass"])
    if k < 1:
        _err(F_, "没有一个 item 写了 \"pass\": true（筛完至少留一个）")
    if k == n:
        _err(F_, "所有 item 都 pass——那就没有在筛选，至少留一个不通过")
    if k > 12:
        _err(F_, f"通过的 item 最多 12 个（现在 {k} 个），多了就看不出「只剩这些」")
    fr = p.get("filter")
    if isinstance(fr, str):
        fr = [x.strip() for x in fr.split("|") if x.strip()]
    if not fr:
        A.need(F_, t, p, ["filter（筛选条件，例如「登上月面」，或最多 3 个条件的列表）"])
        fr = ["?"]
    if not isinstance(fr, (list, tuple)) or len(fr) > 3:
        _err(F_, "`filter` 写一个条件，或最多 3 个条件的列表（依次亮起）")
    flts = [str(x).strip() for x in fr if str(x).strip()]
    for x in flts:
        if len(A.strip(x)) > 12:
            _err(F_, f"`filter` 每个条件最多 12 个字：{x!r}")
    flt = flts[-1]
    tray_label = str(p.get("tray") or "淘汰").strip()[:6]
    count = p.get("count", True) is not False
    before = str(p.get("before") or "").strip()
    after = str(p.get("after") or "").strip()
    seed = _seed(F_, cid, n)
    rnd = _rand(seed, n * 3)
    # ---- layout
    if P:
        cols = 4 if n <= 28 else 5
        gx0, gx1, gy0 = 60, 1020, 590
        rows = math.ceil(n / cols)
        gap = 8
        tw = (gx1 - gx0 - gap * (cols - 1)) / cols
        th = min(110, (1322 - gy0 - gap * (rows - 1)) / rows)
        lpx = 44
    else:
        cols = max(6, min(10, math.ceil(n / 3)))
        rows = math.ceil(n / cols)
        gx0, gx1, gy0 = 70, 1850, 380
        gap = 14
        tw = (gx1 - gx0 - gap * (cols - 1)) / cols
        th = min(150, (1010 - gy0 - gap * (rows - 1)) / rows)
        lpx = 38
    pos0 = []
    for i in range(n):
        r_, c_ = divmod(i, cols)
        pos0.append((gx0 + c_ * (tw + gap) + tw / 2, gy0 + r_ * (th + gap) + th / 2))
    # packed slots of a smaller set: the final survivors, and what is left after each earlier chip
    def pack(ids):
        m_ = len(ids)
        g_ = 20 if P else 24
        if P:
            c_n = 1 if m_ == 1 else (2 if m_ <= 8 else (3 if m_ <= 15 else 4))
            r_n = math.ceil(m_ / c_n)
            sc = min(1.9, (960 - (c_n - 1) * g_) / c_n / tw, (700 - (r_n - 1) * g_) / r_n / th)
            mid, oy_, room_ = 540, 600, 700
        else:
            c_n = m_ if m_ <= 4 else math.ceil(m_ / (2 if m_ <= 12 else 3))
            r_n = math.ceil(m_ / c_n)
            sc = min(1.9, (1700 - (c_n - 1) * g_) / c_n / tw, (560 - (r_n - 1) * g_) / r_n / th)
            mid, oy_, room_ = 960, 370, 560
        bw_, bh_ = tw * sc, th * sc
        oy_ += (room_ - r_n * bh_ - (r_n - 1) * g_) / 2
        out_ = {}
        for m, i in enumerate(ids):
            r_, c_ = divmod(m, c_n)
            rowc = min(c_n, m_ - r_ * c_n)
            rw = rowc * bw_ + (rowc - 1) * g_
            out_[i] = (mid - rw / 2 + c_ * (bw_ + g_) + bw_ / 2, oy_ + r_ * (bh_ + g_) + bh_ / 2)
        return out_, sc
    surv = [i for i in range(n) if its[i]["pass"]]
    pos1, sc2 = pack(surv)
    # leavers' destination (9:16 tray)
    leav = [i for i in range(n) if not its[i]["pass"]]
    tray = None
    dst = {}
    if P:
        tray = (40, 1460, 1000, 600)   # below the subtitle band; its label starts at 1528: captions and source lines of all styles end above that
        lsc = 0.8                       # the pile fills the tray down to the bottom edge, cards overlapping
        tc = 4 if len(leav) <= 12 else 5
        trows = math.ceil(len(leav) / tc)
        y0_ = 1640
        rstep = min(110, 220 / max(1, trows - 1))      # the last row stays on the canvas, its card reaches the edge
        for m, i in enumerate(leav):
            r_, c_ = divmod(m, tc)
            jx = (rnd[3 * i] - 0.5) * 36
            jy = (rnd[3 * i + 1] - 0.5) * 26
            half = tw * lsc / 2
            dst[i] = (62 + half + c_ * ((956 - 2 * half) / (tc - 1)) + jx, y0_ + r_ * rstep + jy, round((rnd[3 * i + 2] - 0.5) * 22, 2), lsc)
    # ---- html
    tiles = ""
    for i, it in enumerate(its):
        px_ = min(lpx + 4, (tw - 14) / max(0.5, _w(it["label"])))
        if px_ >= (44 if P else 34):
            labl = [it["label"]]
        else:                                   # too long for one line: two lines at >= 40 px (9:16) / 34 px (16:9)
            L_ = it["label"]
            if " " in L_.strip():
                a_, b_ = L_.strip().split(" ", 1)
            else:
                cut = math.ceil(len(L_) / 2)
                a_, b_ = L_[:cut], L_[cut:]
            labl = [a_, b_.strip()]
            px_ = max(40 if P else 34, min(lpx, (tw - 12) / max(0.5, max(_w(a_), _w(b_))), (th - 8) / 2.2))
            labl = [_clip_text(F_, x, tw - 10, px_) for x in labl]
        lab = "".join(f'<span class="sl">{_esc(x)}</span>' for x in labl)
        nl = len(labl)
        lh_ = 1.08 if nl == 1 else 1.0
        top_ = (th - px_ * lh_ * nl) / 2
        sub = ""
        up_ = 0                                 # the label makes room for its sub line on the cue
        if it["sub"] and it["pass"] and nl == 1:
            spx_ = min(lpx * 0.62, th * 0.28, (th - px_ * lh_ - 10) / 1.2)
            t2_ = max(4, (th - px_ * lh_ - spx_ * 1.2) / 2)
            up_ = top_ - t2_
            sub = (f'<div class="c7-s fc-sb" style="left:0; right:0; text-align:center; top:{t2_ + px_ * lh_:.0f}px; font-size:{spx_:.0f}px; line-height:1.2; '
                   f'color:{S["muted"]}; opacity:0">{_esc(it["sub"])}</div>')
        ign = ' data-safe="ignore" data-layout-allow-overflow' if P and not it["pass"] else ""        # ends in the discard pile, not meant to be read there
        face = (f'<div class="c7-t fc-lb"{ign} data-up="{up_:.1f}" style="left:0; right:0; text-align:center; top:{top_:.0f}px; font-size:{px_:.1f}px; line-height:{lh_}; color:{S["ink"]}">{lab}</div>{sub}'
                f'<div class="fc-ok" style="position:absolute; left:0; top:0; right:0; height:{6 if P else 5}px; background:{S["tint"]}; opacity:0"></div>')
        tiles += _card_shell(i, tw, th, face)
    chip_px = 44 if P else 36
    chip = ""
    cxp = 60 if P else 110
    maxw = 960 if P else 1700
    ems = sum(_w(x) + (3.2 if j == 0 else 0) + 1.2 for j, x in enumerate(flts))      # "筛选 · " stands before the first one
    room = maxw - 14 * (len(flts) - 1)
    if ems * chip_px > room:
        chip_px = max(28, room / ems)
    for j, x in enumerate(flts):
        pre = '<span style="opacity:.8">筛选 · </span>' if j == 0 else ""
        chip += (f'<div class="fc-chip" style="padding:{chip_px * 0.28:.0f}px {chip_px * 0.6:.0f}px; '
                 f'border-radius:999px; background:{S["acc"]}; color:{S["on"]}; font:800 {chip_px:.1f}px var(--f-body); white-space:nowrap; min-width:0; overflow:hidden; text-overflow:ellipsis; opacity:0">{pre}{_esc(x)}</div>')
    chip = f'<div style="position:absolute; left:{cxp}px; top:{272 if P else 96}px; max-width:{maxw + 20}px; display:flex; gap:14px">{chip}</div>'
    cnt = ""
    if count:
        npx = 220 if P else 170
        lb_px = 56 if P else 44
        nx = 60 if P else 110
        ny = 356 if P else 170
        ac_ = S["acc"] if _contrast(S["acc"], S["bg"]) >= 3 else S["fg"]          # on the ground, not on a card
        cnt = (f'<div style="position:absolute; left:{nx}px; top:{ny}px; display:flex; align-items:baseline; gap:26px">'
               f'<div class="c7-n fc-n" style="position:relative; font-size:{npx}px; color:{S["fg"]}">{n}</div>'
               f'<div style="display:grid; font-size:{lb_px}px"><div class="c7-t fc-l0" style="position:relative; grid-area:1/1; color:{S["fg"]}">{_esc(before or "个")}</div>'
               f'<div class="c7-t fc-l1" style="position:relative; grid-area:1/1; color:{ac_}; opacity:0">{_esc(after or "个留下")}</div></div></div>')
    tray_html = ""
    if tray:
        x_, y_, w_, h_ = tray
        tb = _mix(S["bg"], "#000000", 0.4 if S["dark"] else 0.22)      # the tray is darker than the page: the count must read on it
        tn_col = S["mark"] if _contrast(S["mark"], tb) >= 3 else S["fg"]
        tray_html = (f'<div class="fc-tray" style="position:absolute; left:{x_}px; top:{y_}px; width:{w_}px; height:{h_}px; border-radius:28px 28px 0 0; '
                     f'background:linear-gradient(to bottom, {_mix(S["bg"], "#000", 0.22 if not S["dark"] else 0.4)}, {_mix(S["bg"], "#000", 0.08 if not S["dark"] else 0.25)} 40%); '
                     f'box-shadow: inset 0 18px 30px rgba(0,0,0,.28), 0 -2px 0 {_mix(S["bg"], "#ffffff", 0.5)}"></div>'
                     f'<div class="c7-t fc-tl" data-safe="ignore" style="left:{x_ + 40}px; top:{y_ + 68}px; font-size:36px; line-height:1.1; color:{_mix(S["fg"], S["bg"], 0.25)}">{_esc(tray_label)}'
                     f'<span class="c7-n fc-tn" style="position:relative; margin-left:20px; font-size:36px; line-height:1.1; color:{tn_col}">0</span></div>')
    texts = [it["label"] for it in its] + flts + [before, after, str(n), str(k), tray_label, "0123456789"]
    land = _cue(X, p, t, t + min(3.4, max(1.6, d * 0.5)))
    land = max(t + 1.3, min(land, t + d - 1.6))
    TL = land - t
    # the chips light one by one; the leavers of each chip go progressively in its window (nearest the chip first)
    nf = len(flts)
    CT = [round(0.2 + (TL - 0.9) * j / max(1, nf), 3) if nf > 1 else 0.2 for j in range(nf)]
    cx0_, cy0_ = (60 if P else 110) + 160, (272 if P else 96) + 30
    order_l = sorted(leav, key=lambda i: math.hypot(pos0[i][0] - cx0_, pos0[i][1] - cy0_))
    ST = {}
    RE = []                             # [time, {index: [x, y]}, scale]: what is left closes up when the next chip lights
    left = list(range(n))
    for j in range(nf):
        if any(isinstance(its[i]["fail"], int) for i in leav):     # each leaver says which chip removes it
            grp = [i for i in order_l if min(nf - 1, max(0, int(its[i]["fail"] or 0))) == j]
        else:
            grp = order_l[j * len(order_l) // nf:(j + 1) * len(order_l) // nf]
        a_ = CT[j] + 0.25
        b_ = (CT[j + 1] - 0.1 if j + 1 < nf else TL - 0.15)
        if j and RE:
            a_ = min(CT[j] + 0.5, b_)
        left = [i for i in left if i not in grp]
        if grp and j + 1 < nf and k < len(left) <= 0.7 * n:
            ps_, sc_ = pack(left)
            RE.append([round(CT[j + 1], 3), {str(i): [round(x, 1), round(y, 1)] for i, (x, y) in ps_.items()}, round(sc_, 3)])
        for m, i in enumerate(grp):
            ST[i] = round(a_ + (b_ - a_) * (m / max(1, len(grp) - 1) if len(grp) > 1 else 0), 3)
    C = _common_C(X, S, d)
    C.update({"N": n, "tw": tw, "th": th, "P0": [[round(a, 1), round(b, 1)] for a, b in pos0],
              "P1": {str(i): [round(a, 1), round(b, 1)] for i, (a, b) in pos1.items()}, "S2": round(sc2, 3),
              "DST": {str(i): list(v) for i, v in dst.items()}, "PASS": [1 if it["pass"] else 0 for it in its],
              "TL": round(TL, 3), "N0": n, "K": k, "CHIP": [60 if P else 110, 272 if P else 96], "SHA": 0.3 if not S["dark"] else 0.85, "TH": 4 if P else 3,
              "JIT": [round((rnd[3 * i + 2] - 0.5) * 1.6, 2) for i in range(n)], "ST": {str(i): v for i, v in ST.items()}, "CT": CT, "RE": RE})
    inner = _fonts_html(texts) + tray_html + chip + cnt + '<div class="fc-grid" style="position:absolute; inset:0">' + tiles + "</div>"
    s = _stage(X, cid, t, d, p, S, inner, "fc")
    js = (_cfg(C) +
          "const K=qa('.c7-k'); const LB=K.map(k=>k.querySelector('.fc-lb')); const SB=K.map(k=>k.querySelector('.fc-sb')); const OK=K.map(k=>k.querySelector('.fc-ok'));"
          "const chips=qa('.fc-chip'), nn=q('.fc-n'), l0=q('.fc-l0'), l1=q('.fc-l1'), tn=q('.fc-tn');"
          "const cx0=C.CHIP[0]+160, cy0=C.CHIP[1]+30;"
          "const draw=(T)=>{ const N=C.N;"
          " chips.forEach((c,j)=>{ const u=sp('bounce',T-C.CT[j]); c.style.opacity=c01(u*1.5).toFixed(3); c.style.transform='translateY('+((1-u)*-26).toFixed(1)+'px)'; }); let gone=0;"
          " for(let i=0;i<N;i++){ const el=K[i]; let p0=C.P0[i], s0=1; for(const re of C.RE){ const q1=re[1][String(i)]; if(q1){ const v=sp('heavy',T-re[0]); p0=[lerp(p0[0],q1[0],v),lerp(p0[1],q1[1],v)]; s0=lerp(s0,re[2],v); } }"
          "  const dist=Math.hypot(p0[0]-cx0,p0[1]-cy0);"
          "  const ent=sp('soft',T+0.25-i*0.012); let o={x:p0[0],y:p0[1]-(1-ent)*30,w:C.tw,h:C.th,r:C.JIT[i]*0.3,s:s0,lift:(1-ent)*30,z:10+i,op:0.6+0.4*ent};"
          "  if(C.PASS[i]){ const p1=C.P1[String(i)]; const u=sp('heavy',T-C.TL-0.22);"
          "   o.x=lerp(p0[0],p1[0],u); o.y=lerp(p0[1],p1[1],u); o.s=lerp(s0,C.S2,u); o.z=200+i; o.lift=Math.sin(Math.PI*c01(u))*40; o.r=C.JIT[i]*(0.3+0.5*u);"
          "   const g=c01((T-C.TL)/0.25); if(OK[i]) OK[i].style.opacity=g.toFixed(3); if(LB[i]) LB[i].style.transform='translateY('+(-(+LB[i].dataset.up)*eo((T-C.TL-0.3)/0.4)).toFixed(2)+'px)'; if(SB[i]) SB[i].style.opacity=c01((T-C.TL-0.55)/0.3).toFixed(3); }"
          "  else { const st=C.ST[String(i)]; const uu=(T-st); if(uu>0.3) gone++;"
          "   if(C.P){ const dd=C.DST[String(i)]; const u=c01(uu/0.62); const e=eio(u);"
          "    o.x=lerp(p0[0],dd[0],e); o.y=lerp(p0[1],dd[1],e)-Math.sin(Math.PI*u)*90; o.r=lerp(o.r,dd[2],e); o.s=lerp(s0,dd[3],e); o.z=u>0&&u<1?300+i:5+i; o.lift=Math.sin(Math.PI*u)*60;"
          "    o.dim=0.16*e; o.sha=1; if(LB[i]) LB[i].style.opacity=(1-0.35*e).toFixed(3);"
          "    el.style.filter=u>0?'saturate('+(1-0.8*e).toFixed(3)+')':'none'; }"
          "   else { const u=c01(uu/0.25); o.s=s0*(1-0.04*u); o.x+=(cx0-p0[0])/(dist||1)*12*u; o.y+=(cy0-p0[1])/(dist||1)*12*u; o.op=(0.6+0.4*ent)*(1-exi(uu,0.25)); } }"
          "  put(el,o); }"
          " if(tn) tn.textContent=String(gone); if(nn){ const v=C.N0-gone; nn.textContent=String(v);"
          "  const sw=T-C.TL-0.6; if(l0) l0.style.opacity=(1-c01(sw/0.12)).toFixed(3); if(l1) l1.style.opacity=c01((sw-0.12)/0.16).toFixed(3);"
          "  const pop=sp('bounce',T-C.TL-0.97); nn.style.transform='scale('+(1+0.08*Math.sin(Math.PI*c01((T-C.TL-0.97)/0.3))).toFixed(4)+')'; nn.style.transformOrigin='0% 80%'; }"
          " const g=q('.fc-grid'); if(g){ const pu=0.035*ss(0,1,T/C.D); g.style.transform='scale('+(1+pu).toFixed(4)+')'; g.style.transformOrigin='50% 50%'; } };")
    _driver(X, s, t, d, js)
    X.sfx(t + 0.15 + _land("bounce") * 0.5, "pop", 0.3, at="hit")
    X.sfx(t + TL, "whoosh_soft", 0.3, at="hit")
    X.sfx(t + TL + 0.22 + _land("heavy"), "click", 0.45, at="hit")


# ================================================================================================ pack_up
def pack_up(X, cid, t, d, p):
    """打包收纳 Pack up: scattered pieces (photos, notes) lie above an open 3D box (real faces: front, back, sides,
    floor, two flaps; camera above so you look into it). They fly in arcs into the opening 70 ms apart, shrinking to
    0.3 and passing *behind* the front wall (they are inside the box volume, so the front face hides them); the box
    squashes on each arrival (1.03 / 0.97). The flaps close (soft spring), the box turns a quarter to its label face
    (heavy spring) and the label stamps with a two-frame jolt. container box | folder | bag. 9:16: the box low, its
    front running past the bottom edge, the label in the readable band; 16:9: box centre-right, pieces on the left."""
    F_ = "pack_up"
    P = X.portrait
    S = _style(X, p)
    items = _items(X, F_, p, 2, 8, tmax=8)
    n = len(items)
    cont = A.choice(F_, p, "container", ("box", "folder", "bag"), "box")
    lab = p.get("label")
    if isinstance(lab, str):
        lab = {"title": lab}
    if not isinstance(lab, dict) or not (lab.get("title") or lab.get("number")):
        A.need(F_, t, p, ["label（打包后的标签：{title, number, unit, sub}，至少写 title）"])
        lab = lab if isinstance(lab, dict) else {}
    ltitle = str(lab.get("title") or "").strip()
    lnum = str(lab.get("number") if lab.get("number") is not None else "").strip()
    lunit = str(lab.get("unit") or "").strip()
    lsub = str(lab.get("sub") or "").strip()
    if len(A.strip(ltitle)) > 12:
        _err(F_, f"`label.title` 最多 12 个字，现在是 {len(A.strip(ltitle))} 个")
    if P:
        bw, bh = 920, 1140
        bd = 920 if cont == "box" else (560 if cont == "folder" else 700)
        bx, btop = 540, 845
        persp, oy = 2700, -260
        area = (40, 285, 1040, 1130)
        sx, sy, s0 = 540, 330, 0.94         # where the open box waits: low, the free area above belongs to the pieces
    else:
        bw, bh = 860, 780
        bd = 860 if cont == "box" else (560 if cont == "folder" else 700)
        bx, btop = 960, 320                 # the closed box: centred, about 80 % of the frame height with its lid
        persp, oy = 2400, -320
        area = (60, 110, 980, 1010)
        sx, sy, s0 = 1430, 40, 0.76
    by = btop + bh / 2
    # the box colour follows the style: kraft only on paper-like grounds (light, warm), else card tinted by the accent
    rgb = _hex(S["bg"]) or (240, 236, 227)
    paper = (not S["dark"]) and _lum(S["bg"]) > 0.55 and rgb[0] >= rgb[2] + 6
    if paper:
        kraft = {"box": "#c8a16e", "folder": "#d9b95c", "bag": "#b98d5c"}[cont]
    else:
        base_ = _mix(S["card"], S["tint"], {"box": 0.3, "folder": 0.45, "bag": 0.22}[cont])
        kraft = _mix(base_, "#ffffff", 0.12) if S["dark"] else base_
    kraft_d = _mix(kraft, "#000", 0.22)
    kraft_dd = _mix(kraft, "#000", 0.42)
    # ---- the pieces, scattered (seeded collage)
    seed = _seed(F_, cid, n)
    rnd = _rand(seed, n * 4)
    ax0, ay0, ax1, ay1 = area
    cols = min(n, 2 if n <= 4 else 3)
    rows = math.ceil(n / cols)
    cellw = (ax1 - ax0) / cols
    iw = min(440 if P else 420, cellw * 0.95, (ay1 - ay0) / rows * 1.12)
    pieces = ""
    PC = []
    # the pieces stand in columns: real heights, the free height shared out between them, so nothing hides a title
    hts = [iw * 1.12 if it["url"] else iw * 0.72 for it in items]
    ctr = {}
    for c_ in range(cols):
        ids_ = list(range(c_, n, cols))
        free = (ay1 - ay0 - sum(hts[i] for i in ids_)) / (len(ids_) + 1)
        yy_ = ay0 + free
        for i in ids_:
            ctr[i] = yy_ + hts[i] / 2
            yy_ += hts[i] + free
    texts = [ltitle, lnum, lunit, lsub]
    ipx = (56 if P else 48) if n <= 4 else (44 if P else 34)
    for i, it in enumerate(items):
        r_, c_ = divmod(i, cols)
        cx_ = ax0 + c_ * cellw + cellw / 2 + (rnd[4 * i] - 0.5) * cellw * 0.1
        cy_ = ctr[i] + (rnd[4 * i + 1] - 0.5) * 24
        rot = round((rnd[4 * i + 2] - 0.5) * 9, 2)
        if it["url"]:
            ih = iw * 1.12
            pht = ih - (ipx * 1.3 + 22 if it["title"] else 16)
            tl = _clip_text(F_, it["title"], iw - 28, ipx) if it["title"] else ""
            face = _img(it["url"], 12, 12, iw - 24, pht - 12, it["fx"], it["fy"])
            if tl:
                face += f'<div class="c7-t pk-tx" style="left:14px; top:{pht + 6:.0f}px; font-size:{ipx}px; color:{S["ink"]}">{_esc(tl)}</div>'
        else:
            ih = iw * 0.72
            tpx = _px(it["title"] or it["num"], iw - 40, ipx * 1.8, ipx)
            tl = _clip_text(F_, it["title"] or it["num"], iw - 40, tpx)
            face = (f'<div style="position:absolute; left:0; right:0; top:0; height:{14}px; background:{S["tint"]}"></div>'
                    f'<div class="c7-t pk-tx" style="left:20px; top:{36}px; font-size:{tpx:.1f}px; color:{S["ink"]}">{_esc(tl)}</div>')
            if it["sub"]:
                spx = _px(it["sub"], iw - 40, ipx, ipx * 0.8)
                face += f'<div class="c7-s pk-tx" style="left:20px; top:{36 + tpx * 1.2 + 8:.0f}px; font-size:{spx:.1f}px; color:{S["muted"]}">{_esc(_clip_text(F_, it["sub"], iw - 40, spx))}</div>'
        # rotated extents stay inside the area (clear of the header rule and of the frame edges)
        ra = math.radians(abs(rot))
        ex_ = (iw * math.cos(ra) + ih * math.sin(ra)) / 2 + 6
        ey_ = (ih * math.cos(ra) + iw * math.sin(ra)) / 2 + 6
        cx_ = max(ax0 + ex_, min(ax1 - ex_, cx_))
        cy_ = max(ay0 + ey_, min(ay1 - ey_, cy_)) if ay1 - ay0 > 2 * ey_ else (ay0 + ay1) / 2
        pieces += _card_shell(i, iw, ih, face, "pk-pc")
        PC.append([round(cx_, 1), round(cy_, 1), rot, round(iw, 1), round(ih, 1)])
        texts += [it["title"], it["sub"], it["num"]]
    # ---- the box (CSS 3D). Box space: origin at the box centre; front face at z = +bd/2.
    def face(cls, w_, h_, tr, bg, extra=""):
        return (f'<div class="pk-f {cls}" style="position:absolute; left:{-w_ / 2:.0f}px; top:{-h_ / 2:.0f}px; width:{w_:.0f}px; height:{h_:.0f}px; '
                f'transform:{tr}; background:{bg}; backface-visibility:visible">{extra}</div>')
    tape = f'<div style="position:absolute; left:{bw / 2 - 46:.0f}px; top:0; width:92px; height:100%; background:{_mix(kraft, "#ffffff", 0.18)}; opacity:.55"></div>'
    marks = ""
    if cont != "folder":
        marks = (f'<div style="position:absolute; left:{bw * 0.1:.0f}px; bottom:{bh * 0.12:.0f}px; width:{bw * 0.16:.0f}px; height:{bw * 0.09:.0f}px; border-radius:{bw * 0.05:.0f}px; background:{kraft_dd}; opacity:.55"></div>'
                 f'<div style="position:absolute; right:{bw * 0.1:.0f}px; bottom:{bh * 0.12:.0f}px; width:{bw * 0.16:.0f}px; height:{bw * 0.09:.0f}px; border-radius:{bw * 0.05:.0f}px; background:{kraft_dd}; opacity:.55"></div>')
    grain = 'repeating-linear-gradient(92deg, rgba(0,0,0,.035) 0 3px, rgba(255,255,255,.03) 3px 7px)'
    front_bg = f"{grain}, linear-gradient(to bottom, {_mix(kraft, '#ffffff', 0.06)}, {kraft} 30%, {_mix(kraft, '#000', 0.08)})"
    # label face (the right side, size bd × bh) — when the box turns −90° it faces the viewer
    lw = bd
    lpad = 46 if P else 34
    lcw = lw - 2 * lpad
    ltpx = _px(ltitle, lcw, 84, 64 if P else 40) if ltitle else 0
    lnpx = min(212 if P else 230, lcw / max(0.5, _w(lnum) * 1.02 + (_w(lunit) * 0.42 if lunit else 0))) if lnum else 0
    lspx = _px(lsub, lcw, 50 if P else 46, 44 if P else 34) if lsub else 0
    sticker_h = (ltpx * 1.2 + 14 if ltpx else 0) + (lnpx + 12 if lnpx else 0) + (lspx * 1.3 if lspx else 0) + 2 * lpad * 0.7
    yy = lpad * 0.7
    lab_in = ""
    ink = "#1a1410"
    if ltpx:
        lab_in += f'<div class="c7-t" style="left:{lpad}px; top:{yy:.0f}px; font-size:{ltpx:.1f}px; color:{ink}">{_esc(_clip_text(F_, ltitle, lcw, ltpx))}</div>'
        yy += ltpx * 1.2 + 14
    if lnpx:
        num_html = _esc(lnum) + (f'<span class="u" style="font-size:{lnpx * 0.42:.0f}px; margin-left:{lnpx * 0.08:.0f}px">{_esc(lunit)}</span>' if lunit else "")
        lab_in += f'<div class="c7-n" style="left:{lpad}px; top:{yy:.0f}px; font-size:{lnpx:.1f}px; color:{S["acc"] if _contrast(S["acc"], "#f6f1e6") >= 3 else ink}">{num_html}</div>'
        yy += lnpx + 12
    if lspx:
        lab_in += f'<div class="c7-s" style="left:{lpad}px; top:{yy:.0f}px; font-size:{lspx:.1f}px; color:#4a4038">{_esc(_clip_text(F_, lsub, lcw, lspx))}</div>'
    sticker = (f'<div class="pk-stk" style="position:absolute; left:{lpad * 0.5:.0f}px; top:{lpad * 0.6:.0f}px; width:{lw - lpad:.0f}px; height:{sticker_h:.0f}px; '
               f'background:#f6f1e6; border-radius:10px; box-shadow:0 3px 0 rgba(0,0,0,.18); transform-origin:50% 50%">{lab_in}</div>')
    side_bg = f"{grain}, linear-gradient(to bottom, {_mix(kraft, '#000', 0.04)}, {_mix(kraft, '#000', 0.14)})"
    hb, hd2 = bh / 2, bd / 2
    faces = ""
    faces += face("pk-floor", bw, bd, f"translateY({hb:.0f}px) rotateX(90deg)", kraft_dd)
    faces += face("pk-back", bw, bh, f"translateZ({-hd2:.0f}px)", f"linear-gradient(to bottom, {kraft_dd}, {kraft_d})")
    faces += face("pk-left", bd, bh, f"rotateY(-90deg) translateZ({bw / 2:.0f}px)", side_bg)
    faces += face("pk-right", bd, bh, f"rotateY(90deg) translateZ({bw / 2:.0f}px)", side_bg, sticker)
    faces += face("pk-front", bw, bh, f"translateZ({hd2:.0f}px)", front_bg, tape + marks)
    # two flaps (box / folder) hinged at the back and front top edges; the bag pinches instead
    fl = bd / 2 if cont != "folder" else bd * 0.9
    flap_bg = f"{grain}, linear-gradient(to top, {_mix(kraft, '#000', 0.06)}, {_mix(kraft, '#fff', 0.08)})"
    flaps = ""
    if cont in ("box", "folder"):
        flaps += (f'<div class="pk-fb" style="position:absolute; left:{-bw / 2:.0f}px; top:{-hb - fl:.0f}px; width:{bw:.0f}px; height:{fl:.0f}px; '
                  f'transform-origin:50% 100%; background:{flap_bg}; backface-visibility:visible"></div>')
        if cont == "box":
            flaps += (f'<div class="pk-ff" style="position:absolute; left:{-bw / 2:.0f}px; top:{-hb - fl:.0f}px; width:{bw:.0f}px; height:{fl:.0f}px; '
                      f'transform-origin:50% 100%; background:{flap_bg}; backface-visibility:visible"></div>')
    else:
        flaps += (f'<div class="pk-hd" style="position:absolute; left:{-bw * 0.18:.0f}px; top:{-hb - bh * 0.22:.0f}px; width:{bw * 0.36:.0f}px; height:{bh * 0.26:.0f}px; '
                  f'border:{max(10, bw * 0.02):.0f}px solid {kraft_dd}; border-bottom:none; border-radius:{bw * 0.2:.0f}px {bw * 0.2:.0f}px 0 0; transform:translateZ({hd2 - 4:.0f}px)"></div>')
    box = (f'<div class="pk-box" style="position:absolute; left:0; top:0; transform-style:preserve-3d">{faces}{flaps}</div>')
    shadow = (f'<div class="pk-shd" style="position:absolute; left:{bx - bw * 0.62:.0f}px; top:{btop + bh - 30:.0f}px; width:{bw * 1.24:.0f}px; height:{90}px; '
              f'border-radius:50%; background:radial-gradient(closest-side, rgba(0,0,0,{0.5 if S["dark"] else 0.32}), rgba(0,0,0,0)); filter:blur(6px)"></div>')
    scene = (f'<div class="pk-sc" style="position:absolute; inset:0; perspective:{persp}px; perspective-origin:{bx}px {oy}px; transform-style:preserve-3d">'
             f'{box}<div class="pk-items" style="position:absolute; inset:0; transform-style:preserve-3d">{pieces}</div></div>')
    LS = _land("soft")
    LH = _land("heavy")
    t_fly = _cue(X, p, t, t + min(1.0, max(0.6, d * 0.16)))
    t_fly = max(t + 0.45, min(t_fly, t + d - 3.0))
    TF = t_fly - t
    FD = 0.62                                    # one flight
    arr = [round(TF + i * 0.07 + FD, 3) for i in range(n)]
    TCL = arr[-1] + 0.12                          # flaps start closing
    TTN = TCL + 0.12 + LS * 0.8                   # the quarter turn starts
    TST = TTN + LH                                # the label stamps
    TMV = arr[-1] - 0.12                          # the box moves to the hero place while the lid closes
    C = _common_C(X, S, d)
    C.update({"N": n, "BX": bx, "BY": by, "BW": bw, "BH": bh, "BD": bd, "PC": PC, "TF": round(TF, 3), "FD": FD, "ARR": arr,
              "SX": sx, "SY": sy, "S0": s0, "TMV": round(TMV, 3), "TCL": round(TCL, 3), "TTN": round(TTN, 3), "TST": round(TST, 3), "CONT": cont, "FL": fl, "SHA": 0.38 if not S["dark"] else 0.9,
              "JIT": [round((rnd[4 * i + 3] - 0.5) * 2, 3) for i in range(n)]})
    inner = _fonts_html(texts) + shadow + scene
    p2 = {k_: v_ for k_, v_ in p.items() if k_ != "label"}     # `label` here is the box label, not the frame tag
    s = _stage(X, cid, t, d, p2, S, inner, "pk")
    js = (_cfg(C) +
          "const K=qa('.pk-pc'); const box=q('.pk-box'), fb=q('.pk-fb'), ff=q('.pk-ff'), stk=q('.pk-stk'), shd=q('.pk-shd');"
          "const draw=(T)=>{ const hb=C.BH/2, hd=C.BD/2;"
          # squash on each arrival (decaying), jolt on the stamp, slow drift after
          " let sq=0; for(const a of C.ARR){ const x=T-a; if(x>0) sq+=Math.exp(-x*10)*Math.cos(x*34)*0.03; }"
          " const tn=sp('heavy',T-C.TTN); const jol=(T>=C.TST&&T<C.TST+0.25)?Math.exp(-(T-C.TST)*18)*Math.sin((T-C.TST)*70)*7:0;"
          " const drift=2.5*Math.sin(2*Math.PI*(T-C.TST)/4)*c01((T-C.TST-0.4)/0.6); const ent=sp('heavy',T+0.2);"
          " const ry=-90*tn+drift*tn; const lft=(1-ent)*60;"
          " const mv=sp('heavy',T-C.TMV); const bx=lerp(C.SX,C.BX,mv), by=C.BY+lerp(C.SY,0,mv), bs=lerp(C.S0,1,mv);"
          " box.style.transform='translate3d('+f2(bx)+'px,'+f2(by+lft+jol)+'px,'+f2(-hd)+'px) rotateY('+f2(ry)+'deg) scale3d('+(bs*(1+sq)).toFixed(4)+','+(bs*(1-sq)).toFixed(4)+','+bs.toFixed(4)+')';"
          " const yt=by+hb-C.BH*bs;"
          " box.style.transformOrigin='0px '+f2(hb)+'px';"
          # flaps: open = back flap leaning back, front flap folded out toward the viewer; closed = flat over the opening
          " const cf=sp('soft',T-C.TCL), cb=sp('soft',T-C.TCL-0.12);"
          " if(ff){ ff.style.transform='translate3d(0,0,'+f2(hd)+'px) rotateX('+f2(lerp(-176,90,cf))+'deg)'; }"
          " if(fb){ fb.style.transform='translate3d(0,0,'+f2(-hd)+'px) rotateX('+f2(lerp(58,-90,cb))+'deg) translateZ('+(cb>0.98?1:0)+'px)'; }"
          " if(stk){ const u=c01((T-C.TST)/0.067); const s0=T<C.TST?1.12:lerp(1.12,1,u); stk.style.transform='scale('+s0.toFixed(4)+') rotate('+(T<C.TST?-2.5:lerp(-2.5,-1,u)).toFixed(2)+'deg)'; stk.style.opacity=T<C.TST-0.02?0:1; }"
          # the pieces: lying scattered, then an arc into the box (they end inside its volume, behind the front wall)
          " for(let i=0;i<C.N;i++){ const el=K[i]; const pc=C.PC[i]; const st=C.TF+i*0.07; const u=c01((T-st)/C.FD);"
          "  const e=eio(u); const ex=bx+(i-(C.N-1)/2)*C.BW*0.07, ey=yt+C.BH*bs*0.42, ez=-hd*0.9;"
          "  const mx=lerp(pc[0],ex,0.55), my=Math.min(pc[1],yt)-(C.P?160:260);"
          "  const x=(1-e)*(1-e)*pc[0]+2*(1-e)*e*mx+e*e*ex, y=(1-e)*(1-e)*pc[1]+2*(1-e)*e*my+e*e*ey;"
          "  const fl=Math.sin(2*Math.PI*(T*0.4+i*0.21))*(1-c01((T-st+0.2)/0.2));"
          "  const r=lerp(pc[2],C.JIT[i]*3,e)+fl*0.6; const s=lerp(1,0.3,e);"
          "  const lift=u>0&&u<1?Math.sin(Math.PI*u)*90:(u>=1?0:4+Math.max(0,1-T/0.5)*40);"
          "  put(el,{x:x,y:y+fl*3,w:pc[3],h:pc[4],r:r,s:s,lift:lift,tz:ez*e,z:10+i,op:T>C.TTN+0.05?0:1});"
          "  el.style.display=T>C.TTN+0.05?'none':''; }"
          " if(shd){ shd.style.transform='translate('+f2(bx-C.BX)+'px,'+f2(by-C.BY)+'px) scaleX('+(bs*(1+sq*2+0.08*tn)).toFixed(4)+')'; shd.style.opacity=(1-0.6*(lft/60)).toFixed(3); } };")
    _driver(X, s, t, d, js)
    X.sfx(t + arr[0], "paper", 0.35, at="hit")
    X.sfx(t + TCL + 0.12 + _land("soft"), "hit", 0.35, at="hit")
    X.sfx(t + TTN, "whoosh_soft", 0.28, at="hit")
    X.sfx(t + TST, "slam", 0.42, at="hit")


# ================================================================================================ condense_card
def condense_card(X, cid, t, d, p):
    """色块凝卡 Condense card: a full-frame colour field carrying the source material as a page of large type (on screen
    from frame 0; `from`, or the card's own lines) narrows, its words gathering into the card's number, and
    thins into one card — width, height and corner radius interpolate together (0.9 s, power3 in-out; the geometry
    animates, never a scale, so the radius stays true and the gradient never squashes). On the landing the card tilts
    6° toward the camera, a gloss sweeps across it and its text (logo, big number, title, sub) fades in; it then floats
    over its own floor reflection. 9:16: a vertical 960 x 1120 card (y 380-1500, up to three supporting lines, a
    foot strip where captions fall), the reflection and the light it leaves on the floor below; 16:9: the card 1080 px wide, centred."""
    F_ = "condense_card"
    P = X.portrait
    W, H = X.W, X.H
    S = _style(X, p)
    card = p.get("card")
    if isinstance(card, str):
        card = {"title": card}
    if not isinstance(card, dict) or not (card.get("title") or card.get("number")):
        A.need(F_, t, p, ["card（卡上的内容：{title, number, unit, logo, sub}，至少写 title 或 number）"])
        card = card if isinstance(card, dict) else {}
    title = str(card.get("title") or "").strip()
    num = str(card.get("number") if card.get("number") is not None else "").strip()
    unit = str(card.get("unit") or "").strip()
    logo = str(card.get("logo") or "").strip()
    sub = str(card.get("sub") or "").strip()
    if len(A.strip(title)) > 14:
        _err(F_, f"`card.title` 最多 14 个字，现在是 {len(A.strip(title))} 个")
    if len(num) > 8:
        _err(F_, f"`card.number` 最多 8 个字符：{num!r}")
    ratio = _num_param(F_, p, "ratio", 1.586, 1.2, 2.0)
    cols = p.get("colors")
    if cols is None:
        a = S["acc"]
        cols = [_mix(a, "#000000", 0.35), a, _mix(a, "#ffffff", 0.35), _mix(a, S["fg"] if not S["dark"] else "#7a5cff", 0.5)]
    if isinstance(cols, str):
        cols = [c.strip() for c in cols.split("|") if c.strip()]
    if not isinstance(cols, (list, tuple)) or not (2 <= len(cols) <= 5):
        _err(F_, "`colors` 写 2–5 个颜色，例如 [\"#0b1f4b\", \"#2f6bff\", \"#9ad0ff\"]")
    for c in cols:
        if not _hex(c):
            _err(F_, f"`colors` 里的 {c!r} 不是颜色（写 #rrggbb）")
    cols = [_mix(c, c, 0) for c in cols]
    lines_ = card.get("lines") or []
    if isinstance(lines_, str):
        lines_ = [x.strip() for x in lines_.split("|") if x.strip()]
    if not isinstance(lines_, (list, tuple)) or len(lines_) > 3:
        _err(F_, "`card.lines` 写 0–3 行支持信息（列表）")
    lines_ = [str(x).strip() for x in lines_ if str(x).strip()]
    for x in lines_:
        if len(A.strip(x)) > 20:
            _err(F_, f"`card.lines` 每行最多 20 个字：{x!r}")
    if P:
        cw = 960
        ch = 1120                       # 9:16: a full vertical card (x 60–1020, y 380–1500); `ratio` is for 16:9
        cx, cy = 540, 380 + ch / 2
    else:
        cw = 1080
        ch = cw / ratio
        cx, cy = 960, 70 + ch / 2 + 20
    mean = _mix(_mix(cols[0], cols[-1], 0.5), cols[len(cols) // 2], 0.5)
    ink = "#ffffff" if _lum(_mix(cols[0], mean, 0.4)) < 0.3 else "#111111"
    sc_ = "0,0,0" if ink == "#ffffff" else "255,255,255"
    scr = f"rgba({sc_},.46), rgba({sc_},.44) 62%, rgba({sc_},.16)"       # keeps body text at 4.5:1 over the light end of the field
    pad = 54 if P else 50
    iw = cw - 2 * pad
    lpx = 44 if P else 36
    npx = min(360 if P else 200, iw * (0.9 if P else 0.62) / max(0.5, _w(num) * 1.02 + (_w(unit) * 0.36 if unit else 0))) if num else 0
    tpx = _px(title, iw, 110 if P else 60, 58 if P else 40) if title else 0
    spx = _px(sub, iw, 52 if P else 36, 48 if P else 34) if sub else 0
    lnpx = min([_px(x, iw - 40, 52 if P else 36, 40 if P else 34) for x in lines_] or [0])
    txt = ""
    tgt = {}                            # text -> (x, y, px) inside the card: where a source line with the same words lands
    if logo:
        tgt[logo] = (pad, pad * 0.8, lpx)
        txt += f'<div class="c7-kk cc-tx" style="left:{pad}px; top:{pad * 0.8:.0f}px; font-size:{lpx}px; color:{ink}; letter-spacing:.16em">{_esc(logo)}</div>'
    chip = (f'<div class="cc-chipm cc-tx" style="position:absolute; right:{pad}px; top:{pad * 0.8:.0f}px; width:{min(cw, ch) * 0.2:.0f}px; height:{min(cw, ch) * 0.15:.0f}px; border-radius:{min(cw, ch) * 0.03:.0f}px; '
            f'background:linear-gradient(135deg, #f5e2a8, #c9a24a 55%, #f1dc9c); box-shadow:inset 0 0 0 2px rgba(0,0,0,.18)"></div>')
    if not num or not P or _num_w({"num": num, "unit": unit}, npx, npx * 0.36) < iw - cw * 0.2 - 20:
        txt += chip                     # decoration: left out when a wide number needs the room
    foot = 164 if P else 0              # 9:16: a foot strip, the ground tinted by the field (y 1336-1500): the caption and the source line stay readable on it
    if P:
        txt += (f'<div class="cc-tx" style="position:absolute; left:0; top:{ch - foot}px; width:{cw}px; height:{foot}px; '
                f'background:{_mix(S["bg"], cols[len(cols) // 2], 0.24)}"></div>')
    yb = ch - foot - (24 if P else pad * 0.8)
    if lines_:
        for x in reversed(lines_):
            yb -= lnpx * 1.42
            tgt[x] = (pad + lnpx * 0.72, yb, lnpx)
            txt += (f'<div class="c7-s cc-tx" style="left:{pad}px; top:{yb:.0f}px; font-size:{lnpx:.1f}px; color:{ink}; font-weight:700">'
                    f'<span style="display:inline-block; width:{lnpx * 0.32:.0f}px; height:{lnpx * 0.32:.0f}px; border-radius:50%; background:{ink}; opacity:.7; margin-right:{lnpx * 0.4:.0f}px; vertical-align:middle"></span>{_esc(_clip_text(F_, x, iw - 40, lnpx))}</div>')
        yb -= lnpx * 0.6
        txt += f'<div class="cc-tx" style="position:absolute; left:{pad}px; top:{yb:.0f}px; width:{iw}px; height:2px; background:{ink}; opacity:.35"></div>'
        yb -= lnpx * 0.5
    if spx:
        yb -= spx * 1.3
        tgt[sub] = (pad, yb, spx)
        txt += f'<div class="c7-s cc-tx" style="left:{pad}px; top:{yb:.0f}px; font-size:{spx:.1f}px; color:{ink}; opacity:.85">{_esc(_clip_text(F_, sub, iw, spx))}</div>'
    if tpx:
        yb -= tpx * 1.18 + 6
        tgt[title] = (pad, yb, tpx)
        box_ = (pad, yb, _w(title) * tpx, tpx * 1.14)
        txt += f'<div class="c7-t cc-tx" style="left:{pad}px; top:{yb:.0f}px; font-size:{tpx:.1f}px; color:{ink}">{_esc(_clip_text(F_, title, iw, tpx))}</div>'
    if npx:
        npx = min(npx, max(120, (yb - (pad * 0.8 + lpx + 6 if logo else pad * 0.5)) / 0.98))      # never into the logo row
        yb -= npx * 0.98 + 4
        tgt[num + unit] = (pad, yb, npx)
        box_ = (pad, yb + npx * 0.08, _num_w({"num": num, "unit": unit}, npx, npx * 0.36), npx * 0.84)
        nh = _esc(num) + (f'<span class="u" style="font-size:{npx * 0.36:.0f}px; margin-left:{npx * 0.08:.0f}px">{_esc(unit)}</span>' if unit else "")
        txt += f'<div class="c7-n cc-tx cc-nm" style="left:{pad - npx * 0.04:.0f}px; top:{yb:.0f}px; font-size:{npx:.1f}px; color:{ink}">{nh}</div>'
    # ---- the opening page: the material that is condensed, set as a justified type block on the coloured field
    src = p.get("from")
    if isinstance(src, str):
        src = [x.strip() for x in src.split("|") if x.strip()]
    if src is not None and not isinstance(src, (list, tuple)):
        _err(F_, "`from` 写成列表：1–16 个词或短句（开场铺满画面、最后收进卡片的素材）")
    src = [str(x).strip() for x in (src or []) if str(x).strip()]
    if len(src) > 16:
        _err(F_, f"`from` 最多 16 个，现在是 {len(src)} 个")
    for x in src:
        if len(A.strip(x)) > 20:
            _err(F_, f"`from` 每个最多 20 个字：{x!r}")
    if not src:
        src = list(lines_) if len(lines_) > 1 else [x for x in (title, num + unit, sub) if x] + list(lines_)
    fw, fy, fh, cap = (960, 290, 1050, 250) if P else (1700, 130, 760, 230)
    fx0 = 60 if P else 110
    GAP = 0.55                          # space between words of a row, in em

    def rows_of(r_n):
        """the words in order, cut into r_n rows of about equal width; each row is set to the full measure."""
        tot_ = sum(_w(x) + GAP for x in src)
        rows_, cur, acc_ = [], [], 0.0
        for i_, x in enumerate(src):
            cur.append(x)
            acc_ += _w(x) + GAP
            left_ = len(src) - i_ - 1
            if len(rows_) < r_n - 1 and left_ >= r_n - len(rows_) - 1 and (acc_ >= tot_ * (len(rows_) + 1) / r_n - 0.4 or left_ == r_n - len(rows_) - 1):
                rows_.append(cur)
                cur = []
        if cur:
            rows_.append(cur)
        out_ = []
        for rw_ in rows_:
            em = sum(_w(x) for x in rw_) + GAP * (len(rw_) - 1)
            out_.append((rw_, em, min(cap, fw * 0.97 / em)))
        return out_
    best = None
    for r_n in range(1, len(src) + 1):
        rs = rows_of(r_n)
        hh = sum(q[2] * 1.2 for q in rs)
        if hh > fh * 1.001:
            f_ = fh / hh
            rs = [(q[0], q[1], q[2] * f_) for q in rs]
        fill = sum(q[1] * q[2] * q[2] for q in rs)            # ink area: the arrangement that fills the page best
        if best is None or fill > best[0]:
            best = (fill, rs)
    rs = best[1]
    slack = (fh - sum(q[2] * 1.2 for q in rs)) / max(1, len(rs))
    slack = min(slack, 130)
    y_ = fy + max(0, (fh - sum(q[2] * 1.2 + slack for q in rs)) / 2)
    WD = []
    words_h = ""
    bh_ = max(1.0, sum(q[2] * 1.2 + slack for q in rs))
    kb = min(box_[2] / fw, box_[3] / bh_)
    y0b = y_
    for ri, (rw_, em, px_) in enumerate(rs):
        gap_ = (fw * 0.97 - (em - GAP * (len(rw_) - 1)) * px_) / (len(rw_) - 1) if len(rw_) > 1 else 0
        gap_ = min(gap_, px_ * 1.6)
        x_ = fx0
        for x in rw_:
            if x in tgt:
                tx, ty, tp = tgt[x]
                WD.append([round(x_, 1), round(y_, 1), round(tx, 1), round(ty, 1), round(tp / px_, 4), 1, ri])
            else:                       # the rest shrinks, still in its arrangement, into the number (or the title)
                WD.append([round(x_, 1), round(y_, 1), round(box_[0] + (x_ - fx0) * kb, 1), round(box_[1] + (y_ - y0b) * kb, 1), round(kb, 4), 0, ri])
            words_h += f'<div class="c7-t cc-w" style="left:0; top:0; transform-origin:0 0; font-size:{px_:.1f}px; line-height:1.14; color:{ink}">{_esc(x)}</div>'
            x_ += _w(x) * px_ + gap_
        y_ += px_ * 1.2 + slack
    # the page runs on, faint, to the bottom edge (never read, dropped as soon as the field narrows)
    ec = ""
    y_, k_, end_ = (1530, 0, 1890) if P else (900, 0, 1050)
    while y_ < end_:
        rw_, em, px_ = rs[k_ % len(rs)]
        px_ = min(px_, end_ - y_ if end_ - y_ > 60 else 60, 190 if P else 130)
        if y_ + px_ > end_ + 1:
            break
        ec += (f'<div class="c7-t cc-e" aria-hidden="true" data-safe="ignore" style="left:{fx0}px; top:{y_:.0f}px; width:{fw}px; display:flex; justify-content:space-between; '
               f'font-size:{px_:.1f}px; color:{ink}; opacity:.14">' + "".join(f"<span>{_esc(x)}</span>" for x in rw_) + "</div>")
        y_ += px_ * 1.25
        k_ += 1
    land = _cue(X, p, t, t + min(2.4, max(1.6, d * 0.4)))
    land = max(t + 1.4, min(land, t + d - 1.3))
    TL = land - t
    C = _common_C(X, S, d)
    C.update({"CW": cw, "CH": ch, "CX": cx, "CY": cy, "COLS": cols, "TL": round(TL, 3), "R": 28 if P else 26, "INK": ink if _contrast(S["fg"], _mix(cols[0], mean, 0.4)) < 4.5 else "", "CTX": f"{cid}c", "WD": WD,
              "PG": [fx0, round(y0b, 1), round(min(iw / fw, (ch - foot - pad * 1.6) / bh_), 4), pad, round(pad * 0.8, 1)]})
    stops = ",".join(cols)
    field = (f'<div class="cc-tl" style="position:absolute; inset:0; perspective:2200px; perspective-origin:{cx}px {cy}px">'
             f'<div class="cc-card" style="position:absolute; left:0; top:0; width:{W}px; height:{H}px; overflow:hidden; transform-origin:50% 50%">'
             f'<div class="cc-g" style="position:absolute; left:-50%; top:-50%; width:200%; height:200%; background:linear-gradient(120deg, {stops})"></div>'
             f'<div class="cc-g2" style="position:absolute; inset:-60%; mix-blend-mode:soft-light; background:radial-gradient(60% 50% at 30% 30%, rgba(255,255,255,.55), rgba(255,255,255,0))"></div>'
             f'<div class="cc-scr" style="position:absolute; inset:0; opacity:0; background:linear-gradient(100deg, {scr})"></div>'
             f'<div class="cc-s0" style="position:absolute; inset:0; background:{"rgba(0,0,0,.34)" if ink == "#ffffff" else "rgba(255,255,255,.4)"}"></div>'
             f'<div class="cc-wl" style="position:absolute; left:0; top:0; width:{W}px; height:{H}px">{ec}{words_h}</div>'
             f'<div class="cc-tw" style="position:absolute; left:0; top:0; width:{cw:.0f}px; height:{ch:.0f}px">{txt}</div>'
             f'<div class="c7-gl cc-gl"></div>'
             f'<div class="cc-rim" style="position:absolute; inset:0; border-radius:inherit; box-shadow:inset 0 0 0 1px rgba(255,255,255,.24), inset 0 1px 0 rgba(255,255,255,.75), inset 0 -3px 0 rgba(0,0,0,.18); opacity:0"></div>'
             f'</div></div>')
    refl = (f'<div class="cc-rf" data-safe="ignore" style="position:absolute; left:{cx - cw / 2:.0f}px; top:{cy + ch / 2 + 18:.0f}px; width:{cw:.0f}px; height:{ch:.0f}px; '
            f'border-radius:{C["R"]}px; background:linear-gradient(120deg, {stops}); opacity:0; filter:blur(3px); '
            f'-webkit-mask-image:linear-gradient(to top, rgba(0,0,0,.6), rgba(0,0,0,0) 70%); mask-image:linear-gradient(to top, rgba(0,0,0,.6), rgba(0,0,0,0) 70%)"></div>')     # flipped below, so the strong end is at the card
    pool = (f'<div class="cc-pool" style="position:absolute; left:{cx - cw * 0.75:.0f}px; top:{cy + ch / 2 - ch * 0.1:.0f}px; width:{cw * 1.5:.0f}px; height:{(H - cy - ch / 2) + ch * 0.4:.0f}px; '
            f'background:radial-gradient(50% 45% at 50% 10%, {cols[len(cols) // 2]}66, {cols[0]}22 55%, rgba(0,0,0,0) 80%); opacity:0; filter:blur(10px)"></div>')
    shad = (f'<div class="cc-sh" style="position:absolute; left:{cx - cw * 0.46:.0f}px; top:{cy + ch / 2 - 10:.0f}px; width:{cw * 0.92:.0f}px; height:48px; border-radius:50%; '
            f'background:radial-gradient(closest-side, rgba(0,0,0,{0.55 if S["dark"] else 0.3}), rgba(0,0,0,0)); opacity:0; filter:blur(8px)"></div>')
    inner = _fonts_html([title, num, unit, logo, sub] + lines_ + src) + pool + refl + shad + field
    s = _stage(X, cid, t, d, p, S, inner, "cc")
    js = (_cfg(C) +
          "const cd=q('.cc-card'), g=q('.cc-g'), g2=q('.cc-g2'), tw=q('.cc-tw'), gl=q('.cc-gl'), rim=q('.cc-rim'), rf=q('.cc-rf'), pool=q('.cc-pool'), sh=q('.cc-sh'), scr=q('.cc-scr'), s0=q('.cc-s0'), wl=q('.cc-wl'); const CX_=document.getElementById(C.CTX); const HD=CX_&&C.INK?Array.from(CX_.querySelectorAll('.hd, .hd b, .hd span')):[], FT_=CX_&&C.INK?Array.from(CX_.querySelectorAll('.ft, .ft div')):[]; const TX=qa('.cc-tx'), WE=qa('.cc-w'), EC=qa('.cc-e'); "
          "const draw=(T)=>{ const t0=C.TL-0.9; const u=eio((T-t0)/0.9);"
          " const w=lerp(C.W,C.CW,u), h=lerp(C.H,C.CH,u), x=lerp(C.W/2,C.CX,u), y=lerp(C.H/2,C.CY,u), r=lerp(0,C.R,u);"
          " cd.style.left=f2(x-w/2)+'px'; cd.style.top=f2(y-h/2)+'px'; cd.style.width=f2(w)+'px'; cd.style.height=f2(h)+'px'; cd.style.borderRadius=f2(r)+'px';"
          " const fl=T*0.55; g.style.transform='translate('+(8*Math.sin(fl*2.1)).toFixed(2)+'%,'+(6*Math.cos(fl*1.7)).toFixed(2)+'%) rotate('+(14*Math.sin(fl)).toFixed(2)+'deg)';"
          " g2.style.transform='translate('+(22*Math.sin(fl*1.3+1)).toFixed(2)+'%,'+(18*Math.cos(fl*0.9)).toFixed(2)+'%)';"
          " tw.style.left=f2((w-C.CW)/2)+'px'; tw.style.top=f2((h-C.CH)/2)+'px';"
          " const ox=x-w/2, oy=y-h/2; wl.style.left=f2(-ox)+'px'; wl.style.top=f2(-oy)+'px'; if(s0) s0.style.opacity=(1-u).toFixed(3); const NW=C.WD.length;"
          # the source words: lit one after another, each row drifting; then they gather into the card
          " const gz=eio((T-C.TL+0.3)/0.45); for(let i=0;i<NW;i++){ const a=C.WD[i], e=WE[i]; const g=u; const dr=(a[6]%2?-1:1)*12*Math.sin(T*0.9+a[6])*(1-g);"
          "  const k=C.PG[2], xa=C.PG[3]+(a[0]-C.PG[0])*k, ya=C.PG[4]+(a[1]-C.PG[1])*k;"      # first the page shrinks with the field and still fills the card, then it collapses into its place
          "  const X1=C.CX-C.CW/2+lerp(xa,a[2],gz), Y1=C.CY-C.CH/2+lerp(ya,a[3],gz); const sc=lerp(1,k,g)*Math.exp((Math.log(a[4])-Math.log(k))*gz);"
          "  e.style.transform='translate('+f2(lerp(a[0],X1,g)+dr)+'px,'+f2(lerp(a[1],Y1,g))+'px) scale('+sc.toFixed(4)+')';"
          "  const on=ss(-0.35,0.05,T-Math.max(0,t0)*0.85*i/NW); const out=c01((T-C.TL-(a[5]?0.22:0.04))/0.2); e.style.opacity=((0.5+0.5*Math.max(on,g))*(1-out)).toFixed(3); }"
          " for(let i=0;i<EC.length;i++){ EC[i].style.opacity=(0.14*(1-c01((T-t0)/0.3))).toFixed(3); EC[i].style.transform='translateX('+((i%2?-1:1)*12*Math.sin(T*0.9+i)).toFixed(2)+'px)'; }"
          " const inkOn=(els,on)=>{ for(const e of els){ if(on){ e.style.setProperty('color',C.INK,'important'); e.style.setProperty('border-color',C.INK,'important'); } else { e.style.removeProperty('color'); e.style.removeProperty('border-color'); } } };"
          # the page's header and source line take the field's ink while the field is behind them
          " inkOn(HD,y-h/2<(C.P?225:60)); inkOn(FT_,C.P?T<C.TL+0.05:y+h/2>C.H-50);"
          " const b=Math.sin(Math.PI*c01((T-C.TL)/0.7)); const hold=c01((T-C.TL-0.5)/0.5); const fz=Math.sin(2*Math.PI*(T-C.TL)/4.2)*hold;"
          " cd.style.transform='rotateX('+(6*b+1.5*hold).toFixed(3)+'deg) rotateY('+(-4*b-2.5*fz).toFixed(3)+'deg) translateY('+(-5*fz).toFixed(2)+'px)';"
          " gloss({_gl:gl,querySelector:()=>gl},c01((T-C.TL-0.05)/0.75));"
          " const ap=c01((T-C.TL+0.1)/0.4); rim.style.opacity=ap.toFixed(3); if(scr) scr.style.opacity=ap.toFixed(3);"
          " for(let i=0;i<TX.length;i++){ const a=c01((T-C.TL-(TX[i].classList.contains('cc-nm')?-0.08:0.02+i*0.035))/0.3); TX[i].style.opacity=a.toFixed(3); TX[i].style.transform='translateY('+((1-eo(a))*14).toFixed(2)+'px)'; }"
          " const lnd=c01((u-0.7)/0.3); if(rf){ rf.style.opacity=(0.9*lnd).toFixed(3); rf.style.transform='translateY('+(-5*fz).toFixed(2)+'px) scaleY(-1)'; }"
          " if(pool) pool.style.opacity=(0.9*lnd).toFixed(3); if(sh) sh.style.opacity=lnd.toFixed(3); };")
    _driver(X, s, t, d, js)
    X.sfx(t + TL - 0.9, "whoosh_soft", 0.3, at="hit")
    X.sfx(t + TL, "pop", 0.45, at="hit")


FX = {"fan_deal": fan_deal, "cover_flow": cover_flow, "stack_cover": stack_cover, "shuffle_deck": shuffle_deck,
      "filter_collapse": filter_collapse, "pack_up": pack_up, "condense_card": condense_card}
