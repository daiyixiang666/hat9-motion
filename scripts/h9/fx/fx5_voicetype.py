"""fx5 voice_type · six effects that choreograph a whole sentence word by word on the real speech:
word_ride · karaoke_fill · stack_slam · split_flap · emphasis_cam · echo_words.

Every word gets its own time from the film's word timestamps (since 0.21.0 measured on the actual recording, see
h9/voicesync.py): a word becomes readable on the frame its first syllable is spoken. The sentence on screen is the
beat's own narration by default (spoken numbers shown as digits: 三千二百五十七亿 -> 3257亿, 百分之九十七点五 -> 97.5%,
meta.caption_fix applied), or `text` when given; `text` is then matched against what is said in the beat (numbers by
value, the rest glyph by glyph), and a `text` that is not said there is a build error rather than a drifting guess.
A film without any voice or words falls back to the honest text-only estimate (voicesync's reading rules: digits
read out, pauses after punctuation), laid from the beat start.

Shared rules (all six): `emphasis` (list of words; default = the numbers + the longest content words) get the
stressed colour and a hit sound on their spoken frame; layout tokens never split a number ("3,938" stays whole) and
never start a line with closing punctuation; long sentences (40+ CJK glyphs) still fit (smaller type, more rows, or a
camera that travels). 16:9 and 9:16 are composed separately; colours come only from the style tokens.

All motion is one draw(T) function per beat, called by a driver tween on the MAIN timeline (a beat-level speed-up
never compresses it, so a word cannot land early) — a pure function of timeline time, seek-safe. Every word's
landing is registered as a word-anchored moment (X.cue_marks / X.cue_log), so the voice-sync gate checks it, and
written to <build>/fx5_voicetype_sync.json for the landing-error report.
"""
import difflib
import importlib.util
import json
import math
import pathlib
import random
import re
import sys

if "h9fx__fx2" not in sys.modules:
    _s = importlib.util.spec_from_file_location("h9fx__fx2", pathlib.Path(__file__).with_name("_fx2.py"))
    sys.modules["h9fx__fx2"] = importlib.util.module_from_spec(_s)
    _s.loader.exec_module(sys.modules["h9fx__fx2"])
A = sys.modules["h9fx__fx2"]
K = A.K
from h9 import cards
from h9 import fit as FT
from h9 import fonts
from h9 import voicesync as VS

FPS = 30.0
FRAME = 1.0 / FPS

# ------------------------------------------------------------------------------------------------ text: tokens
CLOSE = set("，。、；：！？）》」』”’,.;:!?)]}%…—·・")
OPEN = set("（《「『“‘([{")
PUNCT = CLOSE | OPEN | set("\"' ")
PARTICLE = set("了的着过吗呢吧啊么嘛地得")
UNIT_AFTER = set("亿万千百元年月日号倍%％")
FUNC = set("的了是在和也就都而及与着或被把给对从向于很还又这那个我你他她它们之其但所以因为如果然后啊吗呢吧得地要会能将让为以到更最只比")
FUNC_WORDS = {"但是", "所以", "因为", "如果", "然后", "就是", "还是", "其中", "这个", "那个", "我们", "你们", "他们", "一个", "没有", "不是",
              "可以", "已经", "自己", "什么", "怎么", "这样", "那样", "还有", "而且", "或者", "以及", "差不多", "里", "上", "下"}
CN_DIG = {"零": 0, "〇": 0, "一": 1, "二": 2, "两": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}
CN_UNIT = {"十": 10, "百": 100, "千": 1000}
CN_RUN = re.compile(r"[零〇一二两三四五六七八九十百千万亿点]+")


def _jieba():
    from h9 import zhwords
    return zhwords.cutter()


def _cjk(ch):
    o = ord(ch)
    return 0x3400 <= o <= 0x9fff or 0xf900 <= o <= 0xfaff


def _cn_small(s):
    """'三千二百五十七' -> 3257 (no 万/亿 inside); None when not a numeral."""
    if not s:
        return 0
    if all(c in CN_DIG for c in s):
        if len(s) == 1:
            return CN_DIG[s]
        return int("".join(str(CN_DIG[c]) for c in s))
    total = 0
    cur = None
    for c in s:
        if c in CN_DIG:
            cur = CN_DIG[c]
        elif c in CN_UNIT:
            total += (1 if cur is None else cur) * CN_UNIT[c]
            cur = None
        else:
            return None
    if cur is not None:
        total += cur
    return total


def _cn_value(run):
    """a spoken numeral run -> (value, display) or None. 三千二百五十七亿 -> (3.257e11, '3257亿');
    六亿七千四百万 -> (6.74e8, '6.74亿'); 九十七点五 -> (97.5, '97.5'); 二零二四 -> (2024, '2024')."""
    if not any(c in CN_DIG for c in run):
        return None
    if len(run) < 2:
        return None
    if "点" in run:
        a, _, b = run.partition("点")
        if not b or not all(c in CN_DIG for c in b) or any(c in "万亿" for c in a):
            return None
        head = _cn_small(a) if a else 0
        if head is None:
            return None
        txt = f"{head}.{''.join(str(CN_DIG[c]) for c in b)}"
        return float(txt), txt
    if all(c in CN_DIG for c in run):
        txt = "".join(str(CN_DIG[c]) for c in run)
        return float(txt), txt
    big = 0
    rest = run
    parts = []
    for unit, size in (("亿", 10 ** 8), ("万", 10 ** 4)):
        if unit in rest:
            a, _, rest = rest.partition(unit)
            v = _cn_small(a) if a else 1
            if v is None:
                return None
            parts.append((v, unit, size))
    tail = _cn_small(rest) if rest else 0
    if tail is None:
        return None
    for v, _, size in parts:
        big += v * size
    big += tail
    if not parts:
        return float(big), str(big)
    v0, u0, s0 = parts[0]
    frac = (big - v0 * s0) / s0
    if frac == 0:
        return float(big), f"{v0}{u0}"
    q = round(frac, 4)
    if abs(q - frac) < 1e-9 and len(f"{q}".split(".")[1]) <= 2:
        return float(big), f"{v0 + q:g}{u0}"
    # 1亿2345万6789: keep the units as spoken
    out = ""
    for v, u, _ in parts:
        out += f"{v}{u}"
    if tail:
        out += str(tail)
    return float(big), out


def _display_num_value(tok):
    """value of a display token's number: '3257亿元' -> 3.257e11, '97.5%' -> 97.5, '6.74亿' -> 6.74e8, else None."""
    m = re.match(r"([0-9][0-9,]*(?:\.[0-9]+)?)\s*([万亿])?", tok)
    if not m:
        return None
    try:
        v = float(m.group(1).replace(",", ""))
    except ValueError:
        return None
    if m.group(2) == "万":
        v *= 1e4
    elif m.group(2) == "亿":
        v *= 1e8
    return v


def spoken_to_display(chars, fix=None):
    """[(ch, s, e)] spoken glyphs (punctuation kept) -> (display text, [(s, e) per display glyph]).
    Numeral runs become digits (with 百分之 -> %), meta.caption_fix keys are replaced first."""
    raw = "".join(c[0] for c in chars)
    spans = [(c[1], c[2]) for c in chars]
    out = ""
    times = []
    i = 0
    fixes = sorted((fix or {}).items(), key=lambda kv: -len(kv[0]))
    while i < len(raw):
        hit = None
        for k, v in fixes:
            if k and raw.startswith(k, i):
                hit = (k, str(v).replace(" ", ""))
                break
        if hit:
            k, v = hit
            s0, e0 = spans[i][0], spans[i + len(k) - 1][1]
            for _ in v:
                times.append((s0, e0))
            out += v
            i += len(k)
            continue
        pct = raw.startswith("百分之", i)
        j0 = i + 3 if pct else i
        m = CN_RUN.match(raw, j0)
        if m and _cn_value(m.group(0)) is not None:
            run = m.group(0)
            val = _cn_value(run)
            txt = val[1] + ("%" if pct else "")
            s0, e0 = spans[i][0], spans[m.end() - 1][1]
            for _ in txt:
                times.append((s0, e0))
            out += txt
            i = m.end()
            continue
        out += raw[i]
        times.append(spans[i])
        i += 1
    return out, times


def tokenize(text):
    """display text -> layout tokens [{txt, plain, kind: num|lat|cjk, br, lo, hi}] (lo/hi = glyph range in the
    plain text). Numbers keep their separators and the unit glyphs right after them (3,938 · 97.5% · 3257亿元 ·
    2024年); closing punctuation sticks to the token before it, opening punctuation to the one after it; '|' forces
    a row break before the next token."""
    s = str(text or "").replace("*", "")
    plain = s.replace("|", "")
    toks = []
    i = 0
    n = len(s)
    pos = 0                       # index in plain
    brk = False
    jb = _jieba()
    pending_open = ""
    pending_lo = None
    while i < n:
        ch = s[i]
        if ch == "|":
            brk = True
            i += 1
            continue
        if ch.isspace():
            i += 1
            pos += 1
            continue
        if ch in CLOSE and toks:
            toks[-1]["txt"] += ch
            toks[-1]["hi"] = pos + 1
            i += 1
            pos += 1
            continue
        if ch in OPEN or (ch in CLOSE and not toks) or ch in "\"'":
            if pending_lo is None:
                pending_lo = pos
            pending_open += ch
            i += 1
            pos += 1
            continue
        lo = pos
        if ch.isascii() and ch.isdigit():
            j = i
            while j < n and ((s[j].isascii() and s[j].isdigit()) or (s[j] in ".,，:：/-" and j + 1 < n and s[j + 1].isascii() and s[j + 1].isdigit())):
                j += 1
            k = 0
            while j < n and s[j] in UNIT_AFTER and k < 2:
                j += 1
                k += 1
            word = s[i:j]
            kind = "num"
        elif ch.isascii() and ch.isalpha():
            j = i
            while j < n and s[j].isascii() and (s[j].isalnum() or s[j] in "-'.&+") and not (s[j] == "." and (j + 1 >= n or not s[j + 1].isalnum())):
                j += 1
            word = s[i:j]
            kind = "lat"
        else:
            j = i
            while j < n and not s[j].isspace() and s[j] not in PUNCT and s[j] != "|" and not s[j].isascii():
                j += 1
            if j == i:
                j = i + 1
            seg = s[i:j]
            # spoken-style numbers written in Chinese (三千二百五十七亿, 二零二四年) stay one number token
            pieces = []
            last = 0
            for m in CN_RUN.finditer(seg):
                if _cn_value(m.group(0)) is None:
                    continue
                e_ = m.end()
                k_ = 0
                while e_ < len(seg) and seg[e_] in UNIT_AFTER and k_ < 2:
                    e_ += 1
                    k_ += 1
                if m.start() > last:
                    pieces.append((seg[last:m.start()], "cjk"))
                pieces.append((seg[m.start():e_], "num"))
                last = e_
            if last < len(seg):
                pieces.append((seg[last:], "cjk"))
            parts = []
            for txt_, kd in pieces:
                if kd == "num":
                    parts.append((txt_, "num"))
                else:
                    for w in (jb.lcut(txt_, HMM=True) if jb and len(txt_) > 1 else list(txt_)):
                        parts.append((w, "cjk"))
            q = lo
            for w, kd in parts:
                if not w:
                    continue
                toks.append({"txt": pending_open + w, "plain": w, "kind": kd, "br": brk, "lo": pending_lo if pending_lo is not None else q, "hi": q + len(w)})
                pending_open = ""
                pending_lo = None
                brk = False
                q += len(w)
            pos += j - i
            i = j
            continue
        toks.append({"txt": pending_open + word, "plain": word, "kind": kind, "br": brk, "lo": pending_lo if pending_lo is not None else lo, "hi": lo + len(word)})
        pending_open = ""
        pending_lo = None
        brk = False
        pos += j - i
        i = j
    if pending_open and toks:
        toks[-1]["txt"] += pending_open
    # glue: a lone CJK glyph after a number-with-unit stays separate; merge tiny CJK tokens that jieba split from a
    # number ('2600多' + '亿') into the number token so it reads as one quantity
    out = []
    for tk in toks:
        if out and tk["kind"] == "num" and out[-1]["plain"] == "第" and not tk["br"]:
            tk = {**tk, "txt": out[-1]["txt"] + tk["txt"], "plain": "第" + tk["plain"], "lo": out[-1]["lo"], "br": out[-1]["br"]}
            out[-1] = tk
            continue
        if out and out[-1]["kind"] == "num" and tk["kind"] == "cjk" and tk["plain"] in ("多", "多亿", "亿", "万", "多万", "余", "余亿", "元", "亿元", "万元") and not tk["br"]:
            out[-1]["txt"] += tk["txt"]
            out[-1]["plain"] += tk["plain"]
            out[-1]["hi"] = tk["hi"]
            continue
        out.append(tk)
    return out, plain


def _norm_unit(u):
    u = u.lower()
    if u == "两":
        return "二"
    if u == "〇":
        return "零"
    return u


# ------------------------------------------------------------------------------------------------ timing
def _beat_chars(X, t, d):
    """the spoken glyphs (with punctuation) whose words start inside the beat, as [(ch, s, e)]."""
    out = []
    for k in range(len(X.chars)):
        ch, s, e = X.chars[k]
        if s < t - 0.06 or s >= t + d - 0.04:
            continue
        if not out and k and ch.isascii() and ch.isalnum() and X.chars[k - 1][0].isascii() and X.chars[k - 1][0].isalnum():
            continue                                 # the end of a Latin word that began in the beat before
        out.append((ch, s, e))
    # trailing punctuation right after the last glyph
    return out


def _estimate_times(toks, t, d):
    """no voice in the film: the honest text-only estimate (voicesync.estimate's rates), laid from the beat start;
    squeezed (never stretched) to end 0.5 s before the beat does."""
    per = 1.0 / 4.6
    cur = 0.0
    spans = []
    for tk in toks:
        units = VS.reading_units(tk["plain"])
        dur = 0.0
        for u, _ in units:
            if len(u) > 1 and u.isascii():
                dur += VS.latin_syllables(u) * per * 0.9
            else:
                dur += per
        dur = max(dur, per)
        spans.append([cur, cur + dur])
        cur += dur
        last = tk["txt"][-1:]
        if last in VS.STOP:
            cur += 0.45
        elif last in VS.SOFT:
            cur += 0.22
    lead = min(0.3, d * 0.08)
    room = max(0.4, d - lead - 0.5)
    k = 1.0
    if cur > room:
        k = room / cur
    for sp in spans:
        sp[0] = round(t + lead + sp[0] * k, 3)
        sp[1] = round(t + lead + sp[1] * k, 3)
    return spans


def _spoken_runs(chars):
    """numeral runs in the spoken glyphs: [(i0, i1, value)] (百分之 included in the range)."""
    raw = "".join(c[0] for c in chars)
    out = []
    i = 0
    while i < len(raw):
        pct = raw.startswith("百分之", i)
        j0 = i + 3 if pct else i
        m = CN_RUN.match(raw, j0)
        if m and _cn_value(m.group(0)) is not None:
            out.append((i, m.end(), _cn_value(m.group(0))[0]))
            i = m.end()
            continue
        if raw[i].isascii() and raw[i].isdigit():
            j = i
            while j < len(raw) and (raw[j].isdigit() or raw[j] in ".,"):
                j += 1
            try:
                v = float(raw[i:j].replace(",", "").rstrip("."))
                k = j
                if k < len(raw) and raw[k] == "万":
                    v *= 1e4
                elif k < len(raw) and raw[k] == "亿":
                    v *= 1e8
                out.append((i, j, v))
            except ValueError:
                pass
            i = j
            continue
        i += 1
    return out


def _align(F, X, toks, plain, t, d, chars):
    """display tokens -> [(s, e)] from the spoken glyphs `chars` of the beat. Numbers by value, the rest glyph by
    glyph (difflib, 两 = 二); unmatched tokens are interpolated between matched neighbours. Returns (spans, coverage)."""
    n = len(toks)
    spans = [None] * n
    used = [False] * len(chars)
    # 1. numbers by value, in order
    runs = _spoken_runs(chars)
    ri = 0
    for k in range(n):
        if toks[k]["kind"] != "num":
            continue
        v = _display_num_value(toks[k]["plain"])
        if v is None:
            continue
        for r in range(ri, len(runs)):
            a, b, rv = runs[r]
            if rv and abs(rv - v) <= 0.012 * max(abs(v), abs(rv)):
                spans[k] = (chars[a][1], chars[b - 1][2])
                for q in range(a, b):
                    used[q] = True
                ri = r + 1
                break
    # 2. the rest unit by unit
    dis = []          # (unit, token index)
    for k in range(n):
        if spans[k] is not None:
            continue
        for u, _ in VS.reading_units(toks[k]["plain"]):
            dis.append((_norm_unit(u), k))
    spk = []          # (unit, s, e)
    word_ends = set()          # a space or a punctuation mark stands before this unit
    for q in range(len(chars)):
        if used[q]:
            continue
        ch = chars[q][0]
        if not ch.strip() or ch in VS.PUN:
            word_ends.add(len(spk))
            continue
        for u, _ in VS.reading_units(ch):
            spk.append((_norm_unit(u), chars[q][1], chars[q][2]))
    # Latin words arrive glyph by glyph in X.chars: join consecutive ASCII letters back into words
    joined = []
    for k, u in enumerate(spk):
        if joined and k not in word_ends and u[0].isascii() and u[0].isalpha() and joined[-1][0].isascii() and joined[-1][0].isalpha() and abs(joined[-1][2] - u[1]) < 0.02:
            joined[-1] = (joined[-1][0] + u[0], joined[-1][1], u[2])
        else:
            joined.append(u)
    spk = joined
    sm = difflib.SequenceMatcher(None, [x[0] for x in dis], [x[0] for x in spk], autojunk=False)
    matched_units = 0
    got = {}
    for blk in sm.get_matching_blocks():
        for z in range(blk.size):
            k = dis[blk.a + z][1]
            s, e = spk[blk.b + z][1], spk[blk.b + z][2]
            if k in got:
                got[k] = (min(got[k][0], s), max(got[k][1], e))
            else:
                got[k] = (s, e)
            matched_units += 1
    for k, v in got.items():
        spans[k] = v
    total_units = len(dis)
    num_total = sum(1 for k in range(n) if toks[k]["kind"] == "num")
    num_hit = sum(1 for k in range(n) if toks[k]["kind"] == "num" and spans[k] is not None and k not in got)
    cov = (matched_units + num_hit * 2) / max(1, total_units + num_hit * 2 + (num_total - num_hit) * 2)
    # 3. monotonic + interpolate the gaps
    last = None
    for k in range(n):
        if spans[k] is not None:
            if last is not None and spans[k][0] < last - 0.02:
                spans[k] = None                          # out of order (a chance match elsewhere): re-interpolate
                continue
            last = spans[k][0]
    known = [k for k in range(n) if spans[k] is not None]
    if not known:
        return None, 0.0
    for k in range(n):
        if spans[k] is not None:
            continue
        prv = max([q for q in known if q < k], default=None)
        nxt = min([q for q in known if q > k], default=None)
        if prv is None:
            a, b = t + 0.1, spans[nxt][0]
            lo, hi = -1, nxt
        elif nxt is None:
            a, b = spans[prv][1], max(spans[prv][1] + 0.2, min(t + d - 0.3, spans[prv][1] + 0.3 * (n - prv)))
            lo, hi = prv, n
        else:
            a, b = spans[prv][1], spans[nxt][0]
            lo, hi = prv, nxt
        cnt = hi - lo - 1
        pos = k - lo - 1
        w = (b - a) / max(1, cnt)
        spans[k] = (round(a + pos * w, 3), round(a + (pos + 1) * w, 3))
    return spans, cov


