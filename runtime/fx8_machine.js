// 九帽动效 · fx8 machine — the scenes of scripts/h9/fx/fx8_machine.py (products and mechanisms, engine: runtime/stage3d.js).
// Not a module: the Python side cuts this file at the "//@@ name" lines and gives each beat  lib + its own scene  as the body
// of (S, cfg, THREE) => { … }. Every scene is a function of the time in the beat alone.

//@@ lib
const P = S.portrait, T = S.tokens, dark = S.dark, PI = Math.PI, TAU = PI * 2, DEG = PI / 180, E = S.ease, clamp = S.clamp, lerp = S.lerp, smooth = S.smooth;
const prog = (t, a, b) => clamp((t - a) / Math.max(1e-6, b - a), 0, 1);
const lum = (c) => 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b;
// ---- solids from an outline and a profile. outline = closed list of { x, y, nx, ny } (outward normal); a profile point pushes the outline
// out by r and lifts it to z, its normal is nr × outline normal + nz × z. Exact normals: highlights run along the edges like on machined parts.
const emW = (s) => [...String(s)].reduce((x, ch) => x + (ch.charCodeAt(0) > 255 ? 1 : ch === "%" ? 0.96 : ch === "." || ch === "," ? 0.32 : 0.63), 0);      // about how wide a word is, in ems
const softDust = (pts) => {      // a mote out of focus is one soft disc: the dot grows to the size of its own blur circle, otherwise every lens sample shows as a separate speck
  const m = pts.material, size = "float px = uS * aZ * s3focal / max(0.05, -q.z); vK = min(1.0, px / 1.5);"; if (!m.vertexShader.includes(size)) return () => {};
  Object.assign(m.uniforms, { uFp: { value: new THREE.Vector3() }, uBl: { value: 0 } });
  m.vertexShader = m.vertexShader.replace("attribute float aZ;", "attribute float aZ; uniform vec3 uFp; uniform float uBl;").replace(size, "float dz = max(0.05, -q.z), fz = -(viewMatrix * vec4(uFp, 1.0)).z, p0 = uS * aZ * s3focal / dz, px = p0 + 1.5 * uBl * abs(dz - fz) / dz; vK = min(1.0, p0 / 1.5) * pow(max(p0, 1.5) / max(px, 1.5), 1.2);");
  m.needsUpdate = true; return () => { const f = S.lens.focus; if (Array.isArray(f)) m.uniforms.uFp.value.set(f[0], f[1], f[2]); m.uniforms.uBl.value = S.lens.blur * (Math.max(S.W, S.H) / 1920); }; };
const pin = (text, o = {}) => S.label(text, o);      // page text pinned to a point of the scene
const circle = (n = 160, r = 0) => Array.from({ length: n }, (_, i) => { const a = (i / n) * TAU, x = Math.cos(a), y = Math.sin(a); return { x: x * r, y: y * r, nx: x, ny: y }; });
function rrect(w, h, r, seg = 12) {      // rounded rectangle whose corners start gently (a superellipse), counter-clockwise
  const out = [], a = w / 2 - r, b = h / 2 - r, N = 2.5;
  for (const [sx, sy, q] of [[1, 1, 0], [-1, 1, 1], [-1, -1, 2], [1, -1, 3]]) for (let i = 0; i <= seg; i++) {
    const f = (q + i / seg) * PI / 2, c = Math.cos(f), s = Math.sin(f), px = Math.sign(c) * Math.pow(Math.abs(c) + 1e-9, 2 / N), py = Math.sign(s) * Math.pow(Math.abs(s) + 1e-9, 2 / N);
    let nx = Math.sign(px) * Math.pow(Math.abs(px), N - 1), ny = Math.sign(py) * Math.pow(Math.abs(py), N - 1); const l = Math.hypot(nx, ny) || 1; out.push({ x: sx * a + px * r, y: sy * b + py * r, nx: nx / l, ny: ny / l }); }
  return out; }
function rounded(pts, rad = 0.02, k = 4) {      // polyline [r, z] → profile points with round corners and flat faces between them; a third number overrides the corner radius
  const out = [], n = pts.length, nrm = (a, b) => { const dr = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dr, dz) || 1; return [dz / l, -dr / l]; };
  for (let i = 0; i < n; i++) {
    const p = pts[i], a = pts[i - 1], b = pts[i + 1]; if (!a || !b) { const m = nrm(a || p, a ? p : b); out.push([p[0], p[1], m[0], m[1]]); continue; }
    const la = Math.hypot(p[0] - a[0], p[1] - a[1]), lb = Math.hypot(b[0] - p[0], b[1] - p[1]), q = Math.min(p[2] ?? rad, la * 0.45, lb * 0.45), na = nrm(a, p), nb = nrm(p, b);
    const s = [p[0] + (a[0] - p[0]) / la * q, p[1] + (a[1] - p[1]) / la * q], e = [p[0] + (b[0] - p[0]) / lb * q, p[1] + (b[1] - p[1]) / lb * q];
    for (let j = 0; j <= k; j++) { const u = j / k, w = (1 - u) * (1 - u), v = 2 * u * (1 - u), x = u * u; let m = [lerp(na[0], nb[0], u), lerp(na[1], nb[1], u)]; const l = Math.hypot(...m) || 1; out.push([w * s[0] + v * p[0] + x * e[0], w * s[1] + v * p[1] + x * e[1], m[0] / l, m[1] / l]); }
  }
  return out; }
function loft(outline, prof, o = {}) {      // walls between the profile rings; o.top / o.bottom close the last / first ring with a flat face
  const n = outline.length, m = prof.length, pos = [], nor = [], uv = [], idx = [];
  prof.forEach(([r, z, nr, nz], j) => { for (let i = 0; i <= n; i++) { const q = outline[i % n]; pos.push(q.x + q.nx * r, q.y + q.ny * r, z); nor.push(q.nx * nr, q.ny * nr, nz); uv.push(i / n, j / (m - 1)); } });
  for (let j = 0; j < m - 1; j++) for (let i = 0; i < n; i++) { const a = j * (n + 1) + i, b = a + 1, c = a + n + 1, d = c + 1; idx.push(a, b, d, a, d, c); }
  const cap = (pr, up) => { const ring = outline.map((q) => new THREE.Vector2(q.x + q.nx * pr[0], q.y + q.ny * pr[0])), base = pos.length / 3; for (const q of ring) { pos.push(q.x, q.y, pr[1]); nor.push(0, 0, up); uv.push(q.x, q.y); }
    for (const f of THREE.ShapeUtils.triangulateShape(ring, [])) idx.push(base + f[0], base + (up > 0 ? f[1] : f[2]), base + (up > 0 ? f[2] : f[1])); };
  if (o.top) cap(prof[m - 1], 1); if (o.bottom) cap(prof[0], -1);
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeBoundingSphere(); return g; }
const turnedSolid = (pts, rad = 0.02, seg = 160, k = 4) => loft(circle(seg), rounded(pts, rad, k));      // turned on a lathe around z: [radius, z] from back to front
const slab = (w, h, d, r, edge = 0.02, z = 0) => loft(rrect(w, h, r), rounded([[-edge * 1.01, -d / 2 + z], [0, -d / 2 + z, edge], [0, d / 2 + z, edge], [-edge * 1.01, d / 2 + z]], edge, 5), { top: true, bottom: true });
function merge(list) {      // several geometries (with matrices) → one, so that a machine stays a few draw calls
  const pos = [], nor = [], uv = [], idx = [], v = new THREE.Vector3(), N = new THREE.Matrix3(); let base = 0;
  for (const [g, m] of list) { const a = g.attributes, M = m || new THREE.Matrix4(); N.getNormalMatrix(M); for (let i = 0; i < a.position.count; i++) { v.fromBufferAttribute(a.position, i).applyMatrix4(M); pos.push(v.x, v.y, v.z); v.fromBufferAttribute(a.normal, i).applyMatrix3(N).normalize(); nor.push(v.x, v.y, v.z); uv.push(a.uv ? a.uv.getX(i) : 0, a.uv ? a.uv.getY(i) : 0); }
    if (g.index) for (let i = 0; i < g.index.count; i++) idx.push(g.index.getX(i) + base); else for (let i = 0; i < a.position.count; i++) idx.push(i + base); base += a.position.count; }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeBoundingSphere(); return g; }
function plateSolid(outline, holes, z0, z1, e = 0.012) {      // a flat part of any outline with any holes, all edges broken
  const list = [[loft(outline, rounded([[-e * 1.01, z0], [0, z0, e], [0, z1, e], [-e * 1.01, z1]], e, 4))]], neg = holes.map((h) => h.slice().reverse().map((q) => ({ x: q.x, y: q.y, nx: -q.nx, ny: -q.ny })));
  for (const h of neg) list.push([loft(h, rounded([[-e * 1.01, z0], [0, z0, e], [0, z1, e], [-e * 1.01, z1]], e, 4))]);
  const ring = (o) => o.map((q) => new THREE.Vector2(q.x - q.nx * e, q.y - q.ny * e)), A = ring(outline), B = neg.map(ring), all = [A, ...B].flat(), tri = THREE.ShapeUtils.triangulateShape(A, B), pos = [], nor = [], idx = [], n = all.length;
  for (const [z, d] of [[z1, 1], [z0, -1]]) { const base = pos.length / 3; for (const q of all) { pos.push(q.x, q.y, z); nor.push(0, 0, d); } for (const f of tri) { const a = all[f[0]], b = all[f[1]], c = all[f[2]], ccw = (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x) > 0; if (ccw === d > 0) idx.push(base + f[0], base + f[1], base + f[2]); else idx.push(base + f[0], base + f[2], base + f[1]); } } void n;
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(nor, 3)); g.setIndex(idx); list.push([g]); return merge(list); }
// a true involute spur gear: z teeth of module m, pressure angle 20°, teeth thinned by `slack` (arc on the pitch circle) so that the pair has play
function involute(z, m, slack = 0) {
  const a0 = 20 * DEG, r = (m * z) / 2, rb = r * Math.cos(a0), ra = r + m, rf = r - 1.25 * m, inv = (a) => Math.tan(a) - a, half = PI / (2 * z) - slack / (4 * r) + inv(a0), out = [], th = (q) => (q <= rb ? half : half - inv(Math.acos(rb / q))), r1 = Math.max(rf + 0.22 * m, Math.min(rb, r - 0.6 * m)), K = 7;
  const side = []; for (let i = 0; i <= K; i++) { const q = lerp(Math.max(r1, rb * 0.999), ra, i / K); side.push([q, th(q)]); }
  const add = (q, a, na, nb) => out.push({ x: Math.cos(a) * q, y: Math.sin(a) * q, nx: Math.cos(a) * na - Math.sin(a) * nb, ny: Math.sin(a) * na + Math.cos(a) * nb });      // normal = na radial + nb tangential
  for (let k = 0; k < z; k++) {
    const c = (k / z) * TAU, gap = PI / z, f0 = th(r1);
    for (let i = 0; i <= 2; i++) add(rf, c - gap + (gap - f0) * 0.0 + (i / 2) * (gap - f0) * 0.72, 1, 0);      // floor of the gap up to the fillet
    { const x = 0.7; add(lerp(rf, r1, 0.35), c - f0 - (gap - f0) * 0.08, x, -x); }
    side.forEach(([q, a], i) => { const n0 = side[Math.max(0, i - 1)], n1 = side[Math.min(K, i + 1)], dr = n1[0] - n0[0], dt = -(n1[1] - n0[1]) * q, l = Math.hypot(dr, dt) || 1; add(q, c - a, dt / l, -dr / l); });
    const at = th(ra); for (let i = 0; i <= 3; i++) add(ra, c - at + (i / 3) * 2 * at, 1, 0);
    for (let i = K; i >= 0; i--) { const [q, a] = side[i], n0 = side[Math.max(0, i - 1)], n1 = side[Math.min(K, i + 1)], dr = n1[0] - n0[0], dt = -(n1[1] - n0[1]) * q, l = Math.hypot(dr, dt) || 1; add(q, c + a, dt / l, dr / l); }
    { const x = 0.7; add(lerp(rf, r1, 0.35), c + f0 + (gap - f0) * 0.08, x, x); }
    for (let i = 0; i <= 1; i++) add(rf, c + f0 + (gap - f0) * (0.28 + 0.36 * i), 1, 0);
  }
  return out; }
function sector(r0, r1, a0, a1, rad, n = 10) {      // a window between two spokes: ring sector with round corners, counter-clockwise with outward normals
  const g0 = rad / r0, g1 = rad / r1, out = [], arc = (cx, cy, r, f0, f1) => { for (let i = 0; i <= 5; i++) { const f = lerp(f0, f1, i / 5); out.push({ x: cx + Math.cos(f) * r, y: cy + Math.sin(f) * r, nx: Math.cos(f), ny: Math.sin(f) }); } };
  const C = (r, a) => [Math.cos(a) * r, Math.sin(a) * r], k = Math.asin(clamp(rad / (r1 - rad), 0, 0.9)), q = Math.asin(clamp(rad / (r0 + rad), 0, 0.9)); void g0; void g1;
  let c = C(r1 - rad, a0 + k); arc(c[0], c[1], rad, a0 - PI / 2, a0 + k); for (let i = 1; i < n; i++) { const f = lerp(a0 + k, a1 - k, i / n); out.push({ x: Math.cos(f) * r1, y: Math.sin(f) * r1, nx: Math.cos(f), ny: Math.sin(f) }); }
  c = C(r1 - rad, a1 - k); arc(c[0], c[1], rad, a1 - k, a1 + PI / 2); c = C(r0 + rad, a1 - q); arc(c[0], c[1], rad, a1 + PI / 2, a1 + PI - q); for (let i = 1; i < n; i++) { const f = lerp(a1 - q, a0 + q, i / n); out.push({ x: Math.cos(f) * r0, y: Math.sin(f) * r0, nx: -Math.cos(f), ny: -Math.sin(f) }); }
  c = C(r0 + rad, a0 + q); arc(c[0], c[1], rad, a0 + PI + q, a0 + 1.5 * PI); return out; }
// a slotted, blued screw head and a ruby bearing: the small parts that make a plate look like watchwork
const screwGeo = (r) => merge([[loft(circle(48), rounded([[r, 0], [r, r * 0.42], [r * 0.12, r * 0.42]], r * 0.16, 4), { top: true })]]);
const M4 = (x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, s = 1) => new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), typeof s === "number" ? new THREE.Vector3(s, s, s) : new THREE.Vector3(...s));
const group = (parent, x = 0, y = 0, z = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); (parent || S.scene).add(g); return g; };
const cyl = (r, h, seg = 40, e = 0.012) => loft(circle(seg), rounded([[0.0005, -h / 2], [r, -h / 2], [r, h / 2], [0.0005, h / 2]], e, 3));      // solid round bar along z
// ---- metal that has been on a lathe: grooves run around z, so the highlight becomes the two bright fans of a turned face. wear = smudges and fine scratches
const jit = (dir, s) => `{ vec3 b = normalize(normalMatrix * (${dir})); vec3 t = cross(normal, b); float tl = length(t); float r1 = fract(0.5 + s3i * 0.618034), z = (r1 < 0.5 ? sqrt(2.0 * r1) - 1.0 : 1.0 - sqrt(2.0 - 2.0 * r1)) * 1.6; if (tl > 0.05) normal = normalize(normal + t / tl * z * ${s.toFixed(3)} * min(1.0, 0.35 + 0.16 * s3cnt)); }`;
const WEAR = `float s3wear(vec3 p){ return clamp(0.5 + 0.85 * s3fbm(p * 1.7 + 3.0) + 0.3 * s3n(p * 6.0 + 11.0), 0.0, 1.0); }`;
function turned(o = {}) { const D = (1 / (o.detail || 1)).toFixed(3), w = (o.wear ?? 1).toFixed(3);
  return S.material({ color: o.color || "#b9bec4", metalness: 1, roughness: o.rough ?? 0.26, ...(o.three || {}) }, { key: `mc-turn${D}|${w}|${o.aniso ?? 0.22}`,
    pars: `${WEAR} float s3trn(vec3 p){ float r = length(p.xy), w = abs(vS3O.z) > 0.5 ? r : p.z; vec2 a = p.xy / max(r, 1e-4) * 0.6; return s3n(vec3(w * 118.0 * ${D}, a.x, 3.0)) * s3fade(118.0 * ${D}) + 0.7 * s3n(vec3(w * 46.0 * ${D}, a.y, 5.0)) * s3fade(46.0 * ${D}) + 0.2 * s3n(vec3(w * 15.0 * ${D}, a.x, 9.0)); }`,
    color: `{ float k = s3trn(vS3P), q = s3wear(vS3P); diffuseColor.rgb *= (1.0 + 0.09 * k) * mix(1.0, 0.80 + 0.3 * q, ${w}); }`, rough: `{ float q = s3wear(vS3P + 5.0); roughnessFactor *= (1.0 + 0.4 * s3trn(vS3P + 2.0)) * mix(1.0, 0.72 + 0.62 * q, ${w}); }`,
    bump: `return 0.0005 * s3trn(p);`, normal: jit("vec3(-vS3P.y, vS3P.x, 0.0001)", o.aniso ?? 0.22) }); }
// brushed along one axis, with the same wear
function brushed(o = {}) { const D = (1 / (o.detail || 1)).toFixed(3), w = (o.wear ?? 1).toFixed(3), ax = { x: "vec3(1,0,0)", y: "vec3(0,1,0)", z: "vec3(0,0,1)" }[o.dir || "x"], sw = { x: "p", y: "p.yxz", z: "p.zyx" }[o.dir || "x"];
  return S.material({ color: o.color || "#b9bec4", metalness: o.metal ?? 1, roughness: o.rough ?? 0.28, ...(o.three || {}) }, { key: `mc-br${D}|${w}|${o.dir || "x"}|${o.aniso ?? 0.22}`,
    pars: `${WEAR} float s3bru(vec3 q){ return s3n(q * vec3(2.2, 95.0, 95.0) * ${D}) * s3fade(95.0 * ${D}) + 0.6 * s3n(q * vec3(1.1, 38.0, 38.0) * ${D}) * s3fade(38.0 * ${D}) + 0.15 * s3n(q * vec3(0.7, 15.0, 15.0) * ${D}); }`,
    color: `{ vec3 p = vS3P; diffuseColor.rgb *= (1.0 + 0.05 * s3bru(${sw})) * mix(1.0, 0.80 + 0.3 * s3wear(p), ${w}); }`, rough: `{ vec3 p = vS3P; roughnessFactor *= (1.0 + 0.22 * s3bru(${sw} + 3.0)) * mix(1.0, 0.72 + 0.62 * s3wear(p + 5.0), ${w}); }`, bump: `return 0.0004 * s3bru(${sw});`, normal: jit(ax, o.aniso ?? 0.22) }); }
const canvas = (w, h, draw) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); return c; };
const texOf = (c, srgb = true) => { const t = S.own(new THREE.CanvasTexture(c)); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = 8; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; return t; };
const FONT = (px, w = 900) => { const cs = getComputedStyle(document.documentElement), f = cs.getPropertyValue("--f-display") || cs.getPropertyValue("--f-body") || "sans-serif"; return `${w} ${px}px ${f}`; };
// average colour of a picture (what a screen throws into the room)
function meanColor(tex) { try { const im = tex.image, c = canvas(8, 8, (g) => g.drawImage(im, 0, 0, 8, 8)), d = c.getContext("2d").getImageData(0, 0, 8, 8).data; let r = 0, g = 0, b = 0; for (let i = 0; i < d.length; i += 4) { r += d[i]; g += d[i + 1]; b += d[i + 2]; } const n = d.length / 4 * 255; return new THREE.Color().setRGB(r / n, g / n, b / n, THREE.SRGBColorSpace); } catch (e) { return new THREE.Color(0.6, 0.62, 0.66); } }

//@@ device_hero
const hit = S.cue("hit", 1.8), kind = cfg.device, N = cfg.count, shots = cfg.shots;
S.rig("auto", dark ? { key: { az: -30, el: 58, i: 1.7, size: 6 }, addBoxes: [{ az: -112, el: 10, w: 9, h: 96, c: 5000, i: 15, fall: 0.3, soft: 0.03 }, { az: 116, el: 14, w: 7, h: 96, c: 9000, i: 13, fall: 0.3, soft: 0.03 }, { az: 26, el: 34, w: 46, h: 30, c: 5600, i: 1.5, fall: 1.0, soft: 0.2 }] } : { addBoxes: [{ az: 24, el: 30, w: 50, h: 34, c: 6500, i: 1.6, fall: 0.9, soft: 0.2 }] });
S.ground("mirror", dark ? { refl: 0.5, rough: 0.09, pool: 0.0 } : { refl: 0.34, rough: 0.12 }); S.bloom(dark ? 0.03 : 0.0, 6.5);
const tex = (k) => (shots[k].video ? S.video() : S.image(shots[k].key));

// ---- the glass front: a black mirror that turns into the user's picture. Lit pixels leave the tone curve with their own colours
function screenMat(k, sw, sh, r, hole) {
  const t = tex(k), m = S.material({ color: "#040506", roughness: 0.035, metalness: 0, ior: 1.52 }, { key: "mc-screen", uniforms: { tS: t, uUv: new THREE.Vector4(1, 1, 0, 0), uOn: 0, uLod: 0, uRefl: 1, uBand: 9, uSc: new THREE.Vector3(sw / 2, sh / 2, r), uHole: new THREE.Vector3(...(hole || [0, 9, 0.01])) },
    pars: `uniform sampler2D tS, s3inv; uniform vec4 uUv; uniform float uOn, uLod, uRefl, uBand; uniform vec3 uSc, uHole; float mcI(float x){ return texture2D(s3inv, vec2(sqrt(clamp(x, 0.0, 0.995)), 0.5)).r; }`,
    post: `if (vS3O.z > 0.6) { vec2 p = vS3P.xy, q = abs(p) - uSc.xy + uSc.z; float d = length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - uSc.z, aa = max(fwidth(d), 1e-5), in1 = 1.0 - smoothstep(-aa, aa, d);
      float hd = length(p - uHole.xy) - uHole.z; in1 *= smoothstep(-aa, aa, hd); vec2 uv = (p / (uSc.xy * 2.0) + 0.5); uv = mix(vec2(0.5), uv, 1.0 - 0.012 * uLod) * uUv.xy + uUv.zw;
      vec3 c = uLod > 0.02 ? textureLod(tS, uv, uLod).rgb : texture2D(tS, uv).rgb; totalSpecular *= mix(1.0, uRefl, in1); totalDiffuse *= 1.0 - in1 * uOn;
      float bx = p.x * 0.94 + p.y * 0.34 - uBand, ed = 0.012; float band = smoothstep(-0.20 - ed, -0.20 + ed, bx) * (1.0 - smoothstep(0.06 - ed, 0.06 + ed, bx)) * (0.55 + 0.45 * smoothstep(-0.2, 0.06, bx)) + 0.55 * smoothstep(0.11 - ed, 0.11 + ed, bx) * (1.0 - smoothstep(0.145 - ed, 0.145 + ed, bx));      // the strip lamp of the studio crossing the glass
      totalSpecular += vec3(0.92, 0.96, 1.0) * band * 0.46 * (0.82 + 0.18 * p.y / uSc.y); totalEmissiveRadiance += vec3(mcI(c.r), mcI(c.g), mcI(c.b)) * in1 * uOn;
      float lens = 1.0 - smoothstep(-0.3, 0.0, hd / uHole.z); totalEmissiveRadiance += vec3(0.02, 0.03, 0.06) * lens; }` });
  const u = m.userData.s3.uniforms, A = t.aspect || sw / sh, B = sw / sh, fy = A / B, long = fy < 0.985;
  m.mean = meanColor(t); m.long = long;
  m.scroll = (s) => { if (long) u.uUv.value.set(1, fy, 0, (1 - fy) * (1 - clamp(s, 0, 1))); else u.uUv.value.set(1 / fy, 1, 0.5 - 0.5 / fy, 0); };
  m.wake = (x) => { u.uOn.value = E.cubicOut(clamp(x * 1.25, 0, 1)); u.uLod.value = 6 * (1 - E.cubicOut(clamp(x, 0, 1))); };
  m.refl = (x) => { u.uRefl.value = x; }; m.band = (x) => { u.uBand.value = x; }; m.scroll(0); return m; }

