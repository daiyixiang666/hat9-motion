"""fx7 type · seven effects where the type IS the picture (字效):
text_ring_3d · stretch_word · cross_tape · path_text · phrase_fill · center_build · reading_block.

text_ring_3d   a phrase repeated around a 3D ring (9:16: a tall cylinder of rings, each at its own speed); the spin
               decelerates so the key word faces the camera on the cue; back glyphs are mirrored and dimmed, front
               glyphs carry a moving specular band
stretch_word   one glyph of a short word repeats into a motion trail (or scales) until the word spans the frame,
               holds, then springs back with a 2-frame jolt; 16:9 stretches across, 9:16 drops the trail downward
cross_tape     two or three diagonal tapes scroll their repeated phrase in opposite directions; the hero tape
               decelerates so the key phrase stops at frame centre, bumps forward, the others dim under a scrim
path_text      a sentence flows along a curving road; the road straightens (9:16: into a straight road to the
               horizon) while the glyphs leave it and settle into a poster block; the key word underlines
phrase_fill    a silhouette built only from rows of a repeated phrase, each row scrolling at its own speed, size
               following the local width of the shape; the rows slow to a near stop and one copy of the key word lights
center_build   a sentence builds outward from the centre word by word on the voice; earlier words glide aside (FLIP),
               lines re-flow, the last word lands in the accent; the block is mirrored on a floor
reading_block  a paragraph on a paper sheet; a rounded highlight block stretches toward the next line and glides to
               it on the voice, the current line slightly larger, the others dimmed; the last line flashes once

Text handling reuses fx5_voicetype: its tokenizer (numbers such as 09:30, 97.5%, 3257亿 stay whole; CJK words come
from jieba / the word list; closing punctuation sticks to the token before it, so no line starts with ，。！？、）」),
its poster line breaker, and its word anchoring to the real speech (speech()). Every frame is a pure function of
the timeline time (one driver tween per beat on the main timeline); pseudo-random values are seeded. Colours come
only from the style tokens (--bg --fg --muted --accent --card --card-fg), fonts only from --f-display / --f-body /
--f-num. 16:9 and 9:16 are composed separately (other aspects reuse the 9:16 layout).
"""
import importlib.util
import math
import pathlib
import re
import sys

if "h9fx__fx2" not in sys.modules:
    _s = importlib.util.spec_from_file_location("h9fx__fx2", pathlib.Path(__file__).with_name("_fx2.py"))
    sys.modules["h9fx__fx2"] = importlib.util.module_from_spec(_s)
    _s.loader.exec_module(sys.modules["h9fx__fx2"])
A = sys.modules["h9fx__fx2"]
K = A.K
VT = A.load("fx5_voicetype")
from h9 import fit as FT

FPS = 30.0


# ================================================================================================ shared helpers
def _err(F, msg):
    raise SystemExit(f"{F}：{msg}")


def _warn(msg):
    print(f"warning: {msg}", file=sys.stderr)


def _num(F, p, key, dflt, lo, hi):
    v = p.get(key, dflt)
    if v is None or v == "":
        v = dflt
    if isinstance(v, bool) or not isinstance(v, (int, float, str)):
        _err(F, f"`{key}` 要写成数字，现在是 {v!r}")
    try:
        v = float(v)
    except ValueError:
        _err(F, f"`{key}` 要写成数字，现在是 {v!r}")
    if v < lo or v > hi:
        _warn(f"{F}: `{key}` = {v:g} 超出 {lo:g}–{hi:g}，已夹到范围内")
        v = max(lo, min(hi, v))
    return v


def _text(F, p, key, required=True, alt=()):
    v = p.get(key)
    for a in alt:
        if v is None or v == "":
            v = p.get(a)
    if v is None or (isinstance(v, str) and not v.strip()):
        if required:
            _err(F, f"缺 `{key}`")
        return ""
    if not isinstance(v, (str, int, float)):
        _err(F, f"`{key}` 要写成文字（字符串），现在是 {type(v).__name__}")
    return str(v).strip()


def _colors(X, p):
    pal, mark, on_mark, _ = VT._colors(X, p)
    return pal, mark, on_mark


def _mix(a, b, w):
    def h(c):
        c = str(c or "#808080").strip()
        m = re.fullmatch(r"#([0-9a-fA-F]{3})", c)
        if m:
            return [int(ch * 2, 16) for ch in m.group(1)]
        m = re.fullmatch(r"#([0-9a-fA-F]{6})([0-9a-fA-F]{2})?", c)
        if m:
            return [int(m.group(1)[i:i + 2], 16) for i in (0, 2, 4)]
        m = re.match(r"rgba?\(\s*([\d.]+)[ ,]+([\d.]+)[ ,]+([\d.]+)", c)
        if m:
            return [int(float(m.group(i))) for i in (1, 2, 3)]
        return [128, 128, 128]
    x, y = h(a), h(b)
    r = [int(round(x[i] + (y[i] - x[i]) * w)) for i in range(3)]
    return f"#{r[0]:02x}{r[1]:02x}{r[2]:02x}"


def _lum(c):
    from h9.aefx import _lum as L
    v = L(c)
    return 0.5 if v is None else v


def _on_card(col, pal):
    """`col` when it can be read on the card surface, else the first colour of the page that can: some styles have an
    accent made for their dark page (cream on red, salmon on green) which vanishes on a cream card."""
    from h9.aefx import _contrast
    card = pal.get("card") or pal.get("bg")
    for c in (col, pal.get("accent"), pal.get("accent2"), pal.get("bg"), pal.get("card-fg"), pal.get("fg")):
        if not c or _lum_or_none(c) is None or _lum_or_none(card) is None:
            continue
        if _contrast(c, card) >= 2.4:
            return c
    return col


def _lum_or_none(c):
    from h9.aefx import _lum as L
    return L(c)


def _token_color(X, p, v, pal):
    """a colour param: a style token name (accent / fg / card / muted / bg) or a hex value."""
    if v is None or v == "":
        return None
    s = str(v).strip()
    if s in pal:
        return pal[s]
    if re.fullmatch(r"#[0-9a-fA-F]{3}([0-9a-fA-F]{3})?", s):
        return s
    raise SystemExit(f"颜色 `{s}` 认不出：写风格色名（accent / fg / card / muted / bg）或 #rrggbb")


esc = VT.esc


def _plain(s):
    return re.sub(r"[\s|*]", "", str(s or ""))


def units(s):
    """a string -> display units: digit runs stay whole (09:30, 97.5%, 3,938), Latin words stay whole, every CJK
    glyph / punctuation mark is its own unit, a space is ' '."""
    s = str(s or "")
    out = []
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        if ch.isspace():
            out.append(" ")
            i += 1
            continue
        if ch.isascii() and ch.isdigit():
            j = i
            while j < n and ((s[j].isascii() and s[j].isdigit()) or (s[j] in ".,:：/-" and j + 1 < n and s[j + 1].isascii() and s[j + 1].isdigit())):
                j += 1
            if j < n and s[j] in "%％":
                j += 1
            out.append(s[i:j])
            i = j
            continue
        if ch.isascii() and ch.isalpha():
            j = i
            while j < n and s[j].isascii() and (s[j].isalnum() or s[j] in "-'&+"):
                j += 1
            out.append(s[i:j])
            i = j
            continue
        out.append(ch)
        i += 1
    return out


def _uw(u):
    """advance of a unit in em."""
    if u == " ":
        return 0.3
    w = FT.width(u)
    if u[:1].isascii() and u[:1].isdigit():
        w *= 1.04
    return w


def _beat_said(X, word, t, d):
    """the moment the narration inside the beat starts saying `word`, else None."""
    if not word or not getattr(X, "chars", None):
        return None
    chars = VT._beat_chars(X, t, d)
    keep = [(i, c[0]) for i, c in enumerate(chars) if c[0].strip() and c[0] not in VT.PUNCT]
    s = "".join(c for _, c in keep).lower()
    w = re.sub(r"[^\w%.]", "", str(word)).lower()
    if not w:
        return None
    k = s.find(w)
    if k < 0:
        return None
    return chars[keep[k][0]][1]


def _mark(X, tt, word):
    """an automatically found word-anchored moment (the voice-sync gate checks it)."""
    marks = getattr(X, "cue_marks", None)
    log = getattr(X, "cue_log", None)
    beat = getattr(X, "cue_beat", None)
    if marks is not None:
        marks.append(float(tt))
    if log is not None and beat is not None:
        log.append({"beat": beat, "cue": "@" + str(word), "t": float(tt), "kind": "key"})


def _land(X, p, t, d, dflt, word=None, lo=0.6, tail=0.9):
    """the landing moment: `at` / `cue` ("@词" or seconds into the beat), else when the narration says `word`,
    else `dflt` (seconds into the beat). Clamped into [t + lo, t + d - tail]. Returns absolute seconds."""
    v = p.get("at")
    if v is None:
        v = p.get("cue")
    T = None
    if v is not None:
        T = float(K.U.when(X, v, t, t + dflt))
    else:
        s = _beat_said(X, word, t, d)
        if s is not None:
            T = float(s)
            _mark(X, T, word)
        else:
            T = t + dflt
    a = t + min(lo, d * 0.3)
    b = t + max(d - tail, min(lo, d * 0.3) + 0.2)
    return max(a, min(T, b))


def _fonts_html(X, p, texts):
    """registers every glyph this beat can show for the style's font files (subset at build time — text that is not in
    the spoken line would otherwise fall back to a system face), and returns invisible spans so the browser has loaded
    every face before the first measure."""
    X.used_text.update("".join(str(x) for x in texts if x))
    for k in ("text", "label", "title", "pre", "sub", "hl", "glyph"):
        if isinstance(p.get(k), (str, int, float)):
            X.used_text.update(str(p[k]))
    X.used_text.update("0123456789%.,:")
    joined = esc("".join(sorted(set("".join(str(x) for x in texts if x)))))[:300]
    out = ""
    for fam in ("var(--f-display)", "var(--f-body)", "var(--f-num, var(--f-display))"):
        out += (f'<span aria-hidden="true" data-safe="ignore" style="position:absolute; left:0; top:0; opacity:0; '
                f'font-family:{fam}; font-weight:900; font-size:12px; white-space:nowrap; pointer-events:none">{joined or "Aa"}</span>')
    return out


SEP_SVG = {
    "star": '<svg viewBox="-10 -10 20 20" width="0.62em" height="0.62em" style="display:block"><g stroke="currentColor" stroke-width="3.2" stroke-linecap="round">'
            '<line x1="0" y1="-8" x2="0" y2="8"/><line x1="-6.9" y1="-4" x2="6.9" y2="4"/><line x1="-6.9" y1="4" x2="6.9" y2="-4"/></g></svg>',
    "arrow": '<svg viewBox="-10 -10 20 20" width="0.6em" height="0.6em" style="display:block"><g stroke="currentColor" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round" fill="none">'
             '<line x1="-7" y1="7" x2="7" y2="-7"/><polyline points="-3,-7 7,-7 7,3"/></g></svg>',
    "dot": '<svg viewBox="-10 -10 20 20" width="0.34em" height="0.34em" style="display:block"><circle r="7" fill="currentColor"/></svg>',
}


def _sep(kind, cls="sep"):
    return f'<i class="{cls}" aria-hidden="true">{SEP_SVG[kind]}</i>'


# the JS prelude every driver body starts with (T = absolute timeline time inside F5.drive; u = T - D.t)
PRE = r"""
const cl=(v,a,b)=>v<a?a:(v>b?b:v), c01=u=>cl(u,0,1), lerp=(a,b,u)=>a+(b-a)*u;
const eo=u=>1-Math.pow(1-c01(u),3), e5=u=>1-Math.pow(1-c01(u),5);
const ei=u=>{u=c01(u);return u<.5?4*u*u*u:1-Math.pow(-2*u+2,3)/2;};
const ex=u=>{u=c01(u);return u>=1?1:1-Math.pow(2,-10*u);};
const hs=i=>{let x=Math.sin((i+1)*127.1+311.7)*43758.5453;return x-Math.floor(x);};
const rgb=h=>{h=String(h||'#888').trim(); if(h[0]==='#'){ if(h.length===4) h='#'+h[1]+h[1]+h[2]+h[2]+h[3]+h[3]; return [parseInt(h.slice(1,3),16),parseInt(h.slice(3,5),16),parseInt(h.slice(5,7),16)]; } const m=h.match(/[\d.]+/g)||[128,128,128]; return [+m[0],+m[1],+m[2]]; };
const mixc=(a,b,u)=>'rgb('+Math.round(lerp(a[0],b[0],u))+','+Math.round(lerp(a[1],b[1],u))+','+Math.round(lerp(a[2],b[2],u))+')';
/* the slow push that keeps a landed frame alive: 1 -> 1+amt from `from` to the beat end */
const push=(u,from,amt)=>1+(amt||0.03)*c01((u-from)/Math.max(0.5,D.d-from));
"""


def _drive(X, t, d, js, data):
    VT.drive(X, t, d, PRE + js, data)


# ================================================================================================ 1. text_ring_3d
CSS_RING = r"""
.t7-root { position:absolute; inset:0; overflow:hidden; }
.t7r .rg-row { position:absolute; left:0; top:0; width:0; height:0; }
.t7r .rg-ring { position:absolute; left:0; top:0; width:0; height:0; transform-style:preserve-3d; }
.t7r .rg-g { position:absolute; left:0; top:0; line-height:1; white-space:nowrap; font-family:var(--f-display); font-weight:900;
  backface-visibility:visible; -webkit-backface-visibility:visible; will-change:transform, opacity;
  background-image:linear-gradient(100deg, var(--rg-fg) 0%, var(--rg-fg) 38%, var(--rg-hi) 50%, var(--rg-fg) 62%, var(--rg-fg) 100%);
  background-size:320% 100%; background-position:50% 0; -webkit-background-clip:text; background-clip:text; -webkit-text-fill-color:transparent; color:transparent; }
.t7r .rg-g.num { font-family:var(--f-num, var(--f-display)); letter-spacing:-.02em; }
.t7r .rg-g.bk { background-image:none; -webkit-text-fill-color:var(--rg-back); color:var(--rg-back); }
.t7r .rg-g.hl { background-image:linear-gradient(100deg, var(--rg-mk) 0%, var(--rg-mk) 38%, var(--rg-mkhi) 50%, var(--rg-mk) 62%, var(--rg-mk) 100%); }
.t7r .rg-g.sp { background-image:none; -webkit-text-fill-color:var(--rg-sep); color:var(--rg-sep); }
.t7r .rg-floor { position:absolute; border-radius:50%; background:radial-gradient(closest-side, color-mix(in srgb, var(--fg) 22%, transparent), transparent); }
.t7r .rg-lab { position:absolute; font-family:var(--f-body); font-weight:800; color:var(--muted); white-space:nowrap; line-height:1.2; }
"""


