"""fit — make effects and scenes take any realistic input and still look designed.

Everything here is computed at build time (no browser): glyph widths are estimated per character class,
so a text's width in em is known before layout and the font size can be chosen to fill a box.

  fit_text(text, box_w, box_h, max_px, min_px)  -> Fit(px, lines)   shrink → wrap (balanced, by words) → ellipsis
  grid(n, box_w, box_h, item_ar)                -> (cols, rows)      the grid that gives every item the most area
  scatter(n, portrait, rand)                    -> [(x%, y%, w%, rot)] loose collage positions for 1–8 pieces
  media(X, cid, key, src, t, d, cls)            -> (html, selector)  <img> inline, or a properly timed <video>
  fmt_num(v)                                    -> "4.6万" / "12,000" / "-3.5"
  as_list / as_pairs / as_text                  -> parameters given as a string, a list or nothing

Text markup is the house one: *强调* and | (forced line break); both survive line breaking.
"""
import math, os, re, subprocess
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

try:
    from h9 import zhwords
except ImportError:                    # run as a file: python3 scripts/h9/fit.py
    import zhwords

CLOSE = set("，。、；：！？）》」』”’,.;:!?)]}%…—·・")      # never starts a line
OPEN = set("（《「『“‘([{")                               # never ends a line
VIDEO = {".mp4", ".mov", ".webm", ".m4v"}


# ---------------------------------------------------------------- parameters
def as_list(v, sep="|"):
    """None → [];  "a|b" → ["a","b"];  ["a","b"] → same;  3 → ["3"]."""
    if v is None or v == "": return []
    if isinstance(v, (list, tuple)): return [x for x in v if x is not None and x != ""]
    if isinstance(v, str): return [s for s in v.split(sep)] if sep and sep in v else [v]
    return [v]


def as_text(v, joiner="|"):
    if v is None or v is False: return ""                # "caption": false switches a line off
    if isinstance(v, (list, tuple)): return joiner.join(str(x) for x in v)
    return str(v)


def as_pairs(items, keys=(("app", "title", "name", "a"), ("text", "msg", "sub", "b"))):
    """notification-like items: "抖音：播放破 10 万" | ["抖音", "…"] | {"app": "抖音", "text": "…"} → [(a, b)]."""
    out = []
    for it in as_list(items):
        if isinstance(it, dict):
            a = next((it[k] for k in keys[0] if k in it), ""); b = next((it[k] for k in keys[1] if k in it), "")
        elif isinstance(it, (list, tuple)):
            a, b = (list(it) + ["", ""])[:2]
        else:
            m = re.split(r"[：:]", str(it), maxsplit=1)
            a, b = (m[0], m[1]) if len(m) == 2 else ("", m[0])
        out.append((str(a).strip(), str(b).strip()))
    return out


# ---------------------------------------------------------------- measuring
def gw(ch, mono=False):
    """estimated advance of one glyph in em (CJK = 1)."""
    o = ord(ch)
    if mono: return 1.0 if o > 0x2e7f else 0.6
    if ch in "  ": return 0.28
    if o < 128:
        if ch in "il.,:;'|!`": return 0.3
        if ch in "mwMW@%": return 0.86
        if ch.isupper() or ch.isdigit(): return 0.64
        return 0.54
    if 0x2000 <= o < 0x2070: return 0.6 if ch not in "—…" else 1.0
    if 0xff61 <= o <= 0xffdc: return 0.5            # halfwidth forms
    if 0x0590 <= o < 0x0900 or 0xfb1d <= o < 0xfe00 or 0xfe70 <= o < 0xff00: return 0.55   # Hebrew / Arabic (joined letters)
    return 1.0


def plain(s):
    return re.sub(r"[*|]", "", str(s))


def width(s, mono=False):
    return sum(gw(c, mono) for c in plain(s))


def text_size(text):
    """how long a text is, in Chinese characters: a Latin letter or a digit is about half of one, "|" is nothing"""
    return round(width(plain(text).replace("|", "")))


def _parse(text):
    """markup → (segments, emmask): segments split at |, emmask[i] for every char of the joined plain text."""
    segs, cur, mask, em = [], [], [], False
    for ch in str(text):
        if ch == "*": em = not em; continue
        if ch == "|": segs.append("".join(cur)); cur = []; continue
        cur.append(ch); mask.append(em)
    segs.append("".join(cur))
    return segs, mask


