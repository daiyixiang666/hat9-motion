"""环形占比 Donut / Proportion Ring (D3, Envato Popular「Infographic Pie Chart 250+」; Move Shapes 环形图 17.6 万播放):
the ring sweeps to the share with a counter in the hole, the remainder stays a faint track, the label reads out.

Adapts: one share ("value": 0–100) or 2–6 segments ("segments": [[label, value], ...], any units — normalised;
each sweeps in turn with a legend), labels from a word to a sentence (fitted), the centre number shrinks for
long figures. p: value | segments · text · sub · center (override the centre text) · dec
"""
from h9.aefx import _clip, captioned
import importlib.util, pathlib, sys
if "h9fx__fit" not in sys.modules:
    _s = importlib.util.spec_from_file_location("h9fx__fit", pathlib.Path(__file__).with_name("_fit.py"))
    sys.modules["h9fx__fit"] = importlib.util.module_from_spec(_s); _s.loader.exec_module(sys.modules["h9fx__fit"])
F = sys.modules["h9fx__fit"]
SEG = ["var(--accent)", "var(--fg)", "color-mix(in srgb, var(--accent) 45%, var(--bg))", "color-mix(in srgb, var(--fg) 45%, var(--bg))",
       "color-mix(in srgb, var(--accent) 70%, var(--fg))", "color-mix(in srgb, var(--fg) 22%, var(--bg))"]


CSS_TALL = """
.fx .dn9 { position:absolute; inset:0; }
.fx .dn9 .d9t { position:absolute; left:60px; width:900px; font-family:var(--f-display); font-weight:900; line-height:1.18; color:var(--fg); }
.fx .dn9 .d9t .fl { display:block; white-space:nowrap; }
.fx .dn9 .d9s { position:absolute; left:60px; width:900px; font-family:var(--f-body); font-weight:600; line-height:1.4; color:var(--muted); white-space:nowrap; }
.fx .dn9 .dnr { position:absolute; }
.fx .dn9 .dnr svg { width:100%; height:100%; transform:rotate(-90deg); overflow:visible; }
.fx .dn9 .dntr { fill:none; stroke:color-mix(in srgb, var(--fg) 12%, transparent); }
.fx .dn9 .dna { fill:none; stroke-linecap:butt; }
.fx .dn9 .dnc { position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center; }
.fx .dn9 .dnc b.num9 { font-family:var(--f-num, var(--f-display)); font-weight:900; line-height:1; color:var(--fg); font-variant-numeric:tabular-nums; letter-spacing:-.02em; white-space:nowrap; }
.fx .dn9 .dnc b.num9 small { font-size:.45em; color:var(--accent); margin-left:.1em; }
.fx .dn9 .dnlg { display:grid; column-gap:44px; row-gap:8px; }
.fx .dn9 .dnlg div { display:flex; align-items:center; gap:14px; font-family:var(--f-body); font-weight:800; line-height:1.25; color:var(--fg); white-space:nowrap; }
.fx .dn9 .dnlg div i { width:26px; height:26px; flex:none; }
.fx .dn9 .dnlg div b { font-family:var(--f-num, var(--f-display)); margin-left:auto; padding-left:20px; }
.fx .dn9 .d9f { position:absolute; bottom:0; }
"""


