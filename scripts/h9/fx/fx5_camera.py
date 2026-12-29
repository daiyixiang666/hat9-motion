"""fx5 · camera (镜头和空间): six effects where a real camera moves through real depth.

fly_through    the camera flies down a corridor of 5–12 floating cards (pictures or labels) at staggered depths, depth of
               field by distance, and arrives on the final number, which locks into focus on the cue word
stack_explode  one flat object (card / bill / phone / disc) lifts and splits into 3–7 extruded layers along its normal,
               layer thickness ∝ the true values, each layer labelled on a leader line; the camera orbits 24° meanwhile
device_spin    an unbranded phone / tablet / laptop (real extruded body, glass glare, contact shadow) turns in with the
               user's picture or clip on its screen, then the camera pushes into the screen until it fills the frame
crane_reveal   macro on one cell / word / tile, a held beat, then the camera cranes up and back to reveal all N of
               them — the first still marked — while a counter shows "1 / N" (true count, every cell drawn)
depth_split    2–4 panels standing at different depths, each subject breaking out of its frame toward the lens with
               parallax as the camera drifts; on the cue the panels re-order and the winner comes forward
scale_ladder   one continuous zoom-out through orders of magnitude: each arrangement shrinks into one unit of the
               next (1 → 10 → 100 → 10,000 …), never cutting; the true count of every level, ending on the total

16:9 and 9:16 are composed separately (see each function). CSS 3D: one perspective per scene, the camera is the inverse
transform of a world div, recomputed every frame from one GSAP proxy (seek-safe). crane_reveal and scale_ladder draw
their thousands of cells on a canvas each frame (exact counts, crisp at every zoom), tilted by CSS 3D. Colours come only
from the style tokens (--bg --fg --muted --accent --card --card-fg --line and the --k-* skin variables).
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
from h9 import fit as FT

CSS = r"""
.f5-root { position:absolute; inset:0; }
.f5-root .c5-view { position:absolute; left:0; top:0; overflow:hidden; }
.f5-root .c5-world { position:absolute; width:0; height:0; transform-style:preserve-3d; }
.f5-root .c5-n { position:absolute; left:0; top:0; transform-style:flat; }
.f5-root .c5-g { position:absolute; left:0; top:0; transform-style:preserve-3d; }
.f5-root .num { font-family:var(--f-num, var(--f-display)); font-weight:900; font-variant-numeric:tabular-nums; line-height:1; white-space:nowrap; letter-spacing:-.02em; }
.f5-root .lbl { font-family:var(--f-body); font-weight:800; line-height:1.25; }
.f5-root .dsp { font-family:var(--f-display); font-weight:900; line-height:1.15; }
.f5-root .sl { display:block; white-space:nowrap; }
.f5-root .hud { position:absolute; }
.f5-root .card5 { position:absolute; box-sizing:border-box; background:var(--card); color:var(--card-fg); border-radius:min(var(--k-r), 22px); overflow:hidden;
  box-shadow:0 30px 80px rgba(0,0,0,.35); border:var(--k-bw) solid color-mix(in srgb, var(--card-fg) 14%, transparent); }
.f5-root .card5 img { position:absolute; left:0; top:0; width:100%; object-fit:cover; display:block; }
.f5-root .card5 .cap { position:absolute; left:0; right:0; bottom:0; box-sizing:border-box; padding:0 26px; display:flex; flex-direction:column; justify-content:center; }
.f5-root .card5 .ix { font-family:var(--f-mono, var(--f-body)); font-weight:800; color:var(--mark-card); letter-spacing:.08em; }
.f5-root .c5-floor { position:absolute; left:0; top:0; transform-origin:0 0;
  background-image:repeating-linear-gradient(90deg, color-mix(in srgb, var(--fg) 22%, transparent) 0 3px, transparent 3px 240px),
                   repeating-linear-gradient(0deg, color-mix(in srgb, var(--fg) 16%, transparent) 0 3px, transparent 3px 300px); }
.f5-root .c5-veil { position:absolute; left:0; right:0; pointer-events:none; }
.f5-root svg.c5-svg { position:absolute; left:0; top:0; overflow:visible; }
.f5-root canvas.c5-cv { position:absolute; left:0; top:0; }
"""

FRAME = 1.0 / 30


def _css(X):
    X.css("fx-f5-cam", CSS)


def _err(fx, msg):
    raise SystemExit(f"{fx}：{msg}")


def _warn(msg):
    print(f"warning: {msg}", file=sys.stderr)


def _colors(X, p):
    """(palette, mark, on_mark, mark_card): the stressed colour on the page ground and on cards (accent when it reads
    ≥ 3:1 there, else the next token that does), and the text colour on the mark."""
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
    on = K._on(mark)
    return pal, mark, on, mark_card


def _body(X, p, inner, cls):
    pal, mark, on, mark_card = _colors(X, p)
    return f'<div class="f2-body f5-root {cls}" style="--mark:{mark}; --on-mark:{on}; --mark-card:{mark_card}">{inner}</div>', pal


def _fit(text, w, max_px, min_px, lines=1, lh=1.2):
    t_ = A.strip(text)
    f = FT.fit_text(t_, w, max_px * lh * lines + 1, max_px, min_px, lh=lh, max_lines=lines)
    if lines >= 2 and len(f.lines) == 1 and f.lines[0].endswith("…") and " " in t_.strip():
        # the shared fitter keeps "abc.js 名字" on one line and ellipsises it: break at the space ourselves
        a_, _, b_ = t_.strip().rpartition(" ")
        fa = FT.fit_text(a_, w, max_px * lh + 1, max_px, min_px, lh=lh, max_lines=1)
        fb = FT.fit_text(b_, w, max_px * lh + 1, max_px, min_px, lh=lh, max_lines=1)
        px = min(fa.px, fb.px)
        fa = FT.fit_text(a_, w, px * lh + 1, px, min_px, lh=lh, max_lines=1)
        fb = FT.fit_text(b_, w, px * lh + 1, px, min_px, lh=lh, max_lines=1)
        return px, [fa.lines[0], fb.lines[0]]
    return f.px, f.lines


def _lines(X, lines):
    out = ""
    for ln in lines:
        out += f'<span class="sl">{K.hl_html(X, ln)}</span>'
    return out


def _num_w(txt):
    """width in em of a figure in the heavy numeral faces (digits ≈ .62 em, separators ≈ .3 em)."""
    w = 0.0
    for ch in str(txt):
        if ch.isdigit():
            w += 0.62
        elif ch in ",.:":
            w += 0.3
        elif ch in "+-%×/":
            w += 0.62
        elif ch == " ":
            w += 0.28
        else:
            w += FT.width(ch)
    return w


def _key_time(X, p, t, d, say, frac, lo=0.6, hi=0.5):
    """the beat's key moment: `at` ("@词" or seconds into the beat) first, else when the narration says `say` inside
    the beat, else t + d·frac. Never at the very start of the beat."""
    v = p.get("at")
    k = None
    if v is not None and v != "":
        k = K.U.when(X, v, t, None)
    if k is None and say and getattr(X, "chars", None):
        k = X.spoken_at(A.strip(say), t + 0.3, t + d)
    if k is None:
        k = t + d * frac
    k = max(t + min(lo, d * 0.5), min(k, t + d - min(hi, d * 0.25)))
    return k


def _pic(X, src):
    """a project url for a picture (clips → a poster frame)."""
    M = A.load("_media")
    if FT.is_video(src):
        return M.poster(X, src)[0]
    s = str(src).lower()
    if s.endswith((".gif", ".webp", ".apng")):
        from PIL import Image
        a = FT._abs(X, src)
        with Image.open(a) as im:
            if getattr(im, "n_frames", 1) > 1:
                dst = X.out / "assets" / "img" / f"ff_{M._key(a)}.jpg"
                if not dst.exists():
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    im.seek(0)
                    im.convert("RGB").save(dst, quality=88)
                return f"assets/img/{dst.name}"
    return X.asset(src)


def _items(fx, p, key, lo, hi, what):
    """p[key] → [{text, media}] (strings, or dicts with text|label|title and media|image|video)."""
    raw = p.get(key)
    if raw is None or raw == "" or raw == []:
        return []
    if isinstance(raw, str):
        raw = [s for s in raw.split("|") if s.strip()]
    if not isinstance(raw, (list, tuple)):
        _err(fx, f"`{key}` 要写成列表（{what}）")
    out = []
    for it in raw:
        if isinstance(it, dict):
            txt = ""
            for tk in ("text", "label", "title", "name"):
                if str(it.get(tk) or "").strip():
                    txt = str(it[tk]).strip()
                    break
            med = it.get("media") or it.get("image") or it.get("video") or it.get("src")
            row = dict(it)
            row["text"] = txt
            row["media"] = med
        else:
            row = {"text": str(it).strip(), "media": None}
            s = row["text"]
            if MEDIA_RX.search(s) and ("/" in s or "." in s) and " " not in s:
                row = {"text": "", "media": s}
        if row["text"] or row["media"]:
            out.append(row)
    if len(out) > hi:
        _err(fx, f"`{key}` 最多 {hi} 项，现在 {len(out)} 项——拆成两拍")
    return out


MEDIA_RX = re.compile(r"\.(jpe?g|png|webp|gif|avif|svg|mp4|mov|webm|m4v)$", re.I)


def _parse_num(v):
    """"46,479" / 2.6 / "40.9%" / "1.2万" → (float, decimals, tail) or None. 万 / 亿 multiply."""
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        dec = 0 if float(v) == int(v) else len(repr(float(v)).split(".")[1])
        return float(v), min(dec, 3), ""
    s = str(v).strip().replace("，", ",")
    m = re.fullmatch(r"([-+]?\d[\d,]*(?:\.\d+)?)\s*(万|亿)?\s*(.{0,4})", s)
    if not m:
        return None
    num = m.group(1).replace(",", "")
    try:
        f = float(num)
    except ValueError:
        return None
    dec = len(num.split(".")[1]) if "." in num else 0
    mul = {"万": 1e4, "亿": 1e8}.get(m.group(2) or "", 1)
    return f * mul, dec, (m.group(2) or "") + (m.group(3) or "")


def _ease_io3(u):
    """power3.inOut, the same curve as GSAP's."""
    if u <= 0:
        return 0.0
    if u >= 1:
        return 1.0
    if u < 0.5:
        return 4 * u * u * u
    return 1 - ((-2 * u + 2) ** 3) / 2


# camera maths shared by the CSS 3D scenes (injected into each scene's script). World coords: x right, y down, z toward
# the viewer. The world div's transform puts the camera at the eye: translateZ(P) rotateX(pitch) rotateY(yaw)
# translate3d(-cam). rel() returns a point in camera space; depth = -z (distance in front of the lens).
CAMJS = ("const RAD=Math.PI/180;"
         "const rel=(q,c)=>{let x=q[0]-c.x,y=q[1]-c.y,z=q[2]-c.z; const a=c.yaw*RAD,b=c.pitch*RAD;"
         "let x1=x*Math.cos(a)+z*Math.sin(a), z1=-x*Math.sin(a)+z*Math.cos(a);"
         "let y2=y*Math.cos(b)-z1*Math.sin(b), z2=y*Math.sin(b)+z1*Math.cos(b); return [x1,y2,z2];};"
         "const camT=(c,P)=>'translateZ('+P+'px) rotateX('+c.pitch.toFixed(3)+'deg) rotateY('+c.yaw.toFixed(3)+'deg) translate3d('+(-c.x).toFixed(2)+'px,'+(-c.y).toFixed(2)+'px,'+(-c.z).toFixed(2)+'px)';")