def text_ring_3d(X, cid, t, d, p):
    """文字环 Text ring: a phrase repeated around a 3D ring, rotating ~40°/s tilted 12° on X; the spin decelerates
    over 1 s so the key word `hl` faces the camera exactly on the cue, then brightens to the accent while the back
    side dims to 25 %. Back glyphs are mirrored and dimmed (seen through), front glyphs carry a specular band.
    9:16: a tall cylinder of stacked rings (one phrase per ring with `text` "a|b|c"), each at a slightly different
    speed, rings continuing past y 1350 to the bottom edge; 16:9: one wide ring."""
    F = "text_ring_3d"
    P = X.portrait
    W, H = X.W, X.H
    raw = _text(F, p, "text", alt=("phrase",))
    phrases = [x.strip() for x in raw.split("|") if x.strip()]
    if not phrases:
        _err(F, "`text` 里没有字")
    if len(phrases) > 6:
        _err(F, f"`text` 最多 6 句（用 | 分开），现在是 {len(phrases)} 句")
    for ph in phrases:
        if sum(_uw(u) for u in units(ph)) > 10.5:
            _err(F, f"每句最多约 10 个字宽（环一圈要放下至少两遍），「{ph}」太长——拆成几句用 | 分开")
    hl = _text(F, p, "hl", required=False, alt=("key",))
    hero = 0
    if hl:
        hit = [i for i, ph in enumerate(phrases) if hl in ph]
        if not hit:
            _err(F, f"`hl`「{hl}」不在 text 里：{raw}")
        hero = hit[0]
    else:
        hl = phrases[0]
    shape = A.choice(F, p, "shape", ("ring", "cylinder", "sphere"), "cylinder" if P else "ring")
    if P and shape == "ring":
        _warn(f"{F}: 竖屏用圆柱（多层环）构图，shape ring 按 cylinder 处理")
        shape = "cylinder"
    tilt = _num(F, p, "tilt", 12, 0, 30)
    speed = _num(F, p, "speed", 40, 10, 120)
    cps = p.get("copies")
    if cps is not None:
        cps = int(_num(F, p, "copies", 3, 2, 8))
    label = _text(F, p, "label", required=False, alt=("kicker",))
    pal, mark, on_mark = _colors(X, p)
    fg = pal.get("fg", "#111")
    bg = pal.get("bg", "#fff")
    dark = _lum(bg) < 0.3
    hi = "#ffffff" if dark else _mix(fg, "#ffffff", 0.55)
    mkhi = _mix(mark, "#ffffff", 0.55)
    back = _mix(pal.get("muted", fg), bg, 0.15)
    sepc = mark
    # ---- rows: (cx, cy, R, px, phrase index, factor, persp, decorative)
    rows = []
    if P:
        if shape == "cylinder":
            ys = [440, 665, 890, 1115, 1340, 1565, 1790, 2015]
            hero_row = 2
            R = 430
            for r, y in enumerate(ys):
                k = (hero + (r - hero_row)) % len(phrases)
                px = 150 if r == hero_row else 120
                rows.append({"cx": 540, "cy": y, "R": R, "px": px, "ph": k, "deco": y > 1360, "persp": 1350})
        else:
            lats = [-54, -27, 0, 27, 54]
            hero_row = 2
            Rs = 560
            for r, la in enumerate(lats):
                k = (hero + (r - hero_row)) % len(phrases)
                c = math.cos(math.radians(la))
                rows.append({"cx": 540, "cy": 840 + Rs * math.sin(math.radians(la)), "R": Rs * c, "px": (150 if r == hero_row else 124) * (0.55 + 0.45 * c),
                             "ph": k, "deco": False, "persp": 1500})
    else:
        if shape == "ring":
            hero_row = 0
            rows.append({"cx": 960, "cy": 470, "R": 720, "px": 205, "ph": -1, "deco": False, "persp": 2200})
        elif shape == "cylinder":
            hero_row = 1
            for r, y in enumerate([250, 540, 830]):
                k = (hero + (r - hero_row)) % len(phrases)
                rows.append({"cx": 960, "cy": y, "R": 640, "px": 168 if r == hero_row else 128, "ph": k, "deco": False, "persp": 2100})
        else:
            hero_row = 1
            Rs = 600
            for r, la in enumerate([-30, 0, 30]):
                k = (hero + (r - hero_row)) % len(phrases)
                c = math.cos(math.radians(la))
                rows.append({"cx": 960, "cy": 520 + Rs * math.sin(math.radians(la)) * 0.95, "R": Rs * c, "px": (176 if r == hero_row else 136) * (0.6 + 0.4 * c),
                             "ph": k, "deco": False, "persp": 2100})
    # ---- glyphs per row
    html = ""
    data_rows = []
    gid = 0
    for r, row in enumerate(rows):
        if row["ph"] < 0:
            seq_ph = list(range(len(phrases)))                 # 16:9 ring: all phrases in turn
        else:
            seq_ph = [row["ph"]]
        R = row["R"]
        px = row["px"]
        C = 2 * math.pi * R
        unit_list = []                                          # (txt, phrase idx, is_sep)
        for k in seq_ph:
            for u in units(phrases[k]):
                unit_list.append((u, k, False))
            unit_list.append(("·", k, True))
        one_em = sum(_uw(u) * (0.7 if sp else 1.0) for u, _, sp in unit_list) + 0.12 * len(unit_list)
        n_cp = cps or max(1 if len(seq_ph) > 1 else 2, int(round(C / (one_em * px))))
        # the glyph size is nudged so whole copies close the ring exactly (spacing stays tight, 0.12 em)
        px_fit = C / (n_cp * one_em)
        if px_fit < px * 0.7:
            _warn(f"{F}: copies={n_cp} 太多，第 {r + 1} 圈的字被缩到 {px_fit:.0f} px")
        px = min(px, px_fit)
        row["px"] = px
        extra = 0.12 * px
        n_sep = sum(1 for _, _, sp in unit_list if sp) * n_cp
        sep_extra = max(0.0, C - n_cp * one_em * px) / max(1, n_sep)       # leftover room goes between the phrases
        ang = 0.0
        glyphs = []
        # the text that must face the camera at the stop: hl on the hero row, the row's own phrase elsewhere
        target_txt = hl if r == hero_row else phrases[row["ph"]]
        for c in range(n_cp):
            for (u, k, sp) in unit_list:
                w = _uw(u) * px * (0.7 if sp else 1.0) + extra + (sep_extra if sp else 0.0)
                glyphs.append({"u": u, "a": (ang + w / 2) / R, "sp": sp, "k": k, "num": bool(u[:1].isdigit()), "c": c})
                ang += w
        # locate it inside copy 0 (separators can never be part of a match)
        cp0 = [q for q, g in enumerate(glyphs) if g["c"] == 0]
        joined = ""
        starts = []
        for q in cp0:
            starts.append(len(joined))
            joined += "\u0000" if glyphs[q]["sp"] else glyphs[q]["u"]
        pos = joined.find(target_txt)
        hl_ids = []
        anchor = 0.0
        if pos >= 0:
            endp = pos + len(target_txt)
            ids = [cp0[z] for z in range(len(cp0)) if starts[z] < endp and starts[z] + max(1, len(glyphs[cp0[z]]["u"])) > pos]
            if ids:
                anchor = (glyphs[ids[0]]["a"] + glyphs[ids[-1]]["a"]) / 2
                if r == hero_row:
                    hl_ids = ids
        for g in glyphs:
            cls = "rg-g" + (" num" if g["num"] else "") + (" sp" if g["sp"] else "")
            txt = esc(g["u"]) if g["u"] != " " else "&nbsp;"
            fs = px * (0.7 if g["sp"] else 1.0)
            html_g = (f'<span class="{cls} g{gid}" style="font-size:{fs:.1f}px; transform:rotateY({math.degrees(g["a"]):.3f}deg) translateZ({R:.1f}px) '
                      f'translate(-50%,-50%)">{txt}</span>')
            g["id"] = gid
            gid += 1
            row.setdefault("html", "")
            row["html"] += html_g
        # speed per row: each ring slightly different (hero exact)
        om = speed * (1.0 + 0.11 * (r - hero_row) * (1 if r % 2 else -1)) if len(rows) > 1 else speed
        data_rows.append({"th": [round(math.degrees(g["a"]), 3) for g in glyphs], "an": round(math.degrees(anchor), 3), "om": round(om, 3),
                          "hl": hl_ids if r == hero_row else [],
                          "sp": [1 if g["sp"] else 0 for g in glyphs], "lag": round(0.05 * abs(r - hero_row), 3), "deco": 1 if row["deco"] else 0})
    for r, row in enumerate(rows):
        attrs = ' data-safe="ignore" aria-hidden="true"' if (row["deco"] or P) else ""
        html += (f'<div class="rg-row r{r}" data-layout-allow-overflow{attrs} style="left:{row["cx"]:.0f}px; top:{row["cy"]:.0f}px; '
                 f'perspective:{row["persp"]}px; perspective-origin:0 0"><div class="rg-ring">{row.get("html", "")}</div></div>')
    floor = ""
    if not P:
        floor = f'<i class="rg-floor" style="left:{960 - 820}px; top:{900}px; width:1640px; height:150px"></i>'
    elif shape == "sphere":
        floor = f'<i class="rg-floor" style="left:{540 - 520}px; top:{1440}px; width:1040px; height:220px"></i>'
    lab = ""
    if label:
        lpx = 48 if P else 40
        lw = 900 if P else 1600
        lpx = min(lpx, lw / max(1.0, FT.width(label)))
        lpx = max(44 if P else 34, lpx)
        lab = (f'<div class="rg-lab" style="left:{60 if P else 160}px; top:{276 if P else 112}px; font-size:{lpx:.0f}px">{esc(label)}</div>')
    tl_ = _land(X, p, t, d, min(2.6, max(1.6, d * 0.5)), word=hl, lo=1.3, tail=0.9)
    style = (f"--rg-fg:{fg}; --rg-hi:{hi}; --rg-mk:{mark}; --rg-mkhi:{mkhi}; --rg-back:{back}; --rg-sep:{sepc}")
    body = (f'<div class="f2-body t7-root t7r" style="{style}">{_fonts_html(X, p, phrases + [label])}{floor}'
            f'<div class="rg-cam" data-layout-allow-overflow style="position:absolute; inset:0; transform-origin:50% 48%">{html}</div>{lab}</div>')
    X.css("fx-t7-ring", CSS_RING)
    p.setdefault("caption", False)      # the picture is the spoken line itself
    s, _ = A.stage(X, cid, t, d, p, body)
    tdec = 1.0
    data = {"s": s, "t": t, "d": d, "L": round(tl_ - t, 3), "TD": tdec, "tilt": tilt, "rows": data_rows}
    js = r"""
const R = document.querySelector(D.s + " .t7r"); if (!R) return;
const cam = R.querySelector(".rg-cam");
const RW = [...R.querySelectorAll(".rg-row")].map((row, r) => ({ring: row.querySelector(".rg-ring"), g: [...row.querySelectorAll(".rg-g")], st: []}));
/* rotation of row r at u: constant spin, then a cubic ease-out of exactly 1 s whose end puts the anchor at the front */
const rot = (r, u) => {
  const dr = D.rows[r], om = dr.om, L = D.L + dr.lag, ud = L - D.TD;
  const phi = -dr.an + om * ud + om * D.TD / 3;           /* chosen so that anchor + rot(L) = 0 (mod 360) */
  if (u <= ud) return phi - om * u;
  if (u <= L) { const v = (u - ud) / D.TD; return phi - om * ud - om * D.TD / 3 * (1 - Math.pow(1 - v, 3)); }
  const a = u - L;                                          /* a small settle after the stop */
  return phi - om * ud - om * D.TD / 3 + 1.6 * Math.exp(-7 * a) * Math.sin(a * 13);
};
F5.drive(D.t, D.d, (T) => {
  const u = T - D.t;
  const ent = eo(u / 0.45);
  cam.style.opacity = (0.55 + 0.45 * ent).toFixed(3);
  cam.style.transform = `scale(${((1.05 - 0.05 * ent) * push(u, D.L, 0.035)).toFixed(4)})`;
  const landed = u >= D.L;
  const bkop = landed ? lerp(0.42, 0.25, eo((u - D.L) / 0.35)) : 0.42;
  for (let r = 0; r < RW.length; r++) {
    const row = RW[r], dr = D.rows[r];
    const a0 = rot(r, u);
    row.ring.style.transform = `rotateX(${(-D.tilt).toFixed(2)}deg) rotateY(${a0.toFixed(3)}deg)`;
    const lit = landed && u >= D.L + dr.lag;
    const sweep = landed ? ((u - D.L) % 2.4) / 2.4 : -1;    /* after the stop a highlight sweeps the front every 2.4 s */
    for (let i = 0; i < row.g.length; i++) {
      const el = row.g[i];
      let a = (dr.th[i] + a0) % 360; if (a > 180) a -= 360; if (a < -180) a += 360;
      const c = Math.cos(a * Math.PI / 180);
      const isBack = c < -0.02;
      const isHl = lit && dr.hl.indexOf(i) >= 0;
      const want = dr.sp[i] ? (isBack ? "bk" : "sp") : (isBack ? "bk" : (isHl ? "hl" : ""));
      if (row.st[i] !== want) { el.classList.remove("bk", "hl", "sp"); if (want) el.classList.add(want); row.st[i] = want; }
      let op = isBack ? bkop : 1;
      if (dr.deco) op *= isBack ? 0.7 : 0.62;
      el.style.opacity = op.toFixed(3);
      if (!isBack) {
        let pos = 50 - a * 1.1;                              /* the specular band rides across as the glyph turns */
        if (sweep >= 0) pos = 120 - sweep * 140 - a * 0.4;
        el.style.backgroundPosition = pos.toFixed(1) + "% 0";
      }
      if (isHl) {
        const b = u - D.L - dr.lag, k = 1 + 0.08 * Math.sin(Math.min(1, b / 0.3) * Math.PI);
        el.style.transform = `rotateY(${dr.th[i].toFixed(3)}deg) translateZ(${el.dataset.r || ""}px) translate(-50%,-50%) scale(${k.toFixed(4)})`;
      }
    }
  }
});
"""
    # the hl glyph transform needs its radius: put it in a data attribute (cheap, avoids parsing)
    js = js.replace('translateZ(${el.dataset.r || ""}px)', 'translateZ(${D.rows[r].R}px)')
    for r, row in enumerate(rows):
        data_rows[r]["R"] = round(row["R"], 1)
    _drive(X, t, d, js, data)
    X.sfx(t + 0.05, "whoosh_soft", 0.3, at="hit")
    X.sfx(tl_, "hit", 0.42, at="hit")


# ================================================================================================ 2. stretch_word
CSS_STRETCH = r"""
.t7-root { position:absolute; inset:0; overflow:hidden; }
.t7s .sw-u { position:absolute; left:0; top:0; line-height:1; white-space:nowrap; font-family:var(--f-display); font-weight:900; color:var(--fg); will-change:transform, opacity; }
.t7s .sw-u.num { font-family:var(--f-num, var(--f-display)); letter-spacing:-.02em; }
.t7s .sw-u.hot { color:var(--mark); }
.t7s .sw-c { position:absolute; left:0; top:0; line-height:1; white-space:nowrap; font-family:var(--f-display); font-weight:900; opacity:0;
  -webkit-text-stroke:10px var(--bg); paint-order:stroke fill; will-change:transform, opacity; }
.t7s .sw-c.num { font-family:var(--f-num, var(--f-display)); letter-spacing:-.02em; }
.t7s .sw-w { position:absolute; inset:0; }
.t7s .sw-pre i, .t7s .sw-sub i { position:absolute; inset:-.1em -.22em; background:var(--bg); opacity:0; z-index:-1; }
.t7s .sw-pre, .t7s .sw-sub { z-index:0; isolation:isolate; }
.t7s .sw-pre, .t7s .sw-sub { position:absolute; line-height:1.12; white-space:nowrap; font-family:var(--f-display); font-weight:900; color:var(--fg); }
.t7s .sw-sub { font-family:var(--f-body); font-weight:800; color:var(--muted); }
.t7s .sw-ghost { position:absolute; line-height:1; white-space:nowrap; font-family:var(--f-display); font-weight:900; color:color-mix(in srgb, var(--fg) 7%, var(--bg));
  -webkit-text-stroke:4px color-mix(in srgb, var(--fg) 22%, transparent); }
"""


