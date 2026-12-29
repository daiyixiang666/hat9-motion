"""fx8 machine · products and mechanisms that really work (engine: h9/stage3d.py, scenes: runtime/fx8_machine.js).

device_hero     a phone / tablet / laptop turns out of the dark, its screen wakes with the user's own picture, more of them fan out behind
vault_open      combination clicks, the wheel turns a scroll plate that pulls twelve bolts one after another, the door comes out and swings,
                light falls on the viewer and the number stands in the vault
gear_train      involute gears of one module: the first takes up the backlash, each pushes the next, tooth counts are the real speed ratios
number_wheels   a mechanical counter in a brass cage: a wheel only moves while its neighbour passes 9 -> 0, friction stops it on the number
cube_solve      a scrambled 3x3x3 is solved with legal layer turns (the scramble is the solution run backwards), the front spells the word
prism_split     white light meets a glass prism and fans out; the bands become the parts of a whole, their angles proportional to the values
explode_view    a closed block comes apart along its axis into real parts, each is named, then it claps shut on the word

Every scene is a pure function of the time in the beat, lands on `cue`, and follows the style's colours.
"""
import importlib.util
import math
import pathlib
import re
import sys
from decimal import Decimal

if "h9fx__fx2" not in sys.modules:
    _s = importlib.util.spec_from_file_location("h9fx__fx2", pathlib.Path(__file__).with_name("_fx2.py"))
    sys.modules["h9fx__fx2"] = importlib.util.module_from_spec(_s)
    _s.loader.exec_module(sys.modules["h9fx__fx2"])
A = sys.modules["h9fx__fx2"]
K = A.K
from h9 import fit as FT
from h9 import stage3d

SCENES = stage3d.ROOT / "runtime" / "fx8_machine.js"
CSS = r"""
.m8-lab { position:absolute; font-family:var(--f-display); font-weight:900; line-height:1.18; color:var(--fg); white-space:nowrap; }
.m8-lab .sl { display:block; }
"""


# ------------------------------------------------------------------------------------------------ shared small parts
def _err(fx, msg):
    raise SystemExit(f"{fx}：{msg}")


def _scene(name):
    """lib + one scene of runtime/fx8_machine.js"""
    parts = re.split(r"(?m)^//@@ (\w+)\n", SCENES.read_text(encoding="utf-8"))
    sec = dict(zip(parts[1::2], parts[2::2]))
    if name not in sec:
        raise SystemExit(f"fx8_machine：runtime/fx8_machine.js 里没有场景「{name}」")
    return sec["lib"] + sec[name]


def _hit(X, p, t, d, say, share, lo, hi_back=1.0, dflt_max=2.6):
    """the landing, in seconds inside the beat: `cue` ("@词" or seconds), else when the narration says it, else a share of the beat."""
    dflt = t + max(lo, min(d * share, dflt_max))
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


def _title(X, cid, t, p, at, key="title", max_lines=2, width=None, shadow=False):
    """page text above the scene: one or two lines a phone viewer can read → (html, y in px where it ends)"""
    text = str(p.get(key) or "").strip()
    if not text:
        return "", 0
    X.css("fx-m8", CSS)
    f = A.frame(X, p)
    big, small = (96, 56) if X.portrait else (64, 38)
    w = min(f["w"], X.W - 128) if X.portrait else min(f["w"], X.W * (width or 0.62))
    ft = FT.fit_text(text, w, big * 2.6, big, small, lh=1.18, max_lines=max_lines)
    top = max(f["y0"], 204) if X.portrait else f["y0"]
    lines = "".join(f'<span class="sl">{K.hl_html(X, ln)}</span>' for ln in ft.lines)
    X.tw(f'tl.fromTo("#{cid} .m8-lab .sl", {{clipPath:"inset(0 100% 0 0)", x:-22}}, {{clipPath:"inset(0 -3% 0 0)", x:0, duration:0.55, ease:"power3.out", stagger:0.1, immediateRender:true}}, {t + at:.3f});')
    sh = " text-shadow:0 0 34px var(--bg), 0 2px 10px var(--bg);" if shadow else ""
    return f'<div class="m8-lab" style="left:{f["x0"]:.0f}px; top:{top:.0f}px; font-size:{ft.px:.0f}px;{sh}">{lines}</div>', top + ft.px * 1.18 * len(ft.lines)


