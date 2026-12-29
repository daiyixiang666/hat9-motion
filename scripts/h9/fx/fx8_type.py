"""fx8 type · words and numbers as real objects in a real studio (engine: h9/stage3d.py, guide: references/stage3d.md).

glass_type     thick solid glass letters slide in along the floor and dock against each other; light bars (or the user's
               picture / video) travel behind them and are bent, flipped and split into colour inside the glass
foil_balloon   a number starts as flat, limp foil on the floor, is blown up figure by figure, pulls itself upright, gets
               taut with a pop and rises on its curled ribbons

Both follow the style (page colour, accent, display face), land on `cue`, and are a pure function of the time in the beat.
This file is also the model for further stage3d effects: Python reads and checks the parameters and places page text and
sound; the scene itself is one JS string that only uses the kit `S`.
"""
import importlib.util
import pathlib
import re
import sys

if "h9fx__fx2" not in sys.modules:
    _s = importlib.util.spec_from_file_location("h9fx__fx2", pathlib.Path(__file__).with_name("_fx2.py"))
    sys.modules["h9fx__fx2"] = importlib.util.module_from_spec(_s)
    _s.loader.exec_module(sys.modules["h9fx__fx2"])
A = sys.modules["h9fx__fx2"]
K = A.K
from h9 import fit as FT
from h9 import stage3d

CSS = r"""
.s8-lab { position:absolute; font-family:var(--f-display); font-weight:900; line-height:1.18; color:var(--fg); white-space:nowrap; }
.s8-lab .sl { display:block; }
.s8-shade { position:absolute; background:var(--bg); filter:blur(46px); border-radius:60px; }
.s8-veil { position:absolute; left:0; right:0; top:0; background:linear-gradient(to bottom, var(--bg) 0%, color-mix(in srgb, var(--bg) 88%, transparent) 45%, color-mix(in srgb, var(--bg) 52%, transparent) 72%, transparent 100%); }
"""


# ------------------------------------------------------------------------------------------------ shared small parts
def _err(fx, msg):
    raise SystemExit(f"{fx}：{msg}")


def _word(fx, p, key="text", cjk=4, other=6):
    """the characters to build: 1–`cjk` Chinese characters or up to `other` digits / letters."""
    raw = p.get(key)
    if raw is None or not str(raw).strip():
        _err(fx, f"缺少 `{key}`：1–{cjk} 个汉字，或最多 {other} 个数字 / 字母")
    s = re.sub(r"\s+", "", str(raw))
    wide = sum(1 for c in s if ord(c) >= 0x2e80)
    if wide + (len(s) - wide) * cjk / other > cjk + 1e-6:
        _err(fx, f"`{key}`「{s}」太长：最多 {cjk} 个汉字或 {other} 个数字 / 字母，把其余的话放进 `label`")
    return s


def _hit(X, p, t, d, say, share, lo, hi_back=1.0):
    """the landing, in seconds inside the beat: `cue` ("@词" or seconds), else when the narration says it, else share of the beat."""
    dflt = t + max(lo, min(d * share, 2.6))
    v = p.get("cue") if p.get("cue") is not None else p.get("at")
    if v is None and say:
        try:
            s = X.spoken_at(str(say), t, t + d)
        except Exception:  # noqa: BLE001
            s = None
        if s is not None:
            dflt = s
    land = K.U.when(X, v, t, dflt) - t
    return max(lo, min(land, max(lo, d - hi_back)))


def _label(X, cid, t, p, at, max_lines=2, shade=0.0):
    """the page text above the object: one or two lines, big enough to read on a phone → (html, its bottom edge and its right edge in px, or 0)."""
    text = str(p.get("label") or "").strip()
    if not text:
        return "", 0, 0
    X.css("fx-s8", CSS)
    f = A.frame(X, p)
    big, small = (92, 52) if X.portrait else (64, 38)
    w = min(f["w"], X.W - 128 if X.portrait else X.W * 0.62)
    ft = FT.fit_text(text, w, big * 2.6, big, small, lh=1.18, max_lines=max_lines)
    top = max(f["y0"], 204) + (58 if p.get("line") else 0) if X.portrait else f["y0"] + (22 if p.get("line") else 0)      # below the page header
    lines = "".join(f'<span class="sl">{K.hl_html(X, ln)}</span>' for ln in ft.lines)
    X.tw(f'tl.fromTo("#{cid} .s8-lab .sl", {{clipPath:"inset(0 100% 0 0)", x:-22}}, {{clipPath:"inset(0 -3% 0 0)", x:0, duration:0.55, ease:"power3.out", stagger:0.1, immediateRender:true}}, {t + at:.3f});')
    under, wide = "", max(FT.width(FT.plain(ln)) * ft.px for ln in ft.lines)
    if shade:      # bright things may pass behind the words: the page colour, soft enough to have no edge
        head = (92 if X.portrait else 66) if p.get("line") else 0      # the small page header above the label stands on it too
        under = f'<div class="s8-shade" style="left:{f["x0"] - 44:.0f}px; top:{top - 26 - head:.0f}px; width:{max(wide, 300 if head else 0) + 88:.0f}px; height:{ft.px * 1.18 * len(ft.lines) + 52 + head:.0f}px"></div>'
        X.tw(f'tl.fromTo("#{cid} .s8-shade", {{opacity:0}}, {{opacity:{shade}, duration:0.6, ease:"power1.out", immediateRender:true}}, {t + max(0.0, at - 0.15):.3f});')
    return under + f'<div class="s8-lab" style="left:{f["x0"]:.0f}px; top:{top:.0f}px; font-size:{ft.px:.0f}px">{lines}</div>', top + ft.px * 1.18 * len(ft.lines), f["x0"] + wide


def _page(p):
    """what the page around the picture gets: the label is already on the picture, so not a second time as the footnote."""
    return {k: v for k, v in p.items() if k != "label"}


def _media(p):
    """(images, video) for stage3d.scene from one `media` parameter."""
    m = p.get("media")
    if not m:
        return None, None
    src = m.get("src") if isinstance(m, dict) else m
    if re.search(r"\.(mp4|mov|webm|m4v|mkv)$", str(src), re.I):
        return None, m
    return {"media": src}, None