def stretch_word(X, cid, t, d, p):
    """拉伸字 Stretch word: the stretch is the beat. The word squeezes 8 % (0.25 s), and on the cue one glyph is pulled
    out both ways in 0.35 s: 9:16 down past the bottom edge and up behind the title line, 16:9 sideways across the
    whole frame while its neighbours are pushed to the edges. It stays stretched 1.2–2.4 s with an elastic tremor
    while outlined slices of the glyph keep travelling outward, then releases with one overshoot and two smaller
    echoes. mode "scale" pulls the glyph itself (up to 5×). Without a cue the stretch starts at 35 % of the beat."""
    F = "stretch_word"
    P = X.portrait
    W, H = X.W, X.H
    word = _text(F, p, "text", alt=("word",))
    us = [u for u in units(word) if u != " "]
    if not us:
        _err(F, "`text` 里没有字")
    if len(us) > 8:
        _err(F, f"`text` 是一个短词，最多 8 个字（数字串算一个），现在是 {len(us)} 个；整句放到 pre / sub")
    if "index" in p and p.get("index") is not None:
        gi = int(_num(F, p, "index", 0, 0, len(us) - 1))
    elif p.get("glyph"):
        g = str(p.get("glyph"))
        if g not in us:
            _err(F, f"`glyph`「{g}」不在 text「{word}」里")
        gi = us.index(g)
    else:
        gi = len(us) // 2
    copies = int(_num(F, p, "copies", 10, 6, 14))
    mode = A.choice(F, p, "mode", ("repeat", "scale"), "repeat")
    pre = _text(F, p, "pre", required=False, alt=("kicker",))
    sub = _text(F, p, "sub", required=False, alt=("note",))
    pal, mark, on_mark = _colors(X, p)
    ws = [_uw(u) for u in us]
    wem = sum(ws)
    if P:
        px = min(330, 900 / wem)
        px = max(150, px)
        if wem * px > 960:
            px = 960 / wem
        word_y = 560
        prepx = 0
        if pre:
            prepx = max(96, min(140, 900 / max(1.0, FT.width(pre))))
            if FT.width(pre) * prepx > 960:
                _err(F, f"`pre`「{pre}」太长（竖屏一行放不下 96 px 的字），最多约 9 个字")
        word_y = 300 + (prepx * 1.3 if pre else 120)
        word_y = max(word_y, 470)
        subpx = 0
        if sub:
            subpx = max(60, min(96, 900 / max(1.0, FT.width(sub))))
            if FT.width(sub) * subpx > 960:
                _err(F, f"`sub`「{sub}」太长，竖屏一行放不下")
        x0 = (1020 - wem * px) / 2 + 30
        x0 = max(60, x0)
        sa, sb = word_y + px, H - word_y + 40              # how far the slices travel: past the top / the bottom edge
    else:
        px = min(440, 1180 / wem)                         # room at both sides, so the stretch is seen
        px = max(160, px)
        prepx = max(90, min(128, 1600 / max(1.0, FT.width(pre)))) if pre else 0
        if pre and FT.width(pre) * prepx > 1700:
            _err(F, f"`pre`「{pre}」太长，一行放不下")
        subpx = max(40, min(64, 1600 / max(1.0, FT.width(sub)))) if sub else 0
        block = (prepx * 1.25 if pre else 0) + px + (subpx * 1.6 if sub else 0)
        top = max(120, (H - block) / 2 - 20)
        word_y = top + (prepx * 1.25 if pre else 0)
        x0 = (W - wem * px) / 2
        sa = sb = 0.0
    html = ""
    xs = []
    x = x0
    for i, u in enumerate(us):
        xs.append(round(x, 1))
        cls = "sw-u" + (" num" if u[:1].isdigit() else "") + (" hot" if i == gi else "")
        html += f'<div class="{cls} u{i}" style="left:{x:.1f}px; top:{word_y:.1f}px; font-size:{px:.1f}px">{esc(u)}</div>'
        x += ws[i] * px
    gw = ws[gi] * px
    if not P:
        sa, sb = xs[gi] + gw, W - xs[gi]                      # past the left / the right edge
    if mode == "scale":
        kk = min(1.0, 4.0 * (px if P else gw) / (sa + sb))
        sa, sb = sa * kk, sb * kk
    # neighbours in 16:9 are pushed to the frame edges (x 60 / 1860)
    gl = 0.0 if P or gi == 0 else max(0.0, xs[0] - 60)
    gr = 0.0 if P or gi == len(us) - 1 else max(0.0, W - 60 - (xs[-1] + ws[-1] * px))
    if mode == "scale" and not P:                             # the pulled glyph fills the gap, never covers a neighbour
        sa = min(sa, gl) if gi > 0 else sa
        sb = min(sb, gr) if gi < len(us) - 1 else sb
        sa, sb = max(sa, 1.0), max(sb, 1.0)
    na = max(3, min(14, round(copies * sa / max(sa, sb))))
    nb = max(3, min(14, round(copies * sb / max(sa, sb))))
    cps = ""
    num = " num" if us[gi][:1].isdigit() else ""
    for k in range(na + nb):
        shade = (0, 22, 10, 34)[k % 4]                        # slices alternate in depth, so the pull reads as slices
        cps += (f'<div class="sw-c{num} c{k}" data-safe="ignore" aria-hidden="true" data-layout-allow-overflow style="left:{xs[gi]:.1f}px; top:{word_y:.1f}px; '
                f'font-size:{px:.1f}px; color:color-mix(in srgb, var(--mark), var(--bg) {shade}%)">{esc(us[gi])}</div>')
    pre_h = ""
    if pre:
        if P:
            pre_h = f'<div class="sw-pre" style="left:60px; top:300px; font-size:{prepx:.0f}px"><i></i>{esc(pre)}</div>'
        else:
            pw = FT.width(pre) * prepx
            pre_h = f'<div class="sw-pre" style="left:{(W - pw) / 2:.0f}px; top:{word_y - prepx * 1.25:.0f}px; font-size:{prepx:.0f}px"><i></i>{esc(pre)}</div>'
    sub_h = ""
    if sub:
        if P:
            sub_h = f'<div class="sw-sub" style="left:60px; top:{1350 - subpx * 1.2:.0f}px; font-size:{subpx:.0f}px"><i></i>{esc(sub)}</div>'
        else:
            sw_ = FT.width(sub) * subpx
            sub_h = f'<div class="sw-sub" style="left:{(W - sw_) / 2:.0f}px; top:{word_y + px + subpx * 0.55:.0f}px; font-size:{subpx:.0f}px"><i></i>{esc(sub)}</div>'
    gpx = 1150 if P else 1250
    if P:
        ghost = (f'<div class="sw-ghost" data-safe="ignore" aria-hidden="true" data-layout-allow-overflow '
                 f'style="left:{540 - _uw(us[gi]) * gpx / 2:.0f}px; top:{1180:.0f}px; font-size:{gpx}px">{esc(us[gi])}</div>')
    else:
        ghost = (f'<div class="sw-ghost" data-safe="ignore" aria-hidden="true" data-layout-allow-overflow '
                 f'style="left:{W - _uw(us[gi]) * gpx * 0.62:.0f}px; top:{-120}px; font-size:{gpx}px">{esc(us[gi])}</div>')
    tl_ = _land(X, p, t, d, d * 0.35, word=us[gi], lo=0.7, tail=min(2.5, d * 0.6))
    hold = max(0.3, min(2.4, d - (tl_ - t) - 0.35 - 0.25 - 0.65))      # ≥ 1.2 s whenever 2.45 s are left after the cue
    body = (f'<div class="f2-body t7-root t7s" style="--mark:{mark}">{_fonts_html(X, p, [word, pre, sub])}{ghost}'
            f'<div class="sw-cam" data-layout-allow-overflow style="position:absolute; inset:0; transform-origin:50% 45%"><div class="sw-w" style="transform-origin:{xs[gi] + gw / 2:.0f}px {word_y + px / 2:.0f}px">{cps}{html}</div>{pre_h}{sub_h}</div></div>')
    X.css("fx-t7-stretch", CSS_STRETCH)
    p.setdefault("caption", False)      # the picture is the spoken line itself
    s, _ = A.stage(X, cid, t, d, p, body)
    data = {"s": s, "t": t, "d": d, "P": 1 if P else 0, "gi": gi, "na": na, "nb": nb, "SA": round(sa, 1), "SB": round(sb, 1), "GL": round(gl, 1), "GR": round(gr, 1), "HO": round(hold, 3), "L": round(tl_ - t, 3),
            "xs": xs, "w": [round(w * px, 1) for w in ws], "y": round(word_y, 1), "scale": 1 if mode == "scale" else 0, "px": round(px, 1)}
    js = r"""
const R = document.querySelector(D.s + " .t7s"); if (!R) return;
const cam = R.querySelector(".sw-cam"), wr = R.querySelector(".sw-w"), U = [...R.querySelectorAll(".sw-u")], C = [...R.querySelectorAll(".sw-c")];
const PL = [...R.querySelectorAll(".sw-pre i, .sw-sub i")], pre = R.querySelector(".sw-pre"), gh = R.querySelector(".sw-ghost");
const a0 = D.L, a1 = a0 + 0.35, a2 = a1 + D.HO, a3 = a2 + 0.25;
const room = D.d - a3 - 0.1, ek = room > 0.4 ? Math.min(1, room / 0.95) : 0;      /* the two echoes fit the time that is left */
const bump = (u, t0, w) => { const x = (u - t0) / w; return x > 0 && x < 1 ? Math.pow(Math.sin(Math.PI * Math.pow(x, 0.7)), 2) : 0; };
/* stretch 0…1: expo out, held with an elastic tremor, snapped back, then two smaller echoes */
const Q = (u) => {
  if (u <= a0) return 0;
  if (u <= a1) return ex((u - a0) / 0.35);
  if (u <= a2) { const w = u - a1; return 1 + (0.012 + 0.05 * Math.exp(-3 * w)) * Math.sin(w * 34); }
  if (u <= a3) return Math.pow(1 - (u - a2) / 0.25, 3);
  return ek ? 0.26 * bump(u, a3 + 0.14 * ek, 0.4 * ek) + 0.12 * bump(u, a3 + 0.56 * ek, 0.36 * ek) : 0;
};
/* the word's own squeeze along the pull: 8 % before the cue, one overshoot after the release */
const Z = (u) => {
  if (u < a0 - 0.25) return 1;
  if (u < a0) return 1 - 0.08 * ei((u - a0 + 0.25) / 0.25);
  if (u < a0 + 0.08) return 0.92 + 0.08 * (u - a0) / 0.08;
  const b = (u - a3 + 0.05) / 0.22; return b > 0 && b < 1 ? 1 - 0.13 * Math.sin(b * Math.PI) : 1;
};
F5.drive(D.t, D.d, (T) => {
  const u = T - D.t, q = Q(u), z = Z(u), held = c01((u - a0) / 0.2) * (1 - c01((u - a2) / 0.2));
  let jx = 0; const jf = Math.floor((u - a3) * 30);
  if (jf === 0) jx = 14; else if (jf === 1) jx = -9;
  /* a slow push over the whole beat (the word waits for its glyph to be said without freezing) */
  cam.style.transform = `translate(${D.P ? jx : 0}px, ${D.P ? 0 : jx}px) scale(${push(u, 0.35, 0.04).toFixed(4)})`;
  wr.style.transform = D.P ? `scale(${(1 + (1 - z) * 0.35).toFixed(4)}, ${z.toFixed(4)})` : `scale(${z.toFixed(4)}, ${(1 + (1 - z) * 0.35).toFixed(4)})`;
  if (pre) pre.style.opacity = (0.65 + 0.35 * eo(u / 0.3)).toFixed(3);
  for (const b of PL) b.style.opacity = D.P ? c01(q / 0.35).toFixed(3) : 0;
  for (let i = 0; i < U.length; i++) {
    const el = U[i];
    const e = eo((u + 0.12 - i * 0.05) / 0.4);            /* entrance: the first glyph is already rising at frame 0 */
    let tx = 0, ty = (1 - e) * 0.18 * D.px, sx = 1, sy = 1;
    if (i < D.gi) tx = -D.GL * q; else if (i > D.gi) tx = D.GR * q;
    if (D.scale && i === D.gi) {
      const o = (100 * D.SA / (D.SA + D.SB)).toFixed(1) + "%", k = q * (D.SA + D.SB);
      if (D.P) { sy = 1 + k / D.px; el.style.transformOrigin = "50% " + o; } else { sx = 1 + k / D.w[i]; el.style.transformOrigin = o + " 50%"; }
    } else if (q > 0.5) { ty += 3 * held * Math.sin(u * 46 + i * 2); }
    el.style.zIndex = 60;
    el.style.webkitTextStroke = q > 0.004 ? "14px var(--bg)" : "0"; el.style.paintOrder = "stroke fill";   /* cut out of the slices behind it */
    el.style.opacity = (0.15 + 0.85 * e).toFixed(3);
    el.style.filter = e < 0.98 ? `blur(${((1 - e) * 6).toFixed(2)}px)` : "none";
    el.style.transform = `translate(${tx.toFixed(1)}px, ${ty.toFixed(1)}px) scale(${sx.toFixed(4)}, ${sy.toFixed(4)})`;
  }
  for (let k = 0; k < C.length; k++) {
    const el = C[k];
    if (D.scale || q < 0.004) { el.style.opacity = 0; continue; }
    /* slices leave the glyph and travel outward for as long as it is stretched; the nearer one lies on top */
    const up = k < D.na, n = up ? D.na : D.nb, j = up ? k : k - D.na, side = up ? -D.SA : D.SB;
    let f = (j + (u - a0) * 2.2) / n; f -= Math.floor(f);
    const r = side * f * q, wob = held * 9 * Math.sin(f * 11 - u * 27);
    el.style.opacity = c01(q * 12).toFixed(3); el.style.zIndex = 50 - Math.round(f * 40);
    el.style.transform = D.P ? `translate(${wob.toFixed(1)}px, ${r.toFixed(1)}px)` : `translate(${r.toFixed(1)}px, ${wob.toFixed(1)}px)`;
  }
  if (gh) gh.style.transform = `translate(${(D.P ? 0 : -u * 16).toFixed(1)}px, ${(D.P ? -u * 14 : 0).toFixed(1)}px)`;
});
"""
    _drive(X, t, d, js, data)
    X.sfx(tl_ + 0.1, "whoosh_soft", 0.34, at="hit")
    X.sfx(tl_ + 0.35 + hold + 0.25, "pop", 0.42, at="hit")


# ================================================================================================ 3. cross_tape
CSS_TAPE = r"""
.t7-root { position:absolute; inset:0; overflow:hidden; }
.t7c .ct-tape { position:absolute; transform-origin:50% 50%; }
.t7c .ct-band { position:absolute; inset:0; overflow:hidden; background:var(--tb);
  box-shadow: inset 0 1px 0 rgba(255,255,255,.55), inset 0 -1px 0 rgba(0,0,0,.28), 0 16px 32px rgba(0,0,0,.34); }
.t7c .ct-band::before, .t7c .ct-band::after { content:""; position:absolute; left:0; right:0; height:7%; opacity:.85;
  background:repeating-linear-gradient(-45deg, var(--tf) 0 14px, transparent 14px 30px); }
.t7c .ct-band::before { top:3%; } .t7c .ct-band::after { bottom:3%; }
.t7c .ct-strip { position:absolute; left:0; top:50%; display:flex; align-items:center; white-space:nowrap; line-height:1; color:var(--tf);
  font-family:var(--f-display); font-weight:900; will-change:transform; }
.t7c .ct-strip .c { display:block; padding:0 .32em; }
.t7c .ct-strip .num { font-family:var(--f-num, var(--f-display)); letter-spacing:-.02em; }
.t7c .ct-strip .sep { display:block; padding:0 .18em; }
.t7c .ct-dim { position:absolute; inset:-2px; background:var(--bg); opacity:0; pointer-events:none; }
"""


def _rich_units(text):
    """text -> html with digit runs in the number face."""
    out = ""
    for u in units(text):
        if u == " ":
            out += " "
        elif u[:1].isdigit():
            out += f'<span class="num">{esc(u)}</span>'
        else:
            out += esc(u)
    return out


