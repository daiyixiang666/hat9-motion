// 九帽动效 · stage3d — real 3D for one beat, in any style.
// Offline accumulation: every output frame is drawn N times. Each sub-sample shifts the pixel grid, the moment inside a 180°
// shutter, the point on the lens and the point on the lamp by a fixed low-discrepancy sequence, and all N are averaged in
// linear light. That gives anti-aliasing, motion blur, depth of field and soft shadows from one simple renderer.
// One WebGL renderer serves the whole film; each beat owns a 2D canvas in its clip and gets the finished picture by drawImage.
// Every frame is a function of the timeline time alone (seek-safe, no clocks, no unseeded random).
// window.__H9S3 (beats, glyph outlines, tokens, quality) is written by scripts/h9/stage3d.py. Guide: references/stage3d.md
import * as THREE from "three";

const BOOT = window.__H9S3 || (window.__H9S3 = { beats: [], glyphs: {} });
const LEVELS = { draft: 1, preview: 4, still: 8, final: 16 };
const DEG = Math.PI / 180;

// ================================================================ 1 · small maths
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const c01 = (x) => clamp(x, 0, 1);
const lerp = (a, b, u) => a + (b - a) * u;
const smooth = (a, b, x) => { const u = c01((x - a) / (b - a)); return u * u * (3 - 2 * u); };

function mulberry(seed) {
  let a = seed >>> 0;
  return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

// generalised golden-ratio sequence in 9 dimensions: sub-sample i → 9 evenly spread numbers in 0…1 (depends on i only)
const ALPHA = (() => { const d = 9; let g = 1.1; for (let k = 0; k < 60; k++) g = Math.pow(1 + g, 1 / (d + 1)); const a = []; let p = 1; for (let k = 0; k < d; k++) { p /= g; a.push(p); } return a; })();
const lds = (i, k) => (0.5 + (i + 1) * ALPHA[k]) % 1;
const tent = (u) => (u < 0.5 ? Math.sqrt(2 * u) - 1 : 1 - Math.sqrt(2 - 2 * u));
function disc(u, v) {      // concentric square → disc
  const a = 2 * u - 1, b = 2 * v - 1;
  if (a === 0 && b === 0) return [0, 0];
  if (Math.abs(a) > Math.abs(b)) { const p = (Math.PI / 4) * (b / a); return [a * Math.cos(p), a * Math.sin(p)]; }
  const p = Math.PI / 2 - (Math.PI / 4) * (a / b); return [b * Math.cos(p), b * Math.sin(p)];
}
function subSample(i, n) {
  if (n === 1) return { px: 0, py: 0, t: 0.5, lx: 0, ly: 0, kx: 0, ky: 0, dx: 0, dy: 0, w: 0.5 };
  const [lx, ly] = disc(lds(i, 2), lds(i, 3)), [kx, ky] = disc(lds(i, 4), lds(i, 5));
  // dome directions: a spiral over the hemisphere, so N lamps cover the sky evenly
  const r = Math.sqrt((i + 0.5) / n), a = i * 2.399963;
  return { px: tent(lds(i, 0)) * 0.85, py: tent(lds(i, 1)) * 0.85, t: (i + 0.5) / n, lx, ly, kx, ky, dx: r * Math.cos(a), dy: r * Math.sin(a), w: lds(i, 6) };
}

const EASE = {
  linear: (u) => c01(u),
  quadOut: (u) => 1 - (1 - c01(u)) ** 2, quadIn: (u) => c01(u) ** 2, quadInOut: (u) => { u = c01(u); return u < 0.5 ? 2 * u * u : 1 - (-2 * u + 2) ** 2 / 2; },
  cubicOut: (u) => 1 - (1 - c01(u)) ** 3, cubicIn: (u) => c01(u) ** 3, cubicInOut: (u) => { u = c01(u); return u < 0.5 ? 4 * u ** 3 : 1 - (-2 * u + 2) ** 3 / 2; },
  quintOut: (u) => 1 - (1 - c01(u)) ** 5, quintIn: (u) => c01(u) ** 5, quintInOut: (u) => { u = c01(u); return u < 0.5 ? 16 * u ** 5 : 1 - (-2 * u + 2) ** 5 / 2; },
  expoOut: (u) => (u >= 1 ? 1 : u <= 0 ? 0 : (1 - 2 ** (-10 * u)) / (1 - 2 ** -10)), expoIn: (u) => (u <= 0 ? 0 : u >= 1 ? 1 : (2 ** (10 * (u - 1)) - 2 ** -10) / (1 - 2 ** -10)),
  sineInOut: (u) => 0.5 - 0.5 * Math.cos(Math.PI * c01(u)), sineOut: (u) => Math.sin((Math.PI / 2) * c01(u)), sineIn: (u) => 1 - Math.cos((Math.PI / 2) * c01(u)),
  backOut: (u, s = 1.5) => { u = c01(u) - 1; return 1 + (s + 1) * u ** 3 + s * u * u; },
};
// the four named feels of scripts/h9/spring.py (same stiffness and damping), as an exact function of seconds
const FEELS = { snap: [900, 60], soft: [300, 28.4], bounce: [340, 22.1], heavy: [150, 18.4], wobble: [210, 9] };
function springAt(tau, feel = "soft", v0 = 0) {      // 0 → 1; tau = seconds since release
  if (tau <= 0) return 0;
  const [k, c] = Array.isArray(feel) ? feel : FEELS[feel] || FEELS.soft;
  const w = Math.sqrt(k), z = c / (2 * w);
  if (z < 0.9999) { const wd = w * Math.sqrt(1 - z * z); return 1 - Math.exp(-z * w * tau) * (Math.cos(wd * tau) + ((z * w - v0) / wd) * Math.sin(wd * tau)); }
  return 1 - Math.exp(-w * tau) * (1 + (w - v0) * tau);
}

// gradient noise in JS (the same field for every film; add an offset for variety)
const PERM = (() => { const r = mulberry(1337), p = [...Array(256).keys()]; for (let i = 255; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [p[i], p[j]] = [p[j], p[i]]; } return Uint8Array.from([...p, ...p]); })();
function noise3(x, y = 0, z = 0) {      // −1…1
  const X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z); x -= X; y -= Y; z -= Z; const a = X & 255, b = Y & 255, c = Z & 255;
  const f = (t) => t * t * t * (t * (t * 6 - 15) + 10), u = f(x), v = f(y), w = f(z);
  const g = (h, X_, Y_, Z_) => { h &= 15; const p = h < 8 ? X_ : Y_, q = h < 4 ? Y_ : h === 12 || h === 14 ? X_ : Z_; return (h & 1 ? -p : p) + (h & 2 ? -q : q); };
  const A = PERM[a] + b, AA = PERM[A] + c, AB = PERM[A + 1] + c, B = PERM[a + 1] + b, BA = PERM[B] + c, BB = PERM[B + 1] + c;
  return lerp(lerp(lerp(g(PERM[AA], x, y, z), g(PERM[BA], x - 1, y, z), u), lerp(g(PERM[AB], x, y - 1, z), g(PERM[BB], x - 1, y - 1, z), u), v),
    lerp(lerp(g(PERM[AA + 1], x, y, z - 1), g(PERM[BA + 1], x - 1, y, z - 1), u), lerp(g(PERM[AB + 1], x, y - 1, z - 1), g(PERM[BB + 1], x - 1, y - 1, z - 1), u), v), w);
}
function curl(x, y, z, out = [0, 0, 0]) {      // divergence-free flow
  const e = 0.01, a = (i, j, k) => noise3(i, j, k), b = (i, j, k) => noise3(i + 31.4, j - 17.2, k + 5.9), c = (i, j, k) => noise3(i - 11.8, j + 47.3, k + 23.1);
  out[0] = (c(x, y + e, z) - c(x, y - e, z) - b(x, y, z + e) + b(x, y, z - e)) / (2 * e);
  out[1] = (a(x, y, z + e) - a(x, y, z - e) - c(x + e, y, z) + c(x - e, y, z)) / (2 * e);
  out[2] = (b(x + e, y, z) - b(x - e, y, z) - a(x, y + e, z) + a(x, y - e, z)) / (2 * e);
  return out;
}