def _num(fx, key, v, lo, hi, dflt, integer=False):
    if v is None:
        return dflt
    try:
        x = float(str(v).replace(",", ""))
    except ValueError:
        _err(fx, f"`{key}` 要写数字，收到「{v}」")
    if not lo <= x <= hi:
        _err(fx, f"`{key}`={v} 超出范围，可用 {lo}–{hi}")
    return int(round(x)) if integer else x


VIDEO = re.compile(r"\.(mp4|mov|webm|m4v|mkv)$", re.I)


# ================================================================================================ device_hero
def device_hero(X, cid, t, d, p):
    """screens [{media, label}] · count 1–5 · device phone|tablet|laptop · title · color · cue"""
    fx = "device_hero"
    dev = str(p.get("device") or "phone").strip().lower()
    dev = {"手机": "phone", "平板": "tablet", "电脑": "laptop", "笔记本": "laptop"}.get(dev, dev)
    if dev not in ("phone", "tablet", "laptop"):
        _err(fx, f"`device`「{p.get('device')}」不认识，可用：phone tablet laptop")
    raw = p.get("screens") or p.get("media") or p.get("image")
    if not raw:
        _err(fx, '缺少 `screens`：至少一张截图或一段录屏，例如 [{"media": "shots/home.png", "label": "首页"}]')
    raw = raw if isinstance(raw, list) else [raw]
    if len(raw) > 5:
        _err(fx, f"`screens` 写了 {len(raw)} 个，最多 5 个；多出来的放到下一拍")
    shots, images, video = [], {}, None
    for i, s in enumerate(raw):
        s = s if isinstance(s, dict) else {"media": s}
        src = s.get("media") or s.get("src") or s.get("image")
        if not src:
            _err(fx, f"`screens[{i}]` 缺少 `media`（截图或录屏的路径）")
        lab = str(s.get("label") or "").strip()
        if len(lab) > 8:
            _err(fx, f"`screens[{i}].label`「{lab}」太长：最多 8 个字，长句放进 `title`")
        vid = bool(VIDEO.search(str(src)))
        if vid:
            if video:
                _err(fx, "一拍里只能有一段录屏，其余的用截图")
            video = {"src": src, "start": s.get("start", 0)}
        else:
            images[f"s{i}"] = src
        shots.append({"key": f"s{i}", "video": vid, "label": lab})
    most = 5 if dev == "phone" else 3
    count = _num(fx, "count", p.get("count"), 1, 5, max(len(shots), 3) if dev == "phone" else len(shots), True)
    count = max(1, min(count, most))
    hit = _hit(X, p, t, d, None, 0.34, 1.2, 1.6, 1.9)
    head, top = _title(X, cid, t, p, 0.2)
    cfg = {"device": dev, "count": count, "shots": shots, "body": p.get("color"), "top": round(top)}
    stage3d.scene(X, cid, t, d, js=_scene(fx), cfg=cfg, images=images, video=video, cues={"hit": hit}, inner=head, p=p)
    X.sfx(t + 0.1, "whoosh_soft", 0.45)
    X.sfx(t + hit, "click", 0.6, at="hit")
    X.sfx(t + hit + 0.04, "bell", 0.35, at="hit")
    for i in range(1, count):
        X.sfx(t + hit + 0.62 + (i - 1) * 0.12 + 0.2, f"whoosh_soft_{i % 2 + 2}", 0.3)


# ================================================================================================ vault_open
def _word(fx, p, key="text", cjk=4, other=7):
    raw = p.get(key)
    if raw is None or not str(raw).strip():
        _err(fx, f"缺少 `{key}`：1–{cjk} 个汉字，或最多 {other} 个数字 / 字母")
    s = re.sub(r"\s+", "", str(raw))
    wide = sum(1 for c in s if ord(c) >= 0x2e80)
    if wide + (len(s) - wide) * cjk / other > cjk + 1e-6:
        _err(fx, f"`{key}`「{s}」太长：最多 {cjk} 个汉字或 {other} 个数字 / 字母，把其余的话放进 `title`")
    return s


