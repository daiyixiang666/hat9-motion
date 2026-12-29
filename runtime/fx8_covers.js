// 九帽动效 · fx8 covers — the scenes of the six real-3D transitions (scripts/h9/fx/fx8_covers.py, engine: runtime/stage3d.js).
// Sections are cut out by name: one transition gets "common" plus its own section, pasted as the body of (S, cfg, THREE) => { … }.
// World: the page is the plane z = 0, its short side is 4 units, the lens looks straight at it from z = D. Time is remapped to each
// scene's own seconds (cut = 0), so a shortened window plays the same motion faster. Every state is a function of time alone.

//# common
const P = S.portrait, ASP = S.W / S.H, W = ASP < 1 ? 4 : 4 * ASP, H = ASP < 1 ? 4 / ASP : 4, DEG = Math.PI / 180;
const CUT = S.cue("cut", S.d / 2);
const tcol = (v, d) => { const k = v || d; return S.tokens[k] ? S.tokens[k].clone() : new THREE.Color(k); };
const lum = (c) => 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b;
const E = S.ease, c01 = (x) => Math.max(0, Math.min(1, x)), mix = S.lerp, sm = S.smooth;
// t (seconds in the window) → scene seconds: −a at the start, 0 on the cut, +b at the end
const clock = (a, b) => (t) => (t <= CUT ? (t / CUT - 1) * a : ((t - CUT) / Math.max(1e-6, S.d - CUT)) * b);
function lens(D) { S.cam.set({ target: [0, 0, 0], dist: D, az: 0, el: 0, fov: (2 * Math.atan(H / 2 / D)) / DEG, near: 0.05 }); S.cam.still(); return D; }
// what the page receives: only the shadow of the things in front of it
function shadowOnPage(z, key, dome) {
  const m = S.material({ color: "#000000", roughness: 1, transparent: true, depthWrite: false }, { key: "c8shade", uniforms: { cK: key, cD: dome }, pars: "uniform float cK, cD;", out: `{ float sk = 1.0, sd = 1.0;
    #if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 1
      sk = getShadow(directionalShadowMap[0], directionalLightShadows[0].shadowMapSize, directionalLightShadows[0].shadowBias, directionalLightShadows[0].shadowRadius, vDirectionalShadowCoord[0]);
      sd = getShadow(directionalShadowMap[1], directionalLightShadows[1].shadowMapSize, directionalLightShadows[1].shadowBias, directionalLightShadows[1].shadowRadius, vDirectionalShadowCoord[1]);
    #endif
    outgoingLight = vec3(0.0); diffuseColor.a = 1.0 - (1.0 - cK * (1.0 - sk)) * (1.0 - cD * (1.0 - sd)); }` });
  const g = S.mesh(new THREE.PlaneGeometry(W * 1.6, H * 1.6), m, { pos: [0, 0, z || 0] }); g.renderOrder = -10; g.userData.s3bg = true; g.receiveShadow = true; g.castShadow = false; g.userData.noShadow = true; return g;
}
const shadowRoom = (zMax, k = 1) => { S._shadowBox = new THREE.Box3(new THREE.Vector3(-W / 2 * k, -H / 2 * k, 0), new THREE.Vector3(W / 2 * k, H / 2 * k, zMax)); };
S.ground("none");

//# silk_sweep
// one sheet of satin, pulled by its gathered corner across the lens: the folds fan out from the hand, the free hem whips
const D = lens(8.2), col = tcol(cfg.color, "accent"), T = clock(0.60, 0.70);
const ang = ({ right: P ? 57 : 30, left: P ? 123 : 150, up: P ? 78 : 62, down: P ? -57 : -30 })[cfg.dir] * DEG, e1 = [Math.cos(ang), Math.sin(ang)];
const half = Math.abs(e1[0]) * W / 2 + Math.abs(e1[1]) * H / 2, cross = Math.abs(e1[1]) * W / 2 + Math.abs(e1[0]) * H / 2;      // half the frame along the pull, and across it
const mir = e1[0] * e1[1] < 0 ? -1 : 1;      // folds leaning the other way are lit from the other side
const L = half * 2 + 5.4, WC = cross * 2 * 2.1, W1 = cross * 2 * 1.32, k = lum(col);
S.rig("dark_stage", { key: { az: -52 * mir, el: 40, i: 3.1, c: 5000, size: 6 }, dome: { i: 0.8, c: "#ffffff" }, amb: 0.5, bloom: 0.02,
  env: { top: new THREE.Color(0.10, 0.10, 0.11), hor: new THREE.Color(0.05, 0.05, 0.055), pow: 0.6 },
  boxes: [{ az: -44 * mir, el: 34, w: 46, h: 40, c: 5600, i: 7.5, fall: 0.7, soft: 0.10 }, { az: 58 * mir, el: 8, w: 12, h: 90, c: 7500, i: 4.2, fall: 0.5, soft: 0.06 }, { az: -100 * mir, el: -10, w: 26, h: 80, c: 5000, i: 1.8, fall: 0.5, soft: 0.10 }, { az: 10 * mir, el: 78, w: 60, h: 18, c: 6500, i: 3.0, fall: 0.6, soft: 0.10 }, { az: 20 * mir, el: -58, w: 70, h: 20, c: 4300, i: 0.8, fall: 0.7, soft: 0.2 }] });
const u = { kL: L, kWC: WC, kW0: cross * 0.62, kW1: W1, kLead: 0, kT: 0, kTail: 0, kE: new THREE.Vector2(e1[0], e1[1]), kSeed: (cfg.seed || 0) * 3.7, kN: P ? 7.0 : 8.0 };
const FN = `uniform float kL, kWC, kW0, kW1, kLead, kT, kTail, kSeed, kN; uniform vec2 kE;
varying float vFold;
vec3 silk(vec2 q){
  float a = kL * 0.5 - q.x, v = q.y / kWC, A = a / kL;                                        // a = distance behind the pulled hem, v = across (−½ … ½)
  float wid = mix(kW0, kW1, smoothstep(0.0, 0.40, A)); wid *= 1.0 - 0.10 * smoothstep(0.8, 1.0, A) ;
  float slack = sqrt(max(0.0, kWC * kWC / (wid * wid) - 1.0));
  float w1 = s3n(vec3(v * 1.9 + 3.0, a * 0.16 - kT * 0.55, kSeed)), w2 = s3n(vec3(v * 4.3, a * 0.34 - kT * 0.9, kSeed + 5.0)), w3 = s3n(vec3(v * 3.1, a * 0.20 + kT * 0.3, kSeed + 9.0));
  float N = kN, ph = 6.2831853 * (v * N + 1.15 * w1 + 0.42 * w2), lam = wid / N, amp = lam * 0.30 * min(1.5, slack) * (0.72 + 0.75 * w3) * (1.0 - 0.35 * A);
  float ph2 = 6.2831853 * (v * N * 2.35 + a * 0.10 + 1.3 * w2 + 0.9 * w3), am2 = lam * 0.050 * (0.5 + 1.2 * smoothstep(-0.2, 0.5, w1));
  vFold = 0.75 * cos(ph) * min(1.0, amp / (lam * 0.22)) + 0.25 * cos(ph2);
  float z = amp * cos(ph) + am2 * cos(ph2), y = v * wid + amp * 0.86 * sin(ph) + am2 * 0.8 * sin(ph2), x = kLead - a;
  // the billow that runs down the sheet, larger towards the free hem
  float run = a * 0.72 - kT * 9.0, fr = smoothstep(0.25, 1.0, A); z += (0.24 + 0.62 * fr) * sin(run + v * 2.6 + w1 * 1.2) + 0.30 * s3n(vec3(v * 1.4, a * 0.42 - kT * 2.6, kSeed + 2.0));
  x += 0.20 * fr * cos(run + v * 2.6 + w1 * 1.2); y += 0.34 * fr * sin(run * 0.8 + 1.0);
  // the pulled hem dips to the page, the middle rides high, the free hem cracks towards the lens
  float up = 2.05 - 1.1 * exp(-a * 0.55); z += up + kTail * 2.1 * pow(smoothstep(0.70, 1.0, A), 2.0) - 0.9 * smoothstep(0.93, 1.0, A) * kTail;
  return vec3(x * kE.x - y * kE.y, x * kE.y + y * kE.x, max(z, 0.10));
}`;
const m = S.material({ color: col.clone().multiplyScalar(0.80), roughness: 0.34, metalness: 0.34, sheen: 0.5, sheenRoughness: 0.36, sheenColor: col.clone().lerp(new THREE.Color(1, 1, 1), 0.22), side: THREE.DoubleSide }, {
  key: "c8silk", uniforms: u, vpars: FN + "\nvarying vec3 vWarp;",
  vert: `vec2 q0 = position.xy; vec3 s0 = silk(q0), sx = silk(q0 + vec2(0.012, 0.0)) - s0, sy = silk(q0 + vec2(0.0, 0.012)) - s0; transformed = silk(q0);
  #ifdef STANDARD
    vNormal = normalize(normalMatrix * cross(sx, sy)); vWarp = normalize(sx);
  #else
    vWarp = sx;
  #endif`,
  pars: "uniform float kL, kWC; varying vec3 vWarp; varying float vFold;",
  color: `{ float eh = min(kL * 0.5 - abs(vS3P.x), kWC * 0.5 - abs(vS3P.y)); float hem = smoothstep(0.075, 0.066, eh) , st = (1.0 - smoothstep(0.0, 0.010, abs(eh - 0.074)));
    diffuseColor.rgb *= (1.0 - 0.45 * st) * mix(1.0, 0.86, hem); if (!gl_FrontFacing) diffuseColor.rgb *= 0.80; diffuseColor.rgb *= mix(0.42, 1.06, smoothstep(-0.85, 0.45, vFold)); }`,      // deep between two folds little light arrives
  rough: "if (!gl_FrontFacing) roughnessFactor += 0.12; roughnessFactor *= 1.0 + 0.10 * s3n(vS3P * vec3(3.0, 240.0, 1.0)) * s3fade(240.0);",
  normal: `{ vec3 b = normalize(normalMatrix * vWarp), t = cross(normal, b); float tl = length(t), r1 = fract(0.5 + s3i * 0.618034), z = (r1 < 0.5 ? sqrt(2.0 * r1) - 1.0 : 1.0 - sqrt(2.0 - 2.0 * r1)); vec2 c = vS3P.xy; float pl = s3n(vec3(c.x * 0.55, c.y * 5.2 + 0.8 * s3n(vec3(c * 0.7, 2.0)), 3.0)), fine = s3n(vec3(c.x * 1.3, c.y * 15.0, 7.0)), wv = s3n(vec3(c.x * 9.0, c.y * 120.0, 1.0)) * s3fade(120.0) + 0.6 * s3n(vec3(c.x * 150.0, c.y * 24.0, 5.0)) * s3fade(150.0);
    if (tl > 0.05) normal = normalize(normal + t / tl * (z * 0.24 + 0.20 * pl + 0.075 * fine + 0.10 * wv)); }`,
  post: `{ vec3 nw = inverseTransformDirection(normal, viewMatrix); float th = max(0.0, -dot(nw, s3keyD)); totalDiffuse += diffuseColor.rgb * s3keyC * 0.10 * th; totalSpecular *= mix(0.12, 1.0, smoothstep(0.03, 0.34, abs(dot(normal, normalize(vViewPosition))))); }`,      // no bright line where a fold turns away; thin cloth lets some light through
});
const cloth = S.mesh(new THREE.PlaneGeometry(L, WC, 760, 420), m); cloth.frustumCulled = false;
shadowOnPage(0, 0.62, 0.55); shadowRoom(3.4, 1.1);
S.boost(0, CUT * 0.7, 2); S.boost(CUT + (S.d - CUT) * 0.45, S.d, 3);
const U1 = m.userData.s3.uniforms, far = half + 1.7;      // the sheet is off the frame at both ends
return { update(uu, t) {
  const s = T(t), a = c01((s + 0.60) / 0.60), b = c01(s / 0.70);
  // pulled in fast, a breath at full cover, then the free hem is snatched away
  const lead = s < 0 ? mix(-far, half + 1.9, E.quadOut(a) * 0.82 + 0.18 * a) : mix(half + 1.9, far + L, 0.22 * b + 0.78 * E.quadIn(b));
  U1.kLead.value = lead; U1.kT.value = s; U1.kTail.value = sm(0.10, 0.75, b);
} };