const Ti = () => S.material({ color: cfg.body || (dark ? "#b0a99e" : "#b8b2a8"), metalness: 1, roughness: 0.27 }, { key: "mc-ti", bump: "return 0.00006 * s3n(p * 120.0) * s3fade(120.0);", rough: "roughnessFactor *= 1.0 + 0.3 * s3fbm(vS3P * 5.0);" });      // bead-blasted
const black = S.material({ color: "#0b0c0e", roughness: 0.5, metalness: 0.2 }, { key: "mc-blk" });
const lensM = S.material({ color: "#05060a", roughness: 0.03, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.02, iridescence: 0.5, iridescenceIOR: 1.6, iridescenceThicknessRange: [300, 300] }, { key: "mc-lens" });
const backM = () => S.material({ color: cfg.body || (dark ? "#3b3a3a" : "#c9c4bb"), roughness: 0.38, metalness: 0.55, clearcoat: 0.5, clearcoatRoughness: 0.3 }, { key: "mc-back", bump: "return 0.00008 * s3n(p * 140.0) * s3fade(140.0);", rough: "roughnessFactor *= 1.0 + 0.35 * s3fbm(vS3P * 4.0) + 0.25 * smoothstep(0.1, 0.5, s3fbm(vS3P * 9.0));" });

function handheld(k, W, H, D, R, bez) {      // phone and tablet: metal band, glass both sides, keys, port, camera island
  const g = group(), b = group(g, 0, H / 2 + 0.004, 0), e = D * 0.3, ti = Ti();
  S.mesh(loft(rrect(W, H, R, 16), rounded([[-0.02, -D / 2], [0, -D / 2, e], [0, D / 2, e], [-0.02, D / 2]], e, 7)), ti, { parent: b });
  const W2 = W - 0.028, H2 = H - 0.028, R2 = R - 0.014, gz = D / 2 - 0.004, m = screenMat(k, W2 - bez * 2, H2 - bez * 2, R2 - bez * 0.8, kind === "tablet" ? [0, H2 / 2 - bez / 2, 0.008] : [0, H2 / 2 - bez - 0.052, 0.021]);
  S.mesh(loft(rrect(W2, H2, R2, 16), rounded([[0, gz - 0.01], [0, gz + 0.008, 0.007], [-0.03, gz + 0.0095]], 0.006, 5), { top: true }), m, { parent: b });
  const bk = S.mesh(loft(rrect(W2, H2, R2, 16), rounded([[0, gz - 0.01], [0, gz + 0.007, 0.007], [-0.03, gz + 0.009]], 0.006, 5), { top: true }), backM(), { parent: b }); bk.rotation.y = PI;
  // camera island on the back: a centred oval with two lenses and the flash between them
  const tb = kind === "tablet", iw = tb ? 0.36 : 0.62, ih = tb ? 0.2 : 0.27, r0 = tb ? 0.062 : 0.09, dx = iw / 2 - ih / 2, ci = group(b, 0, H / 2 - (tb ? 0.2 : 0.3), -D / 2 - 0.006); ci.rotation.y = PI;
  S.mesh(slab(iw, ih, 0.05, ih / 2 - 0.002, 0.014, 0.012), Ti(), { parent: ci });
  for (const [xx, r] of [[-dx, r0 * 1.12], [dx * 0.12, r0 * 0.86]]) { S.mesh(turnedSolid([[r + 0.012, 0.03], [r + 0.012, 0.062], [r - 0.004, 0.066], [r - 0.014, 0.05]], 0.004, 56), black, { parent: ci, pos: [xx, 0, 0] }); S.mesh(loft(circle(56), rounded([[r - 0.006, 0.05], [r * 0.5, 0.053], [r * 0.42, 0.040], [0.001, 0.044]], 0.004, 4)), lensM, { parent: ci, pos: [xx, 0, 0] }); }
  S.mesh(cyl(tb ? 0.018 : 0.026, 0.008, 28, 0.002), S.mat.ceramic({ color: "#fff3d8" }), { parent: ci, pos: [dx * 0.98, tb ? 0.02 : 0.03, 0.04] }); S.mesh(cyl(0.009, 0.006, 20, 0.001), black, { parent: ci, pos: [dx * 0.98, tb ? -0.03 : -0.045, 0.04] });
  // keys on the sides, insulating lines in the band, the port
  const keys = [[1, 0.36, 0.2], [-1, 0.44, 0.13], [-1, 0.27, 0.13], [-1, 0.62, 0.055]]; if (kind !== "tablet") S.mesh(merge(keys.map(([s, y, l]) => [slab(0.03, l, D * 0.42, 0.012, 0.006), M4(s * (W / 2 + 0.004), y, 0)])), ti, { parent: b });
  S.mesh(merge([[1, 0.78], [-1, 0.78], [1, -0.78], [-1, -0.78]].map(([s, y]) => [new THREE.BoxGeometry(0.004, 0.014, D * 0.8), M4(s * (W / 2 - 0.0012), y * H / 2, 0)])), black, { parent: b, shadow: false });
  g.userData = { b, m, W, H }; return g; }

function laptop(k) {      // base with a real keyboard, a lid on a hinge
  const W = 3.1, L = 2.14, h = 0.085, g = group(), al = Ti(), base = group(g, 0, h / 2 + 0.012, 0);
  const deck = S.mesh(slab(W, L, h, 0.14, 0.02), al, { parent: base }); deck.rotation.x = -PI / 2;
  const kw = W * 0.86, kz = -0.34, key = S.rbox(0.165, 0.028, 0.155, 0.012, 3), rows = [14, 14, 13, 12, 9], list = []; const well = S.mesh(slab(kw + 0.04, 0.98, 0.01, 0.05, 0.004), black, { parent: base }); well.rotation.x = -PI / 2; well.position.set(0, h / 2 + 0.0005, kz);
  rows.forEach((n, r) => { const wide = [1, 1, 1, 1, 1].slice(); void wide; const pitch = kw / 14, z = kz - 0.39 + r * 0.195; let x = -kw / 2; for (let i = 0; i < n; i++) { const first = i === 0, last = i === n - 1; let u = 1; if (r === 2 && (first || last)) u = 1.5; if (r === 3 && (first || last)) u = 2; if (r === 4) u = i === 3 ? 6 : 1; list.push([M4(x + (u * pitch) / 2, h / 2 + 0.012, z, 0, 0, 0, [(u * pitch - 0.024) / 0.165, 1, 1])]); x += u * pitch; } });
  S.mesh(merge(list.map(([m]) => [key, m])), S.material({ color: "#141518", roughness: 0.55 }, { key: "mc-key" }), { parent: base });
  const pad = S.mesh(slab(1.15, 0.7, 0.006, 0.05, 0.003), S.material({ color: cfg.body || (dark ? "#8f8a82" : "#a8a39b"), metalness: 0.9, roughness: 0.36 }, { key: "mc-pad" }), { parent: base }); pad.rotation.x = -PI / 2; pad.position.set(0, h / 2 + 0.0015, 0.62);
  const lid = group(g, 0, h + 0.03, -L / 2 + 0.05), D = 0.05, H = 2.02, body = group(lid, 0, H / 2 + 0.02, D / 2);
  S.mesh(slab(W, H, D, 0.13, 0.016), al, { parent: body }); const m = screenMat(k, W - 0.14, H - 0.16, 0.06, [0, H / 2 - 0.04, 0.009]);
  S.mesh(loft(rrect(W - 0.05, H - 0.05, 0.11, 12), rounded([[0, D / 2 - 0.004], [0, D / 2 + 0.004], [-0.02, D / 2 + 0.005]], 0.003, 3), { top: true }), m, { parent: body });
  const hin = S.mesh(cyl(0.036, W * 0.78, 32), black, { parent: g, pos: [0, h + 0.012, -L / 2 + 0.03] }); hin.rotation.y = PI / 2;
  g.userData = { b: body, m, W, H: H, lid, deckL: L }; return g; }

const make = { phone: (k) => handheld(k, 0.975, 2.02, 0.108, 0.17, 0.026), tablet: (k) => handheld(k, 1.66, 2.2, 0.088, 0.12, 0.06), laptop }[kind];
const list = Array.from({ length: N }, (_, i) => make(i % shots.length)), H0 = list[0].userData.H, W0 = list[0].userData.W, lap = kind === "laptop";
list.forEach((g) => { g.rotation.order = "YXZ"; });

// ---- where everybody ends up: the first one in front, the others behind it to both sides, turned towards the viewer
const spread = P ? (lap ? 0.5 : kind === "tablet" ? 0.5 : 0.66) : lap ? 0.86 : kind === "tablet" ? 0.92 : N < 4 ? 1.26 : 1.02;
const seat = list.map((_, i) => { if (!i) return { x: 0, z: 0, ry: N > 1 ? -9 * DEG : -14 * DEG }; const s = i % 2 ? 1 : -1, o = Math.ceil(i / 2); return { x: s * W0 * spread * (o === 1 ? 1 : P ? 1.62 : 1.86), z: -0.62 * o - (lap ? 0.9 * o : 0), ry: -s * (17 + 6 * o) * DEG }; });
const tFan = hit + 0.62, face = seat[0].ry, from = lap ? face : face + (P ? 158 : 152) * DEG;

// ---- camera: close and low on the turning edge first, then back until the family is in the picture
const LS = P ? 46 : 36, labW = (i) => [...(shots[i % shots.length].label || "")].reduce((x, ch) => x + (ch.charCodeAt(0) > 255 ? 1 : 0.58), 0) * LS, two = P && N > 1 && [1, 2].some((i) => i < N && (labW(0) + labW(i)) / 2 + 24 > 300);      // long names: the outer ones get a row of their own
const up = P && N > 1 && kind === "laptop" ? 60 : 0;      // the open lids behind are as high as the first one: its name stands above them
const lab = shots.some((s) => s.label) ? (P ? (two ? 190 : 78) + up : 58) : 20, topY = Math.max(cfg.top + lab, P ? 330 : 96), botY = P ? 1452 : 985;      // px: under the title, above the caption line
const span = N > 1 ? Math.max(...seat.map((s, i) => Math.abs(s.x) + (i ? W0 * 0.42 : W0 / 2))) : W0 * (P ? 0.72 : 0.9), tall = lap ? 1.95 : H0;
S.frame(new THREE.Box3(new THREE.Vector3(-Math.min(span, P ? W0 * (lap ? 0.52 : 1.13) : 9), 0, lap ? -0.6 : -0.2), new THREE.Vector3(Math.min(span, P ? W0 * (lap ? 0.52 : 1.13) : 9), tall, lap ? 0.6 : 0.1)), { fill: P ? 0.96 : 0.9, fillH: (botY - topY) / (P ? 1920 : 1080), y: (topY + botY) / 2, el: lap ? 13 : 5, az: 0, fov: P ? 27 : 24 });
const near = lap ? 0.86 : P ? 0.66 : 0.6; S.cam.dolly(1, { from: near, to: near * 1.05, t0: 0, t1: hit, ease: "sineInOut" }).dolly(1, { from: 1, to: 1 / (near * 1.05), t0: hit - 0.1, t1: hit + 1.5, ease: "cubicInOut" }).dolly(1, { from: 1, to: 0.965, t0: hit + 1.3, t1: S.d, ease: "sineInOut" });
S.cam.pan([0, lap ? 0 : H0 * 0.17, 0], { t0: 0, t1: 0.001 }).pan([0, lap ? 0 : -H0 * 0.17, 0], { t0: hit - 0.2, t1: hit + 1.3, ease: "cubicInOut" }); S.cam.orbit(10, { from: 7, to: -6, ease: "sineInOut" });
S.lens.blur = P ? 9 : 8; S.focus([0, H0 * 0.6, 0.1]);
list.forEach((g, i) => { const s = shots[i % shots.length]; if (!s.label || (P && i > 2)) return; const q = new THREE.Vector3(), hw = labW(i) / 2, m0 = P ? 60 : 80;
  const at = () => { q.set(0, H0 / 2 + 0.015, 0); g.userData.b.localToWorld(q); const e = S.project(q); return q.set((clamp(e.x, m0 + hw, S.W - m0 - hw) / S.W) * 2 - 1, 1 - ((e.y - (i ? (two ? up + 60 : 0) : up)) / S.H) * 2, 0.5).unproject(S.camera); };
  pin(s.label, { at, size: LS, anchor: "center", dy: P ? -40 : -30, opacity: (t) => (i ? smooth(tFan + 0.25 + i * 0.14, tFan + 0.6 + i * 0.14, t) : smooth(tFan + 0.1, tFan + 0.5, t)) }); });

// thumb flicks: a quick push, then the page glides out
const flick = [[0.55, 0.42], [1.55, 0.36], [2.6, 0.22]], glide = (t) => { let s = 0; for (const [a, k] of flick) if (t > a) s += k * (1 - Math.exp(-(t - a) * 3.4)); return s; };
if (list[0].userData.m.long) flick.slice(0, 2).forEach(([a]) => S.fast(hit + a - 0.02, hit + a + 0.32));      // the page slides inside the screen shader: the engine cannot see that motion by itself
const pool = S._gu ? S._gu.gPool.value : null, pool0 = pool ? pool.clone() : null, cc = new THREE.Color();
return { update(u, t) {
  list.forEach((g, i) => {
    const q = seat[i], m = g.userData.m; let on;
    if (!i) {
      if (lap) { const k = E.cubicInOut(prog(t, 0.1, hit + 0.12)), over = t > hit ? Math.exp(-(t - hit) * 6) * Math.sin((t - hit) * 16) * 0.8 : 0; g.userData.lid.rotation.x = (90 - 2 - (90 + 16) * k + over) * DEG; g.rotation.y = q.ry + (1 - E.sineInOut(prog(t, 0, hit + 0.4))) * -16 * DEG; }
      else { const k = E.cubicInOut(prog(t, -0.35, hit + 0.02)), tau = Math.max(0, t - hit); g.rotation.y = lerp(from, q.ry, k) - (t > hit ? Math.exp(-tau * 5) * Math.sin(tau * 11) * 2.4 * DEG : 0) + (t > hit + 1 ? Math.sin((t - hit - 1) * 0.9) * 2.2 * DEG : 0); }
      g.position.set(q.x, 0, q.z); on = prog(t, hit - 0.02, hit + 0.5); m.scroll(m.long ? glide(t - hit) : 0);
    } else {
      const a = tFan + (i - 1) * 0.12, k = S.spring(t - a, "heavy"); g.visible = t > a - 0.02 && k > 0.001; g.position.set(q.x * k, 0, lerp(-0.3, q.z, Math.min(1, k))); g.rotation.y = lerp(q.ry * -0.4, q.ry, k); if (lap) g.userData.lid.rotation.x = lerp(88, -16, E.cubicOut(prog(t, a, a + 0.9))) * DEG;
      on = prog(t, a + 0.3, a + 0.72); m.scroll(m.long ? (shots.length === 1 ? 0.3 * i : 0) + 0.10 * E.sineInOut(prog(t, a + 0.5, S.d + 1)) : 0);
    }
    m.wake(on); m.band(i ? lerp(-1.2, 1.4, E.sineInOut(prog(t, tFan + (i - 1) * 0.12 + 0.1, tFan + (i - 1) * 0.12 + 1.0))) : lerp(-1.1, 1.35, E.sineInOut(prog(t, hit - 1.05, hit + 0.2)))); m.refl(lerp(1, dark ? 0.16 : 0.10, E.cubicOut(on)));
  });
  const on = E.cubicOut(prog(t, hit - 0.02, hit + 0.55)), f = t > hit ? Math.exp(-(t - hit) * 4) : 0;
  S.light.gain = dark ? lerp(lerp(0.75, 1.15, E.sineInOut(prog(t, 0, hit - 0.1))), 0.85, on) : 1; S.light.rotate = lerp(-46, 30, E.sineInOut(prog(t, 0, hit + 0.5))) + 7 * prog(t, hit + 0.5, S.d);
  if (pool && dark) pool.copy(cc.copy(list[0].userData.m.mean).multiplyScalar((0.16 + 0.1 * f) * on));
} };

//@@ vault_open
const H = S.cue("hit", 3.25), k = Math.min(1, (H - 0.1) / 3.15), at = (x) => H + x * k, cy = 1.95;
const tW0 = at(-2.55), tW1 = at(-1.68), tP0 = at(-1.66), tP1 = at(-0.86), tS0 = at(-1.15), tS1 = H + 0.95, OPEN = P ? 92 : 84, PULL = 0.86;
const warm = S.hue(cfg.light || "#ffb45e", {}), steel = dark ? "#a9afb6" : "#cdd1d5";
S.rig("dark_stage", { key: { az: 177, el: 12.5, i: 7.5, c: warm, size: 1.6 }, dome: { i: dark ? 0.34 : 0.9, c: dark ? "#9fb4dd" : "#eef3fa" }, amb: dark ? 0.55 : 0.8, bloom: 0.10,
  env: dark ? {} : { top: new THREE.Color(0.35, 0.36, 0.38), hor: new THREE.Color(0.55, 0.55, 0.55) },
  boxes: [{ az: -16, el: 16, w: 40, h: 34, c: 7500, i: dark ? 1.5 : 2.2, fall: 1.2, soft: 0.3 }, { az: 0, el: 46, w: 76, h: 20, c: 6500, i: dark ? 5.5 : 5, fall: 0.5, soft: 0.05 }, { az: -58, el: 18, w: 22, h: 84, c: 9000, i: dark ? 5.5 : 5, fall: 0.5, soft: 0.05 }, { az: 60, el: 14, w: 9, h: 92, c: 12000, i: dark ? 7 : 5, fall: 0.3, soft: 0.03 }, { az: 20, el: -42, w: 60, h: 24, c: 3200, i: 0.7, fall: 0.8, soft: 0.2 }] });
S.ground("mirror", { color: dark ? "#1b1c1f" : "#b9b7b1", refl: dark ? 0.42 : 0.3, rough: 0.10, haze: 0, shade: [0.5, 0.7] });
S._shadowBox = new THREE.Box3(new THREE.Vector3(-5.2, 0, -1.2), new THREE.Vector3(5.2, 4.8, 6.5));

// ---- lamps that are not the sun of the vault: a soft spot on the door, the lamps inside
const spot = new THREE.SpotLight(cssC(dark ? "#dfe9ff" : "#ffffff"), dark ? 170 : 150, 0, 0.42, 0.95, 2); spot.position.set(-2.6, 6.4, 5.6); spot.target.position.set(0.1, cy - 0.1, 0); S.add(spot, spot.target);
const inside = [[0, 3.35, -3.2, 3.2], [-0.8, 3.0, -0.55, 7.5], [1.0, 1.3, -0.6, 3.5]].map(([x, y, z, i]) => { const l = new THREE.PointLight(warm, i, 0, 2); l.position.set(x, y, z); l.userData.i = i; S.add(l); return l; });
const leak = new THREE.PointLight(warm, 0, 0, 2); leak.position.set(0, cy, -0.75); S.add(leak);
function cssC(c) { return new THREE.Color(c); }

// ---- the wall: steel plates with grooves and rivets, a round hole
const plate = S.material({ color: dark ? "#4a4f57" : "#c9ccd0", metalness: 0.55, roughness: 0.46 }, { key: "mc-plate", pars: `${WEAR} vec4 mcP(vec2 p){ vec2 c = vec2(2.35, 1.56), q = p / c + vec2(0.5, 0.42); float row = floor(q.y); q.x += 0.5 * mod(row, 2.0); vec2 f = (fract(q) - 0.5) * c, e = c * 0.5 - abs(f); float g = min(e.x, e.y); vec2 rv = vec2(abs(e.x - 0.085), mod(f.y + 0.13, 0.26) - 0.13), rh = vec2(mod(f.x + 0.13, 0.26) - 0.13, abs(e.y - 0.085)); float r = e.x < e.y ? length(rv) : length(rh); return vec4(g, r, s3h3(vec3(floor(q), 3.0)).xy); }`,
  bump: "vec4 a = mcP(p.xy); return -0.02 * (1.0 - smoothstep(0.006, 0.016, a.x)) + 0.011 * sqrt(max(0.0, 1.0 - a.y * a.y / 0.00068)) + 0.002 * s3fbm(p * 2.0) + 0.0004 * s3n(p * 60.0) * s3fade(60.0);",
  color: "{ vec4 a = mcP(vS3P.xy); float q = s3wear(vS3P * 0.8); diffuseColor.rgb *= (0.84 + 0.26 * a.z) * (0.72 + 0.4 * q) * mix(0.25, 1.0, smoothstep(0.004, 0.022, a.x)) * (1.0 - 0.35 * (1.0 - smoothstep(0.026, 0.045, a.y))); float dr = max(0.0, s3n(vec3(vS3P.x * 7.0, vS3P.y * 0.6, 1.0))) * smoothstep(0.9, 0.1, fract(vS3P.y / 1.56 + 0.42)); diffuseColor.rgb *= 1.0 - 0.28 * dr; }", rough: "roughnessFactor *= 0.75 + 0.6 * s3wear(vS3P + 4.0);" });
const ws = new THREE.Shape([[-9, -cy - 0.6], [9, -cy - 0.6], [9, 9], [-9, 9]].map((q) => new THREE.Vector2(...q))), hole = new THREE.Path(); hole.absarc(0, 0, 1.6, 0, TAU, true); ws.holes.push(hole);
const wall = S.mesh(new THREE.ShapeGeometry(ws, 96), plate, { pos: [0, cy, 0] }); void wall; S.mesh(new THREE.ShapeGeometry(ws, 64), plate, { pos: [0, cy, -0.14] });
S.mesh(slab(18, 0.3, 0.16, 0.02, 0.012), plate, { pos: [0, 0.1, 0.06] });      // skirting: closes the joint between wall and floor

