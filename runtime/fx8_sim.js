// 九帽动效 · fx8 sim — simulated matter for stage3d scenes: cloth, breaking glass, thousands of balls, dominoes, magnetic fluid, jelly.
// Loaded once per film by scripts/h9/fx/fx8_sim.py; every scene is H9SIM.<name>(S, cfg, THREE) → { update(u, t) }.
// Every simulation runs once, from a fixed step and seed, when its beat is built; frames only read the stored states, so any
// frame can be drawn in any order with the same result.
(() => {
const SIM = (window.H9SIM = window.H9SIM || {});
const clamp = (x, a, b) => (x < a ? a : x > b ? b : x), lerp = (a, b, u) => a + (b - a) * u, smooth = (a, b, x) => { const u = clamp((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u); };

// S.frame, with the page text above the object kept free: cfg.lab = lower edge of that text in px. If the object (with the last push-in
// of the camera, `grow`) would reach it, its top moves down and its foot stays.
const framed = (S, cfg, box, o, head = 0, grow = 1.07) => {      // head: something small that will stand on top
  S.frame(box, o); const K = S.portrait ? 1920 : 1080, L = cfg.lab ? (cfg.lab * K) / S.H + (S.portrait ? 40 : 30) : 0; if (!L) return;
  const { dist, az, el, fov } = S._cam, T3 = S.THREE, dir = dirOf(T3, az, el), rt = new T3.Vector3(0, 1, 0).cross(dir).normalize(), up = new T3.Vector3().crossVectors(dir, rt), c = box.getCenter(new T3.Vector3()), q = new T3.Vector3(), f = 1 / Math.tan((fov * Math.PI) / 360); let lo = 9, hi = -9;
  for (let k = 0; k < 8; k++) { q.set(k & 1 ? box.max.x : box.min.x, k & 2 ? box.max.y + head : box.min.y, k & 4 ? box.max.z : box.min.z).sub(c); const y = (q.dot(up) * f) / (dist - q.dot(dir)); lo = Math.min(lo, y); hi = Math.max(hi, y); }
  const half = ((hi - lo) / 4) * K, y0 = o.y - (head ? half * head / (box.max.y - box.min.y) : 0); if (y0 - half * grow >= L) return; const foot = y0 + half, h2 = ((foot - L) / (1 + grow)) * (box.max.y - box.min.y) / (box.max.y - box.min.y + head); S.frame(box, { ...o, y: foot - h2, fillH: (2 * h2) / K });
};

// ================================================================ shared: what a simulated body can touch
// letters as one distance grid (world units, negative inside). parts = [{ F, x, y, size, cx, base }]: glyph field F drawn with its
// point (cx, base) at (x, y). Returns { at(x, y, out) → distance, out = gradient }.
function letterGrid(parts, res = 0.011, pad = 0.16) {
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
  for (const p of parts) { const b = p.F.box; x0 = Math.min(x0, p.x + (b[0] - p.cx) * p.size); x1 = Math.max(x1, p.x + (b[2] - p.cx) * p.size); y0 = Math.min(y0, p.y + (b[1] - p.base) * p.size); y1 = Math.max(y1, p.y + (b[3] - p.base) * p.size); }
  const box = [x0, y0, x1, y1]; x0 -= pad; y0 -= pad; x1 += pad; y1 += pad;
  const nx = Math.ceil((x1 - x0) / res) + 1, ny = Math.ceil((y1 - y0) / res) + 1, d = new Float32Array(nx * ny).fill(9);
  for (const p of parts) {
    const F = p.F, lx = F.x0 + (F.nx - 1) * F.h, ly = F.y0 + (F.ny - 1) * F.h;
    const near = parts.length > 1 ? 0.35 : 9, q0 = p.x + (F.box[0] - p.cx) * p.size - near, q1 = p.x + (F.box[2] - p.cx) * p.size + near, r0 = p.y + (F.box[1] - p.base) * p.size - near, r1 = p.y + (F.box[3] - p.base) * p.size + near;
    for (let j = Math.max(0, Math.floor((r0 - y0) / res)), je = Math.min(ny, Math.ceil((r1 - y0) / res)); j < je; j++) for (let i = Math.max(0, Math.floor((q0 - x0) / res)), ie = Math.min(nx, Math.ceil((q1 - x0) / res)); i < ie; i++) {
      const u = (x0 + i * res - p.x) / p.size + p.cx, v = (y0 + j * res - p.y) / p.size + p.base, cu = clamp(u, F.x0, lx), cv = clamp(v, F.y0, ly);
      const q = (F.at(cu, cv) + Math.hypot(u - cu, v - cv)) * p.size, o = j * nx + i; if (q < d[o]) d[o] = q;
    }
  }
  const at = (x, y, out) => {
    let u = (x - x0) / res, v = (y - y0) / res, far = 0;
    if (u < 0 || v < 0 || u > nx - 1.001 || v > ny - 1.001) { const cu = clamp(u, 0, nx - 1.001), cv = clamp(v, 0, ny - 1.001); far = Math.hypot(u - cu, v - cv) * res; if (far > 0.4) return 9; u = cu; v = cv; }
    const i = u | 0, j = v | 0, a = u - i, b = v - j, o = j * nx + i, p = d[o], q = d[o + 1], r = d[o + nx], s = d[o + nx + 1];
    if (out) { let gx = (q - p) * (1 - b) + (s - r) * b, gy = (r - p) * (1 - a) + (s - q) * a; const l = Math.sqrt(gx * gx + gy * gy) || 1; out[0] = gx / l; out[1] = gy / l; }
    return (p * (1 - a) + q * a) * (1 - b) + (r * (1 - a) + s * a) * b + far; };
  return { at, box, d, nx, ny, x0, y0, res };
}
SIM.letterGrid = letterGrid;
SIM.partsOf = (G, dy = 0) => G.chars.map((c) => { const s = c.userData.sdf, F = s.field, size = 1 / (s.map.x * F.nx * F.h); return { F, x: c.userData.home.x, y: c.userData.home.y + dy, size, cx: (s.map.z * F.nx - 0.5) * F.h + F.x0, base: (s.map.w * F.ny - 0.5) * F.h + F.y0 }; });

// ================================================================ cloth: small-step position based dynamics on a grid
// o: nu, nv, h (rest spacing), pos(i, j) → [x, y, z], solid(x, y, z, n) → distance and outward normal in n, g, sub (steps per 1/60 s),
//    bend, shear (0…1 per step), thick, mu, wind(x, y, z, t, out), air (drag of the sheet, 1/m)
function cloth(o) {
  const { nu, nv, h } = o, n = nu * nv, P = new Float64Array(n * 3), Q = new Float64Array(n * 3), V = new Float64Array(n * 3), N = new Float32Array(n * 3), W = new Float32Array(n).fill(1);
  for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const q = o.pos(i, j), k = (j * nu + i) * 3; P[k] = q[0]; P[k + 1] = q[1]; P[k + 2] = q[2]; }
  const g = o.g ?? 9.8, sub = o.sub ?? 12, thick = o.thick ?? 0.022, air = o.air ?? 6, kB = o.bend ?? 0.05, kS = o.shear ?? 0.25, kL = o.wide ?? 0, nn = [0, 0, 0], ww = [0, 0, 0];
  const S = { P, V, N, W, n, nu, nv, h, t: 0, mu: o.mu ?? 0.2, damp: o.damp ?? 0.15, tether: null, hold: null, solid: o.solid, give: 1, selfOn: true };
  let flip = 0;
  // one pass over all links of one kind: (di, dj) apart, rest length L, share k of the error removed; onlyShort = resists folding only
  const links = (di, dj, L, k, onlyShort, back) => {
    const off = (di + dj * nu) * 3, i0 = di < 0 ? -di : 0, i1 = di > 0 ? nu - di : nu, j1 = nv - dj, L2 = L * L;
    for (let jj = 0; jj < j1; jj++) {
      const j = back ? j1 - 1 - jj : jj; let a = back ? (j * nu + i1 - 1) * 3 : (j * nu + i0) * 3; const st = back ? -3 : 3;
      for (let c = i1 - i0; c > 0; c--, a += st) {
        const b = a + off, x = P[b] - P[a], y = P[b + 1] - P[a + 1], z = P[b + 2] - P[a + 2], q = x * x + y * y + z * z;
        if (onlyShort && q >= L2) continue;
        const wa = W[a / 3], wb = W[b / 3], w = wa + wb; if (w === 0) continue;
        const l = Math.sqrt(q) || 1e-9, e = ((l - L) / l / w) * k, ea = e * wa, eb = e * wb;
        P[a] += x * ea; P[a + 1] += y * ea; P[a + 2] += z * ea; P[b] -= x * eb; P[b + 1] -= y * eb; P[b + 2] -= z * eb;
      }
    }
  };
  S.normals = () => {
    for (let j = 0; j < nv; j++) { const ju = (j > 0 ? j - 1 : j) * nu, jd = (j < nv - 1 ? j + 1 : j) * nu; for (let i = 0; i < nu; i++) {
      const l = (j * nu + (i > 0 ? i - 1 : i)) * 3, r = (j * nu + (i < nu - 1 ? i + 1 : i)) * 3, u = (ju + i) * 3, d = (jd + i) * 3;
      const ax = P[r] - P[l], ay = P[r + 1] - P[l + 1], az = P[r + 2] - P[l + 2], bx = P[d] - P[u], by = P[d + 1] - P[u + 1], bz = P[d + 2] - P[u + 2];
      const x = by * az - bz * ay, y = bz * ax - bx * az, z = bx * ay - by * ax, q = 1 / (Math.sqrt(x * x + y * y + z * z) || 1), k = (j * nu + i) * 3; N[k] = x * q; N[k + 1] = y * q; N[k + 2] = z * q; } } };
  // the sheet does not pass through itself: once per 1/60 s collect points that are close in space but not on the sheet, then keep them apart
  const rs = (o.self ?? 0) * h, HB = 15, HM = (1 << HB) - 1, head = new Int32Array(1 << HB), next = new Int32Array(n), cx = new Int32Array(n), cy = new Int32Array(n), cz = new Int32Array(n); let pair = new Int32Array(1 << 16), np = 0;
  const cell = (x, y, z) => ((x * 73856093) ^ (y * 19349663) ^ (z * 83492791)) & HM, half = []; for (let x = -1; x <= 1; x++) for (let y = -1; y <= 1; y++) for (let z = -1; z <= 1; z++) if (x > 0 || (x === 0 && (y > 0 || (y === 0 && z > 0)))) half.push(x, y, z);
  const near = () => {
    const R = rs * 1.7, R2 = R * R; head.fill(-1); np = 0;
    const test = (k, m) => { const a = k * 3, b = m * 3, x = P[a] - P[b], y = P[a + 1] - P[b + 1], z = P[a + 2] - P[b + 2]; if (x * x + y * y + z * z > R2) return; const i = k % nu, j = (k / nu) | 0, i2 = m % nu, j2 = (m / nu) | 0; if (Math.abs(i - i2) < 3 && Math.abs(j - j2) < 3) return; if (np + 2 > pair.length) { const q = new Int32Array(pair.length * 2); q.set(pair); pair = q; } pair[np++] = a; pair[np++] = b; };
    for (let k = 0; k < n; k++) { const a = k * 3, x = Math.floor(P[a] / R), y = Math.floor(P[a + 1] / R), z = Math.floor(P[a + 2] / R), c = cell(x, y, z); cx[k] = x; cy[k] = y; cz[k] = z;
      for (let m = head[c]; m >= 0; m = next[m]) if (cx[m] === x && cy[m] === y && cz[m] === z) test(k, m);
      next[k] = head[c]; head[c] = k; }
    for (let k = 0; k < n; k++) for (let e = 0; e < 39; e += 3) { const x = cx[k] + half[e], y = cy[k] + half[e + 1], z = cz[k] + half[e + 2]; for (let m = head[cell(x, y, z)]; m >= 0; m = next[m]) if (cx[m] === x && cy[m] === y && cz[m] === z) test(k, m); }
  };
  const apart = () => { const r2 = rs * rs; for (let q = 0; q < np; q += 2) { const a = pair[q], b = pair[q + 1], x = P[a] - P[b], y = P[a + 1] - P[b + 1], z = P[a + 2] - P[b + 2], l2 = x * x + y * y + z * z; if (l2 >= r2 || l2 < 1e-14) continue; const l = Math.sqrt(l2), e = ((rs - l) / l) * 0.5, wa = W[a / 3], wb = W[b / 3]; P[a] += x * e * wa; P[a + 1] += y * e * wa; P[a + 2] += z * e * wa; P[b] -= x * e * wb; P[b + 1] -= y * e * wb; P[b + 2] -= z * e * wb;
      const vx = (P[a] - Q[a] - P[b] + Q[b]) * 0.08, vy = (P[a + 1] - Q[a + 1] - P[b + 1] + Q[b + 1]) * 0.08, vz = (P[a + 2] - Q[a + 2] - P[b + 2] + Q[b + 2]) * 0.08; P[a] -= vx * wa; P[a + 1] -= vy * wa; P[a + 2] -= vz * wa; P[b] += vx * wb; P[b + 1] += vy * wb; P[b + 2] += vz * wb; } };
  S.pairs = () => np;
  S.step = (dt60) => {
    if (rs > 0 && S.selfOn) near(); else np = 0;
    const dt = dt60 / sub, fade = Math.exp(-S.damp * dt), wind = S.wind || o.wind;
    for (let s = 0; s < sub; s++) {
      if (s % 3 === 0) S.normals();
      for (let k = 0; k < n; k++) {
        const a = k * 3; if (W[k] === 0) { Q[a] = P[a]; Q[a + 1] = P[a + 1]; Q[a + 2] = P[a + 2]; continue; }
        let vx = V[a] * fade, vy = (V[a + 1] - g * dt) * fade, vz = V[a + 2] * fade;
        if (wind) wind(P[a], P[a + 1], P[a + 2], S.t, ww); else ww[0] = ww[1] = ww[2] = 0;
        const rx = ww[0] - vx, ry = ww[1] - vy, rz = ww[2] - vz, nx = N[a], ny = N[a + 1], nz = N[a + 2], vn = rx * nx + ry * ny + rz * nz, c = air * Math.abs(vn) * dt, f = (c / (1 + c)) * vn, tg = 0.12 * dt;
        vx += f * nx + rx * tg; vy += f * ny + ry * tg; vz += f * nz + rz * tg;
        Q[a] = P[a]; Q[a + 1] = P[a + 1]; Q[a + 2] = P[a + 2]; P[a] += vx * dt; P[a + 1] += vy * dt; P[a + 2] += vz * dt;
      }
      S.t += dt; if (S.hold) S.hold(S, dt);
      const bk = (flip++ & 1) === 1;
      if (S.tether) { const T = S.tether, tx = P[T.k * 3], ty = P[T.k * 3 + 1], tz = P[T.k * 3 + 2], L = T.L; for (let k = 0; k < n; k++) { if (W[k] === 0) continue; const a = k * 3, x = P[a] - tx, y = P[a + 1] - ty, z = P[a + 2] - tz, q = x * x + y * y + z * z; if (q > L[k] * L[k]) { const e = 1 - L[k] / Math.sqrt(q); P[a] -= x * e; P[a + 1] -= y * e; P[a + 2] -= z * e; } } }
      if (kL) { links(4, 0, 4 * h, kL, true, bk); links(0, 4, 4 * h, kL, true, bk); }
      links(2, 0, 2 * h, kB, true, bk); links(0, 2, 2 * h, kB, true, bk);
      const hg = h * S.give; links(1, 1, hg * Math.SQRT2, kS, false, bk); links(-1, 1, hg * Math.SQRT2, kS, false, bk);
      links(1, 0, hg, 1, false, bk); links(0, 1, hg, 1, false, bk); if (np) apart();
      const id = 1 / dt, mu = S.mu, solid = S.solid;
      for (let k = 0; k < n; k++) {
        const a = k * 3; if (W[k] === 0) { V[a] = (P[a] - Q[a]) * id; V[a + 1] = (P[a + 1] - Q[a + 1]) * id; V[a + 2] = (P[a + 2] - Q[a + 2]) * id; continue; }
        const d = solid(P[a], P[a + 1], P[a + 2], nn);
        if (d < thick) {
          const pen = thick - d; P[a] += nn[0] * pen; P[a + 1] += nn[1] * pen; P[a + 2] += nn[2] * pen;
          let x = P[a] - Q[a], y = P[a + 1] - Q[a + 1], z = P[a + 2] - Q[a + 2]; const q = x * nn[0] + y * nn[1] + z * nn[2]; x -= q * nn[0]; y -= q * nn[1]; z -= q * nn[2]; const l = Math.sqrt(x * x + y * y + z * z), m = l > 1e-9 ? Math.min(1, (mu * pen) / l) : 0; P[a] -= x * m; P[a + 1] -= y * m; P[a + 2] -= z * m;
        }
        V[a] = (P[a] - Q[a]) * id; V[a + 1] = (P[a + 1] - Q[a + 1]) * id; V[a + 2] = (P[a + 2] - Q[a + 2]) * id;
      }
    }
  };
  S.stretch = () => { let m = 0; for (let j = 0; j < nv; j++) for (let i = 0; i + 1 < nu; i++) { const a = (j * nu + i) * 3; m = Math.max(m, Math.hypot(P[a] - P[a + 3], P[a + 1] - P[a + 4], P[a + 2] - P[a + 5]) / h); } return m; };
  return S;
}
SIM.cloth = cloth;

// distance to a rounded box centred at c with half sizes b; writes the outward normal
function boxD(x, y, z, cx, cy, cz, bx, by, bz, r, n) {
  const px = x - cx, py = y - cy, pz = z - cz, qx = Math.abs(px) - bx + r, qy = Math.abs(py) - by + r, qz = Math.abs(pz) - bz + r, mx = Math.max(qx, 0), my = Math.max(qy, 0), mz = Math.max(qz, 0), l = Math.sqrt(mx * mx + my * my + mz * mz);
  if (l > 1e-9) { n[0] = ((px < 0 ? -1 : 1) * mx) / l; n[1] = ((py < 0 ? -1 : 1) * my) / l; n[2] = ((pz < 0 ? -1 : 1) * mz) / l; return l - r; }
  const m = Math.max(qx, qy, qz); n[0] = n[1] = n[2] = 0; if (m === qx) n[0] = px < 0 ? -1 : 1; else if (m === qy) n[1] = py < 0 ? -1 : 1; else n[2] = pz < 0 ? -1 : 1; return m - r;
}
SIM.boxD = boxD;

// a sheet drawn finer than it was simulated: every link is split once by a Catmull-Rom curve, normals and thread direction from the fine grid
function sheet(S, THREE, nu, nv, mat) {
  const mu = nu * 2 - 1, mv = nv * 2 - 1, m = mu * mv, geo = new THREE.BufferGeometry(), P = new Float32Array(m * 3), N = new Float32Array(m * 3), T = new Float32Array(m * 3), uv = new Float32Array(m * 2), I = new Uint32Array((mu - 1) * (mv - 1) * 6);
  for (let j = 0, k = 0; j < mv; j++) for (let i = 0; i < mu; i++, k++) { uv[k * 2] = i / (mu - 1); uv[k * 2 + 1] = j / (mv - 1); }
  for (let j = 0, q = 0; j < mv - 1; j++) for (let i = 0; i < mu - 1; i++) { const a = j * mu + i; if ((i + j) & 1) { I[q++] = a; I[q++] = a + mu; I[q++] = a + 1; I[q++] = a + 1; I[q++] = a + mu; I[q++] = a + mu + 1; } else { I[q++] = a; I[q++] = a + mu; I[q++] = a + mu + 1; I[q++] = a; I[q++] = a + mu + 1; I[q++] = a + 1; } }
  const at = { position: P, normal: N, aT: T }; for (const [k, v] of Object.entries(at)) { const b = new THREE.BufferAttribute(v, 3); b.setUsage(THREE.DynamicDrawUsage); geo.setAttribute(k, b); }
  geo.setAttribute("uv", new THREE.BufferAttribute(uv, 2)); geo.setIndex(new THREE.BufferAttribute(I, 1)); geo.boundingBox = new THREE.Box3(new THREE.Vector3(-3, 0, -3), new THREE.Vector3(3, 3, 3)); geo.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 60);
  const mesh = new THREE.Mesh(geo, mat); mesh.frustumCulled = false; S.scene.add(mesh);
  mesh.set = (A, press) => {      // A = simulated positions; press(P, count) may shape the fine grid before its normals are taken
    for (let j = 0; j < nv; j++) { const r = j * nu * 3, w = j * 2 * mu * 3; for (let i = 0; i < nu; i++) for (let c = 0; c < 3; c++) { const a = r + i * 3 + c, p = A[a]; P[w + i * 6 + c] = p; if (i + 1 < nu) { const q = A[a + 3], l = i > 0 ? A[a - 3] : 2 * p - q, e = i + 2 < nu ? A[a + 6] : 2 * q - p; P[w + i * 6 + 3 + c] = 0.5625 * (p + q) - 0.0625 * (l + e); } } }
    const R = mu * 3; for (let j = 0; j + 1 < nv; j++) { const a = j * 2 * R, b = a + 2 * R, l = j > 0 ? a - 2 * R : a, e = j + 2 < nv ? b + 2 * R : b, w = a + R; for (let k = 0; k < R; k++) P[w + k] = 0.5625 * (P[a + k] + P[b + k]) - 0.0625 * (P[l + k] + P[e + k]); }
    if (press) press(P, m);
    for (let j = 0; j < mv; j++) { const ju = (j > 0 ? j - 1 : j) * mu, jd = (j < mv - 1 ? j + 1 : j) * mu; for (let i = 0; i < mu; i++) {
      const l = (j * mu + (i > 0 ? i - 1 : i)) * 3, r = (j * mu + (i < mu - 1 ? i + 1 : i)) * 3, u = (ju + i) * 3, d = (jd + i) * 3, ax = P[r] - P[l], ay = P[r + 1] - P[l + 1], az = P[r + 2] - P[l + 2], bx = P[d] - P[u], by = P[d + 1] - P[u + 1], bz = P[d + 2] - P[u + 2];
      const x = by * az - bz * ay, y = bz * ax - bx * az, z = bx * ay - by * ax, q = 1 / (Math.sqrt(x * x + y * y + z * z) || 1), k = (j * mu + i) * 3, s = 1 / (Math.sqrt(ax * ax + ay * ay + az * az) || 1); N[k] = x * q; N[k + 1] = y * q; N[k + 2] = z * q; T[k] = ax * s; T[k + 1] = ay * s; T[k + 2] = az * s; } }
    for (const k of ["position", "normal", "aT"]) geo.attributes[k].needsUpdate = true; };
  return mesh;
}

// states of a heavy simulation at 60 per second, read with a smooth curve through four of them
function keep(id, frames, width, run, parked = null) {      // parked: xyz triples below this height wait outside the picture; they must not be blended with their first real place
  const B = (window.__H9S3 && (window.__H9S3._bake = window.__H9S3._bake || {})) || {}, key = "sim:" + id; let R = B[key];
  if (!R) { const A = new Float32Array(frames * width); const extra = run((k, src) => { const o = k * width; for (let i = 0; i < width; i++) A[o + i] = src[i]; }); R = B[key] = { A, frames, width, extra }; }
  const out = new Float32Array(width);
  return { extra: R.extra, raw: R.A, at(t) { const x = clamp(t * 60, 0, frames - 1.0001), i = x | 0, f = x - i, A = R.A, b = i * width, c = Math.min(frames - 1, i + 1) * width, a = Math.max(0, i - 1) * width, d = Math.min(frames - 1, i + 2) * width, f2 = f * f, f3 = f2 * f, ka = -0.5 * f3 + f2 - 0.5 * f, kb = 1.5 * f3 - 2.5 * f2 + 1, kc = -1.5 * f3 + 2 * f2 + 0.5 * f, kd = 0.5 * f3 - 0.5 * f2; for (let k = 0; k < width; k++) out[k] = A[a + k] * ka + A[b + k] * kb + A[c + k] * kc + A[d + k] * kd; 
    if (parked !== null) for (let k = 0; k < width; k += 3) { if (A[b + k + 1] < parked) for (let e = 0; e < 3; e++) out[k + e] = A[b + k + e]; else if (A[a + k + 1] < parked) for (let e = 0; e < 3; e++) out[k + e] = A[b + k + e] + (A[c + k + e] - A[b + k + e]) * f; }
    return out; } };
}
SIM.keep = keep;

// ================================================================ silk_unveil
// The unveiling as physics: the sheet is dropped over the plinth before the beat begins, a breath of air presses it against the
// letters, then a hand takes one corner and runs past the camera with it.
SIM.silkRun = (o) => {      // → { cloth, run(save) }: also used without a page for tests
  const { W, H, D, base, plinth, letters, hd, slab, zf = 0 } = o, topY = base + H, hh = 0.02;
  const n1 = [0, 0, 0], n2 = [0, 0, 0], g2 = [0, 0], r = 0.035;
  const solid = (x, y, z, n) => {
    let d = y; n[0] = 0; n[1] = 1; n[2] = 0;
    if (plinth && y < base + 0.1) { const q = boxD(x, y, z, 0, base / 2, 0, plinth[0] / 2, base / 2, plinth[1] / 2, 0.03, n1); if (q < d) { d = q; n[0] = n1[0]; n[1] = n1[1]; n[2] = n1[2]; } }
    z -= zf;
    if (y > base - 0.1 && y < topY + 0.1 && z < hd + 0.1 && z > -hd - 0.1) {
      if (slab) { const q = boxD(x, y, z, 0, base + H / 2, 0, W / 2, H / 2, hd, 0.03, n2); if (q < d) { d = q; n[0] = n2[0]; n[1] = n2[1]; n[2] = n2[2]; } }
      else { const e = letters.at(x, y - base, g2), w1 = e + r, w2 = Math.abs(z) - hd + r, s = z < 0 ? -1 : 1; let q; if (w1 > 0 && w2 > 0) { q = Math.sqrt(w1 * w1 + w2 * w2); n2[0] = (g2[0] * w1) / q; n2[1] = (g2[1] * w1) / q; n2[2] = (s * w2) / q; q -= r; } else if (w1 > w2) { q = w1 - r; n2[0] = g2[0]; n2[1] = g2[1]; n2[2] = 0; } else { q = w2 - r; n2[0] = 0; n2[1] = 0; n2[2] = s; } if (q < d) { d = q; n[0] = n2[0]; n[1] = n2[1]; n[2] = n2[2]; } }
    }
    return d; };
  const { nu, nv, h } = o.grid, cu = (nu - 1) / 2, back = o.backDrop, cv = (back + D / 2) / h, ew = Math.max(W, plinth ? plinth[0] * 0.0 : 0) / 2, ez = D / 2;
  const pos = (i, j) => {      // over the edges the sheet starts as a flared skirt with a little too much width, which falls into folds while it settles
    const x = (i - cu) * h * 0.9, z = (j - cv) * h, pl = 0.035 * Math.sin(x * 11 + 2 * o.noise(x * 0.9, 0.4, 7)), ax = Math.abs(x) - ew, az = Math.abs(z) - ez, ox = Math.max(0, ax), oz = Math.max(0, az), l = Math.hypot(ox, oz), a = 0.42, q = l > 0 ? Math.sin(a) : 0, wob = o.noise(x * 1.7 + 3, z * 1.7, 1.3) * 0.05 * smooth(0, 0.5, l);
    return [Math.sign(x) * (Math.min(Math.abs(x), ew) + ox * q) + wob, topY + 0.03 - l * Math.cos(a) * 0.93, zf + Math.sign(z) * (Math.min(Math.abs(z), ez) + oz * q + (0.04 + pl) * smooth(0, 0.3, oz)) + wob]; };
  const C = cloth({ nu, nv, h, pos, solid, sub: o.sub ?? 12, g: 9.8, air: 5, bend: o.bend ?? 0.12, wide: 0.02, shear: 0.22, thick: hh + 0.006, mu: 0.16, damp: 0.6, self: o.self ?? 0.95 });
  // y may not start below the floor
  for (let k = 0; k < C.n; k++) if (C.P[k * 3 + 1] < 0.03) C.P[k * 3 + 1] = 0.03 + 0.002 * (k % 3);
  const tg = o.grab, breath = o.breath;
  let time = 0; C.wind = (x, y, z, t, w) => { const s = time, b = breath * smooth(0.05, 0.4, s) * (1 - smooth(tg - 0.35, tg + 0.15, s)) * (0.45 + 0.55 * smooth(base - 0.25, base + 0.1, y)), gust = 1 + 0.35 * Math.sin(s * 5 + y * 2.2 + x * 1.3); w[0] = 0.25 * b * Math.sin(y * 3 + s * 3); w[1] = 0.12 * b; w[2] = -b * gust * smooth(-0.2, 0.3, z + 0.1); };
  const run = (save, frames) => {
    C.damp = 5; for (let k = 0; k < Math.round((o.settle ?? 1.2) * 60); k++) { time = -9; if (k > 40) C.damp = 2.2; C.step(1 / 60); } C.damp = 0.35; time = 0;
    // the hand: a small patch around the corner nearest to the viewer, gathered while it moves
    const R = 5, ci = o.side > 0 ? nu - 1 : 0, cj = nv - 1, held = []; for (let b = 0; b < R; b++) for (let a = 0; a < R; a++) { const i = o.side > 0 ? ci - a : ci + a; held.push([(cj - b) * nu + i, a, b]); }
    let from = null, curve = null; const kc = cj * nu + ci;
    for (let f = 0; f < frames; f++) {
      if (f > 0) { if (f / 60 > tg) C.damp = 0.12; C.selfOn = f / 60 < tg + 0.2; C.give = 1 + (o.give ?? 0) * smooth(0.05, 0.5, f / 60) * (1 - smooth(tg - 0.3, tg + 0.1, f / 60)); C.step(1 / 60); }
      save(f, C.P);
      if (!from && f / 60 >= tg) {
        const p0 = [C.P[kc * 3], C.P[kc * 3 + 1], C.P[kc * 3 + 2]]; from = held.map(([k]) => [C.P[k * 3] - p0[0], C.P[k * 3 + 1] - p0[1], C.P[k * 3 + 2] - p0[2]]); const way = [p0, ...o.path]; curve = way;
        for (const [k] of held) C.W[k] = 0; const L = new Float32Array(C.n); for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = Math.abs(i - ci), b = Math.abs(j - cj); L[j * nu + i] = (Math.hypot(a, b) * 0.75 + (a + b) * 0.25) * h * 1.03 + 0.02; } C.tether = { k: kc, L };
        const t0 = C.t; let D0 = [0]; for (let q = 1; q < way.length; q++) D0.push(D0[q - 1] + Math.hypot(way[q][0] - way[q - 1][0], way[q][1] - way[q - 1][1], way[q][2] - way[q - 1][2]));
        const cr = (a, b, c, d, u) => 0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u * u * u);
        C.hold = (S2) => { const u = S2.t - t0, s = o.speed * (u < o.ramp ? (u * u) / (2 * o.ramp) : u - o.ramp / 2), L2 = D0[D0.length - 1]; let q = 1; while (q < D0.length - 1 && D0[q] < s) q++; const e = (s - D0[q - 1]) / (D0[q] - D0[q - 1]), A = way[Math.max(0, q - 2)], B = way[q - 1], E = way[q], G = way[Math.min(way.length - 1, q + 1)], c = [0, 0, 0]; for (let x = 0; x < 3; x++) c[x] = e <= 1 ? cr(A[x], B[x], E[x], G[x], e) : E[x] + (E[x] - B[x]) * (e - 1); void L2;
          const gather = 1 - 0.55 * smooth(0, 0.25, u); held.forEach(([k], z) => { S2.P[k * 3] = c[0] + from[z][0] * gather; S2.P[k * 3 + 1] = Math.max(0.03, c[1] + from[z][1] * gather); S2.P[k * 3 + 2] = c[2] + from[z][2] * gather; }); };
      }
    }
    return { stretch: C.stretch() };
  };
  return { cloth: C, run, solid };
};