def speech(F, X, t, d, p, require=True):
    """the beat's sentence as timed tokens -> dict(toks=[{txt, plain, kind, br, s, e, em, wt, func}], source, est).
    s/e = when the token is spoken (absolute seconds)."""
    raw = p.get("text")
    if raw is not None and not isinstance(raw, (str, int, float)):
        raise SystemExit(f"{F}: `text` 要写成一句话（字符串），现在是 {type(raw).__name__}")
    fix = (X.v.get("meta") or {}).get("caption_fix") or {}
    faces = X.S.get("fonts") or {}
    FACES["display"] = faces.get("display")
    FACES["num"] = faces.get("num") or faces.get("display")
    has_words = bool(getattr(X, "chars", None))
    est = False
    source = "text"
    if raw is not None and str(raw).strip():
        toks, plain = tokenize(str(raw))
        if not toks:
            raise SystemExit(f"{F}: `text` 里没有可显示的字")
        if has_words:
            chars = _beat_chars(X, t, d)
            spans, cov = (None, 0.0)
            if chars:
                spans, cov = _align(F, X, toks, plain, t, d, chars)
            if spans is None or cov < 0.5:
                said = "".join(c[0] for c in chars) or "（这一拍没有口播）"
                raise SystemExit(f"{F}: `text`「{plain}」在这一拍的口播里对不上（只对上 {cov * 100:.0f}%）。这一拍说的是：{said}\n"
                                 f"把 text 改成这一拍真正说的话，或者删掉 text（默认就用这一拍的口播）。")
        else:
            spans = _estimate_times(toks, t, d)
            est = True
    elif has_words:
        chars = _beat_chars(X, t, d)
        voiced = [c for c in chars if c[0].strip() and c[0] not in VS.PUN]
        if not voiced:
            if p.get("line") and not require:
                pass
            raise SystemExit(f"{F} 在 {t:.2f}s：这一拍没有口播（{t:.2f}–{t + d:.2f}s 里一个字都没说），没法逐字跟读；"
                             f"把这个效果放到有人声的一拍，或者写 `text`")
        while chars and (not chars[0][0].strip() or chars[0][0] in VS.PUN):
            chars = chars[1:]
        disp, dtimes = spoken_to_display(chars, fix)
        toks, plain = tokenize(disp)
        spans = []
        for tk in toks:
            ss = [dtimes[q] for q in range(tk["lo"], min(tk["hi"], len(dtimes))) if disp[q] not in PUNCT and disp[q].strip()]
            if not ss:
                ss = [dtimes[min(tk["lo"], len(dtimes) - 1)]]
            spans.append((min(x[0] for x in ss), max(x[1] for x in ss)))
            gl = dtimes[tk["lo"]:tk["hi"]]
            if len(gl) == len(tk["txt"]):
                tk["gl"] = gl
        source = "voice"
    elif p.get("line"):
        toks, plain = tokenize(FT.plain(FT.as_text(p["line"], " ")))
        spans = _estimate_times(toks, t, d)
        est = True
        source = "line"
    else:
        raise SystemExit(f"{F} 在 {t:.2f}s：缺 `text`（要逐字跟读的那句话），这部片子也没有口播 / 逐字时间。写上 `text`，或者给片子加 meta.voice")
    if not toks:
        raise SystemExit(f"{F}: 这一拍没有可显示的字")
    for k in range(len(toks)):
        toks[k]["s"] = round(float(spans[k][0]), 3)
        toks[k]["e"] = round(max(float(spans[k][1]), float(spans[k][0]) + 0.06), 3)
    # keep the order strictly increasing (two tokens of one spoken glyph share its time: split it)
    for k in range(1, len(toks)):
        if toks[k]["s"] <= toks[k - 1]["s"] + 0.005:
            nxt = toks[k - 1]["e"]
            toks[k]["s"] = round(max(toks[k - 1]["s"] + FRAME, min(nxt, toks[k]["e"] - 0.03)), 3)
            if toks[k]["e"] < toks[k]["s"] + 0.06:
                toks[k]["e"] = round(toks[k]["s"] + 0.06, 3)
    _emphasis(F, toks, plain, p)
    return {"toks": toks, "plain": plain, "source": source, "est": est}


def _emphasis(F, toks, plain, p):
    raw = p.get("emphasis")
    if raw is None:
        raw = p.get("em")
    for tk in toks:
        core = re.sub(r"[^\w%.]", "", tk["plain"])
        tk["func"] = tk["kind"] == "cjk" and (tk["plain"] in FUNC_WORDS or (len(tk["plain"]) == 1 and tk["plain"] in FUNC))
        tk["em"] = False
        tk["core"] = core
    if raw is not None and raw != "" and raw != []:
        lst = raw if isinstance(raw, (list, tuple)) else [x for x in re.split(r"[|,，、]", str(raw)) if x.strip()]
        for w in lst:
            w = str(w).strip().replace("*", "")
            if not w:
                continue
            pos = plain.find(w)
            if pos < 0:
                # a spoken-number emphasis ("三千二百五十七亿") on a digit display ("3257亿")
                cv = _cn_value(w)
                hit = False
                if cv:
                    for tk in toks:
                        v = _display_num_value(tk["plain"]) if tk["kind"] == "num" else None
                        if v and abs(v - cv[0]) <= 0.012 * abs(v):
                            tk["em"] = True
                            hit = True
                if not hit:
                    raise SystemExit(f"{F}: `emphasis` 里的「{w}」不在这句话里：{plain}")
                continue
            for tk in toks:
                if tk["lo"] < pos + len(w) and tk["hi"] > pos:
                    tk["em"] = True
    else:
        nums = [tk for tk in toks if tk["kind"] == "num"]
        for tk in nums:
            tk["em"] = True
        cand = [tk for tk in toks if tk["kind"] in ("cjk", "lat") and not tk["func"] and len(tk["plain"]) >= 2]
        want = max(1, int(round(len(toks) / 5.0))) - (1 if nums else 0)
        if not nums:
            want = max(1, want)
        cand.sort(key=lambda tk: (-len(tk["plain"]), tk["lo"]))
        for tk in cand[:max(0, want)]:
            tk["em"] = True
    for tk in toks:
        if tk["em"]:
            tk["wt"] = 2.6 if tk["kind"] == "num" else 2.4
        elif tk["func"]:
            tk["wt"] = 0.75
        elif tk["kind"] == "cjk" and len(tk["plain"]) == 1:
            tk["wt"] = 0.85
        else:
            tk["wt"] = 1.0


# ------------------------------------------------------------------------------------------------ measuring
FACES = {}                                           # the display and number fonts of the style in use (set by speech)


def em_w(txt, kind):
    """advance of a token in em: Latin words and numbers as the style's own fonts set them, else an estimate (numbers in the
    tabular numeral face run a little wider)."""
    if txt.isascii() and FACES:
        real = fonts.advance(FACES["num"] if kind == "num" else FACES["display"], txt)
        if real is not None:
            return real - (0.02 * len(txt) if kind == "num" else 0.0)        # .num has letter-spacing -.02em
    w = FT.width(txt)
    if kind == "num":
        w *= 1.04
    if kind == "lat":
        w *= 1.06
    return w


def phrases(toks, gap=0.18):
    """split the timed tokens at pauses (gap between a token's end and the next start ≥ `gap` s) and at sentence
    punctuation → [[token index, …]]."""
    out = [[0]]
    for k in range(1, len(toks)):
        pause = toks[k]["s"] - toks[k - 1]["e"]
        last = toks[k - 1]["txt"][-1:]
        if pause >= gap or last in VS.STOP or last in VS.SOFT or toks[k]["br"]:
            out.append([k])
        else:
            out[-1].append(k)
    # never a phrase of one function glyph: merge it into its neighbour
    merged = []
    for ph in out:
        if merged and len(ph) == 1 and toks[ph[0]]["func"]:
            merged[-1] += ph
        else:
            merged.append(ph)
    return merged


# ------------------------------------------------------------------------------------------------ shared plumbing
def _colors(X, p):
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
    return pal, mark, K._on(mark), mark_card


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def geo(X, p):
    """the composition box per aspect. 9:16: readable text y 300–1350 (x ≤ 960 below y 960); 16:9: y ≤ 900."""
    W, H = X.W, X.H
    if X.portrait:
        y1 = 1350
        if p.get("line"):
            y1 = 1290
        return {"P": True, "W": W, "H": H, "x0": 60, "x1": 960, "y0": 300, "y1": y1}
    y1 = 900
    if p.get("line"):
        from h9.aefx import _cap_clear
        y1 = min(900, H - _cap_clear(X, p) - 16)
    return {"P": False, "W": W, "H": H, "x0": 120, "x1": W - 120, "y0": 150, "y1": y1}


def viewport(G, inner):
    """9:16: the travelling camera's layer is clipped to the readable block (x 60–960, y 300–1350) with soft edges that
    lie just outside it: a zoomed word never slides under the platform's buttons or across the topic row (it ends at
    y 262), and a line as wide as the block keeps its first and last letter. 16:9: the words may run off the other
    three sides, only the topic row at the top (y 40–82) stays clear of them."""
    if G["P"]:
        left, top, w, h = 12, 266, 976, 1118
        sides = "linear-gradient(90deg, transparent 0, #000 44px, #000 calc(100% - 28px), transparent 100%)"
        ends = "linear-gradient(180deg, transparent 0, #000 32px, #000 calc(100% - 32px), transparent 100%)"
        mask = f"{sides}, {ends}"
        both = "; -webkit-mask-composite:source-in; mask-composite:intersect"
    else:
        left, top, w, h = 0, 90, G["W"], G["H"] - 90
        mask = "linear-gradient(180deg, transparent 0, #000 44px)"
        both = ""
    return (f'<div class="f5-vp" style="position:absolute; left:{left}px; top:{top}px; width:{w}px; height:{h}px; overflow:hidden; '
            f'-webkit-mask-image:{mask}; mask-image:{mask}{both}">'
            f'<div style="position:absolute; left:-{left}px; top:-{top}px; width:{G["W"]}px; height:{G["H"]}px">{inner}</div></div>')


def register(X, F, toks, t, kind="land", key="s"):
    """every word's landing is a word-anchored moment: the voice-sync gate checks it, a speed-up never moves it,
    and the landing-error report lists it."""
    marks = getattr(X, "cue_marks", None)
    log = getattr(X, "cue_log", None)
    beat = getattr(X, "cue_beat", None)
    rows = X.__dict__.setdefault("_f5_sync", [])
    for tk in toks:
        if tk.get("unsaid"):
            continue
        L = tk.get("land", tk[key])
        if marks is not None:
            marks.append(float(L))
        if log is not None and beat is not None:
            log.append({"beat": beat, "cue": "@" + tk["plain"], "t": float(L), "kind": "key"})
        rows.append({"fx": F, "beat": beat, "word": tk["plain"], "spoken": tk["s"], "land": round(float(L), 4),
                     "frame": int(round(float(L) * FPS)), "err_ms": round((round(float(L) * FPS) / FPS - tk["s"]) * 1000, 1)})
    try:
        (X.out / "fx5_voicetype_sync.json").write_text(json.dumps(rows, ensure_ascii=False, indent=0), encoding="utf-8")
    except Exception:
        pass


RUNTIME = r"""
window.F5 = window.F5 || (function(){
  const F = {};
  F.cl = (v, a, b) => v < a ? a : (v > b ? b : v);
  F.lerp = (a, b, u) => a + (b - a) * u;
  F.smooth = (u) => { u = F.cl(u, 0, 1); return u * u * (3 - 2 * u); };
  F.io = (u) => { u = F.cl(u, 0, 1); return u < .5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2; };
  F.out = (u) => { u = F.cl(u, 0, 1); return 1 - Math.pow(1 - u, 3); };
  F.out5 = (u) => { u = F.cl(u, 0, 1); return 1 - Math.pow(1 - u, 5); };
  F.back = (u, s) => { u = F.cl(u, 0, 1); s = s || 1.7; const c3 = s + 1; return 1 + c3 * Math.pow(u - 1, 3) + s * Math.pow(u - 1, 2); };
  F.spring = (u) => { u = Math.max(0, u); return 1 - Math.exp(-6 * u) * Math.cos(11 * u); };
  /* chained camera: keys [[time, v0, v1, ...]]; each key starts easing `lead` s before its time and takes `dur` s;
     later keys blend from wherever the earlier ones had got to (interrupted moves stay smooth) */
  F.cam = (keys, T, lead, dur) => {
    let st = keys[0].slice(1);
    for (let k = 1; k < keys.length; k++) {
      const a = keys[k][0] - lead;
      if (T <= a) break;
      const u = F.io((T - a) / Math.max(dur, 1e-3));
      const nx = [];
      for (let j = 0; j < st.length; j++) nx.push(F.lerp(st[j], keys[k][j + 1], u));
      st = nx;
    }
    return st;
  };
  /* the current token index at T (last one whose land time has passed), -1 before the first */
  F.cur = (L, T) => { let c = -1; for (let i = 0; i < L.length; i++) { if (L[i] <= T + 1e-4) c = i; else break; } return c; };
  F.drive = (t, d, fn) => {
    const TL = (typeof __m !== "undefined") ? __m : tl;
    const o = {v: 0};
    fn(t);
    TL.fromTo(o, {v: 0}, {v: 1, duration: d, ease: "none", immediateRender: false, onUpdate: () => fn(t + o.v * d)}, t);
  };
  /* a token in its slot of estimated width w: shrink it when the real face runs wider than the estimate, centre it,
     then scale by sc around its centre (transform-origin must be 0 60%) */
  F.fitT = (el, w, sc, tyEm) => {
    const aw = el.offsetWidth || w;
    const f = aw > w ? w / aw : 1;
    const S = f * sc;
    const dx = (w - aw * S) / 2;
    return `translate(${dx.toFixed(2)}px, ${(tyEm || 0).toFixed(3)}em) scale(${S.toFixed(4)})`;
  };
  F.hash = (i, s) => { let x = Math.sin((i + 1) * 12.9898 + (s || 0) * 78.233) * 43758.5453; return x - Math.floor(x); };
  return F;
})();
"""


def runtime(X):
    if not X.__dict__.get("_f5_rt_" + str(id(X.tws))):
        X.__dict__["_f5_rt_" + str(id(X.tws))] = True
        X.tw(RUNTIME.strip())


def drive(X, t, d, body_js, data):
    """one driver per beat: `body_js` is the body of draw(T) with `D` (the data) and `R` (the root) in scope."""
    runtime(X)
    X.tw("(()=>{ const D = " + A.js(data) + "; " + body_js + " })();")


def sfx(X, at, role, vol):
    X.sfx(at, role, vol, at="hit")


# ================================================================================================ 1. word_ride
CSS_WR = r"""
.f5-root { position:absolute; inset:0; overflow:hidden; }
.f5-root .abs { position:absolute; left:0; top:0; }
.f5-root .tk { position:absolute; left:0; top:0; white-space:nowrap; line-height:1; transform-origin:0 60%; will-change:transform, opacity; }
.f5-root .tk.num { font-family:var(--f-num, var(--f-display)); font-variant-numeric:tabular-nums; letter-spacing:-.02em; }
.f5-root .wr-cam { position:absolute; left:0; top:0; transform-origin:0 0; }
.f5-root .wr-tk { font-family:var(--f-display); font-weight:900; color:var(--fg); opacity:0; }
.f5-root .wr-tk.fn { color:var(--muted); font-weight:800; }
.f5-root .wr-tk.em { color:var(--mark); }
.f5-root .wr-bar { position:absolute; left:0; top:0; height:10px; background:var(--mark); transform-origin:0 50%; transform:scaleX(0); }
.f5-root .wr-rule { position:absolute; left:0; top:0; height:2px; background:color-mix(in srgb, var(--fg) 22%, transparent); transform-origin:0 50%; transform:scaleX(0); }
.f5-root .wr-slab { position:absolute; left:0; width:100%; background:var(--mark); }
.f5-root .wr-ghost { position:absolute; white-space:nowrap; font-family:var(--f-display); font-weight:900; line-height:1; color:color-mix(in srgb, var(--on-mark) 8%, transparent);
  -webkit-text-stroke:3px color-mix(in srgb, var(--on-mark) 55%, transparent); }
.f5-root .wr-dot { position:absolute; width:18px; height:18px; border-radius:50%; background:var(--mark); left:0; top:0; }
"""


GAP_EM = 0.16
ROW_LO, ROW_HI = 0.9, 1.24          # how far one row may be scaled to reach the full width (keeps the weights honest)


