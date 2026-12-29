// 九帽动效 · scenes of scripts/h9/fx/fx8_matter.py. Each part between two "// ==== name" lines is the body of one
// (S, cfg, THREE) => { … } given to stage3d.scene; the part "shared" is put in front of every scene.
// Look at one part without a film: scripts/stage3d_stills.py (see references/stage3d.md).

// ==== shared
// the word on one grid (rows of text, em = 1): distance to the outline, softly rounded; a gooey version with filled gaps; the way a liquid
// takes through the strokes from the floor. x centred, bottom of the last row at y = 0.
// a row of figures in a tall frame is drawn as tall poster numerals: how much taller than the font draws them
function tallness(rows, want = 1.3) { if (!S.portrait || rows.length > 1 || rows[0].length < 2) return 1; if (/[\u2e80-\uffff]/.test(rows[0])) return rows[0].length > 2 ? 1.38 : 1.12; const b = S.glyphField(rows[0], 160).box; return S.clamp((b[2] - b[0]) / (b[3] - b[1]) / want, 1, 1.9); }
function wordGrid(rows, o = {}) {
  const tall = o.stretch && o.stretch > 1.02 ? `${S.b.font}|y${o.stretch.toFixed(2)}` : undefined;
  const res = o.res || 150, pad = o.pad ?? 0.2, lh = o.lineHeight ?? 1.04, F = rows.map((r) => { if (!o.track) return S.glyphField(r, Math.max(160, res), tall); let x = 0; const parts = [...r].map((c) => { const f = S.glyphField(c, Math.max(160, res), tall), q = { f, dx: x - f.box[0] }; x += f.box[2] - f.box[0] + o.track; return q; }); return { parts, box: [0, Math.min(...parts.map((q) => q.f.box[1])), x - o.track, Math.max(...parts.map((q) => q.f.box[3]))] }; }), wd = F.map((f) => f.box[2] - f.box[0]);
  const lo = Math.min(...F.map((f) => f.box[1])), hiTop = F[0].box[3], W = Math.max(...wd), base = (k) => (rows.length - 1 - k) * lh, H = base(0) + hiTop - F[rows.length - 1].box[1], y0 = F[rows.length - 1].box[1];
  const nx = Math.ceil((W + 2 * pad) * res) + 1, ny = Math.ceil((H + 2 * pad) * res) + 1, h = 1 / res, d = new Float32Array(nx * ny);
  const far = (f, x, y) => { if (f.parts) { let m = 9; for (const q of f.parts) m = Math.min(m, far(q.f, x - q.dx, y)); return m; } const cx = S.clamp(x, f.x0, f.x0 + (f.nx - 1) * f.h), cy = S.clamp(y, f.y0, f.y0 + (f.ny - 1) * f.h); return f.at(cx, cy) + Math.hypot(x - cx, y - cy); };
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const x = -W / 2 - pad + i * h, y = y0 - pad + j * h; let m = 9; F.forEach((f, k) => { m = Math.min(m, far(f, x + (f.box[0] + f.box[2]) / 2, y - base(k))); }); d[j * nx + i] = m; }
  const blur = (src, s) => { const r = Math.ceil(s * res * 2.6), g = []; let q = 0; for (let k = -r; k <= r; k++) { const v = Math.exp(-0.5 * (k / (s * res)) ** 2); g.push(v); q += v; } const a = new Float32Array(src.length), b = new Float32Array(src.length);
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { let v = 0; for (let k = -r; k <= r; k++) v += g[k + r] * src[j * nx + S.clamp(i + k, 0, nx - 1)]; a[j * nx + i] = v / q; }
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { let v = 0; for (let k = -r; k <= r; k++) v += g[k + r] * a[S.clamp(j + k, 0, ny - 1) * nx + i]; b[j * nx + i] = v / q; } return b; };
  const grid = { d, nx, ny, h, res, W, H, x0: -W / 2 - pad, y0: -pad, rows: rows.length, F, base, blur, at(a, x, y) { const u = S.clamp((x - this.x0) / h, 0, nx - 1.001), v = S.clamp((y - this.y0) / h, 0, ny - 1.001), i = u | 0, j = v | 0, p = u - i, q = v - j, k = j * nx + i; return S.lerp(S.lerp(a[k], a[k + 1], p), S.lerp(a[k + nx], a[k + nx + 1], p), q); } };
  const ink = []; for (let k = 0; k < d.length; k++) if (d[k] < 0) ink.push(-d[k]); ink.sort((a, b) => a - b); grid.half = ink[Math.floor(ink.length * 0.93)] || 0.06;      // half the width of a typical stroke
  // where the pen of the liquid arrives: shortest way from the floor, quick inside the strokes, slow through the air
  const T = new Float64Array(nx * ny).fill(1e9), heap = [], push = (t, k) => { heap.push([t, k]); let c = heap.length - 1; while (c > 0) { const p = (c - 1) >> 1; if (heap[p][0] <= heap[c][0]) break; [heap[p], heap[c]] = [heap[c], heap[p]]; c = p; } }, pop = () => { const top = heap[0], last = heap.pop(); if (heap.length) { heap[0] = last; let c = 0; for (;;) { let l = 2 * c + 1; if (l >= heap.length) break; if (l + 1 < heap.length && heap[l + 1][0] < heap[l][0]) l++; if (heap[c][0] <= heap[l][0]) break; [heap[c], heap[l]] = [heap[l], heap[c]]; c = l; } } return top; };
  const j0 = Math.round((pad + 0.02) * res); for (let i = 0; i < nx; i++) { const k = j0 * nx + i; T[k] = 0; push(0, k); }
  const NB = [[1, 0, 1], [-1, 0, 1], [0, 1, 1], [0, -1, 1], [1, 1, 1.414], [1, -1, 1.414], [-1, 1, 1.414], [-1, -1, 1.414]]; let far1 = 0;
  while (heap.length) { const [t, k] = pop(); if (t > T[k]) continue; const i = k % nx, j = (k / nx) | 0; if (d[k] < 0 && t > far1) far1 = t; for (const [a, b, w] of NB) { const x = i + a, y = j + b; if (x < 0 || y < 0 || x >= nx || y >= ny) continue; const q = y * nx + x, c = w * h * (d[q] < 0.028 ? 1 : 1 + 5 * Math.min(1, (d[q] - 0.028) / 0.03 + 0.4)); if (t + c < T[q]) { T[q] = t + c; push(t + c, q); } } }
  for (let k = 0; k < T.length; k++) T[k] = Math.min(1.3, T[k] / far1);
  grid.flow = blur(T, 0.012);
  // for things that melt from the top: at which water line a point loses its hold (the highest point on its way down to the foot of its own piece)
  grid.hold = () => {
    const s = new Float64Array(nx * ny).fill(1e9), seen = new Uint8Array(nx * ny), Y = (k) => grid.y0 + ((k / nx) | 0) * h; heap.length = 0;
    for (let k = 0; k < d.length; k++) { if (seen[k] || d[k] >= 0) continue; const st = [k]; seen[k] = 1; s[k] = Y(k); push(s[k], k); while (st.length) { const q = st.pop(), i = q % nx, j = (q / nx) | 0; for (const [a, b] of NB) { const x = i + a, y = j + b, m = y * nx + x; if (x < 0 || y < 0 || x >= nx || y >= ny || seen[m] || d[m] >= 0) continue; seen[m] = 1; st.push(m); } } }      // rows run upwards: the first point met is the lowest of its piece
    while (heap.length) { const [t, k] = pop(); if (t > s[k]) continue; const i = k % nx, j = (k / nx) | 0; for (const [a, b] of NB) { const x = i + a, y = j + b, q = y * nx + x; if (x < 0 || y < 0 || x >= nx || y >= ny || d[q] >= 0) continue; const v = Math.max(t, Y(q)); if (v < s[q]) { s[q] = v; push(v, q); } } }
    for (let pass = 0; pass < Math.ceil(0.09 * res); pass++) { const add = []; for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) { const k = j * nx + i; if (s[k] < 1e8) continue; let v = 0, c = 0; for (const [a, b] of NB) { const q = s[k + b * nx + a]; if (q < 1e8) { v += q - Y(k + b * nx + a); c++; } } if (c) add.push([k, Y(k) + v / c]); } for (const [k, v] of add) s[k] = v; }
    for (let k = 0; k < s.length; k++) s[k] = s[k] > 1e8 ? 0 : s[k] - Y(k); return blur(s, 0.014); };      // given as height above the point itself
  return grid;
}
function gridTexture(g, chan) {      // up to four fields side by side in one picture, for shaders: value = texture(tex, p.xy * m.xy + m.zw)
  const a = new Uint16Array(g.nx * g.ny * 4); for (let k = 0; k < g.nx * g.ny; k++) for (let c = 0; c < 4; c++) a[k * 4 + c] = THREE.DataUtils.toHalfFloat(chan[c] ? chan[c][k] : 0);
  const t = S.own(new THREE.DataTexture(a, g.nx, g.ny, THREE.RGBAFormat, THREE.HalfFloatType)); t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.needsUpdate = true;
  return { tex: t, map: new THREE.Vector4(1 / (g.nx * g.h), 1 / (g.ny * g.h), (-g.x0 / g.h + 0.5) / g.nx, (-g.y0 / g.h + 0.5) / g.ny) };
}
const pageLight = !S.dark;
// one page holds many beats and three.js reuses a compiled shader by its key: code with numbers written into it needs those numbers in the key
const sigOf = (h) => { let x = 5381, n = 0; for (const k of Object.keys(h).sort()) if (typeof h[k] === "string" && k !== "key") { n += h[k].length; for (let i = 0; i < h[k].length; i++) x = ((x * 33) ^ h[k].charCodeAt(i)) >>> 0; } return x.toString(36) + n; };
const rekey = (h) => { h.key = `${h.key || ""}#${sigOf(h)}`; };
// one invalid pixel in one sub-sample is enough: the glow spreads it into a black square of 700 px. No surface here may hand one on
const SOUND = " outgoingLight = dot(outgoingLight, vec3(1.0)) < 1e6 && dot(outgoingLight, vec3(1.0)) > -1e6 ? max(outgoingLight, vec3(0.0)) : vec3(0.0); ";
const lookOf = (params, h) => { const q = { ...h, out: (h.out || "") + SOUND }; q.key = `${h.key}#${sigOf(q)}`; return S.material(params, q); };
// the picture band a word may use: under the label, above the captions. Same options as S.frame
const frameIn = (box, o, top) => { const P = S.portrait, full = P ? 1920 : 1080, y0 = Math.max(P ? 320 : 170, top ? top + (P ? 56 : 30) : 0), y1 = P ? 1370 : 900, el = (o.el || 0) * S.DEG, put = (y) => S.frame(box, { ...o, y, fillH: Math.min(o.fillH, ((y1 - y0) / full) * 0.98) }); put(o.y);
  const q = box.max.clone().sub(box.min), h = (q.y * Math.cos(el) + q.z * Math.sin(el)) * full / (2 * S._cam.dist * Math.tan((S._cam.fov / 2) * S.DEG)), y = S.clamp(o.y, Math.min(y0 + h / 2, (y0 + y1) / 2), Math.max(y1 - h / 2, (y0 + y1) / 2)); put(y); return y; };

// ==== liquid_metal
const P = S.portrait, hit = S.cue("hit", 2.2), T = S.tokens, D = S.d;
const g = wordGrid(cfg.rows, { res: 200, pad: 0.24, lineHeight: 1.06, stretch: tallness(cfg.rows, 1.4) }), crisp = g.blur(g.d, S.clamp(g.half * 0.15, 0.011, 0.014)), goo = g.blur(g.d, 0.05), core = g.blur(g.d, S.clamp(g.half * 0.4, 0.014, 0.03)), tex = gridTexture(g, [crisp, g.flow, goo, core]);
const fat = S.clamp(g.half * 1.55, 0.066, 0.17), dense = /[\u2e80-\u9fff]/.test(cfg.rows.join("")), r0 = dense ? fat * 0.66 : fat, HW = g.W / 2, base = 0.035;      // characters with many strokes get a narrower rounding: a flat face that holds one tone reads, a row of thin pillows does not

// ---- light: one wide soft window from the upper left that fills the faces, one rim in the colour of the style from the right, a line from behind. Mercury shows nothing but these shapes
const DOWN = S.dark ? "0.80" : "0.42", acc = S.hue(T.accent, { c: 0.2 }), KEYW = { az: -28, el: 35, w: 112, h: 66 };
S.rig("auto", { boxes: S.dark
  ? [{ az: 176, el: 7, w: 96, h: 13, c: S.hue(T.accent, { c: 0.13, l: 0.7 }), i: 0.8, fall: 0.9, soft: 0.16 }, { az: 180, el: 24, w: 250, h: 26, c: 9000, i: 0.10, fall: 1.4, soft: 0.5 }, { ...KEYW, c: 6000, i: 1.75, fall: 0.35, soft: 0.34 }, { az: -20, el: 1, w: 170, h: 15, flag: 0.9, soft: 0.45 }, { az: -44, el: 44, w: 40, h: 30, c: 6200, i: 3.4, fall: 0.4, soft: 0.3 }, { az: 66, el: 20, w: 10, h: 96, c: acc, i: 11, fall: 0.15, soft: 0.04 }, { az: 178, el: 52, w: 90, h: 18, c: 5600, i: 2.8, fall: 0.3, soft: 0.25 }]
  : [{ az: 6, el: 6, w: 128, h: 74, flag: 0.88, soft: 0.3 }, { ...KEYW, c: 6000, i: 1.25, fall: 0.6, soft: 0.34 }, { az: -20, el: 1, w: 170, h: 18, flag: 0.9, soft: 0.45 }, { az: 180, el: 25, w: 150, h: 30, c: 5600, i: 0.8, fall: 0.9, soft: 0.5 }, { az: 128, el: 6, w: 60, h: 100, flag: 0.7, soft: 0.2 }, { az: -128, el: 6, w: 50, h: 100, flag: 0.7, soft: 0.2 }, { az: 60, el: 20, w: 11, h: 96, c: acc, i: 6, fall: 0.15, soft: 0.04 }, { az: 178, el: 50, w: 90, h: 18, c: 5600, i: 3.2, fall: 0.3, soft: 0.25 }],
  key: { az: -38, el: 52, i: S.dark ? 2.4 : 2.5, size: 5 } });
S.ground("mirror", S.dark ? { refl: 0.3, rough: 0.1, pool: 0 } : { refl: 0.3, rough: 0.12 });

// ---- the drops: [x, z, radius, moment of impact]
const r = S.random(5), ND = 16, rise0 = Math.max(0.35, hit - 1.75), PX = HW + (P ? 0.5 : 0.62), deep = Math.max(1, HW / 1.05), PZ = P ? 2.25 * deep : 1.5 + 0.12 * HW, CZ = P ? 1.5 * deep : 0.85, G = 5.2, drops = [];
for (let k = 0; k < 13; k++) { const a = k * 2.399963 + 0.6, q = Math.sqrt((k + 0.7) / 13); drops.push({ x: Math.cos(a) * q * (HW + 0.05) * 0.92, z: Math.sin(a) * q * (P ? 0.95 : 0.7) + (P ? 0.42 : 0.2), r: 0.05 + 0.085 * r() ** 1.6, t: S.lerp(-0.25, rise0 + 0.25, (k + 0.5 * r()) / 12.5) }); }
for (let k = 0; k < 3; k++) drops.push({ x: HW * [-0.62, 0.55, -0.1][k], z: (P ? [1.9, 1.35, 2.3] : [0.95, 0.8, 1.2])[k], r: [0.062, 0.046, 0.055][k], t: hit + 1.2 + 1.1 * k });      // the last of the rain, in front of the word
const last = { x: 0, z: 0, r: 0.034, t: hit + 0.3 };
S.fast(0, rise0 + 0.2); for (let k = 13; k < 16; k++) S.fast(drops[k].t - 0.62, drops[k].t + 0.12);      // the drops live inside the march: the engine cannot see how fast they are

// ---- the bridge that breaks last: where two neighbours (or two rows) come closest
let br = null; const lh = 1.06;
if (cfg.rows.length > 1) { let best = 9; for (let x = -HW + 0.12; x < HW - 0.12; x += 0.02) { let a = null, b = null; for (let y = lh * 0.98 - 0.45; y < lh * 0.98 + 0.45; y += 0.008) { const v = g.at(g.d, x, y); if (y < lh * 0.965 && v < -0.02) a = y; if (y > lh * 0.965 && v < -0.02 && b === null) b = y; } if (a !== null && b !== null && b - a < best && Math.abs(x) > 0.05) { best = b - a; br = [[x, a], [x, b]]; } } }
else if (cfg.rows[0].length > 1) { const f = S.glyphField(cfg.rows[0], 160); let best = 9; const cut = []; { let pen = 0; for (const ch of cfg.rows[0].slice(0, -1)) { pen += S.glyphField(ch, 160).adv; cut.push(pen - (f.box[0] + f.box[2]) / 2); } }
  for (const c of cut) for (let y = g.H * 0.34; y < g.H * 0.93; y += 0.015) { let a = null, b = null; for (let x = c - 0.42; x < c + 0.42; x += 0.008) { const v = g.at(g.d, x, y); if (x < c && v < -0.02) a = x; if (x > c && v < -0.02 && b === null) b = x; } if (a !== null && b !== null) { const s = b - a + 0.25 * Math.abs(y / g.H - 0.62); if (s < best) { best = s; br = [[a, y], [b, y]]; } } } }
