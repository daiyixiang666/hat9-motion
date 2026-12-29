"""fx5 hooks · six first-three-seconds openers built on a CONTRAST premise that is fully on screen within 1.2 s:

versus_slam     two facts collide: two slabs slam together from opposite sides at the cue, a shock line and a camera
                jolt at the seam; with scale: true each slab carries a solid block whose AREA is its true value
myth_bust       the common belief is set as a clean statement; a verdict die stamps across it, it cracks and greys,
                breaks apart and falls, and the real fact pushes up from underneath, bigger
tiny_vs_giant   tight on the small thing and its number, then one continuous move out reveals the giant beside it at
                true relative scale (area or length); past what a frame can hold, a break mark and "×N"
price_tag_flip  an object card with a price tag on a string, swinging (a damped pendulum, pure function of time): the
                tag flips to the real number, grows heavy, the string goes taut and the card tilts under it
blank_fill      a sentence with a blank; ~0.8 s of digit noise (or the user's own guesses) ticks in the slot, then the
                true value drops in with a hit and the sentence re-flows, glyph by glyph, around its size
receipt_zoom    a long receipt / table made only of the user's rows; a loupe glides to the one shocking line and
                magnifies it, the rest blurs, and the line lifts out to become the headline

Every effect has its own 16:9 and 9:16 composition (9:16: text inside y 200–1350, x ≤ 960 below y 960, the picture
running on past the bottom edge). The key moment lands on `at` ("@词" or seconds into the beat). Each ends with its key
value isolated (the rest dimmed) so the next beat's transition can pick it up. Colours come only from style tokens.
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

FRAME = 1.0 / 30

CSS = r"""
.h5-root { position:absolute; inset:0; }
.h5-root .abs { position:absolute; left:0; top:0; }
.h5-root svg.h5-svg { position:absolute; left:0; top:0; overflow:visible; }
.h5-root .num { font-family:var(--f-num, var(--f-display)); font-weight:900; font-variant-numeric:tabular-nums; line-height:1; white-space:nowrap; letter-spacing:-.02em; }
.h5-root .lab { position:absolute; font-family:var(--f-body); font-weight:800; line-height:1.25; white-space:nowrap; }
.h5-root .lab .sl, .h5-root .big .sl { display:block; white-space:nowrap; }
.h5-root .big { position:absolute; font-family:var(--f-display); font-weight:900; line-height:1.18; }
.h5-root .cam { position:absolute; inset:0; }
.h5-root .u5-root { font-size:.5em; margin-left:.12em; font-family:var(--f-display); font-weight:900; letter-spacing:0; }

/* versus_slam */
.h5-root .vs-slab { position:absolute; box-sizing:border-box; overflow:hidden; }
.h5-root .vs-slab .face { position:absolute; inset:0; }
.h5-root .vs-slab img.bg { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; display:block; }
.h5-root .vs-slab .scrim { position:absolute; inset:0; }
.h5-root .vs-slab .grain { position:absolute; inset:0; opacity:.5;
  background-image:repeating-linear-gradient(135deg, color-mix(in srgb, currentColor 7%, transparent) 0 2px, transparent 2px 22px); }
.h5-root .vs-edge { position:absolute; }
.h5-root .vs-val { position:absolute; }
.h5-root .vs-val .u { font-family:var(--f-display); font-weight:900; letter-spacing:0; }
.h5-root .vs-mass { position:absolute; box-sizing:border-box; }
.h5-root .vs-ghost { position:absolute; font-family:var(--f-num, var(--f-display)); font-weight:900; line-height:1; white-space:nowrap; letter-spacing:-.03em; }
.h5-root .vs-spark { position:absolute; left:0; top:0; border-radius:2px; }
.h5-root .vs-flash { position:absolute; inset:0; background:#fff; opacity:0; mix-blend-mode:screen; }
.h5-root .vs-dim { position:absolute; inset:0; background:#000; opacity:0; }

/* myth_bust */
.h5-root .mb-card { outline:2px solid color-mix(in srgb, var(--fg) 16%, transparent); outline-offset:-2px; position:absolute; box-sizing:border-box; background:var(--card); color:var(--card-fg); border-radius:min(var(--k-r), 22px);
  box-shadow:var(--k-sh); border:var(--k-bw) solid color-mix(in srgb, var(--card-fg) 18%, transparent); }
.h5-root .mb-piece { position:absolute; left:0; top:0; }
.h5-root .mb-kick { position:absolute; font-family:var(--f-body); font-weight:800; color:color-mix(in srgb, var(--card-fg) 60%, transparent); white-space:nowrap; letter-spacing:.04em; }
.h5-root .mb-myth { position:absolute; font-family:var(--f-display); font-weight:900; line-height:1.22; color:var(--card-fg); }
.h5-root .mb-myth .sl { display:block; white-space:nowrap; }
.h5-root .mb-quote { position:absolute; font-family:var(--f-display); font-weight:900; line-height:1; color:color-mix(in srgb, var(--card-fg) 14%, transparent); }
.h5-root .mb-stamp { position:absolute; box-sizing:border-box; display:flex; align-items:center; justify-content:center; border-radius:14%;
  font-family:var(--f-display); font-weight:900; line-height:1; white-space:nowrap; }
.h5-root .mb-stamp i { position:absolute; inset:9%; border-radius:10%; border:5px solid currentColor; }
.h5-root .mb-plate { position:absolute; box-sizing:border-box; background:var(--mark); color:var(--on-mark); border-radius:min(var(--k-r), 22px);
  box-shadow:0 40px 90px rgba(0,0,0,.35); overflow:hidden; }
.h5-root .mb-plate .shine { position:absolute; left:-30%; top:0; width:30%; height:100%; background:linear-gradient(100deg, transparent, rgba(255,255,255,.28), transparent); }
.h5-root .mb-sub { position:absolute; font-family:var(--f-body); font-weight:900; white-space:nowrap; letter-spacing:.06em; }
.h5-root .mb-fact { position:absolute; font-family:var(--f-display); font-weight:900; line-height:1.22; }
.h5-root .mb-fact .sl { display:block; white-space:nowrap; }
.h5-root .mb-fact .em { background:var(--on-mark); color:var(--mark); padding:0 .12em; border-radius:.08em; display:inline-block; line-height:1.12; }
.h5-root .mb-fact .rs { display:block; }
.h5-root .mb-fact .em-hero { display:inline-block; line-height:1; color:var(--on-mark); white-space:nowrap; }

/* tiny_vs_giant */
.h5-root .tg-scene { position:absolute; inset:0; overflow:hidden; }
.h5-root .tg-floor { position:absolute; left:0; width:100%; box-sizing:border-box; border-top:4px solid var(--fg);
  background-color:color-mix(in srgb, var(--fg) 7%, var(--bg)); }
.h5-root .tg-obj { position:absolute; left:0; top:0; box-sizing:border-box; overflow:hidden; }
.h5-root .tg-obj img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; display:block; }
.h5-root .tg-big { background:var(--fg); }
.h5-root .tg-grid { position:absolute; inset:0; opacity:0;
  background-image:linear-gradient(to right, color-mix(in srgb, var(--bg) 38%, transparent) 1px, transparent 1px),
                   linear-gradient(to bottom, color-mix(in srgb, var(--bg) 38%, transparent) 1px, transparent 1px); }
.h5-root .tg-small { background:var(--mark); }
.h5-root .tg-ring { position:absolute; left:0; top:0; border-radius:50%; border:4px solid var(--mark); box-sizing:border-box; opacity:0; }
.h5-root .tg-tag { position:absolute; left:0; top:0; transform-origin:0 0; }
.h5-root .tg-tag .v { font-family:var(--f-num, var(--f-display)); font-weight:900; line-height:1; white-space:nowrap; color:var(--mark); display:block; }
.h5-root .tg-tag .l { font-family:var(--f-body); font-weight:800; line-height:1.25; white-space:nowrap; color:var(--fg); display:block; }
.h5-root .tg-tag.chip { background:var(--bg); border-radius:min(var(--k-rs), 14px); padding:14px 22px; box-shadow:0 10px 30px rgba(0,0,0,.25); }
.h5-root .tg-brk { position:absolute; opacity:0; }
.h5-root .tg-head .v { font-family:var(--f-num, var(--f-display)); font-weight:900; line-height:1; white-space:nowrap; color:var(--fg); display:block;
  text-shadow:3px 0 0 var(--bg), -3px 0 0 var(--bg), 0 3px 0 var(--bg), 0 -3px 0 var(--bg), 2px 2px 0 var(--bg), -2px 2px 0 var(--bg), 2px -2px 0 var(--bg), -2px -2px 0 var(--bg); }
.h5-root .tg-head .l { font-family:var(--f-body); font-weight:800; line-height:1.25; color:var(--muted); display:block; white-space:nowrap; }
.h5-root .tg-ratio { position:absolute; font-family:var(--f-num, var(--f-display)); font-weight:900; white-space:nowrap; line-height:1.1;
  background:var(--mark); color:var(--on-mark); padding:.08em .3em; border-radius:min(var(--k-rs), 14px); }
.h5-root .tg-note { position:absolute; font-family:var(--f-body); font-weight:800; color:var(--muted); white-space:nowrap; }
.h5-root .tg-head .sl { display:block; white-space:nowrap; }
.h5-root .tg-glab { background:var(--bg); padding:.3em .55em; border-radius:min(var(--k-rs), 10px); }
.h5-root .tg-glab .l { color:var(--fg) !important; }
.h5-root .tg-note.chip { color:var(--fg); background:var(--bg); padding:.15em .5em; border-radius:min(var(--k-rs), 10px); }

/* price_tag_flip */
.h5-root .pt-card { outline:2px solid color-mix(in srgb, var(--fg) 16%, transparent); outline-offset:-2px; position:absolute; box-sizing:border-box; background:var(--card); color:var(--card-fg); border-radius:min(var(--k-r), 26px); overflow:hidden;
  box-shadow:var(--k-sh); border:var(--k-bw) solid color-mix(in srgb, var(--card-fg) 18%, transparent); }
.h5-root .pt-card img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; display:block; }
.h5-root .pt-card .pat { position:absolute; inset:0; background-image:repeating-linear-gradient(-45deg, color-mix(in srgb, var(--card-fg) 6%, transparent) 0 3px, transparent 3px 26px); }
.h5-root .pt-card .band { position:absolute; left:0; right:0; }
.h5-root .pt-obj { position:absolute; font-family:var(--f-display); font-weight:900; line-height:1.15; }
.h5-root .pt-obj .sl { display:block; white-space:nowrap; }
.h5-root .pt-hole { position:absolute; border-radius:50%; box-sizing:border-box; border:6px solid color-mix(in srgb, var(--card-fg) 55%, transparent); background:var(--bg); }
.h5-root .pt-tag { position:absolute; left:0; top:0; transform-style:preserve-3d; }
.h5-root .pt-in { position:absolute; left:0; top:0; transform-style:preserve-3d; }
.h5-root .pt-side { position:absolute; inset:0; backface-visibility:hidden; -webkit-backface-visibility:hidden; box-sizing:border-box; border-radius:min(var(--k-rs), 14px);
  box-shadow:0 18px 40px rgba(0,0,0,.35); }
.h5-root .pt-side.front { background:var(--fg); color:var(--bg); }
.h5-root .pt-side.back { background:var(--mark); color:var(--on-mark); transform:rotateY(180deg); }
.h5-root .pt-side .gr { position:absolute; left:50%; top:20px; width:40px; height:40px; margin-left:-20px; border-radius:50%; box-sizing:border-box;
  border:7px solid color-mix(in srgb, currentColor 45%, transparent); background:var(--bg); }
.h5-root .pt-side .tl { position:absolute; left:0; width:100%; text-align:center; font-family:var(--f-body); font-weight:800; white-space:nowrap; opacity:.8; }
.h5-root .pt-side .tv { position:absolute; left:0; width:100%; text-align:center; }
.h5-root .pt-floor { position:absolute; height:4px; background:color-mix(in srgb, var(--fg) 30%, transparent); border-radius:2px; }

/* blank_fill */
.h5-root .bf-tk { position:absolute; left:0; top:0; font-family:var(--f-display); font-weight:900; line-height:1; white-space:pre; color:var(--fg); }
.h5-root .bf-slot { position:absolute; left:0; top:0; box-sizing:border-box; border-bottom:10px solid var(--mark); transform-origin:50% 100%; }
.h5-root .bf-noise { position:absolute; left:0; top:0; width:100%; text-align:center; font-family:var(--f-num, var(--f-display)); font-weight:900; line-height:1;
  white-space:nowrap; color:color-mix(in srgb, var(--fg) 55%, transparent); filter:blur(1.2px); letter-spacing:.04em; }
.h5-root .bf-guess { position:absolute; left:0; top:0; width:100%; text-align:center; font-family:var(--f-display); font-weight:900; line-height:1; white-space:nowrap;
  color:var(--muted); opacity:0; }
.h5-root .bf-guess i { position:absolute; left:-4%; top:48%; width:108%; height:.12em; background:var(--k-cut, var(--mark)); transform-origin:0 50%; }
.h5-root .bf-val { position:absolute; left:0; top:0; color:var(--mark); }
.h5-root .bf-ghost { position:absolute; font-family:var(--f-num, var(--f-display)); font-weight:900; line-height:1; white-space:nowrap; letter-spacing:-.03em;
  color:color-mix(in srgb, var(--fg) 6%, transparent); -webkit-text-stroke:3px color-mix(in srgb, var(--fg) 16%, transparent); }
.h5-root .bf-shadow { position:absolute; border-radius:50%; background:radial-gradient(ellipse at 50% 50%, color-mix(in srgb, var(--fg) 38%, transparent), transparent 70%); opacity:0; transform-origin:50% 50%; }
.h5-root .bf-ring { position:absolute; border-radius:50%; border:6px solid var(--mark); opacity:0; box-sizing:border-box; }
.h5-root .bf-dust { position:absolute; border-radius:2px; background:color-mix(in srgb, var(--fg) 55%, transparent); opacity:0; }
.h5-root .bf-note { position:absolute; font-family:var(--f-body); font-weight:800; color:var(--muted); white-space:nowrap; text-align:center; }

/* receipt_zoom */
.h5-root .rz-doc { position:absolute; left:0; top:0; box-sizing:border-box; background:var(--card); color:var(--card-fg); font-family:var(--f-mono, monospace); font-weight:600;
  box-shadow:0 30px 80px rgba(0,0,0,.35); transform-origin:50% 0; }
.h5-root .rz-doc .rw { position:absolute; left:0; width:100%; box-sizing:border-box; white-space:nowrap; display:flex; align-items:baseline; }
.h5-root .rz-doc .rw .lb { flex:0 0 auto; overflow:hidden; text-overflow:clip; white-space:nowrap; }
.h5-root .rz-doc .rw .dt { flex:1 1 0; min-width:0; overflow:hidden; color:color-mix(in srgb, var(--card-fg) 35%, transparent); white-space:nowrap; margin:0 .3em; }
.h5-root .rz-doc .rw .vl { flex:0 0 auto; font-weight:800; }
.h5-root .rz-doc .rw.tot { font-weight:900; }
.h5-root .rz-doc .hd { position:absolute; left:0; width:100%; text-align:center; font-weight:800; white-space:nowrap; }
.h5-root .rz-doc .ln { position:absolute; left:6%; width:88%; border-top:3px dashed color-mix(in srgb, var(--card-fg) 40%, transparent); }
.h5-root .rz-doc .hlbar { position:absolute; left:2%; width:96%; background:color-mix(in srgb, var(--mark-card) 26%, transparent); transform-origin:0 50%; }
.h5-root .rz-lens { position:absolute; left:0; top:0; border-radius:50%; overflow:hidden; box-sizing:border-box; }
.h5-root .rz-lens .rz-in { position:absolute; left:0; top:0; transform-origin:0 0; }
.h5-root .rz-rim { position:absolute; left:0; top:0; border-radius:50%; box-sizing:border-box; border:14px solid var(--fg);
  box-shadow:0 24px 60px rgba(0,0,0,.45), inset 0 0 0 3px color-mix(in srgb, var(--bg) 50%, transparent); pointer-events:none; }