def _row_cost(items, i, j, Wb, k, max_px, last):
    nat = 0.0
    wsum = 0.0
    big = 0.0
    for q in range(i, j):
        nat += items[q][0] * items[q][1] * k
        wsum += items[q][1]
        big = max(big, items[q][1] * k)
    nat += GAP_EM * k * wsum / (j - i) * (j - i - 1)
    s = Wb / max(nat, 1e-6)
    if s < ROW_LO and j - i > 1:
        return None
    c = math.log(s) ** 2
    if s > ROW_HI:
        c += 2.0 * math.log(s / ROW_HI) ** 2 + (0.0 if last else 0.4)
    if s < ROW_LO:
        c += 50.0
    if big * min(s, ROW_HI) > max_px:
        c += 1.0
    if j - i == 1 and items[i][1] < 1.0 and len(items) > 1:
        c += 2.0
    if len(items[i]) > 3 and items[i][3] and i > 0:
        c += 3.0                                          # a particle (了 的 吗 …) never opens a row
    return c


def _rows_at(items, Wb, k, max_px, R=None, max_row=12):
    """DP line breaking at one global size k (px per em-weight): rows as close to the full width as possible
    (each may be nudged ROW_LO…ROW_HI to reach it, the rest is spacing). R = an exact row count, else free.
    → [(i, j, s)] with s the row's own scale, or None."""
    n = len(items)
    INF = float("inf")
    layers = [R] if R else [None]
    if R:
        cost = [[INF] * (n + 1) for _ in range(R + 1)]
        prv = [[-1] * (n + 1) for _ in range(R + 1)]
        cost[0][0] = 0.0
        for r in range(1, R + 1):
            for j in range(1, n + 1):
                for i in range(j - 1, max(-1, j - 1 - max_row), -1):
                    if any(items[q][2] for q in range(i + 1, j)):
                        break
                    if cost[r - 1][i] == INF:
                        continue
                    c = _row_cost(items, i, j, Wb, k, max_px, j == n)
                    if c is None:
                        break
                    if cost[r - 1][i] + c < cost[r][j]:
                        cost[r][j] = cost[r - 1][i] + c
                        prv[r][j] = i
        if cost[R][n] == INF:
            return None
        starts = []
        j = n
        for r in range(R, 0, -1):
            i = prv[r][j]
            starts.append(i)
            j = i
        starts.reverse()
    else:
        best = [INF] * (n + 1)
        prv1 = [0] * (n + 1)
        best[0] = 0.0
        for j in range(1, n + 1):
            for i in range(j - 1, max(-1, j - 1 - max_row), -1):
                if any(items[q][2] for q in range(i + 1, j)):
                    break
                c = _row_cost(items, i, j, Wb, k, max_px, j == n)
                if c is None:
                    break
                if best[i] + c < best[j]:
                    best[j] = best[i] + c
                    prv1[j] = i
        if best[n] == INF:
            return None
        starts = []
        j = n
        while j > 0:
            i = prv1[j]
            starts.append(i)
            j = i
        starts.reverse()
    out = []
    bounds = starts + [n]
    for z in range(len(starts)):
        i, j = bounds[z], bounds[z + 1]
        nat = sum(items[q][0] * items[q][1] * k for q in range(i, j))
        wsum = sum(items[q][1] for q in range(i, j))
        nat += GAP_EM * k * wsum / (j - i) * (j - i - 1)
        s = min(ROW_HI, Wb / max(nat, 1e-6))          # never wider than the block (a lone long word shrinks)
        if j - i > 1:
            s = max(ROW_LO, s)
        big = max(items[q][1] * k for q in range(i, j))
        if big * s > max_px:
            s = max_px / big
        out.append((i, j, s))
    return out


def _layout_block(toks, Wb, Hb, min_px, max_px):
    """poster block: rows of mixed sizes (one global size per weight, each row nudged ≤ ±20 % to reach the full
    width, the rest as spacing) whose total height fills Hb; the biggest size that fits wins, but no glyph below
    min_px (then the block runs taller than the frame and the camera travels). → (placed, width, height, rows)."""
    items = [(em_w(tk["txt"], tk["kind"]), tk["wt"], tk["br"], tk["txt"][:1] in PARTICLE) for tk in toks]
    # floors: an ordinary word (weight 1) ≥ 84 px when the sentence fits that way, else ≥ min_px (64); a function
    # word (0.75) never below 56 px
    k_min = max(84.0, 56.0 / 0.75) / ROW_LO
    best = None
    k = max_px / max(it[1] for it in items) * 1.3

    def height(rows):
        return sum(max(items[q][1] * k * s for q in range(i, j)) * 1.04 for (i, j, s) in rows)

    def ragged(rows):
        worst = 1.0
        for (i, j, s) in rows[:-1]:
            nat = sum(items[q][0] * items[q][1] * k * s for q in range(i, j))
            worst = min(worst, nat / Wb)
        return worst
    while k > 4:
        free = _rows_at(items, Wb, k, max_px)
        cands = [free] if free else []
        if free and len(free) < len(items):
            more = _rows_at(items, Wb, k, max_px, R=len(free) + 1)
            if more:
                cands.append(more)
        for rows in cands:
            H = height(rows)
            if H <= Hb and min(r[2] for r in rows) >= 0.76 and k >= k_min and ragged(rows) >= 0.62:
                if best is None or H > best[2] * 1.02:
                    best = (k, rows, H)
        if best and best[2] > Hb * 0.9:
            break
        k *= 0.97
    if best is None:
        # long sentence: shrink towards the 64 px floor and take the biggest size that fits
        k_lo = max(min_px, 56.0 / 0.75) / ROW_LO
        k = k_min
        while k >= k_lo:
            free = _rows_at(items, Wb, k, max_px)
            if free and height(free) <= Hb and min(r[2] for r in free) >= 0.76:
                best = (k, free, height(free))
                break
            k *= 0.97
        k_min = k_lo
    if best is None or best[0] < k_min:
        k = k_min if best is None or best[0] < k_min else best[0]
        rows = _rows_at(items, Wb, k, max_px) or [(q, q + 1, 1.0) for q in range(len(items))]
        best = (k, rows, height(rows))
    k, plan, _ = best
    placed = [None] * len(toks)
    y = 0.0
    rows = []
    for (i, j, s) in plan:
        ws = [items[q][0] * items[q][1] * k * s for q in range(i, j)]
        h = max(items[q][1] * k * s for q in range(i, j))
        nat = sum(ws)
        mean_px = k * s * sum(items[q][1] for q in range(i, j)) / (j - i)
        gap = GAP_EM * mean_px
        if j - i > 1 and nat + gap * (j - i - 1) < Wb:
            gap = min((Wb - nat) / (j - i - 1), GAP_EM * mean_px * 4.0)
        tot = nat + gap * (j - i - 1)
        x = (Wb - tot) / 2
        for z, q in enumerate(range(i, j)):
            px = items[q][1] * k * s
            placed[q] = {"x": round(x, 1), "y": round(y + (h - px) * 0.88, 1), "px": round(px, 1), "w": round(ws[z], 1)}
            x += ws[z] + gap
        rows.append((list(range(i, j)), s, h))
        y += h * 1.04
    return placed, Wb, y, rows


def _pieces(toks):
    """layout pieces of the poster: a long quantity may put its unit on the next row ("3257" | "亿元，"); the digits
    themselves never split. → [{k, txt, kind, wt}]"""
    out = []
    for k, tk in enumerate(toks):
        m = re.match(r"^([0-9][0-9,.]*%?)(.+)$", tk["txt"]) if tk["kind"] == "num" else None
        if m and len(m.group(1)) >= 3 and len(re.sub(r"[^\w]", "", m.group(2))) >= 1 and len(m.group(2)) >= 2:
            out.append({"k": k, "txt": m.group(1), "kind": "num", "wt": tk["wt"], "br": tk["br"]})
            out.append({"k": k, "txt": m.group(2), "kind": "cjk", "wt": tk["wt"] * 0.85, "br": False})
        else:
            out.append({"k": k, "txt": tk["txt"], "kind": tk["kind"], "wt": tk["wt"], "br": tk["br"]})
    return out


def word_ride(X, cid, t, d, p):
    """跟读海报 Word Ride: every word appears exactly as it is spoken, sized by its weight (emphasis 2–3× larger,
    function words small), in a justified poster block of mixed sizes that fills the frame; the camera eases so the
    current word is always the visual centre; emphasised words take the stressed colour, draw an underline and hit.
    After the last word the camera pulls back to the whole poster. 9:16: block y 300–1350 (x ≤ 960), an accent slab
    rises from the bottom edge with the spoken share, the hot word huge in outline inside it."""
    F = "word_ride"
    G = geo(X, p)
    P = G["P"]
    sp = speech(F, X, t, d, p)
    toks = sp["toks"]
    if len(toks) > 80:
        raise SystemExit(f"{F}: 这句话切出了 {len(toks)} 个词，最多 80 个——拆成两拍")
    pal, mark, on_mark, _ = _colors(X, p)
    Wb = G["x1"] - G["x0"]
    Hb = G["y1"] - G["y0"]
    min_px = 64                                         # ordinary words: ≥ 84 px when it fits, never below 64 px
    max_px = 400 if P else 440
    pcs = _pieces(toks)
    placed, bw, bh, rows = _layout_block(pcs, Wb, Hb, min_px, max_px)
    for damp in (0.8, 0.68):
        if bh <= Hb * 1.04:
            break
        # a long sentence: emphasis words give up some of their extra size before ordinary words go below the floor
        for pc in pcs:
            if pc["wt"] > 1.2:
                pc["wt"] = max(1.3, pc["wt"] * damp)
        placed, bw, bh, rows = _layout_block(pcs, Wb, Hb, min_px, max_px)
    fit_k = min(1.0, Hb / max(bh, 1.0))                 # whole poster on screen at the end (when it can be read)
    ords = [placed[q]["px"] for q, pc in enumerate(pcs) if toks[pc["k"]]["wt"] >= 1.0 and not toks[pc["k"]]["em"]] or [placed[0]["px"]]
    floor_ord = 84.0 if min(ords) >= 84 else 64.0
    if min(ords) * fit_k < floor_ord:
        fit_k = max(fit_k, floor_ord / min(ords))         # never shrink an ordinary word below the floor at the end
    html = ""
    for q, pc in enumerate(pcs):
        tk = toks[pc["k"]]
        pl = placed[q]
        cls = "tk wr-tk" + (" em" if tk["em"] else "") + (" fn" if tk["func"] and not tk["em"] else "") + (" num" if pc["kind"] == "num" else "")
        html += f'<div class="{cls} w{q}" style="left:{pl["x"]:.1f}px; top:{pl["y"]:.1f}px; font-size:{pl["px"]:.1f}px">{esc(pc["txt"])}</div>'
        if tk["em"]:
            html += (f'<i class="wr-bar b{q}" style="left:{pl["x"]:.1f}px; top:{pl["y"] + pl["px"] * 1.0:.1f}px; width:{pl["w"]:.1f}px; '
                     f'height:{max(6, pl["px"] * 0.07):.1f}px"></i>')
    ry = 0.0
    for z, (r, _s, rh) in enumerate(rows[:-1]):
        ry += rh * 1.04
        html += f'<i class="wr-rule r{z}" style="top:{ry - rh * 0.02:.1f}px; width:{bw:.1f}px"></i>'
    slab = ""
    hot = [k for k, tk in enumerate(toks) if tk["em"]] or [max(range(len(toks)), key=lambda k: len(toks[k]["plain"]))]
    if P:
        ghosts = ""
        for j, k in enumerate(hot):
            tk = toks[k]
            gpx = min(420, 840 / max(1.0, em_w(tk["plain"], tk["kind"])))     # x 60…≤ 960: clear of the right-hand buttons, entry slide included
            ghosts += f'<div class="wr-ghost g{j}" data-safe="ignore" aria-hidden="true" style="left:60px; top:60px; font-size:{gpx:.0f}px; opacity:0">{esc(tk["plain"])}</div>'
        slab = f'<div class="wr-slab" data-safe="ignore" data-layout-allow-overflow style="top:{G["H"]}px; height:760px">{ghosts}</div>'
    body = (f'<div class="f2-body f5-root wr" style="--mark:{mark}; --on-mark:{on_mark}">{slab}'
            + viewport(G, f'<div class="wr-cam" data-layout-allow-overflow>{html}</div>') + '</div>')
    X.css("fx-f5", CSS_WR)
    p.setdefault("caption", False)      # the picture is the spoken line itself
    s, _ = A.stage(X, cid, t, d, p, body)
    # camera keys: [time, cx, cy, zoom, rot] in block coords (the point that sits at the frame centre)
    fcx = (G["x0"] + G["x1"]) / 2
    fcy = (G["y0"] + G["y1"]) / 2
    zoom_run = 1.34 if P else 1.3

    def clamp_c(c, z, full, half_view):
        """keep the visible window inside the block: the poster fills the box, the current word stays in view"""
        hv = half_view / z
        if full <= 2 * hv:
            return full / 2
        return min(max(c, hv), full - hv)
    keys = [[t, bw / 2, bh / 2, fit_k * 1.08, 0.0]]
    for k, tk in enumerate(toks):
        mine = [placed[q] for q in range(len(pcs)) if pcs[q]["k"] == k]
        x0 = min(pl["x"] for pl in mine)
        x1 = max(pl["x"] + pl["w"] for pl in mine)
        y0 = min(pl["y"] for pl in mine)
        y1 = max(pl["y"] + pl["px"] for pl in mine)
        z = fit_k * zoom_run * (1.1 if tk["em"] else 1.0)
        z = min(z, (Wb * 0.9) / max(x1 - x0, 1.0), (Hb * 0.7) / max(y1 - y0, 1.0))
        z = max(z, fit_k)
        cx = clamp_c((x0 + x1) / 2, z, bw, Wb / 2)
        cy = clamp_c((y0 + y1) / 2, z, bh, Hb / 2)
        rot = (1.2 if k % 2 else -1.2) if tk["em"] else 0.0
        keys.append([tk["s"], cx, cy, z, rot])
    end_t = toks[-1]["e"] + 0.2
    pull = min(max(end_t, toks[-1]["s"] + 0.35), t + d - 0.55)                  # the whole poster stands before the cut
    keys.append([max(pull, toks[-1]["s"] + 0.05), bw / 2, bh / 2, fit_k, 0.0])
    for tk in toks:
        tk["land"] = tk["s"]
    register(X, F, toks, t)
    row_end = []
    for r, _s, _h in rows[:-1]:
        row_end.append(toks[pcs[r[-1]]["k"]]["s"])
    data = {"s": s, "t": t, "d": d, "L": [toks[pc["k"]]["s"] for pc in pcs], "em": [1 if toks[pc["k"]]["em"] else 0 for pc in pcs],
            "TL": [tk["s"] for tk in toks], "keys": keys, "fx": fcx, "fy": fcy, "H": G["H"], "end": end_t,
            "rowEnd": row_end, "w": [pl["w"] for pl in placed], "hot": hot, "pk": [pc["k"] for pc in pcs]}
    js = r"""
const R = document.querySelector(D.s + " .wr"); if (!R) return;
const cam = R.querySelector(".wr-cam");
const W = [...R.querySelectorAll(".wr-tk")], B = {}, RU = [...R.querySelectorAll(".wr-rule")];
R.querySelectorAll(".wr-bar").forEach(b => { B[+b.className.match(/b(\d+)/)[1]] = b; });
const slab = R.querySelector(".wr-slab"), GH = slab ? [...slab.querySelectorAll(".wr-ghost")] : [];
const n = W.length, nt = D.TL.length;
const prog = [[D.t, 0]]; for (let i = 0; i < nt; i++) prog.push([D.TL[i], (i + 1) / nt]);
F5.drive(D.t, D.d, (T) => {
  let [cx, cy, z, rot] = F5.cam(D.keys, T, 0.2, 0.46);
  z *= 1 + 0.02 * F5.smooth(Math.max(0, T - D.end - 0.4) / 3);       /* after the pull-back a slow push keeps it alive */
  let jx = 0, jy = 0;                                                  /* a jolt on each emphasised landing */
  for (const k of D.hot) { const u = T - D.TL[k]; if (u >= 0 && u < 0.3) { const a = 1 - u / 0.3; jx += Math.sin(u * 70) * 7 * a; jy += Math.cos(u * 55) * 5 * a; } }
  cam.style.transformOrigin = `${cx.toFixed(1)}px ${cy.toFixed(1)}px`;
  cam.style.transform = `translate(${(D.fx - cx + jx).toFixed(2)}px, ${(D.fy - cy + jy).toFixed(2)}px) rotate(${rot.toFixed(3)}deg) scale(${z.toFixed(4)})`;
  const cur = F5.cur(D.TL, T);
  for (let i = 0; i < n; i++) {
    const u = (T - D.L[i]) / 0.066;          /* -1 → 0: the 2 frames before the word; 0 = its spoken frame */
    const el = W[i];
    if (u < -1) { el.style.opacity = 0; continue; }
    let sc = 1, ty = 0, bl = 0, op = 1;
    if (u < 0) {
      const v = 1 + u;
      op = v; sc = 1.45 - 0.45 * v; ty = (1 - v) * 0.25; bl = (1 - v) * 10;
    } else {
      const a = T - D.L[i];
      const bump = a < 0.32 ? Math.sin(Math.min(1, a / 0.32) * Math.PI) * (D.em[i] ? 0.09 : 0.04) : 0;
      sc = 1 + bump + (D.pk[i] === cur && T < D.end ? 0.03 : 0);
    }
    el.style.opacity = op.toFixed(3);
    el.style.filter = bl > 0.05 ? `blur(${bl.toFixed(2)}px)` : "none";
    el.style.transform = F5.fitT(el, D.w[i], sc, ty);
    const bar = B[i];
    if (bar) { const bu = F5.out((T - D.L[i]) / 0.28); bar.style.transform = `scaleX(${bu.toFixed(4)})`; }
  }
  for (let r = 0; r < RU.length; r++) { const u = F5.out((T - D.rowEnd[r] - 0.1) / 0.5); RU[r].style.transform = `scaleX(${u.toFixed(4)})`; }
  if (slab) {
    const lift = F5.cam(prog, T, 0.1, 0.35)[0];
    const top = D.H - 150 - 330 * lift - 24 * F5.smooth((T - D.end) / 2.5);
    slab.style.top = top.toFixed(1) + "px";
    let hk = -1; for (let j = 0; j < D.hot.length; j++) if (D.TL[D.hot[j]] <= T + 1e-4) hk = j;
    for (let j = 0; j < GH.length; j++) {
      const on = j === hk, a = on ? T - D.TL[D.hot[j]] : 0, u = F5.out(a / 0.4);
      GH[j].style.opacity = on ? (0.9 * u).toFixed(3) : 0;
      GH[j].style.transform = `translateX(${(on ? (1 - u) * 40 - a * 16 : 0).toFixed(1)}px)`;
    }
  }
});
"""
    drive(X, t, d, js, data)
    for tk in toks:
        if tk["em"]:
            sfx(X, tk["s"], "hit", 0.45 if tk["kind"] == "num" else 0.38)