// ---- the frame: a stepped steel ring, twelve sockets, a crown of hexagon bolts
const fr = group(null, 0, cy, 0), sm = turned({ color: steel, rough: 0.27 }), smD = turned({ color: dark ? "#7d848d" : "#aab0b7", rough: 0.34 }), brass = turned({ color: "#d9a550", rough: 0.24 }), chrome = turned({ color: "#e3e7ea", rough: 0.1, wear: 0.5, aniso: 0.1 });
S.mesh(turnedSolid([[2.0, -0.02], [2.0, 0.13], [1.9, 0.17], [1.53, 0.17], [1.495, 0.13], [1.495, -0.16], [1.33, -0.16], [1.33, -0.44], [1.185, -0.44], [1.185, -1.0]], 0.014, 192), sm, { parent: fr });
const hex = loft(rrectHex(0.062), rounded([[0, 0], [0, 0.05], [-0.0615, 0.05]], 0.008, 3)); function rrectHex(r) { return Array.from({ length: 48 }, (_, i) => { const a = (i / 48) * TAU, f = ((a + PI / 6) % (PI / 3)) - PI / 6, q = r / Math.cos(f), m = Math.round(a / (PI / 3)) * PI / 3; return { x: Math.cos(a) * q, y: Math.sin(a) * q, nx: Math.cos(m), ny: Math.sin(m) }; }); }
S.mesh(merge(Array.from({ length: 24 }, (_, i) => { const a = ((i + 0.5) / 24) * TAU; return [hex, M4(Math.cos(a) * 1.875, Math.sin(a) * 1.875, 0.165, 0, 0, a * 3.7)]; })), smD, { parent: fr });
const lug = (len, w, h) => slab(len, w, h, 0.035, 0.018), socket = lug(0.27, 0.25, 0.23), ANG = Array.from({ length: 12 }, (_, i) => i * 30);
S.mesh(merge(ANG.map((d) => { const a = d * DEG; return [socket, M4(Math.cos(a) * 1.68, Math.sin(a) * 1.68, 0.27, 0, 0, a)]; })), brushed({ color: dark ? "#8d949c" : "#b6bcc2", rough: 0.3, dir: "x", detail: 0.5 }), { parent: fr });

// ---- the door on its carriage: two pistons push it out of the frame, then it turns on the post
const PX = -2.32, PZ = 0.42, carr = group(null, PX, cy, PZ), swing = group(carr), door = group(swing, -PX, 0, -PZ);
S.mesh(turnedSolid([[0.001, -0.8], [1.165, -0.8], [1.165, -0.44], [1.31, -0.44], [1.31, -0.16], [1.475, -0.16], [1.475, 0.13], [1.44, 0.165], [1.13, 0.165], [1.10, 0.10], [0.001, 0.10]], 0.016, 192), sm, { parent: door });
S.mesh(turnedSolid([[1.0, -0.86], [1.0, -0.79]], 0.01, 96), smD, { parent: door });
S.mesh(merge(ANG.map((d) => { const a = d * DEG; return [lug(0.25, 0.25, 0.23), M4(Math.cos(a) * 1.275, Math.sin(a) * 1.275, 0.265, 0, 0, a)]; })), brushed({ color: dark ? "#7f868f" : "#aeb4bb", rough: 0.32, dir: "x", detail: 0.5 }), { parent: door });
const post = S.mesh(cyl(0.15, 1.5, 48, 0.02), sm, { parent: carr }); post.rotation.x = PI / 2;
for (const s of [-1, 1]) {
  S.mesh(slab(1.02, 0.23, 0.22, 0.05, 0.03), brushed({ color: dark ? "#8d949c" : "#b6bcc2", rough: 0.3, detail: 0.5 }), { parent: swing, pos: [0.52, s * 0.385, -0.13] });
  const kn = S.mesh(cyl(0.225, 0.26, 56, 0.03), smD, { parent: swing, pos: [0, s * 0.385, 0] }); kn.rotation.x = PI / 2;
  S.mesh(cyl(0.085, 1.5, 40, 0.01), chrome, { parent: carr, pos: [0, s * 0.62, -0.78] }); S.mesh(turnedSolid([[0.19, 0], [0.19, 0.16], [0.09, 0.2]], 0.02, 56), smD, { pos: [PX, cy + s * 0.62, 0] });
}

// ---- the lock: wheel, scroll plate and bolts share one shaft. A roller on each bolt runs in the track of the plate; where the
// track steps inwards the bolt is pulled out of its socket, so turning the wheel frees them one after another
const R0 = 1.0, R1 = 0.645, STEP = [345, 372], track = (f) => lerp(R0, R1, smooth(STEP[0], STEP[1], f)), lock = group(door, 0, 0, 0);
S.mesh(turnedSolid([[1.075, 0.09], [1.075, 0.125], [0.30, 0.125]], 0.008, 160), turned({ color: dark ? "#6b7178" : "#9aa1a8", rough: 0.3 }), { parent: lock });
{ const strip = (off) => { const pts = [], n = 520, prof = [[-0.024, 0.12, -1, 0], [-0.024, 0.185, -0.7, 0.7], [-0.016, 0.194, 0, 1], [0.016, 0.194, 0, 1], [0.024, 0.185, 0.7, 0.7], [0.024, 0.12, 1, 0]], pos = [], nor = [], idx = []; void pts;
    for (let i = 0; i <= n; i++) { const f = -14 + (748 * i) / n, r = track(f) + off, a = f * DEG, c = Math.cos(a), s = Math.sin(a); for (const [dr, z, nr, nz] of prof) { pos.push(c * (r + dr), s * (r + dr), z); nor.push(c * nr, s * nr, nz); } }
    const m = prof.length; for (let i = 0; i < n; i++) for (const j of [0, 2, 4]) { const a = i * m + j, b = a + 1, c = a + m, d = c + 1; idx.push(a, c, b, b, c, d); }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(new Float32Array(pos.length / 3 * 2), 2)); g.setIndex(idx); return g; };
  const bm = brass.clone ? turned({ color: "#f2bd62", rough: 0.36, aniso: 0.3, three: { side: THREE.DoubleSide } }) : brass; S.mesh(merge([[strip(0.062)], [strip(-0.062)]]), bm, { parent: lock }); }
const rod = merge([[cyl(0.066, 0.76, 40, 0.014), M4(0.36, 0, 0, 0, PI / 2, 0)], [cyl(0.04, 0.15, 24, 0.006), M4(0, 0, -0.05)], [slab(0.13, 0.13, 0.09, 0.03, 0.012), M4(0, 0, 0.02)]]);
const bolts = ANG.map((d) => { const g = group(door); g.rotation.z = d * DEG; const m = S.mesh(rod, brushed({ color: "#e6e9ec", rough: 0.13, dir: "x", wear: 0.45, aniso: 0.08 }), { parent: g, pos: [R0, 0, 0.265] }); return m; });
const wheel = group(door, 0, 0, 0);
S.mesh(merge([[cyl(0.115, 0.5, 48, 0.012), M4(0, 0, 0.34)], [cyl(0.21, 0.11, 56, 0.02), M4(0, 0, 0.56)]]), sm, { parent: wheel });
S.mesh(merge(Array.from({ length: 5 }, (_, i) => { const a = (i / 5) * TAU + PI / 2; return [loft(circle(28), rounded([[0.046, 0], [0.034, 0.3], [0.03, 0.62]], 0.01, 3)), M4(Math.cos(a) * 0.17, Math.sin(a) * 0.17, 0.56, 0, 0, 0).multiply(new THREE.Matrix4().makeBasis(new THREE.Vector3(0, 0, 1), new THREE.Vector3(-Math.sin(a), Math.cos(a), 0), new THREE.Vector3(Math.cos(a), Math.sin(a), 0)))]; })), chrome, { parent: wheel });
S.mesh(new THREE.TorusGeometry(0.56, 0.038, 28, 160), chrome, { parent: wheel, pos: [0, 0, 0.56] });
S.mesh(merge(Array.from({ length: 5 }, (_, i) => { const a = (i / 5) * TAU + PI / 2; return [new THREE.SphereGeometry(0.072, 32, 24), M4(Math.cos(a) * 0.82, Math.sin(a) * 0.82, 0.56)]; })), S.mat.lacquer({ color: cfg.grip || "accent" }), { parent: wheel });
// the combination dial in the middle of the wheel, a hundred engraved marks
const dialT = texOf(canvas(1024, 1024, (g, w) => { g.fillStyle = "#101114"; g.fillRect(0, 0, w, w); g.translate(w / 2, w / 2); g.strokeStyle = "#f2efe6"; g.fillStyle = "#f2efe6"; g.textAlign = "center"; g.textBaseline = "middle"; g.font = "800 64px Inter, sans-serif"; for (let i = 0; i < 100; i++) { g.save(); g.rotate((i / 100) * TAU); const big = i % 10 === 0, mid = i % 5 === 0; g.lineWidth = big ? 9 : 5; g.beginPath(); g.moveTo(0, -w * 0.485); g.lineTo(0, -w * (big ? 0.42 : mid ? 0.44 : 0.455)); g.stroke(); if (big) g.fillText(String(i), 0, -w * 0.365); g.restore(); } }));
const dial = group(door, 0, 0, 0.62), dg = loft(circle(96), rounded([[0.235, -0.01], [0.235, 0.05], [0.215, 0.066], [0.001, 0.066]], 0.008, 4)); { const a = dg.attributes; for (let i = 0; i < a.uv.count; i++) a.uv.setXY(i, a.position.getX(i) / 0.45 + 0.5, a.position.getY(i) / 0.45 + 0.5); }
S.mesh(dg, S.material({ color: "#ffffff", roughness: 0.34, metalness: 0.1, map: dialT }, { key: "mc-dial", rough: "roughnessFactor *= 0.8 + 0.5 * s3fbm(vS3P * 9.0);" }), { parent: dial });
S.mesh(turnedSolid([[0.105, 0.06], [0.105, 0.17], [0.085, 0.19], [0.001, 0.19]], 0.01, 72), chrome, { parent: dial });
S.mesh(slab(0.022, 0.05, 0.02, 0.006, 0.003), S.mat.neon({ color: "accent", power: 2.2 }), { parent: door, pos: [0, 0.268, 0.63] });

// ---- behind the door: a warm strongroom, safe-deposit boxes on three sides, the number on the floor in the middle
const y0 = cy - 1.2, room = group(null, 0, y0, 0), hw = 2.15, hh = 2.75, zb = -4.7;
const far = (m) => { m.userData.noShadow = true; return m; };
far(S.mesh(new THREE.PlaneGeometry(hw * 2, 3.9).rotateX(-PI / 2), S.material({ color: "#6d5236", roughness: 0.22, metalness: 0.1 }, { key: "mc-vfl", color: "diffuseColor.rgb *= 0.9 + 0.25 * s3fbm(vS3P * 2.0);" }), { parent: room, pos: [0, 0, -2.85] }));
far(S.mesh(new THREE.PlaneGeometry(hw * 2, 3.9).rotateX(PI / 2), S.mat.concrete({ color: "#8a7458" }), { parent: room, pos: [0, hh, -2.85] }));
for (const x of [-0.95, 0.95]) far(S.mesh(slab(0.16, 3.2, 0.03, 0.05, 0.01).rotateX(PI / 2), S.mat.neon({ color: warm, power: 4.2 }), { parent: room, pos: [x, hh - 0.03, -2.8] }));
{ const bw = 0.43, bh = 0.275, box = S.rbox(bw - 0.022, bh - 0.022, 0.05, 0.012, 2), key1 = merge([[cyl(0.02, 0.02, 18, 0.004), M4(0.07, 0, 0.03)], [cyl(0.02, 0.02, 18, 0.004), M4(-0.07, 0, 0.03)], [slab(0.13, 0.05, 0.008, 0.008, 0.003), M4(0, 0.078, 0.028)]]), spots = [];
  for (let r = 0; r < 10; r++) { for (let c = 0; c < 10; c++) spots.push([(c - 4.5) * bw, (r + 0.5) * bh, zb, 0]); for (let c = 0; c < 9; c++) { spots.push([-hw, (r + 0.5) * bh, zb + 0.25 + (c + 0.5) * bw * 0.95, 1]); spots.push([hw, (r + 0.5) * bh, zb + 0.25 + (c + 0.5) * bw * 0.95, -1]); } }
  const rr = S.random(4), tone = spots.map(() => 0.78 + 0.34 * rr()), base = new THREE.Color(dark ? "#2e2822" : "#574b3d"), put = (i, o) => { const [x, y, z, sd] = spots[i]; o.pos.set(x, y0 + y, z); o.rot.set(0, sd * PI / 2, 0); };
  far(S.instances(box, S.material({ color: "#ffffff", metalness: 0.92, roughness: 0.34 }, { key: "mc-box" }), spots.length, (i, o) => { put(i, o); o.color = base.clone().multiplyScalar(tone[i] * (spots[i][3] ? 0.9 : 0.55)); })); far(S.instances(key1, S.material({ color: "#f3d79a", metalness: 1, roughness: 0.25 }, { key: "mc-key2" }), spots.length, put)); }
{ const back = S.material({ color: "#0d0a07", roughness: 0.9, metalness: 0 }, { key: "mc-back" }); far(S.mesh(new THREE.PlaneGeometry(hw * 2 + 0.2, hh + 0.1), back, { parent: room, pos: [0, hh / 2, zb - 0.03] })); for (const sd of [1, -1]) far(S.mesh(new THREE.PlaneGeometry(4.6, hh + 0.1).rotateY((sd * PI) / 2), back, { parent: room, pos: [-sd * (hw + 0.03), hh / 2, zb + 2.2] })); }      // behind the boxes: dark, no lamp shows through the gaps
const zt = -1.62, G = S.text(cfg.text, { size: 1, depth: 0.3, bevel: 0.05, segs: 10, tracking: 0.01 }), fitS = Math.min(2.06 / G.width, 1.3 / G.height), yt = Math.max(y0 + 0.12, cy - 0.06 - (G.height * fitS) / 2); G.scale.setScalar(fitS); G.position.set(0, yt + 0.002, zt); G.setMaterial(S.mat.gold({ detail: 1.2, rough: 0.2, color: "#ffd98c", three: { emissive: S.hue(warm, { l: 0.85, c: 0.115 }), emissiveIntensity: 0.3 } }));
const rims = [-1, 1].map((sx) => { const l = new THREE.SpotLight(cssC("#fff3df"), 0, 0, 0.75, 0.6, 2); l.position.set(sx * 1.25, yt + G.height * fitS + 0.75, zt - 0.85); l.target.position.set(sx * 0.25, yt + G.height * fitS * 0.55, zt); S.add(l, l.target); return l; });      // from behind and above: an edge of light round the letters
S.mesh(slab(Math.min(2.3, G.width * fitS + 0.24), yt - y0, 0.62, 0.02, 0.014), S.mat.marble({ color: "#1a1a1d", vein: "#a08a63", detail: 0.8 }), { pos: [0, (yt + y0) / 2, zt] });

// ---- air: dust in the light, a veil that brightens where the lens looks into the lamp
S.volumetric({ density: dark ? 0.075 : 0.05, power: 0, beam: false, noise: 0.5, height: 6, at: [0, cy, 0], from: 30, beam: 0.5, ambient: 0.5, color: dark ? "#141d2b" : "#8f959c", g: 0.55 });
const rd = S.random(9), ND = 420, dust = Array.from({ length: ND }, () => [(rd() - 0.5) * 2.6, 0.3 + rd() * 3.0, -1 + rd() * 6.5, rd() * 9, 0.3 + rd() * 0.7]);
const motes = S.points(ND, { kind: "glow", color: warm, size: 0.017, gain: 1.8, opacity: 0, pos: (i, o) => { o[0] = dust[i][0]; o[1] = dust[i][1]; o[2] = dust[i][2]; }, scale: (i) => dust[i][4] }), softM = softDust(motes);
const halo = S.mesh(new THREE.RingGeometry(0.9, 1.9, 128, 1), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uC: { value: warm.clone() }, uK: { value: 0 }, uR: { value: 1.3 } }, vertexShader: "varying vec2 vP; void main(){ vP = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
  fragmentShader: "uniform vec3 uC; uniform float uK, uR; varying vec2 vP; void main(){ float d = abs(length(vP) - uR), a = atan(vP.y, vP.x); float ray = 0.75 + 0.25 * sin(a * 23.0 + 1.3) * sin(a * 41.0); gl_FragColor = vec4(uC * uK * (exp(-d * d * 420.0) * 3.0 + exp(-d * 9.0) * 0.45 * ray), 1.0); }" }), { parent: fr, pos: [0, 0, 0.19], shadow: false }); halo.userData.noShadow = true;

// ---- camera: on the dial, back while the bolts let go, into the light at the end
S.frame(new THREE.Box3(new THREE.Vector3(-2.0, cy - 2.0, 0), new THREE.Vector3(2.0, cy + 2.0, 0.2)), { fill: P ? 0.985 : 0.6, fillH: P ? 0.8 : 0.9, y: P ? 905 : 520, x: P ? 0.5 : 0.56, el: P ? 3 : 4, az: 0, fov: P ? 33 : 30 });
const c0 = P ? 0.40 : 0.44, c2 = P ? 0.66 : 0.88; S.cam.dolly(1, { from: c0, to: c0 * 1.12, t0: 0, t1: tW0, ease: "sineInOut" }).dolly(1, { from: 1, to: 1 / (c0 * 1.12), t0: tW0 - 0.1, t1: at(-1.15), ease: "cubicInOut" }).dolly(1, { from: 1, to: c2, t0: H - 0.05, t1: S.d + 0.6, ease: "cubicOut" });
S.boost(tW0, tW1 + 0.2, 2); S.cam.orbit(1, { from: P ? -9 : -14, to: P ? 5 : 7, t0: 0, t1: S.d, ease: "sineInOut" }).pan([P ? 0 : 0.12, -0.42, 0], { t0: H - 0.1, t1: S.d, ease: "cubicInOut" });
const rot = (t) => 390 * E.sineInOut(prog(t, tW0, tW1)), when = (deg) => tW0 + (tW1 - tW0) * Math.acos(1 - 2 * clamp(deg / 390, 0, 1)) / PI;
ANG.forEach((d) => S.cam.shake(3.2, { t0: when(358 - d), decay: 22, freq: 17 + d * 0.01 })); S.cam.shake(7, { t0: tP0 + 0.06, decay: 7, freq: 9 }).shake(5, { t0: tS1 - 0.1, decay: 8, freq: 8 });
S.lens.blur = P ? 12 : 10; S.focus([0, cy, 0.4]);
const clicks = [at(-3.15), at(-2.92), at(-2.69)], turn = [-86, 128, -47];
return { update(u, t) {
  const r = rot(t), over = t > tW1 ? 7 * Math.exp(-(t - tW1) * 7) * Math.sin((t - tW1) * 19) : 0; lock.rotation.z = -(r + over * 0.3) * DEG; wheel.rotation.z = -(r + over) * DEG;
  bolts.forEach((m, i) => { m.position.x = track(ANG[i] + r + 0.0) ; });
  let da = 14; clicks.forEach((c, i) => { const q = prog(t, c, c + 0.17 * k + 0.03); da += turn[i] * E.cubicOut(q) + (q >= 1 ? 0 : 0); }); dial.rotation.z = da * DEG - wheel.rotation.z * 0 + (t > tW0 ? -r * DEG * 0 : 0);
  const pu = prog(t, tP0, tP1), pull = PULL * (pu < 1 ? E.cubicInOut(pu) : 1), sw = prog(t, tS0, tS1), ang = OPEN * E.cubicInOut(sw) + (t > tS1 ? -1.1 * Math.exp(-(t - tS1) * 3.2) * Math.sin((t - tS1) * 7) : 0);
  carr.position.z = PZ + pull; swing.rotation.y = -ang * DEG;
  const gap = smooth(0.02, 0.8, pull), open = E.sineOut(prog(ang, 4, 60)), f = t > H - 0.12 ? Math.exp(-Math.max(0, t - H) * 2.6) * smooth(H - 0.12, H + 0.04, t) : 0;
  leak.intensity = 9 * gap * (1 - 0.75 * open); halo.material.uniforms.uK.value = 1.15 * Math.sin(Math.min(1, gap * 1.15) * PI * 0.5) * (1 - prog(ang, 3, 26)); halo.material.uniforms.uR.value = 1.475;
  inside.forEach((l) => { l.intensity = l.userData.i * (0.2 + 0.8 * Math.max(gap * 0.5, open)); });
  rims.forEach((l) => { l.intensity = 34 * open; }); S.air.power = (dark ? 0.85 : 0.6) * (0.25 * gap + 0.75 * open) * lerp(1, 0.05, smooth(H + 0.1, H + 1.0, t)) + 2.2 * f; G.chars[0].material.emissiveIntensity = 0.18 + 0.5 * smooth(H - 0.1, H + 0.9, t); S.look.exposure = 1 + 0.16 * f; S.look.bloom = 0.09 + 0.12 * f; motes.material.uniforms.uOp.value = open;
  const A = motes.geometry.attributes.position; motes.visible = open > 0; { for (let i = 0; i < ND; i++) { const q = dust[i]; A.setXYZ(i, q[0] + 0.25 * S.noise3(q[3], t * 0.16, 1), q[1] + 0.2 * S.noise3(q[3], t * 0.13, 5) + 0.03 * t, q[2] + 0.3 * S.noise3(q[3], t * 0.15, 9) + 0.12 * (t - H)); } A.needsUpdate = true; }
  S.lens.focus = [0, cy, lerp(0.45, zt, smooth(H - 0.2, H + 0.7, t))]; softM();
} };

//@@ gear_train
const n = cfg.gears.length, go = S.cue("go", 1.0), hit = S.cue("hit", 2.2), sign = cfg.sense;
const brassC = "#dcae5c", steelC = "#c3c8cd", pals = { brass: [brassC, 0.25], steel: [steelC, 0.22], copper: ["#e39a72", 0.25], dark: ["#6d747d", 0.3], gold: ["#ffcf72", 0.18] };
S.rig("dark_stage", { key: { az: -38, el: 44, i: dark ? 3.4 : 3.6, c: 4300, size: 5 }, dome: { i: dark ? 0.35 : 0.95, c: dark ? "#9db4e0" : "#eef3fb" }, amb: dark ? 0.5 : 0.85, bloom: 0.06, env: dark ? {} : { top: new THREE.Color(0.4, 0.41, 0.43), hor: new THREE.Color(0.6, 0.6, 0.6) },
  boxes: [{ az: -34, el: 34, w: 40, h: 26, c: 5600, i: dark ? 5.5 : 5, fall: 0.6, soft: 0.06 }, { az: 42, el: 52, w: 16, h: 60, c: 7500, i: dark ? 4.5 : 4, fall: 0.4, soft: 0.04 }, { az: -14, el: 6, w: 24, h: 34, c: 5000, i: dark ? 4.6 : 4.5, fall: 0.8, soft: 0.16 }, { az: 20, el: 14, w: 9, h: 26, c: 7500, i: dark ? 2.6 : 3, fall: 0.7, soft: 0.12 }, { az: 0, el: -34, w: 60, h: 20, c: 6500, i: dark ? 1.2 : 2, fall: 1.0, soft: 0.2 }, { az: 150, el: 26, w: 50, h: 20, c: 9000, i: dark ? 4 : 3, fall: 0.5, soft: 0.06 }, { az: -100, el: 16, w: 16, h: 70, c: 5000, i: 4, fall: 0.4, soft: 0.05 }] });
S.ground(false); { const l = new THREE.SpotLight(new THREE.Color("#ffd9a8"), dark ? 46 : 30, 0, 0.36, 1, 2); l.position.set(-2.4, 3.6, 5.2); l.target.position.set(P ? -0.1 : -0.3, P ? 0.2 : 0, 0); S.add(l, l.target); }