def tokens(s):
    """words that must not be split (jieba when installed, Latin/number runs whole), punctuation glued on."""
    jieba = zhwords.cutter()
    if jieba is not None:
        raw = list(jieba.cut(s))
    else:
        raw = re.findall(r"[A-Za-z0-9%.,+\-]+|\s+|[^A-Za-z0-9%.,+\-\s]{1,2}", s)
    out = []
    for tk in raw:
        if not tk: continue
        if tk[0] in CLOSE and len(out) > 1 and out[-1].isspace():
            sp = out.pop(); out[-1] += sp + tk            # "第二章 · 供应链": the dot stays with the word before it
        elif out and (tk[0] in CLOSE or out[-1][-1:] in OPEN):
            out[-1] += tk
        else:
            out.append(tk)
    return _glue(out)


JOINERS = set(":：./-–—~～")
# the first glyph of what may follow a number as its unit
UNITS = set("亿万千百十元块毛分角倍折成年月日天周岁时点秒刻度个次家人件条张座台辆架艘匹头只双对组套份包盒箱瓶杯碗片页本册章集期版卷首封项种类款层栋间亩顷吨斤克两升毫公米里厘平寸尺圈步遍回场轮局站楼号级名位员字词句段行列帧像格"
            "小中上下多")
# a line does not start with these particles, nor with the place word behind a noun (286 页里的|一句话) …
TRAIL = set("的了吗呢吧啊呀嘛着们里上下中内外旁") | {"里的", "上的", "下的", "中的", "内的", "外的", "旁的", "后的", "前的", "间的", "边的", "之后", "之前", "以后", "以前", "以内", "以上", "以下"}
# … nor with what completes a verb: 立在|伦敦 · 卖给|加盟店 · 看下来|…
VERBS = set("立坐站放写挂停留住死躺建开设藏落存摆装贴印刻卡压堵排走跑生长卖送交借寄发传递讲说还献输租教拿做变换看想听算翻搬扫飞滚推拉"
            "涨跌升降冲掉涌算加减搭拼画剪切配")
AFTER = {"在", "给", "到", "成", "进", "出", "过", "完", "下来", "起来", "出来", "上来", "进来", "下去", "上去", "进去", "出去"}
# … and does not end with a word that leans on the next one: 差别|不在工具, not 差别不|在工具
LEAN = set("不没别很最更太越又也都还就才只在把被和与跟同给让对向从比为将以按每各这那破已正会能要想可并但而则却再仅曾应该所使令由于至往沿若如因") | {
    "a", "an", "the", "of", "to", "in", "on", "at", "for", "and", "or", "but", "my", "your", "his", "her", "its", "our", "their",
    "with", "from", "by", "as"}


NUMBERED = re.compile(r"(?:\d{1,2}|[一二三四五六七八九十]{1,3})[、.．]|[（(](?:\d{1,2}|[一二三四五六七八九十]{1,3})[）)][、.]?")      # the number of a list item


def _bare(tk):
    """a token without the punctuation glued to its end."""
    end = len(tk)
    while end > 0 and (tk[end - 1] in CLOSE or tk[end - 1].isspace()):
        end -= 1
    return tk[:end]


def _goes_with(before, tk):
    """True when tk may not start a line after `before`: the rest of a number, its unit, the hyphen of a compound."""
    last = before[-1:]
    first = tk[:1]
    if last in JOINERS and first.isdigit() and (before[-2:-1].isdigit() or before == "-"):
        return True                                       # 9:|16 · 2016-|2025 · -|3.5
    if (first == "_" or last == "_") and last.isascii() and not last.isspace() and first.isascii():
        return True                                       # fx4|_work: one name
    if last == "." and before[-2:-1].isascii() and before[-2:-1].isalnum() and first.isascii() and first.isalpha():
        return True                                       # video.|json
    if last == "," and first.isdigit() and before[-2:-1].isdigit() and len(re.match(r"\d+", tk).group()) == 3:
        return True                                       # 249,|625
    if last == "第" and first.isdigit():
        return True                                       # 第|3 个
    if last == "-" and first.isdigit() and before[-2:-1].isascii() and before[-2:-1].isalpha():
        return True                                       # GPT-|4
    if tk in ("-", "–", "/", "~") and last.isascii() and last.isalnum():
        return True                                       # fastest|-growing: the hyphen stays at the end of the line
    if last == "-" and first.isalnum() and before[:-1].isascii() and before[:-1].isalpha() and len(before) <= 3:
        return True                                       # A-|Level
    bare = _bare(tk)
    if not bare or bare.isascii():
        return False
    if bare in AFTER and last in VERBS:
        return True
    if bare in TRAIL and not last.isspace() and last not in CLOSE:
        return True
    if bare in ("亿", "万") and not last.isspace():
        return True                                       # 突破|亿 · 44.5|亿
    if last.isdigit() and bare[0] in UNITS and len(bare) <= 3:
        return True                                       # 7.8|圈 · 60| 万辆
    return False