def cross_tape(X, cid, t, d, p):
    """交叉胶带 Cross tape: two or three long diagonal tapes (hazard-striped edges, a 1 px edge highlight, a soft
    shadow on the tape beneath) already lie across the frame, the hero is slammed over them at 0.34 s, and all scroll their repeated phrase in opposite
    directions at different speeds, with ✳ / ↗ marks between copies. On the cue the hero tape decelerates and
    lands the key phrase at frame centre, bumps forward (scale 1.04) while the others dim under a scrim and slow
    down. 9:16: steeper tapes (14–20°), the hero across the middle third, more tapes continue to the bottom edge."""
    F = "cross_tape"
    P = X.portrait
    W, H = X.W, X.H
    raw = p.get("tapes")
    if raw is None:
        txt = _text(F, p, "text", required=False)
        if not txt:
            _err(F, "缺 `tapes`（2–3 条胶带：[\"文字\", …] 或 [{text, color, speed}]），或者至少写一个 `text`")
        raw = [txt, txt, txt]
    if isinstance(raw, str):
        raw = [x for x in raw.split("|") if x.strip()]
    if not isinstance(raw, list) or not raw:
        _err(F, "`tapes` 要写成列表：[\"文字\", …] 或 [{text, color, speed}]")
    if len(raw) > 3:
        _err(F, f"`tapes` 最多 3 条，现在是 {len(raw)} 条")
    pal, mark, on_mark = _colors(X, p)
    tapes = []
    for i, it in enumerate(raw):
        if isinstance(it, (str, int, float)):
            it = {"text": str(it)}
        if not isinstance(it, dict) or not str(it.get("text", "")).strip():
            _err(F, f"`tapes` 第 {i + 1} 条缺 text")
        tx = str(it["text"]).strip()
        if sum(_uw(u) for u in units(tx)) > 14:
            _err(F, f"胶带文字最多约 14 个字宽，「{tx}」太长")
        sp = _num(F, it, "speed", 1.0, 0.2, 3.0)
        tapes.append({"text": tx, "color": _token_color(X, p, it.get("color"), pal), "speed": sp})
    if len(tapes) == 1:
        tapes = tapes + [dict(tapes[0], color=None), dict(tapes[0], color=None)]
    key = _text(F, p, "hl", required=False, alt=("key",))
    if p.get("hero") is not None:
        hero = int(_num(F, p, "hero", 0, 0, len(tapes) - 1))
    else:
        hero = 0
        if key:
            for i, tp in enumerate(tapes):
                if key in tp["text"]:
                    hero = i
                    break
    if not key:
        key = tapes[hero]["text"]
    if key not in tapes[hero]["text"]:
        _err(F, f"`hl`「{key}」不在主胶带文字「{tapes[hero]['text']}」里")
    a = _num(F, p, "angle", 16 if P else 10, 4, 30)
    if P and not (14 <= a <= 20):
        _warn(f"{F}: 竖屏建议 angle 14–20°，现在是 {a:g}°")
    # slots: (cx, cy, angle sign / offset, height); the hero takes slot 0
    if P:
        slots = [(540, 830, -a, 330), (540, 530, a + 2, 196), (540, 1250, a - 3, 196)]      # the second stays under the page's header
        extras = [(540, 1640, -(a - 4), 230), (540, 1990, a, 230)]
        L = 2500
        key_room = 960
        hpx_max = 220
    else:
        slots = [(960, 560, -a, 260), (960, 300, a - 3, 168), (960, 850, a - 2, 168)]
        extras = []
        L = 2700
        key_room = 1500
        hpx_max = 182
    order = [hero] + [i for i in range(len(tapes)) if i != hero]
    defaults = [(mark, on_mark), (pal.get("fg", "#111"), pal.get("bg", "#fff")), (pal.get("card", "#eee"), pal.get("card-fg", "#111"))]
    tape_specs = []
    for z, ti in enumerate(order):
        tp = tapes[ti]
        cx, cy, ang, h = slots[z]
        band, ink = defaults[min(z, 2)]
        if tp["color"]:
            band = tp["color"]
            ink = K._on(band)
        if z > 0 and _mix(band, band, 0) == _mix(tapes[hero]["color"] or mark, mark, 0):
            band, ink = defaults[min(z, 2)]
        px = h * (0.66 if z == 0 else 0.6)
        if z == 0:
            kw = sum(_uw(u) for u in units(key)) + 0.64
            px = min(hpx_max, px, key_room / kw)
            if px < (96 if P else 90):
                _err(F, f"关键短语「{key}」太长，主胶带上放不下 {96 if P else 90} px 的字——缩短 hl")
        tape_specs.append({"ti": ti, "cx": cx, "cy": cy, "ang": ang, "h": h, "band": band, "ink": ink, "px": px, "text": tp["text"], "speed": tp["speed"], "deco": False})
    for j, (cx, cy, ang, h) in enumerate(extras):
        src = tape_specs[1 + j % (len(tape_specs) - 1)] if len(tape_specs) > 1 else tape_specs[0]
        tape_specs.append({"ti": src["ti"], "cx": cx, "cy": cy, "ang": ang, "h": h, "band": src["band"], "ink": src["ink"], "px": h * 0.6,
                           "text": src["text"], "speed": src["speed"] * 0.85, "deco": True})
    tl_ = _land(X, p, t, d, min(2.4, max(1.4, d * 0.45)), word=key, lo=1.2, tail=1.2)
    base_v = 280 if P else 320
    tdec = 0.9
    html = ""
    data_t = []
    zmap = {0: 30}
    for z, sp in enumerate(tape_specs):
        v = base_v * sp["speed"] * (1.0 if z == 0 else (0.85 + 0.3 * (z % 2)))
        sgn = -1 if z % 2 == 0 else 1
        cw = (sum(_uw(u) for u in units(sp["text"])) + 0.64 + 0.62 + 0.36) * sp["px"]
        dist = v * (d + 1.0)
        n = int(math.ceil((2 * L + 2 * dist) / cw)) + 4
        kc = n // 2
        seps = ["star", "arrow"]
        strip = ""
        for c in range(n):
            if z == 0 and c == kc:
                tx = sp["text"]
                k0 = tx.find(key)
                strip += (f'<span class="c">{_rich_units(tx[:k0])}<span class="key">{_rich_units(key)}</span>{_rich_units(tx[k0 + len(key):])}</span>')
            else:
                strip += f'<span class="c">{_rich_units(sp["text"])}</span>'
            strip += _sep(seps[c % 2])
        zi = 30 if z == 0 else (20 - z)
        attrs = ' data-safe="ignore" aria-hidden="true"' if (sp["deco"] or (P and z > 0)) else ""
        html += (f'<div class="ct-tape t{z}" data-layout-allow-overflow{attrs} style="left:{sp["cx"] - L / 2:.0f}px; top:{sp["cy"] - sp["h"] / 2:.0f}px; '
                 f'width:{L}px; height:{sp["h"]}px; z-index:{zi}; --tb:{sp["band"]}; --tf:{sp["ink"]}; transform:rotate({sp["ang"]:.2f}deg)">'
                 f'<div class="ct-band"><div class="ct-strip" style="font-size:{sp["px"]:.1f}px">{strip}</div></div><div class="ct-dim"></div></div>')
        data_t.append({"v": round(v, 1), "sg": sgn, "ang": sp["ang"], "hero": 1 if z == 0 else 0, "L": L,
                       "start": round(-(dist + 120) if sgn > 0 else -120, 1), "deco": 1 if sp["deco"] else 0})
    body = f'<div class="f2-body t7-root t7c">{_fonts_html(X, p, [tp["text"] for tp in tapes])}{html}</div>'
    X.css("fx-t7-tape", CSS_TAPE)
    p.setdefault("caption", False)      # the picture is the spoken line itself
    s, _ = A.stage(X, cid, t, d, p, body)
    data = {"s": s, "t": t, "d": d, "L": round(tl_ - t, 3), "TD": tdec, "tp": data_t}
    js = r"""
const R = document.querySelector(D.s + " .t7c"); if (!R) return;
const TP = [...R.querySelectorAll(".ct-tape")].map(el => ({el, band: el.querySelector(".ct-band"), strip: el.querySelector(".ct-strip"), dim: el.querySelector(".ct-dim"), key: el.querySelector(".key")}));
const HI = 0.34;
let kc = null;
const keyC = () => { if (kc !== null) return kc; const k = TP[0].key; if (!k) return 0; const c = k.closest(".c"); kc = c.offsetLeft + k.offsetLeft + k.offsetWidth / 2; return kc; };
/* distance travelled by a non-hero tape: full speed, then 30 % after the landing (linear ramp over 0.5 s) */
const dist = (u) => { if (u <= D.L) return u; const w = Math.min(0.5, u - D.L); const after = Math.max(0, u - D.L - 0.5); return D.L + (w - 0.7 * w * w / (2 * 0.5)) + 0.3 * after; };
F5.drive(D.t, D.d, (T) => {
  const u = T - D.t;
  for (let z = 0; z < TP.length; z++) {
    const tp = TP[z], dt = D.tp[z];
    /* the other tapes already lie across the frame at frame 0; the hero is slammed down over them (HI = impact) */
    const im = u - HI, w = c01((u - HI + 0.2) / 0.2);
    if (dt.hero) tp.el.style.opacity = c01((u - HI + 0.2) / 0.07).toFixed(3);
    const kick = !dt.hero && im > 0 ? Math.exp(-9 * im) * Math.sin(im * 38) * 16 : 0;
    let x;
    if (dt.hero) {
      const xe = dt.L / 2 - keyC(), ud = D.L - D.TD;
      if (u <= ud) x = xe - dt.sg * dt.v * (D.TD / 3 + ud - u);
      else if (u <= D.L) { const w = (u - ud) / D.TD; x = xe - dt.sg * dt.v * (D.TD / 3) * Math.pow(1 - w, 3); }
      else x = xe;
    } else x = dt.start + dt.sg * dt.v * dist(u);
    tp.strip.style.transform = `translate(${x.toFixed(1)}px, -50%)`;
    let sc = 1;
    if (dt.hero && u < D.L) sc = im < 0 ? 1 + 0.55 * (1 - w * w * w) : 1 - 0.035 * Math.exp(-11 * im) * Math.cos(im * 30);
    if (dt.hero && u > D.L) { const b = (u - D.L) / 0.28; sc = 1 + 0.04 * eo(b) + 0.012 * Math.sin(c01(b) * Math.PI); }
    tp.el.style.transform = `translateY(${kick.toFixed(1)}px) rotate(${dt.ang}deg) scale(${sc.toFixed(4)})`;
    if (dt.hero) tp.band.style.boxShadow = u > D.L ? `inset 0 1px 0 rgba(255,255,255,.6), inset 0 -1px 0 rgba(0,0,0,.28), 0 ${(16 + 14 * eo((u - D.L) / 0.3)).toFixed(1)}px ${(32 + 22 * eo((u - D.L) / 0.3)).toFixed(1)}px rgba(0,0,0,.42)` : "";
    else tp.dim.style.opacity = (0.6 * eo((u - D.L) / 0.35)).toFixed(3);
  }
});
"""
    _drive(X, t, d, js, data)
    X.sfx(t + 0.34, "hit", 0.42, at="hit")
    X.sfx(tl_, "hit", 0.45, at="hit")


def _glue(toks):
    """a number keeps its measure word (48小时, 3个月, 12次) in one token."""
    out = []
    for tk in toks:
        if out and out[-1]["kind"] == "num" and tk["kind"] == "cjk" and not tk["br"] and re.sub(r"[^\w]", "", tk["plain"]) in MEASURE:
            g = out[-1]
            g["txt"] += tk["txt"]
            g["plain"] += tk["plain"]
            g["hi"] = tk["hi"]
            g["e"] = max(g["e"], tk["e"])
            g["em"] = g["em"] or tk["em"]
            continue
        if out and out[-1]["plain"] == "一" and out[-1]["txt"] == "一" and tk["kind"] == "cjk" and not tk["br"]:     # 一 + 开始
            g = out[-1]
            g.update(txt=g["txt"] + tk["txt"], plain=g["plain"] + tk["plain"], hi=tk["hi"], e=max(g["e"], tk["e"]), em=g["em"] or tk["em"], func=False)
            continue
        out.append(dict(tk))
    return out


def _stack(F, X, t, d, p, box, lim):
    """the settled poster of path_text: rows of whole tokens, each row set as large as its width allows (justified
    to the measure), rows holding the key word at lim hmin…hcap px, the others at omin…ocap px; the partition that
    fills the most of the box height wins. A sentence-final 。 is dropped from the display (poster convention).
    → (toks, units with final boxes, block top, block bottom)."""
    p2 = dict(p)
    hl = p.get("hl")
    if hl and not p.get("emphasis"):
        p2["emphasis"] = hl
    sp = VT.speech(F, X, t, d, p2)
    toks = _glue(sp["toks"])
    if len(toks) > 40:
        _err(F, f"这句话切出了 {len(toks)} 个词，最多 40 个——拆成两拍")
    last = toks[-1]
    if last["txt"][-1:] in "。．.！!" and len(last["txt"]) > 1:
        last["txt"] = last["txt"][:-1]
    n = len(toks)
    Wb = box[2] - box[0]
    Hb = box[3] - box[1]
    ems = [VT.em_w(tk["txt"], tk["kind"]) for tk in toks]
    gapf = [0.0] + [VT._gap_em(toks[i - 1], toks[i]) for i in range(1, n)]

    def row_px(a, b, relax):
        w = sum(ems[a:b]) + sum(gapf[a + 1:b])
        hero = any(toks[i]["em"] for i in range(a, b))
        cap = lim["hcap"] if hero else lim["ocap"]
        mn = (lim["hmin"] if hero else lim["omin"]) * relax
        px = min(cap, Wb / max(w, 0.1))
        return px, px >= mn, hero

    def score(bnd, relax):
        """→ (score, block height, shrink k): too tall a block shrinks as a whole while every row keeps its minimum."""
        rows = []
        for a, b in zip(bnd[:-1], bnd[1:]):
            px, ok, hero = row_px(a, b, relax)
            if not ok or (a > 0 and toks[a]["txt"][:1] in VT.PARTICLE):
                return None
            rows.append((px, hero))
        H = sum(px * (1.2 if hero else 1.1) for px, hero in rows)
        k = min(1.0, Hb / H)
        if any(px * k < (lim["hmin"] if hero else lim["omin"]) * relax for px, hero in rows):
            return None
        hero_px = max([px * k for px, hero in rows if hero] or [0.0])
        mid = sum(1 for a, b in zip(bnd[:-1], bnd[1:]) for i in range(a, b - 1) if toks[i]["txt"][-1:] in "，。；！？")   # a clause end inside a row
        lone = sum(1 for a, b in zip(bnd[:-1], bnd[1:]) if b - a == 1 and len(toks[a]["plain"]) < 2 and not toks[a]["em"])  # one glyph on a row
        return H * k / Hb + 0.15 * hero_px / lim["hcap"] - 0.02 * len(rows) - 0.25 * mid - 0.3 * lone, H * k, k
    best = None
    for relax in (1.0, 0.9, 0.8, 0.7, 0.6, 0.5):
        if n <= 15:
            for mask in range(1 << (n - 1)):
                bnd = [0] + [i + 1 for i in range(n - 1) if mask >> i & 1] + [n]
                r = score(bnd, relax)
                if r and (best is None or r[0] > best[0]):
                    best = (r[0], bnd, r[1], r[2])
        else:
            bnd = [0]
            for i in range(1, n):
                if not row_px(bnd[-1], i + 1, relax)[1]:
                    bnd.append(i)
            bnd.append(n)
            r = score(bnd, relax)
            if r:
                best = (r[0], bnd, r[1], r[2])
        if best:
            if relax < 1.0:
                _warn(f"{F}: 句子较长，排版字号放宽到下限的 {relax:.0%}——建议拆成两拍")
            break
    if best is None:
        _err(F, "这句话太长，排不进画面——拆成两拍")
    _, bnd, Ht, shrink = best
    nr = len(bnd) - 1
    lead = min((Hb - Ht) / max(1, nr - 1), 0.5 * Ht / nr) if nr > 1 else 0.0      # leftover height opens the leading
    y = box[1] + (Hb - Ht - lead * (nr - 1)) / 2
    top = y
    U = []
    for a, b in zip(bnd[:-1], bnd[1:]):
        px, _, hero = row_px(a, b, 1.0)
        px *= shrink
        w = (sum(ems[a:b]) + sum(gapf[a + 1:b])) * px
        x = box[0] + (Wb - w) / 2
        for i in range(a, b):
            tk = toks[i]
            x += gapf[i] * px if i > a else 0.0
            us = [u for u in units(tk["txt"]) if u != " "] or [tk["txt"]]
            tot = sum(_uw(u) for u in us) or 1.0
            tw = ems[i] * px
            for u in us:
                uw = tw * _uw(u) / tot
                U.append({"u": u, "x": round(x, 1), "y": round(y + px * 0.05, 1), "px": round(px, 1), "w": round(uw, 1), "k": i,
                          "em": 1 if tk["em"] else 0, "fn": 1 if (tk.get("func") and not tk["em"]) else 0, "num": 1 if u[:1].isdigit() else 0})
                x += uw
        y += px * (1.2 if hero else 1.1) + lead
    return toks, U, top, y - lead


MEASURE = {"小时", "分钟", "秒", "天", "日", "周", "个", "人", "次", "倍", "岁", "年", "个月", "公斤", "公里", "米", "元", "块", "台", "家", "条", "项"}


# ================================================================================================ 4. path_text
CSS_PATH = r"""
.t7-root { position:absolute; inset:0; overflow:hidden; }
.t7p canvas.pt-road { position:absolute; left:0; top:0; }
.t7p .pt-g { position:absolute; left:0; top:0; line-height:1; white-space:nowrap; font-family:var(--f-display); font-weight:900; color:var(--fg);
  transform-origin:50% 50%; will-change:transform; }
.t7p .pt-g.fn { color:var(--muted); font-weight:800; }
.t7p .pt-g.em { color:var(--mark); }
.t7p .pt-g.num { font-family:var(--f-num, var(--f-display)); letter-spacing:-.02em; }
.t7p .pt-ul { position:absolute; left:0; top:0; background:var(--mark); transform-origin:0 50%; transform:scaleX(0); }
"""


def _catmull(pts, n):
    """a smooth polyline through pts (Catmull-Rom) with about n samples."""
    if len(pts) < 2:
        return pts
    ext = [pts[0]] + pts + [pts[-1]]
    out = []
    seg = max(2, n // (len(pts) - 1))
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for s in range(seg):
            u = s / seg
            u2 = u * u
            u3 = u2 * u
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * u + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * u2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * u3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * u + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * u2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * u3)
            out.append((x, y))
    out.append(pts[-1])
    return out