// colour: OKLCH helpers for harmonised extra hues
function toOklch(c) {
  const l = Math.cbrt(0.4122214708 * c.r + 0.5363325363 * c.g + 0.0514459929 * c.b), m = Math.cbrt(0.2119034982 * c.r + 0.6806995451 * c.g + 0.1073969566 * c.b), s = Math.cbrt(0.0883024619 * c.r + 0.2817188376 * c.g + 0.6299787005 * c.b);
  const L = 0.2104542553 * l + 0.793617785 * m - 0.0040720468 * s, a = 1.9779984951 * l - 2.428592205 * m + 0.4505937099 * s, b = 0.0259040371 * l + 0.7827717662 * m - 0.808675766 * s;
  return [L, Math.hypot(a, b), Math.atan2(b, a) / DEG];
}
function fromOklch(L, C, h) {
  for (let k = 0; k < 24; k++) {
    const a = C * Math.cos(h * DEG), b = C * Math.sin(h * DEG);
    const l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3, m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3, s = (L - 0.0894841775 * a - 1.291485548 * b) ** 3;
    const r = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s, g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s, bl = -0.0041960863 * l - 0.7034186147 * m + 1.707614701 * s;
    if (Math.min(r, g, bl) >= -0.002 && Math.max(r, g, bl) <= 1.002) return new THREE.Color(c01(r), c01(g), c01(bl));
    C *= 0.93;      // out of gamut: less chroma, same lightness and hue
  }
  return new THREE.Color(L ** 3, L ** 3, L ** 3);
}
const lumOf = (c) => 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b;
function cssColor(v) {      // "#rrggbb" / "rgb(a)" / Color → THREE.Color in linear light
  if (v && v.isColor) return v.clone();
  const s = String(v || "#808080").trim(), m = /^rgba?\(\s*([\d.]+)[ ,]+([\d.]+)[ ,]+([\d.]+)/.exec(s);
  if (m) return new THREE.Color().setRGB(m[1] / 255, m[2] / 255, m[3] / 255, THREE.SRGBColorSpace);
  try { return new THREE.Color(s.length === 9 && s[0] === "#" ? s.slice(0, 7) : s); } catch (e) { return new THREE.Color(0.2, 0.2, 0.2); }
}

// ================================================================ 2 · tone curve (one filmic default, and its inverse for exact page colours)
// toe – straight middle – shoulder, per channel: the style's colours stay themselves through the mid tones, blacks are rich,
// highlights roll off softly; very bright saturated light bleaches towards white like film.
const TC = { m: 0.22, c: 1.22, s0: 0, s1: 0, k: 0 };
{ const l0 = (1 - TC.m) * 0.34; TC.s0 = TC.m + l0; TC.s1 = TC.m + l0; TC.k = 1 / (1 - TC.s1); }
const TONE_GLSL = `
float s3Curve(float x){ x = max(x, 0.0);
  float w0 = 1.0 - smoothstep(0.0, ${TC.m.toFixed(4)}, x), w2 = step(${TC.s0.toFixed(4)}, x), w1 = 1.0 - w0 - w2;
  float T = ${TC.m.toFixed(4)} * pow(x / ${TC.m.toFixed(4)}, ${TC.c.toFixed(3)}), S = 1.0 - ${(1 - TC.s1).toFixed(4)} * exp(-${TC.k.toFixed(4)} * (x - ${TC.s0.toFixed(4)}));
  return T * w0 + x * w1 + S * w2; }
vec3 s3Tone(vec3 c){
  float pk = max(c.r, max(c.g, c.b));
  float ble = smoothstep(1.2, 10.0, pk) * 0.6;
  c = mix(c, vec3(dot(c, vec3(0.3, 0.55, 0.15)) * 1.1), ble);
  return vec3(s3Curve(c.r), s3Curve(c.g), s3Curve(c.b));
}`;
function curveJS(x) {
  x = Math.max(0, x);
  const w0 = 1 - smooth(0, TC.m, x), w2 = x >= TC.s0 ? 1 : 0, w1 = 1 - w0 - w2;
  return TC.m * Math.pow(x / TC.m, TC.c) * w0 + x * w1 + (1 - (1 - TC.s1) * Math.exp(-TC.k * (x - TC.s0))) * w2;
}
function toneJS(r, g, b) {
  const pk = Math.max(r, g, b), ble = smooth(1.2, 10, pk) * 0.6, w = (0.3 * r + 0.55 * g + 0.15 * b) * 1.1;
  return [r, g, b].map((v) => curveJS(lerp(v, w, ble)));
}
const invCurve = (y) => { let a = 0, b = 40; for (let k = 0; k < 60; k++) { const m = (a + b) / 2; if (curveJS(m) < y) a = m; else b = m; } return (a + b) / 2; };
function invTone(c) {      // display colour (linear) → scene-linear colour that the curve maps onto it
  const T = [c.r, c.g, c.b].map((v) => clamp(v, 0, 0.992));
  let x = T.map(invCurve);
  for (let k = 0; k < 60; k++) { const y = toneJS(...x); x = x.map((v, i) => Math.max(0, v + (T[i] - y[i]) * (1 + 2 * v))); }
  return new THREE.Color(x[0], x[1], x[2]);
}

// ================================================================ 3 · the one renderer, its targets and full-screen passes
let gl = null, renderer = null, SOFT = false, FLOAT_ACC = true, SAMPLES = LEVELS[BOOT.quality] || Number(BOOT.quality) || LEVELS.final;
const glCanvas = document.createElement("canvas");
// NaN fails every comparison, so a value is asked to be small instead of being asked whether it is broken
const GLSL_FINE = `
bool s3fine(vec4 c){ float m = abs(c.r) + abs(c.g) + abs(c.b) + abs(c.a); return m >= 0.0 && m < 1e9 && max(c.r, max(c.g, c.b)) > -0.5; }
vec3 s3safe(vec3 c){ float m = abs(c.r) + abs(c.g) + abs(c.b); return m >= 0.0 && m < 1e9 ? c * min(1.0, 6e4 / max(m, 1e-6)) : vec3(-1.0); }      // -1 = "nothing here": harmless in a mirror or behind glass, and RESOLVE fills it from its neighbours
`;
const GLSL_NOISE = `${GLSL_FINE}
uvec3 s3pcg(uvec3 v){ v = v * 1664525u + 1013904223u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; v ^= v >> 16u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; return v; }
vec3 s3h3(vec3 p){ return vec3(s3pcg(uvec3(ivec3(floor(p)) + 32768))) * (1.0 / 4294967295.0); }
float s3n(vec3 p){ vec3 i = floor(p), f = p - i, u = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
  #define S3G(o) dot(s3h3(i + o) * 2.0 - 1.0, f - o)
  return 1.15 * mix(mix(mix(S3G(vec3(0,0,0)), S3G(vec3(1,0,0)), u.x), mix(S3G(vec3(0,1,0)), S3G(vec3(1,1,0)), u.x), u.y),
             mix(mix(S3G(vec3(0,0,1)), S3G(vec3(1,0,1)), u.x), mix(S3G(vec3(0,1,1)), S3G(vec3(1,1,1)), u.x), u.y), u.z); }
float s3fbm(vec3 p){ float a = 0.5, s = 0.0; for (int k = 0; k < 4; k++) { s += a * s3n(p); p = p * 2.03 + vec3(11.7, 4.1, 7.9); a *= 0.5; } return s; }
float s3ridge(vec3 p){ return 1.0 - abs(s3n(p)) * 2.0; }
vec2 s3vor(vec3 p){ vec3 i = floor(p), f = p - i; float a = 9.0, b = 9.0;      // distance to the nearest and the second nearest cell point
  for (int z = -1; z <= 1; z++) for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec3 o = vec3(x, y, z); vec3 r = o + s3h3(i + o) - f; float d = dot(r, r); if (d < a) { b = a; a = d; } else if (d < b) b = d; }
  return sqrt(vec2(a, b)); }
float s3ign(vec2 p){ return fract(52.9829189 * fract(dot(p, vec2(0.06711056, 0.00583715)))); }
`;
// uniforms every patched material shares (one object, so a change reaches all programs)
const U = {
  s3i: { value: 0 }, s3cnt: { value: 1 }, s3amb: { value: 0.35 }, s3spec: { value: 1 }, s3envTex: { value: null }, s3envGain: { value: 1 }, s3probeOn: { value: 1 },
  s3time: { value: 0 }, s3res: { value: new THREE.Vector2(1, 1) }, s3shift: { value: 0 }, s3w: { value: 0.5 }, s3bg: { value: new THREE.Color(0, 0, 0) },
  s3apert: { value: 0 }, s3focus: { value: 10 }, s3focal: { value: 1000 }, s3resid: { value: 1 },
};

const QUAD = new THREE.Mesh(new THREE.BufferGeometry(), null);
QUAD.geometry.setAttribute("position", new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
QUAD.frustumCulled = false;
const QCAM = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), QSCENE = new THREE.Scene(); QSCENE.add(QUAD);
const pass = (frag, uniforms = {}, extra = {}) => new THREE.ShaderMaterial({
  uniforms, depthTest: false, depthWrite: false, toneMapped: false, ...extra,
  vertexShader: "varying vec2 vUv; void main(){ vUv = position.xy * 0.5 + 0.5; gl_Position = vec4(position.xy, 0.0, 1.0); }", fragmentShader: frag,
});
function blit(mat, target) { QUAD.material = mat; renderer.setRenderTarget(target); renderer.render(QSCENE, QCAM); }

function boot() {
  if (renderer) return;
  let W = 16, H = 16;
  for (const b of BOOT.beats) { W = Math.max(W, b.w); H = Math.max(H, b.h); }
  glCanvas.width = W; glCanvas.height = H;
  renderer = new THREE.WebGLRenderer({ canvas: glCanvas, antialias: false, alpha: true, premultipliedAlpha: true, preserveDrawingBuffer: true, powerPreference: "high-performance" });
  renderer.setPixelRatio(1); renderer.setSize(W, H, false);
  renderer.autoClear = false; renderer.toneMapping = THREE.NoToneMapping; renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.BasicShadowMap; renderer.shadowMap.autoUpdate = true;
  gl = renderer.getContext();
  const info = gl.getExtension("WEBGL_debug_renderer_info");
  BOOT.gpu = info ? gl.getParameter(info.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);
  SOFT = /swiftshader|llvmpipe|softpipe|lavapipe|software/i.test(String(BOOT.gpu));
  FLOAT_ACC = !!(gl.getExtension("EXT_color_buffer_float") && gl.getExtension("EXT_float_blend"));
  gl.getExtension("OES_texture_float_linear");
  if (SOFT) { SAMPLES = LEVELS.draft; console.warn("stage3d: 没有硬件 GPU（" + BOOT.gpu + "），三维拍降到 draft 质量渲染"); }
}

const TARGETS = new Map();      // "WxH" → render targets of that frame size
function targetsFor(w, h) {
  const k = w + "x" + h;
  if (TARGETS.has(k)) return TARGETS.get(k);
  while (TARGETS.size >= 2) { const [k0, T0] = TARGETS.entries().next().value; T0.all.forEach((t) => t.dispose()); TARGETS.delete(k0); }
  const opt = { type: THREE.HalfFloatType, format: THREE.RGBAFormat, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false, generateMipmaps: false };
  const depthTexture = () => { const d = new THREE.DepthTexture(w, h); d.type = THREE.UnsignedIntType; d.minFilter = d.magFilter = THREE.NearestFilter; return d; };
  const T = {};
  T.scene = new THREE.WebGLRenderTarget(w, h, { ...opt, depthBuffer: true, depthTexture: depthTexture(), samples: SAMPLES < 4 ? 4 : 0 });
  T.acc = new THREE.WebGLRenderTarget(w, h, { ...opt, type: FLOAT_ACC ? THREE.FloatType : THREE.HalfFloatType });
  T.bloom = []; let bw = w, bh = h;
  for (let k2 = 0; k2 < 6; k2++) { bw = Math.max(2, bw >> 1); bh = Math.max(2, bh >> 1); T.bloom.push(new THREE.WebGLRenderTarget(bw, bh, opt)); }
  T.up = T.bloom.slice(0, 5).map((b) => new THREE.WebGLRenderTarget(b.width, b.height, opt));
  T.all = [T.scene, T.acc, ...T.bloom, ...T.up];
  TARGETS.set(k, T);
  return T;
}

// one sub-sample → the running average. Small residual defocus and fog are added here from the depth of the sub-sample.
const RESOLVE = pass(`
  #include <packing>
  uniform sampler2D tC, tD; uniform vec2 uRes; uniform float uW, uNear, uFar, uAp, uFocus, uMax, uClamp, s3i; uniform int uTaps;
  uniform float uVol, uVolG, uVolH, uVolMax; uniform vec3 uVolC, uVolA, uSunDir, uBeamO; uniform vec2 uBeam; uniform mat4 uSunM, uInvP, uCamW; uniform sampler2D tS; uniform float uHasS, uVolBase, uVolNoise, s3time, s3w; varying vec2 vUv;
  ${GLSL_NOISE}
  float zAt(vec2 uv){ return -perspectiveDepthToViewZ(texture2D(tD, uv).x, uNear, uFar); }
  float coc(float z){ return min(uMax, uAp * abs(z - uFocus) / max(z, 1e-3)); }
  // one invalid pixel (0/0, pow of a negative number) would grow into a black square in the glow: it is left out (alpha -1) and filled from its neighbours
  vec4 soft(vec4 c){ if (!s3fine(c)) return vec4(0.0, 0.0, 0.0, -1.0); float m = max(c.r, max(c.g, c.b)); return m > uClamp ? vec4(c.rgb * (uClamp / m), c.a) : c; }
  vec4 fill(){ vec4 s = vec4(0.0); float w = 0.0; for (int k = 0; k < 8; k++) { float a = 0.785398 * float(k); vec4 q = soft(texture2D(tC, vUv + vec2(cos(a), sin(a)) * (k % 2 == 0 ? 2.0 : 2.83) / uRes)); if (q.a >= 0.0) { s += q; w += 1.0; } } return w > 0.0 ? s / w : vec4(0.0, 0.0, 0.0, 1.0); }
  void main(){
    vec4 c = soft(texture2D(tC, vUv)); if (c.a < 0.0) c = fill(); float z0 = zAt(vUv);
    if (uTaps > 0) {
      float c0 = coc(z0), ph = 6.2831853 * fract(s3ign(gl_FragCoord.xy) + s3i * 0.618034); vec4 s = c; float w = 1.0;
      for (int k = 0; k < 48; k++) { if (k >= uTaps) break;
        float r = sqrt((float(k) + 0.5) / float(uTaps)) * uMax, a = float(k) * 2.399963 + ph; vec2 uv = vUv + vec2(cos(a), sin(a)) * r / uRes;
        float z = zAt(uv), cz = coc(z); if (z > z0 + 0.02 * z0) cz = min(cz, c0);      // the background never bleeds over a sharp foreground edge
        vec4 q = soft(texture2D(tC, uv)); if (q.a < 0.0) continue; float k2 = smoothstep(r - 1.0, r + 1.0, cz); s += q * k2; w += k2; }
      c = s / w;
    }
    if (uVol > 0.0) {      // light in the air: march the view ray through the key light's shadow map
      vec4 q = uInvP * vec4(vUv * 2.0 - 1.0, 0.5, 1.0); vec3 dv = normalize(q.xyz / q.w); float len = min(z0 / max(1e-3, -dv.z), uVolMax);
      vec3 ro = uCamW[3].xyz, rd = mat3(uCamW) * dv; const int NS = 14; float st = len / float(NS), t = st * fract(s3ign(gl_FragCoord.xy + 17.0) + s3i * 0.618034), tr = 1.0; vec3 sum = vec3(0.0);
      float mu = dot(rd, uSunDir), ph = (1.0 - uVolG * uVolG) / (12.566 * pow(1.0 + uVolG * uVolG - 2.0 * uVolG * mu, 1.5));
      for (int k = 0; k < NS; k++) { vec3 p = ro + rd * t; float den = uVol * exp(-max(0.0, p.y - uVolBase) / uVolH);
        if (uVolNoise > 0.0) den *= max(0.0, 1.0 + uVolNoise * 2.0 * s3n(p / uVolH * 2.2 + vec3(s3time * 0.12, -s3time * 0.05, 0.0)));
        float lit = 1.0; if (uHasS > 0.5) { vec4 sc = uSunM * vec4(p, 1.0); sc.xyz /= sc.w; if (sc.x > 0.0 && sc.x < 1.0 && sc.y > 0.0 && sc.y < 1.0 && sc.z < 1.0) lit = step(sc.z - 0.002, unpackRGBAToDepth(texture2D(tS, sc.xy))); }
        float a = 1.0 - exp(-den * st); if (uBeam.x > 0.0) { vec3 bv = p - uBeamO; float bl = dot(bv, -uSunDir), br = length(bv + uSunDir * bl) / max(1e-3, uBeam.x * bl); lit *= bl > 0.0 ? (1.0 - smoothstep(0.35, 1.0, br)) * min(4.0, pow(uBeam.y / max(0.1, bl), 1.5)) : 0.0; } sum += tr * a * (uVolC * lit * ph * 12.566 + uVolA); tr *= 1.0 - a; t += st; }
      c = vec4(c.rgb * tr + sum, 1.0 - (1.0 - c.a) * tr);
    }
    gl_FragColor = s3fine(c) ? c * uW : vec4(0.0, 0.0, 0.0, uW);
  }`, { tC: { value: null }, tD: { value: null }, uRes: U.s3res, uW: { value: 1 }, uNear: { value: 0.1 }, uFar: { value: 100 }, uAp: { value: 0 }, uFocus: { value: 10 }, uMax: { value: 0 }, uClamp: { value: 18 }, uTaps: { value: 0 }, s3i: U.s3i,
  uVol: { value: 0 }, uVolG: { value: 0.55 }, uVolH: { value: 2 }, uVolMax: { value: 40 }, uVolC: { value: new THREE.Color(1, 1, 1) }, uVolA: { value: new THREE.Color(0, 0, 0) }, uSunDir: { value: new THREE.Vector3(0, 1, 0) }, uBeamO: { value: new THREE.Vector3() }, uBeam: { value: new THREE.Vector2() }, uVolBase: { value: 0 }, uVolNoise: { value: 0.4 },
  uSunM: { value: new THREE.Matrix4() }, uInvP: { value: new THREE.Matrix4() }, uCamW: { value: new THREE.Matrix4() }, tS: { value: null }, uHasS: { value: 0 }, s3time: U.s3time, s3w: U.s3w },
{ blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneFactor, transparent: true });

const BRIGHT = pass(`uniform sampler2D tC; uniform vec2 uPx; uniform float uT; varying vec2 vUv; ${GLSL_FINE}
  vec3 g(vec2 o){ vec4 q = texture2D(tC, vUv + o * uPx); if (!s3fine(q)) return vec3(0.0); vec3 c = q.rgb; float l = max(c.r, max(c.g, c.b)); return c * smoothstep(uT, uT * 1.9 + 0.4, l) / (1.0 + 0.08 * l); }
  void main(){ gl_FragColor = vec4((g(vec2(-0.5)) + g(vec2(0.5)) + g(vec2(0.5, -0.5)) + g(vec2(-0.5, 0.5))) * 0.25, 1.0); }`, { tC: { value: null }, uPx: { value: new THREE.Vector2() }, uT: { value: 1 } });
const DOWN = pass(`uniform sampler2D tC; uniform vec2 uPx; varying vec2 vUv;
  vec3 g(float x, float y){ return texture2D(tC, vUv + vec2(x, y) * uPx).rgb; }
  void main(){ vec3 c = g(0.,0.) * 0.125 + (g(-1.,-1.) + g(1.,-1.) + g(-1.,1.) + g(1.,1.)) * 0.125 + (g(-2.,0.) + g(2.,0.) + g(0.,-2.) + g(0.,2.)) * 0.0625 + (g(-2.,-2.) + g(2.,-2.) + g(-2.,2.) + g(2.,2.)) * 0.03125; gl_FragColor = vec4(c, 1.0); }`,
{ tC: { value: null }, uPx: { value: new THREE.Vector2() } });
const UP = pass(`uniform sampler2D tC, tL; uniform vec2 uPx; uniform float uR; varying vec2 vUv;
  vec3 g(float x, float y){ return texture2D(tC, vUv + vec2(x, y) * uPx * 1.2).rgb; }
  void main(){ vec3 c = (g(0.,0.) * 4.0 + (g(-1.,0.) + g(1.,0.) + g(0.,-1.) + g(0.,1.)) * 2.0 + g(-1.,-1.) + g(1.,-1.) + g(-1.,1.) + g(1.,1.)) / 16.0; gl_FragColor = vec4(texture2D(tL, vUv).rgb + c * uR, 1.0); }`,
{ tC: { value: null }, tL: { value: null }, uPx: { value: new THREE.Vector2() }, uR: { value: 0.75 } });

// the averaged picture → bloom, grade, tone curve, sRGB, dither. Output is premultiplied (alpha 1 when the beat has a page behind it).
const FINISH = pass(`uniform sampler2D tC, tB; uniform float uBloom, uExp, uSat, uCon, uSolid, uGrain, uVig; uniform vec3 uGain, uBgS, uBgT; uniform vec2 uRes; varying vec2 vUv;
  ${GLSL_NOISE} ${TONE_GLSL}
  vec3 enc(vec3 c){ return mix(1.055 * pow(max(c, vec3(1e-7)), vec3(1.0 / 2.4)) - 0.055, 12.92 * c, step(c, vec3(0.0031308))); }
  void main(){
    vec4 a = texture2D(tC, vUv); vec3 b = texture2D(tB, vUv).rgb * uBloom; float al = clamp(a.a, 0.0, 1.0);
    vec3 c = a.rgb; float bl = max(b.r, max(b.g, b.b));
    if (uSolid < 0.5) { al = max(al, clamp(1.0 - exp(-bl * 1.6), 0.0, 1.0)); c = (c + b) / max(al, 1e-4); } else c += b;
    c *= uGain * uExp;
    float l = dot(c, vec3(0.2126, 0.7152, 0.0722)); c = max(vec3(0.0), mix(vec3(l), c, uSat));
    if (uCon != 1.0) c = 0.18 * pow(c / 0.18, vec3(uCon));
    if (uVig > 0.0) { vec2 q = (vUv - 0.5) * vec2(min(1.0, uRes.x / uRes.y), min(1.0, uRes.y / uRes.x)) * 2.0; c *= 1.0 - uVig * smoothstep(0.35, 1.5, dot(q, q)); }
    vec3 o = s3Tone(c);
    vec3 e = enc(o);
    // the page colour is hit exactly: what is left between curve(bg) and the style's bg is added back where the picture is plain page
    if (uSolid > 0.5) { float near = 1.0 - smoothstep(0.0, 0.06, length(o - uBgT)); e += (enc(uBgS) - enc(uBgT)) * near; }
    vec3 r = s3h3(vec3(gl_FragCoord.xy, 3.0)), r2 = s3h3(vec3(gl_FragCoord.xy, 7.0));
    e += (r + r2 - 1.0) / 255.0 + (r.x - 0.5) * uGrain;
    e = clamp(e, 0.0, 1.0);
    gl_FragColor = uSolid > 0.5 ? vec4(e, 1.0) : vec4(e * al, al);
  }`, { tC: { value: null }, tB: { value: null }, uBloom: { value: 0.05 }, uExp: { value: 1 }, uSat: { value: 1 }, uCon: { value: 1 }, uSolid: { value: 1 }, uGrain: { value: 0 }, uVig: { value: 0 }, uGain: { value: new THREE.Color(1, 1, 1) }, uBgS: { value: new THREE.Color() }, uBgT: { value: new THREE.Color() }, uRes: U.s3res });

// ================================================================ 4 · light: a painted studio (environment) + a key lamp + a dome of soft lamps
// Angles in degrees as seen by the viewer: az 0 = from the camera, +90 = from the right, 180 = from behind; el = height.
const dirOf = (az, el) => new THREE.Vector3(Math.sin(az * DEG) * Math.cos(el * DEG), Math.sin(el * DEG), Math.cos(az * DEG) * Math.cos(el * DEG));
const MAXB = 12;
const ENV_UNI = () => ({ uNB: { value: 0 }, uBc: { value: Array.from({ length: MAXB }, () => new THREE.Vector3()) }, uBr: { value: Array.from({ length: MAXB }, () => new THREE.Vector3()) }, uBu: { value: Array.from({ length: MAXB }, () => new THREE.Vector3()) },
  uBcol: { value: Array.from({ length: MAXB }, () => new THREE.Vector4()) }, uBs: { value: Array.from({ length: MAXB }, () => new THREE.Vector4()) }, uTop: { value: new THREE.Color() }, uHor: { value: new THREE.Color() }, uGnd: { value: new THREE.Color() }, uPow: { value: 0.5 },
  uSunD: { value: new THREE.Vector3(0, 1, 0) }, uSunC: { value: new THREE.Color(0, 0, 0) }, uSunR: { value: 0.02 }, uGlow: { value: 0 }, uCloud: { value: 0 }, uSeam: { value: new THREE.Vector2(-0.05, 0.02) }, uTb: { value: Array.from({ length: 7 }, () => new THREE.Vector4()) }, uTc: { value: Array.from({ length: 7 }, () => new THREE.Vector3()) }, uNT: { value: 0 } });
const ENV_GLSL = `
uniform int uNB; uniform vec3 uBc[${MAXB}], uBr[${MAXB}], uBu[${MAXB}]; uniform vec4 uBcol[${MAXB}], uBs[${MAXB}]; uniform vec3 uTop, uHor, uGnd, uSunD, uSunC; uniform float uPow, uSunR, uGlow, uCloud; uniform vec2 uSeam; uniform int uNT; uniform vec4 uTb[7]; uniform vec3 uTc[7];
vec3 s3Sky(vec3 d, float gnd){
  vec3 c = mix(uHor, uTop, pow(clamp(d.y, 0.0, 1.0), uPow));
  float mu = clamp(dot(d, uSunD), -1.0, 1.0), ang = acos(mu);
  if (uCloud > 0.0 && d.y > -0.02) { vec3 q = vec3(d.x, 0.0, d.z) / (max(d.y, 0.0) + 0.16); float n = s3fbm(q * 1.1 + 3.0) + 0.5 * s3fbm(q * 3.1);
    float cl = smoothstep(0.02, 0.62, n) * uCloud * smoothstep(0.0, 0.18, d.y); c = mix(c, mix(uHor * 1.25, vec3(dot(uHor, vec3(0.4))) + uSunC * 0.012, 0.45), cl); }
  c += uSunC * (uGlow * (exp(-ang * 3.2) * 0.022 + exp(-ang * 11.0) * 0.06) + (1.0 - smoothstep(uSunR * 0.8, uSunR * 1.15, ang)));
  for (int i = 0; i < 7; i++) { if (i >= uNT) break; float h = length(d.xz), sn = (d.x * cos(uTb[i].x) - d.z * sin(uTb[i].x)) / max(h, 1e-4), cs = (d.x * sin(uTb[i].x) + d.z * cos(uTb[i].x)) / max(h, 1e-4); if (cs < 0.2) continue;      // neon signs far down the street, out of focus
    c += uTc[i] * exp(-sn * sn / (uTb[i].y * uTb[i].y)) * smoothstep(uTb[i].z - 0.035, uTb[i].z + 0.035, d.y) * (1.0 - smoothstep(uTb[i].w - 0.05, uTb[i].w + 0.05, d.y)); }
  return mix(c, uGnd, gnd * (1.0 - smoothstep(uSeam.x, uSeam.y, d.y)));
}
vec3 s3Env(vec3 d){
  vec3 c = s3Sky(d, 1.0);
  for (int i = 0; i < ${MAXB}; i++) { if (i >= uNB) break;
    float t = dot(d, uBc[i]); if (t <= 0.02) continue;
    vec2 p = vec2(dot(d, uBr[i]), dot(d, uBu[i])) / t, h = uBs[i].xy; float so = uBs[i].z, rr = min(h.x, h.y) * 0.18;
    vec2 q = abs(p) - h + rr; float sd = length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - rr;
    float m = 1.0 - smoothstep(-so, so, sd); vec2 e = p / h; float f = mix(1.0, exp(-1.4 * dot(e, e)), uBs[i].w);
    if (uBcol[i].w > 0.0) c *= 1.0 - m * uBcol[i].w;      // a black flag: takes light away, gives metal its dark edges
    else c += uBcol[i].rgb * m * f; }
  return c;
}`;
const ENVBAKE = pass(`${GLSL_NOISE} ${ENV_GLSL} varying vec2 vUv; void main(){ float a = (vUv.x - 0.5) * 6.2831853, b = (vUv.y - 0.5) * 3.14159265; gl_FragColor = vec4(min(s3Env(vec3(cos(b) * cos(a), sin(b), cos(b) * sin(a))), vec3(200.0)), 1.0); }`, ENV_UNI());

const temp = (k) => { const m = { 2700: "#ffb46b", 3200: "#ffc489", 3800: "#ffd3a6", 4300: "#ffdfc0", 5000: "#ffebd8", 5600: "#fff4ea", 6500: "#ffffff", 7500: "#e6eeff", 9000: "#d2e0ff", 12000: "#bcd0ff" }; return cssColor(m[k] || "#ffffff"); };
const colOf = (v) => (typeof v === "number" ? temp(v) : cssColor(v));

// every rig is a function of the page: { page: linear page colour, light: page is light, accent, accent2 } → a full light plan
const mixc = (a, b, u) => a.clone().lerp(b, u);
const WHITE = new THREE.Color(1, 1, 1);
function hueOf(c, sat = 1) { const k = Math.max(c.r, c.g, c.b, 1e-4); return WHITE.clone().lerp(new THREE.Color(c.r / k, c.g / k, c.b / k), sat); }      // the hue of a colour at full brightness
const RIGS = {
  // white (or page-coloured) seamless paper, one huge softbox top left, a long top strip, black flags at both sides
  product: (p) => {
    const t = hueOf(p.page, p.light ? 0.35 : 0.22);
    return { page: p.light || lumOf(p.page) > 0.035 ? p.page : cssColor("#eeece7"),
      env: { top: t.clone().multiplyScalar(0.26), hor: t.clone().multiplyScalar(0.66), pow: 0.55 },
      boxes: [{ az: 4, el: 0, w: 84, h: 50, flag: 0.62, soft: 0.45 }, { az: -46, el: 38, w: 60, h: 46, c: 5600, i: 5.6, fall: 0.55, soft: 0.035 }, { az: 60, el: 20, w: 17, h: 82, c: 7500, i: 3.4, fall: 0.35, soft: 0.03 }, { az: 180, el: 60, w: 96, h: 20, c: 6500, i: 6, fall: 0.3, soft: 0.04 },
        { az: 161, el: 16, w: 10, h: 80, c: 6500, i: 5, fall: 1.1, soft: 0.05 }, { az: -152, el: 14, w: 8, h: 78, c: 5600, i: 4.5, fall: 1.1, soft: 0.05 }, { az: 97, el: 8, w: 24, h: 96, flag: 0.88, soft: 0.14 }, { az: -98, el: 6, w: 20, h: 96, flag: 0.88, soft: 0.14 }],
      key: { az: -40, el: 48, i: 2.5, c: 5000, size: 8 }, dome: { i: 0.95, c: t }, amb: 0.36, bloom: 0.02, exposure: 1,
      ground: { kind: "sweep", shade: [0.62, 0.72], pool: 0.10, refl: 0.05, rough: 0.55 } };
  },
  // a black room: two strip boxes that draw long highlights, an overhead box, coloured rim from the accent, glossy dark floor
  dark_stage: (p) => {
    const a = hueOf(p.accent, 0.5), b = hueOf(p.accent2, 0.4);
    return { page: lumOf(p.page) < 0.05 ? p.page : cssColor("#0c0d10"),
      env: { top: new THREE.Color(0.012, 0.013, 0.016), hor: new THREE.Color(0.03, 0.031, 0.036), pow: 0.5 },
      boxes: [{ az: -56, el: 24, w: 17, h: 88, c: 4300, i: 8.5, fall: 0.4, soft: 0.035 }, { az: 70, el: 20, w: 10, h: 92, c: 9000, i: 6.5, fall: 0.3, soft: 0.03 }, { az: -14, el: 66, w: 52, h: 18, c: 5600, i: 4.5, fall: 0.7, soft: 0.05 }, { az: 180, el: 58, w: 80, h: 16, c: 5600, i: 6, fall: 0.4, soft: 0.05 },
        { az: 158, el: 22, w: 22, h: 70, c: a, i: 9, fall: 0.3, soft: 0.05 }, { az: -152, el: 18, w: 16, h: 70, c: b, i: 7, fall: 0.3, soft: 0.05 }, { az: 14, el: 6, w: 70, h: 16, c: 5000, i: 0.32, fall: 0.8, soft: 0.2 }],
      key: { az: -34, el: 56, i: 2.4, c: 4300, size: 6 }, dome: { i: 0.42, c: new THREE.Color(0.86, 0.92, 1) }, amb: 0.5, bloom: 0.03, exposure: 1,
      ground: { kind: "mirror", shade: [0.7, 0.6], pool: 0.05, refl: 0.36, rough: 0.10 } };
  },
  // low sun from behind, warm haze, long soft shadows towards the viewer
  sunset: () => ({ page: null, sky: true, env: { top: cssColor("#27407a").multiplyScalar(0.55), hor: cssColor("#ff9a5a").multiplyScalar(1.05), pow: 0.42 }, sun: { az: 158, el: 9, r: 1.6, c: "#ffb066", i: 26, glow: 1.3 }, cloud: 0.55,
    boxes: [{ az: -34, el: 30, w: 96, h: 62, c: "#ffd2a6", i: 2.5, fall: 0.75, soft: 0.22 }, { az: 46, el: 12, w: 56, h: 40, c: "#ffc08c", i: 1.5, fall: 0.8, soft: 0.25 }, { az: -8, el: 74, w: 70, h: 40, c: "#a9c2ff", i: 0.8, fall: 0.8, soft: 0.25 }],
    key: { az: 152, el: 13, i: 5.8, c: "#ff9d55", size: 2.2 }, second: { az: -30, el: 30, i: 1.5, c: "#ffc497" }, dome: { i: 0.95, c: "#c9bfe0" }, amb: 0.85, bloom: 0.055, exposure: 1, ground: { kind: "matte", color: "#6b4a42", shade: [0.75, 0.6], pool: 0, refl: 0.16, rough: 0.35, haze: 1 } }),
  // hard sun, blue sky
  noon: () => ({ page: null, sky: true, env: { top: cssColor("#2f7bd6").multiplyScalar(0.8), hor: cssColor("#cfe6fb").multiplyScalar(1.1), pow: 0.55 }, sun: { az: -38, el: 58, r: 1.4, c: "#fff1d8", i: 60, glow: 0.35 }, cloud: 0.75,
    boxes: [], key: { az: -38, el: 56, i: 4.2, c: "#ffeccf", size: 0.7 }, dome: { i: 0.95, c: "#b9d4ff" }, amb: 0.45, bloom: 0.02, exposure: 1, ground: { kind: "matte", color: "#d9d2c4", shade: [0.72, 0.6], pool: 0, refl: 0, rough: 0.6, haze: 1 } }),
  overcast: () => ({ page: null, sky: true, env: { top: cssColor("#c3cbd3").multiplyScalar(0.95), hor: cssColor("#e6e9ec").multiplyScalar(0.95), pow: 0.8 }, cloud: 0.35, boxes: [{ az: -20, el: 70, w: 120, h: 80, c: 7500, i: 0.8, fall: 0.8, soft: 0.4 }, { az: 100, el: 6, w: 30, h: 100, flag: 0.55, soft: 0.2 }, { az: -110, el: 6, w: 30, h: 100, flag: 0.55, soft: 0.2 }],
    key: { az: -25, el: 66, i: 1.1, c: 7500, size: 22 }, dome: { i: 1.7, c: "#eef3f8" }, amb: 0.4, bloom: 0.04, exposure: 1, ground: { kind: "matte", color: "#b9bdbf", shade: [0.4, 0.75], pool: 0, refl: 0.04, rough: 0.5, haze: 1 } }),
  // night street: neon tubes in two colours, wet asphalt
  night_neon: (p) => { const a = hueOf(p.accent, 1), b0 = toOklch(p.accent), b = hueOf(p.accent2 && ((d) => Math.min(d, 360 - d))(Math.abs(toOklch(p.accent2)[2] - b0[2]) % 360) > 75 ? p.accent2 : fromOklch(0.72, 0.17, b0[2] + 165), 1);
    const w = colOf(3200); return { page: null, sky: true, env: { top: new THREE.Color(0.006, 0.007, 0.014), hor: b.clone().multiplyScalar(0.02).add(new THREE.Color(0.010, 0.011, 0.019)), pow: 0.35 },
      tubes: [{ az: 152, w: 0.9, lo: 5, hi: 34, c: b, i: 0.9 }, { az: 163, w: 0.55, lo: 9, hi: 22, c: a, i: 1.3 }, { az: 172.5, w: 1.3, lo: 4, hi: 13, c: w, i: 0.35 }, { az: 184, w: 0.7, lo: 6, hi: 27, c: a, i: 1.0 }, { az: 193, w: 0.5, lo: 11, hi: 19, c: b, i: 1.4 }, { az: 202, w: 1.0, lo: 5, hi: 38, c: b, i: 0.7 }, { az: 213, w: 0.7, lo: 7, hi: 25, c: a, i: 1.0 }],
      boxes: [{ az: -66, el: 24, w: 5, h: 74, c: a, i: 34, fall: 0, soft: 0.02 }, { az: -44, el: 40, w: 44, h: 3.5, c: a, i: 26, fall: 0, soft: 0.02 }, { az: 62, el: 20, w: 5, h: 80, c: b, i: 30, fall: 0, soft: 0.02 }, { az: 80, el: 34, w: 4, h: 60, c: b, i: 22, fall: 0, soft: 0.02 },
        { az: 165, el: 26, w: 40, h: 6, c: a, i: 20, fall: 0, soft: 0.03 }, { az: -170, el: 12, w: 50, h: 5, c: b, i: 16, fall: 0, soft: 0.03 }, { az: 0, el: 78, w: 60, h: 20, c: 9000, i: 1.2, fall: 0.7, soft: 0.1 }],
      key: { az: -58, el: 38, i: 1.7, c: a, size: 5 }, second: { az: 60, el: 26, i: 1.5, c: b }, dome: { i: 0.16, c: "#8fa6ff" }, amb: 0.7, bloom: 0.075, exposure: 1, ground: { kind: "wet", color: "#0a0b0f", shade: [0.6, 0.5], pool: 0, refl: 0.85, rough: 0.16, haze: 0.5, asphalt: true } }; },
  // warm spots on a plaster wall behind the object
  gallery: () => ({ page: null, wall: "#d8cfc2", env: { top: cssColor("#5a4d41").multiplyScalar(0.35), hor: cssColor("#a08c78").multiplyScalar(0.45), pow: 0.6 },
    boxes: [{ az: -34, el: 58, w: 26, h: 26, c: 3200, i: 17, fall: 0.6, soft: 0.05 }, { az: 30, el: 62, w: 20, h: 20, c: 3200, i: 12, fall: 0.6, soft: 0.05 }, { az: 90, el: 14, w: 26, h: 90, flag: 0.8, soft: 0.08 }, { az: -95, el: 20, w: 18, h: 60, c: 5000, i: 1.6, fall: 0.5, soft: 0.1 }],
    key: { az: -30, el: 54, i: 3.2, c: 3800, size: 3.4 }, dome: { i: 0.55, c: "#ffe9d2" }, amb: 0.5, bloom: 0.05, exposure: 1, ground: { kind: "mirror", color: "#5d4a3a", shade: [0.7, 0.6], pool: 0, refl: 0.22, rough: 0.28, haze: 0 } }),
  // close to the thing: one very large box, shallow focus
  macro: (p) => { const q = RIGS.product(p); q.boxes[1] = { az: -36, el: 40, w: 104, h: 84, c: 5600, i: 3.6, fall: 0.85, soft: 0.08 }; q.key.size = 14; q.blur = 16; q.ground.pool = 0.06; return q; },
};

// contact-hardening shadow filter used by every material: a blocker search, then a rotated disc of taps. The lamp's own area is
// covered by moving the lamp between sub-samples; the disc only fills the gap between two of them (shadowRadius = that gap).
const SHADOW_FN = `
  float getShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
    vec3 sc = shadowCoord.xyz / shadowCoord.w;
    vec3 dx = dFdx(sc), dy = dFdy(sc); float det = dx.x * dy.y - dx.y * dy.x; vec2 gr = vec2(0.0);
    if (abs(det) > 1e-14) gr = clamp(vec2(dy.y * dx.z - dx.y * dy.z, dx.x * dy.z - dy.x * dx.z) / det, -2.2, 2.2);      // depth slope of the receiver over the map
    if (sc.x < 0.0 || sc.x > 1.0 || sc.y < 0.0 || sc.y > 1.0 || sc.z > 1.0) return 1.0;
    float ph = 6.2831853 * fract(s3ign(gl_FragCoord.xy) + s3i * 0.618034), px = 1.0 / shadowMapSize.x; sc.z += shadowBias;
    int nb = s3cnt > 7.5 ? 6 : 10, nf = s3cnt > 7.5 ? 9 : (s3cnt > 1.5 ? 16 : 32); float rs = clamp(shadowRadius * 0.45, px * 2.0, 0.11), zb = 0.0, cb = 0.0;
    for (int k = 0; k < 10; k++) { if (k >= nb) break; float r = sqrt((float(k) + 0.5) / float(nb)) * rs, a = float(k) * 2.399963 + ph; vec2 o = vec2(cos(a), sin(a)) * r; float zz = sc.z + dot(gr, o);
      float d = unpackRGBAToDepth(texture2D(shadowMap, sc.xy + o)); if (d < zz - abs(shadowBias)) { zb += d; cb += 1.0; } }
    if (cb < 0.5) return 1.0;
    float rf = clamp((sc.z - zb / cb) * shadowRadius, px * 1.1, 0.11), s = 0.0;
    for (int k = 0; k < 32; k++) { if (k >= nf) break; float r = sqrt((float(k) + 0.5) / float(nf)) * rf, a = float(k) * 2.399963 + ph; vec2 o = vec2(cos(a), sin(a)) * r;
      s += step(sc.z + dot(gr, o), unpackRGBAToDepth(texture2D(shadowMap, sc.xy + o))); }
    return s / float(nf);
  }
  float getShadowThree(`;
const SHADOW_CHUNK = THREE.ShaderChunk.shadowmap_pars_fragment.replace("float getShadow(", SHADOW_FN);

// ================================================================ 5 · materials: three's physical material + procedural micro-detail + ray-traced glass
const SHARED = { ...U,
  s3back: { value: null }, s3backD: { value: null }, s3gb: { value: null }, s3VP: { value: new THREE.Matrix4() }, s3nf: { value: new THREE.Vector2(0.1, 100) }, s3page: { value: new THREE.Color(0, 0, 0) }, s3pageOn: { value: 0 }, s3clear: { value: 0 }, s3fwd: { value: new THREE.Vector3(0, 0, -1) },
  s3keyD: { value: new THREE.Vector3(0, 1, 0) }, s3keyC: { value: new THREE.Color(1, 1, 1) }, s3clip: { value: 0 }, s3gy: { value: 0 }, s3gocc: { value: 0 }, s3inv: { value: null }, s3rot: { value: new THREE.Vector2(1, 0) } };
const PARS = `
uniform float s3i, s3cnt, s3amb, s3spec, s3envGain, s3probeOn, s3time, s3w, s3clip, s3gy, s3gocc; uniform vec2 s3res, s3rot; uniform vec3 s3keyD, s3keyC; uniform mat3 normalMatrix; uniform mat4 modelMatrix;
varying vec3 vS3P, vS3O, vS3W;
${GLSL_NOISE}
float s3fw;
float s3fade(float f){ return 1.0 - smoothstep(0.22, 0.7, f * s3fw); }      // detail finer than a pixel fades out instead of flickering
vec2 s3rnd(float k){ return fract(s3h3(vec3(gl_FragCoord.xy, k)).xy + s3i * vec2(0.7548777, 0.5698403)); }      // a fixed random start per pixel, then an even sequence over the sub-samples
`;
const ENV_CHUNK = `
#ifdef USE_ENVMAP
  #ifdef S3_PROBE
    uniform samplerCube s3probe; uniform vec3 s3probeP; uniform float s3probeR;
  #endif
  vec3 s3EnvAt(vec3 d, float r){
    vec3 q = vec3(d.x * s3rot.x + d.z * s3rot.y, d.y, d.z * s3rot.x - d.x * s3rot.y);
    vec3 c = textureCubeUV(envMap, q, r).rgb * s3envGain;
    #ifdef S3_PROBE
      vec3 o = vS3W - s3probeP; float b = dot(o, d), t = -b + sqrt(max(0.0, b * b - dot(o, o) + s3probeR * s3probeR)); vec3 pd = o + d * t;
      vec4 k = textureLod(s3probe, pd, r * 7.0); c = mix(c, k.rgb / max(k.a, 1e-3), clamp(k.a, 0.0, 1.0) * s3probeOn * (1.0 - smoothstep(0.45, 0.8, r)));
    #endif
    if (d.y < -0.01 && s3gocc > 0.0) c *= mix(0.16, 1.0, 1.0 - exp(-max(0.0, vS3W.y - s3gy) / -d.y * s3gocc));      // close to the floor a downward reflection meets the object's own shadow
    return c; }
#endif
` + THREE.ShaderChunk.envmap_physical_pars_fragment.replace(/textureCubeUV\( envMap, reflectVec, roughness \)/g, "vec4(s3EnvAt(reflectVec, roughness), 1.0)");
if (!ENV_CHUNK.includes("s3EnvAt(reflectVec")) console.warn("stage3d: three.js 的环境反射代码变了，反射强度控制不可用");

// h: { key, uniforms, vpars, vert, pars, color, rough, bump: "height of point p", post, out, defines }
function patch(m, h = {}) {
  m.userData.s3 = h; m.shadowSide = THREE.DoubleSide; m.defines = Object.assign(m.defines || {}, h.defines || {});
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, SHARED, h.uniforms || {});
    let v = sh.vertexShader, f = sh.fragmentShader;
    v = v.replace("#include <common>", "#include <common>\nvarying vec3 vS3P, vS3O, vS3W;\n" + (h.vert ? "uniform float s3time;\n" + GLSL_NOISE : "") + (h.vpars || ""))
      .replace("#include <begin_vertex>", "#include <begin_vertex>\n vS3P = position; vS3O = normal;\n#ifdef USE_INSTANCING\n vS3P += instanceMatrix[3].xyz * 1.7;\n#endif\n" + (h.vert || ""))
      .replace("#include <project_vertex>", "#include <project_vertex>\n { vec4 q = vec4(transformed, 1.0);\n#ifdef USE_INSTANCING\n q = instanceMatrix * q;\n#endif\n vS3W = (modelMatrix * q).xyz; }");
    const bump = h.bump ? `{ vec3 p0 = vS3P; float e = 0.0012; float h0 = s3H(p0); vec3 g = (vec3(s3H(p0 + vec3(e, 0, 0)), s3H(p0 + vec3(0, e, 0)), s3H(p0 + vec3(0, 0, e))) - h0) / e;
      g = normalMatrix * g * length(modelMatrix[0].xyz); normal = normalize(normal - (g - dot(g, normal) * normal)); }` : "";
    f = f.replace("#include <common>", "#include <common>\n" + PARS + (h.march || "") + (h.pars || "") + (h.bump ? `\nfloat s3H(vec3 p){ ${h.bump} }\n` : ""))
      .replace("#include <envmap_physical_pars_fragment>", ENV_CHUNK + (h.pars2 || ""))
      .replace("#include <shadowmap_pars_fragment>", SHADOW_CHUNK)
      .replace("#include <clipping_planes_fragment>", "#include <clipping_planes_fragment>\n s3fw = length(fwidth(vS3P)); if (s3clip > 0.5 && vS3W.y < s3gy) discard;")
      .replace("#include <color_fragment>", "#include <color_fragment>\n" + (h.color || ""))
      .replace("#include <metalnessmap_fragment>", "#include <metalnessmap_fragment>\n" + (h.rough || ""))
      .replace("#include <normal_fragment_maps>", "#include <normal_fragment_maps>\n" + bump + (h.normal || ""))
      .replace("#include <lights_fragment_maps>", "#include <lights_fragment_maps>\n#if defined( RE_IndirectDiffuse )\n { vec3 nw = inverseTransformDirection(normal, viewMatrix); iblIrradiance *= s3amb * (s3gocc > 0.0 ? mix(1.0, 0.25 + 0.75 * (1.0 - exp(-max(0.0, vS3W.y - s3gy) * s3gocc * 1.6)), 0.5 - 0.5 * nw.y) : 1.0); }\n#endif\n")
      .replace("#include <transmission_fragment>", `
        { float ks = smoothstep(0.16, 0.5, material.roughness); totalSpecular -= reflectedLight.directSpecular * (1.0 - ks);      // smooth surfaces mirror the painted lamps; the jittered key lamp would add dots
        #ifdef USE_CLEARCOAT
          clearcoatSpecularDirect = vec3(0.0);
        #endif
        }
      ` + (h.fixPost ? h.fixPost(h.post) : h.post || ""))
      .replace("#include <opaque_fragment>", (h.out || "") + "\n outgoingLight = s3safe(outgoingLight); diffuseColor.a = diffuseColor.a >= 0.0 && diffuseColor.a <= 1e3 ? diffuseColor.a : 1.0;\n#include <opaque_fragment>");
    if (h.march) f = marched(f);
    sh.vertexShader = v; sh.fragmentShader = f;
    if (h.onShader) h.onShader(sh);
  };
  m.customProgramCacheKey = () => "s3|" + (h.key || "") + "|" + codeOf(h) + "|" + JSON.stringify(h.defines || {});
  if (h.vert && !h.depth) {      // moved vertices need the same move in the shadow
    const dep = h.depth = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, side: THREE.DoubleSide });
    dep.onBeforeCompile = (sh) => { Object.assign(sh.uniforms, SHARED, h.uniforms || {}); sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nuniform float s3time;\n" + GLSL_NOISE + (h.vpars || "")).replace("#include <begin_vertex>", "#include <begin_vertex>\n vec3 vS3P = position, vS3O = normal;\n" + h.vert); };
    dep.customProgramCacheKey = () => "s3vd|" + (h.key || "") + "|" + hash((h.vpars || "") + h.vert);
  }
  return m;
}
const hash = (t) => { let x = 5381; for (let k = 0; k < t.length; k++) x = ((x * 33) ^ t.charCodeAt(k)) >>> 0; return x.toString(36) + t.length; };
// the compiled code is shared between looks whose code is the same, letter by letter. The key alone is only a name: with other settings the code
// under it can differ, and then the look that was compiled first (another beat, another part of the render) would be used for both
const HOOKS = ["vpars", "vert", "pars", "pars2", "march", "bump", "color", "rough", "normal", "post", "out", "fixPost", "onShader"], HASHED = new WeakMap();
const codeOf = (h) => { const t = HOOKS.map((k) => h[k] || "").join("|"), was = HASHED.get(h); if (was && was.t === t) return was.id; const id = hash(t); HASHED.set(h, { t, id }); return id; };
// a body given only by its distance function: the fragment shader walks to the surface inside a box, everything after that
// (material, lamps, reflections, shadows on it) runs as for a mesh, because the varyings are replaced by the point that was found
const MARCH = `
  bool s3March(vec3 ro, vec3 rd, float t0, float t1, out float t){ t = t0; for (int k = 0; k < S3_STEPS; k++) { float s = s3D(ro + rd * t); if (s < 0.0007 + 0.0004 * t * s3mE) return true; t += s * S3_RELAX; if (t > t1) return false; } return s3D(ro + rd * t) < 0.004; }
  vec2 s3box(vec3 ro, vec3 rd){ vec3 a = (-s3mH - ro) / rd, b = (s3mH - ro) / rd, lo = min(a, b), hi = max(a, b); return vec2(max(max(lo.x, lo.y), max(lo.z, 0.0)), min(hi.x, min(hi.y, hi.z))); }
`;
function marched(f) {
  const np = "#include <normal_pars_fragment>";
  f = f.replace(np, "").replace("#include <common>", "#include <common>\n" + np + `
    varying vec3 vS3B; uniform mat4 projectionMatrix; vec3 s3mW, s3mP, s3mV, s3mN;
    #if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
      uniform mat4 directionalShadowMatrix[ NUM_DIR_LIGHT_SHADOWS ]; vec4 s3mS[ NUM_DIR_LIGHT_SHADOWS ];
    #endif
    /*S3MACRO*/`);
  f = f.replace(/varying vec4 vDirectionalShadowCoord\[ NUM_DIR_LIGHT_SHADOWS \];/, "").replace("varying vec3 vS3P, vS3O, vS3W;", "varying vec3 vS3O;");
  f = f.replace("/*S3MACRO*/", "#define vS3P s3mP\n#define vS3W s3mW\n#define vViewPosition s3mV\n#define vNormal s3mN\n#define vDirectionalShadowCoord s3mS\n");
  f = f.replace("void main() {", MARCH + "\nvoid main() {\n" + `
    { vec3 ro = inverse(mat3(modelMatrix)) * (cameraPosition - modelMatrix[3].xyz), rd = normalize(vS3B - ro); vec2 b = s3box(ro, rd); float t; if (b.x > b.y || !s3March(ro, rd, b.x, b.y, t)) discard;
      s3mP = ro + rd * t; s3mW = (modelMatrix * vec4(s3mP, 1.0)).xyz; vec4 q = viewMatrix * vec4(s3mW, 1.0); s3mV = -q.xyz; vec3 nn = s3DN(s3mP); if (dot(nn, rd) > 0.0) nn = normalize(nn - rd * dot(nn, rd) * 1.02); s3mN = normalize(normalMatrix * nn); vec4 c = projectionMatrix * q; gl_FragDepth = clamp(c.z / c.w * 0.5 + 0.5, 0.0, 1.0);
      #if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
        for (int k = 0; k < NUM_DIR_LIGHT_SHADOWS; k++) s3mS[k] = directionalShadowMatrix[k] * vec4(s3mW + inverseTransformDirection(s3mN, viewMatrix) * 0.004, 1.0);
      #endif
    }`);
  return f;
}
const adopt = (m) => {      // plain three materials join the same light, shadows and clip plane
  if (!m || (m.userData && m.userData.s3) || !(m.isMeshStandardMaterial)) return m;
  return patch(m, { key: "plain" });
};