def _glue(toks):
    """tokens that belong together become one, so a line never ends between a number and its unit."""
    out = []
    for tk in toks:
        if out and out[-1] == " " and len(out) > 1 and out[-2][-1:].isdigit() and _goes_with(out[-2], tk):
            out.pop()
            out[-1] += " " + tk
        elif out and not out[-1].isspace() and _goes_with(out[-1], tk):
            out[-1] += tk
        else:
            out.append(tk)
    return _dates(_numbered(out))


def _numbered(toks):
    """the number of a list item stays with its first word: 一、写下来 · 1. 先算 · （一）先看"""
    if len(toks) < 2 or not NUMBERED.fullmatch(toks[0].strip()):
        return toks
    k = 1
    first = toks[0]
    while k < len(toks) and toks[k].isspace():
        first += toks[k]
        k += 1
    if k == len(toks):
        return toks
    return [first + toks[k]] + toks[k + 1:]


def _dates(toks):
    """a month stays with its day: 7月|16日 · 3 月| 3 日"""
    out = []
    for tk in toks:
        k = len(out) - 1
        if k > 0 and out[k] == " ":
            k -= 1
        if k >= 0 and re.search(r"\d ?月$", out[k]) and re.match(r"\d+ ?[日号]", tk):
            out[k] = "".join(out[k:]) + tk
            del out[k + 1:]
        else:
            out.append(tk)
    return out


def _toll(tk):
    """what it costs to end a line after this token: nothing after a sentence, little after a comma, more inside a clause,
    a lot after a word that leans on the next one. 1.0 is worth a quarter of the line width."""
    word = tk.strip()
    if word[-1:] in "。；！？;!?…":
        return 0.0
    if word[-1:] in "，,":
        return 0.12
    if word[-1:] == "·" and len(word) > 1 and not word[-2].isspace():
        return 2.2                                        # 吉姆·|柯林斯: one name
    if word[-1:] in "、：:·—）)》」":
        return 0.35
    if word.lower() in LEAN:
        return 3.0
    if word[-1:] == "-":
        return 2.2
    return 1.0


@lru_cache(maxsize=4096)
def _split(seg, n, mono=False, room=0.0, marks=(), ls=0.0, most=0.0):
    """(lines, what the breaks inside its clauses cost): one segment on ≤ n lines, never broken inside a token. Of all the
    ways to break it: the one that breaks at the best places (_toll) without making the widest line much wider, since that
    line decides the font size.
    room: up to this width (em) a line costs no size. marks: which characters are *marked*; a marked phrase stays whole.
    ls: letter spacing (em). most: a line wider than this (em) does not fit even at the smallest size."""
    toks = tokens(seg)
    words = [i for i, tk in enumerate(toks) if not tk.isspace()]
    n = min(n, len(words))
    if n <= 1: return [seg], 0.0
    upto, at = [0.0], [0]
    for tk in toks:
        upto.append(upto[-1] + width(tk, mono) + ls * len(tk))
        at.append(at[-1] + len(tk))
    m = len(words)
    toll = [_toll(toks[i]) for i in words]
    if min(toll[:-1]) == 1.0:
        toll = [0.4 if c == 1.0 else c for c in toll]     # a title without any punctuation has no better place
    inside = toll[:]
    for k in range(m - 1):
        before, after = at[words[k] + 1] - 1, at[words[k + 1]]
        if after < len(marks) and marks[before] and marks[after]:
            toll[k] += 0.7                                # inside a marked phrase
        elif after < len(marks) and marks[before] != marks[after] and toll[k] in (0.4, 1.0):
            toll[k] *= 0.8                                # at the edge of one
    clause = [0] * m                                      # the first word of the clause each word is in
    for k in range(1, m):
        clause[k] = k if inside[k - 1] < 0.3 else clause[k - 1]

    def wide(a, b):
        return upto[words[b] + 1] - upto[words[a]]        # a line from word a to word b

    def search(cost, join):
        """the cheapest way to put all words on n lines: (cost, first word of every line)"""
        best = [cost(0, b) for b in range(m)]             # best[b]: words 0…b on the lines so far
        came = []
        for k in range(1, n):
            now, back = [float("inf")] * m, [k] * m
            for b in range(k, m):
                for a in range(k, b + 1):
                    c = join(best[a - 1], cost(a, b))
                    if c < now[b] - 1e-9:
                        now[b], back[b] = c, a
            best = now
            came.append(back)
        starts, end = [], m - 1
        for back in reversed(came):
            starts.insert(0, back[end])
            end = back[end] - 1
        return best[m - 1], [0] + starts

    narrowest, _ = search(wide, max)
    free = max(narrowest, room)
    even = upto[-1] / n

    def cost(a, b):
        w = wide(a, b)
        c = toll[a - 1] if a else 0.0                     # the break before this line
        if w > free:
            c += 4.0 * (w / free - 1)                     # wider than the narrowest way to break: smaller letters
        if most and w > most:
            c += 20.0 * w / most                          # it would run out of the box: any other place is better
        if w < 1.7 and even > 2.5:
            c += 1.5                                      # one lost glyph on a line of its own
        if b < m - 1 and clause[b] > a and wide(clause[b], b) < 5:
            c += 0.6                                      # …，江苏|紧跟着: a clause that only just begins at the end of a line
        return c + 0.35 * (w / even - 1) ** 2

    _, starts = search(cost, lambda x, y: x + y)
    ends = starts[1:] + [m]
    lines = ["".join(toks[words[a]:words[b - 1] + 1]) for a, b in zip(starts, ends)]
    return [l if mono else l.strip() for l in lines], sum(toll[a - 1] for a in starts[1:] if toll[a - 1] > 0.2)