def vault_open(X, cid, t, d, p):
    """text (≤ 4 汉字 / 7 数字) · title · clicks [≤ 3 个词] · light (门里的光色) · cue"""
    fx = "vault_open"
    text = _word(fx, p)
    clicks = p.get("clicks") or []
    clicks = [str(c).strip() for c in (clicks if isinstance(clicks, list) else re.split(r"[|、,，]", str(clicks))) if str(c).strip()]
    if len(clicks) > 3 or any(len(c) > 6 for c in clicks):
        _err(fx, "`clicks` 最多 3 个词，每个不超过 6 个字，例如 [\"本金\", \"时间\", \"耐心\"]")
    hit = _hit(X, p, t, d, text, 0.54, 2.0, 1.4, 3.25)
    k = min(1.0, (hit - 0.1) / 3.15)
    inner, _ = _title(X, cid, t, p, 0.15, shadow=True)
    if clicks:
        X.css("fx-m8c", ".m8-clk{position:absolute;display:flex;justify-content:center;font-family:var(--f-display);font-weight:900;color:#f6f1e6;white-space:nowrap;text-shadow:0 2px 18px rgba(0,0,0,.55);} .m8-clk span{display:block;} .m8-clk i{display:block;height:8px;margin-top:14px;background:var(--accent);transform-origin:0 50%;}")
        px = 84 if X.portrait else 60
        y = 1130 if X.portrait else 790
        inner += f'<div class="m8-clk" style="left:0; width:{X.W}px; top:{y}px; font-size:{px}px; gap:{px * 0.7:.0f}px">' + "".join(f'<span class="c{i}">{K.U.esc(c) if hasattr(K.U, "esc") else c}<i></i></span>' for i, c in enumerate(clicks)) + "</div>"
        leave = t + hit - 2.05 * k
        for i in range(len(clicks)):
            a = t + hit + (-3.15 + 0.23 * i) * k + 0.08
            said = X.spoken_at(clicks[i], t, t + hit) if hasattr(X, "spoken_at") else None      # with the voice when the script says the word
            if said is not None:
                a = max(a, min(said, t + hit - 1.0 * k))
            leave = max(leave, min(a + 0.7, t + hit - 0.55 * k))
            X.tw(f'tl.fromTo("#{cid} .m8-clk .c{i}", {{autoAlpha:0, y:26}}, {{autoAlpha:1, y:0, duration:0.22, ease:"power3.out", immediateRender:true}}, {a:.3f});')
            X.tw(f'tl.fromTo("#{cid} .m8-clk .c{i} i", {{scaleX:0}}, {{scaleX:1, duration:0.2, ease:"power2.out", immediateRender:true}}, {a + 0.06:.3f});')
        X.tw(f'tl.to("#{cid} .m8-clk", {{autoAlpha:0, y:40, duration:0.3, ease:"power2.in"}}, {leave:.3f});')
    stage3d.scene(X, cid, t, d, js=_scene(fx), cfg={"text": text, "light": p.get("light"), "clicks": len(clicks)}, text=text, cues={"hit": hit}, inner=inner, p=p)
    at = lambda x: t + hit + x * k  # noqa: E731
    for i in range(3):
        X.sfx(at(-3.15 + 0.23 * i) + 0.12, f"click_{i + 2}", 0.45, at="hit")
    w0, w1 = at(-2.55), at(-1.68)
    for i in range(12):
        X.sfx(w0 + (w1 - w0) * math.acos(1 - 2 * (358 - 30 * (11 - i)) / 390) / math.pi, f"tap_{i % 3 + 1}", 0.5, at="hit")
    X.sfx(at(-1.60), "slam_2", 0.7, at="hit")
    X.sfx(at(-0.95), "whoosh_deep", 0.6)
    X.sfx(t + hit, "boom", 0.75, at="hit")
    X.sfx(t + hit + 0.9, "hit_2", 0.4, at="hit")


# ================================================================================================ gear_train
METALS = {"brass": "brass", "steel": "steel", "copper": "copper", "dark": "dark", "gold": "gold", "黄铜": "brass", "钢": "steel", "红铜": "copper", "黑钢": "dark", "金": "gold"}


