"""fx6 · 界面演示: an interface being operated. Each effect draws its own neutral app surface (colours, fonts and radius
from the active style's tokens, never a real product's UI); a pointer (a cursor in 16:9, a soft finger-dot in 9:16)
performs the action, every press gives feedback (the target compresses to 0.97 on the `snap` spring and releases on
`soft`), new things come out of the place that triggered them, and the element that matters stays on screen across
states instead of cross-fading. Motion uses the spring feels of scripts/h9/spring.py (H9SP.snap / soft / bounce /
heavy and the accelerating exit), so durations come from the spring, not from guesses.

tap_press     one decisive tap: the pointer travels, presses a labelled button, the number / status changes in place
sheet_rise    a row is tapped and grows into a sheet (same surface), 3–5 lines, one highlighted
list_insert   a ranked list: a new row springs out of the add button into its real rank, rows below make room; one row
              may leave and the gap closes; a counter updates
toggle_flow   a settings panel: 2–4 switches flip in turn, each changes the consequence beside it, the total rolls
card_expand   a small card in a grid opens into the full detail page in one take (picture, title, number travel)
swipe_deck    a stack of cards swiped left / right; two tallies count; ends on the real split
type_search   a query is typed glyph by glyph, the result list filters live from N rows down to one, which is pressed
drag_reorder  a row is picked up (lifts with a shadow), dragged to its new rank, the others make room, ranks re-count
notif_stack   notifications drop on a lock screen one by one and stack, a badge climbs to the real number
step_form     a 3–5 step flow: field fills, check, progress advances, the last step lands on success / failed + number
pull_refresh  the list is pulled down, a spinner turns, the values change to the new data, changed cells flash once
cursor_tour   the pointer visits 3–4 spots of one screen; each gets a ring and a label that stays (a map of the screen)

Size floors (built in, not left to the caller): 9:16 — the app surface spans x 60…1020 from y 300 past the bottom edge,
readable text only in y 200…1350 (and x ≤ 960 below y 960), key number ≥ 200 px, row text ≥ 44 px, titles ≥ 96 px,
finger-dot 88 px. 16:9 — the surface is ≥ 62 % of the frame height, key number ≥ 160 px, row text ≥ 34 px.
"""
import html as _html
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
from h9 import spring as SP

SN = SP.feel("snap")
SO = SP.feel("soft")
BO = SP.feel("bounce")
HV = SP.feel("heavy")
EX = SP.exit_of("soft")

CSS = r"""
.u6-root { position:absolute; inset:0; }
.u6-root .u6a { position:absolute; left:0; top:0; }
.u6-root .cam { position:absolute; inset:0; }
.u6-root .u6sf { position:absolute; background:var(--card); color:var(--card-fg); border-radius:var(--u6-r); overflow:hidden;
  box-shadow:0 0 0 2px color-mix(in srgb, var(--card-fg) 12%, transparent), 0 50px 120px rgba(0,0,0,.30), 0 8px 24px rgba(0,0,0,.12); }
.u6-root .u6sb { position:absolute; left:0; right:0; top:0; display:flex; align-items:center; justify-content:space-between; }
.u6-root .u6sb i { display:block; border-radius:99px; background:color-mix(in srgb, var(--card-fg) 30%, transparent); }
.u6-root .u6h { position:absolute; font-family:var(--f-display); font-weight:900; color:var(--card-fg); line-height:1.12; white-space:nowrap; }
.u6-root .u6s { position:absolute; font-family:var(--f-body); font-weight:700; color:color-mix(in srgb, var(--card-fg) 60%, transparent); white-space:nowrap; line-height:1.25; }
.u6-root .u6t { font-family:var(--f-body); font-weight:800; white-space:nowrap; line-height:1.2; }
.u6-root .u6n { font-family:var(--f-num, var(--f-display)); font-weight:900; font-variant-numeric:tabular-nums; letter-spacing:-.02em; line-height:1; white-space:nowrap; }
.u6-root .u6mk { color:var(--mark-card); }
.u6-root .u6r { position:absolute; display:flex; align-items:center; box-sizing:border-box; border-radius:calc(var(--u6-r) * .45);
  background:color-mix(in srgb, var(--card-fg) 5%, var(--card)); color:var(--card-fg); }
.u6-root .u6r .l6-root { flex:1; min-width:0; overflow:hidden; text-overflow:ellipsis; font-family:var(--f-body); font-weight:800; white-space:nowrap; }
.u6-root .u6r .v6-root { flex:none; font-family:var(--f-num, var(--f-display)); font-weight:900; font-variant-numeric:tabular-nums; white-space:nowrap; }
.u6-root .u6r .k6-root { flex:none; font-family:var(--f-num, var(--f-display)); font-weight:900; color:color-mix(in srgb, var(--card-fg) 45%, transparent); text-align:center; }
.u6-root .u6b { position:absolute; display:flex; align-items:center; justify-content:center; gap:.4em; box-sizing:border-box; border-radius:calc(var(--u6-r) * .5);
  background:var(--mark-card); color:var(--on-mark); font-family:var(--f-body); font-weight:900; white-space:nowrap; }
.u6-root .u6b.u6gh { background:color-mix(in srgb, var(--card-fg) 8%, var(--card)); color:var(--card-fg); }
.u6-root .u6p { display:inline-flex; align-items:center; gap:.35em; border-radius:99px; padding:.18em .7em; font-family:var(--f-body); font-weight:800; white-space:nowrap;
  background:color-mix(in srgb, var(--card-fg) 9%, var(--card)); color:var(--card-fg); }
.u6-root .u6p.on { background:var(--mark-card); color:var(--on-mark); }
.u6-root .u6dim { position:absolute; inset:0; background:#000; opacity:0; pointer-events:none; }
.u6-root .rip { position:absolute; left:0; top:0; border-radius:50%; border:5px solid var(--mark-card); background:color-mix(in srgb, var(--mark-card) 20%, transparent);
  opacity:0; pointer-events:none; z-index:30; }
.u6-root .ptr { position:absolute; left:0; top:0; z-index:40; pointer-events:none; }
.u6-root .ptr.dot i { position:absolute; left:-44px; top:-44px; width:88px; height:88px; border-radius:50%;
  background:radial-gradient(circle at 40% 35%, rgba(255,255,255,.92), rgba(235,235,235,.72)); box-shadow:0 0 0 4px rgba(0,0,0,.28), 0 12px 30px rgba(0,0,0,.35); }
.u6-root .ptr.cur svg { position:absolute; left:-6px; top:-4px; width:64px; height:64px; filter:drop-shadow(0 6px 10px rgba(0,0,0,.45)); }
.u6-root .u6side { position:absolute; color:var(--fg); }
.u6-root .u6side .u6n { color:var(--mark); }
.u6-root .u6side .u6t { color:var(--fg); }
.u6-root .u6side .u6m { color:var(--muted); }
.u6-root .u6tab { position:absolute; left:0; right:0; display:flex; justify-content:space-around; align-items:center;
  border-top:2px solid color-mix(in srgb, var(--card-fg) 10%, transparent); background:color-mix(in srgb, var(--card-fg) 3%, var(--card)); }
.u6-root .u6tab b { display:block; border-radius:30%; background:color-mix(in srgb, var(--card-fg) 22%, transparent); }
.u6-root .u6tab b.on { background:var(--mark-card); }
.u6-root .u6ck { display:inline-flex; align-items:center; justify-content:center; border-radius:50%; background:var(--mark-card); color:var(--on-mark); flex:none; }
.u6-root .u6ck svg { width:62%; height:62%; stroke:currentColor; stroke-width:3.4; fill:none; stroke-linecap:round; stroke-linejoin:round; }
"""

TICK = '<svg viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
CROSS = '<svg viewBox="0 0 24 24"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg>'
CURSOR = ('<svg viewBox="0 0 24 24"><path d="M4 2.5 L4 19.5 L8.6 15.4 L11.6 22 L14.6 20.7 L11.7 14.2 L18 14.2 Z" '
          'fill="#fff" stroke="#111" stroke-width="1.3" stroke-linejoin="round"/></svg>')


# ------------------------------------------------------------------------------------------------ shared helpers
def _P5():
    """the fx5 physics module (its parameter helpers are reused: _need, _num, _str, _cue, _colors, _fit)."""
    m = sys.modules.get("h9fx_fx5_physics")
    if m is None:
        spec = importlib.util.spec_from_file_location("h9fx_fx5_physics", pathlib.Path(__file__).with_name("fx5_physics.py"))
        m = importlib.util.module_from_spec(spec)
        sys.modules["h9fx_fx5_physics"] = m
        spec.loader.exec_module(m)
    return m


P5 = _P5()
_need = P5._need
_str = P5._str
_num = P5._num
_colors = P5._colors


def _fail(F, msg):
    raise SystemExit(f"{F}：{msg}")


def _fit(text, w, max_px, min_px, lines=1, lh=1.2):
    """(px, lines) of `text` fitted to width w: shrinks from max_px down to min_px, then wraps up to `lines`, then
    ellipsis. Never smaller than min_px (the size floors)."""
    f = FT.fit_text(A.strip(str(text)), w, max_px * lh * lines + 1, max_px, min_px, lh=lh, max_lines=lines)
    return f.px, f.lines


def _r(X, text):
    """escaped rich text (keeps *强调*)."""
    return X.rich(str(text))


def _lines(X, ls):
    out = ""
    for ln in ls:
        out += f'<span style="display:block; white-space:nowrap">{X.rich(ln)}</span>'
    return out


_NUM_RX = re.compile(r"^(?P<pre>[^\d\-+−.]*?)(?P<sign>[+\-−]?)(?P<num>\d[\d,]*(?:\.\d+)?)(?P<suf>.*)$")


def _parts(s):
    """'¥1,280/月' → ('¥', 1280.0, 0, '/月', True-if-comma). None when there is no number in it."""
    s = _str(s)
    m = _NUM_RX.match(s)
    if not m:
        return None
    raw = m.group("num")
    try:
        v = float(raw.replace(",", ""))
    except ValueError:
        return None
    if m.group("sign") in ("-", "−"):
        v = -v
    dec = len(raw.split(".")[1]) if "." in raw else 0
    if "#" in m.group("pre") or re.match(r"[A-Za-z0-9]", m.group("suf")):
        return None                     # a colour code / an identifier, not a quantity
    return m.group("pre"), v, dec, m.group("suf"), ("," in raw)


def _numspan(X, s, cls="n"):
    """a value as html with its number in its own <span class=cls> (so it can roll); plain when not numeric."""
    pr = _parts(s)
    if not pr:
        return X.rich(s)
    pre, v, dec, suf, comma = pr
    sign = ""
    if v < 0:
        sign = "−"
    body = _fmtv(abs(v), dec, comma)
    return f'{_html.escape(pre)}{sign}<span class="{cls}">{body}</span>{_html.escape(suf)}'


def _fmtv(v, dec, comma):
    if comma:
        return f"{v:,.{dec}f}"
    return f"{v:.{dec}f}"


def _roll(X, sel, a, b, at, dur, dec, comma):
    """the text of `sel` rolls from a to b (pure function of timeline time)."""
    if comma:
        js = f"o.v.toLocaleString('en-US', {{minimumFractionDigits:{dec}, maximumFractionDigits:{dec}}})"
    else:
        js = f"o.v.toFixed({dec})"
    X.tw(f'(()=>{{const o={{v:{a}}}, R=document.querySelectorAll("{sel}"); if(!R.length) return; tl.fromTo(o, {{v:{a}}}, {{v:{b}, duration:{dur:.3f}, ease:"power3.out", immediateRender:false, '
         f'onUpdate:()=>{{const s={js}; R.forEach(el=>el.textContent=s);}}}}, {at:.3f});}})();')


def _when(X, p, key, t, d, say, dflt):
    """the absolute time of a moment: p[key] ('@词' or seconds into the beat), else when the narration says `say`, else
    `dflt`."""
    return P5._cue(X, p, key, t, d, say, dflt)


def _item_at(X, item, t, d, say, dflt):
    v = item.get("at") if isinstance(item, dict) else None
    if v is not None:
        r = K.U.when(X, v, t, None)
        if r is not None:
            return float(r)
    if say and getattr(X, "chars", None):
        hit = X.spoken_at(A.strip(say), t, t + d)
        if hit is not None:
            return float(hit)
    return dflt


def _mono(times, t, d, gap, head=0.5, tail=0.6):
    """times kept in order, `gap` apart, inside [t + head, t + d − tail] (squeezed evenly when they cannot fit)."""
    n = len(times)
    if n == 0:
        return []
    lo = t + min(head, d * 0.2)
    hi = t + d - min(tail, d * 0.2)
    if hi < lo:
        hi = lo
    if (n - 1) * gap > hi - lo:
        gap = (hi - lo) / max(1, n - 1)
    out = []
    for i in range(n):
        v = min(max(times[i], lo), hi)
        if out and v < out[-1] + gap:
            v = out[-1] + gap
        out.append(v)
    over = out[-1] - hi
    if over > 0:
        for i in range(n):
            out[i] = max(lo + i * gap, out[i] - over)
    return out


def _lay(X, p):
    """the app surface and the text column inside it → dict. 9:16: x 60…1020, y 300 → past the bottom edge, text in
    x 108…960 / y 200…1350. 16:9: a window 920 px tall (85 % of the frame) on the left, a side column on the right."""
    P = X.portrait
    W, H = X.W, X.H
    L = {"P": P, "W": W, "H": H}
    if P:
        sx, sy, sw = 60.0, 300.0, 960.0
        sh = H - sy + 120.0
        L.update(sx=sx, sy=sy, sw=sw, sh=sh, r=56.0, pad=48.0, tx=sx + 48.0, tw=852.0, ty=sy + 72.0, tb=1030.0,
                 row_px=52, row_min=44, row_h=170.0, key_px=230, key_min=200, title_px=96, title_min=96, sub_px=44,
                 btn_h=150.0, btn_px=60, sb_h=56.0, side=None, ptr="dot", gap=18.0)
    else:
        sx, sy, sw, sh = 110.0, 80.0, 1010.0, 920.0
        L.update(sx=sx, sy=sy, sw=sw, sh=sh, r=34.0, pad=48.0, tx=sx + 48.0, tw=sw - 96.0, ty=sy + 64.0, tb=850.0,
                 row_px=40, row_min=34, row_h=118.0, key_px=190, key_min=160, title_px=64, title_min=48, sub_px=34,
                 btn_h=104.0, btn_px=42, sb_h=44.0, ptr="cur", gap=14.0,
                 side={"x": 1180.0, "y": 150.0, "w": 640.0, "h": 780.0})
    return L


def _surface(X, L, inner, cls="", extra=""):
    """the app surface (status bar of plain shapes, no brand) at its rect, with `inner` inside, in surface coordinates."""
    P = L["P"]
    sbh = L["sb_h"]
    if P:
        sb = (f'<div class="u6sb" style="height:{sbh:.0f}px; padding:0 54px">'
              f'<i style="width:96px; height:20px"></i><span style="display:flex; gap:10px"><i style="width:34px; height:20px"></i><i style="width:34px; height:20px"></i><i style="width:54px; height:20px"></i></span></div>')
    else:
        sb = (f'<div class="u6sb" style="height:{sbh:.0f}px; padding:0 26px; justify-content:flex-start; gap:12px; '
              f'border-bottom:2px solid color-mix(in srgb, var(--card-fg) 8%, transparent)">'
              f'<i style="width:16px; height:16px"></i><i style="width:16px; height:16px"></i><i style="width:16px; height:16px"></i>'
              f'<i style="width:280px; height:18px; margin-left:auto; margin-right:auto; opacity:.55"></i></div>')
    return (f'<div class="u6sf {cls}" style="left:{L["sx"]:.0f}px; top:{L["sy"]:.0f}px; width:{L["sw"]:.0f}px; height:{L["sh"]:.0f}px; {extra}">'
            f'{sb}{inner}</div>')


def _tabbar(L, on=0):
    """a bottom tab bar of four plain icon shapes (no words): the phone picture continues to the bottom edge."""
    if not L["P"]:
        return ""
    top = L["H"] - L["sy"] - 180.0
    out = f'<div class="u6tab" style="top:{top:.0f}px; height:300px; align-items:flex-start; padding-top:44px">'
    for i in range(4):
        out += f'<b class="{"on" if i == on else ""}" style="width:64px; height:64px"></b>'
    return out + "</div>"


def _ptr(L):
    if L["ptr"] == "dot":
        return '<div class="ptr dot"><i></i></div>'
    return f'<div class="ptr cur">{CURSOR}</div>'


class Ptr:
    """the pointer's path: waypoints (time, x, y) in stage coordinates, emitted as tweens (x on power2.inOut, y on
    sine.inOut, so the path bows a little like a hand). Presses add a dip of the pointer and a ripple."""

    def __init__(self, X, s, t, x, y):
        self.X = X
        self.s = s
        self.sel = f"{s} .ptr"
        self.t = t
        self.x = x
        self.y = y
        X.tw(f'tl.set("{self.sel}", {{x:{x:.1f}, y:{y:.1f}, scale:1, opacity:1}}, {t:.3f});')

    def move(self, t0, t1, x, y, ease_x="power2.inOut", ease_y="sine.inOut"):
        d = max(0.12, t1 - t0)
        self.X.tw(f'tl.to("{self.sel}", {{x:{x:.1f}, duration:{d:.3f}, ease:"{ease_x}"}}, {t0:.3f});')
        self.X.tw(f'tl.to("{self.sel}", {{y:{y:.1f}, duration:{d:.3f}, ease:"{ease_y}"}}, {t0:.3f});')
        self.x = x
        self.y = y

    def drift(self, t0, t1, dx=26.0, dy=-18.0):
        """a slow settle away from the last press so a held frame keeps moving."""
        if t1 - t0 < 0.3:
            return
        self.X.tw(f'tl.to("{self.sel}", {{x:{self.x + dx:.1f}, y:{self.y + dy:.1f}, duration:{t1 - t0:.3f}, ease:"sine.inOut"}}, {t0:.3f});')
        self.x += dx
        self.y += dy

    def down(self, tp):
        """the pointer presses at tp (contact frame) and stays down."""
        self.X.tw(f'tl.to("{self.sel}", {{scale:0.82, duration:0.09, ease:"power2.in"}}, {tp - 0.09:.3f});')

    def dip(self, tp, hold=0.1):
        """the pointer presses at tp (contact frame) and lifts."""
        self.down(tp)
        self.X.tw(f'tl.to("{self.sel}", {{scale:1, duration:{SO.dur:.3f}, ease:H9SP.soft}}, {tp + hold:.3f});')


def press(X, s, target, tp, rip=None, at=None, hold=0.12, sound=True):
    """press feedback on `target` (a selector): compresses to 0.97 on the snap spring so it is at the bottom on the
    contact frame tp, releases on soft after `hold`; a ripple ring spreads from `at` (stage x, y); a click lands on tp."""
    X.tw(f'tl.to("{target}", {{scale:0.97, duration:{SN.dur:.3f}, ease:H9SP.snap}}, {tp - 0.06:.3f});')
    X.tw(f'tl.to("{target}", {{scale:1, duration:{SO.dur:.3f}, ease:H9SP.soft}}, {tp + hold:.3f});')
    if rip and at:
        x, y = at
        X.tw(f'tl.fromTo("{rip}", {{x:{x - 60:.1f}, y:{y - 60:.1f}, scale:0.35, opacity:0.75}}, {{scale:2.1, opacity:0, duration:0.55, ease:"power2.out", immediateRender:false}}, {tp:.3f});')
    if sound:
        X.sfx(tp, "click", 0.45, at="hit")


def _rip(n=1):
    out = ""
    for i in range(n):
        out += f'<i class="rip r{i}" style="width:120px; height:120px"></i>'
    return out


def _begin(X, p):
    """common setup for every effect: css, spring runtime, colours → (L, mark vars string)."""
    X.css("fx-f6-ui", CSS)
    SP.use(X)
    pal, mark, on_mark, mark_card = _colors(X, p)
    L = _lay(X, p)
    sv = f"--mark:{mark}; --on-mark:{K._on(mark_card)}; --mark-card:{mark_card}; --u6-r:{L['r']:.0f}px"
    return L, sv, pal


def _stage(X, cid, t, d, p, L, sv, html):
    if not L["P"] and "u6side" not in html:
        # nothing stands beside the window (no note, no side number): the window goes to the middle of the frame
        dx = L["W"] / 2 - (L["sx"] + L["sw"] / 2)
        html = f'<div style="position:absolute; inset:0; transform:translateX({dx:.0f}px)">{html}</div>'
    s, k_ = A.stage(X, cid, t, d, p, f'<div class="f2-body u6-root" style="{sv}"><div class="cam">{html}</div></div>')
    return s


