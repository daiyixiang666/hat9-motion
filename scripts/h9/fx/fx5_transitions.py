"""fx5 · eight content transitions — each one joins the two beats through what is ON them, not a generic cover:

through_glyph   the camera pushes into the counter (the enclosed hole) of a letter / digit / 口-like glyph of the
                outgoing headline until the hole fills the frame and is the incoming scene
chart_morph     the outgoing beat's main shape (a ring, a group of bars, a card, a number block) morphs point by point
                into the incoming beat's main shape (ring → bars, bar → card), keeping its colour for a moment
grid_flip       the frame splits into tiles (7×4 in 16:9, 4×7 in 9:16) that flip in 3D in a wave from the point of
                interest, the incoming scene on their backs, lit from the top left as they turn
object_wipe     an element already on screen (a card, a picture, the headline) grows across the frame and its body is
                the matte that reveals the next beat
slice_shuffle   strips of the frame (horizontal in 16:9, vertical in 9:16) slide at different speeds and directions,
                motion-blurred by their own speed, and re-assemble as the incoming scene
page_peel       the outgoing frame peels off a corner like a sticker — curled back side, cast shadows — revealing the
                next scene beneath; it peels from the corner farthest from the headline
liquid_mask     a viscous front with metaball droplets sweeps the incoming scene in, a thin highlight on its edge; the
                direction follows the outgoing beat's last motion (or "tr_dir")
focus_pull      the outgoing scene racks out of focus into bokeh discs in its own colours; the discs drift and
                re-condense into the incoming scene coming into focus

Written on the next beat like every transition: "tr": "grid_flip", optional "tr_dur" (seconds). Unlike the overlay
transitions, these show BOTH scenes at once for the transition window: the outgoing scene's clips are extended past the
cut and the incoming scene's clips start before it (both by at most 45 % of the beat, and never across a word cue:
the incoming beat's first "@词" moment is always clear of the transition, the outgoing beat's last one gets 0.4 s).
Everything is drawn by one page-load script per transition as a pure function of timeline time (it runs after the
timeline has rendered each frame, so copies of a scene always show that frame).

This module exports no effects (FX = {}); scripts/h9/fx.py's transition() dispatches the eight ids to TRS below.
"""
import importlib.util
import json
import math
import pathlib
import re
import sys

from h9 import fx as TRM

if "h9fx_fx2_transitions" not in sys.modules:
    _s = importlib.util.spec_from_file_location("h9fx_fx2_transitions", pathlib.Path(__file__).with_name("fx2_transitions.py"))
    sys.modules["h9fx_fx2_transitions"] = importlib.util.module_from_spec(_s)
    _s.loader.exec_module(sys.modules["h9fx_fx2_transitions"])
T2 = sys.modules["h9fx_fx2_transitions"]

Z = TRM.Z_TR
DIRS = ("left", "right", "up", "down")

CSS = r"""
.tr5 { pointer-events:none; overflow:hidden; }
.tr5 .t5-abs { position:absolute; left:0; top:0; }
.tr5 .t5-snap { position:absolute; left:0; top:0; }
.tr5 .t5-tile { position:absolute; overflow:hidden; }
.tr5 .t5-card { position:absolute; transform-style:preserve-3d; }
.tr5 .t5-face { position:absolute; inset:0; overflow:hidden; backface-visibility:hidden; -webkit-backface-visibility:hidden; }
.tr5 .t5-face > i { position:absolute; inset:0; display:block; }
.tr5 canvas.t5-cv { position:absolute; left:0; top:0; width:100%; height:100%; }
.tr5 svg.t5-svg { position:absolute; left:0; top:0; overflow:visible; }
"""