const anis = (dir, s) => `{ vec3 b = normalize(normalMatrix * (${dir})); vec3 t = cross(normal, b); float tl = length(t); float r1 = fract(0.5 + s3i * 0.618034), z = (r1 < 0.5 ? sqrt(2.0 * r1) - 1.0 : 1.0 - sqrt(2.0 - 2.0 * r1)) * 1.6; if (tl > 0.05) normal = normalize(normal + t / tl * z * ${s.toFixed(3)} * min(1.0, 0.35 + 0.16 * s3cnt)); }`;
const phys = (p, h) => patch(new THREE.MeshPhysicalMaterial(p), h);
const num = (v) => { const s = String(Number(v)); return /[.e]/.test(s) ? s : s + ".0"; };

function makeMats(S) {
  const T = S.tokens, uni = (o) => Object.fromEntries(Object.entries(o).map(([k, v]) => [k, { value: v }]));
  // o.color: any css colour / THREE.Color / token name; o.detail: size of the pattern (1 = natural for an object about 1 unit big); o.bump: 0…2 strength
  const col = (v, d) => (v === undefined || v === null ? cssColor(d) : typeof v === "string" && T[v] ? T[v].clone() : cssColor(v));
  const D = (o) => num(1 / (o.detail || 1)), B = (o, k) => num((o.bump ?? 1) * k), R = (o, d) => o.rough ?? d;
  const id = (o) => [o.detail || 1, o.bump ?? 1, o.dir || ""].join(",");
  const metal = (o, c, r, h) => phys({ color: col(o.color, c), metalness: 1, roughness: R(o, r), ...(o.three || {}) }, h);
  const handmade = "float w = s3n(p * 2.3 * DD) * 0.5 + 0.35 * s3n(p * 5.1 * DD); ";      // very slow waviness: reflections bend a little, like a real casting
  const M = {
    gold: (o = {}) => metal(o, "#ffcb6b", 0.13, { key: "gold" + id(o), bump: (handmade + `return ${B(o, 0.0024)} * w + ${B(o, 0.00005)} * s3n(p * 90.0 * DD) * s3fade(90.0 * DD);`).replaceAll("DD", D(o)), rough: `roughnessFactor *= 1.0 + 0.7 * s3fbm(vS3P * 7.0 * ${D(o)});` }),
    chrome: (o = {}) => metal(o, "#e9ecef", 0.035, { key: "chrome" + id(o), bump: (handmade + `return ${B(o, 0.0016)} * w;`).replaceAll("DD", D(o)), rough: `roughnessFactor += 0.035 * max(0.0, s3fbm(vS3P * 6.0 * ${D(o)}));` }),
    copper: (o = {}) => metal(o, "#f0986b", 0.17, { key: "copper" + id(o), bump: (handmade + `return ${B(o, 0.003)} * w + ${B(o, 0.00008)} * s3n(p * 70.0 * DD) * s3fade(70.0 * DD);`).replaceAll("DD", D(o)),
      color: `{ float ox = smoothstep(0.05, 0.6, s3fbm(vS3P * 3.1 * ${D(o)} + 7.0)); diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(0.62, 0.42, 0.40), ox * 0.55); }`, rough: `roughnessFactor *= 1.0 + 1.1 * max(0.0, s3fbm(vS3P * 3.1 * ${D(o)} + 7.0));` }),
    brushed: (o, c, r) => { const d = o.dir === "y" ? "p.yxz" : o.dir === "z" ? "p.zyx" : "p", ax = o.dir === "y" ? "vec3(0,1,0)" : o.dir === "z" ? "vec3(0,0,1)" : "vec3(1,0,0)", k = D(o);
      return metal(o, c, r, { key: "brushed" + id(o), pars: `float s3str(vec3 q){ return s3n(q * vec3(2.2, 95.0, 95.0) * ${k}) * s3fade(95.0 * ${k}) + 0.8 * s3n(q * vec3(1.1, 38.0, 38.0) * ${k}) * s3fade(38.0 * ${k}) + 0.45 * s3n(q * vec3(0.7, 15.0, 15.0) * ${k}); }`,
        color: `{ vec3 p = vS3P; diffuseColor.rgb *= 1.0 + 0.16 * s3str(${d}); }`, rough: `{ vec3 p = vS3P; roughnessFactor *= 1.0 + 0.45 * s3str(${d} + 3.0); }`, bump: `return ${B(o, 0.00042)} * s3str(${d});`, normal: anis(ax, 0.26 * (o.bump ?? 1)) }); },
    brushed_gold: (o = {}) => M.brushed(o, "#f8c266", 0.2), steel_brushed: (o = {}) => M.brushed(o, "#c3c8ce", 0.2),
    ceramic: (o = {}) => phys({ color: col(o.color, "#f1eee8"), roughness: R(o, 0.42), clearcoat: 1, clearcoatRoughness: 0.045, ior: 1.5, ...(o.three || {}) }, { key: "ceramic" + id(o), bump: (handmade + `return ${B(o, 0.004)} * w;`).replaceAll("DD", D(o)),
      color: `{ vec2 v = s3vor(vS3P * 26.0 * ${D(o)}); float sp = 1.0 - smoothstep(0.02, 0.07, v.x); diffuseColor.rgb *= 1.0 - 0.35 * sp * step(0.72, s3h3(floor(vS3P * 26.0 * ${D(o)})).x) * s3fade(26.0 * ${D(o)}) + 0.05 * s3fbm(vS3P * 2.0 * ${D(o)}); }` }),
    lacquer: (o = {}) => phys({ color: col(o.color, "#9c0d14"), roughness: R(o, 0.55), specularIntensity: 0.2, clearcoat: 1, clearcoatRoughness: 0.02, ior: 1.55, ...(o.three || {}) }, { key: "lacquer" + id(o), color: `{ float nv = clamp(dot(normalize(vNormal), normalize(vViewPosition)), 0.0, 1.0); diffuseColor.rgb *= mix(0.45, 1.05, nv); }` }),
    plastic_gloss: (o = {}) => phys({ color: col(o.color, T.accent), roughness: R(o, 0.32), clearcoat: 0.6, clearcoatRoughness: 0.12, ior: 1.46, ...(o.three || {}) }, { key: "plastic" + id(o), bump: `return ${B(o, 0.00009)} * s3n(p * 85.0 * ${D(o)}) * s3fade(85.0 * ${D(o)});` }),
    accent: (o = {}) => M.plastic_gloss({ color: T.accent, ...o }),
    rubber: (o = {}) => phys({ color: col(o.color, "#26272b"), roughness: R(o, 0.72), specularIntensity: 0.55, sheen: 0.35, sheenRoughness: 0.6, sheenColor: new THREE.Color(0.25, 0.25, 0.27), ...(o.three || {}) }, { key: "rubber" + id(o), bump: `return ${B(o, 0.0005)} * s3n(p * 60.0 * ${D(o)}) * s3fade(60.0 * ${D(o)});` }),
    clay: (o = {}) => phys({ color: col(o.color, "#d9835f"), roughness: R(o, 0.86), specularIntensity: 0.5, sheen: 0.25, sheenRoughness: 0.8, sheenColor: new THREE.Color(0.5, 0.4, 0.35), ...(o.three || {}) }, { key: "clay" + id(o),
      bump: `vec3 q = p * ${D(o)}; float thumb = s3n(q * 3.4) * 0.6 + 0.4 * s3n(q * 7.7 + 5.0); float zone = smoothstep(0.1, 0.45, s3n(q * 2.1 + 9.0)); float rid = sin((length(q.xy - vec2(s3n(q * 0.7), s3n(q * 0.7 + 4.0)) * 0.6) + 0.03 * s3n(q * 9.0)) * 190.0) * zone * s3fade(60.0 * ${D(o)}); return ${B(o, 1)} * (0.016 * thumb + 0.00035 * rid + 0.0007 * s3n(q * 48.0) * s3fade(48.0));`,
      color: `diffuseColor.rgb *= 1.0 + 0.12 * s3fbm(vS3P * 3.0 * ${D(o)});` }),
    velvet: (o = {}) => phys({ color: col(o.color, T.accent).multiplyScalar(0.42), roughness: 1, specularIntensity: 0.15, sheen: 1, sheenRoughness: R(o, 0.32), sheenColor: col(o.color, T.accent).lerp(WHITE, 0.28), ...(o.three || {}) }, { key: "velvet" + id(o),
      bump: `vec3 q = p * ${D(o)}; return ${B(o, 1)} * (0.011 * s3n(q * 4.0) + 0.0011 * s3n(q * 55.0) * s3fade(55.0 * ${D(o)}));`, color: `diffuseColor.rgb *= 1.0 + 0.35 * s3fbm(vS3P * vec3(2.4, 5.0, 2.4) * ${D(o)});` }),
    silk: (o = {}) => phys({ color: col(o.color, T.accent), roughness: R(o, 0.36), metalness: 0.32, sheen: 0.7, sheenRoughness: 0.4, sheenColor: col(o.color, T.accent).lerp(WHITE, 0.55), side: THREE.DoubleSide, ...(o.three || {}) }, { key: "silk" + id(o),
      bump: `vec3 q = p * ${D(o)}; float a = sin(q.x * 620.0) * sin(q.y * 620.0); return ${B(o, 1)} * (0.00012 * a * s3fade(110.0 * ${D(o)}) + 0.0002 * s3n(q * vec3(6.0, 160.0, 6.0)) * s3fade(160.0));`, normal: anis("vec3(0,1,0)", 0.3) }),
    paper: (o = {}) => phys({ color: col(o.color, "#f4efe6"), roughness: R(o, 0.93), specularIntensity: 0.25, side: THREE.DoubleSide, ...(o.three || {}) }, { key: "paper" + id(o),
      bump: `vec3 q = p * ${D(o)}; float w = s3n(q * 9.0) * 1.5; return ${B(o, 1)} * (0.0016 * s3n(q * vec3(70.0, 24.0, 70.0) + w) * s3fade(70.0 * ${D(o)}) + 0.001 * s3n(q * vec3(24.0, 80.0, 30.0) - w) * s3fade(80.0 * ${D(o)}) + 0.002 * s3n(q * 11.0));`, color: `diffuseColor.rgb *= 1.0 + 0.05 * s3fbm(vS3P * 18.0 * ${D(o)});` }),
    wood: (o = {}) => { const c = col(o.color, "#b3804f"); return phys({ color: c, roughness: R(o, 0.5), clearcoat: 0.35, clearcoatRoughness: 0.32, ...(o.three || {}) }, { key: "wood" + id(o),
      pars: `vec2 s3wood(vec3 p){ vec3 q = p * ${D(o)}; q.x *= 0.13; q += 0.10 * vec3(s3n(q * 2.0), s3n(q * 2.0 + 9.0), s3n(q * 2.0 + 3.0)); float r = length(q.yz - vec2(0.9, -0.7)) * 24.0 + 0.9 * s3n(q * 6.0); float f = fract(r); return vec2(smoothstep(0.0, 0.72, f) * (1.0 - smoothstep(0.86, 1.0, f)), s3n(vec3(p.x * 4.0, p.yz * 130.0) * ${D(o)}) * s3fade(130.0 * ${D(o)})); }`,
      color: `{ vec2 w = s3wood(vS3P); diffuseColor.rgb *= mix(vec3(1.12, 1.10, 1.06), vec3(0.60, 0.50, 0.42), w.x * (0.55 + 0.35 * s3n(vS3P * 1.7))) * (1.0 - 0.34 * max(0.0, w.y)); }`, rough: `roughnessFactor *= 1.0 + 0.4 * s3wood(vS3P).x;`, bump: `vec2 w = s3wood(p); return ${B(o, 0.0011)} * (w.y - w.x * 0.8);` }); },
    concrete: (o = {}) => phys({ color: col(o.color, "#a9a7a2"), roughness: R(o, 0.88), specularIntensity: 0.4, ...(o.three || {}) }, { key: "concrete" + id(o),
      pars: `float s3pit(vec3 p){ vec3 q = p * 13.0 * ${D(o)}; vec2 v = s3vor(q); return (1.0 - smoothstep(0.10, 0.26, v.x)) * step(0.66, s3h3(floor(q) + 5.0).y); }`,
      bump: `return ${B(o, 1)} * (0.004 * s3fbm(p * 5.0 * ${D(o)}) + 0.0012 * s3n(p * 60.0 * ${D(o)}) * s3fade(60.0 * ${D(o)}) - 0.012 * s3pit(p));`, color: `diffuseColor.rgb *= (1.0 + 0.30 * s3fbm(vS3P * 2.2 * ${D(o)}) + 0.12 * s3n(vS3P * 34.0 * ${D(o)}) * s3fade(34.0 * ${D(o)})) * (1.0 - 0.55 * s3pit(vS3P));` }),
    marble: (o = {}) => { const v = col(o.vein, "#5d6066"); return phys({ color: col(o.color, "#efece7"), roughness: R(o, 0.3), clearcoat: 0.8, clearcoatRoughness: 0.06, ...(o.three || {}) }, { key: "marble" + id(o), uniforms: uni({ mVein: v }), pars: "uniform vec3 mVein;",
      color: `{ vec3 q = vec3(vS3P.x * 0.8 + vS3P.y * 0.6, (vS3P.y * 0.8 - vS3P.x * 0.6) * 0.45, vS3P.z) * 1.9 * ${D(o)}; vec3 w = vec3(s3fbm(q + 1.3), s3fbm(q + 5.7), s3fbm(q + 9.1)); float a = pow(max(0.0, 1.0 - abs(s3n(q * 1.1 + w * 1.9)) * 2.6), 11.0), b = pow(max(0.0, 1.0 - abs(s3n(q * 2.9 + w * 2.6 + 4.0)) * 2.4), 12.0); float cl = smoothstep(-0.2, 0.5, s3fbm(q * 0.9 + w)); diffuseColor.rgb = mix(diffuseColor.rgb * mix(0.86, 1.04, cl), mVein, clamp((0.35 + 0.9 * max(0.0, s3n(q * 1.3 + 2.0) + 0.35)) * a + 0.32 * b, 0.0, 0.9)); }` }); },
    foil: (o = {}) => metal(o, "#f4c56a", 0.085, { key: "foil" + id(o), bump: `vec3 q = p * ${D(o)}; float a = s3ridge(q * 5.0), b = s3ridge(q * 11.0 + 3.0); vec2 v = s3vor(q * 6.0); return ${B(o, 1)} * (0.006 * a + 0.0022 * b + 0.012 * (v.y - v.x));` }),
    pearl: (o = {}) => phys({ color: col(o.color, "#f3ece6"), roughness: R(o, 0.28), clearcoat: 1, clearcoatRoughness: 0.09, iridescence: 1, iridescenceIOR: 1.75, iridescenceThicknessRange: [260, 260], sheen: 0.5, sheenRoughness: 0.5, sheenColor: new THREE.Color("#ffd9e8"), ior: 1.65, ...(o.three || {}) }, { key: "pearl" + id(o),
      onShader: (sh) => { sh.fragmentShader = sh.fragmentShader.replace("#include <lights_physical_fragment>", `#include <lights_physical_fragment>\n#ifdef USE_IRIDESCENCE\n material.iridescenceThickness *= 1.0 + 0.55 * s3fbm(vS3P * 1.9 * ${D(o)});\n#endif`); } }),
    iridescent: (o = {}) => phys({ color: col(o.color, "#cfd3da"), metalness: 0.85, roughness: R(o, 0.14), iridescence: 1, iridescenceIOR: 2.1, iridescenceThicknessRange: [330, 330], clearcoat: 1, clearcoatRoughness: 0.03, ...(o.three || {}) }, { key: "irid" + id(o),
      onShader: (sh) => { sh.fragmentShader = sh.fragmentShader.replace("#include <lights_physical_fragment>", `#include <lights_physical_fragment>\n#ifdef USE_IRIDESCENCE\n material.iridescenceThickness *= 1.0 + 0.8 * s3fbm(vS3P * 1.5 * ${D(o)}) + 0.25 * vS3P.y;\n#endif`); } }),
    // light goes in, scatters and comes out reddened: a soft glow at thin edges and on the side away from the lamp
    wax: (o = {}) => { const c = col(o.color, "#f0c9a0"), deep = col(o.deep, c.clone().multiply(new THREE.Color(1, 0.55, 0.35))); return phys({ color: c, roughness: R(o, 0.48), clearcoat: 0.35, clearcoatRoughness: 0.35, ...(o.three || {}) }, { key: "wax" + id(o), uniforms: uni({ mDeep: deep, mSss: o.sss ?? 1 }), pars: "uniform vec3 mDeep; uniform float mSss;",
      bump: `return ${B(o, 0.005)} * s3n(p * 5.0 * ${D(o)});`,
      post: `{ vec3 nw = inverseTransformDirection(normal, viewMatrix), vw = normalize(cameraPosition - vS3W); float wr = max(0.0, (dot(nw, s3keyD) + 0.65) / 1.65), bk = pow(max(0.0, dot(vw, -normalize(s3keyD + nw * 0.45))), 2.5), rim = pow(1.0 - max(0.0, dot(nw, vw)), 2.2); totalDiffuse += mDeep * s3keyC * mSss * (0.16 * wr + 0.55 * bk + 0.12 * rim); }` }); },
    jelly: (o = {}) => M.glass({ color: o.color ?? T.accent, thickness: 0.5, ior: 1.35, disp: 0.02, density: 0.75, scatter: 0.42, ...o }),
    neon: (o = {}) => { const c = col(o.color, T.accent); const k = Math.max(c.r, c.g, c.b, 0.02); c.multiplyScalar(1 / k); return phys({ color: "#101010", roughness: 0.25, emissive: c, emissiveIntensity: o.power ?? 2.6, ...(o.three || {}) }, { key: "neon", post: "{ float nv = clamp(dot(normalize(vNormal), normalize(vViewPosition)), 0.0, 1.0); float pw = max(totalEmissiveRadiance.r, max(totalEmissiveRadiance.g, totalEmissiveRadiance.b)); totalEmissiveRadiance = mix(totalEmissiveRadiance * 0.42, totalEmissiveRadiance * 0.8 + vec3(0.10 * pw), smoothstep(0.35, 1.0, nv)); }" }); },
    // true ray-traced glass. Glyphs carry their own distance field, so rays really travel through strokes, bounce inside and
    // leave; for any other mesh pass sdf:"sphere" (r) / "box" (half, r) / GLSL "float s3D(vec3 p){…}"; without sdf two surfaces are traced on screen
    glass: (o = {}) => glassMat(S, o, col),
    frosted_glass: (o = {}) => glassMat(S, { rough: 0.32, disp: 0.01, ...o }, col),
    water: (o = {}) => glassMat(S, { ior: 1.333, disp: 0.012, color: "#d7f1f6", thickness: 2.2, wave: 0.02, ...o }, col),
    ice: (o = {}) => glassMat(S, { ior: 1.31, disp: 0.014, color: "#cfe9f5", thickness: 1.5, rough: 0.05, crack: 1, ...o }, col),
    // flat light: a screen, a photo, a poster. The picture leaves the tone curve with its own colours
    screen: (tex, o = {}) => { const m = new THREE.ShaderMaterial({ side: o.side ?? THREE.DoubleSide, transparent: !!o.transparent, uniforms: { ...SHARED, tM: { value: tex && tex.isTexture ? tex : null }, uC: { value: tex && tex.isTexture ? new THREE.Color(1, 1, 1) : col(tex, "#ffffff") }, uG: { value: o.gain ?? 1 }, uO: { value: o.opacity ?? 1 }, uHas: { value: tex && tex.isTexture ? 1 : 0 } },
      vertexShader: "varying vec2 vUv; varying vec3 vS3W; void main(){ vUv = uv; vec4 q = vec4(position, 1.0);\n#ifdef USE_INSTANCING\n q = instanceMatrix * q;\n#endif\n q = modelMatrix * q; vS3W = q.xyz; gl_Position = projectionMatrix * viewMatrix * q; }",
      fragmentShader: "uniform sampler2D tM, s3inv; uniform vec3 uC; uniform float uG, uO, uHas, s3clip, s3gy; varying vec2 vUv; varying vec3 vS3W; void main(){ if (s3clip > 0.5 && vS3W.y < s3gy) discard; vec4 c = vec4(uC, 1.0); if (uHas > 0.5) c *= texture2D(tM, vUv); vec3 q = clamp(c.rgb, 0.0, 0.995); c.rgb = vec3(texture2D(s3inv, vec2(sqrt(q.r), 0.5)).r, texture2D(s3inv, vec2(sqrt(q.g), 0.5)).r, texture2D(s3inv, vec2(sqrt(q.b), 0.5)).r) * uG; gl_FragColor = vec4(c.rgb, c.a * uO); }" }); m.toneMapped = false; m.userData.s3 = {}; return m; },
  };
  return M;
}