def _title(X, L, title, top=None, max_px=None):
    """the app's page title inside the surface (surface coordinates) → (html, bottom y in surface coordinates)."""
    y = (top if top is not None else L["sb_h"] + (24 if L["P"] else 22))
    if not title:
        return "", y
    mx = max_px or L["title_px"]
    px, ls = _fit(title, L["sw"] - 2 * L["pad"], mx, L["title_min"], 1, 1.12)
    h = f'<div class="u6h" style="left:{L["pad"]:.0f}px; top:{y:.0f}px; font-size:{px:.0f}px">{X.rich(ls[0])}</div>'
    return h, y + px * 1.12 + (28 if L["P"] else 18)


def _hold(X, s, a, b, origin="50% 45%"):
    A.hold_push(X, f"{s} .cam", a, b, 1.035, origin)


def _rowx(L):
    """x (surface coords) and width of a full-width row."""
    return L["pad"], L["sw"] - 2 * L["pad"]


# ================================================================================================ tap_press
def tap_press(X, cid, t, d, p):
    """点按换数 Tap Press: one decisive tap. The pointer travels to a labelled button and presses it (0.97 on snap,
    release on soft, ripple, click on the contact frame); the number / status above changes IN PLACE (rolls when both
    are numbers, else the old value slides up out of the same box and the new one rises in), the button turns into its
    done state and the note comes up out of the button."""
    F = "tap_press"
    label = _str(p.get("label"))
    before = _str(p.get("before"))
    after = _str(p.get("after"))
    miss = []
    if not label:
        miss.append("`label`（按钮上的字）")
    if not after:
        miss.append("`after`（按下之后的数字或状态）")
    _need(F, t, p, miss)
    label = label or "—"
    after = after or "—"
    note = _str(p.get("note"))
    title = _str(p.get("title"))
    caption = _str(p.get("caption"))
    done = _str(p.get("done")) or label
    L, sv, pal = _begin(X, p)
    P = L["P"]
    sx, sy, sw = L["sx"], L["sy"], L["sw"]
    pad = L["pad"]
    th, y = _title(X, L, title)
    # value card (surface coordinates)
    cx, cw = pad, sw - 2 * pad
    cy = y + (8 if title else 30)
    ch = 460.0 if P else 400.0
    cap_px = L["sub_px"]
    pa, pb = _parts(before), _parts(after)
    numeric = bool(pa and pb and before)
    longest = after if len(after) >= len(before) else before
    if numeric or (_parts(after) and len(after) <= 9):
        kpx, _ = _keyfit(longest, cw - 60, L["key_px"] + (40 if P else 20), L)
        kls = None
    else:
        kpx, kls = _fit(longest, cw - 60, 150 if P else 120, 96 if P else 72, 2, 1.1)
    cap_html = ""
    if caption:
        cp, cl = _fit(caption, cw - 60, cap_px + 4, L["row_min"], 1)
        cap_html = f'<div class="u6s" style="left:30px; top:28px; font-size:{cp:.0f}px">{X.rich(cl[0])}</div>'
    vh = kpx * (1.0 if kls is None else 1.1 * 2)
    vy = (ch - vh) / 2 + (cap_px * 0.6 if caption else 0)

    def vbox(val, cls, op):
        if kls is None:
            inner = f'<div class="u6n" style="font-size:{kpx:.0f}px">{_numspan(X, val, "n")}</div>'
        else:
            _p, ls2 = _fit(val, cw - 60, kpx, kpx, 2, 1.1)
            inner = f'<div class="u6t" style="font-size:{kpx:.0f}px; font-family:var(--f-display); font-weight:900; line-height:1.1; text-align:center">{_lines(X, ls2)}</div>'
        return f'<div class="vb {cls} u6a" style="left:0; top:{vy:.0f}px; width:{cw:.0f}px; display:flex; justify-content:center; opacity:{op}">{inner}</div>'
    card = (f'<div class="vc u6r" style="left:{cx:.0f}px; top:{cy:.0f}px; width:{cw:.0f}px; height:{ch:.0f}px; overflow:hidden; display:block">{cap_html}'
            + (vbox(before, "vb0", 1) + (vbox(after, "vb1", 0) if not numeric else "") if before else vbox(after, "vb1", 0))
            + '</div>')
    # button
    by = cy + ch + (60 if P else 36)
    bh = L["btn_h"]
    bpx, bl = _fit(label, cw - 120, L["btn_px"], L["row_min"], 1)
    dpx, dl = _fit(done, cw - 200, L["btn_px"], L["row_min"], 1)
    ckz = bpx * 1.1
    btn = (f'<div class="u6b b0" style="left:{cx:.0f}px; top:{by:.0f}px; width:{cw:.0f}px; height:{bh:.0f}px; font-size:{bpx:.0f}px">'
           f'<span class="bl0" style="position:absolute">{X.rich(bl[0])}</span>'
           f'<span class="bl1" style="position:absolute; display:flex; align-items:center; gap:.4em; opacity:0"><span class="u6ck" style="width:{ckz:.0f}px; height:{ckz:.0f}px; background:var(--on-mark); color:var(--mark-card)">{TICK}</span>{X.rich(dl[0])}</span></div>')
    # note: under the button (9:16), in the side column (16:9)
    note_html = ""
    if note:
        if P:
            ny = by + bh + 36
            npx, nls = _fit(note, cw, 52, L["row_min"], 2, 1.3)
            if ny + npx * 1.3 * len(nls) > L["tb"]:
                nls = nls[:1]
            note_html = f'<div class="nt u6s" style="left:{cx:.0f}px; top:{ny:.0f}px; width:{cw:.0f}px; font-size:{npx:.0f}px; text-align:center; color:var(--card-fg); opacity:0">{_lines(X, nls)}</div>'
        else:
            sd = L["side"]
            npx, nls = _fit(note, sd["w"], 52, 36, 4, 1.3)
            note_html = ""
    inner = th + card + btn + note_html
    if P:
        blw, blen = _below(X, F, L, p, max(L["tb"] + 24, by + bh + 40))
        inner += blw
    else:
        blen = 0.0
    html = _surface(X, L, inner) + _rip(1)
    side_html = ""
    if not P and note:
        sd = L["side"]
        side_html = (f'<div class="u6side snt" style="left:{sd["x"]:.0f}px; top:{sy + by + bh / 2 - npx * 0.65 * len(nls):.0f}px; width:{sd["w"]:.0f}px; opacity:0">'
                     f'<div class="u6t" style="font-size:{npx:.0f}px; line-height:1.3; white-space:normal">{_lines(X, nls)}</div></div>')
    html += side_html + _ptr(L)
    s = _stage(X, cid, t, d, p, L, sv, html)
    # ---- timing: the press lands on the cue (after / label said), the pointer travels for 0.7–1.1 s before it
    tp = _when(X, p, "at", t, d, after, t + d * 0.42)
    tp = min(max(tp, t + 1.05), t + d - 1.1) if d > 2.4 else t + d * 0.45
    # the pointer lands to the right of the words, so the label stays readable after the press
    half = max(_wid(bl[0], bpx), _wid(dl[0], bpx) + ckz + bpx * 0.4) / 2
    bx = sx + cx + min(cw * 0.88, max(cw * 0.62, cw / 2 + half + (70 if P else 36)))
    byc = sy + by + bh * 0.55
    if P:
        x0, y0 = sx + sw + 40, L["H"] - 260
    else:
        x0, y0 = sx + sw + 260, L["H"] - 80
    ptr = Ptr(X, s, t, x0, y0)
    t_move = max(t + 0.15, tp - 1.0)
    ptr.move(t_move, tp - 0.08, bx, byc)
    ptr.dip(tp)
    press(X, s, f"{s} .b0", tp, f"{s} .rip.r0", (bx, byc))
    # card entrance: lifts 12 px into place (from where it is, not from scale 0)
    _open(X, f"{s} .vc", t + 0.02)
    _open(X, f"{s} .b0", t + 0.06)
    _below_in(X, s, t + 0.3, blen)
    # the change, in place
    tc = tp + 0.12
    if numeric:
        _p0, a, dec_a, _s0, cm_a = pa
        _p1, b, dec_b, _s1, cm_b = pb
        dec = max(dec_a, dec_b)
        _roll(X, f"{s} .vb0 .n", abs(a), abs(b), tc, 0.9, dec, cm_a or cm_b)
        X.tw(f'tl.fromTo("{s} .vb0", {{scale:1}}, {{keyframes:[{{scale:1.06, duration:0.12, ease:"power2.out"}}, {{scale:1, duration:{BO.dur:.3f}, ease:H9SP.bounce}}], immediateRender:false}}, {tc + 0.85:.3f});')
        X.sfx(tc, "count", 0.35)
    elif before:
        X.tw(f'tl.to("{s} .vb0", {{y:-90, opacity:0, duration:{EX.dur:.3f}, ease:H9SP.exit}}, {tc:.3f});')
        X.tw(f'tl.fromTo("{s} .vb1", {{y:110, opacity:0}}, {{y:0, opacity:1, duration:{SO.dur:.3f}, ease:H9SP.soft, immediateRender:false}}, {tc + EX.dur * 0.6:.3f});')
        X.sfx(tc + EX.dur * 0.6, "pop", 0.4, at="hit")
    else:
        X.tw(f'tl.fromTo("{s} .vb1", {{y:110, opacity:0}}, {{y:0, opacity:1, duration:{SO.dur:.3f}, ease:H9SP.soft, immediateRender:false}}, {tc:.3f});')
    # card answers the press: its ground warms with the mark for a moment
    X.tw(f'tl.fromTo("{s} .vc", {{boxShadow:"0 0 0 0px rgba(0,0,0,0)"}}, {{boxShadow:"0 0 0 6px {_mk(pal, X, p)}", duration:0.18, ease:"power2.out", immediateRender:false}}, {tc:.3f});')
    X.tw(f'tl.to("{s} .vc", {{boxShadow:"0 0 0 0px rgba(0,0,0,0)", duration:0.6, ease:"power2.out"}}, {tc + 0.5:.3f});')
    # button: label swaps for the done state
    X.tw(f'tl.to("{s} .bl0", {{y:-30, opacity:0, duration:{EX.dur:.3f}, ease:H9SP.exit}}, {tp + 0.2:.3f});')
    X.tw(f'tl.fromTo("{s} .bl1", {{y:30, opacity:0}}, {{y:0, opacity:1, duration:{SO.dur:.3f}, ease:H9SP.soft, immediateRender:false}}, {tp + 0.28:.3f});')
    X.tw(f'tl.fromTo("{s} .bl1 .u6ck", {{scale:0.6}}, {{scale:1, duration:{BO.dur:.3f}, ease:H9SP.bounce, immediateRender:false}}, {tp + 0.3:.3f});')
    # note rises out of the button (9:16) / slides in beside it (16:9)
    if note:
        if P:
            X.tw(f'tl.fromTo("{s} .nt", {{y:-60, opacity:0}}, {{y:0, opacity:1, duration:{SO.dur:.3f}, ease:H9SP.soft, immediateRender:false}}, {tp + 0.55:.3f});')
        else:
            X.tw(f'tl.fromTo("{s} .snt", {{x:-60, opacity:0}}, {{x:0, opacity:1, duration:{SO.dur:.3f}, ease:H9SP.soft, immediateRender:false}}, {tp + 0.55:.3f});')
    ptr.drift(tp + 0.5, t + d)
    # the page leans in slowly while the pointer travels, then keeps going after the change: never a still stretch
    X.tw(f'tl.fromTo("{s} .cam", {{scale:1}}, {{scale:1.02, transformOrigin:"50% 45%", duration:{max(0.3, tp - t - 0.1):.3f}, ease:"sine.inOut", immediateRender:false}}, {t + 0.05:.3f});')
    if t + d - tp - 0.9 > 0.6:
        X.tw(f'tl.to("{s} .cam", {{scale:1.05, duration:{t + d - tp - 0.9:.3f}, ease:"sine.inOut"}}, {tp + 0.9:.3f});')


def _mk(pal, X, p):
    return _colors(X, p)[3]


CSS2 = r"""
.u6-root .k6-root { position:relative; align-self:stretch; }
.u6-root .k6-root .rs, .u6-root .cs .rs { position:absolute; inset:0; display:flex; align-items:center; justify-content:center; font-style:normal; }
.u6-root .cs { position:relative; flex:none; align-self:stretch; }
.u6-root .cs .rs { justify-content:flex-end; }
.u6-root .u6hl { position:absolute; inset:0; border-radius:inherit; background:var(--mark-card); transform-origin:0 50%; opacity:0; }
.u6-root .u6r > span { position:relative; z-index:1; }
.u6-root .grip { position:absolute; left:50%; top:16px; width:96px; height:10px; margin-left:-48px; border-radius:99px; background:color-mix(in srgb, var(--card-fg) 25%, transparent); opacity:0; }
.u6-root .shx { position:absolute; background:color-mix(in srgb, var(--card-fg) 5%, var(--card)); box-shadow:0 -20px 60px rgba(0,0,0,.25); opacity:0; z-index:5; }
.u6-root .plus { position:absolute; border-radius:50%; background:var(--mark-card); color:var(--on-mark); display:flex; align-items:center; justify-content:center; }
.u6-root .plus svg, .u6-root .ico svg { width:56%; height:56%; stroke:currentColor; stroke-width:3; fill:none; stroke-linecap:round; stroke-linejoin:round; }
.u6-root .newr { position:absolute; background:color-mix(in srgb, var(--mark-card) 18%, var(--card)); box-shadow:0 0 0 3px var(--mark-card); overflow:hidden; opacity:0; z-index:4; }
.u6-root .newr .in { position:absolute; inset:0; display:flex; align-items:center; box-sizing:border-box; }
.u6-root .trk { position:relative; flex:none; border-radius:99px; background:color-mix(in srgb, var(--card-fg) 20%, transparent); }
.u6-root .trk .tf { position:absolute; inset:0; border-radius:99px; background:var(--mark-card); opacity:0; }
.u6-root .trk .kn { position:absolute; left:6px; top:6px; border-radius:50%; background:#fff; box-shadow:0 3px 8px rgba(0,0,0,.35); }
.u6-root .xb { position:absolute; background:color-mix(in srgb, var(--card-fg) 5%, var(--card)); overflow:hidden; z-index:4; }
.u6-root .pic { position:absolute; overflow:hidden; background:color-mix(in srgb, var(--mark-card) 30%, var(--card)); display:flex; align-items:center; justify-content:center; }
.u6-root .pic img { width:100%; height:100%; object-fit:cover; display:block; }
.u6-root .pic b { font-family:var(--f-display); font-weight:900; color:var(--mark-card); line-height:1; }
.u6-root .gc { position:absolute; background:color-mix(in srgb, var(--card-fg) 5%, var(--card)); overflow:hidden; }
.u6-root .dk { position:absolute; box-sizing:border-box; background:color-mix(in srgb, var(--card-fg) 7%, var(--card)); box-shadow:0 24px 60px rgba(0,0,0,.30), 0 0 0 2px color-mix(in srgb, var(--card-fg) 10%, transparent);
  display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; }
.u6-root .stamp { position:absolute; top:28px; border:5px solid currentColor; border-radius:14px; padding:.05em .45em; font-family:var(--f-display); font-weight:900; opacity:0; white-space:nowrap; }
.u6-root .fld { position:absolute; box-sizing:border-box; display:flex; align-items:center; border-radius:calc(var(--u6-r) * .45);
  background:color-mix(in srgb, var(--card-fg) 6%, var(--card)); box-shadow:inset 0 0 0 3px color-mix(in srgb, var(--card-fg) 14%, transparent); overflow:hidden; }
.u6-root .fld .ring { position:absolute; inset:0; border-radius:inherit; box-shadow:inset 0 0 0 4px var(--mark-card); opacity:0; }
.u6-root .fld .tc { font-style:normal; display:none; }
.u6-root .caret { display:inline-block; width:4px; height:1.05em; background:var(--mark-card); vertical-align:-.12em; margin-left:3px; }
.u6-root .lc { position:absolute; overflow:hidden; }
.u6-root .nc { position:absolute; box-sizing:border-box; border-radius:calc(var(--u6-r) * .5); background:color-mix(in srgb, var(--card) 82%, var(--card-fg));
  box-shadow:0 14px 40px rgba(0,0,0,.28); display:flex; align-items:center; gap:22px; }
.u6-root .nc .ico { flex:none; border-radius:28%; background:var(--mark-card); color:var(--on-mark); display:flex; align-items:center; justify-content:center; }
.u6-root .lock { background:linear-gradient(170deg, color-mix(in srgb, var(--mark-card) 26%, var(--card)), var(--card) 60%); }
.u6-root .badge { position:absolute; display:flex; align-items:baseline; gap:24px; }
.u6-root .prog { position:absolute; height:12px; border-radius:99px; background:color-mix(in srgb, var(--card-fg) 14%, transparent); }
.u6-root .prog i { position:absolute; left:0; top:0; bottom:0; width:100%; border-radius:99px; background:var(--mark-card); transform-origin:0 50%; }
.u6-root .pdot { position:absolute; border-radius:50%; background:var(--card); box-shadow:inset 0 0 0 5px color-mix(in srgb, var(--card-fg) 22%, transparent);
  display:flex; align-items:center; justify-content:center; font-family:var(--f-num, var(--f-display)); font-weight:900; color:color-mix(in srgb, var(--card-fg) 50%, transparent); }
.u6-root .pdot b { position:absolute; inset:0; border-radius:50%; background:var(--mark-card); opacity:0; }
.u6-root .pdot span { position:relative; }
.u6-root .bad { background:var(--k-alert) !important; }
.u6-root .spn { position:absolute; border-radius:50%; border:8px solid color-mix(in srgb, var(--card-fg) 15%, transparent); border-top-color:var(--mark-card); box-sizing:border-box; opacity:0; }
.u6-root .fl { position:absolute; inset:0; border-radius:inherit; background:var(--mark-card); opacity:0; }
.u6-root .blk { position:absolute; box-sizing:border-box; border-radius:calc(var(--u6-r) * .45); background:color-mix(in srgb, var(--card-fg) 5%, var(--card)); }
.u6-root .bring { position:absolute; box-sizing:border-box; border:6px solid var(--mark-card); opacity:0; z-index:6; }
.u6-root .tag { position:absolute; display:flex; align-items:center; gap:.4em; border-radius:99px; padding:.12em .65em .12em .2em; background:var(--mark-card); color:var(--on-mark);
  font-family:var(--f-body); font-weight:900; white-space:nowrap; opacity:0; z-index:7; box-shadow:0 8px 20px rgba(0,0,0,.25); }
.u6-root .tag em { font-style:normal; display:inline-flex; align-items:center; justify-content:center; border-radius:50%; background:var(--on-mark); color:var(--mark-card);
  font-family:var(--f-num, var(--f-display)); }
.u6-root .shot { position:absolute; overflow:hidden; border-radius:calc(var(--u6-r) * .45); }
.u6-root .shot img { width:100%; height:100%; object-fit:cover; display:block; }
"""

PLUS = '<svg viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></svg>'
LENS = '<svg viewBox="0 0 24 24"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/></svg>'
BELL = '<svg viewBox="0 0 24 24"><path d="M6 16V11a6 6 0 0 1 12 0v5l2 2H4z"/><path d="M10 20.5a2 2 0 0 0 4 0"/></svg>'
LOCK = '<svg viewBox="0 0 24 24" style="width:100%; height:100%"><rect x="5" y="10.5" width="14" height="10" rx="2.5"/><path d="M8 10.5V8a4 4 0 0 1 8 0v2.5"/></svg>'
BACK = '<svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg>'


def _css2(X):
    X.css("fx-f6-ui2", CSS2)


def _in(X, sel, at, dy=14.0, dx=0.0, feel=None, scale=None, origin=None, ir=True):
    """an entrance: from a short offset (8–16 px, or from the trigger's side) into place on a spring."""
    f = feel or SO
    a = f"opacity:0, y:{dy:.1f}, x:{dx:.1f}"
    b = "opacity:1, y:0, x:0"
    if scale is not None:
        a += f", scale:{scale}"
        b += ", scale:1"
    if origin:
        b += f', transformOrigin:"{origin}"'
    X.tw(f'tl.fromTo("{sel}", {{{a}}}, {{{b}, duration:{f.dur:.3f}, ease:H9SP.{f.name}, immediateRender:{"true" if ir else "false"}}}, {at:.3f});')


