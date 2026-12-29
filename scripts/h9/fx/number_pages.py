"""一句话十个数字，自动拆页 Number Pages (财经快讯的数据条；小Lin说 / 所长林超 一口气报数时的数字卡分页):
a sentence with several numbers is pulled apart: the sentence stands on top with the number being read lit up, and below
it the numbers count up on big cards, up to three on a page, page by page, each with its own label. The one being read
is in the accent colour and stands once more, huge, behind the page. Nothing is dropped: ten numbers make four pages.

Adapts: 1–20 numbers parsed from the text (units 亿 / 億 / 万 / 萬 / % / 家 / 元 / 杯 / 倍 / 个 / 個 … kept; a year
such as "2024 年" is a date, not a figure: it stays in the sentence and labels the next number), or given as items;
rows in 9:16, columns in 16:9, as large as their number allows; pages balanced (10 → 3·3·2·2); numbers keep their
decimals and thousands separators while counting; the last number still gets ~1.5 s on screen.
p: text · items ([[label, value, unit], …], instead of parsing; with a text as well, that sentence runs on top and the
   figures of the list light up in it) · per_page · at ("@词" for every figure: it counts up as it is said) · title
"""
from h9.aefx import _clip
import importlib.util, pathlib, sys
if "h9fx__text2" not in sys.modules:
    _s = importlib.util.spec_from_file_location("h9fx__text2", pathlib.Path(__file__).with_name("_text2.py"))
    sys.modules["h9fx__text2"] = importlib.util.module_from_spec(_s); _s.loader.exec_module(sys.modules["h9fx__text2"])
T2 = sys.modules["h9fx__text2"]
S = T2.S
from h9 import fit
from h9.core import esc

CSS = """
.fx .np { position:absolute; left:0; top:0; width:100%; height:100%; }
.fx .np .np-tk { position:absolute; font-family:var(--f-body); font-weight:700; color:var(--muted); line-height:1.45; }
.fx .np .np-tk .n { color:var(--fg); font-weight:800; background-image:linear-gradient(var(--accent), var(--accent)); background-repeat:no-repeat;
  background-position:0 94%; background-size:0% 0.14em; }
.fx .np .np-card { position:absolute; }
.fx .np .np-r { position:absolute; left:0; right:0; top:0; height:.55vmin; background:color-mix(in srgb, var(--fg) 26%, transparent); }
.fx .np .np-r b { display:block; height:100%; background:var(--accent); transform-origin:0 50%; }
.fx .np .np-v { position:absolute; left:0; font-family:var(--f-num, var(--f-display)); font-weight:900; color:var(--fg); line-height:1; white-space:nowrap; font-variant-numeric:tabular-nums; }
.fx .np .np-v small { font-family:var(--f-display); font-weight:900; color:var(--accent); margin-left:.14em; }
.fx .np .np-l { position:absolute; left:0; font-family:var(--f-body); font-weight:700; color:var(--fg); line-height:1.25; }
.fx .np .np-pg { position:absolute; line-height:0; white-space:nowrap; }
.fx .np .np-pg i { display:inline-block; width:3.4vmin; height:.55vmin; margin-left:.8vmin; background:color-mix(in srgb, var(--fg) 20%, transparent); }
.fx .np .np-pg i b { display:block; height:100%; background:var(--accent); opacity:0; }
"""


def _marked(text, values, at):
    """HTML of the sentence with the figures of the list marked in it, also when they are written out ("四万六千" for 4.6 万:
    then `at` names the words)"""
    out = []
    last = 0
    for k in range(len(values)):
        said = str(at[k]).strip("@$") if k < len(at) and isinstance(at[k], str) else ""
        start = text.find(values[k], last)
        words = values[k]
        if said and text.find(said, last) >= 0 and (start < 0 or values[k] not in said):
            start = text.find(said, last)
            words = said
        if start < 0:
            continue
        out.append(esc(text[last:start]))
        out.append(f'<span class="n" data-k="{k}">{esc(words)}</span>')
        last = start + len(words)
    out.append(esc(text[last:]))
    return "".join(out)


def _numbers(text, items):
    """[(label, sign, digits, unit), …] from the list, or from the sentence when there is none"""
    if not items:
        return T2.numbers(text)
    out = []
    for item in fit.as_list(items):
        item = list(item) if isinstance(item, (list, tuple)) else [item]
        label = str(item[0]) if len(item) > 1 else ""
        value = str(item[1] if len(item) > 1 else item[0])
        unit = str(item[2]) if len(item) > 2 else ""
        sign = value[0] if value[:1] in ("-", "+") else ""
        out.append((label, sign, value.lstrip("+-"), unit))
    return out


