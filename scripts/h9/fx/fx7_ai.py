"""fx7 · AI 与智能体: what an AI tool does, drawn as neutral self-made surfaces (colours, fonts and radius from the
active style's tokens; never a real product's UI, logo or name).

agent_trace      an agent's run log: each tool call opens as a card, spins for its time, ticks, collapses to one line;
                 per-step elapsed time and a ticking total; the answer card grows out of the last row and streams in
gen_develop      an image "develops": coloured grain sampled from the picture's own palette over its blurred colour
                 masses recedes as a progress hairline runs; one light sweep on the last frames
placeholder_pop  a dashed, softly pulsing placeholder; on the cue it springs open (width / height / radius, ≤ 4 %
                 overshoot, never scale) into the real card — doc, image or table — and a check badge pops
voice_orb        a breathing orb whose size follows the real loudness envelope of a voice clip (or meta.voice);
                 three colour masses turn inside it; it calms and dims when the voice stops; never fake pulses
multi_cursor     one document, 2–5 labelled cursors working at once (typing, selecting, dragging a chip), tags lagging
                 4 frames, tiny trails and idle drift; all pause and the finished document gets one highlight sweep
seg_flood        a click seed on a photo; a fill floods out along the subject's real matte (geodesic distance field,
                 noise-perturbed, computed at build time from a matte PNG or a hand-given polygon); the background
                 desaturates and dims, the subject lifts with a shadow

Size floors (built in): 9:16 — the main block spans x 60…1020 and y 300…1350, picture continues to the bottom edge,
readable text only in y 200…1350 (x ≤ 960 below y 960), key number ≥ 200 px, titles ≥ 96 px, labels ≥ 44 px.
16:9 — the main block ≥ 62 % of the frame height, key number ≥ 160 px, labels ≥ 34 px.
All motion is a pure function of timeline time (one driver tween per effect, or GSAP tweens); no Math.random.
"""
import base64
import hashlib
import html as _html
import importlib.util
import json
import math
import os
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
from h9 import fit as FT
from h9 import spring as SP


def _P5():
    m = sys.modules.get("h9fx_fx5_physics")
    if m is None:
        spec = importlib.util.spec_from_file_location("h9fx_fx5_physics", pathlib.Path(__file__).with_name("fx5_physics.py"))
        m = importlib.util.module_from_spec(spec)
        sys.modules["h9fx_fx5_physics"] = m
        spec.loader.exec_module(m)
    return m


P5 = _P5()
_need = P5._need
_str = P5._str
_num = P5._num
_colors = P5._colors

SO = SP.feel("soft")
BO = SP.feel("bounce")


# ------------------------------------------------------------------------------------------------ shared helpers
def _fail(F, msg):
    raise SystemExit(f"{F}：{msg}")


def _warn(msg):
    print(f"  note: {msg}", file=sys.stderr)


def _fit(text, w, max_px, min_px, lines=1, lh=1.2, mono=False):
    f = FT.fit_text(A.strip(str(text)), w, max_px * lh * lines + 1, max_px, min_px, lh=lh, max_lines=lines, mono=mono)
    if lines > 1 and len(f.lines) < lines and any(str(x).endswith("…") for x in f.lines):
        # the fitter kept one line and cut it; a balanced wrap at the floor size reads better than an ellipsis
        parts = FT._break(A.strip(str(text)), lines, mono)
        wem = max(FT.width(x, mono) for x in parts) or 1
        if wem * min_px <= w * 0.96:
            return int(min(max_px, w * 0.96 / wem)), parts
    return f.px, f.lines


def _lines(X, ls):
    out = ""
    for ln in ls:
        out += f'<span style="display:block; white-space:nowrap">{X.rich(ln)}</span>'
    return out


def _js(v):
    return json.dumps(v, ensure_ascii=False, separators=(",", ":"))


def _when(X, p, key, t, d, say, dflt):
    return P5._cue(X, p, key, t, d, say, dflt)


def _item_at(X, item, t, d, say, dflt):
    v = item.get("at") if isinstance(item, dict) else None
    if v is not None:
        r = K.U.when(X, v, t, None)
        if r is not None:
            return float(r)
    if say and getattr(X, "chars", None):
        hit = X.spoken_at(A.strip(say), t, t + d)
        if hit is not None:
            return float(hit)
    return dflt


def _path(src):
    return os.path.expandvars(os.path.expanduser(str(src)))


def _image_url(X, F, src, key="image"):
    """project url of a still for a picture param (first frame of a clip)."""
    if not src:
        return None
    s = _path(src)
    M = A.load("_media")
    try:
        its = M.items(X, {"media": s})
    except SystemExit as e:
        _fail(F, f"`{key}` 找不到图片 {src!r}（{e}）")
    if not its:
        _fail(F, f"`{key}` 找不到图片 {src!r}")
    return M.still(X, its[0])


def _seed(*parts):
    return int(hashlib.md5("|".join(str(x) for x in parts).encode()).hexdigest()[:8], 16)


def _drive(X, s, t, d, pre, body):
    """one driver tween over the whole beat; body runs on every seek with T = seconds since the beat start."""
    P5._drive(X, s, t, d, pre, body)


def _hold(X, s, a, b, amt=1.03, origin="50% 45%"):
    A.hold_push(X, f"{s} .cam", a, b, amt, origin)


def _hex(c):
    """'#abc' / '#aabbcc' / 'rgb(…)' → (r, g, b) ints; unknown → mid grey."""
    c = str(c or "").strip()
    m = re.fullmatch(r"#([0-9a-fA-F]{3})", c)
    if m:
        h = m.group(1)
        return int(h[0] * 2, 16), int(h[1] * 2, 16), int(h[2] * 2, 16)
    m = re.fullmatch(r"#([0-9a-fA-F]{6})([0-9a-fA-F]{2})?", c)
    if m:
        h = m.group(1)
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    m = re.match(r"rgba?\(([\d.]+)[ ,]+([\d.]+)[ ,]+([\d.]+)", c)
    if m:
        return int(float(m.group(1))), int(float(m.group(2))), int(float(m.group(3)))
    return 128, 128, 128