//# turned
// a turned part: a closed profile [radius, height, fillet] swept about the axis z; straight stretches stay flat, corners get a small round
function turned(pr, seg, wob) {
  const n = pr.length, V = [], N = [], I = [], pts = [];
  for (let i = 0; i < n; i++) {
    const a = pr[(i + n - 1) % n], b = pr[i], c = pr[(i + 1) % n], f = b[2] ?? 0.008, d1 = [b[0] - a[0], b[1] - a[1]], d2 = [c[0] - b[0], c[1] - b[1]], l1 = Math.hypot(...d1), l2 = Math.hypot(...d2), q = Math.min(f, l1 * 0.45, l2 * 0.45);
    const n1 = [d1[1] / l1, -d1[0] / l1], n2 = [d2[1] / l2, -d2[0] / l2], p1 = [b[0] - (d1[0] / l1) * q, b[1] - (d1[1] / l1) * q], p2 = [b[0] + (d2[0] / l2) * q, b[1] + (d2[1] / l2) * q], K = 5;
    for (let k = 0; k <= K; k++) { const t = k / K, m = 1 - t, r = m * m * p1[0] + 2 * m * t * b[0] + t * t * p2[0], z = m * m * p1[1] + 2 * m * t * b[1] + t * t * p2[1], x = m * n1[0] + t * n2[0], y = m * n1[1] + t * n2[1], l = Math.hypot(x, y) || 1; pts.push([r, z, x / l, y / l]); }
  }
  const M = pts.length; for (let j = 0; j <= seg; j++) { const a = (j / seg) * Math.PI * 2, c = Math.cos(a), s = Math.sin(a); for (const p of pts) { const w = wob ? wob(a, p[0], p[1]) : null, r = p[0] + (w ? w[0] : 0), nr = p[2], nt = w ? w[1] * p[2] : 0, l = Math.hypot(nr, nt, p[3]) || 1; V.push(r * c, r * s, p[1]); N.push((nr * c - nt * s) / l, (nr * s + nt * c) / l, p[3] / l); } }
  for (let j = 0; j < seg; j++) for (let i = 0; i < M; i++) { const a = j * M + i, b = j * M + ((i + 1) % M), c = a + M, d = b + M; I.push(a, c, b, b, c, d); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(V, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(N, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(new Float32Array((V.length / 3) * 2), 2)); g.setIndex(I); return g;
}
// lathe-turned metal: every groove runs round the axis, so a lamp shows as two bright fans that stay put while the ring spins
const lathe = (key, color, rough, spread, extra = {}) => S.material({ color, metalness: 1, roughness: rough, side: THREE.DoubleSide, ...(extra.three || {}) }, { key: "c8turn" + key, uniforms: extra.uniforms || {}, pars: "float grv(vec3 p){ float r = length(p.xy); return s3n(vec3(r * 210.0, p.z * 210.0, 1.0)) * s3fade(210.0) + 0.8 * s3n(vec3(r * 74.0, p.z * 74.0, 5.0)) * s3fade(74.0) + 0.5 * s3n(vec3(r * 23.0, p.z * 23.0, 9.0)); }\n" + (extra.pars || ""),
  color: "diffuseColor.rgb *= 1.0 + 0.12 * grv(vS3P);" + (extra.color || ""), rough: "roughnessFactor *= 1.0 + 0.35 * s3fbm(vS3P * 2.6) + 0.25 * max(0.0, s3n(vS3P * 9.0));" + (extra.rough || ""),
  normal: `{ vec3 tau = normalize(normalMatrix * vec3(-vS3P.y, vS3P.x, 0.0)), t = cross(normal, tau); float r1 = fract(0.5 + s3i * 0.618034), z = (r1 < 0.5 ? sqrt(2.0 * r1) - 1.0 : 1.0 - sqrt(2.0 - 2.0 * r1)); normal = normalize(normal + t * (z * ${spread.toFixed(3)} + ${(spread * 0.32).toFixed(3)} * grv(vS3P + 3.0))); }` + (extra.normal || "") });

//# vol
const VOL = window.__c8vol || (window.__c8vol = (() => {      // one tileable block: r = soft shapes, g and a = round domes with sharp creases between them (two takes), b = the same at half the size
  const n = 64, D8 = new Uint8Array(n * n * n * 4), R = S.random(5), feet = (f) => { const p = new Float32Array(f * f * f * 3); for (let i = 0; i < p.length; i++) p[i] = R(); return p; }, C = [[4, feet(4)], [8, feet(8)], [4, feet(4)]], G = [4, 8].map((f) => { const v = new Float32Array(f * f * f); for (let i = 0; i < v.length; i++) v[i] = R(); return [f, v]; });
  const val = (x, y, z, f, v) => { x *= f; y *= f; z *= f; const X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z), q = (t) => t * t * (3 - 2 * t), a = q(x - X), b = q(y - Y), c = q(z - Z), at = (i, j, k) => v[((X + i) % f) + f * (((Y + j) % f) + f * ((Z + k) % f))], l = (p, r, u) => p + (r - p) * u; return l(l(l(at(0, 0, 0), at(1, 0, 0), a), l(at(0, 1, 0), at(1, 1, 0), a), b), l(l(at(0, 0, 1), at(1, 0, 1), a), l(at(0, 1, 1), at(1, 1, 1), a), b), c); };
  const dome = (x, y, z, f, p) => { x *= f; y *= f; z *= f; const X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z); let m = 9; for (let k = -1; k <= 1; k++) for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) { const a = (X + i + f) % f, b = (Y + j + f) % f, c = (Z + k + f) % f, o = (a + f * (b + f * c)) * 3, dx = X + i + p[o] - x, dy = Y + j + p[o + 1] - y, dz = Z + k + p[o + 2] - z, d = dx * dx + dy * dy + dz * dz; if (d < m) m = d; } return 1 - Math.min(1, m); };
  let w = 0; for (let z = 0; z < n; z++) for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const a = x / n, b = y / n, c = z / n; D8[w++] = 255 * (0.66 * val(a, b, c, ...G[0]) + 0.34 * val(a, b, c, ...G[1])); for (const [f, p] of C) D8[w++] = 255 * dome(a, b, c, f, p); }
  const t = new THREE.Data3DTexture(D8, n, n, n); t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = t.wrapT = t.wrapR = THREE.RepeatWrapping; t.unpackAlignment = 1; t.needsUpdate = true; return t; })());