# ================================================================================================ glass_type
GLASS_JS = r"""
const P = S.portrait, hit = S.cue("hit", 1.6), T = S.tokens, dark = S.dark, chs = [...cfg.text], n = chs.length, cjk = cfg.cjk;
// lamp behind the glass: its light patch falls towards the viewer. On a light page black flags beside and behind give the glass its dark edges
S.rig("auto", { key: { az: 158, el: P ? 17 : 36, i: dark ? 3.6 : 3.1, size: 4 }, dome: dark ? {} : { i: 0.8 }, addBoxes: dark ? [] : [{ az: 82, el: 0, w: 62, h: 140, flag: 0.96, soft: 0.08 }, { az: -84, el: 0, w: 62, h: 140, flag: 0.96, soft: 0.08 }] });
S.ground("mirror", dark ? { refl: P ? 0.56 : 0.44, rough: P ? 0.036 : 0.075 } : { refl: 0.6, rough: P ? 0.036 : 0.07, shade: [0.66, 0.6] });

// ---- the word as a block, always read left to right and top to bottom. Wide frame: one row.
// Tall frame: one giant character, one row of two or three (figures: up to six), or two rows of two
const strokes = chs.map((c) => { const d = S.glyphPoints(c, 600, { size: 1 }).dist, a = [...d].sort((x, y) => x - y); return a[Math.floor(a.length * 0.9)]; }), D = S.clamp(Math.min(...strokes) * 5.2, 0.26, 0.5);
const G = S.add(new THREE.Group()), tint = cfg.tint ? S.hue(cfg.tint) : S.hue(T.accent, { l: dark ? 0.9 : 0.72, c: dark ? 0.05 : 0.15 });
const glass = S.mat.glass({ color: tint, thickness: 0.8, density: dark ? 0.9 : 1.05, disp: 0.042, ior: 1.5, shadow: dark ? 0.4 : 0.78 }), list = [];
const put = (c, size, stretch = 1) => { const g = S.text(c, { size, stretch, depth: D * Math.min(1.25, Math.sqrt(size)), bevel: Math.min(0.08, D * 0.17), segs: 10, parent: G }); g.setMaterial(glass); const m = g.chars[0]; m.userData.gw = g.width; m.userData.gh = g.height; list.push(m); return m; };
const foot = (m) => { const b = m.userData.sdf.field.box; return (b[1] * m.userData.gh) / (b[3] - b[1]); }, row = (ms, y, gap, x0 = 0) => { const low = Math.min(...ms.map(foot)); for (const m of ms) { const e = foot(m) - low; m.userData.up = e > 0.14 ? e : 0; } const w = ms.reduce((q, m) => q + m.userData.gw, 0) + gap * (ms.length - 1); let x = x0 - w / 2; for (const m of ms) { m.userData.at = [x + m.userData.gw / 2, y + m.userData.up, 0]; x += m.userData.gw + gap; } return w; };
// how low a character can sink onto the ones below it before they touch, and the sideways step at which it sits lowest
const N2 = 140, edge = (m) => { const F = m.userData.sdf.field, b = F.box, z = m.userData.gw / (b[2] - b[0]), lo = [], hi = []; for (let k = 0; k < N2; k++) { const x = S.lerp(b[0], b[2], (k + 0.5) / N2); let y0 = 9, y1 = -9; for (let j = 0; j < F.ny; j += 2) { const y = F.y0 + j * F.h; if (F.at(x, y) < 0.004) { y0 = Math.min(y0, y); y1 = Math.max(y1, y); } } lo.push((y0 - b[1]) * z); hi.push((y1 - b[1]) * z); } return { lo, hi, w: m.userData.gw }; };
const rest = (up, x, below) => { const a = up._e || (up._e = edge(up)); let h = 0; for (const q of below) { const b = q._e || (q._e = edge(q)), bx = q.userData.at[0], by = q.userData.at[1]; for (let k = 0; k < N2; k++) { if (a.lo[k] > 8) continue; const wx = x + ((k + 0.5) / N2 - 0.5) * a.w, j = Math.floor(((wx - bx) / b.w + 0.5) * N2); if (j >= 0 && j < N2 && b.hi[j] > -8) h = Math.max(h, by + b.hi[j] - a.lo[k]); } } return h + 0.004; };
const two = P && cjk && n === 4, tall = !P ? 1 : cjk ? [1, 1, 1.1, 1.36, 1][n] : [1, 1, 1.12, 1.45, 1.75, 1.9, 2.0][n] || 1.4; let held = 0; chs.forEach((c) => put(c, 1, tall));
if (two) {      // the upper row is read first: it waits above its place, just high enough for the lower row to slide in under it. `air` keeps the two rows apart
  const lo = [list[2], list[3]], up = [list[0], list[1]]; row(lo, 0, 0.05); row(up, 0, 0.05); const air = 0.06 * list[0].userData.gh, y = Math.max(...up.map((m) => rest(m, m.userData.at[0], lo) - m.userData.up)) + air; let top = y; for (const m of up) for (let q = -2.4; q <= 1.2; q += 0.05) top = Math.max(top, rest(m, m.userData.at[0] + q, lo) - m.userData.up); for (const m of up) m.userData.at[1] = y + m.userData.up; held = Math.max(top - y, 0) + 0.08;
} else row(list, 0, 0.05);
const box = new THREE.Box3(); for (const m of list) { const [x, y] = m.userData.at, w = m.userData.gw / 2; box.expandByPoint(new THREE.Vector3(x - w, y, -D / 2)); box.expandByPoint(new THREE.Vector3(x + w, y + m.userData.gh, D / 2)); }
const word = box.clone();

// ---- the unit: a solid block of type; beside the last figure in a wide frame, on the floor in front in a tall one
let unit = null;
if (cfg.unit) { const w0 = word.max.x - word.min.x; unit = S.text(cfg.unit, { size: P ? S.clamp(w0 * 0.215, 0.4, 0.75) : 0.46, depth: 0.2, bevel: 0.034 }); unit.setMaterial(S.mat.plastic_gloss({ color: "accent" }));
  unit.userData.at = P ? [0, 0, w0 * 0.72] : [word.max.x + 0.12 + unit.width / 2, 0, D / 2 - 0.1]; if (!P) { const [x, , z] = unit.userData.at; box.expandByPoint(new THREE.Vector3(x + unit.width / 2, 0, z)); box.expandByPoint(new THREE.Vector3(x - unit.width / 2, 0, z)); } }

// ---- the picture: the block fills the frame, the lens a little above the floor so that the light patch lies open
const el = P ? (unit ? 13 : two ? 7 : 6.5) : 7, cx = (word.max.x + word.min.x) / 2;
if (P) {      // the row stands a little above the middle, the wet floor runs from its feet to the lower edge; never into the label or the captions
  const y0 = Math.max(330, cfg.top + 56), y1 = 1322, fill = n === 1 ? 0.745 : 0.875, w = box.max.x - box.min.x, h = (box.max.y - box.min.y + (unit ? 0.62 : 0)) * fill * 1080 / w, H = Math.min(h, y1 - y0);
  S.frame(box, { fill, fillH: (y1 - y0) / 1920 * 0.97, y: S.clamp(n === 1 ? 800 : two ? 850 : 820, y0 + H / 2, Math.max(y0 + H / 2, y1 - H / 2)), el, az: 0, fov: 38 });
  if (unit) { const D = S._cam.dist, z = unit.userData.at[2]; unit.userData.at[0] = cx + (word.max.x - cx) * 0.97 * (D - z) / D - unit.width / 2; }      // nearer to the lens, so it is set further in: its right edge stays under the word's
} else S.frame(box, { fill: 0.7, fillH: 0.62, y: 565, el, az: 0, fov: 27 });
const zb = -2.3 * Math.max(1, (box.max.y - box.min.y) / 1.4), dist = S._cam.dist, vh = 2 * (dist - zb) * Math.tan((S._cam.fov / 2) * S.DEG), vw = vh * S.W / S.H;      // what the lens sees at the depth of the back wall

// ---- what travels behind (nothing in a transparent export: the footage it is laid over shows through the glass)
let back = null, wash = null; const bars = [];
if (S.transparent) { /* the letters, their shadow and light patch only */ }
else if (cfg.media) { const w = vw * 1.5, h = Math.max(vh * 0.92, w / 3); back = S.picture(cfg.media === "video" ? S.video() : "media", w, h, { bend: 0.35, shadow: false }); back.position.set(cx, h / 2 - vh * 0.02, zb - 0.6); }
else {
  // wide washes of colour on the back wall, melting into the page colour, and a few crisp tubes in front of them
  const pal = S.palette(5), ink = [pal[0], pal[2], pal[1], pal[0], pal[1]], css = (c, a) => { const h = c.getHexString(); return `rgba(${parseInt(h.slice(0, 2), 16)},${parseInt(h.slice(2, 4), 16)},${parseInt(h.slice(4), 16)},${a})`; };
  const cv = document.createElement("canvas"), g = cv.getContext("2d"), CW = (cv.width = 1024), CH = (cv.height = 512), bg = T.bg, N = P ? 5 : 7, r = S.random(6); g.fillStyle = css(bg, 1); g.fillRect(0, 0, CW, CH);
  for (let i = 0; i < N; i++) { const x = ((i + 0.5 + (r() - 0.5) * 0.3) / N) * CW, w = (CW / N) * (dark ? 0.42 + 0.2 * r() : 0.46 + 0.2 * r()), l = g.createLinearGradient(x - w, 0, x + w, 0), c = ink[i % 5]; for (let k = 0; k <= 16; k++) { const u = k / 16, a = Math.exp(-(((u - 0.5) * 4.4) ** 2)); l.addColorStop(u, css(c, (dark ? 0.9 : 0.95) * a)); } g.fillStyle = l; g.fillRect(x - w, 0, w * 2, CH); }
  { const l = g.createLinearGradient(0, 0, 0, CH); l.addColorStop(0, css(bg, 1)); l.addColorStop(0.42, css(bg, 0.12)); l.addColorStop(1, css(bg, 0)); g.fillStyle = l; g.fillRect(0, 0, CW, CH); for (const [a, b] of [[0, 0.06], [1, 0.94]]) { const q = g.createLinearGradient(a * CW, 0, b * CW, 0); q.addColorStop(0, css(bg, 1)); q.addColorStop(1, css(bg, 0)); g.fillStyle = q; g.fillRect(0, 0, CW, CH); } }
  const tx = S.own(new THREE.CanvasTexture(cv)); tx.colorSpace = THREE.SRGBColorSpace; wash = S.mesh(new THREE.PlaneGeometry(vw * 1.9, vh * 1.05), S.mat.screen(tx, { gain: 1 }), { shadow: false }); wash.position.set(cx, vh * 0.525, zb - 1.2); wash.userData.noShadow = true;
  const M = P ? 3 : 5; for (let i = 0; i < M; i++) { const c = i % 2 ? pal[1] : pal[0], rr = vw * (P ? 0.013 : 0.007) * (1 + 0.6 * (i % 2)), hh = vh * (P ? 0.74 + 0.3 * ((i * 0.618) % 1) : 0.5 + 0.34 * ((i * 0.618) % 1)), m = S.mesh(new THREE.CapsuleGeometry(rr, hh, 12, 32), dark ? S.mat.neon({ color: c, power: 3.2 }) : S.mat.screen(S.hue(c, { l: 0.72 })), {}); m.userData = { noShadow: true, x: cx + ((i + 0.5) / M - 0.5) * vw * 1.25, v: (i % 2 ? -1 : 1) * vw * (0.075 + 0.02 * i), y: hh / 2 + rr + 0.01, z: zb + 0.25 - i * 0.13 }; bars.push(m); }
}
S.lens.blur = P ? 13 : 11; S.focus([cx, word.max.y * 0.5, D / 2]);

// ---- entrance: along the floor, slowed by friction, a small rock when they stop. The first one is on the stage from the first frame, the others come in from the right
const gap = Math.min(0.6, (hit - 0.62) / Math.max(1, n - 1)), L = (word.max.x - word.min.x) / 2 + vw * (P ? 0.3 : 0.42); list.forEach((c, k) => { c.userData.T = two ? [0.34, 0.5, 1, 1][k] * hit - (k > 1 ? 0.12 : 0) : hit - (n - 1 - k) * gap; }); const first = list[0];
const slide = (a, dur, t, lean) => { const k = S.clamp((t - (a - dur)) / dur, 0, 1), tau = Math.max(0, t - a); return [(1 - k) * (1 - k), t < a ? lean * S.smooth(0.15, 0.7, k) : lean * Math.exp(-6.5 * tau) * Math.cos(17 * tau)]; };
S.caustics(G, { color: S.hue(T.accent, { l: dark ? 0.84 : 0.76, c: dark ? 0.14 : 0.2 }), power: (dark ? 1.6 : 3.4) * (!P ? 1 : dark ? 1.7 : two ? 0.72 : 1.05), n: 300, ...(P ? { size: 7.5 } : {}), gain: (t) => 0.8 + (t < hit - 0.02 ? 0 : 3.0 * Math.exp(-(t - hit) * 2.2)) * S.smooth(hit - 0.02, hit + 0.05, t) });
S.cam.orbit(24, { from: -13, to: 11, ease: "sineInOut" }); S.cam.dolly(1, { from: 1.05, to: 0.965, ease: "sineOut" }); S.cam.shake(3, { t0: hit, decay: 7, freq: 6 });
if (P && unit) {      // the unit's feet stay above the captions: first the whole picture goes up (never into the label), then the unit steps closer to the figures
  const at = unit.userData.at, W0 = word.max.x - word.min.x, end = [hit + 1, S.d], py = (x, y, z, t) => { S._camera(t); return (S.project([x, y, z]).y / S.H) * 1920; };
  const feet = () => Math.max(...end.flatMap((t) => [-0.5, 0.5].map((k) => py(at[0] + k * unit.width, 0, at[2] + 0.1, t)))), head = Math.min(...end.flatMap((t) => [word.min.x, word.max.x].map((x) => py(x, word.max.y, 0.2, t))));
  S.shift[1] += S.clamp(feet() - 1312, 0, Math.max(0, head - Math.max(262, cfg.top + 44))) / 960;
  while (feet() > 1312 && at[2] > W0 * 0.42) at[2] -= W0 * 0.02;
}
return { update(u, t) {
  const fall = two ? S.clamp((t - (hit - 0.2)) / 0.2, 0, 1) ** 2 : 1, set = Math.max(0, t - hit);
  list.forEach((c, i) => {
    const m = c.userData, [x, y, z0] = m.at, a = m.T;
    if (two && i > 1) { const [q] = slide(a, 1.0, t, 0), yaw = -0.55 * q; c.position.set(x * Math.cos(yaw) + q * L * 1.35, y, z0 - x * Math.sin(yaw) + q * 0.3); c.rotation.set(0, yaw, 0); return; }      // the lower row moves as one block
    const own = P && c === first, dur = own ? a : c === first ? Math.max(1.2, a + 1.05) : 1.2, [q, z] = slide(a, dur, t, two ? 0 : 0.045); let push = 0; for (const o of list) if (o !== c && o.userData.T > a && !two) { const e = t - o.userData.T; if (e > 0) push += 0.018 * Math.exp(-e * 9) * Math.sin(Math.min(Math.PI, e * 16)); }
    const lift = two ? held * (1 - fall) + (1 - fall) * 0.012 * Math.sin(t * 2.4 + i) + (set > 0 ? 0.014 * Math.exp(-9 * set) * Math.abs(Math.sin(15 * set)) : 0) : 0;
    c.position.set((own ? x + q * (cx - x) * 0.86 : x + q * L * 1.25) - push, y + lift + Math.abs(Math.sin(z)) * m.gw * 0.5, own ? z0 - q * (n === 1 ? 1.15 : 0.55) : z0 + q * 0.35); c.rotation.set(0, -q * (own ? 0.55 : 0.9), z);
  });
  if (unit) { const [q, z] = slide(hit + 0.22, 1.2, t, 0.06), [x, , z0] = unit.userData.at; unit.position.set(x + q * L * 1.5, Math.abs(Math.sin(z)) * unit.width * 0.5, z0); unit.rotation.z = z; }
  bars.forEach((b) => b.position.set(b.userData.x + b.userData.v * (t - hit), b.userData.y, b.userData.z));
  if (wash) wash.position.x = cx + (t - hit) * vw * 0.035; if (back) back.position.x = cx + (0.5 - u) * vw * 0.26;
  const f = t < hit ? 0 : Math.exp(-(t - hit) * 3); S.light.rotate = S.lerp(-16, 18, u) + 8 * f; S.light.gain = 1 + 0.2 * f;
} };
"""


