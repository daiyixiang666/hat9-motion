"""柱状图生长 Bar Chart Grow (D2, Infographic Maker 2.6K / Clean Growth Chart 878; Mapal「Animate Infographics Like VOX」
34.6 万播放): baseline + gridlines draw first, bars grow out of the zero line staggered with their values counting,
the highlighted bar flips to the accent and pops, a growth chip lands on it.

Adapts to its input: 1–15+ bars (vertical; switches to horizontal ranking bars when there are many items or long
labels, or with "orient": "h"), negative values (bars hang below a zero line, in a muted colour), huge values (auto
万 / 亿 or K / M / B, "compact": "cn" | "en" | "none"), labels from 1 glyph to a phrase (font fitted, 2 lines max).
p: items [[label, value], ...] · unit · dec · hl (index, -1 = none) · title · note · growth · orient · compact
"""
from h9.aefx import _clip, captioned
import importlib.util, pathlib, re, sys
if "h9fx__fit" not in sys.modules:
    _s = importlib.util.spec_from_file_location("h9fx__fit", pathlib.Path(__file__).with_name("_fit.py"))
    sys.modules["h9fx__fit"] = importlib.util.module_from_spec(_s); _s.loader.exec_module(sys.modules["h9fx__fit"])
F = sys.modules["h9fx__fit"]
if "h9fx__ui" not in sys.modules:
    _s = importlib.util.spec_from_file_location("h9fx__ui", pathlib.Path(__file__).with_name("_ui.py"))
    sys.modules["h9fx__ui"] = importlib.util.module_from_spec(_s); _s.loader.exec_module(sys.modules["h9fx__ui"])
U = sys.modules["h9fx__ui"]
TIME = r"^\D{0,2}(?:1\d|20|')\d\d|\d+\s*(?:月|日|号|季|周|年|岁|天)|[Qq][1-4]|H[12]|季度|[去今前明后]年|上半年|下半年|年[初底前后]|以前|之前|原来|现在|如今|目前|月$|^(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)|^Day|^Week|^Before|^After|^Now"
FLIP = ' style="transform:scaleY(-1)"'             # the arrow of a fall


CSS_TALL = """
.fx .b9t { position:absolute; left:60px; top:296px; width:900px; font-family:var(--f-display); font-weight:900; line-height:1.18; color:var(--fg); }
.fx .b9t .fl { display:block; white-space:nowrap; }
.fx .b9n { position:absolute; left:60px; width:900px; font-family:var(--f-body); font-weight:600; line-height:1.4; color:var(--muted); white-space:nowrap; }
/* the pillar under the axis is ground, not length: at 35 % it never reads as part of the bar above it */
.fx .bc9 .bcf { position:absolute; opacity:.35; background:color-mix(in srgb, var(--fg) 26%, var(--bg)); }
.fx .bc9 .bcf.hl { background:color-mix(in srgb, var(--accent) 42%, var(--bg)); }
.fx .bc.bc9 { transform:none; }      /* here, not inline: transitions take inline transforms off to measure the settled chart */
.fx .bc.bc9 .bcl { color:var(--fg); font-weight:800; }
.fx .bc.bc9 .bcz { background:var(--fg); }
.fx .b9sky { position:absolute; bottom:0; background:color-mix(in srgb, var(--fg) 30%, var(--bg)); }
.fx .b9sky.hl { background:var(--accent); }
"""


def tall_head(X, p):
    """9:16 full frame: the title (≥ 72 px, up to two lines) and the note at the top → (html, y where the chart may start)."""
    html = ""
    y = 296.0
    title = str(p.get("title") or "")
    if title:
        ts, tl_ = F.fit(title, 900 / 10.8, 26, 10.4, 6.7, 2, 1.18)
        px = ts * 10.8
        html += f'<div class="b9t" style="font-size:{px:.0f}px">{F.lines_html(X, tl_)}</div>'
        y += px * 1.18 * len(tl_) + 12
    note = str(p.get("note") or "")
    if note:
        npx = min(44.0, 900 / max(F.em(note), 1))
        html += f'<div class="b9n" style="top:{y:.0f}px; font-size:{npx:.0f}px">{X.rich(note)}</div>'
        y += npx * 1.4 + 8
    return html, y