# ------------------------------------------------------------------------------------------------ shared page runtime
LIB = r"""
if (!window.H9T5) window.H9T5 = (function () {
  const L = { list: [], tls: [], gcache: {} };
  const SVGNS = "http://www.w3.org/2000/svg";
  const SVGA = ["d", "x", "y", "width", "height", "cx", "cy", "r", "rx", "ry", "x1", "y1", "x2", "y2", "points", "transform",
                "stroke-dashoffset", "stroke-dasharray", "opacity", "fill", "stroke", "offset", "stdDeviation", "viewBox"];
  L.add = function (tl, it) {
    // every transition draws AFTER the whole timeline has rendered a frame (the timeline's own onUpdate, chained to any
    // callback already there), so what it measures and copies is that very frame, whatever order the tweens render in
    L.list.push(it);
    if (L.tls.indexOf(tl) < 0) {
      L.tls.push(tl);
      const before = tl.eventCallback("onUpdate");
      tl.eventCallback("onUpdate", function () {
        if (before) before.apply(this, arguments);
        L.tick(tl.time());
      });
    }
  };
  L.tick = function (time) {
    for (const it of L.list) {
      const on = time >= it.t0 - 1e-6 && time < it.t1 - 1e-6;
      if (on) {
        it.on = true;
        try { it.draw(time); } catch (e) { console.error("tr5 " + it.kind + ": " + (e && e.stack || e)); }
      } else if (it.on !== false) {
        it.on = false;
        try { it.reset(time); } catch (e) { console.error("tr5 reset " + it.kind + ": " + e); }
      }
    }
  };
  // ---- pre-roll: the incoming beat is drawn ARRIVED for the whole transition window
  L.preroll = function (tl, P) {
    // Every tween of the incoming beat that starts before its first word cue (minus 2 frames) is held at its state at
    // t_poster = min(that cue - 2 frames, the end of those entrances) from the window start until real time reaches
    // t_poster; from then on the timeline plays it naturally and the state is the same, so nothing jumps. Tweens at or
    // after the first cue (word-anchored entrances) are left alone: they stay hidden until their word. Ambient loops
    // (repeating, or longer than 2.5 s) are left alone too. A tween belongs to the beat when it animates an element
    // inside the incoming layers; a tween of a plain object (a count-up) when it starts inside the beat.
    const it = { kind: "preroll", t0: P.t0, t1: P.tpre };
    let list = null, tPoster = P.tpre;
    function targetsOf(ch) {
      if (ch.targets) return ch.targets();
      const out = [];
      if (ch.getChildren) for (const c of ch.getChildren(true, true, false)) for (const x of (c.targets ? c.targets() : [])) out.push(x);
      return out;
    }
    function build() {
      const ins = L.els(P.inn);
      // entrances only: tweens that start in the beat's opening stretch and before its first word cue (an end-of-beat
      // flash or outro is never pulled forward)
      const lim = Math.min(P.tcue - 2 / P.fps, P.tentr);
      let end = P.tin;
      list = [];
      for (const ch of tl.getChildren(false, true, true)) {
        const st = ch.startTime(), du = ch.totalDuration();
        if (st < P.tin - 1e-3 || st >= lim - 1e-4) continue;
        if (du > 2.5 || (ch.repeat && ch.repeat() !== 0)) continue;
        const tg = targetsOf(ch);
        const dom = tg.filter(x => x && x.nodeType === 1);
        const mine = dom.length ? dom.some(x => ins.some(e => e === x || e.contains(x))) : true;
        if (!mine) continue;
        list.push(ch);
        end = Math.max(end, st + du);
      }
      tPoster = Math.min(lim, end);
    }
    function put(ch, local) {
      const tot = ch.totalDuration();
      if (tot <= 0) { ch.progress(local >= 0 ? 1 : 0, false); return; }
      ch.totalTime(Math.max(0, Math.min(tot, local)), false);
    }
    it.draw = function (time) {
      if (!list) build();
      if (time >= tPoster) { it.reset(time); return; }
      for (const ch of list) put(ch, tPoster - ch.startTime());
    };
    it.reset = function (time) {
      // only tweens the timeline itself will not render now (it has not reached them) go back to their start; the
      // ones it has reached it has just rendered at their true state (re-applying them could undo a later set)
      if (!list) return;
      for (const ch of list) if (time < ch.startTime()) put(ch, -1);
    };
    L.list.push(it);
  };
  // ---- math
  L.clamp = (v, a, b) => v < (a === undefined ? 0 : a) ? (a === undefined ? 0 : a) : (v > (b === undefined ? 1 : b) ? (b === undefined ? 1 : b) : v);
  L.lerp = (a, b, u) => a + (b - a) * u;
  L.p2i = u => u * u;
  L.p2o = u => 1 - (1 - u) * (1 - u);
  L.p2io = u => u < 0.5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2;
  L.p3io = u => u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
  L.p3o = u => 1 - Math.pow(1 - u, 3);
  L.p3i = u => u * u * u;
  L.smooth = (a, b, x) => { const u = L.clamp((x - a) / (b - a)); return u * u * (3 - 2 * u); };
  L.rng = function (seed) {
    let s = (seed >>> 0) || 1;
    return function () { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return (s % 100000) / 100000; };
  };
  // ---- colour
  L.rgba = function (s) {
    let h = String(s || "").trim();
    if (h[0] === "#") {
      if (h.length === 4) h = "#" + h[1] + h[1] + h[2] + h[2] + h[3] + h[3];
      return [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16), 1];
    }
    if (/^color\(/.test(h)) {          // color(srgb r g b / a), what color-mix() computes to: channels 0–1
      const q = h.replace(/^color\(\s*[a-z0-9-]+/i, "").match(/[\d.]+%?/g) || [];
      const ch = q.slice(0, 3).map(v => (v.endsWith("%") ? parseFloat(v) / 100 : parseFloat(v)) * 255);
      const al = q.length > 3 ? (q[3].endsWith("%") ? parseFloat(q[3]) / 100 : parseFloat(q[3])) : 1;
      return [ch[0] || 0, ch[1] || 0, ch[2] || 0, al];
    }
    const m = h.match(/[\d.]+/g);
    if (!m) return [0, 0, 0, 0];
    return [+m[0] || 0, +m[1] || 0, +m[2] || 0, m.length > 3 ? +m[3] : 1];
  };
  L.css = c => "rgba(" + c[0].toFixed(0) + "," + c[1].toFixed(0) + "," + c[2].toFixed(0) + "," + (c.length > 3 ? c[3] : 1).toFixed(3) + ")";
  L.mix = function (a, b, u) {
    const p = L.rgba(a), q = L.rgba(b), r = [];
    for (let i = 0; i < 4; i++) r.push(p[i] + (q[i] - p[i]) * u);
    return L.css(r);
  };
  L.lum = function (c) {
    const p = L.rgba(c), lin = [];
    for (let i = 0; i < 3; i++) { const v = p[i] / 255; lin.push(v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4)); }
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2];
  };
  L.chroma = function (c) { const p = L.rgba(c); return (Math.max(p[0], p[1], p[2]) - Math.min(p[0], p[1], p[2])) / 255; };
  L.painted = c => L.rgba(c)[3] > 0.55;
  // ---- the page
  L.root = () => document.getElementById("root");
  L.els = ids => ids.map(id => document.getElementById(id)).filter(Boolean);
  L.k = function () { const r = L.root(); const b = r.getBoundingClientRect(); return (b.width / (r.offsetWidth || b.width || 1)) || 1; };
  L.rr = function (b) { const rb = L.root().getBoundingClientRect(), k = L.k(); return { x: (b.left - rb.left) / k, y: (b.top - rb.top) / k, w: b.width / k, h: b.height / k }; };
  L.rect = el => L.rr(el.getBoundingClientRect());
  L.set = function (el, p, v) {
    if (!el.__t5) el.__t5 = {};
    if (!(p in el.__t5)) el.__t5[p] = el.style.getPropertyValue(p);
    el.style.setProperty(p, v);
  };
  L.back = function (el) {
    const o = el && el.__t5;
    if (!o) return;
    for (const p in o) { if (o[p]) el.style.setProperty(p, o[p]); else el.style.removeProperty(p); }
    el.__t5 = null;
  };
  L.orig = function (el, p) { return el.__t5 && (p in el.__t5) ? el.__t5[p] : el.style.getPropertyValue(p); };
  L.raise = function (top, under) {
    // the `top` layers over the `under` layers for the window (z-index from their own inline values, never cumulative)
    let zmax = 0;
    for (const e of under) zmax = Math.max(zmax, parseInt(L.orig(e, "z-index")) || 0);
    const zs = top.map(e => parseInt(L.orig(e, "z-index")) || 0);
    const zmin = Math.min.apply(null, zs.concat([0]));
    top.forEach((e, i) => L.set(e, "z-index", String(zmax + 1 + zs[i] - zmin)));
  };
  L.hide = function (els) { for (const e of els) L.set(e, "clip-path", "inset(100% 0 0 0)"); };
  L.ownText = function (el) { for (const n of el.childNodes) if (n.nodeType === 3 && n.textContent.trim()) return true; return false; };
  L.skip = el => !!el.closest('[data-safe="ignore"], .ctx, script, style, .tr5, .cap');
  L.alpha = function (el) {
    let op = 1, e = el;
    const root = L.root();
    while (e && e !== root) {
      const cs = getComputedStyle(e);
      if (cs.display === "none") return 0;
      op *= parseFloat(cs.opacity);
      e = e.parentElement;
    }
    return getComputedStyle(el).visibility === "hidden" ? 0 : op;
  };
  L.layoutBox = function (el) {
    // the element's untransformed layout box in frame px (entrance offsets / scales ignored)
    const root = L.root();
    if (el instanceof SVGElement) {
      // an SVG shape: its own geometry mapped through the svg's viewBox onto the svg's layout box
      const svg = el.ownerSVGElement;
      let bb;
      try { bb = el.getBBox(); } catch (e) { return L.rect(el); }
      if (!svg) return L.rect(el);
      const sb = L.layoutBox(svg);
      const vb = svg.viewBox && svg.viewBox.baseVal && svg.viewBox.baseVal.width ? svg.viewBox.baseVal : { x: 0, y: 0, width: sb.w, height: sb.h };
      const kx = sb.w / vb.width, ky = sb.h / vb.height;
      return { x: sb.x + (bb.x - vb.x) * kx, y: sb.y + (bb.y - vb.y) * ky, w: bb.width * kx, h: bb.height * ky };
    }
    let x = 0, y = 0, e = el;
    while (e && e !== root && e.offsetParent !== undefined) {
      x += e.offsetLeft || 0;
      y += e.offsetTop || 0;
      e = e.offsetParent;
    }
    return { x: x, y: y, w: el.offsetWidth || 1, h: el.offsetHeight || 1 };
  };
  L.bare = function (el, fn) {
    // run fn with the inline (animated) transforms of el and its ancestors taken off
    const root = L.root(), st = [];
    let e = el;
    while (e && e !== root) {
      if (e.style && e.style.transform) { st.push([e, e.style.transform]); e.style.removeProperty("transform"); }
      e = e.parentElement;
    }
    try { return fn(); } finally { for (const [x, v] of st) x.style.transform = v; }
  };
  L.settled = function (el) {
    // where an element of the incoming scene will sit once its entrance is done: its box with the inline (animated)
    // transforms of it and its ancestors taken off for the measurement; stylesheet transforms (centring) stay
    const root = L.root(), st = [];
    let e = el;
    while (e && e !== root) {
      if (e.style && e.style.transform) { st.push([e, e.style.transform]); e.style.removeProperty("transform"); }
      e = e.parentElement;
    }
    const r = L.rect(el);
    for (const [x, v] of st) x.style.transform = v;
    return r;
  };
  L.texts = function (list, live) {
    // text elements, the largest type first
    const out = [];
    for (const s of list) {
      for (const el of s.querySelectorAll("*")) {
        if (!L.ownText(el) || L.skip(el)) continue;
        if (live && L.alpha(el) < 0.5) continue;
        const fs = parseFloat(getComputedStyle(el).fontSize) || 0;
        const b = live ? L.rect(el) : L.settled(el);
        if (b.w < 2 || b.h < 2 || b.x > L.W || b.y > L.H || b.x + b.w < 0 || b.y + b.h < 0) continue;
        out.push({ el: el, fs: fs, b: b });
      }
    }
    out.sort((a, b) => (b.fs - a.fs) || (b.b.w - a.b.w));
    return out;
  };
  // ---- copies of a scene (for tiles and strips): cloned once, then kept in step with the live scene every frame
  L.media = function (src, dst) {
    const sc = src.getElementsByTagName("canvas"), dc = dst.getElementsByTagName("canvas");
    for (let i = 0; i < sc.length && i < dc.length; i++) {
      if (dc[i].__vid) continue;
      try { if (dc[i].width !== sc[i].width) dc[i].width = sc[i].width; if (dc[i].height !== sc[i].height) dc[i].height = sc[i].height;
            const c = dc[i].getContext("2d"); c.clearRect(0, 0, dc[i].width, dc[i].height); c.drawImage(sc[i], 0, 0); } catch (e) {}
    }
    const sv = src.getElementsByTagName("video");
    const dv = dst.querySelectorAll("video, canvas.t5-vid");
    for (let i = 0; i < sv.length && i < dv.length; i++) {
      let cv = dv[i];
      if (cv.tagName === "VIDEO") {
        const n = document.createElement("canvas");
        n.className = (cv.getAttribute("class") || "") + " t5-vid";
        n.setAttribute("style", cv.getAttribute("style") || "");
        n.__vid = true;
        cv.replaceWith(n);
        cv = n;
      }
      try { cv.width = sv[i].videoWidth || 16; cv.height = sv[i].videoHeight || 9; cv.getContext("2d").drawImage(sv[i], 0, 0, cv.width, cv.height); } catch (e) {}
    }
  };
  L.snap = function (els) {
    const wrap = document.createElement("div");
    wrap.className = "t5-snap";
    wrap.style.width = L.W + "px";
    wrap.style.height = L.H + "px";
    wrap.__pairs = [];
    for (const el of els) {
      const c = el.cloneNode(true);
      for (const a of ["id", "data-start", "data-duration", "data-track-index", "data-hf-clip-hidden"]) c.removeAttribute(a);
      for (const d of c.querySelectorAll("[data-start]")) d.removeAttribute("data-start");
      const o = el.__t5 || {};
      for (const p in o) { if (o[p]) c.style.setProperty(p, o[p]); else c.style.removeProperty(p); }
      c.style.removeProperty("visibility");            // inherit: a hidden tile hides its copy
      c.style.removeProperty("transform");
      wrap.appendChild(c);
      L.media(el, c);
      wrap.__pairs.push([el, c]);
    }
    return wrap;
  };
  L.sync = function (wrap) {
    for (let k = 0; k < wrap.__pairs.length; k++) {
      const el = wrap.__pairs[k][0], c = wrap.__pairs[k][1];
      const a = el.getElementsByTagName("*"), b = c.getElementsByTagName("*");
      if (a.length !== b.length) {
        // the scene built new nodes (a script effect): take a fresh copy of this layer
        const fresh = L.snap([el]).firstChild;
        c.replaceWith(fresh);
        wrap.__pairs[k][1] = fresh;
        continue;
      }
      for (let i = 0; i < a.length; i++) {
        const x = a[i], y = b[i];
        if (x.tagName !== y.tagName) continue;
        const s = x.getAttribute("style");
        if (s !== y.getAttribute("style")) { if (s === null) y.removeAttribute("style"); else y.setAttribute("style", s); }
        if (x.namespaceURI === SVGNS) {
          for (const n of SVGA) {
            const v = x.getAttribute(n);
            if (v !== y.getAttribute(n)) { if (v === null) y.removeAttribute(n); else y.setAttribute(n, v); }
          }
        }
        const cl = x.getAttribute("class");
        if (cl !== y.getAttribute("class")) { if (cl === null) y.removeAttribute("class"); else y.setAttribute("class", cl); }
        if (!x.firstElementChild && x.textContent !== y.textContent) y.textContent = x.textContent;
      }
      L.media(el, c);
    }
  };
  L.ground = function (els) {
    // the colour behind a scene: its own painted ground, else the page ground
    for (const e of els) {
      const c = getComputedStyle(e).backgroundColor;
      if (L.painted(c)) return c;
      const st = e.querySelector(".stage, .fx, .scr-root");
      if (st) { const c2 = getComputedStyle(st).backgroundColor; if (L.painted(c2)) return c2; }
    }
    return getComputedStyle(L.root()).backgroundColor || "#000";
  };
  // ---- one glyph, rasterised: its ink, and the enclosed holes (counters) found by flood fill from the border
  L.glyph = function (ch, cs) {
    const key = ch + "|" + cs.fontStyle + "|" + cs.fontWeight + "|" + cs.fontFamily;
    if (L.gcache[key]) return L.gcache[key];
    const F = 320, pad = 30;
    const cv = document.createElement("canvas");
    let ctx = cv.getContext("2d");
    const font = cs.fontStyle + " " + cs.fontWeight + " " + F + "px " + cs.fontFamily;
    ctx.font = font;
    const m = ctx.measureText(ch);
    const asc = m.fontBoundingBoxAscent || F * 0.92, desc = m.fontBoundingBoxDescent || F * 0.24;
    const w = Math.ceil(m.width) + pad * 2, h = Math.ceil(asc + desc) + pad * 2;
    cv.width = w; cv.height = h;
    ctx = cv.getContext("2d", { willReadFrequently: true });
    ctx.font = font;
    ctx.textBaseline = "alphabetic";
    ctx.fillStyle = "#000";
    ctx.fillText(ch, pad, pad + asc);
    const d = ctx.getImageData(0, 0, w, h).data;
    const n = w * h;
    const ink = new Uint8Array(n);
    for (let i = 0; i < n; i++) ink[i] = d[i * 4 + 3] > 110 ? 1 : 0;
    const lab = new Int32Array(n);
    const st = [];
    function fill(i0, v) {
      st.length = 0; st.push(i0); lab[i0] = v; let cnt = 0;
      while (st.length) {
        const i = st.pop(); cnt++;
        const x = i % w, y = (i - x) / w;
        if (x > 0 && !ink[i - 1] && !lab[i - 1]) { lab[i - 1] = v; st.push(i - 1); }
        if (x < w - 1 && !ink[i + 1] && !lab[i + 1]) { lab[i + 1] = v; st.push(i + 1); }
        if (y > 0 && !ink[i - w] && !lab[i - w]) { lab[i - w] = v; st.push(i - w); }
        if (y < h - 1 && !ink[i + w] && !lab[i + w]) { lab[i + w] = v; st.push(i + w); }
      }
      return cnt;
    }
    for (let x = 0; x < w; x++) { if (!ink[x] && !lab[x]) fill(x, -1); const j = (h - 1) * w + x; if (!ink[j] && !lab[j]) fill(j, -1); }
    for (let y = 0; y < h; y++) { const i = y * w; if (!ink[i] && !lab[i]) fill(i, -1); const j = i + w - 1; if (!ink[j] && !lab[j]) fill(j, -1); }
    let best = null, comp = 0;
    const r = (L.W / L.H);
    for (let i = 0; i < n; i++) {
      if (ink[i] || lab[i]) continue;
      comp++;
      const cnt = fill(i, comp);
      if (cnt < F * F * 0.004) continue;
      // the largest frame-shaped (W:H) rectangle that fits in this hole, around its deepest point
      const sat = new Int32Array((w + 1) * (h + 1));
      for (let y = 0; y < h; y++) {
        let row = 0;
        for (let x = 0; x < w; x++) { row += lab[y * w + x] === comp ? 1 : 0; sat[(y + 1) * (w + 1) + x + 1] = sat[y * (w + 1) + x + 1] + row; }
      }
      const sum = (x0, y0, x1, y1) => sat[y1 * (w + 1) + x1] - sat[y0 * (w + 1) + x1] - sat[y1 * (w + 1) + x0] + sat[y0 * (w + 1) + x0];
      let sx = 0, sy = 0;
      for (let j = 0; j < n; j++) if (lab[j] === comp) { sx += j % w; sy += (j - j % w) / w; }
      const cands = [[sx / cnt, sy / cnt]];
      // a few more centres on a coarse grid inside the hole
      for (let y = 3; y < h - 3; y += 10) for (let x = 3; x < w - 3; x += 10) if (lab[y * w + x] === comp) cands.push([x, y]);
      let bh = 0, bc = null;
      for (const c of cands) {
        let lo = 0, hi = h / 2;
        for (let it = 0; it < 14; it++) {
          const hh = (lo + hi) / 2, hw = hh * r;
          const x0 = Math.floor(c[0] - hw), x1 = Math.ceil(c[0] + hw), y0 = Math.floor(c[1] - hh), y1 = Math.ceil(c[1] + hh);
          const ok = x0 >= 0 && y0 >= 0 && x1 <= w && y1 <= h && sum(x0, y0, x1, y1) >= (x1 - x0) * (y1 - y0);
          if (ok) lo = hh; else hi = hh;
        }
        if (lo > bh) { bh = lo; bc = c; }
      }
      if (bc && (!best || bh > best.hh)) best = { comp: comp, hh: bh, cx: bc[0], cy: bc[1], area: cnt };
    }
    let res = { w: w, h: h, pad: pad, asc: asc, F: F, hole: null };
    if (best && best.hh >= F * 0.035) {
      const hc = document.createElement("canvas");
      hc.width = w; hc.height = h;
      const hx = hc.getContext("2d");
      const im = hx.createImageData(w, h);
      for (let i = 0; i < n; i++) if (lab[i] === best.comp) { im.data[i * 4] = 255; im.data[i * 4 + 1] = 255; im.data[i * 4 + 2] = 255; im.data[i * 4 + 3] = 255; }
      hx.putImageData(im, 0, 0);
      // a soft edge: it is scaled up to 100× or more, a hard pixel edge would show its steps
      const sc = document.createElement("canvas");
      sc.width = w; sc.height = h;
      const sx = sc.getContext("2d");
      sx.filter = "blur(1.6px)";
      sx.drawImage(hc, 0, 0);
      res.hole = { url: sc.toDataURL("image/png"), cx: best.cx, cy: best.cy, hh: best.hh };
      if (0) res.hole = { url: hc.toDataURL("image/png"), cx: best.cx, cy: best.cy, hh: best.hh };
    }
    L.gcache[key] = res;
    return res;
  };
  return L;
})();
"""

PRE = r"""
(()=>{
const P = __P__;
const L = window.H9T5;
const box = document.getElementById(P.cid);
if (!box || !L) return;
L.W = P.W; L.H = P.H;
const W = P.W, H = P.H, FR = 1 / P.fps;
const OUT = L.els(P.out), INN = L.els(P.inn);
const ALL = OUT.concat(INN);
let S = null;
function resetAll() { for (const e of ALL) L.back(e); }
"""

POST = r"""
L.preroll(tl, P);
L.add(tl, { kind: P.kind, t0: P.t0, t1: P.t1, draw: draw, reset: reset });
})();
"""

