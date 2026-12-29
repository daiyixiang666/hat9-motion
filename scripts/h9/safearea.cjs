// Safe-area probe for 9:16: which visible text sits under the platform's chrome at given times.
//   node safearea.cjs <index.html> <t1,t2,...> <W> <H> [exempt selectors joined by ||] [zones json] [cover json]
// Prints JSON [{t, zone, text, sel, rect}]. Needs puppeteer-core (H9_PUPPETEER = its path) and Chrome (H9_CHROME);
// scripts/stress.py finds both inside the HyperFrames install, so nothing extra is downloaded.
// Zones (Douyin-style): top 200 px (tabs), bottom 400 px (title / music / comment bar), right 120 px of the lower half (buttons).
// Opt out: data-safe="ignore" on an element, or a style's STYLE["safe_exempt"] selectors.
// cover json, optional: {sel, skip, share, minPx, minOp, lines}: also report words that stand behind the elements `sel` (the
// caption pill), measured where they really are at that time. Only words outside `skip`, at least minPx tall on screen,
// more opaque than minOp, not blurred, with more than `share` of their own line height covered. Reported as zone "caption" with px / of.
// `lines` (0 = as it is): a caption with more lines counts as if it had only so many, measured from its lower edge.
const path = require("path");
const { pathToFileURL } = require("url");
const puppeteer = require(process.env.H9_PUPPETEER || "puppeteer-core");