def _lum(c):
    r, g, b = _hex(c)
    return (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255.0


def _agent_colors(X, p, n):
    """n distinct colours from the style: its accent, second accent, alert and named swatches, then hue turns."""
    import colorsys
    pal, mark, on_mark, mark_card = _colors(X, p)
    tok = X.S.get("tokens", {})
    cand = [mark_card]
    for key in ("accent2", "alert", "cobalt", "mint", "sun", "tomato", "lime", "violet", "accent"):
        v = tok.get(key)
        if isinstance(v, str) and v.startswith("#"):
            cand.append(v)
    out = []
    for c in cand:
        ok = True
        for o in out:
            r1, g1, b1 = _hex(c)
            r2, g2, b2 = _hex(o)
            if abs(r1 - r2) + abs(g1 - g2) + abs(b1 - b2) < 90:
                ok = False
                break
        card = pal.get("card", "#ffffff")
        from h9.aefx import _contrast
        if ok and _contrast(c, card) < 2.2:
            ok = False
        if ok:
            out.append(c)
    r, g, b = _hex(mark_card)
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    dark_card = _lum(pal.get("card", "#ffffff")) < 0.45
    k = 1
    while len(out) < n and k < 12:
        hh = (h + k * 0.21) % 1.0
        ll = 0.62 if dark_card else 0.42
        rr, gg, bb = colorsys.hls_to_rgb(hh, ll, max(0.55, s))
        c = f"#{int(rr * 255):02x}{int(gg * 255):02x}{int(bb * 255):02x}"
        ok = True
        for o in out:
            r1, g1, b1 = _hex(c)
            r2, g2, b2 = _hex(o)
            if abs(r1 - r2) + abs(g1 - g2) + abs(b1 - b2) < 90:
                ok = False
                break
        if ok:
            out.append(c)
        k += 1
    while len(out) < n:
        out.append(mark_card)
    return out[:n]


CSS = r"""
.a7-root { position:absolute; inset:0; }
.a7-root .cam { position:absolute; inset:0; }
.a7-root .ab { position:absolute; left:0; top:0; }
.a7-root .sf { position:absolute; background:var(--card); color:var(--card-fg); border-radius:var(--a7-r); overflow:hidden;
  box-shadow:0 0 0 2px color-mix(in srgb, var(--card-fg) 10%, transparent), 0 40px 110px rgba(0,0,0,.26), 0 8px 22px rgba(0,0,0,.10); }
.a7-root .ttl { position:absolute; font-family:var(--f-display); font-weight:900; line-height:1.1; white-space:nowrap; }
.a7-root .lbl { position:absolute; font-family:var(--f-body); font-weight:700; line-height:1.25; white-space:nowrap; }
.a7-root .mono { font-family:var(--f-mono, monospace); font-variant-numeric:tabular-nums; }
.a7-root .num { font-family:var(--f-num, var(--f-display)); font-weight:900; font-variant-numeric:tabular-nums; line-height:1; white-space:nowrap; letter-spacing:-.02em; }
.a7-root .mut { color:color-mix(in srgb, var(--card-fg) 58%, transparent); }
.a7-root .pg-mut { color:var(--muted); }
.a7-root .ck { display:inline-flex; align-items:center; justify-content:center; border-radius:50%; background:var(--mark-card); color:var(--on-mark); flex:none; }
.a7-root .ck svg { width:64%; height:64%; stroke:currentColor; stroke-width:3.4; fill:none; stroke-linecap:round; stroke-linejoin:round; }
"""

TICK = '<svg viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5" pathLength="1" style="stroke-dasharray:1; stroke-dashoffset:var(--ck, 0)"/></svg>'
SPIN = ('<svg viewBox="0 0 24 24" style="width:100%; height:100%"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-opacity=".18" stroke-width="2.6"/>'
        '<circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2.6" stroke-dasharray="17 100" stroke-linecap="round"/></svg>')


def _begin(X, p):
    X.css("fx-a7", CSS)
    SP.use(X)
    pal, mark, on_mark, mark_card = _colors(X, p)
    sk = K.skin(X)
    r0 = float(sk.get("r", 16))
    r = min(56.0, r0 * (2.4 if X.portrait else 1.6)) if r0 > 0 else 0.0
    sv = f"--mark:{mark}; --on-mark:{K._on(mark_card)}; --mark-card:{mark_card}; --a7-r:{r:.0f}px"
    return pal, mark, mark_card, r, sv


def _stage(X, cid, t, d, p, sv, html, extra_cls=""):
    s, _k = A.stage(X, cid, t, d, p, f'<div class="f2-body a7-root {extra_cls}" style="{sv}"><div class="cam">{html}</div></div>')
    return s


def _fmt_sec(v):
    """12.4 → '12.4s', 183 → '3:03'."""
    if v < 60:
        return f"{v:.1f}s"
    m = int(v // 60)
    s = int(round(v - m * 60))
    if s == 60:
        m += 1
        s = 0
    return f"{m}:{s:02d}"


def _sec(F, v, where):
    """a displayed elapsed time: number of seconds or '12.4s' / '3:03' / '2m 5s' → seconds."""
    if v is None or v == "":
        return None
    if isinstance(v, bool):
        _fail(F, f"{where} 要写秒数")
    if isinstance(v, (int, float)):
        if v < 0:
            _fail(F, f"{where} 不能是负数")
        return float(v)
    s = str(v).strip().lower()
    m = re.fullmatch(r"(\d+):(\d{1,2}(?:\.\d+)?)", s)
    if m:
        return int(m.group(1)) * 60 + float(m.group(2))
    m = re.fullmatch(r"(?:(\d+)\s*m(?:in)?)?\s*(?:([\d.]+)\s*s?)?", s)
    if m and (m.group(1) or m.group(2)):
        return int(m.group(1) or 0) * 60 + float(m.group(2) or 0)
    m = re.fullmatch(r"([\d.]+)\s*(秒|分钟|分)", s)
    if m:
        return float(m.group(1)) * (60 if m.group(2) != "秒" else 1)
    _fail(F, f"{where} 看不懂 {v!r}：写秒数（如 12.4）或 \"3:03\"")


FMT_JS = "const fmt=v=>{if(v<60) return v.toFixed(1)+'s'; const m=Math.floor(v/60); let s=Math.round(v-m*60); let mm=m; if(s===60){mm+=1;s=0;} return mm+':'+(s<10?'0':'')+s;};"


# ================================================================================================ agent_trace
AT_CSS = r"""
.a7-root .at-lg { position:absolute; overflow:hidden; -webkit-mask-image:linear-gradient(180deg, transparent 0, #000 12px, #000 calc(100% - 28px), transparent); mask-image:linear-gradient(180deg, transparent 0, #000 12px, #000 calc(100% - 28px), transparent); }
.a7-root .at-r { position:absolute; left:0; right:0; top:0; overflow:hidden; border-radius:calc(var(--a7-r) * .5);
  background:color-mix(in srgb, var(--card-fg) 5%, var(--card)); }
.a7-root .at-r.on { box-shadow:inset 0 0 0 3px color-mix(in srgb, var(--mark-card) 55%, transparent); }
.a7-root .at-hd { position:absolute; left:0; right:0; top:0; display:flex; align-items:center; box-sizing:border-box; }
.a7-root .at-ic { position:relative; flex:none; color:var(--mark-card); }
.a7-root .at-ic > * { position:absolute; inset:0; }
.a7-root .at-ic .pd { border-radius:50%; box-shadow:inset 0 0 0 3px color-mix(in srgb, var(--card-fg) 35%, transparent); }
.a7-root .at-tool { flex:none; font-weight:800; color:var(--card-fg); white-space:nowrap; }
.a7-root .at-res { flex:1; min-width:0; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; font-family:var(--f-body); font-weight:700; }
.a7-root .at-tm { flex:none; text-align:right; font-weight:700; white-space:nowrap; }
.a7-root .at-ar { position:absolute; box-sizing:border-box; font-weight:600; line-height:1.32; color:color-mix(in srgb, var(--card-fg) 72%, transparent); }
.a7-root .at-ans { position:absolute; left:0; top:0; box-sizing:border-box; overflow:hidden; background:var(--card); color:var(--card-fg);
  box-shadow:0 0 0 3px var(--mark-card), 0 30px 80px rgba(0,0,0,.28); }
.a7-root .at-ans .k { position:absolute; display:flex; align-items:center; gap:.45em; font-family:var(--f-body); font-weight:800; color:var(--mark-card); white-space:nowrap; }
.a7-root .at-ans .tx { position:absolute; font-family:var(--f-body); font-weight:800; line-height:1.36; }
.a7-root .at-ans .tx i { font-style:normal; }
.a7-root .at-tl { position:absolute; font-size:36px; line-height:1.3; font-weight:600; white-space:nowrap; color:var(--card-fg); opacity:.4; }
.a7-root .at-to { color:var(--mark-card); opacity:0; }
"""


def _chunks(text, seed):
    """the answer cut into 3–8 glyph pieces (deterministic), keeping *强调* markup intact per piece."""
    rnd = random.Random(seed)
    plain = A.strip(text)
    out = []
    i = 0
    while i < len(plain):
        n = rnd.randint(3, 8)
        out.append(plain[i:i + n])
        i += n
    return out


def agent_trace(X, cid, t, d, p):
    """智能体运行日志 Agent Trace: the task line and the whole plan are on screen from the first frame — every step a
    dim pending row. Steps run in turn: the row lights, opens by height to show its params (which stay, stacked), spins
    for its time, ticks and shows its result and elapsed time; the total ticks. The answer card grows out of the last
    row's rectangle and streams in by 3–8-glyph pieces with a 2 px blur-in."""
    F = "agent_trace"
    steps_in = p.get("steps")
    answer = _str(p.get("answer"))
    miss = []
    if not isinstance(steps_in, list) or not steps_in:
        miss.append("`steps`（每一步写 tool 工具名、args 参数、result 结果）")
    if not answer:
        miss.append("`answer`（最后给出的回答）")
    if _need(F, t, p, miss):
        steps_in = steps_in if isinstance(steps_in, list) and steps_in else [{"tool": "—"}]
        answer = answer or "—"
    if len(steps_in) > 8:
        _fail(F, f"`steps` 最多 8 步（现在 {len(steps_in)} 步），把相近的几步合成一步")
    steps = []
    for i, s in enumerate(steps_in):
        if isinstance(s, str):
            s = {"tool": s}
        if not isinstance(s, dict):
            _fail(F, f"`steps` 第 {i + 1} 项要写成 {{\"tool\": …, \"args\": …, \"result\": …}}")
        tool = _str(s.get("tool") or s.get("name"))
        if not tool:
            _fail(F, f"`steps` 第 {i + 1} 步缺 `tool`（工具名）")
        args = s.get("args")
        if isinstance(args, dict):
            args = "  ".join(f"{k}={v}" for k, v in args.items())
        elif isinstance(args, list):
            args = " ".join(str(a) for a in args)
        args = _str(args)
        dur = _num(F, s, "dur", 0.9, 0.1, 30)
        shown = _sec(F, s.get("time"), f"`steps` 第 {i + 1} 步的 `time`")
        steps.append({"tool": tool, "args": args, "result": _str(s.get("result")), "dur": dur,
                      "shown": shown if shown is not None else dur, "at": s.get("at")})
    title = _str(p.get("title"))
    ask = _str(p.get("ask"))
    done_label = _str(p.get("done")) or f"完成 · {len(steps)} 步"
    pal, mark, mark_card, R, sv = _begin(X, p)
    X.css("fx-a7-at", AT_CSS)
    P = X.portrait
    W, H = X.W, X.H
    n = len(steps)
    # ---------------------------------------------------------------- geometry
    if P:
        px, py, pw = 60.0, 300.0, 960.0
        ph = H - py + 160
        pad = 50.0
        title_px = 96
        ask_px = 44
        row_h = 88.0
        txt = 44
        ic = 54.0
        gap = 10.0
        ar_px = 44
        tb_y = 1092.0
    else:
        px, py, pw, ph = 100.0, 80.0, 980.0, 920.0
        pad = 44.0
        title_px = 64
        ask_px = 36
        row_h = 72.0
        txt = 34
        ic = 42.0
        gap = 10.0
        ar_px = 32
    iw = pw - 2 * pad
    th = ""
    y = 34.0 if P else 30.0
    if title:
        tp, tl = _fit(title, iw, title_px, title_px if P else 48, 1, 1.1)
        th += f'<div class="ttl" style="left:{pad:.0f}px; top:{y:.0f}px; font-size:{tp:.0f}px">{X.rich(tl[0])}</div>'
        y += tp * 1.1 + 14
    if ask:
        # the task line, there from the first frame
        ap_, al_ = _fit("任务：" + ask, iw, ask_px + 4, ask_px, 2, 1.3)
        th += f'<div class="lbl at-task" style="left:{pad:.0f}px; top:{y:.0f}px; font-size:{ap_}px; line-height:1.3; color:var(--mark-card)">{_lines(X, al_)}</div>'
        y += len(al_) * ap_ * 1.3 + 4
    win_top = py + y + (16 if P else 14)
    lx = px + pad
    # answer card geometry (stage coords)
    if P:
        aw = iw
        ax = lx
        a_txt, a_ls = _fit(answer, aw - 2 * 36, 56, 44, 4, 1.36)
        k_px = 44
        ah = 30 + k_px * 1.25 + 14 + len(a_ls) * a_txt * 1.36 + 30
        ay = 1346 - ah
        wb0 = tb_y - 14
        wb1 = min(wb0, ay - 22)
    else:
        aw = 680.0
        ax = 1150.0
        a_txt, a_ls = _fit(answer, aw - 2 * 40, 50, 36, 5, 1.36)
        k_px = 34
        ah = 34 + k_px * 1.25 + 16 + len(a_ls) * a_txt * 1.36 + 34
        ay = 500.0 if ah <= 500 else max(90.0, H - 80 - ah)
        wb0 = py + ph - 36
        wb1 = wb0
    # ---------------------------------------------------------------- rows
    rows_html = ""
    rows = []
    tool_w = 0
    for s in steps:
        tool_w = max(tool_w, FT.width(s["tool"], True) * txt)
    tool_w = min(tool_w, iw * 0.42)
    hp = 22 if P else 18
    hg = 16 if P else 12
    res_w = max(80.0, iw - 2 * hp - ic - tool_w - 3 * hg - max(FT.width(_fmt_sec(x["shown"]), True) for x in steps) * txt - 8)
    for k, s in enumerate(steps):
        ar_ls = []
        ah_k = 0.0
        if s["args"]:
            _ap, ar_ls = _fit(s["args"], iw - ic - 52, ar_px, ar_px, 2, 1.3, mono=True)
            ah_k = len(ar_ls) * ar_px * 1.3 + (14 if P else 10)
        ho = row_h + ah_k
        tp_, tls = _fit(s["tool"], tool_w + 2, txt, max(28, txt - 10), 1, 1.2, mono=True)
        rows.append({"ho": round(ho, 1), "hr": row_h})
        ars = "".join(f'<span style="display:block; white-space:nowrap">{_html.escape(a)}</span>' for a in ar_ls)
        rows_html += (f'<div class="at-r r{k}" style="height:{row_h:.0f}px">'
                      f'<div class="at-hd" style="height:{row_h:.0f}px; padding:0 {hp}px; gap:{hg}px">'
                      f'<span class="at-ic" style="width:{ic:.0f}px; height:{ic:.0f}px"><span class="pd"></span><span class="sp" style="opacity:0">{SPIN}</span>'
                      f'<span class="ck" style="width:{ic:.0f}px; height:{ic:.0f}px; opacity:0">{TICK}</span></span>'
                      f'<span class="at-tool mono" style="font-size:{tp_}px; width:{tool_w:.0f}px; overflow:hidden; text-overflow:ellipsis">{_html.escape(tls[0])}</span>'
                      f'<span class="at-res mut" style="font-size:{txt}px; opacity:0">{X.rich(_fit(s["result"], res_w, txt, txt, 1)[1][0]) if s["result"] else ""}</span>'
                      f'<span class="at-tm mono mut" style="font-size:{txt}px">—</span></div>'
                      + (f'<div class="at-ar mono" style="left:{hp + ic + hg:.0f}px; top:{row_h - 8:.0f}px; font-size:{ar_px}px; opacity:0">{ars}</div>' if ars else "")
                      + '</div>')
    # ---------------------------------------------------------------- schedule (seconds into the beat)
    OPEN, CHK, GAP = 0.25, 0.2, 0.12
    GROW = 0.45
    chunks = _chunks(answer, _seed(answer))
    stream = min(2.2, max(0.6, len(chunks) * 0.075))
    head = 0.5
    hold = 1.8          # the answer stays readable after it has streamed in
    spins = [s["dur"] for s in steps]
    per = OPEN + CHK + GAP
    fixed = head + n * per + GROW + stream + hold
    if fixed + sum(spins) > d:
        avail = d - fixed
        if avail < 0.3 * n:
            stream = 0.6
            hold = max(0.8, d - (head + n * per + GROW + stream) - 0.3 * n)
            fixed = head + n * per + GROW + stream + hold
            avail = d - fixed
        if avail >= 0.3 * n:
            sc = avail / sum(spins)
            spins = [max(0.3, v * sc) for v in spins]
        else:
            spins = [0.3] * n
    over = head + n * per + sum(spins) + GROW + stream + hold - d
    kf = 1.0
    if over > 0:
        base = head + n * per + sum(spins) + GROW + stream
        kf = max(0.35, (d - hold) / base)
        if kf <= 0.35:
            _warn(f"{F}: {n} 步放进 {d:.1f} 秒太挤了，建议拍长至少 {base * 0.35 + hold:.1f} 秒")
    o = head * kf
    for k, s in enumerate(steps):
        cue = _item_at(X, s, t, d, None, None)
        if cue is not None and cue - t > o and cue - t < d - (n - k) * 0.6:
            o = cue - t
        rows[k]["o"] = round(o, 3)
        rows[k]["sp"] = round(spins[k] * kf, 3)
        rows[k]["dn"] = round(o + (OPEN + spins[k]) * kf, 3)
        rows[k]["c"] = round(rows[k]["dn"] + CHK * kf, 3)
        rows[k]["sh"] = steps[k]["shown"]
        o = rows[k]["c"] + GAP * kf
    t_ans = rows[-1]["c"] + 0.08
    if steps[-1]["args"]:
        # the answer grows out of the last row: its params get their 1.2 s on screen first (when the beat has room)
        t_ans = max(t_ans, min(rows[-1]["o"] + 1.45, d - GROW - stream - 0.8))
    ans_cue = _when(X, p, "answer_at", t, d, None, None)
    if ans_cue is not None and t_ans < ans_cue - t < d - 1.2:
        t_ans = ans_cue - t
    grow = GROW * min(1.0, kf * 1.2)
    st = stream * min(1.0, kf * 1.2)
    # answer text: pieces laid into the fitted lines (pieces never cross a line break)
    flat = "".join(A.strip(x) for x in a_ls)
    pieces = []
    pos = 0
    line_ends = []
    acc = 0
    for ln in a_ls:
        acc += len(A.strip(ln))
        line_ends.append(acc)
    for ch in chunks:
        while ch:
            nxt = min(e for e in line_ends + [len(flat)] if e > pos) if pos < len(flat) else len(flat)
            take = min(len(ch), nxt - pos)
            if take <= 0:
                break
            pieces.append((pos, flat[pos:pos + take]))
            pos += take
            ch = ch[take:]
    piece_t = []
    tx_html = ""
    li = 0
    line_html = ""
    for k, (st_, txt_) in enumerate(pieces):
        while li < len(line_ends) and st_ >= line_ends[li]:
            tx_html += f'<span style="display:block; white-space:nowrap">{line_html}</span>'
            line_html = ""
            li += 1
        frac = k / max(1, len(pieces) - 1)
        piece_t.append(round(t_ans + grow * 0.65 + st * frac, 3))
        line_html += f'<i class="pc p{k}" style="opacity:0">{_html.escape(txt_)}</i>'
    if line_html:
        tx_html += f'<span style="display:block; white-space:nowrap">{line_html}</span>'
    a_end = (piece_t[-1] if piece_t else t_ans + grow) + 0.15
    ans_html = (f'<div class="at-ans" style="border-radius:calc(var(--a7-r) * .5); opacity:0">'
                f'<div class="k" style="left:{36 if P else 40}px; top:{30 if P else 34}px; font-size:{k_px}px"><span class="ck" style="width:{k_px * 1.1:.0f}px; height:{k_px * 1.1:.0f}px">{TICK}</span>{X.rich(done_label)}</div>'
                f'<div class="tx" style="left:{36 if P else 40}px; top:{(30 if P else 34) + k_px * 1.25 + 14:.0f}px; font-size:{a_txt}px">{tx_html}</div></div>')
    # ---------------------------------------------------------------- html
    inner = th
    if P:
        # the lower picture: the same run as a terminal transcript (real commands and results), to the bottom edge
        ty = 1506.0 - py                 # under the subtitle's two lines and the page's source line
        for k, s_ in enumerate(steps):
            cmd = _fit(("$ " + s_["tool"] + " " + s_["args"]).strip(), iw, 36, 36, 1, 1.3, mono=True)[1][0]
            inner += f'<div class="at-tl mono" data-safe="ignore" data-layout-ignore style="left:{pad:.0f}px; top:{ty:.0f}px">{_html.escape(cmd)}</div>'
            ty += 52
            out_ = " · ".join(x for x in (s_["result"], _fmt_sec(s_["shown"])) if x)
            inner += (f'<div class="at-tl at-to mono" data-safe="ignore" data-layout-ignore style="left:{pad + 44:.0f}px; top:{ty:.0f}px">'
                      f'{X.rich(_fit(out_, iw - 44, 36, 36, 1, 1.3, mono=True)[1][0])}</div>')
            ty += 58
    panel = f'<div class="sf at-pn" style="left:{px:.0f}px; top:{py:.0f}px; width:{pw:.0f}px; height:{ph:.0f}px">{inner}</div>'
    if P:
        # under the log: the running total as the key number (the answer card later grows over this zone)
        panel += (f'<div class="at-tb" style="position:absolute; left:{lx:.0f}px; top:{tb_y:.0f}px; width:{iw:.0f}px; color:var(--fg)">'
                  f'<div class="lbl" style="position:relative; font-size:44px; color:var(--muted)">总用时 · 第 <span class="mono at-k">0</span> / {n} 步</div>'
                  f'<div class="num mono at-tot" style="position:relative; font-size:200px; color:var(--mark); margin-top:2px">0.0s</div></div>')
    else:
        # the side column runs the clock while the log works: total elapsed (key number) + step counter
        panel += (f'<div class="at-side" style="position:absolute; left:{ax:.0f}px; top:120px; width:{aw:.0f}px; color:var(--fg)">'
                  f'<div class="lbl" style="position:relative; font-size:40px; color:var(--muted)">总用时</div>'
                  f'<div class="num mono at-tot" style="position:relative; font-size:170px; color:var(--mark); margin-top:6px">0.0s</div>'
                  f'<div class="lbl" style="position:relative; font-size:40px; margin-top:18px">第 <span class="mono at-k">0</span> / {n} 步</div></div>')
    log = (f'<div class="at-lg" style="left:{lx:.0f}px; top:{win_top:.0f}px; width:{iw:.0f}px; height:{wb0 - win_top:.0f}px">'
           f'<div class="at-in ab" style="width:{iw:.0f}px">{rows_html}</div></div>')
    html = panel + log + ans_html
    s = _stage(X, cid, t, d, p, sv, html)
    D = {"rows": rows, "OPEN": OPEN * kf, "CHK": CHK * kf, "gap": gap, "wt": win_top, "wb0": wb0, "wb1": wb1,
         "ans": {"t0": round(t_ans, 3), "g": round(grow, 3), "x": ax, "y": ay, "w": aw, "h": round(ah, 1), "lx": lx, "lw": iw, "r": R * 0.5},
         "pt": piece_t, "n": n, "P": P}
    pre = ("const D=" + _js(D) + ";" + FMT_JS +
           "const lg=q('.at-lg'), ans=q('.at-ans'), tot=q('.at-tot'), kk=q('.at-k'), pn=q('.at-pn');"
           "const RS=D.rows.map((r,k)=>{const e=q('.r'+k); return {e:e, pd:e.querySelector('.pd'), sp:e.querySelector('.sp'), ck:e.querySelector('.ck'), ar:e.querySelector('.at-ar'), res:e.querySelector('.at-res'), tm:e.querySelector('.at-tm')};});"
           "const PC=D.pt.map((_,k)=>q('.p'+k)); const TL=qa('.at-tl');"
           # every row is a pending line from the start; a running row opens (params) and stays open
           "const lay=(T)=>{let y=0, cb=0; const tops=[], hs=[];"
           " for(let k=0;k<D.rows.length;k++){const r=D.rows[k]; let h=r.hr; if(T>=r.o) h=r.hr+(r.ho-r.hr)*eo((T-r.o)/D.OPEN);"
           "  tops.push(y); hs.push(h); if(T>=r.o) cb=y+h; y+=h+D.gap;}"
           " const g=T<D.ans.t0?0:eo((T-D.ans.t0)/D.ans.g); const wb=D.wb0+(D.wb1-D.wb0)*g; const sc=Math.max(0,cb-(wb-D.wt)+6); return {tops:tops,hs:hs,sc:sc,wb:wb};};")
    body = ("const L=lay(T); lg.style.height=(L.wb-D.wt)+'px';"
            "pn.style.transform='translateY('+(16*(1-eo(T/0.4)))+'px)';"
            "let total=0, cur=-1;"
            "for(let k=0;k<D.rows.length;k++){const r=D.rows[k], E=RS[k]; E.e.style.height=L.hs[k]+'px'; E.e.style.transform='translateY('+(L.tops[k]-L.sc)+'px)';"
            " const yb=L.tops[k]-L.sc; E.e.style.visibility=(yb>-L.hs[k]*0.4&&yb<L.wb-D.wt-L.hs[k]*0.5)?'inherit':'hidden';"
            " const on=T>=r.o&&T<r.c; E.e.classList.toggle('on',on); if(T>=r.o) cur=k;"
            " const spin=T>=r.o&&T<r.dn; E.sp.style.opacity=spin?1:0; E.sp.style.transform='rotate('+((T-r.o)*420)+'deg)'; E.pd.style.opacity=T<r.o?1:0;"
            " const cu=cl((T-r.dn)/D.CHK,0,1); E.ck.style.opacity=T>=r.dn?1:0; E.ck.style.transform='scale('+(0.7+0.3*eo(cu))+')'; E.ck.style.setProperty('--ck',1-eo(cu));"
            " if(E.ar){E.ar.style.opacity=cl((T-r.o-0.04)/0.2,0,1);}"
            " E.res.style.opacity=cl((T-r.dn)/0.2,0,1);"
            " let el=0; if(T>=r.dn) el=r.sh; else if(T>r.o+D.OPEN) el=r.sh*cl((T-r.o-D.OPEN)/Math.max(0.05,r.sp),0,1);"
            " E.tm.textContent=T>=r.o+D.OPEN*0.6?fmt(el):'—'; total+=el;"
            " E.e.style.opacity=T<r.o?0.42:((T>=r.c&&cur>k)?0.78:1);}"
            "for(let k=0;k<D.rows.length&&2*k+1<TL.length;k++){const r=D.rows[k]; TL[2*k].style.opacity=(0.4+0.25*cl((T-r.o)/0.2,0,1)).toFixed(3); TL[2*k+1].style.opacity=(0.65*cl((T-r.dn)/0.2,0,1)).toFixed(3);}"
            "tot.textContent=fmt(total); const tb=q('.at-tb'); if(tb){tb.style.opacity=(1-cl((T-D.ans.t0)/0.25,0,1));} kk.textContent=String(Math.max(0,Math.min(D.n,cur+1)));"
            "if(T<D.ans.t0){ans.style.opacity=0;} else {const g=eo((T-D.ans.t0)/D.ans.g); const L0=lay(D.ans.t0); const k=D.rows.length-1;"
            " const fx=D.ans.lx, fy=D.wt+L0.tops[k]-L0.sc, fw=D.ans.lw, fh=L0.hs[k];"
            " const x=fx+(D.ans.x-fx)*g, yy=fy+(D.ans.y-fy)*g, w=fw+(D.ans.w-fw)*g, h=fh+(D.ans.h-fh)*g;"
            " ans.style.opacity=1; ans.style.transform='translate('+x+'px,'+yy+'px)'; ans.style.width=w+'px'; ans.style.height=h+'px';"
            " ans.firstChild.style.opacity=cl((T-D.ans.t0-D.ans.g*0.5)/0.2,0,1);}"
            "for(let k=0;k<PC.length;k++){const u=cl((T-D.pt[k])/0.14,0,1); PC[k].style.opacity=u; PC[k].style.filter='blur('+(2*(1-u)).toFixed(2)+'px)';}")
    _drive(X, s, t, d, pre, body)
    for k in range(n):
        X.sfx(t + rows[k]["dn"], "click", 0.3, at="hit")
    X.sfx(t + t_ans + grow * 0.6, "pop", 0.45, at="hit")
    _hold(X, s, t + a_end, t + d, 1.025)


# ================================================================================================ gen_develop
GD_CSS = r"""
.a7-root .gd-fr { position:absolute; overflow:hidden; background:var(--card); border-radius:calc(var(--a7-r) * .5);
  box-shadow:0 0 0 2px color-mix(in srgb, var(--card-fg) 10%, transparent), 0 40px 110px rgba(0,0,0,.30); }
.a7-root .gd-fr > * { position:absolute; inset:0; }
.a7-root .gd-fr img.gi { width:100%; height:100%; object-fit:cover; }
.a7-root .gd-fr .nz img { position:absolute; inset:-4%; width:108%; height:108%; image-rendering:pixelated; opacity:0; }
.a7-root .gd-fr .sw { background:linear-gradient(105deg, transparent 0 38%, rgba(255,255,255,.0) 40%, rgba(255,255,255,.55) 50%, rgba(255,255,255,0) 60%, transparent 62% 100%); opacity:0; mix-blend-mode:screen; }
.a7-root .gd-fr .hl { left:0; right:auto; top:auto; bottom:0; height:6px; width:0; background:var(--mark-card); box-shadow:0 0 14px var(--mark-card); }
.a7-root .gd-fr .pct { display:flex; align-items:center; justify-content:center; color:#fff; text-shadow:0 4px 30px rgba(0,0,0,.45); }
.a7-root .gd-fr .done { position:absolute; inset:auto; display:flex; align-items:center; gap:.4em; border-radius:99px; padding:.25em .8em;
  background:rgba(0,0,0,.55); color:#fff; font-family:var(--f-body); font-weight:800; white-space:nowrap; opacity:0; }
.a7-root .gd-pr { position:absolute; box-sizing:border-box; border-radius:calc(var(--a7-r) * .45); background:var(--card); color:var(--card-fg);
  box-shadow:inset 0 0 0 3px color-mix(in srgb, var(--card-fg) 12%, transparent), 0 20px 60px rgba(0,0,0,.18); }
.a7-root .gd-pr .k { position:absolute; font-family:var(--f-mono, monospace); font-weight:700; color:var(--mark-card); white-space:nowrap; }
.a7-root .gd-pr .p { position:absolute; font-family:var(--f-body); font-weight:800; line-height:1.3; }
.a7-root .gd-pr .p i { font-style:normal; visibility:hidden; }
.a7-root .gd-pr .cr { position:absolute; width:5px; background:var(--mark-card); }
.a7-root .gd-side .num { color:var(--mark); }
.a7-root .gd-side .lbl { color:var(--fg); }
"""

RATIOS = {"1:1": 1.0, "4:5": 0.8, "3:4": 0.75, "2:3": 2 / 3, "9:16": 9 / 16, "16:9": 16 / 9, "4:3": 4 / 3, "3:2": 1.5, "5:4": 1.25}


def _noise_tiles(X, img_path, tw, th, k, seed):
    """k coloured-grain tiles (RGBA PNG) sampled from the picture's own palette: each grain takes the colour of the
    blurred picture under it, pushed toward one of its dominant colours. Built once per picture/size."""
    from PIL import Image, ImageFilter
    import numpy as np
    key = hashlib.md5(f"{img_path}|{tw}|{th}|{k}|{seed}|v2".encode()).hexdigest()[:10]
    out = []
    d = X.out / "assets" / "img"
    d.mkdir(parents=True, exist_ok=True)
    names = [d / f"gd_nz_{key}_{i}.png" for i in range(k)]
    if all(n.exists() for n in names):
        return [f"assets/img/{n.name}" for n in names]
    with Image.open(img_path) as im0:
        im = im0.convert("RGB")
    base = im.resize((tw, th), Image.BILINEAR).filter(ImageFilter.GaussianBlur(max(2, tw // 40)))
    q = im.resize((96, 96)).quantize(colors=6, method=Image.Quantize.MEDIANCUT)
    pl = q.getpalette()[:18]
    palette = np.array([[pl[i * 3], pl[i * 3 + 1], pl[i * 3 + 2]] for i in range(6)], dtype=np.float32)
    b = np.asarray(base, dtype=np.float32)
    rng = np.random.default_rng(seed)
    for i in range(k):
        idx = rng.integers(0, 6, size=(th, tw))
        mixw = rng.random((th, tw, 1)).astype(np.float32) * 0.7
        col = b * (1 - mixw) + palette[idx] * mixw
        lift = (rng.random((th, tw, 1)).astype(np.float32) - 0.5) * 90
        col = np.clip(col + lift, 0, 255)
        alpha = (rng.random((th, tw)) ** 0.7 * 255).astype(np.uint8)
        rgba = np.dstack([col.astype(np.uint8), alpha])
        Image.fromarray(rgba, "RGBA").save(names[i])
    return [f"assets/img/{n.name}" for n in names]


def gen_develop(X, cid, t, d, p):
    """生成显影 Gen Develop: an image frame keeps its final aspect ratio, filled with fine flowing coloured grain (taken
    from the picture's own palette) over its blurred colour masses; as progress rises the grain recedes, the blur
    clears and the picture settles from 1.03 to 1; a hairline runs along the bottom edge; one light sweep crosses the
    picture on the last frames."""
    F = "gen_develop"
    src = p.get("image") or p.get("media")
    miss = []
    if not src:
        miss.append("`image`（要「显影」出来的图片）")
    _need(F, t, p, miss)
    if not src:
        src = "assets/previews/reel_16x9.jpg"
    url = _image_url(X, F, src)
    prompt = _str(p.get("prompt"))
    dur = _num(F, p, "dur", 3.0, 0.8, 8.0)
    ratio_s = _str(p.get("ratio")) or "4:5"
    if ratio_s not in RATIOS:
        _fail(F, f"`ratio` 只认 {' / '.join(RATIOS)}（现在是 {ratio_s!r}）")
    ratio = RATIOS[ratio_s]
    focus = p.get("focus") or [50, 50]
    if isinstance(focus, str):
        focus = [float(x) for x in focus.replace("%", "").split(",")]
    if not (isinstance(focus, (list, tuple)) and len(focus) == 2):
        _fail(F, "`focus` 写成 [x%, y%]，例如 [50, 30]")
    label = _str(p.get("label")) or "完成"
    pk = _str(p.get("kicker")) or "提示词"
    pal, mark, mark_card, R, sv = _begin(X, p)
    X.css("fx-a7-gd", GD_CSS)
    P = X.portrait
    W, H = X.W, X.H
    # ---------------------------------------------------------------- geometry
    if P:
        fw = 960.0
        fx = 60.0
        pr_px, pr_ls, pr_h = 0, [], 0.0
        if prompt:
            pr_px, pr_ls = _fit(prompt, fw - 2 * 40 - 20, 60, 46, 2, 1.3)
            pr_h = 34 + 44 * 1.2 + 10 + len(pr_ls) * pr_px * 1.3 + 30
        pr_y = 296.0
        fy = (pr_y + pr_h + 30) if prompt else 300.0
        fh = fw / ratio
        if fy + fh < H + 40:     # the picture runs to the bottom edge: a short ratio grows a caption-less base under it
            pass
        pct_px = 230
    else:
        fh = 900.0
        fy = 90.0
        fw = fh * ratio
        if fw > 1100:
            fw = 1100.0
            fh = fw / ratio
            fy = (H - fh) / 2
        fx = 120.0
        pct_px = 180
    tw = int(max(160, min(480, fw / 2.6)))
    th_ = int(max(160, min(800, fh / 2.6)))
    img_path = X.out / url
    tiles = _noise_tiles(X, img_path, tw, th_, 6, _seed(url, "gd"))
    nz = "".join(f'<img src="{u}" alt="">' for u in tiles)
    pos = f"{float(focus[0]):.1f}% {float(focus[1]):.1f}%"
    fr = (f'<div class="gd-fr" style="left:{fx:.0f}px; top:{fy:.0f}px; width:{fw:.0f}px; height:{fh:.0f}px">'
          f'<img class="gi" src="{url}" alt="" style="object-position:{pos}">'
          f'<div class="nz">{nz}</div><div class="sw"></div>'
          + (f'<div class="pct num mono" style="font-size:{pct_px}px"><span class="pv">0</span><span style="font-size:.42em; margin-left:.08em">%</span></div>' if P else "")
          + f'<div class="hl"></div>'
          f'<div class="done" style="left:28px; top:28px; font-size:{44 if P else 34}px"><span class="ck" style="width:1.1em; height:1.1em">{TICK}</span>{X.rich(label)}</div></div>')
    html = ""
    side = ""
    if P:
        if prompt:
            html += (f'<div class="gd-pr" style="left:{fx:.0f}px; top:{pr_y:.0f}px; width:{fw:.0f}px; height:{pr_h:.0f}px">'
                     f'<div class="k" style="left:40px; top:30px; font-size:44px">{X.rich(pk)}</div>'
                     f'<div class="p" style="left:40px; top:{30 + 44 * 1.2 + 10:.0f}px; font-size:{pr_px}px">'
                     + "".join(f'<span style="display:block; white-space:nowrap">' + "".join(f'<i class="g">{_html.escape(c)}</i>' for c in A.strip(ln)) + '</span>' for ln in pr_ls)
                     + '</div><i class="cr"></i></div>')
        if fy + fh < H:
            # a base under a short frame: the same picture blurred, continuing to the bottom edge (no empty band)
            html += (f'<div class="gd-base" style="position:absolute; left:{fx:.0f}px; top:{fy + fh + 24:.0f}px; width:{fw:.0f}px; height:{H - fy - fh + 40:.0f}px; '
                     f'border-radius:calc(var(--a7-r) * .5); overflow:hidden; opacity:.55">'
                     f'<img src="{url}" alt="" style="width:100%; height:100%; object-fit:cover; object-position:50% 100%; filter:blur(28px) saturate(1.1); transform:scale(1.2)"></div>')
    else:
        sx = fx + fw + 90
        sw = W - sx - 100
        y = 150.0
        if prompt:
            pp, pls = _fit(prompt, sw, 60, 40, 4, 1.3)
            side += f'<div class="lbl mono" style="left:{sx:.0f}px; top:{y:.0f}px; font-size:34px; color:var(--mark)">{X.rich(pk)}</div>'
            y += 34 * 1.3 + 16
            side += (f'<div class="gd-p lbl" style="left:{sx:.0f}px; top:{y:.0f}px; font-size:{pp}px; line-height:1.3; font-weight:800; color:var(--fg)">'
                     + "".join(f'<span style="display:block; white-space:nowrap">' + "".join(f'<i class="g" style="font-style:normal; visibility:hidden">{_html.escape(c)}</i>' for c in A.strip(ln)) + '</span>' for ln in pls)
                     + '</div>')
            y += len(pls) * pp * 1.3 + 50
        side += (f'<div class="num mono" style="position:absolute; left:{sx:.0f}px; top:{max(y, 560):.0f}px; font-size:{pct_px}px; color:var(--mark)"><span class="pv">0</span><span style="font-size:.42em; margin-left:.06em">%</span></div>'
                 f'<div class="lbl pg-mut" style="left:{sx:.0f}px; top:{max(y, 560) + pct_px * 1.02:.0f}px; font-size:36px; color:var(--muted)">{_html.escape(ratio_s)} · {dur:.1f} s</div>')
        side = f'<div class="gd-side">{side}</div>'
    html += fr + side
    s = _stage(X, cid, t, d, p, sv, html)
    # ---------------------------------------------------------------- timing
    n_g = sum(len(A.strip(x)) for x in (pr_ls if P else (pls if prompt else [])))
    t_type = 0.0
    type_d = min(1.0, max(0.35, n_g * 0.045)) if prompt else 0.0
    t0 = t_type + type_d + 0.15
    cue = _when(X, p, "at", t, d, None, None)
    if cue is not None and t0 < cue - t < d - dur - 0.4:
        t0 = cue - t
    if t0 + dur > d - 0.35:
        dur = max(0.8, d - 0.35 - t0)
        if t0 + dur > d - 0.2:
            t0 = max(0.2, d - 0.2 - dur)
    D = {"t0": round(t0, 3), "dur": round(dur, 3), "tt": t_type, "td": type_d, "ng": n_g, "P": P}
    pre = ("const D=" + _js(D) + ";const fr=q('.gd-fr'), gi=q('.gi'), NZ=qa('.nz img'), sw=q('.sw'), hl=q('.hl'), PV=qa('.pv'), pct=q('.pct'), dn=q('.done'), G=qa('.g'), cr=q('.cr');"
           "const ss=(a,b,x)=>{const u=cl((x-a)/(b-a),0,1); return u*u*(3-2*u);};")
    body = ("fr.style.transform='translateY('+(16*(1-eo(T/0.5)))+'px)';"
            "const ng=G.length; const nt=Math.max(Math.min(ng,2),Math.floor(cl((T-D.tt)/Math.max(0.05,D.td),0,1)*ng+1e-6)); for(let i=0;i<ng;i++) G[i].style.visibility=i<nt?'inherit':'hidden';"
            "if(cr){ if(nt>0&&nt<=ng&&ng){const g=G[Math.max(0,nt-1)]; cr.style.left=(g.offsetLeft+g.offsetWidth+g.parentNode.offsetLeft+g.parentNode.parentNode.offsetLeft+4)+'px'; cr.style.top=(g.parentNode.offsetTop+g.parentNode.parentNode.offsetTop+g.offsetHeight*0.12)+'px'; cr.style.height=(g.offsetHeight*0.8)+'px';}"
            " else if(ng){const g=G[0]; cr.style.left=(g.parentNode.parentNode.offsetLeft)+'px'; cr.style.top=(g.parentNode.offsetTop+g.parentNode.parentNode.offsetTop+g.offsetHeight*0.12)+'px'; cr.style.height=(g.offsetHeight*0.8)+'px';}"
            " cr.style.opacity=(T<D.t0+D.dur)?((Math.floor(T*2.2)%2===0||T<D.tt+D.td)?1:0):0;}"
            "const u=cl((T-D.t0)/D.dur,0,1); const pr=u<0.5?2*u*u*0+u:u; const prog=1-Math.pow(1-u,1.6)*(1-u*0.0);"
            "const p=T<D.t0?0:prog;"
            "const blur=40*(1-ss(0.35,0.9,p)); gi.style.filter='blur('+blur.toFixed(2)+'px) saturate('+(1.25-0.25*ss(0.35,0.9,p)).toFixed(3)+')';"
            "gi.style.transform='scale('+(1.03-0.03*ss(0.35,0.9,p)+0.06*(blur/40))+') translate('+(Math.sin(T*0.9)*1.2*(blur/40))+'%,'+(Math.cos(T*0.7)*1.0*(blur/40))+'%)';"
            "const no=0.4*(1-ss(0.35,0.9,p))+0.25*(1-cl(T/0.6,0,1))*0; const fi=Math.floor(T*15)%NZ.length;"
            "for(let i=0;i<NZ.length;i++){NZ[i].style.opacity=i===fi?no:0; NZ[i].style.transform='translate('+(Math.sin(T*1.3+i)*1.5).toFixed(2)+'%,'+(Math.cos(T*1.1+i*2)*1.5).toFixed(2)+'%)';}"
            "hl.style.width=(p*100).toFixed(2)+'%'; hl.style.opacity=p>=1?Math.max(0,1-(T-D.t0-D.dur)/0.4):1;"
            "PV.forEach(e=>e.textContent=String(Math.floor(p*100+1e-6)));"
            "if(pct){pct.style.opacity=(1-ss(0.62,0.92,p));}"
            "const s0=D.t0+D.dur-0.16; const su=cl((T-s0)/0.2,0,1); sw.style.opacity=(su>0&&su<1)?1:0; sw.style.transform='translateX('+(-110+220*su)+'%)';"
            "dn.style.opacity=cl((T-D.t0-D.dur-0.05)/0.25,0,1); dn.style.transform='translateY('+(-10*(1-eo((T-D.t0-D.dur-0.05)/0.3)))+'px)';")
    _drive(X, s, t, d, pre, body)
    X.sfx(t + t0, "whoosh_soft", 0.3)
    X.sfx(t + t0 + dur - 0.06, "pop", 0.45, at="hit")
    _hold(X, s, t + t0 + dur + 0.1, t + d, 1.03)


# ================================================================================================ placeholder_pop
PP_CSS = r"""
.a7-root .pp-ws { position:absolute; border-radius:var(--a7-r); background:color-mix(in srgb, var(--card-fg) 4%, transparent);
  box-shadow:inset 0 0 0 2px color-mix(in srgb, var(--fg) 8%, transparent); }
.a7-root .pp-bx { position:absolute; left:0; top:0; box-sizing:border-box; overflow:hidden; }
.a7-root .pp-bx .bgc { position:absolute; inset:0; background:var(--card); border-radius:inherit; }
.a7-root .pp-st { position:absolute; display:flex; align-items:center; gap:.4em; font-family:var(--f-body); font-weight:800; color:var(--card-fg); white-space:nowrap; z-index:3;
  padding:.35em .7em; border-radius:99px; background:var(--card); box-shadow:0 0 0 2px color-mix(in srgb, var(--mark-card) 40%, transparent), 0 10px 30px rgba(0,0,0,.18); }
.a7-root .pp-st .sp { color:var(--mark-card); display:inline-block; }
.a7-root .pp-nb { position:absolute; box-sizing:border-box; border-radius:calc(var(--a7-r) * .5); background:var(--card); opacity:.58;
  box-shadow:0 0 0 2px color-mix(in srgb, var(--card-fg) 10%, transparent); overflow:hidden; }
.a7-root .pp-bx .ct { position:absolute; left:0; top:0; }
.a7-root .pp-sv { position:absolute; left:0; top:0; overflow:visible; pointer-events:none; }
.a7-root .pp-sv rect { fill:none; stroke:color-mix(in srgb, var(--card-fg) 55%, transparent); stroke-width:3; stroke-dasharray:8 6; }
.a7-root .pp-sv rect.so { stroke:color-mix(in srgb, var(--card-fg) 18%, transparent); stroke-dasharray:none; opacity:0; }
.a7-root .pp-bd { position:absolute; left:0; top:0; z-index:5; opacity:0; box-shadow:0 8px 20px rgba(0,0,0,.25); }
.a7-root .pp-cap .ttl { color:var(--fg); }
.a7-root .pp-cap .lbl { color:var(--muted); white-space:normal; }
.a7-root .pp-doc .h { position:absolute; font-family:var(--f-display); font-weight:900; line-height:1.1; color:var(--card-fg); }
.a7-root .pp-doc .ln { position:absolute; display:flex; align-items:baseline; gap:.5em; font-family:var(--f-body); font-weight:700; line-height:1.3; color:var(--card-fg); white-space:nowrap; }
.a7-root .pp-doc .ln b { flex:none; width:.42em; height:.42em; border-radius:50%; background:var(--mark-card); transform:translateY(-.12em); }
.a7-root .pp-doc .rule { position:absolute; height:4px; background:var(--mark-card); border-radius:2px; }
.a7-root .pp-tb { position:absolute; border-collapse:collapse; font-family:var(--f-body); font-weight:700; color:var(--card-fg); }
.a7-root .pp-tb td, .a7-root .pp-tb th { border-bottom:2px solid color-mix(in srgb, var(--card-fg) 12%, transparent); text-align:left; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; padding:0 .5em 0 0; }
.a7-root .pp-tb th { color:var(--mark-card); font-weight:900; }
.a7-root .pp-tb td.n { font-family:var(--f-num, var(--f-display)); font-variant-numeric:tabular-nums; text-align:right; }
.a7-root .pp-img img { position:absolute; object-fit:cover; }
"""


def _pp_lines(F, v, key, mx):
    if v is None:
        return []
    if not isinstance(v, list):
        v = [v]
    out = [A.strip(_str(x)) for x in v if _str(x)]
    if len(out) > mx:
        _fail(F, f"`{key}` 最多 {mx} 行（现在 {len(out)} 行）")
    return out


def placeholder_pop(X, cid, t, d, p):
    """占位成形 Placeholder Pop: the workspace is populated from the first frame — neighbouring real cards, and the
    new card already at full size inside a dashed outline: its title is readable, its real lines (or picture) are still
    out of focus while a bright band sweeps through them, with a spinner and the elapsed seconds. On the cue width,
    height and radius spring from 97 % to 100 % (never `scale`), the lines snap into focus, the dashes turn solid, a check
    badge pops. Further real lines (`content.more`) continue at 55 % contrast past the bottom edge."""
    F = "placeholder_pop"
    kind = _str(p.get("kind")).lower()
    content = p.get("content")
    if not kind:
        if p.get("image") or (isinstance(content, dict) and content.get("image")):
            kind = "image"
        elif isinstance(content, dict) and content.get("rows"):
            kind = "table"
        else:
            kind = "doc"
    if kind not in ("doc", "image", "table"):
        _fail(F, f"`kind` 只能是 doc / image / table（现在是 {kind!r}）")
    miss = []
    if content in (None, "", [], {}) and not (kind == "image" and p.get("image")):
        miss.append("`content`（生成出来的内容：doc 写 {title, lines, more}，image 写图片路径，table 写 {cols, rows}）")
    skel = _need(F, t, p, miss)
    wait = _num(F, p, "wait", 1.8, 0.3, 30)
    caption = _str(p.get("caption"))
    sub = _str(p.get("sub"))
    label = _str(p.get("label")) or {"doc": "正在生成文档…", "image": "正在生成图片…", "table": "正在生成表格…"}[kind]
    nbs = p.get("neighbors") or []
    if not isinstance(nbs, list):
        _fail(F, "`neighbors` 写成列表：[{\"title\": …, \"lines\": [...]}]")
    if len(nbs) > 3:
        _fail(F, f"`neighbors` 最多 3 张（现在 {len(nbs)} 张）")
    nbs = [({"title": x} if isinstance(x, str) else dict(x)) for x in nbs]
    pal, mark, mark_card, R, sv = _begin(X, p)
    X.css("fx-a7-pp", PP_CSS)
    P = X.portrait
    W, H = X.W, X.H
    # ---------------------------------------------------------------- geometry
    cap_html = ""
    nb_html = ""
    if P:
        cw = 864.0
        cx = 108.0
        top = 296.0
        if caption:
            cp, cl_ = _fit(caption, 900, 96, 96, 2, 1.1)
            cap_html = f'<div class="pp-cap"><div class="ttl" style="left:90px; top:{top:.0f}px; font-size:{cp}px">{_lines(X, cl_)}</div></div>'
            top += len(cl_) * cp * 1.1 + 28
        if nbs:
            # neighbouring cards: a row of real card heads between the caption and the new card
            nb_w = (960.0 - 16 * (len(nbs) - 1)) / len(nbs) if len(nbs) > 1 else 960.0
            for k, nb in enumerate(nbs):
                nx = 60 + k * (nb_w + 16)
                ttl = _str(nb.get("title")) or "—"
                tp2, tl2 = _fit(ttl, nb_w - 40, 44, 44, 1, 1.25)
                l1 = _pp_lines(F, nb.get("lines"), "neighbors.lines", 4)
                sub2 = ""
                if l1:
                    sp2, sl2 = _fit(l1[0], nb_w - 40, 44, 44, 1, 1.25)
                    sub2 = f'<div class="lbl mut" style="left:20px; top:{20 + tp2 * 1.25 + 4:.0f}px; font-size:{sp2}px">{X.rich(sl2[0])}</div>'
                nb_html += (f'<div class="pp-nb it0" style="left:{nx:.0f}px; top:{top:.0f}px; width:{nb_w:.0f}px; height:{44 * 1.25 * 2 + 44:.0f}px">'
                            f'<div class="lbl" style="left:20px; top:20px; font-size:{tp2}px; color:var(--card-fg)">{X.rich(tl2[0])}</div>{sub2}</div>')
            top += 44 * 1.25 * 2 + 44 + 26
        bot = 1340.0
        room = bot - top
        lab_px = 44
        txt = 46
        h_px_max = 96
    else:
        cw = 960.0
        cx = 130.0
        top = 90.0
        bot = 990.0
        room = bot - top
        lab_px = 34
        txt = 36
        h_px_max = 72
        sx = cx + cw + 90
        swd = W - sx - 90
        yy = 170.0
        if caption:
            cp, cl_ = _fit(caption, swd, 72, 48, 3, 1.15)
            cap_html += f'<div class="ttl" style="left:{sx:.0f}px; top:{yy:.0f}px; font-size:{cp}px">{_lines(X, cl_)}</div>'
            yy += len(cl_) * cp * 1.15 + 24
        if sub:
            sp_, sl = _fit(sub, swd, 40, 34, 3, 1.35)
            cap_html += f'<div class="lbl" style="left:{sx:.0f}px; top:{yy:.0f}px; font-size:{sp_}px; line-height:1.35">{_lines(X, sl)}</div>'
            yy += len(sl) * sp_ * 1.35 + 30
        if cap_html:
            cap_html = f'<div class="pp-cap">{cap_html}</div>'
        elif not nbs:
            cx = (W - cw) / 2                            # nothing stands beside the new card: the middle of the frame
        for k, nb in enumerate(nbs):
            ttl = _str(nb.get("title")) or "—"
            tp2, tl2 = _fit(ttl, swd - 40, 36, 34, 1, 1.25)
            l1 = _pp_lines(F, nb.get("lines"), "neighbors.lines", 4)
            hh = 20 + tp2 * 1.25 + (34 * 1.3 + 8 if l1 else 0) + 20
            sub2 = ""
            if l1:
                sp2, sl2 = _fit(l1[0], swd - 40, 34, 34, 1, 1.3)
                sub2 = f'<div class="lbl mut" style="left:20px; top:{20 + tp2 * 1.25 + 8:.0f}px; font-size:{sp2}px">{X.rich(sl2[0])}</div>'
            if yy + hh > H - 60:
                break
            nb_html += (f'<div class="pp-nb it0" style="left:{sx:.0f}px; top:{yy:.0f}px; width:{swd:.0f}px; height:{hh:.0f}px">'
                        f'<div class="lbl" style="left:20px; top:20px; font-size:{tp2}px; color:var(--card-fg)">{X.rich(tl2[0])}</div>{sub2}</div>')
            yy += hh + 16
    ip = 54.0 if P else 46.0
    ct = ""
    ch = room
    if kind == "doc":
        if isinstance(content, str):
            content = {"title": content}
        if not isinstance(content, dict):
            content = {"title": "—"} if skel else _fail(F, "`content` 在 doc 里写成 {\"title\": …, \"lines\": [...], \"more\": [...]}")
        dt = _str(content.get("title")) or "—"
        lines = _pp_lines(F, content.get("lines"), "content.lines", 8)
        more = _pp_lines(F, content.get("more"), "content.more", 12)
        hp, hl = _fit(dt, cw - 2 * ip, h_px_max, h_px_max if P else 52, 2, 1.1)
        y = ip
        ct += f'<div class="h it" style="left:{ip:.0f}px; top:{y:.0f}px; font-size:{hp}px">{_lines(X, hl)}</div>'
        y += len(hl) * hp * 1.1 + 20
        ct += f'<i class="rule it" style="left:{ip:.0f}px; top:{y:.0f}px; width:{min(220, cw * 0.3):.0f}px"></i>'
        y += 40
        lh = txt * 1.3 + (26 if P else 18)
        # two-line items only when the whole list still ends inside the readable zone
        tall = sum(lh + (len(_fit(ln, cw - 2 * ip - txt, txt, txt, 2, 1.3)[1]) - 1) * txt * 1.3 for ln in lines)
        wrap = 2 if top + y + tall <= bot else 1
        for ln in lines:
            lp, ll = _fit(ln, cw - 2 * ip - txt, txt, txt, wrap, 1.3)
            ct += f'<div class="ln it" style="left:{ip:.0f}px; top:{y:.0f}px; font-size:{lp}px"><b></b><span>{"<br>".join(X.rich(q_) for q_ in ll)}</span></div>'
            y += lh + (len(ll) - 1) * txt * 1.3
        # further real lines of the same document, quieter, continuing past the readable zone (picture, not reading)
        y += 6
        for ln in more:
            lp, ll = _fit(ln, cw - 2 * ip - txt, txt, txt, 2, 1.3)
            ct += (f'<div class="ln it mo" data-safe="ignore" data-layout-ignore style="left:{ip:.0f}px; top:{y:.0f}px; font-size:{lp}px"><b></b><span>{"<br>".join(X.rich(q_) for q_ in ll)}</span></div>')
            y += lh + (len(ll) - 1) * txt * 1.3
        ct = f'<div class="pp-doc">{ct}</div>'
        ch = (H - top + 120) if P else room
    elif kind == "image":
        src = p.get("image") or (content.get("image") if isinstance(content, dict) else content)
        url = _image_url(X, F, src) if src else None
        icap = _str(content.get("caption")) if isinstance(content, dict) else ""
        if url:
            from PIL import Image
            try:
                with Image.open(X.out / url) as im:
                    iw_, ih_ = im.size
            except Exception:
                iw_, ih_ = 4, 3
        else:
            iw_, ih_ = 4, 3
        capb = (txt * 1.3 + 2 * 22) if icap else 0
        if icap:                       # its caption is the card's last line and ends above the subtitle
            room = (1290.0 if P else 918.0) + 22 - top
        ch = min(room, cw * ih_ / iw_ + capb)
        imh = ch - capb
        ct = f'<div class="pp-img"><img class="it" src="{url}" alt="" style="left:0; top:0; width:{cw:.0f}px; height:{imh:.0f}px">' if url else '<div class="pp-img">'
        if icap:
            cp2, cl2 = _fit(icap, cw - 2 * ip, txt, txt, 1, 1.3)
            ct += f'<div class="lbl it" style="left:{ip:.0f}px; top:{imh + 22:.0f}px; font-size:{cp2}px; color:var(--card-fg)">{X.rich(cl2[0])}</div>'
        ct += "</div>"
    else:
        if not isinstance(content, dict) or not isinstance(content.get("rows"), list):
            if skel:
                content = {"cols": ["—"], "rows": [["—"]]}
            else:
                _fail(F, "`content` 在 table 里写成 {\"cols\": [...], \"rows\": [[...], ...]}")
        cols = [str(c) for c in (content.get("cols") or [])]
        rows = [[str(c) for c in r] for r in content["rows"]]
        if len(rows) > 9:
            _fail(F, f"表格最多 9 行（现在 {len(rows)} 行）")
        nc = max([len(cols)] + [len(r) for r in rows])
        if nc > 4:
            _fail(F, f"表格最多 4 列（现在 {nc} 列）")
        rh = txt * 1.3 + (34 if P else 24)
        cwid = []
        for j in range(nc):
            wj = 0
            for r in ([cols] if cols else []) + rows:
                if j < len(r):
                    wj = max(wj, FT.width(r[j]))
            cwid.append(max(2.0, wj))
        tot = sum(cwid)
        avail = cw - 2 * ip
        tpx = txt
        if tot * txt > avail * 0.94:
            tpx = max(34 if P else 28, int(avail * 0.94 / tot))
        widths = [avail * c / tot for c in cwid]
        tb = f'<table class="pp-tb it" style="left:{ip:.0f}px; top:{ip:.0f}px; width:{avail:.0f}px; font-size:{tpx}px; table-layout:fixed">'
        tb += "<colgroup>" + "".join(f'<col style="width:{w_:.0f}px">' for w_ in widths) + "</colgroup>"
        if cols:
            tb += "<tr>" + "".join(f'<th style="height:{rh:.0f}px">{X.rich(c)}</th>' for c in cols + [""] * (nc - len(cols))) + "</tr>"
        figure = re.compile(r"[\d.,%+\-−¥$ ]+[a-zA-Z%万亿个行次秒s]*")
        for r in rows:
            tb += "<tr>"
            for c in r + [""] * (nc - len(r)):
                kind = "n" if figure.fullmatch(c.strip() or "x") else ""
                tb += f'<td class="{kind}" style="height:{rh:.0f}px">{X.rich(c)}</td>'
            tb += "</tr>"
        tb += "</table>"
        ct = tb
        nr = len(rows) + (1 if cols else 0)
        ch = min(room, ip * 2 + rh * nr)
    cy = top if P else top + max(0.0, (room - ch) / 2)
    pw0 = cw * 0.97
    ph0 = ch * 0.97
    pcx = cx + cw / 2
    pcy = cy + ch / 2
    r_ph = max(R, 28.0)
    r_fin = R * 0.6
    vis_b = min(ch, bot - cy) if P else ch - 140      # 16:9: clear of the caption line at the frame bottom
    st_html = (f'<div class="pp-st" style="right:28px; top:{vis_b - lab_px * 1.25 - 64:.0f}px; font-size:{lab_px}px"><span class="sp" style="width:1.1em; height:1.1em">{SPIN}</span>'
               f'<span>{X.rich(label)}</span><span class="mono mut pp-el">0.0s</span></div>')
    bx = (f'<div class="pp-bx" style="width:{pw0:.0f}px; height:{ph0:.0f}px"><div class="bgc"></div>'
          f'<div class="ct" style="width:{cw:.0f}px; height:{ch:.0f}px">{ct}</div>{st_html}</div>')
    svg = (f'<svg class="pp-sv" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect class="da" x="0" y="0" width="10" height="10" rx="10"/>'
           f'<rect class="so" x="0" y="0" width="10" height="10" rx="10"/></svg>')
    bd_z = 76 if P else 58
    badge = f'<span class="ck pp-bd" style="width:{bd_z}px; height:{bd_z}px">{TICK}</span>'
    ws = ""
    if P:
        ws = f'<div class="pp-ws" style="left:60px; top:{cy - 30:.0f}px; width:960px; height:{H - cy + 140:.0f}px"></div>'
    html = cap_html + nb_html + ws + bx + svg + badge
    s = _stage(X, cid, t, d, p, sv, html)
    # ---------------------------------------------------------------- timing
    t_pop = 0.35 + wait
    cue = _when(X, p, "at", t, d, None, None)
    if cue is not None and 0.6 < cue - t < d - 0.9:
        t_pop = cue - t
    t_pop = min(max(0.6, t_pop), max(0.6, d - 1.0))
    D = {"tp": round(t_pop, 3), "pw": pw0, "ph": ph0, "cx": pcx, "cy": pcy, "fx": cx, "fy": cy, "fw": cw, "fh": ch,
         "r0": r_ph, "r1": r_fin, "bz": bd_z, "bl": 7 if P else 5.5, "dur": SP.feel("heavy").dur}
    pre = ("const D=" + _js(D) + ";" + FMT_JS + "const bx=q('.pp-bx'), ct=q('.pp-bx .ct'), st=q('.pp-st'), sp=q('.pp-st .sp'), el=q('.pp-el'), da=q('.pp-sv .da'), so=q('.pp-sv .so'), bd=q('.pp-bd'), IT=qa('.ct .it');"
           "const HV=(window.H9SP&&H9SP.heavy)||(u=>1-Math.pow(1-u,3)); const BO=(window.H9SP&&H9SP.bounce)||(u=>1-Math.pow(1-u,3));")
    body = ("let x,y,w,h,r;"
            "if(T<D.tp){const pu=1+0.006*Math.sin(2*Math.PI*T/0.95); w=D.pw*pu; h=D.ph*pu; x=D.cx-w/2; y=D.cy-h/2; r=D.r0;}"
            "else {const u=cl((T-D.tp)/D.dur,0,1); const e=HV(u); const w0=D.pw, h0=D.ph, x0=D.cx-w0/2, y0=D.cy-h0/2;"
            " w=w0+(D.fw-w0)*e; h=h0+(D.fh-h0)*e; x=x0+(D.fx-x0)*e; y=y0+(D.fy-y0)*e; r=D.r0+(D.r1-D.r0)*Math.min(1,e);}"
            "bx.style.transform='translate('+x.toFixed(1)+'px,'+y.toFixed(1)+'px)'; bx.style.width=w.toFixed(1)+'px'; bx.style.height=h.toFixed(1)+'px'; bx.style.borderRadius=r.toFixed(1)+'px';"
            "const off='translate('+((w-D.fw)/2).toFixed(1)+'px,'+((h-D.fh)/2).toFixed(1)+'px)'; ct.style.transform=off;"
            "st.style.opacity=1-cl((T-D.tp)/0.15,0,1);"
            # draft state: the real content itself, out of focus, a bright band sweeping through it every 1.3 s
            "const dr=T<D.tp+0.05; const sw=(T%1.3)/1.3; const mk=dr?'linear-gradient(105deg, rgba(0,0,0,.5) 38%, #000 50%, rgba(0,0,0,.5) 62%)':'none';"
            "ct.style.webkitMaskImage=mk; ct.style.maskImage=mk; ct.style.webkitMaskSize='300% 100%'; ct.style.maskSize='300% 100%'; const mp=(110-120*sw).toFixed(1)+'% 0'; ct.style.webkitMaskPosition=mp; ct.style.maskPosition=mp;"
            "for(let i=0;i<IT.length;i++){const E=IT[i], u=eo(cl((T-D.tp-0.05-i*0.045)/0.3,0,1)); const mo=E.classList.contains('mo')?0.55:1; const hd=E.classList.contains('h'); const b0=E.tagName==='IMG'?30:(hd?0:D.bl);"
            " E.style.opacity=((hd?0.8:0.62)+(1-(hd?0.8:0.62))*u)*mo; const b=b0*(1-u); E.style.filter=b>0.05?'blur('+b.toFixed(2)+'px)':'none';}"
            "sp.style.transform='rotate('+(T*400)+'deg)'; el.textContent=fmt(Math.min(T,D.tp));"
            "for(const R_ of [da,so]){R_.setAttribute('x',(x+1.5).toFixed(1)); R_.setAttribute('y',(y+1.5).toFixed(1)); R_.setAttribute('width',Math.max(1,w-3).toFixed(1)); R_.setAttribute('height',Math.max(1,h-3).toFixed(1)); R_.setAttribute('rx',Math.max(0,r-1.5).toFixed(1));}"
            "da.style.strokeDashoffset=(-T*16).toFixed(2); const sl=cl((T-D.tp)/0.3,0,1); da.style.opacity=1-sl; so.style.opacity=sl;"
            "const bu=cl((T-D.tp-0.25)/0.6,0,1); bd.style.opacity=T>D.tp+0.25?1:0; bd.style.transform='translate('+(D.fx+D.fw-D.bz*0.62).toFixed(1)+'px,'+(D.fy-D.bz*0.38).toFixed(1)+'px) scale('+(0.4+0.6*BO(bu)).toFixed(3)+')'; bd.style.setProperty('--ck',1-eo(cl((T-D.tp-0.32)/0.25,0,1)));"
            "qa('.it0').forEach((e,i)=>{e.style.transform='translateY('+(8*(1-eo(T/0.4))).toFixed(1)+'px)';});")
    _drive(X, s, t, d, pre, body)
    X.sfx(t + t_pop + 0.12, "whoosh_soft", 0.3)
    X.sfx(t + t_pop + 0.3, "pop", 0.45, at="hit")
    _hold(X, s, t + t_pop + 0.8, t + d, 1.025)


# ================================================================================================ voice_orb
VO_CSS = r"""
.a7-root .vo-glow { position:absolute; border-radius:50%; pointer-events:none; }
.a7-root .vo-orb { position:absolute; overflow:hidden; }
.a7-root .vo-orb .hi { position:absolute; inset:0; border-radius:inherit; background:radial-gradient(circle at 34% 28%, rgba(255,255,255,.55), rgba(255,255,255,0) 42%); mix-blend-mode:screen; }
.a7-root .vo-orb .rim { position:absolute; inset:0; border-radius:inherit; box-shadow:inset 0 0 0 2px rgba(255,255,255,.35), inset 0 -30px 80px rgba(0,0,0,.18); }
.a7-root .vo-cap { position:absolute; font-family:var(--f-body); font-weight:800; color:var(--fg); line-height:1.3; text-align:center; }
.a7-root .vo-cap .k { display:block; font-family:var(--f-mono, monospace); font-weight:700; color:var(--mark); }
.a7-root .vo-bars { position:absolute; display:flex; align-items:center; gap:7px; }
.a7-root .vo-bars i { flex:1; border-radius:6px; background:linear-gradient(180deg, var(--mark), color-mix(in srgb, var(--mark) 55%, transparent) 50%, var(--mark)); opacity:.75; height:8px; }
.a7-root .vo-tx { position:absolute; font-family:var(--f-display); font-weight:900; color:var(--fg); line-height:1.18; text-align:center; }
.a7-root .vo-tx .g { font-style:normal; display:inline-block; }
.a7-root .vo-pool { position:absolute; pointer-events:none; }
"""


def _env_frames(F, path, start, n, fps):
    """loudness 0–1 for n frames from `start` s of an audio file (real envelope; silence → 0)."""
    from h9 import voicesync as VS
    lv, hop = VS.envelope(path, sr=8000, hop=1.0 / fps)
    out = []
    for i in range(n):
        j = int(round(start * fps)) + i
        v = 0.0
        if 0 <= j < len(lv):
            v = min(1.0, max(0.0, (lv[j] + 50.0) / 38.0))
        out.append(v)
    return out, len(lv) * hop


def voice_orb(X, cid, t, d, p):
    """语音球 Voice Orb: a soft orb that breathes; while a voice speaks its size follows the real loudness envelope
    (scale = 1 + 0.16 × smoothed level), three colour masses turn inside at 7 / 11 / 13 s periods and its outline
    wobbles on 2.4 s; when the voice stops it eases back to 1 in 0.4 s and dims 10 %. No voice → a slow breath only."""
    F = "voice_orb"
    fps = 30
    n = int(math.ceil(d * fps)) + 1
    audio = p.get("audio")
    caption = _str(p.get("caption"))
    kicker = _str(p.get("kicker"))
    start = _num(F, p, "start", 0.0, 0.0)
    delay = _num(F, p, "delay", 0.6, 0.0, max(0.0, d - 0.3))
    gain = _num(F, p, "gain", 1.0, 0.2, 4.0)
    raw = [0.0] * n
    play = None
    if audio:
        path = pathlib.Path(_path(audio))
        if not path.is_absolute():
            path = X.src / path
        if not path.exists():
            _fail(F, f"`audio` 找不到文件 {audio!r}")
        clip_len = _num(F, p, "len", None, 0.1)
        try:
            lv, total = _env_frames(F, path, start, n, fps)
        except Exception as e:
            _fail(F, f"`audio` 读不出音量（{e}）；要 ffmpeg 能打开的音频")
        play_d = min(d - delay, (clip_len if clip_len else max(0.1, total - start)))
        k0 = int(round(delay * fps))
        for i in range(n):
            j = i - k0
            if 0 <= j < len(lv) and j < play_d * fps:
                raw[i] = lv[j]
        if p.get("play", True) is not False:
            play = (path, delay, play_d)
    else:
        meta = X.v.get("meta") or {}
        voice = meta.get("voice")
        if voice and not meta.get("gaps"):
            vp = pathlib.Path(_path(voice))
            if not vp.is_absolute():
                vp = X.src / vp
            lead = float(meta.get("lead") or 0)
            try:
                lv, _tot = _env_frames(F, vp, max(0.0, t - lead), n, fps)
                raw = lv
            except Exception:
                _warn(f"{F}: meta.voice 读不出音量，球只做呼吸")
        else:
            _warn(f"{F}（{t:.2f} 秒）：没有 `audio` 也没有 meta.voice，球只做慢呼吸（不编造音量）")
    raw = [min(1.0, v * gain) for v in raw]
    # one-pole smoothing: fast attack, slower release (per frame)
    sm = []
    cur = 0.0
    for v in raw:
        k = 0.45 if v > cur else 0.16
        cur += (v - cur) * k
        sm.append(round(cur, 3))
    voiced = [i for i, v in enumerate(raw) if v > 0.18]
    t_end = (voiced[-1] + 1) / fps if voiced else None
    t_beg = voiced[0] / fps if voiced else None
    pal, mark, mark_card, R, sv = _begin(X, p)
    X.css("fx-a7-vo", VO_CSS)
    cols = p.get("colors")
    if cols is not None:
        if not isinstance(cols, list) or not cols or not all(isinstance(c, str) for c in cols):
            _fail(F, "`colors` 写 1–3 个颜色，例如 [\"#ff5a3c\", \"#2f5bff\"]")
        cols = (cols * 3)[:3]
    else:
        c0 = mark_card
        tok = X.S.get("tokens", {})
        c1_ = None
        for key in ("accent2", "alert"):
            v = tok.get(key)
            if isinstance(v, str) and v.startswith("#") and v.lower() != str(c0).lower():
                c1_ = v
                break
        r0, g0, b0 = _hex(c0)
        rf, gf, bf = _hex(pal.get("card-fg", "#ffffff") if _lum(pal.get("bg", "#111")) < 0.45 else pal.get("bg", "#ffffff"))
        c2_ = f"#{int(r0 * 0.55 + rf * 0.45):02x}{int(g0 * 0.55 + gf * 0.45):02x}{int(b0 * 0.55 + bf * 0.45):02x}"
        if not c1_:
            r1, g1, b1 = _hex(pal.get("fg", "#111"))
            c1_ = f"#{int(r0 * 0.5 + r1 * 0.5):02x}{int(g0 * 0.5 + g1 * 0.5):02x}{int(b0 * 0.5 + b1 * 0.5):02x}"
        cols = [c0, c1_, c2_]
    P = X.portrait
    W, H = X.W, X.H
    dark = _lum(pal.get("bg", "#111")) < 0.45
    text = _str(p.get("text"))
    # the spoken line, glyph by glyph: times from the word timestamps, else spread over the voiced span of the envelope
    tx_html = ""
    tx_times = []
    tx_px = 0
    tx_ls = []
    if text:
        if P:
            tx_px, tx_ls = _fit(text, 900, 112, 96, 3, 1.18)
        else:
            tx_px, tx_ls = _fit(text, 800, 96, 72, 3, 1.18)
        glyphs = list(A.strip("".join(tx_ls)))
        gt = A.spoken_units_times(X, text, t, d)
        alnum = [i for i, c in enumerate(glyphs) if c.isalnum()]
        if gt and len(gt) >= len(alnum):
            tm = [None] * len(glyphs)
            for k_, gi in enumerate(alnum):
                tm[gi] = gt[k_] - t
        elif t_beg is not None and t_end is not None:
            tm = [None] * len(glyphs)
            for k_, gi in enumerate(alnum):
                tm[gi] = t_beg + (t_end - t_beg) * k_ / max(1, len(alnum))
        else:
            tm = [0.4 + 0.08 * i for i in range(len(glyphs))]
            _warn(f"{F}: `text` 没有逐字时间也没有声音，按固定节奏出字")
        last = 0.0
        for i in range(len(tm)):
            if tm[i] is None:
                tm[i] = last
            last = tm[i]
        tx_times = [round(v, 3) for v in tm]
        k_ = 0
        for ln in tx_ls:
            row = ""
            for c in A.strip(ln):
                row += f'<i class="g">{_html.escape(c)}</i>'
                k_ += 1
            tx_html += f'<span style="display:block; white-space:nowrap">{row}</span>'
    if P:
        ty0 = 300.0
        tx_h = len(tx_ls) * tx_px * 1.18 if text else 0.0
        od = 600.0 if text else 660.0
        ocx = 540.0
        ocy = (ty0 + tx_h + 40 + od / 2) if text else 820.0
        gd = 1060.0
    else:
        ocx, ocy, od = (560.0, 470.0, 560.0) if text else (960.0, 450.0, 560.0)
        gd = 980.0
    # 9:16: the words under the orb end above the subtitle; when they are tall, the orb gives them the room
    cap_ls = []
    if P and (caption or kicker):
        yy = ocy + od / 2 + 46
        cap_h = 44 * 1.25 if kicker else 0.0
        if caption:
            room_l = 2 if yy + 64 * 1.3 * 2 + cap_h <= 1350 else 1
            cp, cap_ls = _fit(caption, 880, 64, 64, room_l, 1.3)
            cap_h += len(cap_ls) * cp * 1.3
        over = min(od - 400.0, yy + cap_h - 1300.0)       # the line box is 10 px taller than its glyphs
        if over > 0:
            od -= over
            ocy -= over / 2
    c1, c2, c3 = cols
    base = pal.get("card", "#ffffff") if not dark else pal.get("bg", "#111")
    glow = (f'<div class="vo-glow" style="left:{ocx - gd / 2:.0f}px; top:{ocy - gd / 2:.0f}px; width:{gd:.0f}px; height:{gd:.0f}px; '
            f'background:radial-gradient(circle, color-mix(in srgb, {c1} {38 if dark else 26}%, transparent) 0%, color-mix(in srgb, {c2} {16 if dark else 12}%, transparent) 38%, transparent 68%)"></div>')
    orb = (f'<div class="vo-orb" style="left:{ocx - od / 2:.0f}px; top:{ocy - od / 2:.0f}px; width:{od:.0f}px; height:{od:.0f}px; border-radius:50%; '
           f'background-color:{c1}; box-shadow:0 {30 if not dark else 0}px {90 if not dark else 140}px color-mix(in srgb, {c1} {45 if dark else 35}%, transparent)">'
           f'<div class="hi"></div><div class="rim"></div></div>')
    pool = ""
    bars = ""
    cap_html = ""
    nb = 56 if P else 84
    if P:
        pool = (f'<div class="vo-pool" style="left:0; top:{ocy:.0f}px; width:{W}px; height:{H - ocy + 20:.0f}px; '
                f'background:radial-gradient(ellipse 60% 70% at 50% 100%, color-mix(in srgb, {c2} {26 if dark else 18}%, transparent), transparent 75%)"></div>')
        # the lower picture: tall mirrored level bars (the real envelope, scrolling), x 60…1020, y 1380 → past the bottom
        bars = f'<div class="vo-bars" data-safe="ignore" style="left:60px; top:1380px; width:960px; height:560px">' + "<i></i>" * nb + "</div>"
        if text:
            tx_html = f'<div class="vo-tx" style="left:90px; top:{ty0:.0f}px; width:900px; font-size:{tx_px}px">{tx_html}</div>'
        if caption or kicker:
            yy = ocy + od / 2 + 46
            h_ = ""
            cp = 64
            if kicker:
                kp, kl = _fit(kicker, 880, 44, 44, 1, 1.25)
                h_ += f'<span class="k" style="font-size:{kp}px">{X.rich(kl[0])}</span>'
            if caption:
                h_ += _lines(X, cap_ls)
            cap_html = f'<div class="vo-cap" style="left:100px; top:{yy:.0f}px; width:880px; font-size:{cp}px">{h_}</div>'
    else:
        bars = f'<div class="vo-bars" data-safe="ignore" style="left:100px; top:880px; width:1720px; height:220px">' + "<i></i>" * nb + "</div>"
        if text:
            tx_html = f'<div class="vo-tx" style="left:960px; top:200px; width:860px; font-size:{tx_px}px; text-align:left">{tx_html}</div>'
        if caption or kicker:
            h_ = ""
            if kicker:
                h_ += f'<span class="k" style="font-size:34px">{X.rich(kicker)}</span>'
            cp = 48
            if text:
                yy = 200 + len(tx_ls) * tx_px * 1.18 + 30
                if caption:
                    cp, cl_ = _fit(caption, 860, 48, 34, 2, 1.3)
                    h_ += _lines(X, cl_)
                cap_html = f'<div class="vo-cap" style="left:960px; top:{yy:.0f}px; width:860px; font-size:{cp}px; text-align:left">{h_}</div>'
            else:
                yy = ocy + od / 2 + 44
                if caption:
                    cp, cl_ = _fit(caption, 1400, 56, 40, 1, 1.3)
                    h_ += _lines(X, cl_)
                cap_html = f'<div class="vo-cap" style="left:260px; top:{yy:.0f}px; width:1400px; font-size:{cp}px">{h_}</div>'
    html = pool + glow + orb + bars + tx_html + cap_html
    s = _stage(X, cid, t, d, p, sv, html)
    if play:
        _av = A.load("_av")
        _av.audio(X, cid, play[0], t + play[1], play[2], start=start, vol=1.0)
    D = {"lv": sm, "fps": fps, "te": t_end, "tb": t_beg, "c": [c1, c2, c3], "nb": nb, "dark": dark, "gt": tx_times}
    pre = ("const D=" + _js(D) + ";const orb=q('.vo-orb'), gl=q('.vo-glow'), cap=q('.vo-cap'), BR=qa('.vo-bars i'), pool=q('.vo-pool'), GL=qa('.vo-tx .g');"
           "const BO=(window.H9SP&&H9SP.bounce)||(u=>1-Math.pow(1-u,3));"
           "const lvAt=(T)=>{const f=T*D.fps; const i=Math.floor(f); if(i<0) return 0; if(i>=D.lv.length-1) return D.lv[D.lv.length-1]||0; const a=D.lv[i], b=D.lv[i+1]; return a+(b-a)*(f-i);};")
    body = ("const g=cl(T/0.5,0,1); const grow=0.93+0.07*BO(g); const L=lvAt(T);"
            "const br=1+0.012*Math.sin(2*Math.PI*T/4.2); let sc=grow*(br+0.16*L);"
            "let dim=1; if(D.te!==null&&T>D.te){dim=1-0.1*eo((T-D.te)/0.4);}"
            "orb.style.transform='scale('+sc.toFixed(4)+')'; orb.style.opacity=dim; orb.style.filter='brightness('+dim.toFixed(3)+')';"
            "const rr=[]; for(let i=0;i<4;i++){rr.push(50+8*Math.sin(2*Math.PI*T/2.4+i*0.9+(i%2)*1.7));}"
            "const pc=v=>v.toFixed(2)+'%'; orb.style.borderRadius=pc(rr[0])+' '+pc(100-rr[0])+' '+pc(100-rr[1])+' '+pc(rr[1])+' / '+pc(rr[2])+' '+pc(rr[3])+' '+pc(100-rr[3])+' '+pc(100-rr[2]);"
            "const pp=(per,ph)=>{const a=2*Math.PI*T/per+ph; return [(50+30*Math.cos(a)).toFixed(1), (50+30*Math.sin(a)).toFixed(1)];};"
            "const a1=pp(7,0), a2=pp(11,2.1), a3=pp(13,4.2);"
            "orb.style.backgroundImage='radial-gradient(circle at '+a1[0]+'% '+a1[1]+'%, '+D.c[0]+' 0%, transparent 58%), radial-gradient(circle at '+a2[0]+'% '+a2[1]+'%, '+D.c[1]+' 0%, transparent 60%), radial-gradient(circle at '+a3[0]+'% '+a3[1]+'%, '+D.c[2]+' 0%, transparent 62%)';"
            "gl.style.transform='scale('+(0.92+0.08*eo(g)+0.12*L).toFixed(4)+')'; gl.style.opacity=(0.75+0.25*L)*dim;"
            "if(pool){pool.style.opacity=0.7+0.3*L;}"
            # the real waveform scrolls right to left through "now" at the centre: left spoken (bright), right still to come
            # after the voice stops the window slides back over what was said and rests there
            "const mid=(BR.length-1)/2, st=1.5/D.fps; let Tc=T; if(D.te!==null&&T>D.te){Tc=D.te-Math.min(mid*st*0.92,Math.max(0,(D.te-D.tb)/2))*eio(cl((T-D.te)/0.9,0,1));}"
            "for(let i=0;i<BR.length;i++){const tt=Tc+(i-mid)*st; const v=tt<0?0:lvAt(tt); BR[i].style.height=(10+v*(BR[i].parentNode.offsetHeight-10)).toFixed(1)+'px'; const near=Math.max(0,1-Math.abs(tt-T)/(3*st)); BR[i].style.opacity=(tt<=T?0.62+0.38*near:0.26+0.5*near).toFixed(3);}"
            "for(let i=0;i<GL.length;i++){const u=cl((T-D.gt[i])/0.18,0,1); GL[i].style.opacity=(0.34+0.66*u).toFixed(3); GL[i].style.transform='translateY('+(18*(1-eo(u))).toFixed(1)+'px)'; GL[i].style.color=(u>0&&T-D.gt[i]<0.35)?'var(--mark)':'';}"
            "if(cap){cap.style.transform='translateY('+(16*(1-eo(cl(T/0.4,0,1)))).toFixed(1)+'px)';}")
    _drive(X, s, t, d, pre, body)
    X.sfx(t + 0.05, "whoosh_soft", 0.25)
    if t_end is not None:
        _hold(X, s, t + t_end + 0.4, t + d, 1.02)
    elif t_beg is None:
        _hold(X, s, t + 0.8, t + d, 1.03)


# ================================================================================================ multi_cursor
MC_CSS = r"""
.a7-root .mc-doc { position:absolute; }
.a7-root .mc-doc .h { position:absolute; font-family:var(--f-body); font-weight:900; color:var(--card-fg); white-space:nowrap; line-height:1.2; }
.a7-root .mc-doc .bd { position:absolute; font-family:var(--f-body); font-weight:700; line-height:1.4; overflow-wrap:anywhere; color:color-mix(in srgb, var(--card-fg) 78%, transparent); }
.a7-root .mc-doc .bd .ty i { font-style:normal; visibility:hidden; }
.a7-root .mc-doc .sel { position:relative; }
.a7-root .mc-doc .sel::before { content:""; position:absolute; left:-.08em; right:-.08em; top:.08em; bottom:.02em; border-radius:6px;
  background:color-mix(in srgb, var(--sc) 32%, transparent); transform-origin:0 50%; transform:scaleX(var(--sx, 0)); z-index:-1; }
.a7-root .mc-doc .slot { display:inline-block; vertical-align:-.28em; border-radius:12px; box-sizing:border-box;
  border:3px dashed color-mix(in srgb, var(--card-fg) 38%, transparent); margin-left:.25em; }
.a7-root .mc-doc .mo-b { opacity:.55; }
.a7-root .mc-doc .blk { position:absolute; border-radius:calc(var(--a7-r) * .4); background:color-mix(in srgb, var(--card-fg) 3%, transparent); }
.a7-root .mc-doc .blk .bar { position:absolute; left:0; top:0; bottom:0; width:6px; border-radius:3px; }
.a7-root .mc-chip { position:absolute; left:0; top:0; display:flex; align-items:center; gap:.4em; border-radius:12px; box-sizing:border-box;
  font-family:var(--f-body); font-weight:800; white-space:nowrap; color:#fff; z-index:20; }
.a7-root .mc-chip img { height:100%; aspect-ratio:1; object-fit:cover; border-radius:8px; }
.a7-root .mc-cur { position:absolute; left:0; top:0; z-index:30; pointer-events:none; }
.a7-root .mc-cur svg { position:absolute; left:-5px; top:-3px; filter:drop-shadow(0 4px 8px rgba(0,0,0,.35)); }
.a7-root .mc-tag { position:absolute; left:0; top:0; z-index:31; padding:.12em .55em .16em; border-radius:10px; font-family:var(--f-body); font-weight:800; color:#fff; white-space:nowrap; }
.a7-root .mc-tr { position:absolute; left:0; top:0; border-radius:50%; z-index:29; }
.a7-root .mc-car { position:absolute; left:0; top:0; width:5px; z-index:25; opacity:0; }
.a7-root .mc-sweep { position:absolute; pointer-events:none; opacity:0; z-index:28;
  background:linear-gradient(180deg, transparent, color-mix(in srgb, var(--mark-card) 22%, transparent) 45%, color-mix(in srgb, #fff 30%, transparent) 50%, color-mix(in srgb, var(--mark-card) 22%, transparent) 55%, transparent); }
"""

CURSOR_SVG = ('<svg viewBox="0 0 24 24" width="{z}" height="{z}"><path d="M4 2.5 L4 19.5 L8.6 15.4 L11.6 22 L14.6 20.7 L11.7 14.2 L18 14.2 Z" '
              'fill="{c}" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></svg>')


def _mc_actions(F, ag, i):
    acts = ag.get("actions")
    if acts is None:
        one = {}
        for k in ("do", "type", "select", "drag", "text", "at"):
            if k in ag:
                one[k] = ag[k]
        acts = [one] if one else []
    if not isinstance(acts, list) or not acts:
        _fail(F, f"`agents` 第 {i + 1} 个缺动作：写 \"type\": \"打进去的字\" / \"select\": \"要选中的字\" / \"drag\": \"拖进来的标签或图片\"")
    out = []
    for j, a in enumerate(acts):
        if isinstance(a, str):
            a = {"type": a}
        if not isinstance(a, dict):
            _fail(F, f"`agents` 第 {i + 1} 个的第 {j + 1} 个动作要写成对象")
        do = _str(a.get("do"))
        txt = None
        for k in ("type", "select", "drag"):
            if a.get(k) is not None:
                do = do or k
                txt = _str(a.get(k))
        if txt is None:
            txt = _str(a.get("text"))
        if do not in ("type", "select", "drag"):
            _fail(F, f"`agents` 第 {i + 1} 个的动作只能是 type / select / drag（现在是 {do!r}）")
        if not txt:
            _fail(F, f"`agents` 第 {i + 1} 个的 {do} 动作缺内容")
        if do == "type" and len(txt) > 40:
            _fail(F, f"`agents` 第 {i + 1} 个打的字最多 40 个（现在 {len(txt)} 个）")
        out.append({"do": do, "text": txt, "at": a.get("at")})
    return out


def multi_cursor(X, cid, t, d, p):
    """多人同屏 Multi Cursor: one document, 2–5 labelled cursors (own colour and name tag) working at once — typing
    in their colour with a caret, selecting a phrase, dragging a chip into a slot. Cursors travel on bowed eased
    paths with pauses, tags lag 4 frames, each has a tiny trail and a 1–2 px idle drift. Landing: all pause and the
    finished document gets one highlight sweep."""
    F = "multi_cursor"
    agents = p.get("agents")
    doc = p.get("doc")
    miss = []
    if not isinstance(agents, list) or not agents:
        miss.append("`agents`（2–5 个：name 名字、block 在哪一段、type / select / drag 做什么）")
    if not doc:
        miss.append("`doc`（文档：{title, blocks: [{h 小标题, text 已有的字}]}）")
    if _need(F, t, p, miss):
        agents = agents or [{"name": "A", "type": "—"}, {"name": "B", "type": "—"}]
        doc = doc or {"title": "—", "blocks": [{"h": "—"}, {"h": "—"}]}
    if len(agents) < 2 or len(agents) > 5:
        _fail(F, f"`agents` 要 2–5 个（现在 {len(agents)} 个）")
    if isinstance(doc, list):
        doc = {"blocks": doc}
    if not isinstance(doc, dict):
        _fail(F, "`doc` 写成 {\"title\": …, \"blocks\": [{\"h\": …, \"text\": …}]}")
    blocks = doc.get("blocks") or []
    if not isinstance(blocks, list):
        _fail(F, "`doc.blocks` 要是列表")
    blocks = [({"text": b} if isinstance(b, str) else dict(b)) for b in blocks]
    while len(blocks) < len(agents):
        blocks.append({})
    if len(blocks) > 6:
        _fail(F, f"`doc.blocks` 最多 6 段（现在 {len(blocks)} 段）")
    title = _str(doc.get("title"))
    ags = []
    used = set()
    for i, ag in enumerate(agents):
        if not isinstance(ag, dict):
            _fail(F, f"`agents` 第 {i + 1} 个要写成对象")
        name = _str(ag.get("name")) or f"#{i + 1}"
        b = ag.get("block", i)
        if not isinstance(b, int) or b < 0 or b >= len(blocks):
            _fail(F, f"`agents` 第 {i + 1} 个的 `block` 要是 0–{len(blocks) - 1} 的整数")
        if b in used:
            _fail(F, f"两个光标在同一段（block {b}）会互相挡住，给它们不同的 block")
        used.add(b)
        acts = _mc_actions(F, ag, i)
        ags.append({"name": name, "block": b, "acts": acts, "color": _str(ag.get("color"))})
    for a in ags:
        for ac in a["acts"]:
            if ac["do"] == "select":
                bt = A.strip(_str(blocks[a["block"]].get("text")))
                if ac["text"] not in bt:
                    _fail(F, f"「{a['name']}」要选中的「{ac['text']}」不在它那一段已有的字里（block {a['block']} 的 text）")
    pal, mark, mark_card, R, sv = _begin(X, p)
    X.css("fx-a7-mc", MC_CSS)
    auto = _agent_colors(X, p, len(ags))
    for i, a in enumerate(ags):
        if not a["color"]:
            a["color"] = auto[i]
    P = X.portrait
    W, H = X.W, X.H
    nb = len(blocks)
    # ---------------------------------------------------------------- geometry
    if P:
        px_, py_, pw_ = 60.0, 300.0, 960.0
        ph_ = H - py_ + 160
        pad = 50.0
        hpx, bpx = 48, 44
        cols = 1
        tpx_max = 96
        y0 = 34.0
        bot = 1346.0 if nb < 5 else 1290.0
        floor = 1290.0                  # words and name tags end above the subtitle
    else:
        px_, py_, pw_, ph_ = 100.0, 80.0, 1720.0, 920.0
        pad = 50.0
        hpx, bpx = 40, 36
        cols = 2
        tpx_max = 64
        y0 = 30.0
        bot = py_ + ph_ - 40
        floor = 924.0
    iw = pw_ - 2 * pad
    inner = ""
    y = y0
    if title:
        tp, tl = _fit(title, iw * (1 if P else 0.7), tpx_max, 72 if P else 48, 1, 1.15)
        inner += f'<div class="ttl" style="left:{pad:.0f}px; top:{y:.0f}px; font-size:{tp}px">{X.rich(tl[0])}</div>'
        y += tp * 1.15 + (26 if P else 20)
    # chips tray (drag sources) under the title
    drags = []
    for ai, a in enumerate(ags):
        for ac in a["acts"]:
            if ac["do"] == "drag":
                drags.append((ai, ac))
    chip_h = round(bpx * 1.22)      # fits one body line (line-height 1.4), so a dropped chip never clips its block
    chip_px = bpx
    tray_y = y
    if drags:
        y += chip_h + (30 if P else 22)
    gap_c = 40.0
    colw = (iw - gap_c * (cols - 1)) / cols
    per_col = int(math.ceil(nb / cols))
    region_h = (bot - py_ - y - (per_col - 1) * 18) / per_col
    blk_rects = []
    doc_html = ""
    agent_of = {a["block"]: ai for ai, a in enumerate(ags)}
    for bi, b in enumerate(blocks):
        c = bi // per_col if cols > 1 else 0
        r_ = bi % per_col if cols > 1 else bi
        bx = pad + c * (colw + gap_c)
        by = y + r_ * (region_h + 18)
        blk_rects.append((bx, by, colw, region_h))
        ai = agent_of.get(bi)
        colr = ags[ai]["color"] if ai is not None else "transparent"
        doc_html += (f'<div class="blk" style="left:{bx:.0f}px; top:{by:.0f}px; width:{colw:.0f}px; height:{region_h:.0f}px">'
                     f'<i class="bar" style="background:{colr}; opacity:{0.9 if ai is not None else 0}"></i></div>')
        hh = _str(b.get("h"))
        hy = by + (20 if P else 16)
        if hh:
            hp_, hl_ = _fit(hh, colw - 60, hpx, hpx - 6, 1, 1.2)
            doc_html += f'<div class="h" data-layout-allow-occlusion style="left:{bx + 30:.0f}px; top:{hy:.0f}px; font-size:{hp_}px">{X.rich(hl_[0])}</div>'
            hy += hp_ * 1.2 + 10
        # body: existing text (+ selection span) + typed text spans + drop slot
        bt = A.strip(_str(b.get("text")))
        # fit the body (existing text + typed text + drop slots) into the lines the region has: shrink to the floor,
        # then shorten the existing text (never the typed or selected words)
        avail_h = min(by + region_h - 14, floor - py_) - hy
        floor_px = 44 if P else 34
        bw_ = colw - 60
        typed_em = 0.0
        slot_px = 0.0
        has_sel = False
        if ai is not None:
            for ac in ags[ai]["acts"]:
                if ac["do"] == "type":
                    typed_em += FT.width(ac["text"]) + 0.3
                elif ac["do"] == "drag":
                    isimg_ = bool(re.search(r"\.(jpe?g|png|webp)$", ac["text"], re.I))
                    slot_px += (chip_h * 2.2 if isimg_ else FT.width(ac["text"]) * chip_px + 44) + bpx * 0.3
                else:
                    has_sel = True
        bpx_b = bpx

        def _need_lines(px_, txt_):
            return math.ceil(((FT.width(txt_) + typed_em) * px_ + slot_px) / (bw_ * 0.97))
        while bpx_b > floor_px and _need_lines(bpx_b, bt) > max(1, int(avail_h // (bpx_b * 1.4))):
            bpx_b -= 2
        nl_b = max(1, int(avail_h // (bpx_b * 1.4)))
        if _need_lines(bpx_b, bt) > nl_b and not has_sel:
            while bt and _need_lines(bpx_b, bt + "…") > nl_b:
                bt = bt[:-1]
            bt = (bt + "…") if bt else ""
        body_parts = ""
        if ai is not None:
            a = ags[ai]
            sels = [ac for ac in a["acts"] if ac["do"] == "select"]
            if sels:
                stx = sels[0]["text"]
                k = bt.find(stx)
                body_parts += _html.escape(bt[:k]) + f'<span class="sel s{ai}" data-layout-allow-occlusion style="--sc:{a["color"]}">{_html.escape(stx)}</span>' + _html.escape(bt[k + len(stx):])
            else:
                body_parts += _html.escape(bt)
            for j, ac in enumerate(a["acts"]):
                if ac["do"] == "type":
                    sp_ = " " if bt or j else ""
                    body_parts += sp_ + f'<span class="ty y{ai}_{j}" data-layout-allow-occlusion style="color:{a["color"]}">' + "".join(f"<i data-layout-allow-occlusion>{_html.escape(ch)}</i>" for ch in ac["text"]) + "</span>"
                elif ac["do"] == "drag":
                    w_chip = (FT.width(ac["text"]) * chip_px + 2 * 22) if not re.search(r"\.(jpe?g|png|webp)$", ac["text"], re.I) else chip_h * 2.2
                    body_parts += f'<span class="slot sl{ai}_{j}" style="width:{w_chip:.0f}px; height:{chip_h:.0f}px"></span>'
        else:
            body_parts = _html.escape(bt)
        # lines available in the region
        doc_html += (f'<div class="bd" data-layout-allow-occlusion style="left:{bx + 30:.0f}px; top:{hy:.0f}px; width:{colw - 60:.0f}px; max-height:{nl_b * bpx_b * 1.4 + 12:.0f}px; overflow:hidden; '
                     f'font-size:{bpx_b}px">{body_parts}</div>')
    # further real sections of the same document, quieter, running on past the readable zone (picture, not reading)
    more = doc.get("more") or []
    if not isinstance(more, list):
        _fail(F, "`doc.more` 写成列表：[{\"h\": 小标题, \"text\": 内容}]")
    if more and P:
        my_ = bot - py_ + 24
        for k_, mb in enumerate(more[:8]):
            mb = {"text": mb} if isinstance(mb, str) else dict(mb)
            if my_ > ph_ - 60:
                break
            mh = _str(mb.get("h"))
            mt = A.strip(_str(mb.get("text")))
            doc_html += f'<div class="mo-b" data-safe="ignore" data-layout-ignore style="position:absolute; left:{pad:.0f}px; top:{my_:.0f}px; width:{iw:.0f}px; height:{region_h:.0f}px">'
            yy_ = 20
            if mh:
                doc_html += f'<div class="h" style="left:30px; top:{yy_}px; font-size:{hpx}px">{X.rich(mh)}</div>'
                yy_ += int(hpx * 1.2) + 10
            if mt:
                _mp, _ml = _fit(mt, iw - 60, bpx, bpx, 1, 1.4)
                doc_html += f'<div class="bd" style="left:30px; top:{yy_}px; width:{iw - 60:.0f}px; font-size:{bpx}px; white-space:nowrap">{X.rich(_ml[0])}</div>'
            doc_html += "</div>"
            my_ += region_h + 18
    tray = ""
    chips = ""
    xx = pad
    for k, (ai, ac) in enumerate(drags):
        a = ags[ai]
        isimg = bool(re.search(r"\.(jpe?g|png|webp)$", ac["text"], re.I))
        if isimg:
            u = _image_url(X, F, ac["text"], "drag")
            cw_ = chip_h * 2.2
            inner_c = f'<img src="{u}" alt="">'
        else:
            cw_ = FT.width(ac["text"]) * chip_px + 2 * 22
            inner_c = X.rich(ac["text"])
        chips += (f'<div class="mc-chip ch{k}" data-layout-allow-occlusion data-sx="{px_ + xx:.1f}" data-sy="{py_ + tray_y:.1f}" style="width:{cw_:.0f}px; height:{chip_h:.0f}px; padding:{6 if isimg else 0}px {6 if isimg else 22}px; '
                  f'font-size:{chip_px}px; background:{a["color"]}; color:{K._on(a["color"])}">{inner_c}</div>')
        xx += cw_ + 20
    panel = f'<div class="sf mc-doc" style="left:{px_:.0f}px; top:{py_:.0f}px; width:{pw_:.0f}px; height:{ph_:.0f}px">{inner}{tray}{doc_html}</div>'
    cz = 64 if P else 50
    tag_px = 44 if P else 34
    curs = ""
    for ai, a in enumerate(ags):
        c = a["color"]
        curs += "".join(f'<i class="mc-tr t{ai}_{k}" style="width:{14 - k * 3}px; height:{14 - k * 3}px; background:{c}"></i>' for k in range(3))
        curs += f'<i class="mc-car c{ai}" style="background:{c}"></i>'
        curs += f'<div class="mc-cur u{ai}">{CURSOR_SVG.replace("{z}", str(cz)).replace("{c}", c)}</div>'
        curs += f'<div class="mc-tag g{ai}" data-layout-ignore style="font-size:{tag_px}px; background:{c}; color:{K._on(c)}">{X.rich(a["name"])}</div>'
    sweep = f'<div class="mc-sweep" style="left:{px_:.0f}px; top:{py_:.0f}px; width:{pw_:.0f}px; height:{min(ph_, bot - py_ + 60):.0f}px"></div>'
    html = panel + chips + curs + sweep
    s = _stage(X, cid, t, d, p, sv, html)
    # ---------------------------------------------------------------- schedule
    head = 0.55
    land_hold = 1.0
    work = max(1.2, d - head - land_hold - 0.4)
    plan = []
    rnd = random.Random(_seed(title, len(ags)))
    chip_k = 0
    for ai, a in enumerate(ags):
        offs = head + ai * min(0.35, work * 0.12)
        cur = offs
        seq = []
        for j, ac in enumerate(a["acts"]):
            if ac["do"] == "type":
                dur = min(2.2, max(0.6, len(ac["text"]) * 0.085))
            elif ac["do"] == "select":
                dur = 0.7
            else:
                dur = 0.9
            move = 0.55
            st = cur + move
            cue = _item_at(X, ac, t, d, None, None)
            if cue is not None and cue - t > st:
                st = cue - t
            seq.append({"do": ac["do"], "j": j, "m0": round(st - move, 3), "s": round(st, 3), "e": round(st + dur, 3),
                        "k": (chip_k if ac["do"] == "drag" else -1), "n": len(ac["text"])})
            if ac["do"] == "drag":
                chip_k += 1
            cur = st + dur + 0.25 + rnd.random() * 0.2
        plan.append(seq)
    t_end = max(sq[-1]["e"] for sq in plan)
    if t_end > d - land_hold:
        k_ = (d - land_hold - head) / max(0.1, t_end - head)
        for sq in plan:
            for it in sq:
                for key in ("m0", "s", "e"):
                    it[key] = round(head + (it[key] - head) * k_, 3)
        t_end = max(sq[-1]["e"] for sq in plan)
    t_land = round(t_end + 0.2, 3)
    starts = []
    parks = []
    for ai, a in enumerate(ags):
        bx, by, bw, bh = blk_rects[a["block"]]
        sx_ = px_ + bx + bw * (0.55 + 0.1 * ((ai * 7) % 3))
        sy_ = py_ + by + bh * 0.55
        # parked at the document's right margin beside their own section, visible from the first frame
        starts.append([round(px_ + pw_ - (90 if P else 70), 1), round(py_ + by + bh * 0.42, 1)])
        parks.append([round(px_ + bx + bw - (40 if P else 70), 1), round(py_ + by + bh * 0.42, 1)])
    D = {"pl": plan, "st": starts, "pk": parks, "tl": t_land, "n": len(ags), "W": W, "P": P, "fl": floor, "lag": 4.0 / 30, "dr": [[1.0 + (i % 3) * 0.4, 1.7 + i * 0.37] for i in range(len(ags))]}
    pre = ("const D=" + _js(D) + ";const cam=q('.cam'); const CU=[],TG=[],TR=[],CA=[];"
           "for(let i=0;i<D.n;i++){CU.push(q('.u'+i)); TG.push(q('.g'+i)); CA.push(q('.c'+i)); TR.push([0,1,2].map(k=>q('.t'+i+'_'+k)));}"
           "const loc=(el,fx,fy)=>{const c=cam.getBoundingClientRect(); const k=c.width/Math.max(1,cam.offsetWidth); const r=el.getBoundingClientRect(); return [(r.left+r.width*fx-c.left)/k,(r.top+r.height*fy-c.top)/k,r.height/k];};"
           "const CH={}; qa('.mc-chip').forEach((e,k)=>{CH[k]=e;});"
           "const bez=(a,b,u,s)=>{const dx=b[0]-a[0], dy=b[1]-a[1]; const nx=-dy*0.18*s, ny=dx*0.18*s; const c1=[a[0]+dx*0.3+nx,a[1]+dy*0.3+ny], c2=[a[0]+dx*0.7+nx,a[1]+dy*0.7+ny];"
           " const v=1-u; return [v*v*v*a[0]+3*v*v*u*c1[0]+3*v*u*u*c2[0]+u*u*u*b[0], v*v*v*a[1]+3*v*v*u*c1[1]+3*v*u*u*c2[1]+u*u*u*b[1]];};"
           "const actPt=(i,it,T)=>{const u=cl((T-it.s)/Math.max(0.05,it.e-it.s),0,1);"
           " if(it.do==='type'){const G=qa('.y'+i+'_'+it.j+' i'); if(!G.length) return [0,0]; const m=Math.floor(u*G.length+1e-6); const g=G[Math.max(0,Math.min(G.length-1,m-1))]; const p=loc(g,m>0?1:0,0.9); return [p[0]+6,p[1]];}"
           " if(it.do==='select'){const e=q('.s'+i); const a=loc(e,0,0.9), b=loc(e,1,0.9); const w=eio(u); return [a[0]+(b[0]-a[0])*w, a[1]];}"
           " const ch=CH[it.k]; const sl=q('.sl'+i+'_'+it.j); const a=[+ch.dataset.sx+30,+ch.dataset.sy+30]; const b=loc(sl,0,0); const w=eio(u); return [a[0]+(b[0]+30-a[0])*w, a[1]+(b[1]+30-a[1])*w];};"
           "const startPt=(i,it)=>{if(it.do==='drag'){const ch=CH[it.k]; return [+ch.dataset.sx+30,+ch.dataset.sy+30];} return actPt(i,it,it.s);};"
           # at rest a cursor stands below its last word; where its name tag would reach the subtitle it parks at the right
           # end of its own section instead, clear of the other cursors' resting places
           "const below=(i,p)=>[Math.max(60,Math.min(D.W-160,p[0]+(i%2?70:-40))), p[1]+135];"
           "const restPt=(i,p)=>{const r=below(i,p); if(r[1]-18<=D.fl) return r; const a=D.pk[i].slice();"
           " for(let j=0;j<D.n;j++){ if(j===i) continue; const S=D.pl[j], it=S[S.length-1], o=below(j,actPt(j,it,it.e));"
           "  if(o[1]-18<=D.fl&&Math.abs(o[0]-a[0])<170&&Math.abs(o[1]-a[1])<90) a[0]=o[0]-300; } return a;};"
           "const pos=(i,T)=>{const S=D.pl[i]; let prev=D.st[i];"
           " for(let k=0;k<S.length;k++){const it=S[k]; const a0=startPt(i,it);"
           "  if(T<it.m0) return prev; if(T<it.s){const u=eio((T-it.m0)/(it.s-it.m0)); return bez(prev,a0,u,(i%2?1:-1));}"
           "  if(T<=it.e) return actPt(i,it,T); prev=actPt(i,it,it.e);"
           "  if(k===S.length-1) {const rest=restPt(i,prev); const u=eio(cl((T-it.e)/0.6,0,1)); return [prev[0]+(rest[0]-prev[0])*u, prev[1]+(rest[1]-prev[1])*u];}"
           " } return prev;};"
           "const drift=(i,T)=>{const d=D.dr[i]; const amp=T>D.tl?0.6:1.6; return [amp*Math.sin(2*Math.PI*T/d[1]+i), amp*0.8*Math.cos(2*Math.PI*T/(d[1]*1.37)+i*2)];};")
    body = ("const ap=1; q('.mc-doc').style.transform='translateY('+(14*(1-eo(T/0.4))).toFixed(1)+'px)';"
            "for(let i=0;i<D.n;i++){const S=D.pl[i];"
            " for(const it of S){ if(it.do==='type'){const G=qa('.y'+i+'_'+it.j+' i'); const m=Math.floor(cl((T-it.s)/Math.max(0.05,it.e-it.s),0,1)*G.length+1e-6); G.forEach((g,k)=>g.style.visibility=k<m?'inherit':'hidden');}"
            "  if(it.do==='select'){q('.s'+i).style.setProperty('--sx', eio(cl((T-it.s)/Math.max(0.05,it.e-it.s),0,1)).toFixed(3));}"
            "  if(it.do==='drag'){const ch=CH[it.k]; const sl=q('.sl'+i+'_'+it.j); let x=+ch.dataset.sx, y=+ch.dataset.sy, lift=0;"
            "   if(T>=it.s){const u=eio(cl((T-it.s)/Math.max(0.05,it.e-it.s),0,1)); const b=loc(sl,0,0); x+= (b[0]-x)*u; y+=(b[1]-y)*u; lift=Math.sin(Math.PI*u);}"
            "   ch.style.transform='translate('+x.toFixed(1)+'px,'+(y-lift*14).toFixed(1)+'px) rotate('+(lift*-3).toFixed(2)+'deg)'; ch.style.boxShadow='0 '+(6+lift*20).toFixed(0)+'px '+(12+lift*30).toFixed(0)+'px rgba(0,0,0,'+(0.18+lift*0.2).toFixed(2)+')'; ch.style.opacity=ap;}"
            " }"
            " const vis=1; const dz=drift(i,T); const p0=pos(i,T); const x=p0[0]+dz[0], y=p0[1]+dz[1];"
            " CU[i].style.transform='translate('+x.toFixed(1)+'px,'+y.toFixed(1)+'px)'; CU[i].style.opacity=vis;"
            " const pl=pos(i,Math.max(0,T-D.lag)); const dl=drift(i,Math.max(0,T-D.lag)); const tgy=Math.min(pl[1]+dl[1]-18, D.fl)-TG[i].offsetHeight; const tgx=Math.min(pl[0]+dl[0]+30, ((D.P&&tgy>900)?950:D.W-24)-TG[i].offsetWidth); TG[i].style.transform='translate('+tgx.toFixed(1)+'px,'+tgy.toFixed(1)+'px)'; TG[i].style.opacity=vis;"
            " for(let k=0;k<3;k++){const pk=pos(i,Math.max(0,T-(k+1)/30)); TR[i][k].style.transform='translate('+(pk[0]-5).toFixed(1)+'px,'+(pk[1]-4).toFixed(1)+'px)'; const sp=Math.hypot(pk[0]-p0[0],pk[1]-p0[1]); TR[i][k].style.opacity=(vis*Math.min(1,sp/30)*(0.28-k*0.08)).toFixed(3);}"
            " let car=null; for(const it of S){ if(it.do==='type'&&T>=it.s-0.1&&T<it.e+0.5){car=it;} }"
            " if(car){const G=qa('.y'+i+'_'+car.j+' i'); const m=Math.floor(cl((T-car.s)/Math.max(0.05,car.e-car.s),0,1)*G.length+1e-6); const g=G[Math.max(0,Math.min(G.length-1,m-1))]; const pp=loc(g,m>0?1:0,0); CA[i].style.transform='translate('+(pp[0]+1).toFixed(1)+'px,'+pp[1].toFixed(1)+'px)'; CA[i].style.height=(pp[2]*0.95).toFixed(1)+'px'; CA[i].style.opacity=(Math.floor(T*2.4)%2===0||T<car.e)?1:0;} else CA[i].style.opacity=0;"
            "}"
            "const sw=q('.mc-sweep'); const su=cl((T-D.tl)/0.75,0,1); sw.style.opacity=(su>0&&su<1)?Math.sin(Math.PI*su):0; sw.style.backgroundSize='100% 50%'; sw.style.backgroundRepeat='no-repeat'; sw.style.backgroundPosition='0 '+(-60+220*su).toFixed(1)+'%';")
    _drive(X, s, t, d, pre, body)
    for sq in plan:
        for it in sq:
            if it["do"] == "type":
                X.sfx(t + it["s"], "type", 0.25)
            elif it["do"] == "drag":
                X.sfx(t + it["e"], "click", 0.35, at="hit")
    X.sfx(t + t_land + 0.3, "whoosh_soft", 0.35, at="hit")
    _hold(X, s, t + t_land + 0.4, t + d, 1.02)


# ================================================================================================ seg_flood
def _b64(a):
    """The bytes of an array as base64 in short pieces with a space between them. `atob` skips the spaces. One unbroken
    word of 200,000 letters would keep the page checker busy for more than a minute at every step."""
    text = base64.b64encode(a.tobytes()).decode()
    parts = []
    for i in range(0, len(text), 96):
        parts.append(text[i:i + 96])
    return " ".join(parts)


SF_CSS = r"""
.a7-root .sf-ph { position:absolute; overflow:hidden; }
.a7-root .sf-ph img, .a7-root .sf-ph canvas, .a7-root .sf-ph .sf-sub { position:absolute; }
.a7-root .sf-ph .sf-sub { overflow:visible; }
.a7-root .sf-ph .sf-sub img { position:absolute; left:0; top:0; width:100%; height:100%; }
.a7-root .sf-ph canvas { image-rendering:auto; }
.a7-root .sf-seed { position:absolute; left:0; top:0; border-radius:50%; background:var(--mark); box-shadow:0 0 0 6px #fff, 0 6px 18px rgba(0,0,0,.45); opacity:0; z-index:6; }
.a7-root .sf-rip { position:absolute; left:0; top:0; border-radius:50%; border:5px solid #fff; opacity:0; z-index:6; }
.a7-root .sf-scr { position:absolute; pointer-events:none; opacity:0; }
.a7-root .sf-tx .num, .a7-root .sf-tx .lbl { position:absolute; }
.a7-root .sf-box { position:absolute; border-radius:28px; background:rgba(12,12,12,.72); box-shadow:0 20px 60px rgba(0,0,0,.35); }
"""


def _seg_field(F, img_path, matte_src, poly, seed_xy, portrait, work=420):
    """build-time matte + geodesic distance field from the seed inside it (noise-perturbed) → dict with the field
    (base64 bytes, w × h), the matte PNG bytes, subject bbox (0–1), area share and the seed (0–1)."""
    from PIL import Image, ImageDraw, ImageFilter
    import numpy as np
    import heapq
    with Image.open(img_path) as im0:
        iw, ih = im0.size
    sc = work / max(iw, ih)
    w = max(16, int(round(iw * sc)))
    h = max(16, int(round(ih * sc)))
    if matte_src:
        mp = pathlib.Path(_path(matte_src))
        if not mp.exists():
            _fail(F, f"`matte` 找不到文件 {matte_src!r}")
        with Image.open(mp) as m0:
            m0 = m0.convert("RGBA")
            a = np.asarray(m0)
            if a[..., 3].min() < 250:
                ml = Image.fromarray(a[..., 3])
            else:
                ml = m0.convert("L")
        mfull = ml.resize((iw, ih), Image.BILINEAR)
    else:
        if not isinstance(poly, list) or len(poly) < 3:
            _fail(F, "`poly` 要至少 3 个点 [[x, y], …]（0–1，按图片宽高的比例）")
        pts = []
        for q in poly:
            if not (isinstance(q, (list, tuple)) and len(q) == 2 and all(isinstance(v, (int, float)) for v in q)):
                _fail(F, "`poly` 的每个点写 [x, y]，x、y 是 0–1 的数")
            if not (-0.01 <= q[0] <= 1.01 and -0.01 <= q[1] <= 1.01):
                _fail(F, f"`poly` 的点 {q} 超出 0–1")
            pts.append((q[0] * iw, q[1] * ih))
        # Chaikin corner cutting, 3 rounds: a hand-given polygon becomes a smooth outline (no angular legs)
        for _r in range(3):
            sm_ = []
            for i_ in range(len(pts)):
                ax_, ay_ = pts[i_]
                bx_, by_ = pts[(i_ + 1) % len(pts)]
                sm_.append((0.75 * ax_ + 0.25 * bx_, 0.75 * ay_ + 0.25 * by_))
                sm_.append((0.25 * ax_ + 0.75 * bx_, 0.25 * ay_ + 0.75 * by_))
            pts = sm_
        mfull = Image.new("L", (iw, ih), 0)
        ImageDraw.Draw(mfull).polygon(pts, fill=255)
        mfull = mfull.filter(ImageFilter.GaussianBlur(max(1.0, iw / 900))).point(lambda v: 255 if v >= 128 else 0)
    mfull = mfull.filter(ImageFilter.GaussianBlur(max(0.8, iw / 1400)))
    mw = mfull.resize((w, h), Image.BILINEAR)
    m = np.asarray(mw) >= 128
    if m.sum() < 20:
        _fail(F, "抠图区域太小（matte / poly 几乎是空的）")
    ys, xs = np.nonzero(m)
    bbox = (xs.min() / w, ys.min() / h, (xs.max() + 1) / w, (ys.max() + 1) / h)
    area = float(np.asarray(mfull.resize((min(iw, 800), int(min(iw, 800) * ih / iw)))).astype(np.float32).mean() / 255.0)
    # seed: given, else the top of the subject (flood travels top → down)
    if seed_xy is not None:
        sx_, sy_ = seed_xy
        cx, cy = int(min(w - 1, max(0, sx_ * w))), int(min(h - 1, max(0, sy_ * h)))
        if not m[cy, cx]:
            _fail(F, f"`seed` {seed_xy} 不在主体里面（要点在抠图区域内）")
    else:
        y0 = ys.min() + max(1, int((ys.max() - ys.min()) * 0.06))
        row = np.nonzero(m[y0])[0]
        while row.size == 0 and y0 < ys.max():
            y0 += 1
            row = np.nonzero(m[y0])[0]
        cx = int(row[len(row) // 2])
        cy = int(y0)
    # Dijkstra with 8-neighbour steps, step cost perturbed by smooth value noise (an irregular front)
    rng = np.random.default_rng(_seed(img_path, "sf"))
    g = rng.random((9, 9)).astype(np.float32)
    nz = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)).astype(np.float32) / 255.0
    g2 = rng.random((24, 24)).astype(np.float32)
    nz2 = np.asarray(Image.fromarray((g2 * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)).astype(np.float32) / 255.0
    cost = 1.0 + 0.55 * (nz - 0.5) + 0.3 * (nz2 - 0.5)
    INF = 1e18
    dist = np.full((h, w), INF, dtype=np.float64)
    dist[cy, cx] = 0.0
    hq = [(0.0, cy, cx)]
    steps = [(-1, 0, 1.0), (1, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0), (-1, -1, 1.4142), (-1, 1, 1.4142), (1, -1, 1.4142), (1, 1, 1.4142)]
    mm = m.tolist()
    cc = cost.tolist()
    dd = dist
    while hq:
        dv, y, x = heapq.heappop(hq)
        if dv > dd[y, x]:
            continue
        for oy, ox, sl in steps:
            yy = y + oy
            xx = x + ox
            if 0 <= yy < h and 0 <= xx < w and mm[yy][xx]:
                nd = dv + sl * 0.5 * (cc[y][x] + cc[yy][xx])
                if nd < dd[yy, xx]:
                    dd[yy, xx] = nd
                    heapq.heappush(hq, (nd, yy, xx))
    reach = dd < INF
    mx = dd[reach].max() if reach.any() else 1.0
    f = np.where(reach, dd / max(mx, 1e-6), 1.0)
    q = np.where(m, np.clip(np.round(f * 254), 0, 254), 255).astype(np.uint8)
    edge = np.zeros_like(m)
    edge[1:, :] |= m[1:, :] != m[:-1, :]
    edge[:-1, :] |= m[1:, :] != m[:-1, :]
    edge[:, 1:] |= m[:, 1:] != m[:, :-1]
    edge[:, :-1] |= m[:, 1:] != m[:, :-1]
    edge &= m
    q = np.where(edge, np.minimum(q, 254) | 0, q)
    eb = edge.astype(np.uint8)
    import io
    buf = io.BytesIO()
    mrgba = Image.merge("RGBA", (Image.new("L", (iw, ih), 255),) * 3 + (mfull,))
    mrgba = mrgba.resize((min(iw, 1400), int(min(iw, 1400) * ih / iw)), Image.BILINEAR)
    mrgba.save(buf, "PNG")
    return {"m": m, "w": w, "h": h, "f": _b64(q), "e": _b64(eb),
            "png": buf.getvalue(), "bbox": bbox, "area": area, "seed": (cx / w, cy / h), "iw": iw, "ih": ih}


def seg_flood(X, cid, t, d, p):
    """智能抠图 Seg Flood: a click seed pops on a photo; a fill floods outward inside the subject's real matte along a
    noise-perturbed geodesic distance field (0.8 s) with a bright marching front, until the subject is outlined. The
    background then desaturates to 30 % and dims 40 % (or drops away / is replaced), the subject lifts 2 % with a soft
    drop shadow and the outline fades. The matte comes from `matte` (PNG) or a hand-given `poly` — never guessed."""
    F = "seg_flood"
    src = p.get("image") or p.get("media")
    matte = p.get("matte")
    poly = p.get("poly")
    miss = []
    if not src:
        miss.append("`image`（要抠的照片）")
    if not matte and not poly:
        miss.append("`matte`（主体蒙版 PNG）或 `poly`（手写的主体轮廓点 [[x, y], …]，0–1）")
    if _need(F, t, p, miss):
        src = src or "assets/previews/reel_16x9.jpg"
        poly = poly or [[0.3, 0.2], [0.7, 0.2], [0.7, 0.9], [0.3, 0.9]]
    after = _str(p.get("after")) or "dim"
    if after not in ("dim", "remove", "replace"):
        _fail(F, f"`after` 只能是 dim / remove / replace（现在是 {after!r}）")
    seed = p.get("seed")
    if seed is not None:
        if not (isinstance(seed, (list, tuple)) and len(seed) == 2 and all(isinstance(v, (int, float)) for v in seed)):
            _fail(F, "`seed` 写 [x, y]（0–1，按图片宽高的比例）")
        seed = (float(seed[0]), float(seed[1]))
    url = _image_url(X, F, src)
    img_path = X.out / url
    try:
        fld = _seg_field(F, img_path, matte, poly, seed, X.portrait)
    except SystemExit:
        raise
    except Exception as e:
        _fail(F, f"做蒙版时出错：{e}")
    key = hashlib.md5(fld["png"]).hexdigest()[:10]
    mdst = X.out / "assets" / "img" / f"sf_matte_{key}.png"
    mdst.parent.mkdir(parents=True, exist_ok=True)
    if not mdst.exists():
        mdst.write_bytes(fld["png"])
    murl = f"assets/img/{mdst.name}"
    bg_url = None
    if after == "replace":
        if not p.get("bg"):
            _fail(F, "`after: replace` 要写 `bg`（换上的背景图）")
        bg_url = _image_url(X, F, p.get("bg"), "bg")
    label = _str(p.get("label"))
    share = p.get("share", True) is not False
    pal, mark, mark_card, R, sv = _begin(X, p)
    X.css("fx-a7-sf", SF_CSS)
    P = X.portrait
    W, H = X.W, X.H
    iw, ih = fld["iw"], fld["ih"]
    bx0, by0, bx1, by1 = fld["bbox"]
    # ---------------------------------------------------------------- framing: cover the frame, subject placed
    if P:
        want_h = 1120.0
        scl = want_h / ((by1 - by0) * ih)
        scl = max(scl, W / iw, H / ih)
        dw, dh = iw * scl, ih * scl
        cxs = (bx0 + bx1) / 2 * dw
        tys = by0 * dh
        top = min(0.0, max(H - dh, 300 - tys))
        # the readout (≈ 480 × 300 px) goes where the real matte is not: try the bottom-left, then the top-left,
        # with the subject centred or pushed right
        mk = fld["m"]
        mh_, mw_ = mk.shape
        lt0 = label or "主体占整张照片"
        lp0, _l0 = _fit(lt0, 860, 60, 56, 1, 1.25)
        blk0 = (260 * 1.02 if share else 0) + lp0 * 1.25 + 56
        tw0 = max(FT.width(f"{round(fld['area'] * 100)}%") * 260 * 1.0 if share else 0, FT.width(lt0) * lp0) + 70
        best = None
        for cxf in (0.5, 0.6, 0.68):
            lf = min(0.0, max(W - dw, W * cxf - cxs))
            for where in ("bottom", "top"):
                ry0 = (1336 - blk0) if where == "bottom" else 230.0
                rx0, rx1, ry1 = 80.0, 80.0 + tw0, ry0 + blk0
                # count matte pixels inside the text rect (mapped back to the field grid)
                fx0 = int(max(0, (rx0 - lf) / dw * mw_))
                fx1 = int(min(mw_, (rx1 - lf) / dw * mw_ + 1))
                fy0 = int(max(0, (ry0 - top) / dh * mh_))
                fy1 = int(min(mh_, (ry1 - top) / dh * mh_ + 1))
                ov = int(mk[fy0:fy1, fx0:fx1].sum()) if fx1 > fx0 and fy1 > fy0 else 0
                score = ov + (0 if where == "bottom" else 2) + (0 if cxf == 0.5 else 1)
                if best is None or score < best[0]:
                    best = (score, lf, where)
        left = best[1]
        sf_where = best[2]
    else:
        want_h = 860.0
        scl = want_h / ((by1 - by0) * ih)
        scl = max(scl, W / iw, H / ih)
        dw, dh = iw * scl, ih * scl
        cxs = (bx0 + bx1) / 2 * dw
        cys = (by0 + by1) / 2 * dh
        left = W / 3 - cxs
        top = H / 2 - cys
    left = min(0.0, max(W - dw, left))
    top = min(0.0, max(H - dh, top))
    sx_ = left + fld["seed"][0] * dw
    sy_ = top + fld["seed"][1] * dh
    img_st = f"left:{left:.1f}px; top:{top:.1f}px; width:{dw:.1f}px; height:{dh:.1f}px"
    bgimg = f'<img class="bg" src="{url}" alt="" style="{img_st}">'
    if bg_url:
        bgimg += f'<img class="bg2" src="{bg_url}" alt="" style="left:0; top:0; width:{W}px; height:{H}px; object-fit:cover; opacity:0">'
    sub = (f'<div class="sf-sub" style="{img_st}; -webkit-mask-image:url({murl}); mask-image:url({murl}); -webkit-mask-size:100% 100%; mask-size:100% 100%; opacity:0">'
           f'<img src="{url}" alt=""></div>')
    cv = f'<canvas class="fl" width="{fld["w"]}" height="{fld["h"]}" style="{img_st}"></canvas>'
    scr = ""
    tx = ""
    pct = round(fld["area"] * 100)
    pct_s = f"{pct}%" if pct >= 1 else "<1%"
    tok = X.S.get("tokens", {})
    paper = tok.get("paper") or pal.get("card") or "#f6f1e7"
    if not (isinstance(paper, str) and paper.startswith("#")) or _lum(paper) < 0.7:
        paper = "#f6f1e7"
    if P:
        # the readout goes where the subject is not (bottom-left under it, else top-left), on its own local scrim
        lt = label or "主体占整张照片"
        lp, ll = _fit(lt, 860, 60, 56, 1, 1.25)
        blk = (260 * 1.02 if share else 0) + lp * 1.25
        below = sf_where == "bottom"
        y = (1336 - blk - 28) if below else 236.0
        scr = f'<div class="sf-scr" style="left:0; top:{(y - 200) if below else 0:.0f}px; width:{W}px; height:{(H - y + 200) if below else 700:.0f}px; background:linear-gradient({"0deg" if below else "180deg"}, rgba(0,0,0,.45), rgba(0,0,0,0))"></div>'
        if share or label:
            nw = max(FT.width(pct_s) * 260 * 0.98 if share else 0, FT.width(ll[0]) * lp) + 56
            tx += f'<div class="sf-box" style="left:56px; top:{y - 24:.0f}px; width:{nw:.0f}px; height:{blk + 48:.0f}px"></div>'
            if share:
                tx += f'<div class="num" style="position:absolute; left:84px; top:{y:.0f}px; font-size:260px; color:{paper}">{pct_s}</div>'
                y += 260 * 1.02
            tx += f'<div class="lbl" style="left:88px; top:{y:.0f}px; font-size:{lp}px; color:{paper}">{X.rich(ll[0])}</div>'
    else:
        scr = f'<div class="sf-scr" style="left:{W * 0.5:.0f}px; top:0; width:{W * 0.5:.0f}px; height:{H}px; background:linear-gradient(90deg, rgba(0,0,0,0), rgba(0,0,0,.55))"></div>'
        if share or label:
            sub_r = left + bx1 * dw
            tx0 = max(1180.0, min(W - 520.0, sub_r + 50))
            twd = W - 80 - tx0
            y = 330.0
            npx = max(160, min(200, int((twd - 40) / max(1.0, FT.width(pct_s)))))
            lt = label or "主体占整张照片"
            lp, ll = _fit(lt, twd - 40, 48, 36, 2, 1.25)
            blk = (npx * 1.04 if share else 0) + len(ll) * lp * 1.25
            nw = max(FT.width(pct_s) * npx * 0.98 if share else 0, max(FT.width(x_) for x_ in ll) * lp) + 56
            tx += f'<div class="sf-box" style="left:{tx0 - 28:.0f}px; top:{y - 24:.0f}px; width:{nw:.0f}px; height:{blk + 48:.0f}px"></div>'
            if share:
                tx += f'<div class="num" style="position:absolute; left:{tx0:.0f}px; top:{y:.0f}px; font-size:{npx}px; color:{paper}">{pct_s}</div>'
                y += npx * 1.04
            tx += f'<div class="lbl" style="left:{tx0 + 4:.0f}px; top:{y:.0f}px; font-size:{lp}px; color:{paper}">{_lines(X, ll)}</div>'
    seedz = 34 if P else 28
    html = (f'<div class="sf-ph" style="left:0; top:0; width:{W}px; height:{H}px">{bgimg}{sub}{cv}</div>{scr}'
            f'<div class="sf-tx" style="opacity:0">{tx}</div>'
            f'<i class="sf-rip" style="width:{seedz * 3}px; height:{seedz * 3}px"></i><i class="sf-seed" style="width:{seedz}px; height:{seedz}px"></i>')
    s = _stage(X, cid, t, d, p, sv, html)
    # ---------------------------------------------------------------- timing
    t_land = min(max(1.9, d * 0.45), d - 1.0)
    cue = _when(X, p, "at", t, d, None, None)
    if cue is not None and 1.5 < cue - t < d - 0.6:
        t_land = cue - t
    t_seed = max(0.35, t_land - 1.5)
    flood = 0.8
    mr, mg, mb = _hex(mark)
    D = {"w": fld["w"], "h": fld["h"], "f": fld["f"], "e": fld["e"], "ts": round(t_seed, 3), "fl": flood, "tl": round(t_land, 3),
         "sx": sx_, "sy": sy_, "sz": seedz, "c": [mr, mg, mb], "after": after, "P": P}
    pre = ("const D=" + _js(D) + ";const dec=s=>{const b=atob(s); const a=new Uint8Array(b.length); for(let i=0;i<b.length;i++) a[i]=b.charCodeAt(i); return a;};"
           "const FD=dec(D.f), ED=dec(D.e); const cv=q('canvas.fl'); const cx=cv.getContext('2d'); const ID=cx.createImageData(D.w,D.h); const px=ID.data;"
           "const bg=q('img.bg'), bg2=q('img.bg2'), sub=q('.sf-sub'), sd=q('.sf-seed'), rp=q('.sf-rip'), scr=q('.sf-scr'), tx=q('.sf-tx'), ph=q('.sf-ph'), bxs=q('.sf-box'), TW=qa('.sf-tx > .num, .sf-tx > .lbl');")
    body = ("if(bxs){let mw=0; for(const e of TW) mw=Math.max(mw,e.offsetLeft+e.offsetWidth-bxs.offsetLeft); bxs.style.width=(mw+32)+'px';}"
            "ph.style.transform='scale('+(1.02-0.02*eo(T/0.6)).toFixed(4)+')';"
            "const su=cl((T-D.ts)/0.12,0,1); sd.style.opacity=T>=D.ts?(1-cl((T-D.tl-0.1)/0.3,0,1)):0; sd.style.transform='translate('+(D.sx-D.sz/2)+'px,'+(D.sy-D.sz/2)+'px) scale('+(0.3+0.7*eo(su)).toFixed(3)+')';"
            "const ru=cl((T-D.ts)/0.6,0,1); rp.style.opacity=T>=D.ts?(1-ru)*0.9:0; rp.style.transform='translate('+(D.sx-D.sz*1.5)+'px,'+(D.sy-D.sz*1.5)+'px) scale('+(0.3+0.9*eo(ru)).toFixed(3)+')';"
            "const t0=D.ts+0.12; const fr=T<t0?-1:1.06*eo(cl((T-t0)/D.fl,0,1)); const band=0.028;"
            "const lu=cl((T-D.tl)/0.5,0,1); const fillA=0.6-0.35*lu; const outA=1;"
            "const done=T>t0+D.fl; const ant=Math.floor(T*14);"
            "for(let i=0, n=D.w*D.h; i<n; i++){const v=FD[i]; const o=i*4; if(v===255||fr<0){px[o+3]=0; continue;} const f=v/254;"
            " if(ED[i]&&done){const xx=i%D.w, yy=(i/D.w)|0; const on=T<D.tl&&(((xx+yy+ant)>>2)&1); px[o]=on?255:D.c[0]; px[o+1]=on?255:D.c[1]; px[o+2]=on?255:D.c[2]; px[o+3]=255*outA; continue;}"
            " if(f<=fr){ const fe=fr-f; if(fe<band&&fr<1.05){px[o]=255; px[o+1]=255; px[o+2]=255; px[o+3]=255*outA;} else {px[o]=D.c[0]; px[o+1]=D.c[1]; px[o+2]=D.c[2]; px[o+3]=255*fillA;} }"
            " else px[o+3]=0;}"
            "cx.putImageData(ID,0,0);"
            "const e=eo(lu);"
            "if(D.after==='dim'){bg.style.filter='saturate('+(1-0.7*e).toFixed(3)+') brightness('+(1-0.4*e).toFixed(3)+')';}"
            "else if(D.after==='remove'){bg.style.opacity=(1-e).toFixed(3); bg.style.filter='saturate('+(1-0.7*e).toFixed(3)+')';}"
            "else {bg.style.filter='brightness('+(1-0.3*e).toFixed(3)+')'; if(bg2) bg2.style.opacity=e.toFixed(3);}"
            "sub.style.opacity=T>=D.tl?1:0; sub.style.transform='translateY('+(-2*e).toFixed(3)+'%) scale('+(1+0.02*e).toFixed(4)+')'; sub.style.transformOrigin='50% 100%';"
            "sub.style.filter='drop-shadow(0 '+(10+30*e).toFixed(1)+'px '+(16+30*e).toFixed(1)+'px rgba(0,0,0,'+(0.45*e).toFixed(3)+'))';"
            "cv.style.transform=sub.style.transform; cv.style.transformOrigin='50% 100%';"
            "scr.style.opacity=e; tx.style.opacity=cl((T-D.tl-0.15)/0.35,0,1); tx.style.transform='translateY('+(20*(1-eo((T-D.tl-0.15)/0.45))).toFixed(1)+'px)';")
    _drive(X, s, t, d, pre, body)
    X.sfx(t + t_seed, "click", 0.4, at="hit")
    X.sfx(t + t_seed + 0.15, "whoosh_soft", 0.25)
    X.sfx(t + t_land + 0.1, "pop", 0.45, at="hit")
    _hold(X, s, t + t_land + 0.6, t + d, 1.03)


FX = {"agent_trace": agent_trace, "gen_develop": gen_develop, "placeholder_pop": placeholder_pop,
      "voice_orb": voice_orb, "multi_cursor": multi_cursor, "seg_flood": seg_flood}