// ---- the train: one module for all, centre distance = sum of the pitch radii, a zigzag that keeps the others apart
const Z = cfg.gears.map((g) => g.z), sum = Z.reduce((a, b) => a + b, 0), lay = (m, a) => { const c = [[0, 0]]; for (let i = 1; i < n; i++) { const d = (m * (Z[i - 1] + Z[i])) / 2, f = (P ? -90 : 0) + (i % 2 ? 1 : -1) * a * (P ? 1 : -1); c.push([c[i - 1][0] + d * Math.cos(f * DEG), c[i - 1][1] + d * Math.sin(f * DEG)]); } return c; };
const free = (c, m) => c.every((p, i) => c.every((q, j) => j < i + 2 || Math.hypot(p[0] - q[0], p[1] - q[1]) > (m * (Z[i] + Z[j])) / 2 + 2.6 * m));
const TOP = cfg.top ? cfg.top + (P ? 22 : 6) : P ? 230 : 100, BOT = cfg.note ? (P ? 1216 : 880) : P ? 1400 : 990, AW = P ? 2.7 : 4.9, AH = ((BOT - TOP) / (P ? 1064 : 1728)) * AW;
const box = (c, m) => { const r = Z.map((z) => (m * z) / 2 + m); return [Math.min(...c.map((q, i) => q[0] - r[i])), Math.max(...c.map((q, i) => q[0] + r[i])), Math.min(...c.map((q, i) => q[1] - r[i])), Math.max(...c.map((q, i) => q[1] + r[i]))]; };
const size = (a) => { const b = box(lay(1, a), 1); return Math.min(AW / (b[1] - b[0]), AH / (b[3] - b[2])); }, names = cfg.gears.map((g) => (g.label ? S.text(g.label, { size: P ? 0.205 : 0.19, depth: 0.035, bevel: 0.008, tracking: 0.05, pivot: "center", segs: 4 }) : null)), counts = cfg.gears.map((g) => (g.label && g.show ? S.text(g.show, { size: P ? 0.31 : 0.285, depth: 0.045, bevel: 0.009, tracking: 0.01, pivot: "center", segs: 6 }) : null)), WD = counts.some(Boolean) ? 0.42 : 0.36, wide = names.map((G, i) => (G ? G.width + (counts[i] ? counts[i].width + 0.1 : 0) : 0)), PS = n < 4 ? 1 : n === 4 ? 0.88 : n === 5 ? 0.78 : 0.7, armL = names.map((G, i) => (G ? Math.max(wide[i] + 0.62, 0.9) * PS : 0));      // the more wheels, the smaller the plates
// how steep the zigzag stands and to which side every name plate points: the largest wheels for which no plate lies on another
const lapX = (a, b, c, d) => Math.max(0, Math.min(b, d) - Math.max(a, c)), plan = (a, kk) => { const k = size(a) * kk, b = box(lay(k, a), k), at0 = lay(k, a).map(([x, y]) => [x - (b[0] + b[1]) / 2, y - (b[2] + b[3]) / 2]), lim = P ? 1.29 : 2.5, hy = (WD / 2 + 0.02) * PS; let best = null;
  for (let bits = 0; bits < 1 << n; bits++) { const sd = at0.map((_, i) => ((bits >> i) & 1 ? -1 : 1)); if (sd.some((v, i) => !armL[i] && v < 0)) continue;
    const ext = at0.map((q, i) => { const r = (k * Z[i]) / 2 + k; return [Math.min(q[0] - r, sd[i] < 0 ? q[0] - armL[i] : 9), Math.max(q[0] + r, sd[i] > 0 ? q[0] + armL[i] : -9)]; }), xa = Math.min(...ext.map((e) => e[0])), xb = Math.max(...ext.map((e) => e[1])), dx = -(xa + xb) / 2, at = at0.map(([x, y]) => [x + dx, y]);      // wheels and plates together stand in the middle
    const x = at.map((q, i) => [q[0] + Math.min(-0.14 * sd[i], sd[i] * armL[i]), q[0] + Math.max(-0.14 * sd[i], sd[i] * armL[i])]); let bad = P && sd[0] > 0 ? 0.03 : 0; bad += 2.5 * Math.max(0, (xb - xa) / 2 - lim);
    at.forEach((q, i) => { if (!armL[i]) return; at.forEach((w, j) => { if (j === i || !armL[j]) return; const r = (k * Z[j]) / 2; if (j > i) bad += 5 * lapX(x[i][0] - 0.04, x[i][1] + 0.04, x[j][0], x[j][1]) * lapX(q[1] - hy, q[1] + hy, w[1] - hy, w[1] + hy); bad += (0.03 * lapX(x[i][0], x[i][1], w[0] - r, w[0] + r) * lapX(q[1] - 0.18, q[1] + 0.18, w[1] - r, w[1] + r)) / (r * r); }); });
    const v = k / (1 + 6 * bad); if (!best || v > best.v * 1.0001) best = { v, m: k, C: at, side: sd }; } return best; };
const LAY = Array.from({ length: 36 }, (_, i) => i * 2).filter((a) => free(lay(1, a), 1)).concat([0]).flatMap((a) => [1, 0.92, 0.84, 0.76, 0.68].map((q) => plan(a, q))).reduce((a, b) => (b.v > a.v * 1.002 ? b : a)), m = LAY.m, C = LAY.C, R = Z.map((z) => (m * z) / 2);
const pitch = PI * m, play = 0.13 * pitch, TH = clamp(m * 2.4, 0.16, 0.26);

// ---- the plate everything is screwed to: overlapping turned spots (perlage), a milled pocket under every wheel
const wells = Array.from({ length: 6 }, (_, i) => new THREE.Vector3(...(i < n ? [C[i][0], C[i][1], R[i] + m * 1.7] : [0, 0, -9])));
const main = S.material({ color: dark ? "#6a717b" : "#dcdfe2", metalness: 1, roughness: 0.3 }, { key: "mc-main", uniforms: { uW: wells }, pars: `${WEAR} uniform vec3 uW[6]; float mcWell(vec2 p){ float d = 9.0; for (int i = 0; i < 6; i++) d = min(d, length(p - uW[i].xy) - uW[i].z); return d; }
  vec2 mcRib(vec2 p){ vec2 d = vec2(0.5, 0.866); float x = dot(p, d) / 0.27; return vec2(fract(x) - 0.5, dot(p, vec2(-d.y, d.x))); }`,
  color: "{ vec2 k = mcRib(vS3P.xy); float w = mcWell(vS3P.xy); diffuseColor.rgb *= (1.0 + 0.10 * s3n(vec3(k.x * 60.0, k.y * 0.8, floor(dot(vS3P.xy, vec2(0.5, 0.866)) / 0.27))) * s3fade(170.0)) * mix(1.0, 0.5, smoothstep(0.0, -0.02, w)) * mix(0.72, 1.0, smoothstep(0.5, 0.485, abs(k.x))) * (0.84 + 0.26 * s3wear(vS3P)); }",
  bump: "float w = mcWell(p.xy); return 0.03 * smoothstep(-0.012, 0.012, w);",
  normal: `{ vec2 k = mcRib(vS3P.xy); float w = mcWell(vS3P.xy), on = step(-0.012, w); vec3 b = normalize(normalMatrix * vec3(-0.866, 0.5, 0.0)), t = normalize(normalMatrix * vec3(0.5, 0.866, 0.0)); float r1 = fract(0.5 + s3i * 0.618034), z = (r1 < 0.5 ? sqrt(2.0 * r1) - 1.0 : 1.0 - sqrt(2.0 - 2.0 * r1)) * 1.6; normal = normalize(normal + t * (on * k.x * 0.10 + z * 0.13 * min(1.0, 0.35 + 0.16 * s3cnt)) + b * 0.0); }` });      // broad polished ribs, each one hollow, so that light travels across them
const plate = S.mesh(new THREE.PlaneGeometry(16, 16), main); plate.castShadow = false; plate.visible = !S.transparent;      // a transparent export keeps the wheels and their name plates: no wall, no wall screws, no dust, no lit air
const seed = S.random(5), blued = S.material({ color: "#2b4da8", metalness: 1, roughness: 0.16 }, { key: "mc-blue", color: "diffuseColor.rgb *= 0.8 + 0.5 * s3wear(vS3P * 2.0);", pars: WEAR }), ruby = S.material({ color: "#c0142f", roughness: 0.06, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.02, emissive: "#5a0412", emissiveIntensity: 0.5 }, { key: "mc-ruby" }), polished = turned({ color: "#e4e7ea", rough: 0.1, wear: 0.4, aniso: 0.06 });

// ---- the wheels: rim, spokes with round windows, a turned collar, a steel arbor in a ruby bearing
const wheels = cfg.gears.map((g, i) => {
  const [col, ro] = pals[g.material] || pals[i % 2 ? "steel" : "brass"], r = R[i], z = Z[i], ax = group(null, C[i][0], C[i][1], 0.12), w = group(ax), rimIn = r - m * 2.9, hub = clamp(r * 0.27, 0.12, 0.3), sp = r > 0.62 ? 6 : r > 0.42 ? 5 : 0, holes = [];
  if (sp && rimIn - hub > 0.12) for (let k = 0; k < sp; k++) { const a = (k / sp) * TAU, hw = 0.062 + 0.02 * r; holes.push(sector(hub, rimIn, a + Math.asin(hw / hub) * 0.55, a + TAU / sp - Math.asin(hw / hub) * 0.55, Math.min(0.05, (rimIn - hub) * 0.2))); }
  const mat = turned({ color: col, rough: ro, detail: 0.7, wear: 0.7, aniso: 0.3 });
  S.mesh(plateSolid(involute(z, m, play), holes, 0, TH, clamp(m * 0.09, 0.005, 0.012)), mat, { parent: w });
  S.mesh(turnedSolid([[rimIn + m * 0.75, TH - 0.002], [rimIn + m * 0.75, TH + 0.012], [rimIn + m * 0.25, TH + 0.012], [rimIn + m * 0.25, TH - 0.002]], 0.004, 128), mat, { parent: w });
  S.mesh(turnedSolid([[hub * 0.9, 0], [hub * 0.9, TH + 0.05], [hub * 0.62, TH + 0.07], [hub * 0.3, TH + 0.07]], 0.01, 72), turned({ color: "#d2d6da", rough: 0.16, wear: 0.5, aniso: 0.12 }), { parent: w });
  S.mesh(cyl(Math.max(0.045, hub * 0.3), TH + 0.42, 40, 0.01), polished, { parent: w, pos: [0, 0, TH / 2 + 0.03] });
  // a painted mark on the rim: the eye can count the turns
  const mk = S.mesh(cyl(Math.max(0.02, m * 0.36), 0.012, 28, 0.003), S.mat.lacquer({ color: "accent" }), { parent: w, pos: [rimIn + m * 1.25, 0, TH + 0.004] }); mk.castShadow = false;
  return { ax, w, r, z, hub }; });

// ---- bridges: an arm over every wheel holds the upper bearing and carries the name in raised letters
const countM = S.material({ color: S.hue(T.accent, { l: 0.7 }), roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.06, emissive: S.hue(T.accent, { l: 0.68 }), emissiveIntensity: 0.62 }, { key: "mc-count" });      // the number: accent colour, larger than the word
const arms = cfg.gears.map((g, i) => {
  if (!g.label) return null; const G = names[i];
  const len = armL[i] / PS, wd = WD, a = group(null, C[i][0], C[i][1], 0.12 + TH + 0.17), s = LAY.side[i]; a.scale.setScalar(PS);
  const arm = rrect(len + wd * 0.5, wd, wd / 2 - 0.004, 12).map((q) => ({ ...q, x: q.x + s * (len / 2 - wd * 0.12) }));
  S.mesh(plateSolid(arm, [], 0, 0.085, 0.022), S.material({ color: dark ? "#23262b" : "#2c3036", metalness: 0.85, roughness: 0.36 }, { key: "mc-arm", pars: WEAR, rough: "roughnessFactor *= 0.8 + 0.5 * s3wear(vS3P * 2.0);" }), { parent: a });
  S.mesh(turnedSolid([[0.105, 0.08], [0.105, 0.108], [0.062, 0.112], [0.05, 0.09]], 0.006, 56), turned({ color: brassC, rough: 0.2 }), { parent: a }); S.mesh(loft(circle(40), rounded([[0.06, 0.08], [0.052, 0.112], [0.02, 0.1], [0.001, 0.1]], 0.008, 4)), ruby, { parent: a });
  const ex = s * (len - wd * 0.12); S.mesh(screwGeo(0.075), blued, { parent: a, pos: [ex, 0, 0.082] }); S.mesh(new THREE.BoxGeometry(0.128, 0.017, 0.004), S.material({ color: "#0a0d18", roughness: 0.6 }, { key: "mc-slot" }), { parent: a, pos: [ex, 0, 0.114], rot: [0, 0, 0.5 + i], shadow: false });
  const N = counts[i], mid = s * (0.16 + (len - 0.26) / 2) * 0.98, x0 = mid - wide[i] / 2; a.add(G); G.position.set(x0 + G.width / 2, -G.height / 2, 0.1); if (N) { a.add(N); N.position.set(x0 + wide[i] - N.width / 2, -N.height / 2, 0.1); N.setMaterial(countM); } G.setMaterial(S.mat.gold({ rough: 0.2, color: "#ffe0a0", detail: 0.4, three: { emissive: "#ffcf80", emissiveIntensity: 0.22 } }));
  return a; });
const lampM = S.mat.neon({ color: "accent", power: 0.2 }), L = n - 1; S.mesh(new THREE.TorusGeometry(Math.max(0.15, wheels[L].hub * 1.02), 0.018, 20, 96), lampM, { parent: wheels[L].ax, pos: [0, 0, TH + 0.075] });

// ---- mesh: tooth into gap along every line of centres. s = way along the pitch line, the same for all; each pair first closes its play
const th0 = [0.3]; for (let i = 1; i < n; i++) { const b = Math.atan2(C[i][1] - C[i - 1][1], C[i][0] - C[i - 1][0]); th0.push(b + PI - (0.5 * pitch - (b - th0[i - 1]) * R[i - 1]) / R[i]); }
const need = play * (n - 1), T1 = Math.max(0.25, hit - go), acc = (2 * need) / (T1 * T1), vmax = Math.max(0.55, Math.min(1.15, TAU * R[0] * 0.3)), way = (t) => { const q = Math.max(0, t - go); if (!need) return 0.5 * 1.2 * q * q; if (q <= T1) return 0.5 * acc * q * q; const v0 = acc * T1, w = q - T1, tau = 0.9; return need + vmax * w - (vmax - v0) * tau * (1 - Math.exp(-w / tau)); };
// ---- the start: a flywheel already spinning on the first shaft drops onto the wheel (friction clutch), slips for a moment and hands over its momentum
const G0 = wheels[0], rimIn0 = R[0] - m * 2.9, fr = Math.max(Math.min(rimIn0, G0.hub * 1.5), lerp(G0.hub, rimIn0, 0.7)), fin = G0.hub * 1.16, fw = clamp(fr * 0.13, 0.05, 0.1), fly = group(G0.ax), W0 = 5.2, SLIP = 0.17;
{ const hs = [circle(56, G0.hub * 0.96).map((q) => ({ ...q, nx: q.nx, ny: q.ny }))]; if (fr - fw - fin > 0.1) for (let k = 0; k < 3; k++) { const a0 = (k / 3) * TAU, hw = 0.05 + 0.03 * fr; hs.push(sector(fin, fr - fw, a0 + Math.asin(hw / fin) * 0.6, a0 + TAU / 3 - Math.asin(hw / fin) * 0.6, 0.03, 16)); }
  S.mesh(plateSolid(circle(160, fr), hs, 0, 0.05, 0.01), turned({ color: "#aeb6c2", rough: 0.16, wear: 0.4, aniso: 0.2 }), { parent: fly });
  for (let k = 0; k < 3; k++) { const a0 = (k / 3) * TAU, q = fr - fw * 0.5; S.mesh(cyl(fw * 0.3, 0.014, 28, 0.003), S.mat.lacquer({ color: "accent" }), { parent: fly, pos: [q * Math.cos(a0), q * Math.sin(a0), 0.05], shadow: false }); } }
const flyAt = (t) => { const q = t - go; return q <= 0 ? W0 * q : W0 * SLIP * (1 - Math.exp(-q / SLIP)) + way(t) / R[0]; };
const span = new THREE.Box3(new THREE.Vector3(-AW / 2, -AH / 2, 0), new THREE.Vector3(AW / 2, AH / 2, 0.4));
S.frame(span, { fill: P ? 0.985 : 0.9, fillH: (BOT - TOP) / S.H, y: (TOP + BOT) / 2, el: P ? 13 : 11, az: 0, fov: P ? 28 : 26 });
// the camera rides with the motion: over the first wheel, along the train, then up to see all of it
const z0 = P ? 0.83 : 0.66, tEnd = hit + 0.25; S.cam.orbit(1, { from: P ? -19 : -22, to: P ? 9 : 13, ease: "sineInOut" }).crane(1, { from: 16, to: -5, t0: 0, t1: S.d, ease: "sineInOut" });
S.cam.dolly(1, { from: z0, to: z0, t1: 0.01 }).dolly(1, { from: 1, to: 1 / z0, t0: tEnd - 0.35, t1: Math.min(S.d - 0.1, tEnd + 1.15), ease: "cubicInOut" }).dolly(1, { from: 1, to: 0.955, t0: tEnd + 0.8, t1: S.d + 0.5, ease: "sineInOut" });
const pts = C.map(([x, y], i) => new THREE.Vector3(x + LAY.side[i] * armL[i] * (P ? 0.44 : 0.3), y * (P ? 0.12 : 0.35), 0)), ride = new THREE.CatmullRomCurve3(pts.length > 1 ? pts : [pts[0], pts[0].clone().add(new THREE.Vector3(0.01, 0, 0))], false, "centripetal");
S.cam._ride = 0; S._tracks.push((p, t) => { const e = E.sineInOut(prog(t, go - 0.1, hit)), out = E.cubicInOut(prog(t, tEnd - 0.35, tEnd + 1.15)), q = ride.getPoint(clamp(e, 0, 1)); p.target.addScaledVector(q, 1 - out); });
// ---- screws in the plate: drawn by lot, kept only where they never pass behind a line of text while the camera moves
const px = S.W / (P ? 1080 : 1920), rows = P ? [[190, cfg.top ? cfg.top + 16 : 0, 0, cfg.tw + 20, 0], [1220, 1326, 90, 990, hit], [1376, 1470, 150, 930, 0], [1430, 1530, 0, 760, 0]] : [[36, 84, 0, 560, 0], [84, cfg.top ? cfg.top + 12 : 0, 0, cfg.tw + 20, 0], [884, 952, 420, 1500, hit], [960, 1040, 420, 1500, 0], [1000, 1070, 0, 900, 0]], seen = Array.from({ length: Math.ceil(S.d * 5) + 1 }, (_, i) => Math.min(S.d, i / 5));      // rows of text: y from, y to, x from, x to, since when
const spots = []; { const all = []; for (let i = 0; i < 700; i++) { const x = (seed() - 0.5) * (P ? 5.4 : 9.4), y = (seed() - 0.5) * (P ? 9.6 : 6.4); if (C.some((q, j) => Math.hypot(q[0] - x, q[1] - y) < R[j] + m * 1.7 + 0.16)) continue; all.push({ x, y, a: seed() * PI, ok: true }); }
  const q = new THREE.Vector3(), ed = new THREE.Vector3(); for (const t of seen) { S._camera(t); for (const w of all) { if (!w.ok) continue; const s0 = S.project(q.set(w.x, w.y, 0.02)), r0 = Math.abs(S.project(ed.set(w.x, w.y + 0.13, 0.02)).y - s0.y) / px + 14, y0 = s0.y / px, x0 = s0.x / px; if (x0 < -r0 || x0 > (P ? 1080 : 1920) + r0) continue; if (rows.some(([a, b, l, r, from]) => t >= from && y0 + r0 > a && y0 - r0 < b && x0 + r0 > l && x0 - r0 < r)) w.ok = false; } }
  for (const w of all) { const e = S.project(q.set(w.x, w.y, 0.02)); w.end = e.x > 0 && e.x < S.W && e.y > 0 && e.y < S.H; }
  for (const w of all.filter((v) => v.end).concat(all.filter((v) => !v.end))) if (w.ok && spots.length < 18 && !spots.some((v) => Math.hypot(v.x - w.x, v.y - w.y) < 0.75)) spots.push(w); }
if (spots.length && !S.transparent) { const r = 0.085; S.mesh(merge(spots.map(({ x, y }) => [turnedSolid([[r * 1.45, 0.001], [r * 1.45, 0.016], [r * 1.02, 0.02], [r * 1.02, 0.004]], 0.004, 40), M4(x, y, 0)])), polished); S.mesh(merge(spots.map(({ x, y }) => [screwGeo(r), M4(x, y, 0)])), blued); S.mesh(merge(spots.map(({ x, y, a }) => [new THREE.BoxGeometry(r * 1.7, r * 0.22, 0.004), M4(x, y, r * 0.42 + 0.0005, 0, 0, a)])), S.material({ color: "#0a0d18", roughness: 0.6 }, { key: "mc-slot" }), { shadow: false }); }
S.lens.blur = P ? 15 : 12;
if (!S.transparent) S.volumetric({ density: 0.02, power: dark ? 0.7 : 0.3, noise: 0.5, height: 3, ambient: 0.0, beam: 1.4 });
const rd = S.random(8), motes = S.points(150, { kind: "glow", color: "#ffe3b8", size: 0.012, gain: 0.9, opacity: 0.8, pos: (i, o) => { o[0] = (rd() - 0.5) * 4.4; o[1] = (rd() - 0.5) * 5; o[2] = 0.7 + rd() * 1.8; } }), mp = Float32Array.from(motes.geometry.attributes.position.array), softM = softDust(motes); motes.visible = !S.transparent;
S.cam.shake(2.4, { t0: hit, decay: 9, freq: 11 }); S.grade({ vignette: dark ? 0.42 : 0.2 });
return { update(u, t) {
  const s1 = way(t); wheels.forEach((g, i) => { const s = Math.max(0, s1 - i * play), k = Math.max(0, t - hit), wob = 0; g.w.rotation.z = th0[i] + sign * (i % 2 ? -1 : 1) * ((s + (i * play) / 2) / g.r) + wob * k; });
  fly.rotation.z = 0.4 + sign * flyAt(t); fly.position.z = TH + 0.012 + 0.075 * (1 - E.sineIn(prog(t, go - 0.14, go)));
  const f = t > hit ? Math.exp(-(t - hit) * 3) : 0; lampM.emissiveIntensity = t > hit - 0.02 ? 1.6 + 3.4 * f : 0.12;
  S.light.rotate = lerp(-22, 9, u); S.look.exposure = 1.08 + 0.05 * f + 0.42 * E.cubicInOut(prog(t, tEnd - 0.35, tEnd + 1.15));
  const A = motes.geometry.attributes.position; for (let i = 0; i < 150; i++) A.setXYZ(i, mp[i * 3] + 0.2 * S.noise3(i, t * 0.14, 2), mp[i * 3 + 1] + 0.2 * S.noise3(i, t * 0.12, 7) - 0.02 * t, mp[i * 3 + 2] + 0.1 * S.noise3(i, t * 0.1, 4)); A.needsUpdate = true;
  const e = E.sineInOut(prog(t, go - 0.1, hit)), q = ride.getPoint(clamp(e, 0, 1)), out = E.cubicInOut(prog(t, tEnd - 0.35, tEnd + 1.15)); S.lens.focus = [q.x * (1 - out), q.y * (1 - out), 0.32]; softM();
} };