# ------------------------------------------------------------------------------------------------ through_glyph
JS_GLYPH = r"""
function pickGlyph() {
  // the character of the outgoing type whose enclosed hole holds the largest frame-shaped window (in screen px)
  const cands = L.texts(OUT, true).slice(0, 8);
  let best = null;
  for (const c of cands) {
    const cs = getComputedStyle(c.el);
    const fs = parseFloat(cs.fontSize) || 0;
    for (const node of c.el.childNodes) {
      if (node.nodeType !== 3) continue;
      const txt = node.textContent;
      for (let i = 0; i < txt.length; i++) {
        const ch = txt[i];
        if (!ch.trim()) continue;
        const g = L.glyph(ch, cs);
        if (!g.hole) continue;
        const rg = document.createRange();
        rg.setStart(node, i); rg.setEnd(node, i + 1);
        const rc = L.rr(rg.getBoundingClientRect());
        if (rc.w < 1) continue;
        const s = fs / g.F;
        const hhPx = g.hole.hh * s;
        if (hhPx < 5) continue;
        const cx = rc.x + (g.hole.cx - g.pad) * s, cy = rc.y + (g.hole.cy - g.pad) * s;
        const dist = Math.hypot(cx - W / 2, cy - H / 2) / Math.hypot(W / 2, H / 2);
        const score = hhPx * (1 - 0.3 * dist);
        if (!best || score > best.score) best = { score: score, node: node, i: i, g: g, el: c.el, fs: fs };
      }
    }
  }
  return best;
}
function circleHole(cx, cy, R) {
  const pad = 4, n = Math.ceil(R * 2 + pad * 2);
  const cv = document.createElement("canvas");
  cv.width = n; cv.height = n;
  const x = cv.getContext("2d");
  x.fillStyle = "#fff";
  x.beginPath(); x.arc(n / 2, n / 2, R, 0, Math.PI * 2); x.fill();
  return { url: cv.toDataURL("image/png"), w: n, h: n, ox: cx - n / 2, oy: cy - n / 2, s: 1, hx: cx, hy: cy, hh: R / Math.sqrt(1 + (W / H) * (W / H)) };
}
function build() {
  const st = { cur: { tx: 0, ty: 0, s: 1 } };
  const best = pickGlyph();
  st.best = best;
  if (!best) {
    const hero = L.texts(OUT, true)[0];
    const c = hero ? { x: hero.b.x + hero.b.w / 2, y: hero.b.y + hero.b.h / 2 } : { x: W / 2, y: H / 2 };
    const R = hero ? Math.max(30, Math.min(hero.fs * 0.32, H * 0.2)) : H * 0.12;
    st.fixed = circleHole(c.x, c.y, R);
  }
  const shade = document.createElement("div");
  shade.className = "t5-abs";
  box.appendChild(shade);
  st.shade = shade;
  return st;
}
function holeNow() {
  // where the hole is at scale 1 (frame px), measured on the live glyph through the transform this script set last
  if (S.fixed) return S.fixed;
  const b = S.best, g = b.g;
  const rg = document.createRange();
  rg.setStart(b.node, b.i); rg.setEnd(b.node, b.i + 1);
  const r = L.rr(rg.getBoundingClientRect());
  const c = S.cur;
  const x = (r.x - c.tx) / c.s, y = (r.y - c.ty) / c.s;
  const s = (r.w / c.s) / Math.max(1e-3, (g.w - 2 * g.pad) ? (g.w - 2 * g.pad) : 1);
  const k = b.fs / g.F;
  return { url: g.hole.url, w: g.w * k, h: g.h * k, ox: x - g.pad * k, oy: y - g.pad * k, s: k,
           hx: x + (g.hole.cx - g.pad) * k, hy: y + (g.hole.cy - g.pad) * k, hh: g.hole.hh * k };
}
function draw(time) {
  if (!S) S = build();
  L.raise(OUT, INN);
  // the outgoing scene sits over the incoming one: paint its ground so the incoming scene shows only through the hole
  if (OUT.length) L.set(OUT[0], "background-color", S.ground || (S.ground = L.ground(OUT)));
  const h = holeNow();
  const smax = Math.min(140, (H * 0.53) / Math.max(1, h.hh));
  const u = L.clamp((time - P.t0) / (P.tc - P.t0));
  // the push accelerates (the counter rushes at the camera); its centre drifts to the frame centre on the way; after the
  // cut the hole's edge keeps travelling outward past the frame for 0.15 s while the incoming scene is already there
  const after = time >= P.tc ? (time - P.tc) / 0.15 : 0;
  const s = time < P.tc ? Math.exp(Math.log(smax) * Math.pow(u, 2.2)) : smax * Math.pow(6, after);
  const m = L.smooth(0, 1, u);
  const sx = L.lerp(h.hx, W / 2, m), sy = L.lerp(h.hy, H / 2, m);
  const tx = sx - s * h.hx, ty = sy - s * h.hy;
  // the incoming scene sits deeper: it scales up more slowly (parallax) and keeps easing in after the cut
  const v = L.clamp((time - P.t0) / (P.t1 - P.t0));
  const si = L.lerp(0.78, 1, L.p2o(v));
  for (const e of INN) { L.set(e, "transform-origin", sx.toFixed(1) + "px " + sy.toFixed(1) + "px"); L.set(e, "transform", "scale(" + si.toFixed(4) + ")"); }
  if (after >= 1) {
    L.hide(OUT);
    S.shade.style.display = "none";
    S.cur = { tx: 0, ty: 0, s: 1 };
    for (const e of OUT) { L.set(e, "transform", "none"); }
    return;
  }
  const mk = "url(" + h.url + "), linear-gradient(#000, #000)";
  for (const e of OUT) {
    L.set(e, "clip-path", "none");
    L.set(e, "transform-origin", "0 0");
    L.set(e, "transform", "translate(" + tx.toFixed(2) + "px," + ty.toFixed(2) + "px) scale(" + s.toFixed(5) + ")");
    L.set(e, "mask-image", mk);
    L.set(e, "mask-size", h.w.toFixed(2) + "px " + h.h.toFixed(2) + "px, 100% 100%");
    L.set(e, "mask-position", h.ox.toFixed(2) + "px " + h.oy.toFixed(2) + "px, 0 0");
    L.set(e, "mask-repeat", "no-repeat");
    L.set(e, "mask-composite", "exclude");
  }
  S.cur = { tx: tx, ty: ty, s: s };
  // depth: the inside of the counter is shaded at its walls (an inner vignette in the shape of the hole)
  const sh = S.shade;
  sh.style.display = "block";
  sh.style.left = (tx + s * h.ox).toFixed(1) + "px";
  sh.style.top = (ty + s * h.oy).toFixed(1) + "px";
  sh.style.width = (h.w * s).toFixed(1) + "px";
  sh.style.height = (h.h * s).toFixed(1) + "px";
  sh.style.maskImage = "url(" + h.url + ")";
  sh.style.maskSize = "100% 100%";
  const hx = ((h.hx - h.ox) / h.w * 100).toFixed(1), hy = ((h.hy - h.oy) / h.h * 100).toFixed(1);
  sh.style.background = "radial-gradient(closest-side at " + hx + "% " + hy + "%, rgba(0,0,0,0) 62%, rgba(0,0,0," + (0.5 * (1 - u)).toFixed(3) + ") 100%)";
}
function reset() { resetAll(); if (S && S.shade) S.shade.style.display = "none"; S = S ? Object.assign(S, { cur: { tx: 0, ty: 0, s: 1 } }) : null; }
"""

