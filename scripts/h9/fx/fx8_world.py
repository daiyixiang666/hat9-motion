"""fx8 world · places a camera travels through, in real 3D (engine: h9/stage3d.py, scenes: runtime/fx8_world.js).

gallery_walk   3–6 pictures hang in a row of real rooms; the visitor walks, turns to each, and goes on through the next doorway
popup_book     a thick book opens; paper scenery stands up by the angle of its two pages, trembles and settles
monolith       a colossal slab in desert / snow / fog / sea; the sentence is cut right through it, the last stone in the key
               word breaks on the cue and the sun comes through
sea_mirror     letters as tall as a house stand in the sea at dusk; a swell wets them, then their edges light up
infinity_room  a number of light in a room of mirrors; a change runs through its copies from near to far
time_tunnel    gates of years in a tunnel of light rings, one ring = one step of years, distances true to time
paper_plane    a letter folds itself into a plane by seven real folds, flies past 2–5 folded-paper landmarks over a sea of
               torn-paper clouds and lands on the last word

Every place fills the frame with its own sky and light; the style gives the type and the accent. Python reads and checks
the parameters, breaks the lines and sets the times; the pictures are made in the scene scripts.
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
from h9 import fit, stage3d

SRC = pathlib.Path(__file__).resolve().parents[3] / "runtime" / "fx8_world.js"
PUNCT = "，。！？、；：,.!?;:…—"


# ------------------------------------------------------------------------------------------------ shared small parts
def _scenes(cache={}):
    """runtime/fx8_world.js cut at its //@@ lines → {name: source}."""
    if not cache:
        name = None
        parts = {}
        for line in SRC.read_text(encoding="utf-8").splitlines():
            if line.startswith("//@@ "):
                name = line[5:].strip()
                parts[name] = []
            elif name:
                parts[name].append(line)
        for k, v in parts.items():
            cache[k] = "\n".join(v)
    return cache


def _js(name):
    s = _scenes()
    return s["common"] + "\n" + s[name]


def _err(fx, msg):
    raise SystemExit(f"{fx}：{msg}")


def _wide(ch):
    return ord(ch) >= 0x2e80


def _em(s):
    """rough width of a string in em (a Chinese character = 1)."""
    w = 0.0
    for ch in s:
        if _wide(ch):
            w += 1.02
        elif ch == " ":
            w += 0.28
        elif ch.isupper() or ch.isdigit():
            w += 0.66
        else:
            w += 0.56
    return w


def _str(fx, p, key, need=True, max_em=16.0, what="一句话"):
    raw = p.get(key)
    s = re.sub(r"\s+", " ", str(raw if raw is not None else "")).strip()
    if not s:
        if need:
            _err(fx, f"缺少 `{key}`：{what}")
        return ""
    if _em(s.replace("|", "")) > max_em * 1.025:
        _err(fx, f"`{key}`「{s}」太长：最多约 {int(max_em)} 个汉字（字母按半个算），请缩短或拆成两拍")
    return s


def _choice(fx, p, key, names, dflt):
    v = p.get(key)
    if v is None or v == "":
        return dflt
    v = str(v).strip().lower()
    if v not in names:
        _err(fx, f"`{key}` 没有「{p.get(key)}」，可用：{' '.join(k for k in names)}")
    return names[v]


def _land(X, p, t, d, say, share, lo, back):
    """the landing in seconds inside the beat: `cue` / `at` ("@词" or seconds), else when the narration says it, else a share of the beat."""
    dflt = t + d * share
    v = p.get("cue") if p.get("cue") is not None else p.get("at")
    if v is None and say:
        s = X.spoken_at(str(say), t, t + d)
        if s is not None:
            dflt = s
    hit = K.U.when(X, v, t, dflt) - t
    return max(min(lo, d - back), min(hit, d - back))


def _note(text, width):
    """a note on one line, or on two of about the same length, broken between words (after a comma when there is one near)."""
    if not text:
        return []
    if _em(text) <= width * 1.16:
        return [text]
    toks = fit.tokens(text)
    best = [text]
    top = 99.0
    for i in range(1, len(toks)):
        a = "".join(toks[:i]).strip()
        b = "".join(toks[i:]).strip()
        worst = max(_em(a), _em(b)) - (2.0 if a[-1:] in PUNCT else 0.0)
        if worst < top:
            top = worst
            best = [a, b]
    return best