//@@ number_wheels
const n = cfg.n, hit = S.cue("hit", 2.8), from = cfg.from, to = cfg.to, go = S.cue("go", 0.35), up = to >= from;
S.rig(dark ? "dark_stage" : "product", { key: { az: -32, el: 40, i: dark ? 2.6 : 3.2, c: 4300, size: 6 }, dome: { i: dark ? 0.4 : 1.0, c: dark ? "#a9bde6" : "#eef3fb" }, amb: dark ? 0.5 : 0.85, bloom: 0.05, env: dark ? {} : { top: new THREE.Color(0.4, 0.41, 0.43), hor: new THREE.Color(0.55, 0.55, 0.56) },
  boxes: [{ az: 0, el: 33, w: 120, h: 9, c: 5600, i: dark ? 7.5 : 6, fall: 0.15, soft: 0.04 }, { az: 0, el: 66, w: 120, h: 16, c: 6500, i: dark ? 3.2 : 4, fall: 0.3, soft: 0.05 }, { az: -6, el: -3, w: 64, h: 24, c: 5200, i: dark ? 1.15 : 1.3, fall: 0.9, soft: 0.3 }, { az: 0, el: -24, w: 70, h: 16, c: 5200, i: dark ? 0.95 : 0.8, fall: 0.5, soft: 0.25 }, { az: 0, el: -44, w: 110, h: 12, c: dark ? "accent" : 5000, i: dark ? 1.6 : 1.6, fall: 0.4, soft: 0.08 }, { az: -72, el: 14, w: 18, h: 80, c: 7500, i: 5, fall: 0.4, soft: 0.05 }, { az: 78, el: 12, w: 12, h: 80, c: 5000, i: 4, fall: 0.4, soft: 0.05 }].map((b) => (b.c === "accent" ? { ...b, c: S.hue(T.accent, { l: 0.8 }) } : b)) });
S.ground("mirror", dark ? { color: "#17181b", refl: 0.35, rough: 0.12, shade: [0.5, 0.7], y: 0 } : { refl: 0.26, rough: 0.14, y: 0 });

// ---- size: one digit cell = 1 unit high on the drum. Few wheels are wide, many are narrow; the window shows a little more than two cells
const cell = 1, RR = (10 * cell) / TAU, gapX = 0.13, W1 = clamp((P ? 2.75 : 5.4) / n - gapX, 0.58, 0.98), stepX = W1 + gapX, total = n * stepX - gapX, cyy = 1.86, X0 = (i) => -total / 2 + W1 / 2 + i * stepX, WIN = 1.24;
// the ten figures as one strip of outlines: filled paint in a recess
const strip = canvas(256, 2560, (g, w, h) => { g.fillStyle = "#000"; g.fillRect(0, 0, w, h); g.fillStyle = "#fff"; const ch = h / 10, s0 = S.glyphShapes("0"), ys = s0.flatMap((q) => q.points.map((v) => v.y)), lo = Math.min(...ys), hi = Math.max(...ys);
  for (let d = 0; d < 10; d++) { const sh = S.glyphShapes(String(d)), xs = sh.flatMap((q) => q.points.map((v) => v.x)), a = Math.min(...xs), b = Math.max(...xs), k = (ch * 0.80) / (hi - lo), kx = Math.min(k, (w * 0.84) / (b - a)) * 1.0, cx = w / 2, cy = ch * (9 - d) + ch / 2; g.beginPath(); for (const q of sh) { q.points.forEach((v, i) => { const x = cx + (v.x - (a + b) / 2) * kx * Math.min(1, cell / W1 * 1.0) , y = cy - (v.y - (lo + hi) / 2) * k; i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.closePath(); } g.fill("nonzero"); } });
const digT = texOf(strip, false); digT.wrapT = THREE.RepeatWrapping; digT.anisotropy = 16;
const drumMat = () => S.material({ color: dark ? "#c9ced4" : "#e6e8ea", metalness: 1, roughness: 0.3 }, { key: "mc-drum", uniforms: { tD: digT, uB: 0, uInk: S.flat(dark ? cfg.ink || "#0c0d10" : cfg.ink || "#14161a"), uW: W1 },
  pars: `${WEAR} uniform sampler2D tD; uniform float uB, uW; uniform vec3 uInk; vec2 mcUv(vec3 p){ return vec2(p.x / uW + 0.5, atan(p.y, p.z) / 6.2831853); } float mcInk(vec3 p, float lod){ vec2 u = mcUv(p); float a = 0.0; if (uB < 0.003) return textureLod(tD, u, lod).r; for (int i = 0; i < 14; i++) a += textureLod(tD, u + vec2(0.0, ((float(i) + 0.5) / 14.0 - 0.5) * uB), 2.0).r; return a / 14.0; } float mcCyl(){ return step(0.5, 1.0 - abs(vS3O.x)); }
  float mcBr(vec3 p){ float a = atan(p.y, p.z); return s3n(vec3(p.x * 120.0, cos(a) * 0.7, sin(a) * 0.7)) * s3fade(120.0) + 0.6 * s3n(vec3(p.x * 44.0, cos(a) * 0.6, sin(a) * 0.6 + 4.0)) * s3fade(44.0); }`,
  color: `float ink = 0.0; { vec2 dx = vec2(fwidth(vS3P.x), 0.0); float lod = max(0.0, log2(dx.x / uW * 256.0)); ink = mcInk(vS3P, lod) * mcCyl(); ink = uB < 0.003 ? smoothstep(0.35, 0.65, ink) : ink; diffuseColor.rgb *= (1.0 + 0.09 * mcBr(vS3P)) * (0.84 + 0.24 * s3wear(vS3P)); diffuseColor.rgb = mix(diffuseColor.rgb, uInk, ink); }`,
  out: `outgoingLight *= mix(${dark ? "0.30" : "0.27"}, ${dark ? "1.25" : "1.06"}, smoothstep(${(cell * 0.60).toFixed(3)}, ${(cell * 0.47).toFixed(3)}, abs(vS3W.y - ${cyy.toFixed(3)})));`,      // the row that counts stands in full light
  rough: "roughnessFactor = mix(roughnessFactor * (0.75 + 0.55 * s3wear(vS3P + 5.0)), 0.32, ink); metalnessFactor = mix(metalnessFactor, 0.0, ink);",
  bump: "if (uB > 0.003 || abs(vS3O.x) > 0.5) return 0.0; return -0.011 * smoothstep(0.15, 0.85, textureLod(tD, mcUv(p), 1.6).r);",
  normal: jit("vec3(0.0, -vS3P.z, vS3P.y)", 0.16) });
const drumGeo = turnedSolid([[RR * 0.5, -W1 / 2], [RR, -W1 / 2, 0.03], [RR, W1 / 2, 0.03], [RR * 0.5, W1 / 2]], 0.03, 220).applyMatrix4(new THREE.Matrix4().makeBasis(new THREE.Vector3(0, 0, -1), new THREE.Vector3(0, 1, 0), new THREE.Vector3(1, 0, 0)));

// ---- the carry: every wheel has a ring of 20 teeth on its right side; the wheel to its right has one pair of teeth on its left side.
// Once per turn that pair takes the little pinion with it for one figure, and the pinion moves the higher wheel by exactly one tenth
const steelM = turned({ color: "#aeb5bc", rough: 0.26 }), axisX = new THREE.Matrix4().makeBasis(new THREE.Vector3(0, 0, -1), new THREE.Vector3(0, 1, 0), new THREE.Vector3(1, 0, 0));
const mT = (2 * RR * 0.93) / 20 / 1.0, ringG = plateSolid(involute(20, mT * 0.5 * 2 * 0.5, 0.02), [], -0.022, 0.022, 0.006).applyMatrix4(axisX);
const pinZ = 8, mm = mT * 0.5, rp = (mm * pinZ) / 2, rr = (mm * 20) / 2, pinG = plateSolid(involute(pinZ, mm, 0.02), [], -0.05, 0.05, 0.008).applyMatrix4(axisX); void rp; void rr;

// ---- wheels
const drums = Array.from({ length: n }, (_, i) => { const g = group(null, X0(i), cyy, 0), m = drumMat(); S.mesh(drumGeo, m, { parent: g }); g.userData.m = m.userData.s3.uniforms;
  S.mesh(turnedSolid([[RR * 0.955, W1 / 2 + 0.012], [RR * 0.955, W1 / 2 + 0.05], [RR * 0.6, W1 / 2 + 0.05]], 0.008, 120).applyMatrix4(axisX), steelM, { parent: g }); void ringG;
  S.mesh(merge(Array.from({ length: 20 }, (_, k) => { const a = (k / 20) * TAU; return [new THREE.CylinderGeometry(0.03, 0.03, 0.05, 16), new THREE.Matrix4().makeRotationX(a).multiply(M4(W1 / 2 + 0.07, 0, RR * 0.9, 0, 0, PI / 2))]; })), steelM, { parent: g }); return g; });
// pinions sit in front below the window, between two wheels
const pa = -48 * DEG, pr = RR * 0.9 + 0.13, pins = Array.from({ length: n - 1 }, (_, i) => { const g = group(null, X0(i) + stepX / 2, cyy + Math.sin(pa) * pr, Math.cos(pa) * pr); S.mesh(pinG, turned({ color: "#dcae5c", rough: 0.24 }), { parent: g }); return g; });

// ---- the cage: brass cheeks, two bars with the window between them, screws; commas and the point stand in the gaps
const cage = turned({ color: "#d3a24f", rough: 0.27, wear: 1 }), bars = brushed({ color: "#d9ab58", rough: 0.26, dir: "x", detail: 0.6 }), CW = total / 2 + 0.26, zf = RR + 0.10;
const cheek = rrect(2.55, cyy + RR * 0.93, 0.42, 12).map((q) => ({ ...q, y: q.y + (cyy + RR * 0.93) / 2 - cyy })); for (const sx of [-1, 1]) S.mesh(plateSolid(cheek, [], -0.09, 0.09, 0.025), cage, { pos: [sx * CW, cyy, 0], rot: [0, PI / 2, 0] });
const bar = (y0, y1, z, dd, key) => S.mesh(slab(CW * 2 - 0.12, y1 - y0, dd, 0.05, 0.028), key || bars, { pos: [0, (y0 + y1) / 2, z] });
bar(cyy + WIN, cyy + WIN + 0.36, zf + 0.04, 0.16); bar(cyy - WIN - 0.5, cyy - WIN, zf + 0.04, 0.16); bar(0.0, 0.17, 0.55, 2.3, S.material({ color: dark ? "#26292e" : "#3a3f46", roughness: 0.4, metalness: 0.8 }, { key: "mc-foot", pars: WEAR, rough: "roughnessFactor *= 0.8 + 0.5 * s3wear(vS3P);" }));
const blue = S.material({ color: "#2b4da8", metalness: 1, roughness: 0.18 }, { key: "mc-blue2" }), scr = []; for (const sx of [-1, 1]) for (const y of [cyy + WIN + 0.18, cyy - WIN - 0.25]) scr.push([sx * (CW - 0.24), y]);
S.mesh(merge(scr.map(([x, y]) => [screwGeo(0.09), M4(x, y, zf + 0.115)])), blue); S.mesh(merge(scr.map(([x, y], i) => [new THREE.BoxGeometry(0.15, 0.02, 0.004), M4(x, y, zf + 0.115 + 0.039, 0, 0, 0.4 + i * 1.3)])), S.material({ color: "#0a0d18", roughness: 0.6 }, { key: "mc-slot" }), { shadow: false });
if (cfg.unit) { const U = S.text(cfg.unit, { size: 0.36, depth: 0.04, bevel: 0.01, tracking: 0.12, segs: 4 }); U.position.set(0, cyy - WIN - 0.25 - U.height / 2, zf + 0.135); U.setMaterial(S.material({ color: "#fff4dc", roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.05, emissive: "#fff0d0", emissiveIntensity: 0.3 }, { key: "mc-lac" })); }
// two posts close the window left and right; an accent pointer on each shows the row that counts
const px0 = total / 2 + 0.15; for (const sx of [-1, 1]) { S.mesh(slab(0.17, WIN * 2 + 0.1, 0.14, 0.03, 0.02), bars, { pos: [sx * px0, cyy, zf + 0.03] });
  const tri = [[0.0, 0.15], [-0.25, 0], [0.0, -0.15]].map(([x, y]) => ({ x: -sx * -x, y })); if (sx < 0) tri.reverse(); S.mesh(new THREE.ExtrudeGeometry(new THREE.Shape(tri.map((q) => new THREE.Vector2(q.x, q.y))), { depth: 0.05, bevelEnabled: true, bevelThickness: 0.014, bevelSize: 0.014, bevelSegments: 4 }), S.material({ color: "accent", roughness: 0.22, clearcoat: 1, clearcoatRoughness: 0.04, emissive: "accent", emissiveIntensity: 0.3 }, { key: "mc-ptr" }), { pos: [sx * (px0 + 0.03), cyy, zf + 0.115] }); }
const sepM = S.mat.lacquer({ color: "accent" }); for (const [i, ch] of cfg.seps) { const x = X0(i) + stepX / 2, g = ch === "." ? cyl(0.075, 0.04, 32, 0.01) : merge([[cyl(0.068, 0.04, 32, 0.01), M4()], [slab(0.05, 0.16, 0.04, 0.02, 0.008), M4(0.02, -0.085, 0, 0, 0, -0.3)]]); S.mesh(g, sepM, { pos: [x, cyy - 0.40, RR + 0.03] }); }
S.mesh(merge(drums.slice(0, -1).map((_, i) => [slab(0.05, WIN * 2 + 0.3, 0.03, 0.02, 0.008), M4(X0(i) + stepX / 2, cyy, RR * 0.93)])), bars);

// ---- value over time: a pull, a long run-down by friction, the last figure falls into place on the cue.
// wheel 0 follows the value; a higher wheel only moves while the one below it passes from 9 to 0
const D = Math.abs(to - from), one = Math.min(1, D), body = D - one, TR = Math.max(0.3, hit - 0.34 - go), pw = clamp(1.6 + Math.log10(Math.max(1, body)) * 0.72, 1.6, 4.6), run = (t) => { const x = prog(t, go, go + TR), a = 0.16; const g = (q) => (q < a ? (q * q) / (2 * a) : q - a / 2); const e = 1 - Math.pow(1 - clamp(g(x) / g(1), 0, 1), pw); return body * e; };
const speed = (t) => (run(t + 0.004) - run(t - 0.004)) / 0.008, detent = (v, sp) => { const k = 1 - smooth(14, 34, Math.abs(sp)), i = Math.floor(v + 1e-9), f = v - i; return i + lerp(f, smooth(0.42, 1, f), k); };
const last = (t) => { const x = prog(t, hit - 0.16, hit), k = x * x * x; return t < hit ? k : 1 + 0.075 * Math.exp(-(t - hit) * 16) * Math.sin((t - hit) * 46); };
const wheelAt = (v) => { const out = []; let c = v; for (let i = 0; i < n; i++) { out.push(c); const b = Math.floor(c / 10 + 1e-9), f = c - b * 10; c = b + clamp(f - 9, 0, 1); } return out; };      // lowest first, in figures; nobody turns without the carry
const val = (t) => { const v = detent(run(t), speed(t)) + (one ? one * last(t) : 0); return up ? from + v : from - v; };
// far behind, out of focus: the gears that drive the shaft
const far = [[-1.9, 3.1, 1.55, 34], [1.35, 1.2, 1.2, 26]].map(([x, y, r, z], i) => { const w = group(null, x * (P ? 0.8 : 1.6), y, -2.6 - 0.5 * i), a = (k) => (k / 5) * TAU, G = plateSolid(involute(z, (2 * r) / z), Array.from({ length: 5 }, (_, k) => sector(0.32, r * 0.78, a(k) + 0.16, a(k + 1) - 0.16, 0.06)), 0, 0.24, 0.012); S.mesh(G, turned({ color: i ? "#c9ced3" : "#dcae5c", rough: 0.28, detail: 1.4 }), { parent: w }); return w; });
const TOP = cfg.top ? cfg.top + (P ? 40 : 24) : P ? 260 : 130;
S.frame(new THREE.Box3(new THREE.Vector3(-CW - 0.09, 0, 0), new THREE.Vector3(CW + 0.09, cyy + RR * 0.95, RR)), { fill: P ? 0.95 : 0.86, fillH: P ? (1350 - TOP) / 1920 : (925 - TOP) / 1080, y: P ? (TOP + 1350) / 2 : (TOP + 925) / 2, el: 5, az: 0, fov: P ? 27 : 24 });
const cl = P ? 0.62 : 0.72, xl = X0(n - 1), side = P ? 0.75 : 0.5, low = P ? 0.3 : 0.4; S.cam.dolly(1, { from: cl, to: cl, t1: 0.01 }).dolly(1, { from: 1, to: 1 / cl, t0: go + 0.1, t1: go + 1.35, ease: "cubicInOut" }).dolly(1, { from: 1, to: P ? 0.93 : 0.965, t0: go + 1.2, t1: S.d, ease: "sineInOut" });      // the bar with the unit always ends above the caption
S.cam.orbit(1, { from: 24, to: -6, ease: "sineOut" }).crane(1, { from: -2, to: 4, ease: "sineInOut" }).pan([xl * side, -low, 0.6], { t0: 0, t1: 0.01 }).pan([-xl * side, low, -0.6], { t0: go + 0.1, t1: go + 1.4, ease: "cubicInOut" }); S.cam.shake(3.4, { t0: hit, decay: 13, freq: 15 });
S.lens.blur = P ? 13 : 11; S.focus([xl * 0.6, cyy, RR]); S.boost(hit - 0.2, hit + 0.15, 2); S.grade({ vignette: dark ? 0.35 : 0.15 });
return { update(u, t) {
  const v = val(t), w = wheelAt(v), sp = Math.abs(speed(t)) + (t > hit - 0.16 && t < hit ? 0.0001 : 0), sh = S.shutter / S.fps / Math.max(4, 8);
  drums.forEach((g, i) => { const k = n - 1 - i; g.rotation.x = (w[k] / 10) * TAU + PI * 0.1; g.userData.m.uB.value = Math.min(1, (sp / Math.pow(10, k) / 10) * sh * (k ? 1 : 1)); if (k && sp > 400 * Math.pow(10, k - 1)) g.userData.m.uB.value = Math.min(1, (sp / Math.pow(10, k + 1)) * sh * 4); });
  pins.forEach((g, i) => { const k = n - 2 - i; g.rotation.x = -(w[k + 1] / 10) * TAU * (20 / pinZ) + 0.2; });
  far.forEach((g, i) => { g.rotation.z = (i ? -1 : 1) * (run(t) / Math.max(1, body)) * (i ? 3.1 : 2.4) + t * (i ? -0.06 : 0.05); }); S.light.rotate = lerp(-14, 12, u); S.lens.focus = [lerp(xl * 0.6, 0, smooth(go, go + 1.3, t)), cyy, RR];
} };

//@@ cube_solve
const hit = S.cue("hit", 3.6), M = cfg.moves, go = S.cue("go", 0.45);
S.rig("auto", dark ? { key: { az: -36, el: 46, i: 2.2, c: 5200, size: 5 }, boxes: [{ az: -50, el: 34, w: 46, h: 40, c: 5600, i: 2.4, fall: 0.7, soft: 0.08 }, { az: 118, el: 16, w: 12, h: 74, c: 7500, i: 4, fall: 0.4, soft: 0.05 }, { az: 180, el: 58, w: 84, h: 16, c: 5600, i: 4, fall: 0.4, soft: 0.05 }, { az: 24, el: 10, w: 40, h: 40, c: 6500, i: 0.5, fall: 1.1, soft: 0.3 }] } : { boxes: [{ az: 4, el: 0, w: 84, h: 50, flag: 0.5, soft: 0.45 }, { az: -50, el: 40, w: 50, h: 40, c: 5600, i: 2.6, fall: 0.7, soft: 0.08 }, { az: 118, el: 18, w: 14, h: 76, c: 7500, i: 3, fall: 0.4, soft: 0.05 }, { az: 180, el: 60, w: 90, h: 18, c: 6500, i: 3.4, fall: 0.4, soft: 0.05 }] });
S.ground("mirror", dark ? { refl: 0.34, rough: 0.10 } : { refl: 0.24, rough: 0.14 });
// ---- 27 pieces around a core; a piece knows where it stands (integer cell) and how it is turned (matrix)
const q3 = [-1, 0, 1], cells = []; for (const x of q3) for (const y of q3) for (const z of q3) if (x || y || z) cells.push([x, y, z]);
const SZ = 0.64, body = S.rbox(SZ * 0.985, SZ * 0.985, SZ * 0.985, SZ * 0.10, 5), black = S.material({ color: "#101114", roughness: 0.34, metalness: 0, clearcoat: 0.5, clearcoatRoughness: 0.2 }, { key: "mc-cube", bump: "return 0.00012 * s3n(p * 70.0) * s3fade(70.0);", pars: WEAR, rough: "roughnessFactor *= 0.7 + 0.7 * s3wear(vS3P * 1.4);" });
const all = group(null, 0, 0, 0), rig0 = group(all), pieces = cells.map((c) => { const g = group(rig0); g.matrixAutoUpdate = false; S.mesh(body, black, { parent: g }); return { g, home: c }; });
const core = S.mesh(new THREE.SphereGeometry(SZ * 1.05, 48, 32), black, { parent: rig0 }); void core;

// ---- the finished faces: a picture per face, cut into nine stickers
const col = cfg.colors, faceTex = {}, faceDefs = { F: [[0, 0, 1], [1, 0, 0], [0, 1, 0]], R: [[1, 0, 0], [0, 0, -1], [0, 1, 0]], U: [[0, 1, 0], [1, 0, 0], [0, 0, -1]], L: [[-1, 0, 0], [0, 0, 1], [0, 1, 0]], B: [[0, 0, -1], [-1, 0, 0], [0, 1, 0]], D: [[0, -1, 0], [1, 0, 0], [0, 0, 1]] };
const css = (c) => "#" + c.getHexString(THREE.SRGBColorSpace);
function paint(txt, bg, fg) { return canvas(1536, 1536, (g, w) => { g.fillStyle = bg; g.fillRect(0, 0, w, w); if (!txt) return; g.fillStyle = fg; const ch = [...txt], nine = ch.length === 9, rows = nine ? [ch.slice(0, 3), ch.slice(3, 6), ch.slice(6)] : ch.length <= 3 || /^[\d.,%+-]+$/.test(txt) ? [ch] : ch.length === 4 ? [ch.slice(0, 2), ch.slice(2)] : [ch.slice(0, 3), ch.slice(3)];
  rows.forEach((r, i) => { const sh = S.glyphShapes(r.join("")), P2 = sh.flatMap((q) => q.points), x0 = Math.min(...P2.map((v) => v.x)), x1 = Math.max(...P2.map((v) => v.x)), y0 = Math.min(...P2.map((v) => v.y)), y1 = Math.max(...P2.map((v) => v.y)), H = w / rows.length;
    if (nine) r.forEach((c, j) => { const s1 = S.glyphShapes(c), Q = s1.flatMap((q) => q.points), a0 = Math.min(...Q.map((v) => v.x)), a1 = Math.max(...Q.map((v) => v.x)), b0 = Math.min(...Q.map((v) => v.y)), b1 = Math.max(...Q.map((v) => v.y)), k = Math.min((w / 3) * 0.66 / (a1 - a0), (w / 3) * 0.66 / (b1 - b0)); g.beginPath(); for (const q of s1) { q.points.forEach((v, m) => { const X = (j + 0.5) * w / 3 + (v.x - (a0 + a1) / 2) * k, Y = (i + 0.5) * w / 3 - (v.y - (b0 + b1) / 2) * k; m ? g.lineTo(X, Y) : g.moveTo(X, Y); }); g.closePath(); } g.fill("nonzero"); });
    else { const kx = (w * 0.86) / (x1 - x0), ky = (H * (rows.length > 1 ? 0.8 : 0.84)) / (y1 - y0), k = Math.min(kx, ky), sy = Math.min(ky, k * (/[^\x00-\x7f]/.test(txt) ? 1.62 : 2.2)); g.beginPath(); for (const q of sh) { q.points.forEach((v, m) => { const X = w / 2 + (v.x - (x0 + x1) / 2) * k, Y = (i + 0.5) * H - (v.y - (y0 + y1) / 2) * sy; m ? g.lineTo(X, Y) : g.moveTo(X, Y); }); g.closePath(); } g.fill("nonzero"); } }); }); }
const sweep = { value: -9 }, st = SZ * 0.84, stickG = loft(rrect(st, st, SZ * 0.13, 10), rounded([[0, 0], [0, 0.017], [-0.02, 0.017]], 0.006, 4), { top: true });
for (const [f, [N, X, Y]] of Object.entries(faceDefs)) {
  const c = col[f], tx = texOf(paint(cfg.faces[f] || "", c[0], c[1])), nv = new THREE.Vector3(...N), xv = new THREE.Vector3(...X), yv = new THREE.Vector3(...Y); faceTex[f] = tx;
  const m = S.material({ color: "#ffffff", map: tx, roughness: 0.38, clearcoat: 0.3, clearcoatRoughness: 0.2, emissive: "#ffffff", emissiveMap: tx, emissiveIntensity: dark ? 0.10 : 0.2 }, { key: "mc-stick", uniforms: { uSw: sweep }, pars: `${WEAR} uniform float uSw;`, post: "{ float q = vS3W.x * 0.8 + vS3W.y * 0.6 - vS3W.z * 0.3 - uSw; totalSpecular += vec3(1.0, 0.96, 0.9) * (0.55 * exp(-q * q * 26.0) + 0.35 * exp(-(q - 0.42) * (q - 0.42) * 160.0)); }", rough: "roughnessFactor *= 0.9 + 0.2 * s3wear(vS3P * 2.0);" });
  for (const p of pieces) { const v = new THREE.Vector3(...p.home); if (v.dot(nv) < 0.5) continue; const g = stickG.clone(), a = g.attributes, cx = v.dot(xv), cy = v.dot(yv), uv = new Float32Array(a.position.count * 2); for (let i = 0; i < a.position.count; i++) { uv[i * 2] = (cx + 1.5 + a.position.getX(i) / SZ) / 3; uv[i * 2 + 1] = (cy + 1.5 + a.position.getY(i) / SZ) / 3; } g.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
    const q = S.mesh(g, m, { parent: p.g }); q.matrixAutoUpdate = false; q.matrix.makeBasis(xv, yv, nv).setPosition(nv.clone().multiplyScalar(SZ * 0.4925 - 0.002)); q.castShadow = false; } }

// ---- turns. The scramble is the solution played backwards, so every state in between is a state of a real cube
const AX = { x: new THREE.Vector3(1, 0, 0), y: new THREE.Vector3(0, 1, 0), z: new THREE.Vector3(0, 0, 1) }, R90 = (ax, k) => new THREE.Matrix4().makeRotationAxis(AX[ax], (k * PI) / 2);
const pos = pieces.map((p) => new THREE.Vector3(...p.home)), rotM = pieces.map(() => new THREE.Matrix4()), hist = pieces.map(() => []);      // walk backwards from the solved cube
const snap3 = (v) => v.set(Math.round(v.x), Math.round(v.y), Math.round(v.z));
for (let j = M.length - 1; j >= 0; j--) { const [ax, lay, k] = M[j], inv = R90(ax, -k); pieces.forEach((p, i) => { if (Math.round(pos[i][ax]) !== lay) return; snap3(pos[i].applyMatrix4(inv)); rotM[i].premultiply(inv); hist[i].unshift(j); }); }
const start = pieces.map((p, i) => rotM[i].clone().setPosition(pos[i].clone().multiplyScalar(SZ)));
// ---- hands: bursts of quick turns, short looks in between; a turn starts while the one before it still closes
const rnd = S.random(3), dur = M.map(([, , k]) => (Math.abs(k) === 2 ? 1.45 : 1) * (0.85 + 0.35 * rnd())), rest = M.map((_, j) => (j && j % 5 === 0 ? 1.1 + 0.9 * rnd() : -0.14)), tot = dur.reduce((a, b) => a + b, 0) + rest.reduce((a, b) => a + b, 0) + 0.9, k1 = (hit - go) / tot, T0 = []; { let c = go; M.forEach((_, j) => { c += rest[j] * k1 + (j === M.length - 1 ? 0.9 * k1 : 0); T0.push(c); c += dur[j] * k1; }); }
const T1 = M.map((_, j) => T0[j] + dur[j] * k1), turnA = (j, t) => { const u = prog(t, T0[j], T1[j]), e = u < 1 ? E.sineInOut(Math.pow(u, 0.9)) : 1 + 0.022 * Math.exp(-(t - T1[j]) * 26) * Math.sin((t - T1[j]) * 60); return M[j][2] * (PI / 2) * e; };
const tmp = new THREE.Matrix4(), H0 = SZ * 1.5;
const low = P ? Math.max(0, cfg.top - 340) : 0, SK = 1 - low / 933;      // a title of two lines pushes the cube down a little
S.frame(new THREE.Box3(new THREE.Vector3(-1.32, -1.32, -1.32), new THREE.Vector3(1.32, 1.32, 1.32)).translate(new THREE.Vector3(0, 1.72, 0)), { fill: P ? 0.97 * SK : 0.62, fillH: P ? 0.66 * SK : 0.84, y: P ? 850 + (cfg.top ? 40 : 0) + low / 2 : 560 + (cfg.top ? 16 : 0), el: 8, az: 0, fov: P ? 27 : 24 });
S.cam.dolly(1, { from: P ? 0.95 : 0.88, to: 1, t0: 0, t1: go + (hit - go) * 0.5, ease: "sineInOut" }).dolly(1, { from: 1, to: 0.95, t0: hit - 0.1, t1: hit + 1.4, ease: "cubicInOut" }); S.cam.shake(3, { t0: hit, decay: 14, freq: 14 }); S.lens.blur = P ? 10 : 8; S.boost(go, hit + 0.1, 1.5);
const yaw = (t) => { const a = lerp(-34, -47, E.sineInOut(prog(t, 0, hit))) + 26 * (E.sineInOut(prog(t, go + (hit - go) * 0.28, go + (hit - go) * 0.46)) - E.sineInOut(prog(t, go + (hit - go) * 0.62, go + (hit - go) * 0.8))); return lerp(a, -22, E.cubicInOut(prog(t, hit - 0.05, hit + 0.85))) + 9 * E.sineInOut(prog(t, hit + 0.7, S.d + 0.6)); };
return { update(u, t) {
  let kx = 0, ky = 0, kz = 0;
  pieces.forEach((p, i) => { const m = p.g.matrix.copy(start[i]); for (const j of hist[i]) { if (t <= T0[j]) break; tmp.makeRotationAxis(AX[M[j][0]], turnA(j, t)); m.premultiply(tmp); } });
  M.forEach(([ax, lay, k], j) => { const v = t > T0[j] ? Math.sin(PI * prog(t, T0[j], T1[j])) * Math.sign(k) * (j === M.length - 1 ? 1.6 : 1) : 0, r = -v * 0.045; if (ax === "x") kx += r; else if (ax === "y") ky += r; else kz += r; void lay; });      // the whole cube gives a little against every turn
  const land = t > hit ? Math.exp(-(t - hit) * 7) * Math.sin((t - hit) * 26) : 0;
  all.position.set(0, 1.72 + 0.03 * Math.sin(t * 1.7) - 0.03 * land, 0); all.rotation.order = "YXZ"; all.rotation.set(lerp(25, 14, E.cubicInOut(prog(t, hit - 0.05, hit + 0.85))) * DEG + kx, yaw(t) * DEG + ky, kz + 0.02 * land);
  sweep.value = t < hit + 0.15 ? -9 : -1.3 + ((t - hit - 0.15) % 2.2) * 2.9; S.light.rotate = lerp(-20, 6, E.sineInOut(prog(t, 0, hit))) + 10 * E.sineInOut(prog(t, hit - 0.1, hit + 1.3)); S.light.gain = 1 + (t > hit ? 0.16 * Math.exp(-(t - hit) * 4) : 0); S.lens.focus = [0, 1.72, 0.9];
} };

//@@ prism_split
const hit = S.cue("hit", 1.4), parts = cfg.parts, n = parts.length, go = S.cue("go", 0.15);
const strips = [{ az: -58, el: 20, w: 7, h: 70, c: 7500, i: 5, fall: 0.4, soft: 0.05 }, { az: 74, el: 18, w: 5, h: 80, c: 9000, i: 4.5, fall: 0.4, soft: 0.05 }, { az: 180, el: 26, w: 90, h: 7, c: 6500, i: 5, fall: 0.3, soft: 0.05 }, { az: 0, el: 78, w: 60, h: 14, c: 8000, i: 2.4, fall: 0.7, soft: 0.2 }, { az: -16, el: 24, w: 56, h: 44, c: 6500, i: 1.25, fall: 1.2, soft: 0.35 }];      // narrow strips only: a wide lamp in front would burn out in the glass
S.rig("auto", dark ? { key: { az: 150, el: 56, i: 0.8, c: 7500, size: 5 }, bloom: 0.08, boxes: strips, dome: { i: 0.35 } } : { boxes: [{ az: -46, el: 38, w: 60, h: 46, c: 5600, i: 1.7, fall: 0.8, soft: 0.2 }, { az: 60, el: 20, w: 17, h: 82, c: 7500, i: 2.4, fall: 0.35, soft: 0.03 }, { az: 180, el: 60, w: 96, h: 20, c: 6500, i: 3, fall: 0.3, soft: 0.04 }], key: { az: 150, el: 50, i: 1.7, size: 7 }, bloom: 0.0, addBoxes: [{ az: 80, el: 10, w: 26, h: 90, flag: 0.9, soft: 0.1 }, { az: -100, el: 10, w: 26, h: 90, flag: 0.9, soft: 0.1 }] });
S.ground("mirror", dark ? { refl: 0.16, rough: 0.16, pool: 0.05 } : { refl: 0.12, rough: 0.2, shade: [0.4, 0.55] });

// ---- the plan on the table, in (u along the fan, v towards the base of the prism). Symmetric passage through an equilateral prism:
// the ray inside runs parallel to the base, the whole turn is 39°; the width of the spectrum is drawn wide enough to be read
const DEV = 39 * DEG, U = P ? [0, 1] : [1, 0], Vv = P ? [1, 0] : [0, 1], W = (u, v) => new THREE.Vector2(U[0] * u + Vv[0] * v, U[1] * u + Vv[1] * v), a = P ? 1.62 : 1.5, HP = P ? 0.78 : 0.8, be = -DEV / 2, C = P ? [-1.35, -0.06] : [-1.55, -0.16];
const loc = (x, y) => W(C[0] + x * Math.cos(be) - y * Math.sin(be), C[1] + x * Math.sin(be) + y * Math.cos(be)), tri = [loc(-a / 2, a / (2 * Math.sqrt(3))), loc(a / 2, a / (2 * Math.sqrt(3))), loc(0, -a / Math.sqrt(3))];
const Ein = tri[0].clone().lerp(tri[2], 0.52), Xc = tri[1].clone().lerp(tri[2], 0.50), half = a * (P ? 0.41 : 0.2), along = tri[2].clone().sub(tri[1]).normalize(), nR = new THREE.Vector2(along.y, -along.x); if (nR.dot(W(1, 0)) < 0) nR.negate();
const FAN = (P ? 17 : 50) * DEG, O = Xc.clone().sub(W(1, 0).multiplyScalar((half * 0.86) / Math.tan(FAN / 2))), dirIn = W(Math.cos(-DEV), Math.sin(-DEV)), R0 = (half * 0.86) / Math.tan(FAN / 2), LEN = R0 + (P ? 5 : 3.1), G0 = P ? 0.018 : 0.026;
// ---- bands: angle = share, in spectral order (red bends least, violet most)
const total = parts.reduce((x, q) => x + q.value, 0), GAP = G0 * (n - 1), usable = FAN - GAP; let f0 = -FAN / 2; const bands = parts.map((q) => { const w = (usable * q.value) / total, b = [f0, f0 + w]; f0 += w + G0; return b; });
const spec = [[0.62, 0.235, 27], [0.72, 0.19, 55], [0.88, 0.18, 98], [0.76, 0.21, 146], [0.80, 0.13, 205], [0.60, 0.21, 258], [0.52, 0.24, 300]], pick = { 2: [0, 5], 3: [0, 3, 5], 4: [0, 2, 3, 5], 5: [0, 1, 2, 3, 5], 6: [0, 1, 2, 3, 5, 6], 7: [0, 1, 2, 3, 4, 5, 6] }[n], hx = (l, c, h) => S.hue(S.hue("#ff0000", {}), { l, c, shift: h - 29.2 }), cols = pick.map((k) => hx(...spec[k])), ramp = spec.map((q) => hx(...q));
const V3 = (c) => new THREE.Vector3(c.r, c.g, c.b), pad = (list, k) => Array.from({ length: k }, (_, i) => list[Math.min(i, list.length - 1)]);
// where the names stand: in 9:16 on the bands themselves (the light makes room for them), in 16:9 behind the end of the fan
const deep = P && n > 2, rowR = (i) => (P ? R0 + (deep ? ((n - 1 - i) % 2 ? 0.62 : 1.24) : 0.9) : LEN + 0.10), SN = P ? (n > 5 ? 84 : n > 3 ? 100 : 124) : n > 5 ? 60 : n > 3 ? 84 : 116, SL = P ? 56 : n > 5 ? 36 : 44, wv = Math.max(...parts.map((q) => emW(q.show))), wl = Math.max(...parts.map((q) => emW(q.label))), row = 32 + wv * SN + wl * SL, stack = !P && n < 5 && row > 330, KT = P || stack ? 1 : Math.min(1, 330 / row), SZN = SN * KT, SZL = Math.max(34, SL * KT);      // 16:9: value and name side by side, or one above the other when they are long and there is room
// one colour strip for the whole fan, redrawn when it changes; floor light and a marched layer of lit haze over it
const TN = 1024, strip1 = new Uint8Array(TN * 8), tFan = S.own(new THREE.DataTexture(strip1, TN, 2, THREE.RGBAFormat)); tFan.magFilter = tFan.minFilter = THREE.LinearFilter; tFan.colorSpace = THREE.NoColorSpace;
const rgbR = ramp.map((c) => V3(dark ? c : S.flat(c))), rgbC = cols.map((c) => V3(dark ? c : S.flat(c))), mx = Math.max(1, ...[...rgbR, ...rgbC].flatMap((v) => [v.x, v.y, v.z]));
for (let i = 0; i < TN; i++) { const k = ((i + 0.5) / TN - 0.5) * FAN, b = Math.max(0, bands.findIndex(([, e]) => k < e + G0 / 2)); strip1[(TN + i) * 4] = P ? (rowR(b) / 10) * 255 : 255; }
const paintFan = (set, foc, fk) => { for (let i = 0; i < TN; i++) { const x = (i + 0.5) / TN, k = (x - 0.5) * FAN, y = x * 6, j = Math.min(5, Math.floor(y)), f = y - j, g = f * f * (3 - 2 * f), R = rgbR[j].clone().lerp(rgbR[j + 1], g); let cov = 0, C = null; for (let b = 0; b < n; b++) { const e = Math.min(k - bands[b][0], bands[b][1] - k); if (e > -0.004) { const m = smooth(-0.0015, 0.0015, e); if (m > cov) { cov = m; C = rgbC[b].clone().multiplyScalar(foc < 0 || foc === b ? 1 : lerp(1, 0.45, fk)); } } }
    if (C) R.lerp(C, set); const a = lerp(1, cov, set); strip1[i * 4] = clamp(R.x / mx, 0, 1) * 255; strip1[i * 4 + 1] = clamp(R.y / mx, 0, 1) * 255; strip1[i * 4 + 2] = clamp(R.z / mx, 0, 1) * 255; strip1[i * 4 + 3] = a * 255; } tFan.needsUpdate = true; };
const uni = { uE: { value: Ein }, uDir: { value: dirIn }, uO: { value: O }, uX: { value: Xc }, uNr: { value: nR }, uUa: { value: W(1, 0) }, uVa: { value: W(0, 1) }, uHead: { value: 0 }, uR: { value: 0 }, uOpen: { value: 0 }, uFan: { value: FAN }, uLen: { value: LEN }, uFl: { value: 0 }, uT: { value: 0 }, uRoom: { value: 0 }, uWave: { value: -9 }, tF: { value: tFan }, uMx: { value: mx }, uWhite: { value: dark ? new THREE.Vector3(1, 0.97, 0.92) : V3(S.flat("#ffffff")) }, uDim: { value: V3(S.flat("#3d4a63")) }, uTn: { value: null }, uTd: { value: 0 }, uTc: { value: null } };
const NOISE = `float h1(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); } float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h1(i), h1(i + vec2(1, 0)), f.x), mix(h1(i + vec2(0, 1)), h1(i + vec2(1, 1)), f.x), f.y); }`;
const LIGHT = `${NOISE} uniform sampler2D tF; uniform vec2 uE, uDir, uO, uX, uNr, uUa, uVa; uniform vec3 uWhite, uDim; uniform float uHead, uR, uOpen, uFan, uLen, uFl, uT, uMx, uRoom, uWave; float room = 0.0;
  float bm(vec2 P2, float soft){ vec2 q = P2 - uE; float s = -dot(q, uDir), d = abs(dot(q, vec2(-uDir.y, uDir.x))); return smoothstep(-0.03, 0.0, s) * smoothstep(uHead - 0.02, uHead + 0.25, s) * (1.0 - smoothstep(0.05 - soft, 0.05 + soft, d)); }      // the head of the beam is at distance uHead before the glass
  vec4 fan(vec2 P2){ vec2 q = P2 - uO; float r = length(q), k = atan(dot(q, uVa), dot(q, uUa)) / max(uOpen, 0.02), x = k / uFan + 0.5; if (x < 0.0 || x > 1.0 || r > uR) return vec4(0.0); float on = smoothstep(0.0, 0.012, dot(P2 - uX, uNr)) * smoothstep(uR, uR - 0.35, r) * (1.0 - smoothstep(uLen * 0.86, uLen, r)); vec4 c = texture2D(tF, vec2(x, 0.25));
    float st = 0.88 + 0.20 * vn(vec2(k * 90.0, 2.0)) + 0.10 * vn(vec2(k * 260.0, r * 0.8)); room = uRoom * (1.0 - smoothstep(0.16, 0.46, abs(r - texture2D(tF, vec2(x, 0.75)).r * 10.0))); st *= 1.0 + 0.55 * exp(-(r - uWave) * (r - uWave) / 0.1764); return vec4(c.rgb * uMx * st, c.a * on * smoothstep(0.0, 0.004, min(x, 1.0 - x))); }`;
// added light: in a transparent export its strength goes into alpha (otherwise every light layer would be an opaque sheet)
const lit = (c) => S.transparent ? `{ vec3 lc = ${c}; float la = max(lc.r, max(lc.g, lc.b)); gl_FragColor = vec4(lc / max(la, 1e-4), la); }` : `gl_FragColor = vec4(${c}, 1.0);`;
const floorL = S.mesh(new THREE.PlaneGeometry(26, 26).rotateX(-PI / 2), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: dark ? THREE.AdditiveBlending : THREE.NormalBlending, uniforms: uni, vertexShader: "varying vec3 vP; void main(){ vec4 w = modelMatrix * vec4(position, 1.0); vP = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }",
  fragmentShader: `${LIGHT} varying vec3 vP; void main(){ vec2 q = vP.xz - uO; float r = length(q); vec4 f = fan(vP.xz); float b = bm(vP.xz, 0.008), fall = 0.62 + 0.5 / (0.6 + r);
    ${dark ? "vec2 e = vP.xz - uE; float s = -dot(e, uDir), d = abs(dot(e, vec2(-uDir.y, uDir.x))); float gl = exp(-d * d * 60.0) * 0.10 * step(0.0, s) * smoothstep(uHead - 0.02, uHead + 0.3, s); " + lit("f.rgb * f.a * fall * (0.78 + 0.6 * uFl) * (1.0 - 0.80 * room) + uWhite * (b * 0.85 + gl) * (1.0 + 0.4 * uFl)") : "float dim = " + (S.transparent ? "0.0" : "0.30") + " * exp(-dot(vP.xz, vP.xz) * 0.16), fa = f.a * min(1.0, fall * 1.05); vec3 fc = mix(f.rgb, uWhite, room * 0.72), c = fc * fa + uDim * dim * (1.0 - fa); float a = fa + dim * (1.0 - fa); c = mix(c, uWhite, b); a = mix(a, 1.0, b); gl_FragColor = vec4(c / max(a, 1e-4), a);"} }` }), { pos: [0, 0.004, 0], shadow: false }); floorL.userData.noShadow = true; floorL.renderOrder = 5;
