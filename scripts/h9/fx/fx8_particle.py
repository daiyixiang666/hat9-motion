"""fx8 particle · grains, fluids and fibres in real 3D (engine: h9/stage3d.py, guide: references/stage3d.md).

ink_drop       ink runs into clear water, rolls into mushrooms, two colours meet, and the cloud gathers into the word
photo_cloud    a photo comes apart into half a million grains, the camera flies through them into the next photo
swarm_morph    grains stream from one solid shape to the next: word, number, icon, own SVG path
paper_burn     a printed sheet catches fire at one corner, curls and flakes away from the sheet that lies under it
thread_weave   thousands of threads stream in and pull taut: a word, or a line through true values
snow_globe     a glass globe is shaken; the camera goes in while the flakes settle and the windows light up

The scene code lives in runtime/fx8_particle.js ("//# name" sections: one shared "lib" and one body per effect). This file
reads and checks the parameters, places page text and sound. All effects land on `cue` and depend only on the time in the beat.
"""
import importlib.util
import math
import os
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
from h9 import stage3d

CSS = r"""
.p8-lab { position:absolute; font-family:var(--f-display); font-weight:900; line-height:1.18; color:var(--fg); white-space:nowrap;
  text-shadow:0 0 6px var(--p8g, var(--bg)), 0 0 14px var(--p8g, var(--bg)), 0 0 30px var(--p8g, var(--bg)); }
.p8-lab .sl { display:block; }
"""


# ------------------------------------------------------------------------------------------------ shared small parts
def _js(name):
    """the shared part + one scene body out of runtime/fx8_particle.js."""
    parts = re.split(r"^//# (\w+)[^\n]*\n", (stage3d.ROOT / "runtime" / "fx8_particle.js").read_text(encoding="utf-8"), flags=re.M)
    body = dict(zip(parts[1::2], parts[2::2]))
    return body["lib"] + body[name]


def _path(v):
    """a media path as written in the script: "$H9_MEDIA/…" and "~" are allowed."""
    return os.path.expandvars(os.path.expanduser(str(v).strip()))


def _err(fx, msg):
    raise SystemExit(f"{fx}：{msg}")


def _word(fx, p, key="text", cjk=4, other=6):
    """the characters to build: 1–`cjk` Chinese characters or up to `other` digits / letters."""
    raw = p.get(key)
    if raw is None or not str(raw).strip():
        _err(fx, f"缺少 `{key}`：1–{cjk} 个汉字，或最多 {other} 个数字 / 字母")
    s = re.sub(r"\s+", "", str(raw))
    wide = sum(1 for c in s if ord(c) >= 0x2e80)
    marks = sum(1 for c in s if c in ",.:")                 # the separators of a number are narrow: 999,999 counts as six
    if wide + (len(s) - wide - marks) * cjk / other > cjk + 1e-6 or marks > 2:
        _err(fx, f"`{key}`「{s}」太长：最多 {cjk} 个汉字或 {other} 个数字 / 字母（逗号、小数点不算），把其余的话放进 `label`")
    return s


def _hit(X, p, t, d, say, share, lo, hi_back=1.0, cap=2.6):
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


def _label_box(X, p, text):
    """the label set in its place → (fitted text, left, top, bottom); bottom is 0 without a label."""
    f = A.frame(X, p)
    top = max(f["y0"], 204) + 26 if X.portrait else f["y0"]           # 9:16: clear of the page's own top row
    if not text:
        return None, f["x0"], top, 0
    big, small = (92, 52) if X.portrait else (64, 38)
    w = min(f["w"], X.W - 128 if X.portrait else X.W * 0.62)
    ft = FT.fit_text(text, w, big * 2.6, big, small, lh=1.18, max_lines=2)
    return ft, f["x0"], top, top + ft.px * 1.18 * len(ft.lines)


def _band(X, bottom):
    """the free height for the subject under a label that ends at `bottom`: [top, end] as shares of the picture height."""
    lo, hi = (max(290, bottom + 44), 1360) if X.portrait else (max(150, bottom + 36), 950)
    H = 1920 if X.portrait else 1080
    return [round(lo / H, 4), round(hi / H, 4)]


