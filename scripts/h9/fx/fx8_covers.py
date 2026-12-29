"""fx8 · five real-3D transitions — something physical fills the frame, the cut happens behind it, it leaves and the next
beat is there (engine: h9/stage3d.py, scenes: runtime/fx8_covers.js):

silk_sweep    a sheet of satin is pulled across the lens by its gathered corner; its free hem whips away
ball_flood    balls flood the frame from below up to the lens, then the floor opens and they drop out
blast_doors   two interlocking steel doors slam shut, the lock turns, steam, they part
paper_storm   sheets of paper fly at the lens, the last one slaps onto it and is blown off
ring_portal   a turned steel ring settles in front of the page with the next beat inside it; the camera goes through

Written on the next beat like every transition: "tr": "silk_sweep", optional "tr_dur" (seconds, 0.8–1.6), "tr_color" (a colour
or a token name), "tr_dir" (where the thing travels) and "tr_seed" (0–99, another take of the same motion).
The 3D layer is transparent and lies over the page. The first four are opaque over the whole frame on the cut, so the two
beats never overlap; ring_portal shows both at once, and the page's clip-path is computed from the same numbers as the ring.
The incoming beat stands ARRIVED while it is uncovered (L.preroll in fx5_transitions.py). `--alpha` films have hard cuts only, as before.

This module exports no effects (FX = {}); scripts/h9/fx.py's transition() dispatches the ids to TRS below.
"""
import importlib.util
import json
import pathlib
import re
import sys

from h9 import fx as TRM
from h9 import stage3d

if "h9fx_fx5_transitions" not in sys.modules:
    _s = importlib.util.spec_from_file_location("h9fx_fx5_transitions", pathlib.Path(__file__).with_name("fx5_transitions.py"))
    sys.modules["h9fx_fx5_transitions"] = importlib.util.module_from_spec(_s)
    _s.loader.exec_module(sys.modules["h9fx_fx5_transitions"])
T5 = sys.modules["h9fx_fx5_transitions"]
T2 = T5.T2

SCENES = pathlib.Path(__file__).resolve().parents[3] / "runtime" / "fx8_covers.js"
COLOR_RX = re.compile(r"^(#[0-9a-fA-F]{3}|#[0-9a-fA-F]{6}|rgba?\([\d\s.,%]+\))$")
TOKENS = ("accent", "accent2", "fg", "bg", "muted", "card")
SHORTEST = 7            # frames on each side of the cut: below that nothing solid can cross the frame

CSS = ".tr8 { pointer-events:none; overflow:hidden; }"

# seconds before / after the cut, what the thing may travel towards, and its sounds as (scene seconds from the cut, role, level)
KINDS = {
    "silk_sweep": {"pre": 0.60, "post": 0.70, "dirs": ("right", "left", "up", "down"), "sfx": ((-0.30, "whoosh_soft", None), (0.42, "whoosh", None))},
    "ball_flood": {"pre": 0.62, "post": 0.74, "dirs": ("right", "left"), "sfx": ((-0.46, "whoosh_deep", None), (-0.10, "hit", None), (0.20, "whoosh", None))},
    "blast_doors": {"pre": 0.62, "post": 0.78, "dirs": ("sides", "updown"), "sfx": ((-0.30, "slam", None), (-0.05, "tick", None), (0.22, "whoosh_soft", None), (0.40, "whoosh_deep", None))},
    "paper_storm": {"pre": 0.66, "post": 0.66, "dirs": ("right", "left"), "sfx": ((-0.44, "whoosh_soft", None), (-0.17, "paper", None), (0.32, "whoosh", None))},
    "ring_portal": {"pre": 0.82, "post": 0.34, "dirs": ("right", "left"), "sfx": ((-0.36, "tick", None), (0.20, "whoosh_deep", None))},
}


def _section(*names):
    """the named parts of runtime/fx8_covers.js, in order: only what this transition needs goes into the page."""
    parts = dict(re.findall(r"^//# (\w+)\n(.*?)(?=^//# |\Z)", SCENES.read_text(encoding="utf-8"), re.S | re.M))
    missing = [n for n in names if n not in parts]
    if missing:
        raise SystemExit(f"fx8_covers：runtime/fx8_covers.js 里没有 {' '.join(missing)}")
    return "".join(parts[n] for n in names)


