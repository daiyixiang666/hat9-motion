"""fx7 · paths (镜头 · 空间): six effects where the camera or the items travel real paths through depth.

vertigo         dolly zoom: the subject card at z = 0 holds its exact size while the lens widens (or narrows) and the
                street / hall behind it stretches away (or looms), the background blurring as it warps
orbit_select    5–9 cards orbit a centre object on a tilted ellipse (cards behind the centre pass behind it), the orbit
                slows and lands the chosen card at front centre; it lifts toward the lens, the rest dim and keep turning
spiral_gather   12–30 thumbnails ride an Archimedean spiral inward, faster as they near the centre, each leaving a short
                trail; the last one lands square at the centre and grows into the hero card
curve_conveyor  a film strip of works rides one taut curve (vertical S in 9:16), spaced by arc length so it bunches on
                the bends; the curve straightens, the strip glides on, overshoots and springs back, the middle one lit
ring_to_path    scattered cards gather into a ring, then the ring opens and unrolls (its curvature relaxing) into an
                ordered column / arc; the order numbers count in 1 → N
squeeze_strips  4–6 panels side by side (stacked in 9:16), one wide and the rest thin strips with an index and a spine
                title; the selection moves and the widths flow, the new panel's picture revealed by its clip

Every scene is a function of time: one GSAP proxy per motion and an onUpdate that recomputes every position (seek-safe,
no Math.random). 16:9 and 9:16 are composed separately. Colours only from the style tokens.
"""
import importlib.util
import math
import pathlib
import sys


def _load(name, fname):
    if name not in sys.modules:
        s = importlib.util.spec_from_file_location(name, pathlib.Path(__file__).with_name(fname))
        m = importlib.util.module_from_spec(s)
        sys.modules[name] = m
        s.loader.exec_module(m)
    return sys.modules[name]


A = _load("h9fx__fx2", "_fx2.py")
C5 = _load("h9fx_fx5_camera_lib", "fx5_camera.py")
K = A.K
from h9 import aefx as AE
from h9 import fit as FT

CSS = r"""
.f7-root { position:absolute; inset:0; }
.f7-root .num { font-family:var(--f-num, var(--f-display)); font-weight:900; font-variant-numeric:tabular-nums; line-height:1; white-space:nowrap; letter-spacing:-.02em; }
.f7-root .lbl { font-family:var(--f-body); font-weight:800; line-height:1.25; }
.f7-root .dsp { font-family:var(--f-display); font-weight:900; line-height:1.15; }
.f7-root .sl { display:block; white-space:nowrap; }
.f7-root .ab { position:absolute; left:0; top:0; }
.f7-root .crd { position:absolute; left:0; top:0; box-sizing:border-box; background:var(--card); color:var(--card-fg); overflow:hidden;
  border-radius:min(var(--k-r), 20px); border:var(--k-bw) solid color-mix(in srgb, var(--card-fg) 14%, transparent); }
.f7-root .crd img { position:absolute; left:0; top:0; width:100%; height:100%; object-fit:cover; display:block; }
.f7-root .ix { font-family:var(--f-mono, var(--f-body)); font-weight:800; letter-spacing:.06em; }
.f7-root .veil { position:absolute; inset:0; background:var(--bg); pointer-events:none; }
.f7-root svg.f7s { position:absolute; left:0; top:0; overflow:visible; }
.f7-root canvas.f7c { position:absolute; left:0; top:0; }
.f7-root .v7-view { position:absolute; left:0; top:0; overflow:hidden; }
.f7-root .v7-w { position:absolute; width:0; height:0; transform-style:preserve-3d; }
.f7-root .v7-pl { position:absolute; left:0; top:0; transform-origin:0 0; backface-visibility:visible; }
"""

FRAME = 1.0 / 30


def _css(X):
    X.css("fx-f7-paths", CSS)


def _err(fx, msg):
    raise SystemExit(f"{fx}：{msg}")


def _body(X, p, inner, cls):
    pal, mark, on, mark_card = C5._colors(X, p)
    return (f'<div class="f2-body f7-root {cls}" style="--mark:{mark}; --on-mark:{on}; --mark-card:{mark_card}">{inner}</div>'), pal


def _exit(X, sv, t, d, dy=0, sc=1.03):
    """the scene leaves in the last 0.28 s (≈ 60 % of a 0.45 s entrance): a small push toward the lens and a fade
    to 15 % — never to an empty frame."""
    a = t + d - 0.3
    if d < 1.6:
        return
    X.tw(f'tl.fromTo("{sv} .x7-root", {{opacity:1, scale:1, y:0}}, {{opacity:0.15, scale:{sc}, y:{dy}, duration:0.28, ease:"power2.in", immediateRender:false}}, {a:.3f});')


def _num(fx, p, key, dflt, lo, hi):
    v = p.get(key, dflt)
    if v is None or v == "":
        return dflt
    try:
        f = float(v)
    except (TypeError, ValueError):
        _err(fx, f"`{key}` 要写数字（现在是 {v!r}）")
    if not lo <= f <= hi:
        _err(fx, f"`{key}` 要在 {lo}–{hi} 之间（现在 {f:g}）")
    return f


def _is_media(s):
    s = str(s or "").strip()
    return bool(s) and " " not in s and bool(C5.MEDIA_RX.search(s))


def _idx(fx, p, key, n, dflt):
    v = p.get(key)
    if v in (None, ""):
        return dflt
    try:
        i = int(v)
    except (TypeError, ValueError):
        _err(fx, f"`{key}` 要写第几个（从 1 开始的整数）")
    if not 1 <= i <= n:
        _err(fx, f"`{key}` 要在 1 到 {n} 之间（现在 {i}）")
    return i - 1


# readable-text gate for moving labels: 9:16 text only inside y 205–1345 and left of x 955 below y 960; 16:9 inside
# the frame. Returns the label opacity factor for its screen box.
GATEJS = ("const gate=(x0,y0,x1,y1)=>{ if(!PORT){ return Math.max(0,Math.min(1,(x0-6)/40,(W-6-x1)/40,(y0-6)/40,(H-6-y1)/40)); }"
          " let o=Math.min(1,Math.max(0,(y0-205)/45),Math.max(0,(1345-y1)/45),Math.max(0,(x0-4)/40),Math.max(0,(W-4-x1)/40));"
          " if(y1>960) o=Math.min(o,Math.max(0,(958-x1)/14)); return Math.max(0,o); };")
SMOOTH = "const sst=(a,b,x)=>{const u=Math.max(0,Math.min(1,(x-a)/(b-a))); return u*u*(3-2*u);};"


def _tokens(text):
    """CJK characters one by one, Latin words / numbers whole (with their trailing space)."""
    out = []
    cur = ""
    for ch in str(text):
        if ch.isascii() and not ch.isspace():
            cur += ch
            continue
        if cur:
            out.append(cur)
            cur = ""
        if ch.isspace():
            if out:
                out[-1] += " "
            continue
        out.append(ch)
    if cur:
        out.append(cur)
    return out


PUNCT = "，。！？、；：,.!?;:"


def _even_rows(part, px, w, n):
    """The tokens of one line of text as `n` rows of similar length, broken after punctuation where that is possible.
    None when no such split fits the width."""
    m = len(part)
    if n < 2 or m < n:
        return None
    best = [[None] * (m + 1) for _ in range(n + 1)]      # best[k][i]: (cost, start of the last row) for the first i tokens in k rows
    best[0][0] = (0.0, 0)
    for k in range(1, n + 1):
        for i in range(k, m + 1):
            for j in range(k - 1, i):
                if best[k - 1][j] is None:
                    continue
                row = "".join(part[j:i]).rstrip()
                wide = FT.width(row) * px
                if wide > w:
                    continue
                cost = best[k - 1][j][0] + ((w - wide) / w) ** 2
                if row[0] in PUNCT:
                    cost += 10
                if i < m and row[-1] in PUNCT:
                    cost -= 0.35
                if best[k][i] is None or cost < best[k][i][0]:
                    best[k][i] = (cost, j)
    if best[n][m] is None:
        return None
    rows = []
    i = m
    for k in range(n, 0, -1):
        j = best[k][i][1]
        rows.insert(0, "".join(part[j:i]).rstrip())
        i = j
    return rows


def _wrap_fit(text, w, max_px, min_px, lines=1, lh=1.2):
    """(px, lines): the largest size in [min_px, max_px] at which `text` wraps into ≤ `lines` lines of width w
    (CJK breaks anywhere, Latin at word boundaries). If even min_px does not fit, the text is cut at a token boundary
    with a single ellipsis on the last line — never one ellipsis per line."""
    parts = [_tokens(part) for part in str(text).split("|") if part.strip()]      # "|" is a line break the author wants
    if len(parts) > lines:
        parts = [_tokens(str(text).replace("|", ""))]
    w = w * 0.985                                        # a line exactly as wide as its box would wrap again in the browser

    def wrap(px):
        rows = []
        for part in parts:
            cur = ""
            for tk in part:
                if FT.width(cur + tk.rstrip()) * px <= w or not cur:
                    cur += tk
                else:
                    rows.append(cur.rstrip())
                    cur = tk
            if cur:
                rows.append(cur.rstrip())
        return rows
    best = None
    for n_ in range(max(1, len(parts)), lines + 1):
        px = float(max_px)
        while px >= min_px:
            rows = wrap(px)
            if len(rows) <= n_ and all(FT.width(r) * px <= w for r in rows):
                break
            px -= 2
        if px >= min_px:
            if best is None:
                best = (px, rows)
            # fewer lines win unless one more line buys > 25 % more size
            if px > best[0] * 1.25:
                best = (px, rows)
    if best:
        px, rows = best
        if len(parts) == 1:
            even = _even_rows(parts[0], px, w, len(rows))
            if even:
                rows = even
        return px, rows
    px = float(min_px)
    rows = wrap(px)[:lines]
    last = rows[-1] if rows else ""
    while last and FT.width(last + "…") * px > w:
        last = last[:-1]
    rows[-1] = last.rstrip() + "…"
    return px, rows


def _card_face(X, it, w, h, P_, idx=None, lab_max=None, lab_min=None, img_frac=0.72):
    """inner html of a work card: picture + caption bar, or index + label."""
    txt = it.get("text") or ""
    med = it.get("media")
    lab_max = lab_max or (52 if P_ else 40)
    lab_min = lab_min or (44 if P_ else 34)
    if med:
        if txt:
            cap_h = max(lab_min * 1.5, h * (1 - img_frac))
            fpx, fl = C5._fit(txt, w - 36, min(lab_max, cap_h / 1.35), lab_min, 1)
            return (f'<img src="{C5._pic(X, med)}" alt="" style="height:{h - cap_h:.0f}px">'
                    f'<div class="lbl cap7" style="position:absolute; left:0; right:0; bottom:0; height:{cap_h:.0f}px; box-sizing:border-box; padding:0 18px; '
                    f'display:flex; align-items:center; font-size:{fpx:.0f}px; color:var(--card-fg); background:var(--card)">{K.hl_html(X, fl[0])}</div>')
        return f'<img src="{C5._pic(X, med)}" alt="">'
    ixs = ""
    top = 0
    if idx is not None:
        ipx = max(26, min(40, h * 0.16))
        ixs = f'<div class="ix" style="position:absolute; left:22px; top:16px; font-size:{ipx:.0f}px; color:var(--mark-card)">{idx:02d}</div>'
        top = ipx + 14
    fpx, fl = C5._fit(txt, w - 44, lab_max * 1.25, lab_min, 2, lh=1.18)
    return (ixs + f'<div class="dsp cap7" style="position:absolute; left:22px; right:22px; top:{top + 12:.0f}px; bottom:12px; display:flex; flex-direction:column; justify-content:center; '
            f'font-size:{fpx:.0f}px; color:var(--card-fg)">{C5._lines(X, fl)}</div>')


def _floor(X, y0):
    """9:16: a perspective floor grid from y0 to the bottom edge, so the picture runs off the frame."""
    W, H = X.W, X.H
    hgt = H - y0
    return (f'<div class="ab" style="top:{y0:.0f}px; width:{W}px; height:{hgt:.0f}px; overflow:hidden; perspective:700px; perspective-origin:50% 0; '
            f'-webkit-mask-image:linear-gradient(180deg, transparent, #000 30%); mask-image:linear-gradient(180deg, transparent, #000 30%)">'
            f'<div style="position:absolute; left:{-W:.0f}px; top:0; width:{W * 3}px; height:{hgt * 3:.0f}px; transform-origin:50% 0; transform:rotateX(62deg); '
            f'background-image:repeating-linear-gradient(90deg, color-mix(in srgb, var(--fg) 26%, transparent) 0 3px, transparent 3px 120px), '
            f'repeating-linear-gradient(0deg, color-mix(in srgb, var(--fg) 20%, transparent) 0 3px, transparent 3px 120px); '
            f'background-color:color-mix(in srgb, var(--fg) 4%, var(--bg))"></div></div>')


# ================================================================================================ vertigo
VERTIGO_JS = r"""(()=>{
const R=document.querySelector("__S__"); if(!R) return; const C=__CFG__;
const vs=[...R.querySelectorAll(".v7-view")], vg=R.querySelector(".v7-vig"), dc=R.querySelector(".v7-dust"), dx=dc?dc.getContext("2d"):null; const FG=(getComputedStyle(R).getPropertyValue("--fg")||"#888").trim();
const V={u:0, s:0};
const draw=()=>{ const fov=C.f0+(C.f1-C.f0)*V.u; const P=C.HH/Math.tan(fov*Math.PI/360);
  const w=Math.max(0,Math.min(1,(V.u-C.u0)/(1-C.u0)));
  const sw=Math.sin(V.s*1.3), sw2=Math.sin(V.s*0.9+0.6);
  vs.forEach((v,i)=>{ v.style.perspective=P.toFixed(1)+"px"; const b=C.b0[i]+C.b1[i]*w; v.style.filter=b>0.15?"blur("+b.toFixed(2)+"px)":"none";
    v.firstChild.style.transform="rotateY("+(C.sway*sw).toFixed(3)+"deg) rotateX("+(C.sway*0.5*sw2).toFixed(3)+"deg)"; });
  if(vg) vg.style.opacity=(0.25+0.6*w).toFixed(3);
  if(dc){ dx.setTransform(1,0,0,1,0,0); dx.clearRect(0,0,C.W,C.H); dx.fillStyle=FG; C.M.forEach(m=>{ let yy=(m[1]-m[2]*V.s*(1+1.6*w))%C.H; if(yy<0) yy+=C.H; const xx=m[0]+22*Math.sin(V.s*0.7+m[4]); dx.globalAlpha=m[5]*(0.5+0.5*w); dx.beginPath(); dx.arc(xx,yy,m[3],0,6.283); dx.fill(); }); dx.globalAlpha=1; } };
draw();
tl.fromTo(V,{s:0},{s:__D__,duration:__D__,ease:"none",immediateRender:false,onUpdate:draw},__T__);
__TW__
})();"""