def _label(X, cid, t, p, at, key="label", top=None, color=None, ground=None):
    """page text above the object: one or two lines, big enough to read on a phone."""
    text = str(p.get(key) or "").strip()
    if not text:
        return ""
    X.css("fx-p8", CSS)
    ft, x0, y, _ = _label_box(X, p, text)
    y = top if top is not None else y
    lines = "".join(f'<span class="sl">{K.hl_html(X, ln)}</span>' for ln in ft.lines)
    X.tw(f'tl.fromTo("#{cid} .p8-lab .sl", {{clipPath:"inset(0 100% 0 0)", x:-22}}, {{clipPath:"inset(0 -3% 0 0)", x:0, duration:0.55, ease:"power3.out", stagger:0.1, immediateRender:true}}, {t + at:.3f});')
    ink = (f"; color:{color}" if color else "") + (f"; --p8g:{ground}" if ground else "")
    return f'<div class="p8-lab" style="left:{x0:.0f}px; top:{y:.0f}px; font-size:{ft.px:.0f}px{ink}">{lines}</div>'


def _foot(X, cid, ink="var(--fg)", ground="var(--bg)", plate=False):
    """the page's small print (note, source, show name) over a moving picture: full text colour with a halo in the page
    colour, as captions have. plate: the picture is bright in every style (paper, snow, a photo), so the words get a small plate."""
    halo = ", ".join([f"0 0 3px {ground}"] * 4 + [f"0 0 9px {ground}"] * 4 + [f"0 0 18px {ground}"] * 2)
    css = f"#{cid}c .ft {{ color:{ink}; opacity:1; text-shadow:{halo}; }}"
    if plate:
        css += (f"\n#{cid}c .ft > div:not(:empty), #{cid}c .rk .kl, #{cid}c .rk .kc {{ color:{ink}; text-shadow:none; padding:3px 10px;"
                f" background:color-mix(in srgb, {ground} 86%, transparent); }}")
    X.css(f"fx-p8foot-{cid}", css)


def _colors(fx, p, n=2):
    v = p.get("colors") or []
    v = [v] if isinstance(v, str) else list(v)
    if len(v) > n:
        _err(fx, f"`colors` 最多 {n} 个颜色")
    for c in v:
        if not re.fullmatch(r"#[0-9a-fA-F]{3,8}|rgba?\([^)]*\)|[a-zA-Z]+", str(c).strip()):
            _err(fx, f"`colors` 里的「{c}」不是颜色，写成 #rrggbb")
    return [str(c).strip() for c in v]