def _in_if(X, cond, sel, at, **kw):
    """_in only when the element was drawn (an optional note)."""
    if cond:
        _in(X, sel, at, **kw)


def _out(X, sel, at, dx=0.0, dy=0.0, scale=None):
    """an exit: 65 % of the entrance time on the accelerating curve."""
    sc = f", scale:{scale}" if scale is not None else ""
    X.tw(f'tl.to("{sel}", {{opacity:0, x:{dx:.1f}, y:{dy:.1f}{sc}, duration:{EX.dur:.3f}, ease:H9SP.exit}}, {at:.3f});')


def _items(F, p, key, lo, hi, where=None):
    """p[key] as [{label, value, ...}]: strings ('名字|值'), or dicts with label / text / title and value."""
    raw = p.get(key)
    nm = where or key
    if not isinstance(raw, list):
        _fail(F, f"`{nm}` 要写成列表")
    out = []
    for it in raw:
        if isinstance(it, dict):
            dd = dict(it)
            dd["label"] = _str(it.get("label") or it.get("text") or it.get("title"))
            dd["value"] = _str(it.get("value", ""))
            out.append(dd)
        else:
            sv_ = _str(it)
            if "|" in sv_:
                a, b = sv_.split("|", 1)
            else:
                a, b = sv_, ""
            out.append({"label": a.strip(), "value": b.strip()})
    if len(out) < lo:
        _fail(F, f"`{nm}` 至少 {lo} 个（现在 {len(out)} 个）")
    if len(out) > hi:
        _fail(F, f"`{nm}` 最多 {hi} 个（现在 {len(out)} 个）；多出来的拆到下一拍")
    for i, o in enumerate(out):
        if not o["label"]:
            _fail(F, f"`{nm}` 第 {i + 1} 项缺 `label`")
    return out


def _has(p, key):
    v = p.get(key)
    return isinstance(v, list) and len(v) > 0


def _idx(F, p, key, n, dflt):
    """a 1-based position parameter → 0-based index."""
    v = _num(F, p, key, dflt, 1, n)
    return int(round(v)) - 1


def _row(X, L, cls, x, y, w, h, label, value="", rank_states=None, px=None, vpx=None, style="", vstates=None, attrs=""):
    """a list row (surface coordinates): rank (one <i class=rs> per state so it can re-count), label, value."""
    if px is None:      # row text grows with the row (taller rows when the list is short), never under the floor
        px = max(L["row_px"], min(L["row_px"] * 1.3, h * 0.36))
    vpx = vpx or px
    pad = 30.0 if L["P"] else 24.0
    rk = ""
    rw = 0.0
    if rank_states:
        rw = px * 1.7
        spans = ""
        for k, r in enumerate(rank_states):
            spans += f'<i class="rs rs{k}" style="opacity:{1 if k == 0 else 0}">{r}</i>'
        rk = f'<span class="k6-root" style="width:{rw:.0f}px; font-size:{px * 1.05:.0f}px">{spans}</span>'
    vl = ""
    vw = 0.0
    if vstates:
        longest = max(vstates, key=lambda s_: len(s_))
        vw = _wid(longest, vpx) + 12
        spans = ""
        for k, v in enumerate(vstates):
            spans += f'<i class="rs vs{k}" style="opacity:{1 if k == 0 else 0}">{_numspan(X, v)}</i>'
        vl = f'<span class="cs v6-root" style="width:{vw:.0f}px; font-size:{vpx:.0f}px; margin-left:18px">{spans}</span>'
    elif value:
        vw = _wid(value, vpx) + 18
        vl = f'<span class="v6-root" style="font-size:{vpx:.0f}px; margin-left:18px">{_numspan(X, value)}</span>'
    avail = w - 2 * pad - rw - vw
    lpx, ll = _fit(label, max(120.0, avail), px, L["row_min"], 1)
    return (f'<div class="u6r {cls}" {attrs} style="left:{x:.0f}px; top:{y:.0f}px; width:{w:.0f}px; height:{h:.0f}px; padding:0 {pad:.0f}px; {style}">'
            f'{rk}<span class="l6-root" style="font-size:{lpx:.0f}px">{X.rich(ll[0])}</span>{vl}</div>')


def _keyfit(text, w, mx, L):
    """(px, lines) for the key number: as big as fits up to mx, never under the size floor (200 px in 9:16, 160 px in
    16:9) — unless the number cannot fit the width even at the floor, then it shrinks to fit (with a warning)."""
    px, ls = _fit(text, w, mx, L["key_min"], 1, 1.0)
    if ls and A.strip(ls[0]) != A.strip(str(text)):        # cut with an ellipsis at the floor: shrink instead
        px, ls = _fit(text, w, L["key_min"], 96, 1, 1.0)
    one = _wid(A.strip(str(text)), 1.0)                     # a second, wider estimate for heavy number faces
    if one > 0 and one * px > w:
        px = max(96.0, w / one)
        ls = [str(text)]
    if px < L["key_min"]:
        print(f"warning: 「{text}」太长，主数字缩到 {px:.0f} px（低于 {L['key_min']} px 的下限）；换短一点的写法（万 / 亿）", file=sys.stderr)
    return px, ls


def _wid(text, px):
    """estimated width of a one-line text at px."""
    w = 0.0
    for ch in A.strip(str(text)):
        if ord(ch) > 0x2E80:
            w += 1.0
        elif ch in " ,.:;'|!il":
            w += 0.32
        elif ch.isupper() or ch in "%@&MW":
            w += 0.72
        else:
            w += 0.6
    return w * px


def _flip(X, base, k_from, k_to, at, cls="rs"):
    """state k_from → k_to of a multi-state slot: the old one leaves upward, the new one rises in."""
    X.tw(f'tl.to("{base} .{cls}{k_from}", {{y:-26, opacity:0, duration:{EX.dur:.3f}, ease:H9SP.exit}}, {at:.3f});')
    X.tw(f'tl.fromTo("{base} .{cls}{k_to}", {{y:26, opacity:0}}, {{y:0, opacity:1, duration:{SO.dur:.3f}, ease:H9SP.soft, immediateRender:false}}, {at + 0.06:.3f});')


DIM = 'data-safe="ignore" data-layout-ignore'      # picture below the text zone: read loosely, exempt from the text rules


def _open(X, sel, at, dy=10.0, dx=0.0, **_kw):
    """the opening state is already on screen on the first frame (no fade from empty): it only settles the last few
    px into place on soft."""
    X.tw(f'tl.fromTo("{sel}", {{y:{dy:.1f}, x:{dx:.1f}}}, {{y:0, x:0, duration:{SO.dur:.3f}, ease:H9SP.soft, immediateRender:true}}, {at:.3f});')


def _more(F, p, key, hi=10):
    """optional further rows of the SAME data (`more`): drawn below the text zone so the list runs off the bottom edge."""
    if not _has(p, key):
        return []
    return _items(F, p, key, 1, hi, key)


def _dim_rows(X, L, cls, items, x, y0, w, h, gap, rank0=None, vstate=None, style="opacity:.55"):
    """further real rows laid on below the text zone as picture: 55 % opacity, exempt from the safe-area text rule."""
    out = ""
    yb = L["H"] - L["sy"] + 40
    y = y0
    for k, it in enumerate(items):
        if y > yb:
            break
        rs = [rank0 + k] if rank0 is not None else None
        vs = None
        if vstate is not None:
            vs = it.get("vstates")
        out += _row(X, L, f"{cls} {cls}{k}", x, y, w, h, it["label"], it.get("value", ""), rank_states=rs, vstates=vs,
                    style=style, attrs=DIM)
        y += h + gap
    return out