def _break(text, keep, score):
    """the lines with the highest score(lines): `|` and punctuation break by hand, everything else breaks between words,
    at the places the shared line breaker likes (h9/fit.py); `keep` stays whole."""
    parts = [s.strip() for s in re.split(r"[|\n" + re.escape(PUNCT) + r"]+", text) if s.strip()]
    options = []
    for part in parts:
        at = part.rfind(keep) if keep else -1
        marks = tuple(at <= i < at + len(keep) for i in range(len(part))) if at >= 0 else ()
        ways = []
        for n in range(1, 6 if len(parts) < 4 else 3):
            way = fit._split(part, n, marks=marks)
            if way not in ways:
                ways.append(way)
        options.append(ways)
    best = None
    top = -1.0
    for choice in itertools.product(*options):
        lines = []
        toll = 0.0
        for got, cost in choice:
            lines += got
            toll += cost
        s = score(lines) * 0.92 ** (toll + len(lines) - len(parts))      # every break of ours costs a little size
        if len(lines) > 1 and any(_em(q) < 1.2 and q != keep for q in lines):
            s *= 0.8                                  # one lonely character on a line
        if s > top:
            top = s
            best = lines
    return best


def _last_words(text):
    """the end of a sentence, to light up: its last word and what hangs on it (辞职了), never half a word"""
    out = ""
    for tk in reversed(fit.tokens(re.sub("[" + re.escape(PUNCT) + "]", "", text))):
        out = tk + out
        if len(out.strip()) > 1:
            break
    return out.strip()


# ================================================================================================ monolith
SETTINGS = {"desert": "desert", "snow": "snow", "fog": "fog", "sea": "sea", "沙漠": "desert", "雪原": "snow", "雪": "snow", "雾": "fog", "海": "sea"}


def monolith(X, cid, t, d, p):
    """text (≤ 16 字) · key (句中的关键词) · setting (desert snow fog sea) · cue"""
    fx = "monolith"
    if d < 3.2:
        _err(fx, f"这一拍只有 {d:.1f} 秒，至少要 3.2 秒（建议 5–8 秒）")
    text = _str(fx, p, "text", what="要刻在碑上的一句话，最多 16 个字")
    plain = text.replace("|", "")
    key = re.sub(r"\s+", " ", str(p.get("key") or "")).strip()
    if key and key not in plain:
        _err(fx, f"`key`「{key}」不在 `text`「{text}」里")
    if not key:
        key = _last_words(plain)
    setting = _choice(fx, p, "setting", SETTINGS, "desert")
    room_h, room_w = (4.6 - 1.14, 3.0) if X.portrait else (4.5 - 0.85, 5.6)

    def score(lines):
        h = 0.95 + 1.14 * (len(lines) - 1)
        w = max(_em(s) for s in lines)
        return min(room_h / (h + 0.62), room_w / (w + 1.0))
    lines = _break(text, key, score)
    at = [i for i, s in enumerate(lines) if key in s]
    rows = []
    for i, s in enumerate(lines):
        k0 = s.rfind(key) if at and i == at[-1] else -1
        row = []
        for j, ch in enumerate(s):
            row.append({"ch": ch, "key": 1 if k0 >= 0 and k0 <= j < k0 + len(key) else 0})
        rows.append(row)
    hit = _land(X, p, t, d, key, 0.5, 1.7, 1.3)
    cfg = {"setting": setting, "lines": rows, "birds": int(A.number(fx, p, "birds", 11, 0, 40)), "coat": p.get("coat")}
    stage3d.scene(X, cid, t, d, js=_js("monolith"), cfg=cfg, text=plain, cues={"hit": hit}, p=p)
    X.sfx(t + 0.05, "whoosh_deep", 0.4)
    X.sfx(t + hit - 0.75, "tick_2", 0.4, at="hit")
    X.sfx(t + hit - 0.35, "tick_3", 0.5, at="hit")
    X.sfx(t + hit, "boom", 0.9, at="hit")


# ================================================================================================ paper_plane
SHAPES = {"tower": "tower", "peak": "peak", "balloon": "balloon", "city": "city", "forest": "forest", "pagoda": "pagoda", "boat": "boat",
          "灯塔": "tower", "雪山": "peak", "山": "peak", "气球": "balloon", "城市": "city", "森林": "forest", "塔": "pagoda", "船": "boat"}