# ------------------------------------------------------------------------------------------------ chart_morph
JS_MORPH = r"""
const PI = Math.PI;
function resample(poly, N) {
  const seg = [];
  let tot = 0;
  for (let i = 0; i < poly.length; i++) {
    const a = poly[i], b = poly[(i + 1) % poly.length];
    const l = Math.hypot(b[0] - a[0], b[1] - a[1]);
    seg.push(l); tot += l;
  }
  const out = [];
  let i = 0, acc = 0;
  for (let k = 0; k < N; k++) {
    const target = tot * k / N;
    while (i < seg.length - 1 && acc + seg[i] < target) { acc += seg[i]; i++; }
    const a = poly[i], b = poly[(i + 1) % poly.length];
    const u = seg[i] > 0 ? (target - acc) / seg[i] : 0;
    out.push([a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u]);
  }
  return out;
}
function rrPts(x, y, w, h, r, N) {
  r = Math.max(0, Math.min(r, w / 2, h / 2));
  const p = [];
  const arc = (cx, cy, a0, a1) => { for (let i = 0; i <= 8; i++) { const a = a0 + (a1 - a0) * i / 8; p.push([cx + r * Math.cos(a), cy + r * Math.sin(a)]); } };
  p.push([x + r, y]); p.push([x + w - r, y]); arc(x + w - r, y + r, -PI / 2, 0);
  p.push([x + w, y + h - r]); arc(x + w - r, y + h - r, 0, PI / 2);
  p.push([x + r, y + h]); arc(x + r, y + h - r, PI / 2, PI);
  p.push([x, y + r]); arc(x + r, y + r, PI, PI * 1.5);
  return resample(p, N);
}
function secPts(cx, cy, R, r0, a0, a1, N) {
  const p = [];
  const k = Math.max(6, Math.ceil(Math.abs(a1 - a0) / 0.08));
  for (let i = 0; i <= k; i++) { const a = a0 + (a1 - a0) * i / k; p.push([cx + R * Math.cos(a), cy + R * Math.sin(a)]); }
  if (r0 < 1) { if (Math.abs(a1 - a0) < 2 * PI - 0.01) p.push([cx, cy]); }     // a whole disc has no pie notch
  else for (let i = k; i >= 0; i--) { const a = a0 + (a1 - a0) * i / k; p.push([cx + r0 * Math.cos(a), cy + r0 * Math.sin(a)]); }
  return resample(p, N);
}
function svgPts(el, live, K) {
  // K points along an SVG shape's geometry, in frame px (through its screen matrix)
  const go = () => {
    const len = el.getTotalLength();
    const M = el.getScreenCTM();
    const rb = L.root().getBoundingClientRect(), k = L.k();
    const out = [];
    for (let i = 0; i < K; i++) {
      const q = el.getPointAtLength(len * i / (K - 1));
      out.push([(M.a * q.x + M.c * q.y + M.e - rb.left) / k, (M.b * q.x + M.d * q.y + M.f - rb.top) / k]);
    }
    return { pts: out, ks: Math.hypot(M.a, M.b) / k };
  };
  try { return live ? go() : L.bare(el, go); } catch (e) { return null; }
}
function strokePoly(line, sw, N) {
  // the outline of a stroked centreline: one side out, the other side back
  const a = [], b = [];
  for (let i = 0; i < line.length; i++) {
    const p = line[Math.max(0, i - 1)], q = line[Math.min(line.length - 1, i + 1)];
    let nx = -(q[1] - p[1]), ny = q[0] - p[0];
    const l = Math.hypot(nx, ny) || 1; nx /= l; ny /= l;
    a.push([line[i][0] + nx * sw / 2, line[i][1] + ny * sw / 2]);
    b.push([line[i][0] - nx * sw / 2, line[i][1] - ny * sw / 2]);
  }
  return resample(a.concat(b.reverse()), N);
}
function colOf(el, cs, svgStroke) {
  if (el instanceof SVGElement) {
    const f = cs.fill, s = cs.stroke;
    if (svgStroke && s && s !== "none" && L.painted(s)) return s;
    if (f && f !== "none" && L.painted(f)) return f;
    if (s && s !== "none") return s;
    return null;
  }
  const bg = cs.backgroundColor;
  if (L.painted(bg)) return bg;
  const bw = parseFloat(cs.borderTopWidth) || 0;
  if (bw >= 3 && L.painted(cs.borderTopColor)) return cs.borderTopColor;
  return null;
}
function shapes(list, live) {
  const out = [];
  const root = L.root();
  for (const s of list) {
    for (const el of s.querySelectorAll("*")) {
      if (L.skip(el)) continue;
      const tag = el.tagName.toLowerCase();
      if (live && L.alpha(el) < 0.5) continue;
      const cs = getComputedStyle(el);
      if (cs.display === "none") continue;
      let sh = null;
      if (el instanceof SVGElement) {
        if (["circle", "rect", "path", "ellipse", "polygon"].indexOf(tag) < 0) continue;
        const b = live ? L.rect(el) : L.settled(el);
        const svg = el.ownerSVGElement;
        const vb = svg && svg.viewBox && svg.viewBox.baseVal && svg.viewBox.baseVal.width ? svg.viewBox.baseVal : null;
        const sb = svg ? (live ? L.rect(svg) : L.settled(svg)) : b;
        const ks = vb ? sb.w / vb.width : 1;
        const sw = (parseFloat(cs.strokeWidth) || 0) * ks;
        const fillNone = cs.fill === "none" || !L.painted(cs.fill);
        const square = b.w > 4 && Math.abs(b.w - b.h) / Math.max(b.w, b.h) < 0.18;
        if ((tag === "circle" || (tag === "path" && square)) && fillNone && sw >= 3) {
          const c = { x: b.x + b.w / 2, y: b.y + b.h / 2 };
          let R = Math.max(b.w, b.h) / 2;
          let a0 = -PI / 2, a1 = PI * 1.5;
          if (tag === "circle") {
            const ru = parseFloat(el.getAttribute("r")) || 0;
            R = ru * ks + sw / 2;
            // a dashed circle is an arc (a donut share): keep its true sweep, starting at the top
            const da = String(cs.strokeDasharray || "none").match(/[\d.]+/g);
            const C = 2 * PI * ru;
            if (da && C > 0 && parseFloat(da[0]) < C * 0.995) {
              const off = parseFloat(cs.strokeDashoffset) || 0;
              a0 = -PI / 2 + (-off / C) * 2 * PI;
              a1 = a0 + Math.max(0.02, parseFloat(da[0]) / C) * 2 * PI;
            }
          }
          sh = { type: "ring", cx: c.x, cy: c.y, R: R, r0: Math.max(0, R - sw), a0: a0, a1: a1, col: colOf(el, cs, true), el: el };
        } else if (tag === "circle" && !fillNone) {
          sh = { type: "ring", cx: b.x + b.w / 2, cy: b.y + b.h / 2, R: b.w / 2, r0: 0, col: colOf(el, cs), el: el };
        } else if (tag === "rect" && !fillNone) {
          sh = { type: "rect", x: b.x, y: b.y, w: b.w, h: b.h, r: (parseFloat(el.getAttribute("rx")) || 0) * ks, col: colOf(el, cs, false), el: el };
        } else if (!fillNone || sw >= 6) {
          // any other geometry keeps its true outline: a filled shape by its edge, a stroked one (an arc) by its stroke
          const g = svgPts(el, live, 120);
          if (g) {
            const bx = Math.min(...g.pts.map(q => q[0])), by = Math.min(...g.pts.map(q => q[1]));
            const bw = Math.max(...g.pts.map(q => q[0])) - bx, bh = Math.max(...g.pts.map(q => q[1])) - by;
            const swp = (parseFloat(cs.strokeWidth) || 0) * g.ks;
            sh = { type: "poly", line: fillNone ? g.pts : null, outline: fillNone ? null : g.pts, sw: swp,
                   x: bx - (fillNone ? swp / 2 : 0), y: by - (fillNone ? swp / 2 : 0), w: bw + (fillNone ? swp : 0), h: bh + (fillNone ? swp : 0), col: colOf(el, cs, fillNone), el: el };
            if (fillNone) { let L2 = 0; for (let i = 1; i < g.pts.length; i++) L2 += Math.hypot(g.pts[i][0] - g.pts[i - 1][0], g.pts[i][1] - g.pts[i - 1][1]); sh.areaHint = L2 * swp; }
          }
        }
      } else {
        if (["img", "video", "canvas", "span", "b", "strong", "em", "small", "br"].indexOf(tag) >= 0 && !L.painted(cs.backgroundColor)) continue;
        const col = colOf(el, cs);
        if (!col) continue;
        const b = live ? L.rect(el) : L.settled(el);
        const br = parseFloat(cs.borderTopLeftRadius) || 0;
        const round = br >= 0.45 * Math.min(b.w, b.h) && Math.abs(b.w - b.h) / Math.max(b.w, b.h) < 0.1;
        const bw = parseFloat(cs.borderTopWidth) || 0;
        if (round) sh = { type: "ring", cx: b.x + b.w / 2, cy: b.y + b.h / 2, R: b.w / 2, r0: L.painted(cs.backgroundColor) ? 0 : Math.max(0, b.w / 2 - bw), col: col, el: el };
        else sh = { type: "rect", x: b.x, y: b.y, w: b.w, h: b.h, r: br, col: col, el: el };
      }
      if (!sh || !sh.col) continue;
      const bb = sh.type === "ring" ? { x: sh.cx - sh.R, y: sh.cy - sh.R, w: sh.R * 2, h: sh.R * 2 } : sh;
      const area = bb.w * bb.h;
      if (area < W * H * 0.003 || (bb.w > W * 0.9 && bb.h > H * 0.9) || bb.w < 6 || bb.h < 6) continue;
      if (bb.x > W || bb.y > H || bb.x + bb.w < 0 || bb.y + bb.h < 0) continue;
      sh.area = sh.type === "ring" ? PI * (sh.R * sh.R - sh.r0 * sh.r0) * ((sh.a1 === undefined ? 2 * PI : sh.a1 - sh.a0) / (2 * PI)) : (sh.areaHint || area);
      const vx = Math.max(0, Math.min(W, bb.x + bb.w) - Math.max(0, bb.x)), vy = Math.max(0, Math.min(H, bb.y + bb.h) - Math.max(0, bb.y));
      sh.inside = (vx * vy) / Math.max(1, bb.w * bb.h);     // a shape bleeding off the frame is a poor anchor
      sh.parent = el.parentElement;
      sh.cls = ((el.getAttribute("class") || "").trim().split(/\s+/)[0] || "") + "|" + tag;   // "bar" and "bar hl" are one run
      out.push(sh);
    }
  }
  // the main shape: the biggest, colour first; a run of sibling rects of one kind (bars) counts as one
  let best = null, bestScore = 0;
  const groups = new Map();
  for (const s of out) {
    const k = s.type === "rect" || s.type === "poly" ? s.cls : null;
    if (!k) continue;
    const key = k;
    if (!groups.has(s.parent)) groups.set(s.parent, new Map());
    const g = groups.get(s.parent);
    if (!g.has(key)) g.set(key, []);
    g.get(key).push(s);
  }
  for (const s of out) {
    const score = s.area * (1 + 3 * L.chroma(s.col)) * s.inside * s.inside;
    if (score > bestScore) { bestScore = score; best = [s]; }
  }
  for (const [p, g] of groups) {
    for (const [k, arr] of g) {
      if (arr.length < 2) continue;
      let a = 0, ch = 0;
      for (const s of arr) { a += s.area * s.inside * s.inside; ch = Math.max(ch, L.chroma(s.col)); }
      const score = a * (1 + 3 * ch) * 1.25;
      if (score > bestScore) { bestScore = score; best = arr.slice(0, 12); }
    }
  }
  if (best && best.length > 1) {
    const sx = Math.max(...best.map(s => s.x + s.w / 2)) - Math.min(...best.map(s => s.x + s.w / 2));
    const sy = Math.max(...best.map(s => s.y + s.h / 2)) - Math.min(...best.map(s => s.y + s.h / 2));
    best.axis = sx >= sy ? "x" : "y";
    best.sort((a, b) => best.axis === "x" ? a.x - b.x : a.y - b.y);
  }
  return best;
}
function piecesOf(set, n, axisHint, N) {
  // n outlines (N points each) for a shape set: one per piece; a single shape is cut into n (sectors of a ring, slices
  // of a rect along the other side's axis); a smaller set repeats its pieces (they start stacked and separate)
  const out = [];
  const one = s => s.type === "poly" ? (s.outline ? resample(s.outline, N) : strokePoly(s.line, s.sw, N)) : null;
  if (set.length === n) {
    for (const s of set) out.push(s.type === "poly" ? one(s) : s.type === "ring" ? secPts(s.cx, s.cy, s.R, s.r0, s.a0 === undefined ? -PI / 2 : s.a0, s.a1 === undefined ? PI * 1.5 : s.a1, N) : rrPts(s.x, s.y, s.w, s.h, s.r, N));
    return out;
  }
  if (set.length === 1) {
    const s = set[0];
    if (s.type === "poly" && s.line) {
      // a stroked arc / line splits along its length
      const m = s.line.length;
      for (let i = 0; i < n; i++) {
        const i0 = Math.floor(i * (m - 1) / n), i1 = Math.max(i0 + 1, Math.floor((i + 1) * (m - 1) / n) - (n > 1 ? 1 : 0));
        out.push(strokePoly(s.line.slice(i0, i1 + 1), s.sw, N));
      }
    } else if (s.type === "ring") {
      const A0 = s.a0 === undefined ? -PI / 2 : s.a0, A1 = s.a1 === undefined ? PI * 1.5 : s.a1;
      const sweep = (A1 - A0) / n, gap = Math.min(0.07, sweep * 0.12);
      for (let i = 0; i < n; i++) out.push(secPts(s.cx, s.cy, s.R, s.r0, A0 + i * sweep + gap / 2, A0 + (i + 1) * sweep - gap / 2, N));
    } else {
      const along = axisHint === "y" ? s.h : s.w;
      const gap = Math.min(10, along / n * 0.12);
      const len = (along - gap * (n - 1)) / n;
      for (let i = 0; i < n; i++) {
        if (axisHint === "y") out.push(rrPts(s.x, s.y + i * (len + gap), s.w, len, Math.min(s.r, len / 2), N));
        else out.push(rrPts(s.x + i * (len + gap), s.y, len, s.h, Math.min(s.r, len / 2), N));
      }
    }
    return out;
  }
  const base = piecesOf(set, set.length, axisHint, N);
  for (let i = 0; i < n; i++) out.push(base[Math.floor(i * set.length / n)]);
  return out;
}
function build() {
  const st = {};
  let A = shapes(OUT, true), B = shapes(INN, false);
  const acc = getComputedStyle(box).getPropertyValue("--accent").trim() || "#e2321f";
  st.fallback = !A || !B;
  if (!A) {
    const h = L.texts(OUT, true)[0];
    const c = h ? { x: h.b.x + h.b.w / 2, y: h.b.y + h.b.h / 2 } : { x: W / 2, y: H / 2 };
    const R = Math.min(W, H) * 0.16;
    A = [{ type: "ring", cx: c.x, cy: c.y, R: R, r0: 0, col: acc, el: null }];
  }
  if (!B) {
    const h = L.texts(INN, false)[0];
    const b = h ? h.b : { x: W * 0.2, y: H * 0.35, w: W * 0.6, h: H * 0.3 };
    const pad = Math.min(60, b.h * 0.35);
    // no shape to land on: land as a thick accent underline right under the incoming headline (never over it)
    const th = Math.max(12, Math.min(28, b.h * 0.14));
    B = [{ type: "rect", x: b.x, y: Math.min(H - th - 8, b.y + b.h + Math.max(10, b.h * 0.12)), w: b.w, h: th, r: th / 2, col: acc, el: null }];
  }
  const n = Math.min(12, Math.max(A.length, B.length));
  const N = 36;                                   // few enough points that the in-between silhouette stays clean
  st.from = piecesOf(A, n, B.axis || (B[0].type === "rect" && B[0].w < B[0].h ? "x" : "y"), N);
  st.to = piecesOf(B, n, A.axis || "x", N);
  // line the outlines up: rotate each target outline's start to the shift with the least travel (no twisting)
  for (let i = 0; i < n; i++) {
    const a = st.from[i], b = st.to[i];
    let best = 0, bd = Infinity;
    for (let sft = 0; sft < N; sft += 2) {
      let d = 0;
      for (let k = 0; k < N; k += 3) { const q = b[(k + sft) % N]; d += (a[k][0] - q[0]) ** 2 + (a[k][1] - q[1]) ** 2; }
      if (d < bd) { bd = d; best = sft; }
    }
    st.to[i] = b.slice(best).concat(b.slice(0, best));
  }
  st.colA = []; st.colB = [];
  for (let i = 0; i < n; i++) {
    const ca = A[Math.floor(i * A.length / n)].col;
    st.colA.push(L.chroma(ca) > 0.25 ? ca : acc);    // the travelling shape is always a strong, saturated colour
    st.colB.push(B[Math.floor(i * B.length / n)].col);
  }
  st.src = A.map(s => s.el).filter(Boolean);
  st.dst = B.map(s => s.el).filter(Boolean);
  st.dstBox = B;
  st.gIn = L.ground(INN);
  const ns = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(ns, "svg");
  svg.setAttribute("class", "t5-svg");
  svg.setAttribute("width", W); svg.setAttribute("height", H);
  svg.setAttribute("viewBox", "0 0 " + W + " " + H);
  const g = document.createElementNS(ns, "g");
  g.setAttribute("style", "filter:drop-shadow(0 18px 30px rgba(0,0,0,.28))");
  svg.appendChild(g);
  st.paths = [];
  for (let i = 0; i < n; i++) { const p = document.createElementNS(ns, "path"); g.appendChild(p); st.paths.push(p); }
  box.appendChild(svg);
  st.svg = svg; st.g = g;
  return st;
}
function complete(el, b) {
  // the incoming shape is finished: fully opaque and at (nearly) its layout size
  if (L.alpha(el) < 0.98) return false;
  const r = L.rect(el);
  const bw = b.type === "ring" ? b.R * 2 : b.w, bh = b.type === "ring" ? b.R * 2 : b.h;
  return r.w >= bw * 0.94 && r.h >= bh * 0.94;
}
function draw(time) {
  if (!S) S = build();
  const u = L.clamp((time - P.t0) / (P.tc - P.t0));
  // the rest of the outgoing scene drops back and fades while its shape lifts off; the incoming scene builds around it
  for (const e of OUT) {
    L.set(e, "opacity", (1 - L.p2i(u)).toFixed(3));
    L.set(e, "filter", "blur(" + (6 * u).toFixed(2) + "px)");
  }
  const m = L.p3io(L.clamp((time - (P.t0 + 0.4 * (P.tc - P.t0))) / (P.tm - (P.t0 + 0.4 * (P.tc - P.t0)))));
  const cu = L.clamp((m - 0.85) / 0.15);
  for (const e of S.src) L.set(e, "visibility", "hidden");
  let handed = false;
  if (time >= P.tm && S.dst.length) {
    handed = true;
    for (let i = 0; i < S.dst.length; i++) {
      L.back(S.dst[i]);
      if (!complete(S.dst[i], S.dstBox[i])) { handed = false; }
    }
    if (time >= P.t1 - FR * 1.5) handed = true;
  }
  for (const e of S.dst) { if (!handed) L.set(e, "visibility", "hidden"); else L.back(e); }
  const fade = S.dst.length ? (handed ? 0 : 1) : 1 - L.clamp((time - P.tm) / Math.max(FR, P.t1 - P.tm - FR));
  S.svg.style.opacity = fade.toFixed(3);
  const np = S.paths.length;
  const raw = L.clamp((time - (P.t0 + 0.4 * (P.tc - P.t0))) / (P.tm - (P.t0 + 0.4 * (P.tc - P.t0))));
  for (let i = 0; i < np; i++) {
    const a = S.from[i], b = S.to[i];
    // pieces leave one after another (a short stagger) so they never fuse into one blob on the way
    const lag = np > 1 ? 0.22 / (np - 1) : 0;
    const mi = L.p3io(L.clamp((raw - i * lag) / Math.max(0.2, 1 - lag * (np - 1))));
    let d = "";
    for (let k = 0; k < a.length; k++) {
      const x = a[k][0] + (b[k][0] - a[k][0]) * mi, y = a[k][1] + (b[k][1] - a[k][1]) * mi;
      d += (k ? "L" : "M") + x.toFixed(1) + " " + y.toFixed(1);
    }
    S.paths[i].setAttribute("d", d + "Z");
    S.paths[i].setAttribute("fill", L.mix(S.colA[i], S.colB[i], L.clamp((mi - 0.85) / 0.15)));
    S.paths[i].setAttribute("stroke", S.gIn);
    S.paths[i].setAttribute("stroke-width", (3 * (1 - L.clamp((mi - 0.9) / 0.1))).toFixed(2));
    S.paths[i].setAttribute("stroke-linejoin", "round");
  }
  const lift = Math.sin(PI * m);
  S.g.setAttribute("style", "filter:drop-shadow(0 " + (6 + 22 * lift).toFixed(1) + "px " + (10 + 26 * lift).toFixed(1) + "px rgba(0,0,0," + (0.12 + 0.22 * lift).toFixed(3) + "))");
}
function reset() {
  resetAll();
  if (S) { for (const e of S.src.concat(S.dst)) L.back(e); S.svg.style.opacity = "0"; }
}
"""