// ---------------------------------------------------------------- glass
const SDF_GLSL = {
  glyph: `uniform sampler2D gSdf; uniform vec4 gSdfM; uniform vec3 gDim;      // gDim: bevel radius, half depth, gradient step
    float s3d2(vec2 p){ return textureLod(gSdf, p * gSdfM.xy + gSdfM.zw, 0.0).r; }
    float s3D(vec3 p){ vec2 w = vec2(s3d2(p.xy) + gDim.x, abs(p.z) - gDim.y + gDim.x); return min(max(w.x, w.y), 0.0) + length(max(w, 0.0)) - gDim.x; }
    vec3 s3DN(vec3 p){ float e = gDim.z; vec2 g = vec2(s3d2(p.xy + vec2(e, 0.0)) - s3d2(p.xy - vec2(e, 0.0)), s3d2(p.xy + vec2(0.0, e)) - s3d2(p.xy - vec2(0.0, e))) / (2.0 * e);
      vec2 w = vec2(s3d2(p.xy) + gDim.x, abs(p.z) - gDim.y + gDim.x); float s = p.z < 0.0 ? -1.0 : 1.0; vec3 n = w.x > 0.0 && w.y > 0.0 ? vec3(g * w.x, s * w.y) : (w.x > w.y ? vec3(g, 0.0) : vec3(0.0, 0.0, s)); return normalize(n + vec3(0.0, 0.0, s * 1e-4)); }`,
  num: `vec3 s3DN(vec3 p){ vec2 e = vec2(0.0015, -0.0015); return normalize(e.xyy * s3D(p + e.xyy) + e.yyx * s3D(p + e.yyx) + e.yxy * s3D(p + e.yxy) + e.xxx * s3D(p + e.xxx)); }`,
  sphere: "uniform vec3 gDim; float s3D(vec3 p){ return length(p) - gDim.x; }", box: "uniform vec3 gDim, gHalf; float s3D(vec3 p){ vec3 q = abs(p) - gHalf + gDim.x; return length(max(q, 0.0)) + min(max(q.x, max(q.y, q.z)), 0.0) - gDim.x; }",
};
// one ray through the solid: enters at p with normal n, bounces on the inside, may leave and enter again. Local space.
const TRACE_GLSL = `
uniform vec3 gBox; mat3 s3F = mat3(1.0), s3Fi = mat3(1.0);      // shape at rest → world, and back. Marched at rest, refracted in the world: a squashed or bent body stays glass
vec3 s3In(vec3 d){ return normalize(s3Fi * d); }
void s3Ray(inout vec3 p, inout vec3 d, vec3 n, float ior, out float len, out float thr, out vec3 side, out float sideW){
  const float E = 0.0012; float ins = 1.0; len = 0.0; thr = 1.0; side = vec3(0.0, 1.0, 0.0); sideW = 0.0;
  d = s3In(refract(normalize(s3F * d), normalize(n * s3Fi), 1.0 / ior)); p -= n * E * 2.5;
  for (int b = 0; b < S3_BOUNCE; b++) {
    float t = 0.0; bool gone = false; vec3 q = p;
    for (int k = 0; k < 40; k++) { q = p + d * t; float s = s3D(q) * (ins > 0.5 ? -1.0 : 1.0); if (s < E * 0.5) break; t += max(s, E);
      if (ins < 0.5 && (any(greaterThan(abs(q), gBox)) || t > 6.0)) { gone = true; break; } }
    if (gone) return;
    vec3 m = s3DN(q), mw = normalize(m * s3Fi), dw = s3F * d; float sl = length(dw); dw /= sl;
    if (ins > 0.5) { len += t * sl; vec3 r = refract(dw, -mw, ior);
      if (dot(r, r) < 1e-4) { d = s3In(reflect(dw, -mw)); p = q - m * E * 2.5; }
      else { float c2 = clamp(dot(r, mw), 0.0, 1.0), f = 0.04 + 0.96 * pow(1.0 - c2, 5.0); if (sideW < f * thr) { side = s3In(reflect(dw, -mw)); sideW = f * thr; } thr *= 1.0 - f; d = s3In(r); p = q + m * E * 2.5; ins = 0.0; } }
    else { float f = 0.04 + 0.96 * pow(1.0 - clamp(-dot(dw, mw), 0.0, 1.0), 5.0); thr *= 1.0 - f; d = s3In(refract(dw, mw, 1.0 / ior)); p = q - m * E * 2.5; ins = 1.0; }
  }
  thr *= 0.75;
}`;
const EXIT_GLSL = `
uniform sampler2D s3back, s3backD, s3gb; uniform mat4 s3VP; uniform vec2 s3nf; uniform vec3 s3page, s3fwd, gAbs; uniform float s3pageOn, s3clear, gIor, gDisp, gRough, gScat, gCrack, gGain; uniform vec3 gScatC;
float s3bz(vec2 uv){ float d = texture2D(s3backD, uv).x; return (s3nf.x * s3nf.y) / (s3nf.y - d * (s3nf.y - s3nf.x)); }
vec4 s3Exit(vec3 p, vec3 d, float ro){      // what a ray that leaves the glass sees: the picture behind it, else the studio
  vec3 e = min(s3EnvAt(d, ro), vec3(30.0)); float f = dot(d, s3fwd), w = smoothstep(0.10, 0.32, f); e = mix(e, s3page, s3pageOn * smoothstep(0.45, 0.85, f)); vec4 far = vec4(e, 1.0); if (s3clear > 0.5) far *= 1.0 - smoothstep(0.35, 0.80, f);      // transparent export: straight ahead there is nothing yet, the footage will show
  if (w <= 0.0) return far;
  float t = 0.0, t0 = 0.0, dt = 0.10 * (0.75 + 0.5 * s3rnd(9.0).x); vec2 uv = vec2(0.5); bool hit = false; vec4 c;      // walk along the ray until it passes behind something drawn
  for (int k = 0; k < 22; k++) { t0 = t; t += dt; dt *= 1.32; c = s3VP * vec4(p + d * t, 1.0); uv = c.xy / c.w * 0.5 + 0.5; if (c.w <= 0.0 || uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) break; if (s3bz(uv) < c.w) { hit = true; break; } }
  if (!hit) return far;
  for (int k = 0; k < 6; k++) { float m = 0.5 * (t0 + t); c = s3VP * vec4(p + d * m, 1.0); uv = c.xy / c.w * 0.5 + 0.5; if (s3bz(uv) < c.w) t = m; else t0 = m; }
  c = s3VP * vec4(p + d * t, 1.0); uv = c.xy / c.w * 0.5 + 0.5;
  vec2 q = abs(uv - 0.5) * 2.0; float win = w * (1.0 - smoothstep(0.86, 1.0, max(q.x, q.y)));
  return mix(far, max(textureLod(s3back, clamp(uv, 0.001, 0.999), ro * 7.0), 0.0), win); }
`;
const GLASS_POST = `
{
  vec3 V = normalize(vS3W - cameraPosition), Nw = inverseTransformDirection(normal, viewMatrix); if (dot(V, Nw) > -0.02) Nw = normalize(Nw - V * (dot(V, Nw) + 0.02));
  vec2 rr = s3rnd(5.0); float ang = 6.2831853 * rr.x, rad = gRough * gRough * 1.15 * sqrt(rr.y / max(0.02, 1.0 - rr.y * 0.92)); vec3 tx = normalize(cross(Nw, abs(Nw.y) < 0.9 ? vec3(0, 1, 0) : vec3(1, 0, 0))), ty = cross(Nw, tx);
  if (gRough > 0.02) Nw = normalize(Nw + (tx * cos(ang) + ty * sin(ang)) * min(rad, 1.2));
  vec4 sum = vec4(0.0); float fr = 0.04 + 0.96 * pow(1.0 - clamp(-dot(V, Nw), 0.0, 1.0), 5.0);
  #ifdef S3_SDF
    mat3 Rm = mat3(modelMatrix); float s2 = dot(Rm[0], Rm[0]); vec3 pl = (vS3W - modelMatrix[3].xyz) * Rm / s2, dl = normalize(V * Rm), nl = normalize(Nw * Rm);
  #endif
  for (int c = 0; c < 3; c++) {
    float n = gIor + gDisp * (float(c) - 1.0 + (s3w - 0.5) * 0.9); vec3 ch = c == 0 ? vec3(1, 0, 0) : (c == 1 ? vec3(0, 1, 0) : vec3(0, 0, 1)); float len, thr = 1.0; vec3 P, Dd; vec4 r;
    #ifdef S3_SDF
      vec3 p = pl, d = dl, side; float sw; s3Ray(p, d, nl, n, len, thr, side, sw); len *= sqrt(s2); P = modelMatrix[3].xyz + Rm * p; Dd = normalize(Rm * d);
      r = s3Exit(P, Dd, min(1.0, gRough * 1.25)); r.rgb *= thr; r.rgb += sw * min(s3EnvAt(normalize(Rm * side), 0.05), vec3(30.0));
    #else
      vec3 T = refract(V, Nw, 1.0 / n); vec4 cp = s3VP * vec4(vS3W, 1.0); vec2 uv = cp.xy / cp.w * 0.5 + 0.5; float tf = max(0.12, dot(T, s3fwd)); vec4 g = textureLod(s3gb, uv, 0.0); float t = g.w > 0.0 ? max(0.0, (g.w - cp.w) / tf) : 0.0;
      for (int k = 0; k < 4; k++) { cp = s3VP * vec4(vS3W + T * t, 1.0); uv = cp.xy / cp.w * 0.5 + 0.5; vec4 h = textureLod(s3gb, uv, 0.0); if (h.w <= 0.0) { t *= 0.75; continue; } g = h; t = max(0.0, t + (h.w - cp.w) / tf * 0.8); }
      vec3 N2 = g.w > 0.0 ? normalize(g.xyz) : -V; if (gRough > 0.02) N2 = normalize(N2 + (tx * cos(ang + 2.0) + ty * sin(ang + 2.0)) * min(rad, 1.2)); if (dot(T, N2) < 0.02) N2 = normalize(N2 + T * (0.02 - dot(T, N2)));
      Dd = refract(T, -N2, n); len = t; P = vS3W + T * t; if (dot(Dd, Dd) < 1e-4) { Dd = reflect(T, -N2); thr = 0.86; }
      r = s3Exit(P, Dd, min(1.0, gRough * 1.25)); r.rgb *= thr;
    #endif
    vec3 ab = exp(-gAbs * len); float sc = 1.0 - exp(-gScat * len * 3.0);
    sum.rgb += ch * mix(r.rgb * ab, gScatC * (0.35 + 0.65 * max(0.0, 0.5 + 0.5 * dot(Nw, s3keyD))) * (reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + 0.12), sc); sum.a += mix(1.0 - (1.0 - r.a) * dot(ab, vec3(0.333)) * (1.0 - fr), 1.0, sc) / 3.0;
  }
  #ifdef S3_CRACK
    { float cr = 0.0; vec3 pd = normalize(inverse(S3_FRAME) * refract(V, Nw, 1.0 / gIor)); for (int k = 1; k < 9; k++) { vec3 q = vS3P + pd * float(k) * 0.045; vec2 v = s3vor(q * 3.2 + s3n(q * 6.0) * 0.25); cr += (1.0 - smoothstep(0.0, 0.035, v.y - v.x)) * smoothstep(0.05, 0.5, s3n(q * 4.0) + 0.25) * (1.0 - float(k) / 10.0); cr += 0.10 * smoothstep(0.35, 0.8, s3fbm(q * 5.0) + 0.25); }
      sum.rgb += gCrack * min(cr * 0.16, 0.6) * (s3EnvAt(normalize(Nw + vec3(0, 0.6, 0)), 0.7) + s3keyC * 0.25); }
  #endif
  totalDiffuse = sum.rgb * (1.0 - fr) * gGain; diffuseColor.a = clamp(sum.a + s3clear * dot(totalSpecular, vec3(0.333)), 0.0, 1.0); totalDiffuse /= max(diffuseColor.a, 1e-3); totalSpecular /= max(diffuseColor.a, 1e-3);
}`;
// These two lines stand in GLASS_POST for an even scale, because a scene may have put its own in their place (fx8_sim's jelly, older than `bend`).
// Where they are untouched, the exact ones go in: the full 3×3, any scale, any bend.
const GLASS_EXACT = (post) => post.replace("mat3 Rm = mat3(modelMatrix); float s2 = dot(Rm[0], Rm[0]); vec3 pl = (vS3W - modelMatrix[3].xyz) * Rm / s2, dl = normalize(V * Rm), nl = normalize(Nw * Rm);", "mat3 Rm = S3_FRAME; s3F = Rm; s3Fi = inverse(Rm); float s2 = 1.0; vec3 pl = S3_REST, dl = s3In(V), nl = normalize(Nw * Rm);").replace("P = modelMatrix[3].xyz + Rm * p;", "P = vS3W + Rm * (p - pl);");
// bend: { glsl: "vec3 bend(vec3 p, out mat3 F){ … }", uniforms } — where a point of the body at rest goes, and how the space around it is stretched there (F[0] = change per unit of x, …).
// Used by the glass, its shadow and S.caustics (there: the stretch at the middle of the body).
const BEND_VERT = "{ mat3 Fb; transformed = bend(position, Fb); vS3F0 = Fb[0]; vS3F1 = Fb[1]; vS3F2 = Fb[2]; vNormal = normalize(normalMatrix * (normal * inverse(Fb))); }", BEND_VAR = "varying vec3 vS3F0, vS3F1, vS3F2;\n";
function glassMat(S, o, col) {
  const tint = col(o.color, "#f4fbfb"), th = o.thickness ?? 1.1, dn = o.density ?? 1, u = {
    gIor: { value: o.ior ?? 1.5 }, gDisp: { value: o.disp ?? 0.028 }, gRough: { value: o.rough ?? 0 }, gScat: { value: o.scatter ?? 0 }, gScatC: { value: tint.clone().lerp(WHITE, 0.1) }, gCrack: { value: o.crack ?? 0 }, gGain: { value: o.gain ?? 1.0 },
    gAbs: { value: new THREE.Vector3(...[tint.r, tint.g, tint.b].map((v) => (-Math.log(clamp(v, 0.004, 0.996)) / th) * dn)) } };
  let sd = "", defs = {}, kind = "screen";
  const useSdf = (glsl, extra, box) => { defs = { S3_SDF: "", S3_BOUNCE: o.bounces ?? 6 }; Object.assign(u, extra, { gBox: { value: box } }); sd = glsl + TRACE_GLSL; };
  const f = o.sdf;
  if (f && f.texture) { kind = "glyph"; useSdf(SDF_GLSL.glyph, { gSdf: { value: f.texture }, gSdfM: { value: f.map }, gDim: { value: new THREE.Vector3(f.bevel, f.depth / 2, f.step) } }, new THREE.Vector3(f.box.x + 0.02, f.box.y + 0.02, f.depth / 2 + 0.02)); }
  else if (f === "sphere") { kind = f; const r = o.r ?? 0.5; useSdf(SDF_GLSL.sphere + SDF_GLSL.num, { gDim: { value: new THREE.Vector3(r, 0, 0) } }, new THREE.Vector3(r, r, r).addScalar(0.02)); }
  else if (f === "box") { kind = f; const h = o.half || [0.5, 0.5, 0.5]; useSdf(SDF_GLSL.box + SDF_GLSL.num, { gDim: { value: new THREE.Vector3(o.r ?? 0.06, 0, 0) }, gHalf: { value: new THREE.Vector3(...h) } }, new THREE.Vector3(...h).addScalar(0.02)); }
  else if (f === "march") { kind = f; defs = { S3_SDF: "", S3_BOUNCE: o.bounces ?? 6 }; u.gBox = { value: new THREE.Vector3(...o.half).addScalar(0.02) }; sd = TRACE_GLSL; }
  else if (typeof f === "string") { kind = f; const h = o.half || [1, 1, 1]; useSdf(f + SDF_GLSL.num, {}, new THREE.Vector3(...h).addScalar(0.02)); }
  if (o.crack) defs.S3_CRACK = "";
  const bend = o.bend; if (bend) { if (kind === "screen" || kind === "march") throw new Error("stage3d: 玻璃的 bend 要和 sdf 一起用（字的 userData.sdf、\"sphere\"、\"box\" 或自己的 s3D）"); for (const [k, v] of Object.entries(bend.uniforms || {})) u[k] = v && typeof v === "object" && "value" in v ? v : { value: v }; }
  const frame = bend ? "#define S3_FRAME (mat3(modelMatrix) * mat3(vS3F0, vS3F1, vS3F2))\n#define S3_REST vS3P\n" : "#define S3_FRAME mat3(modelMatrix)\n#define S3_REST (s3Fi * (vS3W - modelMatrix[3].xyz))\n";
  const wave = o.wave ? `return ${num(o.wave)} * (s3n(p * 3.0 + vec3(0.0, s3time * 0.35, 0.0)) + 0.5 * s3n(p * 6.5 - vec3(0.0, s3time * 0.5, 0.0)));` : o.crack ? "return 0.010 * s3n(p * 4.0) + 0.0022 * s3n(p * 17.0);" : "";
  const m = phys({ color: new THREE.Color(1, 1, 1), roughness: Math.max(0.02, (o.rough ?? 0) * 0.85), ior: o.ior ?? 1.5, specularIntensity: 1, ...(o.three || {}) },
    { key: "glass|" + kind + "|" + (o.wave || 0) + "|" + (o.crack || 0) + (bend ? "|" + hash(bend.glsl) : ""), uniforms: u, defines: defs, bump: wave || undefined, pars2: "\n" + (bend ? BEND_VAR : "") + frame + EXIT_GLSL + sd, post: GLASS_POST, fixPost: GLASS_EXACT, ...(bend ? { vpars: bend.glsl + "\n" + BEND_VAR, vert: BEND_VERT } : {}) });
  if (S.transparent) { m.blending = THREE.NoBlending; m.premultipliedAlpha = true; }      // three.js forces alpha 1 on "opaque" materials; here the glass writes its own
  // glass takes part of the lamp away: it casts its shadow in some of the sub-samples only
  const dep = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, side: THREE.DoubleSide }), dens = { value: o.shadow ?? 0.5 };
  dep.onBeforeCompile = (sh) => { sh.uniforms.uDens = dens; sh.uniforms.s3i = U.s3i; sh.uniforms.s3cnt = U.s3cnt; sh.fragmentShader = sh.fragmentShader.replace("#include <common>", "#include <common>\nuniform float uDens, s3i, s3cnt;").replace("#include <clipping_planes_fragment>", "if ((s3cnt < 1.5 ? fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))) : fract(0.3 + s3i * 0.618034)) > uDens) discard;");
    if (bend) { Object.assign(sh.uniforms, SHARED, u); sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nuniform float s3time;\n" + GLSL_NOISE + bend.glsl).replace("#include <begin_vertex>", "#include <begin_vertex>\n { mat3 Fb; transformed = bend(position, Fb); }"); } };
  dep.customProgramCacheKey = () => "s3glassdepth" + (bend ? "|" + hash(bend.glsl) : "");
  Object.assign(m.userData.s3, { glass: true, sdf: kind !== "screen", bend, opts: o, depth: dep, remake: (extra) => glassMat(S, { ...o, ...extra }, col) });
  return m;
}
// back faces of screen-traced glass: outward normal + distance
const GBACK = new THREE.ShaderMaterial({ side: THREE.BackSide, vertexShader: "varying vec3 vN; varying float vZ; void main(){ vec4 q = vec4(position, 1.0); mat3 R = mat3(modelMatrix);\n#ifdef USE_INSTANCING\n q = instanceMatrix * q; R = R * mat3(instanceMatrix);\n#endif\n q = modelMatrix * q; vN = normalize(normal * inverse(R)); q = viewMatrix * q; vZ = -q.z; gl_Position = projectionMatrix * q; }",
  fragmentShader: "varying vec3 vN; varying float vZ; void main(){ gl_FragColor = vec4(normalize(vN), vZ); }" });
const GHOST = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false, side: THREE.DoubleSide });      // stands in for glass while the picture behind it is drawn (it still casts its shadow)

// ================================================================ 6 · type: outline → distance field → solid with true rounded bevels
// One field per glyph drives everything (mesh, glass, balloons, particles), so overlapping contours and thin strokes never break.
const FIELDS = new Map(), GEOS = new Map();
const TALL = new Map();
function outline(font, ch) {
  const cut = String(font).indexOf("|y"); if (cut > 0) {      // the same letter drawn taller
    const k = font + "|" + ch; if (TALL.has(k)) return TALL.get(k); const g = outline(font.slice(0, cut), ch), v = Number(font.slice(cut + 2)), up = (a) => Float32Array.from(a, (q, i) => (i % 2 ? q * v : q)); if (!g.box) return g; const o = { a: g.a, segs: up(g.segs), all: up(g.all), polys: g.polys.map((p) => p.map((q) => [q[0], q[1] * v])), box: [g.box[0], g.box[1] * v, g.box[2], g.box[3] * v] }; TALL.set(k, o); return o; }
  const g = (BOOT.glyphs[font] || {})[ch] || (BOOT.glyphs[font] || {})["□"];
  if (!g) { if (ch.trim()) console.error(`stage3d: 字形「${ch}」没有准备好 —— 把所有要做成立体的字写进 stage3d.scene(text=…)`); return { a: 0.32, segs: new Float32Array(0), polys: [] }; }
  if (g.segs) return g;
  const polys = []; let cur = null, x = 0, y = 0;
  for (const c of g.p) {
    if (c[0] === "M") { cur = [[c[1], c[2]]]; polys.push(cur); x = c[1]; y = c[2]; }
    else if (c[0] === "L") { cur.push([c[1], c[2]]); x = c[1]; y = c[2]; }
    else if (c[0] === "Q") { const n = 7; for (let k = 1; k <= n; k++) { const t = k / n, m = 1 - t; cur.push([m * m * x + 2 * m * t * c[1] + t * t * c[3], m * m * y + 2 * m * t * c[2] + t * t * c[4]]); } x = c[3]; y = c[4]; }
    else if (c[0] === "C") { const n = 10; for (let k = 1; k <= n; k++) { const t = k / n, m = 1 - t; cur.push([m ** 3 * x + 3 * m * m * t * c[1] + 3 * m * t * t * c[3] + t ** 3 * c[5], m ** 3 * y + 3 * m * m * t * c[2] + 3 * m * t * t * c[4] + t ** 3 * c[6]]); } x = c[5]; y = c[6]; }
  }
  const S = [];
  for (const p of polys) for (let k = 0; k < p.length; k++) { const a = p[k], b = p[(k + 1) % p.length]; if (Math.hypot(a[0] - b[0], a[1] - b[1]) > 1e-6) S.push(a[0], a[1], b[0], b[1]); }
  g.all = Float32Array.from(S);
  const wind = (px, py) => { let w = 0; for (let k = 0; k < S.length; k += 4) { const y0 = S[k + 1], y1 = S[k + 3]; if (y0 <= py !== y1 <= py) { const xx = S[k] + ((py - y0) / (y1 - y0)) * (S[k + 2] - S[k]); if (xx > px) w += y1 > y0 ? 1 : -1; } } return w; };
  const keep = [];      // pieces of outline that lie inside the union (overlapping strokes of a variable font) are dropped
  for (let k = 0; k < S.length; k += 4) {
    const ax = S[k], ay = S[k + 1], bx = S[k + 2], by = S[k + 3], L = Math.hypot(bx - ax, by - ay), n = Math.max(1, Math.ceil(L * 48)), nx = -(by - ay) / L * 7e-4, ny = (bx - ax) / L * 7e-4; let from = -1;
    for (let j = 0; j <= n; j++) {
      let edge = false; if (j < n) { const u = (j + 0.5) / n, mx = lerp(ax, bx, u), my = lerp(ay, by, u); edge = (wind(mx + nx, my + ny) !== 0) !== (wind(mx - nx, my - ny) !== 0); }
      if (edge && from < 0) from = j;
      if (!edge && from >= 0) { keep.push(lerp(ax, bx, from / n), lerp(ay, by, from / n), lerp(ax, bx, j / n), lerp(ay, by, j / n)); from = -1; }
    }
  }
  g.segs = Float32Array.from(keep); g.polys = polys;
  let x0 = 9, y0 = 9, x1 = -9, y1 = -9; for (let k = 0; k < S.length; k += 2) { x0 = Math.min(x0, S[k]); x1 = Math.max(x1, S[k]); y0 = Math.min(y0, S[k + 1]); y1 = Math.max(y1, S[k + 1]); }
  g.box = [x0, y0, x1, y1];
  return g;
}
const kern = (font, a, b) => ((BOOT.kern || {})[String(font).split("|y")[0]] || {})[a + b] || 0;

function field(font, str, res, pad = 0.1) {      // signed distance in em (negative inside) on a grid of 1/res em
  const key = [font, str, res, pad].join("|"); if (FIELDS.has(key)) return FIELDS.get(key);
  let pen = 0, prev = ""; const segs = [], all = []; let bx = [9, 9, -9, -9];
  for (const ch of str) { const g = outline(font, ch); pen += kern(font, prev, ch); if (g.box) { for (let k = 0; k < g.segs.length; k += 2) segs.push(g.segs[k] + pen, g.segs[k + 1]); for (let k = 0; k < g.all.length; k += 2) all.push(g.all[k] + pen, g.all[k + 1]); bx = [Math.min(bx[0], g.box[0] + pen), Math.min(bx[1], g.box[1]), Math.max(bx[2], g.box[2] + pen), Math.max(bx[3], g.box[3])]; } pen += g.a; prev = ch; }
  if (!segs.length) return null;
  const h = 1 / res, x0 = bx[0] - pad, y0 = bx[1] - pad, nx = Math.ceil((bx[2] - bx[0] + 2 * pad) / h) + 1, ny = Math.ceil((bx[3] - bx[1] + 2 * pad) / h) + 1, d = new Float32Array(nx * ny), n = segs.length / 4;
  const A = Float32Array.from(segs), dx = new Float32Array(n), dy = new Float32Array(n), il = new Float32Array(n);
  for (let k = 0; k < n; k++) { dx[k] = A[k * 4 + 2] - A[k * 4]; dy[k] = A[k * 4 + 3] - A[k * 4 + 1]; il[k] = 1 / Math.max(1e-12, dx[k] * dx[k] + dy[k] * dy[k]); }
  for (let j = 0; j < ny; j++) {
    const py = y0 + j * h, cr = [];
    for (let k = 0; k < all.length; k += 4) { const ya = all[k + 1], yb = all[k + 3]; if (ya <= py !== yb <= py) cr.push([all[k] + ((py - ya) / (yb - ya)) * (all[k + 2] - all[k]), yb > ya ? 1 : -1]); }
    cr.sort((a, b) => a[0] - b[0]); let w = 0, c = 0;
    for (let i = 0; i < nx; i++) {
      const px = x0 + i * h; while (c < cr.length && cr[c][0] <= px) w += cr[c++][1];
      let m = 1e9; for (let k = 0; k < n; k++) { const ex = px - A[k * 4], ey = py - A[k * 4 + 1]; let u = (ex * dx[k] + ey * dy[k]) * il[k]; u = u < 0 ? 0 : u > 1 ? 1 : u; const qx = ex - u * dx[k], qy = ey - u * dy[k], q = qx * qx + qy * qy; if (q < m) m = q; }
      d[j * nx + i] = w !== 0 ? -Math.sqrt(m) : Math.sqrt(m);
    }
  }
  const tmp = new Float32Array(d.length), amount = Math.max(1, Math.round(res / 170));      // a hair of rounding, as on any polished edge: no facets on mitred corners
  for (let r = 0; r < amount; r++) {
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const o = j * nx; tmp[o + i] = 0.25 * d[o + Math.max(0, i - 1)] + 0.5 * d[o + i] + 0.25 * d[o + Math.min(nx - 1, i + 1)]; }
    for (let j = 0; j < ny; j++) { const a = Math.max(0, j - 1) * nx, o = j * nx, b = Math.min(ny - 1, j + 1) * nx; for (let i = 0; i < nx; i++) d[o + i] = 0.25 * tmp[a + i] + 0.5 * tmp[o + i] + 0.25 * tmp[b + i]; }
  }
  const F = { d, nx, ny, h, x0, y0, box: bx, adv: pen, font, str,
    at(x, y) { const u = clamp((x - x0) / h, 0, nx - 1.001), v = clamp((y - y0) / h, 0, ny - 1.001), i = u | 0, j = v | 0, a = u - i, b = v - j, o = j * nx + i; return lerp(lerp(d[o], d[o + 1], a), lerp(d[o + nx], d[o + nx + 1], a), b); } };
  if (FIELDS.size > 160) FIELDS.delete(FIELDS.keys().next().value);
  FIELDS.set(key, F); return F;
}