# ================================================================================================ shared: lines, voice level
def _gap_em(a, b):
    """space between two inline tokens: none between CJK glyphs or after punctuation, a thin one around Latin words
    and numbers."""
    if a["kind"] == "cjk" and b["kind"] == "cjk":
        return 0.0
    if a["txt"][-1:] in CLOSE or b["txt"][:1] in OPEN:
        return 0.0
    return 0.26


def inline_lines(toks, width, px, idx=None, scale=None):
    """balanced line breaking of tokens set inline at `px` inside `width` (tokens never split; punctuation is part
    of its token, so no line starts with it; a particle never opens a line). → (lines [[k…]], x per token, line widths)
    or None when one token alone is wider than the line."""
    idx = list(range(len(toks))) if idx is None else idx
    n = len(idx)
    sc = scale or {}
    ws = [em_w(toks[k]["txt"], toks[k]["kind"]) * px * sc.get(k, 1.0) for k in idx]
    if max(ws) > width * 1.0001:
        return None
    gaps = [0.0]
    for q in range(1, n):                                         # beside a bigger word the space is bigger, too
        a, b = idx[q - 1], idx[q]
        gaps.append(_gap_em(toks[a], toks[b]) * px * max(1.0, (sc.get(a, 1.0) + sc.get(b, 1.0)) / 2))
    INF = float("inf")
    best = [INF] * (n + 1)
    prv = [0] * (n + 1)
    best[0] = 0.0
    for j in range(1, n + 1):
        w = 0.0
        for i in range(j - 1, -1, -1):
            w += ws[i] + (gaps[i + 1] if i + 1 < j else 0.0)
            if toks[idx[i]]["br"] and i != j - 1:
                pass
            if w > width:
                break
            if any(toks[idx[q]]["br"] for q in range(i + 1, j)):
                break
            slack = (width - w) / width
            c = slack * slack * (0.5 if j == n else 1.0)
            if i > 0 and toks[idx[i]]["txt"][:1] in PARTICLE:
                c += 2.0
            if j - i == 1 and n > 2 and j == n:
                c += 0.5                                      # a lone last word
            if best[i] + c < best[j]:
                best[j] = best[i] + c
                prv[j] = i
    if best[n] == INF:
        return None
    starts = []
    j = n
    while j > 0:
        starts.append(prv[j])
        j = prv[j]
    starts.reverse()
    bounds = starts + [n]
    lines = []
    xs = {}
    lw = []
    for z in range(len(starts)):
        x = 0.0
        row = []
        for q in range(bounds[z], bounds[z + 1]):
            if q > bounds[z]:
                x += gaps[q]
            xs[idx[q]] = x
            x += ws[q]
            row.append(idx[q])
        lines.append(row)
        lw.append(x)
    return lines, xs, lw


def fit_lines(toks, width, max_px, min_px, max_lines):
    """the biggest px (max → min) whose balanced breaking needs ≤ max_lines lines; past min_px: min_px, any count."""
    px = max_px
    while px >= min_px:
        r = inline_lines(toks, width, px)
        if r and len(r[0]) <= max_lines:
            return px, r
        px *= 0.96
    px = min_px
    r = inline_lines(toks, width, px)
    while r is None and px > 12:
        px *= 0.9
        r = inline_lines(toks, width, px)
    return px, r


def voice_levels(X, t0, t1, step=0.05):
    """the voice's loudness 0–1 every `step` s over [t0, t1] of the film (decoded from meta.voice and shifted by
    meta.lead); without a voice file (or with inserted gaps) a level made from the word times. Cached per build."""
    cache = X.__dict__.setdefault("_f5_env", {})
    meta = X.v.get("meta") or {}
    key = "env"
    if key not in cache:
        env = None
        voice = meta.get("voice")
        if voice and not meta.get("gaps"):
            try:
                path = pathlib.Path(voice)
                if not path.is_absolute():
                    path = X.src / voice
                lv, hop = VS.envelope(path, sr=8000, hop=0.02)
                env = (lv, hop, float(meta.get("lead") or 0))
            except Exception:
                env = None
        cache[key] = env
    env = cache[key]
    out = []
    n = int(round((t1 - t0) / step)) + 1
    words = [w for w in (getattr(X, "_words", None) or []) if str(w.get("w", "")).strip() and str(w.get("w"))[:1] not in VS.PUN]
    for q in range(n):
        tt = t0 + q * step
        v = 0.0
        if env:
            lv, hop, lead = env
            i = int((tt - lead) / hop)
            if 0 <= i < len(lv):
                db = max(lv[max(0, i - 1):i + 2])
                v = min(1.0, max(0.0, (db + 50.0) / 38.0))
        else:
            for w in words:
                if w["s"] - 0.02 <= tt <= w["e"] + 0.02:
                    v = 0.55 + 0.4 * abs(math.sin(w["s"] * 7.1 + tt * 23.0))
                    break
        out.append(round(v, 3))
    return out


def word_level(X, levels, t0, step, s, e):
    a = int(max(0, (s - t0) / step))
    b = int(max(a + 1, (e - t0) / step + 1))
    seg = levels[a:b] or [0.5]
    return sum(seg) / len(seg)


def glyph_keys(X, tk, sp_source):
    """the wipe keyframes inside a token: [[time, fraction of the token's width]]. Per-glyph spoken times when the
    words file has them (each glyph's own start), else linear over the token's spoken duration."""
    s, e = tk["s"], tk["e"]
    txt = tk["txt"]
    total = max(em_w(txt, tk["kind"]), 1e-6)
    gl = tk.get("gl")
    if gl and len(gl) == len(txt):
        keys = []
        acc = 0.0
        last_t = s
        for q, ch in enumerate(txt):
            a, b = gl[q]
            a = max(a, last_t)
            b = max(b, a + 0.01)
            if ch in PUNCT or not ch.strip():
                acc += FT.gw(ch)
                continue
            keys.append([round(a, 3), round(acc / total, 4)])
            acc += FT.gw(ch) * (1.04 if ch.isdigit() else 1.0)
            keys.append([round(b, 3), round(min(1.0, acc / total), 4)])
            last_t = b
        if keys:
            keys[0][0] = s
            if keys[-1][1] < 1.0:
                keys.append([round(keys[-1][0] + 0.03, 3), 1.0])
            return keys
    return [[s, 0.0], [max(e, s + 0.08), 1.0]]


def wave_html(cls, n, vertical=False):
    return "".join(f'<i class="{cls}" data-safe="ignore"></i>' for _ in range(n))


# ================================================================================================ 2. karaoke_fill
CSS_KF = r"""
.f5-root .kf-win { position:absolute; overflow:visible; }
.f5-root .kf-cam { position:absolute; left:0; top:0; }
.f5-root .kf-row { position:absolute; left:0; text-align:center; white-space:nowrap; }
.f5-root .kf-w { position:relative; display:inline-block; white-space:nowrap; line-height:1; vertical-align:middle; font-family:var(--f-display); font-weight:900; transform-origin:50% 80%; }
.f5-root .kf-w.num { font-family:var(--f-num, var(--f-display)); font-variant-numeric:tabular-nums; letter-spacing:-.02em; }
.f5-root .kf-o { color:color-mix(in srgb, var(--fg) 7%, transparent); -webkit-text-stroke:var(--kf-stroke) color-mix(in srgb, var(--fg) 46%, transparent); display:block; }
.f5-root .kf-f { position:absolute; left:0; top:0; color:var(--fg); display:block;
  -webkit-mask-image:linear-gradient(90deg, #000 0, #000 var(--p0), transparent var(--p1)); mask-image:linear-gradient(90deg, #000 0, #000 var(--p0), transparent var(--p1)); }
.f5-root .kf-w.em .kf-f { color:var(--mark); text-shadow:0 0 .32em color-mix(in srgb, var(--mark) 45%, transparent); }
.f5-root .kf-edge { position:absolute; top:-6%; height:112%; width:4px; border-radius:2px; background:var(--mark); opacity:0; box-shadow:0 0 18px var(--mark); }
.f5-root .kf-glow { position:absolute; left:0; top:0; width:520px; height:520px; margin:-260px 0 0 -260px; border-radius:50%;
  background:radial-gradient(circle, color-mix(in srgb, var(--mark) 26%, transparent) 0, transparent 66%); pointer-events:none; }
.f5-root .wv { position:absolute; left:0; top:0; }
.f5-root .wv i { position:absolute; display:block; border-radius:6px; background:color-mix(in srgb, var(--fg) 26%, transparent); }
.f5-root .wv i.on { background:var(--mark); }
.f5-root .wv-head { position:absolute; background:var(--fg); opacity:.55; }
"""


def _wave_block(G, P, kind):
    """markup + geometry of the voice waveform strip. kind = 'bottom' (9:16 under the text, bleeding off the edge),
    'base' (16:9 a thin strip under the text), 'left' (16:9 a vertical strip at the left edge)."""
    if kind == "bottom":
        n = 46
        return {"n": n, "x0": 0, "y": 1680, "w": G["W"], "h": 540, "bar": 14, "vertical": 0, "head": [540, 1410, 4, 540]}
    if kind == "left":
        n = 40
        return {"n": n, "x0": 0, "y": 540, "w": 250, "h": G["H"], "bar": 12, "vertical": 1, "head": [0, 538, 250, 4]}
    n = 64
    return {"n": n, "x0": G["x0"], "y": G["y1"] - 40, "w": G["x1"] - G["x0"], "h": 70, "bar": 10, "vertical": 0, "head": [G["W"] / 2, G["y1"] - 78, 3, 76]}


WAVE_JS = r"""
F5.wave = (WV, bars, head, T, lev, t0, step, span, vertical) => {
  const n = bars.length;
  for (let j = 0; j < n; j++) {
    const tt = T + (j - (n - 1) / 2) * span / n;
    const q = (tt - t0) / step; const i = Math.floor(q); const f = q - i;
    const a = lev[Math.max(0, Math.min(lev.length - 1, i))] || 0, b = lev[Math.max(0, Math.min(lev.length - 1, i + 1))] || 0;
    const v = Math.max(0.04, a + (b - a) * f);
    const el = bars[j];
    if (!vertical) {
      const x = WV.x0 + (j + 0.5) * WV.w / n - WV.bar / 2, h = Math.max(8, v * WV.h);
      el.style.left = x.toFixed(1) + "px"; el.style.width = WV.bar + "px";
      el.style.top = (WV.y - h / 2).toFixed(1) + "px"; el.style.height = h.toFixed(1) + "px";
    } else {
      const y = (j + 0.5) * WV.h / n - WV.bar / 2, w = Math.max(8, v * WV.w);
      el.style.top = y.toFixed(1) + "px"; el.style.height = WV.bar + "px";
      el.style.left = "0px"; el.style.width = w.toFixed(1) + "px";
    }
    el.className = (tt <= T) ? "on" : "";
  }
};
"""


def wave_setup(X, G, P, kind, t, d):
    WV = _wave_block(G, P, kind)
    step = 0.05
    span = 3.0
    t0 = t - span
    lev = voice_levels(X, t0, t + d + span, step)
    WV.update({"t0": t0, "step": step, "span": span, "lev": lev})
    hd = WV["head"]
    html = (f'<div class="wv" data-safe="ignore" data-layout-allow-overflow aria-hidden="true">{wave_html("", WV["n"])}'
            f'<i class="wv-head" style="left:{hd[0]:.0f}px; top:{hd[1]:.0f}px; width:{hd[2]:.0f}px; height:{hd[3]:.0f}px"></i></div>')
    return WV, html


def karaoke_fill(X, cid, t, d, p):
    """卡拉 OK 填色 Karaoke Fill: the whole sentence set large in outline; the fill sweeps through each word across
    exactly its spoken duration (glyph by glyph where the words file has per-glyph times — a continuous wipe with a
    soft lit edge, not word jumps); the word being spoken lifts a little and a glow follows it; 2–3 lines visible,
    the block scrolls a line at a time. 16:9: up to 3 lines centred in y 150–900 with a thin live voice strip under
    them. 9:16: 3 lines in y 300–1350 (x ≤ 960), the live voice waveform fills the bottom and bleeds off the edge."""
    F = "karaoke_fill"
    G = geo(X, p)
    P = G["P"]
    sp = speech(F, X, t, d, p)
    toks = sp["toks"]
    if len(toks) > 90:
        raise SystemExit(f"{F}: 这句话切出了 {len(toks)} 个词，最多 90 个——拆成两拍")
    pal, mark, on_mark, _ = _colors(X, p)
    width = G["x1"] - G["x0"]
    vis = 3
    if P:
        max_px, min_px, lh = 160, 110, 1.36
    else:
        max_px, min_px, lh = 160, 110, 1.32
    box_h = G["y1"] - G["y0"] - (0 if P else 110)
    max_px = min(max_px, box_h / (vis * lh))
    px, lay = fit_lines(toks, width, max_px, min_px, vis)
    if lay is None:
        raise SystemExit(f"{F}: 有一个词太长，一行放不下：{max(toks, key=lambda x: len(x['txt']))['txt']}")
    lines, xs, lw = lay
    nl = len(lines)
    line_h = px * lh
    shown = min(vis, nl)
    block_h = shown * line_h
    top = G["y0"] + (box_h - block_h) / 2
    if P:
        top = min(G["y1"] - block_h - 20, max(G["y0"] + 120, 900 - block_h / 2))
    stroke = max(1.5, px * 0.022)
    html = ""
    line_of = {}
    for li, row in enumerate(lines):
        spans = ""
        for z, k in enumerate(row):
            line_of[k] = li
            tk = toks[k]
            cls = "kf-w" + (" em" if tk["em"] else "") + (" num" if tk["kind"] == "num" else "")
            tx = esc(tk["txt"])
            ml = _gap_em(toks[row[z - 1]], tk) if z else 0.0
            spans += (f'<span class="{cls} w{k}" style="margin-left:{ml:.2f}em">'
                      f'<span class="kf-o">{tx}</span><span class="kf-f" style="--p0:-12%; --p1:-4%">{tx}</span><i class="kf-edge"></i></span>')
        html += (f'<div class="kf-row" style="top:{li * line_h:.1f}px; width:{width}px; height:{line_h:.1f}px; line-height:{line_h:.1f}px; '
                 f'font-size:{px:.1f}px">{spans}</div>')
    wave = ""
    WV = None
    if P:
        WV, wave = wave_setup(X, G, P, "bottom", t, d)
    else:
        WV, wave = wave_setup(X, G, P, "base", t, d)
    body = (f'<div class="f2-body f5-root kf" style="--mark:{mark}; --on-mark:{on_mark}; --kf-stroke:{stroke:.1f}px">{wave}'
            f'<div class="kf-win" style="left:{G["x0"]}px; top:{top:.1f}px; width:{width}px; height:{block_h:.1f}px">'
            f'<i class="kf-glow"></i><div class="kf-cam" data-layout-allow-overflow>{html}</div></div></div>')
    X.css("fx-f5", CSS_WR)
    X.css("fx-f5-kf", CSS_KF)
    p.setdefault("caption", False)      # the picture is the spoken line itself
    s, _ = A.stage(X, cid, t, d, p, body)
    # line scroll: the line being spoken sits second from the top once there are more lines than fit
    keys = [[t, 0.0]]
    for li in range(nl):
        first = toks[lines[li][0]]["s"]
        off = 0.0
        if nl > vis:
            off = min(max(li - 1, 0), nl - vis) * line_h
        keys.append([first, off])
    for tk in toks:
        tk["land"] = tk["s"]
    register(X, F, toks, t)
    data = {"s": s, "t": t, "d": d, "L": [tk["s"] for tk in toks], "E": [tk["e"] for tk in toks],
            "K": [glyph_keys(X, tk, sp["source"]) for tk in toks], "em": [1 if tk["em"] else 0 for tk in toks],
            "keys": keys, "lh": line_h, "nl": nl, "vis": vis, "li": [line_of[k] for k in range(len(toks))],
            "cx": [0] * len(toks), "WV": WV, "end": toks[-1]["e"]}
    js = WAVE_JS + r"""
const R = document.querySelector(D.s + " .kf"); if (!R) return;
const cam = R.querySelector(".kf-cam"), glow = R.querySelector(".kf-glow");
const W = [...R.querySelectorAll(".kf-w")];
const FL = W.map(w => w.querySelector(".kf-f")), ED = W.map(w => w.querySelector(".kf-edge"));
const WV = D.WV, wv = R.querySelector(".wv"), bars = wv ? [...wv.querySelectorAll("i:not(.wv-head)")] : [];
const frac = (K, T) => { if (T <= K[0][0]) return 0; for (let q = 1; q < K.length; q++) { if (T <= K[q][0]) { const a = K[q - 1], b = K[q]; return a[1] + (b[1] - a[1]) * (T - a[0]) / Math.max(1e-3, b[0] - a[0]); } } return 1; };
F5.drive(D.t, D.d, (T) => {
  const off = F5.cam(D.keys, T, 0.18, 0.5)[0];
  const drift = Math.sin((T - D.t) * 0.9) * 3;
  cam.style.transform = `translateY(${(-off + drift).toFixed(2)}px)`;
  const cur = F5.cur(D.L, T);
  let gx = null, gy = null;
  for (let i = 0; i < W.length; i++) {
    const el = W[i];
    const f = frac(D.K[i], T);
    const w = el.offsetWidth || 1;
    const edge = 7 / 100 * Math.max(1, 260 / w);
    const p1 = f >= 1 ? 140 : f * (100 + edge * 100) ;
    FL[i].style.setProperty("--p0", (p1 - edge * 100).toFixed(2) + "%");
    FL[i].style.setProperty("--p1", p1.toFixed(2) + "%");
    const live = f > 0 && f < 1;
    ED[i].style.opacity = live ? 0.9 : 0;
    if (live) ED[i].style.left = (f * w - 2).toFixed(1) + "px";
    /* lift: rises as the word starts, settles after it ends */
    const up = F5.smooth((T - D.L[i] + 0.06) / 0.14) * (1 - F5.smooth((T - D.E[i] - 0.05) / 0.25));
    el.style.transform = `translateY(${(-0.09 * up).toFixed(4)}em) scale(${(1 + 0.045 * up + (D.em[i] ? 0.03 * up : 0)).toFixed(4)})`;
    /* distance from the window: lines scrolled away fade */
    const ly = D.li[i] * D.lh - off;
    const vis = ly < -D.lh * 0.5 ? F5.cl(1 + (ly + D.lh * 0.5) / (D.lh * 0.6), 0, 1) : (ly > (D.vis - 0.5) * D.lh ? F5.cl(1 - (ly - (D.vis - 0.5) * D.lh) / (D.lh * 0.6), 0, 1) : 1);
    el.style.opacity = vis.toFixed(3);
    if (i === cur) { const rw = el.offsetParent || el; gx = rw.offsetLeft + el.offsetLeft + f * w; gy = rw.offsetTop + el.offsetTop + el.offsetHeight / 2 - off; }
  }
  if (gx !== null) { glow.style.opacity = T < D.end + 0.4 ? 1 : 0.35; glow.style.transform = `translate(${gx.toFixed(1)}px, ${gy.toFixed(1)}px)`; }
  else glow.style.opacity = 0;
  if (wv) F5.wave(WV, bars, null, T, WV.lev, WV.t0, WV.step, WV.span, WV.vertical);
});
"""
    drive(X, t, d, js, data)
    for tk in toks:
        if tk["em"]:
            sfx(X, tk["s"], "pop", 0.3)