def path_text(X, cid, t, d, p):
    """路径文字 Path text: the sentence flows along a curving road (glyphs placed by arc length, upright CJK with at
    most 10° tangent tilt), 0.8 s entry with an advancing offset, then drifting like a river; on the cue the road's
    control points ease to a straight line (0.8 s) while the glyphs leave it and settle into a poster block keeping
    their order; the key word underlines on its spoken frame. 9:16: the road runs top→bottom as a gentle S and
    straightens into a straight road to the horizon under the text (to the bottom edge); 16:9: left→right."""
    F = "path_text"
    P = X.portrait
    W, H = X.W, X.H
    pal, mark, on_mark = _colors(X, p)
    shape = p.get("path", "wave")
    straighten = p.get("straighten", True)
    if not isinstance(straighten, bool):
        _err(F, "`straighten` 写 true 或 false")
    if P:
        box = (60, 300, 960, 1350)
        lim = {"hmin": 260, "hcap": 340, "omin": 120, "ocap": 240}
    else:
        box = (130, 110, 1790, 830)
        lim = {"hmin": 180, "hcap": 300, "omin": 120, "ocap": 220}
    toks, U, block_top, block_bot = _stack(F, X, t, d, p, box, lim)
    # ---- the curve (frame px)
    if isinstance(shape, list):
        try:
            pts = [(float(a) * W, float(b) * H) for a, b in shape]
        except Exception:
            _err(F, "`path` 自定义时写点列表 [[x, y], …]（0–1 的比例坐标），至少 2 个点")
        if len(pts) < 2:
            _err(F, "`path` 至少 2 个点")
    else:
        if shape not in ("wave", "river", "curve"):
            _err(F, f"`path` 写 wave / river / curve 或点列表，现在是 {shape!r}")
        pts = []
        if P:
            for i in [k / 5 for k in range(71)]:              # sampled every 34 px: bends stay wider than the road
                y = -160 + i * 170
                if shape == "wave":
                    x = 540 + 280 * math.sin(i * 170 / 1150 * 2 * math.pi)
                elif shape == "river":
                    x = 540 + 300 * math.sin(i * 170 / 1300 * 2 * math.pi) + 40 * math.sin(i * 170 / 470 * 2 * math.pi)
                else:
                    x = 540 + 330 * math.sin(i * 170 / 2600 * 2 * math.pi + 0.3)
                pts.append((x, y))
        else:
            for i in [k / 5 for k in range(71)]:
                x = -200 + i * 170
                if shape == "wave":
                    y = 480 + 210 * math.sin(i * 170 / 1250 * 2 * math.pi)
                elif shape == "river":
                    y = 480 + 220 * math.sin(i * 170 / 1400 * 2 * math.pi) + 70 * math.sin(i * 170 / 500 * 2 * math.pi)
                else:
                    y = 480 + 260 * math.sin(i * 170 / 2600 * 2 * math.pi + 0.4)
                pts.append((x, y))
    poly = _catmull(pts, 520)
    arc = [0.0]
    for i in range(1, len(poly)):
        arc.append(arc[-1] + math.hypot(poly[i][0] - poly[i - 1][0], poly[i][1] - poly[i - 1][1]))
    Lp = arc[-1]
    # where the path is inside the frame
    s_in = 0.0
    s_out = Lp
    inside = [i for i, (x, y) in enumerate(poly) if 0 <= x <= W and 0 <= y <= H]
    if inside:
        s_in = arc[inside[0]]
        s_out = arc[inside[-1]]
    # the straight road the curve relaxes into: 9:16 a plumb line at x 540 widening below the text block (the lower
    # picture), 16:9 a level road under the block
    hw_c = 64 if P else 58
    road_y = min(1010, block_bot + 120)
    gaps = [0.08 * u["px"] for u in U]
    Ltxt = sum(u["w"] for u in U) + sum(gaps)
    room = (s_out - s_in) * 0.82
    kc = min(1.0, room / max(Ltxt, 1.0))
    kc = max(0.45, kc)
    cum = []
    c = 0.0
    for i, u in enumerate(U):
        cum.append(round(c + u["w"] * kc / 2, 1))
        c += u["w"] * kc + gaps[i] * kc
    Lt = c
    # straighten timing
    em_idx = [i for i, u in enumerate(U) if u["em"]]
    hl_t = None
    if em_idx:
        hl_t = toks[U[em_idx[0]]["k"]]["s"]
    if p.get("at") is not None or p.get("cue") is not None:
        tl_ = _land(X, p, t, d, d * 0.55, lo=1.6, tail=0.8)
    elif hl_t is not None:
        tl_ = max(t + min(1.6, d * 0.3), min(hl_t, t + d - 0.8))
    else:
        tl_ = t + min(d - 0.8, max(1.6, d * 0.55))
    st0 = max(t + 0.95, tl_ - 0.94) - t
    # canvas data: the curve and the straight road, sampled
    step = max(1, len(poly) // 260)
    cv = [[round(poly[i][0], 1), round(poly[i][1], 1)] for i in range(0, len(poly), step)]
    ca = [round(arc[i], 1) for i in range(0, len(poly), step)]
    ns = len(cv)
    sv = []
    shw = []

    def lerp_edge(a, b, k):
        return round(a + (b - a) * k / max(1, ns - 1), 1)
    for k in range(ns):
        if P:
            y = lerp_edge(-40, H + 60, k) if isinstance(shape, list) else cv[k][1]
            sv.append([540, y])
            g = max(0.0, (y - block_bot - 10) / max(1.0, H - block_bot))
            shw.append(round(hw_c + (560 - hw_c) * g ** 1.0, 1))
        else:
            sv.append([lerp_edge(-60, W + 60, k) if isinstance(shape, list) else cv[k][0], round(road_y, 1)])
            shw.append(78)
    # underline boxes for the key word(s)
    ul = []
    if em_idx and straighten:
        grp = [em_idx[0]]
        for i in em_idx[1:]:
            if i == grp[-1] + 1 and abs(U[i]["y"] - U[grp[-1]]["y"]) < 4:
                grp.append(i)
            else:
                ul.append(grp)
                grp = [i]
        ul.append(grp)
    html = ""
    for i, u in enumerate(U):
        cls = "pt-g" + (" em" if u["em"] else "") + (" fn" if u["fn"] else "") + (" num" if u["num"] else "")
        html += f'<div class="{cls} g{i}" style="font-size:{u["px"]:.1f}px">{esc(u["u"])}</div>'
    ulh = ""
    uld = []
    for grp in ul:
        x0 = U[grp[0]]["x"]
        x1 = U[grp[-1]]["x"] + U[grp[-1]]["w"]
        pxm = max(U[i]["px"] for i in grp)
        y = U[grp[0]]["y"] + pxm * 1.02
        hh = max(8, pxm * 0.075)
        uld.append([grp[0], grp[-1]])
        ulh += f'<i class="pt-ul" style="left:{x0:.1f}px; top:{y:.1f}px; width:{x1 - x0:.1f}px; height:{hh:.1f}px"></i>'
    body = (f'<div class="f2-body t7-root t7p" style="--mark:{mark}">{_fonts_html(X, p, [tk["txt"] for tk in toks])}'
            f'<div class="pt-cam" data-layout-allow-overflow style="position:absolute; inset:0; transform-origin:50% 50%">'
            f'<canvas class="pt-road" data-safe="ignore" aria-hidden="true"></canvas>{ulh}{html}</div></div>')
    X.css("fx-t7-path", CSS_PATH)
    p.setdefault("caption", False)      # the picture is the spoken line itself
    s, _ = A.stage(X, cid, t, d, p, body)
    road = _mix(pal.get("fg", "#111"), pal.get("bg", "#fff"), 0.86)
    edge = _mix(pal.get("fg", "#111"), pal.get("bg", "#fff"), 0.55)
    data = {"s": s, "t": t, "d": d, "P": 1 if P else 0, "W": W, "H": H, "U": [[u["x"], u["y"], u["px"], u["w"]] for u in U], "cum": cum, "ul": uld, "kc": round(kc, 4),
            "Lt": round(Lt, 1), "sin": round(s_in, 1), "sout": round(s_out, 1), "cv": cv, "ca": ca, "sv": sv, "shw": shw, "hwc": hw_c, "bt": round(block_top, 1), "bb": round(block_bot, 1), "ry": round(road_y, 1),
            "trail": "".join(u["u"] for u in U), "fg": pal.get("fg", "#111"), "ST": round(st0, 3), "SD": 0.8,
            "LL": round(tl_ - t, 3), "str": 1 if straighten else 0, "road": road, "edge": edge, "mk": mark, "dark": 1 if _lum(pal.get("bg", "#fff")) < 0.3 else 0}
    js = r"""
const R = document.querySelector(D.s + " .t7p"); if (!R) return;
const cam = R.querySelector(".pt-cam"), G = [...R.querySelectorAll(".pt-g")], UL = [...R.querySelectorAll(".pt-ul")];
const cv = R.querySelector(".pt-road"); cv.width = D.W; cv.height = D.H; cv.style.width = D.W + "px"; cv.style.height = D.H + "px";
const g = cv.getContext("2d");
const N = D.cv.length, Lp = D.ca[N - 1];
/* point + tangent at arc s on the road as it is now (kb = how far the bends have relaxed) */
const at = (s, kb) => {
  s = cl(s, 0, Lp);
  let lo = 0, hi = N - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (D.ca[m] <= s) lo = m; else hi = m; }
  const f = (s - D.ca[lo]) / Math.max(1e-6, D.ca[hi] - D.ca[lo]);
  const q = (i, a) => lerp(D.cv[i][a], D.sv[i][a], kb);
  const x = lerp(q(lo, 0), q(hi, 0), f), y = lerp(q(lo, 1), q(hi, 1), f);
  return [x, y, Math.atan2(q(hi, 1) - q(lo, 1), q(hi, 0) - q(lo, 0))];
};
/* the real glyph widths replace the estimated ones: every row closes up and is centred again (cached once the fonts
   are in); the underlines follow their words */
let FX_ = null;
const finals = () => {
  if (FX_) return FX_;
  const ws = G.map(el => el.offsetWidth), out = D.U.map(U => U.slice());
  for (let a = 0; a < out.length;) {
    let b = a; while (b + 1 < out.length && Math.abs((D.U[b + 1][1] - D.U[a][1])) < 0.5) b++;
    const x0 = D.U[a][0], x1 = D.U[b][0] + D.U[b][3]; let x = 0; const xs = [];
    for (let i = a; i <= b; i++) { if (i > a) x += Math.max(0, D.U[i][0] - D.U[i - 1][0] - D.U[i - 1][3]); xs.push(x); x += ws[i]; }
    const off = (x0 + x1) / 2 - x / 2;
    for (let i = a; i <= b; i++) { out[i][0] = off + xs[i - a]; out[i][3] = ws[i]; }
    a = b + 1;
  }
  UL.forEach((b, j) => { const [p, q] = D.ul[j]; b.style.left = out[p][0].toFixed(1) + "px"; b.style.width = (out[q][0] + out[q][3] - out[p][0]).toFixed(1) + "px"; });
  if (!document.fonts || document.fonts.status === "loaded") FX_ = out;
  return out;
};
/* reading order runs along the road: the first glyph leads, entering from the far end and travelling toward the
   start (38 % of the text already on the road at frame 0), then a slow drift */
const head = (u) => D.sout + 40 - D.Lt * (0.38 + 0.62 * eo(u / 0.8)) - 46 * u;
const FAMD = (getComputedStyle(R).getPropertyValue("--f-display") || "sans-serif").trim();
const trail = [...D.trail].filter(c => c.trim());
/* 9:16 trail marks: mark v sits at yOf(v), a table integrated once so spacing grows with size and nothing jumps */
const markPx = (y) => 84 + 300 * Math.pow(c01((y - D.bb) / (D.H - D.bb)), 1.1);
const YT = [D.bb + 50]; while (YT[YT.length - 1] < D.H + 260) { const y = YT[YT.length - 1]; YT.push(y + (markPx(y) * 1.05 + 6) * 0.05); }
const yOf = (v) => { const q = v / 0.05, i = Math.floor(q); return i + 1 >= YT.length ? D.H + 999 : lerp(YT[i], YT[i + 1], q - i); };
const drawRoad = (k, u) => {
  g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, D.W, D.H);
  const C = [], L = [], Rr = [];
  const kp = ei(k), kw = ei((k - 0.25) / 0.75);        /* the bends relax, the road widens just behind them */
  for (let i = 0; i < N; i++) C.push([lerp(D.cv[i][0], D.sv[i][0], kp), lerp(D.cv[i][1], D.sv[i][1], kp)]);
  for (let i = 0; i < N; i++) {
    const a = C[Math.max(0, i - 1)], b = C[Math.min(N - 1, i + 1)];
    let nx = -(b[1] - a[1]), ny = b[0] - a[0]; const m = Math.hypot(nx, ny) || 1; nx /= m; ny /= m;
    const hw = lerp(D.hwc, D.shw[i], kw);
    L.push([C[i][0] + nx * hw, C[i][1] + ny * hw]); Rr.push([C[i][0] - nx * hw, C[i][1] - ny * hw]);
  }
  g.beginPath(); g.moveTo(L[0][0], L[0][1]);
  for (let i = 1; i < N; i++) g.lineTo(L[i][0], L[i][1]);
  for (let i = N - 1; i >= 0; i--) g.lineTo(Rr[i][0], Rr[i][1]);
  g.closePath(); g.fillStyle = D.road; g.fill();
  g.save(); g.clip();
  /* the words' trail marks pressed into the road surface, travelling toward the viewer / the start */
  if (k > 0.6) {
    g.fillStyle = D.fg; g.textBaseline = "middle"; g.textAlign = "center";
    const al = 0.3 * c01((k - 0.6) / 0.4);
    if (D.P) {
      const sh = u * 0.85, base = Math.floor(sh);
      for (let m = 0; m < 60; m++) {
        const v = m + sh - base, y = yOf(v); if (y > D.H + 200) break;
        const px = markPx(y);
        g.globalAlpha = al * c01(v) * (0.55 + 0.45 * c01((y - D.bb) / (D.H - D.bb))); g.font = `900 ${px.toFixed(1)}px ${FAMD}`;
        const c = m - base; g.fillText(trail[((c % trail.length) + trail.length) % trail.length] || "", 540, y);
      }
    } else {
      let x = -((u * 120) % 96), j = 0;
      while (x < D.W + 96) { g.globalAlpha = al; g.font = `900 64px ${FAMD}`; g.fillText(trail[(j + Math.floor(u * 120 / 96)) % trail.length] || "", x, D.ry); x += 96; j++; }
    }
    g.globalAlpha = 1;
  }
  g.restore();
  g.lineWidth = 3; g.strokeStyle = D.edge; g.globalAlpha = 0.7;
  g.beginPath(); g.moveTo(L[0][0], L[0][1]); for (let i = 1; i < N; i++) g.lineTo(L[i][0], L[i][1]); g.stroke();
  g.beginPath(); g.moveTo(Rr[0][0], Rr[0][1]); for (let i = 1; i < N; i++) g.lineTo(Rr[i][0], Rr[i][1]); g.stroke();
  g.globalAlpha = 1;
  /* the centre dashes hand over to the trail marks once the road is straight */
  g.strokeStyle = D.mk; g.lineCap = "butt"; g.globalAlpha = 1 - c01((k - 0.5) / 0.5);
  const per = 90, off = u * 150;
  for (let i = 1; i < N; i++) {
    const hw = lerp(D.hwc, D.shw[i], kw);
    const ph = D.ca[i] - off;
    if (((ph % per) + per) % per > per * 0.5) continue;
    g.lineWidth = Math.max(3, hw * 0.05); g.beginPath(); g.moveTo(C[i - 1][0], C[i - 1][1]); g.lineTo(C[i][0], C[i][1]); g.stroke();
  }
  g.globalAlpha = 1;
  /* 9:16: behind the settled words the road fades back so the block reads */
  if (D.P && kp > 0) {
    g.globalCompositeOperation = "destination-out";
    const gr = g.createLinearGradient(0, D.bt - 80, 0, D.bb + 60);
    gr.addColorStop(0, `rgba(0,0,0,${(0.78 * kp).toFixed(3)})`); gr.addColorStop(0.85, `rgba(0,0,0,${(0.78 * kp).toFixed(3)})`); gr.addColorStop(1, "rgba(0,0,0,0)");
    g.fillStyle = gr; g.fillRect(0, 0, D.W, D.bb + 60);
    g.globalCompositeOperation = "source-over";
  }
};
F5.drive(D.t, D.d, (T) => {
  const u = T - D.t;
  const kr = D.str ? c01((u - D.ST) / D.SD) : 0;                 /* linear; every user eases it once */
  drawRoad(kr, u);
  const hd = D.str ? head(Math.min(u, D.ST + D.SD)) : head(Math.min(u, D.LL)) ;
  const n = G.length, FU = finals();
  for (let i = 0; i < n; i++) {
    const U = FU[i];
    const s = hd + D.cum[i];
    const [x, y, ang] = at(s, ei(kr));
    let tilt = D.P ? (ang - Math.PI / 2) : ang;            /* upright CJK: only a hint of the tangent, at most 10° */
    tilt = cl(tilt * 0.35, -0.1745, 0.1745);
    const w = D.str ? c01((u - D.ST - 0.14 * i / Math.max(1, n - 1)) / D.SD) : 0, ku = ei(w);
    /* the reading axis opens first, the rows level out after: neighbours never pile up on the way */
    const kx = ei(w / 0.72), ky = D.P ? ei((w - 0.28) / 0.72) : ku;
    const sc = lerp(D.kc, 1, ei((w - 0.3) / 0.7));                     /* it grows only once it has room */
    const fx = U[0] + U[3] / 2, fy = U[1] + U[2] / 2;
    const cx = lerp(x, fx, kx), cy = lerp(y, fy, ky);
    const el = G[i];
    const vis = s > D.sout + U[3] ? 0 : 1;
    el.style.opacity = (D.str ? Math.max(vis, ku > 0 ? 1 : 0) : vis);
    const riding = !D.str || ku < 0.999;
    if (riding && el.dataset.safe !== "ignore") el.dataset.safe = "ignore";
    else if (!riding && el.dataset.safe) delete el.dataset.safe;
    el.style.transform = `translate(${(cx - U[3] / 2).toFixed(1)}px, ${(cy - U[2] / 2).toFixed(1)}px) rotate(${(tilt * (1 - ku)).toFixed(4)}rad) scale(${sc.toFixed(4)})`;
  }
  for (const b of UL) b.style.transform = `scaleX(${eo((u - D.LL) / 0.3).toFixed(4)})`;
  cam.style.transform = `scale(${push(u, D.LL, 0.03).toFixed(4)})`;
});
"""
    _drive(X, t, d, js, data)
    X.sfx(t + st0, "whoosh_soft", 0.3, at="hit")
    X.sfx(tl_, "hit", 0.4, at="hit")


# ================================================================================================ 5. phrase_fill
CSS_FILL = r"""
.t7-root { position:absolute; inset:0; overflow:hidden; }
.t7f .pf-clip { position:absolute; left:0; top:0; }
.t7f .pf-row { position:absolute; left:0; white-space:nowrap; line-height:1; font-family:var(--f-display); font-weight:900; color:var(--fg); will-change:transform; display:flex; align-items:center; }
.t7f .pf-row.alt { color:color-mix(in srgb, var(--fg) 72%, var(--bg)); }
.t7f .pf-row .c { display:block; padding:0 .16em; }
.t7f .pf-row .num { font-family:var(--f-num, var(--f-display)); letter-spacing:-.02em; }
.t7f .pf-row .sep { display:block; padding:0 .2em; color:var(--mark); }
.t7f .pf-row .ph { display:inline-block; transform-origin:50% 60%; }
.t7f .pf-dim { position:absolute; left:0; top:0; width:100%; height:100%; background:var(--bg); opacity:0; }
.t7f .pf-title { position:absolute; font-family:var(--f-body); font-weight:800; color:var(--muted); white-space:nowrap; line-height:1.2; }
"""


def _shape_poly(name, x0, y0, x1, y1, P):
    """built-in silhouettes as polygons in frame px."""
    w = x1 - x0
    h = y1 - y0
    cx = (x0 + x1) / 2
    pts = []
    if name == "drop":
        N = 120
        mx = 0.0
        raw = []
        for i in range(N + 1):
            th = 2 * math.pi * i / N
            xx = math.sin(th) * (math.sin(th / 2) ** 1.25)
            yy = (1 - math.cos(th)) / 2
            raw.append((xx, yy))
            mx = max(mx, abs(xx))
        for xx, yy in raw:
            pts.append((cx + xx / mx * w / 2, y0 + yy * h))
    elif name in ("circle", "globe"):
        for i in range(120):
            a = 2 * math.pi * i / 120
            pts.append((cx + math.cos(a) * w / 2, (y0 + y1) / 2 + math.sin(a) * h / 2))
    elif name == "battery":
        r = min(w, h) * 0.08

        def rr(ax0, ay0, ax1, ay1, rad):
            out = []
            for (ccx, ccy, a0) in ((ax1 - rad, ay0 + rad, -90), (ax1 - rad, ay1 - rad, 0), (ax0 + rad, ay1 - rad, 90), (ax0 + rad, ay0 + rad, 180)):
                for k in range(9):
                    a = math.radians(a0 + k * 90 / 8)
                    out.append((ccx + math.cos(a) * rad, ccy + math.sin(a) * rad))
            return out
        if P:
            nub = (cx - w * 0.17, y0, cx + w * 0.17, y0 + h * 0.05)
            body = rr(x0, y0 + h * 0.05, x1, y1, r)
            # start at the body's top-right corner going clockwise; insert the nub on the top edge
            pts = [(nub[0], nub[3]), (nub[0], nub[1]), (nub[2], nub[1]), (nub[2], nub[3])] + body[:-9] + body[-9:]
            pts = [(nub[2], nub[3]), (nub[2], nub[1]), (nub[0], nub[1]), (nub[0], nub[3])][::-1] + body
        else:
            body = rr(x0, y0, x1 - w * 0.05, y1, r)
            nub = (x1 - w * 0.05, (y0 + y1) / 2 - h * 0.17, x1, (y0 + y1) / 2 + h * 0.17)
            pts = body[:9] + [(nub[0], nub[1]), (nub[2], nub[1]), (nub[2], nub[3]), (nub[0], nub[3])] + body[9:]
    elif name == "bottle":
        nw = w * 0.3
        prof = [(0.0, nw / 2), (0.12, nw / 2), (0.2, nw / 2 * 1.08), (0.32, w / 2), (1.0, w / 2)]
        right = [(cx + r_, y0 + f * h) for f, r_ in prof]
        left = [(cx - r_, y0 + f * h) for f, r_ in prof][::-1]
        pts = right + left
    elif name == "house":
        pts = [(cx, y0), (x1, y0 + h * 0.36), (x1, y1), (x0, y1), (x0, y0 + h * 0.36)]
    elif name == "arrow":
        pts = [(cx, y0), (x1, y0 + h * 0.42), (cx + w * 0.22, y0 + h * 0.42), (cx + w * 0.22, y1), (cx - w * 0.22, y1), (cx - w * 0.22, y0 + h * 0.42), (x0, y0 + h * 0.42)]
    elif name == "sea":
        N = 60
        for i in range(N + 1):
            x = x0 + w * i / N
            y = y0 + h * 0.06 + h * 0.05 * math.sin(i / N * 2 * math.pi * 2.2) + h * 0.02 * math.sin(i / N * 2 * math.pi * 5.3)
            pts.append((x, y))
        pts += [(x1, y1), (x0, y1)]
    else:
        return None
    return pts


def _spans(poly, y):
    """horizontal extent of the polygon at height y → (xmin, xmax) or None."""
    xs = []
    n = len(poly)
    for i in range(n):
        ax, ay = poly[i]
        bx, by = poly[(i + 1) % n]
        if (ay <= y < by) or (by <= y < ay):
            xs.append(ax + (y - ay) * (bx - ax) / (by - ay))
    if len(xs) < 2:
        return None
    return min(xs), max(xs)


def phrase_fill(X, cid, t, d, p):
    """文字成像 Phrase fill: a silhouette (drop, battery, bottle, house, arrow, circle, sea, or your own polygon) built
    entirely from rows of a repeated phrase; each row scrolls at its own speed in alternating directions, the type
    size follows the local width of the shape (bigger where it is wide), rows reveal top→bottom over 1.2 s. On the
    cue all rows slow to a near stop and one copy of the key word (in the widest readable row) lights up in the
    accent while the rest dims under a scrim. 9:16: tall shapes running past the bottom edge; 16:9: wide shapes."""
    F = "phrase_fill"
    P = X.portrait
    W, H = X.W, X.H
    text = _text(F, p, "text", alt=("phrase",))
    if sum(_uw(u) for u in units(text)) > 10:
        _err(F, f"`text` 是要重复的短语，最多约 10 个字宽，现在「{text}」太长")
    hl = _text(F, p, "hl", required=False, alt=("key",)) or text
    if hl not in text:
        _err(F, f"`hl`「{hl}」不在 text「{text}」里")
    speed = _num(F, p, "speed", 90, 20, 300)
    shape = p.get("shape") or ("drop" if P else "sea")
    title = _text(F, p, "title", required=False, alt=("label",))
    pal, mark, on_mark = _colors(X, p)
    if P:
        bx = (60, 360 if title else 300, 1020, 1990)
    else:
        bx = (70, 300, 1850, 1130)
    if isinstance(shape, list):
        try:
            poly = [(bx[0] + float(a) * (bx[2] - bx[0]), bx[1] + float(b) * (bx[3] - bx[1])) for a, b in shape]
        except Exception:
            _err(F, "`shape` 自定义时写点列表 [[x, y], …]（0–1，相对形状框），至少 3 个点")
        if len(poly) < 3:
            _err(F, "`shape` 至少 3 个点")
        sname = "custom"
    else:
        sname = str(shape)
        if sname == "sea" and P:
            bx = (0, 600, 1080, 1990)
        if sname in ("circle", "globe"):
            if P:
                bx = (40, 330, 1040, 2150)              # a tall ellipse running past the bottom edge
            else:
                bx = (520, 150, 1400, 1030)
        if sname == "bottle" and not P:
            bx = (700, 120, 1220, 1120)
        if sname == "drop" and not P:
            bx = (640, 110, 1280, 1070)
        if sname in ("house", "arrow") and not P:
            bx = (440, 100, 1480, 1075)
        poly = _shape_poly(sname, *bx, P)
        if poly is None:
            _err(F, f"`shape` 写 drop / battery / bottle / house / arrow / circle / sea，或点列表，现在是 {shape!r}")
    ys = [y for _, y in poly]
    ytop, ybot = min(ys), max(ys)
    # ---- rows
    k_w, lo, hi = (0.21, 96, 230) if P else (0.12, 90, 210)
    rows = []
    y = ytop + 4
    guard = 0
    while y < min(ybot, H + 40) and guard < 40:
        guard += 1
        probe = None
        for f in (0.5, 0.3, 0.7, 0.1, 0.9):
            probe = _spans(poly, y + f * lo)
            if probe:
                break
        if not probe:
            y += lo * 0.6
            continue
        span = probe[1] - probe[0]
        px = span * k_w
        if sname == "sea":
            depth = (y - ytop) / max(1.0, min(ybot, H) - ytop)
            px = lo + (hi - lo) * (depth ** 1.1)
        px = max(lo, min(hi, px))
        sp2 = _spans(poly, y + px * 0.5) or probe
        rows.append({"y": round(y, 1), "px": round(px, 1), "x0": sp2[0], "x1": sp2[1]})
        y += px * 1.06
    if len(rows) < 3:
        _err(F, "形状太小，放不下三行字——换一个形状或把它画大")
    # the lit row: the widest row whose text sits in the readable band
    rlo, rhi = (330, 960) if P else (330, 900)
    cand = [i for i, r in enumerate(rows) if r["y"] >= rlo and r["y"] + r["px"] <= rhi]
    if not cand:
        cand = list(range(len(rows)))
    lit = max(cand, key=lambda i: (rows[i]["x1"] - rows[i]["x0"]) * (1.0 if not P or rows[i]["x1"] <= 1000 else 0.8))
    hlw = sum(_uw(u) for u in units(hl)) * rows[lit]["px"]
    if hlw > (rows[lit]["x1"] - rows[lit]["x0"]) * 0.98:
        _warn(f"{F}: 「{hl}」比亮起的那一行还宽，会被形状边裁掉——缩短 hl 或换宽一点的形状")
    tl_ = _land(X, p, t, d, min(2.6, max(1.6, d * 0.5)), word=hl, lo=1.4, tail=1.0)
    tdec = 0.7
    html = ""
    data_r = []
    n = len(rows)
    for i, r in enumerate(rows):
        v = speed * (0.7 + 0.6 * ((i * 0.61803) % 1.0))
        sg = 1 if i % 2 == 0 else -1
        cw = (sum(_uw(u) for u in units(text)) + 0.32 + 0.74) * r["px"]
        dist = v * (d + 1.0)
        span = r["x1"] - r["x0"]
        nc = int(math.ceil((span + dist + W) / cw)) + 3
        kc = nc // 2
        strip = ""
        for c in range(nc):
            if i == lit and c == kc:
                k0 = text.find(hl)
                strip += (f'<span class="c">{_rich_units(text[:k0])}<span class="ph">{_rich_units(hl)}</span>{_rich_units(text[k0 + len(hl):])}</span>')
            else:
                strip += f'<span class="c">{_rich_units(text)}</span>'
            strip += _sep("dot")
        cls = "pf-row" + (" alt" if i % 3 == 1 else "") + (" lit" if i == lit else "")
        zi = 3 if i == lit else 1
        html += (f'<div class="{cls} r{i}" style="top:{r["y"]:.1f}px; height:{r["px"] * 1.06:.1f}px; font-size:{r["px"]:.1f}px; z-index:{zi}">{strip}</div>')
        start = r["x0"] - (dist + 60) if sg > 0 else r["x0"] - 60
        data_r.append({"v": round(v, 1), "sg": sg, "st": round(start, 1), "cx": round((r["x0"] + r["x1"]) / 2, 1),
                       "rv": round(-0.25 + 1.2 * i / max(1, n - 1), 3), "lit": 1 if i == lit else 0})
    clip = "polygon(" + ", ".join(f"{x:.1f}px {y:.1f}px" for x, y in poly) + ")"
    svg_pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in poly)
    outline = (f'<svg class="pf-ol" data-safe="ignore" aria-hidden="true" width="{W}" height="{H}" style="position:absolute; left:0; top:0; overflow:visible">'
               f'<polygon points="{svg_pts}" fill="color-mix(in srgb, var(--fg) 5%, transparent)" stroke="none"/></svg>')
    outline2 = (f'<svg class="pf-ol2" data-safe="ignore" aria-hidden="true" width="{W}" height="{H}" style="position:absolute; left:0; top:0; overflow:visible">'
                f'<polygon class="pf-st" points="{svg_pts}" fill="none" stroke="var(--fg)" stroke-opacity="0.35" stroke-width="3"/></svg>')
    tit = ""
    if title:
        tpx = 50 if P else 44
        lw = 940 if P else 1700
        tpx = max(44 if P else 34, min(tpx, lw / max(1.0, FT.width(title))))
        if P:
            tit = f'<div class="pf-title" style="left:60px; top:280px; font-size:{tpx:.0f}px">{esc(title)}</div>'
        else:
            tw_ = FT.width(title) * tpx
            tit = f'<div class="pf-title" style="left:{(W - tw_) / 2:.0f}px; top:{max(40, bx[1] - tpx * 2.1):.0f}px; font-size:{tpx:.0f}px">{esc(title)}</div>'
    body = (f'<div class="f2-body t7-root t7f" style="--mark:{mark}">{_fonts_html(X, p, [text])}'
            f'<div class="pf-cam" data-layout-allow-overflow style="position:absolute; inset:0; transform-origin:50% 45%">{outline}'
            f'<div class="pf-clip" data-safe="ignore" data-layout-allow-overflow style="width:{W}px; height:{H}px; clip-path:{clip}; -webkit-clip-path:{clip}">'
            f'{html}<div class="pf-dim" style="z-index:2"></div></div>{outline2}</div>{tit}</div>')
    X.css("fx-t7-fill", CSS_FILL)
    p.setdefault("caption", False)      # the picture is the spoken line itself
    s, _ = A.stage(X, cid, t, d, p, body)
    data = {"s": s, "t": t, "d": d, "L": round(tl_ - t, 3), "TD": tdec, "rows": data_r, "lit": lit}
    js = r"""
const R = document.querySelector(D.s + " .t7f"); if (!R) return;
const cam = R.querySelector(".pf-cam"), RW = [...R.querySelectorAll(".pf-row")], dim = R.querySelector(".pf-dim");
const st = R.querySelector(".pf-st"), ph = R.querySelector(".pf-row.lit .ph");
const ud = D.L - D.TD;
/* shared travel profile: full speed, a cubic slow-down of TD s ending on the cue, then 3 % creep */
const dist = (u) => { if (u <= ud) return u; if (u <= D.L) { const w = (u - ud) / D.TD; return ud + D.TD / 3 * (1 - Math.pow(1 - w, 3)); } return ud + D.TD / 3 + 0.03 * (u - D.L); };
let pc = null;
const phC = () => { if (pc !== null) return pc; if (!ph) return 0; const c = ph.closest(".c"); pc = c.offsetLeft + ph.offsetLeft + ph.offsetWidth / 2; return pc; };
F5.drive(D.t, D.d, (T) => {
  const u = T - D.t;
  for (let i = 0; i < RW.length; i++) {
    const el = RW[i], r = D.rows[i];
    let x;
    if (r.lit) { const xe = r.cx - phC(); x = xe - r.sg * r.v * (dist(D.L) - dist(u)); }
    else x = r.st + r.sg * r.v * dist(u);
    const e = eo((u - r.rv) / 0.35);
    el.style.opacity = e.toFixed(3);
    el.style.transform = `translateX(${(x + r.sg * -46 * (1 - e)).toFixed(1)}px)`;
  }
  const k = eo((u - D.L) / 0.4);
  dim.style.opacity = (0.55 * k).toFixed(3);
  if (ph) {
    const b = u - D.L;
    ph.style.color = b >= 0 ? "var(--mark)" : "";
    ph.style.textShadow = b >= 0 ? `0 0 ${(18 + 8 * Math.sin(b * 2.6)).toFixed(1)}px color-mix(in srgb, var(--mark) 55%, transparent)` : "none";
    ph.style.transform = `scale(${(b >= 0 ? 1 + 0.1 * Math.sin(Math.min(1, b / 0.3) * Math.PI) : 1).toFixed(4)})`;
  }
  if (st) st.setAttribute("stroke-opacity", (0.35 + 0.3 * k).toFixed(3));
  cam.style.transform = `scale(${push(u, D.L, 0.03).toFixed(4)})`;
});
"""
    _drive(X, t, d, js, data)
    X.sfx(t + 0.05, "whoosh_soft", 0.28, at="hit")
    X.sfx(tl_, "hit", 0.4, at="hit")