// satin: highlight drawn out along the thread, light that comes through where the lamp is behind the sheet
function satin(S, color, o = {}) {
  const c = S.hue(color), thru = S.hue(color, { l: 0.66 });
  return S.material({ color: c, roughness: 0.36, metalness: 0.30, sheen: 0.75, sheenRoughness: 0.38, sheenColor: S.hue(color, { l: 0.86, c: 0.09 }), side: S.THREE.DoubleSide, specularIntensity: 0.9 }, {
    key: "satin", uniforms: { uThru: thru, uTh: o.thru ?? 0.5 }, vpars: "attribute vec3 aT; varying vec3 vT;", vert: "vT = aT;",
    pars: "varying vec3 vT; uniform vec3 uThru; uniform float uTh;\n#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0\n uniform mat4 directionalShadowMatrix[ NUM_DIR_LIGHT_SHADOWS ];\n#endif\n",
    normal: "{ vec3 tt = normalize(normalMatrix * vT); float r1 = fract(0.5 + s3i * 0.618034), z = (r1 < 0.5 ? sqrt(2.0 * r1) - 1.0 : 1.0 - sqrt(2.0 - 2.0 * r1)) * 1.6; normal = normalize(normal + tt * z * 0.24 * min(1.0, 0.35 + 0.16 * s3cnt)); }",
    post: `{ vec3 nw = inverseTransformDirection(normal, viewMatrix); float bk = max(0.0, -dot(nw, s3keyD)), v = 1.0;
      #if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
        v = getShadow(directionalShadowMap[0], directionalLightShadows[0].shadowMapSize, directionalLightShadows[0].shadowBias, directionalLightShadows[0].shadowRadius, directionalShadowMatrix[0] * vec4(vS3W + s3keyD * 0.09, 1.0));
      #endif
      totalDiffuse += uThru * s3keyC * (0.05 + bk) * v * uTh; }` });
}
SIM.satin = satin;

const dirOf = (THREE, az, el) => { const D = Math.PI / 180; return new THREE.Vector3(Math.sin(az * D) * Math.cos(el * D), Math.sin(el * D), Math.cos(az * D) * Math.cos(el * D)); };

SIM.silk = (S, cfg, THREE) => {
  const P = S.portrait, T = S.tokens, dark = S.dark, hit = S.cue("hit", 2.6);
  S.rig("auto", { key: { az: -62, el: 36, i: dark ? 3.1 : 2.6, size: 5 }, addBoxes: dark ? [{ az: -16, el: -5, w: 64, h: 30, c: 3800, i: 2.2, fall: 1.0, soft: 0.35 }] : [] });
  S.ground("mirror", dark ? { refl: 0.5, rough: 0.05 } : { refl: 0.36, rough: 0.07 });

  // ---- the object: solid type, or the user's picture on a slab, on a plinth
  let W, H, D, G = null, letters = null, slab = false; const obj = new THREE.Group(); S.add(obj);
  if (cfg.image) {
    const tx = S.image("media"), A = clamp(tx.aspect, 0.5, 2.2); H = P ? Math.min(1.75, 1.75 / A) : Math.min(1.5, 2.6 / A); W = H * A; D = 0.16; slab = true;
    const body = S.mesh(S.rbox(W, H, D, 0.03), S.mat.chrome({ rough: 0.12, color: dark ? "#caa46a" : "#b9bcc0" }), { parent: obj, pos: [0, H / 2, 0] }); body.userData.k = 1;
    const pic = S.picture(tx, W - 0.09, H - 0.09, { parent: obj, shadow: false }); pic.position.set(0, H / 2, D / 2 + 0.004);
  } else {
    const gap = 0.075;      // room between the characters, so the sheet can sink in and show how many there are
    G = S.text(cfg.text, { size: 1, depth: 0.34, bevel: 0.05, lineHeight: 1.05, tracking: gap, parent: obj }); const k = Math.min(P ? 1.62 : 2.0, (P ? 2.05 : 3.1) / G.width, (P ? 1.9 : 1.35) / G.height), st = P ? clamp(1.35 / (k * G.height), 1, cfg.cjk ? 1.32 : 1.6) : 1; G.scale.setScalar(1); obj.remove(G);      // upright: a wide number grows taller, so it stands above its plinth and not the other way round
    G = S.text(cfg.text, { size: k, depth: clamp(0.36 * k * Math.sqrt(st), 0.24, 0.5), bevel: 0.05 * k, lineHeight: 1.05, tracking: gap, stretch: st, parent: obj, segs: 10 }); W = G.width; H = G.height; D = G.depth;
    G.setMaterial(S.mat[cfg.mat](cfg.mat === "ceramic" ? {} : { detail: 0.9 })); letters = letterGrid(SIM.partsOf(G));
  }
  const base = P ? clamp(W * 1.08 - H * 0.75, 0.45, 1.45) : 0.34, pw = W + 0.2, pd = Math.max(D + 0.3, 0.66), zf = pd / 2 - D / 2 + 0.015; obj.position.set(0, base, zf);      // the shape stands flush with the front of the plinth, so the sheet can cling to it
  S.mesh(S.rbox(pw, base, pd, 0.03), S.mat.marble(dark ? { color: "#17171b", vein: "#8b8a92", rough: 0.24 } : { color: "#efece6", vein: "#8f8a84" }), { pos: [0, base / 2, 0] });

  // ---- picture
  const top = base + H, box = new THREE.Box3(new THREE.Vector3(-pw / 2 - 0.12, 0, -pd / 2), new THREE.Vector3(pw / 2 + 0.12, top, pd / 2));
  framed(S, cfg, box, { fill: P ? 0.86 : 0.74, fillH: P ? 0.56 : 0.7, y: P ? 870 : 575, el: P ? 5 : 5, az: 0, fov: P ? 34 : 30 });
  const cam = S._cam, eye = dirOf(THREE, cam.az, cam.el).multiplyScalar(cam.dist).add(cam.target), side = cfg.side;
  S.cam.orbit(16, { from: -side * 11, to: side * 6, ease: "sineInOut" }).dolly(1, { from: 1.05, to: 1.0, t1: hit - 0.4 }).dolly(0.93, { t0: hit - 0.5, t1: S.d, ease: "sineOut" });
  S.lens.blur = P ? 12 : 10; S.focus([0, base + H / 2, pd / 2]);
  S._shadowBox = new THREE.Box3(new THREE.Vector3(-pw / 2 - 1.0, 0, -pd / 2 - 0.9), new THREE.Vector3(pw / 2 + 1.0, top + 0.5, pd / 2 + 1.7));

  // ---- the sheet
  const reach = Math.min(top * 0.66, 1.7), nu = cfg.grid || 126, h = (W * 1.12 + 2 * reach) / (nu - 1), backDrop = Math.min(top * 0.85, 1.7), nv = Math.round((backDrop + D + top * (P ? 1.04 : 0.97)) / h) + 1;
  const tg = Math.max(0.55, hit - 1.02), frames = Math.min(Math.ceil(S.d * 60) + 1, Math.ceil((hit + 1.0) * 60)), right = side;
  const R = SIM.silkRun({ W, H, D, base, plinth: [pw, pd], letters, hd: D / 2, zf, slab, grid: { nu, nv, h }, backDrop, noise: S.noise3.bind(S), grab: tg, breath: cfg.breath ?? 10, give: 0.045, side, sub: 12,
    path: [[right * (W * 0.62 + 0.3), 0.75, pd / 2 + 1.5], [eye.x + right * 0.95, eye.y * 0.75 + 0.5, lerp(pd / 2, eye.z, 0.62)], [eye.x + right * 1.5, eye.y + 0.8, eye.z + 1.2], [eye.x + right * 3, eye.y + 2.2, eye.z + 8]], speed: Math.max(8.5, eye.z * 1.25), ramp: 0.5 });
  const rec = keep(S.b.cid + ":silk", frames, nu * nv * 3, (save) => R.run(save, frames)), mesh = sheet(S, THREE, nu, nv, satin(S, cfg.color ? cfg.color : T.accent, { thru: dark ? 0.55 : 0.4 }));
  SIM.log = (SIM.log || []).concat(`silk ${nu}x${nv} ${(rec.raw.byteLength / 1e6).toFixed(0)} MB stretch ${rec.extra.stretch.toFixed(2)}`); if (cfg.debug) console.log(SIM.log.join("\n"));
  if (G) S.reflections(G.chars, { size: 256, radius: 2.4 });
  // what the breath does below the size of a simulated link: where the sheet touches the front of the characters it sinks a little into the gaps and counters
  const zF = zf + D / 2, press = (t) => { const k = 0.036 * (0.16 + 0.84 * smooth(0.15, 0.7, t)) * (1 - smooth(tg - 0.05, tg + 0.35, t)); if (!letters || k < 1e-4) return null; const L = letters.box; return (V, m) => { for (let i = 0; i < m; i++) { const a = i * 3, x = V[a], y = V[a + 1] - base, z = V[a + 2] - zF; if (x < L[0] - 0.02 || x > L[2] + 0.02 || y < -0.02 || y > L[3] - L[1] + 0.02 || z < -0.05 || z > 0.12) continue; const c = 1 - smooth(0.035, 0.11, z), edge = smooth(-0.02, 0.06, x - L[0]) * smooth(-0.02, 0.06, L[2] - x) * smooth(-0.02, 0.07, y) * smooth(0.01, 0.09, L[3] - L[1] - y); if (c > 0) V[a + 2] -= k * c * edge * smooth(-0.014, 0.11, letters.at(x, y, null)); } }; };
  let last = -1;
  return { update(u, t) {
    const on = t * 60 < frames - 1; mesh.visible = on; if (on && t !== last) { mesh.set(rec.at(t), press(t)); last = t; }
    const open = smooth(hit - 0.32, hit + 0.25, t); S.light.gain = lerp(dark ? 0.72 : 0.9, dark ? 1.12 : 1.02, open) + 0.25 * Math.exp(-Math.max(0, t - hit) * 3.2) * open; S.light.rotate = lerp(-14, 0, smooth(0, hit, t)) + 26 * S.ease.sineInOut((t - hit + 0.3) / Math.max(1, S.d - hit));
  } };
};

// ================================================================ breaking glass: a rectangle cut into cells around the point of impact, then real tumbling bodies
// sites on rings around (ix, iy), denser near the blow → long radial splinters outside, crumbs in the middle
SIM.shards = (o) => {
  const { w, h, ix, iy, rnd } = o, X0 = -w / 2, X1 = w / 2, Y0 = 0, Y1 = h, st = [], far = Math.hypot(Math.max(ix - X0, X1 - ix), Math.max(iy - Y0, Y1 - iy)), G = o.grow ?? 1.55;
  let r = o.first ?? 0.055, k = 0; st.push([ix + 0.01, iy - 0.006]);
  while (r < far * 1.05) { const n = Math.round(clamp(5 + k * 2.6, 5, 17)), a0 = rnd() * 6.283; for (let q = 0; q < n; q++) { const a = a0 + ((q + (rnd() - 0.5) * 0.75) / n) * 6.2832, d = r * (1 + (rnd() - 0.5) * 0.42), x = ix + Math.cos(a) * d, y = iy + Math.sin(a) * d; if (x > X0 + 0.015 && x < X1 - 0.015 && y > Y0 + 0.015 && y < Y1 - 0.015) st.push([x, y]); } r *= G; k++; }
  const cells = [];
  st.forEach((s, i) => {
    let P = [[X0, Y0], [X1, Y0], [X1, Y1], [X0, Y1]];
    for (let j = 0; j < st.length && P.length > 2; j++) { if (j === i) continue; const q = st[j], nx = q[0] - s[0], ny = q[1] - s[1], c = (q[0] * q[0] + q[1] * q[1] - s[0] * s[0] - s[1] * s[1]) / 2, R = []; for (let a = 0; a < P.length; a++) { const A = P[a], B = P[(a + 1) % P.length], da = A[0] * nx + A[1] * ny - c, db = B[0] * nx + B[1] * ny - c; if (da <= 0) R.push(A); if ((da < 0 && db > 0) || (da > 0 && db < 0)) { const u = da / (da - db); R.push([A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u]); } } P = R; }
    const Q = []; for (const p of P) { const l = Q[Q.length - 1]; if (!l || Math.hypot(p[0] - l[0], p[1] - l[1]) > 0.004) Q.push(p); } if (Q.length > 2 && Math.hypot(Q[0][0] - Q[Q.length - 1][0], Q[0][1] - Q[Q.length - 1][1]) < 0.004) Q.pop(); if (Q.length < 3) return;
    let A = 0, cx = 0, cy = 0; for (let a = 0; a < Q.length; a++) { const p = Q[a], q = Q[(a + 1) % Q.length], c = p[0] * q[1] - q[0] * p[1]; A += c; cx += (p[0] + q[0]) * c; cy += (p[1] + q[1]) * c; } A /= 2; if (A < 1e-5) return; cx /= 6 * A; cy /= 6 * A;
    let inr = 9, R = 0; Q.forEach((p, a) => { const q = Q[(a + 1) % Q.length], l = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1; inr = Math.min(inr, ((q[0] - p[0]) * (cy - p[1]) - (q[1] - p[1]) * (cx - p[0])) / l); R = Math.max(R, Math.hypot(p[0] - cx, p[1] - cy)); });
    cells.push({ c: [cx, cy], poly: Q.map((p) => [p[0] - cx, p[1] - cy]), area: A, inr, R, r: Math.hypot(cx - ix, cy - iy), base: Q.some((p) => p[1] < 0.002) }); });
  return { cells, sites: st };
};