# ================================================================================================ 3. stack_slam
CSS_SS = r"""
.f5-root .ss-tower { position:absolute; left:0; top:0; }
.f5-root .ss-line { position:absolute; left:0; top:0; transform-origin:0 100%; white-space:nowrap; }
.f5-root .ss-row { position:absolute; left:0; white-space:nowrap; line-height:1; }
.f5-root .ss-w { position:relative; display:inline-block; white-space:nowrap; line-height:1; font-family:var(--f-display); font-weight:900;
  color:color-mix(in srgb, var(--fg) 30%, transparent); }
.f5-root .ss-w.num { font-family:var(--f-num, var(--f-display)); font-variant-numeric:tabular-nums; letter-spacing:-.02em; }
.f5-root .ss-w.on { color:var(--fg); }
.f5-root .ss-w.em.on { color:var(--mark); }
.f5-root .ss-rule { position:absolute; left:0; height:6px; background:var(--fg); transform-origin:0 50%; }
.f5-root .ss-strata { position:absolute; left:0; width:100%; }
.f5-root .ss-strata i { position:absolute; left:0; width:100%; display:block; }
.f5-root .ss-dust { position:absolute; width:10px; height:10px; border-radius:50%; background:var(--fg); opacity:0; }
"""


def stack_slam(X, cid, t, d, p):
    """叠字塔 Stack Slam: the sentence is split at the pauses measured in the word times; each phrase slams in as a
    full-width line on its first word (from 2.3× with blur, a squash on contact and a jolt through the tower),
    pushing the earlier lines up and shrinking them; inside a line each word turns from ghost to ink as it is
    spoken. The last phrase lands biggest on the cue (`at`, default: when it starts). 16:9: the newest line sits on
    a floor at y ≈ 860, older lines rise and bleed off the top. 9:16: the newest line sits on y 1330, a stack of
    strata (one per phrase, thickness ∝ its spoken length) fills the bottom and runs off the edge; lines fade out
    before they reach the top 260 px."""
    F = "stack_slam"
    G = geo(X, p)
    P = G["P"]
    sp = speech(F, X, t, d, p)
    toks = sp["toks"]
    phs = phrases(toks, gap=float(A.number(F, p, "gap", 0.18, 0.08, 1.0)))
    if len(phs) > 12:
        # too many short phrases: merge neighbours until 12
        while len(phs) > 12:
            q = min(range(len(phs) - 1), key=lambda z: len(phs[z]) + len(phs[z + 1]))
            phs[q] = phs[q] + phs.pop(q + 1)
    pal, mark, on_mark, _ = _colors(X, p)
    width = G["x1"] - G["x0"]
    max_px = 230 if P else 250
    min_px = 84
    floor = 1330 if P else min(870, G["y1"] - 20)
    lines = []          # per phrase: [{k, x, y, px}], height, width
    for z, ph in enumerate(phs):
        last = z == len(phs) - 1
        mx = max_px * (1.22 if last else 1.0) * (1.15 if P else 1.0)
        sub = [toks[k] for k in ph]
        target = (floor - G["y0"]) * (0.6 if P else 0.42) * (1.15 if last else 1.0)
        best = None
        for L in ((1, 2, 3, 4) if P else (1, 2, 3)):
            pxL, layL = fit_lines(sub, width, mx, min_px, L)
            if layL is None or len(layL[0]) > L:
                continue
            hL = len(layL[0]) * pxL * 1.06
            if hL > target and best is not None:
                continue
            if best is None or pxL > best[0] * 1.08:
                best = (pxL, layL)
        px, lay = best if best else fit_lines(sub, width, mx, min_px, 3)
        rows, xs, lw = lay
        # one row: grow it to the full width (the slam is a full-width line), within mx
        if len(rows) == 1:
            px = min(mx, px * width / max(lw[0], 1.0))
            rows, xs, lw = inline_lines([toks[k] for k in ph], width, px) or lay
        items = []
        lhh = px * 1.06
        for ri, row in enumerate(rows):
            for q in row:
                items.append({"k": ph[q], "x": xs[q], "y": ri * lhh, "px": px})
        lines.append({"items": items, "h": lhh * len(rows), "w": max(lw), "px": px})
    # timing: a phrase lands on its first word; the last one on the cue when given
    S = [toks[ph[0]]["s"] for ph in phs]
    cue = p.get("at")
    if cue is not None:
        ct = float(X.T(cue))
        if ct > S[-2 if len(S) > 1 else 0] + 0.2:
            S[-1] = max(S[-1], ct) if ct <= t + d else S[-1]
    html = ""
    for z, ln in enumerate(lines):
        inner = ""
        rows_y = sorted(set(it["y"] for it in ln["items"]))
        for ry_ in rows_y:
            row = [it for it in ln["items"] if it["y"] == ry_]
            spans = ""
            for z, it in enumerate(row):
                tk = toks[it["k"]]
                cls = "ss-w" + (" em" if tk["em"] else "") + (" num" if tk["kind"] == "num" else "")
                ml = _gap_em(toks[row[z - 1]["k"]], tk) if z else 0.0
                spans += f'<span class="{cls} w{it["k"]}" style="margin-left:{ml:.2f}em">{esc(tk["txt"])}</span>'
            inner += f'<div class="ss-row" style="top:{ry_:.1f}px; font-size:{row[0]["px"]:.1f}px">{spans}</div>'
        html += (f'<div class="ss-line l{z}" data-layout-allow-overflow style="width:{ln["w"]:.0f}px; height:{ln["h"]:.0f}px; opacity:0">{inner}'
                 f'<i class="ss-rule" style="top:{ln["h"] + 6:.0f}px; width:{ln["w"]:.0f}px"></i></div>')
    strata = ""
    if P:
        for z, ph in enumerate(phs):
            dur = toks[ph[-1]]["e"] - toks[ph[0]]["s"]
            col = "var(--mark)" if z % 2 == 0 else "color-mix(in srgb, var(--fg) 82%, var(--bg))"
            strata += f'<i class="st{z}" style="height:{max(26, dur * 70):.0f}px; background:{col}"></i>'
        strata += ('<b class="ss-base" style="position:absolute; left:0; width:100%; height:900px; display:block; '
                   'background:repeating-linear-gradient(0deg, color-mix(in srgb, var(--fg) 12%, var(--bg)) 0 18px, color-mix(in srgb, var(--fg) 6%, var(--bg)) 18px 30px)"></b>')
        strata = f'<div class="ss-strata" data-safe="ignore" data-layout-allow-overflow style="top:{floor + 40}px">{strata}</div>'
    dust = "".join(f'<i class="ss-dust"></i>' for _ in range(14))
    body = (f'<div class="f2-body f5-root ss" style="--mark:{mark}; --on-mark:{on_mark}">{strata}'
            f'<div class="ss-tower" style="left:{G["x0"]}px">{html}</div>{dust}</div>')
    X.css("fx-f5", CSS_WR)
    X.css("fx-f5-ss", CSS_SS)
    p.setdefault("caption", False)      # the picture is the spoken line itself
    s, _ = A.stage(X, cid, t, d, p, body)
    for tk in toks:
        tk["land"] = tk["s"]
    for z, ph in enumerate(phs):
        toks[ph[0]]["land"] = S[z]
    register(X, F, toks, t)
    data = {"s": s, "t": t, "d": d, "S": S, "h": [ln["h"] for ln in lines], "L": [tk["land"] for tk in toks],
            "em": [1 if tk["em"] else 0 for tk in toks], "floor": floor, "P": 1 if P else 0, "x0": G["x0"], "w": width,
            "top": 260 if P else 120, "shrink": 0.8 if P else 0.76, "gap": 26 if P else 22,
            "minsc": [min(1.0, 84.0 / ln["px"]) for ln in lines],
            "sh": [max(26, (toks[ph[-1]]["e"] - toks[ph[0]]["s"]) * 70) for ph in phs]}
    js = r"""
const R = document.querySelector(D.s + " .ss"); if (!R) return;
const LN = [...R.querySelectorAll(".ss-line")], WD = [...R.querySelectorAll(".ss-w")];
const WI = WD.map(w => +w.className.match(/w(\d+)/)[1]);
const BASE = R.querySelector(".ss-base");
const ST = [...R.querySelectorAll(".ss-strata i")], DU = [...R.querySelectorAll(".ss-dust")];
const tower = R.querySelector(".ss-tower");
const n = LN.length;
F5.drive(D.t, D.d, (T) => {
  /* how far each phrase has landed: 0 before, 1 after (springy, so the push overshoots and settles) */
  const g = D.S.map(S => T < S - 0.1 ? 0 : F5.spring((T - S + 0.1) / 0.45));
  const lin = D.S.map(S => F5.cl((T - S + 0.1) / 0.1, 0, 1));
  let y = D.floor;
  let shake = 0;
  for (let i = n - 1; i >= 0; i--) {
    const el = LN[i];
    /* age = how many later phrases have landed (continuous) */
    let age = 0; for (let j = i + 1; j < n; j++) age += g[j];
    const sc = Math.max(D.minsc[i], Math.pow(D.shrink, age));     /* older lines shrink, never below a readable size */
    const h = D.h[i] * sc;
    const land = lin[i];
    if (land <= 0) { el.style.opacity = 0; continue; }
    /* slam: from 2.3× with blur to 1, squash on contact */
    const a = T - D.S[i];
    let s2 = 1, bl = 0, sq = 1;
    if (a < 0) { const v = land; s2 = (D.P ? 1.6 : 2.3) - (D.P ? 0.6 : 1.3) * v; bl = (1 - v) * 16; }
    else if (a < 0.24) { sq = 1 - 0.1 * Math.sin(a / 0.24 * Math.PI); }
    if (a < 0) el.dataset.safe = "ignore"; else delete el.dataset.safe;      /* the blurred incoming slam is motion, not text to read */
    const yy = y - D.h[i];                     /* the line scales about its bottom-left corner, which sits on y */
    const vtop = y - h;
    const fade = D.P ? F5.cl((vtop - 200) / 140, 0, 1) : F5.cl((vtop + h * 0.6 - D.top) / 100, 0, 1);
    el.style.opacity = (land * fade).toFixed(3);
    el.style.filter = bl > 0.1 ? `blur(${bl.toFixed(1)}px)` : "none";
    el.style.transform = `translate(0px, ${yy.toFixed(1)}px) scale(${(sc * s2).toFixed(4)}, ${(sc * s2 * sq).toFixed(4)})`;
    y = y - h - D.gap * sc;
    if (a >= 0 && a < 0.35) shake += (1 - a / 0.35) * (i === n - 1 ? 16 : 10);
  }
  const tt = T - D.t;
  tower.style.transform = `translate(${(Math.sin(tt * 61) * shake * 0.5).toFixed(2)}px, ${(Math.cos(tt * 47) * shake).toFixed(2)}px) rotate(${(Math.sin(tt * 0.7) * 0.4).toFixed(3)}deg)`;
  for (let q = 0; q < WD.length; q++) {
    const k = WI[q]; const on = T >= D.L[k] - 1e-4;
    WD[q].classList.toggle("on", on);
    const a = T - D.L[k];
    WD[q].style.transform = on && a < 0.25 ? `translateY(${(-Math.sin(a / 0.25 * Math.PI) * 0.06).toFixed(3)}em)` : "none";
  }
  /* strata under the floor (9:16): one band per landed phrase, pushed down by the newer ones */
  if (ST.length) {
    let sy = 0;
    for (let i = n - 1; i >= 0; i--) {
      const v = g[i]; const el = ST[i];
      if (!el) continue;
      el.style.opacity = F5.cl(v, 0, 1).toFixed(3);
      el.style.top = sy.toFixed(1) + "px";
      sy += D.sh[i] * F5.cl(v, 0, 1.2) + 8;
    }
    if (BASE) BASE.style.top = sy.toFixed(1) + "px";      /* bedrock under the strata: the picture always reaches the bottom edge */
  }
  /* dust: a burst along the floor at each landing */
  let last = -1; for (let i = 0; i < n; i++) if (T >= D.S[i]) last = i;
  for (let q = 0; q < DU.length; q++) {
    const el = DU[q];
    if (last < 0) { el.style.opacity = 0; continue; }
    const a = T - D.S[last];
    if (a > 0.6) { el.style.opacity = 0; continue; }
    const r = F5.hash(q, last), r2 = F5.hash(q + 31, last);
    const x = D.x0 + r * D.w, dy = -F5.out(a / 0.6) * (40 + r2 * 120), dx = (r - 0.5) * 160 * F5.out(a / 0.6);
    el.style.opacity = (0.7 * (1 - a / 0.6)).toFixed(3);
    el.style.transform = `translate(${(x + dx).toFixed(1)}px, ${(D.floor + 14 + dy).toFixed(1)}px) scale(${(0.5 + r2).toFixed(2)})`;
  }
});
"""
    drive(X, t, d, js, data)
    for z in range(len(phs)):
        sfx(X, S[z], "slam" if z == len(phs) - 1 else "hit", 0.5 if z == len(phs) - 1 else 0.36)


# ================================================================================================ 4. split_flap
CSS_SF = r"""
.f5-root .sf-board { position:absolute; border-radius:18px; background:var(--sf-board);
  box-shadow:0 30px 80px rgba(0,0,0,.35), inset 0 2px 0 rgba(255,255,255,.08); }
.f5-root .sf-lab { position:absolute; font-family:var(--f-body); font-weight:800; color:color-mix(in srgb, var(--bg) 70%, var(--fg)); white-space:nowrap; line-height:1; letter-spacing:.06em; }
.f5-root .sf-c { position:absolute; perspective:600px; }
.f5-root .sf-h { position:absolute; left:0; width:100%; height:50%; overflow:hidden; background:var(--sf-cell); border-radius:7px;
  backface-visibility:hidden; }
.f5-root .sf-h.t { top:0; border-bottom-left-radius:0; border-bottom-right-radius:0; transform-origin:50% 100%; }
.f5-root .sf-h.b { top:50%; border-top-left-radius:0; border-top-right-radius:0; transform-origin:50% 0%; }
.f5-root .sf-h b { position:absolute; left:0; width:100%; height:200%; display:flex; align-items:center; justify-content:center;
  font-family:var(--f-display); font-weight:900; color:var(--sf-ink); line-height:1; white-space:nowrap; }
.f5-root .sf-h.t b { top:0; } .f5-root .sf-h.b b { top:-100%; }
.f5-root .sf-c.num .sf-h b { font-family:var(--f-num, var(--f-display)); font-variant-numeric:tabular-nums; }
.f5-root .sf-c.em .sf-h b { color:var(--sf-em); }
.f5-root .sf-sh { position:absolute; inset:0; background:#000; opacity:0; pointer-events:none; }
.f5-root .sf-hinge { position:absolute; left:0; top:50%; width:100%; height:2px; margin-top:-1px; background:rgba(0,0,0,.55); z-index:3; }
.f5-root .sf-f1 { z-index:2; } .f5-root .sf-f2 { z-index:2; }
.f5-root .sf-hinge { height:3px; margin-top:-1.5px; background:linear-gradient(180deg, rgba(0,0,0,.7), rgba(255,255,255,.12)); }
.f5-root .sf-hinge::before, .f5-root .sf-hinge::after { content:""; position:absolute; top:-3px; width:5px; height:9px; border-radius:2px; background:color-mix(in srgb, var(--sf-ink) 30%, #000); }
.f5-root .sf-hinge::before { left:-2px; } .f5-root .sf-hinge::after { right:-2px; }
.f5-root .sf-gl { position:absolute; inset:0; z-index:4; pointer-events:none; opacity:0; border-radius:7px;
  background:linear-gradient(105deg, transparent 30%, rgba(255,255,255,.42) 50%, transparent 70%); background-size:300% 100%; }
.f5-root .sf-rail { position:absolute; left:0; width:100%; height:22px; background:linear-gradient(180deg, color-mix(in srgb, var(--sf-ink) 22%, var(--sf-board)), var(--sf-board)); }
.f5-root .sf-screw { position:absolute; width:14px; height:14px; border-radius:50%; background:radial-gradient(circle at 35% 35%, color-mix(in srgb, var(--sf-ink) 55%, #888), color-mix(in srgb, var(--sf-ink) 15%, #222)); }
.f5-root .sf-screw::after { content:""; position:absolute; left:3px; top:6px; width:8px; height:2px; background:rgba(0,0,0,.6); transform:rotate(35deg); }
.f5-root .sf-leg { position:absolute; background:linear-gradient(90deg, color-mix(in srgb, var(--sf-board) 70%, #000), color-mix(in srgb, var(--sf-ink) 14%, var(--sf-board)) 45%, color-mix(in srgb, var(--sf-board) 80%, #000)); }
.f5-root .sf-brace { position:absolute; height:26px; background:color-mix(in srgb, var(--sf-board) 85%, #000); }
.f5-root .sf-base { position:absolute; height:200px; border-radius:14px 14px 0 0; background:linear-gradient(180deg, color-mix(in srgb, var(--sf-ink) 12%, var(--sf-board)), color-mix(in srgb, var(--sf-board) 80%, #000)); }
"""