def _moments(X, p, t, d, count):
    """when each number is said: from "at", else spread over the beat (the last one still gets ~1.5 s on screen)"""
    at = fit.as_list(p.get("at"))
    if len(at) >= count and X.chars:
        try:
            return [float(X.T(at[k], t)) for k in range(count)]
        except SystemExit:
            pass
    span = max(0.6, d - 2.0)
    return [t + 0.45 + span * k / max(count - 1, 1) for k in range(count)]


def _wide(number):
    """how wide "-14.2%" is, in times the size of its digits (the unit is set smaller)"""
    label, sign, value, unit = number
    size = fit.width(sign + value) * 1.03 + (0.12 if sign else 0)
    if unit:
        size += (fit.width(unit) + 0.35 * unit.count("%")) * 0.44 + 0.16
    return max(size, 0.6)


def number_pages(X, cid, t, d, p):
    P = X.portrait
    text = fit.as_text(p.get("text") or "")
    nums = _numbers(text, p.get("items"))[:20] or [("", "", "0", "")]
    N = len(nums)
    x, y, w, h = S.box(X, p)
    if P:                                              # clear of the platform's title above and its buttons on the right
        h = min(y + h, 1346) - max(y, 284)
        y = max(y, 284)
        w = 960 - x
    longest = max(fit.width(n[0]) for n in nums)
    per = 3
    if N == 4 and (P or longest > 7):
        per = 2
    elif N == 4:
        per = 4
    elif not P and longest > 11:
        per = 2
    per = int(p.get("per_page") or per)
    # balanced pages (10 numbers at 3 a page → 3 · 3 · 2 · 2, never a lonely last card)
    npg = -(-N // per)
    sizes = [N // npg + (1 if i < N % npg else 0) for i in range(npg)]
    starts = [sum(sizes[:i]) for i in range(npg + 1)]
    top = y
    html = [S.ghost_texts(X, [n[2] for n in nums])]
    if text:                                           # the sentence, each number marked so that it can light up when read
        tkf = fit.fit_text(text, w, S.vm(X, 26 if P else 17), S.vm(X, 4.4 if P else 3.9), S.vm(X, 2.8), max_lines=5 if P else 3, lh=1.45)
        joined = T2.mark_numbers(text)
        if p.get("items"):
            joined = _marked(text, [str(n[2]) for n in nums], fit.as_list(p.get("at")))
        html.append(f'<div class="np-tk" style="left:{x:.0f}px; top:{y:.0f}px; width:{w:.0f}px; font-size:{tkf.px}px">{joined}</div>')
        top = y + tkf.n * tkf.px * 1.45 + S.vm(X, 4 if P else 5)
    area = y + h - top
    gap = S.vm(X, 3 if P else 5)
    pad = S.vm(X, 2.6)
    fg, accent = S.col(X, p, "fg"), S.col(X, p, "accent")
    for page in range(npg):
        rows = sizes[page]
        if P:                                          # rows, as high as the page allows: two are higher than three
            cw = w
            ch = min((area - gap * (rows - 1)) / rows, S.vm(X, 44))
        else:                                          # columns
            cw = (w - gap * (rows - 1)) / max(rows, 2)
            ch = min(area, S.vm(X, 44))
        big = min((ch - pad) * (0.62 if P else 0.56), S.vm(X, 25))
        columns = [cw] * rows
        if not P and rows > 1 and max(_wide(nums[starts[page] + j]) for j in range(rows)) * big > cw * 0.97:
            shares = [max(1.7, _wide(nums[starts[page] + j])) for j in range(rows)]        # a long number gets more room: one size for all
            columns = [(w - gap * (rows - 1)) * share / sum(shares) for share in shares]
        small = min(S.vm(X, 5 if P else 4.4), max(S.vm(X, 3), (ch - pad) * 0.17))
        for j in range(rows):
            k = starts[page] + j
            label, sign, value, unit = nums[k]
            left = x + (0 if P else sum(columns[:j]) + gap * j)
            cw = columns[j]
            high = top + j * (ch + gap) if P else top + (area - ch) * 0.42
            px = min(big, cw * 0.97 / _wide(nums[k]))
            under = pad + big * 1.02 + small * 0.35                        # the labels of a page stand on one line
            lf = fit.fit_text(label or " ", cw, small * 2.7, small, S.vm(X, 2.8), max_lines=2, lh=1.25)
            unit_html = f'<small style="font-size:{px * 0.44:.0f}px">{esc(unit)}</small>' if unit else ""
            html.append(f'<div class="np-card" data-p="{page}" data-i="{k}" style="left:{left:.0f}px; top:{high:.0f}px; width:{cw:.0f}px; height:{ch:.0f}px; opacity:0">'
                        f'<i class="np-r"><b></b></i>'
                        f'<div class="np-v" style="top:{pad + big - px:.0f}px; font-size:{px:.0f}px"><span class="v">{esc(sign)}0</span>{unit_html}</div>'
                        f'<div class="np-l" style="top:{under:.0f}px; width:{cw:.0f}px; font-size:{lf.px}px">{"<br>".join(X.rich(line) for line in lf.lines)}</div></div>')
    if npg > 1:
        dots = "".join(f'<i data-p="{i}"><b></b></i>' for i in range(npg))
        html.append(f'<div class="np-pg" style="right:{X.W - x - w:.0f}px; top:{top - S.vm(X, 2.2):.0f}px">{dots}</div>')
    X.css("fx-np", CSS)
    _clip(X, cid, t, d, f'<div class="np">{"".join(html)}</div>', p)
    s = f"#{cid} .np"
    times = _moments(X, p, t, d, N)
    S.ghost_turn(X, s, times)
    if text:
        X.tw(f'tl.from("{s} .np-tk", {{opacity:0, y:-14, duration:0.45, ease:"expo.out"}}, {t + 0.05:.3f});')
    come = t + 0.2                                     # the page is there before its first number is said
    for page in range(npg):
        first, last = starts[page], starts[page + 1] - 1
        leave = None
        if page + 1 < npg:                             # it clears after its last number, in time for the next one
            leave = max(times[last] + 0.35, min(times[last + 1] - 0.45, times[last] + 1.4))
            leave = max(come + 0.2, min(leave, times[last + 1] - 0.1))
        if npg > 1:
            X.tw(f'tl.to("{s} .np-pg i[data-p=\'{page}\'] b", {{opacity:1, duration:0.2}}, {come:.3f});')
        quick, gap = 0.4, 0.05
        if leave is not None:                          # the whole page has come in before it goes again
            room = max(0.1, leave - 0.2 - come)
            quick = max(0.08, min(0.4, (leave - come) * 0.4, room))
            gap = min(0.05, max(0.0, room - quick) / max(1, last - first))
        X.tw(f'tl.fromTo("{s} .np-card[data-p=\'{page}\']", {{opacity:0, y:{S.vm(X, 4):.0f}}}, {{opacity:1, y:0, duration:{quick:.3f}, stagger:{gap:.3f}, ease:"expo.out", immediateRender:false}}, {come:.3f});')
        for k in range(first, last + 1):
            said = max(times[k], come + 0.12)
            card = f"{s} .np-card[data-i=\'{k}\']"
            X.tw(f'tl.set("{card} .np-v", {{opacity:0}}, {t:.3f});')
            X.tw(f'tl.set("{card} .np-l", {{opacity:0.55}}, {t:.3f});')
            X.tw(f'tl.set("{card} .np-r b", {{scaleX:0}}, {t:.3f});')
            X.tw(f'tl.to("{card} .np-v", {{opacity:1, duration:0.12}}, {said - 0.12:.3f});')
            X.tw(f'tl.to("{card} .np-l", {{opacity:1, duration:0.2}}, {said - 0.12:.3f});')
            X.tw(f'tl.to("{card} .np-r b", {{scaleX:1, duration:0.55, ease:"expo.out"}}, {said - 0.12:.3f});')
            X.tw(f'tl.set("{card} .np-v", {{color:"{accent}"}}, {t:.3f});')
            if k < last:                               # the next one is being read: this one steps back to the text colour
                X.tw(f'tl.to("{card} .np-v", {{color:"{fg}", duration:0.3}}, {max(times[k + 1] - 0.1, said + 0.05):.3f});')
            T2.counter(X, f"{card} .v", said - 0.12, nums[k][2], dur=0.6, sign=nums[k][1])
            X.tw(f'tl.to("{s} .np-tk .n[data-k=\'{k}\']", {{backgroundSize:"100% 0.14em", duration:0.35}}, {said - 0.1:.3f});')
            X.sfx(said - 0.12, "count")
        if leave is not None:
            X.tw(f'tl.to("{s} .np-card[data-p=\'{page}\']", {{opacity:0, y:-{S.vm(X, 3):.0f}, duration:0.18, ease:"power2.in"}}, {leave - 0.18:.3f});')
            come = leave


FX = {"number_pages": number_pages}