const YB = 0.34, STEPS = 20, haze = !dark ? null : S.mesh(new THREE.BoxGeometry(26, YB, 26), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: false, side: THREE.BackSide, blending: THREE.AdditiveBlending, uniforms: uni, vertexShader: "varying vec3 vP; void main(){ vec4 w = modelMatrix * vec4(position, 1.0); vP = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }",
  fragmentShader: `${LIGHT} uniform vec2 uTn[3], uTc; uniform float uTd; varying vec3 vP; void main(){ vec3 ro = cameraPosition, rd = normalize(vP - ro); if (rd.y > -0.02) { gl_FragColor = vec4(0.0); return; } float t0 = max(0.0, (${YB.toFixed(3)} - ro.y) / rd.y), t1 = (0.004 - ro.y) / rd.y;
    float a = -1e5, b = 1e5; for (int i = 0; i < 3; i++) { float n0 = dot(ro.xz - uTc, uTn[i]) - uTd, n1 = dot(rd.xz, uTn[i]); if (abs(n1) < 1e-5) { if (n0 > 0.0) b = -1e5; continue; } float t = -n0 / n1; if (n1 < 0.0) a = max(a, t); else b = min(b, t); } a = max(a, (${HP.toFixed(3)} - ro.y) / rd.y); if (a < b && a > 0.0) t1 = min(t1, a);      // nothing is drawn behind the glass: there the glass itself shows the light on the table
    if (t1 <= t0) { gl_FragColor = vec4(0.0); return; } float dt = (t1 - t0) / ${STEPS}.0, j = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))) + uT * 917.0); vec3 c = vec3(0.0);
    for (int i = 0; i < ${STEPS}; i++) { vec3 p = ro + rd * (t0 + (float(i) + j) * dt); float y = p.y / ${YB.toFixed(3)}, d = exp(-y * 3.4) * (1.0 - y), hz = 0.45 + 1.1 * vn(p.xz * 2.4 + vec2(uT * 0.18, p.y * 5.0)); vec4 f = fan(p.xz); float r = length(p.xz - uO); c += (f.rgb * f.a * (1.0 - 0.85 * room) * (0.55 + 0.7 / (0.5 + r)) + uWhite * bm(p.xz, 0.02) * 1.5) * d * hz; }
    ${lit("c * dt * 3.6 * (1.0 + 0.8 * uFl)")} }` }), { pos: [0, YB / 2, 0], shadow: false }); if (haze) { haze.userData.noShadow = true; haze.renderOrder = 29; }