# ------------------------------------------------------------------------------------------------ grid_flip
JS_GRID = r"""
function build() {
  const st = {};
  const cols = P.portrait ? 4 : 7, rows = P.portrait ? 7 : 4;
  const hero = L.texts(OUT, true)[0];
  const poi = P.poi || (hero ? { x: hero.b.x + hero.b.w / 2, y: hero.b.y + hero.b.h / 2 } : { x: W / 2, y: H / 2 });
  st.poi = poi;
  const gIn = L.ground(INN), gOut = L.ground(OUT);
  st.tiles = [];
  const xs = [], ys = [];
  for (let i = 0; i <= cols; i++) xs.push(Math.round(W * i / cols));
  for (let j = 0; j <= rows; j++) ys.push(Math.round(H * j / rows));
  let maxd = 1;
  const ds = [];
  for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) {
    const x = xs[i], y = ys[j], w = xs[i + 1] - x, h = ys[j + 1] - y;
    const dx = x + w / 2 - poi.x, dy = y + h / 2 - poi.y;
    const d = Math.hypot(dx, dy);
    maxd = Math.max(maxd, d);
    ds.push(d);
    // one hinge for the whole wall (vertical hinges in 16:9, horizontal in 9:16), turning away from the point of interest
    const sg = P.portrait ? (dy >= 0 ? 1 : -1) : (dx >= 0 ? 1 : -1);
    st.tiles.push({ x: x, y: y, w: w, h: h, d: d, ax: P.portrait ? -sg : 0, ay: P.portrait ? 0 : sg });
  }
  // schedule: tile k starts after a delay growing with its distance from the point of interest; half the tiles are past
  // edge-on at the cut, the wave fits inside the window
  const sorted = ds.slice().sort((a, b) => a - b);
  const md = sorted[Math.floor(sorted.length / 2)] / maxd;
  const Lf = 0.42 * (P.t1 - P.t0);
  let spread = Math.min((P.tc - Lf / 2 - P.t0) / Math.max(0.05, md), (P.t1 - P.tc - Lf / 2 - FR) / Math.max(0.05, 1 - md));
  spread = Math.max(0, spread);
  const start0 = P.tc - md * spread - Lf / 2;
  st.Lf = Lf;
  for (const t of st.tiles) t.s0 = start0 + (t.d / maxd) * spread;
  // the tiles: a dark well (the gap behind a turning tile) and a two-faced card
  for (const t of st.tiles) {
    const cell = document.createElement("div");
    cell.className = "t5-tile";
    cell.style.cssText = "left:" + t.x + "px;top:" + t.y + "px;width:" + t.w + "px;height:" + t.h + "px;visibility:hidden;" +
      "background:" + L.mix(gIn, "#000", 0.4) + ";box-shadow:inset 0 0 " + (t.w * 0.16).toFixed(0) + "px rgba(0,0,0,.55);";
    const card = document.createElement("div");
    card.className = "t5-card";
    card.style.cssText = "left:" + t.x + "px;top:" + t.y + "px;width:" + t.w + "px;height:" + t.h + "px;visibility:hidden;";
    const D = 16;                                   // the tile is a slab, not a sheet: two faces D px apart and lit edges
    const f = document.createElement("div"); f.className = "t5-face"; f.style.background = gOut;
    f.style.transform = "translateZ(" + D / 2 + "px)";
    const b = document.createElement("div"); b.className = "t5-face"; b.style.background = gIn;
    b.style.transform = "rotate3d(" + t.ax.toFixed(4) + "," + t.ay.toFixed(4) + ",0,180deg) translateZ(" + D / 2 + "px)";
    const edges = [];
    for (const side of [0, 1]) {
      const e = document.createElement("i");
      e.style.position = "absolute"; e.style.display = "block";
      e.style.background = "linear-gradient(" + (P.portrait ? "90deg" : "0deg") + ", " + L.mix(gIn, "#fff", 0.55) + ", " + L.mix(gOut, "#fff", 0.25) + ")";
      if (P.portrait) { e.style.left = "0px"; e.style.width = t.w + "px"; e.style.height = D + "px"; e.style.top = (side ? t.h - D / 2 : -D / 2) + "px"; e.style.transform = "rotateX(90deg)"; }
      else { e.style.top = "0px"; e.style.height = t.h + "px"; e.style.width = D + "px"; e.style.left = (side ? t.w - D / 2 : -D / 2) + "px"; e.style.transform = "rotateY(90deg)"; }
      edges.push(e);
    }
    const fs = L.snap(OUT); fs.style.left = (-t.x) + "px"; fs.style.top = (-t.y) + "px";
    const bs = L.snap(INN); bs.style.left = (-t.x) + "px"; bs.style.top = (-t.y) + "px";
    f.appendChild(fs); b.appendChild(bs);
    const fi = document.createElement("i"), bi = document.createElement("i");
    f.appendChild(fi); b.appendChild(bi);
    card.appendChild(f); card.appendChild(b); card.appendChild(edges[0]); card.appendChild(edges[1]);
    box.appendChild(cell); box.appendChild(card);
    Object.assign(t, { cell: cell, card: card, bsnap: bs, fshade: fi, bshade: bi });
  }
  return st;
}
const LV = (() => { const v = [-0.38, -0.52, 0.76]; const n = Math.hypot(v[0], v[1], v[2]); return [v[0] / n, v[1] / n, v[2] / n]; })();
function shadeOf(el, nx, ny, nz) {
  const b = Math.max(0, nx * LV[0] + ny * LV[1] + nz * LV[2]) / LV[2];
  if (b < 1) el.style.background = "rgba(0,0,0," + Math.min(0.8, (1 - b) * 0.9).toFixed(3) + ")";
  else el.style.background = "rgba(255,255,255," + Math.min(0.32, (b - 1) * 0.8).toFixed(3) + ")";
}
function rectPath(t) { return "M" + t.x + " " + t.y + "h" + t.w + "v" + t.h + "h" + (-t.w) + "Z"; }
function draw(time) {
  if (!S) S = build();
  let po = "", pi = "";
  for (const t of S.tiles) {
    const q = L.clamp((time - t.s0) / S.Lf);
    if (q <= 0) { po += rectPath(t); t.cell.style.visibility = t.card.style.visibility = "hidden"; continue; }
    if (q >= 1) { pi += rectPath(t); t.cell.style.visibility = t.card.style.visibility = "hidden"; continue; }
    const th = Math.PI * L.p2io(q);
    const sn = Math.sin(th), cn = Math.cos(th);
    t.cell.style.visibility = "visible";
    t.card.style.visibility = "visible";
    t.card.style.zIndex = String(10 + Math.round(sn * 10));
    t.card.style.transform = "perspective(" + (Math.max(W, H) * 1.1).toFixed(0) + "px) rotate3d(" + t.ax.toFixed(4) + "," + t.ay.toFixed(4) + ",0," + (th * 180 / Math.PI).toFixed(2) + "deg) scale(" + (1 + 0.07 * sn).toFixed(4) + ")";
    // light from the top left: each face is lit by its own normal as it turns
    const nx = t.ay * sn, ny = -t.ax * sn, nz = cn;
    shadeOf(t.fshade, nx, ny, nz);
    shadeOf(t.bshade, -nx, -ny, -nz);
    if (cn < 0.35) L.sync(t.bsnap);
  }
  for (const e of OUT) L.set(e, "clip-path", po ? 'path("' + po + '")' : "inset(100% 0 0 0)");
  for (const e of INN) L.set(e, "clip-path", pi ? 'path("' + pi + '")' : "inset(100% 0 0 0)");
}
function reset() {
  resetAll();
  if (S) { box.innerHTML = ""; S = null; }
}
"""

# ------------------------------------------------------------------------------------------------ object_wipe
JS_OBJ = r"""
function findCard() {
  if (P.anchor) {
    const sel = /^[.#\[]|\s|>/.test(P.anchor) ? P.anchor : '[data-anchor="' + P.anchor + '"]';
    for (const s of OUT) { const hit = s.querySelector(sel); if (hit && L.alpha(hit) > 0.5) return { el: hit, kind: L.ownText(hit) && !L.painted(getComputedStyle(hit).backgroundColor) ? "text" : "box" }; }
  }
  let best = null, bs = 0;
  for (const s of OUT) {
    for (const el of s.querySelectorAll("*")) {
      if (L.skip(el) || el instanceof SVGElement) continue;
      const tag = el.tagName.toLowerCase();
      const cs = getComputedStyle(el);
      const media = tag === "img" || tag === "video" || tag === "canvas";
      const painted = L.painted(cs.backgroundColor) || (cs.boxShadow && cs.boxShadow !== "none" && cs.backgroundColor !== "rgba(0, 0, 0, 0)");
      if (!media && !painted) continue;
      if (L.alpha(el) < 0.6) continue;
      const b = L.rect(el);
      const a = b.w * b.h;
      if (b.w < 80 || b.h < 60 || a < W * H * 0.015 || a > W * H * 0.55) continue;
      if (b.x < -10 || b.y < -10 || b.x + b.w > W + 10 || b.y + b.h > H + 10) continue;
      const hasText = !!el.textContent.trim();
      const score = a * (media ? 1.15 : 1) * (hasText ? 1.25 : 1) * ((parseFloat(cs.borderTopLeftRadius) || 0) > 0 ? 1.1 : 1);
      if (score > bs) { bs = score; best = { el: el, kind: "box", b: b, r: parseFloat(cs.borderTopLeftRadius) || 0 }; }
    }
  }
  if (best) return best;
  const h = L.texts(OUT, true)[0];
  if (h) return { el: h.el, kind: "text" };
  return null;
}
function textMask(el) {
  // the element's glyphs drawn on a canvas (2x) where they sit, plus the deepest point of the ink to zoom into
  const b = L.rect(el), pad = 8, k = 2;
  const cv = document.createElement("canvas");
  cv.width = Math.ceil((b.w + pad * 2) * k); cv.height = Math.ceil((b.h + pad * 2) * k);
  const x = cv.getContext("2d", { willReadFrequently: true });
  x.fillStyle = "#fff";
  x.textBaseline = "alphabetic";
  const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
  let node;
  while ((node = walker.nextNode())) {
    const cs = getComputedStyle(node.parentElement);
    const fs = parseFloat(cs.fontSize) || 16;
    x.font = cs.fontStyle + " " + cs.fontWeight + " " + (fs * k) + "px " + cs.fontFamily;
    const m0 = x.measureText("H");
    const asc = (m0.fontBoundingBoxAscent || fs * k * 0.92);
    for (let i = 0; i < node.textContent.length; i++) {
      const ch = node.textContent[i];
      if (!ch.trim()) continue;
      const rg = document.createRange(); rg.setStart(node, i); rg.setEnd(node, i + 1);
      const r = L.rr(rg.getBoundingClientRect());
      x.fillText(ch, (r.x - b.x + pad) * k, (r.y - b.y + pad) * k + asc);
    }
  }
  const w = cv.width, h = cv.height;
  const d = x.getImageData(0, 0, w, h).data;
  // chamfer distance inside the ink
  const D = new Float32Array(w * h);
  for (let i = 0; i < w * h; i++) D[i] = d[i * 4 + 3] > 128 ? 1e6 : 0;
  for (let y = 0; y < h; y++) for (let xx = 0; xx < w; xx++) { const i = y * w + xx; if (!D[i]) continue; let v = D[i];
    if (xx > 0) v = Math.min(v, D[i - 1] + 1); if (y > 0) v = Math.min(v, D[i - w] + 1); if (xx > 0 && y > 0) v = Math.min(v, D[i - w - 1] + 1.414); if (xx < w - 1 && y > 0) v = Math.min(v, D[i - w + 1] + 1.414); D[i] = v; }
  let bi = -1, bv = 0;
  for (let y = h - 1; y >= 0; y--) for (let xx = w - 1; xx >= 0; xx--) { const i = y * w + xx; if (!D[i]) continue; let v = D[i];
    if (xx < w - 1) v = Math.min(v, D[i + 1] + 1); if (y < h - 1) v = Math.min(v, D[i + w] + 1); if (xx < w - 1 && y < h - 1) v = Math.min(v, D[i + w + 1] + 1.414); if (xx > 0 && y < h - 1) v = Math.min(v, D[i + w - 1] + 1.414); D[i] = v;
    if (v > bv) { bv = v; bi = i; } }
  const zx = bi >= 0 ? b.x - pad + (bi % w) / k : b.x + b.w / 2, zy = bi >= 0 ? b.y - pad + Math.floor(bi / w) / k : b.y + b.h / 2;
  return { url: cv.toDataURL("image/png"), x: b.x - pad, y: b.y - pad, w: w / k, h: h / k, zx: zx, zy: zy, depth: Math.max(2, bv / k) };
}
function build() {
  const st = { item: findCard() };
  const holder = document.createElement("div");
  holder.className = "t5-abs";
  holder.style.width = W + "px"; holder.style.height = H + "px"; holder.style.transformOrigin = "0 0";
  const snap = L.snap(OUT);
  holder.appendChild(snap);
  const rim = document.createElement("div");
  rim.className = "t5-abs";
  box.appendChild(rim);
  box.appendChild(holder);
  st.holder = holder; st.rim = rim;
  const it = st.item;
  if (it && it.kind === "box") {
    const b = it.b;
    st.c0 = { x: b.x + b.w / 2, y: b.y + b.h / 2 };
    const r = Math.min(it.r, b.w / 2, b.h / 2);
    st.geo = { w: b.w, h: b.h, r: r };
    st.s1 = Math.max(W / Math.max(10, b.w - r * 0.6), H / Math.max(10, b.h - r * 0.6)) * 1.22 * Math.SQRT2 * 0.85;
    st.rot0 = (st.c0.x < W / 2 ? -1 : 1) * 4;
    holder.style.clipPath = "inset(" + b.y.toFixed(1) + "px " + (W - b.x - b.w).toFixed(1) + "px " + (H - b.y - b.h).toFixed(1) + "px " + b.x.toFixed(1) + "px round " + r.toFixed(1) + "px)";
    rim.style.borderRadius = r + "px";
  } else if (it) {
    const m = textMask(it.el);
    st.mask = m;
    st.c0 = { x: m.zx, y: m.zy };
    st.s1 = Math.min(220, 0.5 * Math.hypot(W, H) / m.depth * 1.08);
    st.rot0 = 0;
    for (const p of ["mask-image"]) holder.style.setProperty(p, "url(" + m.url + ")");
    for (const p of ["mask-size"]) holder.style.setProperty(p, m.w.toFixed(1) + "px " + m.h.toFixed(1) + "px");
    for (const p of ["mask-position"]) holder.style.setProperty(p, m.x.toFixed(1) + "px " + m.y.toFixed(1) + "px");
    for (const p of ["mask-repeat"]) holder.style.setProperty(p, "no-repeat");
    rim.style.display = "none";
  } else {
    st.c0 = { x: W / 2, y: H / 2 };
    const R = Math.min(W, H) * 0.12;
    st.geo = { w: R * 2, h: R * 2, r: R };
    st.s1 = Math.hypot(W, H) / (R * 2) * 1.1;
    st.rot0 = 0;
    holder.style.display = "none";
    rim.style.borderRadius = "50%";
  }
  return st;
}
function rrPoly(cx, cy, w, h, r, rot) {
  const pts = [];
  const c = Math.cos(rot), s = Math.sin(rot);
  const corners = [[w / 2 - r, -h / 2 + r, -Math.PI / 2], [w / 2 - r, h / 2 - r, 0], [-w / 2 + r, h / 2 - r, Math.PI / 2], [-w / 2 + r, -h / 2 + r, Math.PI]];
  for (const k of corners) for (let i = 0; i <= 6; i++) {
    const a = k[2] + (Math.PI / 2) * i / 6;
    const x = k[0] + r * Math.cos(a), y = k[1] + r * Math.sin(a);
    pts.push([cx + x * c - y * s, cy + x * s + y * c]);
  }
  return pts;
}
function draw(time) {
  if (!S) S = build();
  const u = L.clamp((time - P.t0) / (P.tc - P.t0));
  const e = L.p2i(u);
  const s = Math.exp(Math.log(S.s1) * Math.pow(u, 1.7));
  const cx = L.lerp(S.c0.x, W / 2, L.smooth(0, 1, u)), cy = L.lerp(S.c0.y, H / 2, L.smooth(0, 1, u));
  const rot = S.rot0 * (1 - e) * Math.PI / 180;
  if (S.item && S.item.el) L.set(S.item.el, "visibility", "hidden");
  // the element itself (a copy of the outgoing frame cut to its shape) grows; its face fades to a window on the next beat
  const face = 1 - (S.mask ? L.smooth(0.0, 0.3, u) : L.smooth(0.08, 0.5, u));
  S.holder.style.opacity = face.toFixed(3);
  S.holder.style.transform = "translate(" + cx.toFixed(2) + "px," + cy.toFixed(2) + "px) rotate(" + (rot * 180 / Math.PI).toFixed(3) + "deg) scale(" + s.toFixed(5) + ") translate(" + (-S.c0.x).toFixed(2) + "px," + (-S.c0.y).toFixed(2) + "px)";
  if (time >= P.tc) {
    for (const e2 of INN) { L.set(e2, "clip-path", "none"); L.set(e2, "mask-image", "none"); }
    L.hide(OUT);
    S.holder.style.opacity = "0"; S.rim.style.opacity = "0";
    const v = L.clamp((time - P.tc) / Math.max(FR, P.t1 - P.tc));
    for (const e2 of INN) { L.set(e2, "transform-origin", "50% 50%"); L.set(e2, "transform", "scale(" + L.lerp(1.035, 1, L.p2o(v)).toFixed(4) + ")"); }
    return;
  }
  if (S.mask) {
    const m = S.mask;
    const mx = cx - s * (S.c0.x - m.x), my = cy - s * (S.c0.y - m.y);
    for (const e2 of INN) {
      for (const p of ["mask-image"]) L.set(e2, p, "url(" + m.url + ")");
      for (const p of ["mask-size"]) L.set(e2, p, (m.w * s).toFixed(2) + "px " + (m.h * s).toFixed(2) + "px");
      for (const p of ["mask-position"]) L.set(e2, p, mx.toFixed(2) + "px " + my.toFixed(2) + "px");
      for (const p of ["mask-repeat"]) L.set(e2, p, "no-repeat");
    }
    for (const e1 of OUT) {
      L.set(e1, "mask-image", "url(" + m.url + "), linear-gradient(#000, #000)");
      L.set(e1, "mask-size", (m.w * s).toFixed(2) + "px " + (m.h * s).toFixed(2) + "px, 100% 100%");
      L.set(e1, "mask-position", mx.toFixed(2) + "px " + my.toFixed(2) + "px, 0 0");
      L.set(e1, "mask-repeat", "no-repeat");
      L.set(e1, "mask-composite", "exclude");
    }
  } else {
    const g = S.geo;
    const pp = rrPoly(cx, cy, g.w * s, g.h * s, g.r * s, rot);
    const poly = pp.map(q => q[0].toFixed(1) + "px " + q[1].toFixed(1) + "px").join(",");
    const polyPath = "M" + pp.map(q => q[0].toFixed(1) + " " + q[1].toFixed(1)).join("L") + "Z";
    for (const e2 of INN) L.set(e2, "clip-path", "polygon(" + poly + ")");
    for (const e1 of OUT) L.set(e1, "clip-path", 'path(evenodd, "M0 0H' + W + 'V' + H + 'H0Z' + polyPath + '")');
    const rim = S.rim;
    rim.style.opacity = (1 - L.smooth(0.7, 1, u)).toFixed(3);
    rim.style.left = (cx - g.w * s / 2).toFixed(1) + "px"; rim.style.top = (cy - g.h * s / 2).toFixed(1) + "px";
    rim.style.width = (g.w * s).toFixed(1) + "px"; rim.style.height = (g.h * s).toFixed(1) + "px";
    rim.style.borderRadius = (g.r * s).toFixed(1) + "px";
    rim.style.transform = "rotate(" + (rot * 180 / Math.PI).toFixed(3) + "deg)";
    rim.style.boxShadow = "0 " + (20 + 30 * e).toFixed(0) + "px " + (50 + 60 * e).toFixed(0) + "px rgba(0,0,0," + (0.22 + 0.2 * e).toFixed(3) + "), 0 0 0 " + Math.max(2, 3 * Math.sqrt(s)).toFixed(1) + "px rgba(255,255,255,.55)";
  }
}
function reset() {
  resetAll();
  if (S) { if (S.item && S.item.el) L.back(S.item.el); box.innerHTML = ""; S = null; }
}
"""