// solid glyph: flat face, a bevel of radius r that follows the outline at constant width, straight wall, same at the back
function solid(F, { size = 1, depth = 0.3, bevel = 0.05, segs = 8, profile = "round", cx = 0, cy = 0 }) {
  const key = [F.font, F.str, F.nx, size, depth, bevel, segs, profile, cx, cy].map((v) => (typeof v === "number" ? v.toFixed(5) : v)).join("|"); if (GEOS.has(key)) return GEOS.get(key).clone();
  const { d, nx, ny, h, x0, y0 } = F, hd = depth / 2 / size, r = Math.min(bevel / size, hd * 0.999), P = [], N = [], I = [], edge = new Map(), nodeV = new Int32Array(nx * ny).fill(-1), hard = profile === "chamfer";
  const lev = [0]; for (let k = 1; k <= segs; k++) lev.push(hard ? (r * k) / segs : r * (1 - Math.cos((k / segs) * Math.PI / 2)));
  const gx = (i, j) => (d[j * nx + Math.min(nx - 1, i + 1)] - d[j * nx + Math.max(0, i - 1)]) / (2 * h), gy = (i, j) => (d[Math.min(ny - 1, j + 1) * nx + i] - d[Math.max(0, j - 1) * nx + i]) / (2 * h);
  const add = (x, y, s, ax, ay, flat) => {
    let z, k, nz; if (r <= 1e-5) { z = hd; k = 0; nz = 1; } else { const q = clamp(1 - s / r, 0, 1); if (hard) { z = hd - r * q; k = flat ? 0 : 0.7071; nz = flat ? 1 : 0.7071; } else { nz = Math.sqrt(Math.max(0, 1 - q * q)); z = hd - r + r * nz; k = q; } }
    let X = ax * k, Y = ay * k; if (k > 0.98) { const l = Math.hypot(ax, ay) || 1; X = (ax / l) * k; Y = (ay / l) * k; }
    const l = Math.hypot(X, Y, nz) || 1; P.push((x - cx) * size, (y - cy) * size, z * size); N.push(X / l, Y / l, nz / l); return P.length / 3 - 1; };
  const node = (id, band) => { const flat = band >= segs; if (hard) { const k = -(id * 4 + (flat ? 1 : 2)); let v = edge.get(k); if (v === undefined) { const i = id % nx, j = (id / nx) | 0; v = add(x0 + i * h, y0 + j * h, -d[id], gx(i, j), gy(i, j), flat); edge.set(k, v); } return v; }
    if (nodeV[id] < 0) { const i = id % nx, j = (id / nx) | 0; nodeV[id] = add(x0 + i * h, y0 + j * h, -d[id], gx(i, j), gy(i, j), flat); } return nodeV[id]; };
  const crossing = (a, b, L, band) => { if (a > b) { const t = a; a = b; b = t; } const flat = band >= segs, k = (a * 4 + (b - a === 1 ? 0 : b - a === nx ? 1 : b - a === nx + 1 ? 2 : 3)) * 64 + L * 2 + (hard && flat ? 1 : 0); let v = edge.get(k);
    if (v === undefined) { const sa = -d[a], sb = -d[b], u = clamp((lev[L] - sa) / (sb - sa), 0, 1), ia = a % nx, ja = (a / nx) | 0, ib = b % nx, jb = (b / nx) | 0; v = add(x0 + lerp(ia, ib, u) * h, y0 + lerp(ja, jb, u) * h, lev[L], lerp(gx(ia, ja), gx(ib, jb), u), lerp(gy(ia, ja), gy(ib, jb), u), flat); edge.set(k, v); } return v; };
  const wall = [], K = lev.length;
  const tri = (a, b, c) => {
    const q = [a, b, c], s = [-d[a], -d[b], -d[c]], mx = Math.max(...s), mn = Math.min(...s); if (mx <= 0) return;
    if (mn >= r) { I.push(node(a, segs), node(b, segs), node(c, segs)); return; }
    for (let k = 0; k < K; k++) {
      const lo = lev[k], hi = k + 1 < K ? lev[k + 1] : 1e9; if (mx <= lo || mn >= hi) continue; const out = [], w = [];
      for (let e = 0; e < 3; e++) { const A = q[e], B2 = q[(e + 1) % 3], sa = s[e], sb = s[(e + 1) % 3]; if (sa >= lo && sa <= hi) out.push(node(A, k));
        const cut = []; if ((sa < lo) !== (sb < lo)) cut.push([(lo - sa) / (sb - sa), k]); if (k + 1 < K && (sa <= hi) !== (sb <= hi)) cut.push([(hi - sa) / (sb - sa), k + 1]); cut.sort((x, y) => x[0] - y[0]);
        for (const [, L] of cut) { const v = crossing(A, B2, L, k); out.push(v); if (L === 0 && k === 0) w.push([v, sa < lo]); } }
      for (let e = 2; e < out.length; e++) if (out[0] !== out[e - 1] && out[e - 1] !== out[e] && out[0] !== out[e]) I.push(out[0], out[e - 1], out[e]);
      if (k === 0 && w.length === 2) wall.push(w[0][1] ? [w[1][0], w[0][0]] : [w[0][0], w[1][0]]);
    }
  };
  for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) { const o = j * nx + i; if (d[o] > h * 2) continue; tri(o, o + 1, o + nx + 1); tri(o, o + nx + 1, o + nx); }
  const front = P.length / 3, fi = I.length; for (let k = 0; k < front; k++) { P.push(P[k * 3], P[k * 3 + 1], -P[k * 3 + 2]); N.push(N[k * 3], N[k * 3 + 1], -N[k * 3 + 2]); }
  for (let k = 0; k < fi; k += 3) I.push(I[k] + front, I[k + 2] + front, I[k + 1] + front);
  if (hd - r > 1e-4) { const wv = new Map(), W = (v) => { if (wv.has(v)) return wv.get(v); let X = N[v * 3], Y = N[v * 3 + 1]; const l = Math.hypot(X, Y) || 1; const id = P.length / 3; P.push(P[v * 3], P[v * 3 + 1], P[v * 3 + 2], P[v * 3], P[v * 3 + 1], -P[v * 3 + 2]); N.push(X / l, Y / l, 0, X / l, Y / l, 0); wv.set(v, id); return id; };
    for (const [a, b] of wall) { const A = W(a), B2 = W(b); I.push(A, A + 1, B2, B2, A + 1, B2 + 1); } }
  const g = new THREE.BufferGeometry(), uv = new Float32Array((P.length / 3) * 2);
  for (let k = 0; k < uv.length / 2; k++) { const nx_ = Math.abs(N[k * 3]), ny_ = Math.abs(N[k * 3 + 1]), nz_ = Math.abs(N[k * 3 + 2]); if (nz_ > 0.5) { uv[k * 2] = P[k * 3]; uv[k * 2 + 1] = P[k * 3 + 1]; } else { uv[k * 2] = nx_ > ny_ ? P[k * 3 + 1] : P[k * 3]; uv[k * 2 + 1] = P[k * 3 + 2]; } }
  g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(P), 3)); g.setAttribute("normal", new THREE.BufferAttribute(new Float32Array(N), 3)); g.setAttribute("uv", new THREE.BufferAttribute(uv, 2)); g.setIndex(new THREE.BufferAttribute(new Uint32Array(I), 1));
  g.computeBoundingBox(); g.computeBoundingSphere();
  if (GEOS.size > 60) GEOS.delete(GEOS.keys().next().value);
  GEOS.set(key, g); return g.clone();
}