def _cells_of(txt):
    """the board cells of a token: one per CJK glyph / digit / Latin letter; a comma, point or % sits in its own
    narrow cell glued to the number (never a row break inside a token)."""
    out = []
    for ch in txt:
        if not ch.strip():
            out.append(" ")
            continue
        out.append(ch)
    return out


def _board_gap(a, b):
    """a blank cell between two tokens only where a space would be written (Latin word next to Latin / digits)."""
    return a["kind"] == "lat" and b["kind"] in ("lat", "num") or a["kind"] == "num" and b["kind"] == "lat"


def split_flap(X, cid, t, d, p):
    """机场翻牌 Split Flap: an airport departures board. Every character cell flips through characters (a seeded,
    deterministic number of flips, faster then slowing) and settles on its character exactly when that word is
    spoken; a mechanical tick on each settle. `rows` = label / value pairs (prices, dates, rankings): the value
    settles on its spoken word (numbers matched by value), the label just before it (or when it is said). Without
    rows the sentence itself is set on the board, word by word. 16:9: one board line per row, label cells left,
    value cells right, the board centred in y 150–900. 9:16: label line over a big value line per row from y 300;
    the board keeps going under y 1350 with idle blank flaps and runs off the bottom edge."""
    F = "split_flap"
    G = geo(X, p)
    P = G["P"]
    pal, mark, on_mark, mark_card = _colors(X, p)
    rows_in = p.get("rows")
    if rows_in is not None and not isinstance(rows_in, (list, tuple)):
        raise SystemExit(f"{F}: `rows` 要写成列表，比如 [{{\"label\": \"国内\", \"value\": \"2607亿元\"}}]")
    lines = []           # [{"label": [cells], "value": [cells], "ltok": tokens, "vtok": tokens}]
    toks = []
    if rows_in:
        if len(rows_in) > 6:
            raise SystemExit(f"{F}: `rows` 最多 6 行，现在 {len(rows_in)} 行——拆成两拍")
        joined = []
        for r in rows_in:
            if isinstance(r, dict):
                lab = str(r.get("label") or r.get("name") or "").strip()
                val = str(r.get("value") if r.get("value") is not None else (r.get("text") or "")).strip()
            elif isinstance(r, (list, tuple)) and r:
                lab = str(r[0]).strip() if len(r) > 1 else ""
                val = str(r[-1]).strip()
            else:
                lab, val = "", str(r).strip()
            if not val:
                raise SystemExit(f"{F}: `rows` 每一行都要有 value（翻牌最后停下的那个值）")
            joined.append((lab, val))
        # time every label / value against the beat's speech (numbers by value); unsaid labels settle 0.45 s
        # before their value, unsaid values are spread over the beat
        text = " | ".join((f"{lab} {val}" if lab else val) for lab, val in joined)
        has_words = bool(getattr(X, "chars", None))
        q = {"text": text, "emphasis": p.get("emphasis")}
        try:
            sp = speech(F, X, t, d, q)
            matched = True
        except SystemExit:
            if has_words and not p.get("loose"):
                sp = None
            else:
                raise
            matched = False
        if sp is None:
            # values said, labels not: time the values alone
            q2 = {"text": " | ".join(val for _, val in joined), "emphasis": p.get("emphasis")}
            try:
                sp = speech(F, X, t, d, q2)
            except SystemExit:
                said = "".join(c[0] for c in _beat_chars(X, t, d))
                raise SystemExit(f"{F}: `rows` 里的值一个都没在这一拍的口播里说到。这一拍说的是：{said}\n把 value 写成口播里说的数（如 2600多亿 / 2607亿元），或者把这个效果放到说这些数的那一拍")
            vt = sp["toks"]
            pos = 0
            for lab, val in joined:
                vtok, _ = tokenize(val)
                n = len(vtok)
                mine = vt[pos:pos + n]
                pos += n
                ltok, _ = tokenize(lab) if lab else ([], "")
                s0 = mine[0]["s"]
                for tk in ltok:
                    tk.update({"s": round(max(t + 0.12, s0 - 0.45), 3), "e": round(max(t + 0.2, s0 - 0.1), 3), "em": False, "func": False, "wt": 1.0, "unsaid": True})
                lines.append({"lt": ltok, "vt": mine})
        else:
            st = sp["toks"]
            pos = 0
            for lab, val in joined:
                ltok, _ = tokenize(lab) if lab else ([], "")
                vtok, _ = tokenize(val)
                lt = st[pos:pos + len(ltok)]
                pos += len(ltok)
                vt2 = st[pos:pos + len(vtok)]
                pos += len(vtok)
                lines.append({"lt": lt, "vt": vt2})
        for ln in lines:
            for tk in ln["vt"]:
                if tk["kind"] == "num" and p.get("emphasis") is None:
                    tk["em"] = True
            toks += ln["lt"] + ln["vt"]
    else:
        sp = speech(F, X, t, d, p)
        toks = sp["toks"]
        cap = 9 if P else 10
        cur = []
        width = 0
        for tk in toks:
            c = len(_cells_of(tk["txt"]))
            if cur and (width + 1 + c > cap or tk["br"]):
                lines.append({"lt": [], "vt": cur})
                cur = []
                width = 0
            cur.append(tk)
            width += c + (1 if width else 0)
        if cur:
            lines.append({"lt": [], "vt": cur})
        if len(lines) > (7 if P else 6):
            raise SystemExit(f"{F}: 这句话在翻牌上要 {len(lines)} 行，太长——写 rows（标签 / 值），或者拆成两拍")
    # ---- cells: (char, settle time, token, is_value)
    rnd = random.Random(int(t * 1000) + 17)
    pool_cjk = sorted(set(ch for tk in toks for ch in tk["txt"] if _cjk(ch))) or list("零一二三四五六七八九")
    pool_cjk = (pool_cjk + list("亿万元年月日国内外收入增长"))[:60]
    kidx = {id(tk): i for i, tk in enumerate(toks)}
    board = []           # per board line: {"cells": [...], "kind": "label"|"value"}
    for ln in lines:
        lab_cells = []
        for z, tk in enumerate(ln["lt"]):
            cs = _cells_of(tk["txt"])
            if z and _board_gap(ln["lt"][z - 1], tk):
                lab_cells.append({"ch": " ", "S": tk["s"], "k": None})
            for j, ch in enumerate(cs):
                lab_cells.append({"ch": ch, "S": round(tk["s"] + (tk["e"] - tk["s"]) * j / max(1, len(cs)), 3), "k": kidx[id(tk)], "j": j})
        val_cells = []
        for z, tk in enumerate(ln["vt"]):
            cs = _cells_of(tk["txt"])
            if z and (_board_gap(ln["vt"][z - 1], tk) or (not rows_in and ln["vt"][z - 1]["txt"][-1:] not in CLOSE and len(val_cells) > 0 and False)):
                val_cells.append({"ch": " ", "S": tk["s"], "k": None})
            for j, ch in enumerate(cs):
                val_cells.append({"ch": ch, "S": round(tk["s"] + (tk["e"] - tk["s"]) * j / max(1, len(cs)), 3), "k": kidx[id(tk)], "j": j})
        board.append({"lab": lab_cells, "val": val_cells})
    # ---- geometry: the board is sized to its content and fills the content box. "stack" = a small label line over
    # a big value line, "inline" (16:9 only) = label cells left of the value cells; whichever gives bigger value cells
    n_lines = len(board)
    if P:
        bx0, bx1, by0, by1 = (60, 960, 300, 1300) if len(board) <= 3 else (60, 960, 260, 1340)
    else:
        bx0, bx1, by0, by1 = 140, 1780, 150, 900
    width = bx1 - bx0
    avail_h = by1 - by0
    pad, rail, gapc = (20, 24, 4) if P else (30, 26, 6)
    asp = 1.66 if P else 1.32                     # value cell height / width (portrait cells run taller)
    maxl = max([len(b["lab"]) for b in board] + [0])
    maxv = max(len(b["val"]) for b in board)
    cap_h = 240 if P else 300
    lab_floor = 70 if P else 60

    def stack_geo():
        vw = (width - 2 * pad) / max(maxv, 1) - gapc
        vh = min(cap_h, vw * asp)
        while True:
            lh_ = max(lab_floor, vh * 0.42) if maxl else 0.0
            if maxl and maxl * (lh_ / 1.3 + 4) > width - 2 * pad:
                lh_ = max(30.0, (width - 2 * pad) / maxl * 1.3 - 6)
            tot = n_lines * (lh_ + (12 if maxl else 0) + vh) + (n_lines - 1) * 26 + 2 * pad + 2 * rail
            if tot <= avail_h or vh < 60:
                return vh, lh_, tot
            vh *= 0.97

    def inline_geo():
        cols = maxv + (maxl + 1 if maxl else 0)
        vw = (width - 2 * pad) / max(cols, 1) - gapc
        vh = min(cap_h, vw * asp)
        while n_lines * vh + (n_lines - 1) * 22 + 2 * pad + 2 * rail > avail_h and vh > 60:
            vh *= 0.97
        return vh, vh, n_lines * vh + (n_lines - 1) * 22 + 2 * pad + 2 * rail
    mode = "stack"
    vh, lh_, tot = stack_geo()
    if maxl:
        v2, l2, t2 = inline_geo()
        if v2 > vh * 1.05:
            mode, vh, lh_, tot = "inline", v2, l2, t2
    vw = vh / asp
    lw_ = lh_ / (1.3 if mode == "stack" else asp)
    min_char = 40 if P else 34
    if vh * 0.6 < min_char:
        need = int((width - 2 * pad) / (min_char / 0.6 / asp + gapc))
        raise SystemExit(f"{F}: 一行 {maxv} 格太多，字会小于 {min_char}px（这个画幅一行最多约 {need} 格）——值写短一点或拆成两拍")
    cells = []
    rows_w = []
    for b in board:
        if mode == "stack":
            rows_w.append(max(len(b["val"]) * (vw + gapc), len(b["lab"]) * (lw_ + 4)))
        else:
            rows_w.append((len(b["lab"]) + (1 if b["lab"] else 0) + len(b["val"])) * (vw + gapc))
    content_w = max(rows_w) - gapc
    cx0 = bx0 + (width - content_w) / 2 if not P else bx0 + pad
    bt = by0 + (avail_h - tot) / 2 * (0.6 if P else 1.0)
    y = bt + rail + pad
    for li, b in enumerate(board):
        if mode == "stack":
            if b["lab"]:
                for j, c in enumerate(b["lab"]):
                    cells.append(dict(c, x=cx0 + j * (lw_ + 4), y=y, w=lw_, h=lh_, lab=True))
                y += lh_ + 12
            for j, c in enumerate(b["val"]):
                cells.append(dict(c, x=cx0 + j * (vw + gapc), y=y, w=vw, h=vh, lab=False))
            y += vh + 26
        else:
            x = cx0
            for j, c in enumerate(b["lab"]):
                cells.append(dict(c, x=x, y=y, w=vw, h=vh, lab=True))
                x += vw + gapc
            if b["lab"]:
                x += vw + gapc
            for j, c in enumerate(b["val"]):
                cells.append(dict(c, x=x, y=y, w=vw, h=vh, lab=False))
                x += vw + gapc
            y += vh + 22
    bl, br_ = bx0, bx1
    bb = max(c["y"] + c["h"] for c in cells) + pad + rail
    if not P:
        bl = bx0
        br_ = bx1
    idle = []
    # flip schedules: seeded flip counts, flips 55 ms apart, slowing over the last three
    sched = []
    for ci, c in enumerate(cells):
        target = c["ch"]
        if target == " ":
            sched.append({"seq": [" "], "start": c["S"], "dts": []})
            continue
        nf = 5 + rnd.randint(0, 7) + (2 if not c["lab"] else 0)
        if target.isdigit():
            pool = list("0123456789")
        elif target.isascii() and target.isalpha():
            pool = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
        elif _cjk(target):
            pool = pool_cjk
        else:
            pool = list("0123456789")
        seq = [" "]
        for q in range(nf - 1):
            ch = rnd.choice(pool)
            if ch == seq[-1]:
                ch = rnd.choice(pool)
            seq.append(ch)
        seq.append(target)
        dts = [0.05] * (nf - 3) + [0.07, 0.09, 0.11]
        dts = dts[-nf:]
        start = c["S"] - sum(dts)
        sched.append({"seq": seq, "start": round(start, 3), "dts": dts})
    html = ""
    for ci, c in enumerate(cells):
        fs = min(c["h"] * 0.6, c["w"] * 0.86)
        cls = "sf-c" + (" num" if c["ch"].isdigit() else "") + (" em" if c["k"] is not None and toks[c["k"]]["em"] else "")
        html += (f'<div class="{cls}" style="left:{c["x"]:.1f}px; top:{c["y"]:.1f}px; width:{c["w"]:.1f}px; height:{c["h"]:.1f}px; font-size:{fs:.1f}px">'
                 f'<div class="sf-h t s1"><b></b><i class="sf-sh"></i></div><div class="sf-h b s2"><b></b><i class="sf-sh"></i></div>'
                 f'<div class="sf-h t sf-f1"><b></b><i class="sf-sh"></i></div><div class="sf-h b sf-f2"><b></b><i class="sf-sh"></i></div>'
                 f'<i class="sf-hinge"></i><i class="sf-gl" data-safe="ignore"></i></div>')
    # the frame: rails top and bottom with screws; 9:16 a stand under the board down past the bottom edge
    bw_ = br_ - bl
    frame = (f'<div class="sf-board" data-safe="ignore" style="left:{bl:.0f}px; top:{bt:.0f}px; width:{bw_:.0f}px; height:{bb - bt:.0f}px">'
             f'<i class="sf-rail" style="top:0"></i><i class="sf-rail" style="bottom:0"></i>')
    for sx in (18, bw_ - 32):
        for sy in (6, bb - bt - 20):
            frame += f'<i class="sf-screw" style="left:{sx:.0f}px; top:{sy:.0f}px"></i>'
    frame += '</div>'
    stand = ""
    if P:
        leg_w = 64
        h_leg = G["H"] + 40 - bb
        for lx in (bl + bw_ * 0.22 - leg_w / 2, bl + bw_ * 0.78 - leg_w / 2):
            stand += f'<i class="sf-leg" style="left:{lx:.0f}px; top:{bb:.0f}px; width:{leg_w}px; height:{h_leg:.0f}px"></i>'
        stand += f'<i class="sf-brace" style="left:{bl + bw_ * 0.22:.0f}px; top:{bb + min(220, h_leg * 0.35):.0f}px; width:{bw_ * 0.56:.0f}px"></i>'
        stand += f'<i class="sf-base" style="left:{bl - 40:.0f}px; top:{max(bb + 260, G["H"] - 110):.0f}px; width:{bw_ + 80:.0f}px"></i>'
        stand = f'<div class="sf-stand" data-safe="ignore" data-layout-allow-overflow>{stand}</div>'
    # a departures board is dark with light type: on a dark page the board is a little lighter than the ground,
    # on a light page it is the ink colour
    dark = A._is_dark(pal.get("bg", "#111"))
    if dark:
        board_bg = "color-mix(in srgb, var(--fg) 7%, var(--bg))"
        cell_bg = "color-mix(in srgb, var(--fg) 15%, var(--bg))"
        ink = "var(--fg)"
    else:
        board_bg = "var(--fg)"
        cell_bg = "color-mix(in srgb, var(--fg) 84%, var(--bg))"
        ink = "var(--bg)"
    cell = cards.mix(pal.get("fg"), cards.rgba(pal.get("bg")) or (18, 18, 18, 1.0), 0.15 if dark else 0.84)      # the flap the letters stand on
    em_col = cards.accent({"card": cell, "accent": pal.get("accent", mark), "card-fg": pal.get("fg" if dark else "bg")},
                          cards.others(X.S, K.THEMES))
    body = (f'<div class="f2-body f5-root sf" style="--mark:{mark}; --on-mark:{on_mark}; --sf-board:{board_bg}; --sf-cell:{cell_bg}; --sf-ink:{ink}; --sf-em:{em_col}">'
            f'<div class="sf-world" data-layout-allow-overflow style="position:absolute; inset:0; transform-origin:50% 40%">'
            f'{stand}{frame}{html}</div></div>')
    X.css("fx-f5", CSS_WR)
    X.css("fx-f5-sf", CSS_SF)
    p.setdefault("caption", False)      # the picture is the spoken line itself
    s, _ = A.stage(X, cid, t, d, p, body)
    for tk in toks:
        tk["land"] = tk["s"]
    register(X, F, toks, t)
    idle_s = []
    irnd = random.Random(int(t * 1000) + 99)
    for c in idle:
        ts = []
        tt = t + irnd.uniform(0.2, 1.4)
        while tt < t + d:
            ts.append(round(tt, 3))
            tt += irnd.uniform(0.9, 2.6)
        idle_s.append(ts)
    data = {"s": s, "t": t, "d": d, "C": sched, "idle": idle_s, "pool": pool_cjk[:12] + list("0123456789"), "end": max(c["S"] for c in cells)}
    js = r"""
const R = document.querySelector(D.s + " .sf"); if (!R) return;
const world = R.querySelector(".sf-world");
const CE = [...R.querySelectorAll(".sf-c:not(.idle)")], ID = [...R.querySelectorAll(".sf-c.idle")];
const parts = (c) => { const h = c.querySelectorAll(".sf-h"); return {st: h[0], sb: h[1], ft: h[2], fb: h[3],
  t1: h[0].querySelector("b"), b1: h[1].querySelector("b"), t2: h[2].querySelector("b"), b2: h[3].querySelector("b"),
  sh: [...c.querySelectorAll(".sf-sh")], gl: c.querySelector(".sf-gl"), last: ""}; };
const P = CE.map(parts), PI = ID.map(parts);
const setc = (pp, cur, nxt, u) => {
  /* static top shows the NEXT char, static bottom the CURRENT; the top flap (current) falls 0 → -90°, then the
     bottom flap (next) falls 90° → 0 */
  const key = cur + "|" + nxt;
  if (pp.last !== key) { pp.t1.textContent = nxt; pp.b1.textContent = cur; pp.t2.textContent = cur; pp.b2.textContent = nxt; pp.last = key; }
  if (u < 0.5) {
    const a = u / 0.5;
    pp.ft.style.transform = `rotateX(${(-90 * F5.cl(a * a, 0, 1)).toFixed(2)}deg)`; pp.ft.style.opacity = 1;
    pp.fb.style.transform = "rotateX(90deg)"; pp.fb.style.opacity = 0;
    pp.sh[2].style.opacity = (0.5 * a).toFixed(3); pp.sh[0].style.opacity = (0.35 * (1 - a)).toFixed(3);
    pp.sh[1].style.opacity = (0.42 * Math.sin(a * Math.PI / 2)).toFixed(3);   /* the falling leaf shades the half below it */
  } else {
    const a = (u - 0.5) / 0.5;
    pp.ft.style.opacity = 0;
    pp.fb.style.opacity = 1; pp.fb.style.transform = `rotateX(${(90 - 90 * F5.out(a)).toFixed(2)}deg)`;
    pp.sh[3].style.opacity = (0.45 * (1 - a)).toFixed(3); pp.sh[1].style.opacity = (0.3 * (1 - a)).toFixed(3); pp.sh[0].style.opacity = 0;
  }
};
const rest = (pp, ch) => {
  const key = ch + "|" + ch;
  if (pp.last !== key) { pp.t1.textContent = ch; pp.b1.textContent = ch; pp.t2.textContent = ch; pp.b2.textContent = ch; pp.last = key; }
  pp.ft.style.opacity = 0; pp.fb.style.opacity = 0;
  pp.sh[0].style.opacity = 0; pp.sh[1].style.opacity = 0;
};
F5.drive(D.t, D.d, (T) => {
  const tt = T - D.t;
  world.style.transform = `perspective(2400px) rotateX(${(5 - 1.5 * F5.smooth(tt / 3)).toFixed(3)}deg) rotateY(${(Math.sin(tt * 0.5) * 2.2).toFixed(3)}deg) scale(${(1.0 + 0.02 * F5.smooth(tt / D.d)).toFixed(4)})`;
  for (let i = 0; i < CE.length; i++) {
    const c = D.C[i], pp = P[i];
    const seq = c.seq;
    const done = c.start + c.dts.reduce((a, b) => a + b, 0);
    if (pp.gl) { const g = T - done; if (seq.length > 1 && g >= 0 && g < 0.4) { pp.gl.style.opacity = (0.9 * Math.sin(g / 0.4 * Math.PI)).toFixed(3); pp.gl.style.backgroundPosition = `${(100 - g / 0.4 * 100).toFixed(1)}% 0`; } else pp.gl.style.opacity = 0; }
    if (seq.length === 1 || T >= done) { rest(pp, seq[seq.length - 1]); continue; }
    if (T < c.start) { rest(pp, " "); continue; }
    let a = c.start, f = 0;
    while (f < c.dts.length && T >= a + c.dts[f]) { a += c.dts[f]; f++; }
    if (f >= c.dts.length) { rest(pp, seq[seq.length - 1]); continue; }
    setc(pp, seq[f], seq[f + 1], (T - a) / c.dts[f]);
  }
  for (let i = 0; i < ID.length; i++) {
    const pp = PI[i], ts = D.idle[i];
    let k = -1; for (let q = 0; q < ts.length; q++) if (T >= ts[q]) k = q;
    if (k < 0 || T - ts[k] > 0.12) { rest(pp, " "); continue; }
    const ch = D.pool[(i * 7 + k * 3) % D.pool.length];
    setc(pp, " ", " ", (T - ts[k]) / 0.12);
  }
});
"""
    drive(X, t, d, js, data)
    for ci, c in enumerate(cells):
        if c["ch"] != " ":
            X.sfx(c["S"], "tick", 0.22 if c["lab"] else 0.3, at="hit")