// rigid bodies: polygons of thickness T that fall, tumble, hit the floor with their corners and each other with small spheres.
// b = { p, q, v, w } per body. solid(x, y, z, n, t) = anything else in the way (distance, normal), moving with velocity vel(t).
SIM.tumble = (o) => {
  const { cells, T, g = 9.8 } = o, n = cells.length, B = cells.map((c, i) => ({ p: [...o.start(c, i)], q: [0, 0, 0, 1], v: [0, 0, 0], w: [0, 0, 0], free: false, at: o.release(c, i), hold: o.hold ? o.hold(c, i) : false, im: 1 / Math.max(2e-3, c.area), ii: 1 / Math.max(2e-3, c.area) / Math.max(4e-4, 0.32 * c.R * c.R), rad: Math.min(T / 2, Math.max(0.012, c.inr)), pts: [], cor: [] }));
  cells.forEach((c, i) => { const b = B[i]; for (const p of c.poly) { b.cor.push([p[0], p[1], T / 2], [p[0], p[1], -T / 2]); } b.pts.push([0, 0, 0]); const s = 0.15; if (c.inr > 0.06) for (let x = -c.R; x <= c.R; x += s) for (let y = -c.R; y <= c.R; y += s) { let inside = true; for (let a = 0; a < c.poly.length && inside; a++) { const p = c.poly[a], q = c.poly[(a + 1) % c.poly.length], l = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1; if (((q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0])) / l < Math.min(T / 2, 0.05)) inside = false; } if (inside && Math.hypot(x, y) > s * 0.7) b.pts.push([x, y, 0]); } });
  const rot = (q, v, r) => { const [x, y, z, w] = q, a = 2 * (y * v[2] - z * v[1]), b = 2 * (z * v[0] - x * v[2]), c = 2 * (x * v[1] - y * v[0]); r[0] = v[0] + w * a + y * c - z * b; r[1] = v[1] + w * b + z * a - x * c; r[2] = v[2] + w * c + x * b - y * a; return r; };
  const r = [0, 0, 0], r2 = [0, 0, 0], nn = [0, 0, 0]; let time = 0;
  // impulse on body a (and b) at offsets ra, rb along normal m, with restitution and friction; vrel = velocity of a against the other side
  const hit = (a, ra, b, rb, mx, my, mz, pen, e, mu, ov, dt) => {
    let vx = a.v[0] + a.w[1] * ra[2] - a.w[2] * ra[1], vy = a.v[1] + a.w[2] * ra[0] - a.w[0] * ra[2], vz = a.v[2] + a.w[0] * ra[1] - a.w[1] * ra[0]; if (b) { vx -= b.v[0] + b.w[1] * rb[2] - b.w[2] * rb[1]; vy -= b.v[1] + b.w[2] * rb[0] - b.w[0] * rb[2]; vz -= b.v[2] + b.w[0] * rb[1] - b.w[1] * rb[0]; } else if (ov) { vx -= ov[0]; vy -= ov[1]; vz -= ov[2]; }
    const k = (q, rr, ax, ay, az) => { const cx = rr[1] * az - rr[2] * ay, cy = rr[2] * ax - rr[0] * az, cz = rr[0] * ay - rr[1] * ax; return q.im + q.ii * (cx * cx + cy * cy + cz * cz); };
    const vn = vx * mx + vy * my + vz * mz, want = Math.max(vn < -0.7 ? -e * vn : 0, Math.min(1.2, Math.max(0, pen - 0.003) * 0.12 / dt)); if (vn >= want) return;
    const j = (want - vn) / (k(a, ra, mx, my, mz) + (b ? k(b, rb, mx, my, mz) : 0)), push = (q, rr, x, y, z) => { q.v[0] += x * q.im; q.v[1] += y * q.im; q.v[2] += z * q.im; q.w[0] += (rr[1] * z - rr[2] * y) * q.ii; q.w[1] += (rr[2] * x - rr[0] * z) * q.ii; q.w[2] += (rr[0] * y - rr[1] * x) * q.ii; };
    push(a, ra, mx * j, my * j, mz * j); if (b) push(b, rb, -mx * j, -my * j, -mz * j);
    const tx = vx - vn * mx, ty = vy - vn * my, tz = vz - vn * mz, l = Math.hypot(tx, ty, tz); if (l > 1e-5) { const ux = tx / l, uy = ty / l, uz = tz / l, f = Math.min(mu * j, l / (k(a, ra, ux, uy, uz) + (b ? k(b, rb, ux, uy, uz) : 0))); push(a, ra, -ux * f, -uy * f, -uz * f); if (b) push(b, rb, ux * f, uy * f, uz * f); } };
  const list = []; B.forEach((b, i) => b.pts.forEach((p) => list.push({ i, p, w: [0, 0, 0], r: [0, 0, 0] }))); const H = new Map(), C = 0.17;
  return { B, step(dt) {
    for (let i = 0; i < n; i++) { const b = B[i]; if (b.hold) continue; if (!b.free) { if (time < b.at) continue; b.free = true; const k = o.kick(cells[i], i); b.v = k.v; b.w = k.w; }
      b.v[1] -= g * dt; const lv = Math.hypot(...b.v), lw = Math.hypot(...b.w), slow = lv < 0.12 && lw < 0.5 && b.touch ? 0.9 : 1, dv = Math.exp(-0.12 * dt) * slow, dw = Math.exp(-(b.touch ? 2.5 : 0.25) * dt) * slow; for (let c = 0; c < 3; c++) { b.v[c] *= dv; b.w[c] *= dw; b.p[c] += b.v[c] * dt; }
      const [x, y, z, w] = b.q, [a, d, e] = b.w, h = dt / 2; b.q[0] += h * (a * w + d * z - e * y); b.q[1] += h * (d * w + e * x - a * z); b.q[2] += h * (e * w + a * y - d * x); b.q[3] += h * (-a * x - d * y - e * z); const L = 1 / Math.hypot(...b.q); for (let c = 0; c < 4; c++) b.q[c] *= L; b.touch = false; }
    for (let i = 0; i < n; i++) { const b = B[i]; if (b.hold || !b.free) continue;
      if (b.p[1] < cells[i].R + T) for (const c of b.cor) { rot(b.q, c, r); const y = b.p[1] + r[1]; if (y < 0.001) { b.touch = true; hit(b, r, null, null, 0, 1, 0, 0.001 - y, 0.18, 0.45, null, dt); } }
      if (o.solid) for (const c of b.pts) { rot(b.q, c, r); const d = o.solid(b.p[0] + r[0], b.p[1] + r[1], b.p[2] + r[2], nn, time); if (d < b.rad) hit(b, r, null, null, nn[0], nn[1], nn[2], b.rad - d, 0.1, 0.25, o.vel(time), dt); } }
    if (time > (o.meet ?? 0.3)) { H.clear(); for (const s of list) { const b = B[s.i]; rot(b.q, s.p, s.r); for (let c = 0; c < 3; c++) s.w[c] = b.p[c] + s.r[c]; const key = (Math.floor(s.w[0] / C) + 512) * 1048576 + (Math.floor(s.w[1] / C) + 512) * 1024 + Math.floor(s.w[2] / C) + 512; s.k = key; const a = H.get(key); if (a) a.push(s); else H.set(key, [s]); }
      for (const s of list) { const b = B[s.i]; if (b.p[1] > 1.2 && !b.touch) continue; for (let x = -1; x <= 1; x++) for (let y = -1; y <= 1; y++) for (let z = -1; z <= 1; z++) { const a = H.get(s.k + x * 1048576 + y * 1024 + z); if (!a) continue; for (const q of a) { if (q.i <= s.i) continue; const e = B[q.i]; if (!b.free && !e.free) continue; const dx = s.w[0] - q.w[0], dy = s.w[1] - q.w[1], dz = s.w[2] - q.w[2], rr = b.rad + e.rad, dd = dx * dx + dy * dy + dz * dz; if (dd >= rr * rr || dd < 1e-9) continue; const l = Math.sqrt(dd); hit(b, s.r, e, q.r, dx / l, dy / l, dz / l, rr - l, 0.05, 0.35, null, dt); if (dy > 0) b.touch = b.touch || e.touch; else e.touch = e.touch || b.touch; } } } }
    time += dt; } };
};

// all pieces as one mesh, moved on the CPU: flat faces, thin polished edges (they catch the lamps), original place on the plate in aO
SIM.shardMesh = (S, THREE, cells, T, mat, edge = 0.011) => {
  const L = [], NN = [], O = [], ID = []; const v = (i, x, y, z, a, b, c, ox, oy, f) => { L.push(x, y, z); const l = Math.hypot(a, b, c) || 1; NN.push(a / l, b / l, c / l); O.push(ox, oy, f); ID.push(i); };
  cells.forEach((c, i) => { const P = c.poly, m = P.length, e = Math.min(edge, c.inr * 0.4), hz = T / 2, En = P.map((p, a) => { const q = P[(a + 1) % m], l = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1; return [(q[1] - p[1]) / l, -(q[0] - p[0]) / l]; });
    const inn = P.map((p, a) => { const A = En[(a + m - 1) % m], B = En[a], k = Math.max(0.35, 1 + A[0] * B[0] + A[1] * B[1]); return [p[0] - ((A[0] + B[0]) / k) * e, p[1] - ((A[1] + B[1]) / k) * e]; });
    const f = (x, y, z, a, b, d, fl) => v(i, x, y, z, a, b, d, x + c.c[0], y + c.c[1], fl);
    for (const s of [1, -1]) for (let a = 1; a + 1 < m; a++) { const t = s > 0 ? [0, a, a + 1] : [0, a + 1, a]; for (const k of t) f(inn[k][0], inn[k][1], hz * s, 0, 0, s, s); }
    for (let a = 0; a < m; a++) { const b = (a + 1) % m, N = En[a], p = P[a], q = P[b], ip = inn[a], iq = inn[b]; for (const s of [1, -1]) { const z0 = hz * s, z1 = (hz - e) * s, quad = s > 0 ? [[p, z1], [q, z1], [iq, z0], [p, z1], [iq, z0], [ip, z0]] : [[q, z1], [p, z1], [ip, z0], [q, z1], [ip, z0], [iq, z0]]; for (const [u, z] of quad) f(u[0], u[1], z, N[0], N[1], s, 0); }
      const z = hz - e; for (const [u, zz] of [[p, -z], [q, -z], [q, z], [p, -z], [q, z], [p, z]]) f(u[0], u[1], zz, N[0], N[1], 0, 0); } });
  const n = ID.length, P = new Float32Array(L.length), N = new Float32Array(L.length), g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(P, 3).setUsage(THREE.DynamicDrawUsage)); g.setAttribute("normal", new THREE.BufferAttribute(N, 3).setUsage(THREE.DynamicDrawUsage)); g.setAttribute("aO", new THREE.BufferAttribute(new Float32Array(O), 3)); g.boundingBox = new THREE.Box3(new THREE.Vector3(-3, 0, -3), new THREE.Vector3(3, 3, 3)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 60);
  const mesh = new THREE.Mesh(g, mat); mesh.frustumCulled = false; S.scene.add(mesh);
  mesh.set = (A) => {      // A = 7 numbers per piece: place and quaternion
    let i = -1, m = null; for (let k = 0; k < n; k++) { if (ID[k] !== i) { i = ID[k]; const o = i * 7; let x = A[o + 3], y = A[o + 4], z = A[o + 5], w = A[o + 6]; const l = 1 / (Math.sqrt(x * x + y * y + z * z + w * w) || 1); x *= l; y *= l; z *= l; w *= l; m = [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y), A[o], A[o + 1], A[o + 2]]; }
      const a = k * 3, x = L[a], y = L[a + 1], z = L[a + 2], p = NN[a], q = NN[a + 1], r = NN[a + 2]; P[a] = m[0] * x + m[1] * y + m[2] * z + m[9]; P[a + 1] = m[3] * x + m[4] * y + m[5] * z + m[10]; P[a + 2] = m[6] * x + m[7] * y + m[8] * z + m[11]; N[a] = m[0] * p + m[1] * q + m[2] * r; N[a + 1] = m[3] * p + m[4] * q + m[5] * r; N[a + 2] = m[6] * p + m[7] * q + m[8] * r; }
    g.attributes.position.needsUpdate = true; g.attributes.normal.needsUpdate = true; };
  return mesh;
};

// clear plate with a text cut into its face (white frost, or ink) and cracks that run out from one point. tx: R = distance to the text, G = distance to the next crack
function engraved(S, THREE, tx, m, o) {
  const g = S.mat.glass({ color: o.tint, thickness: 0.55, density: 0.85, disp: 0.03, ior: 1.5, shadow: 0.35, ...(o.box ? { sdf: "box", half: o.box, r: 0.015, bounces: 5 } : {}) }), h = g.userData.s3;
  Object.assign(h.uniforms, { eTx: { value: tx }, eM: { value: m }, eInk: { value: o.ink }, eGlow: o.glow, eCr: o.crack, eP: { value: new THREE.Vector2(...o.at) }, eOp: { value: o.op ?? 0.9 } });
  if (!o.box) h.uniforms.eCr = { value: 0 };
  h.key += "|engraved" + (o.box ? "B" : "S"); h.vpars = o.box ? "varying vec3 vO;" : "attribute vec3 aO; varying vec3 vO;"; h.vert = o.box ? "vO = vec3(position.xy, abs(normal.z) > 0.9 ? sign(normal.z) : 0.0);" : "vO = aO;";
  h.pars = "varying vec3 vO; uniform sampler2D eTx; uniform vec4 eM; uniform vec3 eInk; uniform float eGlow, eCr, eOp; uniform vec2 eP;\n";
  h.post += `{ vec2 q = vO.xy * eM.xy + eM.zw; vec2 t = textureLod(eTx, q, 0.0).rg; float face = step(0.5, abs(vO.z)), px = max(0.0025, s3fw), a = face * (1.0 - smoothstep(-px, px * 0.6, t.r)) * (vO.z > 0.0 ? 1.0 : 0.55);
    float rim = face * (1.0 - smoothstep(0.0, 0.012, abs(t.r + 0.006))), grain = 0.86 + 0.14 * s3n(vec3(vO.xy * 160.0, 2.0)) * s3fade(160.0);
    vec3 frost = eInk * (reflectedLight.directDiffuse * 1.15 + reflectedLight.indirectDiffuse * 1.4 + 0.02) * grain + eInk * eGlow * (0.75 + 0.5 * rim);
    totalDiffuse = mix(totalDiffuse, frost, a * eOp); diffuseColor.a = mix(diffuseColor.a, 1.0, a); totalSpecular *= 1.0 - 0.7 * a;
    if (eCr > 0.0 && face > 0.5) { float r = length(vO.xy - eP) + 0.05 * s3n(vec3(vO.xy * 9.0, 1.0)), c = (1.0 - smoothstep(0.0, max(0.006, s3fw * 1.4), t.g)) * step(r, eCr), star = exp(-r * 9.0) * step(r, eCr); totalDiffuse += (c * 1.5 + star * 0.8) * (0.35 + s3keyC * 0.35); }
    totalDiffuse += (1.0 - face) * eInk * eGlow * 0.22; }`;
  return g;
}

// ================================================================ slab_shatter
// The false sentence is cut into a thick plate; the true one comes from behind as solid type, stops for two frames while the
// cracks run out, breaks through, hangs among the pieces while the camera walks round it, and drops to the floor in the clear.
SIM.slab = (S, cfg, THREE) => {
  const P = S.portrait, T = S.tokens, dark = S.dark, hit = S.cue("hit", 2.0), D2 = Math.PI / 180, rnd = S.random(5);
  S.rig("auto", { key: { az: dark ? -46 : -40, el: 44, i: dark ? 3.0 : 2.5, size: 4 }, addBoxes: dark ? [{ az: 34, el: 4, w: 40, h: 34, c: 5000, i: 1.0, fall: 1.0, soft: 0.3 }] : [{ az: 64, el: 0, w: 40, h: 120, flag: 0.9, soft: 0.12 }, { az: -76, el: 0, w: 40, h: 120, flag: 0.9, soft: 0.12 }] });
  S.ground("mirror", dark ? { refl: 0.5, rough: 0.05 } : { refl: 0.42, rough: 0.07 });
  const w = P ? 2.15 : 3.9, h = P ? 2.7 : 2.0, Tk = 0.15, foot = 0.1;

  // ---- the plate, the text on it, where the blow lands
  const lines = cfg.wrong, F = lines.map((l) => S.glyphField(l, 120)), wide = Math.max(...F.map((f) => f.box[2] - f.box[0])), lh = 1.16, size = Math.min((w * 0.84) / wide, (h * (P ? 0.66 : 0.68)) / (1 + (lines.length - 1) * lh)), midY = h * 0.5, em = 0.36;
  const letters = letterGrid(F.map((f, i) => ({ F: f, x: 0, y: midY + ((lines.length - 1) / 2 - i) * lh * size, size, cx: (f.box[0] + f.box[2]) / 2, base: em })), 0.0075, 0.1);
  const ix = w * 0.04, iy = h * (P ? 0.47 : 0.5), sh = SIM.shards({ w, h, ix, iy, rnd, first: 0.05, grow: 1.5 }), cells = sh.cells;
  const rx = Math.ceil(w / 0.0075) + 1, ry = Math.ceil(h / 0.0075) + 1, tex = new Float32Array(rx * ry * 2); for (let j = 0, k = 0; j < ry; j++) for (let i = 0; i < rx; i++, k += 2) { const x = (i / (rx - 1) - 0.5) * w, y = (j / (ry - 1)) * h; tex[k] = letters.at(x, y, null); let a = 1e9, b = 1e9, A = null, B = null; for (const s of sh.sites) { const d = (s[0] - x) * (s[0] - x) + (s[1] - y) * (s[1] - y); if (d < a) { b = a; B = A; a = d; A = s; } else if (d < b) { b = d; B = s; } } tex[k + 1] = (b - a) / 2 / Math.hypot(A[0] - B[0], A[1] - B[1]); }
  const tx = S.own(new THREE.DataTexture(tex, rx, ry, THREE.RGFormat, THREE.FloatType)); tx.minFilter = tx.magFilter = THREE.LinearFilter; tx.needsUpdate = true;
  const glow = { value: 0 }, crack = { value: 0 }, tint = S.hue(cfg.tint || "#bfe8d8"), ink = dark ? new THREE.Color(0.93, 0.95, 0.96) : S.flat("fg"), M4 = new THREE.Vector4(1 / w, 1 / h, 0.5, 0), opt = { tint, ink, glow, crack, at: [ix, iy], op: dark ? 0.94 : 0.96 };
  const whole = S.mesh(S.rbox(w, h, Tk, 0.015), engraved(S, THREE, tx, new THREE.Vector4(1 / w, 1 / h, 0.5, 0.5), { ...opt, at: [ix, iy - h / 2], box: [w / 2, h / 2, Tk / 2] }), { pos: [0, foot + h / 2, 0] });
  const rail = S.mesh(S.rbox(w + 0.16, foot + 0.05, 0.36, 0.03), S.mat.steel_brushed({ color: dark ? "#3a3c41" : "#b9bcc1" }), { pos: [0, (foot + 0.05) / 2, 0] }); void rail;
  const lamp = dark ? S.mesh(S.rbox(w - 0.05, 0.016, 0.2, 0.006), S.mat.neon({ color: T.accent, power: 2.2 }), { pos: [0, foot + 0.056, 0] }) : null;

  // ---- the true sentence
  const G0 = S.text(cfg.right.join("\n"), { size: 1, depth: 0.2, lineHeight: 1.08 }), gs = Math.min((w * (P ? 0.97 : 0.8)) / G0.width, (h * (P ? 0.5 : 0.66)) / G0.height, P ? 1.5 : 1.4); S.scene.remove(G0);
  const holder = new THREE.Group(); S.add(holder); const G = S.text(cfg.right.join("\n"), { size: gs, depth: clamp(gs * 0.42, 0.16, 0.42), bevel: 0.045 * gs, lineHeight: 1.08, parent: holder, segs: 8 }), GH = G.height, GD = G.depth; G.setMaterial(S.mat[cfg.mat]({})); G.position.y = -GH / 2; const solidT = letterGrid(SIM.partsOf(G, -GH / 2), 0.02);

  // ---- time: normal, two frames of stillness at the blow, then a twentieth of the speed, then normal again
  const stop = 0.075, slow = 0.055, span = clamp(S.d * 0.32, 1.2, 2.1), t2 = Math.min(hit + stop + span, Math.max(hit + stop + 0.55, S.d - 1.75)), NT = Math.ceil(S.d * 240) + 1, tau = new Float32Array(NT); { let a = 0; for (let k = 0; k < NT; k++) { const t = k / 240; tau[k] = t < hit ? t - hit : a; if (t >= hit + stop) a += (slow + (1 - slow) * Math.exp(-(t - hit - stop) / 0.075) * (1 - smooth(t2 - 0.4, t2, t)) + (1 - slow) * smooth(t2, t2 + 0.4, t)) / 240; } }
  const simT = (t) => { const x = clamp(t * 240, 0, NT - 1.001), i = x | 0; return tau[i] + (tau[i + 1] - tau[i]) * (x - i); };
  const Vz = 5.8, kz = 3.1, y0 = foot + iy, vy = 0.5, yaw = cfg.yaw * D2, fall = (vy + Math.sqrt(vy * vy + 2 * 9.8 * (y0 - GH / 2))) / 9.8, zAt = (q) => (q < 0 ? Vz * q : (Vz / kz) * (1 - Math.exp(-kz * q))) - Tk / 2 - GD / 2;
  const place = (q, out) => { const e = Math.min(q, fall); out.z = zAt(q); out.y = q < 0 ? y0 + 0.3 * q * q * 0.12 : y0 + vy * e - 4.9 * e * e; const f = clamp(q, 0, fall) / fall; out.rx = q < 0 ? 0.10 : 0.10 - 0.34 * Math.sin(f * 2.2); out.ry = q < 0 ? -0.34 + 0.05 * q : lerp(-0.34, yaw, S.ease.sineInOut(f)); out.rz = q < 0 ? 0.03 + 0.03 * q : 0.03 + 0.07 * Math.sin(f * 2.6); const l = q - fall; if (l > 0) { const d = Math.exp(-7.5 * l); out.rx = -0.24 * d * Math.cos(15 * l) * 0.55 - 0.0; out.rz = 0.075 * d * Math.cos(12 * l); out.ry = yaw; } return out; };
  const st = {}, sol = (x, y, z, n, q) => { place(q, st); const dy = y - st.y, dz = z - st.z; if (Math.abs(dy) > GH / 2 + 0.2 || Math.abs(dz) > 0.9 || q < 0) return 9; const c = Math.cos(st.ry), s = Math.sin(st.ry), lx = c * x - s * dz, lz = s * x + c * dz, g2 = [0, 0], e = solidT.at(lx, dy, g2), a = Math.abs(lz) - GD / 2; let d, nx, ny, nz; if (e > 0 && a > 0) { d = Math.hypot(e, a); nx = (g2[0] * e) / d; ny = (g2[1] * e) / d; nz = ((lz < 0 ? -1 : 1) * a) / d; } else if (e > a) { d = e; nx = g2[0]; ny = g2[1]; nz = 0; } else { d = a; nx = ny = 0; nz = lz < 0 ? -1 : 1; } n[0] = c * nx + s * nz; n[1] = ny; n[2] = -s * nx + c * nz; return d; };

  // ---- the pieces
  const simD = simT(S.d) + 0.05, frames = Math.ceil(simD * 60) + 2;
  const run = (save) => { const K = SIM.tumble({ cells, T: Tk, start: (c) => [c.c[0], c.c[1] + foot, 0], release: (c) => c.r / 34, hold: (c) => c.base && Math.abs(c.c[0] - ix) > w * 0.17, meet: 0.32, solid: sol, vel: (q) => [0, q < fall ? vy - 9.8 * q : 0, q < 0 ? Vz : Vz * Math.exp(-kz * q)],
      kick: (c) => { const r = c.r + 0.05, ux = (c.c[0] - ix) / r, uy = (c.c[1] - iy) / r, f = Math.exp(-r * 0.95), sp = 2.4 * f + 0.5; return { v: [ux * sp * 1.25 + (rnd() - 0.5) * 0.7, uy * sp * 0.9 + 0.35 + (rnd() - 0.5) * 0.7, 9.5 * Math.exp(-r * 3.4) * (0.8 + 0.5 * rnd()) + 3.6 * f * (0.7 + 0.5 * rnd()) + 0.4 + rnd() * 0.6], w: [-uy * 9 * f + (rnd() - 0.5) * 7, ux * 9 * f + (rnd() - 0.5) * 7, (rnd() - 0.5) * 5] }; } }), out = new Float32Array(cells.length * 7);
    const put = (f) => { K.B.forEach((b, i) => { out.set(b.p, i * 7); out.set(b.q, i * 7 + 3); }); save(f, out); }; put(0); for (let f = 1; f < frames; f++) { for (let k = 0; k < 8; k++) K.step(1 / 480); put(f); } return {}; };
  const rec = keep(S.b.cid + ":slab", frames, cells.length * 7, run), mesh = SIM.shardMesh(S, THREE, cells, Tk, engraved(S, THREE, tx, M4, opt)); mesh.set(rec.at(0)); if (cfg.debug) console.log(`slab ${cells.length} pieces`);

  // ---- crumbs and dust: thrown forward, one small bounce, then they lie; a random row of their own, so they fly the same way when the scene is built a second time
  const NC = 900, bit = S.random(8), cr = Array.from({ length: NC }, () => { const a = bit() * 6.283, r = Math.pow(bit(), 0.7) * (P ? 1.0 : 1.3), f = Math.exp(-r * 0.8); return { p: [clamp(ix + Math.cos(a) * r, -w / 2, w / 2), foot + clamp(iy + Math.sin(a) * r, 0.02, h), (bit() - 0.5) * Tk], v: [Math.cos(a) * (0.5 + 2.6 * bit()) * f, Math.sin(a) * (0.4 + 2.2 * bit()) * f + 0.5, (1 + 7.5 * bit() * bit()) * f + 0.2], s: 0.006 + 0.02 * Math.pow(bit(), 3), w: [(bit() - 0.5) * 30, (bit() - 0.5) * 30, (bit() - 0.5) * 30], d: r / 34 }; });
  const fly = (c, q, o) => { q = Math.max(0, q - c.d); const drag = 0.9, e = (1 - Math.exp(-drag * q)) / drag; let y = c.p[1] + c.v[1] * e - 4.9 * q * q * (1 / (1 + 0.18 * q)), rot = q; if (y < c.s * 0.4) { const g = 4.9, vy0 = c.v[1], tl = (vy0 + Math.sqrt(vy0 * vy0 + 4 * g * c.p[1])) / (2 * g), b = q - tl, vb = 0.9 + 1.2 * ((c.s * 1e5) % 1), tb = vb / g; y = b > 0 && b < tb ? vb * b - g * b * b : 0; y = Math.max(y, c.s * 0.4); rot = tl + Math.min(Math.max(0, b), tb) * 0.6; } const el = Math.min(e, 1.0); o.pos.set(c.p[0] + c.v[0] * el, y, c.p[2] + c.v[2] * el); o.rot.set(c.w[0] * rot, c.w[1] * rot, c.w[2] * rot); };
  const tetra = new THREE.TetrahedronGeometry(1, 0); tetra.scale(1, 0.45, 0.8); const chips = S.instances(tetra, S.material({ color: tint, roughness: 0.08, metalness: dark ? 0.85 : 0.5, flatShading: true }, { key: "chip", post: "totalDiffuse += diffuseColor.rgb * 0.12 * s3keyC;" }), NC); chips.castShadow = false; chips.userData.noShadow = true;
  const ND = 2600, dv = new Float32Array(ND * 6); for (let i = 0; i < ND; i++) { const a = bit() * 6.283, r = Math.pow(bit(), 0.6) * 1.1; dv.set([ix + Math.cos(a) * r, foot + clamp(iy + Math.sin(a) * r, 0.02, h), 0, Math.cos(a) * (0.3 + 1.6 * bit()), Math.sin(a) * (0.3 + 1.6 * bit()) + 0.2, 0.4 + 4.5 * bit() * bit()], i * 6); }
  const dust = S.points(ND, { kind: dark ? "glow" : "dust", color: dark ? "#e8f4f0" : "#8fa39b", size: 0.013, gain: dark ? 1.1 : 1, opacity: 0.8, scale: () => 0.35 + bit() }), DP = dust.geometry.attributes.position.array;

  // ---- camera: straight on to read the sentence, then a walk of 60° round the frozen moment
  const box = new THREE.Box3(new THREE.Vector3(-w / 2, 0, -0.1), new THREE.Vector3(w / 2, foot + h, 0.1)); S.frame(box, { fill: P ? 0.86 : 0.74, fillH: P ? 0.6 : 0.76, y: P ? 830 : 560, el: P ? 5 : 4, az: 0, fov: P ? 34 : 30 }); const az0 = -22, az1 = cfg.yaw + 3, tgt = S._cam.target.clone(), far = S._cam.dist;
  S.cam.orbit(0, { from: az0 + 8, to: az0, t0: 0, t1: hit, ease: "sineInOut" }).orbit(0, { from: 0, to: az1 - az0, t0: hit + stop, t1: t2 + 0.5, ease: "sineInOut" });
  const across = Math.max(G.width / (P ? 0.84 : 0.6), GH * (P ? 0.6 : 2.6)), near = across / (2 * Math.tan((S._cam.fov / 2) * D2) * (P ? 0.5625 : 1.7778));      // across: what the lens sees from side to side at the end
  // 9:16 with captions: the feet of the sentence stay above them (1300 of 1920; the lens looks at 830), so a sentence of three lines hangs higher
  const rest = new THREE.Vector3(0, P && cfg.cap ? Math.min(GH * 0.5 + 0.34, (across * (1300 - 830)) / 1080) : GH * 0.5 + (P ? 0.34 : 0.12), zAt(9)); S.cam.pan(rest.clone().sub(tgt), { t0: t2 - 0.25, t1: t2 + 1.0, ease: "sineInOut" });
  S.cam.dolly(0.9, { t0: hit + stop, t1: t2, ease: "sineInOut" }).dolly(near / far / 0.9, { t0: t2 - 0.25, t1: t2 + 1.15, ease: "sineInOut" }).crane(0, { from: 0, to: 3, t0: hit, t1: t2 });
  S.cam.shake(9, { t0: hit, decay: 8, freq: 7 }); let land = S.d; for (let k = 0; k < NT; k++) if (tau[k] >= fall) { land = k / 240; break; } S.cam.shake(5, { t0: land, decay: 8, freq: 6 });
  S.lens.blur = P ? 15 : 13; S.boost(hit + stop, hit + stop + 0.2, 1.5); S._shadowBox = new THREE.Box3(new THREE.Vector3(-w * 0.75, 0, -1.2), new THREE.Vector3(w * 0.75, foot + h, 2.4)); SIM.landing = { land, t2 };
  return { update(u, t) {
    const q = simT(t), broken = t >= hit + stop - 1e-6; place(q, st); holder.position.set(0, st.y + (q > fall ? Math.abs(Math.sin(st.rz)) * G.width * 0.18 : 0), st.z); holder.rotation.set(st.rx, st.ry, st.rz, "YXZ"); holder.position.x = q < 0 ? ix + 0.36 * (Tk / 2 + GD / 2 + st.z) * -1 : lerp(ix, 0, smooth(0, fall, q));
    whole.visible = !broken; mesh.visible = broken; crack.value = t < hit ? 0 : ((t - hit + 0.02) / stop) * 3.4; if (broken) mesh.set(rec.at(q)); chips.visible = dust.visible = broken;
    if (broken) { chips.update((i, o) => { fly(cr[i], q, o); o.scale = cr[i].s; }); const e = (1 - Math.exp(-1.6 * q)) / 1.6; for (let i = 0; i < ND; i++) { const a = i * 6; DP[i * 3] = dv[a] + dv[a + 3] * e; DP[i * 3 + 1] = Math.max(0.01, dv[a + 1] + dv[a + 4] * e - 0.55 * q * q); DP[i * 3 + 2] = dv[a + 2] + dv[a + 5] * e; } dust.geometry.attributes.position.needsUpdate = true; dust.material.uniforms.uOp.value = 0.85 * Math.exp(-Math.max(0, q - 0.12) * 1.9); }
    const f = t < hit ? 0 : Math.exp(-(t - hit) * 9), out = t < hit ? 1 + 0.05 * Math.sin(t * 9) : Math.max(0, 1 - (t - hit) / 0.5) * (0.6 + 0.4 * Math.sin(t * 90)); glow.value = dark ? 0.8 * out : 0; if (lamp) lamp.material.emissiveIntensity = 2.2 * Math.max(0.12, out);
    S.light.gain = (dark ? 0.9 : 0.97) + 0.55 * f + (dark ? 0.2 : 0.06) * smooth(land - 0.1, land + 0.3, t); S.light.rotate = -10 + 34 * S.ease.sineInOut(u); S.lens.blur = lerp(P ? 52 : 42, P ? 13 : 11, smooth(hit - 0.22, hit, t)); S.focus(t < hit ? [0, foot + h / 2, 0.05] : [0, lerp(foot + iy, GH / 2, smooth(t2, t2 + 0.6, t)), st.z + GD / 2 + 0.05]);
  } };
};