def _gears(fx, p):
    raw = p.get("gears") or p.get("items")
    if not isinstance(raw, list) or not 2 <= len(raw) <= 6:
        _err(fx, '`gears` 要写 2–6 个齿轮，例如 [{"label": "选题", "teeth": 40}, {"label": "点击", "teeth": 16}]')
    raw = [g if isinstance(g, dict) else {"label": g} for g in raw]
    vals = [g.get("value") for g in raw]
    if any(v is not None for v in vals):
        if any(v is None for v in vals):
            _err(fx, "`gears` 里要么每个都写 `value`，要么每个都写 `teeth`，不能混着写")
        v = [_num(fx, "value", x, 1e-9, 1e12, None) for x in vals]
        if max(v) / min(v) > 6.01:
            _err(fx, f"`value` 最大和最小相差 {max(v) / min(v):.1f} 倍，齿轮最多做到 6 倍；换一个比例，或者用数据类效果")
        big = 60 if max(v) / min(v) > 3 else 44          # the ratio of the teeth is the ratio of the values (rounded to whole teeth)
        teeth = [max(10, round(big * x / max(v))) for x in v]
    else:
        dflt = [36, 18, 28, 14, 24, 16]
        teeth = [_num(fx, "teeth", g.get("teeth"), 10, 80, dflt[i], True) for i, g in enumerate(raw)]
        if max(teeth) / min(teeth) > 6.01:
            _err(fx, "`teeth` 最大和最小最多相差 6 倍")
    out = []
    for i, g in enumerate(raw):
        lab = re.sub(r"\s+", "", str(g.get("label") or ""))
        most = 6 if len(raw) < 5 else 4
        if len(lab) > most:
            _err(fx, f"`gears[{i}].label`「{lab}」太长：{len(raw)} 个齿轮时最多 {most} 个字")
        met = str(g.get("material") or ("brass" if i % 2 == 0 else "steel")).lower()
        if met not in METALS:
            _err(fx, f"`gears[{i}].material`「{met}」不认识，可用：brass steel copper dark gold")
        # the number on the plate: `show`, else the `value`; the teeth only with numbers: true (40 teeth means nothing next to 「选题」)
        want = p.get("numbers")
        given = g.get("show") if g.get("show") is not None else g.get("value") if g.get("value") is not None else teeth[i] if want else None
        show = "" if want is False or given is None else _short(given)
        if len(show) > 5:
            _err(fx, f"`gears[{i}].show`「{show}」太长：最多 5 个字符，例如「1.2万」")
        out.append({"label": lab, "z": teeth[i], "material": METALS[met], "show": show})
    return out


def _short(v):
    """a number as it stands on the plate: 60 → 60, 12000 → 1.2万; words stay as they are"""
    try:
        x = float(str(v).replace(",", ""))
    except ValueError:
        return re.sub(r"\s+", "", str(v))
    for k, w in ((1e8, "亿"), (1e4, "万")):
        if x >= k:
            return f"{x / k:.{0 if x / k >= 100 else 1}f}".removesuffix(".0") + w
    return f"{x:.1f}".removesuffix(".0") if x < 1000 else f"{x:.0f}"


def _turns(x):
    r = round(x, 2)
    return str(int(r)) if abs(r - int(r)) < 1e-9 else f"{r:g}"