# ------------------------------------------------------------------------------------------------ slice_shuffle
JS_SLICE = r"""
function build() {
  const st = { strips: [] };
  const vert = P.portrait;                 // 9:16: vertical strips that slide up / down; 16:9: horizontal strips that slide sideways
  const n = vert ? 6 : 7;                  // strips ≥ 154 px (16:9) / 180 px (9:16): readable at phone size
  const rnd = L.rng(P.seed);
  const span = P.t1 - P.t0;
  const ns = "http://www.w3.org/2000/svg";
  const defs = document.createElementNS(ns, "svg");
  defs.setAttribute("width", "0"); defs.setAttribute("height", "0"); defs.style.position = "absolute";
  box.appendChild(defs);
  const gIn = L.ground(INN), gOut = L.ground(OUT);
  for (let i = 0; i < n; i++) {
    const a0 = Math.round((vert ? W : H) * i / n), a1 = Math.round((vert ? W : H) * (i + 1) / n);
    const r = vert ? { x: a0, y: 0, w: a1 - a0, h: H } : { x: 0, y: a0, w: W, h: a1 - a0 };
    const dir = (i % 2 ? 1 : -1) * (rnd() < 0.18 ? -1 : 1);
    // each strip its own speed; neighbours overlap their moves by 2–3 frames so the picture shears as it travels
    const len = span * (0.5 + 0.22 * rnd());
    // the strips pass their fastest point at different moments (a cascade across the frame, 2–3 frames apart for
    // neighbours), so some of the picture is always readable
    const order = (i * 5) % n;
    const mid = P.tc + (order - (n - 1) / 2) * 2.5 * FR + (rnd() - 0.5) * FR;
    let s0 = mid - len / 2;
    s0 = Math.max(P.t0, Math.min(s0, P.t1 - FR - len));
    const el = document.createElement("div");
    el.className = "t5-tile";
    el.style.cssText = "left:" + r.x + "px;top:" + r.y + "px;width:" + r.w + "px;height:" + r.h + "px;";
    const f = document.createElementNS(ns, "filter");
    const fid = P.cid + "_mb" + i;
    f.setAttribute("id", fid); f.setAttribute("x", "-20%"); f.setAttribute("y", "-20%"); f.setAttribute("width", "140%"); f.setAttribute("height", "140%");
    const gb = document.createElementNS(ns, "feGaussianBlur");
    gb.setAttribute("stdDeviation", "0 0");
    f.appendChild(gb); defs.appendChild(f);
    const inner = document.createElement("div");
    inner.className = "t5-abs";
    inner.style.width = W + "px"; inner.style.height = H + "px";
    const so = L.snap(OUT), si = L.snap(INN);
    const po = document.createElement("div"); po.className = "t5-abs"; po.style.cssText = "width:" + W + "px;height:" + H + "px;background:" + gOut;
    const pi = document.createElement("div"); pi.className = "t5-abs"; pi.style.cssText = "width:" + W + "px;height:" + H + "px;background:" + gIn;
    po.appendChild(so); pi.appendChild(si);
    const seam = document.createElement("i");
    seam.className = "t5-abs";
    seam.style.cssText = vert ? "width:100%;height:60px;" : "width:60px;height:100%;";
    inner.appendChild(po); inner.appendChild(pi); el.appendChild(inner); el.appendChild(seam);
    box.appendChild(el);
    st.strips.push({ r: r, dir: dir, s0: s0, len: len, el: el, po: po, pi: pi, si: si, gb: gb, fid: fid, seam: seam });
  }
  st.vert = vert;
  return st;
}
const EZ = u => L.p3io(u);
function draw(time) {
  if (!S) S = build();
  L.hide(OUT); L.hide(INN);
  const vert = S.vert;
  const full = vert ? H : W;
  for (const s of S.strips) {
    const q = L.clamp((time - s.s0) / s.len);
    const p = EZ(q);
    const q2 = L.clamp((time + FR * 0.5 - s.s0) / s.len), q1 = L.clamp((time - FR * 0.5 - s.s0) / s.len);
    const vel = Math.abs(EZ(q2) - EZ(q1)) * full;           // px per frame
    const off = s.dir * p * full;
    const oo = vert ? { x: -s.r.x, y: -s.r.y + off } : { x: -s.r.x + off, y: -s.r.y };
    const oi = vert ? { x: -s.r.x, y: -s.r.y + off - s.dir * full } : { x: -s.r.x + off - s.dir * full, y: -s.r.y };
    s.po.style.transform = "translate(" + oo.x.toFixed(1) + "px," + oo.y.toFixed(1) + "px)";
    s.pi.style.transform = "translate(" + oi.x.toFixed(1) + "px," + oi.y.toFixed(1) + "px)";
    s.po.style.display = q >= 1 ? "none" : "block";
    s.pi.style.display = q <= 0 ? "none" : "block";
    if (q > 0) L.sync(s.si);
    const blur = Math.min(36, vel * 0.22);
    s.gb.setAttribute("stdDeviation", vert ? "0 " + blur.toFixed(1) : blur.toFixed(1) + " 0");
    const filt = blur > 0.3 ? "url(#" + s.fid + ")" : "none";
    s.po.style.filter = filt; s.pi.style.filter = filt;
    // a soft shadow on the seam between the two pictures inside the strip (the incoming strip slides over)
    const seamAt = (s.dir > 0 ? off : full + off) ;
    const ss = s.seam.style;
    ss.display = q > 0 && q < 1 ? "block" : "none";
    const g = "linear-gradient(" + (vert ? (s.dir > 0 ? "180deg" : "0deg") : (s.dir > 0 ? "90deg" : "270deg")) + ", rgba(0,0,0,.38), rgba(0,0,0,0))";
    ss.background = g;
    if (vert) { ss.top = ((s.dir > 0 ? off : full + off - 60)).toFixed(1) + "px"; ss.left = "0px"; }
    else { ss.left = ((s.dir > 0 ? off : full + off - 60)).toFixed(1) + "px"; ss.top = "0px"; }
  }
}
function reset() {
  resetAll();
  if (S) { box.innerHTML = ""; S = null; }
}
"""