# ================================================================================================ 5. emphasis_cam
CSS_EC = r"""
.f5-root .ec-world { position:absolute; left:0; top:0; }
.f5-root .ec-rib { position:absolute; left:0; top:0; }
.f5-root .ec-band { position:absolute; left:0; border-radius:14px; background:color-mix(in srgb, var(--fg) 7%, var(--bg));
  border-top:3px solid color-mix(in srgb, var(--fg) 22%, transparent); border-bottom:3px solid color-mix(in srgb, var(--fg) 22%, transparent); }
.f5-root .ec-w { position:absolute; left:0; top:0; white-space:nowrap; line-height:1; font-family:var(--f-display); font-weight:900;
  color:color-mix(in srgb, var(--fg) 34%, transparent); transform-origin:0 0; }
.f5-root .ec-w.num { font-family:var(--f-num, var(--f-display)); font-variant-numeric:tabular-nums; letter-spacing:-.02em; }
.f5-root .ec-w.said { color:var(--fg); }
.f5-root .ec-w.em.said { color:var(--mark); -webkit-text-stroke:var(--ec-sw, 0px) var(--mark); }
.f5-root .ec-u { position:absolute; left:0; height:12px; border-radius:6px; background:var(--mark); transform-origin:0 50%; transform:scaleX(0); }
.f5-root .ec-ghost { position:absolute; left:0; top:0; opacity:0; filter:blur(5px); pointer-events:none; }
.f5-root .ec-mini { position:absolute; font-family:var(--f-body); font-weight:800; line-height:1.3; color:color-mix(in srgb, var(--fg) 34%, transparent); }
.f5-root .ec-mini span.said { color:var(--fg); }
.f5-root .ec-mini span.em.said { color:var(--mark); }
.f5-root .ec-mini span.now { background:color-mix(in srgb, var(--mark) 22%, transparent); border-radius:4px; }
.f5-root .ec-big { position:absolute; white-space:nowrap; font-family:var(--f-display); font-weight:900; line-height:1; color:color-mix(in srgb, var(--mark) 7%, transparent);
  -webkit-text-stroke:3px color-mix(in srgb, var(--mark) 70%, transparent); opacity:0; }
.f5-root .ec-tick { position:absolute; width:3px; background:color-mix(in srgb, var(--fg) 30%, transparent); }
"""


def emphasis_cam(X, cid, t, d, p):
    """一镜跟读 Emphasis Cam: the sentence is one long line on a ribbon; the camera travels along it with the speech
    (the reading point moves through each word across its spoken duration), punches in on every emphasis word
    (scale + a slight roll + a motion-blur trail) and pulls back in the pauses; as the camera arrives the emphasis
    word transforms — underline draws, stroke thickens, colour changes. The whole sentence is printed small as a
    map with the spoken part lit. 16:9: ribbon at y ≈ 470, map under it (y ≥ 780). 9:16: ribbon at y ≈ 700, map
    in y 1120–1340 (x ≤ 960), the current emphasis word huge in outline bleeding off the bottom edge."""
    F = "emphasis_cam"
    G = geo(X, p)
    P = G["P"]
    sp = speech(F, X, t, d, p)
    toks = sp["toks"]
    if len(toks) > 90:
        raise SystemExit(f"{F}: 这句话切出了 {len(toks)} 个词，最多 90 个——拆成两拍")
    pal, mark, on_mark, _ = _colors(X, p)
    px = 168 if P else 176
    ry = 700 if P else 450
    tpx = [px * (1.3 if tk["em"] else 1.0) for tk in toks]      # emphasis words ride 1.3× bigger (≥ 218 px)
    wid = [em_w(tk["txt"], tk["kind"]) * tpx[k] for k, tk in enumerate(toks)]
    xs = []
    x = 0.0
    for k, tk in enumerate(toks):
        if k:
            x += max(0.22, _gap_em(toks[k - 1], tk)) * (tpx[k - 1] + tpx[k]) / 2
            for q in (k - 1, k):                     # an emphasis word grows by 12 % when it is said: 6 % on either side
                if toks[q]["em"]:
                    x += 0.06 * wid[q] + 4
        xs.append(x)
        x += wid[k]
    total = x
    html = ""
    for k, tk in enumerate(toks):
        cls = "ec-w" + (" em" if tk["em"] else "") + (" num" if tk["kind"] == "num" else "")
        top = (px - tpx[k]) * 0.88
        html += f'<div class="{cls} w{k}" style="left:{xs[k]:.1f}px; top:{top:.1f}px; font-size:{tpx[k]:.0f}px">{esc(tk["txt"])}</div>'
        if tk["em"]:
            html += f'<i class="ec-u u{k}" style="left:{xs[k]:.1f}px; top:{px * 1.08:.1f}px; width:{wid[k]:.1f}px"></i>'
    band = f'<i class="ec-band" style="left:{-px:.0f}px; top:{-px * 0.32:.0f}px; width:{total + 2 * px:.0f}px; height:{px * 1.62:.0f}px"></i>'
    ticks = ""
    for k in range(len(toks)):
        ticks += f'<i class="ec-tick" style="left:{xs[k] - 0.11 * px:.0f}px; top:{-px * 0.32 + 3:.0f}px; height:{px * 0.16:.0f}px"></i>'
    ghosts = "".join(f'<div class="ec-ghost g{q}" data-safe="ignore" aria-hidden="true">{html.replace("ec-u", "ec-u x")}</div>' for q in range(3))
    # the map: the whole sentence small
    if P:
        mw = G["x1"] - G["x0"]
        mpx, mlay = fit_lines(toks, mw, 46, 32, 4)
        mtop = 1340 - (len(mlay[0]) * mpx * 1.3) if mlay else 1150
        mleft = G["x0"]
    else:
        mw = G["x1"] - G["x0"]
        mpx, mlay = fit_lines(toks, mw, 40, 34, 2)
        mtop = min(G["y1"] - len(mlay[0]) * mpx * 1.3, 800) if mlay else 800
        mleft = G["x0"]
    mini = ""
    if mlay:
        mlines, mxs, mlw = mlay
        for li, row in enumerate(mlines):
            seg = ""
            for k in row:
                tk = toks[k]
                gap = " " if (k != row[0] and _gap_em(toks[k - 1], tk) > 0) else ""
                seg += gap + f'<span class="m{k}{" em" if tk["em"] else ""}">{esc(tk["txt"])}</span>'
            mini += f'<div style="white-space:nowrap">{seg}</div>'
    big = ""
    hot = [k for k, tk in enumerate(toks) if tk["em"]]
    if P:
        for j, k in enumerate(hot):
            tk = toks[k]
            bpx = min(460, 1040 / max(1.0, em_w(tk["plain"], tk["kind"])))
            big += f'<div class="ec-big h{j}" data-safe="ignore" data-layout-allow-overflow aria-hidden="true" style="left:40px; top:{1500:.0f}px; font-size:{bpx:.0f}px">{esc(tk["plain"])}</div>'
    body = (f'<div class="f2-body f5-root ec" style="--mark:{mark}; --on-mark:{on_mark}">{big}'
            f'<div class="ec-world" data-layout-allow-overflow><div class="ec-rib" style="top:{ry:.0f}px">{band}{ticks}{ghosts}<div class="ec-main">{html}</div></div></div>'
            f'<div class="ec-mini" style="left:{mleft}px; top:{mtop:.0f}px; font-size:{mpx:.1f}px">{mini}</div></div>')
    X.css("fx-f5", CSS_WR)
    X.css("fx-f5-ec", CSS_EC)
    p.setdefault("caption", False)      # the picture is the spoken line itself
    s, _ = A.stage(X, cid, t, d, p, body)
    for tk in toks:
        tk["land"] = tk["s"]
    register(X, F, toks, t)
    # reading path: (time, x) through each word; holds in the pauses
    path = [[t, xs[0] - 0.3 * px]]
    for k, tk in enumerate(toks):
        path.append([tk["s"], xs[k]])
        path.append([tk["e"], xs[k] + wid[k]])
    # zoom: punch in on emphasis words, pull back in pauses (gap ≥ 0.25 s) and after the end
    zk = [[t, 0.78, 0.0]]
    for k, tk in enumerate(toks):
        if tk["em"]:
            zk.append([tk["s"], 1.36, 2.2 if len(zk) % 2 else -2.2])
            zk.append([tk["e"] + 0.18, 1.0, 0.0])
        else:
            zk.append([tk["s"], 1.0, 0.0])
        if k + 1 < len(toks) and toks[k + 1]["s"] - tk["e"] >= 0.25:
            zk.append([tk["e"] + 0.05, 0.74, 0.0])
    zk.sort(key=lambda r: r[0])
    # the fold: after the last word the ribbon wraps into 2–4 lines that fill the content box, emphasis words keeping
    # their colour / stroke / underline at ≥ 205 px, ordinary words ≥ 84 px
    fx0, fx1, fy0, fy1 = (60, 960, 320, 1300) if P else (160, 1760, 200, 860)
    fw, fh = fx1 - fx0, fy1 - fy0
    flay = None
    pxf = 200.0
    while pxf >= 64:
        fsc = {}
        for k, tk in enumerate(toks):
            want = max(1.25, 205.0 / pxf) if tk["em"] else 1.0
            fsc[k] = min(want, fw * 0.98 / max(1.0, em_w(tk["txt"], tk["kind"]) * pxf))
        r = inline_lines(toks, fw, pxf, scale=fsc)
        if r:
            hts = sum(pxf * 1.2 * max(fsc[k] for k in row) for row in r[0])
            if hts <= fh and (len(r[0]) <= 4 or pxf <= 84):
                flay = (r, fsc, hts)
                break
        pxf *= 0.96
    if flay is None:
        pxf = 64.0
        fsc = {k: min(1.25 if tk["em"] else 1.0, fw * 0.98 / max(1.0, em_w(tk["txt"], tk["kind"]) * pxf)) for k, tk in enumerate(toks)}
        r = inline_lines(toks, fw, pxf, scale=fsc) or inline_lines(toks, fw, 40.0, scale=fsc)
        flay = (r, fsc, sum(pxf * 1.2 * max(fsc[k] for k in row) for row in r[0]))
    (flines, fxs, flw), fsc, fht = flay
    fold = [None] * len(toks)
    und = [None] * len(toks)
    yy = fy0 + (fh - fht) / 2
    for li, row in enumerate(flines):
        lhh = pxf * 1.2 * max(fsc[k] for k in row)
        off = (fw - flw[li]) / 2
        for k in row:
            fp = pxf * fsc[k]
            FX = fx0 + off + fxs[k]
            FY = yy + lhh * 0.84 - fp * 0.88
            top_k = (px - tpx[k]) * 0.88
            S = fp / tpx[k]
            fold[k] = [round(FX - xs[k], 1), round(FY - ry - top_k, 1), round(S, 4)]
            und[k] = [round(FX - xs[k], 1), round(FY + fp * 1.04 - ry - px * 1.08, 1), round(S, 4)]
        yy += lhh
    tf = toks[-1]["e"] - 0.05                    # the fold starts as the last word ends: the frame never sits half empty
    fd = 0.62
    if tf + fd > t + d - 0.3:
        fd = max(0.35, t + d - 0.3 - tf)
        if tf + fd > t + d - 0.2:
            tf = max(toks[-1]["s"] + 0.1, t + d - 0.2 - fd)
    data = {"s": s, "t": t, "d": d, "L": [tk["s"] for tk in toks], "E": [tk["e"] for tk in toks], "em": [1 if tk["em"] else 0 for tk in toks],
            "path": path, "zk": zk, "cx": G["W"] * (0.45 if P else 0.4), "fold": fold, "und": und, "tf": tf, "fd": fd,
            "fc": [(fx0 + fx1) / 2, (fy0 + fy1) / 2], "ry": ry + px * 0.5, "total": total, "px": px, "hot": hot,
            "end": toks[-1]["e"], "P": 1 if P else 0, "W": G["W"], "w": [round(x, 1) for x in wid]}
    js = r"""
const R = document.querySelector(D.s + " .ec"); if (!R) return;
const world = R.querySelector(".ec-world"), rib = R.querySelector(".ec-rib");
const W = [...R.querySelectorAll(".ec-main .ec-w")], U = {};
R.querySelectorAll(".ec-main .ec-u").forEach(u => { U[+u.className.match(/u(\d+)/)[1]] = u; });
const GH = [...R.querySelectorAll(".ec-ghost")], MS = [...R.querySelectorAll(".ec-mini span")], BG = [...R.querySelectorAll(".ec-big")];
const MI = MS.map(m => +m.className.match(/m(\d+)/)[1]);
const xAt = (T) => { const P = D.path; if (T <= P[0][0]) return P[0][1]; for (let q = 1; q < P.length; q++) { if (T <= P[q][0]) { const a = P[q - 1], b = P[q]; return a[1] + (b[1] - a[1]) * (T - a[0]) / Math.max(1e-3, b[0] - a[0]); } } return P[P.length - 1][1]; };
const xs = (T) => { let a = 0; for (let q = 0; q < 9; q++) a += xAt(T - q * 0.035); return a / 9; };   /* a smoothed dolly */
F5.drive(D.t, D.d, (T) => {
  const x = xs(T), v = x - xs(T - 1 / 30);
  let [z, rot] = F5.cam(D.zk, T, 0.12, 0.32);
  /* the fold: one eased move from the travelling ribbon camera to the identity frame, while every word slides and
     scales from its ribbon slot into its line of the final paragraph */
  const uF = T <= D.tf ? 0 : F5.io((T - D.tf) / D.fd);
  const wob = Math.sin((T - D.t) * 1.3) * 6;
  if (uF < 1) {
    world.style.transformOrigin = `${x.toFixed(1)}px ${D.ry.toFixed(1)}px`;
    world.style.transform = `translate(${((D.cx - x) * (1 - uF)).toFixed(2)}px, ${(wob * (1 - uF)).toFixed(2)}px) rotate(${((rot - 1.2) * (1 - uF)).toFixed(3)}deg) scale(${F5.lerp(z, 1, uF).toFixed(4)})`;
  } else {
    const push = 1 + 0.012 * Math.min(3, T - D.tf - D.fd);         /* settled: a slow push keeps it alive */
    world.style.transformOrigin = `${D.fc[0].toFixed(1)}px ${D.fc[1].toFixed(1)}px`;
    world.style.transform = `scale(${push.toFixed(4)})`;
  }
  R.querySelectorAll(".ec-band, .ec-tick, .ec-mini").forEach(el => { el.style.opacity = (1 - uF).toFixed(3); });
  for (let q = 0; q < GH.length; q++) {
    const off = -v * (q + 1) * 2.2;
    GH[q].style.opacity = Math.min(0.5, Math.abs(v) / 40) * (0.5 - q * 0.14) * (1 - uF);
    GH[q].style.transform = `translateX(${off.toFixed(1)}px)`;
  }
  for (let i = 0; i < W.length; i++) {
    const el = W[i], said = T >= D.L[i] - 1e-4;
    el.classList.toggle("said", said);
    const f = D.fold[i];
    if (D.em[i]) {
      const a = F5.out((T - D.L[i]) / 0.3);
      el.style.setProperty("--ec-sw", (said ? 4 * a : 0).toFixed(2) + "px");
      const s0 = 1 + (said ? 0.12 * a : 0), side = (s0 - 1) * D.w[i] / 2 * (1 - uF);      /* it grows to both sides */
      el.style.transform = `translate(${(f[0] * uF - side).toFixed(1)}px, ${(f[1] * uF - (s0 - 1) * 60 * (1 - uF)).toFixed(1)}px) scale(${F5.lerp(s0, f[2], uF).toFixed(4)})`;
      const u = D.und[i];
      if (U[i]) U[i].style.transform = `translate(${(u[0] * uF - side).toFixed(1)}px, ${(u[1] * uF).toFixed(1)}px) scale(${((said ? a : 0) * F5.lerp(s0, u[2], uF)).toFixed(4)}, ${F5.lerp(1, 1.4, uF).toFixed(3)})`;
    } else {
      const a = T - D.L[i];
      const bob = said && a < 0.2 && uF === 0 ? -Math.sin(a / 0.2 * Math.PI) * 0.05 * D.px : 0;
      el.style.transform = `translate(${(f[0] * uF).toFixed(1)}px, ${(f[1] * uF + bob).toFixed(1)}px) scale(${F5.lerp(1, f[2], uF).toFixed(4)})`;
    }
  }
  const cur = F5.cur(D.L, T);
  for (let q = 0; q < MS.length; q++) { const k = MI[q]; MS[q].classList.toggle("said", T >= D.L[k] - 1e-4); MS[q].classList.toggle("now", k === cur && T < D.end + 0.2); }
  let hk = -1; for (let j = 0; j < D.hot.length; j++) if (T >= D.L[D.hot[j]]) hk = j;
  for (let j = 0; j < BG.length; j++) {
    const on = j === hk, a = on ? T - D.L[D.hot[j]] : 0;
    BG[j].style.opacity = on ? (0.85 * F5.out(a / 0.35)).toFixed(3) : 0;
    BG[j].style.transform = `translate(${(on ? 120 * (1 - F5.out(a / 0.5)) - a * 22 : 0).toFixed(1)}px, 0px)`;
  }
});
"""
    drive(X, t, d, js, data)
    for k in hot:
        sfx(X, toks[k]["s"], "hit", 0.4)
        X.sfx(toks[k]["s"] - 0.12, "whoosh_soft", 0.2)