def gear_train(X, cid, t, d, p):
    """gears [{label, teeth | value, show, material}] 2–6 · numbers (True：把齿数印在牌子上；写 value 时默认印 value) · title · note (True：印出转速比) · sense cw|ccw · cue"""
    fx = "gear_train"
    gears = _gears(fx, p)
    sense = str(p.get("sense") or "cw").lower()
    if sense not in ("cw", "ccw", "顺时针", "逆时针"):
        _err(fx, f"`sense`「{p.get('sense')}」不认识，可用：cw ccw")
    n = len(gears)
    hit = _hit(X, p, t, d, gears[-1]["label"], 0.42, 1.2, 1.5, 1.2 + 0.36 * n)
    go = max(0.3, hit - (0.55 + 0.32 * (n - 1)))
    inner, top = _title(X, cid, t, p, 0.15, shadow=True)
    tw = 0                                    # how far the title reaches to the right: no screw may stand behind it
    if inner:
        px = int(re.search(r"font-size:(\d+)px", inner).group(1))
        words = re.sub(r"\s+", " ", str(p.get("title")))
        ems = sum(1.0 if ord(ch) >= 0x2e80 else 0.62 for ch in words)
        tw = A.frame(X, p)["x0"] + (ems * px if inner.count('class="sl"') == 1 else X.W * 0.9)
    if p.get("note", True):
        ratio = _turns(gears[0]["z"] / gears[-1]["z"])
        txt = f"第一个转 1 圈，最后一个转 {ratio} 圈" if p.get("note") in (None, True) else str(p["note"])
        X.css("fx-m8n", ".m8-note{position:absolute;font-family:var(--f-body);font-weight:700;color:var(--fg);white-space:nowrap;text-shadow:0 0 26px var(--bg),0 1px 8px var(--bg);}")
        ft = FT.fit_text(txt, X.W * 0.86, 60, 46 if X.portrait else 36, 40 if X.portrait else 30, max_lines=1)
        y = 1244 if X.portrait else 896
        inner += f'<div class="m8-note" style="left:0;width:{X.W}px;text-align:center;top:{y}px;font-size:{ft.px:.0f}px">{ft.lines[0]}</div>'
        X.tw(f'tl.fromTo("#{cid} .m8-note", {{autoAlpha:0, y:24}}, {{autoAlpha:1, y:0, duration:0.45, ease:"power3.out", immediateRender:true}}, {t + hit + 0.7:.3f});')
    stage3d.scene(X, cid, t, d, js=_scene(fx), cfg={"gears": gears, "top": round(top), "tw": round(tw), "note": bool(p.get("note", True)), "sense": -1 if sense in ("cw", "顺时针") else 1}, text="".join(g["label"] + g["show"] for g in gears), cues={"hit": hit, "go": go}, inner=inner, p=p)
    X.sfx(t + go, "click_2", 0.5, at="hit")
    for i in range(1, n):
        X.sfx(t + go + (hit - go) * math.sqrt(i / (n - 1)), f"tap_{i % 3 + 1}" if i < n - 1 else "hit_2", 0.5, at="hit")
    X.sfx(t + hit + 0.02, "bell", 0.6, at="hit")


# ================================================================================================ number_wheels
def _figure(fx, key, v):
    """a number with at most two decimals → (Decimal, decimals written)"""
    s = str(v).replace(",", "").replace("，", "").strip()
    if not re.fullmatch(r"\d+(\.\d+)?", s):
        _err(fx, f"`{key}` 要写 0 以上的数字（可以带小数），收到「{v}」；单位写进 `unit`")
    return Decimal(s), len(s.split(".")[1]) if "." in s else 0


def number_wheels(X, cid, t, d, p):
    """to · from · unit · title · cue"""
    fx = "number_wheels"
    if p.get("to") is None and p.get("value") is None:
        _err(fx, '缺少 `to`：滚到的数，例如 {"from": 0, "to": 2027, "unit": "人"}')
    b, db = _figure(fx, "to", p.get("to") if p.get("to") is not None else p.get("value"))
    a, da = _figure(fx, "from", p.get("from") if p.get("from") is not None else 0)
    dec = max(da, db)
    if dec > 2:
        _err(fx, "最多两位小数；先把数取整或换一个单位")
    ia, ib = int(a * 10 ** dec), int(b * 10 ** dec)
    n = max(len(str(max(ia, ib))), dec + 1, 2)
    if n > 8:
        _err(fx, f"{max(a, b)} 有 {n} 位，滚轮最多 8 位；换成「万」「亿」再写，例如 to: 1.2, unit: 亿")
    if ia == ib:
        _err(fx, "`from` 和 `to` 一样，滚轮没有可滚的；改一个数，或换静态的数字效果")
    unit = re.sub(r"\s+", "", str(p.get("unit") or ""))
    if len(unit) > 6:
        _err(fx, f"`unit`「{unit}」太长：最多 6 个字，把其余的话放进 `title`")
    hit = _hit(X, p, t, d, None, 0.55, 1.3, 0.9, 3.0)
    go = min(0.35, hit * 0.2)
    seps = []
    whole = n - dec
    for i in range(n - 1):                    # gap i lies right of wheel i, counted from the left
        left = whole - 1 - i
        if left == 0 and dec:
            seps.append([i, "."])
        elif left > 0 and left % 3 == 0 and whole > 3 and p.get("comma", True):
            seps.append([i, ","])
    inner, top = _title(X, cid, t, p, 0.15, shadow=True)
    stage3d.scene(X, cid, t, d, js=_scene(fx), cfg={"n": n, "top": round(top), "from": ia, "to": ib, "unit": unit, "seps": seps, "ink": p.get("ink")}, text=unit + "0123456789", cues={"hit": hit, "go": go}, inner=inner, p=p)
    X.sfx(t + go, "click_3", 0.5, at="hit")
    X.sfx(t + go + 0.1, "whoosh_2", 0.4)
    turn, k = go + 0.7, 0                     # a long run is not silent: a quiet ratchet until the last wheels slow down
    while turn < hit - 1.25:
        X.sfx(t + turn, f"tick_{k % 3 + 2}", 0.2)
        turn, k = turn + 0.32, k + 1
    for i in range(5):
        X.sfx(t + hit - 0.34 - 0.62 * (0.72 ** i) * (1 if hit > 2 else 0.6), f"tick_{i % 4 + 1}" if i % 4 else "tick", 0.45, at="hit")
    X.sfx(t + hit, "hit_3", 0.65, at="hit")


