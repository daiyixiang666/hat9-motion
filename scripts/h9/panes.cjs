// What of an effect lies outside the page it is laid out on beside a presenter (panes.py builds the films and reads this).
//   node panes.cjs <out.json> <part>[,<part>] <build folder> …
//   part: the px of the page's 1080 that count as on it, 0-1080 for all; one result per part
//   needs puppeteer-core (H9_PUPPETEER) and Chrome (H9_CHROME), as safearea.cjs
// Writes [{name, errors, beats: [{fx, i, t, part, words, lost, cut, parts, gone, drawn}]}]:
//   words / lost   letters shown, and those of words more than a fifth outside the page;  cut = the first of them
//   parts / gone   pictures and shapes without words, and those more than 40 % outside;   drawn = canvases (not measurable)
const path = require("path");
const { pathToFileURL } = require("url");
const fs = require("fs");
const puppeteer = require(process.env.H9_PUPPETEER || "puppeteer-core");
const [out, wanted, ...folders] = process.argv.slice(2);
const PARTS = wanted.split(",");

const measure = (t, i, part) => {
  window.__timelines.main.seek(t, false);
  document.querySelectorAll("#root [data-start]").forEach((el) => {
    const s = +el.dataset.start, d = +el.dataset.duration;
    const on = t >= s - 1e-3 && t < s + d;
    el.style.visibility = on ? "" : "hidden";
    el.toggleAttribute("data-hf-clip-hidden", !on);
  });
  const pane = document.querySelector(`.pz-reg[data-beat="${i}"]`);
  if (!pane) return null;
  const sheet = pane.querySelector(".pz-page").getBoundingClientRect();
  const [first, last] = part.split("-").map(Number);
  const scale = sheet.height / 1080;
  const box = { left: sheet.left, right: sheet.right, top: sheet.top + first * scale, bottom: sheet.top + last * scale };
  const width = box.right - box.left, height = box.bottom - box.top;
  // how visible an element is: the product of every opacity above it, 0 when something hides it
  const opacity = (el) => {
    let op = 1;
    for (let e = el; e && e !== document.body; e = e.parentElement) {
      const cs = getComputedStyle(e);
      if (cs.display === "none" || cs.visibility === "hidden") return 0;
      op *= parseFloat(cs.opacity);
    }
    return op;
  };
  const alpha = (c) => {
    c = c || "";
    if (c === "transparent") return 0;
    const sl = /\/\s*([\d.]+%?)\s*\)/.exec(c);
    if (sl) return sl[1].endsWith("%") ? parseFloat(sl[1]) / 100 : parseFloat(sl[1]);
    const m = /rgba\(([^)]+)\)/.exec(c);
    if (!m) return 1;
    const p = m[1].split(/[ ,]+/).filter(Boolean);
    return p.length > 3 ? parseFloat(p[3]) : 1;
  };
  // the share of a rectangle that lies on the page (a line has no width or no height)
  const seen = (x0, y0, x1, y1) => {
    const ix = Math.max(0, Math.min(x1, box.right) - Math.max(x0, box.left));
    const iy = Math.max(0, Math.min(y1, box.bottom) - Math.max(y0, box.top));
    const fx = x1 > x0 ? ix / (x1 - x0) : +(x0 >= box.left && x0 <= box.right);
    const fy = y1 > y0 ? iy / (y1 - y0) : +(y0 >= box.top && y0 <= box.bottom);
    return fx * fy;
  };
  let words = 0, lost = 0, parts = 0, gone = 0, n;
  const cut = [];
  const walker = document.createTreeWalker(pane, NodeFilter.SHOW_TEXT);
  while ((n = walker.nextNode())) {
    const txt = n.textContent.trim();
    const el = n.parentElement;
    if (!txt || !el || el.closest("script, style, .ctx, [aria-hidden=true]") || opacity(el) < 0.35) continue;
    const cs0 = getComputedStyle(el);
    const fill = cs0.webkitTextFillColor && cs0.webkitTextFillColor !== cs0.color ? cs0.webkitTextFillColor : cs0.color;
    if (alpha(fill) < 0.3) continue;
    // masks of the effect's own (a reel, a slot) hide words on purpose. An edge of a mask near the edge of the page or
    // outside it belongs to a layer that holds the whole graphic: words cut off there are lost
    let cx0 = -9999, cy0 = -9999, cx1 = 9999, cy1 = 9999;
    for (let a = el; a && a !== pane; a = a.parentElement) {
      const cs = getComputedStyle(a);
      if (cs.overflowX === "visible" && cs.overflowY === "visible" && (!cs.clipPath || cs.clipPath === "none")) continue;
      const b = a.getBoundingClientRect();
      if (b.left > box.left + width * 0.1) cx0 = Math.max(cx0, b.left);
      if (b.right < box.right - width * 0.1) cx1 = Math.min(cx1, b.right);
      if (b.top > box.top + height * 0.1) cy0 = Math.max(cy0, b.top);
      if (b.bottom < box.bottom - height * 0.1) cy1 = Math.min(cy1, b.bottom);
    }
    const range = document.createRange();
    range.selectNodeContents(n);
    for (const r of range.getClientRects()) {
      const x0 = Math.max(cx0, r.left), y0 = Math.max(cy0, r.top), x1 = Math.min(cx1, r.right), y1 = Math.min(cy1, r.bottom);
      if (x1 - x0 < 3 || y1 - y0 < 6) continue;
      words += txt.length;
      if (seen(x0, y0, x1, y1) >= 0.8) continue;
      lost += txt.length;
      if (cut.length < 4) cut.push(txt.slice(0, 16));
    }
  }
  for (const el of pane.querySelectorAll("img, video, path, rect, circle, ellipse, line, polyline, polygon, i, b, div, span")) {
    if (el.children.length || el.textContent.trim() || el.closest("defs, clipPath, mask, symbol, .ctx, [aria-hidden=true]")) continue;
    const cs = getComputedStyle(el);
    const painted = el.ownerSVGElement ? cs.fill !== "none" || cs.stroke !== "none"
      : /^(IMG|VIDEO)$/.test(el.tagName) || alpha(cs.backgroundColor) > 0.1 || cs.backgroundImage !== "none" || (parseFloat(cs.borderTopWidth) > 0 && alpha(cs.borderTopColor) > 0.1);
    const r = el.getBoundingClientRect();
    if (!painted || (r.width < 5 && r.height < 5) || r.width * r.height > 0.5 * width * height || opacity(el) < 0.3) continue;
    parts += 1;
    if (seen(r.left, r.top, r.right, r.bottom) < 0.6) gone += 1;
  }
  return { words, lost, cut, parts, gone, drawn: pane.querySelectorAll("canvas").length };
};