# ================================================================================================ 6. echo_words
CSS_EW = r"""
.f5-root .ew-cam { position:absolute; left:0; top:0; }
.f5-root .ew-w { position:absolute; left:0; top:0; white-space:nowrap; line-height:1; font-family:var(--f-display); font-weight:900; color:var(--fg); opacity:0; }
.f5-root .ew-w.num { font-family:var(--f-num, var(--f-display)); font-variant-numeric:tabular-nums; letter-spacing:-.02em; }
.f5-root .ew-w.em { color:var(--mark); }
.f5-root .ew-e { position:absolute; left:0; top:0; white-space:nowrap; line-height:1; font-family:var(--f-display); font-weight:900; opacity:0;
  color:color-mix(in srgb, var(--fg) 7%, transparent); -webkit-text-stroke:2px var(--fg); pointer-events:none; }
.f5-root .ew-e.em { -webkit-text-stroke-color:var(--mark); }
.f5-root .ew-ring { position:absolute; left:0; top:0; border-radius:50%; border:3px solid var(--mark); opacity:0; }
.f5-root svg.ew-net { position:absolute; left:0; top:0; overflow:visible; }
.f5-root svg.ew-net line { stroke:color-mix(in srgb, var(--fg) 30%, transparent); stroke-width:2; }
"""


def echo_words(X, cid, t, d, p):
    """回声成句 Echo Words: each word leaves the voice — out of a live waveform of the actual recording at the frame
    edge — at the moment it is spoken and flies on a curve to its place in a growing paragraph, trailing echoes
    whose number and length follow how loud that word was said (its duration when there is no recording); it lands
    with a ripple and a thin line ties it to the word before (a constellation). The camera stays close on the
    newest words, then pulls back to show the whole sentence; key words stay lit, the rest dim. 16:9: waveform as a
    vertical strip on the left edge, paragraph in x 330–1800 / y 150–900. 9:16: paragraph in y 300–1300 (x ≤ 960),
    waveform across the bottom bleeding off the edge, words rising out of it."""
    F = "echo_words"
    G = geo(X, p)
    P = G["P"]
    sp = speech(F, X, t, d, p)
    toks = sp["toks"]
    if len(toks) > 70:
        raise SystemExit(f"{F}: 这句话切出了 {len(toks)} 个词，最多 70 个——拆成两拍")
    pal, mark, on_mark, _ = _colors(X, p)
    if P:
        bx0, bx1, by0, by1 = G["x0"], G["x1"], G["y0"], 1300 if not p.get("line") else G["y1"]
        WV, wave = wave_setup(X, G, P, "bottom", t, d)
        emit = (540.0, 1520.0)
        max_px, min_px = 176, 52
    else:
        bx0, bx1, by0, by1 = 330, G["x1"], G["y0"], G["y1"]
        WV, wave = wave_setup(X, G, P, "left", t, d)
        emit = (190.0, 540.0)
        max_px, min_px = 170, 46
    width = bx1 - bx0
    lh = 1.3
    # key words set 1.55× (≥ 200 px in 9:16), the rest ≥ 84 px when it fits, never below 64 px
    escale = {k: (1.55 if toks[k]["em"] else (0.8 if toks[k]["func"] else 1.0)) for k in range(len(toks))}
    min_px = 64

    base_scale = dict(escale)

    def lay_at(px):
        for k in range(len(toks)):                 # a long key word gives up its extra size before it would overflow
            escale[k] = min(base_scale[k], width * 0.98 / max(1.0, em_w(toks[k]["txt"], toks[k]["kind"]) * px))
        r = inline_lines(toks, width, px, scale=escale)
        if not r:
            return None, 0.0
        hs = [px * lh * max(escale[k] for k in row) for row in r[0]]
        return r, sum(hs)
    px = max_px
    lay, bh = lay_at(px)
    while px > min_px and (lay is None or bh > (by1 - by0)):
        px *= 0.96
        lay, bh = lay_at(px)
    while lay is None and px > 30:
        px *= 0.94
        lay, bh = lay_at(px)
    if lay is None:
        raise SystemExit(f"{F}: 有一个词太长，一行放不下")
    lines, xs, lw = lay
    top = by0 + max(0.0, (by1 - by0 - bh) / 2)
    pos = {}
    pxs = {k: px * escale[k] for k in range(len(toks))}
    y = top
    for li, row in enumerate(lines):
        off = (width - lw[li]) / 2
        lhh = px * lh * max(escale[k] for k in row)
        for k in row:
            pos[k] = (bx0 + off + xs[k], y + lhh * 0.82 - pxs[k] * 0.88)      # shared baseline
        y += lhh
    lev = WV["lev"]
    louds = [word_level(X, lev, WV["t0"], WV["step"], tk["s"], tk["e"]) for tk in toks]
    durs = [tk["e"] - tk["s"] for tk in toks]
    has_env = any(v > 0.05 for v in louds)
    echo_n = []
    for k in range(len(toks)):
        if has_env:
            v = louds[k]
        else:
            v = min(1.0, durs[k] / 0.6)
        echo_n.append(int(round(2 + 4 * max(0.0, min(1.0, v)))))
    html = ""
    net = ""
    for k, tk in enumerate(toks):
        x, y = pos[k]
        cls = ("em" if tk["em"] else "") + (" num" if tk["kind"] == "num" else "")
        for q in range(6):
            html += f'<div class="ew-e {cls} e{k}" data-safe="ignore" aria-hidden="true" style="font-size:{pxs[k]:.1f}px">{esc(tk["txt"])}</div>'
        html += f'<div class="ew-w {cls} w{k}" style="left:{x:.1f}px; top:{y:.1f}px; font-size:{pxs[k]:.1f}px">{esc(tk["txt"])}</div>'
        html += f'<i class="ew-ring r{k}"></i>'
        if k:
            net += f'<line class="n{k}" x1="0" y1="0" x2="0" y2="0"/>'
    body = (f'<div class="f2-body f5-root ew" style="--mark:{mark}; --on-mark:{on_mark}">{wave}'
            + viewport(G, f'<div class="ew-cam" data-layout-allow-overflow><svg class="ew-net" width="10" height="10" data-safe="ignore">{net}</svg>{html}</div>') + '</div>')
    X.css("fx-f5", CSS_WR)
    X.css("fx-f5-kf", CSS_KF)
    X.css("fx-f5-ew", CSS_EW)
    p.setdefault("caption", False)      # the picture is the spoken line itself
    s, _ = A.stage(X, cid, t, d, p, body)
    for tk in toks:
        tk["land"] = tk["s"]
    register(X, F, toks, t)
    # camera: close on the newest word, then the whole sentence
    fcx = (bx0 + bx1) / 2
    fcy = (by0 + by1) / 2
    keys = [[t, fcx, fcy, 1.0]]
    z = 1.22
    slack = 0.0
    if P:                                          # 9:16: the paragraph already fills the readable box; it is enlarged
        z = min(1.06, width / max(lw), (by1 - by0) / bh)      # and moved only as far as every line stays whole
        z = max(1.0, z)
        slack = max(0.0, width - max(lw) * z) / 2 / z
    for k, tk in enumerate(toks):
        x, y = pos[k]
        hw = (bx1 - bx0) / 2 / z
        hh = (by1 - by0) / 2 / z
        if P:
            cx = min(max(x + em_w(tk["txt"], tk["kind"]) * pxs[k] / 2, fcx - slack), fcx + slack)
        else:
            cx = min(max(x, bx0 + hw), bx1 - hw)
        cy = min(max(y + pxs[k] / 2, top + hh * 0.6), top + bh - hh * 0.6) if bh > 2 * hh else top + bh / 2
        keys.append([tk["s"] + 0.3, cx, cy, z])
    end = min(toks[-1]["e"], max(toks[-1]["s"], t + d - 0.95))                  # the whole sentence stands before the cut
    keys.append([end + 0.45, fcx, top + bh / 2, 1.0])
    fl = 0.48
    data = {"s": s, "t": t, "d": d, "L": [tk["s"] for tk in toks], "em": [1 if tk["em"] else 0 for tk in toks],
            "pos": [[round(pos[k][0], 1), round(pos[k][1], 1)] for k in range(len(toks))], "emit": emit, "fl": fl,
            "en": echo_n, "keys": keys, "fx": fcx, "fy": fcy, "end": end, "px": [round(pxs[k], 1) for k in range(len(toks))], "WV": WV, "P": 1 if P else 0,
            "w": [em_w(tk["txt"], tk["kind"]) * pxs[k] for k, tk in enumerate(toks)]}
    js = WAVE_JS + r"""
const R = document.querySelector(D.s + " .ew"); if (!R) return;
const cam = R.querySelector(".ew-cam");
const W = [...R.querySelectorAll(".ew-w")], RG = [...R.querySelectorAll(".ew-ring")], NL = [...R.querySelectorAll(".ew-net line")];
const EC = W.map((_, k) => [...R.querySelectorAll(".ew-e.e" + k)]);
const WV = D.WV, wv = R.querySelector(".wv"), bars = wv ? [...wv.querySelectorAll("i:not(.wv-head)")] : [];
const n = W.length;
/* flight: out of the emitter at the spoken frame (readable there at 70 %), a curve up/in, landing fl s later */
const fly = (k, a) => {
  const [x1, y1] = D.pos[k]; const [x0, y0] = D.emit;
  const u = F5.out5(a / D.fl);
  const cx = D.P ? x0 + (x1 - x0) * 0.2 : x0 + (x1 - x0) * 0.35, cy = D.P ? y1 + (y0 - y1) * 0.25 : y0 - 260 + (y1 - y0) * 0.2;
  const bx = (1 - u) * (1 - u) * (x0 - D.w[k] / 2) + 2 * (1 - u) * u * cx + u * u * x1;
  const by = (1 - u) * (1 - u) * (y0 - D.px[k] / 2) + 2 * (1 - u) * u * cy + u * u * y1;
  return [bx, by, u];
};
F5.drive(D.t, D.d, (T) => {
  let [cx, cy, z] = F5.cam(D.keys, T, 0.35, 0.7);
  z *= 1 + 0.015 * F5.smooth((T - D.end - 0.8) / 3);
  cam.style.transformOrigin = `${cx.toFixed(1)}px ${cy.toFixed(1)}px`;
  cam.style.transform = `translate(${(D.fx - cx).toFixed(2)}px, ${(D.fy - cy).toFixed(2)}px) scale(${z.toFixed(4)})`;
  const done = T > D.end + 0.3 ? F5.smooth((T - D.end - 0.3) / 0.8) : 0;
  for (let k = 0; k < n; k++) {
    const el = W[k], a = T - D.L[k];
    if (a < 0) { el.style.opacity = 0; EC[k].forEach(e => e.style.opacity = 0); RG[k].style.opacity = 0; if (NL[k - 1]) NL[k - 1].style.opacity = 0; continue; }
    const [x, y, u] = fly(k, a);
    const sc = 0.7 + 0.3 * u;
    const [x1, y1] = D.pos[k];
    el.style.opacity = (D.em[k] ? 1 : 1 - 0.45 * done).toFixed(3);
    el.style.transform = `translate(${(x - x1).toFixed(1)}px, ${(y - y1).toFixed(1)}px) scale(${sc.toFixed(4)})`;
    el.style.textShadow = D.em[k] && done > 0 ? `0 0 ${(24 * done).toFixed(1)}px var(--mark)` : "none";
    /* echoes: delayed copies along the same path, as many as the word was loud */
    for (let q = 0; q < EC[k].length; q++) {
      const e = EC[k][q];
      if (q >= D.en[k]) { e.style.opacity = 0; continue; }
      const lag = (q + 1) * 0.045;
      const aq = a - lag;
      if (aq < 0 || a > D.fl + 0.3) { e.style.opacity = 0; continue; }
      const [ex, ey, eu] = fly(k, aq);
      const fade = (1 - (q + 1) / (D.en[k] + 1)) * (1 - F5.cl((a - D.fl) / 0.3, 0, 1));
      e.style.opacity = (0.55 * fade).toFixed(3);
      e.style.transform = `translate(${ex.toFixed(1)}px, ${ey.toFixed(1)}px) scale(${(0.7 + 0.3 * eu).toFixed(4)})`;
    }
    /* ripple on landing */
    const ra = a - D.fl * 0.8;
    if (ra > 0 && ra < 0.5) {
      const rr = 30 + ra * 260;
      RG[k].style.opacity = (0.8 * (1 - ra / 0.5)).toFixed(3);
      RG[k].style.width = RG[k].style.height = (rr * 2).toFixed(1) + "px";
      RG[k].style.transform = `translate(${(x1 + D.w[k] / 2 - rr).toFixed(1)}px, ${(y1 + D.px[k] / 2 - rr).toFixed(1)}px)`;
    } else RG[k].style.opacity = 0;
    /* constellation line from the word before */
    if (k > 0 && NL[k - 1]) {
      const [px0, py0] = D.pos[k - 1];
      const lu = F5.out((a - D.fl * 0.6) / 0.4);
      const ax = px0 + D.w[k - 1] / 2, ay = py0 + D.px[k - 1] / 2, bxx = x1 + D.w[k] / 2, byy = y1 + D.px[k] / 2;
      NL[k - 1].setAttribute("x1", ax.toFixed(1)); NL[k - 1].setAttribute("y1", ay.toFixed(1));
      NL[k - 1].setAttribute("x2", (ax + (bxx - ax) * lu).toFixed(1)); NL[k - 1].setAttribute("y2", (ay + (byy - ay) * lu).toFixed(1));
      NL[k - 1].style.opacity = (lu * (1 - 0.6 * done)).toFixed(3);
    }
  }
  if (wv) F5.wave(WV, bars, null, T, WV.lev, WV.t0, WV.step, WV.span, WV.vertical);
});
"""
    drive(X, t, d, js, data)
    for k, tk in enumerate(toks):
        if tk["em"]:
            sfx(X, tk["s"], "pop", 0.32)
    X.sfx(toks[0]["s"], "whoosh_soft", 0.18)


FX = {"word_ride": word_ride, "karaoke_fill": karaoke_fill, "stack_slam": stack_slam, "split_flap": split_flap, "emphasis_cam": emphasis_cam, "echo_words": echo_words}
