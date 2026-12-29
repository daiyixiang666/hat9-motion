"""fx8 sim · simulated matter (engine: h9/stage3d.py, scenes and solvers: runtime/fx8_sim.js, guide: references/stage3d.md).

silk_unveil    a real sheet of silk lies over a word, a number or the user's picture; a breath of air presses it against the
               shape, then one corner is pulled past the camera and the object stands in the light
slab_shatter   a false sentence cut into a thick glass plate; the true one breaks through it from behind as solid type, time
               almost stops, the camera walks round the pieces, then everything rains down and the truth stands alone
ball_pour      thousands of small glossy balls pour into a hollow glass number until it is full (or full to a share), some miss,
               bounce and roll towards the viewer
domino_run     rows of dominoes run along a curve and knock over slabs that carry the causes; the last, giant slab falls flat
               and shows the consequence
ferrofluid     black magnetic liquid in a dish: its spikes follow the loudness of the recorded narration, close in as a ring, then
               the number rises out of it and the liquid runs off
jelly_drop     letters of clear jelly fall in one by one, squash, stick, push each other and wobble to rest with light inside
"""
import importlib.util
import itertools
import pathlib
import re
import sys

if "h9fx__fx2" not in sys.modules:
    _s = importlib.util.spec_from_file_location("h9fx__fx2", pathlib.Path(__file__).with_name("_fx2.py"))
    sys.modules["h9fx__fx2"] = importlib.util.module_from_spec(_s)
    _s.loader.exec_module(sys.modules["h9fx__fx2"])
A = sys.modules["h9fx__fx2"]
K = A.K
AV = A.load("_av")
from h9 import aefx
from h9 import fit as FT
from h9 import stage3d

RUNTIME = pathlib.Path(__file__).resolve().parents[3] / "runtime" / "fx8_sim.js"
CSS = r"""
.p8-lab { position:absolute; font-family:var(--f-display); font-weight:900; line-height:1.18; color:var(--fg); white-space:nowrap; }
.p8-lab .sl { display:block; }
"""


# ------------------------------------------------------------------------------------------------ shared small parts
def _err(fx, msg):
    raise SystemExit(f"{fx}：{msg}")


def _word(fx, p, key="text", cjk=4, other=6):
    """the characters to build: 1–`cjk` Chinese characters or up to `other` digits / letters."""
    raw = p.get(key)
    if raw is None or not str(raw).strip():
        _err(fx, f"缺少 `{key}`：1–{cjk} 个汉字，或最多 {other} 个数字 / 字母")
    s = re.sub(r"\s+", "", str(raw))
    wide = sum(1 for c in s if ord(c) >= 0x2e80)
    if wide + (len(s) - wide) * cjk / other > cjk + 1e-6:
        _err(fx, f"`{key}`「{s}」太长：最多 {cjk} 个汉字或 {other} 个数字 / 字母，把其余的话放进 `label`")
    return s