(async () => {
  const browser = await puppeteer.launch({ executablePath: process.env.H9_CHROME, headless: true, args: ["--allow-file-access-from-files", "--no-sandbox"] });
  const results = [];
  const queue = folders.slice();
  const worker = async () => {
    while (queue.length) {
      const folder = queue.shift();
      const page = await browser.newPage();
      const row = { name: path.basename(folder), beats: [], errors: [] };
      page.on("pageerror", (e) => row.errors.push(String(e.message || e).slice(0, 160)));
      try {
        const line = JSON.parse(fs.readFileSync(path.join(folder, "timeline.json"), "utf8"));
        await page.setViewport({ width: 1080, height: 1920 });
        await page.goto(pathToFileURL(path.resolve(folder, "index.html")).href, { waitUntil: "load", timeout: 120000 });
        await page.waitForFunction(() => !!(window.__timelines && window.__timelines.main), { timeout: 90000, polling: 100 });
        await page.evaluate(() => (document.fonts ? document.fonts.ready : null));
        for (const b of line.beats) {
          if (!b.fx) continue;
          for (const part of PARTS) {
            let worst = null;
            for (const f of [0.6, 0.85]) {
              const r = await page.evaluate(measure, b.t + b.d * f, b.i, part);
              if (r && (!worst || r.lost > worst.lost || (r.lost === worst.lost && r.gone > worst.gone))) worst = r;
            }
            if (worst) row.beats.push({ fx: b.fx, i: b.i, t: b.t, part, ...worst });
          }
        }
      } catch (e) {
        row.errors.push(String((e && e.message) || e).slice(0, 200));
      }
      results.push(row);
      await page.close();
    }
  };
  await Promise.all([worker(), worker(), worker()]);
  fs.writeFileSync(out, JSON.stringify(results));
  await browser.close();
})().catch((e) => { console.error(String((e && e.stack) || e)); process.exit(2); });