def skyline(items, hl, W, H, top=1512.0):
    """the same values again as side-by-side columns standing on the bottom edge (9:16: under the caption band, so the
    picture does not end above an empty third of the frame). No text."""
    n = len(items)
    big = max(abs(v) for _, v in items) or 1
    html = ""
    for i, (_, v) in enumerate(items):
        x0 = W * i / n + (3 if i else 0)
        w = W / n - (3 if i else 0)
        h = max(8.0, (H - top) * abs(v) / big)
        html += f'<i class="b9sky{" hl" if i == hl else ""}" data-safe="ignore" style="left:{x0:.1f}px; width:{w:.1f}px; height:{h:.1f}px; transform-origin:50% 100%"></i>'
    return html


def bars(X, cid, t, d, p):
    items = []
    for row in p["items"]:
        if isinstance(row, dict):                      # {"label": …, "value": …} reads the same as ["label", value]
            row = (row.get("label", row.get("name", "")), row.get("value", 0))
        items.append((str(row[0]), float(row[1])))
    n = len(items)
    has_gr = False
    vals = [v for _, v in items]
    div, suf = F.compact(max(abs(v) for v in vals), p.get("compact", "cn"))
    unit = (suf + p.get("unit", "")) if div != 1 else p.get("unit", "")
    dec = int(p.get("dec", 1 if div != 1 or any(v != int(v) for v in vals) else 0))
    hl = int(p.get("hl", n - 1 if all(v >= 0 for v in vals) else -1))
    # how much it grew only makes sense from one time to another ("2022 → 2024"), not from one shop to the next
    dated = all(re.search(TIME, lb) for lb, _ in items)
    chip = 0 <= hl < n and items[hl][1] > 0 and items[0][1] > 0 and hl != 0 and n <= 10 and bool(p.get("growth", dated))
    lo, hi = None, None
    Wv, Hv = F.frame_vmin(X)
    max_lab = max(F.em(lb) for lb, _ in items)
    horiz = p.get("orient") == "h" or (p.get("orient") != "v" and (n > (7 if X.portrait else 10) or (max_lab > 4.5 and n > 4)))
    lo, hi = F.series_range(vals, 1.08 if horiz else 1.28)
    cw = min(120.0, Wv * 0.86); ch = min(62.0, Hv * 0.52) if not X.portrait else min(84.0, Hv * 0.42)
    if horiz: ch = min(Hv * (0.40 if X.portrait else 0.56), max(30.0, n * 7.5))
    # 9:16 full frame: title at the top, chart down to the caption band, picture on to the bottom edge
    tall = X.portrait and X.H >= 1900 and X.W >= 1000
    columns = tall and not horiz and min(vals) >= 0      # the bars stand on the baseline and their pillars run on past it to the bottom
    head = ""
    floor = ""
    box = ""
    base = 0.0
    if tall:
        X.css("fx-bars9", CSS_TALL)
        head, y_top = tall_head(X, p)
        y_end = 1296.0 if captioned(X, p) else 1346.0
        cw = 900 / 10.8
        if columns:
            base = y_end - 146
            hi = max(max(vals), 1e-9)
            lo = 0.0
            gap = 0.30 if n <= 6 else 0.20
            wpx = 900 / (n + (n - 1) * gap)
            vpx = min(132.0, wpx * 1.04 / max(F.em(max((f"{v / div:,.{dec}f}" for v in vals), key=F.em)) + 0.15 + 0.5 * F.em(unit), 1))
            y_top += 24 + vpx * 1.15 + (76 if chip else 0)
            ch = (base - y_top) / 10.8
        else:
            y_top += 40
            y_low = y_end - (0 if horiz else 70)
            ch = (y_low - y_top) / 10.8
            if horiz:
                ch = min(ch, n * 15.0)
            floor = skyline(items, hl, X.W, X.H)
        box = f"left:60px; top:{y_top:.0f}px; "
    X.css("fx-bars", """
.fx .bc { position:absolute; left:50%; top:52%; transform:translate(-50%,-50%); }
#root.v .fx .bc { top:43%; }
.fx .bc .bct { position:absolute; left:0; bottom:calc(100% + 4vmin); font:900 4.4vmin var(--f-display); color:var(--fg); white-space:nowrap; }
.fx .bc .bct small { font:500 2vmin var(--f-mono, monospace); color:var(--muted); margin-left:1.6vmin; letter-spacing:.06em; }
.fx .bc .bcg { position:absolute; background:color-mix(in srgb, var(--fg) 13%, transparent); }
.fx .bc .bcz { position:absolute; background:var(--fg); }
.fx .bc .bcb { position:absolute; background:color-mix(in srgb, var(--fg) 78%, var(--bg)); }
.fx .bc .bcb.neg { background:color-mix(in srgb, var(--fg) 40%, var(--bg)); }
.fx .bc .bcb.hl { background:var(--accent); }
.fx .bc .bcv { position:absolute; font-family:var(--f-num, var(--f-display)); font-weight:800; line-height:1; color:var(--fg); font-variant-numeric:tabular-nums; white-space:nowrap; }
.fx .bc .bcv small { font-size:.5em; margin-left:.15em; color:var(--muted); }
.fx .bc .bcv.hl { color:var(--accent); }
.fx .bc .bcl { position:absolute; font-family:var(--f-body); font-weight:700; line-height:1.15; color:var(--muted); }
.fx .bc .bcl .fl { display:block; white-space:nowrap; }
.fx .bc .bcgr { position:absolute; display:flex; align-items:center; gap:.8vmin; white-space:nowrap; }
.fx .bc .bcgr b { font:900 3.4vmin var(--f-display); color:var(--bg); background:var(--accent); padding:.3vmin 1.3vmin; border-radius:.6vmin; }
.fx .bc .bcgr svg { width:4.4vmin; height:4.4vmin; overflow:visible; } .fx .bc .bcgr path { fill:none; stroke:var(--accent); stroke-width:3; stroke-linecap:round; stroke-linejoin:round; }
""")
    span = hi - lo
    zr = hi / span                                   # zero line: fraction from the top (vertical) / from the left is lo
    fmt = lambda v: f"{v / div:,.{dec}f}"
    vstr = max((fmt(v) for v in vals), key=F.em) + unit
    html, tw = [], []
    if not horiz:
        gap = 0.42 if n <= 6 else 0.28 if n <= 10 else 0.18
        w = cw / (n + (n + 1) * gap)                 # bar width in vmin
        off = 1                                      # one gap before the first bar
        vs = min(4.6, w * 1.05 / max(F.em(vstr) * 0.95, 1))
        lab_size, _ = F.fit(max((lb for lb, _ in items), key=F.em), w * 1.25, 6, 2.6, 1.3, 2)
        if tall:
            if columns:
                gap = 0.30 if n <= 6 else 0.20
                w = cw / (n + (n - 1) * gap)
                off = 0
                vs = vpx / 10.8
            else:
                vs = min(7.0, w * 1.15 / max(F.em(vstr) * 0.95, 1))
            lab_w = w * (0.92 if columns else 1.25)     # on a pillar the label stays inside it
            lab_size = 5.2
            for lb, _ in items:
                one, _ = F.fit(lb, lab_w, 11.5, 5.2, 2.6, 2)
                lab_size = min(lab_size, one)
        html.append(f'<i class="bcz" style="left:0; right:0; top:{zr * 100:.2f}%; height:.4vmin; margin-top:-.2vmin"></i>')
        for k in (0.25, 0.5, 0.75):
            html.append(f'<i class="bcg" style="left:0; right:0; top:{k * 100:.0f}%; height:.15vmin"></i>')
        for i, (lb, v) in enumerate(items):
            x = gap * w * (i + off) + w * i
            h = abs(v) / span * 100
            cls = "hl" if i == hl else ("neg" if v < 0 else "")
            if columns:                              # the pillar under the baseline, down to the bottom edge; the label is printed on it
                html.append(f'<i class="bcf {cls}" data-safe="ignore" style="left:{x:.2f}vmin; width:{w:.2f}vmin; top:100%; height:{X.H - base:.0f}px"></i>')
            pos = f"bottom:{(1 - zr) * 100:.2f}%" if v >= 0 else f"top:{zr * 100:.2f}%"
            org = "50% 100%" if v >= 0 else "50% 0%"
            html.append(f'<i class="bcb {cls}" data-i="{i}" style="left:{x:.2f}vmin; width:{w:.2f}vmin; {pos}; height:{h:.2f}%; transform-origin:{org}; border-radius:{".6vmin .6vmin 0 0" if v >= 0 else "0 0 .6vmin .6vmin"}"></i>')
            vpos = (f"bottom:calc({(1 - zr) * 100 + h:.2f}% + 1vmin)" if v >= 0 else f"top:calc({zr * 100 + h:.2f}% + 1vmin)")
            html.append(f'<div class="bcv {"hl" if i == hl else ""}" data-i="{i}" style="left:{x + w / 2:.2f}vmin; transform:translateX(-50%); {vpos}; font-size:{vs:.2f}vmin"><span class="n">0</span><small>{X.rich(unit)}</small></div>')
            if tall:
                _, ll = F.fit(lb, lab_w, 11.5, lab_size, 2.0, 2)
            else:
                _, ll = F.fit(lb, w * 1.25, 6, lab_size, lab_size, 2)
            html.append(f'<div class="bcl" data-i="{i}" style="left:{x + w / 2:.2f}vmin; transform:translateX(-50%); top:calc(100% + 1.6vmin); font-size:{lab_size:.2f}vmin; text-align:center">{F.lines_html(X, ll)}</div>')
        if chip:
            pct = (items[hl][1] / items[0][1] - 1) * 100
            grow = p.get("growth") or f"{'+' if pct >= 0 else ''}{pct:.0f}%"      # a fall read "+-14%"
            falls = str(grow).strip().startswith(("-", "−")) or (not p.get("growth") and pct < 0)
            xh = gap * w * (hl + off) + w * hl + w / 2
            hh = items[hl][1] / span * 100
            html.append(f'<div class="bcgr" style="left:{xh:.2f}vmin; transform:translateX(-50%); bottom:calc({(1 - zr) * 100 + hh:.2f}% + {vs + 2.2:.2f}vmin)"><b>{X.rich(grow)}</b>'
                        f'<svg viewBox="0 0 40 40"{FLIP if falls else ""}><path d="M4 34 C 14 30, 26 20, 34 6 M34 6 l-9 2 M34 6 l-1 9"/></svg></div>')
            has_gr = True
        grow_axis = "scaleY"
    else:
        rh = ch / n
        big = 5.4 if tall else 3.2                   # largest label / value size, vmin
        lab_w = min(cw * (0.36 if tall else 0.3), max(F.em(lb) for lb, _ in items) * min(big, rh * 0.5) + 1)
        lab_size = min(big, rh * 0.5, (lab_w - 1) / max(max_lab, 1))
        track = cw - lab_w - 2
        vs = min(big, rh * 0.55)
        val_w = F.em(vstr) * vs + 1.5
        track -= val_w
        zx = -lo / span                               # zero line from the left of the track
        x0 = lab_w + 2
        html.append(f'<i class="bcz" style="left:{x0 + zx * track:.2f}vmin; top:0; bottom:0; width:.35vmin"></i>')
        for i, (lb, v) in enumerate(items):
            y = rh * i + rh * 0.15
            bh = rh * 0.7
            w = abs(v) / span * track
            cls = "hl" if i == hl else ("neg" if v < 0 else "")
            left = x0 + zx * track - (w if v < 0 else 0)
            html.append(f'<i class="bcb {cls}" data-i="{i}" style="left:{left:.2f}vmin; width:{w:.2f}vmin; top:{y:.2f}vmin; height:{bh:.2f}vmin; transform-origin:{"100% 50%" if v < 0 else "0 50%"}; border-radius:{"0 .5vmin .5vmin 0" if v >= 0 else ".5vmin 0 0 .5vmin"}"></i>')
            vx = (left + w + 1) if v >= 0 else (x0 + zx * track + 1)      # negatives: value sits on the empty positive side
            tr = ""
            html.append(f'<div class="bcv {"hl" if i == hl else ""}" data-i="{i}" style="left:{vx:.2f}vmin; {tr} top:{y + bh / 2 - vs / 2:.2f}vmin; font-size:{vs:.2f}vmin"><span class="n">0</span><small>{X.rich(unit)}</small></div>')
            html.append(f'<div class="bcl" data-i="{i}" style="right:calc(100% - {lab_w:.2f}vmin); top:{y + bh / 2 - lab_size * 0.58:.2f}vmin; font-size:{lab_size:.2f}vmin; text-align:right"><span class="fl">{X.rich(lb)}</span></div>')
        grow_axis = "scaleX"
    X.used_text.update("0123456789.,+-%" + unit)
    title = "" if tall else f'<div class="bct">{X.rich(p.get("title", ""))}<small>{X.rich(p.get("note", ""))}</small></div>'
    inner = (f'{floor}{head}<div class="bc{" bc9" if tall else ""}" style="{box}width:{cw:.2f}vmin; height:{ch:.2f}vmin">{title}'
             + "".join(html) + '</div>')
    _clip(X, cid, t, d, inner, p)
    s = f"#{cid}"
    if tall:
        if head:
            X.tw(f'tl.from("{s} .b9t .fl, {s} .b9n", {{x:-30, opacity:0, duration:0.5, ease:"expo.out", stagger:0.06}}, {t:.3f});')
        if columns:
            X.tw(f'tl.from("{s} .bcf", {{yPercent:101, duration:0.5, ease:"expo.out", stagger:0.05}}, {t + 0.02:.3f});')
        else:
            X.tw(f'tl.from("{s} .b9sky", {{scaleY:0, duration:0.6, ease:"power3.out", stagger:0.04}}, {t + 0.4:.3f});')
    else:
        X.tw(f'tl.from("{s} .bct", {{x:-30, opacity:0, duration:0.5, ease:"expo.out"}}, {t:.3f});')
    X.tw(f'tl.from("{s} .bcz", {{{"scaleX" if not horiz else "scaleY"}:0, duration:0.45, ease:"expo.inOut"}}, {t + 0.1:.3f});')
    X.tw(f'tl.from("{s} .bcg", {{scaleX:0, transformOrigin:"0 50%", duration:0.5, ease:"expo.out", stagger:0.06}}, {t + 0.2:.3f});')
    st = min(0.22, max(0.05, (d - 1.6) / max(n, 1)))
    gd = 0.75 if n <= 8 else 0.55
    fj = F.js_fmt(dec)
    T = [t + 0.4 + i * st for i in range(n)]
    told = all(X.spoken_at(lb, t, t + d) is not None for lb, _ in items)         # the voice goes through them one by one: so do the bars
    if told:
        T = U.follow(X, [lb for lb, _ in items], t, d, T)
        for i in range(n):
            T[i] = min(T[i], t + d - 1.5 - (n - 1 - i) * st)
        X.tw(f'tl.from("{s} .bcl", {{opacity:0, duration:0.35, ease:"power2.out", stagger:0.05}}, {t + 0.3:.3f});')
    for i, (lb, v) in enumerate(items):
        ti = T[i]
        X.tw(f'tl.from("{s} .bcb[data-i=\'{i}\']", {{{grow_axis}:0, duration:{gd}, ease:"power3.out"}}, {ti:.3f});')
        shown = f"{s} .bcv[data-i='{i}']" + ("" if told else f", {s} .bcl[data-i='{i}']")
        X.tw(f'tl.from("{shown}", {{opacity:0, duration:0.35, ease:"power2.out"}}, {ti:.3f});')
        X.tw(f'(()=>{{const o={{v:0}}, el=document.querySelector("{s} .bcv[data-i=\'{i}\'] .n"), f={fj}; tl.to(o, {{v:{v / div}, duration:{gd}, ease:"power3.out", onUpdate:()=>{{el.textContent=f(o.v);}}}}, {ti:.3f});}})();')
        if n <= 8 or i % 2 == 0: X.sfx(ti, "tick")
    th = T[-1] + gd + 0.05
    if 0 <= hl < n:
        ax2 = "scaleX" if not horiz else "scaleY"
        X.tw(f'tl.to("{s} .bcb.hl", {{keyframes:[{{{ax2}:1.08, duration:0.12}}, {{{ax2}:1, duration:0.3, ease:"back.out(3)"}}]}}, {th:.3f});')
        X.sfx(th + 0.1, "hit")
    if has_gr:      # no badge, no tween (it was a GSAP "target not found")
        X.tw(f'tl.from("{s} .bcgr", {{scale:0, transformOrigin:"50% 100%", duration:0.4, ease:"back.out(2.5)"}}, {th + 0.1:.3f});')


FX = {"bars": bars}