def _break(seg, n, mono=False):
    """one segment on ≤ n lines (see _split)"""
    return list(_split(seg, n, mono)[0])


def _remark(lines, flat, mask):
    """put the *em* markers back into broken lines (closed at each line end, reopened on the next).
    Lines may have lost boundary spaces or gained an ellipsis, so characters are re-aligned to the source."""
    out, j = [], 0
    for ln in lines:
        s, em = "", False
        for ch in ln:
            k = j
            while k < len(flat) and flat[k] != ch: k += 1
            m = False
            if k < len(flat): m = mask[k]; j = k + 1
            if m != em: s += "*"; em = m
            s += ch
        if em: s += "*"
        out.append(s)
    return out


@dataclass
class Fit:
    px: int
    lines: list           # markup strings (may hold *em*)
    em: float             # widest line in em

    @property
    def n(self): return len(self.lines)


def fit_text(text, box_w, box_h, max_px, min_px=None, lh=1.12, max_lines=3, mono=False, ls=0.0):
    """the biggest size ≤ max_px at which `text` fits box_w × box_h, choosing 1…max_lines balanced lines.
    Past min_px it wraps to max_lines at min_px, then ellipsizes the last line (only then)."""
    segs, mask = _parse(text)
    min_px = min_px or max(12, max_px * 0.25)
    flat = [c for s in segs for c in s]

    fits = box_w * 0.96 / max_px                 # em: lines up to this width do not cost any size

    def wide(line):
        return width(line, mono) + ls * len(plain(line))

    def on(n, most=0.0):
        """the text on n lines (none wider than `most` em, if that can be), the widest of them in em, what its breaks cost"""
        k = [1] * len(segs)                      # lines per forced segment; give extra lines to the widest
        while sum(k) < n:
            j = max(range(len(segs)), key=lambda q: width(segs[q], mono) / k[q]); k[j] += 1
        lines, toll, first = [], 0.0, 0
        for s, kk in zip(segs, k):
            marks = tuple(mask[first:first + len(s)]) if any(mask) else ()
            got, cost = _split(s, kk, mono, fits, marks, ls, most)
            lines += got
            toll += cost
            first += len(s)
        return lines, max(wide(l) for l in lines) or 1, toll

    best = None
    for n in range(len(segs), max(len(segs), max_lines) + 1):
        lines, wem, toll = on(n)
        px = min(max_px, box_w * 0.96 / wem, box_h / (len(lines) * lh))
        worth = px * 0.95 ** toll                 # a good place to break counts like some more size
        if best is None or worth > best[3] * 1.25:            # one more line has to buy clearly more
            best = (px, lines, wem, worth)
    px, lines, wem, _ = best
    if px < min_px:
        px = min_px
        room = box_w * 0.96 / px
        have = len(lines)
        for n in range(have, max(len(segs), max_lines) + 1):        # at this size: the best place that fits, or another line while the box is high enough
            if wem <= room or (n > have and n * lh * px > box_h + 1):
                break
            lines, wem, _ = on(n, room)
        if wem > room and lines:                  # last resort: ellipsize the overflowing lines
            fixed = []
            for l in lines:
                if wide(l) <= room: fixed.append(l); continue
                cut = ""
                for ch in l:
                    if wide(cut + ch + "…") > room: break
                    cut += ch
                fixed.append(cut.rstrip() + "…")
            lines = fixed
            wem = max(wide(l) for l in lines)
    marked = _remark([plain(l) for l in lines], flat, mask) if any(mask) else [plain(l) for l in lines]
    return Fit(int(px), marked, wem)