def glass_type(X, cid, t, d, p):
    """text (1–4 汉字 / ≤ 6 数字) · unit · media (图片或视频) · label · tint · cue"""
    fx = "glass_type"
    text = _word(fx, p)
    unit = re.sub(r"\s+", "", str(p.get("unit") or ""))
    if len(unit) > 3:
        _err(fx, f"`unit`「{unit}」太长：最多 3 个字，把其余的话放进 `label`")
    wide = sum(1 for c in text if ord(c) >= 0x2e80)
    hit = _hit(X, p, t, d, text, 0.36, 1.2)
    images, video = _media(p)
    lab, low, _ = _label(X, cid, t, p, 0.25, shade=0.0 if p.get("media") or getattr(X, "alpha", False) else 0.74 if A._is_dark(X.S["tokens"]["bg"]) else 0.3)      # dark words on a light page need little help
    if lab and (images or video):      # a picture can be any brightness: it melts into the page colour behind the words
        lab = f'<div class="s8-veil" style="height:{low + (190 if X.portrait else 110):.0f}px"></div>' + lab
    cfg = {"text": text, "cjk": wide == len(text), "top": low, "unit": unit, "tint": p.get("tint"), "media": "video" if video else ("image" if images else "")}
    stage3d.scene(X, cid, t, d, js=GLASS_JS, cfg=cfg, text=text + unit, images=images, video=video, cues={"hit": hit},
                  inner=lab, p=_page(p))
    n = len(text)
    if X.portrait and wide == n == 4:      # two rows: the second character, then the lower row as one block, then the upper row sets down
        lands = [0.5 * hit, hit - 0.12]
        X.sfx(t + max(0.0, hit - 0.95), "whoosh_soft", 0.5)
    else:
        gap = min(0.6, (hit - 0.62) / max(1, n - 1))
        lands = [hit - (n - 1 - i) * gap for i in range(n - 1)]
        X.sfx(t + max(0.0, hit - (n - 1) * gap - 0.9), "whoosh_soft", 0.5)
    for i, at in enumerate(lands):
        X.sfx(t + at, f"tap_{i % 3 + 1}", 0.45, at="hit")
    X.sfx(t + hit, "bell", 0.6, at="hit")