# ================================================================================================ fly_through
def fly_through(X, cid, t, d, p):
    """穿梭长廊 Fly Through: the camera flies forward down a corridor of 5–12 floating cards (pictures or labels) at
    staggered depths on both sides (9:16: above and below, the lower ones bleeding off the bottom edge), every card
    blurred by its distance from the focal plane, and arrives on the final number / title, which locks into focus
    exactly on the cue word."""
    F = "fly_through"
    P_ = X.portrait
    W, H = X.W, X.H
    items = _items(F, p, "items", 5, 12, "5–12 张卡片：文字或 {text, media}")
    if len(items) < 5:
        if len(items) == 0 and p.get("skeleton") is not True:
            _err(F, "缺 `items`：5–12 张卡片（文字，或 {\"text\": 标签, \"media\": 图片}），镜头从它们中间飞过去")
        if len(items) < 5 and p.get("skeleton") is not True:
            _err(F, f"`items` 至少 5 张（现在 {len(items)} 张）——卡片太少走廊会空；少于 5 项换 dolly_layers")
    val = p.get("value")
    if val in (None, "") and not p.get("title"):
        _err(F, "缺 `value`：镜头最后停在的数字或一句标题（如 \"188\"）")
    title = str(p.get("title") or "")
    vs = str(val) if val not in (None, "") else title
    unit = str(p.get("unit") or "")
    label = str(p.get("label") or "")
    n = len(items)
    G = A.frame(X, p)
    R = X.rand

    # ---- the destination plane, laid out in screen px (it sits at depth P at the end: 1 css px = 1 screen px)
    if not P_:
        cx, cy = W / 2, (G["y0"] + G["y1"]) / 2 - 10
        tw_ = W - 360
    else:
        cx, cy = W / 2, 720.0
        tw_ = 900.0
    is_num = val not in (None, "") and _parse_num(val) is not None
    if is_num:
        vpx = min(320 if not P_ else 330, tw_ / max(0.6, _num_w(vs)))
        vl = [vs]
    else:
        vpx, vl = _fit(vs, tw_, 200 if not P_ else 150, 60, 2, lh=1.12)
    upx = 0
    ul = []
    if unit:
        upx, ul = _fit(unit, tw_, 84 if not P_ else 80, 40, 1)
    lpx = 0
    ll = []
    if label:
        lpx, ll = _fit(label, tw_, 46 if not P_ else 46, 34 if not P_ else 40, 2, lh=1.25)
    vh = vpx * (1.0 if is_num else 1.12) * len(vl)
    blk = vh + (upx * 1.25 + 14 if unit else 0) + (lpx * 1.25 * len(ll) + 18 if label else 0)
    room = (G["y1"] - G["y0"] - 40) / 1.08          # the camera keeps creeping ~6 % after it lands
    if title and val not in (None, ""):
        room -= 130
    if blk > room:
        k_ = max(0.4, (room - (blk - vh)) / vh)
        vpx *= k_
        vh *= k_
        blk = vh + (upx * 1.25 + 14 if unit else 0) + (lpx * 1.25 * len(ll) + 18 if label else 0)
    if not P_:
        cy = (G["y0"] + G["y1"]) / 2 + (40 if title and val not in (None, "") else 0)
    y = cy - blk / 2
    dest = ""
    cls_v = "num" if is_num else "dsp"
    dest += (f'<div class="d5-v {cls_v}" style="position:absolute; left:{cx - tw_ / 2:.0f}px; width:{tw_:.0f}px; top:{y:.0f}px; font-size:{vpx:.0f}px; '
             f'text-align:center; color:var(--mark); line-height:{1.0 if is_num else 1.12}">{_lines(X, vl)}</div>')
    y += vh
    if unit:
        y += 14
        dest += f'<div class="d5-u dsp" style="position:absolute; left:{cx - tw_ / 2:.0f}px; width:{tw_:.0f}px; top:{y:.0f}px; font-size:{upx:.0f}px; text-align:center; color:var(--fg)">{X.rich(ul[0])}</div>'
        y += upx * 1.25
    bar_y = y + 6
    if label:
        y += 18
        dest += f'<div class="d5-l lbl" style="position:absolute; left:{cx - tw_ / 2:.0f}px; width:{tw_:.0f}px; top:{y:.0f}px; font-size:{lpx:.0f}px; text-align:center; color:var(--muted)">{_lines(X, ll)}</div>'
    bw_ = min(tw_ * 0.5, 420)
    dest += f'<div class="d5-bar" style="position:absolute; left:{cx - bw_ / 2:.0f}px; top:{(cy - blk / 2 + vh + 2) if not unit else bar_y:.0f}px; width:{bw_:.0f}px; height:8px; background:var(--mark)"></div>'
    if title and val not in (None, ""):
        hpx, hl_ = _fit(title, tw_, 60 if not P_ else 58, 34 if not P_ else 40, 2, lh=1.2)
        hy = cy - blk / 2 - hpx * 1.2 * len(hl_) - 30
        dest = f'<div class="d5-t dsp" style="position:absolute; left:{cx - tw_ / 2:.0f}px; width:{tw_:.0f}px; top:{hy:.0f}px; font-size:{hpx:.0f}px; text-align:center; color:var(--fg)">{_lines(X, hl_)}</div>' + dest

    # ---- the corridor
    PP = 1100.0 if not P_ else 1250.0                       # perspective = focal distance
    oy = cy                                                 # horizon / optical centre (screen y of the destination)
    Dz = 760.0 if not P_ else 700.0
    zf = -(n - 1) * Dz - 0.5 * Dz                           # the destination plane: between the last two cards
    if not P_:
        cw, chh = 600.0, 400.0
    else:
        cw, chh = 700.0, 460.0
    has_media = any(it["media"] for it in items)
    cards = []
    nodes = []
    for i, it in enumerate(items):
        z = -(i + 1) * Dz
        side = 1 if i % 2 == 0 else -1
        if not P_:
            x = side * (R.uniform(600, 700)) * (1.25 if i == n - 1 else 1.0)
            yy = R.uniform(-170, 150)
            ry = -side * R.uniform(20, 30)
            rx = 0.0
        else:
            # 9:16: above / below the axis, two of every three below (they bleed off the bottom edge)
            below = (i % 3) != 1
            yy = (R.uniform(560, 680)) if below else -R.uniform(600, 680)
            x = R.uniform(-160, 160) + (90 if i % 2 else -90)
            ry = R.uniform(-8, 8)
            rx = (14 if below else -14)
        # the card's face
        med = it["media"]
        txt = it["text"]
        ix = f"{i + 1:02d}"
        if med:
            img_h = chh * (0.74 if txt else 1.0)
            cap_h = chh - img_h
            body = f'<img src="{_pic(X, med)}" alt="" style="height:{img_h:.0f}px">'
            if txt:
                fpx, fl = _fit(txt, cw - 52 - 70, 44 if not P_ else 50, 34 if not P_ else 40, 1)
                body += (f'<div class="cap" style="height:{cap_h:.0f}px; flex-direction:row; align-items:center; justify-content:flex-start; gap:18px">'
                         f'<span class="ix" style="font-size:{30 if not P_ else 34}px">{ix}</span>'
                         f'<span class="lbl" style="font-size:{fpx:.0f}px; color:var(--card-fg); white-space:nowrap">{K.hl_html(X, fl[0])}</span></div>')
        else:
            fpx, fl = _fit(txt, cw - 70, 70 if not P_ else 76, 36 if not P_ else 42, 3, lh=1.18)
            body = (f'<div class="cap" style="top:0; padding:30px 34px; justify-content:flex-start">'
                    f'<span class="ix" style="font-size:{32 if not P_ else 36}px; margin-bottom:14px">{ix}</span>'
                    f'<span class="dsp" style="font-size:{fpx:.0f}px; color:var(--card-fg)">{_lines(X, fl)}</span></div>')
        cards.append(f'<div class="c5-n fc" style="width:{cw:.0f}px; height:{chh:.0f}px"><div class="card5" style="left:0; top:0; width:{cw:.0f}px; height:{chh:.0f}px">{body}</div></div>')
        nodes.append([round(x, 1), round(yy, 1), round(z, 1), round(ry, 2), round(rx, 2), cw, chh])
    dest_node = [0, 0, round(zf, 1)]
    # floor grid under the corridor (16:9) / below the lower cards (9:16)
    fy = 470.0 if not P_ else 900.0
    flen = abs(zf) + 4 * Dz
    fw = 4200.0
    floor = (f'<div class="c5-floor" style="width:{fw:.0f}px; height:{flen:.0f}px; '
             f'transform:translate3d({-fw / 2:.0f}px,{fy:.0f}px,{PP * 0.25 - 80:.0f}px) rotateX(-90deg)"></div>')
    dest_w = (f'<div class="c5-n fd" style="width:{W}px; height:{H}px">{dest}</div>')
    world = f'<div class="c5-world" style="left:{cx:.0f}px; top:{oy:.0f}px">{floor}{"".join(cards)}{dest_w}</div>'
    view = f'<div class="c5-view" style="width:{W}px; height:{H}px; perspective:{PP:.0f}px; perspective-origin:{cx:.0f}px {oy:.0f}px">{world}</div>'
    veil = ""
    if P_:
        # 9:16: a soft band behind the caption so it reads; the corridor keeps running underneath to the bottom edge
        veil = ('<div class="c5-veil" style="top:1290px; height:260px; background:linear-gradient(180deg, color-mix(in srgb, var(--bg) 0%, transparent), '
                'color-mix(in srgb, var(--bg) 72%, transparent) 40%, color-mix(in srgb, var(--bg) 72%, transparent) 60%, color-mix(in srgb, var(--bg) 0%, transparent))"></div>')
    _css(X)
    body, pal = _body(X, p, view + veil, "ft5")
    s, k_ = A.stage(X, cid, t, d, p, body)
    sv = f"{s} .ft5"

    # ---- timing: the flight lands on the cue
    key = _key_time(X, p, t, d, vs, 0.7, lo=1.6, hi=0.6)
    t0 = t + 0.05
    z_end = zf + PP
    z0 = PP * 0.25
    t1 = key
    # passes: when the camera crosses each card's depth (inverse of the eased path), for a soft tick per card
    passes = []
    for i in range(n):
        zc = nodes[i][2]
        if not (z_end < zc < z0):
            continue
        lo_, hi_ = 0.0, 1.0
        for _ in range(40):
            mid = (lo_ + hi_) / 2
            zz = z0 + (z_end - z0) * _ease_io3(mid)
            if zz > zc:
                lo_ = mid
            else:
                hi_ = mid
        passes.append(t0 + (t1 - t0) * (lo_ + hi_) / 2)
    fwd = []
    fwd.append(f'const R=document.querySelector("{sv}"); if(!R) return; const w=R.querySelector(".c5-world"), cs=[...R.querySelectorAll(".fc")], fd=R.querySelector(".fd"); const caps=cs.map(e=>e.querySelector(".cap"));')
    fwd.append(f'const N={A.js(nodes)}, D={A.js(dest_node)}, PP={PP:.0f}, W={W}, H={H}, CX={cx:.0f}, OY={oy:.0f}, PORT={1 if P_ else 0};')
    fwd.append(CAMJS)
    fwd.append(f'const V={{u:0, s:0}}; const z0={z0:.1f}, z1={z_end:.1f};')
    fwd.append('const ease=(u)=>u<=0?0:(u>=1?1:(u<0.5?4*u*u*u:1-Math.pow(-2*u+2,3)/2));')
    fwd.append('const draw=()=>{const k=ease(V.u); const sw=Math.sin(V.s*Math.PI*2*0.55), sw2=Math.sin(V.s*Math.PI*2*0.3+1.1);'
               'const c={x:(PORT?18:46)*sw*(1-k*0.7), y:(PORT?30:14)*sw2*(1-k*0.7), z:z0+(z1-z0)*k-V.s*60*(k>=1?1:k), yaw:(PORT?1.2:2.6)*sw*(1-k*0.6), pitch:(PORT?2.2:1.0)*sw2*(1-k*0.6)};'
               'w.style.transform=camT(c,PP);'
               'const fog=PORT?7600:8200;'
               'cs.forEach((e,i)=>{const q=N[i]; const r=rel(q,c); const dep=-r[2];'
               ' e.style.transform="translate3d("+q[0]+"px,"+q[1]+"px,"+q[2]+"px) rotateY("+q[3]+"deg) rotateX("+q[4]+"deg) translate(-50%,-50%)";'
               ' let o=1; if(dep<90){o=0;} else if(dep<380){o=(dep-90)/290;} if(dep>fog*0.55){o=Math.min(o,Math.max(0,(fog-dep)/(fog*0.45)));}'
               ' let b=dep<PP?(PP-dep)*0.016:(dep-PP)*0.007; b=Math.min(b,dep<PP?20:11);'
               ' e.style.opacity=o.toFixed(3); e.style.visibility=o<0.01?"hidden":""; e.style.filter=b>0.2?"blur("+b.toFixed(2)+"px)":"none";'
               ' const tc=caps[i]; if(tc){ let ot=Math.max(0,Math.min(1,(dep-0.72*PP)/(0.2*PP)));'
               ' if(PORT&&dep>1){ const sc=PP/dep, ys=OY+r[1]*sc, xs=CX+r[0]*sc, hh=q[6]*sc*0.5, hw=q[5]*sc*0.5;'
               '  ot=Math.min(ot, Math.max(0,Math.min(1,(ys-hh-210)/60)), Math.max(0,Math.min(1,(1340-(ys+hh))/60)));'
               '  if(ys+hh>960) ot=Math.min(ot, Math.max(0,Math.min(1,(950-(xs+hw))/60))); }'
               ' if(!PORT&&dep>1){ const sc=PP/dep, ys=OY+r[1]*sc, xs=CX+r[0]*sc, hh=q[6]*sc*0.5, hw=q[5]*sc*0.55;'
               '  ot=Math.min(ot, Math.max(0,Math.min(1,(xs-hw-10)/50)), Math.max(0,Math.min(1,(W-10-(xs+hw))/50)), Math.max(0,Math.min(1,(ys-hh-10)/50)), Math.max(0,Math.min(1,(H-10-(ys+hh))/50))); } tc.style.opacity=ot.toFixed(3); tc.style.visibility=ot<0.02?"hidden":""; }});'
               'const rd=rel(D,c); const dd=-rd[2]; let bd=Math.abs(dd-PP)*0.0042; bd=Math.min(bd,12);'
               'const fg2=fog*0.72; let od=dd>fg2?0:Math.min(1,(fg2-dd)/(fg2*0.3));'
               'fd.style.transform="translate3d("+(-CX)+"px,"+(-OY)+"px,"+D[2]+"px)"; fd.style.opacity=od.toFixed(3); fd.style.filter=bd>0.2?"blur("+bd.toFixed(2)+"px)":"none";};')
    fwd.append('draw();')
    fwd.append(f'tl.fromTo(V,{{u:0}},{{u:1,duration:{t1 - t0:.3f},ease:"none",immediateRender:false,onUpdate:draw}},{t0:.3f});')
    fwd.append(f'tl.fromTo(V,{{s:0}},{{s:{d:.3f},duration:{d:.3f},ease:"none",immediateRender:false,onUpdate:draw}},{t:.3f});')
    X.tw("(()=>{" + "".join(fwd) + "})();")
    # the lock: a tiny focus hunt in scale, the bar draws under the number
    X.tw(f'tl.fromTo("{sv} .d5-v", {{scale:1}}, {{keyframes:[{{scale:1.07, duration:0.1, ease:"power2.out"}}, {{scale:1, duration:0.45, ease:"back.out(3)"}}], immediateRender:false}}, {key:.3f});')
    X.tw(f'tl.fromTo("{sv} .d5-bar", {{scaleX:0}}, {{scaleX:1, duration:0.4, ease:"expo.out", immediateRender:true}}, {key + 0.05:.3f});')
    X.sfx(t0 + 0.1, "whoosh_soft", 0.45)
    for j, pt in enumerate(passes):
        if pt < key - 0.25 and j % 2 == 0:
            X.sfx(pt, "whoosh_soft", 0.2, at="hit")
    X.sfx(key, "hit", 0.5, at="hit")


# ================================================================================================ stack_explode
OBJ_SIZE = {"card": (720, 470, 36), "bill": (760, 350, 8), "phone": (380, 760, 56), "disc": (780, 780, 0)}
OBJ_SIZE_V = {"card": (620, 410, 32), "bill": (680, 320, 8), "phone": (360, 720, 52), "disc": (740, 740, 0)}


def _relax(ys, gap, lo, hi):
    """push sorted label centres apart to ≥ gap, kept inside [lo, hi]."""
    out = list(ys)
    n = len(out)
    for _ in range(60):
        moved = False
        for i in range(1, n):
            if out[i] - out[i - 1] < gap:
                m = (out[i] + out[i - 1]) / 2
                out[i - 1] = m - gap / 2
                out[i] = m + gap / 2
                moved = True
        if out and out[0] < lo:
            sh = lo - out[0]
            out = [y + sh for y in out]
        if out and out[-1] > hi:
            sh = out[-1] - hi
            out = [y - sh for y in out]
        if not moved:
            break
    return out