// ================================================================ ball_pour
// grains in a hollow letter: position based contacts, walls from the letter's distance field. Every grain is meant for one vertical run
// of the shape (so no arm stays empty): it falls in from above where the sky is open, otherwise behind the glass and in through the back.
// o: letters, dh (half depth), vol (volume to fill), mean, max (count), level, from (height the balls come from), pour [t0, t1], extra (balls that miss), rnd
SIM.grains = (o) => {
  const { letters, dh, rnd, level, from } = o, [bx0, by0, bx1, by1] = letters.box, c0 = 0.02, runs = []; let sum = 0;
  for (let x = bx0 + c0 / 2; x < bx1; x += c0) { let a = null, list = []; for (let y = by0; y <= by1 + c0; y += c0) { const inn = letters.at(x, y, null) < -o.mean * 0.95; if (inn && a === null) a = y; if (!inn && a !== null) { list.push([a, y - c0]); a = null; } } list.forEach(([a0, b0], k) => { const b1 = Math.min(b0, level), len = b1 - a0 + c0; if (len > c0 * 0.5) runs.push({ x, a: a0, b: b0, sky: k === list.length - 1, w: len, s: (sum += len) }); }); }
  const area = sum * c0, vol = area * 2 * dh * 1.06, sizes = [0.80, 1.0, 1.24], m3 = (0.8 ** 3 * 0.35 + 0.45 + 1.24 ** 3 * 0.2) * 4.18879 * o.mean ** 3, nIn = Math.min(o.max, Math.round((vol * 0.70) / m3)), n = nIn + o.extra;
  const P = new Float64Array(n * 3), Q = new Float64Array(n * 3), V = new Float64Array(n * 3), R = new Float32Array(n), st = new Uint8Array(n), born = new Float32Array(n), T = new Array(n), IM = new Float32Array(n), kind = new Uint8Array(n), [t0, t1] = o.pour;
  for (let k = 0; k < n; k++) {
    const u = rnd(), sz = u < 0.35 ? 0 : u < 0.8 ? 1 : 2; kind[k] = sz; const inside = k < nIn; let r = o.mean * sizes[sz] * (0.97 + 0.06 * rnd());
    if (inside) { born[k] = t0 + (t1 - t0) * Math.pow((k + rnd()) / (nIn * 0.86), 0.92); P[k * 3 + 1] = -9; }
    else { r *= 1.05 + 0.95 * rnd() * rnd(); born[k] = t0 + (t1 - t0) * (0.42 + 0.58 * Math.sqrt((k - nIn + rnd()) / o.extra)); P[k * 3] = lerp(bx0 - 0.02, bx1 + 0.02, rnd()); P[k * 3 + 1] = from + rnd() * 0.3; P[k * 3 + 2] = rnd() < 0.62 ? dh * (0.2 + 1.5 * rnd()) : (rnd() - 0.5) * 2 * dh; V[k * 3] = (rnd() - 0.5) * 0.7; V[k * 3 + 1] = -3; V[k * 3 + 2] = 0.1 + rnd() * 0.7;
      const e = k - nIn, H = o.heroes || []; if (e < H.length) { r = H[e].r; born[k] = H[e].t; const life = Math.max(0.6, H[e].at - H[e].t - 0.55), go = 0.42 / (1 - Math.exp(-0.42 * life)); P[k * 3 + 2] = dh + r * 1.5; P[k * 3] = lerp(bx0, bx1, rnd()); V[k * 3] = (H[e].x - P[k * 3]) * go; V[k * 3 + 2] = (H[e].z - dh) * go; } }
    R[k] = r; IM[k] = 1 / (r * r * r);
  }
  const RM = o.mean * 1.24 * 1.03, G = 2 * RM + 0.012, ox = bx0 - G, oy = by0 - G, oz = -dh - G, gx = Math.ceil((bx1 - bx0) / G) + 3, gy = Math.ceil((by1 - by0) / G) + 3, gz = Math.ceil((2 * dh) / G) + 3, head = new Int32Array(gx * gy * gz), next = new Int32Array(n), cel = new Int32Array(n), half = [];
  for (let x = -1; x <= 1; x++) for (let y = -1; y <= 1; y++) for (let z = -1; z <= 1; z++) { const q = x + y * gx + z * gx * gy; if (q > 0) half.push(q); }
  let pair = new Int32Array(1 << 17), np = 0, time = t0, calm = 0; const g = o.g ?? 13, sub = 8, dt = 1 / 60 / sub, id = 1 / dt, w2 = [0, 0], live = [];
  const collect = () => { head.fill(-1); np = 0; for (const k of live) { const a = k * 3, c = clamp(((P[a] - ox) / G) | 0, 1, gx - 2) + clamp(((P[a + 1] - oy) / G) | 0, 1, gy - 2) * gx + clamp(((P[a + 2] - oz) / G) | 0, 1, gz - 2) * gx * gy; cel[k] = c; next[k] = head[c]; head[c] = k; }
    const near = (k, m) => { const a = k * 3, b = m * 3, x = P[a] - P[b], y = P[a + 1] - P[b + 1], z = P[a + 2] - P[b + 2], r = R[k] + R[m] + 0.012; if (x * x + y * y + z * z < r * r) { if (np + 2 > pair.length) { const q = new Int32Array(pair.length * 2); q.set(pair); pair = q; } pair[np++] = k; pair[np++] = m; } };
    for (const k of live) { for (let m = next[k]; m >= 0; m = next[m]) near(k, m); const c = cel[k]; for (let e = 0; e < half.length; e++) for (let m = head[c + half[e]]; m >= 0; m = next[m]) near(k, m); } };
  const outside = (x, y, z, nn) => { const e = letters.at(x, y, w2), a = Math.abs(z) - dh, s = z < 0 ? -1 : 1; if (e > 0 && a > 0) { const d = Math.hypot(e, a); nn[0] = (w2[0] * e) / d; nn[1] = (w2[1] * e) / d; nn[2] = (s * a) / d; return d; } if (e > a) { nn[0] = w2[0]; nn[1] = w2[1]; nn[2] = 0; return e; } nn[0] = nn[1] = 0; nn[2] = s; return a; };
  // where there is still room: the highest resting ball in each run; new balls go to the runs that have the most room left
  const rmean = o.mean, room = () => { for (const q of runs) q.top = q.a - rmean; for (const k of live) { const a = k * 3; if (V[a] * V[a] + V[a + 1] * V[a + 1] > 1.2) continue; const x = P[a], y = P[a + 1], r = R[k]; let i = Math.ceil((x - r * 0.8 - bx0) / c0 - 0.5); for (; i <= (x + r * 0.8 - bx0) / c0 - 0.5; i++) { const L = cols[i]; if (L) for (const q of L) if (y > q.a - r && y < q.b + r && y + r > q.top) q.top = y + r; } } let s = 0; for (const q of runs) { const e = Math.min(q.b + rmean * 0.9, level + rmean * 0.3) - q.top; q.s = s += e > rmean * 1.3 ? e * (q.sky ? 1 : 0.7) : 0; } sum = s; };
  const cols = []; for (const q of runs) { const i = Math.round((q.x - bx0) / c0 - 0.5); (cols[i] = cols[i] || []).push(q); }
  const aim = (k) => { if (sum <= 1e-6) return false; const w = rnd() * sum; let a = 0, b = runs.length - 1; while (a < b) { const m = (a + b) >> 1; if (runs[m].s < w) a = m + 1; else b = m; } const L = (T[k] = runs[a]), r = R[k], i = k * 3; P[i] = L.x + (rnd() - 0.5) * c0; P[i + 1] = from + rnd() * 0.12; P[i + 2] = L.sky ? (rnd() - 0.5) * 2 * (dh - r) : -dh - r * 1.4 - rnd() * 0.05; V[i + 1] = -3.4; return true; };
  let tick = 0; const nn = [0, 0, 0], out = []; let nextBorn = 0; const order = Array.from({ length: n }, (_, k) => k).sort((a, b) => born[a] - born[b]), fly = [];
  const step = () => {
    if (tick++ % 3 === 0) room();
    for (let s = 0; s < sub; s++) {
      time += dt; while (nextBorn < n && born[order[nextBorn]] <= time) { const k = order[nextBorn++]; if (k >= nIn) out.push(k); else if (aim(k)) fly.push(k); }
      for (let q = fly.length - 1; q >= 0; q--) { const k = fly[q], a = k * 3; V[a + 1] -= g * dt; P[a + 1] += V[a + 1] * dt; P[a + 2] += V[a + 2] * dt; const L = T[k], r = R[k]; if (P[a + 1] < L.b - r * 0.3) { if (!L.sky && P[a + 2] < -dh + r) { V[a + 2] = 2.6; V[a + 1] *= 0.93; if (P[a + 1] < L.a + r) { P[a + 1] = L.a + r; V[a + 1] = 0; } if (P[a + 2] < -dh + r) continue; } V[a + 2] *= 0.3; V[a + 1] *= 0.5; st[k] = 1; live.push(k); fly[q] = fly[fly.length - 1]; fly.pop(); } }
      if (calm < 30) {
        if (s % 2 === 0) collect();
        const f = Math.exp(-0.6 * dt); for (const k of live) { const a = k * 3; V[a + 1] -= g * dt; for (let c = 0; c < 3; c++) { Q[a + c] = P[a + c]; V[a + c] *= f; P[a + c] += V[a + c] * dt; } }
        for (let q = 0; q < np; q += 2) { const i = pair[q], j = pair[q + 1], a = i * 3, b = j * 3, x = P[a] - P[b], y = P[a + 1] - P[b + 1], z = P[a + 2] - P[b + 2], r = R[i] + R[j], l2 = x * x + y * y + z * z; if (l2 >= r * r) continue; const l = Math.sqrt(l2) || 1e-6, ia = IM[i] / (IM[i] + IM[j]), pen = r - l, e = pen / l, ea = e * ia, eb = e * (1 - ia); P[a] += x * ea; P[a + 1] += y * ea; P[a + 2] += z * ea; P[b] -= x * eb; P[b + 1] -= y * eb; P[b + 2] -= z * eb;
          let dx = P[a] - Q[a] - P[b] + Q[b], dy = P[a + 1] - Q[a + 1] - P[b + 1] + Q[b + 1], dz = P[a + 2] - Q[a + 2] - P[b + 2] + Q[b + 2]; const w = (dx * x + dy * y + dz * z) / l2; dx -= w * x; dy -= w * y; dz -= w * z; const m = Math.sqrt(dx * dx + dy * dy + dz * dz), c = m > 1e-9 ? Math.min(0.5, (0.22 * pen) / m) : 0; P[a] -= dx * c * ia; P[a + 1] -= dy * c * ia; P[a + 2] -= dz * c * ia; P[b] += dx * c * (1 - ia); P[b + 1] += dy * c * (1 - ia); P[b + 2] += dz * c * (1 - ia); }
        for (const k of live) { const a = k * 3, r = R[k], e = letters.at(P[a], P[a + 1], w2); if (e > -r) { const d = Math.min(0.08, e + r); P[a] -= w2[0] * d; P[a + 1] -= w2[1] * d; const tx = -w2[1], ty = w2[0], m = (P[a] - Q[a]) * tx + (P[a + 1] - Q[a + 1]) * ty, c = Math.sign(m) * Math.min(Math.abs(m), 0.12 * d); P[a] -= tx * c; P[a + 1] -= ty * c; } const zz = dh - r; if (P[a + 2] > zz) P[a + 2] = zz; else if (P[a + 2] < -zz) P[a + 2] = -zz; const sp = 7; for (let c = 0; c < 3; c++) V[a + c] = clamp((P[a + c] - Q[a + c]) * id, -sp, sp); }
      }
      // the ones that miss: off the glass, off the floor, off each other, and away over the floor
      for (const k of out) { const a = k * 3; V[a + 1] -= g * 0.85 * dt; let x = P[a] + V[a] * dt, y = P[a + 1] + V[a + 1] * dt, z = P[a + 2] + V[a + 2] * dt; const r = R[k]; const d = y < by1 + 0.3 ? outside(x, y, z, nn) : 9; if (d < r) { x += nn[0] * (r - d); y += nn[1] * (r - d); z += nn[2] * (r - d); const v = V[a] * nn[0] + V[a + 1] * nn[1] + V[a + 2] * nn[2]; if (v < 0) for (let c = 0; c < 3; c++) V[a + c] -= (1 + (v < -0.4 ? 0.5 : 0)) * v * nn[c]; }
        if (y < r) { y = r; if (V[a + 1] < 0) V[a + 1] = V[a + 1] < -0.5 ? -0.46 * V[a + 1] : 0; const stopAt = k - nIn < (o.heroes || []).length ? o.heroes[k - nIn].z : 99, f = Math.exp(-(z > stopAt - 0.55 ? 3.4 : 0.42) * dt); V[a] *= f; V[a + 2] *= f; } P[a] = x; P[a + 1] = y; P[a + 2] = z; }
      for (let i = 0; i < out.length; i++) for (let j = i + 1; j < out.length; j++) { const a = out[i] * 3, b = out[j] * 3, x = P[a] - P[b], r = R[out[i]] + R[out[j]]; if (x > r || x < -r) continue; const z = P[a + 2] - P[b + 2]; if (z > r || z < -r) continue; const y = P[a + 1] - P[b + 1], l2 = x * x + y * y + z * z; if (l2 >= r * r || l2 < 1e-12) continue; const l = Math.sqrt(l2), pen = (r - l) / l / 2, q = [x, y, z], v = ((V[a] - V[b]) * x + (V[a + 1] - V[b + 1]) * y + (V[a + 2] - V[b + 2]) * z) / l2; for (let c = 0; c < 3; c++) { P[a + c] += q[c] * pen; P[b + c] -= q[c] * pen; if (v < 0) { V[a + c] -= 0.75 * v * q[c]; V[b + c] += 0.75 * v * q[c]; } } }
    }
    if ((nextBorn === n || time > t1 + 0.45) && fly.length === 0) { calm++; if (calm > 10) for (const k of live) for (let c = 0; c < 3; c++) V[k * 3 + c] *= 0.75; }
  };
  return { n, nIn, P, V, R, st, kind, born, step, runs, area, get time() { return time; }, get live() { return live.length; } };
};

// clear shell: only its edge and what it reflects are there to see
SIM.shell = (S, o = {}) => S.material({ color: o.color || "#ffffff", roughness: 0.04, metalness: 0, transparent: true, depthWrite: false, side: o.side ?? S.THREE.FrontSide, envMapIntensity: 1.0 }, { key: "shell", uniforms: { uB: o.base ?? 0.03, uR: o.rim ?? 0.5 }, pars: "uniform float uB, uR;", post: "{ float fr = pow(clamp(1.0 - abs(dot(normal, normalize(vViewPosition))), 0.0, 1.0), 2.6), L = max(totalSpecular.r, max(totalSpecular.g, totalSpecular.b)), a = clamp(uB + uR * fr + L * 0.85, 0.0, 1.0); totalDiffuse = diffuseColor.rgb * (uB + uR * fr) * (0.35 + 0.65 * reflectedLight.directDiffuse / max(vec3(0.001), diffuseColor.rgb)) / a * 0.8; totalSpecular *= 0.85 / a; diffuseColor.a = a; }" });