GUESS = [("灯塔", "tower"), ("山", "peak"), ("峰", "peak"), ("球", "balloon"), ("城", "city"), ("市", "city"), ("公司", "city"), ("楼", "city"), ("林", "forest"), ("树", "forest"),
         ("船", "boat"), ("海", "boat"), ("港", "boat"), ("寺", "pagoda"), ("塔", "pagoda"), ("古", "pagoda")]


def paper_plane(X, cid, t, d, p):
    """letter (信纸上的一句话) · stops [地标名 或 {label, shape, at}] 2–5 个 · end (落在哪个词上) · time (dawn dusk) · cue"""
    fx = "paper_plane"
    if d < 6.0:
        _err(fx, f"这一拍只有 {d:.1f} 秒，至少要 6 秒（建议 9–14 秒，每个地标约 1.6 秒）")
    letter = _str(fx, p, "letter", max_em=20, what="写在信纸上的开头那句话，最多 20 个字")
    end = _str(fx, p, "end", max_em=6.2, what="飞机最后落在哪个词上，最多 6 个字").replace("|", "")
    raw = A.texts(fx, p, "stops", 2, 5)
    if len(raw) < 2:
        _err(fx, "`stops` 要 2–5 个地标，例如 [\"灯塔\", \"雪山\", {\"label\": \"第三站\", \"shape\": \"city\"}]")
    cycle = ["tower", "peak", "balloon", "city", "forest"]
    used = []
    stops = []
    for s in raw:
        name = s["text"]
        if _em(name) > 8.2:
            _err(fx, f"`stops` 里的「{name}」太长：每个地标名最多 8 个字")
        shape = _choice(fx, s, "shape", SHAPES, None)
        if shape is None:
            shape = next((v for k, v in GUESS if k in name), None)
            if shape is None or shape in used:
                shape = next((c for c in cycle if c not in used), cycle[len(used) % 5])
        used.append(shape)
        stops.append({"label": name, "shape": shape})
    n = len(stops)
    if d < 1.15 * n + 2.7:
        _err(fx, f"{n} 个地标放不进 {d:.1f} 秒：至少要 {1.15 * n + 2.7:.1f} 秒，或者少写几个")
    fold = min(1.1, 0.085 * d)
    off = fold + max(1.35, min(2.7, 0.18 * d))
    hit = _land(X, p, t, d, end, 0.89, max(4.6, off + 1.3 * n + 1.7), 1.4)   # every stop gets its time even when the last word is said early
    room = hit - off
    pre = min(1.45, 0.19 * room)
    loop = room >= pre + (n - 1) * 1.45 + 4.4 and p.get("loop") is not False
    post = 4.2 if loop else min(2.7, 0.34 * room)
    items = []
    for s in raw:
        items.append({"text": s["text"], "at": s.get("at")})
    when = [x - t for x in A.cues(X, p, items, t, d, start=(off + pre) / d, end=(hit - post) / d, gap=0.6)]
    last = hit - post
    first = off + pre
    step = (last - first) / max(1, n - 1)
    gap = max(0.75, min(1.1, step * 0.8))
    for i in range(n):                                # keep the order, a minimum distance, and room for the landing
        lo = first if i == 0 else when[i - 1] + gap
        when[i] = max(lo, min(when[i], last - (n - 1 - i) * gap))
        stops[i]["t"] = round(when[i], 3)
    passing = min(0.62, 0.55 * gap)
    dark = A._is_dark(X.S["tokens"]["bg"])
    time = _choice(fx, p, "time", {"dawn": "dawn", "dusk": "dusk", "早": "dawn", "傍晚": "dusk"}, "dusk" if dark else "dawn")

    def sheet(lines):
        return min(4.7 / max(_em(s) for s in lines), 5.0 / (1.42 * len(lines)), 1.4)
    rows = _break(letter, "", sheet)
    ends = _break(end, "", lambda ls: min(2.75 / max(_em(s) for s in ls), 1.55) * (0.9 if len(ls) > 1 else 1) if X.portrait else (1.0 if len(ls) == 1 else 0.5))
    cfg = {"time": time, "letter": rows, "stops": stops, "end": ends, "loop": round(when[-1] + passing + 0.12, 3) if loop else 0,
           "pass": round(passing, 3), "land": round(min(1.75, 0.62 * (hit - when[-1])), 3), "gap": round(max(8.0, min(15.0, 8.4 * (when[1] - when[0]))), 2)}
    stage3d.scene(X, cid, t, d, js=_js("paper_plane"), cfg=cfg, text="".join(rows) + "".join(s["label"] for s in stops) + end, cues={"fold": fold, "off": off, "hit": hit}, p=p)
    each = (off - 0.35 - fold) / 7
    for k in range(7):
        X.sfx(t + fold + each * (k + 0.75), ("paper", "paper_2", "paper_3")[k % 3], 0.5, at="hit")
    X.sfx(t + off - 0.1, "whoosh", 0.7)
    for w in when:
        X.sfx(t + w + 0.2, "whoosh_soft", 0.45)
    if loop:
        X.sfx(t + cfg["loop"], "whoosh_2", 0.5)
    X.sfx(t + hit - 0.85, "paper_2", 0.6, at="hit")
    X.sfx(t + hit, "tap_2", 0.7, at="hit")


