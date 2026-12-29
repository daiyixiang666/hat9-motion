"""章节喘息 Chapter Breather (S07 · 第一章讲完，过渡到第二章; L04 章节进度; 所长林超 / 回形针 的章节页):
a 2–4 s rest between chapters — the finished chapter's title slides up and dims, its takeaways tick off with check
marks, the progress rail advances one segment, the giant chapter number rolls over (the old one in grey, the new one in
the accent colour) and the next title rises in. 16:9: the number stands at the right; 9:16: above the text, as tall as
the text leaves room for.

Adapts: 1–8 s (with < 2 s the recap is skipped and only the rail and the next title move); chapter titles from a word
to a phrase (fitted); 0–4 recap points; any chapter count 2–12 (rail segments).
p: done · next · n (index of the next chapter, 1-based) · total · recap [text]
"""
from h9.aefx import _clip, captioned
import importlib.util, pathlib, sys


def _load(name):
    key = f"h9fx_{name}"
    if key not in sys.modules:
        s = importlib.util.spec_from_file_location(key, pathlib.Path(__file__).with_name(f"{name}.py"))
        sys.modules[key] = importlib.util.module_from_spec(s); s.loader.exec_module(sys.modules[key])
    return sys.modules[key]


F, P = _load("_fit"), _load("_pace")