.h5-root .rz-rim i { position:absolute; left:84%; top:84%; width:34%; height:13%; background:var(--fg); border-radius:999px; transform:rotate(45deg); transform-origin:0 50%; }
.h5-root .rz-rim b { position:absolute; inset:0; border-radius:50%; background:radial-gradient(circle at 32% 26%, rgba(255,255,255,.35), transparent 38%); }
.h5-root .rz-head { position:absolute; }
.h5-root .rz-head .l { font-family:var(--f-body); font-weight:800; color:var(--fg); line-height:1.25; display:block; white-space:nowrap; }
.h5-root .rz-head .sl { display:block; white-space:nowrap; }
.h5-root .rz-head .v { color:var(--mark); display:block; margin-top:.1em; }
.h5-root .rz-lift { position:absolute; left:0; top:0; transform-origin:0 0; box-sizing:border-box; background:var(--card); color:var(--card-fg); font-family:var(--f-mono, monospace);
  font-weight:800; white-space:nowrap; display:flex; align-items:baseline; box-shadow:0 20px 50px rgba(0,0,0,.4); opacity:0; }
"""


def _css(X, key, css):
    X.css("fx-h5", CSS)
    if key:
        X.css(f"fx-h5-{key}", css)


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


def _fit(text, w, max_px, min_px, lines=1, lh=1.2):
    """(px, [lines]) — the biggest size ≤ max_px that fits w (and `lines` lines); past min_px the last line is ellipsised."""
    f = FT.fit_text(A.strip(text), w, max_px * lh * lines + 1, max_px, min_px, lh=lh, max_lines=lines)
    return f.px, f.lines


def _lines(X, lines):
    out = ""
    for ln in lines:
        out += f'<span class="sl">{X.rich(ln)}</span>'
    return out


def _num_w(txt):
    """width in em of a figure in the heavy numeral faces (digits ≈ .64 em, separators ≈ .3 em, CJK 1 em)."""
    w = 0.0
    for ch in str(txt):
        if ch.isdigit():
            w += 0.64
        elif ch in ",.:":
            w += 0.3
        elif ch == "%":
            w += 0.9
        elif ch in "+-¥$€£×":
            w += 0.64
        elif ch == " ":
            w += 0.26
        else:
            w += FT.width(ch)
    return w


MULT = [("万亿", 1e12), ("千亿", 1e11), ("百亿", 1e10), ("亿", 1e8), ("千万", 1e7), ("百万", 1e6), ("万", 1e4), ("千", 1e3),
        ("bn", 1e9), ("b", 1e9), ("m", 1e6), ("k", 1e3)]


def _amount(v):
    """a figure the user wrote → float (None when it holds no number): 46479 · "46,479" · "¥4" · "44.5 亿" · "6.2亿元"
    · "97.5%" · "1.2万" · "3.5B". The unit word after the number scales it (万 / 亿 / k / m / b)."""
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip().lower().replace("，", ",")
    m = re.search(r"([-+]?\d[\d,]*(?:\.\d+)?)\s*(万亿|千亿|百亿|亿|千万|百万|万|千|bn|b|m|k)?", s)
    if not m:
        return None
    try:
        x = float(m.group(1).replace(",", ""))
    except ValueError:
        return None
    unit = m.group(2)
    if unit:
        for u, k in MULT:
            if u == unit:
                x *= k
                break
    return x


def _ratio_txt(r):
    """a ratio as the screen shows it: ×1.07 · ×39 · ×1,112,500,000."""
    if r >= 100:
        return f"×{int(round(r)):,}"
    if r >= 10:
        v = round(r, 1)
        if abs(v - round(v)) < 1e-9:
            return f"×{int(round(v))}"
        return f"×{v:.1f}"
    return f"×{r:.2f}"


VAL_RX = re.compile(r"^\s*([-+]?[¥$€£]?\s*\d[\d,]*(?:\.\d+)?\s*%?)\s*(\S.*)?$")


def _split_unit(v):
    """"44.5 亿" → ("44.5", "亿"); "¥4" → ("¥4", ""); "3 小时 20 分钟" → ("3", "小时 20 分钟"); "很多行" → ("很多行", "")."""
    m = VAL_RX.match(str(v))
    if not m:
        return str(v).strip(), ""
    return m.group(1).strip(), (m.group(2) or "").strip()


def _vw(v):
    """width in em of a value set as a big number with its unit at half size."""
    num, unit = _split_unit(v)
    w = _num_w(num)
    if unit:
        w += 0.12 + _num_w(unit) * 0.5
    return w


def _vhtml(X, v):
    num, unit = _split_unit(v)
    if not unit:
        return X.rich(num)
    return f'{X.rich(num)}<span class="u5-root">{X.rich(unit)}</span>'


def _cue(X, p, t, d, dflt, key="at", lo=0.25, tail=0.6):
    """the absolute time of the key moment: p[key] ("@词", "@词+0.2" or seconds into the beat), else t + dflt; kept
    inside [t + lo, t + d − tail]. A cue word missing from the narration falls back to the default with a warning."""
    v = p.get(key)
    x = None
    if v not in (None, ""):
        if isinstance(v, bool):
            _err("hooks", f"`{key}` 要写成 \"@词\" 或秒数")
        if isinstance(v, (int, float)):
            x = t + float(v)
        else:
            try:
                r = X.T(v, t)
            except SystemExit as e:
                _warn(f"{key}={v!r}: {e}; using the default moment")
                r = None
            if r is not None:
                x = float(r)
    if x is None:
        x = t + min(dflt, d * 0.45)
    hi = t + max(lo, d - tail)
    if x > hi:
        x = hi
    if x < t + lo:
        x = t + lo
    return x


class _Rng:
    """a small seeded generator (deterministic per beat text)."""

    def __init__(self, *parts):
        h = 2166136261
        for ch in "|".join(str(x) for x in parts):
            h = ((h ^ ord(ch)) * 16777619) & 0xffffffff
        self.s = h or 1

    def r(self):
        self.s = (1103515245 * self.s + 12345) & 0x7fffffff
        return self.s / 0x7fffffff

    def uni(self, a, b):
        return a + (b - a) * self.r()


def _item(fx, p, key, need_num=False, what=""):
    """p[key] as {"value", "label", "unit", "media", "n"}: a dict, or [value, label], or "value|label"."""
    raw = p.get(key)
    if raw in (None, "", [], {}):
        _err(fx, f"缺少参数 `{key}`（{what}，写成 {{\"value\": \"46,479\", \"label\": \"门店\"}}）")
    if isinstance(raw, dict):
        it = dict(raw)
    elif isinstance(raw, (list, tuple)):
        it = {"value": raw[0] if len(raw) > 0 else "", "label": raw[1] if len(raw) > 1 else ""}
    elif isinstance(raw, (int, float)) and not isinstance(raw, bool):
        it = {"value": raw}
    else:
        parts = str(raw).split("|")
        it = {"value": parts[0].strip(), "label": parts[1].strip() if len(parts) > 1 else ""}
    val = it.get("value")
    if val is None:
        val = it.get("n", it.get("num", ""))
    if isinstance(val, float) and abs(val - round(val)) < 1e-9:
        val = int(round(val))
    if isinstance(val, (int, float)) and not isinstance(val, bool):
        sval = f"{val:,}" if isinstance(val, int) else f"{val:,}"
    else:
        sval = str(val or "").strip()
    if not sval:
        _err(fx, f"`{key}.value` 不能为空（{what}的数字）")
    out = {"value": sval, "label": str(it.get("label") or it.get("text") or it.get("name") or "").strip(),
           "unit": str(it.get("unit") or "").strip(), "media": it.get("media") or it.get("image") or it.get("src")}
    out["n"] = _amount(val)
    if need_num and (out["n"] is None or out["n"] <= 0):
        _err(fx, f"`{key}.value` 要是大于 0 的数字（现在是 {sval!r}），按真实比例画需要读得出数")
    return out


def _media_one(X, src):
    if not src:
        return None
    M = A.load("_media")
    its = M.items(X, {"media": [src]})
    if not its:
        return None
    it = its[0]
    return M.still(X, it)


def _xshake(X, sel, at, amp=22, n=7, axis="x"):
    """a decaying jolt along one axis (the collision's direction), a little on the other."""
    step = 0.035
    other = "y" if axis == "x" else "x"
    for j in range(n):
        a = amp * (0.6 ** j)
        sign = 1 if j % 2 == 0 else -1
        X.tw(f'tl.to("{sel}", {{{axis}:{sign * a:.1f}, {other}:{-sign * a * 0.3:.1f}, rotation:{sign * a * 0.02:.2f}, duration:{step}, ease:"none"}}, {at + j * step:.3f});')
    X.tw(f'tl.to("{sel}", {{x:0, y:0, rotation:0, duration:0.09, ease:"power2.out"}}, {at + n * step:.3f});')


def _zig(rng, x0, y0, x1, y1, n, amp):
    """points of a jagged line from (x0, y0) to (x1, y1)."""
    pts = [(x0, y0)]
    dx = x1 - x0
    dy = y1 - y0
    ln = math.hypot(dx, dy) or 1.0
    nx = -dy / ln
    ny = dx / ln
    for i in range(1, n):
        u = i / n
        o = rng.uni(-amp, amp)
        pts.append((x0 + dx * u + nx * o, y0 + dy * u + ny * o))
    pts.append((x1, y1))
    return " ".join(f"{a:.1f},{b:.1f}" for a, b in pts)


def _sparks_html(n, cx, cy, rng, spread_y, color):
    html = ""
    for i in range(n):
        w = rng.uni(5, 10)
        h = rng.uni(16, 34)
        html += (f'<i class="vs-spark sp{i}" style="width:{w:.0f}px; height:{h:.0f}px; background:{color}; '
                 f'left:{cx:.0f}px; top:{cy + rng.uni(-spread_y, spread_y):.0f}px; opacity:0"></i>')
    return html


def _sparks_tw(X, sel, n, cx, cy, at, axis="x", floor=None):
    """n shards thrown from (cx, cy) at `at`: ballistic (linear sideways, up-then-down vertical), turning, fading."""
    rng2 = _Rng(cx, cy, n)
    for i in range(n):
        side = -1 if i % 2 == 0 else 1
        if axis == "x":
            vx = side * rng2.uni(260, 820)
            vy = -rng2.uni(250, 900)
        else:
            vx = rng2.uni(-900, 900)
            vy = -rng2.uni(300, 1100) if side < 0 else rng2.uni(100, 400)
        dur = rng2.uni(0.7, 1.1)
        g = 2600.0
        t_up = max(0.05, -vy / g) if vy < 0 else 0.05
        if t_up > dur * 0.6:
            t_up = dur * 0.6
        peak = vy * t_up + 0.5 * g * t_up * t_up
        rest = dur - t_up
        drop = peak + 0.5 * g * rest * rest
        if floor is not None and cy + drop > floor:
            drop = floor - cy
        s_ = f"{sel} .sp{i}"
        X.tw(f'tl.set("{s_}", {{opacity:1}}, {at:.3f});')
        X.tw(f'tl.fromTo("{s_}", {{x:0}}, {{x:{vx * dur:.0f}, rotation:{rng2.uni(-540, 540):.0f}, duration:{dur:.3f}, ease:"none", immediateRender:false}}, {at:.3f});')
        X.tw(f'tl.fromTo("{s_}", {{y:0}}, {{keyframes:[{{y:{peak:.0f}, duration:{t_up:.3f}, ease:"power2.out"}}, {{y:{drop:.0f}, duration:{rest:.3f}, ease:"power2.in"}}], immediateRender:false}}, {at:.3f});')
        X.tw(f'tl.to("{s_}", {{opacity:0, duration:0.25, ease:"none"}}, {at + dur - 0.2:.3f});')


# ================================================================================================ versus_slam
def versus_slam(X, cid, t, d, p):
    """两相对撞 Versus Slam: two slabs fly in from opposite sides (left/right in 16:9, top/bottom in 9:16) and slam
    together at the cue: a white-hot shock line on the seam, a ring wave, shards and a camera jolt; they recoil and
    keep grinding. Each slab holds a big value, a short label and optional media. scale: true adds a solid block per
    slab whose AREA is the true value (anchored on the seam). The beat ends with the stressed slab's value isolated."""
    F_ = "versus_slam"
    P = X.portrait
    W, H = X.W, X.H
    G = A.frame(X, p)
    scale = bool(p.get("scale"))
    a = _item(F_, p, "a", need_num=scale, what="左边 / 上面那一块")
    b = _item(F_, p, "b", need_num=scale, what="右边 / 下面那一块")
    hl = p.get("hl")
    if hl not in (None, "", "a", "b"):
        _err(F_, f"`hl` 只能是 \"a\" 或 \"b\"（强调哪一块），现在是 {hl!r}")
    if not hl:
        if a["n"] is not None and b["n"] is not None and a["n"] > b["n"]:
            hl = "a"
        else:
            hl = "b"
    pal, mark, on_mark, mark_card = _colors(X, p)
    hit = _cue(X, p, t, d, 0.42, lo=0.3, tail=0.8)
    rng = _Rng(F_, a["value"], b["value"], a["label"], b["label"])

    # ---- geometry: slab rects (final), text boxes, mass blocks
    top = (G["y0"] + 24) if P else (G["y0"] + 2)
    if P:
        seam = 930.0
        ra = (0.0, top, W, seam - top)
        rb = (0.0, seam, W, H - seam)
    else:
        seam = 960.0
        ra = (0.0, top, seam, H - top)
        rb = (seam, top, W - seam, H - top)
    smax = 300.0 if P else 300.0
    sides = {"a": 0.0, "b": 0.0}
    if scale:
        big = max(a["n"], b["n"])
        sides["a"] = smax * math.sqrt(a["n"] / big)
        sides["b"] = smax * math.sqrt(b["n"] / big)
        for k_ in ("a", "b"):
            if sides[k_] < 3.0:
                sides[k_] = 3.0                     # a speck still shows where it is (true size < 3 px)

    def slab_html(key, it, rect, hot):
        x, y, w, h = rect
        bgc = "var(--mark)" if hot else "var(--fg)"
        fgc = "var(--on-mark)" if hot else "var(--bg)"
        lab_c = f"color-mix(in srgb, {fgc} 78%, transparent)"
        media = _media_one(X, it["media"])
        inner = ""
        if media:
            inner += f'<img class="bg" src="{media}" alt="">'
            inner += f'<div class="scrim" style="background:linear-gradient({"180deg" if P else "90deg"}, color-mix(in srgb, {bgc} 92%, transparent), color-mix(in srgb, {bgc} 55%, transparent))"></div>'
        else:
            inner += '<div class="grain"></div>'
        # text box inside the slab (slab-local coordinates)
        if P:
            tx0 = 60.0
            tx1 = (W - 60 - smax - 30) if scale else 960.0
            if key == "a":
                ty0 = 40.0
                ty1 = seam - 70 - y
            else:
                ty0 = 70.0
                ty1 = 1330.0 - y
        else:
            tx0, tx1 = 46.0, w - 46
            ty0 = (G["y0"] + 40) - y
            ty1 = (560.0 if scale else 860.0) - y
        tw_ = tx1 - tx0
        lpx_max = 64
        lpx, ll = _fit(it["label"], tw_, lpx_max, 44, 2, lh=1.22) if it["label"] else (0, [])
        val = it["value"]
        unit = it["unit"]
        vmax = 280 if not scale else (210 if P else 240)
        avail_h = ty1 - ty0 - (lpx * 1.22 * len(ll) + 18 if ll else 0)
        vmax = min(vmax, avail_h / 1.05)
        wem = _num_w(val) + (0.12 + _num_w(unit) * 0.45 if unit else 0)
        vpx = vmax
        if vpx * wem > tw_ * 0.96:
            vpx = tw_ * 0.96 / wem
        if vpx < 64:
            vpx = 64.0
        upx = vpx * 0.45
        block_h = vpx * 1.0 + (lpx * 1.22 * len(ll) + 18 if ll else 0)
        if P:
            by = ty0 + (ty1 - ty0 - block_h) / 2 if key == "a" else ty0 + 10
        else:
            by = ty0 + (ty1 - ty0 - block_h) / 2
        align = "left" if P else "center"
        lab_html = ""
        if ll:
            lab_html = (f'<div class="lab vs-lab" style="left:{tx0:.0f}px; width:{tw_:.0f}px; top:{by:.0f}px; font-size:{lpx}px; '
                        f'color:{lab_c}; text-align:{align}">{_lines(X, ll)}</div>')
            by += lpx * 1.22 * len(ll) + 18
        u_html = f'<span class="u" style="font-size:{upx:.0f}px; margin-left:.12em">{X.rich(unit)}</span>' if unit else ""
        val_html = (f'<div class="vs-val num" style="left:{tx0:.0f}px; width:{tw_:.0f}px; top:{by:.0f}px; font-size:{vpx:.0f}px; '
                    f'color:{fgc}; text-align:{align}; transform-origin:{"50%" if align == "center" else "0%"} 60%">{X.rich(val)}{u_html}</div>')
        mass = ""
        if scale:
            s_ = sides[key]
            mc = fgc
            if P:
                mx = W - 60 - s_ - (smax - s_) / 2
                my = (seam - y - s_) if key == "a" else 0.0
            else:
                mx = (w - s_) if key == "a" else 0.0
                my = (860.0 - y) - s_
            mass = (f'<div class="vs-mass m{key}" style="left:{mx:.1f}px; top:{my:.1f}px; width:{s_:.1f}px; height:{s_:.1f}px; '
                    f'background:{mc}; transform-origin:{"100%" if (not P and key == "a") else ("50%" if P else "0%")} {"100%" if (P and key == "a") or not P else "0%"}"></div>')
        ghost = ""
        if P and key == "b" and not media:
            # 9:16: the bottom slab runs on under the caption — a huge outlined copy of its value keeps the picture alive
            gpx = 420.0
            gw = _num_w(val) * gpx
            ghost = (f'<div class="vs-ghost" data-layout-allow-overflow data-safe="ignore" style="left:{40:.0f}px; top:{1400 - y:.0f}px; font-size:{gpx:.0f}px; '
                     f'color:color-mix(in srgb, {fgc} 7%, transparent); -webkit-text-stroke:3px color-mix(in srgb, {fgc} 26%, transparent); width:{max(gw, 200):.0f}px">{X.rich(val)}</div>')
        edge = ""
        if P:
            ey = (h - 14) if key == "a" else 0
            edge = f'<div class="vs-edge" style="left:0; top:{ey}px; width:{w:.0f}px; height:14px; background:color-mix(in srgb, {bgc} 70%, #000)"></div>'
        else:
            ex = (w - 14) if key == "a" else 0
            edge = f'<div class="vs-edge" style="left:{ex}px; top:0; width:14px; height:{h:.0f}px; background:color-mix(in srgb, {bgc} 70%, #000)"></div>'
        return (f'<div class="vs-slab s{key}" data-layout-allow-overflow style="left:{x:.0f}px; top:{y:.0f}px; width:{w:.0f}px; height:{h:.0f}px; '
                f'background:{bgc}; color:{fgc}">{inner}{ghost}{mass}{edge}{lab_html}{val_html}<div class="vs-dim"></div></div>')

    html = slab_html("a", a, ra, hl == "a") + slab_html("b", b, rb, hl == "b")
    # shock line + ring at the seam
    if P:
        cpt = (W * rng.uni(0.35, 0.6), seam)
        zl = _zig(rng, -40, seam, W + 40, seam, 16, 26)
        ring = f'<ellipse class="vs-ring" cx="{cpt[0]:.0f}" cy="{cpt[1]:.0f}" rx="160" ry="60" fill="none" stroke="#fff" stroke-width="10" opacity="0"/>'
    else:
        cpt = (seam, H * rng.uni(0.42, 0.58))
        zl = _zig(rng, seam, top - 20, seam, H + 40, 14, 26)
        ring = f'<ellipse class="vs-ring" cx="{cpt[0]:.0f}" cy="{cpt[1]:.0f}" rx="60" ry="170" fill="none" stroke="#fff" stroke-width="10" opacity="0"/>'
    svg = (f'<svg class="h5-svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
           f'<polyline class="vs-glow" points="{zl}" fill="none" stroke="{mark}" stroke-width="30" stroke-linejoin="round" opacity="0" style="filter:blur(10px)"/>'
           f'<polyline class="vs-shock" points="{zl}" fill="none" stroke="#fff" stroke-width="14" stroke-linejoin="round" opacity="0"/>'
           f'{ring}</svg>')
    mass_note = ""
    if scale:
        # the blocks are labelled and stand on a visible baseline, so they read as data, not as a glitch
        mn = str(p.get("scale_label") or "面积 = 数值")
        mpx_ = 30
        mw_ = FT.width(mn) * mpx_ + mpx_
        if P:
            mxx = W - 60 - smax - 24 - mw_
            myy = seam - mpx_ * 0.8 - 2
        else:
            mxx = seam - mw_ / 2
            myy = 878.0
            svg = svg.replace("</svg>", f'<line class="vs-base" x1="160" y1="860" x2="{W - 160}" y2="860" stroke="var(--fg)" stroke-width="4" opacity="0.55"/></svg>')
        mass_note = (f'<div class="lab vs-mnote" style="left:{mxx:.0f}px; top:{myy:.0f}px; font-size:{mpx_}px; padding:.15em .45em; '
                     f'background:var(--bg); color:var(--fg); border-radius:min(var(--k-rs), 10px)">{X.rich(mn)}</div>')
    spark_c = "#ffffff"
    sparks = _sparks_html(22, cpt[0], cpt[1], rng, 0 if P else 120, spark_c)
    title_html = ""
    if p.get("title"):
        # an optional kicker in the seam chip (e.g. "全球门店数")
        tpx, tl_ = _fit(p["title"], 640 if not P else 820, 40 if P else 36, 30, 1)
        tw_ = FT.width(tl_[0]) * tpx + tpx
        if P:
            tx, ty = 60.0, seam - tpx * 0.7 - 2
        else:
            tx, ty = seam - tw_ / 2, top + 16
        title_html = (f'<div class="lab vs-title" style="left:{tx:.0f}px; top:{ty:.0f}px; font-size:{tpx}px; padding:.2em .5em; '
                      f'background:var(--fg); color:var(--bg); border-radius:min(var(--k-rs), 12px)">{X.rich(tl_[0])}</div>')
    inner = f'<div class="cam">{html}{svg}<div class="vs-sparks">{sparks}</div>{title_html}{mass_note}</div><div class="vs-flash"></div>'
    _css(X, "", "")
    body = f'<div class="f2-body h5-root vs" style="--mark:{mark}; --on-mark:{on_mark}; --mark-card:{mark_card}; perspective:1600px">{inner}</div>'
    s, k_ = A.stage(X, cid, t, d, p, body)
    sv = f"{s} .vs"

    # ---- motion: the flight (accelerating, turned a little in depth, blurred), the slam, the recoil, the grind
    fly0 = t + 0.02
    ax = "y" if P else "x"
    rot = "rotationX" if P else "rotationY"
    off_a = -(ra[3] * 0.62 + 120) if P else -(ra[2] * 0.62 + 120)
    off_b = ((1350 - seam) * 0.9 + 160) if P else (rb[2] * 0.62 + 120)
    r_a = -18 if P else 22
    if hit - t > 0.55:
        # a late cue: both slabs are in by 0.32 s, facing off across a gap (both facts readable), creeping in, then slam
        gap_ = 64.0 if P else 80.0
        X.tw(f'tl.fromTo("{sv} .vs-slab.sa", {{{ax}:{off_a:.0f}, {rot}:{r_a}, filter:"blur(10px)"}}, {{{ax}:{-gap_:.0f}, {rot}:0, filter:"blur(0px)", duration:0.3, ease:"power3.out", immediateRender:true}}, {fly0:.3f});')
        X.tw(f'tl.fromTo("{sv} .vs-slab.sb", {{{ax}:{off_b:.0f}, {rot}:{-r_a}, filter:"blur(10px)"}}, {{{ax}:{gap_:.0f}, {rot}:0, filter:"blur(0px)", duration:0.3, ease:"power3.out", immediateRender:true}}, {fly0:.3f});')
        c0 = fly0 + 0.3
        c1 = hit - 0.14
        if c1 - c0 > 0.05:
            X.tw(f'tl.to("{sv} .vs-slab.sa", {{{ax}:{-gap_ * 0.72:.0f}, duration:{c1 - c0:.3f}, ease:"sine.inOut"}}, {c0:.3f});')
            X.tw(f'tl.to("{sv} .vs-slab.sb", {{{ax}:{gap_ * 0.72:.0f}, duration:{c1 - c0:.3f}, ease:"sine.inOut"}}, {c0:.3f});')
        X.tw(f'tl.to("{sv} .vs-slab.sa, {sv} .vs-slab.sb", {{{ax}:0, duration:0.14, ease:"power3.in"}}, {hit - 0.14:.3f});')
    else:
        fdur = max(0.18, hit - fly0)
        X.tw(f'tl.fromTo("{sv} .vs-slab.sa", {{{ax}:{off_a:.0f}, {rot}:{r_a}, filter:"blur(10px)"}}, {{{ax}:0, {rot}:0, filter:"blur(0px)", duration:{fdur:.3f}, ease:"power3.in", immediateRender:true}}, {fly0:.3f});')
        X.tw(f'tl.fromTo("{sv} .vs-slab.sb", {{{ax}:{off_b:.0f}, {rot}:{-r_a}, filter:"blur(10px)"}}, {{{ax}:0, {rot}:0, filter:"blur(0px)", duration:{fdur:.3f}, ease:"power3.in", immediateRender:true}}, {fly0:.3f});')
    if P:
        X.tw(f'tl.to("{sv} .vs-slab.sa", {{keyframes:[{{scaleY:0.95, duration:{2 * FRAME:.3f}}}, {{y:-26, scaleY:1, duration:0.12, ease:"power2.out"}}, {{y:0, duration:0.5, ease:"elastic.out(1, 0.4)"}}], transformOrigin:"50% 100%"}}, {hit:.3f});')
        X.tw(f'tl.to("{sv} .vs-slab.sb", {{keyframes:[{{scaleY:0.97, duration:{2 * FRAME:.3f}}}, {{y:26, scaleY:1, duration:0.12, ease:"power2.out"}}, {{y:0, duration:0.5, ease:"elastic.out(1, 0.4)"}}], transformOrigin:"50% 0%"}}, {hit:.3f});')
    else:
        X.tw(f'tl.to("{sv} .vs-slab.sa", {{keyframes:[{{scaleX:0.95, duration:{2 * FRAME:.3f}}}, {{x:-30, scaleX:1, duration:0.12, ease:"power2.out"}}, {{x:0, duration:0.5, ease:"elastic.out(1, 0.4)"}}], transformOrigin:"100% 50%"}}, {hit:.3f});')
        X.tw(f'tl.to("{sv} .vs-slab.sb", {{keyframes:[{{scaleX:0.95, duration:{2 * FRAME:.3f}}}, {{x:30, scaleX:1, duration:0.12, ease:"power2.out"}}, {{x:0, duration:0.5, ease:"elastic.out(1, 0.4)"}}], transformOrigin:"0% 50%"}}, {hit:.3f});')
    _sparks_tw(X, sv, 22, cpt[0], cpt[1], hit, axis="y" if P else "x", floor=H + 60)
    X.sfx(fly0, "transition", 0.35)
    X.sfx(hit, "slam", 0.6, at="hit")
    # shock line: white-hot for 4 frames, then a thin glowing seam that keeps flickering
    X.tw(f'tl.fromTo("{sv} .vs-shock", {{opacity:1, attr:{{"stroke-width":22}}}}, {{opacity:0.9, attr:{{"stroke-width":4}}, duration:0.35, ease:"power3.out", immediateRender:false}}, {hit:.3f});')
    X.tw(f'tl.set("{sv} .vs-shock, {sv} .vs-glow", {{opacity:0}}, {t:.3f});')
    X.tw(f'tl.fromTo("{sv} .vs-glow", {{opacity:1}}, {{opacity:0.55, duration:0.4, immediateRender:false}}, {hit:.3f});')
    n_fl = max(1, int((t + d - hit - 0.5) / 0.22))
    X.tw(f'tl.to("{sv} .vs-glow", {{opacity:0.25, duration:0.11, ease:"sine.inOut", yoyo:true, repeat:{n_fl * 2 - 1}}}, {hit + 0.45:.3f});')
    X.tw(f'tl.fromTo("{sv} .vs-ring", {{opacity:1, scale:0.2, transformOrigin:"{cpt[0]:.0f}px {cpt[1]:.0f}px"}}, {{opacity:0, scale:3.2, duration:0.55, ease:"power2.out", immediateRender:false}}, {hit:.3f});')
    X.tw(f'tl.set("{sv} .vs-ring", {{opacity:0}}, {t:.3f});')
    X.tw(f'tl.fromTo("{sv} .vs-flash", {{opacity:0.55}}, {{opacity:0, duration:4 * {FRAME:.4f}, ease:"none", immediateRender:false}}, {hit:.3f});')
    _xshake(X, f"{sv} .cam", hit, amp=24, n=7, axis="y" if P else "x")
    X.tw(f'tl.fromTo("{sv} .vs-title", {{scale:0, opacity:0}}, {{scale:1, opacity:1, duration:0.3, ease:"back.out(2.4)", immediateRender:true}}, {hit + 0.05:.3f});')
    # values pop on the impact (a 3-frame scale kick), labels wipe in after
    X.tw(f'tl.fromTo("{sv} .vs-val", {{scale:1.12}}, {{scale:1, duration:0.4, ease:"back.out(2)", immediateRender:false}}, {hit:.3f});')
    X.tw(f'tl.fromTo("{sv} .vs-lab", {{clipPath:"inset(0 100% 0 0)"}}, {{clipPath:"inset(0 -4% 0 0)", duration:0.3, ease:"power3.out", immediateRender:true}}, {min(hit + 0.08, t + 0.3):.3f});')
    if scale:
        X.tw(f'tl.fromTo("{sv} .vs-mass", {{scale:0}}, {{scale:1, duration:0.45, ease:"back.out(1.7)", stagger:0.06, immediateRender:true}}, {hit + 0.12:.3f});')
        X.tw(f'tl.fromTo("{sv} .vs-mnote, {sv} .vs-base", {{opacity:0}}, {{opacity:1, duration:0.3, immediateRender:true}}, {hit + 0.3:.3f});')
    # grind: the two slabs keep pressing into each other (a slow push toward the seam with a small tremor)
    g0 = hit + 0.65
    end = t + d
    if end - g0 > 0.4:
        ax = "y" if P else "x"
        X.tw(f'tl.to("{sv} .vs-slab.sa", {{{ax}:10, duration:{end - g0:.3f}, ease:"sine.inOut"}}, {g0:.3f});')
        X.tw(f'tl.to("{sv} .vs-slab.sb", {{{ax}:-10, duration:{end - g0:.3f}, ease:"sine.inOut"}}, {g0:.3f});')
        X.tw(f'tl.fromTo("{sv} .vs-ghost", {{x:0}}, {{x:-90, duration:{end - t:.3f}, ease:"none", immediateRender:false}}, {t:.3f});')
        A.hold_push(X, f"{sv} .cam", g0, end, 1.03, origin=f"{cpt[0]:.0f}px {cpt[1]:.0f}px")
    # hand-over: the other slab dims, the stressed value grows a touch — the key number is isolated
    lo = "b" if hl == "a" else "a"
    h0 = max(hit + 0.9, end - 0.6)
    if end - h0 > 0.2:
        X.tw(f'tl.to("{sv} .vs-slab.s{lo} .vs-dim", {{opacity:0.45, duration:{end - h0:.3f}, ease:"power2.inOut"}}, {h0:.3f});')
        X.tw(f'tl.to("{sv} .vs-slab.s{hl} .vs-val", {{scale:1.06, duration:{end - h0:.3f}, ease:"power2.inOut"}}, {h0:.3f});')

def _em_lines(X, lines, cls_em="em", cls_rest="rs"):
    """fitted markup lines (*stress* closed per line) → html: stressed runs and the rest in their own spans."""
    out = ""
    for ln in lines:
        parts = str(ln).split("*")
        inner = ""
        for i in range(len(parts)):
            if not parts[i]:
                continue
            if i % 2 == 1:
                inner += f'<span class="{cls_em}">{X.rich(parts[i])}</span>'
            else:
                inner += f'<span class="{cls_rest}">{X.rich(parts[i])}</span>'
        out += f'<span class="sl">{inner}</span>'
    return out


def _poly_split(rng, w, h, ix, iy):
    """a jagged crack through (ix, iy) from the top edge to the bottom edge of a w × h card → (left polygon, right
    polygon, crack points) in card px."""
    pts = []
    n = 7
    top_x = ix + rng.uni(-0.12, 0.08) * w
    bot_x = ix + rng.uni(-0.08, 0.14) * w
    for i in range(n + 1):
        u = i / n
        y = -4 + (h + 8) * u
        if y < iy:
            x = top_x + (ix - top_x) * (y + 4) / max(1.0, iy + 4)
        else:
            x = ix + (bot_x - ix) * (y - iy) / max(1.0, h + 4 - iy)
        if 0 < i < n:
            x += rng.uni(-0.035, 0.035) * w
        pts.append((x, y))
    # make sure the impact point is on the line
    best = 0
    for i in range(len(pts)):
        if abs(pts[i][1] - iy) < abs(pts[best][1] - iy):
            best = i
    pts[best] = (ix, iy)
    left = [(-40, -40)] + [(x, y) for x, y in pts] + [(-40, h + 40)]
    right = [(w + 40, -40)] + [(x, y) for x, y in pts] + [(w + 40, h + 40)]

    def cp(poly):
        return "polygon(" + ", ".join(f"{x:.0f}px {y:.0f}px" for x, y in poly) + ")"
    return cp(left), cp(right), pts


# ================================================================================================ myth_bust
def myth_bust(X, cid, t, d, p):
    """破除误解 Myth Bust: the common belief sits as a clean statement on a card; at the cue a verdict die (default 错)
    stamps across it, the card cracks from the impact, greys, splits along the crack and falls away; the real fact
    pushes up from underneath on a bigger accent plate (verdict_sub, default 其实相反, as its kicker). It ends with
    the fact's stressed words (*…*) isolated."""
    F_ = "myth_bust"
    P = X.portrait
    W, H = X.W, X.H
    G = A.frame(X, p)
    myth = str(p.get("myth") or "").strip()
    fact = str(p.get("fact") or "").strip()
    if not myth:
        _err(F_, "缺少参数 `myth`（大家以为的那句话，例如「蜜雪冰城靠卖奶茶赚钱」）")
    if not fact:
        _err(F_, "缺少参数 `fact`（真实情况，例如「它 *97.5%* 的收入来自卖给加盟店的原料和设备」，*…* 是重点）")
    verdict = str(p.get("verdict") if p.get("verdict") not in (None, "") else "错")
    vsub = str(p.get("verdict_sub") if p.get("verdict_sub") is not None else "其实相反")
    kick = str(p.get("kicker") if p.get("kicker") is not None else "很多人以为")
    if len(A.strip(verdict)) > 4:
        _err(F_, f"`verdict` 最多 4 个字（盖章的字），现在是 {verdict!r}")
    pal, mark, on_mark, mark_card = _colors(X, p)
    alert = K.skin(X).get("alert") or mark
    hit = _cue(X, p, t, d, 0.62, lo=0.35, tail=1.0)
    rng = _Rng(F_, myth, fact)

    # ---- geometry (a poster-sized statement, a big die, a plate whose key value is the hero)
    if P:
        cx0, cy0, cw, ch = 40.0, 380.0, 1000.0, 620.0
        mx_pad, m_max, m_min, m_lines = 30.0, 132, 64, 4
        st = 540.0
        plate = (40.0, 380.0, 1000.0, 770.0)
        h_max, t_max = 300.0, 84
    else:
        cx0, cy0, cw, ch = 200.0, 170.0, 1520.0, 700.0          # the statement fills the same box as the fact that replaces it
        mx_pad, m_max, m_min, m_lines = 60.0, 216, 60, 3
        st = 420.0
        plate = (200.0, 170.0, 1520.0, 700.0)
        h_max, t_max = 260.0, 72
    kpx = 48 if P else 52
    kick_h = kpx * 1.5 if kick else 0
    mpx, ml = _fit(myth, cw - 2 * mx_pad, m_max, m_min, m_lines, lh=1.22)
    while not P and m_max > m_min and kick_h + mpx * 1.22 * len(ml) > ch - 110:
        m_max = max(m_min, m_max * 0.94)                   # 16:9: as large as the card's height allows, on up to 3 lines
        mpx, ml = _fit(myth, cw - 2 * mx_pad, m_max, m_min, m_lines, lh=1.22)
    m_h = mpx * 1.22 * len(ml)
    inner_h = kick_h + m_h
    ch = max(ch, inner_h + 110)
    my0 = (ch - inner_h) / 2
    card_inner = ""
    card_inner += f'<div class="mb-quote" style="left:{mx_pad - 30:.0f}px; top:{my0 - 70:.0f}px; font-size:220px">“</div>'
    if kick:
        card_inner += f'<div class="mb-kick" style="left:{mx_pad:.0f}px; top:{my0:.0f}px; font-size:{kpx}px">{X.rich(kick)}</div>'
    card_inner += f'<div class="mb-myth" style="left:{mx_pad:.0f}px; top:{my0 + kick_h:.0f}px; width:{cw - 2 * mx_pad:.0f}px; font-size:{mpx}px">{_lines(X, ml)}</div>'
    # impact point: right part of the statement, on its text
    ix = cw * (0.70 if not P else 0.62)
    iy = my0 + kick_h + m_h * 0.5
    left_cp, right_cp, crack = _poly_split(rng, cw, ch, ix, iy)
    # cracks radiating from the impact (main crack + branches), drawn in card px
    paths = ["M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in crack)]
    for j in range(6):
        ang = rng.uni(0, 2 * math.pi)
        ln = rng.uni(0.18, 0.42) * cw
        pts = [(ix, iy)]
        x, y = ix, iy
        for q in range(4):
            ang += rng.uni(-0.5, 0.5)
            x += math.cos(ang) * ln / 4
            y += math.sin(ang) * ln / 4
            pts.append((x, y))
        paths.append("M" + " L".join(f"{a:.1f} {b:.1f}" for a, b in pts))
    crack_svg = "".join(f'<path class="mb-crk" d="{d_}" pathLength="1" fill="none" stroke="color-mix(in srgb, var(--card-fg) 75%, transparent)" stroke-width="{5 if i == 0 else 3}" '
                        f'stroke-dasharray="1 1" stroke-dashoffset="1" stroke-linecap="round"/>' for i, d_ in enumerate(paths))
    piece = (f'<div class="mb-card" style="left:0; top:0; width:{cw:.0f}px; height:{ch:.0f}px">{card_inner}'
             f'<svg class="h5-svg" width="{cw:.0f}" height="{ch:.0f}" viewBox="0 0 {cw:.0f} {ch:.0f}">{crack_svg}</svg></div>')
    rubble = ' data-safe="ignore" data-layout-allow-overflow' if P else ' data-layout-allow-overflow'
    myth_html = (f'<div class="mb-piece pl"{rubble} style="left:{cx0:.0f}px; top:{cy0:.0f}px; width:{cw:.0f}px; height:{ch:.0f}px; clip-path:{left_cp}">{piece}</div>'
                 f'<div class="mb-piece pr"{rubble} style="left:{cx0:.0f}px; top:{cy0:.0f}px; width:{cw:.0f}px; height:{ch:.0f}px; clip-path:{right_cp}">{piece}</div>')
    # the die
    vpx = st * 0.62 / max(1.0, FT.width(A.strip(verdict)) * 0.92) if len(A.strip(verdict)) > 1 else st * 0.6
    vpx = min(vpx, st * 0.6)
    sx = cx0 + ix - st / 2
    sy = cy0 + iy - st / 2
    if sx + st > W - 20:
        sx = W - 20 - st
    stamp = (f'<div class="mb-stamp"{rubble} style="left:{sx:.0f}px; top:{sy:.0f}px; width:{st:.0f}px; height:{st:.0f}px; font-size:{vpx:.0f}px; '
             f'color:{alert}; border:{max(10, st * 0.03):.0f}px solid {alert}; background:color-mix(in srgb, {alert} 10%, transparent)"><i></i>{X.rich(verdict)}</div>')
    # the fact plate: the text before the stress, the stressed value as the hero line, the text after
    px0, py0, pw, ph_min = plate
    fpad = 56.0 if not P else 46.0
    iw = pw - 2 * fpad
    spx = 44 if P else 40
    sub_h = spx * 1.6 if vsub else 0
    parts = fact.split("*")
    rows = []                                     # (kind, html, height)
    if len(parts) >= 3 and A.strip(parts[1]):
        pre = parts[0].strip()
        hero = parts[1].strip()
        post = "".join(parts[2:]).replace("*", "").strip()
        after = re.match(r"[，。、；：！？…,.;:!?]*", post).group()       # "…*加盟费*，而是": the line break stands for the comma
        post = post[len(after):].strip()
        if after[:1] in ("！", "？", "!", "?"):
            hero += after[0]
        hpx = min(h_max, iw * 0.96 / max(0.5, _num_w(hero)))
        tpx_pre, tl_pre = _fit(pre, iw, t_max, 44, 3, lh=1.22) if pre else (0, [])
        tpx_post, tl_post = _fit(post, iw, t_max, 44, 3, lh=1.22) if post else (0, [])
        tpx = min([v for v in (tpx_pre, tpx_post) if v] or [t_max])
        if pre:
            tl_pre = _fit(pre, iw, tpx, 44, 3, lh=1.22)[1]
            rows.append(("t", f'<span class="rs">{_lines(X, tl_pre)}</span>', tpx * 1.22 * len(tl_pre), tpx))
        rows.append(("h", f'<span class="em-hero num">{X.rich(hero)}</span>', hpx * 1.08, hpx))
        if post:
            tl_post = _fit(post, iw, tpx, 44, 3, lh=1.22)[1]
            rows.append(("t", f'<span class="rs">{_lines(X, tl_post)}</span>', tpx * 1.22 * len(tl_post), tpx))
    else:
        fpx_, fl_ = _fit(fact, iw, 150 if P else 120, 56, 4, lh=1.2)
        rows.append(("t", f'<span class="rs" style="color:var(--on-mark)">{_lines(X, fl_)}</span>', fpx_ * 1.2 * len(fl_), fpx_))
    gap_r = 18.0
    content_h = sub_h + sum(r[2] for r in rows) + gap_r * (len(rows) - 1)
    ph = max(ph_min, content_h + 2 * fpad)
    if P:
        if py0 + ph > 1330:
            ph = 1330 - py0
    else:
        if py0 + ph > 905:
            ph = 905 - py0
    yy = (ph - content_h) / 2
    fact_html = ""
    if vsub:
        fact_html += f'<div class="mb-sub" style="left:{fpad:.0f}px; top:{yy:.0f}px; font-size:{spx}px; color:color-mix(in srgb, var(--on-mark) 75%, transparent)">{X.rich(vsub)}</div>'
        yy += sub_h
    for r in rows:
        fact_html += f'<div class="mb-fact" style="left:{fpad:.0f}px; top:{yy:.0f}px; width:{iw:.0f}px; font-size:{r[3]:.0f}px">{r[1]}</div>'
        yy += r[2] + gap_r
    plate_html = (f'<div class="mb-plate" style="left:{px0:.0f}px; top:{py0:.0f}px; width:{pw:.0f}px; height:{ph:.0f}px">'
                  + fact_html + '<div class="shine"></div></div>')
    flash = '<div class="vs-flash"></div>'
    inner = f'<div class="cam">{plate_html}{myth_html}{stamp}</div>{flash}'
    _css(X, "", "")
    body = f'<div class="f2-body h5-root mb" style="--mark:{mark}; --on-mark:{on_mark}; --mark-card:{mark_card}; perspective:1400px">{inner}</div>'
    s, k_ = A.stage(X, cid, t, d, p, body)
    sv = f"{s} .mb"
    end = t + d

    # ---- motion
    # the statement sets: the card rises in, its line wipes on (a clean, confident statement)
    X.tw(f'tl.fromTo("{sv} .mb-piece", {{y:50, opacity:0}}, {{y:0, opacity:1, duration:0.32, ease:"power3.out", immediateRender:true}}, {t + 0.02:.3f});')
    X.tw(f'tl.fromTo("{sv} .mb-myth .sl", {{clipPath:"inset(0 100% 0 0)"}}, {{clipPath:"inset(0 -3% 0 0)", duration:0.3, ease:"power2.out", stagger:0.06, immediateRender:true}}, {t + 0.08:.3f});')
    # a slow creep toward the lens while it is believed
    X.tw(f'tl.fromTo("{sv} .mb-piece", {{scale:1, transformOrigin:"{cx0 + cw / 2:.0f}px {cy0 + ch / 2:.0f}px"}}, {{scale:1.035, duration:{max(0.1, hit - t - 0.1):.3f}, ease:"none", immediateRender:false}}, {t + 0.1:.3f});')
    # the die drops (big → down, shadow tightening) and lands on the cue
    ddur = 0.2
    X.tw(f'tl.fromTo("{sv} .mb-stamp", {{scale:2.6, rotation:-32, opacity:0, boxShadow:"0 60px 80px rgba(0,0,0,.0)"}}, '
         f'{{scale:1, rotation:-14, opacity:1, boxShadow:"0 6px 10px rgba(0,0,0,.25)", duration:{ddur:.3f}, ease:"power3.in", immediateRender:true}}, {hit - ddur:.3f});')
    X.tw(f'tl.to("{sv} .mb-stamp", {{keyframes:[{{scale:0.92, duration:{2 * FRAME:.3f}}}, {{scale:1, duration:0.2, ease:"back.out(3)"}}]}}, {hit:.3f});')
    X.sfx(hit, "slam", 0.55, at="hit")
    X.tw(f'tl.fromTo("{sv} .vs-flash", {{opacity:0.35}}, {{opacity:0, duration:{3 * FRAME:.3f}, ease:"none", immediateRender:false}}, {hit:.3f});')
    _xshake(X, f"{sv} .cam", hit, amp=16, n=6, axis="y")
    # cracks run out from the impact in 4 frames, the statement greys
    X.tw(f'tl.to("{sv} .mb-crk", {{attr:{{"stroke-dashoffset":0}}, duration:{4 * FRAME:.3f}, ease:"power2.out", stagger:0.015}}, {hit + FRAME:.3f});')
    X.tw(f'tl.to("{sv} .mb-piece", {{filter:"grayscale(1) brightness(0.82)", duration:0.18}}, {hit + 0.04:.3f});')
    # the fact pushes up from underneath (behind the falling pieces), overshooting
    rise0 = hit + 0.1
    X.tw(f'tl.fromTo("{sv} .mb-plate", {{y:{H - py0 + 40:.0f}, rotation:{-3 if not P else -2}, scale:0.92}}, {{y:0, rotation:0, scale:1, duration:0.42, ease:"back.out(1.25)", immediateRender:true}}, {rise0:.3f});')
    X.sfx(rise0, "transition", 0.35)
    # the statement splits along the crack and falls away (gravity); the die rides down with the right piece
    br = hit + 0.2
    if P:
        restL = (1480 - cy0, -9.0, -120.0)
        restR = (1560 - cy0, 11.0, 90.0)
        X.tw(f'tl.to("{sv} .mb-piece.pl", {{keyframes:[{{y:{restL[0]:.0f}, x:{restL[2]:.0f}, rotation:{restL[1]:.1f}, duration:0.55, ease:"power2.in"}}, {{y:{restL[0] - 22:.0f}, duration:0.12, ease:"power2.out"}}, {{y:{restL[0]:.0f}, duration:0.14, ease:"power2.in"}}], transformOrigin:"30% 50%"}}, {br:.3f});')
        X.tw(f'tl.to("{sv} .mb-piece.pr, {sv} .mb-stamp", {{keyframes:[{{y:{restR[0]:.0f}, x:{restR[2]:.0f}, rotation:"+={restR[1]:.1f}", duration:0.6, ease:"power2.in"}}, {{y:{restR[0] - 18:.0f}, duration:0.11, ease:"power2.out"}}, {{y:{restR[0]:.0f}, duration:0.13, ease:"power2.in"}}], transformOrigin:"70% 50%"}}, {br + 0.04:.3f});')
        X.sfx(br + 0.58, "paper", 0.3)
    else:
        X.tw(f'tl.to("{sv} .mb-piece.pl", {{y:{H - cy0 + 200:.0f}, x:-160, rotation:-16, duration:0.8, ease:"power2.in", transformOrigin:"30% 50%"}}, {br:.3f});')
        X.tw(f'tl.to("{sv} .mb-piece.pr, {sv} .mb-stamp", {{y:{H - cy0 + 260:.0f}, x:140, rotation:"+=18", duration:0.85, ease:"power2.in", transformOrigin:"70% 50%"}}, {br + 0.05:.3f});')
    # hold: a shine passes over the plate, the plate breathes toward the lens
    X.tw(f'tl.fromTo("{sv} .mb-plate .shine", {{xPercent:0}}, {{xPercent:520, duration:0.9, ease:"power2.inOut", immediateRender:false}}, {rise0 + 0.45:.3f});')
    X.tw(f'tl.fromTo("{sv} .mb-fact .em-hero", {{scale:1.3, transformOrigin:"0% 60%"}}, {{scale:1, duration:0.4, ease:"back.out(2.4)", immediateRender:false}}, {rise0 + 0.34:.3f});')
    A.hold_push(X, f"{sv} .mb-plate", rise0 + 0.5, end, 1.035, origin="50% 50%")
    if P:
        # the rubble keeps sliding very slowly (never a frozen bottom)
        X.tw(f'tl.to("{sv} .mb-piece.pl", {{x:"-=40", duration:{max(0.2, end - br - 0.9):.3f}, ease:"none"}}, {br + 0.85:.3f});')
    # hand-over: everything but the stressed words dims
    h0 = max(rise0 + 1.0, end - 0.6)
    if end - h0 > 0.2 and any(r[0] == "h" for r in rows):
        X.tw(f'tl.to("{sv} .mb-fact .rs, {sv} .mb-sub", {{opacity:0.35, duration:{end - h0:.3f}, ease:"power2.inOut"}}, {h0:.3f});')


# ================================================================================================ tiny_vs_giant
TG_JS = r"""(()=>{
const D = __D__;
const R = document.querySelector(D.sel); if (!R) return;
const q = (c) => R.querySelector(c);
const big = q(".tg-big"), sm = q(".tg-small"), fl = q(".tg-floor"), ring = q(".tg-ring"), tag = q(".tg-tag.small"),
      ld = q(".tg-lead"), grid = q(".tg-grid"), brk = q(".tg-brk");
function ease(u) { return u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2; }
function clamp(v) { return v < 0 ? 0 : (v > 1 ? 1 : v); }
function draw(u) {
  const e = ease(clamp(u));
  const s = D.s0 * Math.pow(D.s1 / D.s0, e);
  // the small object's screen centre travels from the start point to its final place; the camera follows it
  const px = D.start[0] + (D.fin[0] - D.start[0]) * e;
  const py = D.start[1] + (D.fin[1] - D.start[1]) * e;
  const cx = D.sc[0] - (px - D.cen[0]) / s;
  const cy = D.sc[1] - (py - D.cen[1]) / s;
  const X = (wx) => (wx - cx) * s + D.cen[0];
  const Y = (wy) => (wy - cy) * s + D.cen[1];
  big.style.left = X(D.big[0]) + "px"; big.style.top = Y(D.big[1]) + "px";
  big.style.width = (D.big[2] * s) + "px"; big.style.height = (D.big[2] * s) + "px";
  sm.style.left = X(D.small[0]) + "px"; sm.style.top = Y(D.small[1]) + "px";
  sm.style.width = Math.max(D.small[2] * s, 0.6) + "px"; sm.style.height = Math.max(D.small[2] * s, 0.6) + "px";
  const gy = Y(D.gy);
  fl.style.top = gy + "px"; fl.style.height = Math.max(0, D.H - gy + 40) + "px";
  fl.style.backgroundSize = (D.stripe * s) + "px 100%";
  fl.style.backgroundPosition = X(0) + "px 0";
  if (grid) {
    const cell = D.small[2] * s;
    grid.style.backgroundSize = cell + "px " + cell + "px";
    grid.style.opacity = cell >= 6 ? Math.min(1, (cell - 6) / 10) : 0;
  }
  // the dot: a ring round the small one once it is too small to see well
  const ss = D.small[2] * s;
  const rr = Math.max(26, ss / 2 + 14);
  ring.style.width = (2 * rr) + "px"; ring.style.height = (2 * rr) + "px";
  ring.style.transform = "translate(" + (px - rr) + "px," + (py - rr) + "px)";
  ring.style.opacity = clamp((90 - ss) / 50);
  // the small one's label: under it at the start, then flying to its final place with a leader line
  const e2 = clamp((e - 0.25) / 0.75);
  const k = D.k0 + (1 - D.k0) * e2;
  const t0x = px - D.tagw * D.k0 / 2, t0y = py + ss / 2 + 28;
  const tx = t0x + (D.tag[0] - t0x) * e2, ty = t0y + (D.tag[1] - t0y) * e2;
  tag.style.transform = "translate(" + tx + "px," + ty + "px) scale(" + k + ")";
  const ax = tx + D.anchor[0] * k, ay = ty + D.anchor[1] * k;
  ld.setAttribute("x1", px); ld.setAttribute("y1", py); ld.setAttribute("x2", ax); ld.setAttribute("y2", ay);
  ld.setAttribute("opacity", clamp((e2 - 0.3) / 0.4));
  if (brk) { brk.style.left = X(D.brk) + "px"; brk.style.top = (gy - 50) + "px"; }
}
draw(0);
const o = { u: 0 };
tl.fromTo(o, { u: 0 }, { u: 1, duration: D.dur, ease: "none", immediateRender: false, onUpdate: () => draw(o.u) }, D.at);
})();"""


def tiny_vs_giant(X, cid, t, d, p):
    """以小见大 Tiny vs Giant: tight on the small thing (a block with its number), one continuous camera move out — the
    scale eases logarithmically while the camera tracks the small one into its final place — reveals the giant beside
    it, both drawn with AREA proportional to the value. The small one stays visible as a ringed dot with a leader to its
    label; the giant carries a grid of small-sized cells. When the small one would be under 3 px, the scale is broken
    on purpose: a break mark sits on the ground between them and the ratio shows as "×1,112,500,000"."""
    F_ = "tiny_vs_giant"
    P = X.portrait
    W, H = X.W, X.H
    G = A.frame(X, p)
    sm = _item(F_, p, "small", need_num=True, what="小的那个")
    bg = _item(F_, p, "big", need_num=True, what="大的那个")
    if sm["n"] >= bg["n"]:
        _err(F_, f"`small.value`（{sm['value']}）要小于 `big.value`（{bg['value']}）")
    ratio = bg["n"] / sm["n"]
    pal, mark, on_mark, mark_card = _colors(X, p)
    reveal = _cue(X, p, t, d, 1.05, lo=0.75, tail=0.9)
    m0 = t + 0.18
    if reveal - m0 < 0.55:
        m0 = max(t + 0.05, reveal - 0.55)

    # ---- the giant's own number first (it is on screen from the start: the contrast is there at once)
    bv_txt = bg["value"] + (" " + bg["unit"] if bg["unit"] else "")
    rtxt = _ratio_txt(ratio)
    side_lab = None                                 # 9:16: (x, y, w, px, lines) when the label sits beside the value
    if P:
        hx, hw = 60.0, 900.0
        hy = 262.0                                  # under the page header row
        bvpx = max(120.0, min(230.0, hw * 0.96 / max(0.5, _vw(bv_txt))))
        blpx, bll = 0, []                           # the label goes on to the giant itself (a chip in its corner)
        v_top = hy + (blpx * 1.2 + 4 if bll else 0)
        gtop = v_top + bvpx * 0.92 + 30
    else:
        hx, hw = 110.0, 900.0
        blpx, bll = _fit(bg["label"], hw, 48, 34, 1) if bg["label"] else (0, [])
        hy = 190.0
        bvpx = max(110.0, min(230.0, hw * 0.96 / max(0.5, _vw(bv_txt))))
        v_top = hy + (blpx * 1.2 + 4 if bll else 0)
        gtop = None
    # ---- the final layout (world = screen at the end)
    if P:
        gx1 = 1000.0
        gap = 34.0
        Sg = min(860.0, 1300.0 - gtop)
        cen = (W / 2, 820.0)
        start = (W / 2, 760.0)
    else:
        Sg, gx1 = 640.0, 1770.0
        gap = 44.0
        cen = (W / 2, 540.0)
        start = (W / 2, 560.0)
    sq = math.sqrt(sm["n"] / bg["n"])
    room = (940.0 if P else gx1 - 1040) - gap
    if Sg * (1 + sq) > room:
        Sg = room / (1 + sq)               # two near-equal blocks share the width (the giant's label keeps its column)
    side = Sg * sq
    broken = side < 3.0
    if broken:
        side = 22.0
        gap = 190.0 if P else 120.0
        Sg = min(Sg, (940.0 if P else gx1 - 1040) - gap - side)
    if P:
        gy = gtop + Sg
    else:
        gy = 870.0
        gtop = gy - Sg
    gx0 = gx1 - Sg
    sx1 = gx0 - gap
    sx0 = sx1 - side
    small_c = (sx0 + side / 2, gy - side / 2)
    s1 = 1.0
    start_size = 300.0 if not P else 340.0
    s0 = max(1.6, start_size / side)

    # ---- the small one's label
    vpx_f = 84 if P else 72
    lpx_f = 44 if P else 38
    sv_txt = sm["value"] + (" " + sm["unit"] if sm["unit"] else "")
    lab_w_max = 600 if P else 520
    lpx, ll = _fit(sm["label"], lab_w_max, lpx_f, 30, 1) if sm["label"] else (0, [])
    vpx = min(vpx_f, lab_w_max / max(0.5, _vw(sv_txt)))
    tagw = max(_vw(sv_txt) * vpx, (FT.width(ll[0]) * lpx) if ll else 0) + (44 if P else 0)
    tagh = vpx + (lpx * 1.3 + 6 if ll else 0) + (28 if P else 0)
    k0 = 1.7
    if P:
        tag_pos = (60.0, gy - tagh - 90)
        anchor = (tagw * 0.6, tagh)
    else:
        tag_pos = (sx0 - 60 - tagw, gy - 250.0)
        if tag_pos[0] < 110:
            tag_pos = (110.0, tag_pos[1])
        anchor = (tagw, tagh * 0.5)
    tag_html = (f'<div class="tg-tag small{" chip" if P else ""}" style="width:{tagw:.0f}px; text-align:{"left" if P else "right"}">'
                f'<span class="v" style="font-size:{vpx:.0f}px">{_vhtml(X, sv_txt)}</span>'
                + (f'<span class="l" style="font-size:{lpx}px; margin-top:6px">{X.rich(ll[0])}</span>' if ll else "") + '</div>')
    head = (f'<div class="tg-head" style="position:absolute; left:{hx:.0f}px; top:{hy:.0f}px; width:{hw:.0f}px">'
            + (f'<span class="l" style="font-size:{blpx}px">{X.rich(bll[0])}</span>' if bll else "")
            + f'<span class="v" style="font-size:{bvpx:.0f}px; margin-top:4px">{_vhtml(X, bv_txt)}</span></div>')
    if side_lab:
        sx_l, sw_l, spx_l, sl_l = side_lab
        sh_l = spx_l * 1.2 * len(sl_l)
        sy_l = v_top + bvpx * 0.86 - sh_l           # bottom-aligned with the value's figures
        head += (f'<div class="tg-head" style="position:absolute; left:{sx_l:.0f}px; top:{sy_l:.0f}px; width:{sw_l:.0f}px">'
                 f'<span class="l" style="font-size:{spx_l}px; line-height:1.2; white-space:normal">{_lines(X, sl_l)}</span></div>')
    note = str(p.get("note") or ("比例断开" if broken else "面积按真实比例"))
    npx = 32 if P else 30
    if P:
        # the ratio is stamped on to the giant itself (top-left corner), the note under it
        rpx = max(56.0, min(84.0, (Sg - 70) / max(0.5, _num_w(rtxt) + 0.6)))
        rx, ry = gx0 + 28, gtop + 28
        if bg["label"]:
            glpx, gll = _fit(bg["label"], max(200.0, Sg - 90), 42, 30, 2, lh=1.2)
            head += (f'<div class="tg-head tg-glab" style="position:absolute; left:{rx:.0f}px; top:{ry:.0f}px; max-width:{max(200.0, Sg - 56):.0f}px">'
                     f'<span class="l" style="font-size:{glpx}px; line-height:1.2">{_lines(X, gll)}</span></div>')
            ry += glpx * 1.2 * len(gll) + 34
        ratio_html = (f'<div class="tg-ratio" style="left:{rx:.0f}px; top:{ry:.0f}px; font-size:{rpx:.0f}px">{rtxt}</div>'
                      f'<div class="tg-note chip" style="left:{rx:.0f}px; top:{ry + rpx * 1.25 + 14:.0f}px; font-size:{npx}px">{X.rich(note)}</div>')
    else:
        rpx = max(56.0, min(72.0, (hw - 20) / max(0.5, _num_w(rtxt) + 0.6)))
        ry = v_top + bvpx * 0.95 + 18
        ratio_html = (f'<div class="tg-ratio" style="left:{hx:.0f}px; top:{ry:.0f}px; font-size:{rpx:.0f}px">{rtxt}</div>'
                      f'<div class="tg-note" style="left:{hx:.0f}px; top:{ry + rpx * 1.25 + 12:.0f}px; font-size:{npx}px">{X.rich(note)}</div>')

    bmed = _media_one(X, bg["media"])
    smed = _media_one(X, sm["media"])
    big_inner = f'<img src="{bmed}" alt="">' if bmed else ""
    if not broken:
        big_inner += '<div class="tg-grid"></div>'
    small_inner = f'<img src="{smed}" alt="">' if smed else ""
    brk = ""
    if broken:
        brk = ('<svg class="tg-brk" width="60" height="100" viewBox="0 0 60 100" style="margin-left:-30px; overflow:visible">'
               '<path d="M6 12 L22 32 L8 52 L24 72 L10 92" fill="none" stroke="var(--mark)" stroke-width="6" stroke-linejoin="round"/>'
               '<path d="M34 12 L50 32 L36 52 L52 72 L38 92" fill="none" stroke="var(--mark)" stroke-width="6" stroke-linejoin="round"/></svg>')
    scene = (f'<div class="tg-scene" data-layout-allow-overflow><div class="tg-floor" data-layout-allow-overflow style="background-image:repeating-linear-gradient(to right, '
             f'color-mix(in srgb, var(--fg) 14%, transparent) 0 2px, transparent 2px 100%)"></div>'
             f'<div class="tg-obj tg-big" data-layout-allow-overflow>{big_inner}</div><div class="tg-obj tg-small" data-layout-allow-overflow>{small_inner}</div>{brk}'
             f'<div class="tg-ring"></div>'
             f'<svg class="h5-svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><line class="tg-lead" x1="0" y1="0" x2="0" y2="0" stroke="var(--mark)" stroke-width="3" opacity="0"/></svg>'
             f'{tag_html}</div>')
    inner = f'<div class="cam">{scene}{head}{ratio_html}</div>'
    _css(X, "", "")
    body = f'<div class="f2-body h5-root tg" style="--mark:{mark}; --on-mark:{on_mark}; --mark-card:{mark_card}">{inner}</div>'
    s, k_ = A.stage(X, cid, t, d, p, body)
    sv = f"{s} .tg"
    data = {"sel": sv, "s0": s0, "s1": s1, "start": list(start), "fin": list(small_c), "cen": list(cen), "sc": list(small_c),
            "big": [gx0, gy - Sg, Sg], "small": [sx0, gy - side, side], "gy": gy, "H": H, "stripe": 160.0,
            "k0": k0, "tagw": tagw, "tag": list(tag_pos), "anchor": list(anchor), "brk": sx1 + gap / 2,
            "at": round(m0, 3), "dur": round(reveal - m0, 3)}
    X.tw(TG_JS.replace("__D__", A.js(data)))
    end = t + d
    # the small one lands in view with its number (a quick pop), the move whooshes, the reveal hits
    X.tw(f'tl.fromTo("{sv} .tg-small, {sv} .tg-tag.small", {{opacity:0}}, {{opacity:1, duration:0.12, immediateRender:true}}, {t + 0.02:.3f});')
    X.sfx(m0, "transition", 0.35)
    X.sfx(reveal, "hit", 0.45, at="hit")
    X.tw(f'tl.fromTo("{sv} .tg-head:not(.tg-glab) .l, {sv} .tg-head .v", {{clipPath:"inset(0 100% 0 0)", x:-30}}, {{clipPath:"inset(0 -4% 0 0)", x:0, duration:0.3, ease:"power3.out", stagger:0.06, immediateRender:true}}, {t + 0.08:.3f});')
    X.tw(f'tl.fromTo("{sv} .tg-glab", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:0.25, ease:"power3.out", immediateRender:true}}, {reveal - 0.05:.3f});')
    X.tw(f'tl.fromTo("{sv} .tg-head .v", {{scale:1.0}}, {{scale:1.04, duration:0.14, yoyo:true, repeat:1, ease:"power2.out", transformOrigin:"0% 60%", immediateRender:false}}, {reveal - 0.05:.3f});')
    X.tw(f'tl.fromTo("{sv} .tg-ratio", {{scale:1.6, opacity:0, rotation:-6, transformOrigin:"0% 50%"}}, {{scale:1, opacity:1, rotation:0, duration:0.32, ease:"back.out(2)", immediateRender:true}}, {reveal + 0.05:.3f});')
    X.tw(f'tl.fromTo("{sv} .tg-note", {{opacity:0}}, {{opacity:1, duration:0.3, immediateRender:true}}, {reveal + 0.25:.3f});')
    if broken:
        X.tw(f'tl.fromTo("{sv} .tg-brk", {{opacity:0, scale:0.4}}, {{opacity:1, scale:1, duration:0.25, ease:"back.out(2.5)", immediateRender:true}}, {reveal - 0.15:.3f});')
    # hold: a slow drift toward the giant; the ring pulses on the small one
    A.hold_push(X, f"{sv} .tg-scene", reveal + 0.1, end, 1.035, origin=f"{small_c[0]:.0f}px {small_c[1]:.0f}px")
    n_p = max(1, int((end - reveal - 0.3) / 0.7))
    X.tw(f'tl.to("{sv} .tg-ring", {{borderWidth:9, duration:0.35, ease:"sine.inOut", yoyo:true, repeat:{2 * n_p - 1}}}, {reveal + 0.2:.3f});')
    h0 = max(reveal + 1.0, end - 0.6)
    if end - h0 > 0.2:
        X.tw(f'tl.to("{sv} .tg-tag.small, {sv} .tg-head, {sv} .tg-note, {sv} .tg-lead", {{opacity:0.3, duration:{end - h0:.3f}, ease:"power2.inOut"}}, {h0:.3f});')
        X.tw(f'tl.to("{sv} .tg-ratio", {{scale:1.12, duration:{end - h0:.3f}, ease:"power2.inOut", transformOrigin:"0% 50%"}}, {h0:.3f});')


# ================================================================================================ price_tag_flip
PT_JS = r"""(()=>{
const D = __D__;
const R = document.querySelector(D.sel); if (!R) return;
const card = R.querySelector(".pt-card"), hole = R.querySelector(".pt-hole"), tag = R.querySelector(".pt-tag"), str = R.querySelector(".pt-str");
const DEG = Math.PI / 180;
function phi(tt) {                       // the pendulum angle (deg) at beat time tt: a damped swing, a kick at the flip
  let a = D.a0 * Math.exp(-D.g1 * tt) * Math.cos(D.w1 * tt);
  if (tt > D.f) { const u = tt - D.f; a += D.a1 * Math.exp(-D.g2 * u) * Math.sin(D.w2 * u); }
  return a;
}
function theta(tt) {                     // the card's tilt (deg): a damped spring to the target once the tag is heavy
  if (tt <= D.f) return 0;
  const u = tt - D.f;
  return D.th * (1 - Math.exp(-5 * u) * (Math.cos(9 * u) + 5 / 9 * Math.sin(9 * u)));
}
function draw(tt) {
  const th = theta(tt) * DEG;
  const dx = D.pv[0] - D.o[0], dy = D.pv[1] - D.o[1];
  const px = D.o[0] + dx * Math.cos(th) - dy * Math.sin(th);
  const py = D.o[1] + dx * Math.sin(th) + dy * Math.cos(th);
  card.style.transform = "rotate(" + (th / DEG) + "deg)";
  hole.style.transform = "rotate(" + (th / DEG) + "deg)";
  const taut = tt <= D.f ? 0 : Math.min(1, (tt - D.f) / 0.22);
  const L = D.L + (D.L2 - D.L) * taut;
  const a = phi(tt) * DEG;
  const ex = px + Math.sin(-a) * L * -1, ey = py + Math.cos(a) * L;
  const hx = px - Math.sin(a) * L, hy = py + Math.cos(a) * L;
  tag.style.transform = "translate(" + hx + "px," + hy + "px) rotate(" + (a / DEG) + "deg)";
  const sag = 22 * (1 - taut);
  const mx = (px + hx) / 2 + Math.cos(a) * sag, my = (py + hy) / 2 + Math.sin(a) * sag;
  str.setAttribute("d", "M" + px.toFixed(1) + " " + py.toFixed(1) + " Q" + mx.toFixed(1) + " " + my.toFixed(1) + " " + hx.toFixed(1) + " " + hy.toFixed(1));
}
draw(0);
const o = { v: 0 };
tl.fromTo(o, { v: 0 }, { v: D.d, duration: D.d, ease: "none", immediateRender: false, onUpdate: () => draw(o.v) }, D.t);
})();"""


def price_tag_flip(X, cid, t, d, p):
    """价签翻面 Price Tag Flip: an object card (the user's picture, or its name on a drawn card) with a price tag on a
    string, swinging as a damped pendulum (a pure function of time). At the cue the tag flips over to the real number
    (cost / margin / tax / time …), grows heavy, the string snaps taut and the card tilts under the weight (a damped
    spring; how far follows log10 of real ÷ price when both are numbers). It ends with the tag's number isolated."""
    F_ = "price_tag_flip"
    P = X.portrait
    W, H = X.W, X.H
    G = A.frame(X, p)
    obj = str(p.get("object") or "").strip()
    media = p.get("media") or p.get("image")
    if not obj and not media:
        _err(F_, "缺少参数 `object`（这是什么东西，例如「一杯柠檬水」）或 `media`（它的图片）")
    price = str(p.get("price") if p.get("price") is not None else "").strip()
    real = str(p.get("real") if p.get("real") is not None else "").strip()
    if not price:
        _err(F_, "缺少参数 `price`（价签正面的数，例如 \"¥4\"）")
    if not real:
        _err(F_, "缺少参数 `real`（翻过来的真实数字，例如成本、利润、税、用时）")
    plab = str(p.get("price_label") if p.get("price_label") is not None else "售价")
    rlab = str(p.get("real_label") or "")
    pal, mark, on_mark, mark_card = _colors(X, p)
    flip = _cue(X, p, t, d, 0.7, lo=0.4, tail=0.9)
    np_, nr_ = _amount(price), _amount(real)
    if np_ and nr_ and np_ > 0 and nr_ > 0:
        tilt = 3.0 + 2.2 * abs(math.log10(nr_ / np_))
    else:
        tilt = 6.0
    tilt = max(4.0, min(12.0, tilt))
    if P:
        tilt = tilt * 0.55
    else:
        tilt = tilt * 0.8

    # ---- geometry
    # the tag is laid out at its final (hero) size and hangs at 1 / grow before the flip
    if P:
        cx0, cy0, cw, ch = 60.0, 300.0, 960.0, 1700.0
        pv = (470.0, 610.0)
        tw_, th_ = 800.0, 560.0
        grow = 1.75
        origin = (cx0 + cw, 1260.0)
        L, L2 = 90.0, 112.0
    else:
        cx0, cy0, cw, ch = 160.0, 160.0, 800.0, 700.0
        pv = (920.0, 210.0)
        tw_, th_ = 840.0, 560.0
        grow = 1.75
        origin = (cx0 + cw, cy0 + ch)
        L, L2 = 80.0, 100.0
    med = _media_one(X, media)
    inner = ""
    if med:
        inner += f'<img src="{med}" alt="">'
    else:
        inner += '<div class="pat"></div>'
    # the card turns about its lower right corner, which lifts the title at the upper left: it starts so much lower
    # that it still ends up under the topic row
    lift = (origin[0] - cx0 - 44) * math.sin(math.radians(tilt))
    o_top = max(40.0, (272.0 if P else 118.0) + lift - cy0)
    if obj:
        if P:
            ow = cw - 100
            opx, ol = _fit(obj, ow, 104, 64, 2, lh=1.15)
            room = pv[1] - 36 - (cy0 + o_top)          # down to the tag's eyelet
            if len(ol) * opx * 1.15 > room:
                opx, ol = _fit(obj, ow, max(56, int(room / (1.15 * len(ol)))), 48, 2, lh=1.15)
            band_h = o_top + opx * 1.15 * len(ol) + 30
            inner += (f'<div class="band" style="top:0; height:{band_h:.0f}px; background:linear-gradient(180deg, color-mix(in srgb, var(--card) 92%, transparent), transparent)"></div>'
                      f'<div class="pt-obj" style="left:44px; top:{o_top:.0f}px; width:{ow:.0f}px; font-size:{opx}px">{_lines(X, ol)}</div>')
        else:
            ow = 300.0
            opx, ol = _fit(obj, ow, 80, 48, 3, lh=1.15)
            oh = opx * 1.15 * len(ol)
            inner += (f'<div class="band" style="top:0; height:{o_top + oh + 70:.0f}px; background:linear-gradient(180deg, color-mix(in srgb, var(--card) 94%, transparent), transparent)"></div>'
                      f'<div class="pt-obj" style="left:40px; top:{o_top:.0f}px; width:{ow:.0f}px; font-size:{opx}px">{_lines(X, ol)}</div>')
    ov = ' data-layout-allow-overflow' if P else ""
    card = (f'<div class="pt-card"{ov} style="left:{cx0:.0f}px; top:{cy0:.0f}px; width:{cw:.0f}px; height:{ch:.0f}px; '
            f'transform-origin:{origin[0] - cx0:.0f}px {origin[1] - cy0:.0f}px">{inner}</div>')
    hole = (f'<div class="pt-hole" style="left:{pv[0] - 15:.0f}px; top:{pv[1] - 15:.0f}px; width:30px; height:30px; '
            f'transform-origin:{origin[0] - pv[0] + 15:.0f}px {origin[1] - pv[1] + 15:.0f}px"></div>')

    def side_html(cls, lab, val, lpx_max):
        pad = 44.0
        lpx, ll = _fit(lab, tw_ - 2 * pad, lpx_max, 40, 1) if lab else (0, [])
        top = 96.0
        h = ""
        if ll:
            h += f'<div class="tl" style="top:{top:.0f}px; font-size:{lpx}px">{X.rich(ll[0])}</div>'
            top += lpx * 1.3 + 6
        vpx = min(th_ - top - 50, (tw_ - 2 * pad) * 0.96 / max(0.5, _vw(val)), 300.0)
        vpx = max(64.0, vpx)
        h += f'<div class="tv num" style="top:{top + (th_ - top - 30 - vpx) / 2:.0f}px; font-size:{vpx:.0f}px">{_vhtml(X, val)}</div>'
        return f'<div class="pt-side {cls}"><i class="gr"></i>{h}</div>'
    tag = (f'<div class="pt-tag"><div class="pt-in" style="left:{-tw_ / 2:.0f}px; top:-38px; width:{tw_:.0f}px; height:{th_:.0f}px; transform-origin:50% 38px">'
           f'{side_html("front", plab, price, 64)}{side_html("back", rlab, real, 64)}</div></div>')
    string = f'<svg class="h5-svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><path class="pt-str" d="M0 0" fill="none" stroke="var(--fg)" stroke-width="4" stroke-linecap="round"/></svg>'
    floor = "" if P else f'<div class="pt-floor" style="left:{cx0 - 160:.0f}px; top:{cy0 + ch:.0f}px; width:{cw + 520:.0f}px"></div>'
    note_html = ""
    if p.get("note"):
        npx, nl = _fit(p["note"], 860 if P else 340, 40 if P else 34, 28, 2, lh=1.3)
        if P:
            note_html = f'<div class="lab pt-note" style="left:60px; top:{1330 - npx * 1.3 * len(nl) - 24:.0f}px; padding:12px 20px; font-size:{npx}px; color:var(--fg); background:var(--bg); border-radius:min(var(--k-rs), 12px)">{_lines(X, nl)}</div>'
        else:
            note_html = f'<div class="lab pt-note" style="left:1480px; top:{cy0 + ch - npx * 1.3 * len(nl):.0f}px; width:340px; font-size:{npx}px; color:var(--muted)">{_lines(X, nl)}</div>'
    inner_all = f'<div class="cam">{floor}{card}{hole}{string}{tag}{note_html}</div>'
    _css(X, "", "")
    body = f'<div class="f2-body h5-root pt" style="--mark:{mark}; --on-mark:{on_mark}; --mark-card:{mark_card}; perspective:1500px">{inner_all}</div>'
    s, k_ = A.stage(X, cid, t, d, p, body)
    sv = f"{s} .pt"
    data = {"sel": sv, "t": round(t, 3), "d": round(d, 3), "f": round(flip - t, 3), "a0": 24.0, "g1": 1.3, "w1": 2 * math.pi * 0.95,
            "a1": 9.0 if P else 11.0, "g2": 0.75, "w2": 2 * math.pi * 0.62, "th": tilt, "pv": list(pv), "o": list(origin), "L": L, "L2": L2}
    X.tw(PT_JS.replace("__D__", A.js(data)))
    end = t + d
    # entry: the card drops on to its spot, the tag is tossed in with it
    X.tw(f'tl.fromTo("{sv} .cam", {{y:-60, opacity:0}}, {{y:0, opacity:1, duration:0.28, ease:"power3.out", immediateRender:true}}, {t + 0.02:.3f});')
    # the flip: over on its string axis, growing heavy
    X.tw(f'tl.fromTo("{sv} .pt-in", {{rotationY:0, scale:{1 / grow:.4f}}}, {{rotationY:180, scale:1, duration:0.36, ease:"power2.inOut", immediateRender:true}}, {flip - 0.12:.3f});')
    X.sfx(flip - 0.12, "paper", 0.35)
    X.sfx(flip + 0.22, "hit", 0.45, at="hit")
    X.tw(f'tl.fromTo("{sv} .pt-side.back .tv", {{scale:1.25}}, {{scale:1, duration:0.4, ease:"back.out(2.4)", immediateRender:false}}, {flip + 0.22:.3f});')
    A.hold_push(X, f"{sv} .cam", flip + 0.6, end, 1.03, origin=f"{pv[0]:.0f}px {pv[1] + 200:.0f}px")
    h0 = max(flip + 1.0, end - 0.6)
    if end - h0 > 0.2:
        X.tw(f'tl.to("{sv} .pt-card, {sv} .pt-note", {{opacity:0.45, duration:{end - h0:.3f}, ease:"power2.inOut"}}, {h0:.3f});')


# ================================================================================================ blank_fill
BLANK_RX = re.compile(r"_{2,}|＿{2,}|\{\}|（\s*）|\(\s*\)")


def _tokens(text):
    """glyph units for re-flow: one per CJK glyph / punctuation, one per Latin word or number run, spaces kept."""
    out = []
    run = ""
    for ch in A.strip(text):
        if ch.isascii() and (ch.isalnum() or ch in ".,%-+$'"):
            run += ch
            continue
        if run:
            out.append(run)
            run = ""
        out.append(ch)
    if run:
        out.append(run)
    return out


def _flow(toks, bi, px, slot_w, slot_h, max_w, cx, cy, lh=1.32, alone=False):
    """greedy line layout of tokens (the blank at index bi takes slot_w × slot_h) centred on (cx, cy)
    → ([(x, y_centre) per token], (slot x, slot y_centre), lines, block height). Breaks never start a line on
    closing punctuation."""
    widths = []
    for i in range(len(toks)):
        if i == bi:
            widths.append(slot_w + px * 0.36)
        else:
            widths.append(FT.width(toks[i]) * px)
    lines = [[]]
    cur = 0.0
    closers = "，。、；：！？）》」』,.;:!?)"
    rest_after = sum(widths[bi + 1:]) if bi < len(toks) else 0.0
    for i in range(len(toks)):
        w = widths[i]
        if lines[-1] and ((cur + w > max_w and toks[i] not in closers) or (alone and i == bi)):
            lines.append([])
            cur = 0.0
        if not lines[-1] and toks[i] == " ":
            continue
        lines[-1].append(i)
        cur += w
        if i == bi and i + 1 < len(toks) and (alone or cur + rest_after > max_w) and toks[i + 1] not in closers:
            lines.append([])                # the words after the value start their own line (no split words)
            cur = 0.0
    if len(lines) > 1 and len(lines[-1]) == 1 and len(lines[-2]) > 2 and lines[-2][-1] != bi:
        lines[-1].insert(0, lines[-2].pop())
    heights = []
    for ln in lines:
        h = px * lh
        if bi in ln:
            h = max(h, slot_h * 1.12)
        heights.append(h)
    total = sum(heights)
    y = cy - total / 2
    pos = [None] * len(toks)
    slot = None
    for li in range(len(lines)):
        ln = lines[li]
        lw = sum(widths[i] for i in ln)
        x = cx - lw / 2
        yc = y + heights[li] / 2
        for i in ln:
            if i == bi:
                slot = (x + px * 0.18, yc)
            else:
                pos[i] = (x, yc)
            x += widths[i]
        y += heights[li]
    for i in range(len(toks)):
        if pos[i] is None:
            pos[i] = (cx, cy)
    return pos, slot, len(lines), total


def blank_fill(X, cid, t, d, p):
    """填空揭晓 Blank Fill: a sentence with a blank (____ or {} in `text`). For ~0.8 s the slot ticks through digit
    noise and question marks (or the user's own `guesses`, each struck out); never invented plausible numbers. Then the
    true value drops into the blank with a hit, the slot widens to its size and the whole sentence re-flows glyph by
    glyph around it. It ends with the value isolated."""
    F_ = "blank_fill"
    P = X.portrait
    W, H = X.W, X.H
    G = A.frame(X, p)
    text = str(p.get("text") or "").strip()
    if not text:
        _err(F_, "缺少参数 `text`（带空格的句子，空用 ____ 表示，例如「蜜雪冰城全球有 ____ 家门店」）")
    m = BLANK_RX.search(text)
    if not m:
        _err(F_, f"`text` 里要有一个空（____ 或 {{}}），现在是 {text!r}")
    if BLANK_RX.search(text, m.end()):
        _err(F_, "`text` 里只能有一个空（____）")
    value = p.get("value")
    if value in (None, ""):
        _err(F_, "缺少参数 `value`（填进空里的真实数字，例如 \"46,479\"）")
    if isinstance(value, float) and abs(value - round(value)) < 1e-9:
        value = int(round(value))
    value = f"{value:,}" if isinstance(value, int) and not isinstance(value, bool) else str(value).strip()
    guesses = p.get("guesses") or []
    if isinstance(guesses, str):
        guesses = [g.strip() for g in guesses.split("|") if g.strip()]
    if not isinstance(guesses, (list, tuple)) or len(guesses) > 4:
        _err(F_, "`guesses` 是 1–4 个你自己的猜测（列表），不写就只滚数字噪声")
    guesses = [str(g) for g in guesses]
    pal, mark, on_mark, mark_card = _colors(X, p)
    drop = _cue(X, p, t, d, 0.95, lo=0.55, tail=0.9)
    before = text[:m.start()]
    after = text[m.end():]
    tb = _tokens(before)
    ta = _tokens(after)
    toks = tb + ["\0"] + ta
    bi = len(tb)

    # ---- sizes: a poster block — the sentence big, the value bigger on its own line (the hero)
    if P:
        cx, cy, max_w = 520.0, 760.0, 880.0
        px, pmin = 124.0, 64.0
        vmax, vmin = 330.0, 120.0
        y_lo, y_hi = 250.0, 1340.0
    else:
        cx, cy, max_w = 960.0, 500.0, 1600.0
        px, pmin = 96.0, 60.0
        vmax, vmin = 290.0, 110.0
        y_lo, y_hi = 120.0, 900.0
    vpx = max(vmin, min(vmax, max_w * 0.94 / max(0.5, _num_w(value))))
    vw = _num_w(value) * vpx * 1.04
    slot_a = max(vpx * 1.4, vw * 0.72)
    while True:
        posB, slotB, nB, hB = _flow(toks, bi, px, vw, vpx, max_w, cx, cy, alone=True)
        if (nB <= 5 and hB <= y_hi - y_lo) or px <= pmin:
            break
        px -= 4
    if hB > y_hi - y_lo:                       # still too tall at the floor size: the value gives way
        vpx = max(vmin, vpx - (hB - (y_hi - y_lo)) / 1.12)
        vw = _num_w(value) * vpx * 1.04
        slot_a = max(vpx * 1.4, vw * 0.72)
        posB, slotB, nB, hB = _flow(toks, bi, px, vw, vpx, max_w, cx, cy, alone=True)
    # place the block: centred on cy, the value line no higher than y 900 (9:16), all inside [y_lo, y_hi]
    shift = 0.0
    if P and slotB[1] < 960:
        shift = 960 - slotB[1]
    top = cy - hB / 2 + shift
    if top + hB > y_hi:
        shift -= top + hB - y_hi
    if cy - hB / 2 + shift < y_lo:
        shift = y_lo - (cy - hB / 2)
    cy += shift
    posB, slotB, nB, hB = _flow(toks, bi, px, vw, vpx, max_w, cx, cy, alone=True)
    posA, slotA, nA, hA = _flow(toks, bi, px, slot_a, vpx, max_w, cx, cy, alone=True)
    rng = _Rng(F_, text, value)
    # ---- html
    tok_html = ""
    for i in range(len(toks)):
        if i == bi:
            continue
        x, yc = posA[i]
        tok_html += f'<span class="bf-tk k{i}" style="font-size:{px:.0f}px; left:{x:.1f}px; top:{yc - px * 0.5:.1f}px">{X.rich(toks[i]) if toks[i] != " " else " "}</span>'
    sx, sy = slotA
    sh_ = vpx * 1.02
    slot_html = (f'<div class="bf-slot" style="width:{slot_a:.0f}px; height:{sh_:.0f}px; left:{sx:.1f}px; top:{sy - sh_ / 2:.1f}px">'
                 f'<div class="bf-noise" style="top:{vpx * 0.18:.0f}px; font-size:{vpx * 0.72:.0f}px">？？？</div>')
    for gi in range(len(guesses)):
        gpx, gl = _fit(guesses[gi], slot_a * 1.5, vpx * 0.7, 40, 1)
        slot_html += f'<div class="bf-guess g{gi}" style="top:{(sh_ - gpx) / 2:.0f}px; font-size:{gpx}px">{X.rich(gl[0])}<i></i></div>'
    slot_html += '</div>'
    vx, vy = slotB
    val_html = (f'<div class="bf-val num" style="font-size:{vpx:.0f}px; left:{vx:.1f}px; top:{vy - vpx * 0.52:.1f}px">{X.rich(value)}</div>')
    # the impact: a contact shadow under the value and a dust ring that spreads from where it lands
    base_y = vy + vpx * 0.5
    val_html += (f'<div class="bf-shadow" style="left:{vx - vw * 0.05:.0f}px; top:{base_y:.0f}px; width:{vw * 1.1:.0f}px; height:{vpx * 0.16:.0f}px"></div>'
                 f'<div class="bf-ring" style="left:{vx + vw / 2 - vw * 0.6:.0f}px; top:{base_y - vpx * 0.08:.0f}px; width:{vw * 1.2:.0f}px; height:{vpx * 0.22:.0f}px"></div>')
    dust = ""
    for j in range(10):
        dx_ = vx + vw * (0.05 + 0.9 * j / 9)
        dust += f'<i class="bf-dust d{j}" style="left:{dx_:.0f}px; top:{base_y - 6:.0f}px; width:{rng.uni(8, 16):.0f}px; height:{rng.uni(8, 16):.0f}px"></i>'
    val_html += dust
    # the giant outlined figure behind (bleeding off the bottom), ticking with the slot and locking with the value
    if P:
        gpx_ = 520.0
        gx, gy = 40.0, 1400.0
    else:
        gpx_ = 420.0
        gx, gy = 120.0, 760.0
    ghost = (f'<div class="bf-ghost" data-layout-allow-overflow data-safe="ignore" style="left:{gx:.0f}px; top:{gy:.0f}px; font-size:{gpx_:.0f}px">'
             f'<span class="gn">？？？</span><span class="gv" style="display:none">{X.rich(value)}</span></div>')
    note_html = ""
    if p.get("note"):
        npx = 36 if P else 34
        ny = min(cy + hB / 2 + 30, y_hi - npx * 1.4)
        nf_px, nl = _fit(p["note"], max_w, npx, 30, 1)
        note_html = f'<div class="bf-note" style="left:{cx - max_w / 2:.0f}px; width:{max_w:.0f}px; top:{ny:.0f}px; font-size:{nf_px}px">{X.rich(nl[0])}</div>'
    inner = f'<div class="cam">{ghost}{tok_html}{slot_html}{val_html}{note_html}</div>'
    _css(X, "", "")
    body = f'<div class="f2-body h5-root bf" style="--mark:{mark}; --on-mark:{on_mark}; --mark-card:{mark_card}">{inner}</div>'
    s, k_ = A.stage(X, cid, t, d, p, body)
    sv = f"{s} .bf"
    end = t + d

    # ---- motion
    # the sentence types on fast (glyphs pop up in reading order), the slot opens
    X.tw(f'tl.fromTo("{sv} .bf-tk", {{opacity:0, yPercent:40}}, {{opacity:1, yPercent:0, duration:0.18, ease:"power2.out", stagger:{min(0.02, 0.22 / max(1, len(toks))):.4f}, immediateRender:true}}, {t + 0.02:.3f});')
    X.tw(f'tl.fromTo("{sv} .bf-slot", {{scaleX:0}}, {{scaleX:1, duration:0.22, ease:"back.out(2)", immediateRender:true}}, {t + 0.1:.3f});')
    # the ticking window: digit noise (or the user's guesses), one change every 3 frames, a tick on every other
    w0 = t + 0.18
    w1 = drop - 0.08
    ndig = sum(1 for ch in value if ch.isdigit()) or 3
    ndig = max(2, min(ndig, 7))
    if guesses:
        span = (w1 - w0) / len(guesses)
        X.tw(f'tl.set("{sv} .bf-noise", {{opacity:0}}, {w0:.3f});')
        for gi in range(len(guesses)):
            g0 = w0 + gi * span
            X.tw(f'tl.set("{sv} .bf-guess.g{gi}", {{opacity:1}}, {g0:.3f});')
            X.tw(f'tl.fromTo("{sv} .bf-guess.g{gi} i", {{scaleX:0}}, {{scaleX:1, duration:0.12, ease:"power2.out", immediateRender:true}}, {g0 + span * 0.55:.3f});')
            X.tw(f'tl.set("{sv} .bf-guess.g{gi}", {{opacity:0}}, {g0 + span - 0.01:.3f});')
            X.sfx(g0, "tick", 0.3)
    else:
        k = 0
        tt = w0
        while tt < w1:
            chars = []
            for j in range(ndig):
                r = rng.r()
                if r < 0.22:
                    chars.append("?")
                else:
                    chars.append(str(int(rng.r() * 10) % 10))
            txt = "".join(chars)
            X.tw(f'tl.set("{sv} .bf-noise, {sv} .bf-ghost .gn", {{textContent:"{txt}"}}, {tt:.3f});')
            if k % 2 == 0:
                X.sfx(tt, "tick", 0.22)
            k += 1
            tt += 3 * FRAME
    # the drop: the value falls into the slot and lands on the cue; the slot widens, the sentence re-flows
    X.tw(f'tl.fromTo("{sv} .bf-val", {{y:-340, scale:1.35, opacity:0}}, {{y:0, scale:1, opacity:1, duration:0.24, ease:"power3.in", immediateRender:true}}, {drop - 0.24:.3f});')
    X.tw(f'tl.to("{sv} .bf-val", {{keyframes:[{{scaleY:0.86, scaleX:1.08, duration:{2 * FRAME:.3f}}}, {{scaleY:1, scaleX:1, duration:0.35, ease:"elastic.out(1.1, 0.45)"}}], transformOrigin:"50% 100%"}}, {drop:.3f});')
    X.sfx(drop, "slam", 0.55, at="hit")
    X.tw(f'tl.to("{sv} .bf-noise, {sv} .bf-guess", {{opacity:0, y:-40, duration:0.12}}, {drop - 0.1:.3f});')
    X.tw(f'tl.set("{sv} .bf-ghost .gn", {{display:"none"}}, {drop:.3f}); tl.set("{sv} .bf-ghost .gv", {{display:"inline"}}, {drop:.3f});')
    X.tw(f'tl.fromTo("{sv} .bf-ghost", {{scale:1.08}}, {{scale:1, duration:0.5, ease:"power3.out", immediateRender:false}}, {drop:.3f});')
    sxB, syB = slotB
    X.tw(f'tl.to("{sv} .bf-slot", {{width:{vw:.0f}, x:{sxB - sx:.1f}, y:{syB - sy:.1f}, duration:0.3, ease:"power3.out"}}, {drop - 0.04:.3f});')
    X.tw(f'tl.fromTo("{sv} .bf-shadow", {{scaleX:0.3, opacity:0}}, {{scaleX:1, opacity:1, duration:0.24, ease:"power3.in", immediateRender:true}}, {drop - 0.24:.3f});')
    X.tw(f'tl.fromTo("{sv} .bf-ring", {{scale:0.4, opacity:0.9}}, {{scale:1.6, opacity:0, duration:0.6, ease:"power2.out", immediateRender:false}}, {drop:.3f});')
    X.tw(f'tl.set("{sv} .bf-ring", {{opacity:0}}, {t:.3f});')
    for j in range(10):
        side = -1 if j < 5 else 1
        X.tw(f'tl.set("{sv} .bf-dust.d{j}", {{opacity:0.8}}, {drop:.3f});')
        X.tw(f'tl.fromTo("{sv} .bf-dust.d{j}", {{x:0, y:0}}, {{keyframes:[{{x:{side * rng.uni(40, 160):.0f}, y:{-rng.uni(40, 130):.0f}, duration:0.22, ease:"power2.out"}}, {{y:{rng.uni(10, 40):.0f}, duration:0.35, ease:"power2.in"}}], immediateRender:false}}, {drop:.3f});')
        X.tw(f'tl.to("{sv} .bf-dust.d{j}", {{opacity:0, duration:0.2}}, {drop + 0.45:.3f});')
    for i in range(len(toks)):
        if i == bi:
            continue
        xa, ya = posA[i]
        xb, yb = posB[i]
        if abs(xa - xb) < 0.5 and abs(ya - yb) < 0.5:
            continue
        X.tw(f'tl.to("{sv} .bf-tk.k{i}", {{x:{xb - xa:.1f}, y:{yb - ya:.1f}, duration:0.34, ease:"power3.out"}}, {drop - 0.02 + 0.006 * abs(i - bi):.3f});')
    _xshake(X, f"{sv} .cam", drop, amp=12, n=5, axis="y")
    if note_html:
        X.tw(f'tl.fromTo("{sv} .bf-note", {{opacity:0}}, {{opacity:1, duration:0.3, immediateRender:true}}, {drop + 0.3:.3f});')
    # hold: the ghost drifts, the frame breathes
    X.tw(f'tl.fromTo("{sv} .bf-ghost", {{x:0}}, {{x:-120, duration:{d:.3f}, ease:"none", immediateRender:false}}, {t:.3f});')
    A.hold_push(X, f"{sv} .cam", drop + 0.4, end, 1.03, origin=f"{slotB[0] + vw / 2:.0f}px {slotB[1]:.0f}px")
    h0 = max(drop + 1.0, end - 0.6)
    if end - h0 > 0.2:
        X.tw(f'tl.to("{sv} .bf-tk, {sv} .bf-note", {{opacity:0.3, duration:{end - h0:.3f}, ease:"power2.inOut"}}, {h0:.3f});')


# ================================================================================================ receipt_zoom
def _rows(fx, raw):
    if raw in (None, "", []):
        _err(fx, "缺少参数 `rows`（单据的每一行：[[\"名目\", \"金额\"], …]，3–60 行，全部是你的真实数据）")
    if isinstance(raw, str):
        raw = [r for r in raw.split("\n") if r.strip()]
    if not isinstance(raw, (list, tuple)):
        _err(fx, "`rows` 要是列表")
    out = []
    for r in raw:
        if isinstance(r, dict):
            lab = str(r.get("label") or r.get("text") or r.get("name") or "").strip()
            val = r.get("value", r.get("v", ""))
            hl = bool(r.get("hl"))
        elif isinstance(r, (list, tuple)):
            lab = str(r[0]).strip() if len(r) > 0 else ""
            val = r[1] if len(r) > 1 else ""
            hl = False
        else:
            parts = str(r).split("|")
            lab = parts[0].strip()
            val = parts[1].strip() if len(parts) > 1 else ""
            hl = False
        if isinstance(val, float) and abs(val - round(val)) < 1e-9:
            val = int(round(val))
        val = f"{val:,}" if isinstance(val, int) and not isinstance(val, bool) else str(val).strip()
        if not lab:
            _err(fx, f"`rows` 第 {len(out) + 1} 行缺名目（label）")
        out.append({"label": lab, "value": val, "hl": hl})
    if len(out) < 3:
        _err(fx, f"`rows` 至少 3 行（现在 {len(out)} 行）：只有一两行就不是「一长串里的一行」，换 `key_card`")
    if len(out) > 60:
        _err(fx, f"`rows` 最多 60 行（现在 {len(out)} 行）")
    return out


def _clip_mono(s, n):
    """a label cut to n monospace columns (CJK = 2), with … when cut."""
    w = 0.0
    out = ""
    for ch in s:
        cw = 1.0 if ord(ch) > 0x2e7f else 0.6
        if w + cw > n:
            return out.rstrip() + "…"
        out += ch
        w += cw
    return out


def receipt_zoom(X, cid, t, d, p):
    """单据放大 Receipt Zoom: a long receipt (or table) built only from the user's rows; the document scrolls under a
    loupe, which reads along to the one shocking row and magnifies it (a real second copy of the document inside the
    lens, kept in register). At the cue the rest blurs, the row lights up and lifts out of the lens, flying up to
    become the headline (label + value, the value in the accent); the document recedes and keeps scrolling."""
    F_ = "receipt_zoom"
    P = X.portrait
    W, H = X.W, X.H
    G = A.frame(X, p)
    rows = _rows(F_, p.get("rows"))
    hl = p.get("hl")
    idx = None
    for i in range(len(rows)):
        if rows[i]["hl"]:
            idx = i
    if hl is not None and hl != "":
        if isinstance(hl, bool):
            _err(F_, "`hl` 写行号（从 0 开始）或这一行名目里的字")
        if isinstance(hl, (int, float)):
            k = int(hl)
            if k < 0:
                k += len(rows)
            if not 0 <= k < len(rows):
                _err(F_, f"`hl` 行号 {hl} 超出范围（共 {len(rows)} 行，从 0 数）")
            idx = k
        else:
            for i in range(len(rows)):
                if str(hl) in rows[i]["label"]:
                    idx = i
                    break
            if idx is None:
                _err(F_, f"`hl` = {hl!r}：没有哪一行的名目里有这几个字")
    if idx is None:
        _err(F_, "缺少参数 `hl`（要放大的那一行：行号从 0 数，或名目里的字）")
    title = str(p.get("title") or "")
    total = p.get("total")
    tot = None
    if total not in (None, ""):
        if isinstance(total, dict):
            tot = (str(total.get("label") or "合计"), str(total.get("value") or ""))
        elif isinstance(total, (list, tuple)):
            tot = (str(total[0]), str(total[1]) if len(total) > 1 else "")
        else:
            tot = ("合计", str(total))
    pal, mark, on_mark, mark_card = _colors(X, p)
    lift = _cue(X, p, t, d, 0.75, lo=0.6, tail=0.9)

    # ---- the document (doc-local px)
    if P:
        DW, fpx, rh = 840.0, 34.0, 62.0
        dx = 120.0
        lens_c = (540.0, 960.0)
        Dl, M = 640.0, 2.0
        head = (60.0, 282.0, 900.0)              # under the topic row, which ends at y 262
        hv_max = 280
    else:
        DW, fpx, rh = 640.0, 26.0, 46.0
        dx = (W - DW) / 2
        lens_c = (960.0, 580.0)
        Dl, M = 520.0, 2.1
        head = (110.0, 190.0, 1700.0)
        hv_max = 250
    pad = 34.0
    cols = (DW - 2 * pad) / (fpx * 0.6)
    y = 56.0
    doc = ""
    if title:
        tpx, tl_ = _fit(title, DW - 2 * pad, fpx * 1.25, fpx, 1)
        doc += f'<div class="hd" style="top:{y:.0f}px; font-size:{tpx:.0f}px">{X.rich(tl_[0])}</div>'
        y += tpx * 1.6
    doc += f'<div class="ln" style="top:{y:.0f}px"></div>'
    y += 22
    row_y = []
    for i in range(len(rows)):
        r = rows[i]
        vcols = len(r["value"]) * 0.6 + sum(0.4 for ch in r["value"] if ord(ch) > 0x2e7f)
        lab = _clip_mono(r["label"], max(4.0, cols - vcols - 3))
        row_y.append(y)
        if i == idx:
            doc += f'<div class="hlbar" style="top:{y - 4:.0f}px; height:{rh + 2:.0f}px"></div>'
        doc += (f'<div class="rw r{i}" style="top:{y:.0f}px; height:{rh:.0f}px; line-height:{rh:.0f}px; padding:0 {pad:.0f}px; font-size:{fpx:.0f}px">'
                f'<span class="lb">{X.rich(lab)}</span><span class="dt">{"." * 80}</span><span class="vl">{X.rich(r["value"])}</span></div>')
        y += rh
    y += 10
    doc += f'<div class="ln" style="top:{y:.0f}px"></div>'
    y += 18
    if tot:
        doc += (f'<div class="rw tot" style="top:{y:.0f}px; height:{rh:.0f}px; line-height:{rh:.0f}px; padding:0 {pad:.0f}px; font-size:{fpx * 1.1:.0f}px">'
                f'<span class="lb">{X.rich(_clip_mono(tot[0], cols / 2))}</span><span class="dt">{"." * 80}</span><span class="vl">{X.rich(tot[1])}</span></div>')
        y += rh + 10
        doc += f'<div class="ln" style="top:{y:.0f}px"></div>'
        y += 18
    DH = y + 60
    # torn top / bottom edges
    zz = []
    n_t = int(DW / 26)
    for j in range(n_t + 1):
        zz.append(f"{DW * j / n_t:.0f}px {0 if j % 2 == 0 else 12}px")
    for j in range(n_t, -1, -1):
        zz.append(f"{DW * j / n_t:.0f}px {DH - (0 if j % 2 == 0 else 12):.0f}px")
    clip = "polygon(" + ", ".join(zz) + ")"
    doc_style = f"width:{DW:.0f}px; height:{DH:.0f}px; clip-path:{clip}"
    hl_y = row_y[idx] + rh / 2
    # the loupe starts a few rows above the target and reads along it
    start_row = max(0, idx - 4)
    v0 = row_y[start_row] + rh / 2 if idx > 0 else hl_y - 3 * rh
    v1 = hl_y
    u0 = DW * 0.3
    u1 = DW - pad - Dl / (2 * M) + 10
    if u1 < DW * 0.5:
        u1 = DW * 0.5
    base_y0 = lens_c[1] - v0
    base_y1 = lens_c[1] - v1
    lens_x0 = dx + u0
    lens_x1 = dx + u1
    doc_html = f'<div class="rz-doc" data-layout-allow-overflow data-safe="ignore" style="{doc_style}; left:{dx:.0f}px; top:{base_y0:.0f}px">{doc}</div>'
    in_html = (f'<div class="rz-in" style="left:{Dl / 2 - u0 * M:.1f}px; top:{Dl / 2 - v0 * M:.1f}px">'
               f'<div class="rz-doc" style="{doc_style}; box-shadow:none">{doc.replace("hlbar", "hlbar inl")}</div></div>')
    lens_html = (f'<div class="rz-lens" data-layout-allow-overflow data-safe="ignore" style="width:{Dl:.0f}px; height:{Dl:.0f}px; left:{lens_x0 - Dl / 2:.0f}px; top:{lens_c[1] - Dl / 2:.0f}px; '
                 f'background:var(--card)">{in_html}</div>'
                 f'<div class="rz-rim" style="width:{Dl:.0f}px; height:{Dl:.0f}px; left:{lens_x0 - Dl / 2:.0f}px; top:{lens_c[1] - Dl / 2:.0f}px"><i></i><b></b></div>')
    # the lifted row (as the lens shows it) and the headline it becomes
    r = rows[idx]
    lift_x0 = lens_x1 - u1 * M
    lift_y0 = lens_c[1] - rh / 2 * M
    lift_html = (f'<div class="rz-lift" style="width:{DW:.0f}px; height:{rh:.0f}px; line-height:{rh:.0f}px; padding:0 {pad:.0f}px; font-size:{fpx:.0f}px; '
                 f'left:{lift_x0:.1f}px; top:{lift_y0:.1f}px">'
                 f'<span style="overflow:hidden; flex:0 1 auto">{X.rich(_clip_mono(r["label"], cols * 0.62))}</span><span style="flex:1 1 auto"></span><span>{X.rich(r["value"])}</span></div>')
    hx, hy, hw = head
    htxt = str(p.get("headline") or r["label"])
    hlpx, hll = _fit(htxt, hw, 68 if P else 60, 44, 2, lh=1.25)
    hvpx = max(96.0, min(hv_max, hw * 0.96 / max(0.5, _vw(r["value"]))))
    head_html = (f'<div class="rz-head" style="left:{hx:.0f}px; top:{hy:.0f}px; width:{hw:.0f}px">'
                 f'<span class="l" style="font-size:{hlpx}px">{_lines(X, hll)}</span>'
                 f'<span class="v num" style="font-size:{hvpx:.0f}px">{_vhtml(X, r["value"])}</span></div>')
    head_h = hlpx * 1.25 * len(hll) + hvpx * 1.1
    inner = f'<div class="cam"><div class="rz-docwrap" style="position:absolute; inset:0; perspective:1400px">{doc_html}</div>{lens_html}{lift_html}{head_html}</div>'
    _css(X, "", "")
    body = f'<div class="f2-body h5-root rz" style="--mark:{mark}; --on-mark:{on_mark}; --mark-card:{mark_card}">{inner}</div>'
    s, k_ = A.stage(X, cid, t, d, p, body)
    sv = f"{s} .rz"
    end = t + d

    X.tw(f'tl.set("{sv} .rz-in", {{scale:{M}, transformOrigin:"0 0"}}, 0);')
    X.tw(f'tl.set("{sv} .rz-lift", {{scale:{M}, transformOrigin:"0 0"}}, 0);')
    X.tw(f'tl.set("{sv} .hlbar", {{scaleX:0}}, 0);')
    # ---- motion: the scan (document scrolls under the loupe while the loupe reads along the line, in register)
    a0 = t + 0.08
    a1 = min(lift - 0.25, t + 0.62)
    if a1 < a0 + 0.3:
        a1 = a0 + 0.3
    ease = "power3.inOut"
    X.tw(f'tl.fromTo("{sv} .rz-docwrap > .rz-doc", {{y:160, opacity:0}}, {{y:0, opacity:1, duration:0.16, ease:"power2.out", immediateRender:true}}, {t:.3f});')
    X.tw(f'tl.fromTo("{sv} .rz-lens, {sv} .rz-rim", {{scale:0.4, opacity:0}}, {{scale:1, opacity:1, duration:0.2, ease:"back.out(2)", immediateRender:true}}, {t + 0.04:.3f});')
    X.tw(f'tl.to("{sv} .rz-docwrap > .rz-doc", {{y:{base_y1 - base_y0:.0f}, duration:{a1 - a0:.3f}, ease:"{ease}"}}, {a0 + 0.08:.3f});')
    X.tw(f'tl.to("{sv} .rz-in", {{x:{(u0 - u1) * M:.1f}, y:{(v0 - v1) * M:.1f}, duration:{a1 - a0:.3f}, ease:"{ease}"}}, {a0 + 0.08:.3f});')
    X.tw(f'tl.to("{sv} .rz-lens, {sv} .rz-rim", {{x:{lens_x1 - lens_x0:.0f}, duration:{a1 - a0:.3f}, ease:"{ease}"}}, {a0 + 0.08:.3f});')
    X.sfx(a0 + 0.08, "paper", 0.3)
    # locked on: the row lights up (in the document and in the lens), the rest of the document blurs
    lk = a1 + 0.08
    X.tw(f'tl.to("{sv} .hlbar", {{scaleX:1, duration:0.2, ease:"power3.out"}}, {lk:.3f});')
    X.tw(f'tl.to("{sv} .rz-docwrap > .rz-doc", {{filter:"blur(5px) brightness(0.8)", duration:0.25}}, {lk:.3f});')
    X.sfx(lk, "click", 0.3)
    # the lift: the row leaves the lens and flies up to become the headline
    X.tw(f'tl.set("{sv} .rz-lift", {{opacity:1}}, {lift:.3f});')
    tgt_y = hy + hlpx * 1.25 * len(hll) + hvpx * 0.1
    sc_end = hvpx / fpx * 0.55
    X.tw(f'tl.to("{sv} .rz-lift", {{x:{hx - pad * sc_end - lift_x0:.0f}, y:{tgt_y - lift_y0:.0f}, scale:{sc_end:.2f}, opacity:0, duration:0.32, ease:"power3.inOut"}}, {lift:.3f});')
    X.tw(f'tl.to("{sv} .rz-lens, {sv} .rz-rim", {{scale:0.5, opacity:0, y:"+=120", duration:0.28, ease:"power2.in"}}, {lift:.3f});')
    X.tw(f'tl.fromTo("{sv} .rz-head .l .sl", {{clipPath:"inset(0 100% 0 0)"}}, {{clipPath:"inset(0 -4% 0 0)", duration:0.32, ease:"power3.out", stagger:0.06, immediateRender:true}}, {lift + 0.12:.3f});')
    X.tw(f'tl.fromTo("{sv} .rz-head .v", {{scale:0.55, opacity:0, transformOrigin:"0% 60%"}}, {{scale:1, opacity:1, duration:0.28, ease:"back.out(1.8)", immediateRender:true}}, {lift + 0.12:.3f});')
    X.sfx(lift + 0.26, "hit", 0.5, at="hit")
    X.sfx(lift, "transition", 0.3)
    # the document recedes (tilting back, down past the headline) and keeps scrolling
    # the lit row settles low in the frame (9:16: the page fills the lower half and runs off the bottom)
    top_ok = head[1] + head_h + (140 if P else 120)
    if P:
        sc_r = max(1.0, min(1.8, (H + 40 - top_ok) / max(1.0, DH)))
        y_r = max(top_ok + rh, H + 40 - (DH - hl_y) * sc_r)
        y_r = min(y_r, 1650.0)
    else:
        sc_r = 1.0
        y_r = max(top_ok + rh, H + 30 - (DH - hl_y))
        y_r = min(y_r, 860.0)
    rec_y = y_r - hl_y
    X.tw(f'tl.set("{sv} .rz-docwrap > .rz-doc", {{transformOrigin:"50% {hl_y:.0f}px"}}, {lift:.3f});')
    X.tw(f'tl.to("{sv} .rz-docwrap > .rz-doc", {{y:{rec_y - base_y0:.0f}, rotationX:16, scale:{sc_r:.2f}, opacity:0.5, duration:0.5, ease:"power3.inOut"}}, {lift + 0.05:.3f});')
    if end - lift - 0.6 > 0.3:
        X.tw(f'tl.to("{sv} .rz-docwrap > .rz-doc", {{y:{rec_y - base_y0 - 120:.0f}, duration:{end - lift - 0.55:.3f}, ease:"none"}}, {lift + 0.55:.3f});')
    A.hold_push(X, f"{sv} .rz-head", lift + 0.6, end, 1.03, origin="0% 50%")
    h0 = max(lift + 1.0, end - 0.6)
    if end - h0 > 0.2:
        X.tw(f'tl.to("{sv} .rz-head .l, {sv} .rz-docwrap", {{opacity:0.3, duration:{end - h0:.3f}, ease:"power2.inOut"}}, {h0:.3f});')


FX = {"versus_slam": versus_slam, "myth_bust": myth_bust, "tiny_vs_giant": tiny_vs_giant, "price_tag_flip": price_tag_flip, "blank_fill": blank_fill, "receipt_zoom": receipt_zoom}