SIM.pour = (S, cfg, THREE) => {
  const P = S.portrait, T = S.tokens, dark = S.dark, hit = S.cue("hit", 3), rnd = S.random(3), fill = cfg.fill;
  S.rig("auto", { key: { az: -40, el: 50, i: dark ? 3.2 : 2.6, size: 6 }, addBoxes: dark ? [{ az: 24, el: 8, w: 36, h: 40, c: 5200, i: 1.3, fall: 1.0, soft: 0.3 }] : [] });
  S.ground("mirror", dark ? { refl: 0.5, rough: 0.06 } : { refl: 0.4, rough: 0.08 });
  const flat = S.text(cfg.text, { size: 1, lineHeight: 1.04, tracking: 0.05 }), wide = flat.width, tall = flat.height; S.scene.remove(flat); const maxW = P ? 2.1 : 3.3, maxH = P ? 1.95 : 1.5, k0 = maxW / wide, st = cfg.cjk ? 1 : clamp((P ? 1.55 : 1.4) / (k0 * tall), 1, 1.7), k = Math.min(k0, maxH / (tall * st));
  const Dp = clamp(0.42 * k * Math.sqrt(st), 0.26, 0.46), G = S.text(cfg.text, { size: k, depth: Dp, bevel: 0.03, lineHeight: 1.04, tracking: 0.05, stretch: st, segs: 6 }), H = G.height, W = G.width, lift = 0.012; G.position.y = lift; const letters = letterGrid(SIM.partsOf(G, lift), 0.01, 0.3);
  G.setMaterial(SIM.shell(S, { color: dark ? "#ffffff" : "#3f6470", rim: dark ? 0.42 : 0.95, base: dark ? 0.02 : 0.075 })); G.chars.forEach((c) => { c.renderOrder = 6; c.userData.noShadow = true; c.castShadow = false; const b = c.clone(); b.material = SIM.shell(S, { side: THREE.BackSide, color: dark ? "#ffffff" : "#3f6470", rim: dark ? 0.3 : 0.8, base: dark ? 0.0 : 0.03 }); b.renderOrder = -1; b.castShadow = false; G.add(b); });

  // ---- how big the balls may be: they must fit the thinnest stroke, and there may be about five thousand of them
  let area = 0, inr = 0; const cell = letters.res * letters.res; for (const d of letters.d) { if (d < 0) area += cell; if (-d > inr) inr = -d; }
  const inner = Dp / 2 - 0.012, mean = clamp(Math.cbrt((area * 2 * inner * fill * 0.55) / (4300 * 4.18879 * 1.1)), 0.013, Math.min(0.036, inr * 0.36));
  let level = 99; if (fill < 0.999) { const ys = []; for (let j = 0; j < letters.ny; j++) { let c = 0; for (let i = 0; i < letters.nx; i++) if (letters.d[j * letters.nx + i] < 0) c++; ys.push(c * cell); } let a = 0; for (let j = 0; j < ys.length; j++) { a += ys[j]; if (a >= area * fill) { level = letters.y0 + j * letters.res; break; } } }
  // ---- picture: low and near; the space in front of the lens belongs to a few large balls that got away
  const box = new THREE.Box3(new THREE.Vector3(-W / 2, 0, -Dp / 2), new THREE.Vector3(W / 2, H, Dp / 2)); framed(S, cfg, box, { fill: P ? 0.9 : 0.74, fillH: P ? 0.54 : 0.66, y: P ? 850 : 560, el: P ? 3.6 : 4, az: 0, fov: P ? 38 : 32 }, fill < 0.999 ? 0 : P ? 0.2 : 0.26);
  const cam = S._cam, tanH = Math.tan((cam.fov / 2) * Math.PI / 180) * (P ? 0.5625 : 1.7778), heroes = Array.from({ length: P ? 11 : 9 }, (_, i, n = P ? 11 : 9) => { const z = cam.dist * lerp(P ? 0.16 : 0.2, P ? 0.47 : 0.5, ((i * 0.618) % 1)), half = (cam.dist - z) * tanH * 0.86; return { z, x: lerp(-half, half, (i + 0.3 + 0.4 * rnd()) / n), r: 0.042 + 0.04 * rnd(), t: lerp(-0.7, hit - 1.1, i / n), at: lerp(-0.7, hit - 1.1, i / n) + 1.7 + 0.5 * rnd() }; });
  const pre = 0.95, T1 = hit - 0.75, extra = Math.round((P ? 230 : 260) * (fill < 0.999 ? 0.8 : 1)), D = SIM.grains({ letters, dh: inner, mean, max: 5400, level, from: H + (P ? 1.7 : 0.95), pour: [-pre, T1], extra, rnd, heroes });
  const end = Math.min(S.d, hit + 3.2), frames = Math.ceil(end * 60) + 2, rec = keep(S.b.cid + ":pour", frames, D.n * 3, (save) => { for (let q = 0; q < Math.round(pre * 60); q++) D.step(); save(0, D.P); for (let f = 1; f < frames; f++) { D.step(); save(f, D.P); } return {}; }, -5);
  if (cfg.debug) console.log(`pour ${D.nIn}+${D.n - D.nIn} balls r ${mean.toFixed(4)} ${(rec.raw.byteLength / 1e6).toFixed(0)} MB level ${level.toFixed(2)} H ${H.toFixed(2)} stretch ${st.toFixed(2)}`);

  // ---- looks: four colours, one of them metal
  const cols = cfg.colors ? cfg.colors.map((c) => S.hue(c)) : [T.accent.clone(), S.hue(T.accent, { l: 0.8, c: 0.075 }), new THREE.Color("#f1e7d6"), S.hue(T.accent, { shift: dark ? 38 : -150, l: dark ? 0.78 : 0.45 })], share = cols.length === 1 ? [1] : [0.42, 0.2, 0.24, 0.14, 0.1].slice(0, cols.length), tot = share.reduce((a, b) => a + b, 0);
  const geo = new THREE.IcosahedronGeometry(1, 4), aK = new Float32Array(D.n * 2), mat = S.material({ color: "#ffffff", roughness: 0.2, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.05 }, { key: "ball", vpars: "attribute vec2 aK; varying vec2 vK; varying float vZ;", vert: "vK = aK; vZ = instanceMatrix[3].z;", uniforms: { uF: inner }, pars: "varying vec2 vK; varying float vZ; uniform float uF;", normal: "metalnessFactor = vK.x; roughnessFactor = mix(0.24, 0.16, vK.x);",
    post: "{ vec3 nw = inverseTransformDirection(normal, viewMatrix); float in1 = 1.0 - vK.y, deep = clamp((uF - vZ) / (uF * 1.6), 0.0, 1.0), ao = mix(1.0, smoothstep(-0.75, 0.75, nw.z * 0.9 + nw.y * 0.35) * mix(1.0, 0.42, deep) * 0.85 + 0.15, in1); totalDiffuse *= ao; totalSpecular *= mix(1.0, ao, 0.8); }" });
  // the colours have their own random row: when the scene is built a second time the pour is not worked out again, and the balls must keep their colours
  const M = S.instances(geo, mat, D.n), C = new THREE.Color(), tint = S.random(5); for (let i = 0; i < D.n; i++) { let u = tint() * tot, c = 0; while (c < share.length - 1 && u > share[c]) u -= share[c++]; const metal = c === cols.length - 1 && cols.length > 1; C.copy(cols[c]); if (!metal) C.multiplyScalar(0.92 + 0.16 * tint()); M.setColorAt(i, C); aK[i * 2] = metal ? 1 : 0; aK[i * 2 + 1] = i < D.nIn ? 0 : 1; } geo.setAttribute("aK", new THREE.InstancedBufferAttribute(aK, 2)); M.instanceColor.needsUpdate = true;
  const IMt = M.instanceMatrix.array; IMt.fill(0); for (let i = 0; i < D.n; i++) { IMt[i * 16] = IMt[i * 16 + 5] = IMt[i * 16 + 10] = D.R[i]; IMt[i * 16 + 15] = 1; }
  const put = (A) => { for (let i = 0; i < D.n; i++) { IMt[i * 16] = IMt[i * 16 + 5] = IMt[i * 16 + 10] = A[i * 3 + 1] < -5 ? 0 : D.R[i]; IMt[i * 16 + 12] = A[i * 3]; IMt[i * 16 + 13] = A[i * 3 + 1]; IMt[i * 16 + 14] = A[i * 3 + 2]; } M.instanceMatrix.needsUpdate = true; };

  // ---- the last one: comes down on the flattest top there is and stays
  let last = null, bx = 0; const br = P ? 0.085 : 0.075; const topAt = (x) => { for (let y = letters.box[3] + 0.02; y > letters.box[1]; y -= 0.008) if (letters.at(x, y, null) < 0) return y; return -1; };
  if (fill >= 0.999) { const hi = []; for (let x = letters.box[0]; x <= letters.box[2]; x += 0.012) hi.push([x, topAt(x)]); const mx = Math.max(...hi.map((q) => q[1])); let best = 0, run = []; for (const q of [...hi, [0, -9]]) { if (q[1] > mx - 0.03) run.push(q); else { const w = run.length * (1 + 0.15 * (run.length ? 1 - Math.abs(run[0][0]) / W : 0)); if (w > best) { best = w; bx = (run[0][0] + run[run.length - 1][0]) / 2; } run = []; } } last = S.mesh(new THREE.SphereGeometry(br, 64, 40), S.mat[cfg.last || (dark ? "gold" : "chrome")]({ detail: 0.4, bump: 0.2 })); last.userData.y = topAt(bx) + br; }
  const drop = (q) => { const g = 13; if (q < 0) return 4.0 * -q + 0.5 * g * q * q; let v = 1.55, a = 0; for (let b = 0; b < 4; b++) { const len = (2 * v) / g; if (q < a + len) { const e = q - a; return v * e - 0.5 * g * e * e; } a += len; v *= 0.42; } return 0; };

  // ---- the level: a thin line of light round the glass, and the share it stands for
  let ring = null; if (level < 90) { const w = W / 2 + (P ? 0.04 : 0.14), d = Dp / 2 + 0.05, r = 0.007, m = S.mat.neon({ color: T.accent, power: dark ? 2.6 : 1.6 }), bar = (a, b, c, x, y, z) => S.mesh(S.rbox(a, b, c, r * 0.9), m, { parent: ring, pos: [x, y, z], shadow: false }); ring = new THREE.Group(); ring.position.y = level + 0.012; S.add(ring); bar(w * 2, r * 2, r * 2, 0, 0, d); bar(w * 2, r * 2, r * 2, 0, 0, -d); bar(r * 2, r * 2, d * 2, w, 0, 0); bar(r * 2, r * 2, d * 2, -w, 0, 0); }

  const lift2 = H * (P ? 0.12 : 0.14); S.cam.orbit(0, { from: -17, to: 8, ease: "sineInOut" }).dolly(1, { from: 0.9, to: 1, t0: 0, t1: hit - 0.25, ease: "sineInOut" }).dolly(0.95, { t0: hit, t1: S.d, ease: "sineOut" }).pan([0, -lift2, 0], { t0: 0, t1: hit - 0.2, ease: "sineInOut" }); S._cam.target.y += lift2;
  S.shutter = 0.28;      // a short shutter keeps the colour of the falling balls; the engine joins the sub-samples by itself (they are instances)
  S.lens.blur = P ? 24 : 20; S._shadowBox = new THREE.Box3(new THREE.Vector3(-W / 2 - 0.4, 0, -Dp), new THREE.Vector3(W / 2 + 0.4, H + 0.2, Dp + 0.9)); let lt = -1;
  return { update(u, t) {
    if (t !== lt) { put(rec.at(Math.min(t, end))); lt = t; } if (last) { last.visible = t > hit - 0.42; last.position.set(bx, last.userData.y + drop(t - hit), 0); }
    if (ring) { const e = S.ease.expoOut((t - hit + 0.12) / 0.6); ring.visible = e > 0; ring.scale.set(Math.max(0.001, e), 1, 1); }
    const on = smooth(hit - 0.15, hit + 0.2, t); S.light.gain = (dark ? 0.86 : 0.96) + (dark ? 0.22 : 0.06) * on + 0.22 * Math.exp(-Math.max(0, t - hit) * 4) * on; S.light.rotate = lerp(-12, 14, S.ease.sineInOut(u)); S.focus([0, H * 0.55, Dp / 2]);
  } };
};

// ================================================================ domino_run
// Exact, without a solver: only the front stone of a row falls freely; every stone behind it rests with its top edge on the back of
// the next one, and that contact gives its angle: a = b + asin((p cos b - thickness) / height), b = angle of the next one.
SIM.fallTable = (h, w0, g = 9.8) => { const a = [0], dt = 1 / 480; let x = 0, v = w0; while (x < Math.PI / 2 && a.length < 4000) { v += ((1.5 * g) / h) * Math.sin(x) * dt; x += v * dt; a.push(Math.min(x, Math.PI / 2)); } const T = (a.length - 1) * dt; return { T, at: (t) => { if (t <= 0) return 0; const k = t / dt; if (k >= a.length - 1) return Math.PI / 2; const i = k | 0; return a[i] + (a[i + 1] - a[i]) * (k - i); }, when: (q) => { let i = 0; while (i < a.length - 1 && a[i] < q) i++; return i * dt; } }; };

SIM.domino = (S, cfg, THREE) => {
  const P = S.portrait, T = S.tokens, dark = S.dark, hit = S.cue("hit", 6), start = S.cue("start", 0.35), rnd = S.random(7), HP = Math.PI / 2;
  S.rig("auto", { key: { az: -48, el: 40, i: dark ? 3.2 : 2.7, size: 4 }, addBoxes: dark ? [{ az: 30, el: 5, w: 44, h: 30, c: 4200, i: 1.4, fall: 1.0, soft: 0.35 }] : [] });
  S.ground("mirror", dark ? { refl: 0.42, rough: 0.07 } : { refl: 0.34, rough: 0.09 });
  const small = { h: 0.36, w: 0.2, b: 0.046 }, big = P ? { h: 1.24, w: 1.2, b: 0.13 } : { h: 1.02, w: 1.75, b: 0.12 }, last = P ? { h: 2.6, w: 2.16, b: 0.22 } : { h: 1.95, w: 3.7, b: 0.2 }, pitch = 0.112, v = 2.55, lanes = P ? [-0.29, 0, 0.29] : [-0.42, 0, 0.42], n = cfg.chain.length;
  const fb = SIM.fallTable(big.h, 1.05), fl = SIM.fallTable(last.h, 0.8), pBig = big.h * 0.985 + small.b, touch = fb.when(Math.asin(0.985)), tau = pitch / v;
  // ---- how many small ones fit between the tip and the landing
  const free = hit - start - n * touch - fl.T, N = clamp(Math.round(free / tau / (n + 1.6)), P ? 20 : 17, 60), NL = Math.round(N * 1.6), run = (k) => (k === n ? NL : N);      // never a short row: plates close together hide each other (the wave then simply runs faster). The last row is the longest, the wall is the tallest
  // ---- the way: S-curves from slab to slab
  const A = P ? 0.36 : 0.85, stones = [], slabs = []; let x = -A * 1.6, z = 0, clock = 0;
  for (let k = 0; k <= n; k++) {
    const x1 = k === n ? 0 : (k % 2 ? -1 : 1) * A, L = run(k) * pitch, x0 = x, dx = clamp(x1 - x0, -L * 0.72, L * 0.72), wig = L > 2.4 ? 0.06 * L : 0, X = (u) => x0 + dx * smooth(0, 1, u) + wig * Math.sin(2 * Math.PI * u) * Math.sin(Math.PI * u); let lo = 0.1 * L, hi = L; const len = (dz) => { let s = 0, a = X(0); for (let q = 1; q <= 80; q++) { const b = X(q / 80); s += Math.hypot(b - a, dz / 80); a = b; } return s; }; for (let q = 0; q < 24; q++) { const m = (lo + hi) / 2; if (len(m) < L) lo = m; else hi = m; } const dz = (lo + hi) / 2;
    let s = 0, u = 0, a = X(0); const pts = []; for (let i = 0; i < run(k); i++) { while (s < i * pitch && u < 1) { u += 1 / 1600; const b = X(u); s += Math.hypot(b - a, dz / 1600); a = b; } const e = 0.004, hd = Math.atan2(X(u + e) - X(u - e), 2 * e * dz); pts.push([X(u), z + u * dz, hd]); }
    pts.forEach(([px, pz, hd], i) => { const bend = Math.abs(hd - (i ? pts[i - 1][2] : hd)), step = tau * (1 + 2.2 * bend + 0.16 * (rnd() - 0.5)); stones.push({ x: px, z: pz, hd, t: clock, run: k, i, share: (k * N + i) / (n * N + NL) }); clock += step; });
    const B = k === n ? last : big; z += dz + 0.066 + B.b - pitch; x = x0 + dx; slabs.push({ x, z, t: clock, B, k, fall: k === n ? fl : fb }); clock += k === n ? fl.T : touch; if (k < n) z += pBig;
  }
  const k0 = (hit - start) / clock, time = (t) => (t - start) / k0;      // seconds of the scene → seconds of the physics
  const slabA = (q, t) => { const B = slabs[q], e = t - B.t, a = B.fall.at(e), over = e - B.fall.T; return over > 0 ? HP - 0.026 * Math.exp(-11 * over) * Math.abs(Math.sin(21 * over)) : a; };
  const lean = (p, b, h, next) => next + Math.asin(clamp((p * Math.cos(next) - b) / h, -1, 1)), M = stones.length, ang = new Float32Array(M);
  const solve = (t) => { for (let k = 0; k <= n; k++) { const B = slabs[k]; let next = slabA(k, t), pn = 0.066 + B.B.b, bn = B.B.b; for (let i = run(k) - 1; i >= 0; i--) { const o = k * N + i, s = stones[o], t1 = i === run(k) - 1 ? B.t : stones[o + 1].t; let a = 0; if (t > s.t) { if (t < t1) { const c = Math.asin((pn - bn) / small.h), q = (t - s.t) / (t1 - s.t); a = c * (0.7 * q + 0.3 * q * q); } else a = lean(pn, bn, small.h, next); } ang[o] = a; next = a; pn = pitch; bn = small.b; } } };
  SIM.check = { solve, ang, slabs, stones, N, slabA, time };

  // ---- the stones: three or four rows side by side, bone to the accent colour along the way, with a groove and pips
  const root = new THREE.Group(); S.add(root); const g1 = S.rbox(small.w, small.h, small.b, 0.008); g1.translate(0, small.h / 2, -small.b / 2); const LN = lanes.length, cnt = M * LN, LO = P ? 11 : 9, aD = new Float32Array((cnt + LO) * 2), loose = Array.from({ length: LO }, (_, i) => { const f = (i * 0.618 + 0.1) % 1; return { x: lerp(-1, 1, (i + 0.2 + 0.6 * rnd()) / LO) * (P ? 1.25 : 2.5), z: P ? 0.72 + 1.5 * f : 0.3 + 0.75 * f, yaw: rnd() * 6.3, share: rnd() }; });
  const face = S.material({ color: "#ffffff", roughness: 0.3, clearcoat: 0.9, clearcoatRoughness: 0.08 }, { key: "domino", vpars: "attribute vec2 aD; varying vec2 vD; varying vec3 vO;", vert: "vD = aD; vO = position;", pars: "varying vec2 vD; varying vec3 vO; float pip(vec2 q, float k){ float d = 9.0; k = floor(k); for (int i = 0; i < 9; i++) { float a = float(i / 3), b = float(i - (i / 3) * 3); bool mid = i == 4, dia = i == 0 || i == 8, anti = i == 2 || i == 6, side = i == 1 || i == 7; bool on = (mid && mod(k, 2.0) > 0.5) || (dia && k > 1.5) || (anti && k > 3.5) || (side && k > 5.5); if (on) d = min(d, length(q - (vec2(a, b) - 1.0) * 0.046)); } return d; }",
    color: `{ float gr = s3fbm(vec3(vO.xy * vec2(26.0, 3.0) + vD.x * 17.0, vD.y * 3.0)); diffuseColor.rgb *= 0.93 + 0.12 * gr; if (vO.z > -0.004 || vO.z < ${(-small.b + 0.004).toFixed(4)}) { float px = max(0.0012, s3fw), d = min(pip(vO.xy - vec2(0.0, ${(small.h * 0.75).toFixed(3)}), 1.0 + mod(vD.x * 91.0, 6.0)), pip(vO.xy - vec2(0.0, ${(small.h * 0.26).toFixed(3)}), 1.0 + mod(vD.x * 57.0, 6.0))) - 0.0135, l = max(abs(vO.y - ${(small.h * 0.505).toFixed(3)}) - 0.0025, abs(vO.x) - 0.075); diffuseColor.rgb *= mix(0.12, 1.0, smoothstep(-px, px, min(d, l))); } }` });
  const mesh = S.instances(g1, face, cnt + LO), c0 = S.hue(dark ? "#efe3cd" : "#f7f1e6"), c1 = T.accent.clone(), C = new THREE.Color(); root.add(mesh);
  stones.forEach((s, i) => lanes.forEach((l, j) => { const q = i * LN + j; C.copy(c0).lerp(c1, smooth(0.05, 0.95, s.share + 0.1 * (rnd() - 0.5))); mesh.setColorAt(q, C); aD[q * 2] = rnd(); aD[q * 2 + 1] = rnd(); })); loose.forEach((s, i) => { C.copy(c0).lerp(c1, s.share); mesh.setColorAt(cnt + i, C); aD[(cnt + i) * 2] = rnd(); aD[(cnt + i) * 2 + 1] = rnd(); }); g1.setAttribute("aD", new THREE.InstancedBufferAttribute(aD, 2)); mesh.instanceColor.needsUpdate = true;

  // ---- the slabs: a cause on the face that looks at us, the consequence on the back of the last one (it lands face down)
  const lac = (c) => S.mat.lacquer({ color: c }), type = (rows, w, h, o) => { const G0 = S.text(rows.join("\n"), { size: 1, lineHeight: 1.12 }), k = Math.min((w * 0.84) / G0.width, (h * 0.8) / G0.height, o.max); S.scene.remove(G0); const G = S.text(rows.join("\n"), { size: k, depth: 0.05, bevel: 0.014, lineHeight: 1.12, parent: o.parent }); G.setMaterial(o.mat); return G; };
  slabs.forEach((B, k) => { const g = new THREE.Group(), b = B.B, end = k === n; root.add(g); B.g = g; g.position.set(B.x, 0, B.z); S.mesh(S.rbox(b.w, b.h, b.b, end ? 0.03 : 0.02), end ? S.mat.lacquer({ color: T.accent, rough: 0.42, three: { clearcoat: 0.35 } }) : dark ? lac("#2b1712") : S.mat.ceramic({ color: "#fbf8f2" }), { parent: g, pos: [0, b.h / 2, -b.b / 2] });
    // the same cause on both faces: read it while the slab stands, and again when it lies (the back is written upside down for that)
    const up = new THREE.Group(), front = new THREE.Group(); up.rotation.x = Math.PI; up.position.set(0, b.h / 2, -b.b - 0.012); front.position.set(0, b.h / 2, 0.012); g.add(up, front); B.up = up; B.front = front;
    const mat = end ? S.mat.ceramic({ color: dark ? "#fff6e6" : "#ffffff" }) : dark ? S.mat.gold({ detail: 0.7 }) : S.mat.lacquer({ color: "#17171a" });
    for (const [host, rows] of [[up, end ? cfg.result : cfg.chain[k]], [front, end ? ["?"] : cfg.chain[k]]]) { const G = type(rows, b.w, b.h, { parent: host, mat, max: end ? (P ? 1.0 : 0.95) * (host === front ? 1.7 : 1) : 0.6 }); G.position.set(0, -G.height / 2, 0); } });

  // ---- dust pressed out from under every slab
  const ND = 240, DM = (n + 1) * ND, dv = new Float32Array(DM * 6), dust = S.points(DM, { kind: "dust", color: dark ? "#b8a894" : "#a79f92", size: 0.05, opacity: 0.4, scale: () => 0.4 + rnd() * 1.3 }), DP = dust.geometry.attributes.position.array, dT = slabs.map((B) => B.t + B.fall.T); root.add(dust);
  slabs.forEach((B, k) => { for (let i = 0; i < ND; i++) { const w = B.B.w / 2, h = B.B.h, r = rnd(), side = rnd() > 0.62, a = (k * ND + i) * 6, sp = (0.5 + 1.7 * rnd()) * (k === n ? 1.7 : 1), sg = rnd() < 0.5 ? -1 : 1; if (side) dv.set([B.x + sg * w, 0.02, B.z + r * h, sg * sp, 0.12 + 0.35 * rnd(), (rnd() - 0.3) * 0.6], a); else dv.set([B.x + (r - 0.5) * 2 * w, 0.02, B.z + h, (r - 0.5) * 1.4, 0.12 + 0.4 * rnd(), sp], a); } });

  // ---- where the wave is, smoothed: the whole set slides under the camera, so light and shadow stay sharp around the action
  const FN = Math.ceil(S.d * 60) + 1, raw = [], way = []; for (let f = 0; f < FN; f++) { const t = time(f / 60); let q = [stones[0].x, stones[0].z]; for (let i = 0; i < M; i++) if (stones[i].t <= t) q = [stones[i].x, stones[i].z]; const ahead = slabs.find((B) => t < B.t); if (ahead && ahead.k < n) q = [lerp(q[0], ahead.x, P ? 0.92 : 0.72), Math.max(lerp(q[1], ahead.z, 0.5), ahead.z - (P ? 0.8 : 1.4))];      // never so far behind that the plate slips out of the side of the picture
    slabs.forEach((B, k) => { if (t >= B.t) { const e = clamp((t - B.t) / B.fall.T, 0, 1), nx = k < n ? stones[(k + 1) * N] : null; if (!nx || t < nx.t) q = [B.x, B.z + B.B.h * (k === n ? 0.5 * smooth(0, 1, e) : e * e * 0.9)]; } }); raw.push(q); }
  for (let f = 0; f < FN; f++) { let a = 0, b = 0, w = 0; for (let k = -36; k <= 36; k++) { const g = Math.exp((-k * k) / 380), q = raw[clamp(f + k, 0, FN - 1)]; a += q[0] * g; b += q[1] * g; w += g; } way.push([a / w, b / w]); }
  const E = slabs[n], endBox = new THREE.Box3(new THREE.Vector3(-last.w / 2, 0, -last.h / 2), new THREE.Vector3(last.w / 2, last.b, last.h / 2)); S.frame(endBox, { fill: P ? 0.89 : 0.72, fillH: P ? 0.56 : 0.8, y: P ? 745 : 590, el: P ? 50 : 46, az: 0, fov: P ? 34 : 30 }); const Z = { t: S._cam.target.clone(), d: S._cam.dist, el: S._cam.el, sh: [...S.shift] }, ez = E.z + last.h / 2;
  const tE = start + E.t * k0, sideAt = slabs.map((B, k) => ({ t: start + B.t * k0, s: k % 2 ? 1 : -1 })), tP = n ? start + (slabs[n - 1].t + 0.32) * k0 : start, tF = Math.max(tP, tE - 0.3),      // tF: the camera leaves for the landing place just before the last slab tips, so the slab is whole in the picture while it waits
     D0 = P ? 5.3 : 4.7; S.cam.still(); S.cam.shake(16, { t0: hit, decay: 6.5, freq: 7 }); slabs.slice(0, n).forEach((B) => S.cam.shake(5, { t0: start + (B.t + B.fall.T) * k0, decay: 9, freq: 7 }));
  S.lens.blur = P ? 20 : 17; S._shadowBox = new THREE.Box3(new THREE.Vector3(-1.9, 0, -2.0), new THREE.Vector3(1.9, last.h * 0.8, 2.2)); const mid = new THREE.Vector3();
  if (cfg.debug) console.log(`domino ${cnt} stones, ${N} a run, clock ${clock.toFixed(2)} s, played over ${(hit - start).toFixed(2)} s (x${k0.toFixed(2)})`);
  return { update(u, t) {
    const pt = time(t), pre = smooth(tP - 0.95, tP + 0.1, t); solve(pt); const fin = smooth(tF, tE + (hit - tE) * 0.92, t), f = clamp(t * 60, 0, FN - 1.001), i0 = f | 0, a = way[i0], b = way[i0 + 1], fx = lerp(lerp(a[0], b[0], f - i0), E.x, fin), fz = lerp(lerp(a[1], b[1], f - i0) + 0.5, ez, fin); root.position.set(-fx, 0, -fz);
    mesh.update((q, o) => { if (q >= cnt) { const s = loose[q - cnt], e = t - hit - 0.02 * (q - cnt) / LO, T = 0.2 + 0.09 * s.share, y = e > 0 && e < T ? 7 * e * (T - e) : 0; o.pos.set(E.x + s.x, small.b * 0.5 + y, E.z + last.h + s.z); o.rot.order = "YXZ"; o.rot.set(HP + y * 1.6, s.yaw, 0); o.pos.y += small.b * 0.5; return; } const i = (q / LN) | 0, s = stones[i], l = lanes[q - i * LN]; o.pos.set(s.x + l, 0, s.z); o.rot.order = "YXZ"; o.rot.set(ang[i], s.hd, 0); });
    slabs.forEach((B, k) => { B.g.rotation.x = slabA(k, pt);
      // the words push out of the face when the slab before has fallen and this one is whole in the picture: no half sentence at the edge
      const t1 = k ? start + (slabs[k - 1].t + slabs[k - 1].fall.T) * k0 + (P ? 0.12 : 0.05) : -9, out = smooth(t1, t1 + 0.34, t), back = k === n - 1 ? smooth(0.45, 0.85, fin) : 0; B.front.visible = out > 0; B.front.position.z = lerp(-0.075, 0.012, out); B.up.visible = back < 1; B.up.position.z = -B.B.b + lerp(-0.012, 0.075, back); });
    let near = 9; for (let k = 0; k <= n; k++) { const q = pt - dT[k]; if (q >= 0) near = Math.min(near, q); for (let i = 0; i < ND; i++) { const o = (k * ND + i) * 3, a2 = o * 2; if (q < 0 || q > 2.2) { DP[o + 1] = -5; continue; } const e = (1 - Math.exp(-2.6 * q)) / 2.6; DP[o] = dv[a2] + dv[a2 + 3] * e; DP[o + 1] = 0.02 + dv[a2 + 4] * e * 1.4; DP[o + 2] = dv[a2 + 2] + dv[a2 + 5] * e; } } dust.geometry.attributes.position.needsUpdate = true; dust.material.uniforms.uOp.value = 0.34 * Math.exp(-near * 1.9);
    // beside the wave, low, changing sides with every slab; then up and back for the last one
    let az = 0, w = 0; for (const q of sideAt) { const g = Math.exp(-((t - q.t) ** 2) / 0.9) + 1e-5; az += q.s * g; w += g; } az = (az / w) * (P ? 15 : 18); const c = S._cam; c.az = lerp(az, 0, fin); c.el = lerp(lerp(lerp(P ? 29 : 25, P ? 37 : 32, smooth(0, start + slabs[0].t * k0 * 0.9, t)), P ? 46 : 43, pre), Z.el, fin); c.dist = lerp(lerp(D0, D0 + (P ? 2.9 : 2.7), pre), Z.d, fin) + 1.0 * Math.sin(Math.PI * fin); c.target.set(lerp(0, Z.t.x, fin), lerp(P ? 0.42 : 0.34, Z.t.y, fin), lerp(P ? 0.3 : 0.2, Z.t.z, fin)); S.shift[0] = lerp(0, Z.sh[0], fin); S.shift[1] = lerp(P ? 0.1 : -0.02, Z.sh[1], fin); if (t > hit) c.dist *= lerp(1, 0.965, S.ease.sineOut((t - hit) / Math.max(0.5, S.d - hit)));
    mid.set(0, lerp(0.45, last.b, fin), lerp(0.1, 0, fin)); S.focus(mid); S.light.gain = (dark ? 0.98 : 0.97) + 0.22 * Math.exp(-Math.max(0, t - hit) * 4) * (t >= hit ? 1 : 0); S.light.rotate = lerp(-10, 12, u);
  } };
};