if (br) { last.x = (br[0][0] + br[1][0]) / 2; last.y = (br[0][1] + br[1][1]) / 2 + base; last.t = hit + Math.sqrt((2 * (last.y - 0.05)) / G); }
const arrive = br ? Math.max(...br.map(([x, y]) => g.at(g.flow, x, y))) + 0.03 : 9;      // the bridge only exists once the metal has reached both of its ends
const BA = new THREE.Vector4(...(br ? [br[0][0], br[0][1] + base, br[1][0], br[1][1] + base] : [0, -5, 0.1, -5]));

const uD = Array.from({ length: ND + 1 }, () => new THREE.Vector4(0, -5, 0, 0.01)), uR = Array.from({ length: ND + 1 }, () => new THREE.Vector4(0, 0, 99, 0));
const TOP = Math.max(g.H + 0.6, 2.45), half = [PX * 1.14, TOP / 2, PZ * 1.1 + CZ];
const mat = lookOf({ color: cfg.tint || "#e6e8ec", metalness: 1, roughness: 0.03 }, {
  key: "mercury", uniforms: { mTint: S.hue(cfg.tint || "#e6e8ec") },
  bump: `float h = 0.0062 * s3n(vec3(p.xy * 2.1, p.z * 2.1 + s3time * 0.55)) + 0.0016 * s3n(vec3(p.xy * 5.3 + 4.0, p.z * 5.0 - s3time * 0.9)) + uWave.x * sin((p.x - uWave.y) * 15.0) * exp(-pow(abs(p.x - uWave.y) * 3.2, 2.0));
    float w = 1.0 - smoothstep(0.05, 0.16, p.y - s3mB); if (w > 0.0) for (int i = 0; i < ${ND + 1}; i++) { float s = uR[i].z; if (s < 0.0 || s > 2.4) continue; float q = length(p.xz - uR[i].xy) - 0.62 * s; h += w * uR[i].w * exp(-1.7 * s) * cos(q * 34.0) * exp(-q * q * 46.0); } return h;`,
  pars2: `
  uniform vec3 mTint;
  bool selfHit(vec3 ro, vec3 rd, out float t){ t = 0.015; for (int k = 0; k < 34; k++) { float s = s3D(ro + rd * t); if (s < 0.0015) return true; t += max(s * 0.95, 0.004); if (t > 3.2) return false; } return false; }
  // the word in the pool, traced as a cone: 1 = covered. Its edge is sharp for the first 60 px above the foot and opens with the height, without noise
  float inPool(vec3 ro, vec3 rd, out float at, out float wide){ float t = 0.02, c = 0.0; at = 0.02; wide = 0.0; for (int k = 0; k < 44; k++) { vec3 q = ro + rd * t; float s = s3Up(q), w = 0.004 + 0.36 * max(0.0, q.y - s3mB - 0.17), v = 1.0 - smoothstep(-w, w, s); if (v > c) { c = v; at = t; wide = w; } if (c > 0.985 || t > 3.4) break; t += max(abs(s) * 0.8, 0.008 + 0.22 * w); } return c; }
`,
  post: `{ vec3 V = normalize(vS3W - cameraPosition), N = inverseTransformDirection(normal, viewMatrix), R = reflect(V, N), c; float t, oy = modelMatrix[3].y; vec3 F = mix(mTint, vec3(1.0), pow(1.0 - clamp(-dot(V, N), 0.0, 1.0), 5.0));
    float film = (1.0 - smoothstep(0.085, 0.14, s3mP.y - s3mB)) * smoothstep(0.55, 0.85, s3mN.y);
    if (film > 0.5) { float w, cov = inPool(s3mP + vec3(0.0, 0.004, 0.0), vec3(R.x, abs(R.y), R.z), t, w); vec3 Q = vec3(R.x, abs(R.y), R.z), q = s3mP + Q * t, n2 = s3DN(q), R2 = reflect(Q, n2); if (dot(Q, n2) > 0.0) R2 = Q; float so = max(smoothstep(0.004, 0.05, w), 1.0 - smoothstep(0.55, 0.95, cov)); R2.y = abs(R2.y); R2 = normalize(mix(R2, vec3(-0.25, 0.4, 0.88), so)); c = mix(s3EnvAt(Q, 0.05) * F, s3EnvAt(R2, 0.05 + 0.6 * so) * mTint * F, cov * mix(0.35, 0.15, smoothstep(0.0, 0.22, w))); }
    else if (selfHit(s3mP + inverseTransformDirection(vNormal, viewMatrix) * 0.012, R, t)) { vec3 q = s3mP + R * t, n2 = s3DN(q), R2 = reflect(R, n2); if (dot(R, n2) > 0.0) R2 = R; float gl = R2.y < 0.0 ? ${DOWN} : 1.0; R2.y = abs(R2.y); c = s3EnvAt(R2, 0.03) * F * gl * mTint * 0.96; }      // what looks down sees the sky again in the pool
    else c = s3EnvAt(vec3(R.x, abs(R.y), R.z), 0.02) * F * (R.y < 0.0 ? ${DOWN} : 1.0);
    totalDiffuse = vec3(0.0); totalSpecular = c; }`,
});
const oy = half[1] - 0.03;
const body = S.march(`
  const float s3mB = ${(-oy).toFixed(4)};
  vec2 pill(vec2 a, float r){ return a; }
  float s3Word(vec3 p) {
    // letters: thickness by distance to the outline, cut off where the liquid has not arrived; its head is a little fatter
    float dl = 9.0; vec2 uv = vec2(p.x, p.y - ${base.toFixed(3)}) * uM.xy + uM.zw, uc = clamp(uv, 0.004, 0.996); vec2 ov = (uv - uc) / uM.xy;
    if (uFlow > -0.2) { vec4 s = textureLod(uT, uc, 0.0); float f = s.g - uFlow, d2 = mix(s.b - 0.012, mix(s.a, s.r, smoothstep(${(-g.half * 0.95).toFixed(4)}, ${(-g.half * 0.25).toFixed(4)}, s.r)), uCrisp) + length(ov);
      d2 += ${(g.half * 2.4).toFixed(4)} * smoothstep(-0.055, 0.06, f) - ${(r0 * 0.34).toFixed(4)} * exp(-pow(abs(f + 0.075) * 17.0, 2.0)) * uHead;
      float v = d2 + ${r0.toFixed(4)}; vec2 w = vec2(${dense ? `0.5 * (v + sqrt(v * v + ${(r0 * r0 * 0.36).toFixed(6)}))` : "max(v, 0.0)"}, max(0.0, abs(p.z) - ${(fat * (dense ? 1.12 : 1.28) - r0).toFixed(4)})); dl = length(w) + min(v, 0.0) * step(w.y, 0.0) * step(w.x, ${(r0 * 0.5).toFixed(4)}) - ${r0.toFixed(4)}; }
    // the bridge: a thread that thins in its middle, tears and runs back into both sides
    { vec2 a = uB.xy, b = uB.zw; vec3 pa = vec3(p.xy - a, p.z), ba = vec3(b - a, 0.0); float h = clamp(dot(pa, ba) / dot(ba, ba), 0.0, 1.0), e = abs(2.0 * h - 1.0); float rd = mix(uNeck, uTail, pow(e, 2.2)); dl = s3smin(dl, length(pa - ba * h) - rd, 0.05); }
    return dl; }
  float s3Up(vec3 q) { vec3 p = vec3(q.x, q.y + ${oy.toFixed(4)}, q.z); float d = s3Word(p); for (int i = 0; i < ${ND + 1}; i++) { if (uD[i].y < -1.0) continue; d = min(d, length(p - uD[i].xyz) - uD[i].w); } return d; }
  float s3D(vec3 q) {
    vec3 p = vec3(q.x, q.y + ${oy.toFixed(4)}, q.z); float dl = s3Word(p);
    // the pool: a thick film with a round rim
    vec2 z = vec2(p.x, p.z - ${CZ.toFixed(3)}) / uPool.xy; float a = atan(z.y, z.x), rr = length(z), o = (rr - 1.0 - 0.055 * sin(a * 2.0 + 0.7) - 0.04 * sin(a * 3.0 + 2.1) - 0.02 * sin(a * 5.0 + s3time * 0.3)) * min(uPool.x, uPool.y);
    vec2 w = vec2(o + 0.05, abs(p.y) - uPool.z + 0.05); float dp = min(max(w.x, w.y), 0.0) + length(max(w, 0.0)) - 0.05;
    float d = s3smin(dl, dp, uK.x);
    for (int i = 0; i < ${ND + 1}; i++) { if (uD[i].y < -1.0) continue; d = s3smin(d, length(p - uD[i].xyz) - uD[i].w, min(uK.y, uD[i].w * 1.8)); }
    return d; }
  vec3 s3DN(vec3 p){ vec2 e = vec2(0.0055, -0.0055); return normalize(e.xyy * s3D(p + e.xyy) + e.yyx * s3D(p + e.yyx) + e.yxy * s3D(p + e.yxy) + e.xxx * s3D(p + e.xxx)); }`, { half, mat, cut: true, steps: 130, relax: 0.62, uniforms: { uT: tex.tex, uM: tex.map, uD, uR, uB: BA, uFlow: -0.2, uCrisp: 0, uHead: 1, uNeck: 0.05, uTail: r0 * 0.8, uPool: new THREE.Vector3(PX, PZ, 0.05), uK: new THREE.Vector2(0.3, 0.2), uWave: new THREE.Vector2(0, 0) } });
body.position.y = oy;

// ---- picture
const box = new THREE.Box3(new THREE.Vector3(-HW, 0, -0.1), new THREE.Vector3(HW, g.H + base, 0.1));
frameIn(box, { fill: P ? 0.9 : 0.8, fillH: P ? 0.5 : 0.56, y: P ? (cfg.rows.length > 1 ? 810 : 860) : 480, el: P ? 13 : 10, az: 0, fov: P ? 30 : 26 }, cfg.top);
S.lens.blur = P ? 9 : 8; S.focus([0, 0.3, 0.1]);
S.cam.orbit(16, { from: -11, to: 7, ease: "sineInOut" });
S.cam.dolly(1, { from: 0.8, to: 1, t0: 0, t1: hit, ease: "cubicInOut" }); S.cam.crane(0, { from: 11, to: 0, t0: 0, t1: hit * 1.02, ease: "cubicInOut" }); S.cam.pan([0, 0.26, 0], { t0: 0, t1: hit, ease: "cubicInOut" }); S._cam.target.y -= 0.26;
S.cam.dolly(1, { from: 1, to: 0.94, t0: hit, t1: D, ease: "sineOut" });
return { update(u, t) {
  const U2 = body.uniforms, k = S.clamp((t - rise0) / (hit - rise0), 0, 1), fl = S.ease.cubicInOut(Math.min(1, k * 1.06));
  U2.uFlow.value = k <= 0 ? -0.3 : S.lerp(-0.1, 1.12, fl) + 0.34 * S.smooth(0.88, 1, k); U2.uCrisp.value = S.smooth(0.55, 1.0, k); U2.uHead.value = 1 - S.smooth(0.86, 1, k);
  U2.uK.value.set(S.lerp(0.34, 0.075, S.smooth(0.2, 1, k)), 0.2); const there = S.smooth(arrive, arrive + 0.14, U2.uFlow.value); U2.uB.value.w = BA.w = there > 0 ? br[1][1] + base : -5; BA.y = there > 0 ? br[0][1] + base : -5; U2.uNeck.value = there <= 0 ? 0 : there < 1 && t < hit ? S.lerp(-0.06, r0 * 0.62, there) : t < hit ? S.lerp(r0 * 0.62, 0.004, S.smooth(hit - 0.75, hit, t)) : -0.9 * S.ease.expoOut((t - hit) / 0.5) ;
  U2.uTail.value = t < hit ? S.lerp(-0.06, r0 * 0.8, there) : S.lerp(r0 * 0.8, -0.08, S.ease.cubicInOut(S.clamp((t - hit) / 0.7, 0, 1)));
  const grow = S.smooth(-0.4, rise0 + 0.3, t), give = S.smooth(0.05, 0.9, k); U2.uPool.value.set(PX * (0.8 + 0.2 * grow - 0.03 * give), PZ * (0.86 + 0.14 * grow - 0.02 * give), 0.052 + 0.018 * grow - 0.022 * give);
  [...drops, last].forEach((q, i) => { const s = t - q.t, y0 = 0.04; if (i === ND && t < hit) { uD[i].set(0, -5, 0, 0.01); uR[i].set(q.x, q.z, -1, 0); return; }
    if (s < 0) uD[i].set(q.x, y0 + (i === ND ? last.y - 0.5 * G * (t - hit) ** 2 - y0 : 0.5 * G * s * s - 2.6 * s), q.z, q.r);
    else { const v = 1.15 + 3.2 * q.r, y = -q.r * 0.4 + v * (s - 0.07) - 0.5 * G * (s - 0.07) ** 2; if (s > 0.07 && y > -q.r) uD[i].set(q.x, y, q.z, q.r * 0.62); else uD[i].set(0, -5, 0, 0.01); }
    uR[i].set(q.x, q.z, s, i === ND ? 0.011 : 0.05 * q.r + 0.002); });
  const wv = (t - hit) / 1.5; U2.uWave.value.set(t > hit ? 0.0022 + 0.003 * Math.exp(-(t - hit) * 0.7) : 0.0012, S.lerp(-HW - 0.4, HW + 0.4, ((wv % 1.6) + 1.6) % 1.6 / 1.6));
  S.light.rotate = S.lerp(-14, 16, u);
} };

// ==== fur_type
const P = S.portrait, hit = S.cue("hit", 2.6), D = S.d, T = S.tokens, t0 = S.cue("stroke", hit - 1.25);
const lh = 1.1, rows = cfg.rows, G = S.text(rows.join("\n"), { size: 1, stretch: tallness(rows, 1.4), depth: 0.26, bevel: 0.1, lineHeight: lh, tracking: 0.1, segs: 6, res: 150 }), bx = G.bbox, HW = G.width / 2, HH = G.height;
const cA = cfg.color ? S.hue(cfg.color) : S.hue(T.accent, { l: S.dark ? 0.66 : 0.62 }), cB = cfg.color2 ? S.hue(cfg.color2) : S.hue(T.accent, { shift: 165, l: 0.84, c: 0.11 });

S.rig("auto", { key: { az: -52, el: 44, i: S.dark ? 3.4 : 2.9, size: 5, c: 4300 }, dome: { i: S.dark ? 0.55 : 1.0 } });
S.cfg.poolAt = false; S.ground("mirror", { ...(S.dark ? { refl: 0.32, rough: 0.075 } : { refl: 0.2, rough: 0.2 }), poolSize: 3.6, far: 17 });      // reflections soften with the distance from the word, not from the middle of all objects

const span = [9, -9]; G.chars.forEach((c, k) => { if (k < cfg.first || k > cfg.last) return; c.geometry.computeBoundingBox(); const b = c.geometry.boundingBox, x = c.userData.home.x; span[0] = Math.min(span[0], x + b.min.x); span[1] = Math.max(span[1], x + b.max.x); }); const [xa, xb] = span;      // what the hand strokes