function sdfTexture(F, size = 1) {      // for shaders: distance × size, sampled at local coordinates × size
  const linear = !!gl.getExtension("OES_texture_float_linear"), a = linear ? new Float32Array(F.d.length) : new Uint16Array(F.d.length);
  for (let k = 0; k < a.length; k++) a[k] = linear ? F.d[k] * size : THREE.DataUtils.toHalfFloat(F.d[k] * size);
  const t = new THREE.DataTexture(a, F.nx, F.ny, THREE.RedFormat, linear ? THREE.FloatType : THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.needsUpdate = true; return t;
}

function layoutText(str, o) {      // → lines of { ch, x, y } in em
  const lines = []; const fontOf = o.font;
  for (const para of String(str).split("\n")) {
    let cur = [], pen = 0, prev = "", brk = -1;
    for (const ch of para) {
      const a = outline(fontOf, ch).a, k = kern(fontOf, prev, ch) + (prev ? o.tracking || 0 : 0); if (ch === " " || ch.charCodeAt(0) > 0x2e80) brk = cur.length + (ch === " " ? 1 : 0);
      if (o.maxWidth && cur.length && pen + k + a > o.maxWidth / o.size && ch !== " ") { const cutAt = brk > 0 ? brk : cur.length, rest = cur.splice(cutAt); lines.push(cur); const off = rest.length ? rest[0].x : pen + k; for (const g of rest) g.x -= off; cur = rest; pen = rest.length ? pen - off : 0; brk = -1; cur.push({ ch, x: pen + (rest.length ? k : 0), a }); pen += (rest.length ? k : 0) + a; prev = ch; continue; }
      cur.push({ ch, x: pen + k, a }); pen += k + a; prev = ch;
    }
    lines.push(cur);
  }
  return lines;
}

// ================================================================ 7 · the stage a scene script works with (the object `S`)
const ENVS = new Map();
let PMREM = null, ENVRT = null, INVLUT = null;
function bakeEnv(rig, gnd) {
  const key = JSON.stringify([rig.env, rig.boxes, rig.sun, rig.cloud, gnd], (k, v) => (v && v.isColor ? v.getHexString() + v.r.toFixed(3) : v)); if (ENVS.has(key)) return ENVS.get(key);
  const u = ENVBAKE.uniforms, X = rig.boxes || []; u.uNB.value = Math.min(MAXB, X.length);
  X.slice(0, MAXB).forEach((b, i) => {
    const c = dirOf(b.az, b.el), up = Math.abs(c.y) > 0.98 ? new THREE.Vector3(0, 0, -1) : new THREE.Vector3(0, 1, 0), r = new THREE.Vector3().crossVectors(up, c).normalize(), v = new THREE.Vector3().crossVectors(c, r);
    const q = b.roll || 0; u.uBc.value[i].copy(c); u.uBr.value[i].copy(r).multiplyScalar(Math.cos(q * DEG)).addScaledVector(v, Math.sin(q * DEG)); u.uBu.value[i].copy(v).multiplyScalar(Math.cos(q * DEG)).addScaledVector(r, -Math.sin(q * DEG));
    const col = b.flag ? new THREE.Color(0, 0, 0) : colOf(b.c ?? 6500).multiplyScalar(b.i ?? 1); u.uBcol.value[i].set(col.r, col.g, col.b, b.flag || 0); u.uBs.value[i].set(Math.tan(Math.min(82, b.w / 2) * DEG), Math.tan(Math.min(82, b.h / 2) * DEG), b.soft ?? 0.05, b.fall ?? 0.4);
  });
  skyUniforms(u, rig, gnd);
  if (!ENVRT) ENVRT = new THREE.WebGLRenderTarget(2048, 1024, { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false, generateMipmaps: false });
  if (!PMREM) PMREM = new THREE.PMREMGenerator(renderer);
  blit(ENVBAKE, ENVRT); ENVRT.texture.mapping = THREE.EquirectangularReflectionMapping;
  const rt = PMREM.fromEquirectangular(ENVRT.texture); renderer.setRenderTarget(null);
  if (ENVS.size >= 4) { const [k0, v0] = ENVS.entries().next().value; v0.dispose(); ENVS.delete(k0); }
  ENVS.set(key, rt); return rt;
}
function skyUniforms(u, rig, gnd) {
  u.uTop.value.copy(rig.env.top); u.uHor.value.copy(rig.env.hor); u.uGnd.value.copy(gnd || rig.env.hor); u.uPow.value = rig.env.pow ?? 0.5; u.uCloud.value = rig.cloud || 0; u.uSeam.value.set(...(rig.sky ? [-0.05, 0.02] : [-0.55, 0.3]));      // a paper sweep has no horizon line
  const tb = rig.tubes || []; u.uNT.value = Math.min(7, tb.length); tb.slice(0, 7).forEach((q, k) => { u.uTb.value[k].set(q.az * DEG, q.w * DEG, Math.sin(q.lo * DEG), Math.sin(q.hi * DEG)); const c = colOf(q.c); u.uTc.value[k].set(c.r, c.g, c.b).multiplyScalar(q.i); });
  if (rig.sun) { u.uSunD.value.copy(dirOf(rig.sun.az, rig.sun.el)); u.uSunC.value.copy(colOf(rig.sun.c)).multiplyScalar(rig.sun.i); u.uSunR.value = rig.sun.r * DEG; u.uGlow.value = rig.sun.glow ?? 0.5; } else { u.uSunC.value.setRGB(0, 0, 0); u.uGlow.value = 0; }
}
function invLut() {
  if (INVLUT) return INVLUT;
  const n = 1024, a = new Uint16Array(n); for (let k = 0; k < n; k++) { const s = k / (n - 1); a[k] = THREE.DataUtils.toHalfFloat(invCurve(Math.min(0.995, s * s))); }
  INVLUT = new THREE.DataTexture(a, n, 1, THREE.RedFormat, THREE.HalfFloatType); INVLUT.minFilter = INVLUT.magFilter = THREE.LinearFilter; INVLUT.needsUpdate = true; return INVLUT;
}

const GROUND_PARS = `
uniform vec3 gBase, gPool, gHaze; uniform vec4 gC; uniform vec2 gShade; uniform vec4 gRef; uniform float gPage, gFar, gRip, gWet, gShadowOnly, gCausOn, s3focal; uniform sampler2D tRefl, tReflD, tCaus; uniform vec4 gCausM; uniform vec3 gCausC; uniform vec2 s3nf; uniform vec3 s3fwd;
float s3gz(vec2 uv){ float d = texture2D(tReflD, uv).x; return (s3nf.x * s3nf.y) / (s3nf.y - d * (s3nf.y - s3nf.x)); }
`;
const GROUND_OUT = `
{
  float sk = 1.0, sd = 1.0; vec3 Vw = normalize(vS3W - cameraPosition); vec2 gp = vS3W.xz - gC.xy; float gd = length(gp);
  #if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 1
    sk = getShadow(directionalShadowMap[0], directionalLightShadows[0].shadowMapSize, directionalLightShadows[0].shadowBias, directionalLightShadows[0].shadowRadius, vDirectionalShadowCoord[0]);
    sd = getShadow(directionalShadowMap[1], directionalLightShadows[1].shadowMapSize, directionalLightShadows[1].shadowBias, directionalLightShadows[1].shadowRadius, vDirectionalShadowCoord[1]);
  #endif
  float near = 1.0 - smoothstep(gFar * 0.5, gFar, gd); vec3 c; float al = 1.0;
  if (gPage > 0.5) { c = gBase * mix(1.0, (1.0 - gShade.x * (1.0 - sk)) * (1.0 - gShade.y * (1.0 - sd)), near) + gPool * exp(-gd * gd / (gC.z * gC.z)) * (0.35 + 0.65 * sk) * mix(0.5, 1.0, sd) * smoothstep(0.0, 0.3, 0.5 - abs(gl_FragCoord.x / s3res.x - 0.5)); }
  else c = outgoingLight * mix(1.0 - gShade.y * 0.8, 1.0, sd);
  float puddle = gWet > 0.5 ? smoothstep(-0.12, 0.22, s3fbm(vec3(vS3W.xz * 0.55, 4.0)) + 0.1) : 1.0;
  if (gWet > 0.5) c *= mix(1.0, 0.55, puddle);
  if (gCausOn > 0.5) { vec2 cu = (vS3W.xz - gCausM.xy) * gCausM.zw + 0.5; if (cu.x > 0.0 && cu.x < 1.0 && cu.y > 0.0 && cu.y < 1.0) { vec3 fine = 0.55 * textureLod(tCaus, cu, 0.8).rgb + 0.45 * textureLod(tCaus, cu, 2.2).rgb, hue = textureLod(tCaus, cu, 2.9).rgb, far = textureLod(tCaus, cu, 4.0).rgb, k = hue * min(4.0, dot(fine, vec3(0.333)) / max(1e-3, dot(hue, vec3(0.333))));      // sharp in brightness, smooth in colour
    c += k * smoothstep(0.02, 0.16, dot(far, vec3(0.333))) * gCausC; } }      // single stray rays are dropped, the bundled light stays
  #ifdef S3_REFL
  { vec2 uv = gl_FragCoord.xy / s3res; uv.x = 1.0 - uv.x; float zg = dot(vS3W - cameraPosition, s3fwd);
    if (gRip > 0.0) { vec3 q = vec3(vS3W.xz * 2.1, s3time * 0.5); vec2 sl = vec2(s3n(q) + 0.5 * s3n(q * 2.3 + 4.0), s3n(q + 9.0) + 0.5 * s3n(q * 2.3 + 13.0)) * gRip; uv += sl * vec2(0.5, 1.0) * clamp(4.0 / zg, 0.05, 1.0); }
    else if (gWet > 1.5) uv += vec2(s3n(vec3(vS3W.xz * 44.0, 1.0)), 2.6 * s3n(vec3(vS3W.xz * 44.0, 7.0))) * 0.0042 * (1.8 - puddle) * clamp(5.0 / zg, 0.1, 1.0);
    else if (gWet > 0.5) uv += vec2(s3n(vec3(vS3W.xz * 26.0, 1.0)), s3n(vec3(vS3W.xz * 26.0, 7.0))) * 0.006 * (1.6 - puddle);
    float ro = gRef.y * (gWet > 0.5 ? mix(3.2, 0.6, puddle) : 1.0), ph = 6.2831853 * s3h3(vec3(gl_FragCoord.xy, s3i)).x;
    float dz = max(0.02, dot(vec3(gC.x, vS3W.y, gC.y) - cameraPosition, s3fwd) - zg), rad = ro * dz / (zg + dz) * s3focal / s3res.y * 0.9;      // the further a mirrored point stands from the floor point, the softer
    vec4 s = vec4(0.0); float sw = 0.0; int nt = s3cnt > 7.5 ? 10 : 20;
    for (int k = 0; k < 20; k++) { if (k >= nt) break; float r = sqrt((float(k) + 0.5) / float(nt)) * rad, a = float(k) * 2.399963 + ph; vec2 o = vec2(cos(a), sin(a) * (gWet > 1.5 ? 4.5 : 1.8)) * r; o.x *= s3res.y / s3res.x; vec4 t = textureLod(tRefl, uv + o, clamp(log2(rad * s3res.y * 0.5) - 0.7, 0.0, 6.0)); float w = exp(-2.2 * (float(k) + 0.5) / float(nt)); t.rgb = clamp(t.rgb, 0.0, 12.0); s += t * w; sw += w; }
    s /= sw; float fr = gRef.x * mix(gRef.z, 1.0, pow(1.0 - clamp(-Vw.y, 0.0, 1.0), 3.0)) * (gWet > 0.5 ? mix(0.35, 1.0, puddle) : 1.0) * (gPage > 0.5 ? near : 1.0);
    c = c * (1.0 - fr * s.a) + s.rgb * fr; }
  #endif
  if (gHaze.x > 0.0) { vec3 hz = s3Sky(normalize(vec3(Vw.x, 0.004, Vw.z)), 0.0); c = mix(c, hz, 1.0 - exp(-pow(max(0.0, length(vS3W - cameraPosition) - gHaze.y) / gHaze.x, 1.4))); }
  if (gShadowOnly > 0.5) { al = clamp(1.0 - (1.0 - gShade.x * 0.75 * (1.0 - sk)) * (1.0 - gShade.y * 0.75 * (1.0 - sd)), 0.0, 1.0) * near; vec3 ink = gBase * 0.06; vec3 add = max(vec3(0.0), c - gBase * mix(1.0, (1.0 - gShade.x * (1.0 - sk)) * (1.0 - gShade.y * (1.0 - sd)), near)); float ad = clamp(max(add.r, max(add.g, add.b)), 0.0, 1.0); c = (ink * al * (1.0 - ad) + add) ; al = al * (1.0 - ad) + ad; c /= max(al, 1e-3); }
  outgoingLight = c; diffuseColor.a = al;
}`;

class Stage {
  constructor(b) {
    this.b = b; this._page = b.box ? [...b.box.children] : []; this.THREE = THREE; this.W = b.w; this.H = b.h; this.portrait = b.h > b.w; this.d = b.d; this.cfg = b.cfg || {}; this.fps = b.fps || 30; this.transparent = !!b.transparent;
    this.tokens = {}; for (const [k, v] of Object.entries(b.tokens || {})) this.tokens[k] = cssColor(v);
    for (const [k, d] of [["bg", "#f2efe9"], ["fg", "#161616"], ["accent", "#ff5a1f"], ["muted", "#8a857c"]]) if (!this.tokens[k]) this.tokens[k] = cssColor(d);
    if (!this.tokens.accent2 || this.tokens.accent2.getHex() === this.tokens.accent.getHex()) { const [L, C, h] = toOklch(this.tokens.accent); this.tokens.accent2 = fromOklch(clamp(L + 0.06, 0.45, 0.82), Math.max(0.08, C * 0.9), h + 48); }
    if (!this.tokens.card) this.tokens.card = this.tokens.bg.clone();
    this.dark = lumOf(this.tokens.bg) < 0.18; this.rnd = mulberry(b.seed || 1); this.scene = new THREE.Scene(); this.scene.matrixWorldAutoUpdate = true;
    this.camera = new THREE.PerspectiveCamera(28, this.W / this.H, 0.1, 200); this.shift = [0, 0]; this.lens = { blur: 0, focus: null }; this.shutter = 0.5; this._tracks = []; this._labels = []; this._own = new Set(); this._probes = []; this._groundDone = false; this.time = 0; this.u = 0; this._boost = []; this._fast = []; this._fastAuto = true;
    this.look = { exposure: 1, saturation: 1, contrast: 1, bloom: null, bloomAt: null, vignette: 0, grain: 0, gain: new THREE.Color(1, 1, 1) }; this.air = null;
    this.mat = makeMats(this); this._cam = { target: new THREE.Vector3(0, 0.5, 0), dist: 7, az: 0, el: 6, roll: 0, fov: 28, zoom: 1 }; this._camSet = false;
    this.cam = {
      set: (o) => { Object.assign(this._cam, o); if (o.target) this._cam.target = this.v(o.target); this._camSet = true; return this.cam; },
      // every move: { from, to, t0 = 0, t1 = d, ease = "sineInOut" }; several moves add up
      orbit: (a = 12, o = {}) => this._move(o, (p, e) => { p.az += lerp(o.from ?? -a / 2, o.to ?? a / 2, e); }),
      crane: (a = 10, o = {}) => this._move(o, (p, e) => { p.el += lerp(o.from ?? 0, o.to ?? a, e); }),
      dolly: (k = 0.9, o = {}) => this._move(o, (p, e) => { p.dist *= lerp(o.from ?? 1, o.to ?? k, e); }),
      pan: (vec, o = {}) => { const q = this.v(vec); return this._move(o, (p, e) => { p.target.addScaledVector(q, e); }); },
      zoom: (k = 1.1, o = {}) => this._move(o, (p, e) => { p.zoom *= lerp(1, k, e); }),
      path: (pts, o = {}) => { const c = new THREE.CatmullRomCurve3(pts.map((q) => this.v(q)), false, "centripetal"), L = o.look ? new THREE.CatmullRomCurve3((Array.isArray(o.look[0]) || (o.look[0] && o.look[0].isVector3) ? o.look : [o.look, o.look]).map((q) => this.v(q))) : null; return this._move(o, (p, e) => { p.pos = c.getPoint(e); if (L) p.target = L.getPoint(e); }); },
      shake: (px = 6, o = {}) => this._move({ ease: "linear", ...o }, (p, e, t) => { const f = o.freq ?? 1.3, k = o.decay ? Math.exp(-Math.max(0, t - (o.t0 ?? 0)) * o.decay) * (t >= (o.t0 ?? 0) ? 1 : 0) : 1; p.sx = (p.sx || 0) + noise3(t * f, 3.1, 0) * px * k; p.sy = (p.sy || 0) + noise3(t * f, 9.7, 0) * px * k; p.roll += noise3(t * f, 5.5, 0) * px * 0.02 * k; }),
      still: () => { this._tracks.push(() => {}); return this.cam; },
    };
  }
  _move(o, f) { const t0 = o.t0 ?? 0, t1 = o.t1 ?? this.d, ez = typeof o.ease === "function" ? o.ease : EASE[o.ease || "sineInOut"] || EASE.sineInOut; this._tracks.push((p, t) => f(p, ez(c01((t - t0) / Math.max(1e-6, t1 - t0))), t)); return this.cam; }
  v(q) { return q && q.isVector3 ? q.clone() : q && q.isObject3D ? this.box(q).getCenter(new THREE.Vector3()) : new THREE.Vector3(q[0], q[1], q[2] || 0); }
  cue(name, dflt) { const v = (this.b.cues || {})[name]; return v === undefined || v === null ? dflt : v; }
  spring(tau, feel, v0) { return springAt(tau, feel, v0); }
  random(seed) { return mulberry((this.b.seed || 1) * 7919 + seed); }
  palette(n = 5) {      // the accent and its neighbours at matched lightness: extra hues that still belong to the style
    const [L, C, h] = toOklch(this.tokens.accent), c = Math.max(0.1, C), out = [this.tokens.accent.clone()], step = [0, 38, -34, 78, 158, -72, 118, 200]; for (let k = 1; k < n; k++) out.push(fromOklch(clamp(L + [0, 0.08, -0.05, 0.12, 0.02, -0.08, 0.05, 0.1][k % 8], 0.35, 0.86), c * [1, 0.92, 1, 0.8, 0.85, 0.95, 0.8, 0.8][k % 8], h + step[k % 8] + (k >= 8 ? 19 : 0))); return out; }
  hue(c, o = {}) { const [L, C, h] = toOklch(cssColor(c)); return fromOklch(o.l ?? L, o.c ?? C, h + (o.shift || 0)); }
  flat(c) { return invTone(typeof c === "string" && this.tokens[c] ? this.tokens[c] : cssColor(c)); }      // scene-linear colour that appears on screen exactly as c

  // ---- light
  rig(name = "auto", o = {}) {
    if (name === "auto") name = lumOf(this.tokens.bg) < 0.06 ? "dark_stage" : "product"; if (!RIGS[name]) throw new Error(`stage3d: 没有灯光「${name}」，可用：auto ${Object.keys(RIGS).join(" ")}`);
    const pg = o.page ? cssColor(o.page) : this.tokens.bg, r = RIGS[name]({ page: pg, light: lumOf(pg) >= 0.18, accent: this.tokens.accent, accent2: this.tokens.accent2 });
    for (const k of ["key", "dome", "env", "ground"]) r[k] = { ...r[k], ...(o[k] || {}) }; for (const k of ["boxes", "tubes", "sun", "cloud", "amb", "bloom", "exposure", "blur", "wall"]) if (o[k] !== undefined) r[k] = o[k]; if (o.addBoxes) r.boxes = [...r.boxes, ...o.addBoxes];
    this.rigName = name; this._rig = r; this.pageT = r.page ? r.page.clone() : null; this.pageS = r.page ? invTone(r.page) : new THREE.Color(0, 0, 0); const back = r.page ? toneJS(this.pageS.r, this.pageS.g, this.pageS.b) : [0, 0, 0]; this.pageB = new THREE.Color(...back);
    if (this.lens.blur === 0 && r.blur) this.lens.blur = r.blur;
    if (this._sky) { this.scene.remove(this._sky); this._sky = null; }
    if (r.sky && !this.transparent) { const u = ENV_UNI(); skyUniforms(u, r, null); this._sky = new THREE.Mesh(new THREE.SphereGeometry(150, 48, 32), this.own(new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: u, vertexShader: "varying vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix * mat4(mat3(viewMatrix)) * vec4(position, 1.0); gl_Position = p; }", fragmentShader: `${GLSL_NOISE} ${ENV_GLSL} varying vec3 vD; void main(){ vec3 d = normalize(vD); d.y = max(d.y, 0.004); gl_FragColor = vec4(s3Sky(normalize(d), 0.0), 1.0); }` }))); this._sky.renderOrder = -1000; this._sky.frustumCulled = false; this.scene.add(this._sky); }
    if (r.wall && !this.transparent) { const w = new THREE.Mesh(new THREE.PlaneGeometry(60, 30, 1, 1), this.mat.concrete({ color: r.wall, bump: 0.35, detail: 3 })); w.position.set(0, 14, o.wallZ ?? -3.2); w.receiveShadow = true; w.userData.s3bg = true; this._wall = w; this.scene.add(w); }
    if (!this.key) { this.key = new THREE.DirectionalLight(0xffffff, 1); this.dome = new THREE.DirectionalLight(0xffffff, 1); for (const [L, s] of [[this.key, 2048], [this.dome, 1024]]) { L.castShadow = true; L.shadow.mapSize.set(s, s); L.shadow.autoUpdate = true; this.scene.add(L, L.target); } }
    this.key.color.copy(colOf(r.key.c)); this.key.intensity = r.key.i; this.dome.color.copy(colOf(r.dome.c)); this.dome.intensity = r.dome.i; if (r.second && !this._second) { this._second = new THREE.DirectionalLight(0xffffff, 1); this.scene.add(this._second); } if (this._second) { this._second.color.copy(colOf((r.second || r.key).c)); this._second.intensity = r.second ? r.second.i : 0; this._second.position.copy(dirOf((r.second || r.key).az, (r.second || r.key).el).multiplyScalar(20)); }
    const G = r.ground, gnd = r.page ? this.pageS.clone().multiplyScalar(0.8) : colOf(G.color || "#888888").multiplyScalar(0.8 * (0.25 + 0.22 * r.key.i * Math.sin(r.key.el * DEG))); this._env = bakeEnv(r, gnd); this.scene.environment = this._env.texture; this.look.exposure = r.exposure ?? 1; if (this.look.bloom === null || this._bloomAuto) { this.look.bloom = r.bloom; this._bloomAuto = true; } this.light = { key: this.key, dome: this.dome, rig: r, gain: 1, rotate: 0, amb: r.amb };
    return this;
  }
  // kind: sweep (seamless paper) · mirror (polished) · wet (asphalt with puddles) · matte · water · shadow_only · none
  ground(kind, o = {}) {
    if (this._ground) { this.scene.remove(this._ground); this._ground = null; this._refl = false; } this._groundDone = true; if (kind === false || kind === "none") return null;
    const r = this._rig, dflt = r.ground, k = kind || dflt.kind, K = { sweep: { refl: 0.05, rough: 0.5 }, mirror: { refl: 0.55, rough: 0.12 }, wet: { refl: 0.8, rough: 0.12 }, matte: { refl: 0, rough: 0.6 }, water: { refl: 0.95, rough: 0.05, ripple: 0.05 }, shadow_only: { refl: 0, rough: 0.5 } }[k]; if (!K) throw new Error(`stage3d: 没有地面「${k}」，可用：sweep mirror wet matte water shadow_only none`);
    const p = { ...(k === dflt.kind ? dflt : { ...dflt, ...K }), ...o }, only = k === "shadow_only" || this.transparent; if (o.refl === undefined && k !== dflt.kind) p.refl = K.refl; const y = p.y ?? 0, page = !!r.page && !p.color;
    const u = this._gu = { gBase: { value: this.pageS.clone() }, gPool: { value: (this.dark || lumOf(this.pageT || WHITE) < 0.2 ? hueOf(this.tokens.accent, 0.12) : this.pageS.clone()).multiplyScalar(p.pool || 0) }, gHaze: { value: new THREE.Vector3(p.haze ? 26 / p.haze : 0, 9, 0) }, gC: { value: new THREE.Vector4(p.x || 0, p.z || 0, p.poolSize ?? 2.4, 0) }, gShade: { value: new THREE.Vector2(...(p.shade || [0.6, 0.6])) }, gRef: { value: new THREE.Vector4(p.refl || 0, p.rough ?? 0.3, p.fresnel ?? 0.45, 0) },
      gPage: { value: page ? 1 : 0 }, gFar: { value: p.far ?? 16 }, gRip: { value: k === "water" ? p.ripple ?? 0.05 : 0 }, gWet: { value: k === "wet" ? (p.asphalt ? 2 : 1) : 0 }, gShadowOnly: { value: only ? 1 : 0 }, gCausOn: { value: 0 }, tCaus: { value: null }, gCausM: { value: new THREE.Vector4() }, gCausC: { value: new THREE.Color(1, 1, 1) }, tRefl: { value: null }, tReflD: { value: null }, ...ENV_UNI() };
    skyUniforms(u, r, null); if (only && !page) u.gBase.value.setRGB(0.5, 0.5, 0.5);
    this._refl = p.refl > 0 && !(only && !o.refl); this._gy = y;
    const m = phys({ color: p.color ? colOf(p.color) : new THREE.Color(0.5, 0.5, 0.5), roughness: k === "water" ? 0.1 : Math.max(0.35, p.rough ?? 0.5), specularIntensity: page ? 0 : k === "wet" && p.asphalt ? 0.06 : 0.6, transparent: only }, { key: "ground" + (page ? "P" : k === "wet" && p.asphalt ? "A" : "L"), uniforms: { ...u, s3focal: U.s3focal }, defines: this._refl ? { S3_REFL: "" } : {}, pars: ENV_GLSL + GROUND_PARS, bump: page || k === "water" ? undefined : k === "wet" && p.asphalt ? "return 0.0022 * s3n(p * 58.0) * s3fade(58.0) + 0.0012 * s3n(p * 23.0);" : "return (0.010 * s3fbm(p * 1.7) + 0.0024 * s3n(p * 21.0) * s3fade(21.0)) * 0.9;", color: page ? "" : "diffuseColor.rgb *= 1.0 + 0.22 * s3fbm(vS3P * 0.8) + 0.10 * s3n(vS3P * 14.0) * s3fade(14.0);", out: GROUND_OUT });
    const g = new THREE.PlaneGeometry(300, 300, 1, 1); g.rotateX(-Math.PI / 2); this._ground = new THREE.Mesh(g, m); this._ground.position.y = y; this._ground.receiveShadow = true; this._ground.userData.s3bg = true; this._ground.renderOrder = only ? -10 : 0; this.scene.add(this._ground); return this._ground;
  }
  // your own look on top of the studio light: three's MeshPhysicalMaterial parameters + GLSL hooks (see references/stage3d.md)
  material(params = {}, h = {}) { if (!h.key) throw new Error("stage3d: S.material 的第二个参数要有 key（给这种材质起个名字）"); const u = {}; for (const [k, v] of Object.entries(h.uniforms || {})) u[k] = v && typeof v === "object" && "value" in v ? v : { value: v }; const q = { ...params }; for (const k of ["color", "emissive", "sheenColor", "attenuationColor", "specularColor"]) if (q[k] !== undefined) q[k] = typeof q[k] === "string" && this.tokens[q[k]] ? this.tokens[q[k]].clone() : cssColor(q[k]); return phys(q, { ...h, key: "own|" + h.key, uniforms: u }); }
  // a liquid, a melting body, anything without a mesh: glsl holds "float s3D(vec3 p)" (distance in local units, negative inside) inside a box of half size o.half.
  // o.mat any S.mat (glass, water, ice too) · o.uniforms { name: value } · o.words { A: "水" } → GLSL float s3wordA(vec2 p) / s3lettersA(vec3 p, float depth, float bevel), o.size, o.font · o.steps 80 · o.relax 0.9
  march(glsl, o = {}) {
    const half = o.half || [1, 1, 1], U2 = {}, words = typeof o.words === "string" ? { "": o.words } : o.words || {}, H3 = new THREE.Vector3(...half); let pars = "uniform vec3 s3mH; const float s3mE = 1.0;\nfloat s3smin(float a, float b, float k){ float h = max(k - abs(a - b), 0.0) / max(k, 1e-5); return min(a, b) - h * h * k * 0.25; }\n";
    for (const [k, v] of Object.entries(o.uniforms || {})) U2[k] = v && typeof v === "object" && "value" in v ? v : { value: v }; U2.s3mH = { value: H3 };
    const info = {}; for (const [k, str] of Object.entries(words)) { const F = this.glyphField(str, o.res || 220, o.font), sz = o.size || 1, b = F.box; U2["s3wT" + k] = { value: this.own(sdfTexture(F, sz)) }; U2["s3wM" + k] = { value: new THREE.Vector4(1 / (F.nx * F.h * sz), 1 / (F.ny * F.h * sz), (((b[0] + b[2]) / 2 - F.x0) / F.h + 0.5) / F.nx, ((b[1] - F.y0) / F.h + 0.5) / F.ny) }; info[k] = { w: (b[2] - b[0]) * sz, h: (b[3] - b[1]) * sz };
      pars += `uniform sampler2D s3wT${k}; uniform vec4 s3wM${k}; float s3word${k}(vec2 p){ vec2 q = p * s3wM${k}.xy + s3wM${k}.zw, c = clamp(q, 0.003, 0.997); return textureLod(s3wT${k}, c, 0.0).r + length((q - c) / s3wM${k}.xy); } float s3letters${k}(vec3 p, float dep, float r){ vec2 w = vec2(s3word${k}(p.xy) + r, abs(p.z) - dep * 0.5 + r); return min(max(w.x, w.y), 0.0) + length(max(w, 0.0)) - r; }\n`; }
    pars += Object.entries(o.uniforms || {}).filter(([k]) => !new RegExp(`uniform[^;]*\\b${k}\\b`).test(glsl)).map(([k]) => { const v = U2[k].value, t = typeof v === "number" ? "float" : v.isColor || v.isVector3 ? "vec3" : v.isVector2 ? "vec2" : v.isVector4 ? "vec4" : v.isTexture ? "sampler2D" : Array.isArray(v) ? `${v[0].isVector4 ? "vec4" : v[0].isVector3 ? "vec3" : v[0].isVector2 ? "vec2" : "float"}` : "float"; return `uniform ${t} ${k}${Array.isArray(v) ? `[${v.length}]` : ""};\n`; }).join("") + glsl + "\n" + (/vec3 s3DN\s*\(/.test(glsl) ? "" : SDF_GLSL.num);
    let m = o.mat || this.mat.chrome(); const g = m.userData.s3; if (g.glass) m = g.remake({ sdf: "march", half }); const h = m.userData.s3; h.uniforms = { ...(h.uniforms || {}), ...U2 }; h.defines = { ...(h.defines || {}), S3_STEPS: o.steps || 80, S3_RELAX: num(o.relax ?? 0.9) }; Object.assign(m.defines, h.defines); h.march = pars; m.side = THREE.BackSide;
    h.vpars = "varying vec3 vS3B;\n" + (h.vpars || ""); h.vert = "vS3B = position;\n" + (h.vert || "").replace("vS3B = position;", "");
    const dens = { value: g.glass ? g.opts.shadow ?? 0.5 : 1 }, dep = this.own(new THREE.ShaderMaterial({ side: THREE.BackSide, defines: { S3_STEPS: o.steps || 80, S3_RELAX: num(o.relax ?? 0.9) }, uniforms: { ...SHARED, ...U2, uDens: dens }, vertexShader: "varying vec3 vS3B; void main(){ vS3B = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
      fragmentShader: `#include <packing>\nuniform mat4 modelMatrix, projectionMatrix; uniform float uDens, s3i, s3cnt, s3time; varying vec3 vS3B; ${GLSL_NOISE} ${pars} ${MARCH} void main(){ if (uDens < 1.0 && fract(0.3 + s3i * 0.618034) > uDens) discard; vec3 rd = normalize(inverse(mat3(modelMatrix)) * vec3(-viewMatrix[0].z, -viewMatrix[1].z, -viewMatrix[2].z)), ro = vS3B - rd * 30.0; vec2 b = s3box(ro, rd); float t; if (b.x > b.y || !s3March(ro, rd, b.x, b.y, t)) discard; vec4 c = projectionMatrix * viewMatrix * modelMatrix * vec4(ro + rd * t, 1.0); gl_FragColor = packDepthToRGBA(c.z / c.w * 0.5 + 0.5); }` })); h.depth = dep;
    const q = new THREE.Mesh(new THREE.BoxGeometry(half[0] * 2, half[1] * 2, half[2] * 2), m); q.userData.words = info; q.uniforms = h.uniforms; if (!o.cut) (this._march = this._march || []).push({ q, half, m: pass(`uniform float s3time; ${GLSL_NOISE} ${pars} varying vec2 vUv; void main(){ float f = floor(vUv.x * 6.0); vec2 e = (vec2(fract(vUv.x * 6.0), vUv.y) * 2.0 - 1.0) * 0.98; vec3 p = f < 0.5 ? vec3(1.0, e) : f < 1.5 ? vec3(-1.0, e) : f < 2.5 ? vec3(e.x, 1.0, e.y) : f < 3.5 ? vec3(e.x, -1.0, e.y) : f < 4.5 ? vec3(e, 1.0) : vec3(e, -1.0); float s = s3D(p * s3mH); gl_FragColor = vec4(step(s, -0.004), clamp(-s / max(s3mH.x, max(s3mH.y, s3mH.z)), 0.0, 1.0), 0.0, 1.0); }`, { ...SHARED, ...U2 }) }); (o.parent || this.scene).add(q); return q;
  }
  _marchCheck(t) {      // a body that reaches a face of its box is cut flat there: warn once per body
    const N = 20, W6 = N * 6; for (const c of this._march || []) { if (c.said) continue; const rt = this._mcRT || (this._mcRT = this.own(new THREE.WebGLRenderTarget(W6, N, { depthBuffer: false }))); U.s3time.value = t; blit(c.m, rt); const px = new Uint8Array(W6 * N * 4); renderer.readRenderTargetPixels(rt, 0, 0, W6, N, px); const deep = new Array(6).fill(0); for (let j = 0; j < N; j++) for (let i = 0; i < W6; i++) { const k = (j * W6 + i) * 4; if (px[k] > 127) { const f = (i / N) | 0; deep[f] = Math.max(deep[f], (px[k + 1] / 255) * Math.max(...c.half), 0.004); } }
      const low = this._ground && V1.set(0, -c.half[1], 0).applyMatrix4(c.q.matrixWorld).y <= (this._gy || 0) + 0.02; if (low) deep[3] = 0; const names = ["右 +x", "左 -x", "上 +y", "下 -y", "前 +z", "后 -z"], hit = deep.map((v, f) => (v > 0 ? `${names[f]}（超出约 ${v.toFixed(2)}）` : "")).filter(Boolean); if (hit.length) { c.said = true; console.warn(`stage3d [${this.b.cid}]: S.march 的形体在 t = ${t.toFixed(2)} s 被盒子切平：${hit.join("，")}。把 half 调大，或让形体离盒面远一点；故意切平就传 cut: true`); } } }
  // ---- things
  own(x) { this._own.add(x); return x; }
  add(...o) { this.scene.add(...o); return o[0]; }
  mesh(geo, mat, o = {}) { const m = new THREE.Mesh(geo, mat || this.mat.ceramic()); if (o.pos) m.position.copy(this.v(o.pos)); if (o.rot) m.rotation.set(...o.rot); if (o.scale) m.scale.setScalar(o.scale); if (o.shadow === false) m.castShadow = false; (o.parent || this.scene).add(m); return m; }
  box(o) { o.updateWorldMatrix(true, true); return new THREE.Box3().setFromObject(o); }
  rbox(w, h, dd, r = 0.06, seg = 6) {      // box with rounded edges
    const g = new THREE.BoxGeometry(1, 1, 1, seg * 2 + 1, seg * 2 + 1, seg * 2 + 1), P = g.attributes.position, N = g.attributes.normal, H = [w / 2, h / 2, dd / 2]; r = Math.min(r, ...H); const n = seg * 2 + 1;
    for (let i = 0; i < P.count; i++) { const v = [P.getX(i), P.getY(i), P.getZ(i)], c = [], e = []; for (let k = 0; k < 3; k++) { const g1 = Math.round((v[k] + 0.5) * n), s = g1 <= seg ? -1 : 1, q = g1 <= seg ? 1 - g1 / seg : (g1 - seg - 1) / seg; const A = Math.tan(q * Math.PI / 4); c.push(s * (H[k] - r)); e.push(s * A); } const l = Math.hypot(...e) || 1; P.setXYZ(i, c[0] + e[0] / l * r, c[1] + e[1] / l * r, c[2] + e[2] / l * r); N.setXYZ(i, e[0] / l, e[1] / l, e[2] / l); }
    g.computeBoundingSphere(); return g; }
  text(str, o = {}) {
    if (o.stretch && o.stretch !== 1) o = { ...o, font: `${o.font || this.b.font}|y${o.stretch}` };      // tall poster numerals
    const p = { size: 1, depth: 0.28, bevel: 0.045, segs: 8, align: "center", lineHeight: 1.12, tracking: 0, pivot: "base", profile: "round", stretch: 1, font: this.b.font, ...o }, S = this, lines = layoutText(str, p), n = [...String(str).replace(/\s/g, "")].length, res = p.res || (n <= 2 ? 288 : n <= 5 ? 224 : n <= 10 ? 160 : 112);
    const G = new THREE.Group(), all = []; let lo = 1e9, hi = -1e9, L = 1e9, Rr = -1e9;
    lines.forEach((ln, li) => { const last = ln[ln.length - 1], w = ln.length ? last.x + last.a : 0; let inkL = 1e9, inkR = -1e9; ln.forEach((g) => { const b = outline(p.font, g.ch).box; if (b) { inkL = Math.min(inkL, g.x + b[0]); inkR = Math.max(inkR, g.x + b[2]); } }); const off = p.align === "left" ? -inkL : p.align === "right" ? -inkR : -(inkL + inkR) / 2;
      ln.forEach((g, gi) => { const F = field(p.font, g.ch, res); if (!F) return; const b = F.box, cx = (b[0] + b[2]) / 2, cy = (b[1] + b[3]) / 2; all.push({ F, ch: g.ch, li, gi, cx, cy, x: off + g.x + cx, y: -li * p.lineHeight, b }); lo = Math.min(lo, -li * p.lineHeight + b[1]); hi = Math.max(hi, -li * p.lineHeight + b[3]); L = Math.min(L, off + g.x + b[0]); Rr = Math.max(Rr, off + g.x + b[2]); }); });
    const sz = p.size, mat = p.material || this.mat.ceramic(); G.chars = [];
    for (const q of all) {
      const base = p.pivot === "center" ? q.cy : lo - q.y, geo = solid(q.F, { size: sz, depth: p.depth, bevel: p.bevel, segs: p.segs, profile: p.profile, cx: q.cx, cy: base }), m = new THREE.Mesh(geo, mat); m.position.set(q.x * sz, (q.y + base - lo) * sz, 0);
      const F = q.F, bx = q.b, info = { get texture() { return this._t || (this._t = S.own(sdfTexture(F, sz))); }, map: new THREE.Vector4(1 / (F.nx * F.h * sz), 1 / (F.ny * F.h * sz), ((q.cx - F.x0) / F.h + 0.5) / F.nx, ((base - F.y0) / F.h + 0.5) / F.ny), bevel: Math.min(p.bevel, p.depth / 2) , depth: p.depth, step: 1.5 * F.h * sz, box: new THREE.Vector2(Math.max(Math.abs(bx[0] - q.cx), Math.abs(bx[2] - q.cx)) * sz, Math.max(Math.abs(bx[1] - base), Math.abs(bx[3] - base)) * sz), field: F };
      m.userData = { ch: q.ch, i: G.chars.length, line: q.li, home: m.position.clone(), center: new THREE.Vector3(0, (q.cy - base) * sz, 0), w: (bx[2] - bx[0]) * sz, h: (bx[3] - bx[1]) * sz, sdf: info }; G.chars.push(m); G.add(m);
    }
    G.setMaterial = (mm, i) => { const list = i === undefined ? G.chars : [G.chars[i]]; list.forEach((c, k) => { let x = typeof mm === "function" ? mm(c, k) : mm; const s = x.userData && x.userData.s3; if (s && s.glass && !(s.opts.sdf)) x = s.remake({ sdf: c.userData.sdf }); c.material = x; }); return G; };
    G.setMaterial(mat); G.bbox = new THREE.Box3(new THREE.Vector3(L * sz, 0, -p.depth / 2), new THREE.Vector3(Rr * sz, (hi - lo) * sz, p.depth / 2)); G.width = (Rr - L) * sz; G.height = (hi - lo) * sz; G.depth = p.depth; (o.parent || this.scene).add(G); return G;
  }
  glyphField(str, res = 200, font) { return field(font || this.b.font, str, res); }
  glyphSolid(F, o = {}) { return solid(F, { size: 1, depth: 0.2, bevel: 0.03, segs: 8, ...o }); }      // geometry from a field { d, nx, ny, h, x0, y0, font, str } you changed yourself (give it a new str)
  dataTexture(a, w, h) {      // four floats per texel, smoothly interpolated: fields for your own shaders
    const lin = !!gl.getExtension("OES_texture_float_linear"); let q = a; if (!lin) { q = new Uint16Array(a.length); for (let k = 0; k < a.length; k++) q[k] = THREE.DataUtils.toHalfFloat(a[k]); }
    const t = this.own(new THREE.DataTexture(q, w, h, THREE.RGBAFormat, lin ? THREE.FloatType : THREE.HalfFloatType)); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t; }
  glyphSDF(str, res = 200, font) { const F = this.glyphField(str, res, font); return { texture: this.own(sdfTexture(F)), field: F, w: F.nx * F.h, h: F.ny * F.h, x0: F.x0, y0: F.y0, at: (x, y) => F.at(x, y) }; }
  glyphShapes(str, font) { font = font || this.b.font; const out = []; let pen = 0, prev = ""; for (const ch of str) { const g = outline(font, ch); pen += kern(font, prev, ch); for (const p of g.polys || []) { let a = 0; p.forEach((q, k) => { const r = p[(k + 1) % p.length]; a += q[0] * r[1] - r[0] * q[1]; }); out.push({ ch, points: p.map((q) => new THREE.Vector2(q[0] + pen, q[1])), hole: false, area: a / 2 }); } pen += g.a; prev = ch; } const big = out.reduce((m, p) => (Math.abs(p.area) > Math.abs(m) ? p.area : m), 0); out.forEach((p) => { p.hole = Math.sign(p.area) !== Math.sign(big); }); return out; }
  glyphPoints(str, n = 20000, o = {}) {      // n points filling the letters (even, repeatable); d = distance to the outline. Centred in x, bottom at y = 0
    const F = field(o.font || this.b.font, str, o.res || 160), sz = o.size || 1, dp = o.depth ?? 0.2, r = this.random(o.seed || 11), P = new Float32Array(n * 3), D2 = new Float32Array(n), b = F.box, mx = (b[0] + b[2]) / 2; let k = 0, i = 0;
    while (k < n && i < n * 60) { i++; const x = lerp(b[0], b[2], lds(i, 0)), y = lerp(b[1], b[3], lds(i, 1)), d = F.at(x, y); if (d > -(o.inset || 0)) continue; if (o.edge && r() > Math.exp((d * 1) / o.edge)) continue; P[k * 3] = (x - mx) * sz; P[k * 3 + 1] = (y - b[1]) * sz; P[k * 3 + 2] = (r() - 0.5) * dp; D2[k++] = -d * sz; } return { pos: P, dist: D2, n: k, w: (b[2] - b[0]) * sz, h: (b[3] - b[1]) * sz }; }
  instances(geo, mat, n, each) {      // each(i, o) fills o.pos / o.rot / o.quat / o.scale / o.color for copy i; call .update(fn) every frame to move them
    const m = new THREE.InstancedMesh(geo, mat, n), o = new THREE.Object3D(), c = new THREE.Color(); m.frustumCulled = false;
    m.update = (fn) => { let hasC = false; for (let i = 0; i < n; i++) { const q = { pos: o.position.set(0, 0, 0), rot: o.rotation, quat: o.quaternion.identity(), scale: o.scale.set(1, 1, 1), color: null }; q.rot.set(0, 0, 0); fn(i, q); if (typeof q.scale === "number") o.scale.setScalar(q.scale); o.updateMatrix(); m.setMatrixAt(i, o.matrix); if (q.color) { m.setColorAt(i, q.color.isColor ? q.color : c.copy(cssColor(q.color))); hasC = true; } } m.instanceMatrix.needsUpdate = true; if (hasC) m.instanceColor.needsUpdate = true; return m; };
    if (each) m.update(each); this.scene.add(m); return m; }
  points(n, o = {}) {      // up to ~500 000 dots. o: pos(i, out), color(i, out) | color, size (world), kind: "glow" (additive) | "bead" (lit ball) | "dust"
    const g = new THREE.BufferGeometry(), P = new Float32Array(n * 3), C = new Float32Array(n * 3), Z = new Float32Array(n), base = cssColor(o.color && typeof o.color !== "function" ? (typeof o.color === "string" && this.tokens[o.color]) || o.color : this.tokens.accent), v = [0, 0, 0], c = new THREE.Color(), kind = o.kind || "bead";
    if (o.array) P.set(o.array.subarray(0, n * 3)); for (let i = 0; i < n; i++) { if (o.pos) { o.pos(i, v); P[i * 3] = v[0]; P[i * 3 + 1] = v[1]; P[i * 3 + 2] = v[2]; } c.copy(base); if (typeof o.color === "function") o.color(i, c); C[i * 3] = c.r; C[i * 3 + 1] = c.g; C[i * 3 + 2] = c.b; Z[i] = typeof o.scale === "function" ? o.scale(i) : 1; }
    g.setAttribute("position", new THREE.BufferAttribute(P, 3)); g.setAttribute("color", new THREE.BufferAttribute(C, 3)); g.setAttribute("aZ", new THREE.BufferAttribute(Z, 1));
    const m = new THREE.ShaderMaterial({ transparent: kind !== "bead", depthWrite: kind === "bead", blending: kind === "glow" ? THREE.AdditiveBlending : THREE.NormalBlending, uniforms: { ...SHARED, uS: { value: o.size ?? 0.02 }, uGain: { value: o.gain ?? (kind === "glow" ? 1.6 * Math.min(1, 24000 / n) : 1) }, uOp: { value: o.opacity ?? 1 }, uAmb: { value: new THREE.Color(0.3, 0.3, 0.32) }, uAp: { value: 0 }, uFo: { value: 1 } },
      vertexShader: "attribute float aZ; attribute vec3 color; uniform float uS, s3focal, uAp, uFo; varying vec3 vC, vW; varying float vK; void main(){ vC = color; vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; vec4 q = viewMatrix * w; gl_Position = projectionMatrix * q; float px = uS * aZ * s3focal / max(0.05, -q.z); vK = min(1.0, px / 1.5); gl_PointSize = clamp(px, 1.5, 512.0); }",
      fragmentShader: `uniform float uGain, uOp, s3clip, s3gy; uniform vec3 s3keyC, s3keyD, uAmb; uniform mat4 viewMatrix_; varying vec3 vC, vW; varying float vK; void main(){ if (s3clip > 0.5 && vW.y < s3gy) discard; vec2 q = gl_PointCoord * 2.0 - 1.0; float r2 = dot(q, q); ${kind === "bead" ? "if (r2 > 1.0) discard; vec3 n = vec3(q.x, -q.y, sqrt(1.0 - r2)); vec3 l = normalize(mat3(viewMatrix) * s3keyD); float df = max(0.0, dot(n, l)); vec3 h = normalize(l + vec3(0, 0, 1)); gl_FragColor = vec4(vC * (uAmb + s3keyC * df * 0.33) * uGain + s3keyC * pow(max(0.0, dot(n, h)), 40.0) * 0.35, 1.0);" : "float a = exp(-r2 * 4.0) - 0.018; if (a <= 0.0) discard; gl_FragColor = vec4(vC * uGain, a * vK * uOp);"} }`.replace("uniform mat4 viewMatrix_;", "") });
    const p = new THREE.Points(g, m); p.frustumCulled = false; p.userData.s3points = kind; p.castShadow = false; this.scene.add(p); return p; }
  // ---- pictures. Names are the keys given in Python (images= / video=)
  image(name) { const im = (this.b._img || {})[name]; if (!im) throw new Error(`stage3d: 没有图片「${name}」，在 Python 里用 images={"${name}": 路径} 传进来`); this._tx = this._tx || {}; if (this._tx[name]) return this._tx[name]; const t = this.own(new THREE.Texture(im)); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.needsUpdate = true; t.aspect = im.width / im.height; return (this._tx[name] = t); }
  video() { const v = this.b.video; if (!v) throw new Error("stage3d: 这一拍没有视频，在 Python 里用 video=路径 传进来"); if (!this._vt) { this._vt = this.own(new THREE.Texture(v.now || v.first)); this._vt.colorSpace = THREE.SRGBColorSpace; this._vt.anisotropy = 8; this._vt.generateMipmaps = true; this._vt.minFilter = THREE.LinearMipmapLinearFilter; this._vt.needsUpdate = true; this._vt.aspect = v.w / v.h; } return this._vt; }
  picture(tex, w, h, o = {}) {      // a flat picture w × h, cropped like object-fit: cover, optionally bent (o.bend, radians)
    const t = typeof tex === "string" ? this.image(tex) : tex, g = new THREE.PlaneGeometry(w, h, o.bend ? 48 : 1, 1), A = t.aspect || 1, B = w / h, uv = g.attributes.uv, sx = A > B ? B / A : 1, sy = A > B ? 1 : A / B; for (let i = 0; i < uv.count; i++) uv.setXY(i, 0.5 + (uv.getX(i) - 0.5) * sx, 0.5 + (uv.getY(i) - 0.5) * sy);
    if (o.bend) { const P = g.attributes.position, R = w / o.bend; for (let i = 0; i < P.count; i++) { const a = P.getX(i) / R; P.setXYZ(i, Math.sin(a) * R, P.getY(i), (1 - Math.cos(a)) * R); } g.computeVertexNormals(); } const m = new THREE.Mesh(g, this.mat.screen(t, o)); m.castShadow = o.shadow ?? true; (o.parent || this.scene).add(m); return m; }
  // ---- camera
  frame(obj, o = {}) {      // put an object (or a Box3) on the picture: fill = share of the width (of the height when that is the limit), y = where its centre sits in px of a 1920 / 1080 high frame
    const B = obj.isBox3 ? obj.clone() : obj.bbox && !o.live ? obj.bbox.clone().applyMatrix4((obj.updateWorldMatrix(true, false), obj.matrixWorld)) : this.box(obj), P = this.portrait, fill = o.fill ?? (P ? 0.88 : 0.72), fillH = o.fillH ?? (P ? 0.56 : 0.66), cy = o.y ?? (P ? 800 : 510), cx = o.x ?? 0.5, fov = o.fov ?? 28, az = o.az ?? this._cam.az, el = o.el ?? (P ? 5 : 5), c = B.getCenter(new THREE.Vector3()), f = 1 / Math.tan((fov / 2) * DEG), dir = dirOf(az, el), right = new THREE.Vector3(0, 1, 0).cross(dir).normalize(), up = new THREE.Vector3().crossVectors(dir, right), q = new THREE.Vector3();
    const size = (D) => { let x0 = 9e9, x1 = -9e9, y0 = 9e9, y1 = -9e9; for (let k = 0; k < 8; k++) { q.set(k & 1 ? B.max.x : B.min.x, k & 2 ? B.max.y : B.min.y, k & 4 ? B.max.z : B.min.z).sub(c); const z = D - q.dot(dir), x = (q.dot(right) * f) / z / (this.W / this.H), y = (q.dot(up) * f) / z; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); } return [(x1 - x0) / 2, (y1 - y0) / 2, (x0 + x1) / 2, (y0 + y1) / 2]; };
    let a = 0.2, b = 400; for (let k = 0; k < 60; k++) { const m = (a + b) / 2, s = size(m); if (m < B.getSize(q).length() * 0.55 || s[0] > fill || s[1] > fillH) a = m; else b = m; }
    const s = size(b); Object.assign(this._cam, { target: c, dist: b, az, el, fov }); this.shift = [(cx * 2 - 1) - s[2], (1 - (2 * cy) / (P ? 1920 : 1080)) - s[3]]; if (o.blur !== undefined) this.lens.blur = o.blur; this._camSet = true; this._framed = B; return this; }
  _camera(t) {
    const p = { ...this._cam, target: this._cam.target.clone(), sx: 0, sy: 0 }; if (this._tracks.length) for (const f of this._tracks) f(p, t); else { const e = c01(t / this.d); p.az += lerp(-3.5, 3.5, e); p.dist *= lerp(1.015, 0.965, EASE.sineOut(e)); }
    const c = this.camera; c.position.copy(p.pos || dirOf(p.az, p.el).multiplyScalar(p.dist).add(p.target)); c.up.set(0, 1, 0); c.lookAt(p.target); if (p.roll) c.rotateZ(p.roll * DEG); c.fov = 2 * Math.atan(Math.tan((p.fov / 2) * DEG) / p.zoom) / DEG; c.aspect = this.W / this.H; c.updateMatrixWorld(); c.near = Math.max(0.05, p.near ?? 0.1); c.updateProjectionMatrix();
    c.projectionMatrix.elements[8] = -(this.shift[0] + (p.sx * 2) / this.W); c.projectionMatrix.elements[9] = -(this.shift[1] + (p.sy * 2) / this.H); c.projectionMatrixInverse.copy(c.projectionMatrix).invert(); this._now = p; }
  project(q) { const v = this.v(q).applyMatrix4(this.camera.matrixWorldInverse), z = -v.z; v.applyMatrix4(this.camera.projectionMatrix); return { x: ((v.x + 1) / 2) * this.W, y: ((1 - v.y) / 2) * this.H, z, visible: z > 0 }; }
  focus(q) { this.lens.focus = q; return this; }
  // ---- extras
  bake({ dt = 1 / 120, duration, init, step, sample }) {      // physics: run once from the start, store every state, read any time
    const T = duration ?? this.d, n = Math.ceil(T / dt) + 1, id = this.b.cid + ":" + (this._bk = (this._bk || 0) + 1); BOOT._bake = BOOT._bake || {}; let R = BOOT._bake[id];
    if (!R) { const st = init(), a0 = sample ? sample(st) : st; const w = a0.length, A = new Float32Array(w * n); A.set(a0, 0); for (let k = 1; k < n; k++) { step(st, dt, (k - 1) * dt); A.set(sample ? sample(st) : st, k * w); } R = BOOT._bake[id] = { A, w, n, dt }; }
    const out = new Float32Array(R.w); const at = (t) => { const x = clamp(t / R.dt, 0, R.n - 1), i = Math.min(R.n - 2, Math.floor(x)), f = R.n < 2 ? 0 : x - i, a = Math.max(0, i) * R.w, b = R.n < 2 ? a : a + R.w; for (let k = 0; k < R.w; k++) out[k] = R.A[a + k] + (R.A[b + k] - R.A[a + k]) * f; return out; }; at.width = R.w; at.frames = R.n; at.raw = R.A; at.dt = R.dt; return at; }
  volumetric(o = {}) { this.air = { density: 0.09, g: 0.45, height: 4, base: 0, noise: 0.4, power: 1, ...o }; return this; }
  bloom(k, at) { this.look.bloom = k; this._bloomAuto = false; if (at !== undefined) this.look.bloomAt = at; return this; }
  grade(o) { Object.assign(this.look, o); if (o.gain) this.look.gain = cssColor(o.gain); return this; }
  boost(t0, t1, k = 2) { this._boost.push([t0, t1, k]); return this; }
  fast(t0, t1) { if (t0 === false) this._fastAuto = false; else this._fast.push([t0, t1 ?? this.d]); return this; }      // something moves fast here in a way the engine cannot see (inside a shader, a march body, a texture); fast(false) switches the measuring off
  reflections(obj, o = {}) {      // real reflections of the surroundings in one object (letters mirroring each other): a small cube picture taken from its middle every frame
    const list = Array.isArray(obj) ? obj : [obj], rt = this.own(new THREE.WebGLCubeRenderTarget(o.size || 256, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter })), cc = new THREE.CubeCamera(0.02, 60, rt), P = { value: new THREE.Vector3() }, R = { value: o.radius || 3 };
    for (const ob of list) ob.traverse((m) => { if (m.isMesh && m.material.userData.s3) { const h = m.material.userData.s3; h.uniforms = { ...(h.uniforms || {}), s3probe: { value: rt.texture }, s3probeP: P, s3probeR: R }; h.defines = { ...(h.defines || {}), S3_PROBE: "" }; m.material.defines.S3_PROBE = ""; m.material.needsUpdate = true; } }); this._probes.push({ list, cc, P, every: o.every || 1 }); return this; }
  caustics(group, o = {}) {      // the lamp shines through ray-traced glass and paints light on the ground
    this._caus = { group, tint: cssColor(o.color || "#ffffff"), power: o.power ?? 1, gain: () => 1, size: o.size, n: o.n || 200, ...o }; return this; }
  label(text, o = {}) {      // sharp page text pinned to a 3D point. o: at (vec3 / object / () => vec3), dx, dy (px), size (px), color, weight, anchor "left|center|right", opacity(t)
    const el = document.createElement("div"); el.className = "s3-label"; el.textContent = text; Object.assign(el.style, { position: "absolute", left: "0", top: "0", whiteSpace: "nowrap", fontFamily: o.font || "var(--f-body)", fontWeight: o.weight || 700, fontSize: (o.size || (this.portrait ? 46 : 36)) + "px", lineHeight: "1.15", color: o.color || "var(--fg)", ...(o.style || {}) }); this.b.box.appendChild(el); const L = { el, o }; this._labels.push(L); return L; }
  sound() { /* sound is placed in Python: X.sfx(t, role, vol, at="hit") */ }

  // ---- after the scene script ran: ground, shadows and camera get sensible defaults
  ready(run) {
    this.run = run; if (!this._rig) this.rig(this.cfg.rig || "auto"); if (!this._groundDone) this.ground(this.transparent ? "shadow_only" : undefined);
    this.scene.traverse((o) => { if (o.isMesh && !o.userData.s3bg && o !== this._sky) { if (o.userData.s3cast === undefined) o.userData.s3cast = o.castShadow !== false; (Array.isArray(o.material) ? o.material : [o.material]).forEach(adopt); const s = o.material.userData && o.material.userData.s3, flat = o.material.isShaderMaterial || o.material.isMeshBasicMaterial; o.castShadow = o.userData.noShadow ? false : !(o.material.transparent); o.receiveShadow = !flat; if (s && s.depth) o.customDepthMaterial = s.depth; } });
    const B = new THREE.Box3(), q = new THREE.Box3(); for (const k of [0.02, 0.25, 0.5, 0.75, 1]) { this.step(k * this.d); if (this._march) this._marchCheck(k * this.d); this.scene.traverseVisible((o) => { if (o.isMesh && o.castShadow && o.geometry) { if (o.isInstancedMesh) { o.boundingBox = null; o.computeBoundingBox(); q.copy(o.boundingBox).applyMatrix4(o.matrixWorld); } else { if (!o.geometry.boundingBox) o.geometry.computeBoundingBox(); q.copy(o.geometry.boundingBox).applyMatrix4(o.matrixWorld); } if (q.getSize(new THREE.Vector3()).length() < 40) B.union(q); } }); }
    if (this._shadowBox) B.copy(this._shadowBox); if (B.isEmpty()) B.set(new THREE.Vector3(-1, 0, -1), new THREE.Vector3(1, 1, 1)); if (!this._camSet) this.frame(B, { fill: this.portrait ? 0.86 : 0.7 });
    const s = B.getBoundingSphere(new THREE.Sphere()); this._sh = { c: s.center, r: clamp(s.radius * 1.12, 0.6, 14) }; if (this._gu && this.cfg.poolAt !== false) { this._gu.gC.value.x = s.center.x; this._gu.gC.value.y = s.center.z; this._gu.gC.value.z = Math.max(this._gu.gC.value.z, s.radius * 1.5); this._gu.gFar.value = Math.max(this._gu.gFar.value, s.radius * 6); }
    for (const [L, sp] of [[this.key, 1], [this.dome, 1]]) { const c = L.shadow.camera, r = this._sh.r; c.left = c.bottom = -r; c.right = c.top = r; c.near = 0.1; c.far = r * 6; c.updateProjectionMatrix(); L.target.position.copy(this._sh.c); L.target.updateMatrixWorld(); } this._shadowNote = this._sh.r; return this;
  }
  step(t) { this.time = t; this.u = this.d > 0 ? t / this.d : 0; if (this.run && this.run.update) this.run.update(this.u, t); this.scene.updateMatrixWorld(); this._camera(t); }
  dispose() {
    this.scene.traverse((o) => { if (o.geometry) o.geometry.dispose(); if (o.isInstancedMesh) o.dispose(); for (const m of [].concat(o.material || [])) m.dispose(); if (o.customDepthMaterial) o.customDepthMaterial.dispose(); if (o.isLight && o.shadow && o.shadow.map) { o.shadow.map.dispose(); o.shadow.map = null; } }); for (const x of this._own) x.dispose(); for (const L of this._labels) L.el.remove();
    if (this.b.box) for (const el of [...this.b.box.children]) if (!this._page.includes(el)) el.remove();      // shades, lines and words the scene put on the page: built again they would lie there twice
    if (this._causRT) this._causRT.dispose(); if (this.run && this.run.dispose) this.run.dispose(); }
}
Object.assign(Stage.prototype, { ease: EASE, noise3, curl, lerp, clamp, smooth, DEG });