def own_lines(parts, w, px, most):
    """lines the text breaks itself ("a|b") at the smallest size they may have: one that is too long goes on in a line of
    its own while there are lines left (`most`). What still does not fit is for the caller to shorten."""
    out = []
    for part in parts:
        if width(plain(part)) * px <= w + 1:
            out.append(part)
        else:
            out += fit_text(part, w, 1e6, px, px, max_lines=most).lines
    return out if len(out) <= most else list(parts)


def page_lines(text, w, max_px, min_px, lines, lh=1.18):
    """(px, lines) for a page with room for `lines` lines of min_px … max_px; "a|b" breaks where the text says so.
    A text that does not fit loses no words: a line that is too long goes on in the next one; then the page takes one line
    more in a smaller size (never under 44 px, the block no higher than it was planned); then the text's own breaks are given
    up. Only what is too long even for that is left for the caller to shorten."""
    parts = [x.strip() for x in str(text).split("|") if x.strip()]
    joined = " ".join(plain(part) for part in parts)

    def fits(px, out):
        for line in out:
            if width(plain(line)) * px > w + 1:
                return False
        return re.sub(r"\s", "", plain("".join(out))) == re.sub(r"\s", "", joined)

    smaller = min_px * lines / (lines + 1)
    if len(parts) > 1:
        longest = max(width(plain(part)) for part in parts)
        px = max(min_px, min(max_px, w / max(longest, 0.01)))
        whole = w / max(longest, 0.01)
        if len(parts) <= lines and min_px * 0.88 <= whole < px:
            return whole, parts                      # every line in one piece, a hair under the smallest size
        out = own_lines(parts, w, px, lines)
        if len(out) <= lines and fits(px, out):
            return px, out
        px = min(smaller, w / max(longest, 0.01))
        if len(parts) <= lines + 1 and px >= max(44, smaller * 0.75):
            return px, parts                         # every line of the text in one piece, a little smaller
        px = smaller
        while px >= 44:
            out = own_lines(parts, w, px, lines + 1)
            if len(out) <= lines + 1 and fits(px, out):
                return px, out
            px -= 4
    f = fit_text(joined, w, max_px * lh * lines + 1, max_px, min_px, lh=lh, max_lines=lines)
    if fits(f.px, f.lines):
        return f.px, f.lines
    if smaller >= 44:
        g = fit_text(joined, w, smaller * lh * (lines + 1) + 1, smaller, 44, lh=lh, max_lines=lines + 1)
        if fits(g.px, g.lines):
            return g.px, g.lines
    return f.px, f.lines


def vmin(X, v): return min(X.W, X.H) * v / 100


# ---------------------------------------------------------------- layouts
def grid(n, box_w, box_h, item_ar=1.0, gap=0.0):
    """(cols, rows) for n items of aspect item_ar (w/h) in a box, maximising each item's area."""
    n = max(1, int(n)); best = (0, 1, n)
    for cols in range(1, n + 1):
        rows = math.ceil(n / cols)
        cw = (box_w - gap * (cols - 1)) / cols; ch = (box_h - gap * (rows - 1)) / rows
        if cw <= 0 or ch <= 0: continue
        w = min(cw, ch * item_ar); area = w * (w / item_ar)
        empty = cols * rows - n
        score = area * (1 - 0.04 * empty)
        if score > best[0]: best = (score, cols, rows)
    return best[1], best[2]


def list_cols(n, portrait):
    """columns for a list of n short items (chips, icons, stats)."""
    if portrait: return 1 if n <= 4 else 2
    return n if n <= 4 else math.ceil(n / 2)