# ================================================================================================ sea_mirror
TIMES = {"dusk": "dusk", "dawn": "dawn", "night": "night", "黄昏": "dusk", "傍晚": "dusk", "清晨": "dawn", "黎明": "dawn", "夜": "night", "夜晚": "night"}


def sea_mirror(X, cid, t, d, p):
    """text (≤ 8 字，| 换行) · sub (≤ 14 字，灯亮前后从水里升起，最晚在 62 % 处) · time (dusk dawn night) · cue"""
    fx = "sea_mirror"
    if d < 3.6:
        _err(fx, f"这一拍只有 {d:.1f} 秒，至少要 3.6 秒（建议 5–8 秒）")
    text = _str(fx, p, "text", max_em=8.4, what="立在海里的大字，最多 8 个字")
    sub = _str(fx, p, "sub", need=False, max_em=14.4, what="第二行小字，最多 14 个字")
    time = _choice(fx, p, "time", TIMES, "dusk")
    box_w, box_h = (2.42, 2.18) if X.portrait else (6.5, 2.42)

    def score(lines):
        if len(lines) > (3 if X.portrait else 2):
            return 0.0
        return min(box_w / max(_em(q) for q in lines), box_h / (0.95 + 1.14 * (len(lines) - 1)))
    lines = _break(text, "", score)
    if not lines or score(lines) <= 0:
        _err(fx, f"`text`「{text}」分成的行太多：竖屏最多 3 行，横屏最多 2 行")
    say = p.get("sub") if p.get("sub") else lines[-1]
    hit = _land(X, p, t, d, lines[-1] if not sub else say, 0.56, 2.2, 1.6 if sub else 1.2)
    rows = [[{"ch": ch} for ch in q if ch != " "] for q in lines]
    swell = max(0.9, hit - 2.1)
    if sub:                                            # in a short beat the wave starts earlier: it has passed the second line before that is up
        up = min(0.62 * d, d - 1.2)
        way = (2.57 if X.portrait else 3.55) / 1.75
        swell = min(swell, max(0.25, up - 0.35 - way))
    cfg = {"time": time, "lines": rows, "sub": sub, "swell": round(swell, 3), "light": p.get("light")}
    stage3d.scene(X, cid, t, d, js=_js("sea_mirror"), cfg=cfg, text="".join(lines) + sub, cues={"hit": hit}, p=p)
    X.sfx(t + 0.05, "whoosh_deep", 0.35)
    X.sfx(t + swell - 0.15, "whoosh_soft", 0.6)
    for i in range(min(6, sum(len(r) for r in rows))):
        X.sfx(t + hit + 0.09 * i, "tick", 0.35, at="hit")
    X.sfx(t + hit, "bell", 0.5, at="hit")


# ================================================================================================ infinity_room
def _counted(fx, p):
    """from / to → the strings the number passes through (same decimals, same thousands separators as `to`)."""
    a = A.number(fx, p, "from")
    b = A.number(fx, p, "to")
    if a is None or b is None:
        _err(fx, "`from` 和 `to` 要一起写，例如 \"from\": 1200, \"to\": 3000；只想显示文字就用 `text`")
    raw = str(p.get("to"))
    dec = len(raw.split(".")[1].rstrip("% ")) if "." in raw else 0
    unit = str(p.get("unit") or "").strip()
    if not unit and raw.endswith("%"):
        unit = "%"
    comma = "," in raw or (abs(b) >= 10000 and dec == 0) or "," in str(p.get("from"))
    out = []
    for k in range(10):
        u = k / 9
        v = a + (b - a) * (u * u * (3 - 2 * u))
        s = f"{v:,.{dec}f}" if comma else f"{v:.{dec}f}"
        out.append(s + unit)
    return out