// ---- the body under the fur is thinner than the letter, so that the tips of the hairs draw the outline
const inkOf = (c) => { const f = c.userData.sdf.field, a = []; for (let k = 0; k < f.d.length; k += 3) if (f.d[k] < 0) a.push(-f.d[k]); a.sort((x, y) => x - y); return a[Math.floor(a.length * 0.93)] || 0.06; };
const halfs = G.chars.map(inkOf), inset = halfs.map((q) => S.clamp(q * 0.5, 0.018, 0.045));
// ---- roots: spread over the real surface of the solid letters, by area; pompoms of the same fur lie in front (one of them in the second colour)
const LEN = 0.115, balls = (P ? [[-0.7, 0.9, 0.15, 0], [0.62, 1.55, 0.2, 0], [0.02, 0.62, 0.085, 0], [0.26, 3.5, 0.29, 0]] : [[-0.9, 0.95, 0.12, 0], [1.02, 1.0, 0.16, 0], [0.16, 0.62, 0.07, 0], [-0.5, 2.7, 0.2, 0]]).filter((b, i) => i !== 2 || !/[.,:]/.test(rows.join(""))).map(([x, z, r, c], i) => { const q = P && rows.length === 1 ? S.clamp(HW / 1.05, 1, 1.35) : 1; return { x: x * HW, z: 0.3 + (z - 0.3) * q, r: r * q, i, c }; }), NBALL = balls.length;
const area = [], tris = []; G.chars.forEach((c, ci) => { const g = c.geometry, p = g.attributes.position.array, n = g.attributes.normal.array, ix = g.index.array, o = c.userData.home; let sum = 0; const cum = new Float32Array(ix.length / 3);
  for (let k = 0; k < ix.length; k += 3) { const a = ix[k] * 3, b = ix[k + 1] * 3, d = ix[k + 2] * 3, ux = p[b] - p[a], uy = p[b + 1] - p[a + 1], uz = p[b + 2] - p[a + 2], vx = p[d] - p[a], vy = p[d + 1] - p[a + 1], vz = p[d + 2] - p[a + 2], q = Math.hypot(uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx) / 2, nz = (n[a + 2] + n[b + 2] + n[d + 2]) / 3; sum += q * (nz < -0.6 ? 0.07 : 1); cum[k / 3] = sum; } tris.push({ p, n, ix, o, cum, sum }); area.push(sum); });
const N = cfg.hairs || 280000, NB = Math.round(N * 0.2), total = area.reduce((a, b) => a + b, 0), root = new Float32Array(N * 3), nor = new Float32Array(N * 3), clump = new Float32Array(N * 4), lens = new Float32Array(N * 2), rnd = S.random(3); let h = 0;
tris.forEach((q, qi) => { let tc = 0; const m = qi === tris.length - 1 ? N - NB : Math.round(h + ((N - NB) * q.sum) / total); const cnt = m - h, h0 = h; for (; h < m; h++) { const want = ((h - h0 + rnd()) / cnt) * q.sum; while (tc < q.cum.length - 1 && q.cum[tc] < want) tc++; let u = Math.sqrt(rnd()), v = rnd(); const A = 1 - u, B = u * (1 - v), C = u * v, a = q.ix[tc * 3] * 3, b = q.ix[tc * 3 + 1] * 3, d = q.ix[tc * 3 + 2] * 3; for (let k = 0; k < 3; k++) { root[h * 3 + k] = A * q.p[a + k] + B * q.p[b + k] + C * q.p[d + k] + (k === 0 ? q.o.x : k === 1 ? q.o.y : q.o.z); nor[h * 3 + k] = A * q.n[a + k] + B * q.n[b + k] + C * q.n[d + k]; }
    // how far this hair may reach: towards the nearest neighbour stroke it stops well before the middle of the gap
    const sd = G.chars[qi].userData.sdf, f = sd.field, X = root[h * 3] - q.o.x, Y = root[h * 3 + 1] - q.o.y, at = (x, y) => { const i = S.clamp((x * sd.map.x + sd.map.z) * f.nx - 0.5, 0, f.nx - 1) | 0, j = S.clamp((y * sd.map.y + sd.map.w) * f.ny - 0.5, 0, f.ny - 1) | 0; return f.d[j * f.nx + i]; }, d0 = at(X, Y), e = 0.012; let gx = at(X + e, Y) - at(X - e, Y), gy = at(X, Y + e) - at(X, Y - e); const gl = Math.hypot(gx, gy) || 1; gx /= gl; gy /= gl; let c = 0; for (let w = 0; w < 0.17; w += 0.01) { const v = at(X + gx * (w - d0), Y + gy * (w - d0)); if (v < c - 0.004) break; c = Math.max(c, v); }
    const side = Math.hypot(nor[h * 3], nor[h * 3 + 1]), ins = inset[qi], full = S.clamp(halfs[qi] * 0.95, 0.045, 0.1), out = c > 0.14 ? full : Math.min(full, c * 0.55); for (let k = 0; k < 3; k++) root[h * 3 + k] -= nor[h * 3 + k] * ins; lens[h * 2] = ins + S.lerp(full * 0.72, out, S.smooth(0.25, 0.8, side)); lens[h * 2 + 1] = Math.max(0.012, -d0 + (1 - side) * 0 + ins * side + out); } });
const br2 = balls.reduce((a, b) => a + b.r ** 2, 0), ballOf = new Int8Array(N).fill(-1); balls.forEach((b, i) => { const m = i === balls.length - 1 ? N : Math.round(h + (NB * b.r ** 2) / br2), cnt = m - h, h0 = h; for (; h < m; h++) { const z = 1 - (2 * (h - h0 + 0.5)) / cnt, a = (h - h0) * 2.399963, s = Math.sqrt(1 - z * z); nor[h * 3] = Math.cos(a) * s; nor[h * 3 + 1] = z; nor[h * 3 + 2] = Math.sin(a) * s; for (let k = 0; k < 3; k++) root[h * 3 + k] = nor[h * 3 + k] * b.r * 0.62; lens[h * 2] = b.r * 0.52; lens[h * 2 + 1] = 9; ballOf[h] = i; } });
// tufts: hairs near one centre lean towards it at the tip
{ const cell = S.clamp(Math.min(...halfs) * 0.62, 0.03, 0.05), key = (x, y, z) => ((x + 512) * 1024 + (y + 512)) * 1024 + (z + 512), seeds = new Map(); for (let i = 0; i < N; i++) { const off = ballOf[i] >= 0 ? 100 * (ballOf[i] + 1) : 0, x = root[i * 3] + off, y = root[i * 3 + 1], z = root[i * 3 + 2], cx = Math.floor(x / cell), cy = Math.floor(y / cell), cz = Math.floor(z / cell); let best = 9, bi = 0, bv = [0, 0, 0];
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (let c = -1; c <= 1; c++) { const X = cx + a, Y = cy + b, Z = cz + c, k = key(X % 1024, Y, Z); let s = seeds.get(k); if (!s) { const q = S.random(Math.abs(X * 73856093 ^ Y * 19349663 ^ Z * 83492791) % 1e6); s = [(X + q()) * cell, (Y + q()) * cell, (Z + q()) * cell, q()]; seeds.set(k, s); } const d = Math.hypot(s[0] - x, s[1] - y, s[2] - z); if (d < best) { best = d; bi = s[3]; bv = [s[0] - x, s[1] - y, s[2] - z]; } }
    const nx = nor[i * 3], ny = nor[i * 3 + 1], nz = nor[i * 3 + 2], dn = bv[0] * nx + bv[1] * ny + bv[2] * nz; clump[i * 4] = bv[0] - dn * nx; clump[i * 4 + 1] = bv[1] - dn * ny; clump[i * 4 + 2] = bv[2] - dn * nz; clump[i * 4 + 3] = bi; } }

{ const o = new Uint32Array(N); for (let i = 0; i < N; i++) o[i] = i; for (let i = N - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)), t = o[i]; o[i] = o[j]; o[j] = t; } for (const [a, w] of [[root, 3], [nor, 3], [clump, 4], [lens, 2], [ballOf, 1]]) { const c = a.slice(); for (let i = 0; i < N; i++) for (let k = 0; k < w; k++) a[i * w + k] = c[o[i] * w + k]; } }      // shuffled: a pass that needs less detail draws only the first part

// ---- one hair = a tapered ribbon that always faces the lens
const SEG = 4, geo = new THREE.InstancedBufferGeometry(), pos = [], idx = []; for (let k = 0; k <= SEG; k++) { pos.push(-1, k / SEG, 0, 1, k / SEG, 0); if (k < SEG) idx.push(k * 2, k * 2 + 1, k * 2 + 2, k * 2 + 1, k * 2 + 3, k * 2 + 2); }
geo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(pos), 3)); geo.setAttribute("normal", new THREE.BufferAttribute(new Float32Array(pos.length).fill(0).map((_, i) => (i % 3 === 2 ? 1 : 0)), 3)); geo.setIndex(idx);
geo.setAttribute("aR", new THREE.InstancedBufferAttribute(root, 3)); geo.setAttribute("aN", new THREE.InstancedBufferAttribute(nor, 3)); geo.setAttribute("aC", new THREE.InstancedBufferAttribute(clump, 4));
const kind = new Float32Array(N * 2); for (let i = 0; i < N; i++) { kind[i * 2] = ballOf[i]; kind[i * 2 + 1] = rnd(); } geo.setAttribute("aK", new THREE.InstancedBufferAttribute(kind, 2)); geo.setAttribute("aL", new THREE.InstancedBufferAttribute(lens, 2)); geo.instanceCount = N;
geo.boundingBox = new THREE.Box3(new THREE.Vector3(-HW - 0.15, 0, -0.35), new THREE.Vector3(HW + 0.15, HH + 0.15, 1.6)); geo.boundingSphere = geo.boundingBox.getBoundingSphere(new THREE.Sphere());