//# ring_math
// the flight of the ring as plain numbers: the 3D scene and the page's clip-path both read it, so they can never disagree
const RING = (() => {
  const R0 = 1.04, R1 = 1.56, D = 8.2, A = 0.82, B = 0.34, c1 = (x) => Math.max(0, Math.min(1, x)), mx = (a, b, u) => a + (b - a) * u;
  const out3 = (u) => 1 - (1 - c1(u)) ** 3, io = (u) => { u = c1(u); return u * u * (3 - 2 * u); };
  function pose(s, side, H, por) {      // s = seconds from the cut (−A … +B); side = +1 comes from the right, −1 from the left
    const u = c1((s + A) / 0.54), e = out3(u), k = c1((s + 0.16) / (B + 0.10)), fly = Math.pow(k, 2.7), dip = io((s + 0.34) / 0.2) * (1 - io((s + 0.12) / 0.16));
    const x = side * mx(por ? 3.3 : 5.2, 0, e), y = mx(por ? -2.5 : -1.3, 0, Math.sin(e * Math.PI / 2)) + (1 - e) * e * 1.1, z = mx(4.4, 1.35, out3(u * 0.94 + 0.06)) - 0.35 * dip + fly * 8.0;
    const ry = side * mx(-1.95, 0, 1 - Math.pow(1 - u, 2.2)) + side * 0.10 * Math.sin((s + 0.30) * 5.2) * io((s + 0.42) / 0.2) * (1 - k), rx = mx(0.85, 0, e) - 0.10 * dip, sp = side * (mx(1.9, 0, e) - 0.5 * s);
    const cx = Math.cos(rx), sx = Math.sin(rx), cy = Math.cos(ry), sy = Math.sin(ry);      // rotation = Rx · Ry (the spin about the ring's own axis does not move its circles)
    return { x, y, z, rx, ry, sp, e, k, X: [cy, sx * sy, -cx * sy], Y: [0, cx, sx], N: [sy, -sx * cy, cx * cy] };
  }
  function path(p, r, dz, w, h, H, n = 120) {      // the circle of radius r at axial offset dz → frame pixels, or null when it is not in front of the lens
    const f = (h / H) * D, o = [];
    for (let i = 0; i < n; i++) { const a = (i / n) * Math.PI * 2, c = Math.cos(a) * r, q = Math.sin(a) * r, X = p.x + p.X[0] * c + p.Y[0] * q + p.N[0] * dz, Y = p.y + p.X[1] * c + p.Y[1] * q + p.N[1] * dz, Z = D - (p.z + p.X[2] * c + p.Y[2] * q + p.N[2] * dz); if (Z < 0.12) return null; o.push([w / 2 + (X * f) / Z, h / 2 - (Y * f) / Z]); }
    return o;
  }
  return { R0, R1, D, A, B, pose, path };
})();

//# ring_portal
// a turned steel ring swings in from beside the lens, settles in front of the page, and the camera goes through it
lens(RING.D); const T = clock(RING.A, RING.B), side = cfg.dir === "left" ? 1 : -1, acc = tcol(cfg.color, "accent"), R0 = RING.R0, R1 = RING.R1;
S.rig("dark_stage", { key: { az: -46, el: 44, i: 2.6, c: 5000, size: 5 }, dome: { i: 0.55, c: "#ffffff" }, amb: 0.45, bloom: 0.05, bloomAt: 1.6,
  env: { top: new THREE.Color(0.055, 0.058, 0.066), hor: new THREE.Color(0.030, 0.031, 0.036), pow: 0.6 },
  boxes: [{ az: -42, el: 32, w: 40, h: 30, c: 5600, i: 11, fall: 0.6, soft: 0.05 }, { az: 52, el: -14, w: 13, h: 60, c: 9000, i: 8, fall: 0.5, soft: 0.05 }, { az: 30, el: 62, w: 34, h: 12, c: 6500, i: 7, fall: 0.5, soft: 0.05 }, { az: -70, el: -40, w: 40, h: 16, c: 3800, i: 3.2, fall: 0.6, soft: 0.08 }, { az: -8, el: 24, w: 22, h: 9, c: 5600, i: 6.0, fall: 0.6, soft: 0.06 }, { az: 10, el: -26, w: 26, h: 7, c: 9000, i: 3.2, fall: 0.6, soft: 0.06 },
    { az: 118, el: 20, w: 20, h: 80, c: 7500, i: 6, fall: 0.4, soft: 0.05 }, { az: -122, el: 12, w: 18, h: 80, c: 4300, i: 5, fall: 0.4, soft: 0.05 }] });
const G = S.add(new THREE.Group()), spin = new THREE.Group(); G.add(spin);
const dark = lathe("flange", "#6a6e76", 0.24, 0.36, { uniforms: { rA: acc }, pars: `uniform vec3 rA;
  vec3 tick(vec3 p){ float r = length(p.xy), a = degrees(atan(p.y, p.x)) + 360.0, k6 = abs(fract(a / 6.0 + 0.5) - 0.5) * 6.0, k30 = abs(fract(a / 30.0 + 0.5) - 0.5) * 30.0, w = 0.0045 / r * 57.3; float lo = ${(R0 + 0.225).toFixed(3)};
    float on = step(0.17, p.z), mi = on * (1.0 - smoothstep(w * 0.8, w * 1.25, k6)) * smoothstep(lo - 0.002, lo + 0.002, r) * (1.0 - smoothstep(lo + 0.043, lo + 0.047, r)), ma = on * (1.0 - smoothstep(w * 1.7, w * 2.2, k30)) * smoothstep(lo - 0.026, lo - 0.022, r) * (1.0 - smoothstep(lo + 0.068, lo + 0.072, r)); return vec3(max(mi, ma), ma, a); }`,
  color: "{ vec3 k = tick(vS3P); diffuseColor.rgb = mix(diffuseColor.rgb, k.y > 0.5 ? rA * 0.9 : vec3(0.78), k.x); }", rough: "{ vec3 k = tick(vS3P); metalnessFactor = mix(metalnessFactor, 0.0, k.x); roughnessFactor = mix(roughnessFactor, 0.55, k.x); }" });
const steel = lathe("steel", "#c9ccd2", 0.17, 0.16), bright = lathe("bright", "#e4e6ea", 0.07, 0.05), bore = lathe("bore", "#8d9198", 0.20, 0.22);
// outer band with a coin edge, the dark flange with its scale, a bright inner bezel, the ribbed bore
const KN = 132, knurl = (a, r) => { const k = r > R1 - 0.004 ? 1 : 0, c = Math.cos(a * KN); return [k * 0.013 * (Math.pow(0.5 + 0.5 * c, 0.6) - 0.5), k * 0.9 * Math.sin(a * KN)]; };
const parts = [
  S.mesh(turned([[R1 - 0.085, -0.20], [R1 - 0.03, -0.20, 0.012], [R1, -0.165, 0.004], [R1, 0.120, 0.004], [R1 - 0.03, 0.160, 0.010], [R1 - 0.085, 0.160, 0.006]], 1584, knurl), steel, { parent: spin }),
  S.mesh(turned([[R0 + 0.16, -0.19], [R1 - 0.092, -0.19], [R1 - 0.092, 0.178, 0.004], [R1 - 0.112, 0.200, 0.004], [R0 + 0.205, 0.200, 0.004], [R0 + 0.19, 0.185, 0.003], [R0 + 0.16, 0.185]], 360), dark, { parent: spin }),
  S.mesh(turned([[R0 + 0.03, -0.24], [R0 + 0.14, -0.24, 0.02], [R0 + 0.14, 0.205, 0.004], [R0 + 0.115, 0.235, 0.006], [R0 + 0.075, 0.235, 0.006], [R0 + 0.022, 0.175, 0.006], [R0 + 0.022, 0.10]], 360), bright, { parent: spin }),
];
{ const pr = [[R0 + 0.035, -0.235]]; pr.push([R0 + 0.035, 0.13]); for (let k = 0; k < 7; k++) { const z = 0.125 - k * 0.05; pr.push([R0 + 0.002, z, 0.004], [R0 + 0.002, z - 0.018, 0.004], [R0 + 0.020, z - 0.024, 0.003], [R0 + 0.020, z - 0.044, 0.003]); } parts.push(S.mesh(turned(pr, 360), bore, { parent: spin })); }
const tube = S.mat.neon({ color: acc, power: 2.2 }), lamp = S.mesh(new THREE.TorusGeometry(R0 + 0.163, 0.011, 12, 300), tube, { pos: [0, 0, 0.196], parent: spin }); lamp.userData.noShadow = true;
// eight cap screws, sunk into the flange
{ const c = new THREE.Shape(); c.absarc(0, 0, 0.044, 0, Math.PI * 2); const h = new THREE.Path(); for (let k = 0; k <= 6; k++) { const a = (k / 6) * Math.PI * 2; h[k ? "lineTo" : "moveTo"](Math.cos(a) * 0.022, Math.sin(a) * 0.022); } c.holes.push(h);
  const g = new THREE.ExtrudeGeometry(c, { depth: 0.024, bevelEnabled: true, bevelSize: 0.005, bevelThickness: 0.005, bevelSegments: 3, curveSegments: 28 }), floor = new THREE.CircleGeometry(0.03, 24), seat = new THREE.RingGeometry(0.044, 0.060, 40), black = S.material({ color: "#08090a", roughness: 0.8 }, { key: "c8black" });
  const screw = S.mat.chrome({ color: "#b9bdc4", rough: 0.16 }), Rm = R0 + 0.350; for (let k = 0; k < 8; k++) { const a = ((k + 0.5) / 8) * Math.PI * 2, x = Math.cos(a) * Rm, y = Math.sin(a) * Rm; const s = S.mesh(g, screw, { pos: [x, y, 0.186], rot: [0, 0, k * 1.7], parent: spin }); void s; S.mesh(floor, black, { pos: [x, y, 0.190], parent: spin }); S.mesh(seat, black, { pos: [x, y, 0.2006], parent: spin }); } }
// the page around the ring: its shadow, and the light going down as the camera starts to move; inside, only the depth of the rim
const veil = shadowOnPage(0, 0.66, 0.5), vh = veil.material.userData.s3; Object.assign(vh.uniforms, { vC: { value: new THREE.Vector3() }, vN: { value: new THREE.Vector3(0, 0, 1) }, vK: { value: new THREE.Vector4(R0, (R0 + R1) / 2, 0, 0) } }); vh.key = "own|c8veil"; vh.pars += "uniform vec3 vC, vN; uniform vec4 vK;";
vh.out = vh.out.replace(/\}\s*$/, ` vec3 ray = vS3W - cameraPosition; float den = dot(ray, vN), tt = dot(vC - cameraPosition, vN) / (abs(den) < 1e-5 ? 1e-5 : den), rr = length(cameraPosition + ray * tt - vC); float ins = tt > 0.0 && tt < 40.0 ? 1.0 - step(vK.y, rr) : 0.0;
  diffuseColor.a = mix(1.0 - (1.0 - diffuseColor.a) * (1.0 - vK.z), 0.55 * pow(smoothstep(vK.x * 0.80, vK.x, rr), 2.0) * vK.w, ins); }`);
