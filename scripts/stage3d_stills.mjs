// The browser half of scripts/stage3d_stills.py: serves the page folder on 127.0.0.1, draws each planned moment, saves PNGs.
import fs from "node:fs";
import http from "node:http";
import path from "node:path";
import { browserPath, puppeteer } from "./browser.mjs";

const dir = process.argv[2];
const plan = JSON.parse(fs.readFileSync(path.join(dir, "plan.json"), "utf8"));

const TYPES = { ".html": "text/html", ".js": "text/javascript", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp" };
const server = http.createServer((q, r) => {
  if (q.url === "/favicon.ico") { r.writeHead(204); r.end(); return; }
  const f = path.join(dir, decodeURIComponent(new URL(q.url, "http://x").pathname));
  if (!f.startsWith(dir) || !fs.existsSync(f)) { r.writeHead(404); r.end(); return; }
  r.writeHead(200, { "content-type": TYPES[path.extname(f).toLowerCase()] || "application/octet-stream" }); fs.createReadStream(f).pipe(r);
}).listen(0, "127.0.0.1");
await new Promise((r) => server.once("listening", r));

const gpu = process.platform === "darwin" ? ["--use-gl=angle", "--use-angle=metal", "--enable-gpu-rasterization"] : ["--use-gl=angle"];
const soft = process.env.STAGE3D_SOFT ? ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] : gpu;
const browser = await (await puppeteer()).launch({ executablePath: browserPath({ render: true }), headless: true, args: ["--no-sandbox", "--hide-scrollbars", ...soft], protocolTimeout: 280000 });
let bad = 0;
try {
  const page = await browser.newPage();
  await page.setViewport({ width: plan.W, height: plan.H, deviceScaleFactor: 1 });
  const said = new Map();      // the same message is printed once
  page.on("console", (m) => {
    const t = m.text();
    if (/GPU stall/i.test(t)) return;
    if (m.type() === "error") bad = 1;
    const k = t.slice(0, 160), n = (said.get(k) || 0) + 1;
    said.set(k, n);
    if (n === 1 && said.size < 16) console.log(`[${m.type()}] ${t.slice(0, 1500)}`);
  });
  page.on("pageerror", (e) => { bad = 1; console.log("[pageerror]", String(e).slice(0, 1800)); });
  await page.goto(`http://127.0.0.1:${server.address().port}/index.html`, { waitUntil: "load", timeout: 60000 });
  await page.evaluate(() => window.__hf.buildReady.stage3d);
  console.log("GPU:", await page.evaluate(() => window.__H9S3.gpu));
  for (const s of plan.shots) {
    const got = await page.evaluate(async (s, times) => {
      document.querySelectorAll(".clip").forEach((e) => { e.style.display = e.id === s.cid ? "block" : "none"; }); const el = document.getElementById(s.cid); el.style.width = s.w + "px"; el.style.height = s.h + "px"; window.__T = s.t; const B = window.__H9S3, px = new Uint8Array(4), gl = B.gl();
      const go = async () => { const t0 = performance.now(); await B.draw(s.t, true); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); return performance.now() - t0; }; const out = [await go()]; if (times) for (let k = 0; k < 3; k++) out.push(await go()); const b = B.beats.find((q) => q.cid === s.cid) || {};
      // the canvas is drawn (one pixel was read back), but the page shows it only with its next frame: without this a busy machine saves the previous picture
      for (let k = 0; k < 2; k++) await new Promise((ok) => requestAnimationFrame(ok)); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
      return { out, n: b.n, way: b.way };
    }, s, plan.times);
    const ms = got.out;
    await page.screenshot({ path: s.file, clip: { x: 0, y: 0, width: s.w, height: s.h }, omitBackground: s.alpha });
    const rest = ms.slice(1).sort((a, b) => a - b);
    console.log(`${path.basename(s.file)}  first ${ms[0].toFixed(0)} ms${rest.length ? `  again ${rest[1].toFixed(0)} ms` : ""}${got.n > 1 ? `  samples ${got.n}${got.way > 4 ? ` (fastest ${Math.round(got.way)} px)` : ""}` : ""}`);
  }
  console.log("memory:", await page.evaluate(() => JSON.stringify(window.__H9S3.renderer().info.memory)));
} finally {
  await browser.close();
  server.close();
}
process.exit(bad);