# ================================================================================================ 6. center_build
CSS_CENTER = r"""
.t7-root { position:absolute; inset:0; overflow:hidden; }
.t7b .cb-w { position:absolute; left:0; top:0; line-height:1; white-space:nowrap; font-family:var(--f-display); font-weight:900; color:var(--fg); opacity:0; will-change:transform, opacity; }
.t7b .cb-w .num { font-family:var(--f-num, var(--f-display)); letter-spacing:-.02em; }
.t7b .cb-w.em { color:var(--mark); }
.t7b .cb-caret { position:absolute; left:0; top:0; width:10px; background:var(--mark); }
.t7b .cb-floor { position:absolute; left:0; right:0; bottom:0; background:linear-gradient(180deg, color-mix(in srgb, var(--fg) 9%, transparent), color-mix(in srgb, var(--fg) 2%, transparent)); }
.t7b .cb-hz { position:absolute; left:0; right:0; height:2px; background:color-mix(in srgb, var(--fg) 22%, transparent); }
.t7b .cb-mir { position:absolute; left:0; top:0; width:100%; height:100%; opacity:.32; transform-origin:0 0; pointer-events:none; }
"""


NEG = set("不没未别非再很最更太")


def _chunks(toks, max_len=3):
    """speech tokens → word chunks of 2–4 glyphs: neighbours merge while the chunk stays ≤ max_len glyphs, never
    across sentence punctuation; a number stays its own chunk."""
    out = []
    for k, tk in enumerate(toks):
        n = len(re.sub(r"[^\w%]", "", tk["plain"]))
        neg = n == 1 and tk["plain"] in NEG                 # 不 / 没 … bind to the word after them, not before
        if out and not neg:
            cur = out[-1]
            cn = len(re.sub(r"[^\w%]", "", cur["plain"]))
            ends = cur["txt"][-1:] in VT.CLOSE
            if (not ends and not tk["br"] and tk["kind"] != "num" and cur["kind"] != "num" and cn + n <= max_len
                    and not (cur["kind"] == "lat" or tk["kind"] == "lat")) or (n == 1 and tk["plain"] in VT.PARTICLE and not tk["br"]):
                cur["txt"] += tk["txt"]
                cur["plain"] += tk["plain"]
                cur["toks"].append(k)
                cur["em"] = cur["em"] or tk["em"]
                continue
        out.append({"txt": tk["txt"], "plain": tk["plain"], "kind": tk["kind"], "toks": [k], "s": tk["s"], "em": tk["em"], "br": tk["br"]})
    return out