const WIDTH = 0.0021, amp = HH * 0.13;
const HAIR = `
  attribute vec3 aR, aN; attribute vec4 aC; attribute vec2 aK, aL; varying vec4 vH; varying vec3 vT, vRn; uniform vec4 uBall[${NBALL}]; uniform mat3 uSpin[${NBALL}]; uniform vec4 uStroke, uGust; uniform float uW;
  float s3path(float x){ return ${(HH * 0.5).toFixed(4)} + uStroke.z * sin(x * ${(Math.PI / Math.max(0.6, HW)).toFixed(4)} + 0.5); }
  void hair(float s, out vec3 P, out vec3 Tn, out vec3 Nn, out float press){
    vec3 R = aR, N = normalize(aN), cl = aC.xyz; float L = aL.x * (0.66 + 0.5 * aK.y) * (0.84 + 0.32 * aC.w); press = 0.0; int bi = int(aK.x + 0.5); vec3 wp = R;
    if (aK.x > -0.5) { mat3 M = uSpin[bi]; R = M * R; N = M * N; cl = M * cl; wp = R + uBall[bi].xyz; }
    // rest: hangs a little, every tuft in its own direction
    vec3 dir = vec3(s3n(wp * 3.1 + 7.0), s3n(wp * 3.1 + 21.0), 0.0) * 0.75 + vec3(0.0, -0.42, 0.0); vec3 w2 = vec3(aC.w * 6.283, aC.w * 17.0, 0.0); dir += 0.35 * vec3(cos(w2.x), sin(w2.x), 0.3 * sin(w2.y));
    // gust: a front that runs from left to right and leaves the fur trembling
    float g = wp.x - uGust.x, gs = g < 0.0 ? exp(g * 1.5) * smoothstep(0.0, -0.10, g) : 0.0; gs *= uGust.y; float fl = s3n(vec3(wp.xy * 3.6 - vec2(s3time * 4.2, 0.0), s3time * 1.7)) * 0.5 + 0.5; dir += vec3(4.2, 0.6 * sin(wp.y * 9.0 + s3time * 11.0), 0.25) * gs * (0.45 + 0.9 * fl);
    dir += 0.10 * vec3(s3n(vec3(wp.xy * 2.0, s3time * 0.8)), s3n(vec3(wp.xy * 2.0 + 9.0, s3time * 0.8)), 0.0);
    // the finger: everything it has passed lies down, away from the middle of its path and along it
    if (aK.x < -0.5 && N.z > -0.2 && uStroke.w > 0.0) { float dy = wp.y - s3path(wp.x) , since = uStroke.x - wp.x, in1 = smoothstep(uStroke.y - 0.05, uStroke.y + 0.03, wp.x); float rf = 0.17; float q = abs(dy) / rf; float pa = smoothstep(0.0, 0.10, since) * in1 * (1.0 - smoothstep(0.72, 1.12, q + 0.12 * (aC.w - 0.5))); press = pa * uStroke.w * mix(1.0, 0.86, smoothstep(0.4, 2.4, since));
      float sg = dy + 0.02 * (aC.w - 0.5) > 0.0 ? 1.0 : -1.0; vec3 lay = vec3(0.9, sg * 1.55, -0.1); dir = mix(dir, lay * 2.3, press); float bow = exp(-pow(abs(since + 0.02) * 9.0, 2.0)) * exp(-q * q * 1.6) * uStroke.w * in1; dir += vec3(1.6, 0.0, -0.4) * bow; press = max(press, bow * 0.8); }
    dir -= N * dot(dir, N); float a = length(dir), be = min(1.42 * a / (0.9 + a), asin(clamp(aL.y * (1.0 + 0.5 * press + 0.8 * min(gs, 1.0)) / L, 0.0, 1.0))); vec3 B = a > 1e-4 ? dir / a : vec3(0.0); 
    float th = be * mix(s, sqrt(s + 1e-4), 0.45); float mid = be * mix(s * 0.5, sqrt(s * 0.45 + 1e-4), 0.45); vec3 along = N * cos(mid) + B * sin(mid); Tn = normalize(N * cos(th) + B * sin(th));
    float tuft = 0.7 * s * s * (1.0 - 0.5 * press); vec3 curl2 = 0.010 * s * vec3(sin(s * 7.0 + aK.y * 40.0), cos(s * 6.0 + aK.y * 71.0), sin(s * 5.0 + aK.y * 23.0)); P = R + along * L * s + cl * tuft + curl2 * L * 7.0; if (aK.x > -0.5) P += uBall[bi].xyz; Nn = N; if (P.y < 0.004) P.y = 0.004 + 0.02 * fract(aK.y * 7.0) * s; }
`;
const um = { uBall: balls.map((b) => new THREE.Vector4(b.x, b.r, b.z, b.c)), uSpin: balls.map(() => new THREE.Matrix3()), uStroke: new THREE.Vector4(-9, -9, amp, 0), uGust: new THREE.Vector4(-9, 0, 0, 0), uW: WIDTH, cA, cB };
const uni = Object.fromEntries(Object.entries(um).map(([k, v]) => [k, { value: v }]));
const VERT = (wide) => `{ vec3 P, Tt, Nn; float pr, s = position.y; hair(s, P, Tt, Nn, pr); vec3 wp = (modelMatrix * vec4(P, 1.0)).xyz, vw = ${wide ? "normalize(vec3(viewMatrix[0].z, viewMatrix[1].z, viewMatrix[2].z))" : "normalize(cameraPosition - wp)"}, sc = cross(Tt, vw), sd = dot(sc, sc) > 1e-10 ? normalize(sc) : vec3(1.0, 0.0, 0.0); float wd = uW * (1.0 - 0.86 * s * s) * (0.75 + 0.5 * aK.y) * (aK.x > -0.5 ? 1.25 : 1.0); transformed = P + sd * position.x * wd; vH = vec4(s, aK.y, max(pr, aK.x > -0.5 ? uBall[int(aK.x + 0.5)].w : 0.0), aC.w); vT = Tt; vRn = Nn; ${wide ? "" : "vS3P = P;"} }`;
const hairMat = lookOf({ color: "#ffffff", roughness: 0.9, specularIntensity: 0, side: THREE.DoubleSide }, { key: "fur", uniforms: uni, vpars: HAIR, vert: VERT(false),
  pars: "varying vec4 vH; varying vec3 vT, vRn; uniform vec3 cA, cB;",
  color: `{ float s = vH.x, r = 0.86 + 0.28 * vH.y; vec3 deep = cA * cA * 0.22, tip = mix(cA, vec3(1.0), 0.2); vec3 a = mix(deep, cA, smoothstep(0.05, 0.62, s)); a = mix(a, tip, smoothstep(0.62, 1.0, s)); vec3 b = mix(cB * cB * 0.35, cB, smoothstep(0.02, 0.42, s)); b = mix(b, mix(cB, vec3(1.0), 0.3), smoothstep(0.7, 1.0, s)); float under = smoothstep(-0.07, 0.07, vH.z - 0.2 - 0.42 * fract(vH.y * 13.7));      // every hair turns on its own: two colours never mix to grey
    vec3 c = mix(a, b, under); c *= r * (0.86 + 0.28 * vH.w); diffuseColor.rgb = c; }`,
  normal: `{ vec3 tv = normalize((viewMatrix * vec4(vT, 0.0)).xyz), nv = normalize((viewMatrix * vec4(vRn, 0.0)).xyz), vv = normalize(vViewPosition), hq = vv - tv * dot(vv, tv), hp = dot(hq, hq) > 1e-8 ? normalize(hq) : nv, hm = mix(nv, hp, 0.38); normal = dot(hm, hm) > 1e-8 ? normalize(hm) : vv; }`,
  post: `{ float s = vH.x, ao = mix(0.16, 1.0, smoothstep(0.0, 0.85, s + 0.22 * vH.z)); float sk = 1.0;
    sk = max(0.0, s3ks);
    vec3 V = normalize(cameraPosition - vS3W), T = normalize(vT), L = s3keyD; float tl = dot(T, L), tv = dot(T, V), sl = sqrt(max(0.0, 1.0 - tl * tl)), sv = sqrt(max(0.0, 1.0 - tv * tv)); float c1 = sl * sv - tl * tv; float sh = 0.10 * (vH.y - 0.5);
    float k1 = pow(clamp(sl * sv - (tl + 0.10 + sh) * (tv), 0.0, 1.0), 46.0), k2 = pow(clamp(sl * sv - (tl - 0.16 + sh) * tv, 0.0, 1.0), 14.0); vec3 kc = s3keyC * sk * smoothstep(0.15, 0.9, s);
    vec3 rim = vec3(0.0); for (int i = 0; i < 2; i++) { vec3 b = i == 0 ? normalize(vec3(0.75, 0.45, -0.75)) : normalize(vec3(-0.7, 0.55, -0.8)); float tb = dot(T, b), w = pow(clamp(dot(-V, b), 0.0, 1.0), 2.0), k = pow(sqrt(max(0.0, 1.0 - tb * tb)), 6.0), gr = pow(max(0.0, 1.0 - abs(dot(normalize(vRn), V))), 2.2); rim += (0.25 + w) * k * gr * vec3(1.0) * (i == 0 ? 1.0 : 0.7); }
    totalDiffuse *= ao; totalSpecular = kc * (k1 * 0.20 * vec3(1.0) + k2 * 0.42 * diffuseColor.rgb) + rim * smoothstep(0.3, 1.0, s) * mix(diffuseColor.rgb, vec3(1.0), 0.35) * 1.5; }`,
  // a quarter of a million hairs: one shadow tap per light sample is enough, the samples average it
  onShader: (sh) => { sh.fragmentShader = sh.fragmentShader.replace("float getShadow( sampler2D shadowMap", `float s3ks = -1.0;
    float getShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowBias, float shadowRadius, vec4 shadowCoord ) { vec3 sc = shadowCoord.xyz / shadowCoord.w; float v = 1.0;
      if (sc.x > 0.0 && sc.x < 1.0 && sc.y > 0.0 && sc.y < 1.0 && sc.z < 1.0) { float a = 6.2831853 * fract(s3ign(gl_FragCoord.xy) + s3i * 0.618034), r = shadowRadius * 0.012 + 0.7 / shadowMapSize.x; vec2 o = vec2(cos(a), sin(a)) * r; sc.z += shadowBias * 1.5; v = 0.5 * (step(sc.z, unpackRGBAToDepth(texture2D(shadowMap, sc.xy + o))) + step(sc.z, unpackRGBAToDepth(texture2D(shadowMap, sc.xy - o * 0.6)))); }
      if (s3ks < 0.0) s3ks = v; return v; }
    float s3oldShadow( sampler2D shadowMap`); } });
{ const dep = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, side: THREE.DoubleSide }); dep.onBeforeCompile = (sh) => { Object.assign(sh.uniforms, uni, { s3time: { value: 0 } }); dep.userData.sh = sh; sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nuniform float s3time;\n" + (hairMat.userData.noise || "") + HAIR).replace("#include <begin_vertex>", "#include <begin_vertex>\n" + VERT(true)); }; hairMat.userData.depSrc = dep; }
const fur = new THREE.Mesh(geo, hairMat); fur.frustumCulled = false; S.scene.add(fur);
G.chars.forEach((c, i) => { const a = c.geometry.attributes, q = a.position.array, m = a.normal.array; for (let k = 0; k < q.length; k++) q[k] -= m[k] * inset[i]; a.position.needsUpdate = true; });
const skin = (c) => lookOf({ color: c.clone().multiply(c).multiplyScalar(0.16), roughness: 1, specularIntensity: 0 }, { key: "fur-skin" }); G.setMaterial(skin(cA));
fur.onBeforeRender = (R, sc, cam) => { const mirror = cam.matrixWorld.elements[13] < 0; geo.instanceCount = mirror ? Math.round(N * 0.3) : N; uni.uW.value = mirror ? WIDTH * 1.7 : WIDTH; };
fur.onBeforeShadow = (R, ob, cam, sh) => { geo.instanceCount = Math.round(N * (sh === S.dome.shadow.camera ? 0.14 : 0.34)); uni.uW.value = WIDTH * (sh === S.dome.shadow.camera ? 2.6 : 1.5); };
const cores = balls.map((b) => S.mesh(new THREE.SphereGeometry(b.r * 0.62, 32, 24), skin(b.c ? cB : cA), {}));

// ---- picture
frameIn(new THREE.Box3(new THREE.Vector3(-HW - 0.08, 0, -0.2), new THREE.Vector3(HW + 0.08, HH + 0.08, 0.2)), { fill: P ? 0.86 : 0.82, fillH: P ? 0.54 : 0.62, y: P ? (rows.length > 1 ? 800 : 830) : 505, el: P ? 9 : 7, fov: P ? 30 : 26 }, cfg.top);
S.lens.blur = P ? 15 : 12; S.focus([0, HH * 0.5, 0.2]);
S.cam.orbit(20, { from: 10, to: -7, ease: "sineInOut" }); S.cam.dolly(1, { from: 1.0, to: 0.92, ease: "sineInOut" });
const spin = new THREE.Matrix4(), ax = new THREE.Vector3();
return { update(u, t) {
  const w2 = t - hit - 1.3, w1 = w2 < 0 ? (t - 0.12) / 1.35 : (w2 % 3.4) / 1.7, gx = S.lerp(-HW - 0.5, HW + 2.6, w1), us = S.ease.sineInOut((t - t0) / (hit - t0)); uni.uGust.value.set(gx, w2 >= 0 ? 0.6 : t < 0.1 ? 0.55 : 1, 0, 0);      // the wind comes back, weaker, while the word stands
   uni.uStroke.value.set(t < t0 ? -9 : S.lerp(xa - 0.12, xb + 0.14, us), xa, amp, t < t0 ? 0 : 1 - 0.38 * S.smooth(hit + 0.4, Math.max(hit + 2, D), t));
  balls.forEach((b, i) => { const w = S.clamp((gx - b.x + 0.35) / 1.6, 0, 1), go = S.ease.quintOut(S.clamp((t - 0.25 - 0.12 * i - (b.x + HW) * 0.22) / 2.1, 0, 1)), dx = (0.34 - 0.05 * i) * go * (P ? 0.8 : 1), x = b.x - 0.2 + dx, a = -dx / (b.r * 0.92); void w; uni.uBall.value[i].set(x, b.r * 0.93, b.z, b.c); spin.makeRotationAxis(ax.set(0.12, 0, 1).normalize(), a); uni.uSpin.value[i].setFromMatrix4(spin); cores[i].position.set(x, b.r * 0.93, b.z); });
  S.light.rotate = S.lerp(-10, 14, u);
} };

// ==== ice_melt
const P = S.portrait, hit = S.cue("hit", 2.8), D = S.d, T = S.tokens, ratio = cfg.ratio, melt0 = 0.35;
const g = wordGrid([cfg.text], { res: 150, pad: 0.16, track: 0.055, stretch: tallness([cfg.text], 1.55) }), soft = g.blur(g.d, 0.006), tex = gridTexture(g, [soft, g.hold()]), H = g.H, HW = g.W / 2, DP = 0.46, BV = Math.min(0.07, g.half * 0.8);
// the top surface of the ice at time t, in heights of the figure: linear in the asked numbers, exact at both ends
const topAt = (t) => H * S.lerp(1, ratio, S.ease.cubicInOut((t - melt0) / (hit - melt0)) * 0.985 + 0.015 * S.smooth(hit - 0.25, hit, t));

// ---- cold light from behind and above, a slate table that runs into the colour of the page
const sky = S.flat("bg"), cold = S.dark ? S.hue("#7fb4e8", { l: 0.74, c: 0.09 }) : S.hue("#6fa3d8", { l: 0.7, c: 0.08 });
S.rig(S.dark ? "dark_stage" : "product", { env: { hor: S.dark ? sky : sky.clone().multiplyScalar(0.7), top: S.dark ? new THREE.Color(0.01, 0.012, 0.016) : sky.clone().multiplyScalar(0.3) }, key: { az: 158, el: 34, i: S.dark ? 3.0 : 3.0, c: 7500, size: 3 }, dome: { i: S.dark ? 0.16 : 0.8 }, amb: S.dark ? 0.3 : 0.4,
  boxes: S.dark ? [{ az: 180, el: 12, w: 62, h: 44, c: cold, i: 2.0, fall: 1.4, soft: 0.3 }, { az: -58, el: 26, w: 16, h: 90, c: 7500, i: 8, fall: 0.3, soft: 0.03 }, { az: 64, el: 22, w: 9, h: 92, c: 9000, i: 6.5, fall: 0.3, soft: 0.03 }, { az: 0, el: 70, w: 70, h: 26, c: 6500, i: 3.2, fall: 0.6, soft: 0.08 }, { az: 152, el: 34, w: 24, h: 60, c: 9000, i: 7, fall: 0.4, soft: 0.05 }, { az: -148, el: 30, w: 9, h: 64, c: S.hue(T.accent, { c: 0.13, l: 0.7 }), i: 2.6, fall: 0.3, soft: 0.05 }]
    : [{ az: 0, el: 0, w: 90, h: 60, flag: 0.6, soft: 0.3 }, { az: 82, el: 0, w: 46, h: 130, flag: 0.93, soft: 0.1 }, { az: -84, el: 0, w: 46, h: 130, flag: 0.93, soft: 0.1 }, { az: -50, el: 34, w: 26, h: 60, c: 7500, i: 6, fall: 0.4, soft: 0.03 }, { az: 58, el: 22, w: 10, h: 90, c: 9000, i: 4, fall: 0.3, soft: 0.03 }, { az: 178, el: 54, w: 100, h: 20, c: 6500, i: 5, fall: 0.4, soft: 0.05 }] });
S.cfg.poolAt = false;
const floor = S.ground("wet", { color: S.dark ? "#14181c" : "#3d454d", refl: 0.95, rough: 0.05, haze: S.transparent ? 0 : 9, shade: [0.6, 0.6] });
const uPud = { value: new THREE.Vector4(0, 0.2, 0.3, 0.2) }, uRing = { value: Array.from({ length: 8 }, () => new THREE.Vector4(0, 0, -1, 0)) };
{ const h = floor.material.userData.s3; h.key += "|slate"; Object.assign(h.uniforms, { uPud, uRing });
  h.pars += `uniform vec4 uPud, uRing[8]; float pudAt(vec2 q){ vec2 z = (q - uPud.xy) / uPud.zw; float a = atan(z.y, z.x); return (length(z) - 1.0 + 0.10 * sin(a * 2.0 + 0.8) + 0.07 * sin(a * 3.0 + 2.6) + 0.10 * s3n(vec3(q * 2.3, 3.0)) + 0.035 * s3n(vec3(q * 7.0, 8.0))) * min(uPud.z, uPud.w); }
    float slate(vec2 q){ float l = s3n(vec3(q * vec2(0.9, 2.4), 1.0)); float st = floor(s3fbm(vec3(q.x * 0.7 + 2.0, 0.0, q.y * 1.7)) * 3.0); return 0.5 * l + 0.9 * (fract(st * 0.381) - 0.5) + 0.35 * s3n(vec3(q * 9.0, 2.0)) + 0.2 * s3n(vec3(q * 34.0, 2.0)) * s3fade(34.0); }`;
  h.bump = "float a = s3fbm(vec3(p.x * 0.7 + 2.0, 0.0, p.z * 1.7)), b = a * 3.0, f = fract(b); return 0.013 * (floor(b) + smoothstep(0.0, 0.5, f)) + 0.011 * s3fbm(vec3(p.x * 2.6, 1.0, p.z * 7.0)) + 0.003 * s3n(vec3(p.x * 13.0, 2.0, p.z * 24.0)) + 0.0016 * s3n(p * 46.0) * s3fade(46.0);";      // slate splits in thin sheets: flat terraces with sharp steps
  h.color = "diffuseColor.rgb *= 1.0 + 0.5 * slate(vS3P.xz);";
  h.out = h.out.replace(/float puddle = gWet > 0\.5 \?[^;]*;/, "float po = pudAt(vS3W.xz), puddle = max(1.0 - smoothstep(-0.012, 0.012, po), 0.24 * smoothstep(-0.1, 0.5, s3fbm(vec3(vS3W.xz * 0.9, 4.0)) + 0.1));")
    .replace("vec2 uv = gl_FragCoord.xy / s3res;", "vec2 uv = gl_FragCoord.xy / s3res; { vec2 rp = vec2(0.0); for (int k = 0; k < 8; k++) { if (uRing[k].z < 0.0) continue; vec2 dv = vS3W.xz - uRing[k].xy; float r = length(dv), q = r - 0.42 * uRing[k].z; rp += dv / max(r, 0.01) * sin(q * 46.0) * exp(-q * q * 130.0) * exp(-1.6 * uRing[k].z) * uRing[k].w; } uv += rp * vec2(0.010, 0.026) * step(po, 0.0); }")
    .replace("* 0.006 * (1.6 - puddle);", "* 0.007 * (1.5 - puddle) + (1.0 - puddle) * vec2(0.008, 0.026) * (fract(floor(s3fbm(vec3(vS3W.x * 0.7 + 2.0, 0.0, vS3W.z * 1.7)) * 3.0) * 0.381) - 0.5);")
    .replace("mix(0.35, 1.0, puddle) : 1.0)", "mix(0.20, 1.0, puddle) : 1.0)")
    .replace("if (gHaze.x > 0.0)", "{ float rim = exp(-pow(abs(po + 0.010) / 0.010, 2.0)); c += rim * (0.10 + 0.55 * s3keyC * 0.12) * mix(0.35, 1.0, smoothstep(-0.4, 0.5, s3n(vec3(vS3W.xz * 3.0, 6.0)))); }\n  if (gHaze.x > 0.0)");
  // laid over other footage there is no stone and no haze: only the shadows, the puddle's mirror picture and its rim
  if (S.transparent) { h.uniforms.gBase.value.setRGB(0, 0, 0); h.out = h.out.replace(/else c = outgoingLight \*[^;]*;/, "else c = vec3(0.0);").replace("mix(0.20, 1.0, puddle) : 1.0)", "step(po, 0.012) * puddle : 1.0)"); if (!h.out.includes("else c = vec3(0.0);")) throw new Error("ice_melt: 地面代码变了，透明导出要重新对一下"); }
  rekey(h); }

// ---- beads of melt water: down the front of the ice (slow, sticking), through the air (free fall), into the puddle
const rr = S.random(4), NB = 9, beads = []; for (let i = 0; i < NB; i++) {
  const birth = S.lerp(-0.5, hit - 0.75, i / (NB - 2)), lastOne = i === NB - 1, t0 = lastOne ? hit - 1.05 : birth, rad = 0.019 + 0.012 * rr(); let x = 0; for (let k = 0; k < 40; k++) { x = (rr() * 2 - 1) * HW * 0.94; { const y1 = topAt(Math.max(0, t0)) - 0.12; if (Math.max(g.at(g.d, x, y1), g.at(g.d, x, y1 + 0.06)) < -0.05) break; } }
  const tr = [], dt = 1 / 60; let y = topAt(Math.max(0, t0)) - 0.10, v = 0, land = 99; for (let k = 0; k < 60 * 9; k++) { const t = t0 + k * dt; tr.push(y); const on = g.at(g.d, x, y) < 0.004; if (on) { v += ((0.24 + 0.16 * S.noise3(t * 1.7, i * 9.1)) * (1 + 0.4 * k * dt) - v) * 0.12; } else v += 4.6 * dt; y -= v * dt; if (y < 0.0 && land > 98) land = t; if (y < -0.2) break; }
  beads.push({ x, t0, tr, land, rad, z: DP / 2 - 0.004 }); }
if (beads[NB - 1].land < 98) { const b = beads[NB - 1], s = hit - b.land; b.t0 += s; b.land = hit; }      // the last drop lands exactly on the cue
const yOf = (b, t) => { const k = (t - b.t0) * 60; if (k < 0 || k >= b.tr.length - 1) return -5; const i = Math.floor(k); return S.lerp(b.tr[i], b.tr[i + 1], k - i); };

// ---- the ice
const uB = Array.from({ length: NB }, () => new THREE.Vector4(0, -5, 0, 0.01)), half = [HW + 0.14, H / 2 + 0.06, DP / 2 + 0.1], oy = half[1] - 0.015;
const PL = Array.from({ length: 6 }, (_, i) => { const a = rr() * 6.28, e = (rr() - 0.5) * 1.2; return new THREE.Vector4(Math.cos(a) * Math.cos(e), Math.sin(e), Math.sin(a) * Math.cos(e), 0); }); PL.forEach((q, i) => { q.w = q.x * S.lerp(-HW, HW, (i + 0.5) / 6) + q.y * (H * (0.15 + 0.6 * rr()) - oy); });
const ice = S.march(`
  float s3D(vec3 q) {
    vec3 p = vec3(q.x, q.y + ${oy.toFixed(4)}, q.z); vec2 uv = p.xy * uM.xy + uM.zw, uc = clamp(uv, 0.004, 0.996);
    float w0 = smoothstep(uTop.x - 0.42, uTop.x, p.y), d2 = 0.0; vec2 tx = textureLod(uT, uc, 0.0).rg; d2 = tx.x + length((uv - uc) / uM.xy);
    d2 += uTop.y * (0.004 + 0.030 * w0) + uTop.y * 0.010 * s3n(vec3(p.xy * 5.0, 2.0)) - 0.012 * uTop.y * (1.0 - smoothstep(0.0, 0.06, p.y));      // thinner towards the top, a small foot at the bottom
    vec2 w = vec2(d2 + ${BV.toFixed(4)}, abs(p.z) - ${(DP / 2).toFixed(4)} + ${BV.toFixed(4)} + uTop.y * 0.045 * w0); float d = min(max(w.x, w.y), 0.0) + length(max(w, 0.0)) - ${BV.toFixed(4)};
    float sag = uTop.y * (0.030 - 0.030 * cos(p.x * ${(Math.PI * 2 / Math.max(0.5, HW)).toFixed(3)} + 0.6) + 0.55 * p.z * p.z), c = p.y + tx.y + 0.07 * smoothstep(0.004, 0.05, tx.y) - uTop.x + sag; float k = 0.004 + 0.11 * uTop.y, h = max(k - abs(d - c), 0.0) / k; d = max(d, c) + h * h * k * 0.25;      // rounded where the top was
    for (int i = 0; i < ${NB}; i++) { vec4 b = uB[i]; if (b.y < -1.0) continue; vec3 v = p - b.xyz; v.y *= v.y > 0.0 ? 0.62 : 1.0; d = s3smin(d, length(v) - b.w, 0.022); }
    return d; }`, { half, steps: 90, relax: 0.8, uniforms: { uT: tex.tex, uM: tex.map, uTop: new THREE.Vector2(H * 1.2, 0), uB, uPl: PL },
  mat: S.mat.glass({ ior: 1.31, disp: 0.012, color: S.dark ? "#d3e9f7" : "#bfdcee", thickness: 1.0, density: 0.9, rough: 0.02, bounces: 4, shadow: 0.35 }) });
ice.position.y = oy;
{ const h = ice.material.userData.s3; h.key += "|ice8";
  h.bump = "float w = 0.0046 * s3n(p * 4.3) + 0.0016 * s3n(p * 11.0); float run = s3n(vec3(p.x * 26.0, p.y * 2.6 + s3time * 1.1, p.z * 26.0)); return w + uTop.y * 0.0022 * run;";
  h.post = h.post + `
  {      // what is frozen inside: a milky heart, strings of bubbles, sheets of fracture that flash when they meet a lamp
    vec3 V = normalize(vS3W - cameraPosition), N = inverseTransformDirection(normal, viewMatrix), r = refract(V, N, 1.0 / 1.31), q0 = s3mP; float milk = 0.0, bub = 0.0; vec3 fl = vec3(0.0); float jit = s3rnd(21.0).x, st = 0.034; float seen = 1.0;
    for (int k = 0; k < 13; k++) { vec3 q = q0 + r * st * (float(k) + jit); float d = -s3D(q); if (d < 0.0) { if (k > 1) break; continue; } float heart = smoothstep(${(g.half * 0.35).toFixed(4)}, ${(g.half * 0.95).toFixed(4)}, d); float cl = smoothstep(-0.25, 0.55, s3fbm(vec3(q.x * 3.0, q.y * 1.7, q.z * 5.0) + 3.0));
      milk += heart * cl * 0.115; }
    for (int k = 0; k < 9; k++) { vec3 q = q0 + r * 0.036 * (float(k) + 0.5), g = vec3(26.0, 13.0, 26.0), c = floor(q * g); if (s3D(q) > -0.012) continue; vec3 hs = s3h3(c + 11.0); if (hs.x > 0.30) continue; vec3 ce = (c + 0.3 + 0.4 * s3h3(c + 5.0)) / g, m = q - ce; m -= r * dot(m, r); float rad = 0.0035 + 0.008 * hs.y * hs.y, e = length(m) / rad; bub += (1.0 - smoothstep(0.85, 1.0, e)) * (0.18 + 0.82 * smoothstep(0.45, 0.95, e)) * 0.5; }
    for (int i = 0; i < 6; i++) { vec3 n = uPl[i].xyz; float dn = dot(r, n); if (abs(dn) < 0.03) continue; float t = (uPl[i].w + 0.05 * s3n(q0 * 3.0 + float(i) * 7.0) - dot(q0, n)) / dn; if (t < 0.0 || t > 0.62) continue; vec3 q = q0 + r * t; if (s3D(q) > -0.006) continue; float m = smoothstep(0.02, 0.35, s3n(q * 3.4 + float(i) * 13.0) + 0.12); if (m <= 0.0) continue; vec3 nn = normalize(n + 0.22 * vec3(s3n(q * 11.0), s3n(q * 11.0 + 5.0), s3n(q * 11.0 + 9.0))); float vein = pow(max(0.0, 1.0 - abs(s3n(q * 14.0 + float(i)))), 7.0); vec3 rf = reflect(r, nn); fl += 1.8 * m * (min(s3EnvAt(rf, 0.12), vec3(9.0)) * (0.10 + 0.55 * pow(max(0.0, 1.0 - abs(dot(r, nn))), 3.0)) + s3EnvAt(vec3(0.0, 1.0, 0.0), 0.8) * vein * 0.20); }
    vec3 amb = s3EnvAt(N, 0.9) * 0.55 + s3EnvAt(vec3(0.0, 0.7, -0.7), 0.7) * 0.75 + s3keyC * 0.045; milk = clamp(milk, 0.0, 0.82); totalDiffuse = mix(totalDiffuse, amb * vec3(0.93, 0.98, 1.03), milk) + fl * (1.0 - 0.5 * milk) + min(bub, 1.0) * amb * 1.3;
  }`; rekey(h); }

// ---- a steel scale beside it: its marks are the two numbers
const sx = HW + (P ? 0.115 : 0.24), rule = S.mesh(S.rbox(0.045, H, 0.012, 0.004, 2), lookOf({ color: S.dark ? "#dfe5ea" : "#20262c", roughness: 0.45 }, { key: "rule" }), { pos: [sx, H / 2, 0] });
const ticks = S.instances(new THREE.BoxGeometry(1, 1, 1), lookOf({ color: S.dark ? "#15181c" : "#e8edf1", roughness: 0.6 }, { key: "tick" }), 41, (i, o) => { const big = i % 10 === 0, w = big ? 0.034 : i % 5 === 0 ? 0.024 : 0.014; o.pos.set(sx + 0.0225 - w / 2, 0.003 + (H - 0.006) * (i / 40), 0.0065); o.scale.set(w, big ? 0.005 : 0.003, 0.002); });
const mark = S.mesh(new THREE.BoxGeometry(P ? 0.15 : 0.18, 0.011, 0.02), S.mat.accent(), { pos: [sx, H, 0.012] }); void ticks; void rule;
const LS = P ? 46 : 38, up = ratio < 0.82;
S.label(cfg.fromText, { at: [sx, H, 0], dx: P ? 34 : up ? 0 : 16, dy: -LS * 0.85, size: LS, anchor: P || !up ? "right" : "center" });
if (P && up) S.label(cfg.toText, { at: [sx, H * ratio, 0], dx: 34, dy: LS * (up ? -0.8 : 0.85), size: LS, anchor: "right", color: "var(--accent)", opacity: (t) => S.smooth(hit - 0.05, hit + 0.18, t) });

// ---- behind: one pool of cold light on the back wall, exactly the page colour at its edges; two tubes for the ice to bend; chips of ice near the lens
let wall = null;
{ const c = document.createElement("canvas"); c.width = 512; c.height = 512; const x = c.getContext("2d"), css = (q, a) => { const h = q.getHexString(); return `rgba(${[0, 2, 4].map((k) => parseInt(h.slice(k, k + 2), 16)).join(",")},${a})`; }; x.fillStyle = css(T.bg, 1); x.fillRect(0, 0, 512, 512);
  const hot = S.dark ? S.hue("#a9d2f5", { l: 0.86, c: 0.06 }) : S.hue("#4f7fae", { l: 0.52, c: 0.07 }), q = S.dark ? x.createRadialGradient(256, 330, 0, 256, 330, 180) : x.createLinearGradient(0, 392, 0, P ? 214 : 232);      // a light page gets a cold horizon over the whole width: clear ice needs something darker behind it
  (S.dark ? [[0, hot, 0.95], [0.2, hot, 0.62], [0.45, cold, 0.26], [0.75, cold, 0.06], [1, cold, 0]] : [[0, hot, 0.9], [0.2, hot, 0.74], [0.42, hot, 0.46], [0.7, hot, 0.14], [0.88, hot, 0.03], [1, hot, 0]]).forEach(([k, h, a]) => q.addColorStop(k, css(h, a))); x.fillStyle = q; x.fillRect(0, 0, 512, 512);
  const tx = S.own(new THREE.CanvasTexture(c)); tx.colorSpace = THREE.SRGBColorSpace; const R = H * (P ? 6.4 : 5.6), geo = new THREE.PlaneGeometry(R * 7, R * 3); { const uv = geo.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, (uv.getX(i) - 0.5) * 7 + 0.5, (uv.getY(i) - 0.5) * 3 + 0.5); } const m = wall = S.mesh(geo, S.mat.screen(tx, { gain: 1 }), { pos: [0, H * 0.62 + R * (330 / 512 - 0.5), -3.2] }); m.userData.noShadow = true; m.renderOrder = -5; m.visible = !S.transparent; }