def _dark(X, p):
    """is the page of this beat dark? (the same measure the engine uses)"""
    c = str(stage3d.tokens(X, p).get("bg", "#ffffff")).lstrip("#")
    if len(c) < 6 or not re.match(r"[0-9a-fA-F]{6}", c):
        return False
    r, g, b = ((int(c[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b < 0.18


def _color(fx, p, key="color"):
    v = p.get(key)
    if v in (None, ""):
        return None
    if not re.match(r"#[0-9a-fA-F]{6}$|rgb", str(v)):
        _err(fx, f"`{key}` 要写成 \"#rrggbb\"，收到 {v!r}")
    return str(v)


def _colors(fx, p, most):
    colors = FT.as_list(p.get("colors")) or None
    if colors:
        if len(colors) > most:
            _err(fx, f"`colors` 最多 {most} 个颜色，收到 {len(colors)} 个")
        for c in colors:
            if not re.match(r"#[0-9a-fA-F]{6}$", str(c)):
                _err(fx, f"`colors` 里要写 \"#rrggbb\"，收到 {c!r}")
    return colors


def _hit(X, p, t, d, say, share, lo, hi_back=1.0, cap=2.8):
    """the landing, in seconds inside the beat: `cue` ("@词" or seconds), else when the narration says it, else share of the beat."""
    dflt = t + max(lo, min(d * share, cap))
    v = p.get("cue") if p.get("cue") is not None else p.get("at")
    if v is None and say:
        try:
            s = X.spoken_at(str(say), t, t + d)
        except Exception:  # noqa: BLE001
            s = None
        if s is not None:
            dflt = s
    land = K.U.when(X, v, t, dflt) - t
    return max(lo, min(land, max(lo, d - hi_back)))


def _label(X, cid, t, p, at, key="label", max_lines=2, big=None, bottom=None, out=None, cfg=None, share=0.62):
    """page text above the object (or, with bottom=, standing on that line): one or two lines, readable on a phone → html."""
    text = str(p.get(key) or "").strip()
    if not text:
        return ""
    X.css("fx-p8", CSS)
    f = A.frame(X, p)
    size, small = big or ((92, 52) if X.portrait else (64, 38))
    w = min(f["w"], X.W - 128 if X.portrait else X.W * share)
    ft = FT.fit_text(text, w, size * 2.6, size, small, lh=1.18, max_lines=max_lines)
    top = max(f["y0"], 204) + (58 if p.get("line") else 0) if X.portrait else f["y0"] + (22 if p.get("line") else 0)      # below the page header
    if bottom is not None:
        top = bottom - len(ft.lines) * ft.px * 1.18
    if cfg is not None:
        cfg["lab"] = round(top + len(ft.lines) * ft.px * 1.18)      # the scene keeps its object below this line
    lines = "".join(f'<span class="sl">{K.hl_html(X, ln)}</span>' for ln in ft.lines)
    eid = f"{cid}-{key}"
    X.tw(f'tl.fromTo("#{eid} .sl", {{clipPath:"inset(0 100% 0 0)", x:-22}}, {{clipPath:"inset(0 -3% 0 0)", x:0, duration:0.55, ease:"power3.out", stagger:0.1, immediateRender:true}}, {t + at:.3f});')
    if out is not None:
        X.tw(f'tl.to("#{eid}", {{opacity:0, duration:0.3, ease:"power2.in"}}, {t + out:.3f});')
    return f'<div class="p8-lab" id="{eid}" data-at="{t + at:.2f}" style="left:{f["x0"]:.0f}px; top:{top:.0f}px; font-size:{ft.px:.0f}px">{lines}</div>'


def _scene(X, cid, t, d, name, **kw):
    """one beat whose scene lives in runtime/fx8_sim.js; the file is put into the page once."""
    stage3d.setup(X)
    if not getattr(X, "_h9sim", False):
        X._h9sim = True
        X.extra_body += "<script>" + RUNTIME.read_text(encoding="utf-8") + "</script>"
    kw["p"] = {k: v for k, v in kw["p"].items() if k not in ("label", "ref")}      # the label is set here, not by the shared tag
    stage3d.scene(X, cid, t, d, js=f"return H9SIM.{name}(S, cfg, THREE);", **kw)


# ================================================================================================ silk_unveil
MATS = ("gold", "chrome", "copper", "ceramic", "lacquer", "marble", "brushed_gold", "accent")


def silk_unveil(X, cid, t, d, p):
    """text (1–4 汉字 / ≤ 6 数字) 或 image · color (丝绸) · material (物体) · label · side (left|right) · cue"""
    fx = "silk_unveil"
    img = p.get("image") or p.get("media")
    if isinstance(img, dict):
        img = img.get("src")
    text = "" if img else _word(fx, p)
    if img and re.search(r"\.(mp4|mov|webm|m4v|mkv)$", str(img), re.I):
        _err(fx, "`image` 只收图片；视频请用别的效果")
    wide = sum(1 for c in text if ord(c) >= 0x2e80)
    rows = text[:2] + "\n" + text[2:] if X.portrait and wide == 4 else text
    if d < 3.2:
        _err(fx, f"这一拍只有 {d:.1f} 秒，揭幕至少要 3.2 秒")
    hit = _hit(X, p, t, d, text, 0.45, 1.7, 1.2)
    cfg = {"text": rows, "cjk": wide > 0, "image": bool(img), "color": _color(fx, p), "mat": A.choice(fx, p, "material", MATS, "gold"),
           "side": -1 if A.choice(fx, p, "side", ("left", "right"), "right") == "left" else 1}
    _scene(X, cid, t, d, "silk", cfg=cfg, text=text, images={"media": img} if img else None, cues={"hit": hit},
           inner=_label(X, cid, t, p, hit + 0.12, cfg=cfg), p=p)
    X.sfx(t + 0.15, "whoosh_soft", 0.35)
    X.sfx(t + max(0.4, hit - 0.75), "whoosh_deep", 0.7)
    X.sfx(t + hit, "bell", 0.65, at="hit")


# ================================================================================================ slab_shatter
def _lines(s, w, h, lh=1.1, most=4):
    """a sentence as the lines that let it stand biggest in a box w × h; breaks between words, \n or | in the text decides itself."""
    if re.search(r"[\n|]", s):
        return [x.strip() for x in re.split(r"[\n|]", s) if x.strip()]

    def width(x):
        return sum(1.0 if ord(c) >= 0x2e80 else 0.58 for c in x)

    toks = FT.tokens(s)      # a number stays with its unit, 辞职 with its 了
    if len(s) == 4 and all(ord(c) >= 0x2e80 for c in s):
        toks = [s[:2], s[2:]]      # 四个字总是两两成行
    best = (0.0, [s])
    for rows in range(1, min(most, len(toks)) + 1):
        for cut in itertools.combinations(range(1, len(toks)), rows - 1):
            ends = [0, *cut, len(toks)]
            lines = ["".join(toks[ends[i]:ends[i + 1]]).strip() for i in range(rows)]
            widths = [width(x) for x in lines]
            size = min(w / max(widths), h / (1 + (rows - 1) * lh)) * (1 - 0.06 * (max(widths) - min(widths)) / max(widths)) * (1 - 0.02 * rows)
            if size > best[0]:
                best = (size, lines)
    return best[1]


def slab_shatter(X, cid, t, d, p):
    """wrong (≤ 16 字) · right (≤ 12 字) · note · material · cue"""
    fx = "slab_shatter"
    wrong, right = (re.sub(r"[ \t]+", " ", str(p.get(k) or "")).strip() for k in ("wrong", "right"))
    if not wrong or not right:
        _err(fx, "`wrong`（错误的说法，刻在玻璃上）和 `right`（正确的说法，撞出来的那一句）都要写")
    if len(re.sub(r"[\n|]", "", wrong)) > 16:
        _err(fx, f"`wrong` 最多 16 个字，现在 {len(wrong)} 个；其余的话放进 `note`")
    if len(re.sub(r"[\n|]", "", right)) > 12:
        _err(fx, f"`right` 最多 12 个字，现在 {len(right)} 个；其余的话放进 `note`")
    if d < 3.9:
        _err(fx, f"这一拍只有 {d:.1f} 秒，撞碎、停顿、落定至少要 3.9 秒")
    V = X.portrait
    hit = _hit(X, p, t, d, right, 0.32, 1.1, 1.9, cap=2.4)
    cfg = {"wrong": _lines(wrong, *((1.8, 1.8) if V else (3.3, 1.35))), "right": _lines(right, *((2.1, 1.4) if V else (3.1, 1.3))), "mat": A.choice(fx, p, "material", MATS, "gold" if _dark(X, p) else "accent"), "yaw": 34, "cap": aefx.captioned(X, p)}
    stop, span = 0.075, max(1.2, min(d * 0.32, 2.1))
    t2 = min(hit + stop + span, max(hit + stop + 0.55, d - 1.75))      # the same clock as SIM.slab: from here on everything rains down
    _scene(X, cid, t, d, "slab", cfg=cfg, text=wrong + right, cues={"hit": hit}, inner=_label(X, cid, t, p, t2 + 0.7, key="note"), p=p)
    X.sfx(t + max(0.0, hit - 0.9), "riser", 0.5)
    X.sfx(t + hit, "glass", 0.9, at="hit")
    X.sfx(t + hit + 0.05, "whoosh_deep", 0.5)
    X.sfx(t + t2 + 0.55, "slam", 0.8, at="hit")


# ================================================================================================ ball_pour
def ball_pour(X, cid, t, d, p):
    """text (≤ 4 数字 / 2 汉字) · fill (0–1) · colors (1–5) · label · cue"""
    fx = "ball_pour"
    text = _word(fx, p, cjk=2, other=5)
    if d < 3.4:
        _err(fx, f"这一拍只有 {d:.1f} 秒，倒满至少要 3.4 秒")
    fill = p.get("fill", 1)
    if isinstance(fill, str) and fill.strip().endswith("%"):
        fill = float(fill.strip()[:-1]) / 100
    try:
        fill = float(fill)
    except (TypeError, ValueError):
        _err(fx, f"`fill` 要写成 0–1 之间的数（装到几成），收到 {p.get('fill')!r}")
    if not 0.04 <= fill <= 1:
        _err(fx, f"`fill` 要在 0.04 和 1 之间，收到 {fill:g}")
    colors = _colors(fx, p, 5)
    hit = _hit(X, p, t, d, text, 0.58, 2.0, 0.9, cap=3.6)
    cfg = {"text": text, "fill": fill, "colors": colors, "cjk": any(ord(c) >= 0x2e80 for c in text), "debug": bool(p.get("debug"))}
    _scene(X, cid, t, d, "pour", cfg=cfg, text=text, cues={"hit": hit}, inner=_label(X, cid, t, p, hit + 0.1, cfg=cfg), p=p)
    X.sfx(t + 0.05, "whoosh_soft", 0.3)
    n = max(3, int((hit - 0.5) / 0.32))
    for k in range(n):
        X.sfx(t + 0.2 + k * (hit - 0.6) / n, ("tap_1", "tick", "tap_2", "tick_3")[k % 4], 0.16)
    X.sfx(t + hit, "bell" if fill >= 0.999 else "hit", 0.6, at="hit")


# ================================================================================================ domino_run
def domino_run(X, cid, t, d, p):
    """chain [1–5 个原因，每个 ≤ 8 字] · result (≤ 12 字) · label · start · cue"""
    fx = "domino_run"
    chain = [re.sub(r"[ \t]+", " ", str(x)).strip() for x in FT.as_list(p.get("chain") if p.get("chain") is not None else p.get("items"))]
    chain = [x for x in chain if x]
    result = re.sub(r"[ \t]+", " ", str(p.get("result") or "")).strip()
    if not chain or not result:
        _err(fx, "`chain`（一串原因，1–5 个）和 `result`（最后倒下的那一块写什么）都要写")
    if len(chain) > 5:
        _err(fx, f"`chain` 最多 5 个原因，现在 {len(chain)} 个；合并几个，或者拆成两拍")
    for x in chain:
        if len(re.sub(r"[\n|]", "", x)) > 8:
            _err(fx, f"`chain` 里「{x}」太长：每个原因最多 8 个字")
    if len(re.sub(r"[\n|]", "", result)) > 12:
        _err(fx, f"`result` 最多 12 个字，现在 {len(result)} 个")
    need = 3.0 + 1.0 * len(chain)
    if d < need:
        _err(fx, f"{len(chain)} 个原因至少要 {need:.1f} 秒，这一拍只有 {d:.1f} 秒：减少原因或加长这一拍")
    V = X.portrait
    hit = _hit(X, p, t, d, result, 0.8, need - 1.4, 1.1, cap=11.0)
    start = 0.3
    if p.get("start") is not None:
        start = max(0.0, min(K.U.when(X, p["start"], t, t + 0.3) - t, hit - (need - 1.7)))
    cfg = {"chain": [_lines(x, *((1.0, 0.99) if V else (1.47, 0.82)), most=3) for x in chain], "result": _lines(result, *((1.81, 2.08) if V else (3.1, 1.56))), "debug": bool(p.get("debug"))}
    _scene(X, cid, t, d, "domino", cfg=cfg, text="".join(chain) + result + "?", cues={"hit": hit, "start": start}, inner=_label(X, cid, t, p, hit + 0.35, bottom=1300 if V else None, big=(64, 44) if V else (56, 38), share=0.34), p=p)
    n = len(chain)
    X.sfx(t + start, "tap_1", 0.4, at="hit")
    # the same clock as SIM.domino: rows of small ones (0.044 s each), a plate needs 0.62–0.66 s to reach the next row, the wall 0.89–0.96 s to land
    tau, touch, land, wall, least = (0.112 / 2.55, 0.658, 0.694, 0.963, 20) if V else (0.112 / 2.55, 0.623, 0.654, 0.885, 17)
    row = min(60, max(least, round((hit - start - n * touch - wall) / tau / (n + 1.6)))) * tau
    k0 = (hit - start) / (n * (row + touch) + 1.6 * row + wall)
    for k in range(n + 1):
        for j in range(4):
            X.sfx(t + start + k0 * k * (row + touch) + 0.06 + j * 0.07, ("tick", "tick_2", "tick_3", "tick_4")[j], 0.2)
        if k < n:
            X.sfx(t + start + k0 * (k * (row + touch) + row + land), "hit", 0.45, at="hit")
    X.sfx(t + hit, "slam", 0.85, at="hit")


# ================================================================================================ ferrofluid
def _voice_level(X, t, d, n):
    """loudness of the film's own recording under this beat, n values 0–1 (None without a recording)."""
    meta = X.v.get("meta", {})
    if not meta.get("voice"):
        return None
    f = X.out / X.asset(meta["voice"], "audio")
    if meta.get("gaps") and f.with_name(f.stem + "_gaps.wav").exists():
        f = f.with_name(f.stem + "_gaps.wav")
    lead = float(meta.get("lead") or 0)
    a, b = t - lead, t + d - lead
    if b <= 0.1:
        return None
    m = max(2, round(n * (b - max(0.0, a)) / d))
    v = AV.peaks(X, f, max(0.0, a), b, m)
    # a sentence spoken softly must move the liquid too: every value is measured against the loudest sound within a second of it
    # (but never against less than a third of the usual loudness, so that a pause stays a pause)
    usual = sorted(v)[int(0.9 * (m - 1))] or 1.0
    reach = max(1, round(m / max(0.1, b - max(0.0, a))))
    out = []
    for i in range(m):
        near = max(v[max(0, i - reach):i + reach + 1])
        out.append(min(1.0, 0.92 * v[i] / max(near, 0.34 * usual)))
    return [0.0] * (n - m) + out


def ferrofluid(X, cid, t, d, p):
    """text (≤ 5 数字 / 2 汉字) · level ("auto" 或 0–1 的列表) · label · material · cue"""
    fx = "ferrofluid"
    text = _word(fx, p, cjk=2, other=5)
    if d < 3.4:
        _err(fx, f"这一拍只有 {d:.1f} 秒，尖峰、收拢、升起至少要 3.4 秒")
    hit = _hit(X, p, t, d, text, 0.62, 2.3, 0.9, cap=4.2)
    lv = p.get("level", "auto")
    if lv in (None, "", "auto"):
        level = _voice_level(X, t, d, max(8, round(d * 24))) or [0.42 + 0.5 * (1 - (1 - min(1.0, k / 11)) ** 2) for k in range(18)]      # no recording: one slow swell, not a pulse
    else:
        lv = lv if isinstance(lv, (list, tuple)) else [lv]
        try:
            level = [float(v) for v in lv]
        except (TypeError, ValueError):
            _err(fx, f"`level` 要写成 \"auto\" 或一串 0–1 的数，收到 {p.get('level')!r}")
        if not level or min(level) < 0 or max(level) > 1:
            _err(fx, "`level` 里的每个数都要在 0 和 1 之间")
    cfg = {"text": text, "level": [round(v, 3) for v in level], "cjk": any(ord(c) >= 0x2e80 for c in text), "mat": A.choice(fx, p, "material", MATS, "gold")}
    _scene(X, cid, t, d, "ferro", cfg=cfg, text=text, cues={"hit": hit}, inner=_label(X, cid, t, p, hit + 0.12, cfg=cfg), p=p)
    X.sfx(t + 0.05, "whoosh_soft_2", 0.3)
    X.sfx(t + max(0.2, hit - 1.0), "riser", 0.45)
    X.sfx(t + hit, "hit_2", 0.6, at="hit")


# ================================================================================================ jelly_drop
def jelly_drop(X, cid, t, d, p):
    """text (1–4 汉字 / ≤ 6 数字、字母) · colors (1–6) · sugar (some|all|none) · label · cue"""
    fx = "jelly_drop"
    text = _word(fx, p, cjk=4, other=6)
    if d < 3.2:
        _err(fx, f"这一拍只有 {d:.1f} 秒，落下、挤压、晃停至少要 3.2 秒")
    colors = _colors(fx, p, 6)
    wide = sum(1 for c in text if ord(c) >= 0x2e80)
    two = X.portrait and wide == 4 and len(text) == 4      # 竖屏四个字两行两列，两行同时落下（先落下面一行就会倒着读）；三个字以内一行，从左到右落
    rows = [text[:2], text[2:]] if two else [text]
    hit = _hit(X, p, t, d, text, 0.1, 0.7, 1.7, cap=0.7) if two else _hit(X, p, t, d, text, 0.45, 0.45 + 0.3 * (len(text) - 1), 1.7, cap=0.8 + 0.5 * len(text))
    cfg = {"rows": rows, "colors": colors, "sugar": A.choice(fx, p, "sugar", ("some", "all", "none"), "some"), "cjk": wide > 0, "debug": bool(p.get("debug"))}
    _scene(X, cid, t, d, "jelly", cfg=cfg, text=text, cues={"hit": hit}, inner=_label(X, cid, t, p, hit + 0.12, cfg=cfg), p=p)
    n = len(text)
    for k in range(0 if two else n - 1):
        X.sfx(t + 0.12 + (hit - 0.12) * (k / max(1, n - 1)) ** 0.92, ("pop_2", "pop_3", "pop_4")[k % 3], 0.4, at="hit")
    if two:
        X.sfx(t + hit - 0.12, "pop_3", 0.45, at="hit")
    X.sfx(t + hit, "boing", 0.55, at="hit")


FX = {"silk_unveil": silk_unveil, "slab_shatter": slab_shatter, "ball_pour": ball_pour, "domino_run": domino_run, "ferrofluid": ferrofluid,
      "jelly_drop": jelly_drop}