// ---- the prism: solid glass with ground edges, ray-traced; the split is already visible inside it
const tl = tri.map((q) => q.clone().sub(W(...C))), cx = (tl[0].x + tl[1].x + tl[2].x) / 3, cz = (tl[0].y + tl[1].y + tl[2].y) / 3, inr = a / (2 * Math.sqrt(3)), ns = [[0, 1], [1, 2], [2, 0]].map(([i, j]) => { const e = tl[j].clone().sub(tl[i]).normalize(), m = new THREE.Vector2(e.y, -e.x), mid = tl[i].clone().add(tl[j]).multiplyScalar(0.5).sub(new THREE.Vector2(cx, cz)); return m.dot(mid) < 0 ? m.negate() : m; }), f3 = (x) => x.toFixed(5);
const cen = W(...C).add(new THREE.Vector2(cx, cz)), pg = group(null, cen.x, 0, cen.y);
const sdf = `float s3D(vec3 p){ float d = max(max(dot(p.xz, vec2(${f3(ns[0].x)}, ${f3(ns[0].y)})), dot(p.xz, vec2(${f3(ns[1].x)}, ${f3(ns[1].y)}))), dot(p.xz, vec2(${f3(ns[2].x)}, ${f3(ns[2].y)}))) - ${f3(inr - 0.018)}; vec2 w = vec2(d, abs(p.y - ${f3(HP / 2)}) - ${f3(HP / 2 - 0.018)}); return min(max(w.x, w.y), 0.0) + length(max(w, 0.0)) - 0.018; }`;
const ol = []; { const P2 = tl.map((q) => [q.x - cx, q.y - cz]).sort((p, q) => Math.atan2(p[1], p[0]) - Math.atan2(q[1], q[0])), rr = 0.03; P2.forEach((p, i) => { const l = Math.hypot(...p), d = [p[0] / l, p[1] / l], c = [p[0] - d[0] * rr * 2, p[1] - d[1] * rr * 2], a0 = Math.atan2(d[1], d[0]); void i; for (let j = 0; j <= 8; j++) { const f = a0 + (j / 8 - 0.5) * (TAU / 3); ol.push({ x: c[0] + Math.cos(f) * rr, y: c[1] + Math.sin(f) * rr, nx: Math.cos(f), ny: Math.sin(f) }); } }); }
const glassG = loft(ol, rounded([[-0.019, 0.001], [0, 0.001, 0.018], [0, HP, 0.018], [-0.019, HP]], 0.018, 5), { top: true, bottom: true }); { const M = new THREE.Matrix4().set(1, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 1); glassG.applyMatrix4(M); const ix = glassG.index.array; for (let i = 0; i < ix.length; i += 3) { const q = ix[i]; ix[i] = ix[i + 1]; ix[i + 1] = q; } const nn = glassG.attributes.normal, pp = glassG.attributes.position; void nn; void pp; }
uni.uTn.value = ns; uni.uTd.value = inr; uni.uTc.value = cen;
const prism = S.mesh(glassG, S.mat.glass({ color: dark ? "#dfeaf5" : "#c6dbea", thickness: 1.4, density: dark ? 0.5 : 0.7, ior: 1.5, disp: 0.03, scatter: dark ? 0.05 : 0, gain: dark ? 1.25 : 1, sdf, shadow: 0.35, bounces: 4 }), { parent: pg });
{ const X0 = Xc.clone().add(along.clone().multiplyScalar(-half)), X1 = Xc.clone().add(along.clone().multiplyScalar(half)); let A0 = X0, A1 = X1; if (A0.clone().sub(Xc).dot(W(0, 1)) > 0) { A0 = X1; A1 = X0; } const g = new THREE.BufferGeometry(), N = 24, ps = [], cs = [], es = [], ix = []; const v0 = W(0, 1); void v0;
  for (let i = 0; i <= N; i++) { const q = A0.clone().lerp(A1, i / N), x = (i / N) * 6, k = Math.min(5, Math.floor(x)), c = ramp[k].clone().lerp(ramp[k + 1], x - k); ps.push(Ein.x, 0.10, Ein.y, q.x, 0.10, q.y); cs.push(1, 1, 1, c.r, c.g, c.b); es.push(i / N, 0, i / N, 1); } for (let i = 0; i < N; i++) { const j = i * 2; ix.push(j, j + 1, j + 3, j, j + 3, j + 2); }
  g.setAttribute("position", new THREE.Float32BufferAttribute(ps, 3)); g.setAttribute("aE", new THREE.Float32BufferAttribute(es, 2)); g.setAttribute("aC", new THREE.Float32BufferAttribute(cs, 3)); g.setIndex(ix); const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: false, side: THREE.DoubleSide, blending: dark ? THREE.AdditiveBlending : THREE.NormalBlending, uniforms: { uK: { value: 0 } }, vertexShader: "attribute vec3 aC; attribute vec2 aE; varying vec3 vC; varying vec2 vE; void main(){ vC = aC; vE = aE; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }", fragmentShader: `uniform float uK; varying vec3 vC; varying vec2 vE; void main(){ float k = uK * smoothstep(0.0, 0.16, vE.x) * smoothstep(1.0, 0.84, vE.x) * smoothstep(1.02, 0.80, vE.y) * (0.45 + 0.55 / (0.35 + vE.y)); ${dark ? lit("vC * k") : "gl_FragColor = vec4(vC, min(1.0, k * 0.6));"} }` }); const q = S.mesh(g, m, { shadow: false }); q.renderOrder = 30; q.userData.noShadow = true; prism.userData.inner = m; }
const flash = S.mesh(new THREE.PlaneGeometry(1.5, 1.5), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending, uniforms: { uK: { value: 0 } }, vertexShader: "varying vec2 vP; void main(){ vP = uv * 2.0 - 1.0; gl_Position = projectionMatrix * (modelViewMatrix * vec4(0.0, 0.0, 0.0, 1.0) + vec4(position.xy, 0.0, 0.0)); }", fragmentShader: "uniform float uK; varying vec2 vP; void main(){ float r = length(vP), a = abs(vP.x), b = abs(vP.y); float s = exp(-r * r * 26.0) + 0.5 * exp(-b * 60.0 - a * 3.5) + 0.35 * exp(-a * 60.0 - b * 4.5); " + lit("vec3(1.0, 0.97, 0.92) * s * uK * smoothstep(1.0, 0.7, r)") + " }" }), { pos: [Ein.x, 0.12, Ein.y], shadow: false }); flash.renderOrder = 31; flash.userData.noShadow = true;

// ---- names: in the middle of their band; close neighbours move apart
const wide = Math.max(wl * SZL, wv * SZN) + 26, minGap = P ? (deep ? 0.01 : wide / 317 / rowR(0)) : ((SZN * 1.25 + (stack ? SZL * 1.2 : 0)) / 1080), mids = bands.map(([x, y]) => (x + y) / 2), pos = mids.slice(); for (let k = 0; k < 80; k++) for (let i = 1; i < n; i++) { const d = pos[i] - pos[i - 1]; if (d < minGap) { pos[i] += (minGap - d) / 2; pos[i - 1] -= (minGap - d) / 2; } if (deep) for (let i = 2; i < n; i++) { const g = wide / 317 / rowR(i), d = pos[i] - pos[i - 2]; if (d < g) { pos[i] += (g - d) / 2; pos[i - 2] -= (g - d) / 2; } } }
const tSet = hit + 0.75, tl0 = (i) => tSet + 0.12 + i * 0.09;
parts.forEach((q, i) => { const f = pos[i], big = cfg.focus === i ? 1.25 : 1, p = O.clone().add(W(Math.cos(f), Math.sin(f)).multiplyScalar(rowR(i))), at3 = new THREE.Vector3(p.x, 0.02, p.y), op = (t) => smooth(tl0(i), tl0(i) + 0.3, t), ink = dark ? css(cols[i], P ? 0.72 : 0.22) : "var(--fg)", nm = { fontFamily: "var(--f-num, var(--f-display))", letterSpacing: "-0.02em" }, sh = dark && P ? { textShadow: "0 2px 14px rgba(0,0,0,.75)" } : {};
  if (P) { pin(q.show, { at: at3, size: SZN * big, weight: 900, anchor: "center", dy: -SZL * 0.55, color: ink, font: "var(--f-display)", opacity: op, style: { ...nm, ...sh } }); pin(q.label, { at: at3, size: SZL, weight: 800, anchor: "center", dy: SZN * big * 0.56, opacity: op, style: sh }); }
  else { pin(q.show, { at: at3, size: SZN * big, weight: 900, anchor: "left", dx: 6, dy: stack ? -SZL * 0.6 : 0, color: ink, font: "var(--f-display)", opacity: op, style: nm }); pin(q.label, { at: at3, size: SZL, anchor: "left", dx: stack ? 10 : 28 + wv * SZN * big, dy: stack ? SZN * big * 0.56 : 0, opacity: op }); } });
function css(c, w) { const q = c.clone().lerp(new THREE.Color(1, 1, 1), w); return "#" + q.getHexString(THREE.SRGBColorSpace); }
const start = Ein.clone().sub(dirIn.clone().multiplyScalar(P ? 1.4 : 1.6)), px = (x, y) => new THREE.Vector3((x / S.W) * 2 - 1, 1 - (y / S.H) * 2, 0.5).unproject(S.camera);
const wi = emW(cfg.input || ""), SI = Math.min(P ? 108 : 86, (P ? 620 : 250) / Math.max(1, wi)), slotX = P ? Math.min(cfg.slot[0], 735 - (wi * SI) / 2) : cfg.slot[0];      // it ends before the beam (9:16) or before the glass (16:9)
if (cfg.input) pin(cfg.input, { at: () => px(slotX, cfg.slot[1]), size: SI, weight: 900, anchor: P ? "center" : "left", font: "var(--f-display)", opacity: (t) => smooth(go + 0.1, go + 0.4, t) });      // what goes in stands beside the beam, on empty ground

// ---- camera: rides on the head of the beam, then rises to see the whole fan
S.frame(P ? new THREE.Box3(new THREE.Vector3(O.x - 1.3, 0, -2.25), new THREE.Vector3(O.x + 1.3, 0.3, 2.0)) : new THREE.Box3(new THREE.Vector3(-2.5, 0, -1.35), new THREE.Vector3(O.x + LEN + 1.15, 0.3, 1.5)), { fill: P ? 0.9 : 0.95, fillH: P ? 0.62 : 0.86, y: P ? 1130 : 590, x: P ? 0.5 : 0.55, el: P ? 56 : 52, az: 0, fov: P ? 30 : 26 });
S._tracks.push((p, t) => { const e = E.cubicInOut(prog(t, hit + 0.05, hit + 1.35)), h = E.sineInOut(prog(t, 0, hit)), q = start.clone().lerp(Ein, 0.55 + 0.45 * h), b = p.target.clone(); p.target.set(lerp(q.x * 0.8, b.x, e), lerp(P ? 0.55 : 0.25, b.y, e), lerp(q.y * 0.9, b.z, e)); p.dist *= lerp(P ? 0.68 : 0.46, 1, e) * lerp(1, 0.98, E.sineInOut(prog(t, hit + 1.2, S.d))); p.el += lerp(-26, 0, e) + 1.5 * prog(t, hit + 1.2, S.d); p.az += lerp(P ? -22 : 20, 0, e) + lerp(P ? -1.5 : 2, P ? 1.5 : -2, E.sineInOut(prog(t, hit + 1, S.d))); });
S.lens.blur = P ? 12 : 10; S.cam.shake(2.5, { t0: hit, decay: 9, freq: 12 }); const RM = LEN + 0.2; let lastKey = "";
return { update(u, t) {
  uni.uT.value = t; uni.uHead.value = t >= hit ? -0.4 : (P ? 3.3 : 2.7) * (1 - E.sineInOut(prog(t, -0.15, hit))); uni.uWave.value = t < tSet + 0.5 ? -9 : R0 - 0.6 + (((t - tSet - 0.5) % 1.5) / 1.5) * (P ? 5.2 : 4.4); uni.uRoom.value = P ? smooth(tSet, tSet + 0.45, t) : 0;
  const o = E.cubicOut(prog(t, hit + 0.02, hit + 0.72)), back = t > hit + 0.72 ? 0.02 * Math.exp(-(t - hit - 0.72) * 6) * Math.sin((t - hit - 0.72) * 14) : 0, f = t > hit ? Math.exp(-(t - hit) * 4.5) : 0;
  uni.uR.value = t < hit ? 0 : R0 * 0.5 + (RM * 1.12 - R0 * 0.5) * E.quadOut(prog(t, hit, hit + 0.55)); uni.uOpen.value = t < hit ? 0.02 : lerp(0.12, 1, o) + back; uni.uFl.value = f; const st = E.sineInOut(prog(t, tSet - 0.1, tSet + 0.5)), fk = cfg.focus < 0 ? 0 : E.sineInOut(prog(t, tSet + 0.8, tSet + 1.3)), key = st.toFixed(4) + fk.toFixed(4); if (key !== lastKey) { lastKey = key; paintFan(st, cfg.focus, fk); }
  prism.userData.inner.uniforms.uK.value = smooth(hit - 0.02, hit + 0.1, t) * (0.34 + 0.4 * f); flash.material.uniforms.uK.value = (dark ? 0.8 : 0.3) * (t < hit ? 0 : 0.16 + 2.2 * f); flash.visible = t > hit - 0.05;
  pg.rotation.y = lerp(8, 0, E.sineInOut(prog(t, hit + 0.3, tSet + 0.7))) * DEG; S.light.gain = dark ? 0.85 + 0.5 * f : 1; S.light.rotate = lerp(-16, 14, u);
  const e = E.cubicInOut(prog(t, hit + 0.05, hit + 1.35)); S.lens.focus = [lerp(Ein.x, 0, e), 0.2, lerp(Ein.y, 0, e)];
} };

//@@ explode_view
const L = cfg.layers, n = L.length, go = S.cue("go", 0.6), hit = S.cue("hit", 4.2), snap = cfg.snap, tours = L.map((_, i) => S.cue("l" + i, 99));
S.rig("auto", dark ? { key: { az: -38, el: 50, i: 3.0, c: 4600, size: 5 }, addBoxes: [{ az: 34, el: 16, w: 26, h: 50, c: 7500, i: 1.6, fall: 1.0, soft: 0.25 }, { az: -6, el: 62, w: 90, h: 16, c: 5600, i: P ? 1.3 : 3.0, fall: 0.5, soft: 0.1 }] } : { key: { az: -36, el: 50, i: 3.0, size: 5 } });
S.ground("mirror", dark ? { refl: P ? 0.6 : 0.34, rough: P ? 0.10 : 0.12 } : { refl: 0.22, rough: 0.16 });