def stack_explode(X, cid, t, d, p):
    """分层爆炸 Stack Explode: one flat object (a card, a bill, a phone, a disc) lifts off its floor and separates into
    3–7 extruded layers along its normal while the camera orbits 24° around it; every layer's thickness follows its
    true value, and each gets a leader line to its label and value. 9:16: the layers explode upward, the floor and
    the object's shadow run off the bottom edge."""
    F = "stack_explode"
    P_ = X.portrait
    W, H = X.W, X.H
    raw = p.get("layers")
    if raw in (None, "", []):
        if p.get("skeleton") is not True:
            _err(F, "缺 `layers`：3–7 层，从上到下写，如 [{\"label\": \"原料\", \"value\": 1.2}, …]（value 可省，写了就按真实比例定厚度）")
        raw = ["—", "—", "—"]
    if isinstance(raw, str):
        raw = [x for x in raw.split("|") if x.strip()]
    if not isinstance(raw, (list, tuple)):
        _err(F, "`layers` 要写成列表")
    layers = []
    for it in raw:
        if isinstance(it, dict):
            lab = str(it.get("label") or it.get("text") or it.get("name") or "").strip()
            v = it.get("value")
        elif isinstance(it, (list, tuple)) and it:
            lab = str(it[0]).strip()
            v = it[1] if len(it) > 1 else None
        else:
            lab, v = str(it).strip(), None
        if not lab:
            _err(F, "`layers` 里每一层都要有 `label`")
        layers.append({"label": lab, "value": v})
    if len(layers) < 3 or len(layers) > 7:
        _err(F, f"`layers` 要 3–7 层，现在 {len(layers)} 层")
    kind = p.get("object") or "card"
    if kind not in OBJ_SIZE:
        _err(F, f"`object` 只能是 card / bill / phone / disc，现在是 {kind!r}")
    unit = str(p.get("unit") or "")
    nums = []
    for L in layers:
        pv = _parse_num(L["value"]) if L["value"] not in (None, "") else None
        nums.append(pv)
    given = [x for x in nums if x is not None]
    if given and len(given) != len(layers):
        _err(F, "`layers` 的 value 要么每层都写，要么都不写（厚度按数值比例画，缺一个就画不准）")
    if given and any(x[0] < 0 for x in given):
        _err(F, "`layers` 的 value 不能是负数（厚度按数值比例画）")
    n = len(layers)
    G = A.frame(X, p)
    ow, oh, orad = (OBJ_SIZE_V if P_ else OBJ_SIZE)[kind]
    Ttot = 190.0 if not P_ else 230.0
    ZT = 400.0 if not P_ else 780.0            # how far the stack opens along its normal (thickness + gaps)
    if given and sum(x[0] for x in given) > 0:
        tot = sum(x[0] for x in given)
        thick = [max(6.0, Ttot * x[0] / tot) for x in given]
    else:
        thick = [Ttot / n] * n
    gap = max(30.0, (ZT - sum(thick)) / max(1, n - 1))
    title = str(p.get("title") or "")

    # ---- head + where the object stands
    head = ""
    hh = 0
    if not P_:
        if title:
            head, hh = A.head(X, p, G["x0"], G["y0"], G["w"] * 0.55)
        ocx, ocy = 640.0, 820.0
        lab_x, lab_w = 1180.0, 640.0
        ylo, yhi = G["y0"] + hh + 30, 880.0
    else:
        if title:
            head, hh = A.head(X, p, G["x0"], G["y0"] + 10, G["w"], max_px=76)
        ocx, ocy = 540.0, 1360.0
        lab_x, lab_w = 0.0, 440.0
        ylo, yhi = G["y0"] + 10 + hh + 20, 1350.0
    pal, mark, on_mark, mark_card = _colors(X, p)

    # ---- the layers (top first in the data; drawn bottom up). Each layer: slices every 4 px (its side wall) + the face.
    rad = f"{orad}px" if kind != "disc" else "50%"
    med = p.get("media") or p.get("image")
    Lhtml = ""
    for i in range(n - 1, -1, -1):
        th_ = thick[i]
        mixp = max(22, 92 - i * (60 // max(1, n - 1)))
        face = f"color-mix(in srgb, var(--accent) {mixp}%, var(--card))" if i > 0 else "var(--card)"
        side = f"color-mix(in srgb, {face} 58%, #000)"
        sl = ""
        ns = max(2, int(th_ / 4))
        for k in range(ns):
            z = th_ * k / ns
            sl += f'<i style="position:absolute; left:0; top:0; width:{ow}px; height:{oh}px; border-radius:{rad}; background:{side}; transform:translateZ({z:.1f}px)"></i>'
        deco = ""
        if i == 0:
            if med:
                deco = f'<img src="{_pic(X, med)}" alt="" style="position:absolute; inset:0; width:100%; height:100%; object-fit:cover; border-radius:{rad}">'
            elif kind == "phone":
                deco = (f'<div style="position:absolute; inset:14px; border-radius:{orad - 12}px; background:color-mix(in srgb, var(--card-fg) 88%, var(--accent))"></div>'
                        f'<div style="position:absolute; left:50%; top:26px; width:80px; height:18px; margin-left:-40px; border-radius:9px; background:var(--card)"></div>')
            elif kind == "bill":
                for r_ in range(6):
                    deco += f'<i style="position:absolute; left:40px; right:{40 + (r_ * 37) % 120}px; top:{60 + r_ * 36}px; height:10px; border-radius:5px; background:color-mix(in srgb, var(--card-fg) 18%, transparent)"></i>'
                deco += '<i style="position:absolute; left:40px; width:180px; top:22px; height:22px; border-radius:6px; background:var(--accent)"></i>'
            elif kind == "disc":
                deco = '<i style="position:absolute; inset:0; border-radius:50%; background:conic-gradient(var(--accent) 0 28%, color-mix(in srgb, var(--accent) 45%, var(--card)) 0 61%, color-mix(in srgb, var(--card-fg) 18%, var(--card)) 0)"></i>'
            else:
                deco = (f'<i style="position:absolute; left:44px; top:44px; width:{ow * 0.4:.0f}px; height:26px; border-radius:8px; background:var(--accent)"></i>'
                        + "".join(f'<i style="position:absolute; left:44px; width:{ow * (0.78 - 0.13 * r_):.0f}px; top:{110 + r_ * 44}px; height:14px; border-radius:7px; background:color-mix(in srgb, var(--card-fg) 18%, transparent)"></i>' for r_ in range(4)))
        else:
            deco = f'<i style="position:absolute; inset:18%; border-radius:{rad}; border:3px dashed color-mix(in srgb, var(--card-fg) 30%, transparent)"></i>'
        anc = ""
        for (ax, ay) in ((0, 0), (ow, 0), (ow, oh), (0, oh), (ow, oh / 2), (ow / 2, oh)):
            anc += f'<b class="an" style="position:absolute; left:{ax - 1:.0f}px; top:{ay - 1:.0f}px; width:2px; height:2px"></b>'
        topf = (f'<div style="position:absolute; left:0; top:0; width:{ow}px; height:{oh}px; border-radius:{rad}; background:{face}; overflow:hidden; '
                f'transform:translateZ({th_:.1f}px); box-shadow:inset 0 0 0 2px color-mix(in srgb, #fff 18%, transparent)">{deco}'
                f'<i class="gl" style="position:absolute; inset:0; background:linear-gradient(115deg, transparent 30%, rgba(255,255,255,.22) 45%, transparent 60%); background-size:300% 100%"></i></div>')
        topa = f'<div style="position:absolute; left:0; top:0; width:{ow}px; height:{oh}px; transform:translateZ({th_:.1f}px)">{anc}</div>'
        Lhtml += f'<div class="c5-g se-L L{i}" style="width:{ow}px; height:{oh}px">{sl}{topf}{topa}</div>'
    shadow = (f'<div class="se-sh" style="position:absolute; left:{-ow * 0.1:.0f}px; top:{-oh * 0.1:.0f}px; width:{ow * 1.2:.0f}px; height:{oh * 1.2:.0f}px; border-radius:{rad}; '
              f'background:rgba(0,0,0,.55); filter:blur(18px)"></div>')
    fl = 3600
    floor = (f'<div class="c5-floor" style="left:{-fl / 2 + ow / 2:.0f}px; top:{-fl / 2 + oh / 2:.0f}px; width:{fl}px; height:{fl}px; transform:translateZ(-2px); '
             f'-webkit-mask-image:radial-gradient(closest-side, #000 30%, transparent 100%); mask-image:radial-gradient(closest-side, #000 30%, transparent 100%)"></div>')
    grp = (f'<div class="c5-g se-g" style="left:{ocx - ow / 2:.0f}px; top:{ocy - oh / 2:.0f}px; width:{ow}px; height:{oh}px; transform-origin:{ow / 2:.0f}px {oh / 2:.0f}px">'
           f'{floor}{shadow}{Lhtml}</div>')
    view = f'<div class="c5-view" style="width:{W}px; height:{H}px; perspective:{2400 if not P_ else 2800}px; perspective-origin:{ocx:.0f}px {ocy - (300 if not P_ else 500):.0f}px">{grp}</div>'

    # ---- labels (2D, follow the projected layers every frame)
    labs = ""
    lab_h = []
    for i, L in enumerate(layers):
        vtxt = ""
        if nums[i] is not None:
            vtxt = str(L["value"]) + unit
        vpx = 52 if not P_ else 60
        lpx, ll = _fit(L["label"], lab_w - (FT.width(vtxt) * vpx * 0.9 + 24 if (vtxt and not P_) else 0) - (36 if P_ else 0), 40 if not P_ else 44, 36 if not P_ else 40, 1)
        if P_ and vtxt:
            vpx2, vl2 = _fit(vtxt, lab_w - 36, 60, 56, 1)
            inner = (f'<span class="num" style="display:block; font-size:{vpx2:.0f}px; color:var(--mark)">{X.rich(vl2[0])}</span>'
                     f'<span class="lbl" style="display:block; font-size:{lpx:.0f}px; color:var(--fg); white-space:nowrap; margin-top:4px">{K.hl_html(X, ll[0])}</span>')
            hgt = vpx2 * 1.05 + lpx * 1.3 + 4 + 24
        elif vtxt:
            inner = (f'<span class="num" style="font-size:{vpx}px; color:var(--mark)">{X.rich(vtxt)}</span>'
                     f'<span class="lbl" style="font-size:{lpx:.0f}px; color:var(--fg); margin-left:22px; white-space:nowrap">{K.hl_html(X, ll[0])}</span>')
            hgt = vpx * 1.1
        else:
            inner = f'<span class="lbl" style="font-size:{lpx:.0f}px; color:var(--fg); white-space:nowrap">{K.hl_html(X, ll[0])}</span>'
            hgt = lpx * 1.3 + (24 if P_ else 0)
        lab_h.append(hgt)
        if P_:
            labs += (f'<div class="hud se-lab b{i}" style="left:0; top:0; max-width:{lab_w:.0f}px; box-sizing:border-box; padding:12px 18px; display:flex; flex-direction:column; opacity:0; '
                     f'background:color-mix(in srgb, var(--bg) 86%, transparent); border-radius:min(var(--k-rs), 14px); box-shadow:0 10px 30px rgba(0,0,0,.18)">{inner}</div>')
        else:
            labs += f'<div class="hud se-lab b{i}" style="left:0; top:0; width:{lab_w:.0f}px; display:flex; align-items:baseline; opacity:0">{inner}</div>'
    svg = f'<svg class="c5-svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + "".join(
        f'<path class="se-ln l{i}" d="" fill="none" stroke="var(--fg)" stroke-width="3" opacity="0"/><circle class="se-dt d{i}" r="7" fill="var(--mark)" opacity="0"/>' for i in range(n)) + '</svg>'
    _css(X)
    body, _ = _body(X, p, view + svg + labs + head, "se5")
    s, k_ = A.stage(X, cid, t, d, p, body)
    sv = f"{s} .se5"
    if head:
        A.head_in(X, sv, t, k_)

    # ---- timing
    say = layers[-1]["label"]
    key = _key_time(X, p, t, d, say, 0.55, lo=1.5, hi=1.0)
    ex0 = max(t + 0.75, key - 1.2)
    lab_t = []
    for i in range(n):
        lab_t.append(ex0 + (key - ex0) * (0.35 + 0.65 * i / max(1, n - 1)))
    gapm = max(lab_h) + 16
    js = []
    js.append(f'const R=document.querySelector("{sv}"); if(!R) return; const g=R.querySelector(".se-g"), Ls=[...R.querySelectorAll(".se-L")].reverse(), sh=R.querySelector(".se-sh");')
    js.append(f'const labs=[...R.querySelectorAll(".se-lab")], lns=[...R.querySelectorAll(".se-ln")], dts=[...R.querySelectorAll(".se-dt")];')
    js.append(f'const TH={A.js([round(x, 1) for x in thick])}, GAP={gap:.0f}, N={n}, W={W}, LX={lab_x:.0f}, HG={A.js([round(h, 1) for h in lab_h])}, GM={gapm:.1f}, YLO={ylo:.0f}, YHI={yhi:.0f}, PORT={1 if P_ else 0};')
    js.append('const V={az:0, lift:0, e:0, br:0, lo:[]}; for(let i=0;i<N;i++) V.lo.push(0);')
    js.append('const relax=(ys,hg)=>{const o=ys.slice(); if(!o.length) return o; for(let it=0;it<60;it++){let mv=false; for(let i=1;i<o.length;i++){const need=(hg[i-1]+hg[i])/2+16; if(o[i]-o[i-1]<need){const m=(o[i]+o[i-1])/2; o[i-1]=m-need/2; o[i]=m+need/2; mv=true;}}'
              'if(o[0]-hg[0]/2<YLO){const s=YLO-(o[0]-hg[0]/2); for(let i=0;i<o.length;i++) o[i]+=s;} const L=o.length-1; if(o[L]+hg[L]/2>YHI){const s=o[L]+hg[L]/2-YHI; for(let i=0;i<o.length;i++) o[i]-=s;} if(!mv) break;} return o;};')
    js.append('const draw=()=>{g.style.transform="rotateX("+(PORT?54:57)+"deg) rotateZ("+V.az.toFixed(2)+"deg) translateZ("+V.lift.toFixed(1)+"px)";'
              'let z=0; for(let j=N-1;j>=0;j--){Ls[j].style.transform="translateZ("+z.toFixed(1)+"px)"; z+=TH[j]+GAP*V.e*(1+V.br);}'
              'sh.style.opacity=(0.85-Math.min(0.6,V.lift/160)).toFixed(3); sh.style.transform="scale("+(1+V.lift/500).toFixed(3)+")";'
              'const rr=R.getBoundingClientRect(), k=W/rr.width; const pts=[];'
              'for(let i=0;i<N;i++){const sd=(PORT&&i%2===1)?-1:1; const an=[...Ls[i].querySelectorAll(".an")]; let best=null; an.forEach(a=>{const b=a.getBoundingClientRect(); const x=(b.left+b.width/2-rr.left)*k, y=(b.top+b.height/2-rr.top)*k; if(!best||x*sd>best[0]*sd) best=[x,y];}); pts.push(best);}'
              'const ys=new Array(N); for(const sd of (PORT?[0,1]:[0])){const ids=[]; for(let i=0;i<N;i++){ if(!PORT||i%2===sd) ids.push(i);} const r=relax(ids.map(i=>pts[i][1]), ids.map(i=>HG[i])); ids.forEach((i,j)=>{ys[i]=r[j];});}'
              'for(let i=0;i<N;i++){const q=pts[i], ly=ys[i]; let lx=LX, ex=LX-26, mx=Math.max(q[0]+30, ex-70);'
              ' if(PORT){const lw=labs[i].offsetWidth; if(i%2===0){lx=Math.max(40,Math.min(960-lw,q[0]+50)); ex=lx; mx=Math.min(q[0]+24, ex);} else {lx=Math.max(40,Math.min(960-lw,q[0]-50-lw)); ex=lx+lw; mx=Math.max(q[0]-24, ex);}}'
              ' labs[i].style.transform="translate("+lx.toFixed(1)+"px,"+(ly-HG[i]/2).toFixed(1)+"px)";'
              ' lns[i].setAttribute("d","M"+q[0].toFixed(1)+" "+q[1].toFixed(1)+" L"+mx.toFixed(1)+" "+ly.toFixed(1)+" L"+ex.toFixed(1)+" "+ly.toFixed(1));'
              ' dts[i].setAttribute("cx",q[0].toFixed(1)); dts[i].setAttribute("cy",q[1].toFixed(1)); const o=V.lo[i]; lns[i].setAttribute("opacity",o.toFixed(3)); dts[i].setAttribute("opacity",o.toFixed(3)); labs[i].style.opacity=o.toFixed(3);}};')
    js.append('draw();')
    js.append(f'tl.fromTo(V,{{az:-50}},{{az:-26,duration:{d:.3f},ease:"sine.inOut",immediateRender:false,onUpdate:draw}},{t:.3f});')
    js.append(f'tl.fromTo(V,{{lift:0}},{{lift:{40 if not P_ else 60},duration:{max(0.4, ex0 - t - 0.2):.3f},ease:"power2.out",immediateRender:false,onUpdate:draw}},{t + 0.2:.3f});')
    js.append(f'tl.fromTo(V,{{e:0}},{{e:1,duration:{key - ex0:.3f},ease:"expo.inOut",immediateRender:false,onUpdate:draw}},{ex0:.3f});')
    js.append(f'tl.fromTo(V,{{br:0}},{{br:0.12,duration:{max(0.3, t + d - key):.3f},ease:"sine.inOut",immediateRender:false,onUpdate:draw}},{key:.3f});')
    for i in range(n):
        js.append(f'tl.fromTo(V.lo,{{{i}:0}},{{{i}:1,duration:0.3,ease:"power2.out",immediateRender:false,onUpdate:draw}},{lab_t[i]:.3f});')
    X.tw("(()=>{" + "".join(js) + "})();")
    X.tw(f'tl.fromTo("{sv} .se-g .gl", {{backgroundPosition:"100% 0"}}, {{backgroundPosition:"-100% 0", duration:{d:.2f}, ease:"none", immediateRender:false}}, {t:.3f});')
    X.tw(f'tl.fromTo("{sv} .c5-view", {{y:140, opacity:0}}, {{y:0, opacity:1, duration:0.6, ease:"expo.out", immediateRender:true}}, {t:.3f});')
    X.sfx(t + 0.2, "whoosh_soft", 0.35)
    for i in range(n):
        X.sfx(lab_t[i], "pop", 0.25, at="hit")
    X.sfx(key, "hit", 0.4, at="hit")


# ================================================================================================ device_spin
# body (w, h), screen inset, corner radius, thickness — at rest (scale 1); 16:9 / 9:16
DEV = {
    ("phone", False): (380, 780, 18, 60, 18), ("phone", True): (540, 1110, 22, 80, 24),
    ("tablet", False): (820, 580, 26, 40, 14), ("tablet", True): (740, 1010, 30, 46, 16),
    ("laptop", False): (1000, 640, 26, 26, 12), ("laptop", True): (960, 620, 24, 24, 12),
}


def device_spin(X, cid, t, d, p):
    """设备入镜 Device Spin: an unbranded phone / tablet / laptop — a real extruded body, glass glare that slides as it
    turns, a contact shadow — rotates in from an angle with the user's picture or clip playing on its screen, then the
    camera pushes into the screen until the screen content fills the frame (the next beat can carry on inside it)."""
    F = "device_spin"
    P_ = X.portrait
    W, H = X.W, X.H
    dev = p.get("device") or "phone"
    if dev not in ("phone", "tablet", "laptop"):
        _err(F, f"`device` 只能是 phone / tablet / laptop，现在是 {dev!r}")
    src = p.get("media") or p.get("video") or p.get("image")
    if isinstance(src, (list, tuple)):
        src = src[0] if src else None
    if isinstance(src, dict):
        src = src.get("src") or src.get("video") or src.get("image")
    if not src:
        _err(F, "缺 `media`：屏幕里放的真实截图或录屏（图片或视频路径）")
    is_vid = FT.is_video(src)
    focus = p.get("focus")
    title = str(p.get("title") or "")
    bw, bh, ins, rad, thk = DEV[(dev, P_)]
    sw, sh = bw - 2 * ins, bh - 2 * ins
    if dev == "laptop":
        sh = bh - ins - 40                          # a deeper chin under the screen
    # the picture on the screen: normally the whole screen. In 9:16 a phone's screen is taller than the frame, so a
    # vertical poster that covers the screen loses its left and right text; there the picture keeps its own shape
    # (or 9:16 when it is wider) and the bare strips hold the status bar and the home bar, as when a phone plays a video.
    mw, mh = float(sw), float(sh)
    if P_ and dev != "laptop":
        ar_m = FT.aspect(X, src)
        ar_f = W / H
        if dev == "phone":
            ar_box = max(min(ar_m, ar_f), sw / sh)
        elif ar_m <= ar_f * 1.02:
            ar_box = ar_m
        else:
            ar_box = sw / sh
        if ar_box >= sw / sh:
            mh = sw / ar_box
        else:
            mw = sh * ar_box
    mx_ = (sw - mw) / 2
    my_ = (sh - mh) * 0.56                          # the strip above (notch) a little taller than the one below
    scx, scy = ins + mx_ + mw / 2, ins + my_ + mh / 2
    G = A.frame(X, p)
    head = ""
    hh = 0
    # the rest position of the screen centre (offset from the frame centre)
    if not P_:
        if title:
            head, hh = A.head(X, p, G["x0"], G["y0"], 620 if dev == "phone" else G["w"])
        if dev == "phone":
            rx_, ry_ = (300.0 if title else 0.0), (G["y0"] + G["y1"]) / 2 - H / 2 + 20
        elif dev == "laptop":
            rx_, ry_ = 0.0, -60.0 + hh * 0.5
        else:
            rx_, ry_ = 0.0, 0.0 + hh * 0.4
    else:
        if title:
            head, hh = A.head(X, p, G["x0"], G["y0"], G["w"])
        if dev == "laptop":
            rx_, ry_ = 0.0, 800 - H / 2 + hh * 0.5
        elif dev == "tablet":
            rx_, ry_ = 0.0, 980 - H / 2 + hh * 0.4
        else:
            rx_, ry_ = 0.0, 1010 - H / 2 + hh * 0.3
    PP = 1500.0 if not P_ else 1700.0
    cover = max(W / mw, H / mh) * (1.004 if P_ and dev != "laptop" else 1.02)
    z_end = PP * (1 - 1 / cover)
    M = A.load("_media")
    if is_vid:
        scr_media = f'<div class="dv-m" style="position:absolute; inset:0">{M.vtile(X, src, t, d, focus)}</div>'
        flat_media = f'<div class="dv-m" style="position:absolute; inset:0">{M.vtile(X, src, t, d, focus)}</div>'
    else:
        url = X.asset(src)
        pos = FT.focus_css(focus)
        scr_media = f'<img src="{url}" alt="" style="position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:{pos}">'
        flat_media = f'<img class="dv-fi" src="{url}" alt="" style="position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:{pos}">'
    if mw < sw - 0.5 or mh < sh - 0.5:
        bar_w = sw * 0.34
        home = (f'<i style="position:absolute; left:{(sw - bar_w) / 2:.0f}px; bottom:{max(8.0, (sh - mh - my_) / 2 - 3):.0f}px; width:{bar_w:.0f}px; height:6px; '
                f'border-radius:3px; background:rgba(255,255,255,.55)"></i>') if mh < sh - 40 else ""
        scr_media = f'<div class="dv-box" style="position:absolute; left:{mx_:.1f}px; top:{my_:.1f}px; width:{mw:.1f}px; height:{mh:.1f}px; overflow:hidden">{scr_media}</div>{home}'
    rim = "color-mix(in srgb, var(--card-fg) 30%, #0d0e10)"
    side = "color-mix(in srgb, var(--card-fg) 18%, #050506)"
    slices = ""
    ns = max(3, int(thk / 3))
    for k in range(ns):
        z = -thk * (k + 1) / ns
        slices += f'<i style="position:absolute; left:0; top:0; width:{bw}px; height:{bh}px; border-radius:{rad}px; background:{side}; transform:translateZ({z:.1f}px)"></i>'
    back = f'<i style="position:absolute; left:0; top:0; width:{bw}px; height:{bh}px; border-radius:{rad}px; background:{rim}; transform:translateZ({-thk:.1f}px) rotateY(180deg)"></i>'
    notch = ""
    if dev == "phone":
        notch = f'<i style="position:absolute; left:{bw / 2 - 46:.0f}px; top:{ins + 16:.0f}px; width:92px; height:26px; border-radius:13px; background:#050506"></i>'
    elif dev == "laptop":
        notch = f'<i style="position:absolute; left:{bw / 2 - 5:.0f}px; top:{ins / 2 - 5:.0f}px; width:10px; height:10px; border-radius:5px; background:#2a2b2e"></i>'
    else:
        notch = f'<i style="position:absolute; left:{bw / 2 - 6:.0f}px; top:{ins / 2 - 6:.0f}px; width:12px; height:12px; border-radius:6px; background:#2a2b2e"></i>'
    srad = max(4, rad - ins + 4)
    screen = (f'<div class="dv-scr" style="position:absolute; left:{ins}px; top:{ins}px; width:{sw}px; height:{sh}px; border-radius:{srad}px; overflow:hidden; background:#000">'
              f'{scr_media}<i class="dv-gl" style="position:absolute; inset:0; background:linear-gradient(112deg, transparent 32%, rgba(255,255,255,.26) 44%, rgba(255,255,255,.06) 52%, transparent 62%); background-size:320% 100%"></i></div>')
    face = (f'<div style="position:absolute; left:0; top:0; width:{bw}px; height:{bh}px; border-radius:{rad}px; background:#0b0b0d; '
            f'box-shadow:inset 0 0 0 3px {rim}, inset 0 0 0 5px rgba(255,255,255,.08)">{screen}{notch}</div>')
    deck = ""
    if dev == "laptop":
        dh = bh * 0.68
        keys = ("repeating-linear-gradient(90deg, transparent 0 6px, rgba(0,0,0,.55) 6px 9px), repeating-linear-gradient(0deg, transparent 0 6px, rgba(0,0,0,.55) 6px 9px)")
        deck = (f'<div style="position:absolute; left:{-bw * 0.03:.0f}px; top:{bh:.0f}px; width:{bw * 1.06:.0f}px; height:{dh:.0f}px; transform-origin:50% 0; transform:rotateX(90deg); '
                f'border-radius:0 0 {rad}px {rad}px; background:linear-gradient(180deg, color-mix(in srgb, var(--card-fg) 26%, #1a1b1e), color-mix(in srgb, var(--card-fg) 14%, #0e0f11)); '
                f'box-shadow:0 0 0 3px {rim} inset">'
                f'<i style="position:absolute; left:9%; right:9%; top:9%; height:46%; border-radius:8px; background:#141517; background-image:{keys}; background-size:{bw * 0.82 / 15:.1f}px {dh * 0.46 / 5:.1f}px"></i>'
                f'<i style="position:absolute; left:34%; right:34%; top:62%; height:28%; border-radius:10px; background:rgba(255,255,255,.06); box-shadow:inset 0 0 0 2px rgba(255,255,255,.08)"></i></div>')
    shadow_y = bh + (bh * 0.68 if dev == "laptop" else 0)
    shadow = (f'<i class="dv-sh" style="position:absolute; left:{bw * 0.05:.0f}px; top:{bh - 70:.0f}px; width:{bw * 0.9:.0f}px; height:140px; border-radius:50%; '
              f'background:radial-gradient(closest-side, rgba(0,0,0,.6), transparent); transform-origin:50% 50%; transform:translateZ({-thk - 2:.0f}px) translateY({70 + (dev != "laptop") * 2:.0f}px) rotateX(90deg)"></i>')
    if dev == "laptop":
        shadow = (f'<i class="dv-sh" style="position:absolute; left:{-bw * 0.08:.0f}px; top:{bh - 100:.0f}px; width:{bw * 1.16:.0f}px; height:{bh * 0.68 + 200:.0f}px; border-radius:40%; '
                  f'background:radial-gradient(closest-side, rgba(0,0,0,.55), transparent); transform-origin:50% 100px; transform:translateY(100px) rotateX(90deg) translateZ(-3px)"></i>')
    body_ = (f'<div class="c5-g dv-b" style="left:{-scx:.0f}px; top:{-scy:.0f}px; width:{bw}px; height:{bh}px; transform-origin:{scx:.0f}px {scy:.0f}px">'
             f'{shadow}{back}{slices}{face}{deck}</div>')
    grp = f'<div class="c5-g dv-g" style="left:{W / 2:.0f}px; top:{H / 2:.0f}px; width:0; height:0">{body_}</div>'
    floor = ('<div class="dv-floor" style="position:absolute; left:0; right:0; bottom:0; height:46%; '
             'background:radial-gradient(60% 70% at 50% 0%, color-mix(in srgb, var(--accent) 16%, transparent), transparent 70%), linear-gradient(180deg, transparent, color-mix(in srgb, var(--fg) 7%, var(--bg)))"></div>')
    view = f'<div class="c5-view" style="width:{W}px; height:{H}px; perspective:{PP:.0f}px; perspective-origin:{W / 2:.0f}px {H / 2:.0f}px">{grp}</div>'
    fw_, fh_ = mw * cover, mh * cover
    flat = (f'<div class="dv-flat" style="position:absolute; left:0; top:0; width:{W}px; height:{H}px; overflow:hidden; opacity:0">'
            f'<div style="position:absolute; left:{(W - fw_) / 2:.1f}px; top:{(H - fh_) / 2:.1f}px; width:{fw_:.1f}px; height:{fh_:.1f}px">{flat_media}</div></div>')
    _css(X)
    body, _ = _body(X, p, floor + view + head + flat, "dv5")
    s, k_ = A.stage(X, cid, t, d, p, body)
    sv = f"{s} .dv5"
    if head:
        A.head_in(X, sv, t, k_)
    key = _key_time(X, p, t, d, title, 0.74, lo=2.2, hi=0.5)
    push0 = max(t + 1.5, key - 1.15)
    side_ = -1 if rx_ > 0 else 1
    a0 = (-58 if dev == "phone" else -48) * side_
    a1 = (-16 if dev == "phone" else -12) * side_
    a2 = (-9 if dev == "phone" else -6) * side_
    tilt0 = 16 if dev != "laptop" else 30
    tilt1 = 5 if dev != "laptop" else 16
    js = []
    js.append(f'const R=document.querySelector("{sv}"); if(!R) return; const g=R.querySelector(".dv-g"), gl=R.querySelector(".dv-gl"), scr=R.querySelector(".dv-scr"), sh=R.querySelector(".dv-sh");')
    js.append(f'const V={{a:{a0}, tx:{tilt0}, x:{rx_ + 120 * side_:.1f}, y:{ry_ + 260:.1f}, z:-700, p:0, sr:{srad}}};')
    js.append(f'const RX={rx_:.1f}, RY={ry_:.1f}, ZE={z_end:.1f};')
    js.append('const draw=()=>{const q=V.p; const x=V.x*(1-q), y=V.y*(1-q), a=V.a*(1-q), tx=V.tx*(1-q), z=V.z*(1-q)+ZE*q;'
              'g.style.transform="translate3d("+x.toFixed(1)+"px,"+y.toFixed(1)+"px,"+z.toFixed(1)+"px) rotateY("+a.toFixed(2)+"deg) rotateX("+(-tx).toFixed(2)+"deg)";'
              'gl.style.backgroundPosition=(50+a*2.2).toFixed(1)+"% 0"; scr.style.borderRadius=(V.sr*(1-q)).toFixed(1)+"px"; sh.style.opacity=(1-Math.min(1,q*2.5)).toFixed(3);};')
    js.append('draw();')
    js.append(f'tl.fromTo(V,{{a:{a0}, tx:{tilt0}, x:{rx_ + 120 * side_:.1f}, y:{ry_ + 260:.1f}, z:-700}},{{a:{a1}, tx:{tilt1}, x:{rx_:.1f}, y:{ry_:.1f}, z:0, duration:1.3, ease:"expo.out", immediateRender:false, onUpdate:draw}},{t + 0.05:.3f});')
    js.append(f'tl.fromTo(V,{{a:{a1}, tx:{tilt1}, z:0}},{{a:{a2}, tx:{tilt1 * 0.6:.1f}, z:60, duration:{max(0.3, push0 - t - 1.35):.3f}, ease:"sine.inOut", immediateRender:false, onUpdate:draw}},{t + 1.35:.3f});')
    js.append(f'tl.fromTo(V,{{p:0}},{{p:1, duration:{key - push0:.3f}, ease:"power3.inOut", immediateRender:false, onUpdate:draw}},{push0:.3f});')
    X.tw("(()=>{" + "".join(js) + "})();")
    X.tw(f'tl.fromTo("{sv} .dv-flat", {{opacity:0}}, {{opacity:1, duration:0.1, ease:"none", immediateRender:false}}, {key - 0.1:.3f});')
    X.tw(f'tl.set("{sv} .c5-view", {{visibility:"hidden"}}, {key + 0.02:.3f});')
    if t + d - key > 0.4:
        push = 1.03 if P_ and dev != "laptop" else 1.06                 # 9:16: text on the poster's margin stays inside the frame
        X.tw(f'tl.fromTo("{sv} .dv-flat", {{scale:1}}, {{scale:{push}, transformOrigin:"50% 50%", duration:{t + d - key:.3f}, ease:"sine.out", immediateRender:false}}, {key:.3f});')
    X.sfx(t + 0.05, "whoosh_soft", 0.4)
    X.sfx(push0 + (key - push0) * 0.5, "whoosh_soft", 0.45, at="hit")
    X.sfx(key, "hit", 0.3, at="hit")


# ================================================================================================ crane_reveal
CRANE_JS = r"""(()=>{
const R=document.querySelector("__S__"); if(!R) return; const C=__CFG__;
const cv=R.querySelector("canvas.c5-cv"), wrap=R.querySelector(".cr-wrap"), cnt=R.querySelector(".cr-n");
const ctx=cv.getContext("2d"); const imgs=[...R.querySelectorAll(".cr-pre img")];
const css=getComputedStyle(R.querySelector(".cr5")); const tok=(k,d)=>{const v=css.getPropertyValue(k).trim(); return v||d;};
let COL=null; const cols=()=>{ if(COL) return COL; COL={bg:tok("--bg","#111"), fg:tok("--fg","#eee"), card:tok("--card","#fff"), cfg:tok("--card-fg","#111"), mark:tok("--mark","#e33"), on:tok("--on-mark","#fff"), font:tok("--f-display","sans-serif")}; return COL; };
const V={f:0, h:0, post:0};
const ease=(u)=>u<=0?0:(u>=1?1:(u<0.5?2*u*u:1-Math.pow(-2*u+2,2)/2));
const fmt=(n)=>Math.round(n).toLocaleString("en-US");
const rr=(x,y,w,h,r)=>{r=Math.min(r,w/2,h/2); ctx.beginPath(); ctx.moveTo(x+r,y); ctx.arcTo(x+w,y,x+w,y+h,r); ctx.arcTo(x+w,y+h,x,y+h,r); ctx.arcTo(x,y+h,x,y,r); ctx.arcTo(x,y,x+w,y,r); ctx.closePath();};
const draw=()=>{ const K=cols(); const e=ease(V.f);
  const ls=Math.log(C.s0)*(1-e)+Math.log(C.s1)*e; const s=Math.exp(ls)*(1-0.06*V.h)*(1-0.08*V.post);
  const fr=Math.min(1, e*C.s1/s);
  const camx=C.px-(C.px-C.bx)*fr, camy=C.py-(C.py-C.by)*fr;
  const tilt=C.t0+(C.t1-C.t0)*e+3*V.h+4*V.post;
  wrap.style.transform="rotateX("+tilt.toFixed(2)+"deg) rotateZ("+(C.rz*(1-e)+C.rz2*e).toFixed(2)+"deg)";
  const Wc=cv.width, Hc=cv.height, ox=Wc/2, oy=Hc/2;
  ctx.setTransform(1,0,0,1,0,0); ctx.clearRect(0,0,Wc,Hc);
  const X0=(wx)=>ox+(wx-camx)*s, Y0=(wy)=>oy+(wy-camy)*s;
  const cw=C.cw*s, ch=C.ch*s, gx=C.gap*s;
  // visible index window
  const c0=Math.max(0,Math.floor((camx-ox/s)/C.cw)), c1=Math.min(C.cols-1,Math.ceil((camx+ox/s)/C.cw));
  const r0=Math.max(0,Math.floor((camy-oy/s)/C.ch)), r1=Math.min(C.rows-1,Math.ceil((camy+oy/s)/C.ch));
  // the board plate
  ctx.globalAlpha=1; ctx.fillStyle=K.fg; ctx.globalAlpha=0.06; rr(X0(-C.cw*0.5),Y0(-C.ch*0.5),(C.cols+1)*cw,(C.rows+1)*ch,Math.max(4,C.cw*0.5*s)); ctx.fill();
  ctx.globalAlpha=1;
  const full=C.N%C.cols===0?C.rows:C.rows-1, lastn=C.N-full*C.cols;
  if(cw<7){
    ctx.fillStyle=K.fg; ctx.globalAlpha=C.kind==="wall"?0.3:0.22;
    ctx.fillRect(X0(0),Y0(0),C.cols*cw,full*ch); if(lastn>0) ctx.fillRect(X0(0),Y0(full*C.ch),lastn*cw,ch);
    if(gx>=0.6){ ctx.globalAlpha=1; ctx.fillStyle=K.bg; for(let c=c0;c<=c1+1;c++){ ctx.fillRect(X0(c*C.cw)-gx/2,Y0(0),gx,C.rows*ch);} for(let r=r0;r<=r1+1;r++){ ctx.fillRect(X0(0),Y0(r*C.ch)-gx/2,C.cols*cw,gx);} }
  } else {
    for(let r=r0;r<=r1;r++){ for(let c=c0;c<=c1;c++){ const i=r*C.cols+c; if(i>=C.N) break; const x=X0(c*C.cw)+gx/2, y=Y0(r*C.ch)+gx/2, w=cw-gx, h=ch-gx;
      if(C.kind==="wall"){ const im=imgs.length?imgs[i%imgs.length]:null;
        if(im&&im.complete&&im.naturalWidth&&w>10){ const ar=im.naturalWidth/im.naturalHeight, tr=w/h; let sw=im.naturalWidth, sh=im.naturalHeight, sx=0, sy=0; if(ar>tr){sw=sh*tr; sx=(im.naturalWidth-sw)/2;} else {sh=sw/tr; sy=(im.naturalHeight-sh)/2;}
          ctx.globalAlpha=0.92; ctx.drawImage(im,sx,sy,sw,sh,x,y,w,h); ctx.globalAlpha=1; }
        else { ctx.fillStyle=K.fg; ctx.globalAlpha=0.16+0.1*((i*7)%3); ctx.fillRect(x,y,w,h); ctx.globalAlpha=1; } }
      else { ctx.fillStyle=K.fg; ctx.globalAlpha=0.12; if(w>18){ rr(x,y,w,h,Math.min(10,w*0.08)); ctx.fill(); } else ctx.fillRect(x,y,w,h);
        if(w>34){ ctx.fillStyle=K.fg; ctx.globalAlpha=0.3; const k=(i*37)%5; const bw=C.kind==="page"?w*(0.45+0.1*k):w*(0.3+0.08*k); ctx.fillRect(x+w*0.12,y+h*0.42,Math.min(bw,w*0.76),Math.max(1,h*0.16)); }
        ctx.globalAlpha=1; } } }
  }
  // the first one, still marked
  const hx=X0(C.pc*C.cw)+gx/2, hy=Y0(C.pr*C.ch)+gx/2, hw=cw-gx, hh=ch-gx;
  ctx.globalAlpha=1; ctx.fillStyle=K.mark;
  if(hw>18){ rr(hx,hy,hw,hh,Math.min(14,hw*0.08)); ctx.fill(); } else { ctx.fillRect(hx,hy,Math.max(hw,2),Math.max(hh,2)); }
  if(C.label&&hh>34){ const fs=Math.min(hh*0.5,hw*0.8/Math.max(1,C.lw)); ctx.fillStyle=K.on; ctx.font="900 "+fs.toFixed(1)+"px "+K.font; ctx.textAlign="center"; ctx.textBaseline="middle"; ctx.fillText(C.label,hx+hw/2,hy+hh/2+fs*0.04); }
  const rad=Math.max(hw*0.75, 26); ctx.strokeStyle=K.mark; ctx.lineWidth=Math.max(4, Math.min(10,hw*0.04)); ctx.globalAlpha=Math.min(1,Math.max(0,(60-hw)/40));
  ctx.beginPath(); ctx.arc(hx+hw/2,hy+hh/2,rad,0,Math.PI*2); ctx.stroke(); ctx.globalAlpha=1;if(V.post>0){ for(let j=0;j<2;j++){ const ph=(V.post*C.pulses+j*0.5)%1; ctx.globalAlpha=(1-ph)*Math.min(1,Math.max(0,(60-hw)/40)); ctx.lineWidth=3; ctx.beginPath(); ctx.arc(hx+hw/2,hy+hh/2,rad+ph*70,0,Math.PI*2); ctx.stroke(); } ctx.globalAlpha=1; }
  // how many are in view (true count of the cells inside the frame), N at the end
  const vx0=camx-C.vw/2/s, vx1=camx+C.vw/2/s, vy0=camy-C.vh/2/s, vy1=camy+C.vh/2/s;
  let n; if(V.f>=0.999){ n=C.N; } else { const a0=Math.max(0,Math.floor(vx0/C.cw)), a1=Math.min(C.cols,Math.ceil(vx1/C.cw)), b0=Math.max(0,Math.floor(vy0/C.ch)), b1=Math.min(C.rows,Math.ceil(vy1/C.ch));
    n=0; for(let r=b0;r<b1;r++){ const rowN=Math.min(C.cols, Math.max(0, C.N-r*C.cols)); n+=Math.max(0, Math.min(a1,rowN)-Math.min(a0,rowN)); } n=Math.max(1,Math.min(C.N,n)); }
  cnt.textContent=fmt(n);
  if(C.call){ const an=R.querySelector(".cr-an"), cb=R.querySelector(".cr-call"), ln=R.querySelector(".cr-ln");
    an.style.left=(hx+hw/2-1).toFixed(1)+"px"; an.style.top=(hy+hh/2-1).toFixed(1)+"px";
    const rr=R.getBoundingClientRect(), kk=C.vw/rr.width, b=an.getBoundingClientRect(); const ax=(b.left+1-rr.left)*kk, ay=(b.top+1-rr.top)*kk;
    const bw=cb.offsetWidth, bh=cb.offsetHeight; const up=ay-bh-150>C.ctop; let bx=ax+70, by=up?ay-bh-110:ay+110; if(bx+bw>C.vw-60) bx=ax-70-bw; bx=Math.max(60,bx);
    cb.style.transform="translate("+bx.toFixed(1)+"px,"+by.toFixed(1)+"px)"; const ex=bx<ax?bx+bw:bx, ey=by+bh/2;
    ln.setAttribute("d","M"+ax.toFixed(1)+" "+ay.toFixed(1)+" L"+ex.toFixed(1)+" "+ey.toFixed(1));
    const co=Math.max(0,Math.min(1,(0.45-V.f)<0?(V.f-0.45)/0.3:0)); cb.style.opacity=co.toFixed(3); ln.setAttribute("opacity",co.toFixed(3)); }
};
draw();
tl.fromTo(V,{h:0},{h:1,duration:__HD__,ease:"sine.inOut",immediateRender:false,onUpdate:draw},__T__);
tl.fromTo(V,{f:0},{f:1,duration:__CD__,ease:"none",immediateRender:false,onUpdate:draw},__C0__);
tl.fromTo(V,{post:0},{post:1,duration:__PD__,ease:"sine.out",immediateRender:false,onUpdate:draw},__KEY__);
})();"""


def crane_reveal(X, cid, t, d, p):
    """升镜揭示 Crane Reveal: starts macro on one detail — a cell of a table, a word of a page, a tile of a wall — holds
    a beat, then the camera cranes up and back to reveal all N of them with that first one still marked; a counter
    runs "1 / (cells in view)" and lands on "1 / N" exactly as the whole board comes into view. Every one of the N
    cells is drawn (canvas, crisp at every zoom); the board tilts away as the camera rises."""
    F = "crane_reveal"
    P_ = X.portrait
    W, H = X.W, X.H
    pv = _parse_num(p.get("count"))
    if pv is None:
        _err(F, "缺 `count`：一共有多少个（整数，如 2400）——画面会真的画出这么多格")
    N = int(round(pv[0]))
    if N < 2 or N > 2_000_000:
        _err(F, f"`count` 要在 2 到 2,000,000 之间，现在是 {N}")
    kind = p.get("kind") or "table"
    if kind not in ("table", "page", "wall"):
        _err(F, f"`kind` 只能是 table（表格的格子）/ page（文档里的字）/ wall（墙上的图块），现在是 {kind!r}")
    label = str(p.get("label") or "")
    unit = str(p.get("unit") or "")
    title = str(p.get("title") or "")
    cell_ar = {"table": 2.4, "page": 1.0, "wall": 1.0}[kind]
    cw_, ch_ = 100.0 * cell_ar, 100.0
    board_ar = 2.1 if not P_ else 0.8
    cols = max(1, int(round(math.sqrt(N * board_ar / cell_ar))))
    cols = min(cols, N)
    rows = int(math.ceil(N / cols))
    pk = p.get("pick")
    if pk in (None, ""):
        pc, pr = int(cols * 0.3), int(rows * 0.35)
        if pr * cols + pc >= N:
            pc, pr = 0, 0
    else:
        try:
            ix = int(pk) - 1
        except (TypeError, ValueError):
            _err(F, "`pick` 要写第几个（从 1 开始的整数）")
        if not (0 <= ix < N):
            _err(F, f"`pick` 要在 1 到 {N} 之间")
        pr, pc = divmod(ix, cols)
    if label and len(A.strip(label)) > 6:
        _err(F, "`label` 是那一个格子里的字，最多 6 个字（如「你」「¥4」）；长句写在 `title`")
    imgs = []
    if kind == "wall":
        for it in _items(F, p, "media", 0, 60, "墙上用的图片"):
            if it["media"]:
                imgs.append(_pic(X, it["media"]))
    G = A.frame(X, p)
    gap = 12.0 if kind != "page" else 18.0
    # macro: the detail fills ~half the frame; the end: the whole board fits its window
    if not P_:
        vw, vh = W, H
        s0 = (W * 0.42) / cw_
        fit_w, fit_h = W * 0.9, H * 0.72
        cyc = H * 0.63
    else:
        vw, vh = W, H
        s0 = (W * 0.62) / cw_
        fit_w, fit_h = W * 0.94, H * 0.6
        cyc = 1090.0
    s1 = min(fit_w / (cols * cw_), fit_h / (rows * ch_))
    if s1 >= s0:
        s1 = s0 * 0.5
    Cw, Ch = int(W * 1.3), int(H * 1.5)
    cfg = {"N": N, "cols": cols, "rows": rows, "cw": cw_, "ch": ch_, "gap": gap, "kind": kind, "s0": s0, "s1": s1,
           "px": (pc + 0.5) * cw_, "py": (pr + 0.5) * ch_, "bx": cols * cw_ / 2, "by": rows * ch_ / 2, "pc": pc, "pr": pr,
           "label": A.strip(label), "lw": max(1.0, FT.width(A.strip(label))) if label else 1.0,
           "pulses": max(1, round((t + d - _key_time(X, p, t, d, f"{N:,}", 0.72, lo=2.0, hi=0.6)) / 0.9)), "t0": 0.0, "t1": 22.0 if not P_ else 30.0, "call": 0 if P_ else 1, "ctop": G["y0"] + 300, "rz": -4.0, "rz2": 0.0, "vw": vw, "vh": vh}
    if label:
        X.used_text.update(A.strip(label))
    # the HUD: "1 / N" (N written in full here, so the layout is measured at its widest)
    nf = f"{N:,}"
    if not P_:
        npx = 156
        hx, hy = G["x0"], G["y0"] + 4
        hw = G["w"]
    else:
        npx = 132
        hx, hy = G["x0"] + 10, G["y0"] + 30
        hw = G["w"] - 20
    tot_w = _num_w("1 / " + nf) * npx
    if tot_w > hw * (0.62 if not P_ else 1.0):
        npx = hw * (0.62 if not P_ else 1.0) / _num_w("1 / " + nf)
    hud = (f'<div class="hud cr-hud" style="left:{hx:.0f}px; top:{hy:.0f}px; width:{hw:.0f}px">'
           f'<div class="num" style="font-size:{npx:.0f}px; color:var(--fg)"><span style="color:var(--mark)">1</span> / <span class="cr-n">1</span></div>')
    yy = npx * 1.05
    if unit:
        upx, ul = _fit(unit, hw * (0.62 if not P_ else 1.0), 56 if not P_ else 54, 48 if not P_ else 40, 1)
        hud += f'<div class="lbl" style="font-size:{upx:.0f}px; color:var(--muted); margin-top:8px; white-space:nowrap">{K.hl_html(X, ul[0])}</div>'
        yy += upx * 1.25 + 8
    hud += '</div>'
    head = ""
    if title:
        tw16 = min(hw * 0.36, hw - _num_w("1 / " + nf) * npx - 60)
        tpx, tl_ = _fit(title, hw if P_ else max(300, tw16), 56 if not P_ else 58, 34 if not P_ else 40, 2, lh=1.2)
        if not P_:
            tw16 = max(300, tw16)
            head = f'<div class="hud dsp cr-t" style="left:{G["x1"] - tw16:.0f}px; top:{hy + 20:.0f}px; width:{tw16:.0f}px; text-align:right; font-size:{tpx:.0f}px; color:var(--fg)">{_lines(X, tl_)}</div>'
        else:
            head = f'<div class="hud dsp cr-t" style="left:{hx:.0f}px; top:{hy + yy + 24:.0f}px; width:{hw:.0f}px; font-size:{tpx:.0f}px; color:var(--fg)">{_lines(X, tl_)}</div>'
    # a soft ground behind the HUD so the board can run under it
    shade = (f'<div class="c5-veil" style="top:0; height:{hy + yy + (160 if P_ and title else 60):.0f}px; background:linear-gradient(180deg, color-mix(in srgb, var(--bg) 92%, transparent) 70%, color-mix(in srgb, var(--bg) 0%, transparent))"></div>')
    capv = ""
    if P_:
        capv = ('<div class="c5-veil" style="top:1290px; height:260px; background:linear-gradient(180deg, color-mix(in srgb, var(--bg) 0%, transparent), '
                'color-mix(in srgb, var(--bg) 70%, transparent) 40%, color-mix(in srgb, var(--bg) 70%, transparent) 60%, color-mix(in srgb, var(--bg) 0%, transparent))"></div>')
    pre = "".join(f'<img src="{u}" alt="">' for u in imgs)
    view = (f'<div class="c5-view" style="width:{W}px; height:{H}px; perspective:{1500 if not P_ else 1700}px; perspective-origin:{W / 2:.0f}px {cyc - H * 0.25:.0f}px">'
            f'<div class="cr-wrap" style="position:absolute; left:{W / 2 - Cw / 2:.0f}px; top:{cyc - Ch / 2:.0f}px; width:{Cw}px; height:{Ch}px; transform-origin:50% 50%">'
            f'<canvas class="c5-cv" width="{Cw}" height="{Ch}" style="width:{Cw}px; height:{Ch}px"></canvas><b class="cr-an" style="position:absolute; left:0; top:0; width:2px; height:2px"></b></div></div>'
            f'<div class="cr-pre" style="position:absolute; width:1px; height:1px; overflow:hidden; opacity:0">{pre}</div>')
    _css(X)
    call = ""
    if not P_:
        ctext = A.strip(label) if label else f"第 {pr * cols + pc + 1:,} 个"
        cpx, cl = _fit(ctext, 520, 52, 48, 1)
        call = (f'<svg class="c5-svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><path class="cr-ln" d="" fill="none" stroke="var(--mark)" stroke-width="4" opacity="0"/></svg>'
                f'<div class="hud lbl cr-call" style="left:0; top:0; font-size:{cpx:.0f}px; padding:10px 22px; white-space:nowrap; color:var(--on-mark); background:var(--mark); '
                f'border-radius:min(var(--k-rs), 14px); opacity:0; box-shadow:0 12px 30px rgba(0,0,0,.3)">{K.hl_html(X, cl[0])}</div>')
    body, _ = _body(X, p, view + shade + capv + hud + head + call, "cr5")
    s, k_ = A.stage(X, cid, t, d, p, body)
    sv = f"{s} .cr5"
    key = _key_time(X, p, t, d, nf, 0.72, lo=2.0, hi=0.6)
    cdur = max(1.1, min(2.6, key - t - 0.9))
    c0 = key - cdur
    js = (CRANE_JS.replace("__S__", s).replace("__CFG__", A.js(cfg)).replace("__HD__", f"{max(0.3, c0 - t):.3f}").replace("__T__", f"{t:.3f}")
          .replace("__CD__", f"{cdur:.3f}").replace("__C0__", f"{c0:.3f}").replace("__PD__", f"{max(0.3, t + d - key):.3f}").replace("__KEY__", f"{key:.3f}"))
    X.tw(js)
    X.tw(f'tl.fromTo("{sv} .cr-hud", {{y:-30, opacity:0}}, {{y:0, opacity:1, duration:0.45, ease:"expo.out", immediateRender:true}}, {t + 0.15:.3f});')
    if head:
        X.tw(f'tl.fromTo("{sv} .cr-t .sl", {{clipPath:"inset(0 100% 0 0)"}}, {{clipPath:"inset(0 -3% 0 0)", duration:0.5, ease:"power3.out", stagger:0.08, immediateRender:true}}, {t + 0.3:.3f});')
    X.tw(f'tl.fromTo("{sv} .cr-hud .num", {{scale:1}}, {{keyframes:[{{scale:1.06, duration:0.1}}, {{scale:1, duration:0.4, ease:"back.out(3)"}}], transformOrigin:"0% 50%", immediateRender:false}}, {key:.3f});')
    X.sfx(c0, "whoosh_soft", 0.4)
    X.sfx(c0 + 0.1, "tick", 0.25)
    X.sfx(key, "hit", 0.4, at="hit")


# ================================================================================================ depth_split
def depth_split(X, cid, t, d, p):
    """纵深对比 Depth Split: the frame splits into 2–4 panels standing at different depths; each panel's number breaks
    out of its frame toward the lens (it lives on its own plane in front), so the drifting camera opens real parallax
    between subject and panel. Each panel carries a bar at the true scale of its value. On the cue the panels re-order
    by value and the winner comes forward into focus while the others step back and soften."""
    F = "depth_split"
    P_ = X.portrait
    W, H = X.W, X.H
    items = _items(F, p, "items", 2, 4, "2–4 个对比项：{label, value, media}")
    if len(items) < 2:
        _err(F, "缺 `items`：2–4 个对比项，如 [{\"label\": \"A 方案\", \"value\": 12}, {\"label\": \"B 方案\", \"value\": 30}]")
    n = len(items)
    unit = str(p.get("unit") or "")
    vals = []
    for it in items:
        if not it["text"]:
            _err(F, "`items` 里每一项都要有 `label`")
        v = it.get("value")
        if v in (None, ""):
            _err(F, f"「{it['text']}」缺 `value`（这一项的数字）")
        vals.append(_parse_num(v))
    numeric = all(v is not None for v in vals)
    win = p.get("winner")
    if win in (None, ""):
        if not numeric:
            _err(F, "value 不全是数字时要写 `winner`（第几个赢，从 1 开始）")
        lower = p.get("lower_wins") is True
        best = min(range(n), key=lambda i: vals[i][0]) if lower else max(range(n), key=lambda i: vals[i][0])
    else:
        try:
            best = int(win) - 1
        except (TypeError, ValueError):
            _err(F, "`winner` 要写第几个（从 1 开始的整数）")
        if not 0 <= best < n:
            _err(F, f"`winner` 要在 1 到 {n} 之间")
    if numeric:
        lower = p.get("lower_wins") is True
        rest = sorted([i for i in range(n) if i != best], key=lambda i: vals[i][0], reverse=not lower)
    else:
        rest = [i for i in range(n) if i != best]
    order = [best] + rest                       # items in rank order after the cue
    if P_:
        slot_rank = list(range(n))              # 9:16: the winner takes the top row
    else:
        c_ = (n - 1) // 2                       # 16:9: the winner takes the centre column, the rest left → right
        slot_rank = [c_] + [k for k in range(n) if k != c_]
    slot_after = [0] * n
    for rk, i in enumerate(order):
        slot_after[i] = slot_rank[rk]
    vmax = max(abs(v[0]) for v in vals) if numeric else 1.0
    G = A.frame(X, p)
    title = str(p.get("title") or "")
    head = ""
    hh = 0
    if title:
        head, hh = A.head(X, p, G["x0"], G["y0"], G["w"])
    PP = 1400.0 if not P_ else 1600.0
    zs = [[0, -60], [0, -70, -25], [-20, -70, 0, -50]][n - 2]
    panels = ""
    subs = ""
    nodes = []
    if not P_:
        gapx = 50.0
        pw = (1640.0 - gapx * (n - 1)) / n          # the row spans x 140 … 1780
        vpxs = []
        for it in items:
            vt = str(it["value"]) + (unit if numeric else "")
            vpxs.append(min(150.0, (pw * 1.02) / max(0.6, _num_w(vt) * 1.08 if numeric else FT.width(vt))))
        top = G["y0"] + hh + max(vpxs) * 1.25 + 86
        ph = max(560.0, min(620.0, min(G["y1"], 900.0) + 20 - top))
        ccy = top + ph / 2
        slots = [(-(n - 1) / 2 + k) * (pw + gapx) for k in range(n)]
        for i, it in enumerate(items):
            vtxt = str(it["value"]) + (unit if numeric else "")
            vpx = vpxs[i]
            lpx, ll = _fit(it["text"], pw - 60, 46, 40, 2, lh=1.2)
            bar_h = (ph * 0.45) * (abs(vals[i][0]) / vmax if numeric and vmax else 0.5)
            med = it["media"]
            bg = (f'<img src="{_pic(X, med)}" alt="" style="position:absolute; inset:0; width:100%; height:100%; object-fit:cover; opacity:.32">' if med else "")
            panels += (f'<div class="c5-n ds-p p{i}" style="width:{pw:.0f}px; height:{ph:.0f}px">'
                       f'<div style="position:absolute; inset:0; border-radius:min(var(--k-r), 22px); overflow:hidden; background:color-mix(in srgb, var(--fg) 8%, var(--bg)); '
                       f'box-shadow:0 40px 90px rgba(0,0,0,.35), inset 0 0 0 4px color-mix(in srgb, var(--fg) 30%, transparent)">{bg}'
                       f'<i class="ds-bar" style="position:absolute; left:30px; right:30px; bottom:0; height:{bar_h:.0f}px; background:linear-gradient(180deg, var(--mark), color-mix(in srgb, var(--mark) 40%, transparent)); transform-origin:50% 100%"></i>'
                       f'<div class="lbl" style="position:absolute; left:30px; right:30px; top:{vpx * 0.5 + 34:.0f}px; font-size:{lpx:.0f}px; color:var(--fg)">{_lines(X, ll)}</div></div></div>')
            subs += (f'<div class="c5-n ds-s s{i}" style="width:{pw + 40:.0f}px; height:{vpx:.0f}px"><div class="num" style="position:absolute; left:0; right:0; top:0; text-align:center; font-size:{vpx:.0f}px; transform-origin:50% 100%; '
                     f'color:var(--fg); text-shadow:0 18px 40px rgba(0,0,0,.4)">{X.rich(vtxt)}</div></div>')
            nodes.append({"z": zs[i], "y": ccy - H / 2, "sy": top - vpx * 0.5 - H / 2 + vpx / 2, "vp": round(vpx, 1), "sl0": i, "sl1": slot_after[i]})
        cam = {"ax": 20, "ay": 0, "yaw": 0.8, "pitch": 1.0}
    else:
        gapy = 26.0
        x0p = 100.0
        pw = 860.0
        top = max(360.0, G["y0"] + hh + 80)
        ph = min(460.0, (1350.0 - top - gapy * (n - 1)) / n)     # the rows fill y top … 1350
        slots = [top + k * (ph + gapy) + ph / 2 - H / 2 for k in range(n)]
        for i, it in enumerate(items):
            vtxt = str(it["value"]) + (unit if numeric else "")
            vpx = min(ph * 0.6, 112.0, 460 / max(0.6, _num_w(vtxt) * 1.08 if numeric else FT.width(vtxt)))
            vw_ = (_num_w(vtxt) * 1.08 if numeric else FT.width(vtxt)) * vpx
            lab_w = pw - vw_ - 90
            lpx, ll = _fit(it["text"], max(220, lab_w), 50, 44, 2, lh=1.2)
            bar_w = (pw - 60) * (abs(vals[i][0]) / vmax if numeric and vmax else 0.5)
            med = it["media"]
            bg = (f'<img src="{_pic(X, med)}" alt="" style="position:absolute; inset:0; width:100%; height:100%; object-fit:cover; opacity:.28">' if med else "")
            panels += (f'<div class="c5-n ds-p p{i}" style="width:{pw:.0f}px; height:{ph:.0f}px">'
                       f'<div style="position:absolute; inset:0; border-radius:min(var(--k-r), 22px); overflow:hidden; background:color-mix(in srgb, var(--fg) 8%, var(--bg)); '
                       f'box-shadow:0 30px 70px rgba(0,0,0,.35), inset 0 0 0 4px color-mix(in srgb, var(--fg) 30%, transparent)">{bg}'
                       f'<i class="ds-bar" style="position:absolute; left:30px; bottom:22px; width:{bar_w:.0f}px; height:16px; border-radius:8px; background:var(--mark); transform-origin:0 50%"></i>'
                       f'<div class="lbl" style="position:absolute; left:{vw_ + 70:.0f}px; right:30px; top:50%; transform:translateY(-60%); font-size:{lpx:.0f}px; color:var(--fg)">{_lines(X, ll)}</div></div></div>')
            subs += (f'<div class="c5-n ds-s s{i}" style="width:{vw_ + 20:.0f}px; height:{vpx:.0f}px"><div class="num" style="position:absolute; left:0; top:0; font-size:{vpx:.0f}px; transform-origin:0% 100%; '
                     f'color:var(--fg); text-shadow:0 18px 40px rgba(0,0,0,.4)">{X.rich(vtxt)}</div></div>')
            nodes.append({"z": zs[i], "x": x0p + pw / 2 - W / 2, "sx": x0p + 50 + (vw_ + 20) / 2 - W / 2, "dy": -ph * 0.08, "sl0": i, "sl1": slot_after[i]})
        cam = {"ax": 30, "ay": 50, "yaw": 2.0, "pitch": 3.0}
    fl = 5000
    floor_y = (ccy + ph / 2 + 30 - H / 2) if not P_ else (slots[-1] + ph / 2 + 40)
    floor = (f'<div class="c5-floor" style="width:{fl}px; height:{fl}px; transform:translate3d({-fl / 2}px,{floor_y:.0f}px,{PP - 120:.0f}px) rotateX(-90deg); '
             f'"></div>')
    world = f'<div class="c5-world" style="left:{W / 2:.0f}px; top:{H / 2:.0f}px">{floor}{panels}{subs}</div>'
    view = f'<div class="c5-view" style="width:{W}px; height:{H}px; perspective:{PP:.0f}px; perspective-origin:{W / 2:.0f}px {H / 2:.0f}px">{world}</div>'
    _css(X)
    body, _ = _body(X, p, view + head, "ds5")
    s, k_ = A.stage(X, cid, t, d, p, body)
    sv = f"{s} .ds5"
    if head:
        A.head_in(X, sv, t, k_)
    say = items[best]["text"]
    key = _key_time(X, p, t, d, say, 0.6, lo=1.8, hi=0.8)
    sw0 = key - 0.75
    js = []
    js.append(f'const R=document.querySelector("{sv}"); if(!R) return; const w=R.querySelector(".c5-world"), ps=[...R.querySelectorAll(".ds-p")], ss=[...R.querySelectorAll(".ds-s")];')
    js.append(f'const N={A.js(nodes)}, SL={A.js([round(x, 1) for x in slots])}, PP={PP:.0f}, PORT={1 if P_ else 0}, BEST={best}, CM={A.js(cam)};')
    js.append(CAMJS)
    js.append(f'const V={{s:0, e:0, f:0, ins:[{",".join("0" for _ in range(n))}]}};')
    js.append('const draw=()=>{const sw=Math.sin(V.s*Math.PI*2*0.22), sw2=Math.sin(V.s*Math.PI*2*0.16+0.7);'
              'const c={x:CM.ax*sw, y:CM.ay*sw2, z:PP, yaw:CM.yaw*sw, pitch:CM.pitch*sw2}; w.style.transform=camT(c,PP);'
              'const e=V.e, arc=Math.sin(Math.PI*Math.min(1,e));'
              'N.forEach((q,i)=>{const sl=SL[q.sl0]+(SL[q.sl1]-SL[q.sl0])*e; const win=(i===BEST);'
              ' const z=q.z+(win?(110-q.z)*V.f+80*arc:-60*V.f-140*arc*(q.sl0!==q.sl1?1:0.4));'
              ' const k=V.ins[i]; const lift=(1-k)*(PORT?0:220), slide=(1-k)*(PORT?-260:0);'
              ' const dir=Math.sign(SL[q.sl1]-SL[q.sl0])*(win?0:1), off=dir*arc*(PORT?90:80);'
              ' let px,py,sx,sy; if(PORT){px=q.x+slide+off; py=sl; sx=q.sx+slide+off; sy=sl+q.dy;} else {px=sl; py=q.y+lift+off; sx=sl; sy=q.sy+lift+off;}'
              ' const zz=z-(1-k)*500; ps[i].style.transform="translate3d("+px.toFixed(1)+"px,"+py.toFixed(1)+"px,"+zz.toFixed(1)+"px) translate(-50%,-50%)";'
              ' ss[i].style.transform="translate3d("+sx.toFixed(1)+"px,"+sy.toFixed(1)+"px,"+(zz+(PORT?100:150)).toFixed(1)+"px) translate(-50%,-50%)";'
              ' const dep=-rel([px,py,zz],c)[2]; const fd=PP-110*V.f; let b=Math.abs(dep-fd)*0.008; b=win?Math.min(b,1.5):Math.min(2,b+1.2*V.f); if(k<1) b=Math.max(b,(1-k)*8);'
              ' const o=Math.min(1,k*1.6)*(win?1:1-0.4*V.f); ps[i].style.opacity=o.toFixed(3); ss[i].style.opacity=Math.min(1,k*1.6).toFixed(3);'
              ' ps[i].style.filter=b>0.25?"blur("+b.toFixed(2)+"px)":"none"; ss[i].style.filter=(b*0.6)>0.25?"blur("+(b*0.6).toFixed(2)+"px)":"none";'
              ' ss[i].firstChild.style.color=win&&V.f>0.5?"var(--mark)":""; ss[i].firstChild.style.transform=(win&&!PORT)?"translateY("+(-0.56*q.vp*V.f).toFixed(1)+"px) scale("+(1+0.2*V.f).toFixed(3)+")":""; });};')
    js.append('draw();')
    js.append(f'tl.fromTo(V,{{s:0}},{{s:{d:.3f},duration:{d:.3f},ease:"none",immediateRender:false,onUpdate:draw}},{t:.3f});')
    for i in range(n):
        js.append(f'tl.fromTo(V.ins,{{{i}:0}},{{{i}:1,duration:0.7,ease:"expo.out",immediateRender:false,onUpdate:draw}},{t + 0.1 + 0.16 * i:.3f});')
    js.append(f'tl.fromTo(V,{{e:0}},{{e:1,duration:0.75,ease:"power3.inOut",immediateRender:false,onUpdate:draw}},{sw0:.3f});')
    js.append(f'tl.fromTo(V,{{f:0}},{{f:1,duration:0.75,ease:"power2.inOut",immediateRender:false,onUpdate:draw}},{sw0:.3f});')
    X.tw("(()=>{" + "".join(js) + "})();")
    ax = "scaleY" if not P_ else "scaleX"
    X.tw(f'tl.fromTo("{sv} .ds-bar", {{{ax}:0}}, {{{ax}:1, duration:0.8, ease:"power3.out", stagger:0.16, immediateRender:true}}, {t + 0.45:.3f});')
    for i in range(n):
        X.sfx(t + 0.1 + 0.16 * i, "pop", 0.25)
    X.sfx(sw0, "whoosh_soft", 0.4)
    X.sfx(key, "hit", 0.4, at="hit")


# ================================================================================================ scale_ladder
LADDER_JS = r"""(()=>{
const R=document.querySelector("__S__"); if(!R) return; const C=__CFG__;
const cv=R.querySelector("canvas.c5-cv"), wrap=R.querySelector(".sl-wrap"); const ctx=cv.getContext("2d");
const img=R.querySelector(".sl-pre img");
const css=getComputedStyle(R.querySelector(".sl5")); const tok=(k,d)=>{const v=css.getPropertyValue(k).trim(); return v||d;};
let K=null; const cols=()=>{ if(!K) K={bg:tok("--bg","#111"), fg:tok("--fg","#eee"), mark:tok("--mark","#e33")}; return K; };
const L=C.L; const V={z:0, s:0};
const rr=(x,y,w,h,r)=>{r=Math.min(r,w/2,h/2); ctx.beginPath(); ctx.moveTo(x+r,y); ctx.arcTo(x+w,y,x+w,y+h,r); ctx.arcTo(x+w,y+h,x,y+h,r); ctx.arcTo(x,y+h,x,y,r); ctx.arcTo(x,y,x+w,y,r); ctx.closePath();};
let VX0,VY0,VX1,VY1;
// level k box at screen (x,y) with screen scale s; onPath: this box is the original's ancestor chain
const box=(k,x,y,s,onPath)=>{ const w=L[k].w*s, h=L[k].h*s;
  if(x>VX1||y>VY1||x+w<VX0||y+h<VY0) return;
  const Kc=cols();
  if(k===0){ if(w<1.2) { ctx.fillStyle=onPath?Kc.mark:Kc.fg; ctx.globalAlpha=onPath?1:0.45; ctx.fillRect(x,y,Math.max(w,1),Math.max(h,1)); return; }
    if(img&&img.complete&&img.naturalWidth&&w>14){ ctx.globalAlpha=onPath?1:0.6; ctx.save(); rr(x,y,w,h,w*0.18); ctx.clip(); const ar=img.naturalWidth/img.naturalHeight; let sw=img.naturalWidth, sh=img.naturalHeight, sx=0, sy=0; if(ar>1){sw=sh; sx=(img.naturalWidth-sw)/2;} else {sh=sw; sy=(img.naturalHeight-sh)/2;} ctx.drawImage(img,sx,sy,sw,sh,x,y,w,h); ctx.restore(); if(onPath){ctx.globalAlpha=1; ctx.strokeStyle=Kc.mark; ctx.lineWidth=Math.max(2,w*0.06); rr(x,y,w,h,w*0.18); ctx.stroke();} return; }
    ctx.fillStyle=onPath?Kc.mark:Kc.fg; ctx.globalAlpha=onPath?1:0.42; if(w>6){ rr(x,y,w,h,w*0.22); ctx.fill(); } else ctx.fillRect(x,y,w,h);
    if(onPath&&w<16){ ctx.globalAlpha=1; ctx.strokeStyle=Kc.mark; ctx.lineWidth=4; ctx.beginPath(); ctx.arc(x+w/2,y+h/2,Math.max(22,w*1.4),0,Math.PI*2); ctx.stroke(); } return; }
  if(w<5||L[k-1].w*s<3.5){ ctx.fillStyle=Kc.fg; ctx.globalAlpha=Math.min(0.5,0.42*L[k].dens); ctx.fillRect(x,y,w,h); if(onPath){const mx=x+L[k].o0[0]*s, my=y+L[k].o0[1]*s; ctx.fillStyle=Kc.mark; ctx.globalAlpha=1; ctx.fillRect(mx-2,my-2,4,4); ctx.strokeStyle=Kc.mark; ctx.lineWidth=4; ctx.beginPath(); ctx.arc(mx,my,22,0,Math.PI*2); ctx.stroke();} return; }
  const c=L[k], cs=L[k-1]; const pw=(cs.w+c.g)*s, ph=(cs.h+c.g)*s;
  const j0=Math.max(0,Math.floor((VY0-y)/ph)), j1=Math.min(c.rows-1,Math.floor((VY1-y)/ph));
  const i0=Math.max(0,Math.floor((VX0-x)/pw)), i1=Math.min(c.cols-1,Math.floor((VX1-x)/pw));
  for(let r=j0;r<=j1;r++){ for(let q=i0;q<=i1;q++){ const idx=r*c.cols+q; if(idx>=c.full) { if(idx===c.full&&c.frac>0){ ctx.save(); ctx.beginPath(); ctx.rect(x+q*pw+c.g*s/2,y+r*ph,cs.w*s*c.frac,ph); ctx.clip(); box(k-1,x+q*pw+c.g*s/2,y+r*ph+c.g*s/2,s,false); ctx.restore(); } break; }
      box(k-1,x+q*pw+c.g*s/2,y+r*ph+c.g*s/2,s,onPath&&idx===c.anchor); } }
  if(onPath&&k<=C.cur+1&&w>40){ ctx.globalAlpha=k===C.cur?1:0.5; ctx.strokeStyle=Kc.mark; ctx.lineWidth=k===C.cur?5:3; ctx.setLineDash(k===C.cur?[]:[10,8]); rr(x-6,y-6,w+12,h+12,10); ctx.stroke(); ctx.setLineDash([]); }
};
const draw=()=>{ const zf=V.z; let k=Math.min(L.length-2,Math.floor(zf)); if(k<0)k=0; const u=Math.max(0,Math.min(1,zf-k));
  const sa=C.S[k], sb=C.S[k+1]; const s=Math.exp(Math.log(sa)*(1-u)+Math.log(sb)*u)*(1-0.04*Math.sin(V.s*Math.PI*0.5));
  const fr=(sa/s-1)/Math.max(1e-9,(sa/sb-1)); const ca=C.CC[k], cb=C.CC[k+1]; const cx=ca[0]+(cb[0]-ca[0])*fr, cy=ca[1]+(cb[1]-ca[1])*fr;
  C.cur=Math.round(zf);
  wrap.style.transform="rotateX("+(C.tilt+2*Math.sin(V.s*1.3)).toFixed(2)+"deg) rotateZ("+(C.rz*Math.sin(V.s*0.9)).toFixed(2)+"deg)";
  const Wc=cv.width, Hc=cv.height; ctx.setTransform(1,0,0,1,0,0); ctx.clearRect(0,0,Wc,Hc);
  VX0=0; VY0=0; VX1=Wc; VY1=Hc;
  const T=L.length-1; const ox=C.ox-cx*s, oy=C.oy-cy*s;
  box(T,ox,oy,s,true); ctx.globalAlpha=1; };
draw();
tl.fromTo(V,{s:0},{s:__D__,duration:__D__,ease:"none",immediateRender:false,onUpdate:draw},__T__);
__ZOOMS__
})();"""


def scale_ladder(X, cid, t, d, p):
    """数量级阶梯 Scale Ladder: one continuous zoom-out through orders of magnitude — the object shrinks into one unit of
    the next arrangement, that arrangement into one unit of the next (1 → 10 → 100 → 10,000 …), the camera never cuts.
    Every unit of every level is really there (canvas, crisp at any zoom); the original stays marked all the way down;
    each rung shows its true count, ending on the total on the cue word."""
    F = "scale_ladder"
    P_ = X.portrait
    W, H = X.W, X.H
    raw = p.get("steps")
    if raw in (None, "", []):
        _err(F, "缺 `steps`：2–6 级，从小到大，如 [{\"value\": 1, \"label\": \"一杯\"}, {\"value\": 10, \"label\": \"一箱\"}, {\"value\": 1000, \"label\": \"一车\"}]")
    if not isinstance(raw, (list, tuple)):
        _err(F, "`steps` 要写成列表")
    steps = []
    for it in raw:
        if isinstance(it, dict):
            v, lab = it.get("value"), str(it.get("label") or it.get("text") or "")
        elif isinstance(it, (list, tuple)) and it:
            v, lab = it[0], str(it[1] if len(it) > 1 else "")
        else:
            v, lab = it, ""
        pv = _parse_num(v)
        if pv is None or pv[0] <= 0:
            _err(F, f"`steps` 的 value 要是正数，现在是 {v!r}")
        txt_ = str(v).strip()
        if re.fullmatch(r"\d{4,}", txt_):
            txt_ = f"{int(txt_):,}"
        steps.append({"v": pv[0], "txt": txt_, "label": lab, "at": it.get("at") if isinstance(it, dict) else None})
    if len(steps) < 2 or len(steps) > 6:
        _err(F, f"`steps` 要 2–6 级，现在 {len(steps)} 级")
    for i in range(1, len(steps)):
        r = steps[i]["v"] / steps[i - 1]["v"]
        if r <= 1.0001:
            _err(F, f"`steps` 要从小到大：第 {i + 1} 级（{steps[i]['txt']}）不比上一级大")
        if r > 10000:
            _err(F, f"第 {i} → {i + 1} 级相差 {r:,.0f} 倍，一级最多 10,000 倍——中间加一级")
    unit = str(p.get("unit") or "")
    G = A.frame(X, p)
    # ---- the nested levels (world units: the object is 100 × 100)
    Ls = [{"w": 100.0, "h": 100.0, "g": 0, "cols": 1, "rows": 1, "full": 1, "frac": 0, "anchor": 0, "dens": 1.0}]
    for i in range(1, len(steps)):
        r = steps[i]["v"] / steps[i - 1]["v"]
        full = int(math.floor(r + 1e-9))
        frac = r - full
        if frac < 0.02:
            frac = 0.0
        cnt = full + (1 if frac > 0 else 0)
        cw, ch = Ls[-1]["w"], Ls[-1]["h"]
        g = 0.16 * max(cw, ch) if i == 1 else 0.1 * max(cw, ch)
        tar = (1.6 if not P_ else 1.0)
        cols = max(1, int(round(math.sqrt(cnt * tar * (ch + g) / (cw + g)))))
        cols = min(cols, cnt)
        rows = int(math.ceil(cnt / cols))
        anc = (rows // 2) * cols + cols // 2
        if anc >= full:
            anc = max(0, full - 1)
        w = cols * (cw + g)
        h = rows * (ch + g)
        dens = Ls[-1]["dens"] * (full * cw * ch) / (w * h)
        Ls.append({"w": w, "h": h, "g": g, "cols": cols, "rows": rows, "full": full, "frac": frac, "anchor": anc, "dens": dens})
    T = len(Ls) - 1
    # world offset of every level's box (level T at 0,0; each anchor child inside its parent)
    offs = [None] * (T + 1)
    offs[T] = (0.0, 0.0)
    for k in range(T, 0, -1):
        c, cs = Ls[k], Ls[k - 1]
        q, r_ = c["anchor"] % c["cols"], c["anchor"] // c["cols"]
        offs[k - 1] = (offs[k][0] + q * (cs["w"] + c["g"]) + c["g"] / 2, offs[k][1] + r_ * (cs["h"] + c["g"]) + c["g"] / 2)
    for k in range(T + 1):
        Ls[k]["o0"] = [offs[0][0] - offs[k][0] + 50.0, offs[0][1] - offs[k][1] + 50.0]
    # the frame window each level must fit
    Cw, Ch = int(W * 1.25), int(H * 1.3)
    if not P_:
        win_w, win_h = 1060.0, 700.0
        wcx, wcy = 1250.0, 520.0
        tilt, rz = 10.0, 1.2
    else:
        win_w, win_h = 1000.0, 1120.0
        wcx, wcy = 540.0, 1190.0
        tilt, rz = 24.0, 1.0
    S = []
    CC = []
    for k in range(T + 1):
        b = Ls[k]
        sk = min(win_w / b["w"], win_h / b["h"]) * (0.42 if k == 0 else 1.0)
        S.append(sk)
        CC.append([offs[k][0] + b["w"] / 2, offs[k][1] + b["h"] / 2])
    ox = wcx - (W - Cw) / 2
    oy = wcy - (H - Ch) / 2
    cfg = {"L": Ls, "S": S, "CC": CC, "ox": ox, "oy": oy, "tilt": tilt, "rz": rz, "cur": 0}
    # ---- HUD: current count + label (one row per rung, swapped by a vertical roll), and the ladder of rungs
    hud = ""
    if not P_:
        hx, hy, hw = G["x0"], G["y0"] + 20, 560.0
    else:
        hx, hy, hw = G["x0"] + 10, G["y0"] + 20, G["w"] - 20
    maxw = max(_num_w(s_["txt"]) for s_ in steps)
    npx = min(170.0 if not P_ else 180.0, hw * 0.95 / max(0.6, maxw))
    title = str(p.get("title") or "")
    th_ = 0
    if title:
        tpx, tl_ = _fit(title, hw, 50 if not P_ else 56, 34 if not P_ else 40, 2, lh=1.2)
        hud += f'<div class="hud dsp sl-ti" style="left:{hx:.0f}px; top:{hy:.0f}px; width:{hw:.0f}px; font-size:{tpx:.0f}px; color:var(--fg)">{_lines(X, tl_)}</div>'
        th_ = tpx * 1.2 * len(tl_) + 24
    ny = hy + th_
    lab_px = 44 if not P_ else 48
    rows_h = npx * 1.1 + lab_px * 1.35 + 34
    hud += f'<div class="hud sl-clip" style="left:{hx:.0f}px; top:{ny:.0f}px; width:{hw:.0f}px; height:{rows_h:.0f}px; overflow:hidden">'
    for i, st in enumerate(steps):
        lp, ll = _fit(st["label"], hw, lab_px, 34 if not P_ else 40, 1) if st["label"] else (0, [""])
        hud += (f'<div class="sl-row r{i}" style="position:absolute; left:0; top:0; width:100%; opacity:{1 if i == 0 else 0}">'
                f'<div class="num" style="font-size:{npx:.0f}px; color:{"var(--mark)" if i == len(steps) - 1 else "var(--fg)"}">{X.rich(st["txt"])}'
                + (f'<span class="dsp" style="font-size:{min(64, npx * 0.4):.0f}px; color:var(--fg); margin-left:14px; letter-spacing:0; line-height:1">{X.rich(unit)}</span>' if unit else "") + '</div>'
                + (f'<div class="lbl" style="font-size:{lp:.0f}px; color:var(--muted); margin-top:10px; white-space:nowrap">{K.hl_html(X, ll[0])}</div>' if ll and ll[0] else "")
                + '</div>')
    hud += '</div>'
    # the ladder: "×10" rungs
    ly = ny + rows_h + (30 if not P_ else 20)
    rp = 36 if not P_ else 38
    rung = ""
    if not P_:
        for i in range(1, len(steps)):
            r = steps[i]["v"] / steps[i - 1]["v"]
            rt = f"×{A.fmt(r, 0 if abs(r - round(r)) < 1e-6 else 1)}"
            rung += (f'<div class="hud lbl sl-rg g{i}" style="left:{hx:.0f}px; top:{ly + (i - 1) * rp * 1.45:.0f}px; font-size:{rp}px; color:var(--muted); white-space:nowrap; opacity:0">'
                     f'<span style="color:var(--mark)">{X.rich(rt)}</span>  →  {X.rich(steps[i]["txt"])}</div>')
    else:
        txt = ""
        for i in range(1, len(steps)):
            r = steps[i]["v"] / steps[i - 1]["v"]
            rt = f"×{A.fmt(r, 0 if abs(r - round(r)) < 1e-6 else 1)}"
            txt += f'<span class="sl-rg g{i}" style="opacity:0; margin-right:22px; color:var(--mark)">{X.rich(rt)}</span>'
        rp2 = rp if FT.width("×10000 " * (len(steps) - 1)) * rp < hw else 32
        rung = f'<div class="hud lbl" style="left:{hx:.0f}px; top:{ly:.0f}px; width:{hw:.0f}px; font-size:{rp2}px; white-space:nowrap">{txt}</div>'
    shade = ""
    if not P_:
        shade = ('<div class="c5-veil" style="top:0; bottom:0; left:0; right:auto; width:760px; background:linear-gradient(90deg, color-mix(in srgb, var(--bg) 94%, transparent) 75%, color-mix(in srgb, var(--bg) 0%, transparent))"></div>')
    else:
        shade = (f'<div class="c5-veil" style="top:0; height:{ly + rp * 1.4 + 40:.0f}px; background:linear-gradient(180deg, color-mix(in srgb, var(--bg) 94%, transparent) 80%, color-mix(in srgb, var(--bg) 0%, transparent))"></div>'
                 '<div class="c5-veil" style="top:1290px; height:260px; background:linear-gradient(180deg, color-mix(in srgb, var(--bg) 0%, transparent), color-mix(in srgb, var(--bg) 70%, transparent) 40%, color-mix(in srgb, var(--bg) 70%, transparent) 60%, color-mix(in srgb, var(--bg) 0%, transparent))"></div>')
    med = p.get("media") or p.get("image")
    pre = f'<img src="{_pic(X, med)}" alt="">' if med else ""
    view = (f'<div class="c5-view" style="width:{W}px; height:{H}px; perspective:{1800 if not P_ else 1900}px; perspective-origin:{wcx:.0f}px {wcy - 200:.0f}px">'
            f'<div class="sl-wrap" style="position:absolute; left:{(W - Cw) / 2:.0f}px; top:{(H - Ch) / 2:.0f}px; width:{Cw}px; height:{Ch}px; transform-origin:{ox:.0f}px {oy:.0f}px">'
            f'<canvas class="c5-cv" width="{Cw}" height="{Ch}" style="width:{Cw}px; height:{Ch}px"></canvas><b class="cr-an" style="position:absolute; left:0; top:0; width:2px; height:2px"></b></div></div>'
            f'<div class="sl-pre" style="position:absolute; width:1px; height:1px; overflow:hidden; opacity:0">{pre}</div>')
    _css(X)
    body, _ = _body(X, p, view + shade + hud + rung, "sl5")
    s, k_ = A.stage(X, cid, t, d, p, body)
    sv = f"{s} .sl5"
    # ---- timing: level k fits the frame when its count is said; the last on the cue
    key = _key_time(X, p, t, d, steps[-1]["txt"], 0.82, lo=1.2 + 0.5 * T, hi=0.5)
    items = [{"text": st["label"] or st["txt"], "at": st.get("at")} for st in steps[1:]]
    stops = A.cues(X, p, items, t, d, start=min(0.3, 1.2 / d), end=(key - t) / d, gap=0.7)
    stops[-1] = key
    for i in range(len(stops) - 2, -1, -1):
        if stops[i] > stops[i + 1] - 0.7:
            stops[i] = stops[i + 1] - 0.7
    first = t + 0.5
    zooms = ""
    prev_end = first
    for k in range(1, T + 1):
        land = stops[k - 1]
        zd = max(0.55, min(1.3, land - prev_end))
        z0 = land - zd
        zooms += f'tl.fromTo(V,{{z:{k - 1}}},{{z:{k},duration:{zd:.3f},ease:"power2.inOut",immediateRender:false,onUpdate:draw}},{z0:.3f});'
        prev_end = land
    js = (LADDER_JS.replace("__S__", s).replace("__CFG__", A.js(cfg)).replace("__D__", f"{d:.3f}").replace("__T__", f"{t:.3f}").replace("__ZOOMS__", zooms))
    X.tw(js)
    if title:
        X.tw(f'tl.fromTo("{sv} .sl-ti .sl", {{clipPath:"inset(0 100% 0 0)"}}, {{clipPath:"inset(0 -3% 0 0)", duration:0.5, ease:"power3.out", stagger:0.08, immediateRender:true}}, {t + 0.1:.3f});')
    X.tw(f'tl.fromTo("{sv} .sl-row.r0", {{y:40, opacity:0}}, {{y:0, opacity:1, duration:0.4, ease:"expo.out", immediateRender:true}}, {t + 0.15:.3f});')
    for k in range(1, T + 1):
        land = stops[k - 1]
        X.tw(f'tl.fromTo("{sv} .sl-row.r{k - 1}", {{y:0, opacity:1}}, {{y:-60, opacity:0, duration:0.22, ease:"power2.in", immediateRender:false}}, {land - 0.2:.3f});')
        X.tw(f'tl.fromTo("{sv} .sl-row.r{k}", {{y:60, opacity:0}}, {{y:0, opacity:1, duration:0.3, ease:"expo.out", immediateRender:false}}, {land - 0.02:.3f});')
        X.tw(f'tl.fromTo("{sv} .sl-rg.g{k}", {{opacity:0, x:-20}}, {{opacity:1, x:0, duration:0.3, ease:"power2.out", immediateRender:false}}, {land:.3f});')
        X.sfx(land, "hit" if k == T else "pop", 0.45 if k == T else 0.3, at="hit")
    X.sfx(first + 0.1, "whoosh_soft", 0.35)


FX = {"fly_through": fly_through, "stack_explode": stack_explode, "device_spin": device_spin, "crane_reveal": crane_reveal, "depth_split": depth_split,
      "scale_ladder": scale_ladder}