# ================================================================================================ cube_solve
def _solution(n, seed):
    """n legal turns [axis, layer, quarter turns] without a turn that undoes or repeats the one before; the last one is a quarter turn of the
    right side towards the viewer, so that the front face closes at the very end"""
    import random
    r = random.Random(seed)
    out = []
    while len(out) < n - 1:
        ax = r.choice("xyz")
        lay = r.choice((-1, -1, 1, 1, 0))
        if out and out[-1][0] == ax and (out[-1][1] == lay or (len(out) > 1 and out[-2][0] == ax)):
            continue
        out.append([ax, lay, r.choice((1, -1, 1, -1, 2))])
    if out and out[-1][0] == "x":
        out[-1] = ["y", 1, 1]
        if len(out) > 1 and out[-2][:2] == ["y", 1]:
            out[-1] = ["z", 1, 1]
    return out + [["x", 1, -1]]


def cube_solve(X, cid, t, d, p):
    """front · right · top（或 faces {front, right, top}）· moves 12–24 · title · cue"""
    fx = "cube_solve"
    faces = p.get("faces") if isinstance(p.get("faces"), dict) else {}
    get = lambda k, *alt: re.sub(r"\s+", "", str(next((v for v in [faces.get(k), p.get(k), *(p.get(a) for a in alt)] if v not in (None, "")), "")))  # noqa: E731
    front, right, top = get("front", "text"), get("right"), get("top")
    if not front:
        _err(fx, "缺少 `front`：还原后正面的字，1–6 个字 / 数字，或正好 9 个字（一格一个）")
    for k, v in (("front", front), ("right", right), ("top", top)):
        if len(v) > 6 and len(v) != 9:
            _err(fx, f"`{k}`「{v}」有 {len(v)} 个字；可用 1–6 个，或正好 9 个（一格一个）")
    moves = _num(fx, "moves", p.get("moves"), 6, 24, 16, True)
    hit = _hit(X, p, t, d, front, 0.6, 1.6, 1.2, 3.6)
    go = min(0.45, hit * 0.2)
    moves = max(6, min(moves, int((hit - go) / 0.125)))          # faster than eight turns a second no hand can follow
    tok = stage3d.tokens(X, p)
    acc = tok.get("accent", "#e2432a")
    col = {"F": ["#f6f3ea", "#15161a"], "R": [acc, _ink_on(acc)], "U": ["#ffc62e", "#15161a"], "L": ["#1f9d63", "#ffffff"], "B": ["#2a63d6", "#ffffff"], "D": ["#e9792b", "#15161a"]}
    hue = _near(acc)
    if hue:                                    # the accent already is one of the other colours: that side takes a neutral one
        col[hue] = ["#7a4fd0", "#ffffff"]
    inner, end = _title(X, cid, t, p, 0.15)
    stage3d.scene(X, cid, t, d, js=_scene(fx), cfg={"top": round(end), "faces": {"F": front, "R": right, "U": top}, "moves": _solution(moves, 7), "colors": col}, text=front + right + top, cues={"hit": hit, "go": go}, inner=inner, p=p)
    for i in range(moves - 1):
        X.sfx(t + go + (hit - go) * (i + 0.8) / moves, f"tap_{i % 3 + 1}", 0.42, at="hit")
    X.sfx(t + hit, "click", 0.7, at="hit")
    X.sfx(t + hit + 0.06, "bell_2", 0.45, at="hit")