def scatter(n, portrait, rand, ars=None, frame_ar=None):
    """loose collage: n pieces as (x%, y%, w%, rot°) of the frame — a designed stagger for 1–3, a jittered grid
    beyond; each piece keeps its own aspect (ars, w/h) and sits centred in its cell. Up to 9 pieces."""
    n = max(1, min(int(n), 9))
    ars = (list(ars) + [1.5] * n)[:n] if ars else [1.5] * n
    far = frame_ar or (9 / 16 if portrait else 16 / 9)
    hpct = lambda w, ar: w * far / ar                       # piece height in % of frame height
    if n <= 3 and not portrait:
        base = {1: [(50, 50, 46)], 2: [(34, 46, 40), (66, 54, 38)], 3: [(31, 36, 34), (61, 30, 30), (47, 68, 36)]}[n]
    elif n <= 3:
        base = {1: [(50, 48, 80)], 2: [(42, 36, 70), (58, 64, 66)], 3: [(38, 30, 62), (62, 50, 58), (44, 72, 64)]}[n]
    else:
        cols, rows = grid(n, 84, 64 * (1 / far), sum(ars) / n, gap=3)
        cw, ch = 84 / cols, 64 / rows
        base = []
        for k in range(n):
            r, c = divmod(k, cols)
            inrow = min(cols, n - r * cols)
            cx = (100 - inrow * cw) / 2 + (c + 0.5) * cw
            cy = 18 + (r + 0.5) * ch
            base.append((cx, cy, cw * 0.98))
    out = []
    for k, (cx, cy, w) in enumerate(base):
        ar = ars[k]
        h = hpct(w, ar)
        lim = {1: 72, 2: 60, 3: 50}.get(n) or 62 / max(1, math.ceil(n / max(1, round(math.sqrt(n * far)))))
        if h > lim: w = w * lim / h; h = lim                 # tall pieces get narrower, not taller than their cell
        x = cx - w / 2 + rand.uniform(-1.8, 1.8); y = cy - h / 2 + rand.uniform(-1.5, 1.5)
        x = min(max(x, 3), 97 - w); y = min(max(y, 13), 92 - h)
        out.append((round(x, 1), round(y, 1), round(w, 1), round(rand.choice([-1, 1]) * rand.uniform(2, 6.5), 1)))
    return out


# ---------------------------------------------------------------- numbers
def fmt_num(v, zh=True, dec=None):
    """12000 → "1.2万" (zh) or "12,000";  -3.5 → "-3.5";  4.45e9 → "44.5亿";  strings pass through."""
    if isinstance(v, str):
        try: v = float(v.replace(",", ""))
        except ValueError: return v
    neg = v < 0; a = abs(float(v))
    if zh and a >= 1e8: s = _trim(f"{a / 1e8:.{1 if dec is None else dec}f}") + "亿"
    elif zh and a >= 1e4: s = _trim(f"{a / 1e4:.{1 if dec is None else dec}f}") + "万"
    elif a == int(a) and dec is None: s = f"{int(a):,}"
    else: s = _trim(f"{a:,.{2 if dec is None else dec}f}")
    return ("-" if neg else "") + s


def _trim(s):
    """drop trailing zeros of the decimals only ("12.50" → "12.5", "3.0" → "3"); "1,200,000" and "120" stay whole."""
    if "." not in s:
        return s
    return s.rstrip("0").rstrip(".")


def nice_unit(a, b=0, lo=40, hi=640):
    """a dot/tick unit (1, 2, 5 × 10^k) so max(a, b)/unit lands between lo and hi."""
    m = max(abs(a), abs(b), 1)
    for e in range(0, 13):
        for f in (1, 2, 5):
            u = f * 10 ** e
            if m / u <= hi: return u
    return 10 ** 12


# ---------------------------------------------------------------- media
_SIZE, _DUR = {}, {}


def is_video(src): return bool(src) and Path(str(src)).suffix.lower() in VIDEO


def size(path):
    """(w, h) of an image or video, or None."""
    p = str(path)
    if p in _SIZE: return _SIZE[p]
    r = None
    try:
        if is_video(p):
            o = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", p], text=True, encoding="utf-8", errors="replace").strip()
            w, h = o.split(",")[:2]; r = (int(w), int(h))
        else:
            from PIL import Image
            with Image.open(p) as im: r = im.size
    except Exception:
        r = None
    _SIZE[p] = r
    return r


def duration(path):
    p = str(path)
    if p not in _DUR:
        try: _DUR[p] = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], text=True, encoding="utf-8", errors="replace").strip())
        except Exception: _DUR[p] = 0.0
    return _DUR[p]