def donut_tall(X, cid, t, d, p, segs, dec):
    """9:16 full frame: the title at the top, the ring as wide as the space above the caption allows with the figure (and
    a short legend) in its hole, and the same shares again as full-bleed blocks standing on the bottom edge, so the
    picture runs to the bottom of the frame. The blocks grow with the ring's arcs."""
    X.css("fx-donut9", CSS_TALL)
    W, H = X.W, X.H
    y1 = 1296 if captioned(X, p) else 1346
    html = ""
    y = 296.0
    text = p.get("text", segs[0][0])
    if text:
        ts, tl_ = F.fit(text, 900 / 10.8, 34, 10.8, 6.6, 2 if len(str(text)) < 22 else 3, 1.18)
        px = ts * 10.8
        html += f'<div class="d9t" style="top:{y:.0f}px; font-size:{px:.0f}px">{F.lines_html(X, tl_)}</div>'
        y += px * 1.18 * len(tl_) + 14
    sub_ = str(p.get("sub") or "")
    if sub_:
        spx = min(46.0, 900 / max(F.em(sub_), 1))
        html += f'<div class="d9s" style="top:{y:.0f}px; font-size:{spx:.0f}px">{X.rich(sub_)}</div>'
        y += spx * 1.4 + 10
    y += 26
    n = len(segs)
    rows = 0 if n == 1 else (n if n <= 3 else (n + 1) // 2)
    below = n > 3                                   # up to three rows sit in the hole, more go under the ring in two columns
    lg_h = rows * 63.0 + 20 if below else 0.0
    ring = min(940.0, y1 - y - lg_h)
    rx = (W - ring) / 2
    stroke = 10.0
    hole = ring * (44 - stroke / 2) * 2 / 100
    ctext = p.get("center")
    numstr = ctext or f"{segs[0][1]:.{dec}f}%"
    share = 0.86 if rows == 0 or below else 0.74     # with rows under it the figure sits higher, where the hole is narrower
    npx = min(300.0, hole * share / max(F.em(numstr), 1))
    lg = ""
    if n > 1:
        longest = max(F.em(a) for a, _ in segs)
        cell = hole * 0.80 if not below else 440.0
        lpx = max(28.0, min(46.0, (cell - 160) / max(longest, 1)))
        cols = 2 if below else 1
        for i, (a, b) in enumerate(segs):
            lg += f'<div style="font-size:{lpx:.0f}px"><i style="background:{SEG[i % len(SEG)]}"></i>{X.rich(a)}<b>{b:.{dec}f}%</b></div>'
        if below:
            lg = f'<div class="dnlg" style="position:absolute; left:60px; width:900px; top:{y + ring + 20:.0f}px; grid-template-columns:repeat({cols}, 1fr)">{lg}</div>'
        else:
            lg = f'<div class="dnlg" style="margin-top:22px">{lg}</div>'
    C = 2 * 3.14159265 * 44
    arcs = ""
    acc = 0.0
    floor = ""
    fy = 1556.0                                    # below the page's two source lines; data-safe="ignore": plain blocks — a transition must not take them for the chart
    for i, (lab, v) in enumerate(segs):
        arcs += (f'<circle class="dna" data-i="{i}" cx="50" cy="50" r="44" style="stroke:{SEG[i % len(SEG)]}; stroke-width:{stroke}" '
                 f'stroke-dasharray="{C * v / 100:.2f} {C:.2f}" stroke-dashoffset="{-C * acc / 100:.2f}"/>')
        gap = 5 if acc > 0 else 0
        floor += (f'<i class="d9f" data-safe="ignore" data-i="{i}" style="left:{W * acc / 100 + gap:.1f}px; width:{max(3.0, W * v / 100 - gap):.1f}px; top:{fy:.0f}px; '
                  f'background:{SEG[i % len(SEG)]}; transform-origin:50% 100%"></i>')
        acc += v
    if acc < 99.9:                                 # one share: the rest of the floor is the ring's faint track
        floor += (f'<i class="d9f rest" data-safe="ignore" style="left:{W * acc / 100 + 5:.1f}px; right:0; top:{fy:.0f}px; '
                  f'background:color-mix(in srgb, var(--fg) 18%, var(--bg)); transform-origin:50% 100%"></i>')
    X.used_text.update("0123456789.%")
    if ctext:
        cen = f'<b class="num9" style="font-size:{npx:.0f}px">{X.rich(ctext)}</b>'
    else:
        cen = f'<b class="num9" style="font-size:{npx:.0f}px"><span class="n">0</span><small>%</small></b>'
    html += (f'<div class="dnr" style="left:{rx:.0f}px; top:{y:.0f}px; width:{ring:.0f}px; height:{ring:.0f}px"><svg viewBox="0 0 100 100">'
             f'<circle class="dntr" cx="50" cy="50" r="44" style="stroke-width:{stroke}"/>{arcs}</svg><div class="dnc">{cen}{"" if below else lg}</div></div>')
    if below:
        html += lg
    _clip(X, cid, t, d, f'<div class="dn9">{floor}{html}</div>', p)
    s = f"#{cid}"
    X.tw(f'tl.from("{s} .dnr", {{scale:0.7, opacity:0, rotation:-30, duration:0.6, ease:"expo.out"}}, {t:.3f});')
    per = min(1.2, max(0.35, (d - 1.4) / n))
    for i, (lab, v) in enumerate(segs):
        ti = t + 0.3 + i * per * 0.8
        X.tw(f'tl.from("{s} .dna[data-i=\'{i}\']", {{strokeDasharray:"0 {C:.2f}", duration:{per:.2f}, ease:"power3.inOut"}}, {ti:.3f});')
        X.tw(f'tl.from("{s} .d9f[data-i=\'{i}\']", {{scaleY:0, duration:{per:.2f}, ease:"power3.inOut"}}, {ti:.3f});')
    if acc < 99.9:
        X.tw(f'tl.from("{s} .d9f.rest", {{scaleY:0, duration:{per:.2f}, ease:"power3.inOut"}}, {t + 0.45:.3f});')
    if not ctext:
        X.tw(f'(()=>{{const o={{v:0}}, el=document.querySelector("{s} .n"); tl.to(o, {{v:{segs[0][1]}, duration:{per:.2f}, ease:"power3.inOut", onUpdate:()=>{{el.textContent=o.v.toFixed({dec});}}}}, {t + 0.3:.3f});}})();')
    X.tw(f'tl.from("{s} .d9t .fl", {{x:40, opacity:0, duration:0.5, ease:"expo.out", stagger:0.06}}, {t + 0.1:.3f});')
    X.tw(f'tl.from("{s} .d9s, {s} .dnlg div", {{x:40, opacity:0, duration:0.45, ease:"expo.out", stagger:0.08}}, {t + 0.35:.3f});')
    end = t + 0.3 + per + (n - 1) * per * 0.8
    X.tw(f'tl.to("{s} .dnr", {{keyframes:[{{scale:1.04, duration:0.12}}, {{scale:1, duration:0.35, ease:"back.out(3)"}}]}}, {end:.3f});')
    if t + d - end > 0.9:                          # a slow push keeps the held picture alive
        X.tw(f'tl.fromTo("{s} .dnr", {{scale:1}}, {{scale:1.025, duration:{t + d - end - 0.5:.3f}, ease:"sine.inOut", immediateRender:false}}, {end + 0.5:.3f});')
    X.sfx(t + 0.3, "whoosh_soft")
    X.sfx(t + 0.3 + per, "hit")


def donut(X, cid, t, d, p):
    dec = int(p.get("dec", 1))
    if p.get("segments"):
        raw = [(str(a), max(0.0, float(b))) for a, b in p["segments"]][:6]
        tot = sum(b for _, b in raw) or 1
        segs = [(a, b / tot * 100) for a, b in raw]
    else:
        v = max(0.0, min(100.0, float(p["value"])))
        segs = [(p.get("text", ""), v)]
    if X.portrait and X.H >= 1900 and X.W >= 1000:
        return donut_tall(X, cid, t, d, p, segs, dec)
    main = segs[0][1]
    ctext = p.get("center")
    Wv, Hv = F.frame_vmin(X)
    ring = 46 if X.portrait else 52
    hole = ring * 0.6
    numstr = ctext or f"{main:.{dec}f}%"
    cs = min(12.0, hole * 0.92 / max(F.em(numstr), 1))
    tw = (Wv * 0.86) if X.portrait else min(62.0, Wv - ring - 30)
    ts, tl_ = F.fit(p.get("text", segs[0][0]), tw, 18, 6.0, 3.0, 3)
    X.css("fx-donut", """
.fx .dn { display:flex; align-items:center; gap:7vmin; }
#root.v .fx .dn { flex-direction:column; gap:4vmin; margin-top:-26vmin; }
.fx .dn .dnr { position:relative; flex:none; }
.fx .dn svg { width:100%; height:100%; transform:rotate(-90deg); overflow:visible; }
.fx .dn .dntr { fill:none; stroke:color-mix(in srgb, var(--fg) 12%, transparent); stroke-width:13; }
.fx .dn .dna { fill:none; stroke-width:13; stroke-linecap:butt; }
.fx .dn .dnc { position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center; }
.fx .dn .dnc b { font-family:var(--f-num, var(--f-display)); font-weight:900; line-height:1; color:var(--fg); font-variant-numeric:tabular-nums; letter-spacing:-.02em; white-space:nowrap; }
.fx .dn .dnc b small { font-size:.45em; color:var(--accent); margin-left:.1em; }
.fx .dn .dnt strong { display:block; font-family:var(--f-display); font-weight:900; line-height:1.18; color:var(--fg); }
.fx .dn .dnt strong .fl { display:block; white-space:nowrap; }
.fx .dn .dnt > span { display:block; margin-top:2vmin; font:500 2.6vmin/1.5 var(--f-body); color:var(--muted); }
.fx .dn .dnt i.sw { display:inline-block; width:2.2vmin; height:2.2vmin; margin-right:1.2vmin; vertical-align:-.2vmin; }
.fx .dn .dnlg { margin-top:2.4vmin; display:grid; gap:1.1vmin; }
.fx .dn .dnlg div { display:flex; align-items:center; gap:1.2vmin; font:700 2.8vmin var(--f-body); color:var(--fg); white-space:nowrap; }
.fx .dn .dnlg div i { width:2vmin; height:2vmin; flex:none; } .fx .dn .dnlg div b { font-family:var(--f-num, var(--f-display)); margin-left:auto; padding-left:2vmin; }
#root.v .fx .dn .dnt { text-align:center; } #root.v .fx .dn .dnlg { justify-items:center; }
""")
    C = 2 * 3.14159265 * 40
    arcs, acc = [], 0.0
    for i, (lab, v) in enumerate(segs):
        arcs.append(f'<circle class="dna" data-i="{i}" cx="50" cy="50" r="40" style="stroke:{SEG[i % len(SEG)]}" stroke-dasharray="{C * v / 100:.2f} {C:.2f}" stroke-dashoffset="{-C * acc / 100:.2f}"/>')
        acc += v
    legend = ""
    if len(segs) > 1:
        legend = '<div class="dnlg">' + "".join(f'<div><i style="background:{SEG[i % len(SEG)]}"></i>{X.rich(a)}<b>{b:.{dec}f}%</b></div>' for i, (a, b) in enumerate(segs)) + "</div>"
    X.used_text.update("0123456789.%")
    cen = f'<b style="font-size:{cs:.2f}vmin">{X.rich(ctext)}</b>' if ctext else f'<b style="font-size:{cs:.2f}vmin"><span class="n">0</span><small>%</small></b>'
    sw = '<i class="sw" style="background:var(--accent)"></i>' if len(segs) == 1 else ""
    inner = (f'<div class="dn"><div class="dnr" style="width:{ring}vmin; height:{ring}vmin"><svg viewBox="0 0 100 100"><circle class="dntr" cx="50" cy="50" r="40"/>{"".join(arcs)}</svg>'
             f'<div class="dnc">{cen}</div></div>'
             f'<div class="dnt" style="max-width:{tw:.1f}vmin"><strong style="font-size:{ts:.2f}vmin">{sw}{F.lines_html(X, tl_)}</strong>'
             f'<span>{X.rich(p.get("sub", ""))}</span>{legend}</div></div>')
    _clip(X, cid, t, d, inner, p)
    s = f"#{cid}"
    X.tw(f'tl.from("{s} .dnr", {{scale:0.7, opacity:0, rotation:-30, duration:0.6, ease:"expo.out"}}, {t:.3f});')
    per = min(1.2, max(0.35, (d - 1.4) / len(segs)))
    for i, (lab, v) in enumerate(segs):
        ti = t + 0.3 + i * per * 0.8
        X.tw(f'tl.from("{s} .dna[data-i=\'{i}\']", {{strokeDasharray:"0 {C:.2f}", duration:{per:.2f}, ease:"power3.inOut"}}, {ti:.3f});')
    if not ctext:
        X.tw(f'(()=>{{const o={{v:0}}, el=document.querySelector("{s} .n"); tl.to(o, {{v:{main}, duration:{per:.2f}, ease:"power3.inOut", onUpdate:()=>{{el.textContent=o.v.toFixed({dec});}}}}, {t + 0.3:.3f});}})();')
    X.tw(f'tl.from("{s} .dnt strong", {{x:40, opacity:0, duration:0.5, ease:"expo.out"}}, {t + 0.7:.3f});')
    X.tw(f'tl.from("{s} .dnt > span, {s} .dnlg div", {{x:40, opacity:0, duration:0.45, ease:"expo.out", stagger:0.08}}, {t + 0.85:.3f});')
    X.tw(f'tl.to("{s} .dnr", {{keyframes:[{{scale:1.05, duration:0.12}}, {{scale:1, duration:0.35, ease:"back.out(3)"}}]}}, {t + 0.3 + per + (len(segs) - 1) * per * 0.8:.3f});')
    X.sfx(t + 0.3, "whoosh_soft"); X.sfx(t + 0.3 + per, "hit")


FX = {"donut": donut}