S._shadowBox = new THREE.Box3(new THREE.Vector3(-W / 2, -H / 2, 0), new THREE.Vector3(W / 2, H / 2, 2.6)); S.boost(0, CUT * 0.45, 3); S.boost(CUT, S.d, 3);
return { update(uu, t) {
  const s = T(t), p = RING.pose(s, side, H, P); G.position.set(p.x, p.y, p.z); G.rotation.set(p.rx, p.ry, 0, "XYZ"); spin.rotation.z = p.sp; G.visible = p.z < RING.D + 0.4;
  const v = vh.uniforms; v.vC.value.set(p.x, p.y, p.z); v.vN.value.set(...p.N); v.vK.value.z = (S.dark ? 0.42 : 0.26) * sm(0.0, 0.55, p.k); v.vK.value.w = 1 - sm(0.5, 0.95, p.k); veil.visible = p.z < RING.D - 0.6; tube.userData.gain = 1;
} };

//# ball_flood
// a real pile: the balls lie packed under the frame, a floor drives them up to the lens, then it opens and they drop out
lens(9.4); const A0 = 0.62, B0 = 0.74, T = clock(A0, B0), acc = tcol(cfg.color, "accent"), sd = cfg.dir === "left" ? -1 : 1, fall = cfg.dir === "down";
S.rig("dark_stage", { key: { az: -38, el: 52, i: 3.0, c: 5000, size: 9 }, dome: { i: 1.25, c: "#ffffff" }, amb: 0.42, bloom: 0.015,
  env: { top: new THREE.Color(0.34, 0.35, 0.37), hor: new THREE.Color(0.13, 0.13, 0.14), pow: 0.7 },
  boxes: [{ az: -36, el: 46, w: 44, h: 34, c: 5600, i: 7, fall: 0.5, soft: 0.04 }, { az: 62, el: 18, w: 14, h: 70, c: 7500, i: 3.4, fall: 0.4, soft: 0.04 }, { az: 178, el: 40, w: 80, h: 26, c: 6500, i: 4, fall: 0.5, soft: 0.08 }, { az: 8, el: -50, w: 60, h: 24, c: 3800, i: 0.7, fall: 0.6, soft: 0.2 }] });
const rnd = S.random(41 + (cfg.seed || 0)), Z0 = 0.05, Z1 = 2.35, XW = W / 2 + 0.42, DEEP = H + (P ? 1.25 : 2.1), R = [], G9 = 62;
// sizes: a few big ones, many middle ones, small ones to close the gaps
let vol = 0; const room = XW * 2 * (Z1 - Z0) * DEEP * 0.70; while (vol < room) { const k = rnd(), r = k < 0.10 ? mix(0.44, 0.54, rnd()) : k < 0.55 ? mix(0.28, 0.38, rnd()) : mix(0.17, 0.24, rnd()); R.push(r); vol += 4.18879 * r * r * r; }
const NB = R.length, bed = -H / 2 - DEEP - 0.35, cell = 1.1, GX = Math.ceil((XW * 2 + 2) / cell), GZ = Math.ceil((Z1 + 2) / cell), GY = Math.ceil((DEEP * 2 + H + 14) / cell), head = new Int32Array(GX * GY * GZ), nxt = new Int32Array(NB);
const at = (() => {
  const floorAt = (s, x) => { const u = c01((s + A0) / (A0 - 0.06)), e = 0.5 * u * u * (3 - 2 * u) + 0.5 * (1 - (1 - u) ** 2.4); return mix(bed, -H / 2 - 0.55, e) + (1 - u) * u * 2.6 * sd * (x / XW) * -1; };
  const solve = (P3, V, fy, open, its, wall) => {
    for (let it = 0; it < its; it++) {
      head.fill(-1); const ix = (i) => Math.max(0, Math.min(GX - 1, ((P3[i * 3] + XW + 1) / cell) | 0)), iy = (i) => Math.max(0, Math.min(GY - 1, ((P3[i * 3 + 1] + H / 2 + DEEP + 9) / cell) | 0)), iz = (i) => Math.max(0, Math.min(GZ - 1, ((P3[i * 3 + 2] + 1) / cell) | 0));
      for (let i = 0; i < NB; i++) { const c = ix(i) + GX * (iy(i) + GY * iz(i)); nxt[i] = head[c]; head[c] = i; }
      for (let i = 0; i < NB; i++) { const X = ix(i), Y = iy(i), Z = iz(i);
        for (let dz = -1; dz <= 1; dz++) for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) { const cx = X + dx, cy = Y + dy, cz = Z + dz; if (cx < 0 || cy < 0 || cz < 0 || cx >= GX || cy >= GY || cz >= GZ) continue;
          for (let j = head[cx + GX * (cy + GY * cz)]; j >= 0; j = nxt[j]) { if (j <= i) continue; const a = i * 3, b = j * 3, ex = P3[b] - P3[a], ey = P3[b + 1] - P3[a + 1], ez = P3[b + 2] - P3[a + 2], rr = R[i] + R[j], d2 = ex * ex + ey * ey + ez * ez; if (d2 >= rr * rr || d2 < 1e-9) continue;
            const d = Math.sqrt(d2), k = (rr - d) / d * 0.86, mi = R[i] ** 3, mj = R[j] ** 3, wi = mj / (mi + mj), wj = 1 - wi; P3[a] -= ex * k * wi; P3[a + 1] -= ey * k * wi; P3[a + 2] -= ez * k * wi; P3[b] += ex * k * wj; P3[b + 1] += ey * k * wj; P3[b + 2] += ez * k * wj; } } }
      for (let i = 0; i < NB; i++) { const a = i * 3, r = R[i]; P3[a] = Math.max(-XW + r * 0.6, Math.min(XW - r * 0.6, P3[a])); P3[a + 2] = Math.max(Z0 + r, Math.min(Math.max(Z1 - r * 0.2, Z0 + r), P3[a + 2])); const f = fy(P3[a]); if (Math.abs(P3[a]) > open && P3[a + 1] < f + r && P3[a + 1] > f - 1.6) P3[a + 1] = f + r; }
    } };
  return S.bake({ dt: 1 / 240,      // kept by the engine when the scene is built a second time, so init rolls its own dice
    duration: A0 + B0 + 0.02,
    init: () => { const rnd = S.random(43 + (cfg.seed || 0)), P3 = new Float32Array(NB * 3), V = new Float32Array(NB * 3), Q = new Float32Array(NB * 4); for (let i = 0; i < NB; i++) { P3[i * 3] = (rnd() * 2 - 1) * (XW - R[i]); P3[i * 3 + 1] = bed + 0.3 + rnd() * DEEP * 1.12; P3[i * 3 + 2] = mix(Z0 + R[i], Z1 - R[i] * 0.4, rnd()); const l = [rnd() - 0.5, rnd() - 0.5, rnd() - 0.5, rnd() - 0.5], n = Math.hypot(...l); for (let k = 0; k < 4; k++) Q[i * 4 + k] = l[k] / n; }
      for (let k = 0; k < 150; k++) { for (let i = 0; i < NB; i++) P3[i * 3 + 1] -= 0.012; solve(P3, V, () => bed, -1, 1); } return { P3, V, Q, O: new Float32Array(NB * 3) }; },
    step: (st, dt, t0) => { const s = t0 + dt - A0, { P3, V, Q, O } = st, open = s > 0.10 ? mix(0, XW + 1.5, E.quadIn(c01((s - 0.10) / 0.16))) : -1, fy = (x) => floorAt(s, x), g = s > 0.10 ? G9 * 1.25 : G9; O.set(P3);
      for (let i = 0; i < NB; i++) { const a = i * 3; V[a + 1] -= g * dt; for (let k = 0; k < 3; k++) P3[a + k] += V[a + k] * dt; } solve(P3, V, fy, open, 4);
      for (let i = 0; i < NB; i++) { const a = i * 3, q = i * 4; for (let k = 0; k < 3; k++) { V[a + k] = Math.max(-34, Math.min(34, (P3[a + k] - O[a + k]) / dt)) * 0.9985; }
        const wz = -V[a] / R[i] * 0.55, wx = V[a + 1] / R[i] * 0.22 * (i % 2 ? 1 : -1), h = dt * 0.5, x = Q[q], y = Q[q + 1], z = Q[q + 2], w = Q[q + 3]; Q[q] = x + h * (wx * w - wz * y); Q[q + 1] = y + h * (wz * x - wx * z); Q[q + 2] = z + h * (wz * w + wx * y); Q[q + 3] = w - h * (wx * x + wz * z); const n = Math.hypot(Q[q], Q[q + 1], Q[q + 2], Q[q + 3]); for (let k = 0; k < 4; k++) Q[q + k] /= n; } },
    sample: (st) => { const o = new Float32Array(NB * 7); for (let i = 0; i < NB; i++) { o.set(st.P3.subarray(i * 3, i * 3 + 3), i * 7); o.set(st.Q.subarray(i * 4, i * 4 + 4), i * 7 + 3); } return o; } });
})();
// colours: the accent leads, two neighbours, a light and a dark neutral keep it from looking like a toy box
const paper = new THREE.Color(0.86, 0.84, 0.80), ink = new THREE.Color(0.035, 0.036, 0.042), near = S.hue(acc, { shift: 26, l: 0.76 }), far = S.hue(acc, { shift: -26, l: 0.52 }), COL = [acc, acc, paper, near, acc, ink, far, paper, acc, near];
const kind = [], cols = []; for (let i = 0; i < NB; i++) { const k = rnd(); kind.push(k < 0.52 ? 0 : k < 0.92 ? 1 : 2); const c = COL[Math.floor(rnd() * COL.length)].clone(), l = mix(0.86, 1.08, rnd()); cols.push(c.multiplyScalar(l)); }
const hook = { vpars: "varying vec3 vBall; varying float vId;", vert: "vBall = position; vId = fract(float(gl_InstanceID) * 0.618034 + 0.13);", pars: "varying vec3 vBall; varying float vId;",
  color: `{ vec3 b = normalize(vBall); float seam = 1.0 - smoothstep(0.004, 0.012, abs(b.y)), band = smoothstep(0.30, 0.31, abs(b.y)) , st = step(0.72, vId); diffuseColor.rgb = mix(diffuseColor.rgb, mix(vec3(0.86, 0.84, 0.80), diffuseColor.rgb, band), st);
    diffuseColor.rgb *= 1.0 - 0.35 * seam * (1.0 - st); float sc = smoothstep(0.35, 0.75, s3fbm(b * 3.0 + vId * 40.0)); diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * 0.72 + 0.035, sc * 0.55);
    diffuseColor.rgb *= mix(0.16, 1.0, smoothstep(0.05, 1.75, vS3W.z)); }`,      // the rows behind stand in the shade of the ones in front
  rough: "{ vec3 b = normalize(vBall); roughnessFactor = clamp(roughnessFactor * (1.0 + 0.7 * s3fbm(b * 4.0 + vId * 30.0)) + 0.18 * smoothstep(0.62, 0.8, s3ridge(b * vec3(9.0, 3.0, 9.0) + vId * 20.0)), 0.03, 1.0); }" };