const tubes = [[-0.5, S.dark ? 3.2 : 1.8], [0.42, S.dark ? 2.4 : 1.6]].map(([x, w], i) => { const m = S.mesh(new THREE.CapsuleGeometry(0.018, H * (P ? 0.76 : 1.1), 8, 16), S.mat.neon({ color: i ? T.accent : cold, power: w }), { pos: [x * (HW + 0.3), H * (P ? 0.42 : 0.6), -1.7 - i * 0.35] }); m.userData.noShadow = true;
  m.onBeforeRender = () => { const seen = ice.material !== ice.userData.s3m; m.material.colorWrite = m.material.depthWrite = seen; };      // only in the picture that the ice bends (there the engine gives the ice a stand-in material), never in front of the camera
  return m; });
(P ? [[-0.72, 2.75, 0.17], [0.62, 3.35, 0.21], [-0.30, 4.05, 0.15], [0.42, 1.5, 0.06], [-0.62, 1.15, 0.05]] : [[-0.95, 1.7, 0.11], [0.45, 2.2, 0.09], [1.35, 1.2, 0.07], [-0.3, 1.0, 0.045]]).forEach(([x, z, q], i) => { const hf = [q * (1.1 + 0.3 * rr()), q * (0.55 + 0.2 * rr()), q * (0.8 + 0.4 * rr())], m = S.mesh(S.rbox(hf[0] * 2, hf[1] * 2, hf[2] * 2, q * 0.5, 6), S.mat.ice({ sdf: "box", half: hf, r: q * 0.5, bounces: 3, thickness: 0.6, color: S.dark ? "#d3e9f7" : "#b9d8eb" }), { pos: [x * (P ? HW * 1.2 : HW), hf[1] - 0.004, z] }); m.rotation.y = rr() * 3; });

// ---- picture
const box = new THREE.Box3(new THREE.Vector3(-HW, 0, -DP / 2), new THREE.Vector3(sx + 0.1, H, DP / 2));
const yC = frameIn(box, P ? { fill: 0.92, fillH: 0.42, y: 800, el: 6.5, az: 0, fov: 38 } : { fill: 0.57, fillH: 0.62, x: 0.5, y: 520, el: 7, az: 0, fov: 26 }, cfg.top ? cfg.top + 46 : 0); const sh0 = S.shift[0], xs = P ? 0 : 0.35;      // wide frame: it stands in the middle and makes room for the new number
// ---- the new number is a thing in the room too: it comes up out of the melt water, which mirrors it. In a tall frame it takes the place the ice has left, in a wide one it stands at its mark on the scale
const ppu = (P ? 1920 : 1080) / (2 * S._cam.dist * Math.tan((S._cam.fov / 2) * S.DEG)), top0 = P ? Math.max(230, (cfg.top || 0) + 34) : 150, iceTop = yC + (H / 2 - H * ratio) * ppu, flat = lookOf({ color: "#000000", roughness: 1, emissive: S.flat("fg"), emissiveIntensity: 1 }, { key: "ice-number", uniforms: { cE: S.dark ? S.hue("#a9d2f5", { l: 0.86, c: 0.09 }) : S.hue("#4f7fae", { l: 0.62, c: 0.1 }), cF: S.flat("fg") }, pars: "uniform vec3 cE, cF;", post: "{ float f = abs(inverseTransformDirection(normal, viewMatrix).z), g = smoothstep(0.985, 0.6, f); totalEmissiveRadiance = mix(cF, cE * 1.5, g); }" });
const news = S.add(new THREE.Group()), nA = S.text(cfg.num || cfg.toText, { size: 1, depth: 0.04, bevel: 0.013, segs: 2, parent: news }), nB = cfg.unit ? S.text(cfg.unit, { size: 0.42, depth: 0.04, bevel: 0.008, segs: 2, parent: news }) : null; nA.setMaterial(flat); if (nB) { nB.setMaterial(flat); nB.position.x = nA.width / 2 + 0.08 + nB.width / 2; }
const nR = sx - 158 / ppu, nW = nA.width + (nB ? 0.08 + nB.width : 0), nH = nA.height, nk = P ? Math.min((nR + HW) / nW, 330 / ppu / nH, (iceTop - 46 - top0) / ppu / nH) : Math.min(530 / ppu / nW, 210 / ppu / nH), nz = P ? -DP / 2 - 0.3 : 0.05;
news.scale.setScalar(nk); const nx = P ? (nR - HW) / 2 - ((nW - nA.width) / 2) * nk : sx + 0.16 + (nA.width / 2) * nk, ny = P ? H * ratio + 50 / ppu : Math.max(0.02, H * ratio - (nH * nk) / 2); news.traverse((o) => (o.userData.noShadow = true));
S.lens.blur = P ? 12 : 11; S.focus([0, H * 0.3, DP / 2]);
S.cam.orbit(18, { from: -12, to: 7, ease: "sineInOut" }); S.cam.dolly(1, { from: 1.04, to: 0.95, ease: "sineInOut" }); S.cam.crane(0, { from: 4, to: -1.5, t0: 0, t1: hit + 0.4, ease: "sineInOut" });
return { update(u, t) {
  const top = topAt(t), m = S.smooth(melt0 - 0.3, melt0 + 0.9, t), U2 = ice.uniforms; U2.uTop.value.set(t < melt0 - 0.3 ? H * 1.02 : S.lerp(H * 1.02, top, m), m);
  const gone = (1 - top / H) / Math.max(0.05, 1 - ratio), gr = Math.sqrt(0.12 + 0.88 * gone); const wide = S.lerp(0.6, 1, 1 - ratio); if (P) uPud.value.set(0.05, S.lerp(0.25, 2.0 * wide, gr), (HW + 0.42) * S.lerp(0.72, 1.3, gr), S.lerp(0.5, 2.5 * wide, gr)); else uPud.value.set(S.lerp(0.05, 0.75, gr), 0.16 + 0.44 * gr, HW * S.lerp(1.02, 1.45, gr) + 0.3, S.lerp(0.3, 1.1 * wide, gr));
  beads.forEach((b, i) => { const y = yOf(b, t); { const q = b.rad * (1 - S.smooth(top - 0.13, top - 0.06, y)); uB[i].set(b.x, q < 0.003 ? -5 : y, b.z, q); } if (i < 8 || i === NB - 1) { const j = i === NB - 1 ? 7 : i % 7, s = t - b.land; if (i !== 7 && (s >= 0 || uRing.value[j].z < 0 || true)) uRing.value[j].set(b.x, b.z, s, i === NB - 1 ? 1.6 : 0.8); } });
  mark.position.y = Math.min(H, top); { const k = S.ease.sineInOut(S.clamp(t / hit, 0, 1)); tubes.forEach((q, i) => (q.position.x = (i ? 1 : -1) * S.lerp(i ? 0.42 : 0.5, P ? 1.5 : i ? 0.56 : 1.3, k) * (HW + 0.3))); }
  { const k = 1 - Math.pow(1 - S.clamp((t - hit + 0.06) / 0.85, 0, 1), 4), e = t - hit - 0.3; news.visible = t > hit - 0.08; news.position.set(nx, S.lerp(-nH * nk - 0.03, ny, k) + (e > 0 ? 0.008 * Math.sin(e * 2.1) * S.smooth(0, 0.8, e) : 0), nz); }
  const az = S.lerp(-12, 7, S.ease.sineInOut(u)); wall.position.x = -3.2 * Math.tan(az * S.DEG) * 0.8; S.light.rotate = S.lerp(-10, 12, u); S.shift[0] = sh0 - xs * S.ease.cubicInOut(S.clamp((t - hit + 1.5) / 1.6, 0, 1));
} };