# ------------------------------------------------------------------------------------------------ page_peel
JS_PEEL = r"""
function clipHalf(poly, nx, ny, c, keepLess) {
  // Sutherland–Hodgman: keep the part of poly where (p·n - c) <= 0 (keepLess) or >= 0
  const out = [];
  const f = p => (p[0] * nx + p[1] * ny - c) * (keepLess ? 1 : -1);
  for (let i = 0; i < poly.length; i++) {
    const a = poly[i], b = poly[(i + 1) % poly.length];
    const fa = f(a), fb = f(b);
    if (fa <= 0) out.push(a);
    if ((fa <= 0) !== (fb <= 0)) { const u = fa / (fa - fb); out.push([a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u]); }
  }
  return out;
}
function densify(poly, step) {
  const out = [];
  for (let i = 0; i < poly.length; i++) {
    const a = poly[i], b = poly[(i + 1) % poly.length];
    const n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / step));
    for (let k = 0; k < n; k++) out.push([a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n]);
  }
  return out;
}
function build() {
  const st = {};
  const hero = L.texts(OUT, true)[0];
  const hc = hero ? { x: hero.b.x + hero.b.w / 2, y: hero.b.y + hero.b.h / 2 } : { x: W / 2, y: H / 2 };
  // peel from the corner farthest from the headline, so the headline is the last thing to go
  const corners = [[0, 0], [W, 0], [W, H], [0, H]];
  let ci = 2, bd = -1;
  for (let i = 0; i < 4; i++) { const d = Math.hypot(corners[i][0] - hc.x, corners[i][1] - hc.y); if (d > bd + 1) { bd = d; ci = i; } }
  const C = corners[ci], O = corners[(ci + 2) % 4];
  let nx = C[0] - O[0], ny = C[1] - O[1];
  const nl = Math.hypot(nx, ny); nx /= nl; ny /= nl;
  const tw = 0.12 * (ci % 2 ? 1 : -1);                 // a slight twist: the fold is not a perfect diagonal
  const cx = nx * Math.cos(tw) - ny * Math.sin(tw), cy = nx * Math.sin(tw) + ny * Math.cos(tw);
  st.n = [cx, cy];
  st.C = C;
  st.R = Math.max(160, Math.round(Math.min(W, H) * 0.15));     // the curl reads at phone size
  let far = 0;
  for (const p of corners) far = Math.max(far, (C[0] - p[0]) * cx + (C[1] - p[1]) * cy);
  st.Lmax = far + Math.PI * st.R + 40;
  // the back of the sheet: the lightest colour the style owns (like the paper of paper_tear)
  const cs = getComputedStyle(box);
  let paper = "#fbfaf6", bl = -1;
  for (const k of ["--card", "--bg", "--fg", "--paper"]) { const v = cs.getPropertyValue(k).trim(); if (v && L.rgba(v)[3] > 0.5) { const l = L.lum(v); if (l > bl) { bl = l; paper = v; } } }
  st.paper = paper;
  const ns = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(ns, "svg");
  svg.setAttribute("class", "t5-svg"); svg.setAttribute("width", W); svg.setAttribute("height", H); svg.setAttribute("viewBox", "0 0 " + W + " " + H);
  svg.innerHTML = '<defs><linearGradient id="' + P.cid + '_g" gradientUnits="userSpaceOnUse"></linearGradient>' +
    '<linearGradient id="' + P.cid + '_s" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#000" stop-opacity=".42"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient>' +
    '<filter id="' + P.cid + '_f" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="0" stdDeviation="14" flood-color="#000" flood-opacity=".38"/></filter></defs>' +
    '<path class="sh" fill="url(#' + P.cid + '_s)"/><path class="bk" filter="url(#' + P.cid + '_f)" fill="url(#' + P.cid + '_g)"/>';
  box.appendChild(svg);
  st.svg = svg; st.grad = svg.querySelector("linearGradient"); st.shadow = svg.querySelector(".sh"); st.back = svg.querySelector(".bk");
  st.sgrad = svg.querySelectorAll("linearGradient")[1];
  const p = L.rgba(paper);
  const dark = c => L.css([p[0] * c, p[1] * c, p[2] * c, 1]);
  const lite = c => L.css([p[0] + (255 - p[0]) * c, p[1] + (255 - p[1]) * c, p[2] + (255 - p[2]) * c, 1]);
  st.grad.innerHTML = '<stop offset="0" stop-color="' + dark(0.72) + '"/><stop offset="0.1" stop-color="' + lite(0.55) + '"/>' +
    '<stop offset="0.22" stop-color="' + lite(0.15) + '"/><stop offset="0.5" stop-color="' + dark(0.86) + '"/><stop offset="0.62" stop-color="' + dark(0.95) + '"/><stop offset="1" stop-color="' + paper + '"/>';
  return st;
}
const PTS = (poly) => poly.map(q => q[0].toFixed(1) + "px " + q[1].toFixed(1) + "px").join(",");
const SVGD = (poly) => poly.length ? "M" + poly.map(q => q[0].toFixed(1) + " " + q[1].toFixed(1)).join("L") + "Z" : "";
function draw(time) {
  if (!S) S = build();
  L.raise(OUT, INN);
  if (OUT.length) L.set(OUT[0], "background-color", S.ground || (S.ground = L.ground(OUT)));
  const u = L.p2io(L.clamp((time - P.t0) / (P.t1 - P.t0)));
  const sp = u * S.Lmax;
  const n = S.n, C = S.C, R = S.R;
  // d(P) = (P - C)·n + sp: > 0 is lifted off the page. Fold line: d = 0
  const c0 = C[0] * n[0] + C[1] * n[1] - sp;
  const rect = [[0, 0], [W, 0], [W, H], [0, H]];
  const flat = clipHalf(rect, n[0], n[1], c0, true);
  for (const e of OUT) L.set(e, "clip-path", flat.length >= 3 ? "polygon(" + PTS(flat) + ")" : "inset(100% 0 0 0)");
  // the curled back: every lifted point at depth d ≥ πR/2 maps onto the cylinder (n' = R sin(d/R)) and past it, flat
  // and mirrored (n' = -(d - πR)); seen from above only the outside of the sheet shows
  let lifted = clipHalf(rect, n[0], n[1], c0 + Math.PI * R / 2, false);
  lifted = densify(lifted, 14);
  const back = [];
  for (const q of lifted) {
    const d = q[0] * n[0] + q[1] * n[1] - c0;
    const np = d <= Math.PI * R ? R * Math.sin(d / R) : -(d - Math.PI * R);
    back.push([q[0] + n[0] * (np - d), q[1] + n[1] * (np - d)]);
  }
  S.back.setAttribute("d", back.length >= 3 ? SVGD(back) : "");
  // the gradient runs along n: light catches the top of the curl, the far side darkens, then the flat back
  const fx = C[0] - n[0] * sp, fy = C[1] - n[1] * sp;            // a point on the fold line
  const g = S.grad;
  g.setAttribute("x1", (fx + n[0] * R).toFixed(1)); g.setAttribute("y1", (fy + n[1] * R).toFixed(1));
  g.setAttribute("x2", (fx - n[0] * R * 4).toFixed(1)); g.setAttribute("y2", (fy - n[1] * R * 4).toFixed(1));
  // the curl's shadow on the scene underneath, just beyond the top of the curl
  const band = clipHalf(clipHalf(rect, n[0], n[1], c0 + R, false), n[0], n[1], c0 + R + 110, true);
  const lift = Math.min(1, sp / (R * 4));
  S.shadow.setAttribute("d", band.length >= 3 ? SVGD(band) : "");
  S.sgrad.setAttribute("x1", (fx + n[0] * R).toFixed(1)); S.sgrad.setAttribute("y1", (fy + n[1] * R).toFixed(1));
  S.sgrad.setAttribute("x2", (fx + n[0] * (R + 110)).toFixed(1)); S.sgrad.setAttribute("y2", (fy + n[1] * (R + 110)).toFixed(1));
  S.shadow.setAttribute("opacity", lift.toFixed(3));
  S.svg.style.display = "block";
}
function reset() { resetAll(); if (S) S.svg.style.display = "none"; }
"""

# ------------------------------------------------------------------------------------------------ liquid_mask
JS_LIQUID = r"""
function build() {
  const st = {};
  const k = 2;                                           // the field is computed at half resolution
  st.w = Math.ceil(W / k); st.h = Math.ceil(H / k); st.k = k;
  const mk = document.createElement("canvas"); mk.width = st.w; mk.height = st.h;
  const ov = document.createElement("canvas"); ov.width = st.w; ov.height = st.h; ov.className = "t5-cv";
  box.appendChild(ov);
  st.mk = mk; st.ov = ov;
  st.mx = mk.getContext("2d"); st.ox = ov.getContext("2d");
  st.mi = st.mx.createImageData(st.w, st.h); st.oi = st.ox.createImageData(st.w, st.h);
  const nk = document.createElement("canvas"); nk.width = st.w; nk.height = st.h;
  st.nk = nk; st.nx = nk.getContext("2d"); st.ni = st.nx.createImageData(st.w, st.h);
  const d = { left: [-1, 0], right: [1, 0], up: [0, -1], down: [0, 1] }[P.dir] || [1, 0];
  st.d = d;
  st.span = Math.abs(d[0]) * W + Math.abs(d[1]) * H;
  st.bspan = Math.abs(d[0]) * H + Math.abs(d[1]) * W;
  st.o = [d[0] < 0 ? W : 0, d[1] < 0 ? H : 0];
  const rnd = L.rng(P.seed);
  st.blobs = [];
  const K = 7;
  for (let i = 0; i < K; i++) st.blobs.push({ b: (i + 0.2 + 0.6 * rnd()) / K * st.bspan, lead: (0.05 + 0.13 * rnd()) * st.span,
                                           r: (0.05 + 0.04 * rnd()) * Math.min(W, H), ph: rnd() * 6.28 });
  st.ph = [rnd() * 6.28, rnd() * 6.28, rnd() * 6.28];
  return st;
}
function draw(time) {
  if (!S) S = build();
  const u = L.clamp((time - P.t0) / (P.t1 - P.t0));
  const e = L.p2io(u);
  const span = S.span, bs = S.bspan, k = S.k;
  const s = L.lerp(-0.22, 1.22, e) * span;              // the front's mean position along the sweep
  const wf = 0.028 * span;
  const A1 = 0.07 * span, A2 = 0.025 * span;
  const w = S.w, h = S.h, d = S.d, o = S.o;
  const md = S.mi.data, od = S.oi.data, nd = S.ni.data;
  const tt = time * 3.2;
  const fr = new Float32Array(Math.max(w, h) + 2);
  const bl = S.blobs.map(b => ({ b: b.b, a: s + b.lead * Math.pow(1 - e, 0.8) + 0.02 * span * Math.sin(tt + b.ph), r2: b.r * b.r * (0.6 + 0.4 * Math.sin(Math.PI * u)) }));
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      const X0 = x * k, Y0 = y * k;
      const a = (X0 - o[0]) * d[0] + (Y0 - o[1]) * d[1];      // along the sweep
      const b = d[0] !== 0 ? Y0 : X0;                           // across it
      const front = s + A1 * Math.sin(b / bs * 6.2 + S.ph[0] + tt * 0.6) + A2 * Math.sin(b / bs * 15.0 + S.ph[1] - tt);
      let F = Math.exp(Math.min(30, (front - a) / wf));
      for (const q of bl) {
        const da = a - q.a, db = b - q.b;
        F += q.r2 / (da * da + db * db + 1);
      }
      const i = (y * w + x) * 4;
      const al = L.smooth(0.93, 1.07, F);
      md[i] = md[i + 1] = md[i + 2] = 255; md[i + 3] = al * 255;
      nd[i] = nd[i + 1] = nd[i + 2] = 255; nd[i + 3] = (1 - al) * 255;
      // a thin bright rim just inside the edge, a soft meniscus shadow just outside it
      const rim = Math.max(0, 1 - Math.abs(F - 1.12) / 0.12) * al;
      const sh = Math.max(0, 1 - Math.abs(F - 0.82) / 0.18) * (1 - al);
      if (rim > sh) { od[i] = od[i + 1] = od[i + 2] = 255; od[i + 3] = rim * 190; }
      else { od[i] = od[i + 1] = od[i + 2] = 0; od[i + 3] = sh * 70; }
    }
  }
  S.mx.putImageData(S.mi, 0, 0);
  S.ox.putImageData(S.oi, 0, 0);
  S.nx.putImageData(S.ni, 0, 0);
  // the outgoing scene gets the inverse matte, so it never shows through the incoming scene's own transparent ground
  const inv = "url(" + S.nk.toDataURL("image/png") + ")";
  for (const el of OUT) {
    L.set(el, "mask-image", inv); L.set(el, "mask-size", W + "px " + H + "px"); L.set(el, "mask-repeat", "no-repeat");
  }
  const url = "url(" + S.mk.toDataURL("image/png") + ")";
  for (const el of INN) {
    for (const p of ["mask-image"]) L.set(el, p, url);
    for (const p of ["mask-size"]) L.set(el, p, W + "px " + H + "px");
    for (const p of ["mask-repeat"]) L.set(el, p, "no-repeat");
  }
  S.ov.style.display = "block";
}
function reset() { resetAll(); if (S) S.ov.style.display = "none"; }
"""