def _lum(css):
    m = re.fullmatch(r"#([0-9a-fA-F]{6})", str(css).strip())
    if not m:
        return 1.0 if str(css).startswith("#f") else 0.5
    r, g, b = (int(m.group(1)[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return 0.2126 * r ** 2.2 + 0.7152 * g ** 2.2 + 0.0722 * b ** 2.2


# ================================================================================================ ink_drop
def ink_drop(X, cid, t, d, p):
    """text (1–4 汉字 / ≤ 6 数字) · label · colors [a, b] · ground auto|white|dark · cue"""
    fx = "ink_drop"
    text = _word(fx, p)
    ground = A.choice(fx, p, "ground", ("auto", "white", "dark"), "auto")
    colors = _colors(fx, p)
    P = X.portrait
    wide = sum(1 for c in text if ord(c) >= 0x2e80)
    rows = text
    if P and wide == len(text) and len(text) in (3, 4):
        rows = text[:2] + "\n" + text[2:]
    ems = max(sum(1.0 if ord(c) >= 0x2e80 else 0.62 for c in r) for r in rows.split("\n"))
    size = min(1.03 if P else 1.32, (2.06 if P else 3.1) / ems)
    hit = _hit(X, p, t, d, text, 0.55, 2.9, 1.2, 3.8)
    page = X.S["tokens"].get("bg", "#ffffff")
    is_dark = _lum(page) < 0.18 if ground == "auto" else ground == "dark"
    tall = 1.0 if "\n" in rows else (1.75 if P else 1.2) if wide == 0 else (1.2 if P else 1.0)
    cfg = {"text": rows, "size": round(size, 4), "stretch": tall, "y": 0.14 if P else -0.1, "ground": "dark" if is_dark else "white", "colors": colors}
    if P and "\n" in rows:                                    # two rows: fitted between the label and the platform's own text
        lo, hi = _band(X, _label_box(X, p, str(p.get("label") or "").strip())[3])
        cfg["size"] = round(min(size, (hi - lo) * 1920 / 480 / 2.13), 4)
        cfg["y"] = round((0.5 - (lo + hi) / 2) * 1920 / 480, 4)
    if ground == "white" and _lum(page) < 0.18:
        cfg["page"] = "#f3f5f5"
    if ground == "dark" and _lum(page) >= 0.18:
        cfg["page"] = "#0a0c10"
    # x, z, radius, start, seconds, speed, which ink — four runs of ink, two of them already under way when the picture opens
    cfg["pre"] = 1.7
    cfg["streams"] = ([[-0.44, 0.05, 0.135, -1.7, 1.6, 1.9, 0], [0.48, -0.12, 0.125, -1.2, 1.7, 1.9, 1], [0.03, 0.42, 0.06, 0.1, 1.0, 1.5, 0], [0.86, -0.5, 0.08, 0.3, 1.0, 1.3, 1]] if P else
                      [[-0.95, 0.05, 0.12, -1.7, 1.6, 1.0, 0], [0.85, -0.12, 0.12, -1.2, 1.7, 1.0, 1], [-0.12, 0.42, 0.06, 0.0, 0.9, 1.1, 0], [1.6, -0.45, 0.08, 0.3, 0.9, 1.0, 1]])
    ink = "#f4f1ea" if is_dark and _lum(page) >= 0.18 else "#14181b" if not is_dark and _lum(page) < 0.18 else None
    _foot(X, cid, ink or "var(--fg)", cfg.get("page", "var(--bg)"))
    stage3d.scene(X, cid, t, d, js=_js(fx), cfg=cfg, text=text, cues={"hit": hit}, inner=_label(X, cid, t, p, 0.3, color=ink, ground=cfg.get("page")), p=p)
    X.sfx(t + 0.05, "whoosh_soft", 0.4)
    X.sfx(t + hit, "bell", 0.5, at="hit")


# ================================================================================================ photo_cloud
def _strs(v):
    if v is None:
        return []
    return [v] if isinstance(v, (str, dict)) else list(v)


def photo_cloud(X, cid, t, d, p):
    """images [1–3 of path | {src, focus, caption, depth}] · captions · depth 0–2 · cue"""
    fx = "photo_cloud"
    raw = _strs(p.get("images") or p.get("image"))
    if not raw:
        _err(fx, "缺少 `images`：1–3 张照片的路径")
    if len(raw) > 3:
        _err(fx, f"`images` 最多 3 张，现在是 {len(raw)} 张，拆成两拍")
    caps = [str(c or "").strip() for c in _strs(p.get("captions") or p.get("caption"))]
    photos, images = [], {}
    for i, it in enumerate(raw):
        row = dict(it) if isinstance(it, dict) else {"src": it}
        if not row.get("src"):
            _err(fx, f"`images` 第 {i + 1} 张没有 `src`")
        images[f"p{i}"] = _path(row["src"])
        if row.get("depth"):
            images[f"d{i}"] = _path(row["depth"])
        f = row.get("focus") or [0.5, 0.5]
        if not (isinstance(f, (list, tuple)) and len(f) == 2 and all(isinstance(v, (int, float)) and 0 <= v <= 1 for v in f)):
            _err(fx, f"`focus` 要写成 [x, y]，每个数在 0–1 之间，现在是 {f!r}")
        photos.append({"focus": [float(f[0]), float(f[1])]})
        if row.get("caption"):
            caps += [""] * (i + 1 - len(caps))
            caps[i] = str(row["caption"]).strip()
    legs = max(1, len(raw) - 1)
    say = next((c for c in reversed(caps) if c), "")
    last = _hit(X, p, t, d, say, 0.66 if legs == 1 else 0.8, 1.9 * legs + 0.2, 0.9, 8.0)
    hold = 0.45 if legs > 1 else 0.0
    first = max(0.35, min(1.6, last - 2.7 * legs - hold * (legs - 1)))      # the first photo rests long enough to be read
    each = (last - first - hold * (legs - 1)) / legs
    starts = [first + k * (each + hold) for k in range(legs)]
    hits = [s + each for s in starts]
    cfg = {"photos": photos, "starts": [round(v, 3) for v in starts], "hits": [round(v, 3) for v in hits], "hold": hold, "gap": 15.5,
           "depth": A.number(fx, p, "depth", 1.0, 0.2, 2.0)}
    inner = _captions(X, cid, t, d, caps, [0.0] + hits, starts + [d])
    _foot(X, cid, plate=True)
    stage3d.scene(X, cid, t, d, js=_js(fx), cfg=cfg, images=images, cues={"hit": last}, inner=inner, p=p)
    for s, h in zip(starts, hits):
        X.sfx(t + s, "whoosh_soft", 0.7)
        X.sfx(t + h, "thud", 0.5, at="hit")


CAP_CSS = """
.p8-cap { position:absolute; font-family:var(--f-display); font-weight:900; line-height:1.2; color:var(--fg); background:var(--bg); white-space:nowrap; }
"""


def _captions(X, cid, t, d, caps, on, off):
    """one plate of text per picture, in the style's own page colours, readable on any photo."""
    if not any(caps):
        return ""
    X.css("fx-p8cap", CAP_CSS)
    out = ""
    for i, c in enumerate(caps[:len(on)]):
        if not c:
            continue
        big, small, w = (92, 54, X.W - 200) if X.portrait else (64, 40, X.W * 0.6)
        ft = FT.fit_text(c, w, big * 2.6, big, small, lh=1.2, max_lines=2)
        pad = round(ft.px * 0.32)
        h = ft.px * 1.2 * len(ft.lines) + pad * 1.5
        y = 1330 - h if X.portrait else X.H - 190 - h
        out += (f'<div class="p8-cap c{i}" style="left:{64 if X.portrait else 110}px; top:{y:.0f}px; font-size:{ft.px:.0f}px; padding:{pad * 0.7:.0f}px {pad}px {pad * 0.8:.0f}px">'
                + "<br>".join(K.hl_html(X, ln) for ln in ft.lines) + "</div>")
        a = t + on[i] + (-0.05 if i else 0.25 if off[0] > 1.3 else 0.0)       # an early take-off: the first plate comes at once
        X.tw(f'tl.fromTo("#{cid} .p8-cap.c{i}", {{clipPath:"inset(0 100% 0 0)"}}, {{clipPath:"inset(0 0% 0 0)", duration:0.5, ease:"power3.out", immediateRender:true}}, {a:.3f});')
        if i:                                                 # the plates share one place: only the current one exists on the page
            X.tw(f'tl.fromTo("#{cid} .p8-cap.c{i}", {{autoAlpha:0}}, {{autoAlpha:1, duration:0.001, immediateRender:true}}, {a:.3f});')
        if off[i] < d - 0.05:
            X.tw(f'tl.to("#{cid} .p8-cap.c{i}", {{autoAlpha:0, duration:0.001}}, {t + off[i] + 0.23:.3f});')
            X.tw(f'tl.to("#{cid} .p8-cap.c{i}", {{clipPath:"inset(0 0% 0 100%)", duration:0.32, ease:"power2.in"}}, {t + off[i] - 0.1:.3f});')
    return out


# ================================================================================================ swarm_morph
ICONS = {   # simple filled signs, drawn for this file, all in a 0 0 100 100 box (evenodd)
    "heart": "M50 90C20 66 6 50 6 32C6 18 17 8 30 8C39 8 46 13 50 20C54 13 61 8 70 8C83 8 94 18 94 32C94 50 80 66 50 90Z",
    "star": "M50 5L63 36L96 39L71 61L79 94L50 76L21 94L29 61L4 39L37 36Z",
    "play": "M50 4A46 46 0 1 1 49.9 4ZM40 28L74 50L40 72Z",
    "up": "M50 6L88 48H64V94H36V48H12Z",
    "check": "M8 54L22 38L42 58L80 14L94 28L43 86Z",
    "bulb": "M50 4C30 4 16 19 16 37C16 50 24 57 31 66L33 72H67L69 66C76 57 84 50 84 37C84 19 70 4 50 4ZM34 78H66V85H34ZM40 90H60L56 97H44Z",
    "house": "M50 6L96 46H82V92H60V62H40V92H18V46H4Z",
    "chat": "M14 10H86Q96 10 96 20V62Q96 72 86 72H50L28 92V72H14Q4 72 4 62V20Q4 10 14 10ZM26 34V43H74V34ZM26 51V60H58V51Z",
}


def _states(fx, p):
    raw = p.get("states")
    if isinstance(raw, str):
        raw = [w for w in re.split(r"[|→]", raw) if w.strip()]
    raw = list(raw or [])
    if not 2 <= len(raw) <= 4:
        _err(fx, f"`states` 要 2–4 个：文字、数字或图标，现在是 {len(raw)} 个")
    out, labels, cues = [], [], []
    for i, it in enumerate(raw):
        row = dict(it) if isinstance(it, dict) else {"text": it}
        labels.append(str(row.get("label") or "").strip())
        cues.append(row.get("cue"))
        if row.get("icon"):
            if row["icon"] not in ICONS:
                _err(fx, f"`states` 第 {i + 1} 个的 icon「{row['icon']}」没有；可用：{' / '.join(ICONS)}，或自己写 `svg` 路径")
            out.append({"svg": ICONS[row["icon"]], "vb": [0, 0, 100, 100]})
        elif row.get("svg"):
            vb = row.get("viewBox") or [0, 0, 100, 100]
            try:
                vb = [float(v) for v in (re.split(r"[ ,]+", vb.strip()) if isinstance(vb, str) else vb)]
            except (TypeError, ValueError):
                vb = []
            if len(vb) != 4 or not re.match(r"\s*[Mm]", str(row["svg"])):
                _err(fx, f"`states` 第 {i + 1} 个：`svg` 写 path 的 d（以 M 开头），`viewBox` 写四个数")
            out.append({"svg": str(row["svg"]), "vb": vb})
        else:
            out.append({"text": _word(fx, row)})
    return out, labels, cues


def swarm_morph(X, cid, t, d, p):
    """states [2–4 of text | {text|icon|svg+viewBox, label, cue}] · label · cue"""
    fx = "swarm_morph"
    states, labels, cues = _states(fx, p)
    n = len(states)
    spoken = [st.get("text", "") for st in states]
    for st in states:                                        # portrait: four characters stand two on two
        s = st.get("text", "")
        if X.portrait and len(s) in (3, 4) and all(ord(c) >= 0x2e80 for c in s):
            st["text"] = s[:2] + "\n" + s[2:]
    last = _hit(X, {**p, "cue": p["cue"] if p.get("cue") is not None else cues[-1]}, t, d, spoken[-1], 0.72, 1.7 * (n - 1) + 0.5, 0.8, 9.0)
    # one flight: every grain is in the air for `air` seconds, they leave one after the other; `late`: the last ones come in after the lock
    late, rest = 0.3, 0.35
    fly = min(1.5, (last - 0.55 - (n - 2) * (late + rest)) / (n - 1))
    locks = [0.0]
    for i in range(1, n - 1):                                 # a state in the middle lands on its own word, else at an even share
        want = _hit(X, {"cue": cues[i]}, t, d, spoken[i], last * i / (n - 1) / d, 0.0, 0.0, 9.0)
        lo = locks[-1] + fly + (0.55 if i == 1 else late + rest)
        hi = last - (n - 1 - i) * (fly + late + rest)
        locks.append(max(lo, min(want, hi)))
    locks.append(last)
    leaves = [v - fly for v in locks[1:]]
    cfg = {"states": states, "leaves": [round(v, 3) for v in leaves], "locks": [round(v, 3) for v in locks],
           "air": round(min(1.0, fly - 0.35), 3), "late": late, "grain": 0.0085}
    text = str(p.get("label") or "").strip()
    low = max(_label_box(X, p, c)[3] for c in ([text] if text else labels))
    if low:
        cfg["band"] = _band(X, low)
    inner = _label(X, cid, t, p, 0.2) if p.get("label") else _state_labels(X, cid, t, d, p, labels, leaves, locks)
    _foot(X, cid)
    stage3d.scene(X, cid, t, d, js=_js(fx), cfg=cfg, text="".join(st.get("text", "") for st in states).replace("\n", ""), cues={"hit": last}, inner=inner, p=p)
    for a, b in zip(leaves, locks[1:]):
        X.sfx(t + a, "whoosh_soft", 0.6)
        X.sfx(t + b, "tick" if b < last - 0.01 else "thud", 0.5, at="hit")


def _state_labels(X, cid, t, d, p, labels, leaves, locks):
    """one line of page text per state; it leaves with its shape and the next one comes in with the next shape."""
    if not any(labels):
        return ""
    X.css("fx-p8", CSS)
    out = ""
    for i, c in enumerate(labels):
        if not c:
            continue
        ft, x0, y, _ = _label_box(X, p, c)
        lines = "".join(f'<span class="sl">{K.hl_html(X, ln)}</span>' for ln in ft.lines)
        out += f'<div class="p8-lab q{i}" style="left:{x0:.0f}px; top:{y:.0f}px; font-size:{ft.px:.0f}px">{lines}</div>'
        a = t + (0.15 if i == 0 else locks[i] - 0.18)
        X.tw(f'tl.fromTo("#{cid} .p8-lab.q{i} .sl", {{clipPath:"inset(0 100% 0 0)", x:-22}}, {{clipPath:"inset(0 -3% 0 0)", x:0, duration:0.45, ease:"power3.out", stagger:0.08, immediateRender:true}}, {a:.3f});')
        if i < len(leaves):
            X.tw(f'tl.to("#{cid} .p8-lab.q{i} .sl", {{clipPath:"inset(0 0% 0 100%)", duration:0.3, ease:"power2.in", stagger:0.04}}, {t + leaves[i] + 0.12:.3f});')
    return out


# ================================================================================================ paper_burn
def paper_burn(X, cid, t, d, p):
    """top (1–6 lines or an image path) · bottom · note · from bl|br|tl|tr · cue"""
    fx = "paper_burn"
    corner = A.choice(fx, p, "from", ("br", "bl", "tr", "tl"), "br")
    key = str(p.get("bottom") or "").strip()
    if not key:
        _err(fx, "缺少 `bottom`：下面那张纸上的关键字（最多 8 个汉字或 12 个数字 / 字母）")
    wide = sum(1 for c in key if ord(c) >= 0x2e80)
    if wide + (len(key) - wide) * 0.6 > 8:
        _err(fx, f"`bottom`「{key}」太长：最多 8 个汉字，其余写进 `note`")
    note = str(p.get("note") or "").strip()
    top, images = p.get("top"), {}
    lines = []
    if isinstance(top, str) and re.search(r"\.(png|jpe?g|webp)$", top.strip(), re.I):
        images["top"] = _path(top)
    elif top:
        lines = [str(v).strip() for v in (re.split(r"\n", top) if isinstance(top, str) else list(top)) if str(v).strip()]
    if not lines and not images:
        _err(fx, "缺少 `top`：被烧掉的那张纸，写 1–6 行文字，或一张图片的路径")
    if len(lines) > 6:
        _err(fx, f"`top` 最多 6 行，现在是 {len(lines)} 行")
    for ln in lines:
        if len(ln) > 22:
            _err(fx, f"`top` 这一行太长（最多 22 个字）：「{ln}」")
    hit = _hit(X, p, t, d, key, 0.56, 2.2, 1.1, 3.9)
    cfg = {"top": lines, "image": bool(images), "key": key, "note": note, "from": [1 if corner[1] == "r" else -1, 1 if corner[0] == "t" else -1],
           "keyY": 0.52 if X.portrait else 0.50, "clear": [0.86, 0.30 if X.portrait else 0.52]}
    _foot(X, cid, plate=True)
    stage3d.scene(X, cid, t, d, js=_js(fx), cfg=cfg, text="".join(lines) + key + note, images=images, cues={"hit": hit}, inner=_label(X, cid, t, p, 0.3), p=p)
    X.sfx(t + 0.02, "whoosh_soft", 0.5)
    X.sfx(t + hit, "thud", 0.45, at="hit")


# ================================================================================================ thread_weave
def _num(v):
    return f"{v:,.0f}" if float(v).is_integer() else f"{v:,g}"


def thread_weave(X, cid, t, d, p):
    """text (1–4 汉字 / ≤ 6 数字) OR data [[name, value] …] · unit · label · colors [a, b, c] · cue"""
    fx = "thread_weave"
    colors = _colors(fx, p, 3)
    cfg, chars = {"colors": colors}, ""
    if p.get("data"):
        rows = []
        for i, it in enumerate(p["data"]):
            name, val = (it.get("label", it.get("name", "")), it.get("value")) if isinstance(it, dict) else (it[0], it[1]) if isinstance(it, (list, tuple)) and len(it) == 2 else (None, None)
            if name is None or not isinstance(val, (int, float)) or isinstance(val, bool) or val < 0:
                _err(fx, f"`data` 第 {i + 1} 项要写成 [\"名称\", 数值]，数值 ≥ 0，现在是 {it!r}")
            rows.append({"l": str(name), "v": float(val), "s": _num(val)})
        if not 3 <= len(rows) <= 7:
            _err(fx, f"`data` 要 3–7 个点，现在是 {len(rows)} 个")
        if max(r["v"] for r in rows) <= 0:
            _err(fx, "`data` 全是 0，画不出线")
        cfg["data"] = rows
        unit = str(p.get("unit") or "")
        big = _big_box(X, p, rows, unit)
        cfg["plot"], cfg["values"] = _chart_layout(X, rows, [_title_box(X, p), big["box"]])
        say = rows[-1]["s"]
        hit = _hit(X, p, t, d, say, 0.58, 1.9, 1.0, 3.6)
        inner = _label(X, cid, t, p, 0.2) + _big_value(X, cid, t, rows, unit, big, hit)
    else:
        if not str(p.get("text") or "").strip():
            _err(fx, "缺少内容：写 `text`（1–4 个汉字，或最多 6 个数字 / 字母），或写 `data`（3–7 个 [\"名称\", 数值]）")
        text = _word(fx, p)
        wide = sum(1 for c in text if ord(c) >= 0x2e80)
        cfg["text"] = text[:2] + "\n" + text[2:] if X.portrait and wide == len(text) and len(text) in (3, 4) else text
        chars = text
        low = _label_box(X, p, str(p.get("label") or "").strip())[3]
        if low:
            cfg["band"] = _band(X, low)
        hit = _hit(X, p, t, d, text, 0.56, 2.0, 1.0, 3.4)
        inner = _label(X, cid, t, p, 0.3)
    _foot(X, cid)
    stage3d.scene(X, cid, t, d, js=_js(fx), cfg=cfg, text=chars, cues={"hit": hit}, inner=inner, p=p)
    X.sfx(t + 0.02, "whoosh_soft", 0.6)
    X.sfx(t + hit, "snap", 0.5, at="hit")


def _title_box(X, p):
    """the rectangle of the title in page pixels [x0, y0, x1, y1], or None without one."""
    ft, x0, top, low = _label_box(X, p, str(p.get("label") or "").strip())
    if not low:
        return None
    return [x0, top, x0 + max(FT.width(ln) for ln in ft.lines) * ft.px, low]


def _big_box(X, p, rows, unit):
    """where the last value stands, large: under the title, over the lower half of the line; long numbers shrink to the page."""
    x0 = A.frame(X, p)["x0"]
    half = len(rows) // 2
    rising = max(r["v"] for r in rows[:half]) <= max(r["v"] for r in rows[-half:])
    ems = FT.width(rows[-1]["s"]) + 0.36 * FT.width(unit) + 0.1
    px = min(210 if X.portrait else 170, (X.W - 2 * x0) / ems * 0.94)
    _, _, top, low = _label_box(X, p, str(p.get("label") or "").strip())
    y = low + 14 if low else top
    left = x0 if rising else X.W - x0 - ems * px
    return {"px": px, "y": y, "x0": x0, "side": "left" if rising else "right", "box": [left, y, left + ems * px, y + px]}


def _hits(a, b, gap=0.0):
    """do two rectangles overlap (b grown by gap)?"""
    return a[0] < b[2] + gap and a[2] > b[0] - gap and a[1] < b[3] + gap and a[3] > b[1] - gap


def _chart_layout(X, rows, taken):
    """the height of the line and a free place for every small value, so that nothing covers the title, the big value or the rope.

    Page pixels of the scene's own camera: `unit` px per scene unit, the first point at x `left`, value 0 at y `base`,
    the largest value `plot` px above it, `rope` = half the rope. → (share of the full height, {size, spots})"""
    unit, left, span, base, plot, rope, normal, least = (478, 100, 781, 1163, 757, 70, 50, 44) if X.portrait else (432, 310, 1304, 835, 591, 50, 40, 34)
    taken = [box for box in taken if box]
    n = len(rows)
    top = max(r["v"] for r in rows)
    widest = max(FT.width(r["s"]) for r in rows[:-1]) + 0.25
    pitch = span / (n - 1)
    every = 1 if widest * least <= pitch else 2               # too long for every point: every other one
    size = round(min(normal, max(least, pitch * every / widest)))
    best = None
    for step in range(12):
        share = 1.0 - 0.045 * step
        pts = [(left + pitch * i, base - share * plot * r["v"] / top) for i, r in enumerate(rows)]
        rise = (pts[0][1] - pts[1][1]) / pitch                # the slope of the first stretch
        line = []
        for k in range(9):                                    # the rope before the first point: level in 9:16, a soft wave in 16:9 (as in the scene)
            u = (left * k / 9 - left) / unit
            wave = 0.0 if X.portrait else 0.30 * (u / 2.6) * math.sin(u / 2.6 * 5) + 0.125 * rise * (math.exp(u * 4) - 1)
            line.append((left + u * unit, pts[0][1] - wave * unit))
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            for k in range(12):
                line.append((xa + (xb - xa) * k / 12, ya + (yb - ya) * k / 12))
        line.append(pts[-1])
        bad = sum(1 for x, y in line for box in taken if _hits([x, y, x, y], box, rope + 8))
        placed, spots = [], []
        for i, r in enumerate(rows):
            if i == n - 1 or (n - 1 - i) % every:
                spots.append(None)
                continue
            x, y = pts[i]
            w, h = FT.width(r["s"]) * size / 2, size * 0.6
            before, after = pts[max(0, i - 1)], pts[i + 1]
            falls = after[1] > before[1]                      # the open side of a falling line is on the right, of a rising one on the left
            side = 1 if falls else -1
            spot = None
            for dx, dy in ((0, 1.0), (0.6, 1.0), (1.0, 0.7), (1.0, 0.3), (1.0, 1.1), (0, 1.5), (0.6, 1.6), (0, 2.1), (-1.0, 1.0), (0, -1.0)):
                cx = min(max(x + side * dx * (rope + 10 + w), 44 + w), X.W - 44 - w)
                cy = y - dy * (rope + 10 + h)
                box = [cx - w, cy - h, cx + w, cy + h]
                if any(_hits([px, py, px, py], box, rope * 0.86) for px, py in line) or any(_hits(box, o, 12) for o in taken + placed) or cy + h > base + rope + 20:
                    continue
                spot = [round((cx - x) / unit, 3), round((y - cy) / unit, 3)]
                placed.append(box)
                break
            if spot is None:
                bad += 1
            spots.append(spot)
        if best is None or bad < best[0]:
            best = (bad, share, spots)
        if bad == 0:
            break
    return round(best[1], 3), {"size": size, "spots": best[2]}


def _big_value(X, cid, t, rows, unit, big, hit):
    """the last value of the line, large; it is shown when the line gets there."""
    X.css("fx-p8big", ".p8-big { position:absolute; font-family:var(--f-display); font-weight:900; line-height:1; color:var(--accent); white-space:nowrap; } .p8-big small { font-size:0.36em; margin-left:0.14em; color:var(--fg); }")
    X.tw(f'tl.fromTo("#{cid} .p8-big", {{clipPath:"inset(0 0 100% 0)", y:40}}, {{clipPath:"inset(0 0 -10% 0)", y:0, duration:0.42, ease:"power3.out", immediateRender:true}}, {t + hit - 0.16:.3f});')
    return f'<div class="p8-big" style="{big["side"]}:{big["x0"]:.0f}px; top:{big["y"]:.0f}px; font-size:{big["px"]:.0f}px">{rows[-1]["s"]}<small>{unit}</small></div>'


# ================================================================================================ snow_globe
def snow_globe(X, cid, t, d, p):
    """text (1–4 汉字 / ≤ 6 数字) OR image (cut-out PNG) · label · season snow|gold|petal · cue"""
    fx = "snow_globe"
    season = A.choice(fx, p, "season", ("snow", "gold", "petal"), "snow")
    images, text = {}, ""
    if p.get("image"):
        images["cut"] = _path(p["image"])
    elif not str(p.get("text") or "").strip():
        _err(fx, "缺少内容：写 `text`（1–4 个汉字，或最多 6 个数字 / 字母），或给一张图片 `image`")
    else:
        text = _word(fx, p)
    hit = _hit(X, p, t, d, text or str(p.get("label") or ""), 0.60, 2.6, 1.0, 3.9)
    cfg = {"text": text, "image": bool(images), "season": season}
    _foot(X, cid, plate=True)
    stage3d.scene(X, cid, t, d, js=_js(fx), cfg=cfg, text=text, images=images, cues={"hit": hit}, inner=_label(X, cid, t, p, 0.3), p=p)
    X.sfx(t + 0.27, "whoosh_soft", 0.5)
    X.sfx(t + 0.92, "thud", 0.4)
    X.sfx(t + hit, "bell", 0.5, at="hit")


FX = {"snow_globe": snow_globe, "thread_weave": thread_weave, "paper_burn": paper_burn, "ink_drop": ink_drop, "photo_cloud": photo_cloud, "swarm_morph": swarm_morph}