def infinity_room(X, cid, t, d, p):
    """from + to (+ unit) 或 text (≤ 6 字) · label (≤ 14 字) · colors [前, 后] · cue"""
    fx = "infinity_room"
    if d < 3.6:
        _err(fx, f"这一拍只有 {d:.1f} 秒，至少要 3.6 秒（建议 5–7 秒）")
    count = p.get("to") is not None or p.get("from") is not None
    frames = _counted(fx, p) if count else [_str(fx, p, "text", max_em=6.2, what="挂在镜屋里的字或数字，最多 6 个字；要数字变化就写 `from` 和 `to`")]
    if max(_em(s) for s in frames) > 6.3:
        _err(fx, f"数字「{frames[-1]}」太长：最多约 8 位，请换单位（例如 1.2 亿）")
    label = _str(fx, p, "label", need=False, max_em=14.4, what="数字下面的说明，最多 14 个字")
    colors = p.get("colors")
    if colors is not None and (not isinstance(colors, (list, tuple)) or len(colors) != 2):
        _err(fx, "`colors` 要两个颜色：[变化前, 变化后]，例如 [\"#bcd4ff\", \"#ff7a4a\"]")
    word = _land(X, p, t, d, frames[-1] if count else None, 0.42, 1.75, 1.9)      # the nearest number stands on its word …
    go = word - 0.4
    hit = min(d - 0.9, word + max(1.2, min(2.0, 0.32 * d)))                        # … and the change then runs away into the mirrors
    cfg = {"frames": frames, "count": bool(count), "label": label, "colors": list(colors) if colors else None}
    stage3d.scene(X, cid, t, d, js=_js("infinity_room"), cfg=cfg, text="".join(frames), cues={"go": go, "hit": hit}, p=p)
    X.sfx(t + 0.1, "whoosh_deep", 0.55)
    X.sfx(t + go, "hit", 0.6, at="hit")
    n = 7
    for i in range(1, n):
        X.sfx(t + go + (hit - go) * i / n, "tick", 0.42 * (1 - 0.09 * i), at="hit")
    X.sfx(t + hit, "bell", 0.4, at="hit")


# ================================================================================================ time_tunnel
UNITS = [1 / 12, 0.25, 1, 2, 5, 10, 20, 50, 100, 200, 500, 1000]


def _year(fx, v):
    m = re.match(r"^\s*(前|公元前|-)?\s*(\d{1,5})(?:[.\-/年](\d{1,2}))?", str(v))
    if not m:
        _err(fx, f"`year`「{v}」读不出年份，写成 1969、\"1969.7\" 或 \"前221\"")
    y = int(m.group(2)) + (min(12, max(1, int(m.group(3)))) - 1) / 12 if m.group(3) else float(m.group(2))
    return -y if m.group(1) else y


def _door_score(lines, big):
    """how good the text of a door looks in these lines: few lines, large letters."""
    share = {1: 1.0, 2: 0.9, 3: 0.5}.get(len(lines), 0.0)
    widest = max(_em(q) for q in lines)
    return share * min(1.0, big / widest)


def _door_lines(text, big):
    """the lines on a door. Unlike a greedy wrap this also tries a short first line (第一颗 / 人造卫星), always between whole words."""
    best = _break(text, "", lambda ls: _door_score(ls, big))
    if re.search(r"[|\n" + re.escape(PUNCT) + r"]", text.strip()):
        return best                                    # broken by hand
    words = fit.tokens(text)
    top = _door_score(best, big)
    if len(best) > 1 and _loose_end(words, best):
        top *= 0.8
    n = len(words)
    cuts = [[a] for a in range(1, n)]
    for a in range(1, n):
        for b in range(a + 1, n):
            cuts.append([a, b])
    for cut in cuts:
        edges = [0] + cut + [n]
        lines = []
        for i in range(len(edges) - 1):
            lines.append("".join(words[edges[i]:edges[i + 1]]).strip())
        if any(_em(q) < 1.2 for q in lines):
            continue
        score = _door_score(lines, big)
        if _loose_end(words, lines):
            score *= 0.8
        widths = [_em(q) for q in lines]
        score *= 1 - 0.02 * (max(widths) - min(widths))      # of two equal breaks the more even one
        if score > top + 1e-9:
            top = score
            best = lines
    return best