// ================================================================ 8 · one frame = N sub-samples, averaged
const CAM = new THREE.PerspectiveCamera(), RCAM = new THREE.PerspectiveCamera(), MIRROR = new THREE.Matrix4(), FLIPX = new THREE.Matrix4().makeScale(-1, 1, 1);
for (const c of [CAM, RCAM]) { c.matrixAutoUpdate = false; c.matrixWorldAutoUpdate = false; }
const V1 = new THREE.Vector3(), V2 = new THREE.Vector3(), V3 = new THREE.Vector3();

function extraTargets(T, what) {      // made only when a film needs them
  const mk = (w, h, mip, depth = true) => { const t = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, minFilter: mip ? THREE.LinearMipmapLinearFilter : THREE.NearestFilter, magFilter: mip ? THREE.LinearFilter : THREE.NearestFilter, generateMipmaps: mip, depthBuffer: true }); if (depth) { t.depthTexture = new THREE.DepthTexture(w, h); t.depthTexture.type = THREE.UnsignedIntType; t.depthTexture.minFilter = t.depthTexture.magFilter = THREE.NearestFilter; } T.all.push(t); return t; };
  const w = T.scene.width, h = T.scene.height, hw = Math.ceil(w / 2), hh = Math.ceil(h / 2);
  if (what === "glass" && !T.back) { T.back = mk(w, h, true); T.gb = mk(w, h, false, false); }
  if (what === "refl" && !T.refl) T.refl = mk(hw, hh, true);
  if (what === "smear" && !T.vel) { T.vel = mk(w, h, false, false); T.smear = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false }); T.all.push(T.smear); }
  if (what === "rglass" && !T.rback) { T.rback = mk(hw, hh, true); T.rgb = mk(hw, hh, false, false); }
}

function drawView(S, cam, out, back, gb, list, bg, alpha) {      // list = glass meshes
  renderer.setClearColor(bg, alpha);
  if (list.length) {
    for (const m of list) { m.userData.s3m = m.material; m.material = GHOST; }
    renderer.setRenderTarget(back); renderer.clear(); renderer.render(S.scene, cam); for (const m of list) m.material = m.userData.s3m;
    if (list.some((m) => !m.material.userData.s3.sdf)) { for (const m of list) if (!m.material.userData.s3.sdf) m.layers.enable(1); cam.layers.set(1); S.scene.overrideMaterial = GBACK; renderer.setClearColor(0, 0); renderer.setRenderTarget(gb); renderer.clear(); renderer.render(S.scene, cam); S.scene.overrideMaterial = null; cam.layers.set(0); renderer.setClearColor(bg, alpha); }
    SHARED.s3back.value = back.texture; SHARED.s3backD.value = back.depthTexture; SHARED.s3gb.value = gb.texture; SHARED.s3VP.value.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
  }
  renderer.setRenderTarget(out); renderer.clear(); renderer.render(S.scene, cam);
}

const CAUS_MAT = (g, bend) => new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneFactor, defines: { S3_BOUNCE: 6 },
  uniforms: { ...(bend ? { ...SHARED, ...g } : {}), gSdf: g.gSdf, gSdfM: g.gSdfM, gDim: g.gDim, gBox: g.gBox, gIor: g.gIor, gDisp: g.gDisp, gAbs: g.gAbs, s3i: U.s3i, cL: { value: new THREE.Vector3() }, cA: { value: new THREE.Vector3() }, cB: { value: new THREE.Vector3() }, cC: { value: new THREE.Vector3() }, cR: { value: 1 }, cE: { value: 1 }, cY: { value: 0 }, cM: { value: new THREE.Vector4() }, cN: { value: 200 } },
  vertexShader: `uniform vec3 cL, cA, cB, cC, gAbs; uniform float cR, cE, cY, cN, gIor, gDisp, s3i; uniform vec4 cM; varying vec3 vC; ${SDF_GLSL.glyph} ${TRACE_GLSL} ${bend ? "uniform float s3time;" + GLSL_NOISE + bend.glsl : ""}
    void main(){ gl_Position = vec4(3.0, 3.0, 3.0, 1.0); gl_PointSize = 2.0; vC = vec3(0.0); vec2 j = fract(vec2(s3i * 0.7548777, s3i * 0.5698403) + 0.5) - 0.5; vec2 g = position.xy + j * 2.0 / cN;
      mat3 Rm = mat3(modelMatrix); ${bend ? "mat3 Fb; vec3 cB0 = bend(cC, Fb), cW = (modelMatrix * vec4(cB0, 1.0)).xyz; Rm = Rm * Fb;" : "vec3 cW = (modelMatrix * vec4(cC, 1.0)).xyz;"} s3F = Rm; s3Fi = inverse(Rm); float sc = sqrt(max(dot(Rm[0], Rm[0]), max(dot(Rm[1], Rm[1]), dot(Rm[2], Rm[2])))), rs = cR * sc; vec3 lo = s3Fi * ((cA * g.x + cB * g.y) * rs + cL * rs * 1.6), p = cC + lo, d = s3In(-cL); float t = 0.0, far = length(s3Fi * cL) * rs * 1.6 + 2.4 * cR; bool hit = false;
      for (int k = 0; k < 56; k++) { float s = s3D(p + d * t); if (s < 0.0008) { hit = true; break; } t += max(s, 0.001); if (t > far) break; } if (!hit) return; p += d * t; vec3 n = s3DN(p); if (dot(n, d) > -0.01) return;
      int ch = gl_VertexID % 3; float len, thr, sw; vec3 side; s3Ray(p, d, n, gIor + gDisp * 1.6 * (float(ch) - 1.0), len, thr, side, sw); vec3 P = cW + Rm * (p - cC), D = normalize(Rm * d); if (D.y > -0.08 || P.y < cY) return; vec3 q = P + D * ((P.y - cY) / -D.y);
      vec2 uv = (q.xz - cM.xy) * cM.zw * 2.0; if (max(abs(uv.x), abs(uv.y)) > 1.0) return; gl_Position = vec4(uv, 0.0, 1.0); vC = (ch == 0 ? vec3(3, 0, 0) : ch == 1 ? vec3(0, 3, 0) : vec3(0, 0, 3)) * exp(-gAbs * len) * thr * cE * sc * sc; }`,
  fragmentShader: "varying vec3 vC; void main(){ gl_FragColor = vec4(min(vC, vec3(60.0)), 1.0); }" });
function castCaustics(S, dir) {
  const C = S._caus, G = S._gu; if (!C || !G) return; const res = 512;
  if (!S._causRT) { S._causRT = new THREE.WebGLRenderTarget(res, res, { type: THREE.HalfFloatType, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: true, depthBuffer: false }); C.scene = new THREE.Scene(); C.pts = []; C.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    const n = C.n, P = new Float32Array(n * n * 3); for (let k = 0; k < n * n; k++) { P[k * 3] = (((k % n) + 0.5) / n) * 2 - 1; P[k * 3 + 1] = ((((k / n) | 0) + 0.5) / n) * 2 - 1; } C.geo = S.own(new THREE.BufferGeometry()); C.geo.setAttribute("position", new THREE.BufferAttribute(P, 3)); }
  const list = []; C.group.traverse((m) => { if (m.isMesh && m.visible && m.material.userData.s3 && m.material.userData.s3.sdf && m.userData.sdf) list.push(m); });
  while (C.pts.length < list.length) { const m = list[C.pts.length], p = new THREE.Points(C.geo, S.own(CAUS_MAT(m.material.userData.s3.uniforms, m.material.userData.s3.bend))); p.frustumCulled = false; p.matrixAutoUpdate = false; p.matrixWorldAutoUpdate = false; C.scene.add(p); C.pts.push(p); }
  const size = C.size || Math.max(4, S._sh.r * 3.2), ox = C.x ?? S._sh.c.x - dir.x * S._sh.r * 0.5, oz = C.z ?? S._sh.c.z - dir.z * S._sh.r * 0.5; V1.set(0, 1, 0).cross(dir).normalize(); V2.crossVectors(dir, V1);
  list.forEach((m, k) => { const p = C.pts[k], u = p.material.uniforms, d = m.userData, r = Math.hypot(d.w, d.h, d.sdf.depth) / 2 * 1.02; p.matrixWorld.copy(m.matrixWorld); u.cL.value.copy(dir); u.cA.value.copy(V1); u.cB.value.copy(V2); u.cC.value.copy(d.center); u.cR.value = r; u.cY.value = S._gy || 0; u.cN.value = C.n; u.cM.value.set(ox, oz, 1 / size, 1 / size); const tx = size / res; u.cE.value = ((2 * r) ** 2 / (C.n * C.n)) / (4 * tx * tx); p.visible = m.visible; });
  renderer.setClearColor(0, 0); renderer.setRenderTarget(S._causRT); renderer.clear(); renderer.render(C.scene, C.cam); G.tCaus.value = S._causRT.texture; G.gCausOn.value = 1; G.gCausM.value.set(ox, oz, 1 / size, -1 / size); G.gCausM.value.w = 1 / size;
  const base = lumOf(S.pageS) > 0.12 && S.pageT ? S.pageS.clone().multiplyScalar(G.gShade.value.x) : new THREE.Color(0.55, 0.55, 0.55); G.gCausC.value.copy(base).multiply(C.tint).multiplyScalar(C.power * C.gain(S.time));
}

// ---- fast motion. N sub-samples of a body that crosses the picture are N separate copies (a comb). Two cures, both decided before a frame
// is drawn, from the bodies at both ends of the shutter time:
//   1 · every sub-sample is smeared along the way of each body by exactly one step (way / N), so the copies join without a gap (two steps from 12 sub-samples on: hides uneven speed too). The way comes
//       from the matrices (move, turn, scale, camera), per vertex. Price: one flat pass over the moving bodies and one gather pass.
//   2 · what cannot be smeared (march bodies, own point shaders, shapes bent in a shader or by script, windows named with S.fast) gets more sub-samples: up to
//       8 / 24 / 48 for preview / still / final. What the cap leaves over is taken from the shutter (180° → at least 120°), and the times
//       shift by a frame-dependent part of one step, so a rest never stands still from frame to frame.
// Everything follows from the time alone: any seek order gives the same picture. Slow pictures (steps under 1.5 px) are not touched.
const MA = new THREE.Matrix4(), MB = new THREE.Matrix4(), MV = [new THREE.Vector3(), new THREE.Vector3()];
function moveKind(o) { if (o.isPoints) return o.userData.s3points ? "dots" : "hard"; const m = [].concat(o.material)[0], h = m && m.userData && m.userData.s3; if (!m || (o.isInstancedMesh && o.count > 20000)) return "hard"; if (h) return h.march || /transformed/.test(h.vert || "") ? "hard" : "body"; return m.isShaderMaterial ? "hard" : "body"; }
function motionSpots(S) {      // [x, y, depth, radius] in px for up to 400 copies of every body (three points each, so turning counts too)
  const C = S.camera, e = C.projectionMatrix.elements, W = S.W / 2, H = S.H / 2, foc = e[5] * H, out = [], V = MV[0], view = C.matrixWorldInverse;
  const put = (v, rad) => { v.applyMatrix4(view); const z = -v.z; if (z < C.near) { out.push(NaN, 0, 0, 0); return; } const q = 1 / z; out.push((v.x * e[0] - e[8] * z) * q * W, (v.y * e[5] - e[9] * z) * q * H, z, rad * foc * q); };
  const size = (m) => Math.sqrt(Math.max(m.elements[0] ** 2 + m.elements[1] ** 2 + m.elements[2] ** 2, m.elements[4] ** 2 + m.elements[5] ** 2 + m.elements[6] ** 2));
  const body = (m, geo) => { const s = geo.boundingSphere, r = s.radius, k = size(m) * r; put(V.copy(s.center).applyMatrix4(m), k); V.copy(s.center); V.x += r; put(V.applyMatrix4(m), k); V.copy(s.center); V.y += r; put(V.applyMatrix4(m), k); };
  const list = []; S.scene.traverseVisible((o) => {
    if (o === S._ground || !(o.isMesh || o.isPoints)) return; const P = o.geometry.attributes.position; if (!P) return; if (!o.geometry.boundingSphere) o.geometry.computeBoundingSphere(); const q = { o, from: out.length, kind: moveKind(o), ver: P.version, M: o.matrixWorld.clone() };
    if (o.isPoints) { const st = Math.max(1, Math.ceil(P.count / 400)), Z = o.geometry.attributes.aZ, u = o.material.uniforms && o.material.uniforms.uS ? o.material.uniforms.uS.value / 2 : 0.01; for (let i = 0; i < P.count; i += st) put(V.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld), u * (Z ? Z.getX(i) : 1)); if (q.kind === "dots") q.A = P.array.slice(); }
    else if (o.isInstancedMesh) { const st = Math.max(1, Math.ceil(o.count / 400)); for (let i = 0; i < o.count; i += st) { o.getMatrixAt(i, MA); body(MB.multiplyMatrices(o.matrixWorld, MA), o.geometry); } if (q.kind === "body") q.I = o.instanceMatrix.array.slice(0, o.count * 16); }
    else { body(o.matrixWorld, o.geometry); if (P.usage !== THREE.StaticDrawUsage || P.version > 0) { const st = Math.max(1, Math.ceil(P.count / 60)); for (let i = 0; i < P.count; i += st) put(V.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld), o.geometry.boundingSphere.radius * size(o.matrixWorld)); } }
    q.to = out.length; list.push(q); });
  return { out, list, V: view.clone(), P: C.projectionMatrix.clone() };
}
function motionOf(S, t, dt) {      // → sub-samples that hide the steps, the longest way in px over the shutter time, and the bodies to smear
  const t1 = clamp(t + dt / 2, 0, S.d), t0 = clamp(t - dt / 2, 0, S.d); if (t1 - t0 < 1e-6) return null; S.step(t1); const b = motionSpots(S); S.step(t0); const a = motionSpots(S), px = Math.max(S.W, S.H) / 1920, W = S.W / 2, H = S.H / 2, Ap = S.lens.blur * px, F = S.lens.focus;
  const f = typeof F === "number" ? F : Math.max(0.2, -V1.copy(F ? (F.isObject3D ? S.box(F).getCenter(V2) : S.v(F)) : S._now.target).applyMatrix4(S.camera.matrixWorldInverse).z), full = dt / (t1 - t0), end = new Map(b.list.map((q) => [q.o, q])), bodies = []; let need = 0, way = 0;
  for (const q of a.list) {
    const e = end.get(q.o); if (!e || e.to - e.from !== q.to - q.from) continue; const kind = q.kind === "body" && !q.o.isInstancedMesh && e.ver !== q.ver ? "hard" : q.kind, N = []; let far = 0, spin = 0;
    for (let i = q.from, j = e.from; i < q.to; i += 4, j += 4) { const ax = a.out[i], ay = a.out[i + 1], bx = b.out[j], by = b.out[j + 1], rad = Math.max(a.out[i + 3], b.out[j + 3]); if (!(ax === ax && bx === bx) || rad < 0.6 * px) { N.push(0); continue; }
      if ((Math.abs(ax) - rad > W * 1.2 && Math.abs(bx) - rad > W * 1.2) || (Math.abs(ay) - rad > H * 1.2 && Math.abs(by) - rad > H * 1.2)) { N.push(0); continue; }
      const D = Math.min(Math.hypot(ax - bx, ay - by) * full, 2 * Math.max(W, H)); if (D < 2 * px) { N.push(0); continue; } far = Math.max(far, D); if (kind === "body" && (i - q.from) % 12) { const k = i - ((i - q.from) % 12), l = j - ((j - e.from) % 12); spin = Math.max(spin, Math.hypot(ax - bx - a.out[k] + b.out[l], ay - by - a.out[k + 1] + b.out[l + 1]) || 0); } const coc = Ap * Math.abs(1 - f / Math.max(0.05, a.out[i + 2])), step = kind !== "hard" ? 24 * px : clamp(rad * 0.5, 3 * px, 6 * px); N.push(D / Math.max(step, coc * 0.8)); }
    way = Math.max(way, far); if (N.length > 150) { N.sort((x, y) => y - x); need = Math.max(need, N[Math.floor(N.length * 0.02)]); } else for (const v of N) need = Math.max(need, v);      // one copy in fifty may jump (a particle that starts again) without a price
    if (kind !== "hard" && far > 0) bodies.push({ o: q.o, a: q, b: e, far, one: q.o.isInstancedMesh && spin < 4 * px }); }
  // the set itself when the camera moves: five points at the depth of the subject
  const e = a.P.elements, g = b.P.elements, inv = MA.copy(a.V).invert(), z = S._now.dist * 0.85; for (const [x, y] of [[-0.6, -0.6], [0.6, -0.6], [-0.6, 0.6], [0.6, 0.6], [0, 0]]) { const v = MV[1].set(((x + e[8]) * z) / e[0], ((y + e[9]) * z) / e[5], -z).applyMatrix4(inv).applyMatrix4(b.V), q = -v.z; if (q < 0.05) continue; const D = Math.min(2 * W, full * Math.hypot(((v.x * g[0]) / q - g[8] - x) * W, ((v.y * g[5]) / q - g[9] - y) * H)); if (D > 4 * px) { way = Math.max(way, D); need = Math.max(need, D / (12 * px)); } }
  return { need, way, bodies, full, VA: new THREE.Matrix4().multiplyMatrices(a.P, a.V), VB: new THREE.Matrix4().multiplyMatrices(b.P, b.V) };
}
function sampling(S, t, n) {      // → what this frame needs: { n, dt, off, way, move }
  const base = S.shutter / S.fps, r = { n, dt: base, off: 0.5, way: 0, move: null }; if (n < 2 || base <= 0) return r; const cap = Math.max(n, Math.min(48, n < 8 ? n * 2 : n * 3)), told = S._fast.some(([a, e]) => t >= a && t <= e), m = S._fastAuto ? motionOf(S, t, base) : null, need = m ? m.need : 0; if (m) r.way = m.way;
  if (told || need > n) { r.n = told ? cap : clamp(Math.ceil(need), n, cap); if (need > cap) r.dt = base * Math.max(2 / 3, cap / need); r.off = (0.5 + Math.round(t * S.fps) * 0.6180339887) % 1; }
  if (m) { const lim = 1.5 * (Math.max(S.W, S.H) / 1920) * r.n, L = m.bodies.filter((q) => (q.far * r.dt) / base > lim); if (L.length) { r.move = m; m.bodies = L; m.k = ((m.full * r.dt) / base / r.n) * (r.n >= 12 ? 2 : 1); prepareSmear(S, m); } } return r;
}
const VEL = () => new THREE.ShaderMaterial({ side: THREE.DoubleSide, blending: THREE.NoBlending, uniforms: { uVA: { value: new THREE.Matrix4() }, uVB: { value: new THREE.Matrix4() }, uH: { value: new THREE.Vector2() }, uK: { value: 0 }, uC: { value: new THREE.Vector3() }, uSide: { value: 2 }, uR: { value: 1 }, uFoc: { value: 1 }, uNF: { value: new THREE.Vector2() }, tD: { value: null }, uM: { value: null }, uD: { value: [new THREE.Vector4(), new THREE.Vector4(), new THREE.Vector4()] } },
  vertexShader: `uniform mat4 uVA, uVB; uniform vec2 uH; uniform float uK, uR, uFoc, uSide; uniform vec3 uC; varying vec4 vV;
  #ifdef USE_INSTANCING
    uniform highp sampler2D uM;
  #else
    uniform vec4 uD[3];
  #endif
  void main(){ vec4 p = vec4(position, 1.0); mat4 M = modelMatrix; vec4 a, b, c;
    #ifdef USE_INSTANCING
      M = M * instanceMatrix; int k = gl_InstanceID * 3, w = textureSize(uM, 0).x; a = texelFetch(uM, ivec2(k % w, k / w), 0); b = texelFetch(uM, ivec2((k + 1) % w, (k + 1) / w), 0); c = texelFetch(uM, ivec2((k + 2) % w, (k + 2) / w), 0);
    #else
      a = uD[0]; b = uD[1]; c = uD[2];
    #endif
    vec3 w0 = (M * p).xyz, d = vec3(dot(a, p), dot(b, p), dot(c, p)) * 0.5; vec4 A = uVA * vec4(w0 - d, 1.0), B = uVB * vec4(w0 + d, 1.0), P = projectionMatrix * viewMatrix * vec4(w0, 1.0), Q = projectionMatrix * viewMatrix * (M * vec4(uC, 1.0));
    vec2 v = A.w > 0.05 && B.w > 0.05 ? (B.xy / B.w - A.xy / A.w) * uH * uK : vec2(0.0); float l = length(v); if (l > 160.0) v = vec2(0.0); else if (l > 64.0) v *= 64.0 / l;      // a jump is not a movement
    float s = uSide < 1.0 ? uSide : dot((P.xy / P.w - Q.xy / Q.w) * uH, v) > 0.0 ? 0.5 : -0.5, rad = uR * sqrt(max(dot(M[0].xyz, M[0].xyz), max(dot(M[1].xyz, M[1].xyz), dot(M[2].xyz, M[2].xyz)))), sw = length(v) * 0.5 * P.w / uFoc;
    vV = vec4(v, P.w, min(rad, sqrt(2.0 * rad * sw)) + 0.02 * rad); gl_Position = P; gl_Position.xy += s * v / uH * P.w; }`,      // the drawn shape must cover all that the smear can reach: several draws, shifted along the way; or (uSide 2, copies that do not turn) one draw, the leading half forward and the trailing half back
  fragmentShader: `uniform highp sampler2D tD; uniform vec2 uH, uNF; varying vec4 vV; void main(){ float d = texture2D(tD, gl_FragCoord.xy / (uH * 2.0)).x, z = uNF.x * uNF.y / (uNF.y - d * (uNF.y - uNF.x)); if (vV.z > z + vV.w) discard; gl_FragColor = vec4(vV.xy, vV.z, 1.0); }` });