def _split_one(ch, toks):
    """a sentence that is one single chunk becomes two, so the block always has a line to grow: at the largest pause
    between its tokens, or (one token) in the middle of its glyphs. A single glyph stays whole."""
    ks = ch["toks"]
    if len(ks) > 1:
        cut = max((k for k in range(1, len(ks)) if toks[ks[k]]["txt"][:1] not in VT.PARTICLE), default=None,
                  key=lambda k: (round(toks[ks[k]]["s"] - toks[ks[k - 1]]["e"], 2), -abs(k - len(ks) / 2)))
        if cut is not None:
            out = []
            for part in (ks[:cut], ks[cut:]):
                out.append(dict(ch, txt="".join(toks[k]["txt"] for k in part), plain="".join(toks[k]["plain"] for k in part),
                                toks=part, s=toks[part[0]]["s"], em=any(toks[k]["em"] for k in part)))
            return out
    us = units(ch["txt"])
    words = [i for i, u in enumerate(us) if u != " " and u not in VT.CLOSE]
    if len(words) < 2:
        return [ch]
    cut = words[len(words) // 2]
    a, b = "".join(us[:cut]).strip(), "".join(us[cut:])
    mid = max(ch["s"] + 0.2, (ch["s"] + toks[ks[-1]]["e"]) / 2)
    return [dict(ch, txt=a, plain=_plain(a)), dict(ch, txt=b, plain=_plain(b), s=round(mid, 3))]


def _glyphs(s):
    n = 0.0
    for u in units(s):
        if u == " ":
            continue
        if u[:1].isascii() and u[:1].isalnum():
            n += 0.6 * len(u)
        elif u in VT.CLOSE or u in VT.OPEN:
            n += 0.5
        else:
            n += 1
    return n


def center_build(X, cid, t, d, p):
    """居中生长 Center build: the sentence builds outward from the centre; each word (2–4 glyph chunk, timed on the
    voice) enters with only a small move (blur 3→0, y 8→0, 0.25 s) at its slot while the words already there glide
    to their new centred x (0.3 s, FLIP) and finished lines glide up as a new one starts; the last word (or `hl`)
    lands in the accent. The insertion caret leads the build. A floor mirrors the block. 9:16: ≤ 7 glyphs a line,
    up to 4 lines of mixed sizes filling y 300–1350, the floor and reflection below; 16:9: 1–2 lines."""
    F = "center_build"
    P = X.portrait
    W, H = X.W, X.H
    pal, mark, on_mark = _colors(X, p)
    p2 = dict(p)
    if p.get("words") is not None:
        ws = p["words"]
        if isinstance(ws, str):
            ws = [x for x in ws.split("|") if x.strip()]
        if not isinstance(ws, list) or not ws:
            _err(F, "`words` 写成列表 [\"不是你\", \"不努力，\", …] 或 \"a|b|c\"")
        p2["text"] = "".join(str(w) for w in ws)
    hl = p.get("hl")
    if hl and not p.get("emphasis"):
        p2["emphasis"] = hl
    elif not p.get("emphasis"):
        p2["emphasis"] = []
    sp = VT.speech(F, X, t, d, p2)
    toks = sp["toks"]
    if not hl and not p.get("emphasis"):
        for tk in toks:
            tk["em"] = False
    if p.get("words") is not None:
        # explicit chunks: map them onto the tokens by glyph position
        chunks = []
        pos = 0
        bounds = []
        for w in ws:
            w = str(w)
            bounds.append((pos, pos + len(_plain(w))))
            pos += len(_plain(w))
        for (a, b), w in zip(bounds, ws):
            ks = [k for k, tk in enumerate(toks) if tk["lo"] < b and tk["hi"] > a] or [0]
            chunks.append({"txt": str(w), "plain": _plain(w), "kind": "cjk", "toks": ks, "s": toks[ks[0]]["s"], "em": any(toks[k]["em"] for k in ks), "br": False})
        for i in range(1, len(chunks)):
            if chunks[i]["s"] <= chunks[i - 1]["s"]:
                chunks[i]["s"] = round(chunks[i - 1]["s"] + 0.08, 3)
    else:
        chunks = _chunks(toks, 3)
    if len(chunks) == 1:
        chunks = _split_one(chunks[0], toks)
    if len(chunks) > 16:
        _err(F, f"这句话切出了 {len(chunks)} 个词块，最多 16 个——拆成两拍")
    if not any(c["em"] for c in chunks):
        chunks[-1]["em"] = True
    if chunks[-1]["txt"][-1:] in "。．.！!" and len(chunks[-1]["txt"]) > 1:
        chunks[-1]["txt"] = chunks[-1]["txt"][:-1]              # poster convention: no full stop at the end
    n = len(chunks)
    # ---- line partition (fixed size per line, chosen so the final block fills the box)
    if P:
        Wb, Hb, cx, cy = 860, 1050, 510, 825
        max_g, max_lines, maxpx, minpx = 7.2, 4, 380, 96
    else:
        Wb, Hb, cx, cy = 1680, 720, 960, 470
        max_g, max_lines, maxpx, minpx = 8.2, 3, 300, 120
    HS = 1.5                                                  # the accent word is set larger than its line
    scs = [HS if c["em"] else 1.0 for c in chunks]
    ems = [(sum(_uw(u) for u in units(c["txt"]) if u != " ") + (0.25 if c["kind"] in ("num", "lat") else 0.04)) * scs[i] for i, c in enumerate(chunks)]
    best = None
    for wider in (1.0, 1.25, 1.5):                                # a long sentence: longer lines in a smaller size
        if best is not None:
            break
        for mask in range(1 << (n - 1)):
            cuts = [i + 1 for i in range(n - 1) if mask >> i & 1]
            if len(cuts) + 1 > max_lines or (n > 1 and not cuts):     # never one single line
                continue
            bnd = [0] + cuts + [n]
            ok = True
            pxs = []
            for a, b in zip(bnd[:-1], bnd[1:]):
                g = sum(_glyphs(chunks[i]["txt"]) for i in range(a, b))
                if g > max_g * wider:
                    ok = False
                    break
                if a > 0 and chunks[a]["txt"][:1] in VT.PARTICLE:
                    ok = False
                    break
                em_w = sum(ems[a:b])
                pxs.append(min(maxpx, Wb / em_w))
            if not ok:
                continue
            hero_px = max(pxs[z] * HS for z, (a, b) in enumerate(zip(bnd[:-1], bnd[1:])) if any(chunks[i]["em"] for i in range(a, b)))
            pxs = [min(x, hero_px * 0.86) for x in pxs]           # the accent word stays the largest thing on screen
            Ht = sum(x * 1.14 * max(scs[a:b]) for x, a, b in zip(pxs, bnd[:-1], bnd[1:]))
            if Ht > Hb:
                k = Hb / Ht
                pxs = [x * k for x in pxs]
                Ht = Hb
            score = Ht / Hb
            if min(pxs) < minpx:
                score -= 2 + (minpx - min(pxs)) / 50
            hero_px = max(pxs[z] * HS for z, (a, b) in enumerate(zip(bnd[:-1], bnd[1:])) if any(chunks[i]["em"] for i in range(a, b)))
            if hero_px < 200:
                score -= 0.5
            score += 0.2 * min(hero_px, 330) / 330
            score -= 0.04 * len(pxs)
            if best is None or score > best[0]:
                best = (score, bnd, pxs)
    if best is None:
        _err(F, f"这句话太长，{max_lines} 行放不下（每行最多约 {max_g * 1.5:.0f} 个字）——缩短，拆成两拍，或用 words 自己分块")
    _, bnd, pxs = best
    line_of = []
    for li, (a, b) in enumerate(zip(bnd[:-1], bnd[1:])):
        for i in range(a, b):
            line_of.append(li)
    html = ""
    for i, c in enumerate(chunks):
        cls = "cb-w" + (" em" if c["em"] else "")
        html += f'<div class="{cls} w{i}" style="font-size:{pxs[line_of[i]] * scs[i]:.1f}px">{_rich_units(c["txt"])}</div>'
    hz = 1395 if P else 905
    mir_html = html.replace('class="cb-w', 'class="cb-w mw')
    floor = (f'<div class="cb-floor" data-safe="ignore" aria-hidden="true" style="top:{hz}px"></div><i class="cb-hz" style="top:{hz}px"></i>'
             f'<div class="cb-mir" data-safe="ignore" aria-hidden="true" data-layout-allow-overflow style="opacity:.32">'
             f'{mir_html}<i class="cb-caret"></i></div>')
    body = (f'<div class="f2-body t7-root t7b" style="--mark:{mark}">{_fonts_html(X, p, [c["txt"] for c in chunks])}'
            f'<div class="cb-cam" data-layout-allow-overflow style="position:absolute; inset:0; transform-origin:50% 50%">{floor}'
            f'<div class="cb-lay">{html}<i class="cb-caret"></i></div></div></div>')
    X.css("fx-t7-center", CSS_CENTER)
    p.setdefault("caption", False)      # the picture is the spoken line itself
    s, _ = A.stage(X, cid, t, d, p, body)
    S = [c["s"] for c in chunks]
    for c in chunks:
        _mark(X, c["s"], c["plain"])
    lmax = [max(scs[i] for i in range(a, b)) for a, b in zip(bnd[:-1], bnd[1:])]
    dys = [round((lmax[line_of[i]] - scs[i]) * pxs[line_of[i]] * 0.86, 1) for i in range(n)]
    data = {"s": s, "t": t, "d": d, "S": S, "ln": line_of, "px": [round(x, 1) for x in pxs], "lh": [round(pxs[z] * lmax[z] * 1.14, 1) for z in range(len(pxs))],
            "dy": dys, "cx": cx, "cy": cy, "hz": hz, "H": H,
            "em": [1 if c["em"] else 0 for c in chunks], "kind": [c["kind"] for c in chunks],
            "cl": [round(0.5 * pxs[line_of[i]] * scs[i], 1) if chunks[i]["txt"][-1:] in "，。、；：" else 0 for i in range(n)]}
    js = r"""
const R = document.querySelector(D.s + " .t7b"); if (!R) return;
const cam = R.querySelector(".cb-cam"), Wd = [...R.querySelectorAll(".cb-lay .cb-w")], M = [...R.querySelectorAll(".cb-mir .cb-w")];
const car = R.querySelector(".cb-lay .cb-caret"), mcar = R.querySelector(".cb-mir .cb-caret"), mir = R.querySelector(".cb-mir");
const n = Wd.length, nl = D.px.length;
const gap = (i) => (i > 0 && (D.kind[i] !== "cjk" || D.kind[i - 1] !== "cjk")) ? 0.25 : 0.03;
/* the layout after m chunks have arrived: [x, y] per chunk, lines centred, the block centred on cy */
const lay = (m) => {
  const ws = Wd.map(el => el.offsetWidth);
  const last = D.ln[Math.max(0, m - 1)];
  let tot = 0; for (let l = 0; l <= last; l++) tot += D.lh[l];
  let y = D.cy - tot / 2; const out = [];
  for (let l = 0; l <= last; l++) {
    const ids = []; for (let i = 0; i < m; i++) if (D.ln[i] === l) ids.push(i);
    let w = 0; ids.forEach((i, k) => { w += ws[i] + (k ? gap(i) * D.px[l] : 0); });
    if (ids.length) w -= D.cl[ids[ids.length - 1]];      /* a closing ， is half empty: centre on the ink */
    let x = D.cx - w / 2;
    ids.forEach((i, k) => { if (k) x += gap(i) * D.px[l]; out[i] = [x, y + D.dy[i]]; x += ws[i]; });
    y += D.lh[l];
  }
  return [out, ws];
};
/* block height after m chunks */
const hgt = (m) => { let h = 0; for (let l = 0; l <= D.ln[Math.max(0, m - 1)]; l++) h += D.lh[l]; return h; };
let cache = null;
const lays = () => { if (cache) return cache; cache = []; for (let m = 0; m <= n; m++) cache.push(lay(Math.max(1, m))); const c = cache; if (document.fonts && document.fonts.status !== "loaded") cache = null; return c; };
F5.drive(D.t, D.d, (T) => {
  const u = T - D.t, LY = lays();
  let arrived = 0; for (let i = 0; i < n; i++) if (T >= D.S[i] - 0.08) arrived = i + 1;
  for (let i = 0; i < n; i++) {
    const el = Wd[i], mi = M[i];
    if (T < D.S[i] - 0.08) { el.style.opacity = 0; if (mi) mi.style.opacity = 0; continue; }
    /* FLIP: glide from layout to layout, each move starts 0.05 s before the next chunk arrives and takes 0.3 s */
    let [x, y] = LY[i + 1][0][i];
    for (let m = i + 2; m <= n; m++) {
      const lead = (m >= 2 && D.ln[m - 1] !== D.ln[m - 2]) ? 0.32 : 0.24;   /* the line makes room first (~6 frames ahead of the word) */
      const a = D.S[m - 1] - lead; if (T <= a) break;
      const k = ei((T - a) / 0.3), q = LY[m][0][i];
      x = lerp(x, q[0], k); y = lerp(y, q[1], k);
    }
    const e = eo((T - D.S[i] + 0.08) / 0.25);
    const ty = (1 - e) * 8, bl = (1 - e) * 3;
    let sc = 1; if (D.em[i]) { const b = T - D.S[i]; if (b > 0) sc = 1 + 0.05 * Math.sin(Math.min(1, b / 0.32) * Math.PI); }
    const tr = `translate(${x.toFixed(1)}px, ${(y + ty).toFixed(1)}px) scale(${sc.toFixed(4)})`;
    el.style.opacity = e.toFixed(3); el.style.filter = bl > 0.05 ? `blur(${bl.toFixed(2)}px)` : "none"; el.style.transform = tr;
    if (mi) { mi.style.opacity = e.toFixed(3); mi.style.transform = tr; }
  }
  /* the floor mirror: it always starts at the horizon with the block's current lower edge and runs to the frame's
     bottom edge (a low block gives a longer, stretched reflection, as on a wet floor); 32 % at the horizon, 20 % at the edge */
  let bh = hgt(1);
  for (let m = 2; m <= n; m++) {
    const lead = D.ln[m - 1] !== D.ln[m - 2] ? 0.32 : 0.24, a = D.S[m - 1] - lead; if (T <= a) break;
    bh = lerp(bh, hgt(m), ei((T - a) / 0.3));
  }
  const bot = D.cy + bh / 2, fl = D.H - D.hz, sy = Math.max(1, (fl + 30) / bh), y0 = bot - fl / sy;
  mir.style.transform = `translateY(${(D.hz + bot * sy).toFixed(2)}px) scaleY(${(-sy).toFixed(4)})`;
  const mk = `linear-gradient(180deg, rgba(0,0,0,.62) ${y0.toFixed(1)}px, #000 ${bot.toFixed(1)}px, transparent ${bot.toFixed(1)}px)`;
  mir.style.webkitMaskImage = mk; mir.style.maskImage = mk;
  /* the caret: at the right end of the newest chunk (at the centre before the first), blinking while it waits */
  let cx = D.cx, cy = D.cy - D.lh[0] * 0.5, ch = D.px[0] * 0.86;
  if (arrived > 0) {
    const i = arrived - 1, l = D.ln[i];
    const el = Wd[i]; const m = el.style.transform.match(/translate\(([-\d.]+)px, ([-\d.]+)px/);
    if (m) { cx = +m[1] + LY[n][1][i] - D.cl[i] + D.px[l] * 0.08; cy = +m[2] - D.dy[i] + D.lh[l] / 1.14 - D.px[l] * 0.92; ch = D.px[l] * 0.86; }
  }
  const lastT = D.S[n - 1];
  const idle = arrived === 0 ? u : T - D.S[arrived - 1];
  const blink = idle > 0.35 ? (Math.floor(idle / 0.42) % 2 === 0 ? 1 : 0.15) : 1;
  car.style.height = ch.toFixed(1) + "px";
  car.style.opacity = (blink * (1 - c01((T - lastT - 0.5) / 0.3))).toFixed(3);
  car.style.transform = `translate(${cx.toFixed(1)}px, ${cy.toFixed(1)}px)`;
  mcar.style.height = car.style.height; mcar.style.opacity = car.style.opacity; mcar.style.transform = car.style.transform;
  cam.style.transform = `scale(${push(u, lastT - D.t, 0.03).toFixed(4)})`;
});
"""
    _drive(X, t, d, js, data)
    for i, c in enumerate(chunks):
        if c["em"]:
            X.sfx(c["s"], "hit", 0.42, at="hit")
        else:
            X.sfx(c["s"], "tick", 0.14, at="hit")


# ================================================================================================ 7. reading_block
CSS_READ = r"""
.t7-root { position:absolute; inset:0; overflow:hidden; }
.t7d .rb-paper { position:absolute; background:var(--card); border-radius:18px; box-shadow:0 24px 60px rgba(0,0,0,.22), 0 2px 0 color-mix(in srgb, var(--fg) 10%, transparent); }
.t7d .rb-rule { position:absolute; height:2px; background:color-mix(in srgb, var(--card-fg) 9%, transparent); }
.t7d .rb-blk { position:absolute; left:0; top:0; border-radius:12px; background:var(--mark); transform-origin:50% 50%; }
.t7d .rb-ln { position:absolute; left:0; top:0; white-space:nowrap; line-height:1; font-family:var(--f-display); font-weight:900; color:var(--card-fg); will-change:transform; }
.t7d .rb-ln .num { font-family:var(--f-num, var(--f-display)); letter-spacing:-.02em; }
.t7d .rb-ln .em { color:var(--mark); }
.t7d .rb-foot { position:absolute; left:0; text-align:center; line-height:1; white-space:nowrap; font-family:var(--f-num, var(--f-display)); font-weight:900; letter-spacing:-.03em; color:var(--mark); opacity:.12; }
.t7d .rb-foot small { font-family:var(--f-display); font-size:.3em; letter-spacing:0; margin:0 .1em; vertical-align:.06em; }
.t7d .rb-title { position:absolute; font-family:var(--f-body); font-weight:800; color:var(--muted); white-space:nowrap; line-height:1.2; }
.t7d .rb-title b { display:inline-block; width:.5em; height:.5em; background:var(--mark); margin-right:.4em; vertical-align:.08em; border-radius:2px; }
"""


def _article_no(title):
    """《劳动法》第三十六条 → "36"; "" when the title names no article / chapter / page."""
    m = re.search(r"第\s*([0-9]+|[〇零一二两三四五六七八九十百]+)\s*[条章节页款回课]", title or "")
    if not m:
        return ""
    g = m.group(1)
    if g.isdigit():
        return g
    dg = {c: i for i, c in enumerate("零一二三四五六七八九")}
    dg.update({"〇": 0, "两": 2})
    if not re.search("[十百]", g):
        return "".join(str(dg[c]) for c in g)
    n = 0
    cur = 0
    for c in g:
        if c in dg:
            cur = dg[c]
        else:
            n += (cur or 1) * (100 if c == "百" else 10)
            cur = 0
    return str(n + cur)


def reading_block(X, cid, t, d, p):
    """逐行高亮块 Reading block: a paragraph of 4–6 lines on a paper sheet; a rounded highlight block (radius 12,
    12 % accent) stretches toward the next line, then glides to it on the voice (0.26 s, inOut, scaleY 0.92→1 on
    arrival); the current line grows to 1.04 while the others dim; numbers set larger in the accent. On the last
    line the block flashes the accent once. 9:16: lines ≤ 9 glyphs centred, the paper runs past the bottom edge and
    the active line stops at y ≈ 1050 with the read lines kept above it, and the page ends with the article number set
    large at its foot (`foot`, taken from 第…条 in the title); 16:9: paragraph left, block full line width."""
    F = "reading_block"
    P = X.portrait
    W, H = X.W, X.H
    pal, mark, on_mark = _colors(X, p)
    lines_in = p.get("lines")
    p2 = dict(p)
    if lines_in is not None:
        if isinstance(lines_in, str):
            lines_in = [x for x in lines_in.split("|") if x.strip()]
        if not isinstance(lines_in, list) or not lines_in:
            _err(F, "`lines` 写成列表 [\"第一行\", \"第二行\", …]")
        if len(lines_in) > 12:
            _err(F, f"`lines` 最多 12 行，现在是 {len(lines_in)} 行")
        p2["text"] = "|".join(str(x).strip() for x in lines_in)
    hl = p.get("hl")
    p2["emphasis"] = hl if hl else []
    sp = VT.speech(F, X, t, d, p2)
    toks = sp["toks"]
    for tk in toks:
        tk["em"] = bool(hl) and tk["em"]
        if tk["kind"] == "num":
            tk["em"] = True
    blk_col = _on_card(_token_color(X, p, p.get("color"), pal) or mark, pal)
    base = 100 if P else 84
    emk = 2.1
    Wb = 860 if P else 1600
    scale = {}
    for k, tk in enumerate(toks):
        sc_ = emk if tk["em"] and tk["kind"] == "num" else 1.0
        scale[k] = max(1.0, min(sc_, Wb * 0.98 / max(1.0, VT.em_w(tk["txt"], tk["kind"]) * base)))
    # groups at explicit breaks, each wrapped to the width
    groups = [[]]
    for k, tk in enumerate(toks):
        if tk["br"] and groups[-1]:
            groups.append([])
        groups[-1].append(k)
    lines = []
    for grp in groups:
        res = VT.inline_lines(toks, Wb, base, idx=grp, scale=scale)
        if res is None:
            _err(F, "有一个词比一行还宽——缩短或换行")
        for ln in res[0]:
            lines.append(ln)
    if len(lines) > 14:
        _err(F, f"段落排出来有 {len(lines)} 行，最多 14 行——拆成两拍")
    # line geometry
    pad = 18 if P else 14
    y = 0.0
    L = []
    for ln in lines:
        mx = max(base * scale[k] for k in ln)
        h = mx * 1.0
        L.append({"ks": ln, "y": y, "h": h, "mx": mx})
        y += h + (base * 0.42)
    total = y
    if P:
        x0 = 80
        top0 = 430
        paper = (24, top0 - 60, 1032, top0 + total + 2200)
    else:
        x0 = 170
        top0 = 250
        paper = (110, top0 - 70, 1810, top0 + total + 900)
    html = ""
    for i, ln in enumerate(L):
        inner = ""
        prev = None
        for k in ln["ks"]:
            tk = toks[k]
            if prev is not None and VT._gap_em(toks[prev], tk) > 0:
                inner += f'<span style="display:inline-block; width:{VT._gap_em(toks[prev], tk) * base:.0f}px"></span>'
            fs = base * scale[k]
            cls = ("num " if tk["kind"] == "num" else "") + ("em" if tk["em"] else "")
            inner += f'<span class="{cls.strip()}" style="font-size:{fs:.0f}px">{_rich_units(tk["txt"]) if tk["kind"] != "num" else esc(tk["txt"])}</span>'
            prev = k
        html += (f'<div class="rb-ln l{i}" style="font-size:{base}px; height:{ln["mx"]:.0f}px; display:flex; align-items:flex-end; '
                 f'{"justify-content:center; width:" + str(Wb) + "px" if P else ""}">{inner}</div>')
    rules = ""
    rr = 0.0
    while rr < total + (1600 if P else 600):
        rules += f'<i class="rb-rule" style="left:{paper[0] + 40 - (paper[0]):.0f}px; top:{rr - 8:.0f}px; width:{paper[2] - paper[0] - 80:.0f}px"></i>'
        rr += base * 1.42
    title = _text(F, p, "title", required=False, alt=("source", "label"))
    tit = ""
    if title:
        tpx = 46 if P else 36
        lw = 900 if P else 1600
        tpx = max(44 if P else 34, min(tpx, lw / max(1.0, FT.width(title) + 0.9)))
        tit = f'<div class="rb-title" style="left:{60 if P else 120}px; top:{280 if P else 108}px; font-size:{tpx:.0f}px"><b></b>{esc(title)}</div>'
    times = [toks[ln["ks"][0]]["s"] for ln in L]
    for i in range(1, len(times)):
        if times[i] <= times[i - 1] + 0.3:
            times[i] = round(times[i - 1] + 0.3, 3)
    for i, ln in enumerate(L):
        _mark(X, times[i], toks[ln["ks"][0]]["plain"])
    mask = ("-webkit-mask-image:linear-gradient(180deg, transparent 0, transparent 160px, #000 235px); "
            "mask-image:linear-gradient(180deg, transparent 0, transparent 160px, #000 235px);")
    if P:
        mask = ("-webkit-mask-image:linear-gradient(180deg, transparent 0, transparent 330px, #000 400px); "
                "mask-image:linear-gradient(180deg, transparent 0, transparent 330px, #000 400px);")
    paper_w = paper[2] - paper[0]
    # 9:16: the foot of the page — the article number, large, where the reading ends
    foot = ""
    ft = p.get("foot")
    if ft is not None and ft is not False and not isinstance(ft, (str, int)):
        _err(F, "`foot` 写页脚的大字（如 \"36\"），或 false 不要")
    auto_no = ft in (None, True)
    ft = "" if ft is False else (_article_no(title) if auto_no else str(ft).strip())
    # a bare number under a text about hours or money would read as one more figure: keep 第 … 条 around it
    unit = ""
    if auto_no and ft:
        found = re.search(r"第\s*[0-9〇零一二两三四五六七八九十百]+\s*([条章节页款回课])", title or "")
        unit = found.group(1) if found else ""
    if P and ft:
        side = 0.36 if unit else 0
        fpx = min(640, 940 / max(0.6, FT.width(ft) + 2 * side))
        if fpx < 200:
            _err(F, f"`foot`「{ft}」太长，页脚大字最多 4 个字")
        last = L[-1]
        end = max(0.0, top0 + last["y"] + last["h"] / 2 - 1050)
        fy = max(top0 + total + 30, 1230 + end)
        inner = esc(ft)
        if unit:
            inner = f'<small>第</small>{esc(ft)}<small>{unit}</small>'
        foot = (f'<div class="rb-foot" data-safe="ignore" aria-hidden="true" data-layout-allow-overflow style="top:{fy:.0f}px; width:{W}px; font-size:{fpx:.0f}px">{inner}</div>')
        X.used_text.update(ft + "第" + unit)
    body = (f'<div class="f2-body t7-root t7d" style="--mark:{blk_col}">{_fonts_html(X, p, [tk["txt"] for tk in toks])}'
            f'<div class="rb-cam" data-layout-allow-overflow style="position:absolute; inset:0; transform-origin:50% 45%; {mask}">'
            f'<div class="rb-scroll" data-layout-allow-overflow style="position:absolute; left:0; top:0; width:{W}px; height:{H}px">'
            f'<div class="rb-paper" data-safe="ignore" style="left:{paper[0]}px; top:{paper[1]:.0f}px; width:{paper_w}px; height:{paper[3] - paper[1]:.0f}px">'
            f'<div style="position:absolute; left:0; top:{top0 - paper[1]:.0f}px; width:100%">{rules}</div></div>'
            f'{foot}<i class="rb-blk"></i><div class="rb-lines" style="position:absolute; left:{x0}px; top:{top0:.0f}px">{html}</div></div></div>{tit}</div>')
    X.css("fx-t7-read", CSS_READ)
    p.setdefault("caption", False)      # the picture is the spoken line itself
    s, _ = A.stage(X, cid, t, d, p, body)
    on_dark = _lum(pal.get("card", "#fff")) < 0.3
    data = {"s": s, "t": t, "d": d, "P": 1 if P else 0, "y": [round(ln["y"], 1) for ln in L], "h": [round(ln["h"], 1) for ln in L], "top": round(top0, 1),
            "x0": x0, "Wb": Wb, "pad": pad, "T": times, "act": 1050 if P else 560, "maxy": 1300 if P else 925,
            "fg": pal.get("card-fg", pal.get("fg", "#111")), "dim": _mix(pal.get("card-fg", "#111"), pal.get("card", "#fff"), 0.58),
            "a0": 0.13 if not on_dark else 0.2}
    js = r"""
const R = document.querySelector(D.s + " .t7d"); if (!R) return;
const cam = R.querySelector(".rb-cam"), sc = R.querySelector(".rb-scroll"), blk = R.querySelector(".rb-blk"), ftEl = R.querySelector(".rb-foot");
const LN = [...R.querySelectorAll(".rb-ln")];
const n = LN.length, FG = rgb(D.fg), DM = rgb(D.dim), MV = 0.26;
const box = (i) => [D.top + D.y[i] - D.pad, D.top + D.y[i] + D.h[i] + D.pad];
/* which line is targeted at T: the last whose move window has started */
const tgt = (T) => { let k = 0; for (let i = 1; i < n; i++) if (T >= D.T[i] - MV) k = i; return k; };
const lineCentre = (i) => D.top + D.y[i] + D.h[i] / 2;
const scrollFor = (i) => { if (!D.P) { const need = lineCentre(i) - D.act; const room = D.top + D.y[n - 1] + D.h[n - 1] - D.maxy; return -cl(need, 0, Math.max(0, room)); } return -Math.max(0, lineCentre(i) - D.act); };
F5.drive(D.t, D.d, (T) => {
  const u = T - D.t;
  const k = tgt(T);
  let top, bot, scr;
  const [t1, b1] = box(k);
  if (k > 0 && T < D.T[k]) {
    const w = (T - (D.T[k] - MV)) / MV, [t0, b0] = box(k - 1);
    bot = lerp(b0, b1, ei(w / 0.65));                     /* the leading edge stretches toward the next line first */
    top = lerp(t0, t1, ei((w - 0.35) / 0.65));
    scr = lerp(scrollFor(k - 1), scrollFor(k), ei(w));
  } else { top = t1; bot = b1; scr = scrollFor(k); }
  let sy = 1; const ar = T - D.T[k]; if (ar >= 0 && ar < 0.14) sy = 0.92 + 0.08 * eo(ar / 0.14);
  const bx = D.P ? 40 : D.x0 - 34, bw = D.P ? 1000 : D.Wb + 68;
  blk.style.left = bx + "px"; blk.style.width = bw + "px";
  blk.style.top = top.toFixed(1) + "px"; blk.style.height = (bot - top).toFixed(1) + "px";
  blk.style.transform = `scaleY(${sy.toFixed(4)})`;
  /* the last line: one flash of the accent */
  const fl = T - D.T[n - 1];
  let a = D.a0; if (fl >= 0 && fl < 0.45) a = D.a0 + (0.62 - D.a0) * (fl < 0.08 ? fl / 0.08 : 1 - eo((fl - 0.08) / 0.37));
  blk.style.opacity = a.toFixed(3);
  sc.style.transform = `translateY(${scr.toFixed(1)}px)`;
  if (ftEl) ftEl.style.opacity = (0.12 + 0.78 * eo(fl / 0.35)).toFixed(3);      /* the last line lights the number at the foot */
  for (let i = 0; i < n; i++) {
    const on = i === k && T >= D.T[k] - 0.1;
    const b = on ? eo((T - D.T[k] + 0.1) / 0.22) : 0;
    const el = LN[i];
    el.style.color = mixc(DM, FG, b);
    /* 9:16: a line still under the bottom safe area waits unseen and fades in as the page brings it up */
    const low = D.P ? c01((1505 - (D.top + D.y[i] + D.h[i] + scr)) / 70) : 1;
    el.style.opacity = ((0.5 + 0.5 * b) * low).toFixed(3);
    const s = 1 + 0.04 * b;
    el.style.transformOrigin = D.P ? "50% 100%" : "0 100%";
    el.style.transform = `translate(0px, ${(D.y[i]).toFixed(1)}px) scale(${s.toFixed(4)})`;
    /* lines scrolled up under the top fade are gone from view: not reading text any more */
    const gone = D.top + D.y[i] + scr < (D.P ? 335 : 240);
    if (gone && el.dataset.safe !== "ignore") el.dataset.safe = "ignore"; else if (!gone && el.dataset.safe) delete el.dataset.safe;
  }
  cam.style.transform = `scale(${push(u, D.T[n - 1] - D.t, 0.025).toFixed(4)})`;
});
"""
    _drive(X, t, d, js, data)
    for i, tt in enumerate(times):
        X.sfx(tt, "hit" if i == len(times) - 1 else "tick", 0.36 if i == len(times) - 1 else 0.12, at="hit")


FX = {"text_ring_3d": text_ring_3d, "stretch_word": stretch_word, "cross_tape": cross_tape, "path_text": path_text,
      "phrase_fill": phrase_fill, "center_build": center_build, "reading_block": reading_block}