def _loose_end(words, lines):
    """True when a line that goes on ends with a one-character word (…绕 / 地球…): it belongs to the word after it."""
    ends = set()
    n = 0
    for w in words:
        size = len(re.sub(r"\s", "", w))
        n += size
        if size == 1 and _wide(w.strip()[0]):
            ends.add(n)
    n = 0
    for q in lines[:-1]:
        n += len(re.sub(r"\s", "", q))
        if n in ends:
            return True
    return False


def time_tunnel(X, cid, t, d, p):
    """items [{year, text, media?, focus?, at?}] 3–12 个，按年份排好 · colors [过去, 现在]"""
    fx = "time_tunnel"
    items = p.get("items")
    if not isinstance(items, (list, tuple)) or not 3 <= len(items) <= 12:
        _err(fx, "`items` 要 3–12 个，例如 [{\"year\": 1969, \"text\": \"第一次登月\"}, …]")
    n = len(items)
    if d < 1.55 * n + 0.9:
        _err(fx, f"{n} 道门至少要 {1.55 * n + 0.9:.1f} 秒（现在 {d:.1f} 秒，建议每道门 2–2.6 秒）")
    rows = []
    images = {}
    for i, it in enumerate(items):
        if not isinstance(it, dict) or it.get("year") is None:
            _err(fx, f"第 {i + 1} 项缺少 `year`")
        txt = _str(fx, it, "text", max_em=18, what=f"第 {i + 1} 道门上的一句话，最多 18 个字")
        yr = str(it.get("label") or it["year"]).strip()
        if _em(yr) > 4.6:
            _err(fx, f"第 {i + 1} 项的年份「{yr}」太长：最多约 6 个数字，用 `label` 写短一点")
        row = {"year": yr, "y": _year(fx, it["year"]), "text": txt, "at": it.get("at")}
        if it.get("media"):
            m = it["media"]
            src = str(m.get("src") if isinstance(m, dict) else m)
            if re.search(r"\.(mp4|mov|webm|m4v|mkv)$", src, re.I):
                _err(fx, f"第 {i + 1} 项的 `media` 要用图片（jpg / png / webp），这里不能放视频")
            row["img"] = f"m{i}"
            f = it.get("focus", 0.32)
            if isinstance(f, (int, float)):
                f = [None, f]
            good = isinstance(f, list) and len(f) == 2 and isinstance(f[1], (int, float)) and 0 <= f[1] <= 1
            if not good or not (f[0] is None or isinstance(f[0], (int, float)) and 0 <= f[0] <= 1):
                _err(fx, f"第 {i + 1} 项的 `focus` 要写 0–1 的小数（主体在从上往下几成处，例如 0.3），或者 [从左往右, 从上往下]，例如 [0.7, 0.3]")
            row["focus"] = f
            images[f"m{i}"] = src
        rows.append(row)
    for i in range(1, n):
        if rows[i]["y"] <= rows[i - 1]["y"]:
            _err(fx, f"年份要从早到晚：第 {i + 1} 项（{rows[i]['year']}）不晚于前一项（{rows[i - 1]['year']}）")
    total = rows[-1]["y"] - rows[0]["y"]
    least = min(rows[i]["y"] - rows[i - 1]["y"] for i in range(1, n))
    scale = max(8.5 / least, 26 * (n - 1) / total)               # metres per year: the closest two gates still have room between them
    if scale * total > 900:
        _err(fx, "这些年份的间隔相差太大（最小的间隔 " + f"{least:g} 年，全长 {total:g} 年）：距离是按真实年份画的，请去掉挨得太近的一项，或拆成两拍")
    unit = next((u for u in UNITS if u * scale >= 0.72), UNITS[-1])
    pitch = unit * scale
    major = 12 if unit < 0.1 else 4 if unit < 1 else 5 if unit in (2, 20, 200) else 10
    y0 = rows[0]["y"]
    base = y0 if unit < 1 else (y0 // unit) * unit
    phase = 0
    while phase < major and abs((round(base / unit) + phase) % major) > 1e-6:
        phase += 1
    marks = []
    k = 0
    step = unit * major
    m0 = (y0 // step) * step
    while m0 + k * step <= rows[-1]["y"] + step and len(marks) < 40:
        y = m0 + k * step
        if y > y0 - 1e-6 and all(abs(y - r["y"]) * scale > 2.4 for r in rows):
            marks.append([round((y - y0) * scale, 3), ("前" if y < 0 else "") + f"{abs(y):.0f}"])
        k += 1
    auto = [{"text": r["text"] if X.spoken_at(r["text"], t, t + d) is not None else r["year"], "at": r["at"]} for r in rows]
    when = [x - t for x in A.cues(X, p, auto, t, d, start=min(0.16, 1.5 / d), end=1 - 1.45 / d, gap=1.55)]
    for i in range(n):
        lo = 0.7 if i == 0 else when[i - 1] + 1.55
        when[i] = max(lo, min(when[i], d - 1.0 - 1.55 * (n - 1 - i)))
    gates = []
    for r, w in zip(rows, when):
        s = r["text"]
        big = (9.4 if X.portrait else 5.1) if r.get("img") else 4.9 if X.portrait else 7.0      # on a picture: low and small (9:16), or in the left half (16:9)
        lines = _door_lines(s, big)
        if len(lines) > 3:
            _err(fx, f"「{s}」分成了 {len(lines)} 行：门板上最多 3 行，少用几个 | 或标点")
        gates.append({"year": r["year"], "s": round((r["y"] - y0) * scale, 3), "t": round(w, 3), "lines": lines, "img": r.get("img"), "focus": r.get("focus") or [None, 0.32]})
    cfg = {"gates": gates, "pitch": round(pitch, 5), "major": major, "phase": phase, "marks": marks, "colors": p.get("colors")}
    text = "".join(r["year"] + r["text"] for r in rows) + "前0123456789"
    stage3d.scene(X, cid, t, d, js=_js("time_tunnel"), cfg=cfg, text=text, images=images, p=p)
    for i, w in enumerate(when):
        X.sfx(t + w - min(0.55, 0.5 * w), "whoosh", 0.55)
        X.sfx(t + w, "slam" if i == n - 1 else "hit", 0.75 if i == n - 1 else 0.6, at="hit")


# ================================================================================================ gallery_walk
def gallery_walk(X, cid, t, d, p):
    """items [{media, title, note?, at?}] 3–6 件 · walls [颜色, …]"""
    fx = "gallery_walk"
    items = p.get("items")
    if not isinstance(items, (list, tuple)) or not 3 <= len(items) <= 6:
        _err(fx, "`items` 要 3–6 件作品，例如 [{\"media\": \"assets/a.jpg\", \"title\": \"第一家店\", \"note\": \"1984 年\"}, …]")
    n = len(items)
    if d < 1.7 * n + 0.9:
        _err(fx, f"{n} 件作品至少要 {1.7 * n + 0.9:.1f} 秒（现在 {d:.1f} 秒，建议每件 2.5–3 秒）")
    images = {}
    video = None
    rows = []
    for i, it in enumerate(items):
        if not isinstance(it, dict) or not it.get("media"):
            _err(fx, f"第 {i + 1} 件缺少 `media`（照片或一段视频）")
        title = _str(fx, it, "title", max_em=10.3 if X.portrait else 13, what=f"第 {i + 1} 件的名字，最多 10 个字")
        note = _str(fx, it, "note", need=False, max_em=26, what="作品旁的一行说明，最多 26 个字")
        row = {"title": title, "at": it.get("at")}
        m = it["media"]
        src = str(m.get("src") if isinstance(m, dict) else m)
        if re.search(r"\.(mp4|mov|webm|m4v|mkv)$", src, re.I):
            if video is not None:
                _err(fx, "一次最多放一段视频，其余请用照片")
            video = m
            row["video"] = 1
        else:
            row["img"] = f"m{i}"
            images[f"m{i}"] = src
        if X.portrait:
            row["lines"] = [title]
            row["notes"] = _note(note, 14.5)
        else:
            row["lines"] = _break(title, "", lambda ls: 0 if len(ls) > 2 else min(1.0, 6.2 / max(_em(q) for q in ls)) * (1.0 if len(ls) == 1 else 0.86))
            row["notes"] = _note(note, 13.6)
        row["note"] = note
        rows.append(row)
    walls = p.get("walls")
    if walls is not None and (not isinstance(walls, (list, tuple)) or not walls):
        _err(fx, "`walls` 是墙的颜色列表，例如 [\"#1f3a3a\", \"#5a2320\"]")
    when = [x - t for x in A.cues(X, p, [{"text": r["title"], "at": r["at"]} for r in rows], t, d, start=min(0.18, 1.5 / d), end=1 - 1.7 / d, gap=1.6)]
    for i in range(n):
        lo = 1.0 if i == 0 else when[i - 1] + 1.6
        when[i] = max(lo, min(when[i], d - 1.1 - 1.6 * (n - 1 - i)))
    cfg = {"items": [{k: v for k, v in dict(r, t=round(w, 3)).items() if k not in ("at", "title")} for r, w in zip(rows, when)], "walls": list(walls) if walls else None}
    stage3d.scene(X, cid, t, d, js=_js("gallery_walk"), cfg=cfg, text="".join(r["title"] + r["note"] for r in rows), images=images, video=video, p=p)
    for i, w in enumerate(when):
        X.sfx(t + w - 0.2, "click", 0.4)
        if i:
            gone = w - max(0.95, min(2.1, 0.56 * (w - when[i - 1])))
            X.sfx(t + gone + 0.1, "whoosh_soft", 0.4)
            k = gone + 0.25
            while k < w - 0.3:
                X.sfx(t + k, "tick", 0.16)
                k += 0.53


# ================================================================================================ popup_book
THEMES = {"城市": "城市", "city": "城市", "工厂": "工厂", "factory": "工厂", "山海": "山海", "山": "山海", "海": "山海", "nature": "山海", "家": "家", "home": "家", "舞台": "舞台", "stage": "舞台",
          "火箭": "火箭", "rocket": "火箭", "月面": "月面", "月球": "月面", "moon": "月面"}


def popup_book(X, cid, t, d, p):
    """title (封面，≤ 10 字) · spreads [{scene: 城市|工厂|山海|家|舞台|火箭|月面, title (≤ 5 字), text (≤ 12 字), at?}] 2–4 页"""
    fx = "popup_book"
    title = _str(fx, p, "title", max_em=10.4, what="封面上的书名，最多 10 个字")
    spreads = p.get("spreads")
    if not isinstance(spreads, (list, tuple)) or not 2 <= len(spreads) <= 4:
        _err(fx, "`spreads` 要 2–4 页，例如 [{\"scene\": \"城市\", \"title\": \"城市醒了\", \"text\": \"每扇窗都有人醒着\"}, …]")
    n = len(spreads)
    if d < 1.9 * n + 1.0:
        _err(fx, f"{n} 页至少要 {1.9 * n + 1.0:.1f} 秒（现在 {d:.1f} 秒，建议每页 2.8–3.5 秒）")
    rows = []
    for i, q in enumerate(spreads):
        if not isinstance(q, dict):
            _err(fx, f"第 {i + 1} 页要写成 {{\"scene\": …, \"title\": …, \"text\": …}}")
        rows.append({"scene": _choice(fx, q, "scene", THEMES, ["城市", "工厂", "山海", "家"][i]),
                     "title": _str(fx, q, "title", max_em=5.4, what=f"第 {i + 1} 页立起来的大字，最多 5 个字"),
                     "lines": [_str(fx, q, "text", max_em=12.4, what=f"第 {i + 1} 页纸面上的一句话，最多 12 个字")] if q.get("text") else [],
                     "at": q.get("at")})
    when = [x - t for x in A.cues(X, p, [{"text": r["title"], "at": r["at"]} for r in rows], t, d, start=min(0.22, 1.9 / d), end=1 - 1.9 / d, gap=1.8)]
    for i in range(n):
        lo = 1.3 if i == 0 else when[i - 1] + 1.8
        when[i] = max(lo, min(when[i], d - 1.2 - 1.8 * (n - 1 - i)))
    cover = _break(title, "", lambda ls: min(1.0, 5.0 / max(_em(q) for q in ls)) / (1 + 0.45 * (len(ls) - 1)))
    cfg = {"title": cover, "spreads": [{"scene": r["scene"], "title": r["title"], "lines": r["lines"], "t": round(w, 3)} for r, w in zip(rows, when)]}
    stage3d.scene(X, cid, t, d, js=_js("popup_book"), cfg=cfg, text=title + "".join(r["title"] + "".join(r["lines"]) for r in rows), p=p)
    for i, w in enumerate(when):
        dur = max(0.8, min(1.7, w * 0.86)) if i == 0 else max(0.85, min(1.45, 0.52 * (w - when[i - 1])))
        X.sfx(t + w - dur + 0.05, "paper", 0.7)
        X.sfx(t + w - 0.45 * dur, "whoosh_soft", 0.4)
        X.sfx(t + w, "pop", 0.55, at="hit")


FX = {"gallery_walk": gallery_walk, "popup_book": popup_book, "monolith": monolith, "paper_plane": paper_plane, "sea_mirror": sea_mirror, "infinity_room": infinity_room, "time_tunnel": time_tunnel}