// ---- all parts share one footprint; local z is the direction in which they come apart, layer 0 lies on top
const FW = P ? 1.72 : 1.28, FH = P ? 1.12 : 1.74, FR = 0.17, foot = (k = 0) => rrect(FW - k * 2, FH - k * 2, Math.max(0.03, FR - k), 14), TH = { glass: 0.045, image: 0.06, board: 0.05, battery: 0.13, metal: 0.10, card: 0.055, gear: 0.13 };
const th = L.map((q) => TH[q.kind]), z0 = (() => { let z = th.reduce((a, b) => a + b, 0) / 2; return th.map((h) => { const c = z - h / 2; z -= h + 0.004; return c; }); })();
// 9:16: the names stand right of the parts and end at x 960; the parts take all the width that is left, the gaps all the height
const longest = Math.max(...L.map((q) => Math.max(emW(q.name) * (n > 5 ? 52 : 60), emW(q.note || "") * 44))), colX = Math.min(836, 962 - longest), X0 = 56, X1 = colX - 44, ELV = 19, wideP = FW * Math.cos(32 * DEG) + FH * Math.sin(32 * DEG), top = Math.max(P ? 380 : 190, cfg.top + (P ? 44 : 26)), bot = P ? 1280 : 800, unitP = (X1 - X0) / wideP;
const gap = P ? clamp((((bot - top) / unitP - 1.86 * Math.sin(ELV * DEG)) / Math.cos(ELV * DEG)) / Math.max(1, n - 1), 0.3, 1.15) : clamp(4.1 / Math.max(1, n - 1), 0.66, 1.34), mid = (n - 1) / 2, z1 = L.map((_, i) => (mid - i) * gap);
const rnd = S.random(cfg.seed || 7), white = "#e9ecef";
const inkM = S.material({ color: "#0b0c0f", roughness: 0.38, metalness: 0.1, clearcoat: 0.6, clearcoatRoughness: 0.15 }, { key: "mc-xblk" }), goldM = turned({ color: "#eebc62", rough: 0.24, wear: 0.4 }), steel = turned({ color: "#c9ced3", rough: 0.24 });
function panel(w, h, r, tex) { const o = rrect(w, h, r, 14), ps = [0, 0, 0], uv = [0.5, 0.5], ix = [], A = tex.aspect || 1, B = w / h, sx = A > B ? B / A : 1, sy = A > B ? 1 : A / B; o.forEach((q) => { ps.push(q.x, q.y, 0); uv.push(0.5 + (q.x / w) * sx, 0.5 + (q.y / h) * sy); }); for (let i = 1; i <= o.length; i++) ix.push(0, i, (i % o.length) + 1); const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(ps, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(ix); g.computeVertexNormals(); return g; }

// ---- the parts
const build = {
  glass(g) { S.mesh(slab(FW, FH, 0.045, FR, 0.014), S.mat.glass({ color: "#cfe6ee", thickness: 0.5, density: 0.6, ior: 1.5, disp: 0.02, scatter: 0.05, shadow: 0.25, bounces: 4, half: [FW / 2, FH / 2, 0.0225], sdf: `float s3D(vec3 p){ vec2 q = abs(p.xy) - vec2(${(FW / 2 - FR).toFixed(4)}, ${(FH / 2 - FR).toFixed(4)}); float d = length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - ${(FR - 0.012).toFixed(4)}; vec2 w = vec2(d, abs(p.z) - 0.0105); return min(max(w.x, w.y), 0.0) + length(max(w, 0.0)) - 0.012; }` }), { parent: g });
    S.mesh(plateSolid(foot(0.006), [foot(0.075)], -0.034, -0.026, 0.002), inkM, { parent: g }); },
  image(g, q) { S.mesh(slab(FW, FH, 0.06, FR, 0.018), inkM, { parent: g }); const m = S.mesh(panel(FW - 0.09, FH - 0.09, FR - 0.045, S.image(q.key)), S.mat.screen(S.image(q.key)), { parent: g, pos: [0, 0, 0.0308], shadow: false }); m.userData.noShadow = true; },
  card(g, q, i) { const c = q.color ? S.color(q.color) : i % 3 === 0 ? S.hue(T.accent, {}) : i % 3 === 1 ? S.hue("#f1ede2", {}) : S.hue(T.accent, { shift: 150, l: 0.62 }), ink = lum(c) > 0.32 ? "#15161a" : "#ffffff", w = 1024, h = Math.round((w * FH) / FW), hex = "#" + c.getHexString(THREE.SRGBColorSpace);
    const t = texOf(canvas(w, h, (x) => { x.fillStyle = hex; x.fillRect(0, 0, w, h); const sh = S.glyphShapes(q.name), pt = sh.flatMap((s) => s.points), a = Math.min(...pt.map((v) => v.x)), b = Math.max(...pt.map((v) => v.x)), lo = Math.min(...pt.map((v) => v.y)), hi = Math.max(...pt.map((v) => v.y)), k = Math.min((w * 0.78) / (b - a), (h * 0.52) / (hi - lo)); x.fillStyle = ink; x.beginPath(); for (const s of sh) { s.points.forEach((v, j) => { const X = w / 2 + (v.x - (a + b) / 2) * k, Y = h / 2 - (v.y - (lo + hi) / 2) * k; j ? x.lineTo(X, Y) : x.moveTo(X, Y); }); x.closePath(); } x.fill("nonzero"); x.strokeStyle = ink; x.globalAlpha = 0.35; x.lineWidth = 4; x.strokeRect(w * 0.05, w * 0.05, w * 0.90, h - w * 0.10); }));
    const G = slab(FW, FH, 0.055, FR, 0.012), ps = G.attributes.position, uv = G.attributes.uv; for (let j = 0; j < ps.count; j++) uv.setXY(j, ps.getX(j) / FW + 0.5, ps.getY(j) / FH + 0.5); S.mesh(G, S.material({ color: "#ffffff", map: t, roughness: 0.46, clearcoat: 0.35, clearcoatRoughness: 0.3 }, { key: "mc-xcard", pars: WEAR, rough: "roughnessFactor *= 0.85 + 0.3 * s3wear(vS3P * 2.0);" }), { parent: g }); },
  metal(g) { const M = brushed({ color: dark ? "#8d949c" : "#c2c7cc", rough: 0.3, dir: "x", detail: 0.8 }), hole = (x, y, r) => circle(40, r).map((q) => ({ ...q, x: q.x + x, y: q.y + y })), rx = FW / 2 - 0.16, ry = FH / 2 - 0.16;
    S.mesh(plateSolid(foot(0.002), [hole(-rx * 0.5, ry * 0.35, 0.13), hole(rx * 0.55, -ry * 0.3, 0.17)], -0.05, -0.022, 0.006), M, { parent: g }); S.mesh(plateSolid(foot(0), [foot(0.045)], -0.05, 0.05, 0.01), turned({ color: dark ? "#aab1b8" : "#d5d9dd", rough: 0.2, wear: 0.5 }), { parent: g });
    const ribs = []; for (let k = 0; k < 7; k++) ribs.push([slab(FW * 0.30, 0.018, 0.026, 0.008, 0.004), M4(-rx * 0.40, -ry * 0.15 - k * 0.055, -0.012)]); S.mesh(merge(ribs), M, { parent: g });
    const po = [], sc = []; for (const sx of [-1, 1]) for (const sy of [-1, 1]) { po.push([turnedSolid([[0.055, -0.03], [0.055, 0.03], [0.03, 0.03], [0.03, 0.0], [0.001, 0.0]], 0.005, 40), M4(sx * rx, sy * ry, 0)]); sc.push([screwGeo(0.04), M4(sx * rx * 0.62, sy * ry, -0.022)]); } S.mesh(merge(po), goldM, { parent: g }); S.mesh(merge(sc), S.material({ color: "#2b4da8", metalness: 1, roughness: 0.18 }, { key: "mc-blue3" }), { parent: g });
    S.mesh(turnedSolid([[0.24, -0.03], [0.24, 0.0], [0.17, 0.004], [0.17, -0.012], [0.06, -0.012], [0.05, 0.01], [0.001, 0.01]], 0.005, 90), steel, { parent: g, pos: [rx * 0.55, ry * 0.45, 0] }); },
  battery(g) { const w = FW * 0.86, h = FH * 0.80, foil = S.material({ color: "#c7ccd1", metalness: 1, roughness: 0.32 }, { key: "mc-foil", pars: WEAR, bump: "return 0.0045 * s3fbm(p * vec3(5.0, 5.0, 9.0)) + 0.0016 * s3n(p * 22.0);", rough: "roughnessFactor *= 0.7 + 0.6 * s3wear(vS3P * 2.0);" });
    S.mesh(slab(w, h, 0.115, 0.06, 0.035), foil, { parent: g }); S.mesh(slab(w + 0.05, 0.05, 0.012, 0.01, 0.004), foil, { parent: g, pos: [0, h / 2 + 0.012, 0] });
    const cw = 1024, chh = Math.round((cw * h * 0.72) / (w * 0.88)), t = texOf(canvas(cw, chh, (x) => { x.fillStyle = "#15171b"; x.fillRect(0, 0, cw, chh); x.fillStyle = "#f4f4f0"; const u = Math.min(chh / 10, cw / 14), v0 = chh / 2; x.fillRect(u, u, cw * 0.02, chh - 2 * u); x.font = FONT(u * 3.4); x.textBaseline = "middle"; x.fillRect(cw * 0.09, v0 - u * 0.3, u * 2.4, u * 0.6); x.fillRect(cw * 0.09 + u * 0.9, v0 - u * 1.2, u * 0.6, u * 2.4); x.fillRect(cw * 0.93 - u * 2.4, v0 - u * 0.3, u * 2.4, u * 0.6); for (let i = 0; i < 4; i++) x.fillRect(cw * 0.35, v0 + u * (-2.3 + i * 1.4), cw * (0.34 - 0.06 * i), u * 0.42); x.fillStyle = "#ffc62e"; x.fillRect(0, chh - u * 0.55, cw, u * 0.55); }));
    const lab = slab(w * 0.88, h * 0.72, 0.004, 0.03, 0.001), ps = lab.attributes.position, uv = lab.attributes.uv; for (let j = 0; j < ps.count; j++) uv.setXY(j, ps.getX(j) / (w * 0.88) + 0.5, ps.getY(j) / (h * 0.72) + 0.5); S.mesh(lab, S.material({ color: "#ffffff", map: t, roughness: 0.42, clearcoat: 0.4 }, { key: "mc-xlab" }), { parent: g, pos: [0, -0.01, 0.0595] });
    const flex = new THREE.CatmullRomCurve3([[w * 0.30, h / 2, 0.02], [w * 0.31, h / 2 + 0.05, 0.04], [w * 0.36, h / 2 + 0.07, 0.035], [w * 0.42, h / 2 + 0.05, 0.03]].map((q) => new THREE.Vector3(...q))); S.mesh(new THREE.TubeGeometry(flex, 40, 0.012, 10), S.material({ color: "#c8541c", roughness: 0.35, clearcoat: 0.6 }, { key: "mc-flex" }), { parent: g }); },
  board(g) { const W0 = 2048, H0 = Math.round((W0 * FH) / FW), px = W0 / FW, chips = [], hit2 = (a, b, m) => Math.abs(a[0] - b[0]) < (a[2] + b[2]) / 2 + m && Math.abs(a[1] - b[1]) < (a[3] + b[3]) / 2 + m;
    const put = (w, h, tries, m) => { for (let k = 0; k < tries; k++) { const c = [(rnd() - 0.5) * (FW - w - 0.22), (rnd() - 0.5) * (FH - h - 0.22), w, h]; if (chips.every((q) => !hit2(c, q, m))) { chips.push(c); return c; } } return null; };
    chips.push([-FW * 0.12, FH * 0.06, 0.40, 0.40]); for (const [w, h] of [[0.26, 0.2], [0.2, 0.3], [0.22, 0.22], [0.3, 0.14], [0.14, 0.14], [0.16, 0.1], [0.12, 0.12], [0.18, 0.09]]) put(w, h, 60, 0.07);
    const big = chips.slice(), small = []; for (let k = 0; k < 90; k++) { const c = put(rnd() < 0.5 ? 0.045 : 0.026, rnd() < 0.5 ? 0.026 : 0.045, 8, 0.02); if (c) small.push(c); }
    const X = (x) => (x + FW / 2) * px, Y = (y) => H0 - (y + FH / 2) * px, pads = [];
    const draw = (x, mask) => { x.fillStyle = mask ? "#000" : "#0c4a38"; x.fillRect(0, 0, W0, H0); x.lineCap = "round"; x.lineJoin = "round"; const r2 = S.random(21); x.strokeStyle = mask ? "#000" : "#17705a"; x.lineWidth = 5;
      for (const c of big) for (let s = 0; s < 4; s++) { const along = s % 2 ? c[3] : c[2], m = Math.max(3, Math.round(along / 0.032)), len = 0.07 + 0.22 * r2(), sg = r2() < 0.5 ? 1 : -1; for (let i = 0; i < m; i++) { const o = (i - (m - 1) / 2) * (along / (m + 1)), d = 0.03 + Math.abs(o) * 0.5, dir = s % 2 ? [s === 1 ? 1 : -1, 0] : [0, s === 0 ? 1 : -1], sx = c[0] + (s % 2 ? (dir[0] * c[2]) / 2 : o), sy = c[1] + (s % 2 ? o : (dir[1] * c[3]) / 2), t = s % 2 ? [0, sg] : [sg, 0], L2 = len * (0.7 + 0.3 * r2()); x.beginPath(); x.moveTo(X(sx), Y(sy)); const p1 = [sx + dir[0] * d, sy + dir[1] * d], p2 = [p1[0] + (dir[0] + t[0]) * 0.07, p1[1] + (dir[1] + t[1]) * 0.07], p3 = [p2[0] + dir[0] * L2 * 0.4 + t[0] * L2 * 0.6, p2[1] + dir[1] * L2 * 0.4 + t[1] * L2 * 0.6]; for (const q of [p1, p2, p3]) x.lineTo(X(q[0]), Y(q[1])); x.stroke(); pads.push(p3); } }
      x.fillStyle = mask ? "#fff" : "#f0c266"; for (const p of pads) { x.beginPath(); x.arc(X(p[0]), Y(p[1]), 8, 0, TAU); x.fill(); } for (const c of [...big, ...small]) { const e = 0.012; x.fillRect(X(c[0] - c[2] / 2 - e), Y(c[1] + c[3] / 2 + e), (c[2] + 2 * e) * px, (c[3] + 2 * e) * px); } const m = 26; for (let i = 0; i < m; i++) x.fillRect(X(-FW * 0.30 + i * 0.03), Y(-FH / 2 + 0.085), 0.02 * px, 0.065 * px);
      if (!mask) { x.fillStyle = "#e9f1ea"; x.globalAlpha = 0.8; for (const c of big) { x.fillRect(X(c[0] - c[2] / 2 - 0.028), Y(c[1] + c[3] / 2 + 0.028), 12, 12); x.lineWidth = 3; x.strokeStyle = "#e9f1ea"; x.strokeRect(X(c[0] - c[2] / 2 - 0.02), Y(c[1] + c[3] / 2 + 0.02), (c[2] + 0.04) * px, (c[3] + 0.04) * px); } x.globalAlpha = 1; } };
    const cm = texOf(canvas(W0, H0, (x) => draw(x, false))), mm = texOf(canvas(W0, H0, (x) => draw(x, true)), false), G = plateSolid(foot(0.03), [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => circle(36, 0.035).map((q) => ({ ...q, x: q.x + a * (FW / 2 - 0.16), y: q.y + b * (FH / 2 - 0.16) }))), -0.025, 0.005, 0.004), ps = G.attributes.position, uv = G.attributes.uv; for (let j = 0; j < ps.count; j++) uv.setXY(j, ps.getX(j) / FW + 0.5, ps.getY(j) / FH + 0.5);
    S.mesh(G, S.material({ color: "#ffffff", map: cm, metalnessMap: mm, metalness: 1, roughness: 0.34, clearcoat: 0.5, clearcoatRoughness: 0.2, bumpMap: mm, bumpScale: 1.2 }, { key: "mc-pcb" }), { parent: g });
    const blk = S.material({ color: "#17181c", roughness: 0.42, metalness: 0 }, { key: "mc-chip", bump: "return 0.0004 * s3n(p * 90.0) * s3fade(90.0);", pars: WEAR, rough: "roughnessFactor *= 0.75 + 0.6 * s3wear(vS3P * 5.0);" }), cs = [], can = [], pins = [], marks = []; big.forEach((c, k) => { const h = k === 0 ? 0.05 : 0.03 + 0.012 * (k % 3); (k === 2 || k === 4 ? can : cs).push([slab(c[2], c[3], h, 0.012, 0.005), M4(c[0], c[1], 0.005 + h / 2)]); const m = Math.round(c[2] / 0.03); for (let i = 0; i < m; i++) for (const s of [-1, 1]) pins.push([new THREE.BoxGeometry(0.012, 0.018, 0.012), M4(c[0] + (i - (m - 1) / 2) * 0.03, c[1] + s * (c[3] / 2 + 0.006), 0.012)]); for (let i = 0; i < 3; i++) if (k !== 2 && k !== 4) marks.push([new THREE.BoxGeometry(c[2] * (0.5 - 0.1 * i), 0.008, 0.001), M4(c[0] - c[2] * 0.05 * i - c[2] * 0.1, c[1] + c[3] * (0.2 - 0.16 * i), 0.0055 + h)]); });
    S.mesh(merge(cs), blk, { parent: g }); if (can.length) S.mesh(merge(can), brushed({ color: "#c4c9ce", rough: 0.3, dir: "x", detail: 0.6 }), { parent: g }); S.mesh(merge(pins), steel, { parent: g }); S.mesh(merge(marks), S.material({ color: "#8b9098", roughness: 0.6 }, { key: "mc-mark" }), { parent: g, shadow: false });
    S.mesh(merge(small.map((c, k) => [slab(c[2], c[3], 0.02, 0.004, 0.003), M4(c[0], c[1], 0.015 + (k % 3) * 0.001)])), S.material({ color: "#a5835c", roughness: 0.45 }, { key: "mc-cap" }), { parent: g }); S.mesh(merge(small.slice(0, 14).map((c) => [cyl(0.022, 0.05, 24, 0.004), M4(c[0], c[1], 0.03)])), steel, { parent: g }); },
  gear(g) { const m = 0.026, zs = [40, 17, 26], a = [200 * DEG, 0, -24 * DEG], c = [[0, 0]]; for (let i = 1; i < 3; i++) { const d = (m * (zs[i - 1] + zs[i])) / 2; c.push([c[i - 1][0] + d * Math.cos(i === 1 ? -0.35 : 0.5), c[i - 1][1] + d * Math.sin(i === 1 ? -0.35 : 0.5)]); } void a; const x0 = -(m * zs[0]) / 2 - m, x1 = c[2][0] + (m * zs[2]) / 2 + m, sc = ((P ? FW : FH) - 0.16) / (x1 - x0), ox = -((x0 + x1) / 2) * sc;
    S.mesh(plateSolid(foot(0.02), [], -0.065, -0.035, 0.008), brushed({ color: "#a98549", rough: 0.42, dir: "x" }), { parent: g }); const q = group(g, P ? ox : 0, P ? 0 : ox, -0.03); q.scale.setScalar(sc); if (!P) q.rotation.z = PI / 2; const ws = zs.map((z, i) => { const w = group(q, c[i][0], c[i][1], 0), r = (m * z) / 2, holes = r > 0.3 ? Array.from({ length: 5 }, (_, k) => sector(0.12, r - m * 3, (k / 5) * TAU + 0.16, ((k + 1) / 5) * TAU - 0.16, 0.03)) : []; S.mesh(plateSolid(involute(z, m, m * 0.35), holes, 0, 0.06, 0.004), turned({ color: i === 1 ? "#c9ced3" : "#e0b464", rough: 0.24 }), { parent: w }); S.mesh(turnedSolid([[0.07, 0.05], [0.07, 0.085], [0.03, 0.09], [0.001, 0.09]], 0.006, 48), steel, { parent: w }); return { w, z }; });
    const th0 = [0.1]; for (let i = 1; i < 3; i++) { const b = Math.atan2(c[i][1] - c[i - 1][1], c[i][0] - c[i - 1][0]), pi = PI * m; th0.push(b + PI - (0.5 * pi - (b - th0[i - 1]) * ((m * zs[i - 1]) / 2)) / ((m * zs[i]) / 2)); } return (t) => ws.forEach(({ w, z }, i) => { w.rotation.z = th0[i] + ((i % 2 ? -1 : 1) * t * 0.9 * zs[0]) / z; }); } };

const yawG = group(null), G = group(yawG), parts = L.map((q, i) => { const g = group(G); return { g, tick: build[q.kind](g, q, i) }; }); if (P) G.rotation.x = -PI / 2;
// four thin guide lines along the corners: the parts belong together, in this order
const lineM = S.material({ color: dark ? "#9aa3ad" : "#5a626b", roughness: 0.5, emissive: dark ? "#5b636d" : "#000000", emissiveIntensity: 0.6 }, { key: "mc-guide" }), rods = []; for (const sx of [-1, 1]) for (const sy of [-1, 1]) { const r = S.mesh(new THREE.CylinderGeometry(0.0032, 0.0032, 1, 8).rotateX(PI / 2), lineM, { parent: G, pos: [sx * (FW / 2 - 0.16), sy * (FH / 2 - 0.16), 0], shadow: false }); r.userData.noShadow = true; rods.push(r); }

// ---- time: the outer parts leave first, the inner ones follow; on the way back the inner ones are home first and the two ends clap shut on the cue
const far = L.map((_, i) => Math.abs(i - mid)), fmax = Math.max(...far), tEnd = go + 0.85 + fmax * 0.1;
const open = (i, t) => { const u = prog(t, go + (fmax - far[i]) * 0.10, go + (fmax - far[i]) * 0.10 + 0.8), e = 1 - Math.pow(1 - u, 4); let v = e + 0.035 * Math.sin(Math.min(1, u) * PI * 2) * (1 - u); if (snap) { const b = hit - (fmax - far[i]) * 0.055, q = prog(t, b - 0.42, b); v = t > b - 0.42 ? 1 - q * q * q : v; if (t > hit) v += 0.055 * Math.exp(-(t - hit) * 13) * Math.abs(Math.sin((t - hit) * 24)); } return v; };
const active = (i, t) => { const a = tours[i]; if (a > 90) return 0; let b = Math.min(snap ? hit - 0.55 : Math.max(...tours.filter((x) => x < 90)) + 1.1, ...tours.filter((x) => x > a)); return E.sineInOut(prog(t, a - 0.12, a + 0.22)) * (1 - E.sineInOut(prog(t, b - 0.12, b + 0.18))); };
const spanZ = (n - 1) * gap, YC = P ? spanZ / 2 + 0.55 : FH / 2 + 0.34, yaw0 = P ? -30 : 0; if (!P) yawG.rotation.y = -60 * DEG;
const wide = P ? wideP : spanZ * Math.sin(60 * DEG) + FW * 0.5;
S.frame(new THREE.Box3(new THREE.Vector3(-wide / 2, P ? YC - spanZ / 2 : YC - FH / 2, -0.5), new THREE.Vector3(wide / 2, P ? YC + spanZ / 2 : YC + FH / 2, 0.5)), { fill: P ? (X1 - X0) / 1080 : 0.84, fillH: P ? 0.75 : ((bot - top) / S.H) * 0.9, y: (top + bot) / 2 - (P ? 0 : 34), x: P ? (X0 + X1) / 2160 : 0.5, el: P ? ELV : 7, az: 0, fov: P ? 24 : 24 });
S._tracks.push((p, t) => { const o = E.cubicInOut(prog(t, go - 0.5, go + 0.42)) * (snap ? 1 - E.cubicInOut(prog(t, hit - 0.35, hit + 0.75)) : 1), near = P ? clamp(0.53 + 0.02 * n, 0.57, 0.68) : 0.74; p.dist *= lerp(near, 1, o) * lerp(1, 0.97, E.sineInOut(prog(t, tEnd, snap ? hit : S.d))); p.az += lerp(P ? 16 : 12, 0, o) + lerp(-3, 3, E.sineInOut(prog(t, tEnd, snap ? hit : S.d))) + (snap ? 8 * E.sineInOut(prog(t, hit, S.d + 0.6)) : 0); p.el += lerp(P ? 12 : 10, 0, o); p.sx += (1 - o) * (P ? S.W * (0.5 - (X0 + X1) / 2160) : 0); });
S.lens.blur = P ? 9 : 9; if (snap) S.cam.shake(4.5, { t0: hit, decay: 11, freq: 14 }); S.boost(go, tEnd, 1.5); if (snap) S.boost(hit - 0.4, hit + 0.1, 2);

// ---- names: a line from the edge of every part to a column of names (9:16) or a row under them (16:9)
const v = new THREE.Vector3(), seen = (i) => (t) => smooth(go + 0.55 + i * 0.09, go + 0.85 + i * 0.09, t) * (snap ? 1 - smooth(hit - 0.46, hit - 0.30, t) : 1), any = tours.some((x) => x < 90), fade = (i) => (t) => seen(i)(t) * (any ? lerp(1, 0.62 + 0.38 * active(i, t), Math.min(1, L.reduce((a, _, j) => a + active(j, t), 0))) : 1);
const edge = (i) => { const q = P ? [[FW / 2 - 0.03, -FH / 2 + 0.03], [FW / 2 - 0.03, FH / 2 - 0.03]].map(([x, y]) => { v.set(x, y, 0); parts[i].g.localToWorld(v); return { w: v.clone(), s: S.project(v) }; }) : [[0, -FH / 2 + 0.01]].map(([x, y]) => { v.set(x, y, 0); parts[i].g.localToWorld(v); return { w: v.clone(), s: S.project(v) }; }); return q.reduce((a, b) => (P ? (b.s.x > a.s.x ? b : a) : a)); };
const rowY = 874, noteS = P ? 44 : 34, room = [0, 0, 999, 400, 260, 185, 145, 118][n], long = Math.max(...L.map((q) => emW(q.name))), notes = L.some((q) => q.note), nameS = P ? (n > 5 ? 52 : 60) : Math.max(34, Math.min(n > 5 ? 38 : 46, notes ? (room - 14) / long : 99)), tight = !P && !notes && long * nameS + 14 > room, rowOf = (i) => rowY - (tight ? 8 : 0) + (tight && i % 2 ? 50 : 0);      // 16:9 with many long names: two rows
L.forEach((q, i) => { if (q.kind === "card" && !q.note && !cfg.names) return; const D = "var(--f-display)";
  const ln = pin("", { at: () => { const e = edge(i); if (P) ln.el.style.width = Math.max(0, colX - 14 - e.s.x).toFixed(1) + "px"; else ln.el.style.height = Math.max(0, rowOf(i) - 34 - e.s.y).toFixed(1) + "px"; const s = e.s; return new THREE.Vector3((s.x / S.W) * 2 - 1, 1 - (((P ? s.y : (s.y + rowOf(i) - 34) / 2)) / S.H) * 2, 0.5).unproject(S.camera); }, anchor: P ? "left" : "center", opacity: fade(i), style: P ? { height: "3px", background: "var(--fg)" } : { width: "3px", background: "var(--fg)" } });
  const at = (dy) => () => { const s = edge(i).s; return new THREE.Vector3(((P ? colX : s.x) / S.W) * 2 - 1, 1 - (((P ? s.y : rowOf(i)) + dy) / S.H) * 2, 0.5).unproject(S.camera); };
  pin(q.name, { at: at(q.note ? (P ? -noteS * 0.36 : 0) : 0), size: nameS, weight: 900, font: D, anchor: P ? "left" : "center", opacity: fade(i) }); if (q.note) pin(q.note, { at: at(P ? nameS * 0.62 : nameS * 0.62 + noteS * 0.5), size: noteS, weight: 600, anchor: P ? "left" : "center", opacity: (t) => fade(i)(t) * 0.86 }); });
// ---- light under the lowest part: a thin lit frame that the floor mirrors, and a pool of its colour on the ground
const last = L[n - 1], glowC = last.kind === "gear" ? "#ffc46b" : last.kind === "card" || last.kind === "image" ? S.hue(last.color || T.accent, { l: 0.74 }) : "#cfe0ff", turn = (t) => { const a = tEnd - 0.5, q = Math.max(0, t - a), w = (snap ? hit : S.d) - a; return Math.min(1.1, (q * q) / (q + 0.5) / Math.max(0.5, (w * w) / (w + 0.5))); };
const lampU = S.mat.neon({ color: glowC, power: dark ? 2.4 : 0.7 }); lampU.transparent = true; S.mesh(plateSolid(foot(0.05), [foot(0.075)], -0.006, 0.006, 0.002), lampU, { parent: parts[n - 1].g, pos: [0, 0, -th[n - 1] / 2 - 0.012], shadow: false });
const pool = S.mesh(new THREE.PlaneGeometry(9, 9).rotateX(-PI / 2), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: dark ? THREE.AdditiveBlending : THREE.NormalBlending, uniforms: { uC: { value: new THREE.Color(glowC) }, uK: { value: 0 } }, vertexShader: "varying vec2 vP; void main(){ vP = position.xz; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
  fragmentShader: `uniform vec3 uC; uniform float uK; varying vec2 vP; void main(){ vec2 q = vP * vec2(0.62, 0.50); float d = dot(q, q), g = 0.55 * exp(-d * 2.6) + 0.45 * exp(-d * 0.8); g *= smoothstep(4.4, 2.6, length(vP)); gl_FragColor = ${dark ? "vec4(uC * uK * g, 1.0)" : "vec4(uC, uK * g)"}; }` }), { pos: [0, 0.004, P ? 0.9 : 0.3], shadow: false }); pool.userData.noShadow = true;
return { update(u, t) {
  const o = E.cubicInOut(prog(t, go, tEnd)) * (snap ? 1 - E.cubicIn(prog(t, hit - 0.42, hit)) : 1), land = snap && t > hit ? Math.exp(-(t - hit) * 6) * Math.sin((t - hit) * 20) : 0;
  let hi = -9, lo = 9; parts.forEach(({ g, tick }, i) => { const k = open(i, t), a = active(i, t), z = lerp(z0[i], z1[i] * (1 + 0.012 * Math.sin(t * 1.5 + i)), k); g.position.set(P ? 0.10 * a : 0, P ? -0.16 * a : 0.12 * a, z); hi = Math.max(hi, z); lo = Math.min(lo, z); if (tick) tick(t); });
  rods.forEach((r) => { r.scale.z = Math.max(0.01, hi - lo); r.position.z = (hi + lo) / 2; r.visible = o > 0.03; });
  pool.material.uniforms.uK.value = (dark ? (P ? 0.20 : 0.10) : 0.16) * lerp(0.4, 1, o); lampU.emissiveIntensity = (dark ? 2.4 : 0.7) * lerp(0.3, 1, o);
  yawG.position.set(0, YC + 0.018 * Math.sin(t * 1.3) - 0.04 * land, 0); if (P) yawG.rotation.y = (yaw0 + lerp(-30, -11, E.cubicInOut(prog(t, 0, tEnd))) + 22 * turn(t) + (snap ? lerp(0, 16, E.sineInOut(prog(t, hit - 0.2, S.d + 0.5))) : 0)) * DEG; else yawG.rotation.y = (-60 + lerp(34, -6, E.cubicInOut(prog(t, 0, tEnd))) + 13 * turn(t) + (snap ? lerp(0, 30, E.cubicInOut(prog(t, hit - 0.4, hit + 0.8))) : 0)) * DEG;
  S.light.rotate = lerp(-16, 16, u); const j = tours.findIndex((_, i) => active(i, t) > 0.5); void j; S.lens.focus = [0, YC, P ? 0.55 : 0.4];
} };