// ==== neon_tube
const P = S.portrait, hit = S.cue("hit", 2.4), D = S.d, T = S.tokens, R = 0.0175, WZ = -0.13, rnd = S.random(9);      // R = tube radius, WZ = the wall behind the tubes
const cA = S.hue(cfg.colors[0] || T.accent, { l: 0.68, c: 0.22 }), cB = S.hue(cfg.colors[1] || T.accent, cfg.colors[1] ? { l: 0.78, c: 0.16 } : { shift: 165, l: 0.8, c: 0.15 }), KIND = { brick: 0, tile: 1, concrete: 2 }[cfg.surface] ?? 0;
const g = wordGrid(cfg.rows, { res: 170, pad: 0.45, lineHeight: 1.12, track: /[\u2e80-\uffff]/.test(cfg.rows[0]) ? 0.10 : 0.075, stretch: tallness(cfg.rows, 1.35) }), HW = g.W / 2, H = g.H, sub = cfg.sub || "";
const lift = P ? (sub ? 0.68 : 0.40) : sub ? 0.56 : 0.30;      // how high above the floor the word hangs

// ---- the tubes: the outline of the letters, a little inside, traced on the grid, rounded like bent glass, opened where the electrodes sit
const iso = -S.clamp(g.half * 0.26, 0.006, 0.026), F = g.blur(g.d, 0.008), loops = [];
{ const { nx, ny, h } = g, seg = new Map(), at = (i, j) => F[j * nx + i] - iso, key = (a, i, j) => a * 4e6 + j * nx + i, pt = new Map();
  const cut = (a, i, j) => { const k = key(a, i, j); if (!pt.has(k)) { const p = at(i, j), q = a ? at(i, j + 1) : at(i + 1, j), u = p / (p - q); pt.set(k, [g.x0 + (i + (a ? 0 : u)) * h, g.y0 + (j + (a ? u : 0)) * h]); } return k; };
  const link = (a, b) => { (seg.get(a) || seg.set(a, []).get(a)).push(b); (seg.get(b) || seg.set(b, []).get(b)).push(a); };
  for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) { const c = (at(i, j) < 0 ? 1 : 0) | (at(i + 1, j) < 0 ? 2 : 0) | (at(i + 1, j + 1) < 0 ? 4 : 0) | (at(i, j + 1) < 0 ? 8 : 0); if (!c || c === 15) continue; const e = [() => cut(0, i, j), () => cut(1, i + 1, j), () => cut(0, i, j + 1), () => cut(1, i, j)], t = { 1: [3, 0], 2: [0, 1], 3: [3, 1], 4: [1, 2], 5: [3, 0, 1, 2], 6: [0, 2], 7: [3, 2], 8: [2, 3], 9: [2, 0], 10: [0, 1, 2, 3], 11: [2, 1], 12: [1, 3], 13: [1, 0], 14: [0, 3] }[c]; for (let k = 0; k < t.length; k += 2) link(e[t[k]](), e[t[k + 1]]()); }
  const used = new Set(); for (const s0 of seg.keys()) { if (used.has(s0)) continue; let a = s0, prev = -1; const L = []; for (;;) { used.add(a); L.push(pt.get(a)); const n = seg.get(a).find((q) => q !== prev && !used.has(q)); if (n === undefined) break; prev = a; a = n; } if (L.length > 24) loops.push(L); } }
const resample = (L, st) => { const n0 = L.length, cum = [0]; for (let i = 1; i <= n0; i++) { const a = L[i - 1], b = L[i % n0]; cum.push(cum[i - 1] + Math.hypot(a[0] - b[0], a[1] - b[1])); } const len = cum[n0], n = Math.max(12, Math.round(len / st)), o = []; let k = 0; for (let i = 0; i < n; i++) { const s = (i / n) * len; while (cum[k + 1] < s) k++; const u = (s - cum[k]) / Math.max(1e-9, cum[k + 1] - cum[k]), a = L[k], b = L[(k + 1) % n0]; o.push([S.lerp(a[0], b[0], u), S.lerp(a[1], b[1], u)]); } return { o, len }; };
const ST = 0.0125, tubes = []; loops.forEach((L) => { const q = resample(L, ST); if (q.len < 0.22) return; let o = q.o; for (let it = 0; it < 5; it++) o = o.map((p, i) => { const a = o[(i + o.length - 1) % o.length], b = o[(i + 1) % o.length]; return [p[0] * 0.5 + (a[0] + b[0]) * 0.25, p[1] * 0.5 + (a[1] + b[1]) * 0.25]; });
  let c = 0, best = 9; o.forEach((p, i) => { const n = o.length, a = o[(i + n - 4) % n], b = o[(i + 4) % n], bend = 1 - Math.abs((b[0] - a[0]) / Math.max(1e-6, Math.hypot(b[0] - a[0], b[1] - a[1]))), v = p[1] * 0.35 + bend * 0.5; if (v < best) { best = v; c = i; } });      // the ends sit on a straight, low, level piece
  const gap = Math.min(5, Math.floor(o.length * 0.06)), n = o.length - gap, pts = []; for (let i = 0; i <= n; i++) { const p = o[(c + Math.ceil(gap / 2) + i) % o.length]; pts.push([p[0], p[1], 0]); } tubes.push({ pts, len: n * ST }); });
{ const line = (q) => Math.round((Math.min(...q.pts.map((p) => p[1])) + Math.max(...q.pts.map((p) => p[1]))) / 2 > 1.06 ? 0 : cfg.rows.length > 1 ? 1 : 0); tubes.sort((a, b) => line(a) - line(b) || a.pts[0][0] - b.pts[0][0]); }
// ---- glass: a round section swept along; at both ends the tube turns back to the wall. aT = [way along the tube 0…1, which tube, black paint 0/1]
const pos = [], nor = [], aT = [], idx = [], V3 = (a) => new THREE.Vector3(...a), RS = 12, caps = [], props = []; const sweep = (pts, rad, tag) => { const n = pts.length, P3 = pts.map(V3), base0 = pos.length / 3; let N = new THREE.Vector3(0, 0, 1); for (let i = 0; i < n; i++) { const t = P3[Math.min(n - 1, i + 1)].clone().sub(P3[Math.max(0, i - 1)]).normalize(); N.sub(t.clone().multiplyScalar(N.dot(t))); if (N.lengthSq() < 1e-6) N.set(0, 1, 0).sub(t.clone().multiplyScalar(t.y)); N.normalize(); const B = t.clone().cross(N), w = tag(i, n), r = rad * (w[3] || 1); for (let k = 0; k <= RS; k++) { const a = (k / RS) * Math.PI * 2, c = Math.cos(a), s = Math.sin(a), x = N.x * c + B.x * s, y = N.y * c + B.y * s, z = N.z * c + B.z * s; pos.push(P3[i].x + x * r, P3[i].y + y * r, P3[i].z + z * r); nor.push(x, y, z); aT.push(w[0], w[1], w[2]); } if (i) for (let k = 0; k < RS; k++) { const a = base0 + (i - 1) * (RS + 1) + k, b = a + RS + 1; idx.push(a, a + 1, b, b, a + 1, b + 1); } } };
tubes.forEach((tb, id) => { const q = tb.pts, n = q.length, end = (a, b) => { const d = [a[0] - b[0], a[1] - b[1]], l = Math.hypot(...d) || 1, o = []; for (let k = 1; k <= 7; k++) { const f = (k / 7) * Math.PI / 2, r = 0.03; o.push([a[0] + (d[0] / l) * r * Math.sin(f), a[1] + (d[1] / l) * r * Math.sin(f), -r * (1 - Math.cos(f))]); } const e = o[6]; o.push([e[0], e[1], -0.062]); return o; };
  const A = end(q[0], q[2]).reverse(), B = end(q[n - 1], q[n - 3]), all = [...A, ...q, ...B], m = A.length; sweep(all, R, (i) => { const u = S.clamp((i - m) / (n - 1), 0, 1), far = Math.min(i, all.length - 1 - i); return [u, id, far < 6 ? 1 : 0]; }); caps.push(A[0], B[B.length - 1]);
  const step = Math.max(9, Math.round(0.42 / ST)); for (let i = Math.round(step * 0.6); i < n - 6; i += step) props.push(q[i]); });
const geo = S.own(new THREE.BufferGeometry()); geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute("normal", new THREE.Float32BufferAttribute(nor, 3)); geo.setAttribute("aT", new THREE.Float32BufferAttribute(aT, 3)); geo.setIndex(idx);
// how bright the gas is at a point of a tube: x = way along, y = number of the tube. Two starts that fail near the electrodes, then it runs through from both ends, too bright for a moment, and hums
const NT = tubes.length, uS = { uHit: { value: hit }, uCA: { value: cA }, uCB: { value: cB } }, GAS = `uniform float uHit; uniform vec3 uCA, uCB; float h1(float x){ return fract(sin(x * 91.7) * 43758.5); }
  float gas(vec2 q, float t){ float e = 1.0 - abs(q.x * 2.0 - 1.0), k = h1(q.y + 3.0), n = 0.5 + 0.5 * s3n(vec3(q.x * 26.0 + t * 9.0, q.y * 7.0, t * 14.0)); float a = t - uHit + 1.45 - 0.10 * k, b = t - uHit + 0.72 - 0.08 * k, c = t - uHit + 0.20 - 0.16 * k; float v = 0.0;
    v += step(0.0, a) * exp(-a * 11.0) * (1.0 - smoothstep(0.10, 0.22, e + 0.10 * (n - 0.5))) * 0.8;      // first start: only the ends glow
    v += step(0.0, b) * (step(b, 0.07) + step(0.12, b) * step(b, 0.21) * 0.7) * (1.0 - smoothstep(0.30, 0.55, e + 0.35 * (n - 0.5))) * (0.35 + 0.75 * n);      // second: a restless thread half way in
    float run = smoothstep(0.0, 1.0, c / 0.22) * 1.25, on = step(0.0, c) * (1.0 - smoothstep(run - 0.12, run + 0.01, e)); v = max(v * 0.9, on * (1.0 + 0.75 * exp(-max(0.0, c - 0.16) * 7.0)));
    float hum = 1.0 + 0.022 * sin(t * 43.0 + k * 6.0) + 0.03 * s3n(vec3(t * 5.0, k * 9.0, 1.0)); float w = t - uHit - 1.25; if (k > 0.72) hum *= 1.0 - 0.55 * step(0.0, w) * (step(w, 0.05) + step(0.11, w) * step(w, 0.15));      // one tube hesitates once more
    return v * hum; }`;
const lampAt = (u, id, t) => { const h1 = (x) => { const v = Math.sin(x * 91.7) * 43758.5; return v - Math.floor(v); }, e = 1 - Math.abs(u * 2 - 1), k = h1(id + 3), a = t - hit + 1.45 - 0.1 * k, b = t - hit + 0.72 - 0.08 * k, c = t - hit + 0.2 - 0.16 * k; let v = 0; if (a >= 0) v += Math.exp(-a * 11) * (1 - S.smooth(0.1, 0.22, e)) * 0.8; if (b >= 0 && (b < 0.07 || (b > 0.12 && b < 0.21))) v += (b < 0.07 ? 1 : 0.7) * (1 - S.smooth(0.3, 0.55, e)) * 0.7; if (c >= 0) { const r = S.smooth(0, 1, c / 0.22) * 1.25; v = Math.max(v, (1 - S.smooth(r - 0.12, r + 0.01, e)) * (1 + 0.75 * Math.exp(-Math.max(0, c - 0.16) * 7))); } const w = t - hit - 1.25; if (k > 0.72 && w >= 0 && (w < 0.05 || (w > 0.11 && w < 0.15))) v *= 0.45; return v; };
const glass = lookOf({ color: "#c3c8cc", roughness: 0.13, clearcoat: 1, clearcoatRoughness: 0.05 }, { key: "neon-tube", uniforms: uS, vpars: "attribute vec3 aT; varying vec3 vT;", vert: "vT = aT;", pars: GAS + " varying vec3 vT;", color: "diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.012), smoothstep(0.35, 0.65, vT.z));", rough: "roughnessFactor = mix(roughnessFactor, 0.42, step(0.5, vT.z));",
  post: "{ float nv = clamp(dot(normalize(vNormal), normalize(vViewPosition)), 0.0, 1.0), v = gas(vT.xy, s3time) * (1.0 - smoothstep(0.35, 0.65, vT.z)); vec3 c = uCA / max(uCA.r, max(uCA.g, uCA.b)); c = mix(c, vec3(1.0), 0.02); float hot = pow(smoothstep(0.25, 1.0, nv), 1.6); totalEmissiveRadiance += v * mix(c * 1.35, c * 1.9 + vec3(0.62), hot * clamp(v, 0.0, 1.0)); }" });
const sign = S.add(new THREE.Group()); sign.position.y = lift; { const m = S.mesh(geo, glass, { parent: sign }); m.castShadow = true; }
// electrodes, clips, the high-voltage cable from tube to tube and down the wall
const steel = S.mat.steel_brushed({ rough: 0.3 }), rubber = lookOf({ color: "#0b0b0c", roughness: 0.55 }, { key: "rubber" });
S.instances(new THREE.CylinderGeometry(R * 1.35, R * 1.35, 0.052, 16).rotateX(Math.PI / 2), rubber, caps.length, (i, o) => o.pos.set(caps[i][0], caps[i][1] + lift, WZ + 0.045));
S.instances(new THREE.CylinderGeometry(0.0055, 0.0075, -WZ, 10).rotateX(Math.PI / 2), lookOf({ color: "#cfd6da", roughness: 0.12, clearcoat: 1 }, { key: "post" }), props.length, (i, o) => o.pos.set(props[i][0], props[i][1] + lift, WZ / 2 - 0.004));
S.instances(new THREE.TorusGeometry(R * 1.12, 0.0036, 8, 20), steel, props.length, (i, o) => { o.pos.set(props[i][0], props[i][1] + lift, 0); o.rot.set(0, Math.PI / 2, 0); });
{ const line = (a, b, sag, r) => { const c = new THREE.QuadraticBezierCurve3(V3(a), V3([(a[0] + b[0]) / 2, Math.min(a[1], b[1]) - sag, WZ + 0.03]), V3(b)); S.mesh(new THREE.TubeGeometry(c, 20, r, 8), rubber); }; for (let i = 0; i + 1 < tubes.length; i++) { const a = caps[i * 2 + 1], b = caps[i * 2 + 2]; line([a[0], a[1] + lift, WZ + 0.022], [b[0], b[1] + lift, WZ + 0.022], 0.05 + 0.05 * rnd(), 0.0085); }
  const e = caps[caps.length - 1], x1 = Math.min(HW + 0.24, e[0] + 0.5); const c = new THREE.CatmullRomCurve3([[e[0], e[1] + lift, WZ + 0.02], [e[0] + 0.05, e[1] + lift - 0.1, WZ + 0.03], [x1 - 0.06, lift - 0.16, WZ + 0.02], [x1, lift - 0.3, WZ + 0.02], [x1 + 0.01, 0.02, WZ + 0.02]].map(V3)); S.mesh(new THREE.TubeGeometry(c, 60, 0.012, 8), rubber); }

// ---- the second line: letters cut from milky acrylic with a lamp inside
let subM = null, subW = 0; if (sub) { const w = S.text(sub, { size: 1, depth: 0.06, bevel: 0.012, segs: 3, tracking: 0.08 }), k = Math.min((P ? 0.3 : 0.24), (HW * 1.9) / w.width); w.scale.setScalar(k); w.position.set(0, lift - (P ? 0.2 : 0.16) - w.height * k, WZ + 0.05); subM = lookOf({ color: "#c9ccd0", roughness: 0.4, emissive: cB.clone().multiplyScalar(1 / Math.max(cB.r, cB.g, cB.b)), emissiveIntensity: 0 }, { key: "neon-sub" }); w.setMaterial(subM); subW = w.width * k; }