def _below(X, F, L, p, y0, cls="blw"):
    """9:16: supporting picture under the text zone, from the beat's own data — `history` ({label, values}: a sparkline
    that draws itself) and / or `stats` (["名字|值"] rows). → (html, length of the line to draw or 0)."""
    if not L["P"]:
        return "", 0.0
    html = ""
    pad = L["pad"]
    w = L["sw"] - 2 * pad
    y = max(y0, 1470 - L["sy"])      # under the spoken line, not behind it
    length = 0.0
    hist = p.get("history") if isinstance(p.get("history"), dict) else None
    if hist:
        raw = hist.get("values")
        if not isinstance(raw, list) or len(raw) < 2:
            _fail(F, "`history.values` 至少写 2 个数")
        vals = [_num(F, {"v": v}, "v", None) for v in raw]
        lab = _str(hist.get("label"))
        ch = 330.0
        lp, ll = _fit(lab or " ", w - 60, 46, 44, 1)
        gx0, gx1 = 40.0, w - 40.0
        gy0, gy1 = 50.0 + lp * 1.3, ch - 40.0
        lo, hi = min(vals), max(vals)
        rng = (hi - lo) or 1.0
        pts = []
        for i, v in enumerate(vals):
            pts.append((gx0 + (gx1 - gx0) * i / (len(vals) - 1), gy1 - (gy1 - gy0) * (v - lo) / rng))
        for i in range(1, len(pts)):
            length += math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])
        poly = " ".join(f"{a:.1f},{b:.1f}" for a, b in pts)
        dots = "".join(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="10" fill="var(--mark-card)"/>' for a, b in pts)
        last = _fmtv(vals[-1], max(_parts(str(raw[-1]))[2] if _parts(str(raw[-1])) else 0, 0), abs(vals[-1]) >= 10000)
        html += (f'<div class="u6r {cls}s" {DIM} style="left:{pad:.0f}px; top:{y:.0f}px; width:{w:.0f}px; height:{ch:.0f}px; display:block; opacity:.62">'
                 f'<div class="u6s" style="left:30px; top:24px; font-size:{lp:.0f}px; color:var(--card-fg)">{X.rich(ll[0])}</div>'
                 f'<svg class="sp" width="{w:.0f}" height="{ch:.0f}" style="position:absolute; left:0; top:0; overflow:visible">'
                 f'<polyline points="{poly}" fill="none" stroke="var(--mark-card)" stroke-width="8" stroke-linejoin="round" stroke-linecap="round" '
                 f'stroke-dasharray="{length:.1f}" stroke-dashoffset="{length:.1f}"/>{dots}</svg></div>')
        y += ch + 20
    stats = _more(F, p, "stats", 6)
    if stats:
        html += _dim_rows(X, L, f"{cls}r", stats, pad, y, w, L["row_h"] * 0.8, 16)
    return html, length


def _below_in(X, s, at, length, cls="blw"):
    if length > 0:
        X.tw(f'tl.to("{s} .{cls}s polyline", {{strokeDashoffset:0, duration:1.4, ease:"power2.inOut"}}, {at:.3f});')
        X.tw(f'tl.fromTo("{s} .{cls}s circle", {{opacity:0}}, {{opacity:1, duration:0.2, stagger:{1.2 / 8:.3f}, immediateRender:true}}, {at:.3f});')


KEYROWS = ["1234567890", "qwertyuiop", "asdfghjkl", "zxcvbnm_."]


def _keyboard(X, L, y0, y1, query=""):
    """an on-screen keyboard (plain keys, no brand) filling [y0, y1] of the surface; keys are `.ky.k<code>`."""
    pad = 14.0
    w = L["sw"] - 2 * pad
    g = 10.0
    rows = len(KEYROWS) + 1
    cand = 70.0
    kh = (y1 - y0 - cand - g * rows) / rows
    kw = (w - g * 9) / 10
    out = (f'<div class="kbd u6a" {DIM} style="left:0; top:{y0:.0f}px; width:{L["sw"]:.0f}px; height:{L["H"] - L["sy"] - y0 + 60:.0f}px; '
           f'background:color-mix(in srgb, var(--card-fg) 7%, var(--card)); opacity:.6">')
    spans = ""
    for k, ch in enumerate(str(query)):
        if not (ch.isascii() and ch.lower() in "".join(KEYROWS)) and ch.strip():
            spans += f'<span class="cd{k}" style="position:absolute; left:0; top:0; opacity:0">{_html.escape(ch)}</span>'
    X.used_text.update(str(query))
    out += f'<div class="cand u6t" style="position:absolute; left:30px; top:10px; font-size:48px; height:{cand - 20:.0f}px; color:var(--mark-card)">{spans}</div>'
    for r, row in enumerate(KEYROWS):
        rw_ = len(row) * kw + (len(row) - 1) * g
        x0 = pad + (w - rw_) / 2
        for j, ch in enumerate(row):
            out += (f'<div class="ky k{ord(ch)}" style="position:absolute; left:{x0 + j * (kw + g):.0f}px; top:{cand + r * (kh + g):.0f}px; width:{kw:.0f}px; height:{kh:.0f}px; '
                    f'border-radius:12px; background:var(--card); display:flex; align-items:center; justify-content:center; font:800 44px var(--f-body); color:var(--card-fg); box-shadow:0 3px 0 color-mix(in srgb, var(--card-fg) 18%, transparent)">'
                    f'<b style="position:absolute; inset:0; border-radius:12px; background:var(--mark-card); opacity:0"></b><span style="position:relative">{_html.escape(ch)}</span></div>')
    X.used_text.update("".join(KEYROWS))
    yy = cand + len(KEYROWS) * (kh + g)
    out += (f'<div class="ky k32" style="position:absolute; left:{pad + w * 0.22:.0f}px; top:{yy:.0f}px; width:{w * 0.56:.0f}px; height:{kh:.0f}px; border-radius:12px; '
            f'background:var(--card); box-shadow:0 3px 0 color-mix(in srgb, var(--card-fg) 18%, transparent)"><b style="position:absolute; inset:0; border-radius:12px; background:var(--mark-card); opacity:0"></b></div>')
    return out + "</div>"


def _key_press(X, s, ch, at):
    code = 32 if not (ch.isascii() and (ch.lower() in "".join(KEYROWS))) else ord(ch.lower())
    sel = f"{s} .ky.k{code}"
    X.tw(f'tl.fromTo("{sel} b", {{opacity:0}}, {{keyframes:[{{opacity:1, duration:0.04}}, {{opacity:0, duration:0.3, ease:"power1.out"}}], immediateRender:false}}, {at - 0.02:.3f});')
    X.tw(f'tl.fromTo("{sel}", {{scale:1}}, {{keyframes:[{{scale:0.92, duration:0.05}}, {{scale:1, duration:{SO.dur:.3f}, ease:H9SP.soft}}], immediateRender:false}}, {at - 0.03:.3f});')


def _rows_fit(L, top, n, gap=None, h=None, bottom=None):
    """row height so n rows fit in [top, bottom] (never under the floor that keeps row text ≥ the size floor)."""
    g = L["gap"] if gap is None else gap
    hh = h or L["row_h"]
    b = L["tb"] if bottom is None else bottom
    fit = (b - top - g * (n - 1)) / max(1, n)
    floor = L["row_min"] * 2.0
    return max(floor, min(hh, fit)), g


def _start(L):
    """where the pointer comes from: the lower right, inside the frame."""
    if L["P"]:
        return L["sx"] + L["sw"] - 150.0, 1640.0
    return L["sx"] + L["sw"] + 240.0, 960.0


def _note_side(X, L, s_cls, note, y=None, px=48):
    """16:9: a note in the side column (fg text), → html."""
    sd = L["side"]
    if not note or not sd:
        return ""
    npx, nls = _fit(note, sd["w"], px, 34, 4, 1.3)
    yy = y if y is not None else sd["y"] + sd["h"] - npx * 1.3 * len(nls)
    return (f'<div class="u6side {s_cls}" style="left:{sd["x"]:.0f}px; top:{yy:.0f}px; width:{sd["w"]:.0f}px">'
            f'<div class="u6t" style="font-size:{npx:.0f}px; line-height:1.3">{_lines(X, nls)}</div></div>')


def _side_num(X, L, cls, label, value, y=None):
    """16:9: the key number in the side column (≥ 160 px) with its label above."""
    sd = L["side"]
    if not sd:
        return "", 0
    lpx, ll = _fit(label, sd["w"], 44, 34, 2, 1.25) if label else (0, [])
    npx, _ = _keyfit(value, sd["w"], 200, L)
    yy = y if y is not None else sd["y"]
    h = (lpx * 1.25 * len(ll) + 16 if label else 0) + npx
    lab = f'<div class="u6t u6m" style="font-size:{lpx:.0f}px; line-height:1.25">{_lines(X, ll)}</div>' if label else ""
    return (f'<div class="u6side {cls}" style="left:{sd["x"]:.0f}px; top:{yy:.0f}px; width:{sd["w"]:.0f}px">{lab}'
            f'<div class="u6n" style="font-size:{npx:.0f}px; margin-top:16px">{_numspan(X, value, "n")}</div></div>'), h


def _on_hex(X, p):
    pal, mark, on_mark, mark_card = _colors(X, p)
    return mark_card, K._on(mark_card)


def _typed(X, text):
    out = ""
    for ch in str(text):
        if ch == " ":
            out += '<i class="tc">&nbsp;</i>'
        else:
            out += f'<i class="tc">{_html.escape(ch)}</i>'
    X.used_text.update(str(text))
    return out


def _type(X, sel, a, n, cps):
    """glyph k of `sel .tc` shows at a + k / cps (display toggles: seek-safe); returns the times."""
    out = []
    for k in range(n):
        tk = a + k / cps
        X.tw(f'tl.set("{sel} i.tc:nth-of-type({k + 1})", {{display:"inline"}}, {tk:.3f});')
        out.append(tk)
    return out


# ================================================================================================ sheet_rise
def sheet_rise(X, cid, t, d, p):
    """行展开成面板 Sheet Rise: a row of a list is tapped and that same row grows into a sheet (it is the sheet: its
    label travels up to become the sheet's title); the page behind dims; 3–5 lines come down out of the title, the
    pointer presses one and it is highlighted from the press point."""
    F = "sheet_rise"
    sheet = p.get("sheet") if isinstance(p.get("sheet"), dict) else {}
    miss = []
    if not _has(p, "rows"):
        miss.append("`rows`（列表里的 2–6 行，「名字|值」）")
    if not _has(sheet, "lines"):
        miss.append("`sheet.lines`（面板里的 2–5 行）")
    if _need(F, t, p, miss):
        p = dict(p, rows=["—", "—", "—"])
        sheet = {"lines": ["—", "—", "—"]}
    rows = _items(F, p, "rows", 2, 6)
    lines = _items(F, sheet, "lines", 2, 5, "sheet.lines")
    pick = _idx(F, p, "pick", len(rows), 1)
    hi = _idx(F, sheet, "highlight", len(lines), 1)
    stitle = _str(sheet.get("title")) or rows[pick]["label"]
    title = _str(p.get("title"))
    note = _str(p.get("note"))
    L, sv, pal = _begin(X, p)
    _css2(X)
    P = L["P"]
    sx, sy, sw = L["sx"], L["sy"], L["sw"]
    pad = L["pad"]
    mk, onm = _on_hex(X, p)
    th, y = _title(X, L, title)
    rx, rw = _rowx(L)
    n = len(rows)
    rh, gap = _rows_fit(L, y, n)
    html = th
    for i, r in enumerate(rows):
        html += _row(X, L, f"rw rw{i}", rx, y + i * (rh + gap), rw, rh, r["label"], r["value"])
    if P:
        html += _dim_rows(X, L, "rm", _more(F, p, "more"), rx, max(y + n * (rh + gap), L["tb"] + 20), rw, rh, gap)
    html += '<div class="u6dim" style="z-index:3"></div>'
    # the sheet: from the tapped row to the lower part of the surface
    ry = y + pick * (rh + gap)
    top = 300.0 if P else 210.0
    tpx, tl_ = _fit(stitle, sw - 2 * pad, L["title_px"], L["title_min"], 1, 1.12)
    ty = top + (56 if P else 40)
    ly0 = ty + tpx * 1.12 + (34 if P else 24)
    m = len(lines)
    lh, lg = _rows_fit(L, ly0, m, gap=14.0 if P else 10.0, h=118.0 if P else 84.0)
    note_y = ly0 + m * (lh + lg) + 10
    html += (f'<div class="shx" style="left:{rx:.0f}px; top:{ry:.0f}px; width:{rw:.0f}px; height:{rh:.0f}px; border-radius:{L["r"] * 0.45:.0f}px">'
             f'<i class="grip"></i></div>')
    rpad = 30.0 if P else 24.0
    lab_x0 = rx + rpad
    lab_y0 = ry + (rh - L["row_px"] * 1.2) / 2
    same = A.strip(stitle) == A.strip(rows[pick]["label"])
    sc = L["row_px"] / tpx
    html += (f'<div class="shl u6h" style="left:{pad:.0f}px; top:{ty:.0f}px; font-size:{tpx:.0f}px; transform-origin:0 0; opacity:0; z-index:6">{X.rich(tl_[0])}</div>')
    for k, ln in enumerate(lines):
        rh_ = _row(X, L, f"sl sl{k}", pad, ly0 + k * (lh + lg), sw - 2 * pad, lh, ln["label"], ln["value"],
                     style="z-index:6; opacity:0; background:color-mix(in srgb, var(--card-fg) 7%, var(--card))")
        html += _with_hl(rh_) if k == hi else rh_
    smore = _more(F, sheet, "more")
    if P and smore:
        html += _dim_rows(X, L, "sm", smore, pad, max(ly0 + m * (lh + lg), L["tb"] + 20), sw - 2 * pad, lh, lg,
                          style="z-index:6; opacity:0; background:color-mix(in srgb, var(--card-fg) 7%, var(--card))")
        note = "" if note_y + 60 >= L["tb"] else note
    if note and P and note_y + 60 < L["tb"]:
        npx, nls = _fit(note, sw - 2 * pad, 48, 44, 1)
        html += f'<div class="snote u6s" style="left:{pad:.0f}px; top:{note_y:.0f}px; font-size:{npx:.0f}px; z-index:6; opacity:0">{X.rich(nls[0])}</div>'
    body = _surface(X, L, html) + _rip(2)
    if not P:
        body += _note_side(X, L, "snt", note)
    body += _ptr(L)
    s = _stage(X, cid, t, d, p, L, sv, body)
    # ---- timing
    for i in range(n):
        _open(X, f"{s} .rw{i}", t + 0.02 + 0.04 * i)
    tp = _when(X, p, "at", t, d, stitle, t + d * 0.3)
    tp = min(max(tp, t + 1.0), t + d - 2.6) if d > 4.0 else t + d * 0.3
    x0, y0 = _start(L)
    ptr = Ptr(X, s, t, x0, y0)
    px_, py_ = sx + rx + rw * 0.7, sy + ry + rh * 0.55
    ptr.move(max(t + 0.15, tp - 0.9), tp - 0.06, px_, py_)
    ptr.dip(tp)
    press(X, s, f"{s} .rw{pick}", tp, f"{s} .rip.r0", (px_, py_))
    tg = tp + 0.2
    X.tw(f'tl.set("{s} .rw{pick}", {{opacity:0}}, {tg:.3f});')
    X.tw(f'tl.set("{s} .shx", {{opacity:1}}, {tg:.3f});')
    sh_h = L["sh"] - top + 60
    X.tw(f'tl.to("{s} .shx", {{x:{-round(rx)}, y:{round(top) - round(ry)}, width:{sw:.0f}, height:{sh_h:.0f}, borderRadius:{L["r"]:.0f}, duration:{HV.dur:.3f}, ease:H9SP.heavy}}, {tg:.3f});')
    X.tw(f'tl.to("{s} .u6dim", {{opacity:0.5, duration:{HV.dur:.3f}, ease:"power2.out"}}, {tg:.3f});')
    X.tw(f'tl.to("{s} .grip", {{opacity:1, duration:0.25}}, {tg + HV.dur * 0.6:.3f});')
    X.sfx(tg, "whoosh_soft", 0.3)
    if same:
        X.tw(f'tl.set("{s} .shl", {{opacity:1}}, {tg:.3f});')
        X.tw(f'tl.fromTo("{s} .shl", {{x:{lab_x0 - pad:.1f}, y:{lab_y0 - ty:.1f}, scale:{sc:.4f}}}, {{x:0, y:0, scale:1, duration:{HV.dur:.3f}, ease:H9SP.heavy, immediateRender:true}}, {tg:.3f});')
    else:
        _in(X, f"{s} .shl", tg + HV.dur * 0.5, dy=-12)
    l0 = tg + HV.dur * 0.55
    for k in range(m):
        _in(X, f"{s} .sl{k}", l0 + 0.07 * k, dy=-12)
    for k in range(len(smore) if P else 0):
        X.tw(f'tl.fromTo("{s} .sm{k}", {{opacity:0, y:-12}}, {{opacity:0.55, y:0, duration:{SO.dur:.3f}, ease:H9SP.soft, immediateRender:true}}, {l0 + 0.07 * (m + k):.3f});')
    lend = l0 + 0.07 * m + SO.dur
    th_ = _item_at(X, lines[hi], t, d, lines[hi]["label"], lend + 0.5)
    th_ = min(max(th_, lend + 0.35), t + d - 0.9)
    hx, hy = sx + pad + (sw - 2 * pad) * 0.62, sy + ly0 + hi * (lh + lg) + lh * 0.55
    ptr.move(tg + 0.2, th_ - 0.06, hx, hy)
    ptr.dip(th_)
    press(X, s, f"{s} .sl{hi}", th_, f"{s} .rip.r1", (hx, hy))
    # the highlight wipes out from the press point (its origin is the touch)
    ox = (hx - sx - pad) / (sw - 2 * pad) * 100
    X.tw(f'tl.set("{s} .sl{hi} .u6hl", {{transformOrigin:"{ox:.1f}% 50%"}}, {t:.3f});')
    X.tw(f'tl.fromTo("{s} .sl{hi} .u6hl", {{scaleX:0, opacity:1}}, {{scaleX:1, opacity:1, duration:{SO.dur:.3f}, ease:H9SP.soft, immediateRender:true}}, {th_ + 0.02:.3f});')
    vsel = f", {s} .sl{hi} .v6-root" if lines[hi]["value"] else ""
    X.tw(f'tl.to("{s} .sl{hi} .l6-root{vsel}", {{color:"{onm}", duration:0.2}}, {th_ + 0.06:.3f});')
    if note:
        if P:
            _in(X, f"{s} .snote", th_ + 0.35, dy=-10, ir=True)
        else:
            _in_if(X, note, f"{s} .snt", th_ + 0.3, dx=-40, dy=0)
    ptr.drift(th_ + 0.4, t + d)
    _hold(X, s, th_ + 0.6, t + d, "50% 60%")


def _with_hl(html_row):
    """insert the highlight layer as the row's first child."""
    i = html_row.find(">") + 1
    return html_row[:i] + '<i class="u6hl"></i>' + html_row[i:]


# ================================================================================================ list_insert
def list_insert(X, cid, t, d, p):
    """插入排行 List Insert: a ranked list. The pointer presses the add button and the new row comes OUT OF THE
    BUTTON, growing into its real rank while the rows below make room and re-count; optionally one row then leaves
    toward the right and the gap closes; the counter in the header follows every change."""
    F = "list_insert"
    new = p.get("new") if isinstance(p.get("new"), dict) else None
    miss = []
    if not _has(p, "items"):
        miss.append("`items`（已有的 2–6 行，按名次）")
    if not new or not _str(new.get("label")):
        miss.append("`new`（新加的一行 {label, value}）")
    if _need(F, t, p, miss):
        p = dict(p, items=["—", "—"])
        new = {"label": "—"}
    items = _items(F, p, "items", 2, 6)
    nvis = len(items)                       # rows in the text zone; `more` rows continue the same list below it
    items = items + _more(F, p, "more")
    nlab = _str(new.get("label"))
    nval = _str(new.get("value", ""))
    leave = _str(p.get("leave"))
    title = _str(p.get("title"))
    unit_n = _str(p.get("count_unit")) or "项"
    note = _str(p.get("note"))
    # rank of the new row: by value when every value is a number, else new.rank (1-based), else the end
    vals = [_parts(it["value"]) for it in items]
    nv = _parts(nval)
    if new.get("rank") is not None:
        rank = int(_num(F, new, "rank", 1, 1, len(items) + 1)) - 1
    elif nv and all(vals):
        rank = 0
        for v in vals:
            if v[1] > nv[1]:
                rank += 1
    else:
        rank = len(items)
    li = None
    if leave:
        for i, it in enumerate(items):
            if A.strip(it["label"]) == A.strip(leave):
                li = i
        if li is None:
            _fail(F, f"`leave`「{leave}」不在 `items` 里（要写成和某一行的 label 一样）")
    L, sv, pal = _begin(X, p)
    _css2(X)
    P = L["P"]
    sx, sy, sw = L["sx"], L["sy"], L["sw"]
    pad = L["pad"]
    n0 = len(items)
    # header: title + add button; the counter under the title
    hy = L["sb_h"] + (24 if P else 20)
    bsz = 116.0 if P else 84.0
    th = ""
    if title:
        tpx, tls = _fit(title, sw - 2 * pad - bsz - 30, L["title_px"], L["title_min"], 1, 1.12)
        th = f'<div class="u6h" style="left:{pad:.0f}px; top:{hy:.0f}px; font-size:{tpx:.0f}px">{X.rich(tls[0])}</div>'
        cy = hy + tpx * 1.12 + 8
    else:
        cy = hy + 20
    cpx = L["sub_px"] + 4
    n_final = n0 + 1 - (1 if li is not None else 0)
    th += (f'<div class="cnt u6s" style="left:{pad:.0f}px; top:{cy:.0f}px; font-size:{cpx:.0f}px">共 <span class="u6n u6mk" style="font-size:{cpx * 1.25:.0f}px"><span class="n">{n0}</span></span> {X.rich(unit_n)}</div>')
    bx = sw - pad - bsz
    by_ = hy + 4
    th += f'<div class="plus" style="left:{bx:.0f}px; top:{by_:.0f}px; width:{bsz:.0f}px; height:{bsz:.0f}px">{PLUS}</div>'
    y = cy + cpx * 1.5 + (26 if P else 16)
    rx, rw = _rowx(L)
    rh, gap = _rows_fit(L, y, nvis + 1)
    pitch = rh + gap
    # ---- schedule (ranks change over time: each row keeps one span per state)
    tp = _when(X, p, "at", t, d, nlab, t + d * 0.28)
    tp = min(max(tp - 0.5, t + 0.9), t + d - 2.8) if d > 4.0 else t + d * 0.25
    land = tp + 0.15 + HV.dur
    t_leave = None
    if li is not None:
        t_leave = _when(X, p, "leave_at", t, d, leave, land + 1.0)
        t_leave = min(max(t_leave, land + 0.5), t + d - 0.9)
    # slot of every row in each phase: phase 0 (before), 1 (after insert), 2 (after leave)
    slot0 = list(range(n0))
    slot1 = [i if i < rank else i + 1 for i in range(n0)]
    new1 = rank
    slot2 = list(slot1)
    new2 = new1
    if li is not None:
        gone = slot1[li]
        for i in range(n0):
            if i != li and slot1[i] > gone:
                slot2[i] = slot1[i] - 1
        if new1 > gone:
            new2 = new1 - 1
    html = th
    sidx = []          # per row: (state index after the insert, state index after the leave)
    for i, it in enumerate(items):
        states = [slot0[i] + 1]
        if slot1[i] != slot0[i]:
            states.append(slot1[i] + 1)
        i1 = len(states) - 1
        if li is not None and slot2[i] + 1 != states[-1]:
            states.append(slot2[i] + 1)
        sidx.append((i1, len(states) - 1))
        dim = i >= nvis
        html += _row(X, L, f"lr lr{i}", rx, y + slot0[i] * pitch, rw, rh, it["label"], it["value"], rank_states=states,
                     style="opacity:.55" if dim else "", attrs=DIM if dim else "")
    # the new row: drawn at its slot, starts as the add button
    nstates = [new1 + 1] + ([new2 + 1] if (li is not None and new2 != new1) else [])
    inner_row = _row(X, L, "nrow", 0, 0, rw, rh, nlab, nval, rank_states=nstates, style="position:absolute; inset:0; background:transparent")
    html += (f'<div class="newr" style="left:{rx:.0f}px; top:{y + new1 * pitch:.0f}px; width:{rw:.0f}px; height:{rh:.0f}px; border-radius:{L["r"] * 0.45:.0f}px">{inner_row}</div>')
    if P:
        html += _tabbar(L, 1)
    body = _surface(X, L, html) + _rip(1)
    if not P:
        sn, _h = _side_num(X, L, "scnt", f"列表里共几{unit_n}", str(n0))
        body += sn + _note_side(X, L, "snt", note)
    body += _ptr(L)
    s = _stage(X, cid, t, d, p, L, sv, body)
    for i in range(n0):
        _open(X, f"{s} .lr{i}", t + 0.02 + 0.03 * i)
    x0, y0 = _start(L)
    ptr = Ptr(X, s, t, x0, y0)
    pbx, pby = sx + bx + bsz / 2, sy + by_ + bsz / 2
    ptr.move(max(t + 0.15, tp - 0.85), tp - 0.06, pbx, pby)
    ptr.dip(tp)
    press(X, s, f"{s} .plus", tp, f"{s} .rip.r0", (pbx, pby))
    tg = tp + 0.12
    # rows at / below the rank make room (the first one moves first, the rest 40 ms after each other)
    k = 0
    for i in range(n0):
        if slot1[i] != slot0[i]:
            X.tw(f'tl.to("{s} .lr{i}", {{y:{(slot1[i] - slot0[i]) * pitch:.1f}, duration:{SO.dur:.3f}, ease:H9SP.soft}}, {tg + 0.04 * k:.3f});')
            _flip(X, f"{s} .lr{i}", 0, 1, tg + 0.15 + 0.04 * k)
            k += 1
    # the new row grows out of the button into its slot
    ny = y + new1 * pitch
    X.tw(f'tl.fromTo("{s} .newr", {{x:{bx - rx:.1f}, y:{by_ - ny:.1f}, width:{bsz:.1f}, height:{bsz:.1f}, borderRadius:{bsz / 2:.1f}, opacity:1}}, '
         f'{{x:0, y:0, width:{rw:.1f}, height:{rh:.1f}, borderRadius:{L["r"] * 0.45:.1f}, duration:{HV.dur:.3f}, ease:H9SP.heavy, immediateRender:false}}, {tg:.3f});')
    X.tw(f'tl.set("{s} .newr", {{opacity:0}}, {t:.3f});')
    X.tw(f'tl.fromTo("{s} .nrow", {{opacity:0, x:-10}}, {{opacity:1, x:0, duration:{SO.dur:.3f}, ease:H9SP.soft, immediateRender:true}}, {tg + HV.dur * 0.55:.3f});')
    X.sfx(land - 0.05, "pop", 0.45, at="hit")
    _roll(X, f"{s} .cnt .n", n0, n0 + 1, land - 0.1, 0.3, 0, False)
    if not P:
        _roll(X, f"{s} .scnt .n", n0, n0 + 1, land - 0.1, 0.3, 0, False)
        _in_if(X, note, f"{s} .snt", land + 0.2, dx=-40, dy=0)
    ptr.drift(tp + 0.3, (t_leave or t + d) - 0.2, 40, 60)
    if li is not None:
        X.tw(f'tl.to("{s} .lr{li}", {{x:{rw * 0.4:.1f}, opacity:0, duration:{EX.dur * 1.3:.3f}, ease:H9SP.exit}}, {t_leave:.3f});')
        X.sfx(t_leave, "whoosh_soft", 0.3)
        gc = t_leave + EX.dur
        k = 0
        for i in range(n0):
            if i != li and slot2[i] != slot1[i]:
                X.tw(f'tl.to("{s} .lr{i}", {{y:{(slot2[i] - slot0[i]) * pitch:.1f}, duration:{SO.dur:.3f}, ease:H9SP.soft}}, {gc + 0.04 * k:.3f});')
                _flip(X, f"{s} .lr{i}", sidx[i][0], sidx[i][1], gc + 0.12 + 0.04 * k)
                k += 1
        if new2 != new1:
            X.tw(f'tl.to("{s} .newr", {{y:{(new2 - new1) * pitch:.1f}, duration:{SO.dur:.3f}, ease:H9SP.soft}}, {gc + 0.04 * k:.3f});')
            _flip(X, f"{s} .newr", 0, 1, gc + 0.12 + 0.04 * k)
        _roll(X, f"{s} .cnt .n", n0 + 1, n_final, gc, 0.3, 0, False)
        if not P:
            _roll(X, f"{s} .scnt .n", n0 + 1, n_final, gc, 0.3, 0, False)
        ptr.drift(t_leave, t + d, 20, -30)
        _hold(X, s, gc + 0.5, t + d)
    else:
        _hold(X, s, land + 0.4, t + d)


# ================================================================================================ toggle_flow
def toggle_flow(X, cid, t, d, p):
    """开关连锁 Toggle Flow: a settings panel. The pointer flips 2–4 switches in turn (knob slides on snap, the track
    fills); each flip changes the consequence beside its switch, and the total at the bottom rolls to the new sum."""
    F = "toggle_flow"
    miss = []
    if not _has(p, "switches"):
        miss.append("`switches`（2–4 个开关 {label, add}，add 是打开时多出来的数）")
    if _need(F, t, p, miss):
        p = dict(p, switches=[{"label": "—", "add": 0}, {"label": "—", "add": 0}])
    sws = _items(F, p, "switches", 2, 4)
    for i, sw_ in enumerate(sws):
        sw_["add_v"] = _num(F, sw_, "add", None)
        if sw_["add_v"] is None:
            _fail(F, f"`switches` 第 {i + 1} 个缺 `add`（打开时加多少；省钱写负数）")
        sw_["on0"] = bool(sw_.get("on", False))
    flips = p.get("flips")
    if flips is None:
        flips = list(range(1, len(sws) + 1))
    if not isinstance(flips, list) or not flips:
        _fail(F, "`flips` 写成开关序号的列表（从 1 开始），例如 [1, 3, 2]")
    flips = [int(_num(F, {"f": f}, "f", 1, 1, len(sws))) - 1 for f in flips]
    if len(flips) > 6:
        _fail(F, "`flips` 最多 6 次")
    base = _num(F, p, "base", 0.0)
    pre = _str(p.get("prefix"))
    suf = _str(p.get("suffix"))
    tot_label = _str(p.get("total_label")) or "合计"
    title = _str(p.get("title"))
    note = _str(p.get("note"))
    dec = 0
    for sw_ in sws:
        s_ = str(sw_.get("add"))
        if "." in s_:
            dec = max(dec, len(s_.split(".")[1]))
    if "." in str(p.get("base", "")):
        dec = max(dec, len(str(p.get("base")).split(".")[1]))
    # states over time
    state = [sw_["on0"] for sw_ in sws]
    hist = [[st] for st in state]
    totals = [base + sum(sws[i]["add_v"] for i in range(len(sws)) if state[i])]
    for f in flips:
        state[f] = not state[f]
        hist[f].append(state[f])
        totals.append(base + sum(sws[i]["add_v"] for i in range(len(sws)) if state[i]))
    comma = max(abs(v) for v in totals) >= 10000

    def money(v, signed=False):
        sg = ""
        if signed:
            sg = "+" if v >= 0 else "−"
        elif v < 0:
            sg = "−"
        return f"{sg}{pre}{_fmtv(abs(v), dec, comma or abs(v) >= 1000)}{suf}"
    L, sv, pal = _begin(X, p)
    _css2(X)
    P = L["P"]
    sx, sy, sw = L["sx"], L["sy"], L["sw"]
    pad = L["pad"]
    mk, onm = _on_hex(X, p)
    muted = pal.get("muted", "#888")
    th, y = _title(X, L, title)
    n = len(sws)
    card_h = (L["key_px"] + 120) if P else 0
    bottom = L["tb"] - (card_h + 30 if P else 0)
    rh, gap = _rows_fit(L, y, n, h=150.0 if P else 110.0, bottom=bottom)
    rx, rw = _rowx(L)
    tw_, th_ = (140.0, 80.0) if P else (110.0, 62.0)
    kn = th_ - 12
    html = th
    for i, sw_ in enumerate(sws):
        cons = []
        for st in hist[i]:
            cons.append(money(sw_["add_v"], True) if st else money(0, False))
        cpx = L["row_px"]
        cw = max(_wid(c, cpx) for c in cons) + 16
        spans = ""
        for k, (st, c) in enumerate(zip(hist[i], cons)):
            col = "var(--mark-card)" if st else "color-mix(in srgb, var(--card-fg) 40%, transparent)"
            spans += f'<i class="rs cs{k}" style="opacity:{1 if k == 0 else 0}; color:{col}">{X.rich(c)}</i>'
        lpx, ll = _fit(sw_["label"], rw - 60 - cw - tw_ - 40, L["row_px"], L["row_min"], 1)
        on0 = hist[i][0]
        html += (f'<div class="u6r sw sw{i}" style="left:{rx:.0f}px; top:{y + i * (rh + gap):.0f}px; width:{rw:.0f}px; height:{rh:.0f}px; padding:0 30px; gap:20px">'
                 f'<span class="l6-root" style="font-size:{lpx:.0f}px">{X.rich(ll[0])}</span>'
                 f'<span class="cs u6n" style="width:{cw:.0f}px; font-size:{cpx:.0f}px">{spans}</span>'
                 f'<span class="trk" style="width:{tw_:.0f}px; height:{th_:.0f}px"><i class="tf" style="opacity:{1 if on0 else 0}"></i>'
                 f'<i class="kn" style="width:{kn:.0f}px; height:{kn:.0f}px; left:{6 + ((tw_ - kn - 12) if on0 else 0):.0f}px"></i></span></div>')
    longest = max((money(v) for v in totals), key=len)
    if P:
        cy = L["tb"] - card_h
        kpx, _ = _keyfit(longest, rw - 60, L["key_px"], L)
        lpx, ll = _fit(tot_label, rw - 60, 48, 44, 1)
        html += (f'<div class="u6r tot" style="left:{rx:.0f}px; top:{cy:.0f}px; width:{rw:.0f}px; height:{card_h:.0f}px; display:block; background:color-mix(in srgb, var(--mark-card) 14%, var(--card))">'
                 f'<div class="u6s" style="left:30px; top:22px; font-size:{lpx:.0f}px; color:var(--card-fg)">{X.rich(ll[0])}</div>'
                 f'<div class="u6n u6mk" style="position:absolute; right:30px; bottom:22px; font-size:{kpx:.0f}px">{_numspan(X, money(totals[0]), "n")}</div></div>')
        blw, blen = _below(X, F, L, p, L["tb"] + 30)
        html += blw
    else:
        blen = 0.0
    body = _surface(X, L, html) + _rip(1)
    if not P:
        sn, sh_ = _side_num(X, L, "stot", tot_label, money(totals[0]))
        body += sn + _note_side(X, L, "snt", note)
    body += _ptr(L)
    s = _stage(X, cid, t, d, p, L, sv, body)
    for i in range(n):
        _open(X, f"{s} .sw{i}", t + 0.02 + 0.04 * i)
    if P:
        _open(X, f"{s} .tot", t + 0.04 + 0.04 * n)
    _below_in(X, s, t + 0.3, blen)
    # flip times: each said flip (switch label) or spread
    m = len(flips)
    auto = [t + 0.9 + (d - 2.0) * (k + 0.5) / m for k in range(m)]
    times = []
    for k, f in enumerate(flips):
        first = flips.index(f) == k
        if first:
            times.append(_item_at(X, sws[f], t, d, sws[f]["label"], auto[k]))
        else:
            times.append(auto[k])
    times = _mono(times, t, d, 0.75, head=0.9, tail=1.0)
    x0, y0 = _start(L)
    ptr = Ptr(X, s, t, x0, y0)
    seen = [0] * n
    prev = t + 0.15
    for k, f in enumerate(flips):
        tp = times[k]
        tx = sx + rx + rw - 30 - tw_ / 2
        ty = sy + y + f * (rh + gap) + rh / 2
        ptr.move(max(prev, tp - 0.6), tp - 0.06, tx + tw_ * 0.15, ty + 6)
        ptr.dip(tp)
        press(X, s, f"{s} .sw{f} .trk", tp, f"{s} .rip.r0", (tx, ty))
        a = seen[f]
        on = hist[f][a + 1]
        seen[f] = a + 1
        X.tw(f'tl.to("{s} .sw{f} .kn", {{x:{((1 if on else 0) - (1 if hist[f][0] else 0)) * (tw_ - kn - 12):.0f}, duration:{SN.dur:.3f}, ease:H9SP.snap}}, {tp - 0.02:.3f});')
        X.tw(f'tl.to("{s} .sw{f} .tf", {{opacity:{1 if on else 0}, duration:0.16, ease:"power1.out"}}, {tp:.3f});')
        _flip(X, f"{s} .sw{f}", a, a + 1, tp + 0.08, "cs")
        a0, b0 = totals[k], totals[k + 1]
        for sel in ([f"{s} .tot .n"] if P else []) + ([f"{s} .stot .n"] if not P else []):
            _roll(X, sel, abs(a0), abs(b0), tp + 0.14, 0.55, dec, comma or max(abs(a0), abs(b0)) >= 1000)
        tsel = f"{s} .tot .u6n" if P else f"{s} .stot .u6n"
        X.tw(f'tl.fromTo("{tsel}", {{scale:1}}, {{keyframes:[{{scale:1.05, duration:0.1, ease:"power2.out"}}, {{scale:1, duration:{BO.dur:.3f}, ease:H9SP.bounce}}], transformOrigin:"100% 100%", immediateRender:false}}, {tp + 0.62:.3f});')
        X.sfx(tp + 0.14, "count", 0.25)
        prev = tp + 0.15
    if not P:
        _in_if(X, note, f"{s} .snt", times[-1] + 0.6, dx=-40, dy=0)
    ptr.drift(times[-1] + 0.25, t + d, 30, 70)
    _hold(X, s, times[-1] + 0.7, t + d)


# ================================================================================================ card_expand
def _pic(X, item, cls, style):
    img = _str(item.get("image"))
    if img:
        try:
            src = X.asset(img)
        except SystemExit:
            src = None
        if src:
            return f'<div class="pic {cls}" style="{style}"><img src="{src}"></div>'
    g = A.strip(item["label"])[:1] or "·"
    return f'<div class="pic {cls}" style="{style}"><b style="font-size:var(--gpx)">{_html.escape(g)}</b></div>'


def card_expand(X, cid, t, d, p):
    """卡片展开 Card Expand: a small card in a grid is pressed and opens into its full detail page in ONE take — the
    same surface grows to fill the screen while its picture, title and number travel to their new places (nothing
    cross-fades); the detail lines come up under the number; optionally it closes back into the grid."""
    F = "card_expand"
    miss = []
    if not _has(p, "cards"):
        miss.append("`cards`（2–6 张卡 {label, value, image?}）")
    if _need(F, t, p, miss):
        p = dict(p, cards=["—|—", "—|—"])
    cards = _items(F, p, "cards", 2, 6)
    pick = _idx(F, p, "pick", len(cards), 1)
    det = p.get("detail") if isinstance(p.get("detail"), dict) else {}
    dlines = _items(F, det, "lines", 0, 3, "detail.lines") if _has(det, "lines") else []
    back = bool(p.get("back", False))
    title = _str(p.get("title"))
    note = _str(det.get("note") or p.get("note"))
    L, sv, pal = _begin(X, p)
    _css2(X)
    P = L["P"]
    sx, sy, sw, shh = L["sx"], L["sy"], L["sw"], L["sh"]
    pad = L["pad"]
    th, y = _title(X, L, title)
    n = len(cards)
    cols = 2 if P else 3
    if n <= 2:
        cols = 2
    rows_ = (n + cols - 1) // cols
    g = 24.0 if P else 20.0
    cw = (sw - 2 * pad - g * (cols - 1)) / cols
    chh = min(400.0 if P else 330.0, (L["tb"] - y - g * (rows_ - 1)) / rows_)
    rr = L["r"] * 0.5
    tpx_s = L["row_px"]
    vpx_s = L["row_px"] + (8 if P else 6)
    pic_h = chh - (tpx_s * 1.25 + vpx_s * 1.1 + 52)
    html = th
    rects = []
    mcards = _more(F, p, "more") if P else []      # further real cards: the grid continues below the text zone
    for i, c in enumerate(cards + mcards):
        gx = pad + (i % cols) * (cw + g)
        gy = y + (i // cols) * (chh + g)
        rects.append((gx, gy))
        if i == pick:
            continue
        if gy > L["H"] - sy:
            break
        lp, ll = _fit(c["label"], cw - 40, tpx_s, L["row_min"], 1)
        vp, vl = _fit(c["value"] or " ", cw - 40, vpx_s, L["row_min"], 1, 1.0)
        dim = i >= n
        html += (f'<div class="gc gc{i}{" gm" if dim else ""}" {DIM if dim else ""} style="left:{gx:.0f}px; top:{gy:.0f}px; width:{cw:.0f}px; height:{chh:.0f}px; border-radius:{rr:.0f}px; --gpx:{pic_h * 0.55:.0f}px{"; opacity:.55" if dim else ""}">'
                 + _pic(X, c, "", f"left:0; top:0; width:{cw:.0f}px; height:{pic_h:.0f}px")
                 + f'<div class="u6t" style="position:absolute; left:20px; top:{pic_h + 16:.0f}px; font-size:{lp:.0f}px">{X.rich(ll[0])}</div>'
                 + (f'<div class="u6n u6mk" style="position:absolute; left:20px; top:{pic_h + 24 + lp * 1.25:.0f}px; font-size:{vp:.0f}px">{X.rich(vl[0])}</div>' if c["value"] else "")
                 + '</div>')
    # the picked card's pieces, drawn where the DETAIL puts them; their grid look is a start transform
    c = cards[pick]
    gx, gy = rects[pick]
    top0 = L["sb_h"]
    hero_h = 400.0 if P else 330.0
    dx0 = pad
    dtp, dtl = _fit(c["label"], sw - 2 * pad, L["title_px"], L["title_min"], 1, 1.12)
    dty = top0 + hero_h + (36 if P else 24)
    dvp, _dv = _keyfit(c["value"] or " ", sw - 2 * pad, L["key_px"], L)
    dvy = dty + dtp * 1.12 + (14 if P else 8)
    ly = dvy + dvp + (36 if P else 24)
    lh = (L["row_px"] * 1.9) if P else 64.0
    sp_t = tpx_s / dtp
    sp_v = vpx_s / dvp
    html += (f'<div class="xb" style="left:{gx:.0f}px; top:{gy:.0f}px; width:{cw:.0f}px; height:{chh:.0f}px; border-radius:{rr:.0f}px"></div>')
    html += _pic(X, c, "xp", f"left:{gx:.0f}px; top:{gy:.0f}px; width:{cw:.0f}px; height:{pic_h:.0f}px; z-index:5; border-radius:{rr:.0f}px {rr:.0f}px 0 0; --gpx:{pic_h * 0.55:.0f}px")
    html += (f'<div class="xt u6h" style="left:{dx0:.0f}px; top:{dty:.0f}px; font-size:{dtp:.0f}px; transform-origin:0 0; z-index:5">{X.rich(dtl[0])}</div>')
    if c["value"]:
        html += (f'<div class="xv u6n u6mk" style="left:{dx0:.0f}px; top:{dvy:.0f}px; position:absolute; font-size:{dvp:.0f}px; transform-origin:0 0; z-index:5">{_numspan(X, c["value"], "n")}</div>')
    for k, ln in enumerate(dlines):
        if ly + (k + 1) * lh > L["tb"] + 10:
            break
        html += _row(X, L, f"xl xl{k}", pad, ly + k * lh, sw - 2 * pad, lh - 12, ln["label"], ln["value"], style="z-index:5; opacity:0")
    dmore = _more(F, det, "more") if P else []
    if P:
        if dmore:
            html += (f'<div class="xg u6a" style="left:0; top:0; width:100%; height:100%; z-index:5; opacity:0">'
                     + _dim_rows(X, L, "xm", dmore, pad, max(L["tb"] + 20, ly + len(dlines) * lh), sw - 2 * pad, lh - 12, 12, style="")
                     + '</div>')
    bk = 84.0 if P else 64.0
    html += f'<div class="plus xbk" style="left:{pad - 8:.0f}px; top:{top0 + 22:.0f}px; width:{bk:.0f}px; height:{bk:.0f}px; z-index:6; opacity:0; background:rgba(0,0,0,.45); color:#fff">{BACK}</div>'
    body = _surface(X, L, html) + _rip(2)
    if not P:
        body += _note_side(X, L, "snt", note, y=L["side"]["y"] + 120, px=52)
    elif note and ly + len(dlines) * lh + 70 < L["tb"]:
        pass
    body += _ptr(L)
    s = _stage(X, cid, t, d, p, L, sv, body)
    # start transforms (grid look) for the travelling title and number
    X.tw(f'tl.set("{s} .xt", {{x:{gx + 20 - dx0:.1f}, y:{gy + pic_h + 16 - dty:.1f}, scale:{sp_t:.4f}}}, {t:.3f});')
    if c["value"]:
        X.tw(f'tl.set("{s} .xv", {{x:{gx + 20 - dx0:.1f}, y:{gy + pic_h + 24 + tpx_s * 1.25 - dvy:.1f}, scale:{sp_v:.4f}}}, {t:.3f});')
    for i in range(n):
        if i == pick:
            pass
        else:
            _open(X, f"{s} .gc{i}", t + 0.02 + 0.03 * i)
    tp = _when(X, p, "at", t, d, c["label"], t + d * 0.28)
    tp = min(max(tp, t + 1.0), t + d - (3.2 if back else 2.2)) if d > 4 else t + d * 0.3
    x0, y0 = _start(L)
    ptr = Ptr(X, s, t, x0, y0)
    cx_, cy_ = sx + gx + cw * 0.6, sy + gy + chh * 0.45
    ptr.move(max(t + 0.15, tp - 0.9), tp - 0.06, cx_, cy_)
    ptr.dip(tp)
    press(X, s, f"{s} .xb, {s} .xp, {s} .xt, {s} .xv", tp, f"{s} .rip.r0", (cx_, cy_))
    te = tp + 0.2
    D = HV.dur * 1.15
    full_h = shh - top0
    X.tw(f'tl.to("{s} .xb", {{x:{-round(gx)}, y:{round(top0) - round(gy)}, width:{sw:.0f}, height:{full_h:.0f}, borderRadius:0, duration:{D:.3f}, ease:H9SP.heavy}}, {te:.3f});')
    X.tw(f'tl.to("{s} .xp", {{x:{-round(gx)}, y:{round(top0) - round(gy)}, width:{sw:.0f}, height:{hero_h:.0f}, borderRadius:0, "--gpx":"{hero_h * 0.6:.0f}px", duration:{D:.3f}, ease:H9SP.heavy}}, {te:.3f});')
    X.tw(f'tl.to("{s} .xt", {{x:0, y:0, scale:1, duration:{D:.3f}, ease:H9SP.heavy}}, {te:.3f});')
    if c["value"]:
        X.tw(f'tl.to("{s} .xv", {{x:0, y:0, scale:1, duration:{D:.3f}, ease:H9SP.heavy}}, {te + 0.04:.3f});')
    for i in range(n):
        if i != pick:
            gxx, gyy = rects[i]
            dist = math.hypot(gxx - gx, gyy - gy)
            _out(X, f"{s} .gc{i}", te + 0.02 + dist / 4000.0, scale=0.96)
    if mcards:
        _out(X, f"{s} .gm", te + 0.1, scale=0.96)
    X.sfx(te, "whoosh_soft", 0.3)
    land = te + D
    nl = len([1 for k in range(len(dlines)) if ly + (k + 1) * lh <= L["tb"] + 10])
    for k in range(nl):
        _in(X, f"{s} .xl{k}", land - 0.15 + 0.08 * k, dy=16)
    _in(X, f"{s} .xbk", land, dx=-16, dy=0)
    if dmore:
        X.tw(f'tl.fromTo("{s} .xg", {{opacity:0, y:20}}, {{opacity:0.55, y:0, duration:{SO.dur:.3f}, ease:H9SP.soft, immediateRender:true}}, {land + 0.1:.3f});')
    if not P:
        _in_if(X, note, f"{s} .snt", land + 0.2, dx=-40, dy=0)
    tback = t + d - 1.5
    if back and tback > land + 1.0:
        bx_, by_ = sx + pad - 8 + bk / 2, sy + top0 + 22 + bk / 2
        ptr.move(land + 0.1, tback - 0.06, bx_, by_)
        ptr.dip(tback)
        press(X, s, f"{s} .xbk", tback, f"{s} .rip.r1", (bx_, by_))
        tr_ = tback + 0.12
        Dr = HV.dur
        for k in range(nl):
            _out(X, f"{s} .xl{k}", tr_)
        if dmore:
            _out(X, f"{s} .xg", tr_)
        _out(X, f"{s} .xbk", tr_)
        X.tw(f'tl.to("{s} .xb", {{x:0, y:0, width:{cw:.0f}, height:{chh:.0f}, borderRadius:{rr:.0f}, duration:{Dr:.3f}, ease:H9SP.heavy}}, {tr_ + 0.08:.3f});')
        X.tw(f'tl.to("{s} .xp", {{x:0, y:0, width:{cw:.0f}, height:{pic_h:.0f}, borderRadius:"{rr:.0f}px {rr:.0f}px 0px 0px", "--gpx":"{pic_h * 0.55:.0f}px", duration:{Dr:.3f}, ease:H9SP.heavy}}, {tr_ + 0.08:.3f});')
        X.tw(f'tl.to("{s} .xt", {{x:{gx + 20 - dx0:.1f}, y:{gy + pic_h + 16 - dty:.1f}, scale:{sp_t:.4f}, duration:{Dr:.3f}, ease:H9SP.heavy}}, {tr_ + 0.08:.3f});')
        if c["value"]:
            X.tw(f'tl.to("{s} .xv", {{x:{gx + 20 - dx0:.1f}, y:{gy + pic_h + 24 + tpx_s * 1.25 - dvy:.1f}, scale:{sp_v:.4f}, duration:{Dr:.3f}, ease:H9SP.heavy}}, {tr_ + 0.08:.3f});')
        for i in range(n):
            if i != pick:
                X.tw(f'tl.to("{s} .gc{i}", {{opacity:1, scale:1, duration:{SO.dur:.3f}, ease:H9SP.soft}}, {tr_ + 0.25:.3f});')
        if mcards:
            X.tw(f'tl.to("{s} .gm", {{opacity:0.55, scale:1, duration:{SO.dur:.3f}, ease:H9SP.soft}}, {tr_ + 0.3:.3f});')
        ptr.drift(tback + 0.2, t + d, 40, 80)
        _hold(X, s, tr_ + Dr, t + d)
    else:
        ptr.move(land, min(t + d, land + 0.9), x0 - 40, y0 - 120)
        _hold(X, s, land + 0.3, t + d)


# ================================================================================================ swipe_deck
def swipe_deck(X, cid, t, d, p):
    """左右滑卡 Swipe Deck: a stack of cards; the pointer drags each one left or right (it tilts with the drag, the
    side's stamp shows, then it flies off on the accelerating exit); the two tallies count every card; the deck's
    place ends on the real split."""
    F = "swipe_deck"
    miss = []
    if not _has(p, "cards"):
        miss.append("`cards`（3–10 张卡 {text, side: left / right}）")
    if _need(F, t, p, miss):
        p = dict(p, cards=[{"text": "—", "side": "left"}, {"text": "—", "side": "right"}, {"text": "—", "side": "left"}])
    raw = p.get("cards")
    if not isinstance(raw, list) or not (3 <= len(raw) <= 10):
        _fail(F, "`cards` 写 3–10 张卡")
    cards = []
    for i, c in enumerate(raw):
        if not isinstance(c, dict):
            _fail(F, f"`cards` 第 {i + 1} 张写成 {{text, side}}")
        txt = _str(c.get("text") or c.get("label"))
        side = _str(c.get("side")).lower()
        if side in ("l", "左"):
            side = "left"
        if side in ("r", "右"):
            side = "right"
        if not txt or side not in ("left", "right"):
            _fail(F, f"`cards` 第 {i + 1} 张缺 `text` 或 `side`（left / right）")
        cards.append({"text": txt, "side": side, "sub": _str(c.get("sub")), "at": c.get("at")})
    ll_ = _str(p.get("left_label")) or "左"
    rl_ = _str(p.get("right_label")) or "右"
    result = _str(p.get("result"))
    title = _str(p.get("title"))
    nl = sum(1 for c in cards if c["side"] == "left")
    nr = len(cards) - nl
    L, sv, pal = _begin(X, p)
    _css2(X)
    P = L["P"]
    sx, sy, sw = L["sx"], L["sy"], L["sw"]
    pad = L["pad"]
    th, y = _title(X, L, title)
    # tallies
    tl_px = L["row_px"]
    tn_px = 120 if P else 84
    tw2 = (sw - 2 * pad - 24) / 2
    tal_h = tl_px * 1.3 + tn_px + 40
    html = th
    for k, (lab, cls) in enumerate(((ll_, "tl"), (rl_, "tr"))):
        lp, lls = _fit(lab, tw2 - 40, tl_px, L["row_min"], 1)
        col = "var(--card-fg)" if k == 0 else "var(--mark-card)"
        html += (f'<div class="u6r {cls}" style="left:{pad + k * (tw2 + 24):.0f}px; top:{y:.0f}px; width:{tw2:.0f}px; height:{tal_h:.0f}px; display:block">'
                 f'<div class="u6s" style="left:24px; top:18px; font-size:{lp:.0f}px; color:{col}">{X.rich(lls[0])}</div>'
                 f'<div class="u6n tn" style="position:absolute; right:24px; bottom:16px; font-size:{tn_px}px; color:{col}"><span class="n">0</span></div></div>')
    dy0 = y + tal_h + (40 if P else 28)
    dw = sw - 2 * pad - (80 if P else 160)
    dh = min(640.0 if P else 520.0, L["tb"] - dy0 - (60 if P else 40))
    dx = (sw - dw) / 2
    n = len(cards)
    for i in reversed(range(n)):
        c = cards[i]
        tpx, tls = _fit(c["text"], dw - 100, 80 if P else 64, 48 if P else 40, 3, 1.18)
        sub = ""
        if c["sub"]:
            sp, sl = _fit(c["sub"], dw - 100, 46 if P else 36, 44 if P else 34, 1)
            sub = f'<div class="u6t" style="font-size:{sp:.0f}px; margin-top:24px; color:color-mix(in srgb, var(--card-fg) 60%, transparent)">{X.rich(sl[0])}</div>'
        k = min(i, 2)
        stamp_l = f'<div class="stamp sl" style="left:28px; font-size:{tl_px:.0f}px; color:var(--card-fg); transform:rotate(-10deg)">{X.rich(ll_)}</div>'
        stamp_r = f'<div class="stamp sr" style="right:28px; font-size:{tl_px:.0f}px; color:var(--mark-card); transform:rotate(10deg)">{X.rich(rl_)}</div>'
        html += (f'<div class="dk dk{i}" style="left:{dx:.0f}px; top:{dy0:.0f}px; width:{dw:.0f}px; height:{dh:.0f}px; border-radius:{L["r"] * 0.6:.0f}px; padding:0 50px; '
                 f'opacity:{1 if i < 3 else 0}; transform-origin:50% 100%">'
                 f'{stamp_l}{stamp_r}<div class="u6h" style="position:relative; font-size:{tpx:.0f}px; line-height:1.18">{_lines(X, tls)}</div>{sub}</div>')
    split = result or f"{nl} : {nr}"
    spx, _ = _keyfit(split, dw, L["key_px"] + 20, L)
    html += (f'<div class="spl u6n" style="position:absolute; left:{dx:.0f}px; width:{dw:.0f}px; top:{dy0 + dh / 2 - spx * 0.55:.0f}px; text-align:center; font-size:{spx:.0f}px; opacity:0">'
             + (X.rich(split) if result else f'<span>{nl}</span><span style="color:color-mix(in srgb, var(--card-fg) 40%, transparent)"> : </span><span class="u6mk">{nr}</span>') + '</div>')
    if P:
        # under the deck the swiped cards pile up by name, one column per side (the same cards, read loosely)
        ph = 78.0
        seen_l = seen_r = 0
        for i, c in enumerate(cards):
            if c["side"] == "left":
                k_, col = seen_l, 0
                seen_l += 1
            else:
                k_, col = seen_r, 1
                seen_r += 1
            py0 = max(L["tb"] + 24, 1470 - sy) + k_ * ph      # under the spoken line, not behind it
            if py0 > L["H"] - sy:
                continue
            pp, pl = _fit(c["text"], tw2 - 40, 46, 44, 1)
            colr = "var(--card-fg)" if col == 0 else "var(--mark-card)"
            html += (f'<div class="pl pl{i} u6r" {DIM} style="left:{pad + col * (tw2 + 24):.0f}px; top:{py0:.0f}px; width:{tw2:.0f}px; height:{ph - 12:.0f}px; padding:0 24px; opacity:0">'
                     f'<span class="l6-root" style="font-size:{pp:.0f}px; color:{colr}">{X.rich(pl[0])}</span></div>')
    body = _surface(X, L, html) + _ptr(L)
    s = _stage(X, cid, t, d, p, L, sv, body)
    _open(X, f"{s} .tl", t + 0.02)
    _open(X, f"{s} .tr", t + 0.05)
    for i in range(n):
        k = min(i, 2)
        X.tw(f'tl.fromTo("{s} .dk{i}", {{y:{k * 30 + 12}, scale:{1 - 0.05 * k:.2f}}}, {{y:{k * 30}, scale:{1 - 0.05 * k:.2f}, duration:{SO.dur:.3f}, ease:H9SP.soft, immediateRender:true}}, {t + 0.04 + 0.04 * k:.3f});')
    a = t + 0.55
    b = t + d - 1.5
    slot = (b - a) / n
    x0, y0 = _start(L)
    ptr = Ptr(X, s, t, x0, y0)
    cxs, cys = sx + dx + dw * 0.5, sy + dy0 + dh * 0.55
    cl = cr = 0
    for i, c in enumerate(cards):
        ts = a + slot * i
        tg = _item_at(X, c, t, d, c["text"], ts)
        ts = min(max(tg, ts - slot * 0.3), ts + slot * 0.3)
        drag = min(0.42, slot * 0.5)
        reach = min(0.3, slot * 0.3)
        sgn = -1 if c["side"] == "left" else 1
        ptr.move(ts - reach, ts, cxs + sgn * 30, cys)
        ptr.dip(ts + drag + 0.02, hold=0.0)
        dd = sgn * (dw * 0.38)
        X.tw(f'tl.to("{s} .dk{i}", {{x:{dd:.1f}, rotation:{sgn * 9}, duration:{drag:.3f}, ease:"power2.out"}}, {ts:.3f});')
        X.tw(f'tl.to("{s} .dk{i} .{"sl" if sgn < 0 else "sr"}", {{opacity:1, duration:{drag * 0.8:.3f}}}, {ts:.3f});')
        ptr.move(ts, ts + drag, cxs + sgn * 30 + dd, cys + 18, "power2.out", "power2.out")
        rel = ts + drag
        X.tw(f'tl.to("{s} .dk{i}", {{x:{sgn * (sw + 300):.1f}, rotation:{sgn * 26}, duration:{EX.dur * 1.4:.3f}, ease:H9SP.exit}}, {rel:.3f});')
        X.tw(f'tl.set("{s} .dk{i}", {{opacity:0}}, {rel + EX.dur * 1.4 + 0.02:.3f});')      # gone, not parked beside the picture
        X.sfx(rel, "whoosh_soft", 0.25)
        for j in range(i + 1, min(n, i + 4)):
            k = min(j - i - 1, 2)
            X.tw(f'tl.to("{s} .dk{j}", {{y:{k * 30}, scale:{1 - 0.05 * k:.2f}, opacity:1, duration:{SO.dur:.3f}, ease:H9SP.soft}}, {rel + 0.04 * (j - i):.3f});')
        tal = "tl" if sgn < 0 else "tr"
        if sgn < 0:
            cl += 1
            v0, v1 = cl - 1, cl
        else:
            cr += 1
            v0, v1 = cr - 1, cr
        _roll(X, f"{s} .{tal} .n", v0, v1, rel + 0.1, 0.12, 0, False)
        if P:
            X.tw(f'tl.fromTo("{s} .pl{i}", {{opacity:0, x:{-sgn * 60}}}, {{opacity:0.55, x:0, duration:{SO.dur:.3f}, ease:H9SP.soft, immediateRender:false}}, {rel + 0.12:.3f});')
        X.tw(f'tl.fromTo("{s} .{tal} .tn", {{scale:1}}, {{keyframes:[{{scale:1.18, duration:0.08, ease:"power2.out"}}, {{scale:1, duration:{BO.dur:.3f}, ease:H9SP.bounce}}], transformOrigin:"100% 100%", immediateRender:false}}, {rel + 0.1:.3f});')
        X.sfx(rel + 0.1, "tick", 0.3, at="hit")
        ptr.x = cxs + sgn * 30 + dd
    tend = a + slot * n + 0.1
    _in(X, f"{s} .spl", tend, dy=24, scale=0.92, feel=BO)
    X.sfx(tend + 0.05, "pop", 0.45, at="hit")
    ptr.move(tend, min(t + d, tend + 0.8), x0, y0 - 80)
    _hold(X, s, tend + 0.4, t + d)


# ================================================================================================ type_search
def type_search(X, cid, t, d, p):
    """边打边筛 Type Search: the pointer taps the search field, the query is typed glyph by glyph and the result list
    filters LIVE — rows that stop matching leave, the rest close up, the count follows — down to the one row, which
    is then pressed."""
    F = "type_search"
    query = _str(p.get("query"))
    miss = []
    if not query:
        miss.append("`query`（打进搜索框的字）")
    if not _has(p, "items"):
        miss.append("`items`（4–10 条结果）")
    if _need(F, t, p, miss):
        query = query or "—"
        p = dict(p, items=["—", "—", "—", "—"])
    items = _items(F, p, "items", 3, 10)
    ph = _str(p.get("placeholder")) or "搜索"
    unit_n = _str(p.get("count_unit")) or "条结果"
    title = _str(p.get("title"))
    note = _str(p.get("note"))
    q = query.lower()
    vis = []
    for k in range(len(query) + 1):
        pre = q[:k].strip()
        cur = [i for i, it in enumerate(items) if pre in (it["label"] + " " + it["value"]).lower()]
        vis.append(cur)
    final = vis[-1]
    if not final:
        _fail(F, f"`items` 里没有一条包含「{query}」：搜不到结果，换一个 query")
    pick = _idx(F, p, "pick", len(items), final[0] + 1)
    if pick not in final:
        _fail(F, f"`pick` 指的第 {pick + 1} 条不包含「{query}」")
    L, sv, pal = _begin(X, p)
    _css2(X)
    P = L["P"]
    sx, sy, sw = L["sx"], L["sy"], L["sw"]
    pad = L["pad"]
    mk, onm = _on_hex(X, p)
    th, y = _title(X, L, title)
    fh = 140.0 if P else 100.0
    fpx = 60 if P else 44
    fw = sw - 2 * pad
    qpx, _ = _fit(query + "  ", fw - fh - 60, fpx, L["row_min"], 1)
    html = th
    html += (f'<div class="fld" style="left:{pad:.0f}px; top:{y:.0f}px; width:{fw:.0f}px; height:{fh:.0f}px; padding:0 30px; gap:22px">'
             f'<span class="ico" style="flex:none; width:{fh * 0.42:.0f}px; height:{fh * 0.42:.0f}px; color:color-mix(in srgb, var(--card-fg) 55%, transparent)">{LENS}</span>'
             f'<span class="u6t qq" style="font-size:{qpx:.0f}px; position:relative"><span class="ph" style="position:absolute; left:0; top:0; color:color-mix(in srgb, var(--card-fg) 35%, transparent)">{X.rich(ph)}</span>'
             f'{_typed(X, query)}<span class="caret" style="opacity:0"></span></span><i class="ring"></i></div>')
    cy = y + fh + (24 if P else 16)
    cpx = L["sub_px"]
    html += f'<div class="cnt u6s" style="left:{pad + 6:.0f}px; top:{cy:.0f}px; font-size:{cpx:.0f}px"><span class="u6n u6mk n" style="font-size:{cpx * 1.2:.0f}px">{len(items)}</span> {X.rich(unit_n)}</div>'
    ly = cy + cpx * 1.5 + (20 if P else 12)
    lcb = L["tb"]
    n = len(items)
    rh, gap = _rows_fit(L, ly, min(n, 6 if P else 6), h=112.0 if P else 82.0, bottom=lcb)
    pitch = rh + gap
    lc_h = lcb - ly
    html += f'<div class="lc" style="left:{pad:.0f}px; top:{ly:.0f}px; width:{fw:.0f}px; height:{lc_h:.0f}px">'
    for i, it in enumerate(items):
        html += _with_hl(_row(X, L, f"sr sr{i}", 0, i * pitch, fw, rh, it["label"], it["value"]))
    html += "</div>"
    if P:
        html += _keyboard(X, L, lcb + 16, L["H"] - sy - 30, query)
    body = _surface(X, L, html) + _rip(2)
    if not P:
        sn, _h = _side_num(X, L, "scnt", "结果", str(len(items)))
        body += sn + _note_side(X, L, "snt", note)
    body += _ptr(L)
    s = _stage(X, cid, t, d, p, L, sv, body)
    _open(X, f"{s} .fld", t + 0.02)
    for i in range(n):          # the rows a viewer can see come in one by one; the ones below the fold are simply there
        if i < 6:
            _open(X, f"{s} .sr{i}", t + 0.04 + 0.03 * i)
    x0, y0 = _start(L)
    ptr = Ptr(X, s, t, x0, y0)
    tf = t + min(0.9, d * 0.14)
    fx_, fy_ = sx + pad + fw * 0.55, sy + y + fh * 0.55
    ptr.move(t + 0.12, tf - 0.06, fx_, fy_)
    ptr.dip(tf)
    press(X, s, f"{s} .fld", tf, f"{s} .rip.r0", (fx_, fy_))
    X.tw(f'tl.to("{s} .fld .ring", {{opacity:1, duration:0.18}}, {tf + 0.05:.3f});')
    X.tw(f'tl.set("{s} .caret", {{opacity:1}}, {tf + 0.1:.3f});')
    ptr.move(tf + 0.15, tf + 0.7, fx_ + 160, fy_ + 260)
    nq = len(query)
    budget = max(0.6, min(nq / 4.5, d * 0.32))
    cps = nq / budget
    ta = tf + 0.35
    X.tw(f'tl.set("{s} .ph", {{opacity:0}}, {ta:.3f});')
    times = _type(X, f"{s} .qq", ta, nq, cps)
    if P:          # the keyboard presses the same keys on the same frames (CJK: the candidate shows, space confirms)
        for k, ch in enumerate(query):
            if not ch.strip():
                continue
            if not (ch.isascii() and ch.lower() in "".join(KEYROWS)):
                X.tw(f'tl.fromTo("{s} .cand .cd{k}", {{opacity:0}}, {{keyframes:[{{opacity:1, duration:0.05}}, {{opacity:1, duration:{max(0.05, 0.8 / cps):.3f}}}, {{opacity:0, duration:0.08}}], immediateRender:false}}, {times[k] - 0.2:.3f});')
            _key_press(X, s, ch, times[k])
    X.sfx(ta, "type", 0.3)
    cur = list(range(n))
    count = n
    for k in range(1, nq + 1):
        nxt = vis[k]
        if nxt == cur:
            continue
        tk = times[k - 1] + 0.04
        for i in cur:
            if i not in nxt:
                _out(X, f"{s} .sr{i}", tk, scale=0.97)
        for j, i in enumerate(nxt):
            old = cur.index(i)
            if old != j:
                X.tw(f'tl.to("{s} .sr{i}", {{y:{(j - i) * pitch:.1f}, duration:{SO.dur:.3f}, ease:H9SP.soft}}, {tk + 0.06:.3f});')
        _roll(X, f"{s} .cnt .n", count, len(nxt), tk, 0.22, 0, False)
        if not P:
            _roll(X, f"{s} .scnt .n", count, len(nxt), tk, 0.22, 0, False)
        count = len(nxt)
        cur = nxt
    tend = times[-1] + 0.4
    tp = _when(X, p, "at", t, d, items[pick]["label"], tend + 0.5)
    tp = min(max(tp, tend + 0.45), t + d - 0.8)
    j = cur.index(pick)
    rx_, ry_ = sx + pad + fw * 0.6, sy + ly + j * pitch + rh * 0.55
    ptr.move(tend - 0.2, tp - 0.06, rx_, ry_)
    ptr.dip(tp)
    press(X, s, f"{s} .sr{pick}", tp, f"{s} .rip.r1", (rx_, ry_))
    X.tw(f'tl.set("{s} .sr{pick} .u6hl", {{transformOrigin:"60% 50%"}}, {t:.3f});')
    X.tw(f'tl.fromTo("{s} .sr{pick} .u6hl", {{scaleX:0, opacity:1}}, {{scaleX:1, opacity:1, duration:{SO.dur:.3f}, ease:H9SP.soft, immediateRender:true}}, {tp + 0.02:.3f});')
    vsel = f", {s} .sr{pick} .v6-root" if items[pick]["value"] else ""
    X.tw(f'tl.to("{s} .sr{pick} .l6-root{vsel}", {{color:"{onm}", duration:0.2}}, {tp + 0.06:.3f});')
    if not P:
        _in_if(X, note, f"{s} .snt", tp + 0.3, dx=-40, dy=0)
    ptr.drift(tp + 0.3, t + d, 40, 50)
    _hold(X, s, tp + 0.5, t + d)


# ================================================================================================ drag_reorder
def drag_reorder(X, cid, t, d, p):
    """拖动排序 Drag Reorder: the pointer holds a row until it lifts (scale up on bounce, deep shadow), drags it to its
    new rank while the rows in between step aside as it passes, drops it (snap) and every rank number re-counts."""
    F = "drag_reorder"
    miss = []
    if not _has(p, "items"):
        miss.append("`items`（3–7 行）")
    if _need(F, t, p, miss):
        p = dict(p, items=["—", "—", "—"])
    items = _items(F, p, "items", 3, 7)
    n = len(items)
    fr = _idx(F, p, "from", n, n)
    to = _idx(F, p, "to", n, 1)
    if fr == to:
        _fail(F, "`from` 和 `to` 一样，没有可拖的")
    title = _str(p.get("title"))
    note = _str(p.get("note"))
    order = list(range(n))
    order.remove(fr)
    order.insert(to, fr)
    newslot = [order.index(i) for i in range(n)]
    L, sv, pal = _begin(X, p)
    _css2(X)
    P = L["P"]
    sx, sy, sw = L["sx"], L["sy"], L["sw"]
    pad = L["pad"]
    th, y = _title(X, L, title)
    rh, gap = _rows_fit(L, y, n)
    pitch = rh + gap
    rx, rw = _rowx(L)
    html = th
    for i, it in enumerate(items):
        st = [i + 1, newslot[i] + 1] if newslot[i] != i else [i + 1]
        z = "z-index:5;" if i == fr else ""
        html += _row(X, L, f"dr dr{i}", rx, y + i * pitch, rw, rh, it["label"], it["value"], rank_states=st, style=z)
    if P:
        html += _dim_rows(X, L, "dm", _more(F, p, "more"), rx, y + n * pitch, rw, rh, gap, rank0=n + 1) + _tabbar(L, 0)
    body = _surface(X, L, html) + _rip(1)
    if not P:
        body += _note_side(X, L, "snt", note, y=L["side"]["y"] + 200, px=52)
    body += _ptr(L)
    s = _stage(X, cid, t, d, p, L, sv, body)
    for i in range(n):
        _open(X, f"{s} .dr{i}", t + 0.02 + 0.03 * i)
    tp = _when(X, p, "at", t, d, items[fr]["label"], t + d * 0.25)
    tp = min(max(tp, t + 0.9), t + d - 3.0) if d > 4.2 else t + d * 0.2
    x0, y0 = _start(L)
    ptr = Ptr(X, s, t, x0, y0)
    gx_ = sx + rx + rw * 0.82
    gy_ = sy + y + fr * pitch + rh * 0.5
    ptr.move(max(t + 0.15, tp - 0.85), tp - 0.06, gx_, gy_)
    X.tw(f'tl.to("{s} .ptr", {{scale:0.82, duration:0.09, ease:"power2.in"}}, {tp - 0.09:.3f});')
    press(X, s, f"{s} .dr{fr}", tp, f"{s} .rip.r0", (gx_, gy_), hold=0.25)
    lift = tp + 0.32
    X.tw(f'tl.to("{s} .dr{fr}", {{scale:1.04, boxShadow:"0 30px 70px rgba(0,0,0,.45)", duration:{BO.dur:.3f}, ease:H9SP.bounce}}, {lift:.3f});')
    X.sfx(lift, "pop", 0.3, at="hit")
    dist = abs(to - fr)
    dd = min(0.35 + 0.22 * dist, d * 0.3)
    a = lift + 0.25
    dyv = (to - fr) * pitch
    X.tw(f'tl.to("{s} .dr{fr}", {{y:{dyv:.1f}, duration:{dd:.3f}, ease:"power2.inOut"}}, {a:.3f});')
    X.tw(f'tl.to("{s} .ptr", {{y:{gy_ + dyv:.1f}, duration:{dd:.3f}, ease:"power2.inOut"}}, {a:.3f});')
    ptr.y = gy_ + dyv
    # rows in between step aside when the dragged row's middle passes theirs
    sgn = 1 if to > fr else -1
    for i in range(n):
        if i == fr:
            continue
        if newslot[i] != i:
            frac = abs(i - fr) / max(1, dist)
            u = 0.5 - 0.5 * math.cos(math.pi * min(1.0, max(0.0, frac - 0.35 / max(1, dist))))
            tt = a + dd * max(0.05, min(0.9, u))
            X.tw(f'tl.to("{s} .dr{i}", {{y:{-sgn * pitch:.1f}, duration:{SO.dur:.3f}, ease:H9SP.soft}}, {tt:.3f});')
    drop = a + dd + 0.05
    X.tw(f'tl.to("{s} .dr{fr}", {{scale:1, boxShadow:"0 0px 0px rgba(0,0,0,0)", duration:{SN.dur:.3f}, ease:H9SP.snap}}, {drop:.3f});')
    X.tw(f'tl.to("{s} .ptr", {{scale:1, duration:{SO.dur:.3f}, ease:H9SP.soft}}, {drop:.3f});')
    X.sfx(drop, "click", 0.4, at="hit")
    k = 0
    for slot in range(n):
        i = order[slot]
        if newslot[i] != i:
            _flip(X, f"{s} .dr{i}", 0, 1, drop + 0.1 + 0.06 * k)
            k += 1
    X.sfx(drop + 0.1, "tick", 0.25)
    if not P:
        _in_if(X, note, f"{s} .snt", drop + 0.3, dx=-40, dy=0)
    ptr.drift(drop + 0.2, t + d, 60, 40)
    _hold(X, s, drop + 0.6, t + d)


# ================================================================================================ notif_stack
def notif_stack(X, cid, t, d, p):
    """通知堆叠 Notif Stack: a lock screen. Notifications drop in from the top edge one by one (each on its cue word),
    the newest takes the top slot and pushes the others down; past three, the oldest tuck in behind as a compressed
    stack; the badge count climbs to the real number with a small bounce at every arrival."""
    F = "notif_stack"
    badge = p.get("badge") if isinstance(p.get("badge"), dict) else {}
    miss = []
    if not _has(p, "items"):
        miss.append("`items`（2–8 条通知 {app, text}）")
    if _need(F, t, p, miss):
        p = dict(p, items=[{"text": "—"}, {"text": "—"}])
    raw = p.get("items")
    if not isinstance(raw, list) or not (2 <= len(raw) <= 8):
        _fail(F, "`items` 写 2–8 条通知")
    items = []
    for i, it in enumerate(raw):
        if isinstance(it, str):
            it = {"text": it}
        txt = _str(it.get("text") or it.get("label"))
        if not txt:
            _fail(F, f"`items` 第 {i + 1} 条缺 `text`")
        items.append({"app": _str(it.get("app")), "text": txt, "at": it.get("at")})
    n = len(items)
    bval = _num(F, badge, "value", float(n), 0)
    blab = _str(badge.get("label")) or "条通知"
    bdec = 0
    title = _str(p.get("title"))
    L, sv, pal = _begin(X, p)
    _css2(X)
    P = L["P"]
    if not P:       # 16:9: a phone standing in the window's place, the badge number in the side column
        L = dict(L, sx=420.0, sy=50.0, sw=600.0, sh=1000.0, pad=36.0, side={"x": 1120.0, "y": 170.0, "w": 700.0, "h": 760.0})
    sx, sy, sw = L["sx"], L["sy"], L["sw"]
    pad = L["pad"]
    html = ""
    lk = 64.0 if P else 48.0
    html += f'<div class="u6a" style="left:{sw / 2 - lk / 2:.0f}px; top:{L["sb_h"] + 14:.0f}px; width:{lk:.0f}px; height:{lk:.0f}px; color:color-mix(in srgb, var(--card-fg) 70%, transparent); stroke:currentColor; fill:none; stroke-width:2"><span style="display:block; width:100%; height:100%">{LOCK}</span></div>'
    y = L["sb_h"] + lk + 30
    if P:
        kpx = L["key_px"]
        lpx, lls = _fit(blab, sw - 2 * pad - kpx * 1.6, 52, 44, 2, 1.2)
        html += (f'<div class="badge bdg" style="left:{pad:.0f}px; top:{y:.0f}px; width:{sw - 2 * pad:.0f}px">'
                 f'<span class="u6n u6mk bn" style="font-size:{kpx}px; transform-origin:0 80%"><span class="n">0</span></span>'
                 f'<span class="u6t" style="font-size:{lpx:.0f}px; line-height:1.2">{_lines(X, lls)}</span></div>')
        y += kpx + 40
    elif title:
        tpx, tls = _fit(title, sw - 2 * pad, 52, 36, 1, 1.15)
        html += f'<div class="u6h" style="left:{pad:.0f}px; top:{y:.0f}px; font-size:{tpx:.0f}px">{X.rich(tls[0])}</div>'
        y += tpx * 1.3
    apx = L["row_min"] if P else 30
    tpx_ = L["row_px"] if P else 36
    ico = 112.0 if P else 66.0
    ch = max(ico + 60, apx * 1.25 + tpx_ * 1.25 + (80 if P else 52))
    g = 24.0 if P else 14.0
    cw = sw - 2 * pad
    # one column, newest on top: older notifications (`more`, newest first) are already there and every arrival pushes
    # the whole column down one slot, so it runs off the bottom edge; cards below the text zone dim to 55 %
    older = []
    if isinstance(p.get("more"), list):
        for i, it in enumerate(p["more"]):
            if isinstance(it, str):
                it = {"text": it}
            if not isinstance(it, dict) or not _str(it.get("text") or it.get("label")):
                _fail(F, f"`more` 第 {i + 1} 条缺 `text`")
            older.append({"app": _str(it.get("app")), "text": _str(it.get("text") or it.get("label"))})
    pitch = ch + g

    def op_at(depth):
        return 1.0 if y + depth * pitch + ch <= L["tb"] + 4 else 0.55

    def card(cls, it, top, op):
        app = it["app"] or "通知"
        ap, al = _fit(app, cw - ico - 90, apx, apx, 1)
        tp_, tl_ = _fit(it["text"], cw - ico - 90, tpx_, L["row_min"] if P else 30, 1)
        return (f'<div class="nc {cls}" {DIM} style="left:{pad:.0f}px; top:{top:.0f}px; width:{cw:.0f}px; height:{ch:.0f}px; padding:0 26px; opacity:{op}; transform-origin:50% 0">'
                f'<span class="ico" style="width:{ico:.0f}px; height:{ico:.0f}px">{BELL}</span>'
                f'<span style="min-width:0; display:flex; flex-direction:column; gap:6px">'
                f'<span class="u6t" style="font-size:{ap:.0f}px; color:color-mix(in srgb, var(--card-fg) 55%, transparent)">{X.rich(al[0])}</span>'
                f'<span class="u6t" style="font-size:{tp_:.0f}px">{X.rich(tl_[0])}</span></span></div>')
    ymax = L["H"] - sy if P else L["sh"]
    for j, it in enumerate(older):
        if y + j * pitch > ymax:
            break
        html += card(f"no no{j}", it, y + j * pitch, op_at(j))
    for i, it in enumerate(items):
        html += card(f"nc{i}", it, y, 0)
    body = _surface(X, L, html, cls="lock")
    if not P:
        sn, _h = _side_num(X, L, "sbdg", blab, _fmtv(bval, bdec, bval >= 10000))
        body += sn.replace(f">{_fmtv(bval, bdec, bval >= 10000)}<", ">0<")
    s = _stage(X, cid, t, d, p, L, sv, body)
    _open(X, f"{s} .bdg" if P else f"{s} .sbdg", t + 0.02, dy=-10)
    auto = [t + 0.6 + (d - 1.6) * k / max(1, n - 1) * 0.92 for k in range(n)]
    times = []
    for k, it in enumerate(items):
        times.append(_item_at(X, it, t, d, it["text"], auto[k]))
    times = _mono(times, t, d, 0.42, head=0.5, tail=0.9)
    prev_b = 0.0
    nsel = f"{s} .bn" if P else f"{s} .sbdg .u6n"
    nold = len([1 for j in range(len(older)) if y + j * pitch <= ymax])
    for k in range(n):
        ta = times[k]
        # everything already there moves down one slot (the card just under the new one first)
        for j in range(k):
            depth = k - j
            X.tw(f'tl.to("{s} .nc{j}", {{y:{depth * pitch:.1f}, opacity:{op_at(depth):.2f}, duration:{SO.dur:.3f}, ease:H9SP.soft}}, {ta + 0.03 * (depth - 1):.3f});')
        for j in range(nold):
            X.tw(f'tl.to("{s} .no{j}", {{y:{(k + 1) * pitch:.1f}, opacity:{op_at(j + k + 1):.2f}, duration:{SO.dur:.3f}, ease:H9SP.soft}}, {ta + 0.03 * (k + j):.3f});')
        X.tw(f'tl.fromTo("{s} .nc{k}", {{y:{-(y + ch + 80):.1f}, opacity:1}}, {{y:0, duration:{HV.dur * 0.85:.3f}, ease:H9SP.heavy, immediateRender:false}}, {ta - 0.12:.3f});')
        X.tw(f'tl.set("{s} .nc{k}", {{opacity:0}}, {t:.3f});')
        land = ta - 0.12 + HV.dur * 0.45
        X.sfx(land, "pop", 0.35, at="hit")
        bv = round(bval * (k + 1) / n) if k < n - 1 else bval
        _roll(X, f"{nsel} .n" if P else f"{s} .sbdg .n", prev_b, bv, land, 0.3, bdec, bval >= 10000)
        X.tw(f'tl.fromTo("{nsel}", {{scale:1}}, {{keyframes:[{{scale:1.08, duration:0.08, ease:"power2.out"}}, {{scale:1, duration:{BO.dur:.3f}, ease:H9SP.bounce}}], immediateRender:false}}, {land + 0.25:.3f});')
        prev_b = bv
    _hold(X, s, times[-1] + 0.5, t + d, "50% 30%")


# ================================================================================================ step_form
def step_form(X, cid, t, d, p):
    """分步表单 Step Form: a 3–5 step flow. Each step's field fills glyph by glyph, a check pops beside it, the pointer
    presses the button and the progress line advances to the next dot (the next field slides in from the right, the
    old one leaves left — one direction); the last press lands on the success / failed state with its key number,
    which comes up out of the button."""
    F = "step_form"
    res = p.get("result") if isinstance(p.get("result"), dict) else {}
    miss = []
    if not _has(p, "steps"):
        miss.append("`steps`（3–5 步 {label, value}）")
    if not _str(res.get("text")) and not _str(res.get("value")):
        miss.append("`result`（{status: success / failed, text, value}）")
    if _need(F, t, p, miss):
        p = dict(p, steps=["—|—", "—|—", "—|—"])
        res = {"text": "—"}
    steps = _items(F, p, "steps", 2, 5)
    ok = _str(res.get("status") or "success").lower() not in ("failed", "fail", "error", "失败")
    rtext = _str(res.get("text")) or ("完成" if ok else "失败")
    rval = _str(res.get("value"))
    nxt = _str(p.get("next")) or "下一步"
    sub = _str(p.get("submit")) or "提交"
    title = _str(p.get("title"))
    L, sv, pal = _begin(X, p)
    _css2(X)
    P = L["P"]
    sx, sy, sw = L["sx"], L["sy"], L["sw"]
    pad = L["pad"]
    th, y = _title(X, L, title)
    n = len(steps)
    fw = sw - 2 * pad
    # progress: dots + line
    dz = 84.0 if P else 52.0
    py_ = y + 8
    html = th
    html += f'<div class="prog" style="left:{pad + dz / 2:.0f}px; top:{py_ + dz / 2 - 6:.0f}px; width:{fw - dz:.0f}px"><i></i></div>'
    for k in range(n):
        xk = pad + (fw - dz) * k / (n - 1)
        html += f'<div class="pdot pd{k}" style="left:{xk:.0f}px; top:{py_:.0f}px; width:{dz:.0f}px; height:{dz:.0f}px; font-size:{dz * 0.5:.0f}px"><b></b><span>{k + 1}</span></div>'
    fy = py_ + dz + (90 if P else 44)
    lpx = L["row_px"]
    ih = 180.0 if P else 110.0
    vpx = 78 if P else 50
    for k, st in enumerate(steps):
        lp, ll = _fit(st["label"], fw, lpx, L["row_min"], 1)
        vp, vl = _fit(st["value"] or " ", fw - ih - 40, vpx, L["row_min"], 1)
        html += (f'<div class="fg fg{k} u6a" style="left:{pad:.0f}px; top:{fy:.0f}px; width:{fw:.0f}px; opacity:{1 if k == 0 else 0}">'
                 f'<div class="u6t" style="font-size:{lp:.0f}px; color:color-mix(in srgb, var(--card-fg) 60%, transparent)">{X.rich(ll[0])}</div>'
                 f'<div class="fld" style="left:0; top:{lp * 1.2 + 16:.0f}px; width:{fw:.0f}px; height:{ih:.0f}px; padding:0 30px; justify-content:space-between">'
                 f'<span class="u6t qv" style="font-size:{vp:.0f}px">{_typed(X, vl[0])}<span class="caret" style="opacity:0"></span></span>'
                 f'<span class="u6ck" style="width:{ih * 0.56:.0f}px; height:{ih * 0.56:.0f}px; opacity:0">{TICK}</span><i class="ring"></i></div></div>')
    bh = L["btn_h"]
    by = max(fy + lpx * 1.2 + 16 + ih + (70 if P else 44), L["tb"] - bh - (20 if P else 0))
    bp, bl = _fit(nxt, fw - 80, L["btn_px"], L["row_min"], 1)
    sp, sl = _fit(sub, fw - 80, L["btn_px"], L["row_min"], 1)
    html += (f'<div class="u6b fb" style="left:{pad:.0f}px; top:{by:.0f}px; width:{fw:.0f}px; height:{bh:.0f}px; font-size:{bp:.0f}px">'
             f'<span class="b0" style="position:absolute">{X.rich(bl[0])}</span><span class="b1" style="position:absolute; opacity:0">{X.rich(sl[0])}</span></div>')
    # result (replaces the field and the button; rises from the button)
    iz = 150.0 if P else 110.0
    ry = fy
    rpx, rls = _fit(rtext, fw, L["title_px"], L["title_min"], 1, 1.12)
    html += (f'<div class="rs0 u6a" style="left:{pad:.0f}px; top:{ry:.0f}px; width:{fw:.0f}px; display:flex; flex-direction:column; align-items:center; text-align:center; opacity:0">'
             f'<span class="u6ck rck{"" if ok else " bad"}" style="width:{iz:.0f}px; height:{iz:.0f}px">{TICK if ok else CROSS}</span>'
             f'<div class="u6h" style="position:relative; margin-top:{30 if P else 18}px; font-size:{rpx:.0f}px">{X.rich(rls[0])}</div>')
    if rval:
        kp, _ = _keyfit(rval, fw, L["key_px"], L)
        col = "var(--mark-card)" if ok else "var(--k-alert)"
        html += f'<div class="u6n rv" style="margin-top:{24 if P else 14}px; font-size:{kp:.0f}px; color:{col}">{_numspan(X, rval, "n")}</div>'
    html += '</div>'
    if P:
        blw, blen = _below(X, F, L, p, max(L["tb"] + 30, by + bh + 40))
        html += blw
    else:
        blen = 0.0
    body = _surface(X, L, html) + _rip(1)
    if not P:
        sd = L["side"]
        cpx = 44
        body += f'<div class="u6side scs" style="left:{sd["x"]:.0f}px; top:{sd["y"] + 40:.0f}px; width:{sd["w"]:.0f}px"><div class="u6t u6m" style="font-size:{cpx}px">第</div><div class="u6n" style="font-size:180px; margin:10px 0"><span class="n">1</span><span style="color:var(--muted); font-size:.5em"> / {n}</span></div><div class="u6t u6m" style="font-size:{cpx}px">步</div></div>'
    body += _ptr(L)
    s = _stage(X, cid, t, d, p, L, sv, body)
    _open(X, f"{s} .prog, {s} .pdot", t + 0.02, dy=-8)
    _open(X, f"{s} .fb", t + 0.05)
    if not P:
        _open(X, f"{s} .scs", t + 0.05, dx=-20, dy=0)
    _below_in(X, s, t + 0.3, blen)
    X.tw(f'tl.to("{s} .pd0 b", {{opacity:1, duration:0.2}}, {t + 0.3:.3f});')
    X.tw(f'tl.to("{s} .pd0 span", {{color:"{_on_hex(X, p)[1]}", duration:0.2}}, {t + 0.3:.3f});')
    x0, y0 = _start(L)
    ptr = Ptr(X, s, t, x0, y0)
    a = t + 0.35
    end = t + d - 1.6
    slot = (end - a) / n
    bx_, by_ = sx + pad + fw * 0.6, sy + by + bh * 0.55
    _open(X, f"{s} .fg0", t + 0.03, dx=20, dy=0)
    X.tw(f'tl.fromTo("{s} .prog i", {{scaleX:0}}, {{scaleX:0, duration:0.05, immediateRender:true}}, {t:.3f});')      # empty until the first answer
    for k, st in enumerate(steps):
        s0 = a + slot * k
        vtxt = _fit(st["value"] or " ", fw - ih - 40, vpx, L["row_min"], 1)[1][0]
        nn = len(vtxt)
        cps = max(6.0, nn / max(0.35, slot * 0.4))
        ta = s0 + 0.15
        X.tw(f'tl.to("{s} .fg{k} .ring", {{opacity:1, duration:0.15}}, {ta - 0.1:.3f});')
        X.tw(f'tl.set("{s} .fg{k} .caret", {{opacity:1}}, {ta - 0.1:.3f});')
        tt = _type(X, f"{s} .fg{k} .qv", ta, nn, cps)
        X.sfx(ta, "type", 0.25)
        tdone = tt[-1] + 0.08
        X.tw(f'tl.set("{s} .fg{k} .caret", {{opacity:0}}, {tdone:.3f});')
        X.tw(f'tl.fromTo("{s} .fg{k} .u6ck", {{opacity:0, scale:0.6}}, {{opacity:1, scale:1, duration:{BO.dur:.3f}, ease:H9SP.bounce, immediateRender:false}}, {tdone:.3f});')
        tp = max(tdone + 0.3, s0 + slot * 0.78)
        ptr.move(max(s0, tp - 0.55), tp - 0.06, bx_, by_)
        ptr.dip(tp)
        press(X, s, f"{s} .fb", tp, f"{s} .rip.r0", (bx_, by_))
        if k < n - 1:
            _out(X, f"{s} .fg{k}", tp + 0.08, dx=-160)
            _in(X, f"{s} .fg{k + 1}", tp + 0.08 + EX.dur * 0.7, dx=160, dy=0)
            X.tw(f'tl.to("{s} .prog i", {{scaleX:{(k + 1) / (n - 1):.4f}, duration:{SO.dur:.3f}, ease:H9SP.soft}}, {tp + 0.08:.3f});')
            X.tw(f'tl.to("{s} .pd{k + 1} b", {{opacity:1, duration:0.15}}, {tp + 0.08 + SO.dur * 0.7:.3f});')
            X.tw(f'tl.to("{s} .pd{k + 1} span", {{color:"{_on_hex(X, p)[1]}", duration:0.15}}, {tp + 0.08 + SO.dur * 0.7:.3f});')
            X.tw(f'tl.fromTo("{s} .pd{k + 1}", {{scale:1}}, {{keyframes:[{{scale:1.22, duration:0.08}}, {{scale:1, duration:{BO.dur:.3f}, ease:H9SP.bounce}}], immediateRender:false}}, {tp + 0.08 + SO.dur * 0.7:.3f});')
            if not P:
                _roll(X, f"{s} .scs .n", k + 1, k + 2, tp + 0.1, 0.15, 0, False)
            if k == n - 2:
                X.tw(f'tl.to("{s} .fb .b0", {{opacity:0, y:-20, duration:{EX.dur:.3f}, ease:H9SP.exit}}, {tp + 0.15:.3f});')
                X.tw(f'tl.fromTo("{s} .fb .b1", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:{SO.dur:.3f}, ease:H9SP.soft, immediateRender:false}}, {tp + 0.2:.3f});')
            ptr.move(tp + 0.15, tp + 0.5, bx_ + 60, by_ - 200)
        else:
            tr_ = tp + 0.12
            _out(X, f"{s} .fg{k}", tr_, dy=-30)
            _out(X, f"{s} .fb", tr_ + 0.05, dy=20)
            X.tw(f'tl.fromTo("{s} .rs0", {{opacity:0, y:{by - ry - 100:.0f}, scale:0.9}}, {{opacity:1, y:0, scale:1, duration:{HV.dur:.3f}, ease:H9SP.heavy, immediateRender:true}}, {tr_ + EX.dur * 0.8:.3f});')
            X.tw(f'tl.fromTo("{s} .rck", {{scale:0.6}}, {{scale:1, duration:{BO.dur:.3f}, ease:H9SP.bounce, immediateRender:false}}, {tr_ + 0.3:.3f});')
            X.sfx(tr_ + 0.3, "pop" if ok else "hit", 0.45, at="hit")
            pr = _parts(rval) if rval else None
            if pr:
                _roll(X, f"{s} .rv .n", 0, abs(pr[1]), tr_ + 0.35, 0.8, pr[2], pr[4])
            X.tw(f'tl.to("{s} .prog i", {{scaleX:1, duration:{SO.dur:.3f}, ease:H9SP.soft}}, {tr_:.3f});')
            ptr.move(tp + 0.2, min(t + d, tp + 1.0), x0, y0)
            _hold(X, s, tr_ + 0.9, t + d)


# ================================================================================================ pull_refresh
def pull_refresh(X, cid, t, d, p):
    """下拉刷新 Pull Refresh: the pointer pulls the list down (it follows with resistance), a spinner turns in the gap,
    on release the list springs back and the values change to the new data — every changed cell flashes once and
    settles."""
    F = "pull_refresh"
    miss = []
    if not _has(p, "rows"):
        miss.append("`rows`（3–6 行 {label, before, after}）")
    if _need(F, t, p, miss):
        p = dict(p, rows=[{"label": "—", "before": "0", "after": "1"}] * 3)
    raw = p.get("rows")
    if not isinstance(raw, list) or not (2 <= len(raw) <= 6):
        _fail(F, "`rows` 写 2–6 行")
    rows = []
    for i, r in enumerate(raw):
        if not isinstance(r, dict) or not _str(r.get("label")) or not _str(r.get("after")):
            _fail(F, f"`rows` 第 {i + 1} 行写成 {{label, before, after}}")
        rows.append({"label": _str(r["label"]), "before": _str(r.get("before")), "after": _str(r["after"])})
    title = _str(p.get("title"))
    upd = _str(p.get("updated"))
    note = _str(p.get("note"))
    nch = sum(1 for r in rows if r["before"] != r["after"])
    L, sv, pal = _begin(X, p)
    _css2(X)
    P = L["P"]
    sx, sy, sw = L["sx"], L["sy"], L["sw"]
    pad = L["pad"]
    th, y = _title(X, L, title)
    upx = L["sub_px"]
    if upd:
        th += f'<div class="upd u6p on" style="position:absolute; left:{pad:.0f}px; top:{y - 6:.0f}px; font-size:{upx:.0f}px; opacity:0">{X.rich(upd)}</div>'
        y += upx * 1.6 + 10
    n = len(rows)
    rx, rw = _rowx(L)
    # 9:16: the key row's new value as the key number at the foot of the list (`key`, 1-based; default the last row)
    ki = _idx(F, p, "key", n, n)
    kcard = ""
    card_h = 0.0
    if P:
        kr = rows[ki]
        kpx, _ = _keyfit(max(kr["after"], kr["before"] or "", key=len), rw - 60, L["key_px"], L)
        lpx2, ll2 = _fit(kr["label"], rw - 60, 48, 44, 1)
        card_h = kpx + lpx2 * 1.3 + 70
        ky = L["tb"] - card_h
        pk = _parts(kr["before"]) if kr["before"] else None
        shown = kr["before"] if (pk and _parts(kr["after"])) else kr["after"]
        kcard = (f'<div class="u6r kc" style="left:{rx:.0f}px; top:{ky:.0f}px; width:{rw:.0f}px; height:{card_h:.0f}px; display:block; background:color-mix(in srgb, var(--mark-card) 14%, var(--card))"><i class="fl"></i>'
                 f'<div class="u6s" style="left:30px; top:20px; font-size:{lpx2:.0f}px; color:var(--card-fg)">{X.rich(ll2[0])}</div>'
                 f'<div class="u6n u6mk" style="position:absolute; right:30px; bottom:24px; font-size:{kpx:.0f}px">{_numspan(X, shown, "n")}</div></div>')
    rh, gap = _rows_fit(L, y, n, h=170.0 if P else None, bottom=(L["tb"] - card_h - 30) if P else None)
    html = th
    spz = 96.0 if P else 70.0
    html += f'<div class="spn" style="left:{sw / 2 - spz / 2:.0f}px; top:{y + 20:.0f}px; width:{spz:.0f}px; height:{spz:.0f}px"></div>'
    html += '<div class="lst u6a" style="left:0; top:0; width:100%; height:100%">'
    for i, r in enumerate(rows):
        vs = [r["before"] or "—", r["after"]] if r["before"] != r["after"] else [r["after"]]
        rowh = _row(X, L, f"pr pr{i}", rx, y + i * (rh + gap), rw, rh, r["label"], vstates=vs)
        j = rowh.find(">") + 1
        html += rowh[:j] + '<i class="fl"></i>' + rowh[j:]
    html += kcard
    mrows = []
    if P:
        if isinstance(p.get("more"), list):
            for i, r in enumerate(p["more"]):
                if not isinstance(r, dict) or not _str(r.get("label")) or not _str(r.get("after")):
                    _fail(F, f"`more` 第 {i + 1} 行写成 {{label, before, after}}")
                b_, a_ = _str(r.get("before")), _str(r["after"])
                mrows.append({"label": _str(r["label"]), "vstates": [b_ or "—", a_] if b_ != a_ else [a_]})
        html += _dim_rows(X, L, "pm", mrows, rx, L["tb"] + 24, rw, rh, gap, vstate=True)
    html += "</div>"
    if P:
        html += _tabbar(L, 0)
    body = _surface(X, L, html) + _rip(1)
    if not P:
        sn, _h = _side_num(X, L, "sch", "刚刚变化的数据", f"{nch} 项")
        body += sn + _note_side(X, L, "snt", note)
    body += _ptr(L)
    s = _stage(X, cid, t, d, p, L, sv, body)
    for i in range(n):
        _open(X, f"{s} .pr{i}", t + 0.02 + 0.03 * i)
    if P:
        _open(X, f"{s} .kc", t + 0.04 + 0.03 * n)
    tp = t + min(0.9, d * 0.16)
    x0, y0 = _start(L)
    ptr = Ptr(X, s, t, x0, y0)
    gx_, gy_ = sx + rx + rw * 0.55, sy + y + rh * 0.6
    ptr.move(t + 0.15, tp - 0.06, gx_, gy_)
    ptr.down(tp)                                       # held down while it pulls
    pull = 300.0 if P else 200.0
    pd = 1.25 if d >= 5.0 else max(0.6, d * 0.2)      # the pull itself is slow enough to read as a pull
    X.tw(f'tl.to("{s} .ptr", {{y:{gy_ + pull:.1f}, duration:{pd:.3f}, ease:"power2.out"}}, {tp + 0.05:.3f});')
    X.tw(f'tl.to("{s} .lst", {{y:{pull * 0.6:.1f}, duration:{pd:.3f}, ease:"power2.out"}}, {tp + 0.05:.3f});')
    X.tw(f'tl.to("{s} .spn", {{opacity:1, duration:0.3}}, {tp + 0.25:.3f});')
    tr = _when(X, p, "at", t, d, rows[0]["after"], tp + pd + 0.7)
    tr = min(max(tr - 0.15, tp + pd + 0.4), t + d - 1.6)
    X.tw(f'tl.fromTo("{s} .spn", {{rotation:0}}, {{rotation:{360 * max(1, round((tr - tp) / 0.7)):.0f}, duration:{tr + 0.3 - tp:.3f}, ease:"none", immediateRender:false}}, {tp + 0.1:.3f});')
    X.sfx(tp + 0.1, "whoosh_soft", 0.2)
    # release
    X.tw(f'tl.to("{s} .ptr", {{scale:1, duration:{SO.dur:.3f}, ease:H9SP.soft}}, {tr:.3f});')
    ptr.y = gy_ + pull
    ptr.move(tr + 0.05, tr + 0.8, gx_ + 120, gy_ + pull - 60)
    X.tw(f'tl.to("{s} .lst", {{y:0, duration:{HV.dur:.3f}, ease:H9SP.heavy}}, {tr:.3f});')
    X.tw(f'tl.to("{s} .spn", {{opacity:0, scale:0.8, duration:{EX.dur:.3f}, ease:H9SP.exit}}, {tr + 0.05:.3f});')
    X.sfx(tr, "click", 0.35, at="hit")
    k = 0
    for i, r in enumerate(rows):
        if r["before"] == r["after"]:
            continue
        tc = tr + 0.2 + 0.09 * k
        _flip(X, f"{s} .pr{i}", 0, 1, tc, "vs")
        X.tw(f'tl.fromTo("{s} .pr{i} .fl", {{opacity:0}}, {{keyframes:[{{opacity:0.35, duration:0.12, ease:"power1.out"}}, {{opacity:0, duration:0.7, ease:"power2.out"}}], immediateRender:false}}, {tc:.3f});')
        X.sfx(tc, "tick", 0.2, at="hit")
        k += 1
    for j, mr in enumerate(mrows):
        if len(mr["vstates"]) > 1:
            _flip(X, f"{s} .pm{j}", 0, 1, tr + 0.2 + 0.09 * (k + j), "vs")
    if P:
        kr = rows[ki]
        pa, pb = (_parts(kr["before"]) if kr["before"] else None), _parts(kr["after"])
        tk = tr + 0.2 + 0.09 * k
        if pa and pb:
            _roll(X, f"{s} .kc .n", abs(pa[1]), abs(pb[1]), tk, 0.7, max(pa[2], pb[2]), pa[4] or pb[4])
        X.tw(f'tl.fromTo("{s} .kc .fl", {{opacity:0}}, {{keyframes:[{{opacity:0.35, duration:0.12, ease:"power1.out"}}, {{opacity:0, duration:0.7, ease:"power2.out"}}], immediateRender:false}}, {tk:.3f});')
    if upd:
        _in(X, f"{s} .upd", tr + 0.3, dy=20, scale=0.9, origin="50% 0%")
    if not P:
        _in(X, f"{s} .sch", tr + 0.3, dx=-30, dy=0)
        _in_if(X, note, f"{s} .snt", tr + 0.5, dx=-30, dy=0)
    ptr.drift(tr + 0.8, t + d, 30, -40)
    _hold(X, s, tr + 0.9, t + d)


# ================================================================================================ cursor_tour
def cursor_tour(X, cid, t, d, p):
    """指认界面 Cursor Tour: one screen, the pointer visits 3–4 of its spots in turn; each gets a ring drawn round it
    and a numbered label that STAYS, so the beat ends on a map of the whole screen. The screen is built from `blocks`
    (title + value tiles) or is a real screenshot (`image`, spots at x / y fractions)."""
    F = "cursor_tour"
    miss = []
    if not _has(p, "spots"):
        miss.append("`spots`（2–4 处 {label, block} 或 {label, x, y}）")
    img = _str(p.get("image"))
    if not img and not _has(p, "blocks"):
        miss.append("`blocks`（3–4 块 {label, value}）或 `image`（截图）")
    if _need(F, t, p, miss):
        p = dict(p, spots=[{"label": "—", "block": 1}, {"label": "—", "block": 2}], blocks=["—|—", "—|—", "—|—"])
    spots = _items(F, p, "spots", 2, 4)
    blocks = _items(F, p, "blocks", 2, 4) if (not img) else []
    title = _str(p.get("title"))
    L, sv, pal = _begin(X, p)
    _css2(X)
    P = L["P"]
    sx, sy, sw = L["sx"], L["sy"], L["sw"]
    pad = L["pad"]
    th, y = _title(X, L, title)
    fw = sw - 2 * pad
    tag_h = (L["row_px"] + 8) * 1.4
    html = th
    rects = []          # ring rectangles (surface coordinates)
    if img:
        sh_ = L["tb"] - y
        html += f'<div class="shot" style="left:{pad:.0f}px; top:{y:.0f}px; width:{fw:.0f}px; height:{sh_:.0f}px"><img src="{X.asset(img)}"></div>'
        rz = 170.0 if P else 130.0
        for i, sp in enumerate(spots):
            fx_ = _num(F, sp, "x", None, 0, 1)
            fy_ = _num(F, sp, "y", None, 0, 1)
            if fx_ is None or fy_ is None:
                _fail(F, f"有 `image` 时 `spots` 第 {i + 1} 处要写 x、y（0–1，图上的位置）")
            cx_, cy_ = pad + fx_ * fw, y + fy_ * sh_
            rects.append((cx_ - rz / 2, cy_ - rz / 2, rz, rz, True))
    else:
        m = len(blocks)
        g = 22.0 if P else 18.0
        top = y + tag_h * 0.55
        avail = L["tb"] - top
        if m == 2:
            lay = [(0, 0, 1, 0.5), (0, 0.5, 1, 0.5)]
        elif m == 3:
            lay = [(0, 0, 1, 0.5), (0, 0.5, 0.5, 0.5), (0.5, 0.5, 0.5, 0.5)]
        else:
            lay = [(0, 0, 1, 0.34), (0, 0.34, 0.5, 0.36), (0.5, 0.34, 0.5, 0.36), (0, 0.70, 1, 0.30)]
        for i, b in enumerate(blocks):
            lx, ly, lw, lh = lay[i]
            bx = pad + lx * (fw + g)
            byy = top + ly * (avail + g)
            bw = lw * (fw + g) - g
            bh = lh * (avail + g) - g
            rects.append((bx, byy, bw, bh, False))
            lp, ll = _fit(b["label"], bw - 50, L["row_px"], L["row_min"], 1)
            vmax = min(bh - lp * 1.3 - (tag_h * 0.5 + 40), 210 if P else 150)
            vp, vl = _fit(b["value"] or " ", bw - 50, max(vmax, L["row_px"] + 10), L["row_px"], 1, 1.0)
            html += (f'<div class="blk bk{i}" style="left:{bx:.0f}px; top:{byy:.0f}px; width:{bw:.0f}px; height:{bh:.0f}px">'
                     f'<div class="u6t" style="position:absolute; left:26px; top:{tag_h * 0.5 + 12:.0f}px; font-size:{lp:.0f}px; color:color-mix(in srgb, var(--card-fg) 62%, transparent)">{X.rich(ll[0])}</div>'
                     f'<div class="u6n" style="position:absolute; left:26px; bottom:22px; font-size:{vp:.0f}px">{_numspan(X, b["value"]) if b["value"] else ""}</div></div>')
    targets = []
    for i, sp in enumerate(spots):
        if img:
            r = rects[i]
        else:
            bi = _idx(F, sp, "block", len(blocks), i + 1)
            r = rects[bi]
        targets.append(r)
        bx, byy, bw, bh, circ = r
        inset = 10.0
        rad = "50%" if circ else f"{L['r'] * 0.5:.0f}px"
        html += f'<div class="bring br{i}" style="left:{bx - inset:.0f}px; top:{byy - inset:.0f}px; width:{bw + 2 * inset:.0f}px; height:{bh + 2 * inset:.0f}px; border-radius:{rad}"></div>'
        tpx_ = L["row_px"]
        ez = tpx_ * 1.15
        tw_max = (fw - 40) if circ else max(200.0, bw - 30)
        lp, ll = _fit(sp["label"], tw_max - ez - 40, tpx_, L["row_min"], 1)
        if circ:
            tx_ = min(max(bx + bw / 2 - 40, pad), pad + fw - (_wid(ll[0], lp) + ez + 60))
            ty_ = byy + bh + 8 if byy + bh + tag_h + 10 < L["tb"] else byy - tag_h - 8
        else:
            tx_ = bx + 10
            ty_ = byy - tag_h * 0.5
        html += f'<div class="tag tg{i}" style="left:{tx_:.0f}px; top:{ty_:.0f}px; font-size:{lp:.0f}px; transform-origin:0 100%"><em style="width:{ez:.0f}px; height:{ez:.0f}px; font-size:{lp * 0.8:.0f}px">{i + 1}</em>{X.rich(ll[0])}</div>'
    if P:
        html += _dim_rows(X, L, "cm", _more(F, p, "more"), pad, L["tb"] + 24, fw, L["row_h"] * 0.8, 16) + _tabbar(L, 1)
    body = _surface(X, L, html) + _rip(1)
    legend = []
    if not P:
        sd = L["side"]
        lpx = 42
        yy = sd["y"] + 60
        for i, sp in enumerate(spots):
            lp, ll = _fit(sp["label"], sd["w"] - 80, lpx, 34, 2, 1.25)
            body += (f'<div class="u6side lg lg{i}" style="left:{sd["x"]:.0f}px; top:{yy:.0f}px; width:{sd["w"]:.0f}px; display:flex; gap:22px; align-items:flex-start">'
                     f'<span class="u6n" style="font-size:{lpx * 1.4:.0f}px; color:var(--mark)">{i + 1}</span><span class="u6t" style="font-size:{lp:.0f}px; line-height:1.25; padding-top:8px">{_lines(X, ll)}</span></div>')
            yy += max(lpx * 1.5, lp * 1.25 * len(ll)) + 46
    body += _ptr(L)
    s = _stage(X, cid, t, d, p, L, sv, body)
    if img:
        _open(X, f"{s} .shot", t + 0.02)
    else:
        for i in range(len(blocks)):
            _open(X, f"{s} .bk{i}", t + 0.02 + 0.03 * i)
    n = len(spots)
    a = t + 0.8
    b = t + d - 1.3
    auto = [a + (b - a) * k / max(1, n - 1) for k in range(n)]
    times = []
    for k, sp in enumerate(spots):
        times.append(_item_at(X, sp, t, d, sp["label"], auto[k]))
    times = _mono(times, t, d, 0.7, head=0.8, tail=1.0)
    x0, y0 = _start(L)
    ptr = Ptr(X, s, t, x0, y0)
    prev = t + 0.15
    for k in range(n):
        bx, byy, bw, bh, circ = targets[k]
        tv = times[k]
        px_ = sx + bx + bw * (0.5 if circ else 0.72)
        py_ = sy + byy + bh * (0.5 if circ else 0.62)
        ptr.move(max(prev, tv - 0.6), tv - 0.04, px_, py_)
        ptr.dip(tv, hold=0.06)
        X.tw(f'tl.fromTo("{s} .br{k}", {{opacity:0, scale:1.08}}, {{opacity:1, scale:1, duration:{SO.dur:.3f}, ease:H9SP.soft, immediateRender:true}}, {tv:.3f});')
        X.tw(f'tl.fromTo("{s} .tg{k}", {{opacity:0, scale:0.8, y:10}}, {{opacity:1, scale:1, y:0, duration:{BO.dur:.3f}, ease:H9SP.bounce, immediateRender:true}}, {tv + 0.12:.3f});')
        if k > 0:
            X.tw(f'tl.to("{s} .br{k - 1}", {{opacity:0.45, duration:0.3}}, {tv:.3f});')
        if not P:
            _in(X, f"{s} .lg{k}", tv + 0.15, dx=-30, dy=0)
        X.sfx(tv + 0.12, "pop", 0.3, at="hit")
        prev = tv + 0.1
    X.tw(f'tl.to("{s} .br{n - 1}", {{opacity:0.45, duration:0.3}}, {times[-1] + 0.8:.3f});')
    ptr.move(times[-1] + 0.3, min(t + d, times[-1] + 1.2), x0, y0 - 100)
    _hold(X, s, times[-1] + 0.5, t + d)


FX = {"tap_press": tap_press, "sheet_rise": sheet_rise, "list_insert": list_insert, "toggle_flow": toggle_flow,
      "card_expand": card_expand, "swipe_deck": swipe_deck, "type_search": type_search, "drag_reorder": drag_reorder,
      "notif_stack": notif_stack, "step_form": step_form, "pull_refresh": pull_refresh, "cursor_tour": cursor_tour}