def _windows(X, w, h, n, cw=46, ch=64):
    """a few lit windows (accent) on a facade, deterministic."""
    R = X.rand
    out = ""
    for _ in range(n):
        x = R.randrange(1, max(2, int(w // 170))) * 170 + 40
        y = R.randrange(1, max(2, int(h // 210))) * 210 + 50
        if x + cw < w and y + ch < h:
            out += f'<i style="position:absolute; left:{x}px; top:{y}px; width:{cw}px; height:{ch}px; background:var(--mark); opacity:.8"></i>'
    return out


def vertigo(X, cid, t, d, p):
    """滑动变焦 Vertigo: the subject (a text card or a cut-out picture) stays exactly the same size at z = 0 while the
    lens widens and the world behind it — a street of window walls in 9:16, a pillared hall and floor in 16:9 —
    stretches away (dir "in"), or narrows and the world looms closer (dir "out"). The background blurs as it warps;
    the move accelerates and stops hard with a short weighted tail, then the warp holds."""
    F = "vertigo"
    P_ = X.portrait
    W, H = X.W, X.H
    subj = p.get("subject") or p.get("text")
    if subj in (None, "") or isinstance(subj, (list, dict)):
        _err(F, "缺 `subject`：站在画面中间不变大小的主体——一句话（如「周围的一切都变了」）或一张抠像 / 照片路径")
    subj = str(subj)
    label = str(p.get("label") or "")
    di = str(p.get("dir") or "in")
    if di not in ("in", "out"):
        _err(F, f"`dir` 只能是 in（背景往后拉远）或 out（背景往前压过来），现在是 {di!r}")
    st = p.get("strength")
    if st in (None, ""):
        fa, fb = 30.0, 78.0
    elif isinstance(st, (list, tuple)) and len(st) == 2:
        try:
            fa, fb = sorted([float(st[0]), float(st[1])])
        except (TypeError, ValueError):
            _err(F, "`strength` 写一个广角度数（如 70）或两个视角 [35, 70]")
    else:
        try:
            fb = float(st)
        except (TypeError, ValueError):
            _err(F, "`strength` 写一个广角度数（如 70）或两个视角 [35, 70]")
        fa = 30.0
        if fb < fa:
            fa, fb = fb, fa
    if fa < 15 or fb > 100 or fb - fa < 10:
        _err(F, f"`strength` 的视角要在 15–100 度之间、两头至少差 10 度（现在 {fa:g}→{fb:g}）")
    f0, f1 = (fa, fb) if di == "in" else (fb, fa)
    dur = _num(F, p, "dur", 2.1, 1.2, 3.5)
    if d < dur + 1.0:
        dur = max(1.2, d - 1.0)
    G = A.frame(X, p)
    title = str(p.get("title") or "")
    head, hh = ("", 0)
    if title:
        head, hh = A.head(X, p, G["x0"], G["y0"], G["w"] * (1 if P_ else 0.6))

    # ---- the subject at z = 0 (screen px = css px for its whole life)
    cx = W / 2
    cy = 935.0 if P_ else 545.0 + hh * 0.3
    sub = ""
    if _is_media(subj):
        src = C5._pic(X, subj)
        bw, bh = (820, 760) if P_ else (900, 640)
        lpx, ll = C5._fit(label, bw, 56 if P_ else 46, 44 if P_ else 34, 2) if label else (0, [])
        if P_ and label:               # the picture's own title ends above the subtitle: a lower picture edge makes the room
            cut = max(0.0, cy + bh / 2 + 22 + lpx * 1.35 * len(ll) - 1285)
            bh -= cut
            cy -= cut / 2
        png = subj.lower().endswith((".png", ".webp", ".svg"))
        if png:
            sub = (f'<div class="ab v7-sub" style="left:{cx - bw / 2:.0f}px; top:{cy - bh / 2:.0f}px; width:{bw}px; height:{bh}px">'
                   f'<img src="{src}" alt="" style="width:100%; height:100%; object-fit:contain; filter:drop-shadow(0 30px 40px rgba(0,0,0,.45))"></div>')
        else:
            sub = (f'<div class="crd v7-sub" style="left:{cx - bw / 2:.0f}px; top:{cy - bh / 2:.0f}px; width:{bw}px; height:{bh}px; box-shadow:0 40px 90px rgba(0,0,0,.45)">'
                   f'<img src="{src}" alt=""></div>')
        sub_h = bh
        sub_bot = cy + bh / 2
        if label:
            sub += (f'<div class="lbl v7-lab" style="position:absolute; left:{cx - bw / 2:.0f}px; width:{bw}px; top:{sub_bot + 22:.0f}px; font-size:{lpx:.0f}px; '
                    f'text-align:center; color:var(--fg); text-shadow:0 2px 14px var(--bg)">{C5._lines(X, ll)}</div>')
    else:
        cw = 960.0 if P_ else 1300.0
        pad = 60.0 if P_ else 60.0
        iw = cw - 2 * pad
        val = p.get("value")
        unit = str(p.get("unit") or "")
        vpx = 0
        upx = 0
        unit_inline = True
        if val not in (None, ""):
            val = str(val)
            vmax, vmin = (340, 260) if P_ else (320, 160)
            nw = max(0.6, C5._num_w(val))
            if unit:
                upx, ul = _wrap_fit(unit, iw * 0.45, 96 if P_ else 90, 72 if P_ else 56, 1)
                uw = FT.width(ul[0]) * upx
                vpx = min(vmax, (iw - uw - 28) / nw)
                if vpx < vmin:
                    unit_inline = False
                    vpx = min(vmax, iw * 0.94 / nw)
                    upx, ul = _wrap_fit(unit, iw, 110 if P_ else 96, 72 if P_ else 56, 1)
            else:
                vpx = min(vmax, iw * 0.94 / nw)
        tmax = (130 if P_ else 110) if vpx else (170 if P_ else 150)
        tpx, tl_ = _wrap_fit(subj, iw, tmax, 96 if P_ else 72, 2 if vpx else 3, lh=1.12)
        lpx, ll = (0, [])
        if label:
            lpx, ll = _wrap_fit(label, iw, 56 if P_ else 46, 44 if P_ else 34, 2, lh=1.25)
        content = (vpx * 1.0 + 22 + (0 if unit_inline or not unit else upx * 1.2 + 10) if vpx else 0) + tpx * 1.12 * len(tl_) + (lpx * 1.25 * len(ll) + 26 if label else 0)
        ch = max(630.0 if P_ else 690.0, content + 2 * pad + 20)
        sub_h = ch
        x0 = cx - cw / 2
        y0 = cy - ch / 2
        y = (ch - content) / 2
        inner = f'<i class="v7-bar" style="position:absolute; left:{pad:.0f}px; top:{max(24, y - 30):.0f}px; width:140px; height:12px; background:var(--mark-card); transform-origin:0 50%"></i>'
        if vpx:
            inner += (f'<div class="num v7-val" style="position:absolute; left:{pad:.0f}px; top:{y:.0f}px; font-size:{vpx:.0f}px; color:var(--mark-card); line-height:1">{X.rich(val)}'
                      + (f'<span class="dsp" style="font-size:{upx:.0f}px; margin-left:24px; color:var(--card-fg); letter-spacing:0">{X.rich(ul[0])}</span>' if unit and unit_inline else "")
                      + '</div>')
            y += vpx + 22
            if unit and not unit_inline:
                inner += f'<div class="dsp" style="position:absolute; left:{pad:.0f}px; top:{y:.0f}px; font-size:{upx:.0f}px; color:var(--card-fg)">{X.rich(ul[0])}</div>'
                y += upx * 1.2 + 10
        inner += (f'<div class="dsp" style="position:absolute; left:{pad:.0f}px; right:{pad:.0f}px; top:{y:.0f}px; font-size:{tpx:.0f}px; line-height:1.12; color:var(--card-fg)">{C5._lines(X, tl_)}</div>')
        y += tpx * 1.12 * len(tl_) + 26
        if label:
            inner += (f'<div class="lbl v7-lab" style="position:absolute; left:{pad:.0f}px; right:{pad:.0f}px; top:{y:.0f}px; font-size:{lpx:.0f}px; '
                      f'color:color-mix(in srgb, var(--card-fg) 66%, var(--card))">{C5._lines(X, ll)}</div>')
        inner += ('<i class="v7-sh" style="position:absolute; top:-20%; left:0; width:38%; height:140%; pointer-events:none; '
                  'background:linear-gradient(100deg, transparent 0%, rgba(255,255,255,.28) 50%, transparent 100%); transform:translateX(-120%) skewX(-12deg)"></i>')
        sub = (f'<div class="crd v7-sub" style="left:{x0:.0f}px; top:{y0:.0f}px; width:{cw:.0f}px; height:{ch:.0f}px; '
               f'background:color-mix(in srgb, var(--card) 74%, transparent); -webkit-backdrop-filter:blur(7px); backdrop-filter:blur(7px); '
               f'box-shadow:0 50px 110px rgba(0,0,0,.5), 0 8px 20px rgba(0,0,0,.25)">{inner}</div>')
    # ---- the world behind (coordinates relative to the subject centre; z < 0 away from the lens)
    wall = ("background-color:color-mix(in srgb, var(--fg) 20%, var(--bg)); "
            "background-image:repeating-linear-gradient(90deg, color-mix(in srgb, var(--fg) 58%, transparent) 0 7px, transparent 7px 170px), "
            "repeating-linear-gradient(0deg, color-mix(in srgb, var(--fg) 40%, transparent) 0 6px, transparent 6px 210px);")
    grid = ("background-image:repeating-linear-gradient(90deg, color-mix(in srgb, var(--fg) 52%, transparent) 0 6px, transparent 6px 260px), "
            "repeating-linear-gradient(0deg, color-mix(in srgb, var(--fg) 40%, transparent) 0 6px, transparent 6px 320px); "
            "background-color:color-mix(in srgb, var(--fg) 10%, var(--bg));")
    mid = ""
    far = ""
    if P_:
        HH = H / 2.0
        znear = 800.0
        L = 12000.0
        fy = 760.0                                   # floor level (screen y 1695 at z = 0)
        wh = 4600.0
        for side in (-1, 1):
            xw = 640.0 * side
            mid += (f'<div class="v7-pl" style="width:{L:.0f}px; height:{wh:.0f}px; transform:translate3d({xw:.0f}px,{fy - wh:.0f}px,{znear:.0f}px) rotateY(90deg); {wall}">'
                    f'{_windows(X, L, wh, 26)}</div>')
        mid += (f'<div class="v7-pl" style="width:1280px; height:{L:.0f}px; transform:translate3d(-640px,{fy:.0f}px,{znear:.0f}px) rotateX(-90deg); {grid}"></div>')
        mid += (f'<div class="v7-pl" style="width:1280px; height:{L:.0f}px; transform:translate3d(-640px,{fy - wh:.0f}px,{znear:.0f}px) rotateX(-90deg); {grid}"></div>')
        # towers standing in the street behind the subject (faces toward the lens)
        R = X.rand
        for k, z in enumerate((-2600, -4300, -6200, -8200)):
            side = -1 if k % 2 == 0 else 1
            tw_ = R.uniform(300, 420)
            th_ = R.uniform(2600, 3600)
            x = side * R.uniform(140, 420) - tw_ / 2
            mid += (f'<div class="v7-pl" style="width:{tw_:.0f}px; height:{th_:.0f}px; transform:translate3d({x:.0f}px,{fy - th_:.0f}px,{z}px); {wall} '
                    f'box-shadow:inset 0 0 0 6px color-mix(in srgb, var(--fg) 30%, transparent)">{_windows(X, tw_, th_, 5)}</div>')
        zb = -11000.0
        bw_, bh_ = 9000.0, 14000.0
        far += (f'<div class="v7-pl" style="width:{bw_:.0f}px; height:{bh_:.0f}px; transform:translate3d({-bw_ / 2:.0f}px,{-bh_ / 2 - 1500:.0f}px,{zb:.0f}px); '
                f'background:radial-gradient(ellipse 22% 14% at 50% 62%, color-mix(in srgb, var(--mark) 55%, var(--bg)), transparent 70%), '
                f'linear-gradient(180deg, var(--bg) 0%, color-mix(in srgb, var(--fg) 10%, var(--bg)) 62%, color-mix(in srgb, var(--fg) 6%, var(--bg)) 100%)"></div>')
    else:
        HH = H / 2.0
        znear = 300.0
        L = 14000.0
        fy = 360.0
        mid += (f'<div class="v7-pl" style="width:8000px; height:{L:.0f}px; transform:translate3d(-4000px,{fy:.0f}px,{znear:.0f}px) rotateX(-90deg); {grid}"></div>')
        R = X.rand
        z = 150.0
        k = 0
        while z > -10500:
            for side in (-1, 1):
                pw_ = 150.0
                ph_ = 1500.0
                x = side * 860.0 - pw_ / 2
                mid += (f'<div class="v7-pl" style="width:{pw_:.0f}px; height:{ph_:.0f}px; transform:translate3d({x:.0f}px,{fy - ph_:.0f}px,{z:.0f}px); '
                        f'background:linear-gradient(90deg, color-mix(in srgb, var(--fg) 55%, var(--bg)), color-mix(in srgb, var(--fg) 30%, var(--bg))); '
                        f'box-shadow:inset 0 0 0 4px color-mix(in srgb, var(--fg) 36%, transparent)"></div>')
            # a lintel beam across every other pair: horizontal lines that swing with the warp too
            if k % 2 == 0:
                mid += (f'<div class="v7-pl" style="width:1870px; height:70px; transform:translate3d(-935px,{fy - 1500:.0f}px,{z:.0f}px); '
                        f'background:color-mix(in srgb, var(--fg) 34%, var(--bg)); box-shadow:inset 0 -8px 0 var(--mark)"></div>')
            z -= 1100.0
            k += 1
        zb = -12000.0
        bw_, bh_ = 16000.0, 9000.0
        far += (f'<div class="v7-pl" style="width:{bw_:.0f}px; height:{bh_:.0f}px; transform:translate3d({-bw_ / 2:.0f}px,{fy - bh_ * 0.62:.0f}px,{zb:.0f}px); '
                f'background:radial-gradient(ellipse 9% 12% at 50% 58%, color-mix(in srgb, var(--mark) 70%, var(--bg)), transparent 70%), '
                f'linear-gradient(180deg, var(--bg) 0%, color-mix(in srgb, var(--fg) 12%, var(--bg)) 62%, color-mix(in srgb, var(--fg) 5%, var(--bg)) 62.2%, var(--bg) 100%)"></div>')
    bgimg = p.get("bg")
    if bgimg:
        lst = bgimg if isinstance(bgimg, (list, tuple)) else [bgimg]
        for j, b in enumerate(lst[:4]):
            if not _is_media(b):
                _err(F, "`bg` 写一张图片路径，或几张由远到近的分层图片")
            zz = -11000 + j * 2600
            sc = (P_ and 1.0) or 1.0
            bw2 = 9000 if P_ else 16000
            bh2 = bw2 * (16 / 9 if P_ else 9 / 16)
            far += (f'<div class="v7-pl" style="width:{bw2:.0f}px; height:{bh2:.0f}px; transform:translate3d({-bw2 / 2:.0f}px,{-bh2 / 2:.0f}px,{zz:.0f}px)">'
                    f'<img src="{C5._pic(X, b)}" alt="" style="width:100%; height:100%; object-fit:{"cover" if j == 0 else "contain"}; opacity:{1 if j == 0 else .95}"></div>')
    # the subject's contact shadow on the floor
    mid += (f'<div class="v7-pl" style="width:{(960 if P_ else 1300) * 0.9:.0f}px; height:260px; transform:translate3d({-(960 if P_ else 1300) * 0.45:.0f}px,{fy:.0f}px,130px) rotateX(-90deg); '
            f'background:radial-gradient(ellipse 50% 50% at 50% 50%, rgba(0,0,0,.42), transparent 70%)"></div>')
    po = f"perspective-origin:{cx:.0f}px {cy:.0f}px"
    views = (f'<div class="v7-view" style="width:{W}px; height:{H}px; {po}"><div class="v7-w" style="left:{cx:.0f}px; top:{cy:.0f}px">{far}</div></div>'
             f'<div class="v7-view" style="width:{W}px; height:{H}px; {po}"><div class="v7-w" style="left:{cx:.0f}px; top:{cy:.0f}px">{mid}</div></div>')
    vig = (f'<div class="v7-vig ab" style="width:{W}px; height:{H}px; background:radial-gradient(ellipse 70% 62% at 50% {cy / H * 100:.0f}%, transparent 50%, '
           f'rgba(0,0,0,.55) 100%)"></div>')
    dust = f'<canvas class="f7c v7-dust" width="{W}" height="{H}"></canvas>'
    _css(X)
    body, pal = _body(X, p, f'<div class="x7-root ab" data-layout-allow-occlusion style="width:{W}px; height:{H}px">{views}{vig}{dust}{sub}</div>{head}', "vt7")
    s, k_ = A.stage(X, cid, t, d, p, body)
    sv = f"{s} .vt7"
    if head:
        A.head_in(X, sv, t, k_)
    key = C5._key_time(X, p, t, d, subj if not _is_media(subj) else label, 0.66, lo=min(dur + 0.45, d * 0.8), hi=0.7)
    a = key - dur
    u0 = 0.05
    u1 = u0 + 0.8 * (1 - u0)
    tw = []
    tw.append(f'tl.fromTo(V,{{u:0}},{{u:{u0},duration:{max(0.2, a - t):.3f},ease:"sine.inOut",immediateRender:false,onUpdate:draw}},{t:.3f});')
    tw.append(f'tl.fromTo(V,{{u:{u0}}},{{u:{u1:.4f},duration:{dur * 0.8:.3f},ease:"power2.in",immediateRender:false,onUpdate:draw}},{a:.3f});')
    tw.append(f'tl.fromTo(V,{{u:{u1:.4f}}},{{u:1,duration:{dur * 0.2:.3f},ease:"power2.out",immediateRender:false,onUpdate:draw}},{a + dur * 0.8:.3f});')
    if key + 0.5 < t + d - 0.1:
        tw.append(f'tl.fromTo(V,{{u:1}},{{u:1.08,duration:{t + d - key - 0.5:.3f},ease:"sine.inOut",immediateRender:false,onUpdate:draw}},{key + 0.5:.3f});')
    R2 = X.rand
    motes = [[round(R2.uniform(0, W), 1), round(R2.uniform(0, H), 1), round(R2.uniform(18, 70), 1), round(R2.uniform(1.5, 4.5), 2), round(R2.uniform(0, 6.28), 2), round(R2.uniform(0.15, 0.5), 2)] for _ in range(54)]
    cfg = {"f0": f0, "f1": f1, "HH": HH, "u0": u0, "b0": [1.0, 0.3], "b1": [3.6, 2.6], "sway": 0.6, "M": motes, "W": W, "H": H}
    X.tw(VERTIGO_JS.replace("__S__", sv).replace("__CFG__", A.js(cfg)).replace("__D__", f"{d:.3f}").replace("__T__", f"{t:.3f}").replace("__TW__", "".join(tw)))
    X.tw(f'tl.fromTo("{sv} .v7-sub", {{y:70, opacity:0}}, {{y:0, opacity:1, duration:0.55, ease:"expo.out", immediateRender:true}}, {t + 0.08:.3f});')
    X.tw(f'tl.fromTo("{sv} .v7-lab", {{clipPath:"inset(0 100% 0 0)"}}, {{clipPath:"inset(0 -2% 0 0)", duration:0.55, ease:"power3.out", immediateRender:true}}, {key + 0.15:.3f});')
    X.tw(f'tl.fromTo("{sv} .v7-sh", {{xPercent:-120}}, {{xPercent:300, duration:1.1, ease:"power2.inOut", immediateRender:false}}, {key + 0.55:.3f});')
    if key + 2.4 < t + d - 0.4:
        X.tw(f'tl.fromTo("{sv} .v7-sh", {{xPercent:-120}}, {{xPercent:300, duration:1.1, ease:"power2.inOut", immediateRender:false}}, {key + 2.0:.3f});')
    X.tw(f'tl.fromTo("{sv} .v7-val", {{scale:1}}, {{keyframes:[{{scale:1.04, duration:0.1, ease:"power2.out"}}, {{scale:1, duration:0.4, ease:"back.out(3)"}}], transformOrigin:"0% 80%", immediateRender:false}}, {key:.3f});')
    X.tw(f'tl.fromTo("{sv} .v7-bar", {{scaleX:0}}, {{scaleX:1, duration:0.45, ease:"expo.out", immediateRender:true}}, {key:.3f});')
    _exit(X, sv, t, d)
    X.sfx(a, "whoosh_soft", 0.45)
    X.sfx(key, "hit", 0.45, at="hit")


# ================================================================================================ orbit_select
ORBIT_JS = r"""(()=>{
const R=document.querySelector("__S__"); if(!R) return; const C=__CFG__; const PORT=C.PORT, W=C.W, H=C.H;
const cs=[...R.querySelectorAll(".o7-c")], sh=[...R.querySelectorAll(".o7-sh")], vl=cs.map(e=>e.querySelector(".veil")), lb=cs.map(e=>[...e.querySelectorAll(".cap7,.ix,.num,.lbl,.dsp,.r7-tx")]);
__GATE__
const V={s:0, L:0, D:0, ins:C.ins0.slice()};
const TAU=Math.PI*2;
const prog=(tt)=>{ const a=C.a, c=C.c, b=Math.max(0,C.key-C.t0-a-c); const v=C.TH/(a/2+b+c/2); const x=tt-C.t0;
  if(x<=0) return 0; if(x<a) return v*x*x/(2*a); if(x<a+b) return v*a/2+v*(x-a); const y=x-a-b; if(y<c) return v*a/2+v*b+v*(y-y*y/(2*c)); return C.TH; };
const post=(tt)=>{ const y=tt-C.key; if(y<=0) return 0; if(y<0.9) return C.ws*y*y/1.8; return C.ws*(y-0.45); };
const draw=()=>{ const tt=C.t+V.s; const base=-C.pick*TAU/C.N - C.TH + prog(tt);
  cs.forEach((e,i)=>{ const isP=(i===C.pick); let th=base+i*TAU/C.N; if(!isP) th+=post(tt); if(isP&&tt>=C.key) th=0;
    const k=V.ins[i]; const rr=1.35-0.35*k; const c=Math.cos(th);
    const x=C.cx+C.rx*rr*Math.sin(th), y=C.cy+C.ry*rr*c;
    let s=C.smin+(1-C.smin)*(c+1)/2; let yy=y;
    if(isP){ s*=1+(C.bigS-1)*V.L; yy=y+(C.landY-y)*V.L; }
    const bl=isP?1.5*(1-c)*(1-V.L):1.5*(1-c);
    let o=Math.min(1,k*1.4); if(!isP) o*=1-0.6*V.D;
    e.style.transform="translate("+(x-C.cw/2).toFixed(1)+"px,"+(yy-C.ch/2).toFixed(1)+"px) scale("+s.toFixed(4)+")";
    e.style.opacity=o.toFixed(3); e.style.zIndex=isP&&V.L>0.01?300:(100+Math.round(c*40)+(c>0?2:0));
    e.style.filter=bl>0.2?"blur("+bl.toFixed(2)+"px)":"none";
    if(vl[i]) vl[i].style.opacity=((1-c)/2*0.5).toFixed(3);
    if(isP){ const L=V.L; e.style.boxShadow="0 "+(30-14*L).toFixed(0)+"px "+(60-40*L).toFixed(0)+"px rgba(0,0,0,"+(0.32+0.25*L).toFixed(2)+"), 0 0 0 "+(6*L).toFixed(1)+"px var(--mark)"; }
    const hw=C.cw*s/2, hh=C.ch*s/2; const go=gate(x-hw+10,yy-hh,x+hw-10,yy+hh); lb[i].forEach(z=>{z.style.opacity=go.toFixed(3); z.style.visibility=go<0.02?"hidden":"";});
    const g=sh[i]; if(g){ g.style.transform="translate("+(x-C.cw*0.42*s).toFixed(1)+"px,"+(y+C.ch*s*0.5+C.sg-14).toFixed(1)+"px) scale("+s.toFixed(3)+")";
      g.style.opacity=(o*(isP?0.35+0.4*V.L:0.3)).toFixed(3); g.style.filter="blur("+(isP?14-9*V.L:12).toFixed(1)+"px)"; g.style.zIndex=99+Math.round(c*40)-1; } });
};
draw();
tl.fromTo(V,{s:0},{s:__D__,duration:__D__,ease:"none",immediateRender:false,onUpdate:draw},__T__);
__TW__
})();"""


def orbit_select(X, cid, t, d, p):
    """环绕选中 Orbit Select: 5–9 upright cards orbit a centre object on a tilted ellipse (vertical radius 56 % of the
    horizontal); scale 0.7–1.0 and blur 0–3 px follow depth, and the cards behind the centre really pass behind it
    (z-order swaps at the midline). The orbit decelerates so the chosen card arrives at front centre on the cue;
    it lifts toward the lens with a sharpened shadow and an accent ring while the rest drop to 40 % and keep turning."""
    F = "orbit_select"
    P_ = X.portrait
    W, H = X.W, X.H
    items = C5._items(F, p, "items", 5, 9, "5–9 张卡片：文字或 {text, media}")
    if len(items) < 5:
        _err(F, f"`items` 要 5–9 张卡片（现在 {len(items)} 张），如 [\"选题\", \"脚本\", …] 或 [{{\"text\": \"名字\", \"media\": 图片}}]")
    n = len(items)
    pick = _idx(F, p, "pick", n, 0)
    center = p.get("center")
    if center in (None, ""):
        _err(F, "缺 `center`：轨道中间的数字或一两个字（如 \"26\"）")
    center = str(center)
    unit = str(p.get("unit") or "")
    label = str(p.get("label") or "")
    turns = _num(F, p, "turns", 0.6, 0.2, 2.0)
    G = A.frame(X, p)
    title = str(p.get("title") or "")
    head, hh = ("", 0)
    if title:
        head, hh = A.head(X, p, G["x0"], G["y0"], G["w"] if P_ else 560)
    if P_:
        cx, cy, rx = 540.0, 1125.0, 430.0
        ry = 625.0
        cw, ch = 440.0, 240.0
        blk_bot = 1060.0
        nmax, nmin = 330, 290
        tw_ = 900.0
        lift = 0.0
        smin, big_s, land_y = 0.45, 760.0 / 440.0, 1110.0
    else:
        cx, cy, rx = 960.0, 505.0, 640.0
        ry = 320.0                     # the card in front and its name end above the subtitle
        cw, ch = 300.0, 200.0
        blk_bot = 600.0
        nmax, nmin = 260, 160
        tw_ = 760.0
        lift = 46.0
        smin, big_s, land_y = 0.7, 1.06, cy + ry - 16.0
    has_media = any(it["media"] for it in items)
    # ---- centre object: label / number / unit, standing on the ellipse centre so the back arc runs behind it
    is_num = C5._parse_num(center) is not None
    if is_num:
        npx = min(nmax, tw_ / max(0.6, C5._num_w(center)))
        nl = [center]
    else:
        npx, nl = C5._fit(center, tw_, nmax * 0.62, 96 if P_ else 80, 2, lh=1.1)
    upx, ul = (0, [])
    if unit:
        upx, ul = C5._fit(unit, tw_, 70 if P_ else 60, 44 if P_ else 34, 1)
    lpx, ll = (0, [])
    if label:
        lpx, ll = C5._fit(label, tw_, 54 if P_ else 46, 44 if P_ else 34, 2)
    nh_ = npx * (1.0 if is_num else 1.1) * len(nl)
    tot = (lpx * 1.25 * len(ll) + 18 if label else 0) + nh_ + (upx * 1.25 + 12 if unit else 0)
    y = blk_bot - tot
    if P_:
        y = 410.0 - (lpx * 1.25 * len(ll) + 18 if label else 0)
    top_lim = (G["y0"] + hh + 10) if title else (G["y0"] + 4)
    if y < top_lim:
        y = top_lim
    cen = ""
    if label:
        cen += f'<div class="lbl" style="position:absolute; left:{cx - tw_ / 2:.0f}px; width:{tw_:.0f}px; top:{y:.0f}px; font-size:{lpx:.0f}px; text-align:center; color:var(--muted)">{C5._lines(X, ll)}</div>'
        y += lpx * 1.25 * len(ll) + 18
    cls = "num" if is_num else "dsp"
    cen += (f'<div class="{cls} o7-n" style="position:absolute; left:{cx - tw_ / 2:.0f}px; width:{tw_:.0f}px; top:{y:.0f}px; font-size:{npx:.0f}px; text-align:center; '
            f'color:var(--fg); text-shadow:0 20px 50px color-mix(in srgb, var(--bg) 70%, transparent); line-height:{1.0 if is_num else 1.1}">{C5._lines(X, nl)}</div>')
    y += nh_
    if unit:
        y += 12
        cen += f'<div class="dsp" style="position:absolute; left:{cx - tw_ / 2:.0f}px; width:{tw_:.0f}px; top:{y:.0f}px; font-size:{upx:.0f}px; text-align:center; color:var(--mark)">{X.rich(ul[0])}</div>'
    cen = f'<div class="o7-cen ab" style="width:{W}px; height:{H}px; z-index:100">{cen}</div>'
    # ---- the ring: back half under the centre, front half over it; floor rings to the bottom edge
    def arc(k, half):
        a_ = rx * k
        b_ = ry * k
        if half == "back":
            return f'M {cx - a_:.1f} {cy:.1f} A {a_:.1f} {b_:.1f} 0 0 1 {cx + a_:.1f} {cy:.1f}'
        return f'M {cx + a_:.1f} {cy:.1f} A {a_:.1f} {b_:.1f} 0 0 1 {cx - a_:.1f} {cy:.1f}'
    floor = ""
    rings_k = ((1.35, .30), (1.75, .2), (2.3, .13)) if P_ else ((1.4, .34), (1.85, .26), (2.4, .19), (3.1, .13), (4.0, .09))
    for k, op in rings_k:
        floor += f'<ellipse cx="{cx:.0f}" cy="{cy + 40 * k:.0f}" rx="{rx * k:.0f}" ry="{ry * (k if not P_ else 1 + (k - 1) * 0.4):.0f}" fill="none" stroke="var(--fg)" stroke-opacity="{op}" stroke-width="3"/>'
    pcy, prx, pry = (720.0, 380.0, 120.0) if P_ else (cy, rx * 0.7, ry * 0.4)
    ped = (f'<div class="ab" style="left:{cx - prx:.0f}px; top:{pcy - pry:.0f}px; width:{prx * 2:.0f}px; height:{pry * 2:.0f}px; z-index:98; '
           f'background:radial-gradient(ellipse 50% 50% at 50% 50%, color-mix(in srgb, var(--mark) 34%, transparent), transparent 72%)"></div>')
    rings = (f'<svg class="f7s o7-fl" width="{W}" height="{H}" style="z-index:4">{floor}</svg>'
             f'<svg class="f7s o7-rb" width="{W}" height="{H}" style="z-index:20"><path d="{arc(1, "back")}" fill="none" stroke="var(--fg)" stroke-opacity=".35" stroke-width="4" stroke-dasharray="10 14"/></svg>'
             f'<svg class="f7s o7-rf" width="{W}" height="{H}" style="z-index:101"><path d="{arc(1, "front")}" fill="none" stroke="var(--mark)" stroke-opacity=".8" stroke-width="5"/></svg>')
    # ---- cards
    cards = ""
    shadows = ""
    lab_h = 0
    for i, it in enumerate(items):
        face = _card_face(X, it, cw, ch, P_, idx=None if it["media"] else i + 1, lab_max=(54 if P_ else 40))
        cards += (f'<div class="crd o7-c" style="width:{cw:.0f}px; height:{ch:.0f}px; transform-origin:50% 50%; box-shadow:0 30px 60px rgba(0,0,0,.32)">{face}'
                  f'<div class="veil" style="opacity:0"></div></div>')
        shadows += f'<div class="ab o7-sh" style="width:{cw * 0.84:.0f}px; height:28px; border-radius:50%; background:rgba(0,0,0,.9)"></div>'
    lab_h = (ch * 0.3) if has_media else ch * 0.7
    _css(X)
    inner = f'<div class="x7-root ab" data-layout-allow-occlusion style="width:{W}px; height:{H}px">{rings}{ped}{cen}{shadows}{cards}</div>{head}'
    body, pal = _body(X, p, inner, "ob7")
    s, k_ = A.stage(X, cid, t, d, p, body)
    sv = f"{s} .ob7"
    if head:
        A.head_in(X, sv, t, k_)
    say = items[pick]["text"] or center
    key = C5._key_time(X, p, t, d, say, 0.55, lo=min(2.0, d * 0.6), hi=0.9)
    t0 = t + 0.05
    span = key - t0
    c_ = min(1.0, span * 0.45)
    a_ = min(0.3, span * 0.15)
    cfg = {"PORT": 1 if P_ else 0, "W": W, "H": H, "N": n, "pick": pick, "cx": cx, "cy": cy, "rx": rx, "ry": ry, "cw": cw, "ch": ch,
           "t": t, "t0": t0, "key": key, "a": a_, "c": c_, "TH": turns * 2 * math.pi, "ws": 0.17, "lift": lift, "smin": smin, "bigS": big_s, "landY": land_y, "lh": lab_h, "sg": 18 if P_ else 14,
           "ins0": [0] * n}
    tw = []
    for i in range(n):
        tw.append(f'tl.fromTo(V.ins,{{{i}:0}},{{{i}:1,duration:0.6,ease:"expo.out",immediateRender:false,onUpdate:draw}},{t + 0.05 + 0.05 * i:.3f});')
    tw.append(f'tl.fromTo(V,{{L:0}},{{L:1,duration:0.5,ease:"back.out(2)",immediateRender:false,onUpdate:draw}},{key:.3f});')
    tw.append(f'tl.fromTo(V,{{D:0}},{{D:1,duration:0.4,ease:"power2.out",immediateRender:false,onUpdate:draw}},{key + 0.05:.3f});')
    js = (ORBIT_JS.replace("__S__", sv).replace("__CFG__", A.js(cfg)).replace("__GATE__", GATEJS).replace("__D__", f"{d:.3f}")
          .replace("__T__", f"{t:.3f}").replace("__TW__", "".join(tw)))
    X.tw(js)
    X.tw(f'tl.fromTo("{sv} .o7-cen", {{y:50, opacity:0}}, {{y:0, opacity:1, duration:0.55, ease:"expo.out", immediateRender:true}}, {t + 0.12:.3f});')
    X.tw(f'tl.fromTo("{sv} .o7-rb path, {sv} .o7-rf path", {{opacity:0}}, {{opacity:1, duration:0.5, ease:"power2.out", immediateRender:true}}, {t + 0.05:.3f});')
    X.tw(f'tl.fromTo("{sv} .o7-fl", {{opacity:0, y:40}}, {{opacity:1, y:0, duration:0.7, ease:"power3.out", immediateRender:true}}, {t + 0.05:.3f});')
    X.tw(f'tl.fromTo("{sv} .o7-n", {{scale:1}}, {{keyframes:[{{scale:1.05, duration:0.12, ease:"power2.out"}}, {{scale:1, duration:0.4, ease:"back.out(3)"}}], immediateRender:false}}, {key:.3f});')
    _exit(X, sv, t, d)
    X.sfx(t0 + 0.1, "whoosh_soft", 0.35)
    X.sfx(key, "hit", 0.45, at="hit")


# ================================================================================================ spiral_gather
SPIRAL_JS = r"""(()=>{
const R=document.querySelector("__S__"); if(!R) return; const C=__CFG__; const PORT=C.PORT, W=C.W, H=C.H;
const cs=[...R.querySelectorAll(".s7-i")], lbs=cs.map(e=>[...e.querySelectorAll(".lbl")]), hero=R.querySelector(".s7-h"), htx=[...R.querySelectorAll(".s7-h .lbl, .s7-h .dsp")], cv=R.querySelector("canvas.f7c"), ctx=cv.getContext("2d"), gl=R.querySelector(".s7-gl"), gd=R.querySelector(".s7-gd");
const css=getComputedStyle(R); const MARK=(css.getPropertyValue("--mark")||"#e33").trim();
__SMOOTH__
__GATE__
const V={s:0, G:0, Tr:1, ins:C.ins0.slice()};
const N=C.N;
const prog=(i,tt)=>{ const u=Math.max(0,Math.min(1,(tt-C.st[i])/C.T)); return u; };
const pos=(i,tt)=>{ const u=prog(i,tt); const e=Math.pow(u,1.7); const th=C.ph[i]+C.w0*(tt-C.t)+C.TH*e; const r=C.r[i]*(1-e)*(1+0.12*(1-C.inA(i,tt)));
  let x=C.cx+r*Math.cos(th), y=C.cy+r*Math.sin(th)*C.sy; const F=C.F[i]; let k=0;
  if(F){ k=sst(0.55,1,u); x+=(F[0]+3*Math.sin(tt*1.1+i)-x)*k; y+=(F[1]+2.5*Math.cos(tt*0.9+i*1.7)-y)*k; }
  return [x, y, th, u, e, k]; };
C.inA=(i,tt)=>Math.max(0,Math.min(1,(tt-(C.t+0.05+0.025*i))/0.5));
const rot=(i,tt)=>{ const a=pos(i,tt), b=pos(i,tt+1/120); let ang=Math.atan2(b[1]-a[1],b[0]-a[0]); const ref=a[2]+Math.PI/2; ang+=2*Math.PI*Math.round((ref-ang)/(2*Math.PI));
  const deg=ang*180/Math.PI; const fin=360*Math.round(deg/360); const F=C.F[i];
  if(F){ const k2=sst(0.55,1,a[3]); return deg+(fin+F[2]+1.2*Math.sin(tt*0.8+i)-deg)*k2; }
  const k=sst(0.85,1,a[3]); return deg+(fin-deg)*k; };
const draw=()=>{ const tt=C.t+V.s; ctx.setTransform(1,0,0,1,0,0); ctx.clearRect(0,0,W,H);
  let absorbed=0; 
  for(let i=0;i<N;i++){ const isH=(i===N-1); const el=isH?hero:cs[i]; const q=pos(i,tt); const u=q[3]; if(u>=0.9&&!isH) absorbed++;
    const ina=C.inA(i,tt); let a=Math.min(1,ina*1.3);
    let sc=(0.38+0.62*Math.pow(1-q[4],0.8)); if(!isH&&C.F[i]) sc+=(C.F[i][3]-sc)*q[5];
    // trail: the last 8 frames of the same path, in 32 short pieces (a curve, never a polygon)
    if(V.Tr>0.01&&u>0&&a>0.02){ ctx.lineCap="butt"; let p0=q; for(let j=1;j<=32;j++){ const p1=pos(i,tt-j/120); ctx.globalAlpha=0.4*Math.pow(1-(j-1)/32,1.6)*V.Tr*a*Math.pow(1-q[4],0.7)*(1-q[5]); ctx.strokeStyle=MARK; ctx.lineWidth=Math.max(1.5,(PORT?12:10)*sc*(1-j/36)); const dx=p0[0]-p1[0], dy=p0[1]-p1[1], L=Math.hypot(dx,dy)||1; ctx.beginPath(); ctx.moveTo(p0[0]+dx/L*0.6,p0[1]+dy/L*0.6); ctx.lineTo(p1[0],p1[1]); ctx.stroke(); p0=p1; } }
    const r=rot(i,tt);
    if(isH){ const s0=C.tw*(0.38+0.62*Math.pow(1-q[4],0.8))/C.hw; const g=V.G; const s=s0+(1-s0)*g; el.style.transform="translate("+(q[0]-C.hw/2).toFixed(1)+"px,"+(q[1]-C.hh/2).toFixed(1)+"px) rotate("+(r*(1-Math.min(1,g*2))).toFixed(2)+"deg) scale("+s.toFixed(4)+")"; const ht=Math.max(0,Math.min(1,(g-0.25)*2.5)); htx.forEach(z=>{z.style.opacity=ht.toFixed(3); z.style.visibility=ht<0.02?"hidden":"";}); el.style.opacity=a.toFixed(3); }
    else { el.style.transform="translate("+(q[0]-C.tw/2).toFixed(1)+"px,"+(q[1]-C.th/2).toFixed(1)+"px) rotate("+r.toFixed(2)+"deg) scale("+sc.toFixed(4)+")"; el.style.opacity=a.toFixed(3); el.style.visibility=a<0.01?"hidden":""; el.style.zIndex=C.F[i]?C.F[i][4]:10+Math.round(sc*20); const hb=C.tw*sc*0.6; const go=gate(q[0]-hb,q[1]-hb,q[0]+hb,q[1]+hb); lbs[i].forEach(z=>{z.style.opacity=go.toFixed(3); z.style.visibility=go<0.02?"hidden":"";}); }
  }
  ctx.globalAlpha=1;
  const f=absorbed/Math.max(1,N-1); if(gl){ gl.style.opacity=(Math.min(1,f*1.5)*0.7*(1-0.5*V.G)).toFixed(3); gl.style.transform="translate(-50%,-50%) scale("+(0.5+0.9*f+0.3*V.G).toFixed(3)+")"; }
  if(gd) gd.style.opacity=(0.42*(1-0.35*V.G)).toFixed(3);
};
draw();
tl.fromTo(V,{s:0},{s:__D__,duration:__D__,ease:"none",immediateRender:false,onUpdate:draw},__T__);
__TW__
})();"""


def spiral_gather(X, cid, t, d, p):
    """旋涡收集 Spiral Gather: 12–30 thumbnails (pictures or word chips) start on the outer turns of an Archimedean
    spiral (taller than wide in 9:16) and travel inward, angular speed rising as the radius shrinks, each leaving an
    8-frame accent trail. They turn with the spiral's tangent but straighten in the last 15 % of their path. Each one
    is absorbed into a centre glow; the last one lands square and grows into the hero card (2 % overshoot) while all
    trails vanish together."""
    F = "spiral_gather"
    P_ = X.portrait
    W, H = X.W, X.H
    src = None
    for k in ("images", "labels", "items"):
        if p.get(k) not in (None, "", []):
            src = k
            break
    if not src:
        _err(F, "缺 `images` 或 `labels`：旋进中心的那些小图 / 词（至少 3 个，不够 `count` 会轮流重复）")
    items = C5._items(F, p, src, 1, 60, "图片路径或文字")
    if len(items) < 3:
        _err(F, f"`{src}` 至少 3 项（现在 {len(items)} 项）")
    cnt = p.get("count")
    if cnt in (None, ""):
        n = 30 if P_ else max(12, min(30, len(items)))     # 9:16: enough cards to cover the lower half
    else:
        n = int(_num(F, p, "count", 18, 12, 30))
    hero = p.get("hero")
    if hero in (None, "", []):
        _err(F, "缺 `hero`：最后落在中心的那张主卡——一句话，或 {\"text\": 一句话, \"media\": 图片}")
    if isinstance(hero, dict):
        h_txt = str(hero.get("text") or hero.get("title") or hero.get("label") or "")
        h_med = hero.get("media") or hero.get("image")
    elif _is_media(hero):
        h_txt, h_med = "", str(hero)
    else:
        h_txt, h_med = str(hero), None
    turns = _num(F, p, "turns", 2.5, 1.0, 4.0)
    dur = _num(F, p, "dur", 2.2, 1.2, 4.0)
    if d < dur + 1.4:
        dur = max(1.2, d - 1.4)
    G = A.frame(X, p)
    title = str(p.get("title") or "")
    head, hh = ("", 0)
    if title:
        head, hh = A.head(X, p, G["x0"], G["y0"], G["w"] if P_ else 640)
    if P_:
        cx, cy, R0, sy = 540.0, 880.0, 640.0, 1.25
        tw_, th_ = 190.0, 120.0
        hw = 900.0
    else:
        subs = bool(p.get("line")) or AE._timed_caps(X, p)       # captions at the bottom: the paths and the ring end above them
        cx, cy, R0, sy = (960.0, 468.0 + hh * 0.2, 640.0, 0.63) if subs else (960.0, 560.0 + hh * 0.3, 560.0, 1.0)
        tw_, th_ = 220.0, 136.0
        hw = (W * 0.54 if subs else W * 0.6) if h_med else 1000.0
    # ---- hero card
    hfit_txt = ""
    if h_med:
        img_h = hw * 9 / 16
        cap = 0
        if h_txt:
            cpx, cl = _wrap_fit(h_txt, hw - 70, 110 if P_ else 60, 96 if P_ else 40, 3 if P_ else 2, lh=1.2)
            cap = cpx * 1.2 * len(cl) + 44
            hfit_txt = (f'<div class="lbl" style="position:absolute; left:30px; right:30px; top:{img_h + 22:.0f}px; font-size:{cpx:.0f}px; color:var(--card-fg)">{C5._lines(X, cl)}</div>')
        hh_ = img_h + cap
        hinner = f'<img src="{C5._pic(X, h_med)}" alt="" style="height:{img_h:.0f}px">' + hfit_txt
    else:
        pad = 54
        tpx, tl_ = C5._fit(h_txt, hw - 2 * pad, 150 if P_ else 130, 96 if P_ else 80, 3, lh=1.12)
        hh_ = tpx * 1.12 * len(tl_) + 2 * pad + 20
        hinner = (f'<i style="position:absolute; left:{pad}px; top:{pad - 22}px; width:110px; height:10px; background:var(--mark-card)"></i>'
                  f'<div class="dsp" style="position:absolute; left:{pad}px; right:{pad}px; top:{pad + 10}px; font-size:{tpx:.0f}px; line-height:1.12; color:var(--card-fg)">{C5._lines(X, tl_)}</div>')
    if P_:
        cy = max(260 + hh_ / 2, min(cy, 1340 - hh_ / 2))
        if cy - hh_ / 2 > 300:
            cy = 300 + hh_ / 2
    hero_html = (f'<div class="crd s7-h" style="width:{hw:.0f}px; height:{hh_:.0f}px; transform-origin:50% 50%; z-index:60; '
                 f'box-shadow:0 40px 100px rgba(0,0,0,.45)">{hinner}</div>')
    # ---- thumbnails
    th_html = ""
    for i in range(n - 1):
        it = items[i % len(items)]
        if it["media"]:
            th_html += (f'<div class="crd s7-i" style="width:{tw_:.0f}px; height:{th_:.0f}px; transform-origin:50% 50%; box-shadow:0 14px 30px rgba(0,0,0,.3)">'
                        f'<img src="{C5._pic(X, it["media"])}" alt=""></div>')
        else:
            fpx, fl = C5._fit(it["text"], tw_ - 24, 44 if P_ else 36, 22, 2, lh=1.12)
            th_html += (f'<div class="crd s7-i" style="width:{tw_:.0f}px; height:{th_:.0f}px; transform-origin:50% 50%; display:flex; align-items:center; justify-content:center; '
                        f'box-shadow:0 14px 30px rgba(0,0,0,.3)"><div class="lbl" style="font-size:{fpx:.0f}px; text-align:center; color:var(--card-fg)">{C5._lines(X, fl)}</div></div>')
    # ---- guide spiral
    pts = []
    TH = turns * 2 * math.pi
    for k in range(0, 361):
        e = k / 360
        th = TH * e
        r = R0 * 1.08 * (1 - e)
        pts.append(f"{cx + r * math.cos(th - math.pi / 2):.1f},{cy + r * math.sin(th - math.pi / 2) * sy:.1f}")
    guide = (f'<svg class="f7s s7-gd" width="{W}" height="{H}" style="z-index:2"><polyline points="{" ".join(pts)}" fill="none" stroke="var(--fg)" stroke-width="3" stroke-dasharray="4 16" stroke-linecap="round"/>'
             f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{R0 * 1.25:.0f}" ry="{R0 * 1.25 * sy:.0f}" fill="none" stroke="var(--fg)" stroke-opacity=".5" stroke-width="2"/></svg>')
    glow = (f'<div class="ab s7-gl" style="left:{cx:.0f}px; top:{cy:.0f}px; width:640px; height:640px; border-radius:50%; z-index:3; opacity:0; '
            f'background:radial-gradient(circle, color-mix(in srgb, var(--mark) 60%, transparent), transparent 66%)"></div>')
    cv = f'<canvas class="f7c" width="{W}" height="{H}" style="z-index:5"></canvas>'
    _css(X)
    inner = f'<div class="x7-root ab" data-layout-allow-occlusion style="width:{W}px; height:{H}px">{guide}{glow}{cv}{th_html}{hero_html}</div>{head}'
    body, pal = _body(X, p, inner, "sp7")
    s, k_ = A.stage(X, cid, t, d, p, body)
    sv = f"{s} .sp7"
    if head:
        A.head_in(X, sv, t, k_)
    key = C5._key_time(X, p, t, d, h_txt, 0.62, lo=min(dur + 0.6, d * 0.75), hi=1.0)
    g0 = key - dur
    T = dur * 0.5
    st = []
    ph = []
    rr = []
    R = X.rand
    for i in range(n):
        st.append(round(g0 + (dur - T) * (i / (n - 1)), 4))
        ph.append(round(-math.pi / 2 + i * 2 * math.pi * 0.618 * 1.0 + R.uniform(-0.15, 0.15), 4))
        rr.append(round(R0 * (0.78 + 0.22 * ((i * 0.618) % 1)), 1))
    rr[-1] = R0 * 0.95
    # where the gathered cards settle: a dense fan behind and below the hero (9:16, down past the bottom edge) or a
    # ring around it (16:9) — they never vanish
    M = n - 1
    slots = []
    if P_:
        hb = cy + hh_ / 2
        peeks = [(70, cy - hh_ * 0.25, -14), (1010, cy - hh_ * 0.1, 12), (40, cy + hh_ * 0.22, 9), (1040, cy + hh_ * 0.3, -10)]
        for j in range(min(4, M)):
            slots.append([peeks[j][0], round(peeks[j][1], 1), peeks[j][2], 1.15, 8])
        rest = M - len(slots)
        per = 6
        rows = max(1, -(-rest // per))
        y0r = hb - 30
        gap = max(130.0, (1880 - y0r) / max(1, rows - 1))
        k = 0
        for r_ in range(rows):
            cnt_r = min(per, rest - k)
            for c in range(cnt_r):
                f = (c + 0.5) / cnt_r
                x = -30 + 1140 * f + R.uniform(-18, 18)
                yy = y0r + r_ * gap + 46 * math.cos((f - 0.5) * math.pi) * -1 + R.uniform(-12, 12)
                slots.append([round(x, 1), round(yy, 1), round((f - 0.5) * 34 + R.uniform(-6, 6), 1), round(1.15 + 0.05 * r_, 2), 30 + r_ * 2])
                k += 1
    else:
        words = any(not it["media"] for it in items)
        ring_x, ring_y = (800, 405) if words else (880, 455)
        if subs:
            ring_y = 936 - th_ / 2 - cy          # the lowest cards end above the caption
        for j in range(M):
            a = -math.pi / 2 + j * 2 * math.pi / M
            x = cx + ring_x * math.cos(a)
            yy = cy + ring_y * math.sin(a)
            slots.append([round(x, 1), round(yy, 1), round(math.degrees(a + math.pi / 2) * 0.12 + R.uniform(-8, 8), 1), 1.0, 8 if abs(math.sin(a)) < 0.6 else 20])
    slots.append(None)
    cfg = {"PORT": 1 if P_ else 0, "W": W, "H": H, "N": n, "cx": cx, "cy": cy, "sy": sy, "t": t, "T": T, "st": st, "ph": ph, "r": rr,
           "w0": 0.32, "TH": TH, "tw": tw_, "th": th_, "hw": hw, "hh": hh_, "ins0": [0] * n, "F": slots}
    tw = []
    tw.append(f'tl.fromTo(V,{{Tr:1}},{{Tr:0,duration:0.22,ease:"power2.in",immediateRender:false,onUpdate:draw}},{key:.3f});')
    tw.append(f'tl.fromTo(V,{{G:0}},{{keyframes:[{{G:1.02,duration:0.45,ease:"power3.out"}},{{G:1,duration:0.3,ease:"sine.inOut"}}],immediateRender:false,onUpdate:draw}},{key:.3f});')
    js = (SPIRAL_JS.replace("__S__", sv).replace("__CFG__", A.js(cfg)).replace("__SMOOTH__", SMOOTH).replace("__GATE__", GATEJS).replace("__D__", f"{d:.3f}")
          .replace("__T__", f"{t:.3f}").replace("__TW__", "".join(tw)))
    X.tw(js)
    # after landing the hero breathes (a slow 1.5 % push) so the hold never freezes
    if key + 0.8 < t + d - 0.35:
        X.tw(f'tl.fromTo("{sv} .s7-h > *", {{scale:1}}, {{scale:1.03, duration:{t + d - key - 0.8:.3f}, ease:"sine.inOut", immediateRender:false}}, {key + 0.8:.3f});')
    _exit(X, sv, t, d)
    X.sfx(g0, "whoosh_soft", 0.4)
    X.sfx(key, "hit", 0.45, at="hit")


# ================================================================================================ curve_conveyor
CONVEYOR_JS = r"""(()=>{
const R=document.querySelector("__S__"); if(!R) return; const C=__CFG__; const PORT=C.PORT, W=C.W, H=C.H;
const cs=[...R.querySelectorAll(".c7-i")], lb=cs.map(e=>[...e.querySelectorAll(".cap7,.ix,.num")]), pl=R.querySelector(".c7-pl"), band=R.querySelector(".c7-band"), sp1=R.querySelector(".c7-sp1"), sp2=R.querySelector(".c7-sp2");
__GATE__
const V={s:0, A:1, HL:0, tilt:1};
const NS=220;
const shape=(v)=>{ if(C.curve==="arc") return 3*v*(1-v)/0.75; if(C.curve==="wave") return Math.sin(4*Math.PI*v)*Math.min(1,4*v,4*(1-v)); return 3*v*(1-v)*(1-2*v)/0.2887; };
// strip offset: the integral of a speed profile (seek-safe, computed from scratch every frame)
const offAt=(tt)=>{ const ta=C.ta, kk=C.key; const v0=C.v0, vk=C.vk;
  if(tt<ta){ const tau=ta-tt; if(C.mode===0){ return C.offA-v0*tau+C.cc*tau*tau; } if(tau<C.Tq) return C.offA-v0*tau+v0*tau*tau/(2*C.Tq); return C.offA-C.E; }
  if(tt<kk){ const x=tt-ta, T=kk-ta; return C.offA+v0*x+(vk-v0)*x*x/(2*T); }
  const y=tt-kk; const om=2*Math.PI/0.5; const Aa=vk/om; return C.offF+Aa*Math.sin(om*y)*Math.exp(-4.2*y)+C.creep*Math.max(0,y-0.8); };
const draw=()=>{ const tt=C.t+V.s; const amp=C.amp*V.A*(1+0.05*Math.sin(tt*5.2));
  const P=[]; const Lc=[0];
  for(let k=0;k<=NS;k++){ const v=k/NS; const f=shape(v)*amp; let x,y; if(PORT){ x=C.cx+f; y=C.a0+(C.a1-C.a0)*v; } else { x=C.a0+(C.a1-C.a0)*v; y=C.cy+f; } P.push([x,y]); if(k>0){ const dx=x-P[k-1][0], dy=y-P[k-1][1]; Lc.push(Lc[k-1]+Math.hypot(dx,dy)); } }
  const at=(s)=>{ if(s<=0) return [P[0][0],P[0][1],P[1][0]-P[0][0],P[1][1]-P[0][1],0]; const Lt=Lc[NS]; if(s>=Lt) return [P[NS][0],P[NS][1],P[NS][0]-P[NS-1][0],P[NS][1]-P[NS-1][1],1];
    let lo=0, hi=NS; while(hi-lo>1){ const m=(lo+hi)>>1; if(Lc[m]<s) lo=m; else hi=m; } const u=(s-Lc[lo])/(Lc[hi]-Lc[lo]); return [P[lo][0]+(P[hi][0]-P[lo][0])*u, P[lo][1]+(P[hi][1]-P[lo][1])*u, P[hi][0]-P[lo][0], P[hi][1]-P[lo][1], s/Lt]; };
  const mid=Lc[NS]*C.midF; const off=offAt(tt);
  let dpath=""; for(let k=0;k<=NS;k++){ dpath+=(k?"L":"M")+P[k][0].toFixed(1)+" "+P[k][1].toFixed(1); }
  band.setAttribute("d",dpath); sp1.setAttribute("d",dpath); sp2.setAttribute("d",dpath);
  sp2.style.strokeDashoffset=off.toFixed(1);
  const tl_=V.tilt; pl.style.transform=PORT?"rotateX("+(C.tx*tl_).toFixed(2)+"deg)":"rotateY("+(C.tx*tl_).toFixed(2)+"deg) rotateX("+(4*tl_).toFixed(2)+"deg)";
  cs.forEach((e,i)=>{ const s=mid-((off-C.offF)-(i-C.hl)*C.sp); const q=at(s); let ang=Math.atan2(q[3],q[2])*180/Math.PI; if(PORT) ang-=90;
    const isH=(i===C.hl); const sc=1+(isH?0.06*V.HL:0); let o=1; if(!isH) o=1-0.42*V.HL;
    const far=PORT?Math.max(0,(H*0.5-q[1])/H):Math.max(0,(q[0]-W*0.5)/W); const bl=tl_*far*4.5;
    e.style.transform="translate("+(q[0]-C.iw/2).toFixed(1)+"px,"+(q[1]-C.ih/2).toFixed(1)+"px) rotate("+ang.toFixed(2)+"deg) scale("+sc.toFixed(4)+")";
    e.style.opacity=o.toFixed(3); e.style.filter=bl>0.25?"blur("+bl.toFixed(2)+"px)":"none"; e.style.zIndex=isH?50:10;
    e.style.boxShadow=isH&&V.HL>0.01?"0 30px 70px rgba(0,0,0,.4), 0 0 0 "+(6*V.HL).toFixed(1)+"px var(--mark)":"0 18px 40px rgba(0,0,0,.3)";
    const hw=C.iw/2-14, hh=C.ih/2-10; const ca=Math.abs(Math.cos(ang*Math.PI/180)), sa=Math.abs(Math.sin(ang*Math.PI/180)); const bw=hw*ca+hh*sa, bh=hw*sa+hh*ca; const go=gate(q[0]-bw,q[1]-bh,q[0]+bw,q[1]+bh); lb[i].forEach(z=>{z.style.opacity=go.toFixed(3); z.style.visibility=go<0.02?"hidden":"";}); });
};
draw();
tl.fromTo(V,{s:0},{s:__D__,duration:__D__,ease:"none",immediateRender:false,onUpdate:draw},__T__);
__TW__
})();"""


def curve_conveyor(X, cid, t, d, p):
    """弹性画带 Curve Conveyor: a film strip of 4–12 works rides one taut curve — a vertical S running the full height
    in 9:16 (gliding up, 01 02 03 read from the top), across the frame in 16:9 (gliding left, read from the left) — every card placed by arc length (so the cards bunch on the bends) and turned to
    the tangent; the strip plane is tilted in depth (far cards softer). Over 1.4 s the curve straightens and the
    camera squares up while the strip glides 1.5 cards on, overshoots by 3 % and springs back; the middle card lights."""
    F = "curve_conveyor"
    P_ = X.portrait
    W, H = X.W, X.H
    items = C5._items(F, p, "items", 4, 12, "4–12 个作品：文字或 {text, media}")
    if len(items) < 4:
        _err(F, f"`items` 要 4–12 个（现在 {len(items)} 个），如 [{{\"text\": \"需求单\", \"media\": 图片}}, …]")
    n = len(items)
    curve = str(p.get("curve") or "s")
    if curve not in ("s", "arc", "wave"):
        _err(F, f"`curve` 只能是 s / arc / wave，现在是 {curve!r}")
    hl = _idx(F, p, "hl", n, (n - 1) // 2)
    G = A.frame(X, p)
    title = str(p.get("title") or "")
    head, hh = ("", 0)
    if title:
        head, hh = A.head(X, p, G["x0"], G["y0"], G["w"] if P_ else 900)
    has_media = any(it["media"] for it in items)
    if P_:
        iw, ih = 780.0, 250.0
        gap = 28.0
        cx = 540.0
        mid_y = 800.0
        a0, a1 = mid_y - 1700, mid_y + 1700
        amp = 300.0
        tx = 22.0
    else:
        iw, ih = 390.0, 600.0
        gap = 30.0
        cy = 540.0 + hh * 0.4
        a0, a1 = -900.0, 2820.0
        amp = 200.0
        tx = -16.0
    sp = (ih if P_ else iw) + gap
    cards = ""
    for i, it in enumerate(items):
        if P_:
            med = it["media"]
            if med:
                imw = ih * 16 / 9 * 0.86
                fpx, fl = C5._fit(it["text"] or "", iw - imw - 60, 56, 44, 2, lh=1.2)
                face = (f'<img src="{C5._pic(X, med)}" alt="" style="width:{imw:.0f}px; height:100%">'
                        f'<div class="ix" style="position:absolute; left:{imw + 30:.0f}px; top:22px; font-size:34px; color:var(--mark-card)">{i + 1:02d}</div>'
                        f'<div class="lbl cap7" style="position:absolute; left:{imw + 30:.0f}px; right:24px; top:74px; font-size:{fpx:.0f}px; color:var(--card-fg)">{C5._lines(X, fl)}</div>')
            else:
                face = (f'<div class="num" data-layout-ignore style="position:absolute; right:-10px; bottom:-40px; font-size:{ih * 1.05:.0f}px; color:var(--mark-card)"><span style="opacity:.16">{i + 1:02d}</span></div>'
                        + _card_face(X, it, iw - 200, ih, P_, idx=i + 1, lab_max=76))
        else:
            if it["media"]:
                face = _card_face(X, it, iw, ih, P_, lab_max=46, img_frac=0.8)
            else:
                face = (f'<div class="num" data-layout-ignore style="position:absolute; right:-6px; bottom:-30px; font-size:{iw * 0.62:.0f}px; color:var(--mark-card)"><span style="opacity:.16">{i + 1:02d}</span></div>'
                        + _card_face(X, it, iw, ih * 0.6, P_, idx=i + 1, lab_max=80))
        cards += f'<div class="crd c7-i" style="width:{iw:.0f}px; height:{ih:.0f}px; transform-origin:50% 50%">{face}</div>'
    bw = (iw if P_ else ih) + 70
    svg = (f'<svg class="f7s" width="{W}" height="{H}" style="overflow:visible">'
           f'<path class="c7-band" fill="none" stroke="color-mix(in srgb, var(--fg) 18%, var(--bg))" stroke-width="{bw:.0f}" stroke-linejoin="round"/>'
           f'<path class="c7-sp2" fill="none" stroke="color-mix(in srgb, var(--fg) 50%, transparent)" stroke-width="{bw - 22:.0f}" stroke-dasharray="14 22"/>'
           f'<path class="c7-sp1" fill="none" stroke="color-mix(in srgb, var(--fg) 18%, var(--bg))" stroke-width="{bw - 58:.0f}" stroke-linejoin="round"/></svg>')
    pl = (f'<div class="ab" style="width:{W}px; height:{H}px; perspective:{1900 if P_ else 2200}px; perspective-origin:{W / 2:.0f}px {H / 2:.0f}px">'
          f'<div class="ab c7-pl" style="width:{W}px; height:{H}px; transform-origin:{W / 2:.0f}px {H / 2:.0f}px">{svg}{cards}</div></div>')
    _css(X)
    inner = f'<div class="x7-root ab" data-layout-allow-occlusion style="width:{W}px; height:{H}px">{pl}</div>{head}'
    body, pal = _body(X, p, inner, "cv7")
    s, k_ = A.stage(X, cid, t, d, p, body)
    sv = f"{s} .cv7"
    if head:
        A.head_in(X, sv, t, k_)
    say = items[hl]["text"]
    key = C5._key_time(X, p, t, d, say, 0.62, lo=min(2.3, d * 0.6), hi=1.0)
    ta = max(t + 0.3, key - 1.4)
    vk = 0.54 * sp
    v0 = 2 * 1.5 * sp / (key - ta) - vk
    offF = 0.0
    offA = offF - 1.5 * sp
    midF = 0.5 if P_ else (960 - a0) / (a1 - a0)
    if P_:
        midF = (mid_y - a0) / (a1 - a0)
    cfg = {"PORT": 1 if P_ else 0, "W": W, "H": H, "curve": curve, "amp": amp, "a0": a0, "a1": a1, "cx": 540.0 if P_ else 0, "cy": 0 if P_ else cy,
           "iw": iw, "ih": ih, "sp": sp, "hl": hl, "t": t, "ta": ta, "key": key, "v0": v0, "vk": vk, "offA": offA, "offF": offF, "creep": 0.05 * sp,
           "midF": midF, "tx": tx}
    # entry: the strip already covers the lower part of the frame at the first frame (never an empty lower half)
    def _shape(v):
        if curve == "arc":
            return 3 * v * (1 - v) / 0.75
        if curve == "wave":
            return math.sin(4 * math.pi * v) * min(1, 4 * v, 4 * (1 - v))
        return 3 * v * (1 - v) * (1 - 2 * v) / 0.2887
    NS = 220
    pts = []
    for k in range(NS + 1):
        v = k / NS
        f = _shape(v) * amp
        pts.append((540.0 + f, a0 + (a1 - a0) * v) if P_ else (a0 + (a1 - a0) * v, cy + f))
    Lc = [0.0]
    for k in range(1, NS + 1):
        Lc.append(Lc[-1] + math.hypot(pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1]))
    # the first card is never further than this at the first frame, so the strip is in the picture from the start
    far = 1100.0 if P_ else 1200.0
    L_far = Lc[-1]
    for k in range(NS + 1):
        if (pts[k][1] if P_ else pts[k][0]) >= far:
            L_far = Lc[k]
            break
    Tpre = max(0.05, ta - t)
    e_max = L_far - Lc[-1] * midF - 1.5 * sp + hl * sp
    E = max(0.0, min(v0 * Tpre * 0.85, e_max))
    if E >= v0 * Tpre / 2:
        cfg.update({"mode": 0, "cc": (v0 * Tpre - E) / (Tpre * Tpre), "E": E, "Tq": Tpre})
    else:
        Tq = max(0.6, 2 * E / max(1e-6, v0))
        cfg.update({"mode": 1, "cc": 0, "E": v0 * Tq / 2, "Tq": Tq})
    tw = []
    tw.append(f'tl.fromTo(V,{{A:1}},{{A:0,duration:{key - ta:.3f},ease:"power2.inOut",immediateRender:false,onUpdate:draw}},{ta:.3f});')
    tw.append(f'tl.fromTo(V,{{tilt:1}},{{tilt:0,duration:{key - ta:.3f},ease:"power2.inOut",immediateRender:false,onUpdate:draw}},{ta:.3f});')
    tw.append(f'tl.fromTo(V,{{HL:0}},{{HL:1,duration:0.45,ease:"back.out(2)",immediateRender:false,onUpdate:draw}},{key + 0.05:.3f});')
    js = (CONVEYOR_JS.replace("__S__", sv).replace("__CFG__", A.js(cfg)).replace("__GATE__", GATEJS).replace("__D__", f"{d:.3f}")
          .replace("__T__", f"{t:.3f}").replace("__TW__", "".join(tw)))
    X.tw(js)
    X.tw(f'tl.fromTo("{sv} .c7-pl", {{opacity:0}}, {{opacity:1, duration:0.45, ease:"power2.out", immediateRender:true}}, {t + 0.02:.3f});')
    _exit(X, sv, t, d)
    X.sfx(ta, "whoosh_soft", 0.4)
    X.sfx(key, "hit", 0.4, at="hit")


# ================================================================================================ ring_to_path
RING_JS = r"""(()=>{
const R=document.querySelector("__S__"); if(!R) return; const C=__CFG__; const PORT=C.PORT, W=C.W, H=C.H;
const cs=[...R.querySelectorAll(".r7-c")], lb=cs.map(e=>[...e.querySelectorAll(".r7-tx")]), wr=R.querySelector(".r7-wr");
__GATE__
const V={s:0, a:0, b:0, pan:0, ins:C.ins0.slice()};
const ez=(u)=>u<0.5?2*u*u:1-Math.pow(-2*u+2,2)/2;
// the chain: anchor A, tangent angle al, curvature ka, spacing sp; slot k sits at arc length k*sp
const chain=(e,k)=>{ const ka=C.k0*(1-e)+C.k1*e; const al=C.al0+(C.al1-C.al0)*e; const sp=C.sp0+(C.sp1-C.sp0)*e;
  const ax=C.A0[0]+(C.A1[0]-C.A0[0])*e, ay=C.A0[1]+(C.A1[1]-C.A0[1])*e; const s=k*sp;
  const tx=Math.cos(al), ty=Math.sin(al), nx=-Math.sin(al), ny=Math.cos(al);
  let u,w; if(Math.abs(ka)<1e-7){ u=s; w=0; } else { u=Math.sin(ka*s)/ka; w=(1-Math.cos(ka*s))/ka; }
  return [ax+u*tx+w*nx, ay+u*ty+w*ny, al+ka*s]; };
const draw=()=>{ const tt=C.t+V.s; const ea=V.a, eb=V.b;
  wr.style.transform="translateY("+(-C.panY*V.pan).toFixed(1)+"px)";
  cs.forEach((e,i)=>{ const k=C.rank[i]; const sc0=C.sc[i]; const ring=chain(0,k); const fin=chain(eb,k);
    const ux=ring[0]-sc0[0], uy=ring[1]-sc0[1]; const cxm=(sc0[0]+ring[0])/2-uy*0.38, cym=(sc0[1]+ring[1])/2+ux*0.38;
    const a=ea; let x=(1-a)*(1-a)*sc0[0]+2*a*(1-a)*cxm+a*a*ring[0], y=(1-a)*(1-a)*sc0[1]+2*a*(1-a)*cym+a*a*ring[1];
    if(eb>0){ x=fin[0]; y=fin[1]; }
    const dr=Math.sin(tt*1.3+i*1.7)*C.drift*(1-ea*0.8), dr2=Math.cos(tt*1.1+i*2.3)*C.drift*(1-ea*0.8);
    x+=dr; y+=dr2;
    const rot=sc0[2]*(1-ea)+(PORT||C.col?0:eb*C.tilt*chain(1,k)[2]*180/Math.PI);
    const sc=(C.ss+(C.sr-C.ss)*ea)*(1-eb)+eb*1; const wd=C.cw0[i]+(C.cw1-C.cw0[i])*eb, ht=C.ch0+(C.ch1-C.ch0)*eb;
    const k_=V.ins[i]; e.style.width=wd.toFixed(1)+"px"; e.style.height=ht.toFixed(1)+"px";
    e.style.transform="translate("+(x-wd/2).toFixed(1)+"px,"+(y-ht/2+(1-k_)*40).toFixed(1)+"px) rotate("+rot.toFixed(2)+"deg) scale("+sc.toFixed(4)+")";
    e.style.opacity=Math.min(1,k_*1.4).toFixed(3); e.style.filter=k_<1?"blur("+((1-k_)*6).toFixed(2)+"px)":"none";
    const yy=y-C.panY*V.pan; const ra=Math.abs(rot)*Math.PI/180; const bw=(wd/2*Math.cos(ra)+ht/2*Math.sin(ra))*sc, bh=(wd/2*Math.sin(ra)+ht/2*Math.cos(ra))*sc; const under=C.cap&&x+bw>W*0.31&&x-bw<W*0.69?Math.max(0,Math.min(1,(C.cap-(yy+bh))/30)):1; const go=under*gate(x-bw+16,yy-bh,x+bw-20,yy+bh); lb[i].forEach(z=>{ const o=go*(C.col&&z.classList.contains("r7-v")?Math.max(0,Math.min(1,(eb-0.55)/0.35)):1); z.style.opacity=o.toFixed(3); z.style.visibility=o<0.02?"hidden":"";}); });
};
draw();
tl.fromTo(V,{s:0},{s:__D__,duration:__D__,ease:"none",immediateRender:false,onUpdate:draw},__T__);
__TW__
})();"""


def ring_to_path(X, cid, t, d, p):
    """散点成序 Ring to Path: 4–12 cards lie scattered (rotations ±12°), fly on curved paths into equally spaced slots
    on a ring (keeping their identities), then the ring opens at its top and unrolls — its curvature relaxing to a
    straight column (9:16; ≤ 6 rows in view, the camera pans down a longer list) or a gentle arc (16:9) — the cards
    in `order`. Then the order numbers count in 1 → N, 40 ms apart. One continuous curve per card, no swaps."""
    F = "ring_to_path"
    P_ = X.portrait
    W, H = X.W, X.H
    raw = C5._items(F, p, "items", 4, 12, "4–12 件事：文字或 {text, value}")
    if len(raw) < 4:
        _err(F, f"`items` 要 4–12 项（现在 {len(raw)} 项），如 [\"选题\", \"写稿\", …] 或 [{{\"text\": \"名字\", \"value\": \"2544 行\"}}]")
    n = len(raw)
    order = p.get("order")
    if order in (None, "", []):
        seq = list(range(n))
    else:
        if not isinstance(order, (list, tuple)) or len(order) != n:
            _err(F, f"`order` 要写 {n} 个数：按排好的顺序列出第几项（从 1 开始），如 [3, 1, 2, …]")
        try:
            seq = [int(x) - 1 for x in order]
        except (TypeError, ValueError):
            _err(F, "`order` 里要写整数（第几项，从 1 开始）")
        if sorted(seq) != list(range(n)):
            _err(F, f"`order` 要把 1 到 {n} 每个数各写一次")
    rank = [0] * n
    for r_, i in enumerate(seq):
        rank[i] = r_
    final = str(p.get("final") or ("column" if P_ else "arc"))
    if final not in ("arc", "column", "row"):
        _err(F, f"`final` 只能是 arc / column / row，现在是 {final!r}")
    if final == "row" and n > (5 if P_ else 12):
        _err(F, "竖屏 `final: row` 最多 5 项——多了换 column")
    G = A.frame(X, p)
    title = str(p.get("title") or "")
    head, hh = ("", 0)
    if title:
        head, hh = A.head(X, p, G["x0"], G["y0"], G["w"])
    vis = min(n, 6)
    subs = bool(p.get("line")) or AE._timed_caps(X, p)       # a caption line at the bottom: ring and row end above it
    top = max(G["y0"] + hh + 20, 260.0 if P_ else 150.0)
    if final == "column":
        if P_:
            rowH = min(176.0, (1340.0 - top) / vis)
            cw1, ch1 = 880.0, rowH - 22
            x_c = 506.0
        else:
            rowH = min(150.0, (G["y1"] - top) / vis)
            cw1, ch1 = 1100.0, rowH - 16
            x_c = 960.0
        sp1 = rowH
        k1 = 0.0
        al1 = math.pi / 2
        A1 = [x_c, top + rowH / 2]
        pan = max(0, n - 6) * rowH
    else:
        span = (900.0 if P_ else 1720.0)
        gap = 18.0
        cw1 = min(300.0 if not P_ else 210.0, (span - gap * (n - 1)) / n)
        ch1 = 560.0 if not P_ else 460.0
        sp1 = cw1 + gap
        L = sp1 * (n - 1)
        if final == "arc":
            a_ = math.radians(14)
            k1 = 2 * a_ / max(1.0, L)
            al1 = -a_
        else:
            k1 = 0.0
            al1 = 0.0
        # centre the chain's midpoint on the frame
        s = L / 2
        if k1 > 1e-9:
            u = math.sin(k1 * s) / k1
            w = (1 - math.cos(k1 * s)) / k1
        else:
            u, w = s, 0.0
        mx = u * math.cos(al1) - w * math.sin(al1)
        my = u * math.sin(al1) + w * math.cos(al1)
        yc = (top + 1340) / 2 if P_ else (top + G["y1"]) / 2 + 30
        if subs and not P_:
            # the cards that stand over the caption line end 38 px above it
            low = 0.0
            for j in range(n):
                along = (j - (n - 1) / 2) * sp1
                turn = k1 * along
                x_j = W / 2 + (math.sin(turn) / k1 if k1 > 1e-9 else along)
                y_j = (1 - math.cos(turn)) / k1 if k1 > 1e-9 else 0.0
                lean = abs(turn) * 0.5
                half_h = ch1 / 2 * math.cos(lean) + cw1 / 2 * math.sin(lean)
                half_w = cw1 / 2 * math.cos(lean) + ch1 / 2 * math.sin(lean)
                if x_j + half_w > W * 0.31 and x_j - half_w < W * 0.69:
                    low = max(low, y_j + half_h)
            yc = min(yc, 944.0 - 38.0 - low)
        A1 = [W / 2 - mx, yc - my]
        pan = 0.0
    # ring
    Rr = (360.0 if n <= 8 else 420.0) if P_ else 400.0
    rc = [W / 2, 800.0 if P_ else (top + G["y1"]) / 2]
    k0 = 1 / Rr
    sp0 = 2 * math.pi * Rr / n
    A0 = [rc[0], rc[1] - Rr]
    al0 = 0.0
    # card faces
    col = final == "column"
    cards = ""
    cw0s = []
    face = []
    lpx_col = 64.0 if P_ else 46.0
    for i, it in enumerate(raw):
        val = str(it.get("value") or "") if isinstance(it, dict) else ""
        if col:
            bpx = min(ch1 * 0.62, 84 if P_ else 64)
            vpx = 60 if P_ else 44
            vw = (C5._num_w(val) * vpx + 30) if val else 0
            lab_l = bpx * 1.3 + 50
            fpx, fl = _wrap_fit(it["text"], cw1 - lab_l - 40 - vw, lpx_col, 48 if P_ else 34, 1)
            inner = (f'<div class="r7-no num" style="position:absolute; left:24px; top:50%; width:{bpx * 1.3:.0f}px; height:{bpx * 1.3:.0f}px; margin-top:{-bpx * 0.65:.0f}px; border-radius:50%; '
                     f'background:var(--mark-card); color:var(--card); font-size:{bpx * 0.7:.0f}px; display:flex; align-items:center; justify-content:center">{rank[i] + 1}</div>'
                     f'<div class="lbl r7-tx" style="position:absolute; left:{lab_l:.0f}px; top:50%; transform:translateY(-50%); font-size:{fpx:.0f}px; color:var(--card-fg); white-space:nowrap">{K.hl_html(X, fl[0])}</div>')
            if val:
                inner += (f'<div class="num r7-tx r7-v" style="position:absolute; right:26px; top:50%; transform:translateY(-50%); font-size:{vpx}px; color:var(--mark-card)">{X.rich(val)}</div>')
            cw0s.append(round(lab_l + FT.width(fl[0]) * fpx + 44, 1))
        else:
            bpx = min(cw1 * 0.42, 80)
            fpx, fl = _wrap_fit(it["text"], cw1 - 30, 52 if P_ else 46, 44 if P_ else 34, 3, lh=1.18)
            inner = (f'<div class="r7-no num" style="position:absolute; left:50%; top:20px; width:{bpx * 1.2:.0f}px; height:{bpx * 1.2:.0f}px; margin-left:{-bpx * 0.6:.0f}px; border-radius:50%; '
                     f'background:var(--mark-card); color:var(--card); font-size:{bpx * 0.66:.0f}px; display:flex; align-items:center; justify-content:center">{rank[i] + 1}</div>'
                     f'<div class="dsp r7-tx" style="position:absolute; left:15px; right:15px; top:{bpx * 1.2 + 44:.0f}px; font-size:{fpx:.0f}px; text-align:center; color:var(--card-fg)">{C5._lines(X, fl)}</div>')
            if val:
                inner += (f'<div class="num r7-tx" style="position:absolute; left:0; right:0; bottom:22px; text-align:center; font-size:{min(56, cw1 / max(1, C5._num_w(val)) * 0.9):.0f}px; color:var(--mark-card)">{X.rich(val)}</div>')
            cw0s.append(cw1)
            face.append(bpx * 1.2 + 44 + len(fl) * fpx * 1.18 + (96 if val else 0) + 30)
        cards += (f'<div class="crd r7-c" style="width:{cw1:.0f}px; height:{ch1:.0f}px; transform-origin:50% 50%; box-shadow:0 22px 50px rgba(0,0,0,.3)">{inner}</div>')
    cw0, ch0 = cw0s, ch1
    wide = not P_ and not col
    if wide:
        # 16:9: the ring stands free — short card faces, all inside the frame and above the caption line, none on another
        ch0 = min(ch1, max(face))
        ya = top if title else 56.0
        yb = 900.0 if subs else 1024.0
        sr_w = 0.9
        while True:
            Rr = min(400.0, (yb - ya - ch0 * sr_w) / 2)
            pts = [(Rr * math.sin(2 * math.pi * j / n), Rr * math.cos(2 * math.pi * j / n)) for j in range(n)]
            free = all(abs(a[0] - b[0]) >= cw1 * sr_w + 16 or abs(a[1] - b[1]) >= ch0 * sr_w + 16
                       for j, a in enumerate(pts) for b in pts[j + 1:])
            if free or sr_w < 0.32:
                break
            sr_w -= 0.02
        rc = [W / 2, (ya + yb) / 2]
        k0 = 1 / Rr
        sp0 = 2 * math.pi * Rr / n
        A0 = [rc[0], rc[1] - Rr]
    # scatter positions (deterministic), each card's rotation ±12°
    R = X.rand
    sc_ = []
    tries = 0
    zone = (300, 320, W - 300, 1250) if P_ else (180, 170, W - 180, 880)
    ss_w = 0.86
    if wide:
        zone = (cw1 * ss_w / 2 + 90, ya + ch0 * ss_w / 2 + 20, W - cw1 * ss_w / 2 - 90, yb - ch0 * ss_w / 2 - 20)
    while len(sc_) < n and tries < 4000:
        tries += 1
        x = R.uniform(zone[0], zone[2])
        y = R.uniform(zone[1], zone[3])
        mind = (260 if P_ else 300) if tries < 2500 else 120
        if wide and tries < 2500 and any(abs(x - q[0]) < cw1 * ss_w * 1.2 and abs(y - q[1]) < ch0 * ss_w * 1.12 for q in sc_):
            continue
        if all(math.hypot(x - q[0], (y - q[1]) * 1.4) > (0 if wide and tries < 2500 else mind) for q in sc_):
            sc_.append([round(x, 1), round(y, 1), round(R.uniform(-12, 12), 2)])
    while len(sc_) < n:
        sc_.append([W / 2 + R.uniform(-300, 300), H / 2 + R.uniform(-300, 300), 0])
    wr = f'<div class="ab r7-wr" style="width:{W}px; height:{H}px">{cards}</div>'
    ring = (f'<svg class="f7s r7-ring" width="{W}" height="{H}"><circle cx="{rc[0]:.0f}" cy="{rc[1]:.0f}" r="{Rr:.0f}" fill="none" stroke="var(--fg)" stroke-opacity=".28" '
            f'stroke-width="3" stroke-dasharray="6 14"/></svg>')
    _css(X)
    flo = ""
    if P_ and col and n <= 6:
        # the column runs on into the floor: dimmed further rows on the same path, in perspective
        gh = ""
        for j in range(7):
            gh += (f'<div style="position:absolute; left:{x_c - cw1 / 2 + W:.0f}px; top:{j * rowH:.0f}px; width:{cw1:.0f}px; height:{ch1:.0f}px; border-radius:min(var(--k-r), 20px); '
                   f'background:color-mix(in srgb, var(--card) 85%, transparent); border:3px solid color-mix(in srgb, var(--fg) 22%, transparent); opacity:{0.55 - j * 0.07:.2f}">'
                   f'<i style="position:absolute; left:24px; top:50%; width:{min(ch1 * 0.62, 84) * 1.3:.0f}px; height:{min(ch1 * 0.62, 84) * 1.3:.0f}px; margin-top:{-min(ch1 * 0.62, 84) * 0.65:.0f}px; border-radius:50%; '
                   f'border:4px solid var(--mark-card); opacity:.6"></i>'
                   f'<i style="position:absolute; left:{min(ch1 * 0.62, 84) * 1.3 + 50:.0f}px; top:44%; width:{cw1 * 0.38:.0f}px; height:18px; border-radius:9px; background:color-mix(in srgb, var(--fg) 26%, transparent)"></i></div>')
        path = (f'<div style="position:absolute; left:{x_c - 4 + W:.0f}px; top:-40px; width:8px; height:{7 * rowH + 40:.0f}px; '
                f'background:repeating-linear-gradient(180deg, var(--mark) 0 26px, transparent 26px 50px); opacity:.5"></div>')
        flo = (f'<div class="ab r7-fl" style="top:1362px; width:{W}px; height:{H - 1362}px; overflow:hidden; perspective:900px; perspective-origin:{x_c:.0f}px 0; '
               f'-webkit-mask-image:linear-gradient(180deg, #000 55%, transparent); mask-image:linear-gradient(180deg, #000 55%, transparent)">'
               f'<div style="position:absolute; left:{-W:.0f}px; top:0; width:{W * 3}px; height:{7 * rowH:.0f}px; transform-origin:50% 0; transform:rotateX(52deg)">{path}{gh}</div></div>')
    inner = f'<div class="x7-root ab" data-layout-allow-occlusion style="width:{W}px; height:{H}px">{flo}{ring}{wr}</div>{head}'
    body, pal = _body(X, p, inner, "rg7")
    s, k_ = A.stage(X, cid, t, d, p, body)
    sv = f"{s} .rg7"
    if head:
        A.head_in(X, sv, t, k_)
    key = C5._key_time(X, p, t, d, raw[seq[0]]["text"], 0.55, lo=min(2.2, d * 0.6), hi=1.0)
    p2 = key - 0.8
    p1 = max(t + 0.5, min(t + 0.6, p2 - 1.0))
    p1d = min(0.8, p2 - 0.15 - p1)
    if col:
        sr = max(0.45, min(0.8, 42.0 / lpx_col)) if n <= 8 else 0.48
        ss = min(0.9, sr + 0.18)
    else:
        sr = 0.72 if n <= 7 else 0.55
        ss = 0.8
        if wide:
            sr, ss = sr_w, ss_w
    cfg = {"PORT": 1 if P_ else 0, "W": W, "H": H, "t": t, "rank": rank, "sc": sc_, "k0": k0, "k1": k1, "al0": al0, "al1": al1, "sp0": sp0, "sp1": sp1,
           "A0": A0, "A1": A1, "ss": ss, "sr": sr, "cw0": cw0, "cw1": cw1, "ch0": ch0, "ch1": ch1, "panY": pan, "drift": 8.0, "tilt": 0.5, "col": 1 if col else 0, "ins0": [0] * n,
           "cap": 0 if P_ or not subs else 944}      # 16:9: top of the caption line
    tw = []
    for i in range(n):
        tw.append(f'tl.fromTo(V.ins,{{{i}:0}},{{{i}:1,duration:0.45,ease:"expo.out",immediateRender:false,onUpdate:draw}},{t + 0.05 + 0.035 * i:.3f});')
    tw.append(f'tl.fromTo(V,{{a:0}},{{a:1,duration:{p1d:.3f},ease:"power3.inOut",immediateRender:false,onUpdate:draw}},{p1:.3f});')
    tw.append(f'tl.fromTo(V,{{b:0}},{{b:1,duration:0.8,ease:"power2.inOut",immediateRender:false,onUpdate:draw}},{p2:.3f});')
    if pan > 0 and key + 0.7 < t + d - 0.6:
        tw.append(f'tl.fromTo(V,{{pan:0}},{{pan:1,duration:{t + d - 0.45 - key - 0.7:.3f},ease:"power2.inOut",immediateRender:false,onUpdate:draw}},{key + 0.7:.3f});')
    js = (RING_JS.replace("__S__", sv).replace("__CFG__", A.js(cfg)).replace("__GATE__", GATEJS).replace("__D__", f"{d:.3f}")
          .replace("__T__", f"{t:.3f}").replace("__TW__", "".join(tw)))
    X.tw(js)
    # order numbers count in 1 → N, 40 ms apart, in rank order
    for r_ in range(n):
        i = seq[r_]
        X.tw(f'tl.fromTo("{sv} .r7-c:nth-child({i + 1}) .r7-no", {{scale:0.4, opacity:0}}, {{scale:1, opacity:1, duration:0.32, ease:"back.out(3)", immediateRender:true}}, {key + 0.04 * r_:.3f});')
    X.tw(f'tl.fromTo("{sv} .r7-fl", {{opacity:0, y:60}}, {{opacity:1, y:0, duration:0.7, ease:"power3.out", immediateRender:true}}, {p2 + 0.35:.3f});')
    X.tw(f'tl.fromTo("{sv} .r7-ring", {{opacity:0}}, {{keyframes:[{{opacity:1, duration:0.3}}, {{opacity:1, duration:{max(0.1, p2 - p1 - 0.3):.3f}}}, {{opacity:0, duration:0.4}}], immediateRender:true}}, {p1:.3f});')
    _exit(X, sv, t, d)
    X.sfx(p1, "whoosh_soft", 0.35)
    X.sfx(p2, "whoosh_soft", 0.3)
    X.sfx(key, "pop", 0.4, at="hit")


# ================================================================================================ squeeze_strips
SQUEEZE_JS = r"""(()=>{
const R=document.querySelector("__S__"); if(!R) return; const C=__CFG__; const PORT=C.PORT;
const ps=[...R.querySelectorAll(".q7-p")], im=ps.map(e=>e.querySelector(".q7-im")), ti=ps.map(e=>e.querySelector(".q7-ti")), sb=ps.map(e=>e.querySelector(".q7-sb")), vl=ps.map(e=>e.querySelector(".veil")), bgs=[...R.querySelectorAll(".q7-bg")];
const V={s:0, ins:C.ins0.slice()};
const ez=(u)=>u<=0?0:(u>=1?1:(u<0.5?4*u*u*u:1-Math.pow(-2*u+2,3)/2));
const draw=()=>{ const tt=C.t+V.s; const N=C.N; let k=-1; for(let j=0;j<C.T.length;j++){ if(tt>=C.T[j]) k=j; }
  const act=(j)=>j<0?-1:C.seq[j]; const e=k<0?0:ez((tt-C.T[k])/C.gl);
  const wt=(i,a)=>a<0?1:(i===a?C.wa:C.wb);
  const ws=[]; let tot=0; for(let i=0;i<N;i++){ const w=wt(i,act(k-1))*(1-e)+wt(i,act(k))*e; ws.push(w); tot+=w; }
  const room=C.span-C.gap*(N-1); let pos=C.p0;
  for(let i=0;i<N;i++){ const sz=room*ws[i]/tot; const ain=V.ins[i];
    const on=(act(k)===i?e:0)+(act(k-1)===i&&k>0?1-e:0);
    const e_=ps[i]; if(PORT){ e_.style.top=pos.toFixed(1)+"px"; e_.style.height=sz.toFixed(1)+"px"; } else { e_.style.left=pos.toFixed(1)+"px"; e_.style.width=sz.toFixed(1)+"px"; }
    e_.style.opacity=Math.min(1,ain*1.5).toFixed(3); e_.style.transform=PORT?"translateX("+((1-ain)*120).toFixed(1)+"px)":"translateY("+((1-ain)*120).toFixed(1)+"px)";
    // the picture keeps the active panel's size, centred: widening the panel reveals it (clip), it never scales with it
    const last=(act(k)===i&&k>=0)?C.T[k]:-99; const st=1+0.06*Math.max(0,1-Math.max(0,(tt-last-0.2))/0.9);
    if(im[i]){ im[i].style.transform="translate(-50%,-50%) scale("+(act(k)===i?st:1.0).toFixed(4)+")"; }
    if(vl[i]) vl[i].style.opacity=(0.5*(1-on)).toFixed(3);
    if(ti[i]){ const r=PORT?0:-90*(1-on); const sc=1+(C.big[i]-1)*on; ti[i].style.transform=(PORT?"":"translateX("+(C.tpx*(1-on)).toFixed(1)+"px) ")+"rotate("+r.toFixed(2)+"deg) scale("+sc.toFixed(4)+")";
      if(PORT){ ti[i].style.top=(C.rowT+(sz-C.rowT-C.bpad-C.tpx*C.big[i])*on).toFixed(1)+"px"; ti[i].style.left=(C.rowL+(C.pad-C.rowL)*on).toFixed(1)+"px"; } }
    if(sb[i]) sb[i].style.opacity=Math.max(0,(on-0.6)/0.4).toFixed(3);
    pos+=sz+C.gap; }
  bgs.forEach((b,i)=>{ const on=(act(k)===i?e:0)+(act(k-1)===i&&k>0?1-e:0); b.style.opacity=(on*C.bgo).toFixed(3); });
};
draw();
tl.fromTo(V,{s:0},{s:__D__,duration:__D__,ease:"none",immediateRender:false,onUpdate:draw},__T__);
__TW__
})();"""


def squeeze_strips(X, cid, t, d, p):
    """压缩展开 Squeeze Strips: 4–6 panels side by side (stacked in 9:16); the active one is wide, the others are thin
    strips that still show a big index number and a spine title, so the viewer always sees what is still to come. The
    selection moves through `seq`; the widths flow over 0.5 s, the newly wide panel's picture is revealed by its clip
    (never stretched), its title turns from the spine to horizontal (16:9) and the picture settles 1.06 → 1."""
    F = "squeeze_strips"
    P_ = X.portrait
    W, H = X.W, X.H
    raw = p.get("items")
    if raw in (None, "", []):
        _err(F, "缺 `items`：4–6 个面板，如 [{\"title\": \"方法一\", \"image\": 图片, \"text\": 一句说明}]")
    items = C5._items(F, p, "items", 4, 6, "4–6 个 {title, image}")
    if len(items) < 4:
        _err(F, f"`items` 要 4–6 个面板（现在 {len(items)} 个）")
    n = len(items)
    for it in items:
        if not it["text"]:
            _err(F, "`items` 里每个面板都要有 `title`")
    seq = p.get("seq")
    if seq in (None, "", []):
        seq = list(range(n))
    else:
        if not isinstance(seq, (list, tuple)):
            _err(F, "`seq` 写展开顺序，如 [1, 2, 3, 4]")
        try:
            seq = [int(x) - 1 for x in seq]
        except (TypeError, ValueError):
            _err(F, "`seq` 里要写整数（第几个面板，从 1 开始）")
        if any(not 0 <= x < n for x in seq):
            _err(F, f"`seq` 里的数要在 1 到 {n} 之间")
    G = A.frame(X, p)
    title = str(p.get("title") or "")
    head, hh = ("", 0)
    if title:
        head, hh = A.head(X, p, G["x0"], G["y0"], G["w"])
    gap = 14.0
    wa, wb = 2.6, 0.8
    tot_w = wa + wb * (n - 1)
    if P_:
        x0, x1 = 60.0, 1020.0
        y0 = max(260.0, G["y0"] + hh + 10)
        y1 = 1350.0
        span = y1 - y0
        p0 = y0
        act_sz = (span - gap * (n - 1)) * wa / tot_w
        strip_sz = (span - gap * (n - 1)) * wb / tot_w
        pw, ph = x1 - x0, act_sz            # picture box = the active panel
        tpx = 46.0
        pad = 34.0
    else:
        x0, x1 = 60.0, 1860.0
        y0 = max(G["y0"] + hh + 8, 110.0)
        y1 = min(G["y1"] + 10, 950.0)
        span = x1 - x0
        p0 = x0
        act_sz = (span - gap * (n - 1)) * wa / tot_w
        strip_sz = (span - gap * (n - 1)) * wb / tot_w
        pw, ph = act_sz, y1 - y0
        # spine titles 56 px; a long title shrinks all spines together (down to 44 px) before it is refused
        tpx = max(44.0, min(56.0, (y1 - y0 - 200) / max(FT.width(it["text"]) for it in items)))
        pad = 30.0
    big = []
    panels = ""
    bgs = ""
    for i, it in enumerate(items):
        med = it["media"]
        sub = str(it.get("sub") or it.get("note") or it.get("desc") or "")
        tw_ = FT.width(it["text"]) * tpx
        if P_:
            bmax = min(2.0, (pw - 2 * pad - 20) / max(1, tw_))
        else:
            bmax = min(1.7, (pw - 2 * pad - 20) / max(1, tw_))
        if tw_ > (y1 - y0 - 200) and not P_:
            _err(F, f"面板标题「{it['text']}」太长，竖着的书脊放不下——控制在 13 个字以内")
        if P_ and tw_ > pw - 2 * pad - 160:
            _err(F, f"面板标题「{it['text']}」太长——竖屏一行放不下，控制在 14 个字以内")
        big.append(round(max(1.0, bmax), 3))
        pic = ""
        if med:
            pic = (f'<div class="q7-im" style="position:absolute; left:50%; top:50%; width:{pw:.0f}px; height:{ph:.0f}px; transform:translate(-50%,-50%)">'
                   f'<img src="{C5._pic(X, med)}" alt="" style="width:100%; height:100%; object-fit:cover; display:block"></div>')
            bgs += (f'<div class="ab q7-bg" style="width:{W}px; height:{H}px; opacity:0; z-index:0"><img src="{C5._pic(X, med)}" alt="" '
                    f'style="width:100%; height:100%; object-fit:cover; filter:blur(36px) saturate(1.1); transform:scale(1.15)"></div>')
        else:
            # every panel has its own ground; with words only, the open panel's number stands under the panels in 9:16
            huge = ""
            if P_:
                huge = (f'<div class="num" data-safe="ignore" data-layout-ignore style="position:absolute; right:-20px; top:1390px; font-size:760px; line-height:1; '
                        f'color:color-mix(in srgb, var(--mark) 45%, var(--bg))">{i + 1:02d}</div>')
            bgs += f'<div class="ab q7-bg" style="width:{W}px; height:{H}px; opacity:0; z-index:0; overflow:hidden">{huge}</div>'
        grad = ("linear-gradient(0deg, color-mix(in srgb, var(--bg) 88%, transparent) 0%, color-mix(in srgb, var(--bg) 40%, transparent) 38%, transparent 62%)"
                if not P_ else "linear-gradient(90deg, color-mix(in srgb, var(--bg) 95%, transparent) 0%, color-mix(in srgb, var(--bg) 84%, transparent) 34%, color-mix(in srgb, var(--bg) 34%, transparent) 58%, transparent 80%)")
        if med and not P_:
            grad = "linear-gradient(180deg, color-mix(in srgb, var(--bg) 92%, transparent) 0, color-mix(in srgb, var(--bg) 80%, transparent) 120px, transparent 250px), " + grad
        ipx = 110 if not P_ else min(96, strip_sz * 0.66)
        ix = (f'<div class="num" style="position:absolute; left:{pad:.0f}px; top:{pad - 6:.0f}px; font-size:{ipx:.0f}px; color:var(--mark); '
              f'text-shadow:0 4px 20px color-mix(in srgb, var(--bg) 70%, transparent)">{i + 1:02d}</div>')
        if P_:
            row_l = pad + ipx * 1.35 + 18
            row_t = (strip_sz - tpx * 1.2) / 2
            tit = (f'<div class="dsp q7-ti" data-layout-allow-occlusion style="position:absolute; left:{row_l:.0f}px; top:{row_t:.0f}px; font-size:{tpx:.0f}px; color:var(--fg); transform-origin:0 0; white-space:nowrap; '
                   f'text-shadow:0 2px 14px var(--bg)">{K.hl_html(X, it["text"])}</div>')
            ix = (f'<div class="num" style="position:absolute; left:{pad:.0f}px; top:{(strip_sz - ipx) / 2:.0f}px; font-size:{ipx:.0f}px; color:var(--mark); '
                  f'text-shadow:0 4px 20px color-mix(in srgb, var(--bg) 70%, transparent)">{i + 1:02d}</div>')
        else:
            tit = (f'<div class="dsp q7-ti" data-layout-allow-occlusion style="position:absolute; left:{pad:.0f}px; bottom:{pad:.0f}px; line-height:1.15; font-size:{tpx:.0f}px; color:var(--fg); transform-origin:0 100%; '
                   f'white-space:nowrap; text-shadow:0 2px 14px var(--bg)">{K.hl_html(X, it["text"])}</div>')
        subh = ""
        if sub:
            spx, sl = C5._fit(sub, pw - 2 * pad - 40, 50 if P_ else 38, 44 if P_ else 34, 2)
            if P_:
                subh = (f'<div class="lbl q7-sb" style="position:absolute; left:{pad:.0f}px; right:{pad + 60:.0f}px; top:{pad + ipx + 40:.0f}px; font-size:{spx:.0f}px; color:var(--fg); opacity:0; '
                        f'"><span style="background:color-mix(in srgb, var(--bg) 82%, transparent); padding:4px 14px; border-radius:8px">{X.rich(sl[0])}</span></div>')
            else:
                subh = (f'<div class="lbl q7-sb" style="position:absolute; left:{pad:.0f}px; right:{pad:.0f}px; top:{pad + ipx + 14:.0f}px; font-size:{spx:.0f}px; color:var(--fg); opacity:0; '
                        f'"><span style="background:color-mix(in srgb, var(--bg) 82%, transparent); padding:4px 14px; border-radius:8px">{X.rich(sl[0])}</span></div>')
        fill = "" if med else f'<div style="position:absolute; inset:0; background:color-mix(in srgb, var(--mark) {14 + 8 * (i % 3)}%, var(--card))"></div>'
        pos = (f"left:{x0:.0f}px; width:{x1 - x0:.0f}px; top:{y0:.0f}px; height:{strip_sz:.0f}px" if P_ else f"top:{y0:.0f}px; height:{y1 - y0:.0f}px; left:{x0:.0f}px; width:{strip_sz:.0f}px")
        panels += (f'<div class="q7-p" style="position:absolute; {pos}; overflow:hidden; border-radius:min(var(--k-r), 18px); z-index:5; '
                   f'background:var(--card); box-shadow:0 24px 60px rgba(0,0,0,.3)">{fill}{pic}<div class="veil" style="opacity:.5"></div>'
                   f'<div style="position:absolute; inset:0; pointer-events:none; background:{grad}"></div>{ix}{subh}{tit}</div>')
    _css(X)
    inner = f'<div class="x7-root ab" data-layout-allow-occlusion style="width:{W}px; height:{H}px">{bgs}{panels}</div>{head}'
    body, pal = _body(X, p, inner, "sq7")
    s, k_ = A.stage(X, cid, t, d, p, body)
    sv = f"{s} .sq7"
    if head:
        A.head_in(X, sv, t, k_)
    # activation times: each item's own `at`, else evenly through the beat
    ns = len(seq)
    first = t + 0.55
    hold = p.get("hold")
    if hold not in (None, ""):
        hold = _num(F, p, "hold", 1.2, 0.6, 10)
    else:
        hold = max(0.6, (t + d - 0.6 - first) / ns)
    T = []
    for j, i in enumerate(seq):
        tj = None
        v = items[i].get("at")
        if v not in (None, ""):
            tj = K.U.when(X, v, t, None)
        if tj is None and getattr(X, "chars", None) and p.get("at") is None:
            tj = X.spoken_at(A.strip(items[i]["text"]), t + 0.3, t + d)
        if tj is None:
            tj = first + j * hold
        if T and tj < T[-1] + 0.6:
            tj = T[-1] + 0.6
        T.append(round(min(tj, t + d - 0.5), 3))
    cfg = {"PORT": 1 if P_ else 0, "t": t, "N": n, "seq": seq, "T": T, "gl": 0.5, "wa": wa, "wb": wb, "span": span, "gap": gap, "p0": p0, "big": big,
           "rowT": (strip_sz - tpx * 1.2) / 2, "rowL": (pad + min(96, strip_sz * 0.66) * 1.35 + 18) if P_ else 0, "pad": pad, "bpad": pad, "tpx": tpx * 1.2,
           "bgo": 0.6, "ins0": [0] * n}
    tw = []
    for i in range(n):
        tw.append(f'tl.fromTo(V.ins,{{{i}:0}},{{{i}:1,duration:0.5,ease:"expo.out",immediateRender:false,onUpdate:draw}},{t + 0.04 + 0.06 * i:.3f});')
    js = (SQUEEZE_JS.replace("__S__", sv).replace("__CFG__", A.js(cfg)).replace("__D__", f"{d:.3f}").replace("__T__", f"{t:.3f}").replace("__TW__", "".join(tw)))
    X.tw(js)
    _exit(X, sv, t, d, sc=1.0, dy=-20)
    for tj in T:
        X.sfx(tj, "whoosh_soft", 0.3)
        X.sfx(tj + 0.5, "pop", 0.3, at="hit")


FX = {"vertigo": vertigo, "orbit_select": orbit_select, "spiral_gather": spiral_gather, "curve_conveyor": curve_conveyor,
      "ring_to_path": ring_to_path, "squeeze_strips": squeeze_strips}