def _rgb(c):
    m = re.findall(r"[\d.]+", c) if c.startswith("rgb") else None
    if m:
        return [float(x) / 255 for x in m[:3]]
    h = c.lstrip("#")
    h = "".join(x * 2 for x in h) if len(h) == 3 else h
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def _ink_on(c):
    r, g, b = _rgb(c)
    return "#15161a" if 0.299 * r + 0.587 * g + 0.114 * b > 0.6 else "#ffffff"


def _near(c):
    """the cube side whose own colour is close in hue to c"""
    import colorsys
    h, s, _ = colorsys.rgb_to_hsv(*_rgb(c))
    if s < 0.2:
        return None
    for f, x in (("U", 45), ("L", 152), ("B", 220), ("D", 25)):
        if min(abs(h * 360 - x), 360 - abs(h * 360 - x)) < 16:
            return f
    return None


# ================================================================================================ prism_split
def prism_split(X, cid, t, d, p):
    """parts [{label, value, show}] 2–7 · input · unit · focus · title · cue"""
    fx = "prism_split"
    raw = p.get("parts") or p.get("items")
    if not isinstance(raw, list) or not 2 <= len(raw) <= 7:
        _err(fx, '`parts` 要写 2–7 项，例如 [{"label": "房租", "value": 40}, {"label": "人工", "value": 35}, {"label": "原料", "value": 25}]')
    vals = []
    for i, q in enumerate(raw):
        if not isinstance(q, dict) or q.get("value") is None:
            _err(fx, f"`parts[{i}]` 缺少 `value`（数字；一格的宽度按它占总数的比例画）")
        vals.append(_num(fx, f"parts[{i}].value", q["value"], 1e-9, 1e15, None))
    tot = sum(vals)
    if min(vals) / tot < 0.02:
        _err(fx, f"`{raw[vals.index(min(vals))].get('label')}` 只占 {min(vals) / tot * 100:.1f}%，光带细得看不见；把小项合并成「其他」")
    parts = []
    for i, (q, v) in enumerate(zip(raw, vals)):
        lab = re.sub(r"\s+", "", str(q.get("label") or ""))
        room = {5: 4, 6: 3, 7: 3}.get(len(raw), 6) if X.portrait else 6
        if len(lab) > room:
            _err(fx, f"`parts[{i}].label`「{lab}」太长：{len(raw)} 项时最多 {room} 个字")
        pc = v / tot * 100
        show = str(q.get("show") or (f"{q['value']}{p['unit']}" if p.get("unit") else f"{pc:.0f}%"))
        parts.append({"label": lab, "value": v, "show": show})
    focus = p.get("focus")
    if isinstance(focus, str) and not focus.isdigit():
        names = [q["label"] for q in parts]
        if focus not in names:
            _err(fx, f"`focus`「{focus}」不在 parts 里，可用：{' '.join(names)}")
        focus = names.index(focus)
    focus = -1 if focus is None else int(focus)
    inp = re.sub(r"\s+", "", str(p.get("input") or ""))
    if len(inp) > 6:
        _err(fx, f"`input`「{inp}」太长：最多 6 个字，例如 193个、30元")
    hit = _hit(X, p, t, d, None, 0.28, 0.9, 2.2, 1.5)
    inner, bottom = _title(X, cid, t, p, 0.15, shadow=True, max_lines=1 if inp and X.portrait else 2)
    stage3d.scene(X, cid, t, d, js=_scene(fx), cfg={"parts": parts, "input": inp, "focus": focus, "slot": [590, bottom + 80 if bottom else 380] if X.portrait else [round(A.frame(X, p)["x0"]), max(330, bottom + 120)]}, cues={"hit": hit, "go": 0.12}, inner=inner, p=p)
    X.sfx(t + 0.12, "whoosh_soft", 0.45)
    X.sfx(t + hit, "bell", 0.65, at="hit")
    X.sfx(t + hit + 0.05, "whoosh_2", 0.45)
    for i in range(len(parts)):
        X.sfx(t + hit + 0.95 + i * 0.09, f"tick_{i % 3 + 2}", 0.35, at="hit")


# ================================================================================================ explode_view
KINDS = ("glass", "image", "board", "battery", "metal", "gear", "card")
KIND_WORDS = (("glass", "玻璃|盖板|屏幕|镜片"), ("battery", "电池|电量|能源"), ("board", "主板|芯片|电路|算力|代码|程序"), ("gear", "齿轮|机芯|传动"), ("metal", "外壳|后盖|中框|底座|支架|框架"))