# ------------------------------------------------------------------------------------------------ parameters
def _params(X, kind):
    nb, K = T2._beat(X, 0), KINDS[kind]
    full = K["pre"] + K["post"]
    raw = nb.get("tr_dur")
    try:
        dur = full if raw is None else float(raw)
    except (TypeError, ValueError):
        raise SystemExit(f"转场 {kind}：tr_dur 要写秒数（0.8–1.6），现在是 {raw!r}")
    if not 0.8 <= dur <= 1.6:
        raise SystemExit(f"转场 {kind}：tr_dur = {dur} 超出范围，写 0.8–1.6 秒（默认 {full:.2f}）")
    way = nb.get("tr_dir") or K["dirs"][0]
    if way not in K["dirs"]:
        raise SystemExit(f"转场 {kind}：tr_dir 只能是 {' / '.join(K['dirs'])}，现在是 {way!r}")
    color = nb.get("tr_color")
    if color is not None and not (isinstance(color, str) and (color in TOKENS or COLOR_RX.match(color))):
        raise SystemExit(f"转场 {kind}：tr_color 要写颜色（如 \"#2f5bff\"）或 {' / '.join(TOKENS)}，现在是 {color!r}")
    seed = nb.get("tr_seed", 0)
    if isinstance(seed, bool) or not isinstance(seed, (int, float)) or not 0 <= seed <= 99:
        raise SystemExit(f"转场 {kind}：tr_seed 要写 0–99 的数字，现在是 {seed!r}")
    return dur / full, {"color": color, "dir": way, "seed": float(seed)}


def _window(X, t, kind, k, overlap):
    """the seconds around the cut, clear of both beats' word cues; `overlap` lets the two beats stand on screen together.
    Returns the numbers for the page script, or None when the two pages do not meet at the cut."""
    outs, ins = T5._layers(X, t)
    if not outs or not ins:
        T5.apart(X, t, kind)
        return None
    fps, fr = float(X.fps), 1.0 / float(X.fps)
    p_start, n_end = min(o[2] for o in outs), max(o[2] + o[3] for o in ins)
    a, b = min(KINDS[kind]["pre"] * k, 0.45 * (t - p_start)), min(KINDS[kind]["post"] * k, 0.45 * (n_end - t))
    marks = getattr(X, "cue_marks_by_beat", None) or []
    later = [c for c in (marks[-1][1] if marks else []) if c > t + 1e-3]
    earlier = [c for c in (marks[-2][1] if len(marks) > 1 else []) if c < t - 1e-3]
    if later:
        b = min(b, min(later) - t - 2 * fr)              # the incoming beat's cue word is never under the cover
    if earlier:
        a = min(a, t - max(earlier) - 0.4)               # the outgoing beat's last cue gets 0.4 s on screen
    a, b = max(SHORTEST, round(a * fps)) * fr, max(SHORTEST, round(b * fps)) * fr
    t0, t1 = t - a, t + b
    if overlap:
        for i, _, st, du in ins:
            T5._move(X, i, st, t0, "visible")
        for i, _, st, du in outs:
            T5._move(X, i, st + du, t1, "hidden")
    out_ids, in_ids = [o[1] for o in outs], [o[1] for o in ins]
    tcue = min(later) if later else n_end
    tentr = t + min(1.6, 0.45 * (n_end - t))
    return {"kind": kind, "t0": round(t0, 4), "tc": round(t, 4), "t1": round(t1, 4), "tm": round(t1, 4), "W": X.W, "H": X.H, "fps": fps,
            "portrait": bool(X.portrait), "out": out_ids, "inn": in_ids, "holds": getattr(X, "holds", None), "seed": 1, "tin": round(t, 4), "tcue": round(tcue, 4),
            "tentr": round(tentr, 4), "tlast": round(t + min(2.2, 0.65 * (n_end - t)), 4),
            "tend": round(n_end, 4), "words": [round(c, 4) for c in later if c < n_end]}


# ------------------------------------------------------------------------------------------------ page scripts
JS_NONE = "function draw() {}\nfunction reset() {}\n"