const mats = [S.material({ color: "#ffffff", roughness: 0.62, sheen: 0.3, sheenRoughness: 0.6 }, { key: "c8ballA", ...hook, bump: "return 0.0006 * s3n(p * 46.0) * s3fade(46.0);" }), S.material({ color: "#ffffff", roughness: 0.22, clearcoat: 0.8, clearcoatRoughness: 0.08 }, { key: "c8ballB", ...hook }), S.material({ color: "#ffffff", roughness: 0.12, metalness: 1 }, { key: "c8ballC", ...hook })];
const geo = new THREE.SphereGeometry(1, 40, 26), sets = [0, 1, 2].map((k) => { const ids = []; for (let i = 0; i < NB; i++) if (kind[i] === k) ids.push(i); return { ids, m: S.instances(geo, mats[k], Math.max(1, ids.length)) }; });
// between tightly packed balls there is only shadow: this closes the last pinholes while the pile is shut
const gap = S.mesh(new THREE.PlaneGeometry(W * 1.3, H * 1.3), new THREE.MeshBasicMaterial({ color: acc.clone().multiplyScalar(0.035), transparent: true, opacity: 0 }), { pos: [0, 0, 0.03] }); gap.renderOrder = -5; gap.userData.noShadow = true;
shadowOnPage(0, 0.78, 0.72); shadowRoom(2.5, 1.15); S.lens.blur = 9; S.focus([0, 0, 1.7]);
S.cam.shake(9, { t0: CUT * 0.90, decay: 9, freq: 9 });
return { update(uu, t) {
  const s = T(t), q = at(s + A0); for (const { ids, m } of sets) if (ids.length) m.update((k, o) => { const i = ids[k], a = i * 7; o.pos.set(q[a], q[a + 1], q[a + 2]); o.quat.set(q[a + 3], q[a + 4], q[a + 5], q[a + 6]).normalize(); o.scale = R[i]; if (!m.__c) o.color = cols[i]; }); for (const x of sets) x.m.__c = true;
  gap.material.opacity = sm(-0.19, -0.11, s) * (1 - sm(0.19, 0.25, s)); gap.visible = gap.material.opacity > 0;
} };

//# paper_storm
// loose sheets pour out of the distance at the lens; one slaps flat onto it, trembles, and the wind takes it from one corner
const D = lens(8.2), A0 = 0.66, B0 = 0.66, T = clock(A0, B0), acc = tcol(cfg.color, "accent"), sd = cfg.dir === "left" ? -1 : 1, rnd = S.random(71 + (cfg.seed || 0));
S.rig("dark_stage", { key: { az: -58, el: 38, i: S.dark ? 3.5 : 4.1, c: 5600, size: 4 }, dome: { i: S.dark ? 0.9 : 1.15, c: "#ffffff" }, amb: S.dark ? 0.52 : 0.66, bloom: 0.01,
  env: { top: new THREE.Color(0.55, 0.57, 0.60), hor: new THREE.Color(0.24, 0.24, 0.25), pow: 0.7 }, boxes: [{ az: -50, el: 40, w: 60, h: 50, c: 5600, i: 3.0, fall: 0.6, soft: 0.12 }, { az: 70, el: 10, w: 26, h: 80, c: 7500, i: 1.4, fall: 0.5, soft: 0.12 }] });
// what is printed on them: a coloured head, lines of text, a small chart (grey bars, never fake words)
const PRINT = `
float bar(vec2 p, vec2 a, vec2 b, float e){ vec2 q = smoothstep(a - e, a + e, p) * (1.0 - smoothstep(b - e, b + e, p)); return q.x * q.y; }
vec4 sheet(vec2 p, float id){      // p: 0…1, y up → rgb, ink
  float e = max(0.0015, fwidth(p.y) * 0.7), k = 0.0; vec3 c = vec3(0.10); float row = floor((0.80 - p.y) / 0.034), fy = fract((0.80 - p.y) / 0.034), len = 0.62 + 0.26 * s3h3(vec3(row, id * 91.0, 2.0)).x; if (s3h3(vec3(row, id * 91.0, 5.0)).x < 0.16) len *= 0.45;
  bool chart = id > 0.55 && p.y < 0.44 && p.y > 0.20; if (row >= 0.0 && p.y > 0.09 && !chart) k = 0.62 * smoothstep(0.12, 0.12 + e / 0.034, fy) * (1.0 - smoothstep(0.50, 0.50 + e / 0.034, fy)) * smoothstep(0.10 - e, 0.10 + e, p.x) * (1.0 - smoothstep(len - e, len + e, p.x));
  if (chart) { float n = floor((p.x - 0.12) / 0.095), fx = fract((p.x - 0.12) / 0.095), h = 0.20 + 0.20 * s3h3(vec3(n, id * 57.0, 8.0)).x; if (n >= 0.0 && n < 8.0) { k = step(0.14, fx) * step(fx, 0.82) * step(p.y, h); c = n == 5.0 ? pInk : vec3(0.22); } }
  float hd = bar(p, vec2(0.10, 0.845), vec2(0.10 + 0.30 + 0.3 * id, 0.895), e); if (hd > 0.5) c = pInk; return vec4(c, max(k, hd)); }`;
const N = 760, SW = 1.15, SH = 1.63, F = []; for (let i = 0; i < N; i++) { const late = i < 26, a = rnd() * Math.PI * 2, r = Math.sqrt(mix(0.10, 1, rnd()));      // nothing flies straight through the lens
   F.push({ late, x: Math.cos(a) * r * (P ? 6.2 : 9.4), y: Math.sin(a) * r * (P ? 9.0 : 6.0), z: mix(-58, 6, Math.pow(rnd(), 0.72)), v: mix(34, 58, rnd()), a: [rnd() * 6.3, rnd() * 6.3, rnd() * 6.3], w: [(rnd() - 0.5) * 17, (rnd() - 0.5) * 17, (rnd() - 0.5) * 9], k: mix(0.55, 1.05, rnd()), t: rnd() }); }
const BEND = `varying vec2 vUv2; varying float vId;`, bendV = `vId = fract(float(gl_InstanceID) * 0.618034 + 0.37); vUv2 = position.xy / vec2(${SW.toFixed(2)}, ${SH.toFixed(2)}) + 0.5;
  { float b = 0.75 * sin(vId * 40.0 + s3time * (6.0 + 9.0 * vId)), c = 0.42 * sin(vId * 77.0 + s3time * 11.0), an = vId * 6.2831, q = position.x * cos(an) + position.y * sin(an); transformed.z += b * q * q + c * 0.12 * sin(position.y * 5.0 + s3time * 16.0 + vId * 20.0);
  #ifdef STANDARD
    vec3 nb = normalize(vec3(-2.0 * b * q * cos(an), -2.0 * b * q * sin(an) - c * 0.60 * cos(position.y * 5.0 + s3time * 16.0 + vId * 20.0), 1.0)); vNormal = normalize(normalMatrix * mat3(instanceMatrix) * nb);
  #endif
  }`;
const pv = { pInk: acc, pTone: tcol(null, "bg") }, pm = S.material({ color: "#f8f6f0", roughness: 0.88, specularIntensity: 0.3, side: THREE.DoubleSide }, { key: "c8paper", uniforms: pv, vpars: BEND, vert: bendV, pars: "uniform vec3 pInk; varying vec2 vUv2; varying float vId;\n" + PRINT,
  color: "{ vec4 k = sheet(vUv2, vId); if (gl_FrontFacing) diffuseColor.rgb = mix(diffuseColor.rgb, k.rgb, k.a); else diffuseColor.rgb = mix(diffuseColor.rgb, k.rgb, k.a * 0.10); diffuseColor.rgb *= 0.90 + 0.12 * vId; }",
  post: "{ vec3 nw = inverseTransformDirection(normal, viewMatrix); totalDiffuse += diffuseColor.rgb * s3keyC * 0.13 * max(0.0, -dot(nw, s3keyD)); }" });