# ================================================================================================ foil_balloon
FOIL_JS = r"""
const P = S.portrait, hit = S.cue("hit", 2.2), T = S.tokens, dark = S.dark, chs = [...cfg.text].filter((c) => c.trim()), n = chs.length, V = new THREE.Vector3();
// a mirror shows what stands around it: broad boxes for the bright planes, a dark band at the horizon and flags for the drawing in the gold
S.rig("auto", { key: { i: dark ? 2.8 : 2.6 }, bloom: 0.02, addBoxes: dark ? [{ az: -34, el: 30, w: 58, h: 40, c: 5000, i: 3.0, fall: 0.8, soft: 0.06 }, { az: 44, el: 8, w: 34, h: 70, c: 5600, i: 1.3, fall: 0.7, soft: 0.08 }, { az: 0, el: -34, w: 120, h: 34, c: 4300, i: 0.45, fall: 0.6, soft: 0.3 }, { az: 6, el: 8, w: 96, h: 40, c: 5000, i: cfg.color === "silver" ? 0.7 : 0.42, fall: 0.7, soft: 0.3 }, { az: -14, el: 66, w: 64, h: 28, flag: 0.45, soft: 0.1 }] : [{ az: 0, el: 3, w: 170, h: 15, flag: 0.72, soft: 0.22 }, { az: 66, el: 10, w: 20, h: 130, flag: 0.85, soft: 0.1 }, { az: -84, el: 10, w: 26, h: 130, flag: 0.85, soft: 0.1 }] });
S.ground("mirror", dark ? { refl: 0.36, rough: 0.09 } : { refl: 0.34, rough: 0.09 });

// ---- one glyph as a sealed foil bag: a rounded, slightly fattened outline with a flat seam; inside it the membrane equation gives the
// height the foil takes under pressure (long strokes become tubes, crossings swell, corners stay low)
const SEAM = 0.02, GROW = 0.012, STRETCH = P && !cfg.wide ? [1, 1, 1.1, 1.4, 1.6, 1.75, 1.85][n] || 1.4 : 1, FONT = STRETCH > 1 ? `${S.b.font}|y${STRETCH}` : S.b.font;      // tall numerals fill a tall frame
function bag(ch) {
  const F0 = S.glyphField(ch, 200, FONT), { nx, ny, h } = F0, d = Float32Array.from(F0.d, (v) => v - GROW), tmp = new Float32Array(d.length);
  for (let r = 0; r < 3; r++) { for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const o = j * nx; tmp[o + i] = (d[o + Math.max(0, i - 1)] + 2 * d[o + i] + d[o + Math.min(nx - 1, i + 1)]) / 4; } for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) d[j * nx + i] = (tmp[Math.max(0, j - 1) * nx + i] + 2 * tmp[j * nx + i] + tmp[Math.min(ny - 1, j + 1) * nx + i]) / 4; }
  const F = { ...F0, d, str: ch + "|bag" }, u = new Float32Array(nx * ny), id = [], co = [], inside = new Uint8Array(nx * ny);
  for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) { const o = j * nx + i, c = d[o] + SEAM; if (c >= 0) continue; const [l, r, b, t] = [o - 1, o + 1, o - nx, o + nx].map((q) => { const e = d[q] + SEAM; return e < 0 ? 1 : Math.max(0.06, c / (c - e)); }); id.push(o); inside[o] = 1; co.push(2 / (l * (l + r)), 2 / (r * (l + r)), 2 / (b * (b + t)), 2 / (t * (b + t)), 2 / (l * r) + 2 / (b * t)); }
  for (let it = 0; it < 260; it++) for (let k = 0; k < id.length; k++) { const o = id[k], q = k * 5; u[o] += 1.92 * ((co[q] * u[o - 1] * inside[o - 1] + co[q + 1] * u[o + 1] * inside[o + 1] + co[q + 2] * u[o - nx] * inside[o - nx] + co[q + 3] * u[o + nx] * inside[o + nx] + h * h) / co[q + 4] - u[o]); }
  const known = Uint8Array.from(inside);      // continue the surface a little beyond the seam, so that its slope is right up to the edge
  for (let r = 0; r < 4; r++) { const add = []; for (let j = 2; j < ny - 2; j++) for (let i = 2; i < nx - 2; i++) { const o = j * nx + i; if (known[o]) continue; let s = 0, c = 0; for (const e of [1, -1, nx, -nx]) if (known[o + e] && known[o + 2 * e]) { s += 2 * u[o + e] - u[o + 2 * e]; c++; } if (c) add.push(o, Math.min(0, s / c)); } for (let k = 0; k < add.length; k += 2) { u[add[k]] = add[k + 1]; known[add[k]] = 1; } }
  const A = new Float32Array(nx * ny * 4), B = new Float32Array(nx * ny * 4), at = (a, i, j) => a[S.clamp(j, 0, ny - 1) * nx + S.clamp(i, 0, nx - 1)];
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const o = j * nx + i, dx = (at(d, i + 1, j) - at(d, i - 1, j)) / (2 * h), dy = (at(d, i, j + 1) - at(d, i, j - 1)) / (2 * h), l = Math.hypot(dx, dy) || 1; A.set([u[o], (at(u, i + 1, j) - at(u, i - 1, j)) / (2 * h), (at(u, i, j + 1) - at(u, i, j - 1)) / (2 * h), d[o]], o * 4); B.set([F.x0 + i * h - (d[o] * dx) / l, F.y0 + j * h - (d[o] * dy) / l, S.smooth(0.5, 0.95, l), 0], o * 4); }
  const b = F0.box, cx = (b[0] + b[2]) / 2, cy = b[1]; let foot = [cx, 9, cy]; for (const o of id) { const x = F.x0 + (o % nx) * h, y = F.y0 + ((o / nx) | 0) * h, s = y + 0.5 * Math.abs(x - cx); if (s < foot[1]) foot = [x, s, y]; }
  return { geo: S.glyphSolid(F, { depth: 0.012, bevel: 0.004, segs: 2, cx, cy }), A: S.dataTexture(A, nx, ny), B: S.dataTexture(B, nx, ny), map: new THREE.Vector4(1 / (nx * h), 1 / (ny * h), ((cx - F.x0) / h + 0.5) / nx, ((cy - F.y0) / h + 0.5) / ny), w: b[2] - b[0], h: b[3] - b[1], foot: [foot[0] - cx, foot[2] - cy] };
}
const FOIL = `
uniform sampler2D fA, fB; uniform vec4 fM; uniform float fP, fSd, fBend, fH;
float fRelief(vec2 p, vec4 a, vec3 q){      // pinched creases that run in from the seam and shorten as the bag fills, over the crumple of the limp foil
  float e = -a.w - ${SEAM.toFixed(3)}, soft = 1.0 - smoothstep(0.25, 1.0, fP), L = mix(0.026, 0.13, soft), in1 = smoothstep(0.0, 0.016, e);
  L *= 0.35 + 1.5 * smoothstep(-0.55, 0.65, s3n(vec3(q.xy * 13.0, fSd + 3.0))); vec2 qw = q.xy + 0.012 * vec2(s3n(vec3(p * 9.0, fSd)), s3n(vec3(p * 9.0, fSd + 6.0)));      // no two creases are equally long or quite straight
  float r = pow(1.0 - abs(s3n(vec3(qw * 21.0, fSd))), 4.0) * (0.45 + 0.9 * smoothstep(-0.5, 0.5, s3n(vec3(q.xy * 6.0, fSd + 5.0)))) + 0.40 * pow(1.0 - abs(s3n(vec3(qw * 47.0, fSd + 9.0))), 4.0);
  float w = -mix(0.0055, 0.013, soft) * in1 * exp(-max(e, 0.0) / L) * q.z * r;
  float lim = pow(max(0.0, 1.0 - fP), 1.3); if (lim > 0.002) w += lim * smoothstep(0.0, 0.05, e) * (0.034 * (s3ridge(vec3(p * 2.6, fSd)) - 0.5) + 0.013 * (s3ridge(vec3(p * 6.5, fSd + 4.0)) - 0.5));
  if (e < 0.0) w += 0.0022 * s3n(vec3(q.xy * 70.0, fSd + 2.0));
  return w; }
float fSheet(vec2 p){ return max(0.0, 1.0 - fP) * 0.09 * s3fbm(vec3(p * 1.5, fSd + 20.0)); }
float fGain(){ float x = clamp(fP, 0.0, 1.2); return 0.05 + 0.80 * x * (1.55 - 0.55 * x); }
vec3 fArc(vec2 yz){ float y = yz.x, c = fBend / fH, th = c * y; vec2 o = abs(c) < 1e-3 ? vec2(y, 0.5 * c * y * y) : vec2(sin(th) / c, (1.0 - cos(th)) / c); return vec3(o + yz.y * vec2(-sin(th), cos(th)), th); }
`;
const col = { gold: "#ffcb5e", silver: "#e8ebf0", rose: "#f3a79c", accent: "#" + S.hue(T.accent, { l: dark ? 0.7 : 0.62 }).getHexString() }[cfg.color] || cfg.color;
function balloon(ch, i) {
  const b = bag(ch), m = S.material({ color: col, metalness: 1, roughness: 0.055 }, { key: "foil-bag", uniforms: { fA: b.A, fB: b.B, fM: b.map, fP: 0, fSd: i * 3.7 + 1.3, fBend: 0, fH: Math.max(0.4, b.h) }, vpars: FOIL, pars: FOIL,
    vert: `{ vec2 uv = position.xy * fM.xy + fM.zw; vec4 a = textureLod(fA, uv, 0.0); vec3 q = textureLod(fB, uv, 0.0).xyz; float s = normal.z > 0.3 ? 1.0 : (normal.z < -0.3 ? -1.0 : 0.0); float z = position.z + fSheet(position.xy) + s * (fGain() * sqrt(2.0 * max(a.x, 0.0)) + fRelief(position.xy, a, q)); vec3 k = fArc(vec2(position.y, z)); transformed = vec3(position.x, k.xy); }`,
    normal: `{ vec2 p = vS3P.xy, uv = p * fM.xy + fM.zw; float s = vS3O.z > 0.3 ? 1.0 : (vS3O.z < -0.3 ? -1.0 : 0.0), e = 0.0022; vec2 ex = vec2(e, 0.0) * fM.xy, ey = vec2(0.0, e) * fM.xy; vec4 a = textureLod(fA, uv, 0.0);
      float w0 = fRelief(p, a, textureLod(fB, uv, 0.0).xyz); vec2 gw = (vec2(fRelief(p + vec2(e, 0.0), textureLod(fA, uv + ex, 0.0), textureLod(fB, uv + ex, 0.0).xyz), fRelief(p + vec2(0.0, e), textureLod(fA, uv + ey, 0.0), textureLod(fB, uv + ey, 0.0).xyz)) - w0) / e; float h0 = fSheet(p); vec2 gs = (vec2(fSheet(p + vec2(e, 0.0)), fSheet(p + vec2(0.0, e))) - h0) / e;
      float R = sqrt(2.0 * max(a.x, 0.0)), A = fGain(); vec3 nn = s == 0.0 ? vec3(vS3O.xy, 0.0) : a.x > 1e-6 ? vec3(-(A * a.yz + R * (gw + s * gs)), s * R) : vec3(-(gw + s * gs), s); nn = normalize(nn);
      float th = fBend / fH * p.y; nn = vec3(nn.x, nn.y * cos(th) - nn.z * sin(th), nn.y * sin(th) + nn.z * cos(th)); normal = normalize(normalMatrix * nn); }` });
  const g = new THREE.Group(), mesh = new THREE.Mesh(b.geo, m); mesh.frustumCulled = false; g.add(mesh); S.add(g); return { ...b, g, mesh, m, u: m.userData.s3.uniforms, i };
}
const L = chs.map(balloon);

// ---- arrangement: one row, neighbours at slightly different heights; Chinese characters stack in a tall frame
const pair = P && cfg.wide && n === 2, per = P && cfg.wide && n > 1 ? (pair ? 1 : 2) : n, GAP = 0.07, rowsN = Math.ceil(n / per); let widest = 0;
for (let r = 0; r < rowsN; r++) { const R = L.slice(r * per, r * per + per), w = R.reduce((s, b) => s + b.w, 0) + GAP * (R.length - 1); let x = -w / 2 + (pair ? (r ? 0.28 : -0.28) : 0); for (const b of R) { b.x = x + b.w / 2; b.row = r; x += b.w + GAP; } widest = Math.max(widest, w + (pair ? 0.56 : 0)); }
const y0 = P ? Math.max(330, cfg.top + 56) : 180, tall = Math.max(...L.map((b) => b.h)), blockH = rowsN * tall + (rowsN - 1) * 0.08, W2 = widest + 0.16, em = Math.min(((P ? 0.9 : 0.68) * S.W) / W2, ((P ? (1270 - y0) / 1920 : 0.55) * S.H) / (blockH + 0.2)), yc = P ? (y0 + 1270) / 2 : 455, yf = P ? 1610 : 860, base = Math.max(P ? 0.42 : 0.27, (yf - yc) / em - blockH / 2);
const r0 = S.random(21); L.forEach((b, i) => { b.y = base + (rowsN - 1 - b.row) * (tall + 0.08) + (per > 1 && n > 1 ? (i % 2 ? 0.07 : -0.05) : 0); b.z = i % 2 ? -0.08 : 0.08; b.ph = r0() * 6.28; b.ph2 = r0() * 6.28; b.lx = pair ? (i ? 0.56 : -0.56) : b.x * (rowsN > 1 ? 1.12 : 1); b.lz = rowsN > 1 && per > 1 ? (b.row ? 0.62 : -0.5) : 0; });      // lx, lz: where the empty bag lies
S.frame(new THREE.Box3(new THREE.Vector3(-W2 / 2, base - 0.08, -0.15), new THREE.Vector3(W2 / 2, base + blockH + 0.1, 0.15)), { fill: P ? 0.9 : 0.68, fillH: P ? (1270 - y0) / 1920 : 0.55, y: yc, el: 3, fov: P ? 32 : 28 });

// ---- ribbons and their weights
const rib = S.material({ color: "accent", metalness: 0.55, roughness: 0.28, side: THREE.DoubleSide }, { key: "ribbon" }), SEG = 150;
L.forEach((b, i) => {
  const g = new THREE.BufferGeometry(), ix = []; for (const [k, w] of [["position", 3], ["normal", 3], ["uv", 2]]) g.setAttribute(k, new THREE.BufferAttribute(new Float32Array((SEG + 1) * 2 * w), w)); for (let k = 0; k < SEG; k++) ix.push(k * 2, k * 2 + 1, k * 2 + 2, k * 2 + 2, k * 2 + 1, k * 2 + 3); g.setIndex(ix); b.rib = S.mesh(g, rib); b.rib.frustumCulled = false;
  b.turns = Math.max(3, Math.round(4.2 * b.y)); b.wx = b.x + b.foot[0] * 0.4 + (i % 2 ? 0.05 : -0.05) + (rowsN > 1 && b.row === 0 ? (pair ? -0.42 : b.x < 0 ? -0.24 : 0.24) : 0); b.wz = (P ? 0.70 : 0.52) + 0.10 * (i % 3); b.len = Math.hypot(b.y + 0.12, 0.6) * 1.13; const s = 0.105; b.wt = S.mesh(S.rbox(s, s, s, 0.018), S.mat.foil({ color: "accent", detail: 0.25 }), { pos: [b.wx, s / 2, b.wz], rot: [0, 0.4 + i, 0] });
});
function ribbon(b, ax, ay, az) {      // a curled band whose curl opens as it is pulled
  const p = b.rib.geometry.attributes.position.array, m = b.rib.geometry.attributes.normal.array, bx = b.wx, by = 0.13, bz = b.wz, dx = ax - bx, dy = ay - by, dz = az - bz, D = Math.hypot(dx, dy, dz), turns = b.turns, rad = Math.sqrt(Math.max(0.0004, b.len * b.len - D * D)) / (6.283 * turns);
  for (let k = 0; k <= SEG; k++) { const v = k / SEG, a = v * turns * 6.283 + b.ph, env = Math.min(1, v * 7) * Math.min(1, (1 - v) * 9), rr = Math.min(0.17, rad) * env * (0.7 + 0.6 * Math.sin(v * 5 + b.ph2) ** 2), ca = Math.cos(a), sa = Math.sin(a), sag = Math.min(0.5, rad * 3) * Math.sin(v * Math.PI) * 0.35, x = bx + dx * v + ca * rr + sag, y = Math.max(0.012, by + dy * v), z = bz + dz * v + sa * rr, o = k * 6, wd = 0.024 * (0.55 + 0.45 * Math.min(1, env * 1.4)); p[o] = p[o + 3] = x; p[o + 1] = y - wd; p[o + 4] = y + wd; p[o + 2] = p[o + 5] = z; m[o] = m[o + 3] = ca; m[o + 1] = m[o + 4] = 0.05; m[o + 2] = m[o + 5] = sa; }
  b.rib.geometry.attributes.position.needsUpdate = b.rib.geometry.attributes.normal.needsUpdate = true;
}

// ---- depth: plain round balloons far behind and one close to the lens, all out of focus
// (the floor does not mirror them: from above, a mirrored balloon is a dark body with a pale rim and looks like a second, see-through one)
const latex = (c) => { const m = S.mat.pearl({ color: c }), h = m.userData.s3; h.color = "if (s3clip > 0.5) discard;" + (h.color || ""); h.key += "|noMirror"; return m; };
const far = [], hue = S.palette(3), dist = S._cam.dist, vw = 2 * dist * Math.tan((S._cam.fov / 2) * S.DEG) * S.W / S.H, tall0 = base + blockH;
for (const [x, y, z, s, k] of P ? [[-0.46, 0.62, -3.4, 0.10, 1], [0.44, 1.12, -4.2, 0.13, 0], [0.34, 0.24, -2.6, 0.07, 2], [-0.56, 0.20, 0.46 * dist, 0.20, 0], [0.16, 1.3, -5.5, 0.06, 2]] : [[-0.46, 0.50, -3.4, 0.055, 1], [0.48, 1.02, -4.2, 0.07, 0], [0.42, 0.3, -2.6, 0.04, 2], [-0.52, 0.14, 0.46 * dist, 0.13, 0], [0.22, 1.18, -5.5, 0.035, 2]]) { const m = S.mesh(new THREE.SphereGeometry(1, 64, 48), latex(hue[k].clone().lerp(new THREE.Color(1, 1, 1), 0.25))), w = vw * (1 - z / dist); m.scale.set(s * w, s * w * 1.16, s * w); m.userData = { x: x * w, y: y * tall0, z, ph: x * 9 }; far.push(m); }
S.lens.blur = 20; S.focus([0, base + blockH / 2, 0.1]); L.forEach((b) => S.reflections(b.mesh, { size: 256, radius: 1.4 }));

// ---- time: puffs of air, the pull upright, the pop, the rise
const gap = Math.min(0.55, (hit - 0.9) / Math.max(1, n - 1)), FILL = 1.25; L.forEach((b, i) => { b.T = hit - (n - 1 - i) * gap; b.s = b.T - FILL; });
const low = base + blockH / 2 - (P ? 0.55 : 0.36);
S.cam.pan([0, -low, 0], { t0: 0, t1: hit + 0.35, ease: (u) => 1 - S.ease.cubicInOut(u) }).crane(0, { from: P ? 24 : 19, to: 0, t0: 0, t1: hit + 0.2, ease: "cubicInOut" }).dolly(1, { from: P ? 0.86 : 0.74, to: 1.02, t0: 0, t1: hit + 0.5, ease: "cubicInOut" }).orbit(12, { from: -9, to: 7 }).dolly(1, { from: 1, to: 0.955, t0: hit + 0.4, t1: S.d, ease: "quadOut" });
if (cfg.top) for (const m of far) {      // light words on a pale balloon cannot be read: one that would hang behind the label hangs lower
  const w = m.userData, px = (P ? 1920 : 1080) / S.H, y0 = w.y, behind = () => [hit - 0.5, hit, (hit + S.d) / 2, S.d].some((t) => { S._camera(t); const y = w.y + t * 0.035, c = S.project([w.x, y, w.z]), r = Math.abs(S.project([w.x, y + m.scale.y + 0.1, w.z]).y - c.y) * px; return c.y * px - r < cfg.top + 10 && c.y * px + r > (P ? 200 : 60) && c.x * px - r < cfg.right + 16; });
  for (let i = 0; i < 40 && behind(); i++) w.y -= 0.03 * tall0; if (behind()) w.y = y0;
}
return { update(u, t) {
  for (const b of L) {
    const k = S.clamp((t - b.s) / FILL, 0, 1), tau = t - b.T, puff = 0.028 * Math.sin(k * Math.PI * 7) * (1 - k) * S.smooth(0, 0.15, k), pr = tau < 0 ? Math.pow(k, 1.25) * 0.93 + puff + 0.07 * S.smooth(0.93, 1, k) : 1 + 0.075 * Math.exp(-8 * tau) * Math.cos(34 * tau), up = S.ease.cubicInOut(S.smooth(0.18, 0.80, k)), rise = S.spring(t - (b.T - 0.32), [22, 5.6]);
    b.u.fP.value = pr; b.u.fBend.value = -1.25 * (1 - up) * S.smooth(0.0, 0.5, up) - 0.22 * (1 - up);
    let nx = 0, ny = 0; const j = L[b.i + 1], q = L[b.i - 1]; if (j && j.row === b.row && t > j.T) { const e = t - j.T; nx -= 0.05 * Math.exp(-2.6 * e) * Math.sin(7.5 * e); ny += 0.16 * Math.exp(-2.2 * e) * Math.sin(6 * e); } if (q && q.row === b.row && tau > 0) { nx += 0.04 * Math.exp(-2.6 * tau) * Math.sin(7.5 * tau); ny -= 0.13 * Math.exp(-2.2 * tau) * Math.sin(6 * tau); }
    const live = S.smooth(0.2, 1, rise), bob = live * 0.032 * Math.sin(t * 1.7 + b.ph), shiver = (k > 0 && k < 1 ? 1 : 0) * 0.022 * S.noise3(t * 9, b.i, 0) * k, lie = 1 - up;
    b.g.position.set(S.lerp(b.x, b.lx, lie) + nx + live * 0.016 * Math.sin(t * 1.1 + b.ph2), 0.03 + lie * 0.03 + rise * (b.y - 0.03) + bob, b.z + lie * (0.55 + b.lz)); b.g.rotation.set(-lie * 1.47 + live * 0.035 * Math.sin(t * 1.3 + b.ph2), ny + live * 0.12 * Math.sin(t * 0.9 + b.ph) + lie * (b.i % 2 ? 0.16 : -0.12), shiver + live * 0.03 * Math.sin(t * 1.45 + b.ph)); b.g.scale.set(1 - 0.05 * Math.min(1, pr), 1 - 0.035 * Math.min(1, pr), 1); b.g.updateMatrixWorld(true);
    V.set(b.foot[0], b.foot[1] + 0.01, 0).applyMatrix4(b.g.matrixWorld); ribbon(b, V.x, V.y, V.z);
  }
  far.forEach((m) => m.position.set(m.userData.x + 0.05 * Math.sin(t * 0.7 + m.userData.ph), m.userData.y + 0.10 * Math.sin(t * 0.55 + m.userData.ph * 2) + t * 0.035, m.userData.z)); S.light.rotate = S.lerp(-8, 10, u);
} };
"""

