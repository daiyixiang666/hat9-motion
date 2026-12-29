"""等待 / 加载 Loading (S14 · 「AI 正在生成……」; 教程录屏里的等待、渲染进度):
a status card fills the wait — the progress bar eases forward with two believable stalls, the percentage counts,
status lines tick through (each turns into a check), typing dots pulse, and at the end it lands on 100 % with a
done state. Everything is stretched to the beat, so a 1 s blip and an 8 s render both read naturally.

Adapts: 1–8 s+; label from a word to a sentence (fitted); 0–6 status steps (shown one after another, the list
scrolls when there are more than fit); style bar | ring.
p: label · steps [text] · done (final word, default 完成) · style bar | ring
"""
from h9.aefx import _clip
import importlib.util, pathlib, sys


def _load(name):
    key = f"h9fx_{name}"
    if key not in sys.modules:
        s = importlib.util.spec_from_file_location(key, pathlib.Path(__file__).with_name(f"{name}.py"))
        sys.modules[key] = importlib.util.module_from_spec(s); s.loader.exec_module(sys.modules[key])
    return sys.modules[key]


F, P = _load("_fit"), _load("_pace")


def loading(X, cid, t, d, p):
    Wv, Hv = F.frame_vmin(X)
    cw = min(98.0, Wv * 0.84)
    style = p.get("style", "bar")
    ring = 27.0                                       # the ring stands at the right end of the card, its number inside
    ls, ll = F.fit(p.get("label", "正在生成"), cw - 13 - (9 + ring + 4 if style == "ring" else 29), 8, 5.4, 2.6, 1)   # room for the dots and the % counter
    steps = [str(x) for x in (p.get("steps") or [])][:6]
    ss = min([3.5] + [F.fit(x, cw - 13 - 5.4 - (ring + 4 if style == "ring" else 0), 5, 3.5, 2.2, 1)[0] for x in steps])
    X.css("fx-p5lo", """
.fx .p5lo { position:relative; padding:6vmin 6.5vmin; border-radius:3.6vmin; background:var(--card); color:var(--card-fg, var(--fg));
  box-shadow:0 0 0 .2vmin color-mix(in srgb, var(--fg) 14%, transparent), 0 3vmin 8vmin rgba(0,0,0,.25); }
.fx .p5lo .hd { display:flex; align-items:center; gap:2.4vmin; font-family:var(--f-display); font-weight:800; white-space:nowrap; min-width:0; }
.fx .p5lo .hd > span:first-child { min-width:0; overflow:hidden; text-overflow:ellipsis; }
.fx .p5lo .hd .dots i { display:inline-block; width:1.3vmin; height:1.3vmin; margin-left:.8vmin; border-radius:50%; background:currentColor; }
.fx .p5lo .pc { margin-left:auto; font:800 5.6vmin/1 var(--f-num, var(--f-mono, monospace)); font-variant-numeric:tabular-nums; }
.fx .p5lo .tr { margin-top:4vmin; height:2.4vmin; border-radius:1.2vmin; background:color-mix(in srgb, var(--fg) 12%, transparent); overflow:hidden; }
.fx .p5lo .tr b { display:block; height:100%; width:100%; background:var(--accent); transform-origin:0 50%; border-radius:1.2vmin; }
.fx .p5lo .rg { position:absolute; right:6.5vmin; top:50%; width:27vmin; height:27vmin; margin-top:-13.5vmin; }
.fx .p5lo .rg svg { width:100%; height:100%; display:block; } .fx .p5lo .rg .pc { position:absolute; inset:0; display:grid; place-items:center; margin:0; }
.fx .p5lo.p5ring { min-height:36vmin; display:flex; flex-direction:column; justify-content:center; box-sizing:border-box; }
.fx .p5lo .rg circle { fill:none; stroke-width:7; } .fx .p5lo .rg .bk { stroke:color-mix(in srgb, var(--fg) 12%, transparent); } .fx .p5lo .rg .fg { stroke:var(--accent); stroke-linecap:round; }
.fx .p5lo .st { margin-top:4vmin; display:grid; gap:1.8vmin; height:var(--sh); overflow:hidden; }
.fx .p5lo .st div { display:flex; align-items:center; gap:2vmin; height:1.5em; font:600 var(--ss)/1.5 var(--f-body); white-space:nowrap; opacity:.35; }
.fx .p5lo .st div i { position:relative; width:3.3vmin; height:3.3vmin; border-radius:50%; border:.4vmin solid currentColor; box-sizing:border-box; flex:none; }
.fx .p5lo .st div i svg { position:absolute; inset:-.4vmin; width:3.3vmin; height:3.3vmin; opacity:0; } .fx .p5lo .st div i path { fill:none; stroke:var(--card); stroke-width:3.2; stroke-linecap:round; stroke-linejoin:round; }
.fx .p5lo .ok { position:absolute; right:6vmin; top:-3.4vmin; font:800 3.4vmin/1.3 var(--f-body); background:var(--accent); color:var(--bg); padding:1.1vmin 2.8vmin; border-radius:9vmin; opacity:0; }
""")
    vis = min(len(steps), 4)
    gap = 1.8
    row = ss * 1.5
    sh = vis * row + max(vis - 1, 0) * gap + 0.4
    meter = ('<div class="tr"><b></b></div>' if style == "bar" else
             '<div class="rg"><svg viewBox="0 0 100 100"><circle class="bk" cx="50" cy="50" r="45"/><circle class="fg" cx="50" cy="50" r="45" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100" transform="rotate(-90 50 50)"/></svg><span class="pc">0%</span></div>')
    tick = '<svg viewBox="0 0 24 24"><path d="M6.5 12.5l3.8 3.8 7.4-8"/></svg>'
    st = (f'<div class="st" style="--sh:{sh:.1f}vmin; --ss:{ss:.2f}vmin">' + "".join(f'<div><i>{tick}</i>{X.rich(x)}</div>' for x in steps) + "</div>") if steps else ""
    X.used_text.update("0123456789%✓")
    inner = (f'<div class="p5lo {"p5ring" if style != "bar" else ""}" style="width:{cw:.1f}vmin"><div class="hd" style="font-size:{ls:.2f}vmin"><span>{X.rich(ll[0])}</span><span class="dots"><i></i><i></i><i></i></span>'
             + ('<span class="pc">0%</span>' if style == "bar" else "") + f'</div>{meter}{st}<div class="ok">✓ {X.rich(p.get("done", "完成"))}</div></div>')
    _clip(X, cid, t, d, inner, p)
    s = f"#{cid}"
    hold = min(0.9, d * 0.26)                     # 100 % and the done mark stay on screen this long
    run = max(0.5, d - 0.15 - hold)
    # progress with two stalls: 0→38 % (fast), stall, →71 %, stall, →100 %
    marks = [(0.0, 0), (0.28, 38), (0.42, 41), (0.66, 71), (0.8, 74), (1.0, 100)]
    for (fa, va), (fb, vb) in zip(marks, marks[1:]):
        a, dd = t + 0.15 + fa * run, (fb - fa) * run
        if style == "bar": X.tw(f'tl.fromTo("{s} .p5lo .tr b", {{scaleX:{va / 100:.3f}}}, {{scaleX:{vb / 100:.3f}, duration:{dd:.3f}, ease:"power1.inOut", immediateRender:{"true" if fa == 0 else "false"}}}, {a:.3f});')
        else: X.tw(f'tl.fromTo("{s} .p5lo .rg .fg", {{strokeDashoffset:{100 - va}}}, {{strokeDashoffset:{100 - vb}, duration:{dd:.3f}, ease:"power1.inOut", immediateRender:{"true" if fa == 0 else "false"}}}, {a:.3f});')
        X.tw(f'(()=>{{const o={{v:{va}}}, el=document.querySelector("{s} .p5lo .pc"); tl.to(o, {{v:{vb}, duration:{dd:.3f}, ease:"power1.inOut", onUpdate:()=>{{el.textContent=Math.round(o.v)+"%";}}}}, {a:.3f});}})();')
    X.tw(f'tl.to("{s} .p5lo .dots i", {{y:"-1.1vmin", duration:0.22, ease:"sine.inOut", yoyo:true, repeat:{max(1, int(run / 0.22)) | 1}, stagger:0.1}}, {t + 0.1:.3f});')
    X.tw(f'tl.from("{s} .p5lo", {{y:40, opacity:0, scale:0.96, duration:0.45, ease:"expo.out"}}, {t:.3f});')
    each = run / max(len(steps), 1)
    for k in range(len(steps)):
        tk = t + 0.2 + each * (k + 0.6)
        X.tw(f'tl.to("{s} .p5lo .st div:nth-child({k + 1})", {{opacity:1, duration:0.15}}, {tk:.3f});')
        # each line is ticked off while it stands in view; the last one with the 100 %
        tick_at = min(tk + run / max(len(steps), 1) * 0.55, t + d - hold)
        X.tw(f'tl.set("{s} .p5lo .st div:nth-child({k + 1}) i", {{background:"currentColor"}}, {tick_at:.3f});')
        X.tw(f'tl.set("{s} .p5lo .st div:nth-child({k + 1}) i svg", {{opacity:1}}, {tick_at:.3f});')
        if k >= vis:
            up = (row + gap) * (k - vis + 1)             # the place it goes to, not a step from wherever it is
            X.tw(f'tl.to("{s} .p5lo .st div", {{y:"{-up:.2f}vmin", duration:{min(0.25, each):.3f}, ease:"power2.out"}}, {tk - 0.1:.3f});')
        X.sfx(tk, "tick", 0.2)
    X.tw(f'tl.fromTo("{s} .p5lo .ok", {{opacity:0, y:8}}, {{opacity:1, y:0, duration:0.3, ease:"back.out(2)", immediateRender:false}}, {t + d - hold:.3f});')
    X.sfx(t + d - hold, "bell", 0.35)


FX = {"loading": loading}