def _abs(X, src):
    p = Path(os.path.expandvars(os.path.expanduser(str(src))))
    return p if p.is_absolute() else X.src / p


def aspect(X, src, default=1.5):
    s = size(_abs(X, src))
    return (s[0] / s[1]) if s and s[1] else default


def focus_css(f):
    """"30% 40%" | [30, 40] | [0.3, 0.4] | {"x":30,"y":40} | None → an object-position value (shares of 1 or per cent)."""
    if f is None: return "50% 50%"
    if isinstance(f, dict): f = [f.get("x", 50), f.get("y", 50)]
    if not isinstance(f, (list, tuple)): return str(f)
    x, y = float(f[0]), float(f[1])
    if 0 <= x <= 1 and 0 <= y <= 1:
        x, y = x * 100, y * 100
    return f"{x:g}% {y:g}%"


_TRACK = [60]


def media(X, cid, key, src, t, d, cls, focus=None, box_ar=None, fill="auto", z=2, start=0.0, extra_style=""):
    """one picture for an effect, any aspect, still or moving.
    Still → (inline <img>, '#cid .cls'); an extreme aspect against the box gets a blurred fill behind a contained copy;
    fill="whole" does the same as soon as the crop would cut off more than a fifth of the picture (a group photo).
    Video → ('', '#cid_key'): an untimed full-frame wrapper (animate THAT) holding a timed <video>, placed as a root
    sibling under the effect clip (HyperFrames only seeks timed media, and a timed video may not sit inside a timed clip)."""
    if not src: return "", None
    pos = focus_css(focus)
    box_ar = box_ar or X.W / X.H
    if is_video(src):
        url = X.asset(src, "video")
        dur = duration(_abs(X, src)) or d
        ms = min(max(0.0, float(start)), max(0.0, dur - d)) if dur > d else 0.0
        _TRACK[0] += 1
        wid = f"{cid}_{key}"
        X.els.append(f'<div id="{wid}" class="fxv {cls}" style="position:absolute; inset:0; overflow:hidden; z-index:{z}; pointer-events:none; {extra_style}">'
                     f'<video id="{wid}v" class="clip" src="{url}" muted playsinline data-start="{t:.3f}" data-duration="{d:.3f}" data-track-index="{_TRACK[0]}" '
                     f'data-media-start="{ms:.3f}" style="width:100%; height:100%; object-fit:cover; object-position:{pos}"></video></div>')
        return "", f"#{wid}"
    url = X.asset(src)
    ar = aspect(X, src)
    off = max(ar / box_ar, box_ar / ar)
    extreme = fill == "contain" or (fill == "auto" and off > 3.4) or (fill == "whole" and off > 1.25)   # auto: a 16:9 photo in 9:16 still crops
    if extreme:
        X.css("fit-mfill", ".mfill { position:absolute; inset:0; overflow:hidden; } .mfill .mb { position:absolute; inset:-6%; width:112%; height:112%; object-fit:cover; filter:blur(40px) saturate(1.1) brightness(.7); } .mfill .mc { position:absolute; inset:0; width:100%; height:100%; object-fit:contain; }")
        return (f'<div class="{cls} mfill" style="{extra_style}"><img class="mb" src="{url}" alt="" data-layout-allow-overflow><img class="mc" src="{url}" alt="" style="object-position:{pos}"></div>',
                f"#{cid} .{cls.split()[0]}")
    return f'<img class="{cls}" src="{url}" alt="" style="object-position:{pos}; {extra_style}">', f"#{cid} .{cls.split()[0]}"


BOX = re.compile(r'<div id="([^"]+)" class="fxo"[^>]*>')      # the full-frame box round a footage layer (see boxed)
_WRAP = re.compile(r'<div id="([^"]+)" class="fxv[ "].*?<video id="\1v" [^>]*?data-start="([\d.]+)" data-duration="([\d.]+)"', re.S)


_ROOT = re.compile(r'<(\w+) id="([^"]+)"[^>]*>')


def boxed(X, i):
    """puts the layer X.els[i] into a full-frame box of its own and returns the box's id (made once). Whoever moves, masks or
    scales the box does so about the middle of the frame and leaves the layer's own place and tweens alone."""
    el = X.els[i]
    box = BOX.match(el)
    if box:
        return box.group(1)
    head = _ROOT.match(el)
    z = re.search(r"z-index:\s*(-?\d+)", head.group(0))
    cid = head.group(2) + "_o"
    X.els[i] = (f'<div id="{cid}" class="fxo" style="position:absolute; inset:0; z-index:{z.group(1) if z else 2}; pointer-events:none;">'
                f'{el}</div>')
    return cid