const VELP = () => new THREE.ShaderMaterial({ blending: THREE.NoBlending, uniforms: { uVA: { value: new THREE.Matrix4() }, uVB: { value: new THREE.Matrix4() }, uH: { value: new THREE.Vector2() }, uK: { value: 0 }, uS: { value: 1 }, uFoc: { value: 1 }, uNF: { value: new THREE.Vector2() }, tD: { value: null } },      // the same for dots: a capsule along the way
  vertexShader: `attribute float aZ; attribute vec3 aMove; uniform mat4 uVA, uVB; uniform vec2 uH; uniform float uK, uS, uFoc; varying vec4 vV; varying vec2 vR; void main(){ vec3 w0 = (modelMatrix * vec4(position, 1.0)).xyz, d = aMove * 0.5; vec4 A = uVA * vec4(w0 - d, 1.0), B = uVB * vec4(w0 + d, 1.0), P = projectionMatrix * viewMatrix * vec4(w0, 1.0);
    vec2 v = A.w > 0.05 && B.w > 0.05 ? (B.xy / B.w - A.xy / A.w) * uH * uK : vec2(0.0); float l = length(v); if (l > 160.0) v = vec2(0.0); else if (l > 64.0) v *= 64.0 / l; float r = clamp(uS * aZ * uFoc / max(0.05, P.w), 1.5, 512.0) * 0.5; vR = vec2(r, r + length(v) * 0.5 + 1.0); vV = vec4(v, P.w, uS * aZ * 0.5); gl_Position = P; gl_PointSize = 2.0 * vR.y; }`,
  fragmentShader: `uniform highp sampler2D tD; uniform vec2 uH, uNF; varying vec4 vV; varying vec2 vR; void main(){ vec2 q = (gl_PointCoord * 2.0 - 1.0) * vR.y; q.y = -q.y; float l2 = max(dot(vV.xy, vV.xy), 1e-6); q -= vV.xy * clamp(dot(q, vV.xy) / l2, -0.5, 0.5); if (dot(q, q) > (vR.x + 0.7) * (vR.x + 0.7)) discard; float d = texture2D(tD, gl_FragCoord.xy / (uH * 2.0)).x, z = uNF.x * uNF.y / (uNF.y - d * (uNF.y - uNF.x)); if (vV.z > z + vV.w) discard; gl_FragColor = vec4(vV.xy, vV.z, 1.0); }` });
const SMEAR = pass(`uniform sampler2D tC, tV; uniform highp sampler2D tD; uniform vec2 uRes, uNF; uniform float s3i; varying vec2 vUv; ${GLSL_NOISE}
  float zAt(vec2 uv){ float d = texture2D(tD, uv).x; return uNF.x * uNF.y / (uNF.y - d * (uNF.y - uNF.x)); } vec4 soft(vec4 c){ if (!s3fine(c)) return vec4(0.0, 0.0, 0.0, -1.0); float m = max(c.r, max(c.g, c.b)); return m > 18.0 ? vec4(c.rgb * (18.0 / m), c.a) : c; }
  void main(){ vec4 V = texture2D(tV, vUv), c = texture2D(tC, vUv); if (V.w > 0.5 && dot(V.xy, V.xy) > 0.8) { vec4 s = vec4(0.0); float w = 0.0, j = fract(s3ign(gl_FragCoord.xy) + s3i * 0.618034);
      for (int k = 0; k < 12; k++) { vec2 uv = vUv + V.xy * ((float(k) + j) / 12.0 - 0.5) / uRes; if (texture2D(tV, uv).w < 0.5 && zAt(uv) < V.z * 0.985) continue; vec4 q = soft(texture2D(tC, uv)); if (q.a < 0.0) continue; s += q; w += 1.0; }      // something that stands in front is left out
      if (w > 0.0) c = s / w; } gl_FragColor = c; }`, { tC: { value: null }, tV: { value: null }, tD: { value: null }, uRes: U.s3res, uNF: { value: new THREE.Vector2() }, s3i: U.s3i }, { blending: THREE.NoBlending });
function prepareSmear(S, m) {      // once per frame: a flat twin of every moving body, and the change of its matrix over the shutter time
  const Z = S._vel || (S._vel = { scene: new THREE.Scene(), twin: new Map() }); Z.scene.matrixWorldAutoUpdate = false; for (const w of Z.twin.values()) w.visible = false; const row = (M, r, v) => v.set(M[r], M[4 + r], M[8 + r], M[12 + r]);
  for (const { o, a, b, one, far } of m.bodies) {
    if (o.isPoints) {
      let w = Z.twin.get(o); const P = o.geometry.attributes.position; if (!w) { const g = S.own(new THREE.BufferGeometry()); g.setAttribute("aZ", o.geometry.attributes.aZ); g.setAttribute("aMove", new THREE.BufferAttribute(new Float32Array(P.count * 3), 3)); w = new THREE.Points(g, S.own(VELP())); w.frustumCulled = false; w.matrixAutoUpdate = false; w.matrixWorldAutoUpdate = false; Z.scene.add(w); Z.twin.set(o, w); }
      w.visible = true; w.sides = [2]; w.geometry.setAttribute("position", P); w.geometry.drawRange = o.geometry.drawRange; const D = w.geometry.attributes.aMove, d = D.array, A = a.A, B = b.A, e = a.M.elements, g = b.M.elements, still = a.M.equals(b.M) && e[0] === 1 && e[5] === 1 && e[10] === 1; if (still) for (let i = 0; i < d.length; i++) d[i] = B[i] - A[i]; else for (let i = 0; i < d.length; i += 3) for (let r = 0; r < 3; r++) d[i + r] = g[r] * B[i] + g[4 + r] * B[i + 1] + g[8 + r] * B[i + 2] + g[12 + r] - e[r] * A[i] - e[4 + r] * A[i + 1] - e[8 + r] * A[i + 2] - e[12 + r]; D.needsUpdate = true;
      const u = w.material.uniforms; u.uVA.value.copy(m.VA); u.uVB.value.copy(m.VB); u.uH.value.set(S.W / 2, S.H / 2); u.uK.value = m.k; u.uS.value = o.material.uniforms.uS.value; continue; }
    let w = Z.twin.get(o); if (!w) { const mat = S.own(VEL()); if (o.isInstancedMesh) { w = new THREE.InstancedMesh(o.geometry, mat, 0); w.instanceMatrix = o.instanceMatrix; } else w = new THREE.Mesh(o.geometry, mat); w.frustumCulled = false; w.matrixAutoUpdate = false; w.matrixWorldAutoUpdate = false; Z.scene.add(w); Z.twin.set(o, w); }
    w.visible = true; w.sides = one ? [2] : far * m.k > 10 ? [-0.5, 0.5, 0, -0.25, 0.25] : [-0.5, 0.5, 0]; w.geometry = o.geometry; const u = w.material.uniforms, s = o.geometry.boundingSphere; u.uC.value.copy(s.center); u.uR.value = s.radius; u.uVA.value.copy(m.VA); u.uVB.value.copy(m.VB); u.uH.value.set(S.W / 2, S.H / 2); u.uK.value = m.k;
    if (o.isInstancedMesh) { const n = o.count, tw = 1020; w.count = n; w.instanceMatrix = o.instanceMatrix; let x = u.uM.value; if (!x || x.image.height < Math.ceil((n * 3) / tw)) { if (x) x.dispose(); const h = Math.ceil((n * 3) / tw); x = u.uM.value = S.own(new THREE.DataTexture(new Float32Array(tw * h * 4), tw, h, THREE.RGBAFormat, THREE.FloatType)); } const D = x.image.data;
      for (let i = 0; i < n; i++) { MA.fromArray(a.I, i * 16); MA.premultiply(a.M); MB.fromArray(b.I, i * 16); MB.premultiply(b.M); const A = MA.elements, B = MB.elements; for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) D[(i * 3 + r) * 4 + c] = B[c * 4 + r] - A[c * 4 + r]; } x.needsUpdate = true; }
    else for (let r = 0; r < 3; r++) { row(b.M.elements, r, u.uD.value[r]); const A = a.M.elements; u.uD.value[r].x -= A[r]; u.uD.value[r].y -= A[4 + r]; u.uD.value[r].z -= A[8 + r]; u.uD.value[r].w -= A[12 + r]; } }
}
function smear(S, T, cam) {      // T.scene → T.smear, for the current sub-sample
  extraTargets(T, "smear"); const foc = (cam.projectionMatrix.elements[5] * S.H) / 2; for (const [o, w] of S._vel.twin) if (w.visible) { w.matrixWorld.copy(o.matrixWorld); const u = w.material.uniforms; u.tD.value = T.scene.depthTexture; u.uNF.value.set(cam.near, cam.far); u.uFoc.value = foc; }
  renderer.setRenderTarget(T.vel); renderer.setClearColor(0, 0); renderer.clear(); const L = [...S._vel.twin.values()].filter((w) => w.visible); for (let k = 0; k < 5; k++) { let any = false; for (const w of L) { w.visible = k < w.sides.length; if (w.visible) { any = true; if (w.material.uniforms.uSide) w.material.uniforms.uSide.value = w.sides[k]; } } if (any) renderer.render(S._vel.scene, cam); } for (const w of L) w.visible = true;
  const u = SMEAR.uniforms; u.tC.value = T.scene.texture; u.tV.value = T.vel.texture; u.tD.value = T.scene.depthTexture; u.uNF.value.set(cam.near, cam.far); blit(SMEAR, T.smear); return T.smear.texture;
}

function renderFrame(S, t, n, M0 = null) {
  const T = targetsFor(S.W, S.H), R = RESOLVE.uniforms, air = S.air, rig = S._rig, sh = S._sh; let first = true;
  U.s3res.value.set(S.W, S.H); U.s3cnt.value = n; SHARED.s3inv.value = invLut(); SHARED.s3page.value.copy(S.pageS); SHARED.s3pageOn.value = S.pageT ? 1 : 0; SHARED.s3clear.value = S.transparent ? 1 : 0; SHARED.s3gy.value = (S._gy || 0) + 0.0005; SHARED.s3gocc.value = S._ground ? 1.6 / sh.r : 0;
  const dt = M0 ? M0.dt : S.shutter / S.fps, off = M0 ? M0.off : 0.5, bg = S.pageT && !S.transparent ? S.pageS : new THREE.Color(0, 0, 0), bgA = S.transparent ? 0 : 1;
  for (let i = 0; i < n; i++) {
    const q = subSample(i, n), ts = n === 1 ? t : clamp(t + ((i + off) / n - 0.5) * dt, 0, S.d); S.step(ts); U.s3amb.value = rig.amb * (S.light.gain ?? 1); U.s3envGain.value = S.light.gain ?? 1; U.s3i.value = i; U.s3time.value = ts; U.s3w.value = q.w; const rot = (S.light.rotate || 0) * DEG; SHARED.s3rot.value.set(Math.cos(rot), Math.sin(rot));
    // camera: the lens point moves, the plane of focus stays, the pixel grid shifts by a fraction of a pixel
    const B = S.camera, P = B.projectionMatrix.elements, f = (() => { const F = S.lens.focus; if (typeof F === "number") return F; V1.copy(F ? (F.isObject3D ? S.box(F).getCenter(V2) : S.v(F)) : S._now.target).applyMatrix4(B.matrixWorldInverse); return Math.max(0.2, -V1.z); })(), Ap = S.lens.blur * (Math.max(S.W, S.H) / 1920), ex = ((Ap * 2) / S.W) * (f / P[0]) * q.lx, ey = ((Ap * 2) / S.H) * (f / P[5]) * q.ly;
    CAM.near = B.near; CAM.far = B.far; CAM.matrixWorld.copy(B.matrixWorld); const M = CAM.matrixWorld.elements; for (let k = 0; k < 3; k++) M[12 + k] += M[k] * ex + M[4 + k] * ey; CAM.matrixWorldInverse.copy(CAM.matrixWorld).invert();
    CAM.projectionMatrix.copy(B.projectionMatrix); const E = CAM.projectionMatrix.elements; E[8] += (-P[0] * ex) / f - (q.px * 2) / S.W; E[9] += (-P[5] * ey) / f - (q.py * 2) / S.H; CAM.projectionMatrixInverse.copy(CAM.projectionMatrix).invert();
    U.s3focal.value = (P[5] * S.H) / 2; SHARED.s3nf.value.set(B.near, B.far); SHARED.s3fwd.value.set(-M[8], -M[9], -M[10]);
    // lamps: one point of the key lamp, one patch of the sky
    const kd = dirOf(rig.key.az + (S.light.rotate || 0), rig.key.el), size = Math.tan(rig.key.size * DEG); V1.set(0, 1, 0).cross(kd).normalize(); V2.crossVectors(kd, V1); const kj = kd.clone().addScaledVector(V1, q.kx * size).addScaledVector(V2, q.ky * size).normalize();
    S.key.position.copy(sh.c).addScaledVector(kj, sh.r * 3); S.key.shadow.radius = (n === 1 ? 1 : 1.25 / Math.sqrt(n)) * 3 * size; S.key.shadow.bias = -0.0004; S.key.shadow.normalBias = sh.r * 0.0016;
    const r2 = Math.min(0.9, Math.hypot(q.dx, q.dy) * 0.94), an = Math.atan2(q.dy, q.dx); V3.set(Math.cos(an) * r2, Math.sqrt(1 - r2 * r2), Math.sin(an) * r2); S.dome.position.copy(sh.c).addScaledVector(V3, sh.r * 3); S.dome.shadow.radius = n === 1 ? 3 : 3.6 / Math.sqrt(n); S.dome.shadow.bias = -0.0008; S.dome.shadow.normalBias = sh.r * 0.004;
    S.key.intensity = rig.key.i * (S.light.gain ?? 1); S.dome.intensity = rig.dome.i * (S.light.gain ?? 1); SHARED.s3keyD.value.copy(kj); SHARED.s3keyC.value.copy(S.key.color).multiplyScalar(S.key.intensity); for (const L of [S.key, S.dome]) L.updateMatrixWorld();
    renderer.shadowMap.autoUpdate = false; renderer.shadowMap.needsUpdate = true; SHARED.s3clip.value = 0;
    const glass = []; S.scene.traverseVisible((m) => { if (m.isMesh && m.material.userData && m.material.userData.s3 && m.material.userData.s3.glass) glass.push(m); }); if (glass.length) extraTargets(T, "glass");
    if (S._caus) castCaustics(S, kj);
    // the small cube pictures must not see anything of the frame before (cleared faces, no floor mirror, no old background in glass): a frame depends on its time only
    if (i === 0 && S._probes.length) { renderer.autoClear = true; U.s3probeOn.value = 0; if (S._gu) { S._gu.keep = S._gu.gRef.value.x; S._gu.gRef.value.x = 0; } for (const k of ["s3back", "s3backD", "s3gb"]) SHARED[k].value = null; SHARED.s3VP.value.set(0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1); }
    if (i === 0) for (const pr of S._probes) { const vis = pr.list.map((o) => o.visible); if (!pr.mutual) { const B3 = new THREE.Box3(); pr.list.forEach((o) => B3.union(S.box(o))); B3.getCenter(pr.P.value); pr.cc.position.copy(pr.P.value); } pr.list.forEach((o) => { o.visible = false; }); renderer.setClearColor(0, 0); pr.cc.update(renderer, S.scene); pr.list.forEach((o, k) => { o.visible = vis[k]; }); renderer.shadowMap.needsUpdate = true; }
    if (i === 0 && S._probes.length) { renderer.autoClear = false; U.s3probeOn.value = 1; if (S._gu) S._gu.gRef.value.x = S._gu.keep; }
    if (S._refl && S._ground) {      // the mirrored picture for the floor: camera reflected in the ground plane, image flipped back so faces keep their winding
      extraTargets(T, "refl"); if (glass.length) extraTargets(T, "rglass"); const y = S._gy; MIRROR.set(1, 0, 0, 0, 0, -1, 0, 2 * y, 0, 0, 1, 0, 0, 0, 0, 1); RCAM.near = CAM.near; RCAM.far = CAM.far; RCAM.matrixWorld.multiplyMatrices(MIRROR, CAM.matrixWorld); RCAM.matrixWorldInverse.copy(RCAM.matrixWorld).invert(); RCAM.projectionMatrix.multiplyMatrices(FLIPX, CAM.projectionMatrix); RCAM.projectionMatrixInverse.copy(RCAM.projectionMatrix).invert();
      S._ground.visible = false; SHARED.s3clip.value = 1; SHARED.s3gy.value = y + 0.0005; const fw = SHARED.s3fwd.value; fw.y = -fw.y; U.s3res.value.set(T.refl.width, T.refl.height); drawView(S, RCAM, T.refl, T.rback, T.rgb, glass, bg, S.pageT || S.transparent ? 0 : 1); fw.y = -fw.y; U.s3res.value.set(S.W, S.H); SHARED.s3clip.value = 0; S._ground.visible = true; S._gu.tRefl.value = T.refl.texture; S._gu.tReflD.value = T.refl.depthTexture;
    }
    drawView(S, CAM, T.scene, T.back, T.gb, glass, bg, bgA);
    // → average
    R.tC.value = M0 && M0.move ? smear(S, T, CAM) : T.scene.texture; R.tD.value = T.scene.depthTexture; R.uW.value = 1 / n; R.uNear.value = B.near; R.uFar.value = B.far; R.uFocus.value = f; const gap = Ap > 0.3 ? (n === 1 ? 1 : 1.5 / Math.sqrt(n)) : 0; R.uAp.value = Ap * gap; R.uMax.value = Math.min(40, Ap * gap * 2); R.uTaps.value = gap > 0 && Ap * gap > 0.35 ? (n === 1 ? 40 : 12) : 0;
    R.uVol.value = air ? air.density : 0; if (air) { R.uVolG.value = air.g; R.uVolH.value = air.height; R.uVolBase.value = air.base; R.uVolNoise.value = air.noise; R.uVolMax.value = air.far || S._now.dist + sh.r * 3; R.uVolC.value.copy(S.key.color).multiplyScalar(S.key.intensity * air.power * 0.1); R.uVolA.value.copy(air.color ? cssColor(air.color) : S.pageT ? S.pageS : rig.env.hor).multiplyScalar(air.ambient ?? 0.5); R.uSunDir.value.copy(kj); { const L = air.from ?? sh.r * 4; R.uBeamO.value.copy(air.at ? S.v(air.at) : sh.c).addScaledVector(kj, L); R.uBeam.value.set(air.beam === false ? 0 : ((air.beam ?? 1.15) * sh.r) / L, L); } R.uInvP.value.copy(CAM.projectionMatrixInverse); R.uCamW.value.copy(CAM.matrixWorld); const sm = S.key.shadow.map; R.uHasS.value = sm ? 1 : 0; if (sm) { R.tS.value = sm.texture; R.uSunM.value.copy(S.key.shadow.matrix); } }
    renderer.setRenderTarget(T.acc); if (first) { renderer.setClearColor(0, 0); renderer.clear(); first = false; } blit(RESOLVE, T.acc); if (i % 4 === 3) gl.flush();
  }
  if (n > 1) S.step(t);
  // bloom: only light that is brighter than the page itself
  const look = S.look, bl = look.bloom || 0, thr = look.bloomAt ?? Math.max(1.05, S.pageT ? Math.max(S.pageS.r, S.pageS.g, S.pageS.b) * 1.12 : 1.05); if (bl > 0) {
    BRIGHT.uniforms.tC.value = T.acc.texture; BRIGHT.uniforms.uPx.value.set(1 / S.W, 1 / S.H); BRIGHT.uniforms.uT.value = thr; blit(BRIGHT, T.bloom[0]);
    for (let k = 1; k < T.bloom.length; k++) { DOWN.uniforms.tC.value = T.bloom[k - 1].texture; DOWN.uniforms.uPx.value.set(1 / T.bloom[k - 1].width, 1 / T.bloom[k - 1].height); blit(DOWN, T.bloom[k]); }
    let up = T.bloom[T.bloom.length - 1]; for (let k = T.bloom.length - 2; k >= 0; k--) { UP.uniforms.tC.value = up.texture; UP.uniforms.tL.value = T.bloom[k].texture; UP.uniforms.uPx.value.set(1 / up.width, 1 / up.height); UP.uniforms.uR.value = 0.86; blit(UP, T.up[k]); up = T.up[k]; } }
  const F = FINISH.uniforms; F.tC.value = T.acc.texture; F.tB.value = bl > 0 ? T.up[0].texture : null; F.uBloom.value = bl; F.uExp.value = look.exposure; F.uSat.value = look.saturation; F.uCon.value = look.contrast; F.uGain.value.copy(look.gain); F.uGrain.value = look.grain; F.uVig.value = look.vignette; F.uSolid.value = S.transparent ? 0 : 1; F.uBgS.value.copy(S.pageT || bg); F.uBgT.value.copy(S.pageB);
  renderer.setRenderTarget(null); renderer.setViewport(0, 0, S.W, S.H); renderer.setClearColor(0, 0); renderer.clear(); blit(FINISH, null);
}

// ================================================================ 9 · the film: which beat, which moment, when to draw
const WORLDS = new Map();      // cid → Stage; only the nearest two stay in memory
function worldOf(b) {
  if (WORLDS.has(b.cid)) { const S = WORLDS.get(b.cid); WORLDS.delete(b.cid); WORLDS.set(b.cid, S); return S; }
  while (WORLDS.size >= (BOOT.keep || 2)) { const [k, S] = WORLDS.entries().next().value; S.dispose(); WORLDS.delete(k); }
  const S = new Stage(b); S.rig((b.cfg && b.cfg.rig) || "auto"); const run = b.fn(S, S.cfg, THREE) || {}; S.ready(typeof run === "function" ? { update: run } : run); WORLDS.set(b.cid, S); BOOT.stages = WORLDS; return S;
}
const filmTime = () => { const T = window.__h9tl ? window.__h9tl.time() : 0, w = window.__h9win; return w ? clamp(T, w[0], w[1]) : T; };      // __h9win: scripts/alpha.py exports one beat; before the first seek the film clock still stands at 0
const shown = (b) => { const el = b.clip || (b.clip = document.getElementById(b.cid)); if (!el) return false; const c = getComputedStyle(el); return c.display !== "none" && c.visibility !== "hidden"; };
const videoIndex = (b, t) => clamp(Math.floor(t * b.video.fps + 1e-4), 0, b.video.n - 1);
function videoFrame(b, t) {
  const v = b.video, i = videoIndex(b, t); if (v.i === i) return null; v.cache = v.cache || new Map(); const load = (k) => { if (!v.cache.has(k)) { const im = new Image(); im.src = v.url.replace("%d", String(k + 1).padStart(4, "0")); v.cache.set(k, im.decode().then(() => im)); if (v.cache.size > 12) v.cache.delete(v.cache.keys().next().value); } return v.cache.get(k); };
  if (i + 1 < v.n) load(i + 1); return load(i).then((im) => { v.i = i; v.now = im; const S = WORLDS.get(b.cid); if (S && S._vt) { S._vt.image = im; S._vt.needsUpdate = true; } });
}
function active(T) { return BOOT.beats.filter((b) => (T >= b.t - 1e-3 && T <= b.t + b.d + 1e-3) || (T > b.t - 1.2 && T < b.t + b.d + 1.2 && shown(b))); }
function drawBeat(b, T, force) {
  const t = clamp(T - b.t, 0, b.d); if (!force && b.drawn === t) return; const cv = b.canvas || (b.canvas = (document.getElementById(b.cid) || document.createElement("i")).querySelector("canvas.s3-cv")); if (!cv) return; b.box = b.box || cv.parentElement;
  try {
    const S = worldOf(b); let n = BOOT.live ? 1 : b.quality ? LEVELS[b.quality] || Number(b.quality) : SAMPLES; if (SOFT) n = 1; if (n > 1) for (const [a, e, k] of S._boost) if (t >= a && t <= e) n = Math.min(48, Math.round(n * k));
    const M = sampling(S, t, n); b.n = M.n; b.way = M.way; renderFrame(S, t, M.n, M); const ctx = b.ctx || (b.ctx = cv.getContext("2d")); ctx.globalCompositeOperation = "copy"; ctx.drawImage(glCanvas, 0, glCanvas.height - S.H, S.W, S.H, 0, 0, cv.width, cv.height); ctx.globalCompositeOperation = "source-over";
    for (const L of S._labels) { const at = typeof L.o.at === "function" ? L.o.at(t) : L.o.at, p = S.project(at || [0, 0, 0]), a = L.o.anchor || "center", op = typeof L.o.opacity === "function" ? L.o.opacity(t) : L.o.opacity ?? 1; L.el.style.transform = `translate(${(p.x + (L.o.dx || 0)).toFixed(2)}px, ${(p.y + (L.o.dy || 0)).toFixed(2)}px) translate(${a === "left" ? "0" : a === "right" ? "-100%" : "-50%"}, -50%)`; L.el.style.opacity = p.visible ? op : 0; }
    b.drawn = t; BOOT.frames = (BOOT.frames || 0) + 1;
  } catch (e) { if (!b.failed) { b.failed = true; console.error(`stage3d [${b.cid}] ${e && e.stack ? e.stack : e}`); } }
}
function gate() { const g = window[Symbol.for("hyperframes.webglDrawGate")]; if (g && g.skip) { g.skipped = true; return true; } return false; }
function draw(T, force) {
  if (gate()) return null; const list = active(T), wait = []; for (const b of list) if (b.video) { const p = videoFrame(b, clamp(T - b.t, 0, b.d)); if (p) wait.push(p); }
  const go = () => { for (const b of list) drawBeat(b, T, force || !!b.video); }; if (wait.length) return Promise.all(wait).then(go); go(); return null;
}
BOOT.draw = draw; BOOT.Stage = Stage; BOOT.THREE = THREE; BOOT.gl = () => gl; BOOT.renderer = () => renderer; BOOT.level = (v) => { SAMPLES = LEVELS[v] || Number(v); for (const T of TARGETS.values()) T.all.forEach((t) => t.dispose()); TARGETS.clear(); for (const b of BOOT.beats) b.drawn = undefined; };

async function init() {
  try {
    boot(); const jobs = [];
    for (const b of BOOT.beats) { b._img = {}; for (const [k, u] of Object.entries(b.images || {})) { const im = new Image(); im.src = u; b._img[k] = im; jobs.push(im.decode().catch(() => { throw new Error(`stage3d: 图片读不出来：${u}`); })); } if (b.video) { const im = new Image(); im.src = b.video.url.replace("%d", "0001"); b.video.first = im; jobs.push(im.decode()); } }
    await Promise.all(jobs); let seeks = 0;
    window.addEventListener("hf-seek", (e) => { seeks++; const p = draw(filmTime()); if (p && e.detail && e.detail.waitUntil) e.detail.waitUntil(p); });
    draw(filmTime(), true);
    if (window.gsap && window.gsap.ticker) { let last = filmTime(), s0 = 0, still = 0; window.gsap.ticker.add(() => {      // plain playback in a browser: one light sample while moving, full quality when it stops
      const T = filmTime(); if (seeks !== s0) { s0 = seeks; last = T; return; } if (T !== last) { last = T; still = 0; BOOT.live = true; draw(T); BOOT.live = false; } else if (++still === 12 && !seeks) draw(T, true); }); }
  } catch (e) { console.error("stage3d: " + (e && e.stack ? e.stack : e)); }
  if (window.__h9s3Ready) window.__h9s3Ready();
}
init();