def chapter_breather(X, cid, t, d, p):
    Wv, Hv = F.frame_vmin(X)
    total = max(2, int(p.get("total", 3))); n = max(1, min(total, int(p.get("n", 2))))
    recap = [str(x) for x in (p.get("recap") or [])][:4] if d >= 2 else []
    pad = 7 if X.portrait else 14
    nf = 84 if n < 10 else 58                         # the giant number, font size in vmin
    bw = Wv * 0.77 if X.portrait else Wv - 2 * pad - 8 - nf * 0.64 * len(str(n))      # 9:16: beside the platform's buttons
    ds, dl = F.fit(p.get("done", ""), bw - 6, 7, 4.2, 2.4, 1) if p.get("done") else (0, [])
    ns, nl = F.fit(p.get("next", ""), bw, Hv * 0.24, 11 if X.portrait else 10, 3.6, 2)
    rs = min([3.5 if X.portrait else 3.2] + [F.fit(r, bw - 6, 5, 3.5 if X.portrait else 3.2, 2.2, 1)[0] for r in recap])
    top, low = 26.5, (116 if captioned(X, p) else 124)        # 9:16: from under the topic row to above the caption's shade
    if X.portrait:
        tall = (ds * 1.2 + 3 if dl else 0) + (len(recap) * max(3.6, rs * 1.25) + (len(recap) - 1) * 1.7 + 3 if recap else 0)
        tall += 1.1 + 3.6 + 3 + 3.8 + 3 + len(nl) * ns * 1.1
        room = min(56, low - top - tall - 4)
        nf = room / 0.92 if room >= 16 else 0
    before = str(n - 1) if n > 1 else ""
    X.css("fx-p5cb", """
.fx .p5cb { position:absolute; inset:0; display:flex; flex-direction:column; justify-content:center; padding:0 var(--pad); gap:3vmin; }
.fx .p5cb > * { flex:none; }
.fx .p5cb .dn { font-family:var(--f-body); font-weight:700; line-height:1.2; color:var(--muted); white-space:nowrap; display:flex; align-items:center; gap:1.4vmin; }
.fx .p5cb .dn s { text-decoration:none; position:relative; } .fx .p5cb .dn s::after { content:''; position:absolute; left:0; right:0; top:55%; height:.3vmin; background:currentColor; transform:scaleX(var(--k, 0)); transform-origin:0 50%; }
.fx .p5cb .rc { display:grid; gap:1.7vmin; } .fx .p5cb .rc div { display:flex; gap:1.7vmin; align-items:center; font:600 var(--rs, 3.2vmin)/1.25 var(--f-body); color:var(--fg); white-space:nowrap; }
.fx .p5cb .rc div i { width:3.6vmin; height:3.6vmin; border-radius:50%; background:var(--accent); color:var(--bg); display:grid; place-items:center; font-style:normal; font-size:2.3vmin; flex:none; }
.fx .p5cb .rail { display:flex; gap:1vmin; margin:1.8vmin 0; } .fx .p5cb .rail i { flex:1; height:1.1vmin; border-radius:.55vmin; background:color-mix(in srgb, var(--fg) 15%, transparent); position:relative; overflow:hidden; }
.fx .p5cb .rail i b { position:absolute; inset:0; background:var(--fg); transform-origin:0 50%; } .fx .p5cb .rail i.cur b { background:var(--accent); }
.fx .p5cb .no { font:900 3vmin/3.8vmin var(--f-mono, monospace); letter-spacing:.26em; color:var(--accent); height:3.8vmin; overflow:hidden; }
.fx .p5cb .no span { display:block; }
.fx .p5cb .nx { font-family:var(--f-display); font-weight:900; line-height:1.1; color:var(--fg); } .fx .p5cb .nx .fl { display:block; white-space:nowrap; overflow:hidden; }
.fx .p5cb .nx .fl > span { display:inline-block; }
.fx .p5cb .bn { font-family:var(--f-num, var(--f-display)); font-weight:900; font-size:var(--nf); line-height:.92; height:.92em; overflow:hidden; color:var(--accent); font-variant-numeric:lining-nums tabular-nums; }
.fx .p5cb .bn span { display:block; height:.92em; } .fx .p5cb .bn span:first-child { color:color-mix(in srgb, var(--fg) 24%, transparent); }
#root:not(.v) .fx .p5cb .bn { position:absolute; right:var(--pad); top:calc(50% - .46em); text-align:right; }
#root:not(.v) .fx .p5cb .rail { width:var(--bw); }
""")
    rail = "".join(f'<i class="{"cur" if k == n - 1 else ""}"><b style="transform:scaleX({1 if k < n - 1 else 0})"></b></i>' for k in range(total))
    X.used_text.update("0123456789CHAPTER ✓")
    edges = f"top:{top}vmin; bottom:{Hv - low:.1f}vmin; " if X.portrait else ""
    inner = (f'<div class="p5cb" style="{edges}--pad:{pad}vmin; --rs:{rs:.2f}vmin; --nf:{nf:.1f}vmin; --bw:{bw:.1f}vmin">'
             + (f'<div class="bn" data-safe="ignore" data-layout-allow-overflow><span>{before}</span><span>{n}</span></div>' if nf else "")
             + (f'<div class="dn" style="font-size:{ds:.2f}vmin"><span>✓</span><s>{X.rich(dl[0])}</s></div>' if dl else "")
             + ('<div class="rc">' + "".join(f"<div><i>✓</i>{X.rich(r)}</div>" for r in recap) + "</div>" if recap else "")
             + f'<div class="rail">{rail}</div><div class="no"><span>{f"CHAPTER {n - 1:02d}" if before else "&nbsp;"}</span><span>CHAPTER {n:02d}</span></div>'
             + f'<div class="nx" style="font-size:{ns:.2f}vmin">' + "".join(f'<span class="fl" data-layout-allow-overflow><span>{X.rich(l)}</span></span>' for l in P.fix_em(nl)) + "</div></div>")
    _clip(X, cid, t, d, inner, p)
    s = f"#{cid}"
    u = d / 4
    X.tw(f'tl.from("{s} .p5cb .dn", {{opacity:0, x:-20, duration:0.4, ease:"expo.out"}}, {t:.3f});')
    X.tw(f'tl.to("{s} .p5cb .dn s", {{"--k":1, duration:0.45, ease:"power2.inOut"}}, {t + 0.25:.3f});')
    if recap:
        X.tw(f'tl.from("{s} .p5cb .rc div", {{opacity:0, x:-14, duration:0.35, ease:"expo.out", stagger:{min(0.35, u / max(len(recap), 1)):.3f}}}, {t + 0.35:.3f});')
        X.tw(f'tl.from("{s} .p5cb .rc div i", {{scale:0, duration:0.3, ease:"back.out(3)", stagger:{min(0.35, u / max(len(recap), 1)):.3f}}}, {t + 0.45:.3f});')
    ta = t + (min(1.4, d * 0.4) if recap else min(0.5, d * 0.15))
    X.tw(f'tl.to("{s} .p5cb .rail i.cur b", {{scaleX:1, duration:{max(0.35, min(0.9, d * 0.25)):.2f}, ease:"power2.inOut"}}, {ta:.3f});')
    if nf:
        X.tw(f'tl.from("{s} .p5cb .bn", {{opacity:0, duration:0.35, ease:"none"}}, {t:.3f});')
        X.tw(f'tl.to("{s} .p5cb .bn span", {{yPercent:-100, duration:{min(0.75, d * 0.3):.2f}, ease:"expo.inOut"}}, {ta:.3f});')
    lift = min(0.7, d * 0.4)                         # a 1 s breather still lands its title inside the beat
    X.tw(f'tl.to("{s} .p5cb .no span", {{yPercent:-100, duration:{min(0.4, d * 0.25):.2f}, ease:"expo.inOut"}}, {ta + min(0.15, d * 0.05):.3f});')
    X.tw(f'tl.from("{s} .p5cb .nx .fl > span", {{yPercent:110, duration:{lift:.2f}, ease:"expo.out", stagger:0.08}}, {ta + min(0.25, d * 0.08):.3f});')
    if recap or dl: X.tw(f'tl.to("{s} .p5cb .dn, {s} .p5cb .rc", {{opacity:0.35, duration:0.5}}, {ta + 0.25:.3f});')
    P.push(X, f"{s} .p5cb", t, d, base=0.008, cap=0.05, origin="0% 50%")
    X.sfx(ta, "whoosh_soft", 0.3); X.sfx(ta + 0.25, "hit", 0.25)


FX = {"chapter_breather": chapter_breather}