def explode_view(X, cid, t, d, p):
    """layers [{name, note, kind, media, color, cue}] 2–7，从上到下 · title · close (默认一直开着；true / "@词" / 秒数：那一刻合上) · cue (拉开的时刻)"""
    fx = "explode_view"
    raw = p.get("layers") or p.get("items")
    if isinstance(raw, str):
        raw = [s for s in re.split(r"[|、,，]", raw) if s.strip()]
    if not isinstance(raw, list) or not 2 <= len(raw) <= 7:
        _err(fx, '`layers` 要写 2–7 层，从上到下，例如 [{"name": "字幕"}, {"name": "动效"}, {"name": "画面", "media": "shots/a.png"}, {"name": "声音"}]')
    n, layers, images = len(raw), [], {}
    room = 4 if X.portrait else 6
    for i, q in enumerate(raw):
        q = q if isinstance(q, dict) else {"name": q}
        name, note = re.sub(r"\s+", "", str(q.get("name") or q.get("label") or "")), str(q.get("note") or "").strip()
        if not name or len(name) > room:
            _err(fx, f"`layers[{i}].name`「{name}」要写 1–{room} 个字")
        most = 0 if n > 5 else 5 if X.portrait else {2: 9, 3: 9, 4: 7, 5: 5}[n]
        if note and len(note) > most:
            _err(fx, f"`layers[{i}].note`「{note}」放不下：{'6 层以上不能写 note' if n > 5 else f'{n} 层时最多 {most} 个字'}")
        kind = str(q.get("kind") or ("image" if q.get("media") else next((k for k, w in KIND_WORDS if re.search(w, name)), "card"))).lower()
        if kind not in KINDS:
            _err(fx, f"`layers[{i}].kind`「{kind}」不认识，可用：{' '.join(KINDS)}")
        if kind == "image":
            if not q.get("media"):
                _err(fx, f"`layers[{i}]` 是 image，要写 `media`（图片路径）")
            images[f"p{i}"] = q["media"]
        layers.append({"name": name, "note": note, "kind": kind, "key": f"p{i}", "color": q.get("color")})
    head, top = _title(X, cid, t, p, 0.2)
    go = 0.55 if p.get("cue") is None else max(0.3, min(K.U.when(X, p["cue"], t, t + 0.55) - t, max(0.55, d - 2.4)))
    shut = p.get("close", False)                # the stack stays open; it only claps shut when the beat asks for it
    snap = shut not in (None, False, "", "false", "no")
    hit = min(d - 0.5, go + 1.2)
    if snap:
        when = K.U.when(X, None if shut in (True, "true", "yes") else shut, t, t + max(go + 2.4, d - 1.3)) - t
        hit = max(go + 1.85, min(when, d - 0.8))
    a, b = go + 1.15, (hit - 0.75 if snap else d - 0.3)
    cues, before = {"go": go, "hit": hit}, -1.0
    if b - a >= 0.28 * n:                      # time enough to show the layers one by one
        for i, q in enumerate(raw):
            q = q if isinstance(q, dict) else {}
            c, dflt = q.get("cue"), t + a + (b - a) * i / n
            if c is None:
                s = X.spoken_at(layers[i]["name"], t + a, t + b) if hasattr(X, "spoken_at") else None
                dflt = s if s is not None else dflt
            v = max(before + 0.2, min(b - 0.1, K.U.when(X, c, t, dflt) - t))
            cues[f"l{i}"] = before = v
            X.sfx(t + v, f"tick_{i % 3 + 2}", 0.35, at="hit")
    text = "".join(q["name"] for q in layers)
    stage3d.scene(X, cid, t, d, js=_scene(fx), cfg={"layers": layers, "snap": snap, "top": round(top), "names": True}, images=images, text=text, cues=cues, inner=head, p=p)
    X.sfx(t + go, "whoosh_2", 0.5)
    X.sfx(t + go + 0.12, "click_2", 0.4, at="hit")
    if snap:
        X.sfx(t + hit - 0.4, "whoosh_soft_2", 0.45)
        X.sfx(t + hit, "hit_2", 0.7, at="hit")


FX = {"device_hero": device_hero, "vault_open": vault_open, "gear_train": gear_train, "number_wheels": number_wheels, "cube_solve": cube_solve, "prism_split": prism_split, "explode_view": explode_view}