const storm = S.instances(new THREE.PlaneGeometry(SW, SH, 10, 12), pm, N);
// the one that hits the lens: a fine mesh, all of its motion in the vertex step
const ZL = 6.45, hw = (W / 2) * (D - ZL) / D, hh = (H / 2) * (D - ZL) / D, LW = hw * 2 * (P ? 1.52 : 1.30), LH = hh * 2 * (P ? 1.28 : 1.52);
const Lf = `uniform float lS, lSide; uniform vec2 lSize;
vec3 leaf(vec2 q){      // lS = scene seconds from the cut
  vec2 n = q / lSize; float r2 = dot(n, n) * 4.0;
  float ap = clamp((lS + 0.46) / 0.29, 0.0, 1.0), far = 1.0 - ap * ap * (1.6 - 0.6 * ap), hit = lS + 0.17;                 // flying in: the middle leads, the edges trail
  float slap = hit < 0.0 ? 0.0 : 1.0 - exp(-max(0.0, hit - 0.030 * r2) * 60.0), z = -0.30 * r2 * (1.0 - slap) - far * 15.0;
  float rel = 0.016 * s3n(vec3(q * 1.5, 4.0)); for (int i = 0; i < 15; i++) { vec3 h = s3h3(vec3(float(i), 3.0, 11.0)), g = s3h3(vec3(float(i), 8.0, 2.0)); vec2 d = q - (h.xy - 0.5) * lSize; float an = g.x * 6.2832, k = mix(0.05, 0.17, g.y) * (g.z < 0.55 ? 1.0 : -1.0), ra = mix(0.16, 0.50, h.z); rel += k * (abs(dot(d, vec2(cos(an), sin(an)))) - 0.5 * ra) * exp(-dot(d, d) / (ra * ra)); }      // what stays: sharp folds with flat facets between them, a blister of air
  float shiver = 0.010 * sin(q.x * 9.0 * lSide + q.y * 7.0 - lS * 95.0) * smoothstep(0.12, 0.9, sqrt(r2)) * step(0.0, hit);
  z += (rel + shiver) * mix(1.4, 1.0, slap) - 0.03;
  float tx = far * 1.9, ty = -far * 1.1 * lSide; vec3 p = vec3(q, z + far * 15.0); p.yz = mat2(cos(tx), sin(tx), -sin(tx), cos(tx)) * p.yz; p.xz = mat2(cos(ty), sin(ty), -sin(ty), cos(ty)) * p.xz; p.z -= far * 15.0; z = p.z; q = p.xy;
  // the wind gets under the lower corner: a front runs across, behind it the sheet lifts away and flaps
  vec2 w = normalize(vec2(0.80 * lSide, 0.60)); float ext = 0.5 * (abs(w.x) * lSize.x + abs(w.y) * lSize.y), pe = clamp((lS - 0.20) / 0.24, 0.0, 1.0), c = mix(-ext - 0.02, ext * 1.25, pe * pe * (1.7 - 0.7 * pe)), m = dot(q, w), s = c - m;
  if (s > 0.0) { float ro = 0.16, fmx = 1.32 + 0.30 * sin(lS * 38.0 - s * 6.0), ph = min(s / ro, fmx), over = max(0.0, s - ro * fmx); vec2 along = w * (c - ro * sin(ph) - over * cos(fmx)) + (q - w * m); p = vec3(along, z - ro * (1.0 - cos(ph)) - over * sin(fmx) - 0.05 * over * sin(s * 9.0 - lS * 60.0)); }
  // then it lets go
  float go = max(0.0, lS - 0.32); p.xy += w * (3.0 * go + 26.0 * go * go) ; p.z -= 9.0 * go * go * 3.0;
  return p; }`;
const lm = S.material({ color: "#fbfaf6", roughness: 0.86, specularIntensity: 0.3, side: THREE.DoubleSide }, { key: "c8leaf", uniforms: { lS: -1, lSide: sd, lSize: new THREE.Vector2(LW, LH), pInk: acc }, vpars: Lf,
  vert: `{ vec3 a0 = leaf(position.xy), ax = leaf(position.xy + vec2(0.003, 0.0)) - a0, ay = leaf(position.xy + vec2(0.0, 0.003)) - a0; transformed = a0;
  #ifdef STANDARD
    vNormal = normalize(normalMatrix * cross(ax, ay));
  #endif
  }`, pars: "uniform vec3 pInk; uniform float lS; uniform vec2 lSize;\n" + PRINT + `
  float shade(vec2 q){ float a = 1.0; for (int i = 0; i < 4; i++) { float k = float(i); vec2 c = vec2(mod(k * 0.77 + lS * (2.4 + k), 2.4) - 1.2, mod(k * 0.53 + lS * (1.7 + 0.6 * k), 2.6) - 1.3) * vec2(0.7, 0.8); vec2 d = abs(mat2(cos(k + lS * 3.0), sin(k + lS * 3.0), -sin(k + lS * 3.0), cos(k + lS * 3.0)) * (q - c)) - vec2(0.16, 0.24); a *= mix(0.80, 1.0, smoothstep(-0.10, 0.16, max(d.x, d.y))); } return a; }`,
  color: `{ vec2 u = vS3P.xy / lSize + 0.5; vec4 k = sheet(vec2(gl_FrontFacing ? u.x : 1.0 - u.x, u.y), 0.72); diffuseColor.rgb = mix(diffuseColor.rgb, k.rgb, k.a * (gl_FrontFacing ? 0.90 : 0.12)); diffuseColor.rgb *= shade(vS3P.xy) * (1.0 + 0.05 * s3fbm(vS3P * 20.0)); }`,      // the printed side is pressed against the lens; the sheets still flying behind it throw their shadows on it
  bump: "return 0.00022 * s3n(p * 150.0) * s3fade(150.0) + 0.0004 * s3n(p * 52.0) + 0.0011 * s3ridge(p * 13.0);",
  post: "{ vec3 nw = inverseTransformDirection(normal, viewMatrix); totalDiffuse += diffuseColor.rgb * s3keyC * 0.16 * max(0.0, -dot(nw, s3keyD)); }" });
const leaf = S.mesh(new THREE.PlaneGeometry(LW, LH, 150, 210), lm, { pos: [0, 0, ZL], rot: [0, 0, 0.055 * sd] }); leaf.frustumCulled = false;
shadowOnPage(0, 0.5, 0.35); S._shadowBox = new THREE.Box3(new THREE.Vector3(-W / 2, -H / 2, 0), new THREE.Vector3(W / 2, H / 2, 7)); S.boost(0, CUT, 3); S.boost(CUT + (S.d - CUT) * 0.25, S.d, 3); S.cam.shake(12, { t0: CUT - 0.17 * CUT / A0, decay: 14, freq: 11 });
return { update(uu, t) {
  const s = T(t), g = s + A0; lm.userData.s3.uniforms.lS.value = s; leaf.visible = s > -0.46;
  storm.castShadow = s < -0.20 || s > 0.10;      // while the big sheet covers the lens, a loose one between it and the lamp would darken the whole picture for one frame
  storm.update((i, o) => { const f = F[i];
    if (f.late) {      // stragglers in the wind that takes the last sheet: they speed up with it and are all out of the picture before the window ends
      const s0 = 0.17 + f.t * 0.11, q = (s - s0) / (0.60 - s0); if (q <= 0 || q >= 1) { o.scale = 0; return; }
      const from = -(W / 2 + 1.0 + f.t * 1.2), way = (W / 2 + 1.0 - from) * Math.pow(q, 1.45);
      o.pos.set(sd * (from + way), -H * 0.48 + f.y * 0.42 + way * 0.58, 0.7 + f.t * 2.0); }
    else { const z = f.z + f.v * g - 6; if (z > D - 0.15 || s > 0.10) { o.scale = 0; return; } const sw = 0.016 * z * sd, c = Math.cos(sw), n = Math.sin(sw), x = f.x + S.noise3(f.t * 9, z * 0.06, 1) * 1.8, y = f.y + S.noise3(f.t * 9, z * 0.06, 7) * 1.8, op = 0.35 + 0.65 * sm(-60, -8, z); const X = (x * c - y * n) * op, Y = (x * n + y * c) * op, vw = (W / 2) * (D - z) / D, vh = (H / 2) * (D - z) / D;
      // a gust brings them in from the windward lower corner: at the first frame every sheet is still outside the picture, the far side fills first
      const w0 = 0.02 + 0.13 * (0.5 - 0.5 * sd * Math.max(-1, Math.min(1, X / vw))) + 0.05 * f.t, e = 1 - Math.pow(1 - Math.max(0, Math.min(1, (g - w0) / 0.26)), 2.2);
      o.pos.set(mix(-sd * (vw + SW * 1.3), X, e), mix(Y * 0.55 - vh * 0.55, Y, e), z); }
    o.rot.set(f.a[0] + f.w[0] * g, f.a[1] + f.w[1] * g, f.a[2] + f.w[2] * g); o.scale = f.k * (f.late ? 0.62 : 1); });
} };

//# blast_doors
// two armoured doors with teeth slam shut in front of the page; a wheel turns, two bars slide across the seam; then the pressure
// goes out as steam and they part. Written along two axes: a = the way the doors travel, b = along the seam (dir "updown" turns both)
lens(8.2); const A0 = 0.62, B0 = 0.78, T = clock(A0, B0), acc = tcol(cfg.color, "accent"), up = cfg.dir === "updown", HA = (up ? H : W) / 2, HB = (up ? W : H) / 2, X0 = HA + 0.7, LS = !S.dark, SLAM = -0.30, wide = HA > 2.5;
S.rig("dark_stage", { key: { az: -44, el: 46, i: LS ? 2.7 : 3.1, c: 5000, size: 3.5 }, dome: { i: 0.6, c: "#ffffff" }, amb: LS ? 0.62 : 0.42, bloom: 0.05, bloomAt: 1.5,
  env: { top: new THREE.Color(0.16, 0.165, 0.18), hor: new THREE.Color(0.06, 0.062, 0.07), pow: 0.6 },
  boxes: [{ az: -40, el: 40, w: 46, h: 30, c: 5600, i: 7, fall: 0.6, soft: 0.08 }, { az: 56, el: 6, w: 12, h: 80, c: 8500, i: 5, fall: 0.5, soft: 0.06 }, { az: 6, el: -44, w: 60, h: 12, c: 4000, i: 2.0, fall: 0.6, soft: 0.12 }, { az: -100, el: 6, w: 20, h: 80, c: 6500, i: 3, fall: 0.5, soft: 0.08 }] });