COLORS = ("gold", "silver", "rose", "accent")


def foil_balloon(X, cid, t, d, p):
    """text (数字或 1–4 个字) · color (gold silver rose accent 或 #rrggbb) · label · cue"""
    fx = "foil_balloon"
    text = _word(fx, p)
    color = str(p.get("color") or "gold")
    if color not in COLORS and not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
        _err(fx, f"`color` 只能是 {' '.join(COLORS)} 或 #rrggbb，收到「{color}」")
    n = len(text)
    hit = _hit(X, p, t, d, text, 0.42, min(d * 0.6, 1.5 + 0.12 * n), 1.2)
    wide = all(ord(c) >= 0x2e80 for c in text)
    lab, low, right = _label(X, cid, t, p, max(0.3, hit - 0.5))
    stage3d.scene(X, cid, t, d, js=FOIL_JS, cfg={"text": text, "color": color, "wide": wide, "top": low, "right": right}, text=text, cues={"hit": hit},
                  inner=lab, p=_page(p))
    gap = min(0.55, (hit - 0.9) / max(1, n - 1))
    for i in range(n):
        land = t + hit - (n - 1 - i) * gap
        X.sfx(max(t, land - 1.1), "whoosh_soft", 0.35)
        X.sfx(land, f"pop_{i % 3 + 2}", 0.7 if i == n - 1 else 0.5, at="hit")


FX = {"glass_type": glass_type, "foil_balloon": foil_balloon}