// ---- the wall: courses of brick, glazed tiles or board-marked concrete; it is lit by the gas itself, point by point along every tube
const NL = 112, lamps = [], tot = tubes.reduce((a, b) => a + b.len, 0); tubes.forEach((tb, id) => { const n = Math.max(2, Math.round((NL - 8) * tb.len / tot)); for (let i = 0; i < n && lamps.length < NL - 6; i++) { const u = (i + 0.5) / n, q = tb.pts[Math.round(u * (tb.pts.length - 1))]; { const m = tb.pts.length - 1, k = Math.round(u * m), a = tb.pts[Math.max(0, k - 2)], b = tb.pts[Math.min(m, k + 2)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; lamps.push({ x: q[0], y: q[1] + lift, u, id, w: tb.len / n, dx: (b[0] - a[0]) / l, dy: (b[1] - a[1]) / l }); } } });
const uL = Array.from({ length: NL }, () => new THREE.Vector4(0, 0, 0, 0)), NLS = lamps.length, subL = sub ? 6 : 0; const uD = Array.from({ length: NL }, () => new THREE.Vector4(1, 0, 0, 0)); lamps.forEach((l, i) => { uL[i].set(l.x, l.y, 0, 0); uD[i].set(l.dx, l.dy, l.w * 0.52, 0); }); for (let i = 0; i < subL; i++) uL[NLS + i].set(S.lerp(-0.42, 0.42, i / 5) * subW, lift - (P ? 0.34 : 0.27), -0.02, 0);
const WALL = `uniform vec4 uL[${NL}], uD[${NL}]; uniform float uKind, uGain;
  vec4 course(vec2 p){ vec2 sz = uKind < 0.5 ? vec2(0.36, 0.118) : uKind < 1.5 ? vec2(0.20, 0.20) : vec2(1.7, 1.15); float r = floor(p.y / sz.y), sh = uKind < 0.5 ? 0.5 * mod(r, 2.0) : 0.0; vec2 c = vec2(floor(p.x / sz.x + sh), r), f = vec2(fract(p.x / sz.x + sh), fract(p.y / sz.y)) * sz; vec2 e = min(f, sz - f); return vec4(c, min(e.x, e.y), 0.0); }
  float high(vec2 p){ vec4 c = course(p); vec3 h = s3h3(vec3(c.xy, 7.0)); float m = uKind < 0.5 ? 0.0085 : uKind < 1.5 ? 0.0045 : 0.006;
    if (uKind > 1.5) { float board = floor(p.x / 0.16); return 0.004 * s3h3(vec3(board, 1.0, 2.0)).x + 0.0022 * s3n(vec3(p.x * 40.0, p.y * 1.4, 3.0)) + 0.004 * s3fbm(vec3(p * 5.0, 1.0)) - 0.007 * (1.0 - smoothstep(0.0, 0.006, min(fract(p.x / 0.16), 1.0 - fract(p.x / 0.16)) * 0.16)) - 0.018 * smoothstep(0.42, 0.62, s3n(vec3(p * 13.0, 4.0))) * smoothstep(0.1, 0.5, s3n(vec3(p * 2.0, 9.0))); }
    float w = c.z + (uKind < 0.5 ? 0.004 * s3n(vec3(p * 24.0, 1.0)) : 0.0), body = smoothstep(m * 0.55, m * 1.6, w); vec2 tilt = (h.yz - 0.5) * (uKind < 0.5 ? 0.03 : 0.012); float a = body * ((uKind < 0.5 ? 0.016 : 0.009) + (uKind < 0.5 ? 0.012 : 0.0015) * h.x + dot(tilt, fract(p / (uKind < 0.5 ? vec2(0.36, 0.118) : vec2(0.2))) - 0.5));
    if (uKind < 0.5) a += body * (0.0045 * s3fbm(vec3(p * 11.0, h.x * 9.0)) + 0.0014 * s3n(vec3(p * 90.0, 2.0)) * s3fade(90.0) - 0.008 * smoothstep(0.5, 0.75, s3n(vec3(p * 17.0, 5.0)))) + (1.0 - body) * 0.0035 * s3n(vec3(p * 60.0, 3.0)); else a += body * 0.0006 * s3n(vec3(p * 6.0, h.x * 9.0)); return a; }`;
const wallC = S.dark ? { brick: "#4a3a33", tile: "#1d2a2b", concrete: "#54585b" }[cfg.surface] : { brick: "#c9ccd0", tile: "#d5dcdf", concrete: "#b3b8bc" }[cfg.surface], box = new THREE.Box3(new THREE.Vector3(-HW, sub ? lift - (P ? 0.5 : 0.4) : lift, WZ), new THREE.Vector3(HW, lift + H, 0.02));
S.rig("dark_stage", { env: { hor: new THREE.Color(0.006, 0.007, 0.010), top: new THREE.Color(0.004, 0.005, 0.008) }, key: { az: -66, el: 32, i: S.dark ? 2.9 : 2.6, c: 8600, size: 3 }, dome: { i: S.dark ? 0.3 : 0.7 }, amb: S.dark ? 0.4 : 0.6, bloom: 0.13,
  boxes: [{ az: -58, el: 24, w: 14, h: 70, c: 8000, i: S.dark ? 2.6 : 3.4, fall: 0.4, soft: 0.06 }, { az: 42, el: 38, w: 30, h: 18, c: 6000, i: S.dark ? 0.9 : 1.6, fall: 0.5, soft: 0.1 }, { az: 74, el: 10, w: 8, h: 60, c: 3200, i: S.dark ? 1.4 : 1.2, fall: 0.4, soft: 0.05 }] });
S.cfg.poolAt = false; const floor = S.ground("wet", { color: S.dark ? "#1b1c1f" : "#5b6167", refl: 0.95, rough: 0.026, haze: 40, shade: [0.5, 0.5] });
{ const f = floor.material.userData.s3; f.key += "|neon" + (NLS + subL); Object.assign(f.uniforms, { uL: { value: uL }, uCA: { value: cA }, uCB: { value: cB } }); f.pars = (f.pars || "") + ` uniform vec4 uL[${NL}]; uniform vec3 uCA, uCB;`;      // the gas lights the street as well
  f.post = (f.post || "") + `{ vec3 dif = vec3(0.0), N = inverseTransformDirection(normal, viewMatrix); vec3 ca = uCA / max(uCA.r, max(uCA.g, uCA.b)), cb = uCB / max(uCB.r, max(uCB.g, uCB.b)); for (int i = 0; i < ${NLS + subL}; i += 2) { vec4 l = uL[i]; if (l.w <= 0.0) continue; vec3 d = l.xyz - vS3W; float r2 = dot(d, d) + 0.01; dif += 2.0 * (i < ${NLS} ? ca : cb) * l.w * max(dot(N, d) / sqrt(r2), 0.0) / r2; } totalDiffuse += diffuseColor.rgb * dif * ${S.dark ? "1.1" : "0.35"}; }`; rekey(f); }
const wall = S.mesh(new THREE.PlaneGeometry(16, 9), lookOf({ color: wallC, roughness: [0.72, 0.16, 0.66][KIND] }, { key: "neon-wall", uniforms: { ...uS, uL: { value: uL }, uD: { value: uD }, uKind: KIND, uGain: S.dark ? [1.25, 1.5, 0.95][KIND] : [0.42, 0.36, 0.42][KIND] }, pars: "uniform vec3 uCA, uCB;" + WALL, bump: "return high(p.xy);",
  color: "{ vec4 c = course(vS3P.xy); vec3 h = s3h3(vec3(c.xy, 3.0)); float mort = uKind > 1.5 ? 0.0 : 1.0 - smoothstep(0.003, uKind < 0.5 ? 0.011 : 0.006, c.z + (uKind < 0.5 ? 0.004 * s3n(vec3(vS3P.xy * 24.0, 1.0)) : 0.0)); diffuseColor.rgb *= uKind < 0.5 ? mix(vec3(0.62, 0.60, 0.60), vec3(1.35, 1.22, 1.15), h.x) : vec3(0.86 + 0.28 * h.x); diffuseColor.rgb *= 0.86 + 0.34 * s3fbm(vec3(vS3P.xy * 2.2, 5.0)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(dot(diffuseColor.rgb, vec3(0.33))) * (uKind < 0.5 ? 0.55 : 0.4), mort); float low = 1.0 - smoothstep(0.0, 0.55, vS3W.y + 0.16 * s3n(vec3(vS3W.x * 2.0, 1.0, 1.0))); diffuseColor.rgb *= 1.0 - 0.45 * low; }",
  rough: "{ float damp = smoothstep(-0.1, 0.5, s3fbm(vec3(vS3P.x * 3.0, vS3P.y * 0.8, 2.0))) ; roughnessFactor *= uKind < 0.5 ? mix(1.0, 0.45, damp) : 1.0; }",
  post: `{ vec3 N = inverseTransformDirection(normal, viewMatrix), V = normalize(cameraPosition - vS3W), R = reflect(-V, N), dif = vec3(0.0), spc = vec3(0.0); float g = mix(260.0, 9.0, smoothstep(0.1, 0.75, roughnessFactor)); vec3 ca = uCA / max(uCA.r, max(uCA.g, uCA.b)), cb = uCB / max(uCB.r, max(uCB.g, uCB.b));
    for (int i = 0; i < ${NLS + subL}; i++) { vec4 l = uL[i]; if (l.w <= 0.0) continue; vec3 a = l.xyz - vS3W, ax = vec3(uD[i].xy, 0.0), d = a + ax * clamp(-dot(a, ax), -uD[i].z, uD[i].z); float r2 = dot(d, d) + 0.004, nl = max(dot(N, d) / sqrt(r2), 0.0); vec3 c = i < ${NLS} ? ca : cb; dif += c * l.w * nl / r2;
      float ra = dot(R, ax); vec3 q = a + ax * clamp((dot(a, R) * ra - dot(a, ax)) / max(1.0 - ra * ra, 0.02), -uD[i].z, uD[i].z); float q2 = dot(q, q) + 0.004; spc += c * l.w * max(dot(N, q) / sqrt(q2), 0.0) / q2 * pow(max(dot(R, q) / sqrt(q2), 0.0), g * 0.3) * (g + 8.0) * 0.012; }
    dif = dif / (1.0 + 0.10 * max(dif.r, max(dif.g, dif.b))); float fr = uKind > 0.5 && uKind < 1.5 ? 0.09 : 0.035; totalDiffuse += diffuseColor.rgb * dif * uGain; totalSpecular += min(spc, vec3(30.0)) * fr; }` }), { pos: [0, 4.45, WZ] }); wall.userData.noShadow = true; wall.receiveShadow = true; wall.visible = !S.transparent;

// ---- picture: the lens slides past the sign, so the glass moves over its own light on the wall
frameIn(box, P ? { fill: 0.86, fillH: cfg.rows.length > 1 ? 0.52 : 0.46, y: cfg.rows.length > 1 ? 800 : sub ? 820 : 770, el: 4, az: 0, fov: 34 } : { fill: 0.74, fillH: sub ? 0.68 : 0.56, y: sub ? 525 : 470, el: 4, az: 0, fov: 28 }, cfg.top);
S.lens.blur = P ? 12 : 10; S.focus([0, lift + H * 0.5, 0]); S.cam.orbit(15, { from: -13, to: 5, ease: "sineInOut" }); S.cam.dolly(1, { from: 1.06, to: 0.96, ease: "sineInOut" }); S.cam.shake(1.4, { t0: hit, decay: 9, freq: 9 });
return { update(u, t) {
  let sum = 0; lamps.forEach((l, i) => { const v = lampAt(l.u, l.id, t); uL[i].w = v * l.w * 0.17; sum += v * l.w; }); sum /= tot;
  const s2 = t < hit + 0.12 ? 0 : (1 - Math.exp(-(t - hit - 0.12) * 9)) * (1 + 0.02 * Math.sin(t * 31)); if (subM) { subM.emissiveIntensity = 2.1 * s2; for (let i = 0; i < subL; i++) uL[NLS + i].w = 0.075 * s2 * HW; }
  const dim = (1 - (S.dark ? 0.55 : 0.72) * S.smooth(hit - 0.15, hit + 0.35, t)) * (S.dark ? 0.7 + 0.5 * Math.exp(-Math.pow((t - 0.1) / 1.0, 2)) : 1);      // a car goes past at the start S.light.gain = dim; S.light.rotate = S.lerp(-26, 14, u);
} };

// ==== brick_type
const P = S.portrait, hit = S.cue("hit", 2.6), D = S.d, T = S.tokens, cjk = /[\u2e80-\uffff]/.test(cfg.rows.join("")), rnd = S.random(11), want = cfg.bricks || 0;
const g = wordGrid(cfg.rows, { res: 160, pad: 0.04, lineHeight: 1.08, track: cjk ? 0.09 : 0.10, stretch: tallness(cfg.rows, 1.25) });

// ---- the word on the studs of a base plate: which cells are inside, covered with bricks from 1×1 to 2×4
const raster = (n, thin = 0) => { const p = 1 / n, nx = Math.round(g.W / p), ny = Math.round(g.H / p), on = new Uint8Array(nx * ny); let c = 0; for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { let v = 0; for (let a = 0; a < 3; a++) for (let b = 0; b < 3; b++) v += g.at(g.d, ((i + (a + 0.5) / 3) / nx - 0.5) * g.W, ((j + (b + 0.5) / 3) / ny) * g.H) < -thin ? 1 : 0; if (v >= 5) { on[j * nx + i] = 1; c++; } } return { p, nx, ny, on, c, n }; };
const SZ = [[4, 2], [2, 4], [3, 2], [2, 3], [2, 2], [4, 1], [1, 4], [3, 1], [1, 3], [2, 1], [1, 2], [1, 1]];
const cover = (m, big) => { const used = new Uint8Array(m.on.length), r = S.random(4), out = []; for (let j = 0; j < m.ny; j++) for (let i = 0; i < m.nx; i++) { if (!m.on[j * m.nx + i] || used[j * m.nx + i]) continue; let best = null, bv = -1; for (const [w, d] of SZ) { if (i + w > m.nx || j + d > m.ny) continue; let ok = true; for (let b = 0; b < d && ok; b++) for (let a = 0; a < w; a++) if (!m.on[(j + b) * m.nx + i + a] || used[(j + b) * m.nx + i + a]) { ok = false; break; } if (!ok) continue; const v = big ? w * d + 0.1 * r() : Math.pow(w * d, 1.1) * (0.15 + r()); if (v > bv) { bv = v; best = [w, d]; } } const [w, d] = best; for (let b = 0; b < d; b++) for (let a = 0; a < w; a++) used[(j + b) * m.nx + i + a] = 1; out.push({ i, j, w, d }); } return out; };
// pieces and holes of a picture: a raster that is too coarse closes the gaps of a dense character, and then these numbers change
const topo = (on, nx, ny) => { const seen = new Uint8Array(nx * ny); let a = 0, b = 0; for (let s = 0; s < on.length; s++) { if (seen[s]) continue; const v = on[s], st = [s]; seen[s] = 1; let n = 0; while (st.length) { const k = st.pop(), i = k % nx, j = (k / nx) | 0; n++; for (const [x, y] of v ? [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]] : [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const X = i + x, Y = j + y, q = Y * nx + X; if (X < 0 || Y < 0 || X >= nx || Y >= ny || seen[q] || on[q] !== v) continue; seen[q] = 1; st.push(q); } } if (v) a++; else if (n > nx * ny * 0.00012) b++; } return [a, b]; };
const fine = (() => { const on = new Uint8Array(g.nx * g.ny); for (let k = 0; k < on.length; k++) on[k] = g.d[k] < 0 ? 1 : 0; return topo(on, g.nx, g.ny); })();
const sharp = (n0, n1) => { let best = null, bv = 1e9; for (let n = n0; n <= n1; n += 2) for (const thin of [0, 0.006, 0.012]) { const m = raster(n, thin), [a, b] = topo(m.on, m.nx, m.ny), v = 2 * Math.abs(a - fine[0]) + Math.abs(b - fine[1]) + (n - n0) * 0.13 + thin * 60; if (v < bv) { bv = v; best = m; } } return best; };
let M = null, B = null; const ideal = cjk ? (cfg.rows.join("").length > 2 ? 26 : 28) : 24;
if (!want) { M = sharp(ideal, cjk ? 42 : 30); B = cover(M, false); }
else { const tries = Array.from({ length: 40 }, (_, i) => i + 9).sort((a, b) => Math.abs(a - ideal) - Math.abs(b - ideal)); for (const n of tries) { const m = raster(n); if (m.c < want) continue; let q = cover(m, false); if (q.length > want) q = cover(m, true); if (q.length > want) continue; const r = S.random(8); while (q.length < want) { let k = 0, v = -1; q.forEach((b, i) => { const a = b.w * b.d > 1 ? b.w * b.d + 3 * r() : -1; if (a > v) { v = a; k = i; } }); const b = q[k]; if (b.w >= b.d) { const h = b.w >> 1; q.push({ i: b.i + h, j: b.j, w: b.w - h, d: b.d }); b.w = h; } else { const h = b.d >> 1; q.push({ i: b.i, j: b.j + h, w: b.w, d: b.d - h }); b.d = h; } } M = m; B = q; break; }
  if (!B) throw new Error(`brick_type: 用正好 ${want} 块拼不出这几个字，请改 unit_value`); }
const p = M.p, BH = p * 1.2, WW = M.nx * p, HH = M.ny * p, K = B.length;
B.forEach((b) => { b.x = (b.i + b.w / 2) * p - WW / 2; b.z = HH / 2 - (b.j + b.d / 2) * p; b.key = b.j + b.d * 0.5 + rnd() * 1.6 + 0.01 * b.i; });
B.sort((a, b) => a.key - b.key);      // course by course, from the edge near the lens to the far one
{ let k = K - 1, v = -9; B.forEach((b, i) => { const q = (b.w * b.d >= 4 ? 1 : 0) + 0.6 * (1 - Math.abs(b.x / WW - 0.22) * 2) + 0.7 * (1 - Math.abs(b.z / HH + 0.02) * 2); if (q > v) { v = q; k = i; } }); B.push(B.splice(k, 1)[0]); }      // the last one is a big one in plain sight
// when every brick clicks down: a few lie there already, 7 a second at first, then faster and faster; the last one waits for the cue
const T0 = -0.5, T1 = Math.max(0.5, hit - 0.62); { let a0 = 0.01, a1 = 12; for (let k = 0; k < 50; k++) { const a = (a0 + a1) / 2; if (((K - 1) * a) / (Math.exp(a) - 1) / (T1 - T0) > 7) a0 = a; else a1 = a; } const a = a0; B.forEach((b, i) => { b.t = i === K - 1 ? hit : T0 + ((T1 - T0) * Math.log(1 + (i / Math.max(1, K - 2)) * (Math.exp(a) - 1))) / a; b.dur = i === K - 1 ? 1.15 : 0.55 + 0.18 * rnd(); }); }

// ---- colours: one per character when several are given; every brick a shade of its own
const pal = (cfg.colors.length ? cfg.colors : [T.accent]).map((c) => S.hue(c)), ext = [S.hue(T.accent), S.hue(T.accent, { shift: 150, l: 0.72, c: 0.13 }), S.hue("#f1efe9", { l: S.dark ? 0.86 : 0.97 }), S.hue(T.accent, { shift: 40, l: 0.8, c: 0.15 })], shade = (c) => { const q = c.clone(), k = 1 + (rnd() - 0.5) * 0.16; return q.multiplyScalar(k); };
const charAt = (b) => { const y = HH / 2 - b.z; let row = 0; for (let k = 0; k < cfg.rows.length; k++) if (y > g.base(k) - 0.04) { row = k; break; } const f = g.F[row]; if (!f.parts) return 0; let c = 0, x = b.x + (f.box[0] + f.box[2]) / 2; f.parts.forEach((q, i) => { if (x > q.dx + q.f.box[0] - 0.045) c = i; }); for (let k = 0; k < row; k++) c += cfg.rows[k].length; return c; };
B.forEach((b) => { b.c = shade(pal[charAt(b) % pal.length]); });

// ---- the heap: all bricks of the word and some that stay behind, dropped one after another onto what lies there. Whoever leaves first lies on top
const SC = P ? S.clamp(WW / 2.1, 0.45, 1.7) : S.clamp(Math.max(WW / 3.4, HH / 1.1), 0.5, 1.35), extra = Array.from({ length: Math.round(P ? S.clamp(150 * SC ** 1.7, 34, 300) : S.clamp(84 * SC ** 1.6, 26, 130)) }, () => { const [w, d] = SZ[Math.floor(rnd() * 10)]; return { w, d, c: shade(ext[Math.floor(rnd() * rnd() * 4)]), t: 1e9, stay: true }; }), all = [...extra, ...B.slice().reverse()], hx = P ? 0 : -WW * 0.10, hz = HH / 2 + (P ? 0.92 : 0.56) * SC, ax = WW * 0.30, az = (P ? 0.36 : 0.23) * SC;
{ const q = p * 0.5, nx = Math.ceil((ax * 4.4) / q), nz = Math.ceil((az * 4.6) / q), hm = new Float32Array(nx * nz), stray = P ? 1.75 : 1.5, E = new THREE.Euler(), v = new THREE.Matrix4(); all.forEach((b, n) => { const a = rnd() * 6.283, r = b.stay ? 0.55 + (stray - 0.55) * Math.sqrt(rnd()) : Math.pow(rnd(), 0.62) * 0.92, way = rnd(); let x = 0, z = 0; void a; void r; E.set((rnd() - 0.5) * 0.35 + (way > 0.86 ? Math.PI : way > 0.7 ? Math.PI / 2 : 0), rnd() * 6.283, (rnd() - 0.5) * 0.35); b.q0 = new THREE.Quaternion().setFromEuler(E); const m = v.makeRotationFromQuaternion(b.q0).elements, h = [b.w * p / 2, BH / 2, b.d * p / 2], ex = [0, 1, 2].map((k) => Math.abs(m[k]) * h[0] + Math.abs(m[4 + k]) * h[1] + Math.abs(m[8 + k]) * h[2]);
    // it slides to the lowest of a few places
    const foot = (X, Z) => [S.clamp(Math.floor((X - ex[0] * 0.85) / q + nx / 2), 0, nx - 1), S.clamp(Math.ceil((X + ex[0] * 0.85) / q + nx / 2), 0, nx - 1), S.clamp(Math.floor((Z - ex[2] * 0.85) / q + nz / 2), 0, nz - 1), S.clamp(Math.ceil((Z + ex[2] * 0.85) / q + nz / 2), 0, nz - 1)], high = (f) => { let t = 0; for (let j = f[2]; j <= f[3]; j++) for (let i = f[0]; i <= f[1]; i++) t = Math.max(t, hm[j * nx + i]); return t; };
    let top = 1e9, F = null; for (let k = 0; k < (b.stay ? 14 : 7); k++) { const an = rnd() * 6.283, ra = b.stay ? stray * Math.pow(rnd(), 0.6) : Math.pow(rnd(), 0.62) * 0.95, X = Math.cos(an) * ra * ax, Z = Math.sin(an) * ra * az, f = foot(X, Z), t = high(f); if (t < top) { top = t; x = X; z = Z; F = f; } } if (!top) top = p * 0.2;
    for (let j = F[2]; j <= F[3]; j++) for (let i = F[0]; i <= F[1]; i++) hm[j * nx + i] = top + ex[1] * 1.5; b.p0 = [hx + x, top + ex[1], hz + z]; }); }

// ---- light: one big window from the left, a long strip that will run over the studs at the end, a cool rim
S.rig(S.dark ? "dark_stage" : "product", { env: { top: new THREE.Color(1, 1, 1).multiplyScalar(S.dark ? 0.07 : 0.30), hor: new THREE.Color(1, 1, 1).multiplyScalar(S.dark ? 0.05 : 0.42) }, key: { az: -52, el: 42, i: S.dark ? 3.3 : 2.7, size: 5, c: 4800 }, dome: { i: S.dark ? 0.22 : 0.75 }, amb: S.dark ? 0.42 : 0.55, bloom: 0.03,
  boxes: [{ az: -72, el: 36, w: 34, h: 40, c: 5000, i: S.dark ? 5.5 : 4, fall: 0.5, soft: 0.05 }, { az: 74, el: 26, w: 12, h: 60, c: 7500, i: S.dark ? 3.2 : 2.4, fall: 0.4, soft: 0.05 }, { az: 176, el: 24, w: 90, h: 9, c: 6500, i: S.dark ? 3.0 : 2.2, fall: 0.5, soft: 0.05 }] }); S.ground(S.transparent ? "shadow_only" : "none");      // laid over other footage: no base plate, only the shadows of the bricks
const uSw = { value: -9 }, uWid = { value: 2.77 / Math.pow(WW * (P ? 0.274 : 0.17), 2) }, SW = "{ float s = vS3W.x * 0.86 - vS3W.z * 0.52 - uSw, b = exp(-s * s * uWid); vec3 V = normalize(cameraPosition - vS3W), N = inverseTransformDirection(normal, viewMatrix), H = normalize(normalize(vec3(-0.5 * s * 2.0, 1.0, -0.35)) + V); float k = pow(max(dot(N, H), 0.0), 46.0); totalSpecular += vec3(1.0, 0.98, 0.94) * b * uPow * (0.85 * k + 0.006); totalDiffuse += diffuseColor.rgb * b * uPow * 0.26 * max(N.y, 0.0); }";
const plast = (key, o = {}) => lookOf({ color: "#ffffff", roughness: 0.27, clearcoat: 0.7, clearcoatRoughness: 0.1, ...o }, { key, uniforms: { uSw, uWid, uPow: 0.23 }, pars: "uniform float uSw, uWid, uPow;", bump: "return 0.00012 * s3n(p * 60.0) * s3fade(60.0);", rough: "roughnessFactor *= 0.85 + 0.35 * s3n(vS3P * 21.0);", post: SW }), mB = plast("brick-body"), mS = plast("brick-stud");
const stud = (seg) => { const r = p * 0.30, h = p * 0.21, e = p * 0.045; return new THREE.LatheGeometry([[r, 0], [r, h - e], [r - e * 0.3, h - e * 0.3], [r - e, h], [0, h]].map(([a, b]) => new THREE.Vector2(a, b)), seg); };

// ---- base plate, far beyond the frame, in the colour of the page
const plateC = S.dark ? S.hue(T.bg, { l: 0.27, c: 0.008 }) : new THREE.Color(S.flat("bg")).multiplyScalar(0.86), PX = Math.ceil((WW * 0.5 + (P ? 0.75 : 1.5)) / p), Z0 = -Math.ceil((HH / 2 + (P ? 2.8 : 2.4) * Math.max(1, SC)) / p), Z1 = Math.ceil((HH / 2 + 2.7 * Math.max(1, SC)) / p), offX = (M.nx % 2) / 2, offZ = (M.ny % 2) / 2;
if (!S.transparent) S.mesh(new THREE.PlaneGeometry(30, 30).rotateX(-Math.PI / 2), lookOf({ color: plateC, roughness: 0.4, clearcoat: 0.35, clearcoatRoughness: 0.2 }, { key: "brick-plate", uniforms: { uSw, uWid, uPow: 0.042, uP: p, uO: new THREE.Vector2(offX, offZ) }, pars: "uniform float uSw, uWid, uPow, uP; uniform vec2 uO;", color: "{ vec2 q = fract(vS3W.xz / uP + uO) - 0.5; float r = length(q); diffuseColor.rgb *= 1.0 - 0.42 * (1.0 - smoothstep(0.28, 0.50, r)); vec2 l = q - 0.13 * normalize(vec2(0.72, -0.69)); diffuseColor.rgb *= 1.0 - 0.30 * (1.0 - smoothstep(0.24, 0.40, length(l))); }", post: SW }));
if (!S.transparent) { const pts = []; for (let j = Z0; j <= Z1; j++) for (let i = -PX; i <= PX; i++) pts.push([(i + 0.5 - offX) * p, (j + 0.5 - offZ) * p]); const m = S.instances(stud(10), lookOf({ color: plateC, roughness: 0.34, clearcoat: 0.6, clearcoatRoughness: 0.12 }, { key: "brick-plate-stud", uniforms: { uSw, uWid, uPow: 0.07 }, pars: "uniform float uSw, uWid, uPow;", post: SW }), pts.length, (i, o) => o.pos.set(pts[i][0], 0, pts[i][1])); m.userData.noShadow = true; }

// ---- all bricks, one instanced body per size, the studs together
const V = THREE.Vector3, kinds = new Map(); all.forEach((b) => { const k = b.w + "x" + b.d; (kinds.get(k) || kinds.set(k, []).get(k)).push(b); b.pos = new V(); b.q = new THREE.Quaternion(); b.tilt = new THREE.Quaternion().setFromEuler(new THREE.Euler((rnd() - 0.5) * 0.010, (rnd() - 0.5) * 0.010, (rnd() - 0.5) * 0.010)); b.up = (rnd() - 0.5) * p * 0.03; b.ax = new V(rnd() - 0.5, rnd() - 0.5, rnd() - 0.5).normalize(); b.spin = 2 + 4 * rnd(); });
const groups = [...kinds.values()].map((list) => { const { w, d } = list[0], m = S.instances(S.rbox(w * p - p * 0.035, BH - p * 0.02, d * p - p * 0.035, p * 0.055, 2), mB, list.length, (i, o) => { o.color = list[i].c; }); return { list, m }; });
const studs = []; all.forEach((b) => { for (let j = 0; j < b.d; j++) for (let i = 0; i < b.w; i++) studs.push({ b, l: new V((i + 0.5 - b.w / 2) * p, BH / 2 - p * 0.012, (j + 0.5 - b.d / 2) * p) }); });
const sm = S.instances(stud(18), mS, studs.length, (i, o) => { o.color = studs[i].b.c; }), tmp = new V(), I = new THREE.Quaternion(), q2 = new THREE.Quaternion(), LAST = B[K - 1];
const place = (b, t) => { if (b.stay || t <= b.t - b.dur) { b.pos.set(...b.p0); b.q.copy(b.q0); return; } const y1 = BH / 2 + b.up; if (t >= b.t) { const e = t - b.t; b.pos.set(b.x, y1, b.z); b.q.copy(b.tilt); if (b === LAST && e < 0.3) b.pos.y -= p * 0.05 * Math.sin(Math.min(1, e / 0.12) * Math.PI); return; }
  const press = b === LAST ? 0.16 : 0.06, hang = b === LAST ? 0.42 : 0, s = S.clamp((t - b.t + b.dur) / (b.dur - press - hang), 0, 1), lift = b === LAST ? p * 5 : p * 1.5, k = S.ease.sineInOut(s), arc = b === LAST ? 0.5 : 0.34 + 0.3 * Math.abs(b.ax.x), dn = S.clamp((t - b.t + press) / press, 0, 1);
  b.pos.set(S.lerp(b.p0[0], b.x, k), S.lerp(b.p0[1], y1 + lift, k) + arc * 4 * s * (1 - s) * (0.7 + 0.3 * (1 - s)), S.lerp(b.p0[2], b.z, k)); if (dn > 0) b.pos.y = y1 + lift * (1 - dn * dn); b.q.copy(b.q0).slerp(b.tilt, S.smooth(0.05, 0.92, s)); q2.setFromAxisAngle(b.ax, b.spin * Math.sin(Math.PI * s) * (1 - s)); b.q.premultiply(q2); };

// ---- picture: it starts low over the heap and rises with the work; the word is read from above
const box = new THREE.Box3(new V(-WW / 2, 0, -HH / 2), new V(WW / 2, BH, HH / 2));
frameIn(box, P ? { fill: 0.88, fillH: cfg.rows.length > 1 ? 0.56 : 0.5, y: cfg.rows.length > 1 ? 800 : 770, el: 62, az: 0, fov: 32 } : { fill: 0.8, fillH: 0.6, y: 480, el: 54, az: 0, fov: 28 }, cfg.top);
S.lens.blur = P ? 13 : 11; S.focus([0, BH, 0]); const off = P ? 0.55 : 0.34; S._cam.target.z += off; S.cam.pan([0, 0, -off], { t0: 0, t1: hit - 0.4, ease: "cubicInOut" }); S.cam.crane(0, { from: P ? -22 : -24, to: 0, t0: 0, t1: hit - 0.3, ease: "cubicInOut" }); S.cam.dolly(1, { from: 0.66, to: 1, t0: 0, t1: hit - 0.3, ease: "cubicInOut" }); S.cam.dolly(1, { from: 1, to: 0.95, t0: hit, t1: D, ease: "sineOut" }); S.cam.orbit(10, { from: -9, to: 4, ease: "sineInOut" }); S.cam.shake(0.35, { t0: hit, decay: 12, freq: 7 });
if (cfg.note) S.label(cfg.note, { at: [0, 0, HH / 2 + p * 1.5], dy: P ? 54 : 40, size: P ? 48 : 36, weight: 800, anchor: "center", opacity: (t) => S.smooth(hit + 0.15, hit + 0.5, t), style: { padding: "0.1em 0.5em", borderRadius: "0.3em", background: "color-mix(in srgb, var(--bg) 84%, transparent)" } });
return { count: K, update(u, t) {
  for (const b of all) place(b, t);
  for (const { list, m } of groups) m.update((i, o) => { o.pos.copy(list[i].pos); o.quat.copy(list[i].q); });
  sm.update((i, o) => { const s = studs[i]; o.pos.copy(tmp.copy(s.l).applyQuaternion(s.b.q).add(s.b.pos)); o.quat.copy(s.b.q); });
  const L = WW * 0.5 + HH * 0.5, e = t - hit - 0.02; uSw.value = e < 0 ? -9 : S.lerp(-1.6 * L, 1.6 * L, S.ease.sineInOut(S.clamp(e / 1.9, 0, 1)));      // one wide soft gloss, once
  S.light.rotate = S.lerp(-12, 12, u);
} };