const PER = 2.3, AMP = 0.30, seam = (y) => { const p = Math.abs((((y / PER + 0.5) % 1) + 1) % 1 - 0.5) * PER; return mix(AMP, -AMP, c01((p - 0.40) / 0.35)); }, SEAM = `float seam(float y){ float p = abs(fract(y / ${PER.toFixed(1)} + 0.5) - 0.5) * ${PER.toFixed(1)}; return mix(${AMP.toFixed(2)}, ${(-AMP).toFixed(2)}, clamp((p - 0.40) / 0.35, 0.0, 1.0)); }\n`;
const edge = (y0, y1, off) => { const ys = [y0, y1]; for (let n = -6; n <= 6; n++) for (const k of [-0.75, -0.40, 0.40, 0.75]) { const y = n * PER + k; if (y > y0 + 1e-3 && y < y1 - 1e-3) ys.push(y); } return ys.sort((p, q) => p - q).map((y) => [seam(y) + off, y]); };
const plate = (pts, z0, th, bev) => { const g = new THREE.ExtrudeGeometry(new THREE.Shape(pts.map((p) => new THREE.Vector2(p[0], p[1]))), { depth: th - 2 * bev, bevelEnabled: true, bevelThickness: bev, bevelSize: bev, bevelOffset: -bev, bevelSegments: 3, steps: 1 }); g.translate(0, 0, z0 + bev); return g; };
const led = { uAcc: acc.clone().multiplyScalar(1.4 / Math.max(0.14, Math.max(acc.r, acc.g, acc.b))), uLed: { value: 0 } };
// paint on steel: bare metal where the edges have been knocked, long scratches, dirt that ran down, dust in the corners
const WEAR = `${SEAM} uniform vec3 uAcc, uInk; uniform float uLed;
float chip(vec3 p, vec3 n){ float e = smoothstep(0.12, 0.32, abs(n.z)) * (1.0 - smoothstep(0.95, 0.995, abs(n.z))), a = s3fbm(p * 5.2 + 3.0), b = s3fbm(p * 19.0); return smoothstep(0.0, 0.07, e * 0.46 + a * 0.62 + b * 0.34 - 0.47); }
float scr(vec3 p){ vec2 q = mat2(0.94, 0.34, -0.34, 0.94) * p.xy; return smoothstep(0.90, 0.985, s3ridge(vec3(q.x * 0.9, q.y * 15.0, 3.0))) * smoothstep(0.05, 0.45, s3n(vec3(q * 1.3, 9.0))); }`;
const paint = (key, color, extra = {}) => S.material({ color, roughness: extra.rough ?? 0.46, metalness: 0.0, clearcoat: 0.25, clearcoatRoughness: 0.35 }, { key: "c8door" + key, uniforms: { ...led, uInk: new THREE.Color(0.018, 0.019, 0.022) }, pars: WEAR + (extra.pars || ""),
  color: (extra.color || "") + `{ float run = smoothstep(0.05, 0.60, s3fbm(vec3(${up ? "vS3P.x * 0.9, vS3P.y * 7.0" : "vS3P.x * 7.0, vS3P.y * 0.9"}, 2.0))); diffuseColor.rgb *= 1.0 - 0.38 * run; diffuseColor.rgb *= 1.0 + 0.16 * s3fbm(vS3P * 2.1); float k = chip(vS3P, vS3O), sc = scr(vS3P); diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * 0.45 + 0.10, sc * 0.7); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.50, 0.49, 0.47), k); }`,
  rough: "{ float k = chip(vS3P, vS3O); metalnessFactor = mix(metalnessFactor, 0.92, k); roughnessFactor = clamp(roughnessFactor * (1.0 + 0.5 * s3fbm(vS3P * 3.0)) + 0.16 * scr(vS3P), 0.05, 1.0); roughnessFactor = mix(roughnessFactor, 0.34, k); }",
  bump: "return 0.0012 * s3n(p * 62.0) * s3fade(62.0) + 0.0035 * s3n(p * 3.0);",
  post: `{ float d = abs(vS3P.x - seam(vS3P.y)); totalEmissiveRadiance += uAcc * uLed * diffuseColor.rgb * ${extra.loose ? "0.0" : "0.9"} * exp(-d * 7.0); ${extra.post || ""} }` });
const tone = LS ? "#bcb7ab" : "#414751", slabM = paint("slab", LS ? "#8b877d" : "#23262b", {
  color: `{ float d = abs(vS3P.x - seam(vS3P.y)), st = smoothstep(0.47, 0.50, abs(fract((vS3P.x * 0.9 + vS3P.y) / 0.34) - 0.5) * 2.0 * 0.5 + 0.25); if (d < 0.175 && abs(vS3O.z) > 0.2) diffuseColor.rgb = mix(uInk, uAcc * 0.52, st); if (abs(vS3O.z) < 0.2) diffuseColor.rgb = vec3(0.10, 0.10, 0.105); }`,
  post: "if (abs(vS3O.z) < 0.2) totalEmissiveRadiance += uAcc * (0.25 + 1.6 * uLed) * (1.0 - smoothstep(0.018, 0.024, abs(vS3P.z - 0.38)));" });      // in the edge of each tooth runs a strip of light
const panelM = paint("panel", tone, { color: `{ float sd = vS3P.x < 0.0 ? -1.0 : 1.0, ax = abs(vS3P.x), cy = ${wide ? "0.0" : "2.30"}, cx = ${wide ? "2.45" : "1.02"}, dy = abs(abs(vS3P.y) - cy); if (abs(vS3O.z) > 0.9 && dy < 0.17 && ax > cx - 0.20 && ax < cx + 0.80) { float q = fract((ax - cx + dy) / 0.24); float w = step(0.0, ax - cx + dy) * step(ax - cx + dy, 0.72); diffuseColor.rgb = mix(diffuseColor.rgb, uAcc * 0.55, w * (1.0 - smoothstep(0.50, 0.53, q)) * smoothstep(-0.35, -0.1, s3fbm(vS3P * 9.0))); } }` });
const ribM = paint("rib", LS ? "#a9a498" : "#3a3f48", { loose: true }), accM = paint("acc", acc.clone().multiplyScalar(0.8), { rough: 0.38, loose: true }), darkM = paint("dark", "#17191c", { rough: 0.6, loose: true });
const steelM = S.mat.steel_brushed({ color: "#c4c7cc", rough: 0.24 }), rodM = S.mat.chrome({ color: "#d9dce0", rough: 0.09 }), boltM = S.mat.steel_brushed({ color: "#9ea2a8", rough: 0.32 });
const root = S.add(new THREE.Group()); if (up) root.rotation.z = Math.PI / 2;
const doors = [-1, 1].map((sd) => {
  const g = new THREE.Group(); root.add(g); const flip = (pts) => pts, OUT = sd * X0, YE = HB + 0.6;
  const poly = (y0, y1, off, x1) => flip([[x1, y0], ...edge(y0, y1, off), [x1, y1]]);
  S.mesh(plate(poly(-YE, YE, sd * 0.007, OUT), 0.14, 0.42, 0.022), slabM, { parent: g });
  if (sd < 0) S.mesh(plate(poly(-YE, YE, 0.13, OUT), 0.05, 0.10, 0.01), darkM, { parent: g });      // the seal behind the seam: no light gets through
  const cols = wide ? [[null, sd * 1.98], [sd * 2.05, OUT]] : [[null, OUT]], heads = [];
  for (let n = -4; n <= 4; n++) { const yc = n * PER / 2, a = yc - 0.54, b = yc + 0.54; if (Math.abs(yc) > HB + 0.75) continue;
    for (const [c0, c1] of cols) { const pts = c0 === null ? poly(a, b, sd * 0.185, c1) : [[c0, a], [c1, a], [c1, b], [c0, b]]; S.mesh(plate(pts, 0.56, 0.17, 0.034), panelM, { parent: g }); }
    for (const y of [a + 0.13, b - 0.13]) { heads.push([seam(y) + sd * 0.32, y]); for (const x of wide ? [1.84, 2.19, 3.2] : [1.15, 1.85]) heads.push([sd * x, y]); }
    const rib = (x0, x1, y, h) => S.mesh(S.rbox(Math.abs(x1 - x0), h, 0.09, 0.035), ribM, { pos: [sd * (x0 + x1) / 2, y, 0.745], parent: g });
    if (n % 2 === 0 && !(Math.abs(n) === 2 && !wide)) { const x0 = n === 0 ? 0.92 : 0.72; for (const k of [-0.13, 0.13]) rib(x0, wide ? 1.70 : X0, yc + k, 0.15); }
    if (n === 0 && wide) continue;
    if (wide) { for (let k = 0; k < 5; k++) S.mesh(S.rbox(0.92, 0.075, 0.05, 0.02), darkM, { pos: [sd * 2.75, yc - 0.27 + k * 0.135, 0.735], rot: [0.55, 0, 0], parent: g }); }      // louvres
  }
  const hex = new THREE.CylinderGeometry(0.043, 0.048, 0.045, 6), wash = new THREE.CylinderGeometry(0.066, 0.068, 0.014, 28); hex.rotateX(Math.PI / 2); wash.rotateX(Math.PI / 2);
  const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), Z = new THREE.Vector3(0, 0, 1), one = new THREE.Vector3(1, 1, 1), hr = S.random(9 + sd);
  for (const [geo, dz] of [[hex, 0.755], [wash, 0.737]]) { const im = new THREE.InstancedMesh(geo, boltM, heads.length); heads.forEach((h, i) => im.setMatrixAt(i, M4.compose(new THREE.Vector3(h[0], h[1], dz), Q.setFromAxisAngle(Z, hr() * 6.28), one))); im.frustumCulled = false; im.castShadow = im.receiveShadow = true; g.add(im); }
  return g;
});
// the lock sits on the first door and lies over the second one: a flange, a dark dish, the wheel
const L0 = doors[0], lock = new THREE.Group(); lock.position.z = 0.73; L0.add(lock);
const fl = lathe("doorA", "#b9bdc4", 0.20, 0.18), di = lathe("doorB", "#565a61", 0.28, 0.34);
S.mesh(turned([[0.47, 0.0], [0.66, 0.0], [0.66, 0.075, 0.012], [0.635, 0.105, 0.010], [0.53, 0.105, 0.006], [0.505, 0.085, 0.006], [0.47, 0.055, 0.004]], 240), fl, { parent: lock }); { const d = new THREE.CircleGeometry(0.48, 120); S.mesh(d, di, { pos: [0, 0, 0.030], parent: lock }); }
const lampM = S.mat.neon({ color: acc, power: 2.4 }), lampR = S.mesh(new THREE.TorusGeometry(0.447, 0.014, 12, 200), lampM, { pos: [0, 0, 0.052], parent: lock }); lampR.userData.noShadow = true;
{ const hx = new THREE.CylinderGeometry(0.026, 0.030, 0.03, 6); hx.rotateX(Math.PI / 2); for (let k = 0; k < 10; k++) { const a = (k + 0.5) / 10 * Math.PI * 2; S.mesh(hx, boltM, { pos: [Math.cos(a) * 0.582, Math.sin(a) * 0.582, 0.116], rot: [0, 0, k], parent: lock }); } }
const wheel = new THREE.Group(); lock.add(wheel);
{ const sh = new THREE.Shape(), n = 240; for (let i = 0; i <= n; i++) { const a = (i / n) * Math.PI * 2, c = Math.cos(a * 9), r = 0.405 - 0.048 * sm(0.30, 0.72, c); sh[i ? "lineTo" : "moveTo"](Math.cos(a) * r, Math.sin(a) * r); } const g = new THREE.ExtrudeGeometry(sh, { depth: 0.075, bevelEnabled: true, bevelThickness: 0.016, bevelSize: 0.016, bevelOffset: -0.016, bevelSegments: 3 }); g.translate(0, 0, 0.055); S.mesh(g, accM, { parent: wheel }); }
for (let k = 0; k < 3; k++) { const a = k / 3 * Math.PI * 2 + Math.PI / 2, m = S.mesh(S.rbox(0.33, 0.105, 0.075, 0.028), steelM, { pos: [Math.cos(a) * 0.195, Math.sin(a) * 0.195, 0.182], rot: [0, 0, a], parent: wheel }); void m; }
S.mesh(turned([[0.0, 0.12], [0.135, 0.12], [0.135, 0.235, 0.010], [0.115, 0.262, 0.010], [0.070, 0.262, 0.005], [0.060, 0.248, 0.004], [0.0, 0.248]], 160), fl, { parent: wheel });
// two bars, pushed out of their cylinders into a bracket on the other door
const bars = [-1, 1].map((k) => { const y = k * PER / 2, z = 0.895, g = new THREE.Group(); L0.add(g); const cyl = (r, l, m, x, par, dz = 0) => { const c = new THREE.CylinderGeometry(r, r, l, 48); c.rotateZ(Math.PI / 2); return S.mesh(c, m, { pos: [x, y, z + dz], parent: par }); };
  cyl(0.078, 1.5, rodM, 0, g); cyl(0.092, 0.05, steelM, 0.70, g); cyl(0.135, 1.1, ribM, -1.62, L0); for (const x of [-1.09, -1.33]) cyl(0.150, 0.07, steelM, x, L0);
  for (const x of [-0.78]) S.mesh(S.rbox(0.22, 0.36, 0.25, 0.035), accM, { pos: [x, y, 0.84], parent: L0 }); S.mesh(S.rbox(0.30, 0.38, 0.27, 0.035), accM, { pos: [0.24, y, 0.85], parent: doors[1] });
  const hx = new THREE.CylinderGeometry(0.030, 0.034, 0.035, 6); hx.rotateX(Math.PI / 2); for (const [x, d] of [[-0.78, L0], [0.24, doors[1]]]) for (const v of [-0.135, 0.135]) S.mesh(hx, boltM, { pos: [x, y + v, 0.985], parent: d }); return g; });