// ================================================================ ferrofluid
// a black liquid in a dish under a magnet: peaks stand on a hexagonal lattice, each with the profile of a field spike (steep, hollow
// sides, a rounded tip). cfg.level = numbers 0–1 over the beat (the narration's own loudness, or the caller's list)
const MIRROR = `{ vec3 nw = inverseTransformDirection(normal, viewMatrix), V = normalize(vS3W - cameraPosition), r = reflect(V, nw), o = vS3W - vec3(0.0, uTp.x, 0.0); if (uTp.x > -8.0 && r.y > 0.0) { float t = 0.01, d = 1.0; vec3 q = o; vec2 lo = uTm.xy, hi = uTm.xy + uTm.zw;
    for (int k = 0; k < 40; k++) { q = o + r * t; vec2 c = clamp(q.xy, lo, hi); vec2 w = vec2(texture2D(uT, (c - lo) / uTm.zw).r + length(q.xy - c), abs(q.z) - uTp.y); d = min(max(w.x, w.y), 0.0) + length(max(w, 0.0)); if (d < 0.002) break; t += max(d * 0.9, 0.003); if (t > 3.0) break; }
    if (d < 0.004) { vec2 c = (q.xy - lo) / uTm.zw, e = vec2(0.012) / uTm.zw; float a = texture2D(uT, c).r; vec3 n = abs(q.z) - uTp.y > a ? vec3(0.0, 0.0, sign(q.z)) : normalize(vec3(texture2D(uT, c + vec2(e.x, 0.0)).r - a, texture2D(uT, c + vec2(0.0, e.y)).r - a, 1e-4)); vec3 m = mix(uTc * 0.85, uTc * s3EnvAt(reflect(r, n), 0.12), uTp.w); m = mix(vec3(dot(m, vec3(0.33))) * 0.09 + 0.004, m, smoothstep(uTp.z - 0.012, uTp.z + 0.012, q.y)); totalSpecular = m * (0.2 + 0.8 * pow(clamp(1.0 + dot(V, nw), 0.0, 1.0), 3.0)); totalDiffuse *= 0.0; } } }`;
SIM.ferro = (S, cfg, THREE) => {
  const P = S.portrait, T = S.tokens, dark = S.dark, hit = S.cue("hit", 3.6);
  S.rig("auto", { key: { az: -118, el: 30, i: dark ? 2.6 : 2.2, size: 4, c: 3600 }, addBoxes: [{ az: -34, el: 38, w: 9, h: 62, c: 6200, i: dark ? 7 : 5, fall: 0.6, soft: 0.12 }, { az: 38, el: 34, w: 9, h: 58, c: 4600, i: dark ? 5.5 : 4.5, fall: 0.6, soft: 0.12 }] });
  S.ground("mirror", dark ? { refl: 0.4, rough: 0.07 } : { refl: 0.34, rough: 0.08 });
  const R = 1.34, lvl = 0.15, G0 = S.text(cfg.text, { size: 1, tracking: 0.03 }), maxW = P ? 1.95 : 1.95, st = cfg.cjk ? 1 : clamp((P ? 1.3 : 1.05) / ((maxW / G0.width) * G0.height), 1, 1.7), k = Math.min(maxW / G0.width, (P ? 1.45 : 1.15) / (G0.height * st)); S.scene.remove(G0);
  const G = S.text(cfg.text, { size: k, depth: clamp(0.34 * k * Math.sqrt(st), 0.18, 0.34), bevel: 0.04 * k, tracking: 0.03, stretch: st, segs: 8 }), H = G.height, W = G.width, D = G.depth;

  // ---- the liquid: one height function, used for the shape and again for the normals of every pixel
  // how far the feet of the characters are, seen from above: one row of the distance grid just over the surface
  const LG = letterGrid(SIM.partsOf(G), 0.01, 0.3), nB = 512, foot = new Float32Array(nB * 4); for (let q = 0; q < nB; q++) { let m = 9; const x = (q / (nB - 1) * 2 - 1) * R; for (let y = 0.02; y < 0.075; y += 0.0125) m = Math.min(m, LG.at(x, y, null)); foot[q * 4] = Math.min(1, m); }
  const field4 = new Float32Array(LG.nx * LG.ny * 4); for (let q = 0; q < LG.d.length; q++) field4[q * 4] = LG.d[q]; const glow = S.mat[cfg.mat]({});
  const u = { uT: { value: S.dataTexture(field4, LG.nx, LG.ny) }, uTm: { value: new THREE.Vector4(LG.x0, LG.y0, (LG.nx - 1) * LG.res, (LG.ny - 1) * LG.res) }, uTp: { value: new THREE.Vector4(-9, D / 2, 9, glow.metalness) }, uTc: { value: glow.color.clone() }, uB: { value: S.dataTexture(foot, nB, 1) }, uL: { value: 0 }, uPh: { value: 0 }, uG: { value: 0 }, uLie: { value: 1 }, uM: { value: 0 }, uRp: { value: new THREE.Vector2(0, 0) }, uFo: { value: new THREE.Vector2(W / 2, D / 2) } }, glsl = `uniform sampler2D uB, uT; uniform vec4 uTm, uTp; uniform vec3 uTc; uniform float uL, uPh, uG, uLie, uM; uniform vec2 uRp, uFo; varying vec2 vXZ;
    float fHash(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
    float fFoot(vec2 p){ float dx = texture2D(uB, vec2(p.x / ${(2 * R).toFixed(3)} + 0.5, 0.5)).r; return length(vec2(max(dx, 0.0), max(abs(p.y) - uFo.y, 0.0))); }
    float fAmp(vec2 c){ float rc = length(c), edge = smoothstep(${R.toFixed(3)}, ${(R - 0.24).toFixed(3)}, rc), ring = pow(0.5 + 0.5 * cos(rc * 13.0 - uPh), 1.6), d = length(max(abs(c) - uFo, 0.0));
      float a = uL * 0.56 * (1.0 - 0.5 * rc * rc / ${(R * R).toFixed(3)}) * (0.26 + 0.74 * ring), b = 0.50 * exp(-pow(abs(d - 0.18) / 0.13, 2.0)) + 0.08 * uL; return max(0.0, mix(a, b, uG) * edge - 0.012) * uLie * (0.86 + 0.28 * fHash(c * 7.0)); }
    float fluidH(vec2 p){ const float a = 0.142; float j0 = floor(p.y / (a * 0.866) + 0.5), h = 0.0;
      for (int dj = -1; dj <= 1; dj++) { float row = j0 + float(dj), ox = mod(row, 2.0) * 0.5 * a, i0 = floor((p.x - ox) / a + 0.5); for (int di = -1; di <= 1; di++) { vec2 c = vec2((i0 + float(di)) * a + ox, row * a * 0.866); float r = length(p - c); if (r > a * 1.25) continue; float A = fAmp(c); h += A * exp(-(sqrt(r * r + 0.00012) - 0.011) / (a * 0.245)) * smoothstep(a * 1.25, a * 0.7, r); } }
      float d = fFoot(p), rc = length(p); h += uM * 0.055 * exp(-d / 0.04) + uRp.x * 0.016 * sin(d * 34.0 - uRp.y) * exp(-d * 2.2) + 0.03 * exp((rc - ${R.toFixed(3)}) / 0.03); return h; }\n`;
  const N = 400, step = (2 * R) / N, pos = [], id = new Int32Array((N + 1) * (N + 1)).fill(-1), idx = []; for (let j = 0; j <= N; j++) for (let i = 0; i <= N; i++) { let x = -R + i * step, z = -R + j * step; const r = Math.hypot(x, z); if (r > R + step * 1.5) continue; if (r > R) { x *= R / r; z *= R / r; } id[j * (N + 1) + i] = pos.length / 3; pos.push(x, 0, z); }
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const a = id[j * (N + 1) + i], b = id[j * (N + 1) + i + 1], c = id[(j + 1) * (N + 1) + i], d = id[(j + 1) * (N + 1) + i + 1]; if (a < 0 || b < 0 || c < 0 || d < 0) continue; idx.push(a, c, b, b, c, d); }
  const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(pos), 3)); const nr = new Float32Array(pos.length); for (let i = 1; i < nr.length; i += 3) nr[i] = 1; geo.setAttribute("normal", new THREE.BufferAttribute(nr, 3)); geo.setIndex(idx); geo.boundingBox = new THREE.Box3(new THREE.Vector3(-R, 0, -R), new THREE.Vector3(R, 0.5, R)); geo.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 2 * R);
  const oil = S.material({ color: "#050507", roughness: 0.075, metalness: 0, ior: dark ? 2.1 : 1.8, specularIntensity: 1 }, { key: "ferro", uniforms: u, vpars: glsl, vert: "vXZ = position.xz; transformed.y += fluidH(position.xz);", pars: glsl, normal: "{ const float e = 0.0032; float h0 = fluidH(vXZ), hx = fluidH(vXZ + vec2(e, 0.0)), hz = fluidH(vXZ + vec2(0.0, e)); vec3 nn = normalize(vec3((h0 - hx) / e, 1.0, (h0 - hz) / e)); normal = normalize((viewMatrix * vec4(nn, 0.0)).xyz); }",
    post: MIRROR + "{ float h = fluidH(vXZ), open = mix(0.42, 1.0, smoothstep(0.0, 0.12, h + 0.12 * (1.0 - uL * uLie * (1.0 - uG) - uG * uLie))); totalSpecular *= open; totalDiffuse *= open; }" });
  const pool = S.mesh(geo, oil, { pos: [0, lvl, 0] });

  // ---- the dish
  const pr = [[0, 0.0], [R - 0.05, 0.0], [R + 0.03, 0.02], [R + 0.075, 0.08], [R + 0.085, 0.2], [R + 0.075, 0.235], [R + 0.045, 0.245], [R + 0.012, 0.23], [R, 0.2], [R - 0.004, 0.1], [0, 0.09]].map(([x, y]) => new THREE.Vector2(x, y)), dish = new THREE.LatheGeometry(new THREE.SplineCurve(pr.slice(1, 10)).getPoints(60), 160);
  S.mesh(dish, dark ? S.mat.steel_brushed({ color: "#55565c", three: { side: THREE.DoubleSide } }) : S.mat.ceramic({ three: { side: THREE.DoubleSide } }));

  // ---- drops that were spilled, in front of the dish: they stretch a little with the same field
  const br = S.random(9), drop = new THREE.SphereGeometry(1, 48, 32), dropM = S.material({ color: "#050507", roughness: 0.075, metalness: 0, ior: dark ? 2.1 : 1.8 }, { key: "ferrodrop" }), beads = Array.from({ length: P ? 9 : 7 }, (_, k) => { const r = 0.035 + 0.075 * br() * br(), z = R + (P ? 0.3 + 1.0 * ((k * 0.618) % 1) : 0.2 + 0.5 * br()), m = S.mesh(drop, dropM, { pos: [((k + 0.5) / (P ? 9 : 7) - 0.5) * (P ? 1.7 : 3.0) + 0.16 * (br() - 0.5), 0.0, z] }); m.userData.r = r; return m; });

  // ---- the number: comes up covered in the liquid, which runs off it from the top down
  const mat = S.mat[cfg.mat]({}), h3 = mat.userData.s3, wet = { value: 0 }; h3.uniforms = { ...(h3.uniforms || {}), uWet: wet }; h3.key = (h3.key || cfg.mat) + "|wet"; h3.pars = (h3.pars || "") + "\nuniform float uWet;\n"; h3.post = (h3.post || "") + `{ float run = uWet + 0.10 * s3n(vec3(vS3P.x * 9.0, vS3P.y * 1.2, vS3P.z * 9.0)) + 0.05 * s3n(vec3(vS3P.x * 31.0, 1.0, vS3P.z * 31.0)), w = smoothstep(0.012, -0.012, vS3P.y - run), l = dot(totalSpecular, vec3(0.33)); totalSpecular = mix(totalSpecular, vec3(l) * 0.16 + vec3(0.006), w); totalDiffuse = mix(totalDiffuse, vec3(0.004), w); }`;
  G.setMaterial(mat);

  // ---- loudness over the beat, smoothed the way a heavy liquid follows: quick up, slow down
  const Lv = cfg.level, FN = Math.ceil(S.d * 60) + 2, L = new Float32Array(FN), Ph = new Float32Array(FN); { let v = 0, ph = 0; const at = (t) => { const x = clamp((t / S.d) * (Lv.length - 1), 0, Lv.length - 1.0001), i = x | 0; return Lv.length < 2 ? Lv[0] : lerp(Lv[i], Lv[i + 1], x - i); }; for (let q = 0; q < 40; q++) v += (at(0) - v) * 0.2; v = Math.max(v, 0.22); for (let f = 0; f < FN; f++) { const a = Math.max(0.12, at(f / 60)); v += (a - v) * (a > v ? 0.24 : 0.07); L[f] = v; ph += (3.2 + 4.5 * v) / 60; Ph[f] = ph; } }
  const read = (A, t) => { const x = clamp(t * 60, 0, FN - 1.001), i = x | 0; return lerp(A[i], A[i + 1], x - i); };

  // ---- picture: down among the peaks first, then up and back while the number comes out
  const hw = P ? Math.max(W / 2, 0.86) : R + 0.08, box = new THREE.Box3(new THREE.Vector3(-hw, 0, -0.5), new THREE.Vector3(hw, lvl + H, 0.5)); framed(S, cfg, box, { fill: P ? 0.86 : 0.66, fillH: P ? 0.6 : 0.78, y: P ? 880 : 560, el: P ? 23 : 15, az: 0, fov: P ? 34 : 30 }); const up = H * 0.42;
  S.cam.orbit(0, { from: -20, to: 7, ease: "sineInOut" }).dolly(1, { from: P ? 0.66 : 0.6, to: 1, t0: 0, t1: hit + 0.05, ease: "sineInOut" }).crane(0, { from: P ? 9 : 9, to: 0, t0: 0, t1: hit, ease: "sineInOut" }).dolly(0.95, { t0: hit, t1: S.d, ease: "sineOut" }).pan([0, up, 0], { t0: hit - 1.5, t1: hit, ease: "sineInOut" }); S._cam.target.y -= up;
  S.lens.blur = P ? 20 : 17; S._shadowBox = new THREE.Box3(new THREE.Vector3(-R - 0.2, 0, -R - 0.2), new THREE.Vector3(R + 0.2, lvl + H, R + 0.2)); S.boost(hit - 0.7, hit + 0.1, 1.5);
  return { update(q, t) {
    u.uL.value = read(L, t); u.uPh.value = read(Ph, t); u.uG.value = smooth(hit - 1.75, hit - 0.95, t); u.uLie.value = 1 - smooth(hit - 0.55, hit + 0.3, t);
    const e = clamp((t - (hit - 0.95)) / 0.95, 0, 1), r = e <= 0 ? 0 : S.ease.sineInOut(Math.pow(e, 0.9)), over = t > hit ? 0.02 * Math.exp(-5 * (t - hit)) * Math.sin(13 * (t - hit)) : 0; G.position.y = lerp(lvl - H - 0.14, lvl - 0.025, r) + over; G.visible = e > 0; u.uTp.value.x = e > 0 ? G.position.y : -9; u.uM.value = smooth(0.02, 0.2, e); u.uRp.value.set(t > hit - 0.5 ? Math.min(1, (t - hit + 0.5) * 2) * Math.exp(-Math.max(0, t - hit) * 1.5) + 0.05 : 0, (t - hit) * 15);
    wet.value = lerp(H * 1.15, 0.035, S.ease.sineInOut(clamp((t - (hit - 0.42)) / 0.85, 0, 1))); u.uTp.value.z = wet.value;
    S.light.gain = 0.95 + 0.2 * smooth(hit - 0.2, hit + 0.25, t) + 0.2 * Math.exp(-Math.max(0, t - hit) * 3.5) * (t >= hit ? 1 : 0); S.light.rotate = lerp(-16, 3, S.ease.sineInOut(q)); beads.forEach((b, k) => { const w = b.userData.r; b.scale.set(w, w * (0.42 + 0.22 * u.uL.value * u.uLie.value * (0.6 + 0.4 * Math.sin(u.uPh.value - k * 1.7))), w); }); S.focus([0, lvl + 0.12 + H * 0.4 * smooth(hit - 0.7, hit, t), lerp(0.35, D / 2, smooth(hit - 0.9, hit, t))]);
  } };
};