(async () => {
  const [file, times, W, H, exempt, zonesJson, coverJson] = process.argv.slice(2);   // zonesJson: optional [{n,x0,y0,x1,y1,tx,ty}] replacing the default zones (platform watermarks)
  const browser = await puppeteer.launch({ executablePath: process.env.H9_CHROME, headless: true, args: ["--allow-file-access-from-files", "--no-sandbox"] });
  const page = await browser.newPage();
  await page.setViewport({ width: +W, height: +H });
  await page.goto(pathToFileURL(path.resolve(file)).href, { waitUntil: "load", timeout: 90000 });
  await page.waitForFunction(() => !!(window.__timelines && window.__timelines.main), { timeout: 90000, polling: 100 });
  await page.evaluate(() => (document.fonts ? document.fonts.ready : null));
  const out = [];
  for (const t of times.split(",").map(Number)) {
    const r = await page.evaluate((t, W, H, exempt, zonesJson, coverJson) => {
      window.__timelines.main.seek(t, false);
      // the HyperFrames runtime shows/hides timed clips; a raw page has to do it itself
      document.querySelectorAll("#root [data-start]").forEach((el) => {
        const s = +el.dataset.start, d = +el.dataset.duration;
        const on = t >= s - 1e-3 && t < s + d;
        el.style.visibility = on ? "" : "hidden";
        el.toggleAttribute("data-hf-clip-hidden", !on);        // the runtime's marker: hides children that set visibility themselves
      });
      const zones = zonesJson ? JSON.parse(zonesJson) : [
        { n: "top", x0: 0, y0: 0, x1: W, y1: 200, tx: 4, ty: 20 },          // tolerances: a line box grazing the edge is not covered ink
        { n: "bottom", x0: 0, y0: H - 400, x1: W, y1: H, tx: 4, ty: 16 },
        { n: "right", x0: W - 120, y0: H / 2, x1: W, y1: H, tx: 30, ty: 4 },
      ];
      const ex = exempt ? exempt.split("||") : [];
      const res = [];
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
      // the boxes that cover words at this moment (the caption pill of the page that is on)
      const cover = coverJson ? JSON.parse(coverJson) : null;
      const plates = [];
      // the height of the lines a caption has beyond `most`
      const extraLines = (el, most) => {
        if (!most) return 0;
        const range = document.createRange();
        range.selectNodeContents(el);
        const middles = [...range.getClientRects()].filter((r) => r.width > 1).map((r) => (r.top + r.bottom) / 2).sort((a, b) => a - b);
        const rows = [];
        for (const y of middles) if (!rows.length || y - rows[rows.length - 1] > 10) rows.push(y);
        if (rows.length <= most) return 0;
        return rows[rows.length - most] - rows[0];
      };
      if (cover) {
        for (const el of document.querySelectorAll(cover.sel)) {
          const b = el.getBoundingClientRect();
          if (b.width <= 2 || b.height <= 2 || opacity(el) <= cover.minOp) continue;
          plates.push({ left: b.left, right: b.right, top: b.top + extraLines(el, cover.lines), bottom: b.bottom });
        }
      }
      // the size of a word on screen: its font size times the scale of everything around it
      const pixels = (el) => {
        let scale = 1;
        if (el.ownerSVGElement) {
          const m = el.getScreenCTM && el.getScreenCTM();
          if (m) scale = Math.hypot(m.c, m.d);
        } else if (el.offsetHeight) {
          scale = el.getBoundingClientRect().height / el.offsetHeight;
        }
        return parseFloat(getComputedStyle(el).fontSize) * scale;
      };
      // out of focus on purpose: words behind a blur of a tenth of their size or more are not there to be read
      const blurred = (el) => {
        let blur = 0;
        for (let e = el; e && e !== document.body; e = e.parentElement) {
          const m = /blur\(([\d.]+)px\)/.exec(getComputedStyle(e).filter);
          if (m) blur += parseFloat(m[1]);
        }
        return blur > 0.1 * pixels(el);
      };
      // the whole line of words a glyph belongs to (effects split their words into single glyphs)
      const block = (el) => {
        let b = el;
        while (b.parentElement && getComputedStyle(b).display.startsWith("inline") && b.parentElement.textContent.trim().length <= 60) b = b.parentElement;
        return b;
      };
      const walker = document.createTreeWalker(document.getElementById("root"), NodeFilter.SHOW_TEXT);
      let n;
      while ((n = walker.nextNode())) {
        const txt = n.textContent.trim();
        const el = n.parentElement;
        if (!txt || !el || el.closest('[data-safe="ignore"], script, style')) continue;
        if (ex.some((s) => { try { return el.closest(s); } catch (e) { return false; } })) continue;
        const op = opacity(el);
        if (op < 0.15) continue;
        // ghost / outline type (fill nearly transparent) is decoration by design, not something to read
        const cs0 = getComputedStyle(el);
        const alpha = (c) => {      // rgb()/rgba() and color(srgb r g b / a) (what color-mix() computes to)
          c = c || ""; if (c === "transparent") return 0;
          const sl = /\/\s*([\d.]+%?)\s*\)/.exec(c); if (sl) return sl[1].endsWith("%") ? parseFloat(sl[1]) / 100 : parseFloat(sl[1]);
          const m = /rgba\(([^)]+)\)/.exec(c); if (m) { const p = m[1].split(/[ ,]+/).filter(Boolean); return p.length > 3 ? parseFloat(p[3]) : 1; }
          return 1; };
        const fillA = cs0.webkitTextFillColor && cs0.webkitTextFillColor !== cs0.color ? alpha(cs0.webkitTextFillColor) : alpha(cs0.color);
        if (fillA < 0.3) continue;
        // what is actually visible: clip by every ancestor that clips (slot reels, masks, scrollers)
        let cx0 = 0, cy0 = 0, cx1 = W, cy1 = H;
        for (let a = el; a && a !== document.body; a = a.parentElement) {
          const cs = getComputedStyle(a);
          if (cs.overflowX !== "visible" || cs.overflowY !== "visible" || (cs.clipPath && cs.clipPath !== "none")) {
            const b = a.getBoundingClientRect();
            if (cs.overflowX !== "visible") { cx0 = Math.max(cx0, b.left); cx1 = Math.min(cx1, b.right); }
            if (cs.overflowY !== "visible") { cy0 = Math.max(cy0, b.top); cy1 = Math.min(cy1, b.bottom); }
          }
        }
        const rg = document.createRange();
        rg.selectNodeContents(n);
        for (const r of rg.getClientRects()) {
          const x0 = Math.max(cx0, r.left), y0 = Math.max(cy0, r.top), x1 = Math.min(cx1, r.right), y1 = Math.min(cy1, r.bottom);
          if (x1 - x0 < 2 || y1 - y0 < 2) continue;
          if (plates.length && op > cover.minOp && !el.closest(cover.skip) && !el.closest('[aria-hidden="true"]') && pixels(el) >= cover.minPx && !blurred(el)) {
            for (const z of plates) {
              const ix = Math.min(x1, z.right) - Math.max(x0, z.left), iy = Math.min(y1, z.bottom) - Math.max(y0, z.top);
              if (ix > 6 && iy > cover.share * (y1 - y0)) {
                const b = block(el), clip = el.closest("[data-start]");
                const cls = typeof b.className === "string" && b.className ? "." + b.className.trim().split(/\s+/).join(".") : "";
                res.push({ t, zone: "caption", text: b.textContent.trim().replace(/\s+/g, " ").slice(0, 24), sel: (clip ? "#" + clip.id + " " : "") + b.tagName.toLowerCase() + cls,
                           rect: [x0, y0, x1, y1].map(Math.round), px: Math.round(iy), of: Math.round(y1 - y0), box: [z.left, z.top, z.right, z.bottom].map(Math.round), font: Math.round(pixels(el)), op: +op.toFixed(2) });
              }
            }
          }
          for (const z of zones) {
            const ix = Math.min(x1, z.x1) - Math.max(x0, z.x0), iy = Math.min(y1, z.y1) - Math.max(y0, z.y0);
            if (ix > z.tx && iy > z.ty) {
              const cls = typeof el.className === "string" && el.className ? "." + el.className.trim().split(/\s+/).join(".") : "";
              const clip = el.closest("[data-start]");
              res.push({ t, zone: z.n, text: txt.slice(0, 24), sel: (clip ? "#" + clip.id + " " : "") + el.tagName.toLowerCase() + cls,
                         rect: [x0, y0, x1, y1].map(Math.round) });
            }
          }
        }
      }
      return res;
    }, t, +W, +H, exempt || "", zonesJson || "", coverJson || "");
    out.push(...r);
  }
  console.log(JSON.stringify(out));
  await browser.close();
})().catch((e) => { console.error(String(e && e.stack || e)); process.exit(2); });