// dust when they hit, steam when the seal opens: a thin volume in front of the seam
const u = { vT: { value: VOL }, uUp: up ? 1 : 0, uD: new THREE.Vector4(), uW: new THREE.Vector4(1, 1, 0, 0), uS: 0, uAcc: led.uAcc, uLed: led.uLed, uCol: LS ? new THREE.Color(0.84, 0.85, 0.87) : new THREE.Color(0.40, 0.42, 0.46), uSeed: (cfg.seed || 0) * 0.171 };
const stm = S.material({ color: "#000000", roughness: 1, transparent: true, depthWrite: false }, { key: "c8steam", uniforms: u, pars: `precision highp sampler3D; uniform sampler3D vT; uniform float uUp, uS, uLed, uSeed; uniform vec4 uD, uW; uniform vec3 uAcc, uCol; ${SEAM} vec2 cn(vec2 v){ return 1.0 - sqrt(max(vec2(0.0), 1.0 - v)); }
  float den(vec3 p){ vec2 q = uUp > 0.5 ? vec2(p.y, -p.x) : p.xy; float x = q.x - seam(q.y), d = abs(x), h = p.z - 0.72; vec4 lo = textureLod(vT, vec3(q.y * 0.13, d * 0.05 - uS * 0.10, 0.3 + uSeed), 0.0);
    float w1 = uW.x * (0.45 + 1.1 * lo.r), w2 = uW.y * (0.25 + 1.5 * lo.g), a = uD.x * (1.0 - smoothstep(0.35 * w1, w1, d)) * exp(-max(0.0, h) * 2.4) + uD.y * (1.0 - smoothstep(0.30 * w2, w2, d)) * exp(-max(0.0, h) * 1.5);
    vec3 s = vec3(sign(x) * (d - uW.z) * 0.30, q.y * 0.30 - uS * 0.12, h * 0.34 - uS * 0.55 + uSeed); vec4 n = textureLod(vT, s, 0.0), m = textureLod(vT, s * 2.7 + 0.3, 0.0); return a * clamp((dot(cn(n.gb), vec2(0.55, 0.30)) + dot(cn(m.gb), vec2(0.22, 0.12)) - 0.50) * 3.4, 0.0, 1.0); }`,
  out: `{ vec3 ro = cameraPosition, rd = normalize(vS3W - ro), sum = vec3(0.0); float tr = 1.0, t0 = (2.3 - ro.z) / rd.z, t1 = (0.74 - ro.z) / rd.z, st = (t1 - t0) / 15.0, t = t0 + st * s3rnd(37.0).x; if (uD.x + uD.y > 0.002) for (int i = 0; i < 15; i++) { vec3 p = ro + rd * t; float d = den(p); if (d > 0.003) { float o = den(p + s3keyD * 0.16) * 0.16 + den(p + s3keyD * 0.45) * 0.30; vec2 q = uUp > 0.5 ? vec2(p.y, -p.x) : p.xy; vec3 c = uCol * (s3keyC * 0.34 * (exp(-o * 7.0) + 0.16) + 0.10); c = mix(c, uAcc * 0.42, min(0.9, uLed * 0.75) * exp(-abs(q.x - seam(q.y)) * 2.6)); float a = 1.0 - exp(-d * st * 4.6); sum += tr * a * c; tr *= 1.0 - a; } t += st; }
    float al = 1.0 - tr; outgoingLight = sum / max(al, 1e-4); diffuseColor.a = al; }` });
const steam = S.mesh(new THREE.PlaneGeometry(W * 1.2, H * 1.2), stm, { pos: [0, 0, 1.6] }); steam.userData.noShadow = true; steam.frustumCulled = false; steam.renderOrder = 20;
shadowOnPage(0, LS ? 0.30 : 0.42, LS ? 0.24 : 0.34); shadowRoom(1.5, 1.3); S.boost(0, CUT * 0.55, 2); S.boost(CUT + (S.d - CUT) * 0.36, S.d, 2);
S.cam.shake(15, { t0: CUT * (1 + SLAM / A0), decay: 10, freq: 11 }); const TR = HA + 0.62, V = stm.userData.s3.uniforms;
return { update(uu, t) {
  const s = T(t), hit = s - SLAM, inn = s < SLAM ? 1 - Math.pow(c01((s + A0) / (A0 + SLAM)), 2.1) : 0, back = hit > 0 ? 0.035 * Math.exp(-hit * 26) * Math.abs(Math.sin(hit * 46)) : 0;
  const crack = 0.055 * E.expoOut(c01((s - 0.215) / 0.06)), go = TR * Math.pow(c01((s - 0.28) / 0.46), 2.0), o = TR * inn + back + crack + go;
  doors[0].position.x = -o; doors[1].position.x = o;
  const lk = E.cubicInOut(c01((s + 0.24) / 0.20)), un = E.cubicInOut(c01((s - 0.05) / 0.14)); wheel.rotation.z = -(Math.PI * 2 / 3) * (lk - un) - 0.10 * Math.exp(-Math.max(0, s + 0.04) * 30) * (s > -0.04 ? Math.sin((s + 0.04) * 90) : 0);
  for (const b of bars) b.position.x = mix(-1.30, -0.21, E.quadIn(c01((s + 0.21) / 0.15)) * (1 - E.cubicOut(c01((s - 0.08) / 0.12))));
  const pulse = 1.5 * Math.exp(-Math.max(0, s + 0.05) * 7) * sm(-0.09, -0.05, s) + 1.2 * sm(0.19, 0.23, s) * (1 - sm(0.40, 0.70, s)) + 0.7 * Math.exp(-Math.max(0, hit) * 14) * (hit > 0 ? 1 : 0); led.uLed.value = 0.12 + pulse; lampM.userData.gain = 0.35 + 0.8 * pulse;
  const h1 = Math.max(0, hit), h2 = Math.max(0, s - 0.17); V.uD.value.set(hit > 0 ? 1.0 * sm(0, 0.03, h1) * Math.exp(-h1 * 9.0) : 0, h2 > 0 ? 2.0 * sm(0, 0.05, h2) * Math.exp(-h2 * 6.0) * (1 - sm(0.12, 0.26, h2)) : 0, 0, 0);
  V.uW.value.set(0.25 + 2.3 * (1 - Math.exp(-h1 * 6)), 0.20 + 2.9 * (1 - Math.exp(-h2 * 6)), 1.9 * (1 - Math.exp(-(s < 0.17 ? h1 : h2) * 5)), 0); V.uS.value = s + A0; steam.visible = V.uD.value.x + V.uD.value.y > 0.002;
} };