def scope_media(X):
    """the untimed video wrappers made by media() live all film; hide each one outside its video's window, so a painted
    card (shadow, plate, border) does not show through later beats. build.py calls this once after the last beat,
    outside the elastic / rate wraps, so the hide lands exactly when the video ends."""
    for el in X.els:
        box = BOX.match(el)
        m = _WRAP.match(el, box.end() if box else 0)
        if not m: continue
        wid, t, d = m.group(1), float(m.group(2)), float(m.group(3))
        X.css(f"fit-scope-{wid}", f"#{wid} {{ visibility:hidden; }}")
        X.tw(f'tl.set("#{wid}", {{visibility:"visible"}}, {t:.3f}); tl.set("#{wid}", {{visibility:"hidden"}}, {t + d:.3f});')


def bg_css(X, src, focus=None):
    """a CSS background value for a still (tiles, match-cut grounds)."""
    return f"url({X.asset(src)}) {focus_css(focus)}/cover"


def seeded_order(n, rand):
    """a deterministic shuffled stagger order (replaces GSAP's from:'random', which is not seed-stable)."""
    order = list(range(n)); rand.shuffle(order)
    rank = [0] * n
    for pos, i in enumerate(order): rank[i] = pos
    return rank


def _selftest():
    """python3 scripts/h9/fit.py → checks the number formatting (a decimals-only trim; whole numbers keep their zeros)."""
    cases = [((1200000,), {"zh": False}, "1,200,000"), ((1200000,), {"zh": False, "dec": 0}, "1,200,000"),
             ((1500,), {"zh": False, "dec": 0}, "1,500"), ((0,), {"zh": False, "dec": 0}, "0"),
             ((1200000,), {"dec": 0}, "120万"), ((12000,), {}, "1.2万"), ((4.45e9,), {}, "44.5亿"),
             ((-3.5,), {"zh": False}, "-3.5"), ((12.50,), {"zh": False, "dec": 2}, "12.5"), (("2,000",), {"zh": False}, "2,000")]
    bad = 0
    for args, kw, want in cases:
        got = fmt_num(*args, **kw)
        if got != want:
            bad += 1
            print(f"fmt_num{args} {kw} = {got!r}, want {want!r}")
    split = [("9:16 和 16:9", ["9:16", " ", "和", " ", "16:9"]), ("2016-2025 年", ["2016-2025 年"]), ("24/7 在线", ["24/7", " ", "在线"]), ("GPT-4 发布", ["GPT-4", " ", "发布"]), ("月活破亿，", ["月活", "破亿，"]), ("第3个问题", ["第3个", "问题"]),
             ("真正的差距", ["真正的", "差距"]), ("温度 -3.5 度", ["温度", " ", "-3.5 度"]), ("fastest-growing", ["fastest-", "growing"]), ("A-Level课程", ["A-Level", "课程"]),
             ("fx4_work移出", ["fx4_work", "移出"]), ("主体旁的版式", ["主体旁的", "版式"])]
    for text, want in split:
        got = tokens(text)
        if got != want:
            bad += 1
            print(f"tokens({text!r}) = {got!r}, want {want!r}")
    broken = [("差别不在工具", 2, ["差别", "不在工具"]), ("saying no and meaning it", 2, ["saying no", "and meaning it"]),
              ("1969年7月16日，肯尼迪角", 2, ["1969年7月16日，", "肯尼迪角"]), ("2025 年 3 月 3 日上市", 2, ["2025 年", "3 月 3 日上市"]),
              ("这就是吉姆·柯林斯说的飞轮效应", 2, ["这就是吉姆·柯林斯", "说的飞轮效应"]), ("第五关快切，有实拍才用", 2, ["第五关快切，", "有实拍才用"]),
              ("它立在伦敦的海德公园", 2, ["它立在伦敦的", "海德公园"]), ("一共 249,625 美元", 2, ["一共", "249,625 美元"])]
    for text, n, want in broken:
        got = _break(text, n)
        if got != want:
            bad += 1
            print(f"_break({text!r}, {n}) = {got!r}, want {want!r}")
    print("fit self-test:", "ok" if not bad else f"{bad} failed")
    return bad


if __name__ == "__main__":
    raise SystemExit(1 if _selftest() else 0)