// ================================================================ soft bodies: one elastic lattice per letter
// Every letter sits in a small lattice of 4 × 5 × 1 cells; the cells carry mass and stiffness where the letter has material. The
// material is a neo-Hookean solid that keeps its volume, with a little inner friction (it wobbles, then rests). Letters touch the
// ground and each other with points on their own outline against the distance field of the other letter.
// bodies: [{ box: [x0, y0, x1, y1], hd, dist(x, y, g) → distance + gradient, pts: [[x, y, z]], home: [x, y], from: { y, tilt, lean, x }, land }]
// points on the outline of a letter (front and back), about `gap` apart: what it touches the world with
SIM.outlinePoints = (F, size, cx, base, hd, gap0 = 0.055) => { const low = (F.box[1] - base) * size + 0.09, gap1 = gap0 * 0.45, gap = gap0, out = [], used = new Set(), st = Math.max(1, Math.round((gap1 * 0.35) / size / F.h)); for (let j = 0; j < F.ny; j += st) for (let i = 0; i < F.nx; i += st) { const u = F.x0 + i * F.h, v = F.y0 + j * F.h, d = F.at(u, v); if (Math.abs(d) > F.h * st) continue; const e = F.h, gx = (F.at(u + e, v) - F.at(u - e, v)) / (2 * e), gy = (F.at(u, v + e) - F.at(u, v - e)) / (2 * e), l = Math.hypot(gx, gy) || 1, x = (u - (gx / l) * d - cx) * size, y = (v - (gy / l) * d - base) * size, e2 = y < low ? gap1 : gap, k = (y < low ? "l" : "") + Math.round(x / e2) + ":" + Math.round(y / e2); if (used.has(k)) continue; used.add(k); out.push([x, y, hd * 0.86], [x, y, -hd * 0.86]); } return out; };
// the lattice of a thin or tiny character is made wider than its ink: narrow cells would have to be soft as mush to stay computable
SIM.latticeBox = (box, H) => { const mw = Math.max(0, 0.42 * H - (box[2] - box[0])) / 2, mh = Math.max(0, 0.42 * H - (box[3] - box[1])); return [box[0] - mw, box[1], box[2] + mw, box[3] + mh]; };
SIM.soft = (o) => {
  const NX = 4, NY = 5, NN = (NX + 1) * (NY + 1) * 2, g = o.g ?? 15, SUB = o.sub ?? 16, DT = 1 / 60 / SUB, Q = 0.57735, mu0 = 0.75, dN = [];
  for (let q = 0; q < 8; q++) { const u = q & 1 ? Q : -Q, v = q & 2 ? Q : -Q, w = q & 4 ? Q : -Q, r = []; for (let c = 0; c < 8; c++) { const a = c & 1 ? 1 : -1, b = c & 2 ? 1 : -1, e = c & 4 ? 1 : -1; r.push([(a * (1 + b * v) * (1 + e * w)) / 4, (b * (1 + a * u) * (1 + e * w)) / 4, (e * (1 + a * u) * (1 + b * v)) / 4]); } dN.push(r); }      // × 1 / cell size
  const node = (i, j, k) => (j * (NX + 1) + i) * 2 + k;
  const B = o.bodies.map((d, id) => {
    const [x0, y0, x1, y1] = d.box, hx = (x1 - x0) / NX, hy = (y1 - y0) / NY, hz = 2 * d.hd, X0 = new Float64Array(NN * 3), M = new Float64Array(NN), cells = [], H = y1 - y0, cell = Math.min(hx, hy, hz), c = Math.min(Math.max(17 * H, o.v / 0.45), (0.2 * cell) / DT), wMax = (3.8 * c) / cell, E = c * c,      // no stiffer than the time step can carry
       nu = 0.42, G = E / (2 * (1 + nu)), L = (E * nu) / ((1 + nu) * (1 - 2 * nu));
    for (let j = 0; j <= NY; j++) for (let i = 0; i <= NX; i++) for (let k = 0; k < 2; k++) { const a = node(i, j, k) * 3; X0[a] = x0 + i * hx; X0[a + 1] = y0 + j * hy; X0[a + 2] = k ? d.hd : -d.hd; }
    for (let j = 0; j < NY; j++) for (let i = 0; i < NX; i++) { const ids = []; for (let q = 0; q < 8; q++) ids.push(node(i + (q & 1), j + ((q >> 1) & 1), q >> 2)); const occ = []; for (let q = 0; q < 4; q++) { let n = 0; for (let a = 0; a < 25; a++) { const x = x0 + (i + ((q & 1) + ((a % 5) + 0.5) / 5) / 2) * hx, y = y0 + (j + ((q >> 1) + (((a / 5) | 0) + 0.5) / 5) / 2) * hy; if (d.dist(x, y, null) < 0) n++; } occ.push(n / 25); } const w = Array.from({ length: 8 }, (_, q) => Math.max(0.35, occ[q & 3])); cells.push({ ids, w }); for (let q = 0; q < 8; q++) M[ids[q]] += (w[q] * hx * hy * hz) / 8; }
    const slim = clamp((d.w ?? x1 - x0) / (0.5 * (d.h ?? H)), 0.3, 1);      // a thin character stands on a narrow foot: it is held up more firmly and kicked less
    return { ...d, id, x0, y0, hx, hy, hz, H, slim, X0, M, cells, G, L, eta: Math.min(0.0075, 0.45 / (DT * wMax * wMax)) * G, X: new Float64Array(X0), V: new Float64Array(NN * 3), F: new Float64Array(NN * 3), lo: [0, 0, 0], hi: [0, 0, 0], on: false, seen: new Map(), minJ: 1, total: M.reduce((a, b) => a + b, 0) };
  });
  // where a point of the undeformed letter is: 8 nodes and their shares
  const at = (b, x, y, z, I, W) => { const u = clamp((x - b.x0) / b.hx, 0, NX - 1e-6), v = clamp((y - b.y0) / b.hy, 0, NY - 1e-6), w = clamp((z + b.hd) / b.hz, 0, 1), i = u | 0, j = v | 0, a = u - i, c = v - j; for (let q = 0; q < 8; q++) { I[q] = node(i + (q & 1), j + ((q >> 1) & 1), q >> 2); W[q] = (q & 1 ? a : 1 - a) * (q & 2 ? c : 1 - c) * (q & 4 ? w : 1 - w); } };
  for (const b of B) { b.pI = new Int32Array(b.pts.length * 8); b.pW = new Float64Array(b.pts.length * 8); const I = [], W = []; b.pts.forEach((p, k) => { at(b, p[0], p[1], p[2], I, W); for (let q = 0; q < 8; q++) { b.pI[k * 8 + q] = I[q]; b.pW[k * 8 + q] = W[q]; } });
    // start: whole, tilted, falling so that it lands on its beat
    const f = b.from, ca = Math.cos(f.tilt), sa = Math.sin(f.tilt), cl = Math.cos(f.lean), sl = Math.sin(f.lean), my = b.y0 + b.H / 2; for (let k = 0; k < NN; k++) { const a = k * 3, x = b.X0[a] - (b.x0 + (b.hx * NX) / 2), y = b.X0[a + 1] - my, z = b.X0[a + 2], x2 = x * ca - y * sa, y2 = x * sa + y * ca; b.X[a] = b.home[0] + f.x + x2 + (b.x0 + (b.hx * NX) / 2); b.X[a + 1] = b.home[1] + b.H / 2 + f.y + y2 * cl - z * sl; b.X[a + 2] = y2 * sl + z * cl; b.V[a + 1] = -f.v; } let low = 1e9; for (const p of b.pts.keys()) { let y = 0; for (let q = 0; q < 8; q++) y += b.pW[p * 8 + q] * b.X[b.pI[p * 8 + q] * 3 + 1]; low = Math.min(low, y); } b.low = low; b.foot = Math.max(6, b.pts.filter((p) => p[1] < b.y0 + 0.05).length); }
  const FF = new Float64Array(9), FD = new Float64Array(9), PP = new Float64Array(9), gr = [0, 0], I2 = new Int32Array(8), W2 = new Float64Array(8);
  const elastic = (b) => {
    const { X, V, F, G, L, eta } = b, s = [1 / b.hx, 1 / b.hy, 1 / b.hz], vol = (b.hx * b.hy * b.hz) / 8;
    for (const c of b.cells) for (let q = 0; q < 8; q++) {
      FF.fill(0); FD.fill(0); const D = dN[q]; for (let n = 0; n < 8; n++) { const a = c.ids[n] * 3, e = D[n], e0 = e[0] * s[0], e1 = e[1] * s[1], e2 = e[2] * s[2]; for (let r = 0; r < 3; r++) { const x = X[a + r], v = V[a + r], t = r * 3; FF[t] += x * e0; FF[t + 1] += x * e1; FF[t + 2] += x * e2; FD[t] += v * e0; FD[t + 1] += v * e1; FD[t + 2] += v * e2; } }
      const c0 = FF[4] * FF[8] - FF[5] * FF[7], c1 = FF[5] * FF[6] - FF[3] * FF[8], c2 = FF[3] * FF[7] - FF[4] * FF[6], c3 = FF[2] * FF[7] - FF[1] * FF[8], c4 = FF[0] * FF[8] - FF[2] * FF[6], c5 = FF[1] * FF[6] - FF[0] * FF[7], c6 = FF[1] * FF[5] - FF[2] * FF[4], c7 = FF[2] * FF[3] - FF[0] * FF[5], c8 = FF[0] * FF[4] - FF[1] * FF[3], J = FF[0] * c0 + FF[1] * c1 + FF[2] * c2, k = L * (J - 1) * (J < 0.55 ? 1 + 14 * (0.55 - J) : 1) - G; if (J < b.minJ) b.minJ = J;
      // inner friction works on the rate of strain only, so turning as a whole costs nothing
      const s00 = FF[0] * FD[0] + FF[3] * FD[3] + FF[6] * FD[6], s11 = FF[1] * FD[1] + FF[4] * FD[4] + FF[7] * FD[7], s22 = FF[2] * FD[2] + FF[5] * FD[5] + FF[8] * FD[8], s01 = (FF[0] * FD[1] + FF[3] * FD[4] + FF[6] * FD[7] + FF[1] * FD[0] + FF[4] * FD[3] + FF[7] * FD[6]) / 2, s02 = (FF[0] * FD[2] + FF[3] * FD[5] + FF[6] * FD[8] + FF[2] * FD[0] + FF[5] * FD[3] + FF[8] * FD[6]) / 2, s12 = (FF[1] * FD[2] + FF[4] * FD[5] + FF[7] * FD[8] + FF[2] * FD[1] + FF[5] * FD[4] + FF[8] * FD[7]) / 2, h = 2 * eta;
      PP[0] = G * FF[0] + k * c0 + h * (FF[0] * s00 + FF[1] * s01 + FF[2] * s02); PP[1] = G * FF[1] + k * c1 + h * (FF[0] * s01 + FF[1] * s11 + FF[2] * s12); PP[2] = G * FF[2] + k * c2 + h * (FF[0] * s02 + FF[1] * s12 + FF[2] * s22); PP[3] = G * FF[3] + k * c3 + h * (FF[3] * s00 + FF[4] * s01 + FF[5] * s02); PP[4] = G * FF[4] + k * c4 + h * (FF[3] * s01 + FF[4] * s11 + FF[5] * s12); PP[5] = G * FF[5] + k * c5 + h * (FF[3] * s02 + FF[4] * s12 + FF[5] * s22); PP[6] = G * FF[6] + k * c6 + h * (FF[6] * s00 + FF[7] * s01 + FF[8] * s02); PP[7] = G * FF[7] + k * c7 + h * (FF[6] * s01 + FF[7] * s11 + FF[8] * s12); PP[8] = G * FF[8] + k * c8 + h * (FF[6] * s02 + FF[7] * s12 + FF[8] * s22);
      const w = vol * c.w[q]; for (let n = 0; n < 8; n++) { const a = c.ids[n] * 3, e = D[n], e0 = e[0] * s[0] * w, e1 = e[1] * s[1] * w, e2 = e[2] * s[2] * w; F[a] -= PP[0] * e0 + PP[1] * e1 + PP[2] * e2; F[a + 1] -= PP[3] * e0 + PP[4] * e1 + PP[5] * e2; F[a + 2] -= PP[6] * e0 + PP[7] * e1 + PP[8] * e2; }
    }
  };
  // a push at a point of one body (against the ground) or between two bodies: speed along n becomes at least `want`, friction across
  const push = (A, ka, C, IC, WC, n, want) => {
    let vx = 0, vy = 0, vz = 0, inv = 0; for (let q = 0; q < 8; q++) { const a = A.pI[ka + q], w = A.pW[ka + q]; vx += w * A.V[a * 3]; vy += w * A.V[a * 3 + 1]; vz += w * A.V[a * 3 + 2]; inv += (w * w) / A.M[a]; } if (C) for (let q = 0; q < 8; q++) { const a = IC[q], w = WC[q]; vx -= w * C.V[a * 3]; vy -= w * C.V[a * 3 + 1]; vz -= w * C.V[a * 3 + 2]; inv += (w * w) / C.M[a]; }
    const vn = vx * n[0] + vy * n[1] + vz * n[2]; if (vn >= want) return; const j = (want - vn) / inv, tx = vx - vn * n[0], ty = vy - vn * n[1], tz = vz - vn * n[2], tl = Math.sqrt(tx * tx + ty * ty + tz * tz), jt = tl > 1e-9 ? Math.min((C ? 0.25 : mu0) * j, tl / inv) / tl : 0, px = n[0] * j - tx * jt, py = n[1] * j - ty * jt, pz = n[2] * j - tz * jt;
    for (let q = 0; q < 8; q++) { const a = A.pI[ka + q], w = A.pW[ka + q] / A.M[a]; A.V[a * 3] += px * w; A.V[a * 3 + 1] += py * w; A.V[a * 3 + 2] += pz * w; } if (C) for (let q = 0; q < 8; q++) { const a = IC[q], w = WC[q] / C.M[a]; C.V[a * 3] -= px * w; C.V[a * 3 + 1] -= py * w; C.V[a * 3 + 2] -= pz * w; }
  };
  // jelly is sticky: a point that touched the ground lets go only after a while of pulling (not for long: a grip that stays would hold a tilted letter tilted)
  const stick = (A, ka) => { let vy = 0, inv = 0; for (let q = 0; q < 8; q++) { const a = A.pI[ka + q], w = A.pW[ka + q]; vy += w * A.V[a * 3 + 1]; inv += (w * w) / A.M[a]; } if (vy <= 0) return; const j = Math.min(vy / inv, (A.total / A.foot) * (o.stick ?? 9) * A.slim * A.slim * (1 - 0.9 * smooth(0.25, 0.7, time - A.hitT)) * g * DT); for (let q = 0; q < 8; q++) { const a = A.pI[ka + q]; A.V[a * 3 + 1] -= (j * A.pW[ka + q]) / A.M[a]; } };
  const cling = (A, ka, C, IC, WC, n) => { let v = 0, inv = 0; for (let q = 0; q < 8; q++) { const a = A.pI[ka + q], w = A.pW[ka + q], b = IC[q], e = WC[q]; for (let r = 0; r < 3; r++) v += n[r] * (w * A.V[a * 3 + r] - e * C.V[b * 3 + r]); inv += (w * w) / A.M[a] + (e * e) / C.M[b]; } if (v <= 0) return; const j = Math.min(v / inv, (A.total / A.foot) * (o.stick ?? 9) * 3 * g * DT); for (let q = 0; q < 8; q++) { const a = A.pI[ka + q], w = (j * A.pW[ka + q]) / A.M[a], b = IC[q], e = (j * WC[q]) / C.M[b]; for (let r = 0; r < 3; r++) { A.V[a * 3 + r] -= n[r] * w; C.V[b * 3 + r] += n[r] * e; } } };
  const UP = [0, 1, 0], nw = [0, 0, 0], loc = [0, 0, 0]; let time = 0, pen = 0; const hits = B.map(() => null);
  const point = (b, ka, out) => { let x = 0, y = 0, z = 0; for (let q = 0; q < 8; q++) { const a = b.pI[ka + q] * 3, w = b.pW[ka + q]; x += w * b.X[a]; y += w * b.X[a + 1]; z += w * b.X[a + 2]; } out[0] = x; out[1] = y; out[2] = z; };
  const step = () => { for (let s = 0; s < SUB; s++) {
    time += DT;
    for (const b of B) { if (time < b.start) continue; b.F.fill(0); if (b.on) elastic(b); const age = b.on ? time - b.hitT : 0, late = o.shock ? time - o.shock.t : age, calm = smooth(1.2, 2.4, Math.min(age, late)), w2 = 55 / (b.slim * b.slim), dm = (3.0 + 12 * calm) / b.slim, gE = g * (1 - 0.6 * smooth(0.5, 1.6, age)), wT = b.on ? 60 + 130 * smooth(0.05, 0.5, age) : 0; let cy = 0, vy = 0; for (let k = 0; k < NN; k++) { cy += b.M[k] * (b.X[k * 3 + 1] - b.X0[k * 3 + 1]); vy += b.M[k] * b.V[k * 3 + 1]; } cy /= b.total; vy /= b.total; const sink = b.on && vy > 0 ? 7 * vy : 0;      // a weak hand keeps it upright and takes the hop out of the rebound
      for (let k = 0; k < NN; k++) { const a = k * 3, m = b.M[k]; b.V[a] += (b.F[a] / m - w2 * (b.X[a] - b.X0[a] - b.home[0]) - dm * b.V[a]) * DT; b.V[a + 1] += (b.F[a + 1] / m - gE - sink - wT * (b.X[a + 1] - b.X0[a + 1] - cy)) * DT; b.V[a + 2] += (b.F[a + 2] / m - w2 * (b.X[a + 2] - b.X0[a + 2]) - dm * b.V[a + 2]) * DT; }
      for (let r = 0; r < 3; r++) { let lo = 1e9, hi = -1e9; for (let k = r; k < NN * 3; k += 3) { const q = b.X[k]; if (q < lo) lo = q; if (q > hi) hi = q; } b.lo[r] = lo - 0.03; b.hi[r] = hi + 0.03; } }
    for (const b of B) { if (time < b.start) continue; const X = b.X;
      for (let p = 0; p < b.pts.length; p++) { const ka = p * 8; point(b, ka, loc); if (loc[1] < 0) { push(b, ka, null, null, null, UP, Math.min(1.2, (-loc[1] * 0.12) / DT)); if (!b.on) { b.on = true; b.hitT = time; } } else if (b.on && loc[1] < 0.05 && b.home[1] < 0.01) stick(b, ka);
        for (const c of B) { if (c === b || time < c.start || loc[0] < c.lo[0] || loc[0] > c.hi[0] || loc[1] < c.lo[1] || loc[1] > c.hi[1] || loc[2] < c.lo[2] || loc[2] > c.hi[2]) continue;
          // which point of the other letter is here? a few Newton steps through its lattice, starting from last time
          const key = p * 16 + c.id; let u = b.seen.get(key); if (!u) { u = [clamp(loc[0] - c.home[0], c.box[0], c.box[2]), clamp(loc[1] - c.home[1] + c.box[1], c.box[1], c.box[3]), clamp(loc[2], -c.hd, c.hd)]; b.seen.set(key, u); } let ok = false, Fi = null;
          for (let it = 0; it < 3; it++) { u[0] = clamp(u[0], c.box[0] - 0.02, c.box[2] + 0.02); u[1] = clamp(u[1], c.box[1] - 0.02, c.box[3] + 0.02); u[2] = clamp(u[2], -c.hd, c.hd); at(c, u[0], u[1], u[2], I2, W2); let ex = loc[0], ey = loc[1], ez = loc[2]; FF.fill(0); const uu = clamp((u[0] - c.x0) / c.hx, 0, NX - 1e-6), vv = clamp((u[1] - c.y0) / c.hy, 0, NY - 1e-6), a = uu - (uu | 0), bb = vv - (vv | 0), ww = clamp((u[2] + c.hd) / c.hz, 0, 1);
            for (let q = 0; q < 8; q++) { const n = I2[q] * 3, w = W2[q], wx = q & 1 ? a : 1 - a, wy = q & 2 ? bb : 1 - bb, wz = q & 4 ? ww : 1 - ww, dx = ((q & 1 ? 1 : -1) * wy * wz) / c.hx, dy = ((q & 2 ? 1 : -1) * wx * wz) / c.hy, dz = ((q & 4 ? 1 : -1) * wx * wy) / c.hz; for (let r = 0; r < 3; r++) { const x = c.X[n + r]; FF[r * 3] += x * dx; FF[r * 3 + 1] += x * dy; FF[r * 3 + 2] += x * dz; } ex -= w * c.X[n]; ey -= w * c.X[n + 1]; ez -= w * c.X[n + 2]; }
            const c0 = FF[4] * FF[8] - FF[5] * FF[7], c1 = FF[5] * FF[6] - FF[3] * FF[8], c2 = FF[3] * FF[7] - FF[4] * FF[6], J = FF[0] * c0 + FF[1] * c1 + FF[2] * c2; if (Math.abs(J) < 0.02) break; const k = 1 / J; Fi = [c0 * k, (FF[2] * FF[7] - FF[1] * FF[8]) * k, (FF[1] * FF[5] - FF[2] * FF[4]) * k, c1 * k, (FF[0] * FF[8] - FF[2] * FF[6]) * k, (FF[2] * FF[3] - FF[0] * FF[5]) * k, c2 * k, (FF[1] * FF[6] - FF[0] * FF[7]) * k, (FF[0] * FF[4] - FF[1] * FF[3]) * k]; u[0] += Fi[0] * ex + Fi[1] * ey + Fi[2] * ez; u[1] += Fi[3] * ex + Fi[4] * ey + Fi[5] * ez; u[2] += Fi[6] * ex + Fi[7] * ey + Fi[8] * ez; if (ex * ex + ey * ey + ez * ez < 1e-7) { ok = true; break; } }
          if (!ok || !Fi || Math.abs(u[2]) > c.hd + 0.01) continue; const d = c.dist(u[0], u[1], gr) - 0.004; if (d >= 0.06) continue; if (-d > pen) pen = -d;
          nw[0] = Fi[0] * gr[0] + Fi[3] * gr[1]; nw[1] = Fi[1] * gr[0] + Fi[4] * gr[1]; nw[2] = Fi[2] * gr[0] + Fi[5] * gr[1];
          if (Math.abs(b.home[1] - c.home[1]) < 0.01) { const s = Math.sign(b.home[0] - c.home[0]) || 1; nw[1] *= 0.12; if (nw[0] * s < 0.25) nw[0] = 0.25 * s; }      // neighbours in a line push each other aside; they never stand on each other's head
          const l = Math.hypot(nw[0], nw[1], nw[2]) || 1; nw[0] /= l; nw[1] /= l; nw[2] /= l; at(c, u[0], u[1], u[2], I2, W2); if (d >= 0) { if (b.on && c.on && nw[1] > 0.6) cling(b, ka, c, I2, W2, nw); continue; } push(b, ka, c, I2, W2, nw, Math.min(1.0, (-d * 0.08) / DT)); if (!b.on) { b.on = true; b.hitT = time; } if (!c.on) { c.on = true; c.hitT = time; } } } }
    for (const b of B) { if (time < b.start) continue; for (let k = 0; k < NN * 3; k++) b.X[k] += b.V[k] * DT; }
    if (o.shock && !step.done && time >= o.shock.t) { step.done = true; for (const b of B) if (b.id !== o.shock.id) { const s = o.shock.v / (1 + 0.5 * Math.abs(b.home[0] - B[o.shock.id].home[0])), r = Math.sign(b.home[0] - B[o.shock.id].home[0]); for (let k = 0; k < NN; k++) { const h = (b.X0[k * 3 + 1] - b.y0) / b.H; b.V[k * 3 + 1] += s * (0.35 + 0.65 * h); b.V[k * 3] += r * s * 0.5 * h * b.slim; } } }
  } };
  return { B, step, NN, NX, NY, at, get time() { return time; }, set time(v) { time = v; }, get pen() { return pen; } };
};

// ================================================================ jelly_drop
// the lattice in a vertex shader: Catmull–Rom across the nodes, so reflections run smoothly over the cells
const LATTICE = `uniform vec3 uN[60]; uniform vec4 uBox; uniform float uHd;
  void latW(float x, float n, out ivec4 id, out vec4 w, out vec4 d){ float c = clamp(floor(x), 0.0, n - 1.0), f = x - c, f2 = f * f, f3 = f2 * f; w = vec4(-0.5 * f3 + f2 - 0.5 * f, 1.5 * f3 - 2.5 * f2 + 1.0, -1.5 * f3 + 2.0 * f2 + 0.5 * f, 0.5 * f3 - 0.5 * f2); d = vec4(-1.5 * f2 + 2.0 * f - 0.5, 4.5 * f2 - 5.0 * f, -4.5 * f2 + 4.0 * f + 0.5, 1.5 * f2 - f);
    if (c < 0.5) { w.y += 2.0 * w.x; w.z -= w.x; w.x = 0.0; d.y += 2.0 * d.x; d.z -= d.x; d.x = 0.0; } if (c > n - 1.5) { w.z += 2.0 * w.w; w.y -= w.w; w.w = 0.0; d.z += 2.0 * d.w; d.y -= d.w; d.w = 0.0; } int k = int(c), m = int(n); id = ivec4(max(k - 1, 0), k, k + 1, min(k + 2, m)); }
  vec3 lattice(vec3 p, out mat3 F){ vec2 h = (uBox.zw - uBox.xy) / vec2(4.0, 5.0); ivec4 ix, iy; vec4 wx, wy, dx, dy; latW((p.x - uBox.x) / h.x, 4.0, ix, wx, dx); latW((p.y - uBox.y) / h.y, 5.0, iy, wy, dy); float wz = (p.z + uHd) / (2.0 * uHd); vec3 r = vec3(0.0); F = mat3(0.0);
    for (int j = 0; j < 4; j++) for (int i = 0; i < 4; i++) { int n = (iy[j] * 5 + ix[i]) * 2; vec3 a = uN[n], b = uN[n + 1], m = mix(a, b, wz); r += wx[i] * wy[j] * m; F[0] += dx[i] * wy[j] * m / h.x; F[1] += wx[i] * dy[j] * m / h.y; F[2] += wx[i] * wy[j] * (b - a) / (2.0 * uHd); } return r; }\n`;