# ------------------------------------------------------------------------------------------------ focus_pull
JS_FOCUS = r"""
function sources(list, live) {
  // coloured things on a scene, as (box, colour): text in its colour, painted boxes, SVG shapes, picture samples
  const out = [];
  for (const s of list) {
    for (const el of s.querySelectorAll("*")) {
      if (L.skip(el)) continue;
      if (live && L.alpha(el) < 0.5) continue;
      const cs = getComputedStyle(el);
      if (cs.display === "none") continue;
      const b = live ? L.rect(el) : L.settled(el);
      if (b.w < 4 || b.h < 4 || b.x > W || b.y > H || b.x + b.w < 0 || b.y + b.h < 0) continue;
      if (b.w > W * 0.9 && b.h > H * 0.9) continue;
      const tag = el.tagName.toLowerCase();
      if (tag === "img") {
        try {
          const cv = document.createElement("canvas"); cv.width = 3; cv.height = 3;
          const x = cv.getContext("2d", { willReadFrequently: true }); x.drawImage(el, 0, 0, 3, 3);
          const d = x.getImageData(0, 0, 3, 3).data;
          for (let j = 0; j < 9; j++) out.push({ b: { x: b.x + (j % 3) * b.w / 3, y: b.y + Math.floor(j / 3) * b.h / 3, w: b.w / 3, h: b.h / 3 },
                                                col: "rgba(" + d[j * 4] + "," + d[j * 4 + 1] + "," + d[j * 4 + 2] + ",1)", w: 1.4 });
        } catch (e) {}
        continue;
      }
      if (el instanceof SVGElement) {
        if (["circle", "rect", "path", "ellipse", "polygon", "line", "polyline"].indexOf(tag) < 0) continue;
        const c = cs.fill !== "none" && L.painted(cs.fill) ? cs.fill : (cs.stroke !== "none" ? cs.stroke : null);
        if (c && L.painted(c)) out.push({ b: b, col: c, w: 1 });
        continue;
      }
      if (L.painted(cs.backgroundColor)) out.push({ b: b, col: cs.backgroundColor, w: 1 });
      if (L.ownText(el)) out.push({ b: b, col: cs.color, w: 1.6 });
    }
  }
  return out;
}
function discsFrom(src, rnd, n) {
  const tot = src.reduce((a, s) => a + s.b.w * s.b.h * s.w, 0) || 1;
  const out = [];
  for (const s of src) {
    const m = Math.max(1, Math.round(n * s.b.w * s.b.h * s.w / tot));
    for (let i = 0; i < m && out.length < n * 1.5; i++) out.push({ x: s.b.x + rnd() * s.b.w, y: s.b.y + rnd() * s.b.h, col: s.col });
  }
  while (out.length < 8) out.push({ x: W * rnd(), y: H * rnd(), col: "rgba(255,255,255,1)" });
  return out;
}
function build() {
  const st = {};
  const rnd = L.rng(P.seed);
  const n = P.portrait ? 46 : 54;
  const A = discsFrom(sources(OUT, true), rnd, n), B = discsFrom(sources(INN, false), rnd, n);
  A.sort((p, q) => p.x - q.x); B.sort((p, q) => p.x - q.x);
  const N = Math.min(80, Math.max(A.length, B.length));
  st.d = [];
  for (let i = 0; i < N; i++) {
    const a = A[Math.floor(i * A.length / N)], b = B[Math.floor(i * B.length / N)];
    st.d.push({ a: a, b: b, r: Math.min(102, Math.min(W, H) * (0.034 + 0.06 * rnd())), j: rnd() });   // 60–220 px discs at the peak
  }
  const cv = document.createElement("canvas"); cv.width = W; cv.height = H; cv.className = "t5-cv";
  box.appendChild(cv);
  st.cv = cv; st.x = cv.getContext("2d");
  st.dark = L.lum(L.ground(OUT)) < 0.35;
  return st;
}
function draw(time) {
  if (!S) S = build();
  const tc = P.tc;
  // blur stays readable (≤ 5 px) until 2 frames before the cut and from 2 frames after it: the unreadable stretch is 4 frames
  let bo, bi;
  if (time < tc - 2 * FR) bo = 5 * L.p2i(L.clamp((time - P.t0) / Math.max(FR, tc - 2 * FR - P.t0)));
  else bo = L.lerp(5, 28, L.clamp((time - (tc - 2 * FR)) / (2 * FR)));
  if (time < tc) bi = 28;
  else if (time < tc + 2 * FR) bi = L.lerp(28, 5, (time - tc) / (2 * FR));
  else bi = 5 * (1 - L.p2o(L.clamp((time - tc - 2 * FR) / Math.max(FR, P.t1 - tc - 2 * FR))));
  const x = L.clamp((time - (tc - 2 * FR)) / (2 * FR));   // the incoming scene is fully up (blurred) on the cut frame
  const ou = L.clamp((time - P.t0) / (P.t1 - P.t0));
  for (const e of OUT) { L.set(e, "filter", "blur(" + bo.toFixed(2) + "px)"); L.set(e, "opacity", (1 - x).toFixed(3));
                          L.set(e, "transform-origin", "50% 50%"); L.set(e, "transform", "scale(" + (1 + 0.035 * ou).toFixed(4) + ")"); }
  for (const e of INN) { L.set(e, "filter", "blur(" + bi.toFixed(2) + "px)"); L.set(e, "opacity", x.toFixed(3));
                          L.set(e, "transform-origin", "50% 50%"); L.set(e, "transform", "scale(" + (1.035 - 0.035 * ou).toFixed(4) + ")"); }
  // bokeh: discs bloom out of the outgoing colours, drift to where the incoming colours are, and shrink into focus
  const c = S.x;
  c.clearRect(0, 0, W, H);
  c.globalCompositeOperation = S.dark ? "screen" : "source-over";
  const up = L.p2o(L.clamp((time - P.t0) / (tc - P.t0)));
  const down = 1 - L.p2i(L.clamp((time - tc) / (P.t1 - tc)));
  const bell = time < tc ? up : down;
  const mv = L.smooth(tc - 0.45 * (tc - P.t0), tc + 0.55 * (P.t1 - tc), time);
  for (const q of S.d) {
    const r = q.r * (0.25 + 0.75 * bell) * (0.85 + 0.3 * Math.sin(q.j * 6.28 + time * 2));
    if (r < 0.5 || bell < 0.02) continue;
    const px = L.lerp(q.a.x, q.b.x, mv), py = L.lerp(q.a.y, q.b.y, mv);
    const col = L.rgba(L.mix(q.a.col, q.b.col, mv));
    const al = (S.dark ? 0.55 : 0.4) * bell;
    const g = c.createRadialGradient(px, py, 0, px, py, r);
    g.addColorStop(0, L.css([col[0], col[1], col[2], al * 0.5]));
    g.addColorStop(0.78, L.css([col[0], col[1], col[2], al * 0.62]));
    g.addColorStop(0.92, L.css([col[0], col[1], col[2], al]));
    g.addColorStop(1, L.css([col[0], col[1], col[2], 0]));
    c.fillStyle = g;
    c.beginPath(); c.arc(px, py, r, 0, Math.PI * 2); c.fill();
  }
  S.cv.style.display = "block";
}
function reset() { resetAll(); if (S) S.cv.style.display = "none"; }
"""


# ------------------------------------------------------------------------------------------------ python side
RX = re.compile(r'<(\w+) id="([^"]+)" class="clip ([^"]*)" data-start="([\d.]+)" data-duration="([\d.]+)"')


def _layers(X, t):
    """(outgoing, incoming): every clip that ends / starts at the cut (the scene, plus layers built with the same window),
    as [index in X.els, id, start, duration]."""
    outs, ins = [], []
    for i, el in enumerate(X.els):
        m = RX.match(el)
        if not m:
            continue
        cls = m.group(3).split()
        if any(c.startswith("tr") or c in ("cap", "mascot") for c in cls):
            continue
        st, du = float(m.group(4)), float(m.group(5))
        if abs(st + du - t) < 0.03 and du > 0.1:
            outs.append([i, m.group(2), st, du])
        if abs(st - t) < 0.03 and du > 0.1:
            ins.append([i, m.group(2), st, du])
    return outs, ins


def _retime(X, i, start, dur):
    X.els[i] = re.sub(r'data-start="[\d.]+" data-duration="[\d.]+"', f'data-start="{start:.3f}" data-duration="{max(dur, 0.05):.3f}"', X.els[i], count=1)


def _scr(X, cid):
    tag = f'id="{cid}_scr"'
    for el in X.els:
        if tag in el:
            return f"{cid}_scr"
    return None


def _dur(X, kind, nb, dflt):
    raw = nb.get("tr_dur")
    if raw is None:
        return dflt
    try:
        v = float(raw)
    except (TypeError, ValueError):
        raise SystemExit(f"转场 {kind}：tr_dur 要写秒数（0.3–1.2），现在是 {raw!r}")
    if not 0.3 <= v <= 1.2:
        raise SystemExit(f"转场 {kind}：tr_dur = {v} 超出范围，写 0.3–1.2 秒（默认 {dflt}）")
    return v


def _prep(X, t, kind, dflt, pre, extend_out=True, hold=0.0):
    """time the window around the cut, clear of both beats' word cues, and let the two scenes overlap inside it.
    Returns the parameters for the page script, or None when there is nothing to join (first beat, world styles)."""
    nb = T2._beat(X, 0)
    dur = _dur(X, kind, nb, dflt)
    fps = float(X.fps)
    fr = 1.0 / fps
    outs, ins = _layers(X, t)
    if not outs or not ins:
        return None
    a, b = dur * pre, dur * (1 - pre)
    p_start = min(o[2] for o in outs)
    n_end = max(o[2] + o[3] for o in ins)
    a = min(a, 0.45 * (t - p_start))
    b = min(b, 0.45 * (n_end - t))
    marks = getattr(X, "cue_marks_by_beat", None) or []
    in_m = marks[-1][1] if marks else []
    pr_m = marks[-2][1] if len(marks) > 1 else []
    later = [c for c in in_m if c > t + 1e-3]
    if later:
        b = min(b, max(3 * fr, min(later) - t - 2 * fr))       # the incoming beat's cue word is never under the transition
    earlier = [c for c in pr_m if c < t - 1e-3]
    if earlier:
        a = min(a, max(3 * fr, t - max(earlier) - 0.4))        # the outgoing beat's last cue gets 0.4 s on screen
    a = max(3 * fr, round(a * fps) / fps)
    b = max(3 * fr, round(b * fps) / fps)
    t0, t1 = t - a, t + b
    hold_end = t1 + hold
    for i, cid, st, du in ins:
        _retime(X, i, t0, st + du - t0)
    if extend_out:
        for i, cid, st, du in outs:
            _retime(X, i, st, t1 - st)
    out_ids = [o[1] for o in outs]
    in_ids = [o[1] for o in ins]
    for cid in list(out_ids):
        s = _scr(X, cid)
        if s:
            out_ids.append(s)
            if extend_out:
                X.tw(f'tl.set("#{s}", {{visibility:"visible"}}, {t:.3f});')
                X.tw(f'tl.set("#{s}", {{visibility:"hidden"}}, {t1:.3f});')
    for cid in list(in_ids):
        s = _scr(X, cid)
        if s:
            in_ids.append(s)
            X.tw(f'tl.set("#{s}", {{visibility:"visible"}}, {t0:.3f});')
    seed = sum(ord(c) for c in kind) * 131 + int(t * 1000)
    tcue = min(later) if later else n_end
    tentr = t + min(1.6, 0.45 * (n_end - t))
    tpre = max(t1 + fr, min(tcue - 2 * fr, tentr + 1.2))
    return {"kind": kind, "t0": round(t0, 4), "tc": round(t, 4), "t1": round(hold_end, 4), "tm": round(t1, 4),
            "W": X.W, "H": X.H, "fps": fps, "portrait": bool(X.portrait), "out": out_ids, "inn": in_ids, "seed": seed,
            "tin": round(t, 4), "tcue": round(tcue, 4), "tpre": round(tpre, 4), "tentr": round(tentr, 4)}


def _emit(X, P, body, cls):
    X.css("tr5", CSS)
    cid = X.uid("tr5")
    P["cid"] = cid
    X.clip(cid, P["t0"], P["t1"] - P["t0"] + 0.04, "", f"tr5 tr5-{cls}", Z)
    X.tw(LIB + PRE.replace("__P__", json.dumps(P, ensure_ascii=False)) + body + POST)


def _run(X, t, kind, dflt, pre, body, sfx, extend_out=True, hold=0.0, extra=None):
    P = _prep(X, t, kind, dflt, pre, extend_out, hold)
    if P is None:
        return
    if extra:
        P.update(extra)
    _emit(X, P, body, kind)
    role, vol = sfx
    X.sfx(t, role, vol, at="hit")         # the transition's sound peaks on the cut itself
    return P


def through_glyph(X, t):
    """穿字而过 Through Glyph: the camera pushes into the enclosed hole of a letter / digit / glyph of the outgoing
    headline (the one whose hole holds the biggest frame-shaped window) until the hole fills the frame — and the hole
    was the incoming scene all along. No glyph with a hole: a round hole at the headline."""
    _run(X, t, "through_glyph", 0.7, 0.62, JS_GLYPH, ("whoosh", None))


def chart_morph(X, t):
    """图形变形 Chart Morph: the outgoing beat's main shape (ring, bars, card, number block) lifts off while the rest
    fades, then morphs point by point into the incoming beat's main shape (a ring splits into bars, a bar unrolls into a
    card), keeping its old colour until late, and hands over to the real shape once that is fully built."""
    nb = T2._beat(X, 0)
    _run(X, t, "chart_morph", 0.65, 0.32, JS_MORPH, ("whoosh_soft", None), extend_out=False, hold=0.8,
         extra={"anchor": nb.get("tr_anchor")})


def grid_flip(X, t):
    """翻牌墙 Grid Flip: the frame is cut into tiles (7×4 / 4×7) that flip over in 3D in a wave spreading from the point
    of interest (the outgoing headline), the incoming scene on their backs, each face lit by how it turns."""
    _run(X, t, "grid_flip", 0.8, 0.5, JS_GRID, ("transition", None))


def object_wipe(X, t):
    """借物擦除 Object Wipe: an element already on screen — a card, a picture, else the headline's letters — grows
    across the frame; its body becomes the window (the matte) through which the next beat appears."""
    nb = T2._beat(X, 0)
    _run(X, t, "object_wipe", 0.6, 0.72, JS_OBJ, ("whoosh", None), extra={"anchor": nb.get("tr_anchor")})


def slice_shuffle(X, t):
    """切片错位 Slice Shuffle: strips of the frame (horizontal in 16:9, vertical in 9:16) slide off at their own speeds
    and directions, each carrying its slice of the incoming scene in right behind it, blurred by its own speed."""
    _run(X, t, "slice_shuffle", 0.5, 0.5, JS_SLICE, ("whoosh", None))


def page_peel(X, t):
    """揭页 Page Peel: the outgoing frame peels off a corner like a sticker — the curled back of the sheet lit along the
    curl, its shadow on the page and on the scene beneath — from the corner farthest from the headline."""
    _run(X, t, "page_peel", 0.7, 0.5, JS_PEEL, ("paper", None))


def _motion_dir(X, prev_ids):
    """the direction the outgoing beat last moved in, from its latest from-tween with an x / y offset (a thing that comes
    in from x:+80 moves left); None when there is none."""
    rx = re.compile(r'tl\.from(?:To)?\("#(\w+)[^"]*",\s*\{[^}]*?\b(x|xPercent|y|yPercent)\s*:\s*(-?[\d.]+)')
    found = None
    for line in X.tws:
        for m in rx.finditer(line):
            if m.group(1) not in prev_ids:
                continue
            v = float(m.group(3))
            if abs(v) < (3 if "Percent" in m.group(2) else 12):
                continue
            if m.group(2).startswith("x"):
                found = "left" if v > 0 else "right"
            else:
                found = "up" if v > 0 else "down"
    return found


def liquid_mask(X, t):
    """液态遮罩 Liquid Mask: a viscous front — wobbling, with droplets running ahead and merging into it (a metaball
    field) — sweeps the incoming scene in, a thin highlight on its edge and a soft meniscus shadow outside it. It moves
    the way the outgoing beat last moved ("tr_dir": left / right / up / down overrides)."""
    nb = T2._beat(X, 0)
    d = nb.get("tr_dir")
    if d is not None and d not in DIRS:
        raise SystemExit(f"转场 liquid_mask：tr_dir 只能是 left / right / up / down，现在是 {d!r}")
    if d is None:
        outs, _ = _layers(X, t)
        d = _motion_dir(X, [o[1] for o in outs]) or ("up" if X.portrait else "right")
    _run(X, t, "liquid_mask", 0.6, 0.5, JS_LIQUID, ("whoosh_soft", None), extra={"dir": d})


def focus_pull(X, t):
    """虚焦转场 Focus Pull: the outgoing scene racks out of focus while bokeh discs bloom out of its own colours; the
    discs drift to where the incoming scene's colours are and shrink as it racks into focus. The unreadable stretch is
    4 frames around the cut."""
    _run(X, t, "focus_pull", 0.6, 0.55, JS_FOCUS, ("whoosh_soft", 0.3))


TRS = {"through_glyph": through_glyph, "chart_morph": chart_morph, "grid_flip": grid_flip, "object_wipe": object_wipe,
       "slice_shuffle": slice_shuffle, "page_peel": page_peel, "liquid_mask": liquid_mask, "focus_pull": focus_pull}
FX = {}