# both beats are live; the incoming one is cut to the circle in the middle of the ring's body, so the edge of the cut is
# always behind solid metal, whatever the tilt and the motion blur
JS_RING = r"""
const HU = H > W ? 4 * H / W : 4, side = P.dir === "left" ? 1 : -1, MID = (RING.R0 + RING.R1) / 2;
const poly = pts => pts.map(v => v[0].toFixed(2) + "px " + v[1].toFixed(2) + "px").join(",");
function draw(time) {
  const s = time <= P.tc ? ((time - P.t0) / (P.tc - P.t0) - 1) * RING.A : ((time - P.tc) / (P.t1 - P.tc)) * RING.B;
  const p = RING.pose(s, side, HU, H > W), q = RING.path(p, MID, 0, W, H, HU, 160);
  let through = !q;
  if (q) {      // the frame's corners are all inside the circle: nothing of the outgoing beat is left
    const f = (H / HU) * RING.D / (RING.D - p.z), cx = W / 2 + p.x * f, cy = H / 2 - p.y * f;
    const r = Math.min.apply(null, q.map(v => Math.hypot(v[0] - cx, v[1] - cy)));
    through = [[0, 0], [W, 0], [0, H], [W, H]].every(v => Math.hypot(v[0] - cx, v[1] - cy) < r * 0.995);
  }
  const g = 1 + 0.22 * p.k * p.k;      // the camera moves in: the page it leaves comes closer, the one behind the ring is far away
  if (through) {
    for (const e of OUT) L.set(e, "clip-path", "inset(100% 0 0 0)");
    for (const e of INN) L.set(e, "clip-path", "none");
    return;
  }
  const h = q.map(v => [W / 2 + (v[0] - W / 2) / g, H / 2 + (v[1] - H / 2) / g]);      // the hole, in the outgoing page's own (enlarged) pixels
  const hole = "polygon(evenodd," + poly([[0, 0], [W, 0], [W, H], [0, H], [0, 0]].concat(h, [h[0], [0, 0]])) + ")", disc = "polygon(" + poly(q) + ")";
  for (const e of OUT) { L.set(e, "clip-path", hole); L.set(e, "scale", g.toFixed(4)); }
  for (const e of INN) L.set(e, "clip-path", disc);
}
function reset() { resetAll(); }
"""


def _cover(X, t, kind, page=JS_NONE, overlap=False, sections=(), shared=()):
    """sections: scene parts this kind needs besides "common"; shared: the ones the page script needs too."""
    k, cfg = _params(X, kind)
    P = _window(X, t, kind, k, overlap)
    if P is None:
        return
    P["dir"] = cfg["dir"]
    P["arrive"] = round(P["t0"] if overlap else t - 1 / P["fps"], 4)      # the ring shows the next page from its first frame
    cid = X.uid("tr8")
    P["cid"] = cid
    d = P["t1"] - P["t0"]
    X.css("tr5", T5.CSS)
    X.css("tr8", CSS)
    body = stage3d.scene(X, cid, P["t0"], d, _section("common", *sections, kind), cfg=cfg, cues={"cut": t - P["t0"]}, transparent=True, emit=False)
    X.clip(cid, P["t0"], d, body, f"tr8 tr8-{kind}", TRM.Z_TR, attrs='data-motion-blur="off"')
    if not getattr(X, "_fx8keep", False):                # the cover and both beats can all be 3D: keep three scenes ready, not two
        X._fx8keep = True
        X.extra_body += "<script>__H9S3.keep=Math.max(__H9S3.keep||2,3);</script>"
    pre = T5.PRE.replace("__P__", json.dumps(P, ensure_ascii=False)) + (_section(*shared) if shared else "")
    X.tw(T5.LIB + pre + page + T5.POST)
    T5.arrivals.hush(X, P)                               # the entrances that play unseen make no sound
    lead, tail = (t - P["t0"]) / KINDS[kind]["pre"], (P["t1"] - t) / KINDS[kind]["post"]      # the sounds move with a stretched window
    for at, role, vol in KINDS[kind]["sfx"]:
        X.sfx(t + at * (lead if at < 0 else tail), role, vol, at="hit")


def silk_sweep(X, t):
    """丝绸掠过 Silk Sweep: a sheet of satin is pulled diagonally across the lens; folds fan out from the hand, the hem whips."""
    _cover(X, t, "silk_sweep")


def ball_flood(X, t):
    """彩球淹没 Ball Flood: a floor drives a packed pile of balls up to the lens, opens, and they drop out of the frame."""
    _cover(X, t, "ball_flood")


def blast_doors(X, t):
    """机械闸门 Blast Doors: two armoured doors slam shut tooth into tooth, the wheel locks and unlocks, steam, they part."""
    _cover(X, t, "blast_doors", sections=("turned", "vol"))


def paper_storm(X, t):
    """纸片风暴 Paper Storm: printed sheets fly at the lens, the last one slaps flat onto it and is blown off."""
    _cover(X, t, "paper_storm")


def ring_portal(X, t):
    """圆环穿越 Ring Portal: a turned steel ring settles before the page, the next beat inside it; the camera goes through."""
    _cover(X, t, "ring_portal", JS_RING, overlap=True, sections=("turned", "ring_math"), shared=("ring_math",))


TRS = {"silk_sweep": silk_sweep, "ball_flood": ball_flood, "blast_doors": blast_doors, "paper_storm": paper_storm, "ring_portal": ring_portal}
FX = {}