// ray-traced jelly that follows the lattice: the ray is bent and measured in the letter at rest, with the local stretch taken out
function jellyMat(S, char, u, o) {
  const m = S.mat.jelly({ color: o.color, sdf: char.userData.sdf, thickness: o.thick, scatter: 0.3, density: 0.9, ior: 1.36, disp: 0.016, shadow: 0.62 }), h = m.userData.s3, swap = (a, b) => { if (!h.post.includes(a)) console.error("fx8_sim: 引擎的玻璃代码变了，果冻的形变接不上：" + a.slice(0, 60)); h.post = h.post.replace(a, b); };
  swap("mat3 Rm = mat3(modelMatrix); float s2 = dot(Rm[0], Rm[0]); vec3 pl = (vS3W - modelMatrix[3].xyz) * Rm / s2, dl = normalize(V * Rm), nl = normalize(Nw * Rm);", "mat3 Rm = mat3(vF0, vF1, vF2); float s2 = 1.0; vec3 pl = vS3P, dl = normalize(inverse(Rm) * V), nl = normalize(transpose(Rm) * Nw);");
  swap("P = modelMatrix[3].xyz + Rm * p;", "P = vS3W + Rm * (p - vS3P);");
  const own = { uN: u.uN, uBox: u.uBox, uHd: u.uHd, uSun: u.uSun, uSunC: u.uSunC, uGlow: u.uGlow, uCell: { value: o.cell } }; h.uniforms = { ...h.uniforms, ...own }; h.key += "|soft"; h.vpars = LATTICE + "varying vec3 vF0, vF1, vF2;\n"; h.vert = "{ mat3 Fm; transformed = lattice(position, Fm); vF0 = Fm[0]; vF1 = Fm[1]; vF2 = Fm[2]; vNormal = normalize(normalMatrix * (transpose(inverse(Fm)) * normal)); }"; h.pars = (h.pars || "") + "varying vec3 vF0, vF1, vF2; uniform vec3 uSun, uSunC; uniform float uGlow, uCell;\n";
  // light that comes from behind and wanders through the body, and small bubbles that caught some of it
  h.post += `{ mat3 Fm = mat3(vF0, vF1, vF2), Fi = inverse(Fm); vec3 V = normalize(vS3W - cameraPosition), n0 = normalize(transpose(Fm) * inverseTransformDirection(normal, viewMatrix)), dv = refract(normalize(Fi * V), n0, 0.735), dl = normalize(Fi * uSun); vec3 acc = vec3(0.0); float st = uCell * 0.55, deep = 0.0;
    for (int k = 0; k < 6; k++) { vec3 q = vS3P + dv * st * (float(k) + 0.35); if (s3D(q) > 0.0) break; deep += st; float tl = 0.0; for (int j = 0; j < 6; j++) if (s3D(q + dl * uCell * 0.7 * (float(j) + 0.5)) < 0.0) tl += uCell * 0.7; acc += exp(-gAbs * (tl * 0.9 + deep) * 1.15) * exp(-2.2 * tl / (uCell * 6.0)); }
    totalDiffuse += acc / 6.0 * uSunC * (1.0 + uGlow);
    float bub = 0.0; for (int k = 0; k < 7; k++) { vec3 q = vS3P + dv * uCell * (float(k) + 0.5) * 0.9; if (s3D(q) > 0.0) break; vec3 c = floor(q / uCell), r = s3h3(c + 3.0) * 0.5 + 0.5; if (r.x > 0.42) continue; vec3 w = (c + 0.3 + 0.4 * fract(r.yzx * 7.31)) * uCell; float R = uCell * (0.055 + 0.13 * fract(r.z * 13.7)); if (s3D(w) > -R) continue; vec3 e = w - vS3P; float a = dot(e, dv), d = length(e - dv * a); if (a > 0.0 && d < R) { vec3 b = normalize(vS3P + dv * (a - sqrt(max(0.0, R * R - d * d))) - w); bub += 0.05 + 0.5 * smoothstep(R * 0.62, R * 0.98, d) * (0.45 + 0.55 * b.y) + 1.6 * smoothstep(0.86, 0.97, dot(b, normalize(vec3(-0.45, 0.7, 0.55)))); } } totalDiffuse += min(bub, 1.6) * (gScatC * 0.6 + 0.4) * uSunC * 0.55; }`;
  const dep = h.depth, old = dep.onBeforeCompile; dep.onBeforeCompile = (sh) => { old(sh); Object.assign(sh.uniforms, own); sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\n" + LATTICE).replace("#include <begin_vertex>", "#include <begin_vertex>\n { mat3 Fm; transformed = lattice(position, Fm); }"); }; dep.customProgramCacheKey = () => "s3glassdepth|soft"; return m;
}

SIM.jelly = (S, cfg, THREE) => {
  const P = S.portrait, T = S.tokens, dark = S.dark, hit = S.cue("hit", 2.6), rnd = S.random(5), G15 = 15;
  S.rig("auto", { key: { az: dark ? 146 : -42, el: dark ? 46 : 48, i: dark ? 3.4 : 2.5, size: 4 }, addBoxes: [{ az: -46, el: 34, w: 24, h: 46, c: 5600, i: dark ? 3.2 : 3, soft: 0.2 }, { az: 58, el: 22, w: 14, h: 52, c: 4300, i: dark ? 2.2 : 1.6, soft: 0.2 }, ...(dark ? [{ az: 180, el: 10, w: 90, h: 34, c: 4200, i: 0.9, soft: 0.5 }] : [])] });
  S.ground("mirror", dark ? { refl: 0.36, rough: 0.1 } : { refl: 0.3, rough: 0.1 });
  const rows = cfg.rows, str = rows.join("\n"), o1 = { tracking: 0.02, lineHeight: 1.0 }, G0 = S.text(str, { size: 1, ...o1 }), maxW = P ? 2.1 : 3.4, maxH = P ? 2.05 : 1.35, st = cfg.cjk ? (P && rows.length < 2 ? clamp(1.35 / ((maxW / G0.width) * G0.height), 1, 1.28) : 1) : clamp((P ? 1.5 : 1.3) / ((maxW / G0.width) * G0.height), 1, 1.6), k = Math.min(maxW / G0.width, maxH / (G0.height * st)); S.scene.remove(G0);
  const Dp = clamp(0.4 * k * Math.sqrt(st), 0.2, 0.44), G = S.text(str, { size: k, depth: Dp, bevel: Math.min(0.075 * k, Dp * 0.4), segs: 10, stretch: st, ...o1 }), parts = SIM.partsOf(G), hd = Dp / 2;

  // ---- one body per letter; the last line stands on the ground, the line above falls on it
  const last = rows.length - 1, rowH = rows.map((_, r) => Math.max(...G.chars.filter((c) => c.userData.line === r).map((c) => c.userData.h))), box3 = new THREE.Box3(new THREE.Vector3(-G.width / 2, 0, -hd), new THREE.Vector3(G.width / 2, rowH.reduce((a, b) => a + b, 0), hd)), H = box3.max.y;
  framed(S, cfg, box3, { fill: P ? 0.83 : 0.72, fillH: P ? 0.5 : 0.6, y: P ? (rows.length > 1 ? 855 : 810) : 580, el: P ? 9 : 8, az: 0, fov: P ? 32 : 28 }); const cam = S._cam, over = cam.dist * Math.tan((cam.fov / 2) * Math.PI / 180) * (P ? 0.98 : 1.06) + H * 0.5;
  const order = G.chars.map((_, i) => i).sort((a, b) => G.chars[b].userData.line - G.chars[a].userData.line || a - b), n = order.length, t0 = n > 1 ? Math.min(0.07, hit - 0.5) : hit, lands = []; order.forEach((id, j) => { lands[id] = n > 1 ? lerp(t0, hit, Math.pow(j / (n - 1), 0.92)) + (j && j < n - 1 ? 0.07 * (rnd() - 0.5) : 0) : hit; });
  if (rows.length > 1) order.forEach((id, j) => { lands[id] = hit - 0.15 + (0.15 * j) / (n - 1); });      // two lines come down as one, or the lower line would be read before the upper one
  const bodies = G.chars.map((c, i) => { const p = parts[i], F = p.F, b = F.box, sz = p.size, r = c.userData.line, y0 = (b[1] - p.base) * sz, dist = (x, y, g) => { const u = x / sz + p.cx, w = y / sz + p.base, d = F.at(u, w) * sz; if (g) { const e = F.h, gx = F.at(u + e, w) - F.at(u - e, w), gy = F.at(u, w + e) - F.at(u, w - e), l = Math.sqrt(gx * gx + gy * gy) || 1; g[0] = gx / l; g[1] = gy / l; } return d; };
    const ink = [(b[0] - p.cx) * sz, y0, (b[2] - p.cx) * sz, (b[3] - p.base) * sz], w = ink[2] - ink[0], h = ink[3] - ink[1];
    return { box: SIM.latticeBox(ink, rowH[r]), w, h, hd, dist, pts: SIM.outlinePoints(F, sz, p.cx, p.base, hd, 0.06 * clamp(k, 0.7, 1.2)), home: [p.x, r === last ? 0 : rowH.slice(r + 1).reduce((a, q) => a + q, 0)], rest: r === last ? 0 : rowH.slice(r + 1).reduce((a, q) => a + q, 0) * 0.96, from: { y: over - (r === last ? 0 : rowH[last]) * 0.5, tilt: (rnd() < 0.5 ? -1 : 1) * (0.09 + 0.09 * rnd()) * clamp(w / (0.5 * h), 0.3, 1), lean: 0.1 * (rnd() - 0.5), x: 0, v: 2.6 } }; });
  const id9 = order[n - 1], frames = Math.ceil(Math.min(S.d, hit + 3.4) * 60) + 2, NN = 60, rec = SIM.keep(S.b.cid + ":jelly", frames, G.chars.length * NN * 3, (save) => {
    const R = SIM.soft({ bodies, g: G15, v: 8.4, shock: n > 1 ? { t: hit + 0.02, id: id9, v: 1.5 } : null }), all = new Float32Array(R.B.length * NN * 3), dump = () => { R.B.forEach((b, i) => all.set(b.X, i * NN * 3)); return all; }; let t = 1e9;
    R.B.forEach((b, i) => { const D = b.low - b.rest, v = b.from.v; b.start = lands[i] - (-v + Math.sqrt(v * v + 2 * G15 * D)) / G15; t = Math.min(t, b.start); }); const pre = Math.max(0, Math.ceil(-t * 60)); R.time = -pre / 60; for (let q = 0; q < pre; q++) R.step(); save(0, dump()); for (let f = 1; f < frames; f++) { R.step(); save(f, dump()); } return { pen: R.pen, J: Math.min(...R.B.map((b) => b.minJ)), pts: R.B.reduce((a, b) => a + b.pts.length, 0) }; });
  if (cfg.debug) console.log(`jelly ${(rec.raw.byteLength / 1e6).toFixed(1)} MB pen ${rec.extra.pen.toFixed(3)} J ${rec.extra.J.toFixed(2)} pts ${rec.extra.pts} size ${k.toFixed(2)} st ${st.toFixed(2)}`);

  // ---- looks
  const sun = new THREE.Vector3(-0.35, 0.72, -0.62).normalize(), cols = cfg.colors ? cfg.colors.map((c) => S.hue(c)) : [T.accent.clone(), S.hue(T.accent, { shift: 48, l: 0.8, c: 0.16 }), S.hue(T.accent, { shift: -70, l: 0.58, c: 0.22 }), S.hue(T.accent, { shift: 165, l: 0.7, c: 0.14 })], us = [], ghosts = [];
  G.chars.forEach((c, i) => { c.position.set(0, 0, 0); c.frustumCulled = false; const sweets = [];  c.userData.kids = sweets; const b = bodies[i], u = { uN: { value: new Float32Array(NN * 3) }, uBox: { value: new THREE.Vector4(...b.box) }, uHd: { value: hd }, uSun: { value: sun }, uSunC: { value: new THREE.Color(1, 0.95, 0.88).multiplyScalar(dark ? 1.5 : 1.15) }, uGlow: { value: 0 } }; us.push(u); c.material = jellyMat(S, c, u, { color: cols[i % cols.length], thick: Dp * 0.72, cell: 0.1 * clamp(k, 0.6, 1.2) });
    const g = new THREE.Mesh(c.geometry, c.material); g.userData = c.userData; g.matrixAutoUpdate = false; ghosts.push(g); });
  S.caustics({ traverse: (f) => ghosts.forEach(f) }, { color: "#ffffff", power: dark ? 1.2 : 0.8, n: 180 });
  // sugar on some of them: real grains, carried by the surface
  const sweet = cfg.sugar === "none" ? [] : cfg.sugar === "all" ? G.chars.map((_, i) => i) : G.chars.map((_, i) => i).filter((i) => i % 3 === 1);
  for (const i of sweet) { const geo = G.chars[i].geometry, A = geo.attributes.position.array, N = geo.attributes.normal.array, I = geo.index.array, cum = new Float32Array(I.length / 3), va = new THREE.Vector3(), vb = new THREE.Vector3(), vc = new THREE.Vector3(); let sum = 0; for (let q = 0; q < cum.length; q++) { va.fromArray(A, I[q * 3] * 3); vb.fromArray(A, I[q * 3 + 1] * 3).sub(va); vc.fromArray(A, I[q * 3 + 2] * 3).sub(va); sum += vb.cross(vc).length(); cum[q] = sum; }
    const cnt = Math.round(clamp((sum * 0.5 * 1500) / (k * k), 900, 6500)), aP = new Float32Array(cnt * 3), aN = new Float32Array(cnt * 3), gr = new THREE.BoxGeometry(1, 1, 1), e = new THREE.Euler(), q4 = new THREE.Quaternion(), M4 = new THREE.Matrix4(), sc = new THREE.Vector3(), zero = new THREE.Vector3(); const M = S.instances(gr, S.material({ color: cols[i % cols.length].clone().lerp(new THREE.Color(1, 1, 1), 0.82), roughness: 0.2, ior: 1.55, emissive: cols[i % cols.length].clone().lerp(new THREE.Color(1, 1, 1), 0.75), emissiveIntensity: dark ? 0.3 : 0.22 }, { key: "sugar", uniforms: { uN: us[i].uN, uBox: us[i].uBox, uHd: us[i].uHd }, vpars: LATTICE + "attribute vec3 aP, aN;\n", vert: "{ mat3 Fm; vec3 w = lattice(aP, Fm), nn = normalize(transpose(inverse(Fm)) * aN); transformed += inverse(mat3(instanceMatrix)) * (w + nn * 0.004); }" }), cnt);
    for (let q = 0; q < cnt; q++) { const x = rnd() * sum; let lo = 0, hi = cum.length - 1; while (lo < hi) { const m = (lo + hi) >> 1; if (cum[m] < x) lo = m + 1; else hi = m; } let a = rnd(), b = rnd(); if (a + b > 1) { a = 1 - a; b = 1 - b; } for (let r = 0; r < 3; r++) { const p0 = I[lo * 3] * 3 + r, p1 = I[lo * 3 + 1] * 3 + r, p2 = I[lo * 3 + 2] * 3 + r; aP[q * 3 + r] = A[p0] + a * (A[p1] - A[p0]) + b * (A[p2] - A[p0]); aN[q * 3 + r] = N[p0] + a * (N[p1] - N[p0]) + b * (N[p2] - N[p0]); } const z = (0.0075 + 0.011 * rnd() * rnd()) * clamp(k, 0.6, 1.2); M4.compose(zero, q4.setFromEuler(e.set(rnd() * 6.3, rnd() * 6.3, rnd() * 6.3)), sc.set(z, z * (0.7 + 0.6 * rnd()), z)); M.setMatrixAt(q, M4); } gr.setAttribute("aP", new THREE.InstancedBufferAttribute(aP, 3)); gr.setAttribute("aN", new THREE.InstancedBufferAttribute(aN, 3)); M.instanceMatrix.needsUpdate = true; G.chars[i].userData.kids.push(M); }

  // ---- loose gumdrops in front: near, out of focus, and they hop a little with every landing
  const GD = P ? 12 : 6, drops = []; for (let i = 0; i < GD; i++) { const z = hd + (P ? lerp(0.5, cam.dist * 0.58, Math.pow((i * 0.618 + 0.2) % 1, 1.25)) : lerp(0.35, 1.5, ((i * 0.618 + 0.2) % 1))), half = (cam.dist - z) * Math.tan((cam.fov / 2) * Math.PI / 180) * S.W / S.H, r = (0.05 + 0.05 * rnd()) * (P ? 1.1 : 1); const m = S.mesh(new THREE.SphereGeometry(r, 48, 32), S.mat.jelly({ color: cols[(i * 3 + 1) % cols.length], sdf: "sphere", r, thickness: r * 1.5, density: 0.85, scatter: 0.4, shadow: 0.6 }), { pos: [lerp(-half, half, (i + 0.25 + 0.5 * rnd()) / GD) * 0.94, r, z] }); m.userData.r = r; drops.push(m); }

  // ---- something bright behind: jelly lives from the light that comes through
  let halo = null; if (dark && !S.transparent) { const N = 96, a = new Float32Array(N * N * 4), c1 = S.hue(T.accent, { l: 0.62, c: 0.13 }), c2 = S.hue(T.accent, { shift: -70, l: 0.4, c: 0.12 }); for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const x = (i / (N - 1)) * 2 - 1, y = (j / (N - 1)) * 2 - 1, r = Math.min(1, Math.hypot(x, y)), f = Math.pow(1 - r, 1.7) * smooth(0.0, 1.1, H * 0.62 + y * 3), g = Math.pow(1 - r, 3); const o = (j * N + i) * 4; a[o] = lerp(c2.r, c1.r, g); a[o + 1] = lerp(c2.g, c1.g, g); a[o + 2] = lerp(c2.b, c1.b, g); a[o + 3] = f; }
    halo = S.mesh(new THREE.PlaneGeometry(7, 6), S.mat.screen(S.dataTexture(a, N, N), { transparent: true, opacity: 0.6, gain: 0.8 }), { pos: [0, H * 0.62, -2.4], shadow: false }); halo.renderOrder = -5; halo.material.depthWrite = false; }

  for (const l of lands) S.boost(l - 0.3, l + 0.03, 2);      // the letters are bent in the shader, so the engine cannot see them fall; 32 pictures make steps under 2 px (S.fast would take 48)
  S.lens.blur = P ? 14 : 12; S._shadowBox = new THREE.Box3(new THREE.Vector3(-G.width / 2 - 0.3, 0, -hd - 0.3), new THREE.Vector3(G.width / 2 + 0.3, H * 1.15, hd + 0.3)); const up = H * 0.1;
  S.cam.orbit(0, { from: -19, to: 8, ease: "sineInOut" }).dolly(1, { from: P ? 0.95 : 0.84, to: 1, t0: 0, t1: hit, ease: "sineInOut" }).dolly(0.94, { t0: hit, t1: S.d, ease: "sineOut" }).pan([0, up, 0], { t0: 0, t1: hit, ease: "sineInOut" }); cam.target.y -= up;
  const mA = new THREE.Matrix4(), shift0 = S.shift[1]; let lt = -1;
  return { update(q, t) {
    if (t !== lt) { lt = t; const A = rec.at(Math.min(t, (frames - 2) / 60)); us.forEach((u, i) => { const v = u.uN.value, b = bodies[i], o = i * NN * 3; for (let a = 0; a < NN * 3; a++) v[a] = A[o + a];
      // the matrix nearest to the lattice, for the light on the ground
      const mx = (b.box[0] + b.box[2]) / 2, my = (b.box[1] + b.box[3]) / 2, c = [0, 0, 0], X = [0, 0, 0], Y = [0, 0, 0], Z = [0, 0, 0]; let sx = 0, sy = 0, sz = 0; for (let j = 0; j <= 5; j++) for (let g = 0; g <= 4; g++) for (let z = 0; z < 2; z++) { const a = ((j * 5 + g) * 2 + z) * 3, dx = b.box[0] + ((b.box[2] - b.box[0]) * g) / 4 - mx, dy = b.box[1] + ((b.box[3] - b.box[1]) * j) / 5 - my, dz = z ? hd : -hd; sx += dx * dx; sy += dy * dy; sz += dz * dz; for (let r = 0; r < 3; r++) { c[r] += v[a + r] / NN; X[r] += v[a + r] * dx; Y[r] += v[a + r] * dy; Z[r] += v[a + r] * dz; } }
      for (let r = 0; r < 3; r++) { X[r] /= sx; Y[r] /= sy; Z[r] /= sz; } ghosts[i].matrixWorld.copy(mA.set(X[0], Y[0], Z[0], c[0] - X[0] * mx - Y[0] * my, X[1], Y[1], Z[1], c[1] - X[1] * mx - Y[1] * my, X[2], Y[2], Z[2], c[2] - X[2] * mx - Y[2] * my, 0, 0, 0, 1));
      const e = t - lands[i], w = t - hit, on = e > -0.62; G.chars[i].visible = on; ghosts[i].visible = on; for (const m of G.chars[i].userData.kids) m.visible = on; u.uGlow.value = (e > 0 ? 0.7 * Math.exp(-5 * e) : 0) + 0.55 * smooth(-0.05, 0.25, w) + (w > 0 ? 0.6 * Math.exp(-3 * w) : 0); }); }
    if (halo) halo.material.uniforms.uO.value = 0.42 + 0.25 * smooth(hit - 0.05, hit + 0.35, t); let sh = 0; for (const l of lands) { const e = t - l; if (e > 0 && e < 0.5) sh += Math.exp(-11 * e) * Math.sin(48 * e) * (l === lands[id9] ? 1 : 0.45); } S.shift[1] = shift0 + sh * 0.006; drops.forEach((m, i) => { const r = m.userData.r; let y = 0;      // two hops, no squash: the ray inside a ball needs an even scale
      const hop = (e, T, a) => (e > 0 && e < T ? a * G15 * e * (T - e) : e >= T && e < T * 1.6 ? a * G15 * (e - T) * (T * 1.6 - e) : 0);
      for (const l of lands) y = Math.max(y, hop(t - l - 0.03 - 0.02 * i, 0.2 + 0.03 * (i % 3), l === lands[id9] ? 0.41 : 0.275));
      if (rows.length > 1) { const e = t - lerp(-0.3, Math.max(0.35, hit - 0.45), ((i * 5) % GD) / (GD - 1)); y = Math.max(y, e < 0 ? -2.2 * e + 0.5 * G15 * e * e : hop(e, 0.34, 0.5)); }      // while the word is on its way, the gumdrops rain in
      m.position.y = r * 0.97 + y; });
    S.light.gain = 0.92 + 0.14 * smooth(hit - 0.1, hit + 0.3, t); S.light.rotate = lerp(-8, 9, S.ease.sineInOut(q)); S.focus([0, H * 0.45, hd]);
  } };
};
})();
