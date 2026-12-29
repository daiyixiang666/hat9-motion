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

from h9 import arrivals, fit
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
.tr5 .t5-snap .__render_frame__ { display:none !important; }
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
        L.tick(tl, tl.time());
      });
    }
  };
  L.enter = function (tl, it, time) {
    // A transition measures and copies the two pages when it first draws. That is always done at its own first moment, so
    // a render that starts (or a preview that jumps) into the middle of it gets the same pictures.
    if (time < it.t0 + 1e-4) return;
    const off = (it.els || []).filter(e => e.dataset.start && e.style.visibility === "hidden");      // a page that is over by now
    const marked = off.filter(e => e.hasAttribute("data-hf-clip-hidden"));
    for (const e of off) { e.style.visibility = "visible"; e.removeAttribute("data-hf-clip-hidden"); }
    tl.totalTime(it.t0, true);
    try { L.on(it.box, it.P); L.moment(it.t0); it.draw(it.t0); } catch (e) { console.error("tr5 " + it.kind + ": " + (e && e.stack || e)); }
    tl.totalTime(time, true);
    for (const e of off) e.style.visibility = "hidden";
    for (const e of marked) e.setAttribute("data-hf-clip-hidden", "");
  };
  L.tick = function (tl, time) {
    const running = it => time >= it.t0 - 1e-6 && time < it.t1 - 1e-6;
    // first take off what is over, then draw: two transitions in a row share a page, and one must not wipe the other's work
    for (const it of L.list) {
      if (running(it) || it.on === false) continue;
      it.on = false;
      try { L.on(it.box, it.P); it.reset(time); } catch (e) { console.error("tr5 reset " + it.kind + ": " + e); }
    }
    for (const it of L.list) {
      if (!running(it)) continue;
      if (!it.on) L.enter(tl, it, time);
      it.on = true;
      try { L.on(it.box, it.P); L.moment(time); it.draw(time); } catch (e) { console.error("tr5 " + it.kind + ": " + (e && e.stack || e)); }
    }
  };
  L.moment = function (time) { L.now = time; L.looks.clear(); };
  // ---- pre-roll: the incoming page stands complete while the transition shows it
  // The entrances themselves are moved, as one block, so that they end at P.arrive. The timeline then holds that state:
  // every frame is right however it is reached. (Holding it from a callback is not enough: the renderer seeks each frame a
  // second time with callbacks off, and the entrances would play again in plain sight.)
  L.preroll = function (tl, P) {
    // right after the page script: the tweens of every beat exist, and no frame has been drawn yet
    Promise.resolve().then(function () { if (P.moves && !P.holds) L.endPush(tl, P); L.arrive(tl, P); });      // a sheet is moved from outside: the page's own push goes on
  };
  // ---- the outgoing page's own slow push (scripts/h9/pacing.py) runs to the end of its beat, on the page itself. A
  // transition that moves the page (P.moves) would write the same property, and the timeline would win on every rendered
  // frame. So the push keeps its exact motion up to the first frame of the transition and stops there; L.push() gives what
  // is left of it, fading out, for the transition's own transform.
  L.MOVES = ["x", "y", "z", "xPercent", "yPercent", "scale", "scaleX", "scaleY", "rotation", "rotationX", "rotationY", "skewX", "skewY", "transform"];
  L.endPush = function (tl, P) {
    const out = L.els(P.out);
    for (const ch of tl.getChildren(false, true, false)) {
      const page = ch.targets();
      if (page.length !== 1 || out.indexOf(page[0]) < 0) continue;
      const it = L.tweenInfo(ch);
      if (!L.MOVES.some(p => it.props.has(p)) || it.length <= 0) continue;
      const run = P.t0 - it.start;
      if (run >= it.length || it.start >= P.t1) continue;                   // over before the transition, or after it
      if (run <= 0.02) { ch.kill(); continue; }                             // it would only start under the transition
      if (ch.vars.keyframes || ch.repeat() !== 0) { ch.timeScale(ch.timeScale() * it.length / run); continue; }
      const part = run / it.length, ease = window.gsap.parseEase(ch.vars.ease || "power1.out");
      ch.vars.ease = u => ease(u * part);
      ch.duration(run);
      ch.invalidate();
    }
  };
  L.push = function (el, u) {
    const g = el._gsap, left = 1 - L.smooth(0, 0.3, u);
    if (!g || !("scaleX" in g) || left <= 0) return { k: 1, x: 0, y: 0 };
    return { k: 1 + (parseFloat(g.scaleX) - 1) * left, x: (parseFloat(g.x) || 0) * left, y: (parseFloat(g.y) || 0) * left };
  };
  L.pushT = function (el, u) {
    const q = L.push(el, u);
    if (q.k === 1 && !q.x && !q.y) return "";
    return " translate(" + q.x.toFixed(2) + "px," + q.y.toFixed(2) + "px) scale(" + q.k.toFixed(5) + ")";
  };
  L.tweenInfo = function (ch) {
    // what a tween (or a nested timeline) works on and which properties it writes
    const parts = ch.getChildren ? ch.getChildren(true, true, false) : [ch];
    const targets = [], props = new Set();
    for (const part of parts) {
      if (!part.targets) continue;
      for (const x of part.targets()) targets.push(x);
      for (const vars of [part.vars, part.vars && part.vars.startAt]) {
        if (!vars) continue;
        for (const name in vars) props.add(name);
        for (const name in (vars.attr || {})) props.add(name);
      }
    }
    for (const name of L.CONTROL) props.delete(name);
    return { ch: ch, start: ch.startTime(), length: ch.totalDuration(), targets: targets, props: props,
             page: targets.filter(x => x && x.nodeType === 1) };
  };
  L.CONTROL = ["duration", "ease", "stagger", "delay", "immediateRender", "startAt", "attr", "onUpdate", "onStart", "onComplete", "overwrite",
               "lazy", "parent", "id", "data", "repeat", "yoyo", "repeatDelay", "runBackwards", "isStart", "isFromStart", "defaults", "paused", "keyframes"];
  L.GROWTH = ["scaleX", "scaleY", "width", "height", "strokeDashoffset", "strokeDasharray", "clipPath", "r"];
  // the pieces of a page's opening, each with its start on the main timeline. A short beat is played faster by
  // scripts/h9/pacing.py: its lines stand in a nested timeline that starts long before the beat, so what counts is the
  // start of each tween inside it. A nested timeline that starts with the beat or later is one piece, like a tween.
  L.pieces = function (tl, P) {
    const out = [];
    for (const ch of tl.getChildren(false, true, true)) {
      const start = ch.startTime();
      if (!ch.getChildren || start >= P.tin - 1e-3) {
        out.push({ ch: ch, start: start, speed: 1 });
        continue;
      }
      const speed = ch.timeScale();
      for (const part of ch.getChildren(false, true, true)) out.push({ ch: part, start: start + part.startTime() / speed, speed: speed });
    }
    return out;
  };
  L.boxed = (x, layers) => !!x.parentElement && x.parentElement.classList.contains("fxo") && layers.indexOf(x.parentElement) >= 0;
  L.arrive = function (tl, P) {
    const inn = L.els(P.inn);
    const word = P.tcue - 2 / P.fps;
    const lim = Math.min(word, P.tentr), last = Math.min(word, P.tlast);
    const longest = Math.min(2.5, 0.6 * (P.tend - P.tin));
    // 1. the opening of the incoming beat: what starts there
    const counts = [], opening = [], beyond = [];
    for (const piece of L.pieces(tl, P)) {
      const ch = piece.ch, start = piece.start;
      if (start >= last - 1e-4 && start < last + 0.3) beyond.push(Object.assign(L.tweenInfo(ch), { start: start }));
      if (start < P.tin - 0.5 || start >= last - 1e-4) continue;           // from the first spoken cue on, everything waits for its word
      const it = L.tweenInfo(ch);
      if (start < P.tin - 1e-3 && !it.page.length) continue;               // just before the cut only what stands on the new page belongs to it
      it.start = start;
      it.length = it.length / piece.speed;
      it.speed = piece.speed;
      if (!it.targets.length) continue;                                    // its selector found nothing
      if (it.page.length && !it.page.some(x => inn.some(e => e === x || e.contains(x)))) continue;
      if (it.length === 0 && it.props.has("visibility") && it.page.some(x => inn.indexOf(x) >= 0 || L.boxed(x, inn))) continue;   // the on / off switch of the page or of the footage under it
      it.end = it.start + it.length;
      it.slow = it.length > longest || !!(ch.repeat && ch.repeat() !== 0);  // drifts, loops, drawings that last the whole beat
      it.count = !it.page.length;                                           // a number that counts, typing, a drawn line
      it.text = it.page.some(x => (x.textContent || "").trim());
      it.grows = !it.count && !it.text && L.GROWTH.some(p => it.props.has(p));
      opening.push(it);
      if (it.count && !it.slow && it.length > 0) counts.push(it);
    }
    // 2. what keeps its own time
    const onWord = it => (P.words || []).some(w => w > it.start + 0.4 * it.length && w < it.end + 2.5 / P.fps);
    const shared = (c, it) => Math.min(c.end, it.end) - Math.max(c.start, it.start);
    const withCount = function (it) {                                       // it shows the same value as the number: a bar, a ring, icons lighting up
      if (it.count || it.text || it.length <= 0) return false;
      if (it.grows) return counts.some(c => shared(c, it) > 0.6 * Math.min(c.length, it.length));
      return counts.some(c => Math.abs(c.start - it.start) < 0.06 && it.length > 0.6 * c.length);
    };
    const kept = [], moving = [], series = [];
    const kin = (x, y) => x.parentElement === y.parentElement || (!!x.classList[0] && x.classList[0] === y.classList[0]);
    const oneSeries = (k, it) => kin(k.page[0], it.page[0]) && Array.from(k.props).some(p => it.props.has(p));
    const same = (a, b) => a.targets.some(x => b.targets.indexOf(x) >= 0) && Array.from(a.props).some(p => b.props.has(p));
    const clash = it => kept.some(k => same(k, it));
    opening.sort((p, q) => p.start - q.start);
    for (const it of opening) {
      let stays = it.slow || onWord(it);                                    // it lands on a spoken word
      if (!P.built) {
        if (it.count) stays = true;                                         // numbers count in the open, with their own ticks
        if (withCount(it) || (it.grows && series.some(k => oneSeries(k, it)))) {      // the later parts of one ring wait for the first
          stays = true;
          if (it.grows) series.push(it);
        }
      }
      if (!stays && clash(it)) stays = true;                                // never overtake an earlier move of the same thing
      if (!stays && it.length === 0 && !it.count && beyond.some(b => b.start - it.start < 0.3 && same(b, it)) && !opening.some(o => o.start > it.start + 1e-3 && same(o, it))) stays = true;
      (stays ? kept : moving).push(it);
    }
    if (moving.length) {
      // a switch that is turned back at once (a flash, an outline shown for two frames) and a move that runs straight into the
      // next one of the same thing (a slam and its settling) are one move: the page never stops in the middle of it
      const about = new Map(), links = [];
      for (const m of moving) {
        for (const x of m.targets) {
          if (!about.has(x)) about.set(x, []);
          about.get(x).push(m);
        }
      }
      for (const m of moving) {
        for (const x of m.targets) {
          const next = about.get(x).find(n => n.start > m.start + 1e-3 && n.start > m.end - 1e-3 && Array.from(n.props).some(p => m.props.has(p)));
          if (!next || next.start - m.end > (m.length > 0 ? 0.04 : 0.3)) continue;
          links.push({ start: m.start, end: next.end });
          if (m.length === 0) m.until = next.start;
          if (next.length === 0) next.closes = true;
          break;
        }
      }
      // 3. the block ends where nothing is half way: the first such moment after the window, so that everything that would
      // start under the transition is done and the rest of the beat plays in the open at its own time. A transition that
      // lands on something of the incoming page (P.built) takes the latest one of the opening instead.
      const still = q => !moving.concat(links).some(m => m.start < q - 1e-3 && m.end > q + 1e-3);
      const quiet = moving.map(m => m.end).filter(q => q <= last && q > P.tin + 0.25 && still(q)).sort((p, q) => p - q);
      const early = quiet.filter(q => q <= lim);
      let poster;
      if (P.built) poster = early.length ? early[early.length - 1] : quiet[0];
      else poster = quiet.find(q => q >= P.tm - 1e-3);
      if (poster === undefined) poster = early.length ? early[early.length - 1] : lim;
      if (P.built) {                                                        // the bars of one chart arrive together: the last one may start late
        const grown = moving.filter(m => m.grows).sort((p, q) => p.start - q.start);
        for (const m of grown) {
          if (m.start >= poster && grown.some(k => k.start < poster && oneSeries(k, m))) poster = m.end;
        }
      }
      const span = poster - P.tin;
      if (span > 0) {
        const k = Math.min(1, P.arrive / span);                             // a cut in the film's first second: faster, never before 0
        for (const m of moving) {
          if (m.start >= poster - 1e-4 && !(m.closes && m.start < poster + 1e-3)) continue;
          if (m.until > poster + 1e-3) continue;                            // on before it, off after it: both keep their time
          const start = Math.max(0, P.arrive - (poster - m.start) * k);
          m.ch.timeScale(m.ch.timeScale() * m.speed / k);
          if (m.speed === 1) m.ch.startTime(start);
          else tl.add(m.ch, start);                                         // out of the nested timeline, at the same speed
        }
      }
    }
    // 4. a number that will count is on screen earlier than its count starts: it shows its first value until then
    const seen = [];
    for (const it of kept) {
      if (!it.count || it.slow || it.length <= 0 || !it.ch.render) continue;
      if (it.targets.some(x => seen.indexOf(x) >= 0)) continue;
      for (const x of it.targets) seen.push(x);
      it.ch.render(0, false, true);
    }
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
  // Beside a presenter (scripts/h9/presenter.py) the graphics own only a part of the frame. A transition between two of their
  // pages plays inside that part: its window (.pz-win) is the frame that everything here is measured in, and what it moves,
  // cuts and copies are the sheets (.pz-hold) on which the two pages stand.
  L.frame = null;
  L.on = function (box, P) {
    const win = box && box.parentElement;
    L.frame = win && win.classList.contains("pz-win") ? win : null;
    L.W = P.W; L.H = P.H; L.P = P;
  };
  L.root = () => L.frame || document.getElementById("root");
  L.sheet = e => e.parentElement && e.parentElement.classList.contains("pz-win") ? e.parentElement : e;      // what lies above or below another page
  L.shrunk = e => e.classList.contains("pz-page");       // a page drawn smaller beside a presenter: that scale is no animation
  L.els = ids => ids.map(id => document.getElementById(id)).filter(Boolean);
  L.k = function () { const r = L.root(); const b = r.getBoundingClientRect(); return (b.width / (r.offsetWidth || b.width || 1)) || 1; };
  L.rr = function (b) { const rb = L.root().getBoundingClientRect(), k = L.k(); return { x: (b.left - rb.left) / k, y: (b.top - rb.top) / k, w: b.width / k, h: b.height / k }; };
  L.rect = el => L.rr(el.getBoundingClientRect());
  // A transition writes over properties of the page for a while. The page's own entrances may still run underneath, and
  // end there: its own value is the one the timeline wrote last, not the one that stood there when the transition began.
  L.orig = function (el, p) {
    const now = el.style.getPropertyValue(p), h = el.__t5 && el.__t5[p];
    return h && now === h.put ? h.own : now;
  };
  L.set = function (el, p, v) {
    const own = L.orig(el, p);
    el.style.setProperty(p, v);
    if (!el.__t5) el.__t5 = {};
    el.__t5[p] = { own: own, put: el.style.getPropertyValue(p) };
  };
  L.back = function (el) {
    const held = el && el.__t5;
    if (!held) return;
    for (const p in held) { const own = L.orig(el, p); if (own) el.style.setProperty(p, own); else el.style.removeProperty(p); }
    // a transform the timeline animates is written again from its own record
    if ("transform" in held && el._gsap && el._gsap.renderTransform) el._gsap.renderTransform(1, el._gsap);
    el.__t5 = null;
  };
  L.raise = function (top, under) {
    // the `top` layers over the `under` layers for the window (z-index from their own inline values, never cumulative)
    let zmax = 0;
    for (const e of under) zmax = Math.max(zmax, parseInt(L.orig(L.sheet(e), "z-index")) || 0);
    const over = Array.from(new Set(top.map(L.sheet)));
    const zs = over.map(e => parseInt(L.orig(e, "z-index")) || 0);
    const zmin = Math.min.apply(null, zs.concat([0]));
    over.forEach((e, i) => L.set(e, "z-index", String(zmax + 1 + zs[i] - zmin)));
  };
  L.depth = e => parseInt(L.orig(e, "z-index")) || 0;
  L.lowest = els => els.reduce((a, b) => L.depth(b) < L.depth(a) ? b : a, els[0]);      // of two at the same height the first one lies below
  L.hide = function (els) { for (const e of els) L.set(e, "clip-path", "inset(100% 0 0 0)"); };
  L.ownText = function (el) { for (const n of el.childNodes) if (n.nodeType === 3 && n.textContent.trim()) return true; return false; };
  L.skip = el => !!el.closest('[data-safe="ignore"], .ctx, script, style, .tr5, .cap, .__render_frame__');
  L.viewBox = function (el) {
    // the part of an element's box that shows through the windows it stands in
    const b = L.rect(el);
    let x0 = b.x, y0 = b.y, x1 = b.x + b.w, y1 = b.y + b.h;
    const root = L.root();
    for (let e = el.parentElement; e && e !== root; e = e.parentElement) {
      const cs = getComputedStyle(e);
      if (cs.overflowX === "visible" && cs.overflowY === "visible") continue;
      const q = L.rect(e);
      x0 = Math.max(x0, q.x); y0 = Math.max(y0, q.y); x1 = Math.min(x1, q.x + q.w); y1 = Math.min(y1, q.y + q.h);
    }
    return { x: x0, y: y0, w: Math.max(0, x1 - x0), h: Math.max(0, y1 - y0) };
  };
  // a rolling number holds ten digits one above the other and shows one
  L.inView = function (el) { const b = L.rect(el), v = L.viewBox(el); return v.w * v.h > 0.35 * b.w * b.h; };
  // what stands round an element's words as an ornament of theirs: the pale digits over and under a rolling number
  L.decor = function (x, el) { const h = x.closest('[aria-hidden="true"][data-safe="ignore"]'); return !!h && h !== el && el.contains(h); };
  L.seen = function (el) {
    // the characters of an element that can be seen
    const walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    let n, words = "";
    while ((n = walk.nextNode())) {
      const own = n.textContent.replace(/[\s\u200b]/g, "");
      if (own && !L.decor(n.parentElement, el) && L.inView(n.parentElement)) words += own;
    }
    return words;
  };
  L.skipType = function (el) {
    if (el.closest('[aria-hidden="true"], [data-layout-ignore], .ctx, script, style, .tr5, .cap')) return true;
    const free = el.closest('[data-safe="ignore"]');
    if (!free) return false;
    // a hero number is let off the safe area check because its line box runs past its ink: it is still the subject of the page
    const words = L.seen(free);
    return !/\d/.test(words) || words.length > 14 || parseFloat(getComputedStyle(el).fontSize) < 0.06 * Math.min(L.W, L.H);
  };
  L.alpha = function (el) {
    let op = 1, e = el;
    const root = L.root();
    while (e && e !== root) {
      const cs = getComputedStyle(e);
      if (cs.display === "none") return 0;
      op *= parseFloat(cs.opacity);
      e = e.parentElement;
    }
    return L.hidden(el) ? 0 : op;
  };
  L.hidden = function (el) {
    // a film clip is always hidden while a film is rendered (its picture lies beside it): what counts is its time and its box
    if (el.tagName !== "VIDEO") return getComputedStyle(el).visibility === "hidden";
    const from = parseFloat(el.dataset.start) || 0, long = parseFloat(el.dataset.duration) || 1e9;
    return L.now < from - 0.02 || L.now >= from + long || getComputedStyle(el.parentElement).visibility === "hidden";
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
    let x = 0, y = 0, k = 1, e = el;
    while (e && e !== root && e.offsetParent !== undefined && !e.classList.contains("pz-win")) {
      if (L.shrunk(e)) { k = new DOMMatrix(getComputedStyle(e).transform).a || 1; x *= k; y *= k; }
      x += e.offsetLeft || 0;
      y += e.offsetTop || 0;
      e = e.offsetParent;
    }
    return { x: x, y: y, w: (el.offsetWidth || 1) * k, h: (el.offsetHeight || 1) * k };
  };
  L.bare = function (el, fn) {
    // run fn with the inline (animated) transforms of el and its ancestors taken off
    const root = L.root(), st = [];
    let e = el;
    while (e && e !== root) {
      if (e.style && e.style.transform && !L.shrunk(e)) { st.push([e, e.style.transform]); e.style.removeProperty("transform"); }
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
      if (e.style && e.style.transform && !L.shrunk(e)) { st.push([e, e.style.transform]); e.style.removeProperty("transform"); }
      e = e.parentElement;
    }
    const r = L.rect(el);
    for (const [x, v] of st) x.style.transform = v;
    return r;
  };
  L.pose = function (el, stop) {
    // how an element is drawn: how much larger than its own size (k) and how far turned (a, radians), by it and by what it stands in (up to `stop`)
    let k = 1, a = 0;
    for (let e = el; e && e !== stop && e.id !== "root"; e = e.parentElement) {
      const m = getComputedStyle(e).transform;
      if (!m || m === "none") continue;
      const v = m.slice(m.indexOf("(") + 1, -1).split(",").map(Number);
      const area = v.length === 6 ? v[0] * v[3] - v[1] * v[2] : v[0] * v[5] - v[1] * v[4];
      k *= Math.sqrt(Math.abs(area)) || 0;
      a += Math.atan2(v[1], v[0]) || 0;
    }
    return { k: k, a: a };
  };
  L.ghost = function (el, ground, stop) {
    // type that is only a pattern in the background (a huge pale figure, a bare outline): the eye does not take it for the subject
    const cs = getComputedStyle(el);
    const paint = el instanceof SVGElement ? cs.fill : cs.color;
    if (/url\(/.test(paint) || cs.webkitBackgroundClip === "text" || cs.backgroundClip === "text") return false;
    if (L.rgba(paint)[3] < 0.3) return true;
    for (let e = el; e && e !== stop; e = e.parentElement) if (L.painted(getComputedStyle(e).backgroundColor)) return false;      // it stands on a card of its own
    const p = L.rgba(paint);
    const seen = L.lum(L.mix(ground, L.css([p[0], p[1], p[2], 1]), p[3] * L.alpha(el))), behind = L.lum(ground);
    return (Math.max(seen, behind) + 0.05) / (Math.min(seen, behind) + 0.05) < 1.5;
  };
  L.texts = function (list, live) {
    // text elements, the largest type first (as drawn right now, for a page that is on screen); background figures come last
    const out = [];
    const ground = live ? L.ground(list) : null;
    for (const s of list) {
      for (const el of s.querySelectorAll("*")) {
        if (!L.ownText(el) || L.skipType(el)) continue;
        if (live && (L.alpha(el) < 0.5 || !L.inView(el))) continue;
        const size = parseFloat(getComputedStyle(el).fontSize) || 0;
        const pose = live ? L.pose(el, s) : { k: 1, a: 0 };
        const fs = size * pose.k;
        const b = live ? L.rect(el) : L.settled(el);
        if (b.w < 2 || b.h < 2 || b.x > L.W || b.y > L.H || b.x + b.w < 0 || b.y + b.h < 0) continue;
        out.push({ el: el, fs: fs, b: b, k: pose.k, turn: pose.a, ghost: live && L.ghost(el, ground, s) ? 1 : 0 });
      }
    }
    out.sort((a, b) => (a.ghost - b.ghost) || (b.fs - a.fs) || (b.b.w - a.b.w));
    return out;
  };
  // ---- footage. While a film is rendered no <video> plays: the renderer hides it and lays the picture of the moment beside it,
  // as an image, after this script has drawn the frame. A copy of a page gets that picture painted on a canvas (the address of
  // the image works only once), and L.retake() paints the copies again when the new pictures are there. In a browser that plays
  // the film, the copy is painted from the video.
  L.wraps = []; L.looks = new Map(); L.now = 0;
  L.still = function (v) {
    const n = v.nextElementSibling;
    return n && n.classList.contains("__render_frame__") ? n : null;
  };
  L.LOOKS = ["object-fit", "object-position", "opacity", "filter", "mix-blend-mode", "border-radius", "clip-path", "mask-image", "mask-size",
             "mask-position", "mask-repeat", "transform", "transform-origin", "translate", "rotate", "scale", "z-index"];
  L.look = function (v) {
    // where a film clip stands in its box, how it looks, and its picture of this moment
    if (L.looks.has(v)) return L.looks.get(v);
    const held = Object.keys(v.__t5 || {}), put = held.map(p => v.style.getPropertyValue(p));
    for (const p of held) { const own = L.orig(v, p); if (own) v.style.setProperty(p, own); else v.style.removeProperty(p); }      // as the page has it
    const cs = getComputedStyle(v), still = L.still(v);
    let css = "position:absolute;left:" + v.offsetLeft + "px;top:" + v.offsetTop + "px;width:" + v.offsetWidth + "px;height:" + v.offsetHeight + "px;";
    for (const p of L.LOOKS) css += p + ":" + cs.getPropertyValue(p) + ";";
    if (L.hidden(v)) css += "display:none;";
    const w = still ? still.naturalWidth : v.videoWidth, h = still ? still.naturalHeight : v.videoHeight;
    // as sharp as it stands on the page; half of that when there are many copies (the tiles of a wall)
    const k = Math.min(1, Math.max(v.offsetWidth / (w || 1), v.offsetHeight / (h || 1)) * (L.wraps.length > 12 ? 0.5 : 1));
    held.forEach((p, i) => v.style.setProperty(p, put[i]));
    const away = held.indexOf("clip-path") < 0 ? "" : "clip-path:" + v.style.clipPath + ";";      // the clip itself is the thing that is taken off its page
    const look = { css: css, away: away, pic: w ? still || v : null, url: still ? still.getAttribute("src") : null, w: Math.round(w * k), h: Math.round(h * k) };
    L.looks.set(v, look);
    return look;
  };
  L.film = function (v, c) {
    const look = L.look(v);
    if (c.tagName !== "CANVAS") {
      const n = document.createElement("canvas");
      n.className = "t5-vid";
      c.replaceWith(n);
      c = n;
    }
    const shown = c.style.visibility;                    // M.only() has its own say in what a copy shows
    const css = look.css + (shown === "visible" ? "" : look.away);
    if (c.__look !== css) {
      c.style.cssText = css;
      if (shown) c.style.visibility = shown;
      c.__look = css;
    }
    if (!look.pic) return c;
    if (look.url && c.__url === look.url && c.width === look.w) return c;            // this picture is on it already
    c.width = look.w; c.height = look.h;
    try { c.getContext("2d").drawImage(look.pic, 0, 0, look.w, look.h); } catch (e) {}
    c.__url = look.url;
    return c;
  };
  L.retake = function () {
    L.wraps = L.wraps.filter(w => w.isConnected);
    L.looks.clear();
    for (const w of L.wraps) {
      if (!w.offsetParent) continue;                     // a tile that is not turning is not drawn
      for (const p of w.__pairs) L.media(p[0], p[1]);
    }
  };
  // the renderer sends this event after every seek (a 3D scene draws itself then) and again when the new pictures are in place
  window.addEventListener("hf-seek", function (e) {
    if (!L.wraps.length) return;
    const done = Promise.resolve().then(L.retake);
    if (e.detail && e.detail.waitUntil) e.detail.waitUntil(done);
  });
  // ---- copies of a scene (for tiles and strips): cloned once, then kept in step with the live scene every frame
  L.media = function (src, dst) {
    const sc = src.getElementsByTagName("canvas"), dc = dst.querySelectorAll("canvas:not(.t5-vid)");
    for (let i = 0; i < sc.length && i < dc.length; i++) {
      try { if (dc[i].width !== sc[i].width) dc[i].width = sc[i].width; if (dc[i].height !== sc[i].height) dc[i].height = sc[i].height;
            const c = dc[i].getContext("2d"); c.clearRect(0, 0, dc[i].width, dc[i].height); c.drawImage(sc[i], 0, 0); } catch (e) {}
    }
    const sv = src.getElementsByTagName("video"), dv = dst.querySelectorAll("video, .t5-vid");
    for (let i = 0; i < sv.length && i < dv.length; i++) L.film(sv[i], dv[i]);
  };
  L.inherit = function (c) {
    // in the copy of a sheet the layers of the page lie one deeper: they too show and hide with the copy
    if (!L.frame) return;
    const ids = L.P.out.concat(L.P.inn);
    for (const d of c.querySelectorAll(".pz-page > *, .pz-hold > *")) if (ids.indexOf(d.id) >= 0) d.style.removeProperty("visibility");
  };
  L.snap = function (els) {
    const wrap = document.createElement("div");
    wrap.className = "t5-snap";
    wrap.style.width = L.W + "px";
    wrap.style.height = L.H + "px";
    wrap.__pairs = [];
    L.wraps.push(wrap);
    for (const el of els) {
      // the copy keeps its id: rules written for one page (#s3 .tile) hold for it too, and a lookup by id finds the page itself, which stands first
      const c = el.cloneNode(true);
      for (const a of ["data-start", "data-duration", "data-track-index", "data-hf-clip-hidden"]) c.removeAttribute(a);
      for (const d of c.querySelectorAll("[data-start]")) d.removeAttribute("data-start");
      for (const p in el.__t5 || {}) { const own = L.orig(el, p); if (own) c.style.setProperty(p, own); else c.style.removeProperty(p); }
      c.style.removeProperty("visibility");            // inherit: a hidden tile hides its copy
      c.style.removeProperty("transform");
      L.inherit(c);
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
      L.inherit(c);
      L.media(el, c);
    }
  };
  L.pageOf = function (els) {
    // the page among the layers of a beat: the sheet its style prints on
    for (const e of els) {
      const page = e.matches(".scene.fx") ? e : e.querySelector(".pz-page > .scene.fx");
      if (page) return page;
    }
    return null;
  };
  L.ground = function (els) {
    // the colour behind a scene: the topmost opaque sheet that fills the frame, else the page ground
    let found = null;
    for (const e of els) {
      const page = e.dataset.start ? e : e.querySelector(".pz-page > [data-start]") || e;
      const off = getComputedStyle(page).visibility === "hidden";      // a page whose time has not come yet: only what it hides itself counts as hidden
      const strong = x => { let op = 1; for (let q = x; q && q !== e.parentElement; q = q.parentElement) op *= parseFloat(getComputedStyle(q).opacity); return op > 0.9; };
      for (const x of [e, ...e.querySelectorAll("*")]) {
        if (x instanceof SVGElement || x.tagName === "VIDEO") continue;
        const c = getComputedStyle(x).backgroundColor;
        if (L.rgba(c)[3] < 0.95) continue;
        const b = L.rect(x);
        if (b.x > L.W * 0.02 || b.y > L.H * 0.02 || b.x + b.w < L.W * 0.98 || b.y + b.h < L.H * 0.98) continue;
        if ((off || getComputedStyle(x).visibility !== "hidden") && strong(x)) found = c;
      }
    }
    if (found) return found;
    const reg = document.querySelector(".dvbg") && els[0] && els[0].querySelector(".pz-reg");      // a chapter device: every chapter has its own ground
    return reg && getComputedStyle(reg).getPropertyValue("--bg").trim() || getComputedStyle(document.getElementById("root")).backgroundColor || "#000";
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
      res.hole = { pic: sc, url: sc.toDataURL("image/png"), cx: best.cx, cy: best.cy, hh: best.hh };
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
L.on(box, P);
const W = P.W, H = P.H, FR = 1 / P.fps;
const LAYERS = L.els(P.out.concat(P.inn));
const OUT = P.holds ? L.els([P.holds.out]) : L.els(P.out), INN = P.holds ? L.els([P.holds.inn]) : L.els(P.inn);
const ALL = OUT.concat(INN);
let S = null;
function resetAll() { for (const e of ALL) { L.back(e); L.back(L.sheet(e)); } }
"""

POST = r"""
L.preroll(tl, P);
L.add(tl, { kind: P.kind, t0: P.t0, t1: P.t1, els: LAYERS, box: box, P: P, draw: draw, reset: reset });
})();
"""

# ------------------------------------------------------------------------------------------------ through_glyph
JS_GLYPH = r"""
function holeOf(g, c, cs) {
  // a letter's hole as it stands on the page: its picture turned with the letter, and where its deepest point lies from the middle of the letter's box
  const s = c.fs / g.F, a = c.turn, up = /^vertical/.test(cs.writingMode);
  const cos = Math.cos(a), sin = Math.sin(a), gap = (parseFloat(cs.letterSpacing) || 0) * c.k / 2;
  const ux = (g.hole.cx - g.w / 2) * s - (up ? 0 : gap);
  const uy = (g.hole.cy - (up ? g.pad + g.asc - 0.38 * g.F : g.h / 2)) * s - (up ? gap : 0);
  const h = { url: g.hole.url, w: g.w * s, h: g.h * s, cx: g.hole.cx * s, cy: g.hole.cy * s, s: s, dx: ux * cos - uy * sin, dy: ux * sin + uy * cos, hh: g.hole.hh * s };
  if (Math.abs(a) < 0.004) return h;
  const R = Math.ceil(Math.hypot(Math.max(g.hole.cx, g.w - g.hole.cx), Math.max(g.hole.cy, g.h - g.hole.cy)));
  const cv = document.createElement("canvas");
  cv.width = R * 2; cv.height = R * 2;
  const x = cv.getContext("2d");
  x.translate(R, R); x.rotate(a); x.drawImage(g.hole.pic, -g.hole.cx, -g.hole.cy);
  h.url = cv.toDataURL("image/png");
  h.w = h.h = R * 2 * s; h.cx = h.cy = R * s; h.hh *= 1 - 0.8 * Math.abs(a);
  return h;
}
function pickGlyph() {
  // the character of the outgoing type whose enclosed hole holds the largest frame-shaped window (in screen px)
  const cands = L.texts(OUT, true).slice(0, 8);
  let best = null;
  for (const c of cands) {
    if (c.ghost && best) break;                          // a pale figure in the background only when nothing else has a hole
    if (Math.abs(c.turn) > 0.21) continue;               // a line that stands on its side
    const cs = getComputedStyle(c.el);
    const fs = c.fs;
    for (const node of c.el.childNodes) {
      if (node.nodeType !== 3) continue;
      const txt = node.textContent;
      for (let i = 0; i < txt.length; i++) {
        const ch = txt[i];
        if (!ch.trim()) continue;
        if (/^vertical/.test(cs.writingMode) && !/[\u3400-\u9fff]/.test(ch)) continue;      // Latin letters lie down in a vertical line
        const g = L.glyph(ch, cs);
        if (!g.hole) continue;
        const rg = document.createRange();
        rg.setStart(node, i); rg.setEnd(node, i + 1);
        const rc = L.rr(rg.getBoundingClientRect());
        if (rc.w < 1) continue;
        const hhPx = g.hole.hh * fs / g.F;
        if (hhPx < 5) continue;
        const dist = Math.hypot(rc.x + rc.w / 2 - W / 2, rc.y + rc.h / 2 - H / 2) / Math.hypot(W / 2, H / 2);
        const score = hhPx * (1 - 0.3 * dist);
        if (!best || score > best.score) best = { score: score, node: node, i: i, g: g, c: c, cs: cs };
      }
    }
  }
  if (best) best.hole = holeOf(best.g, best.c, best.cs);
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
  const best = pickGlyph();
  const st = { cur: { tx: 0, ty: 0, s: 1 }, first: true, best: best };
  st.page = (best && OUT.find(e => e.contains(best.node))) || OUT[0];
  const full = e => { const b = L.rect(e); return b.x < 2 && b.y < 2 && b.x + b.w > W - 2 && b.y + b.h > H - 2; };
  st.sheet = INN.find(full);
  st.around = L.ground(INN);
  st.ground = L.ground(OUT);
  // the sheet the outgoing scene stands on: its lowest layer when that fills the frame, else one put under them all
  st.plates = OUT.slice();
  st.floor = L.lowest(OUT);
  if (st.floor && !full(st.floor)) {
    const f = document.createElement("div");
    f.style.cssText = "position:absolute;left:0;top:0;width:" + W + "px;height:" + H + "px;z-index:" + L.depth(st.floor) + ";";
    OUT[0].parentNode.insertBefore(f, OUT[0]);
    st.plates.unshift(f);
    st.floor = st.extra = f;
  }
  st.shadows = OUT.flatMap(e => [...e.querySelectorAll("*")]).filter(e => !/^(video|img)$/i.test(e.tagName) && getComputedStyle(e).filter !== "none");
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
  const b = S.best, q = b.hole;
  const rg = document.createRange();
  rg.setStart(b.node, b.i); rg.setEnd(b.node, b.i + 1);
  const r = L.rr(rg.getBoundingClientRect());
  const c = S.cur;
  const hx = (r.x + r.w / 2 - c.tx) / c.s + q.dx, hy = (r.y + r.h / 2 - c.ty) / c.s + q.dy;
  return { url: q.url, w: q.w, h: q.h, ox: hx - q.cx, oy: hy - q.cy, s: q.s, hx: hx, hy: hy, hh: q.hh };
}
function draw(time) {
  if (!S) S = build();
  const v = L.clamp((time - P.t0) / (P.t1 - P.t0));
  const pushed = function (e) {                          // what is left of the page's own push, counted from the top left corner
    const q = L.push(e, v);
    return { x: (W / 2) * (1 - q.k) + q.x, y: (H / 2) * (1 - q.k) + q.y, k: q.k };
  };
  if (S.first && S.page) { const q = pushed(S.page); S.cur = { tx: q.x, ty: q.y, s: q.k }; }
  S.first = false;
  L.raise(S.plates, INN);
  // the outgoing scene sits over the incoming one: paint its ground so the incoming scene shows only through the hole
  if (S.floor) L.set(S.floor, "background-color", S.ground);
  const h = holeNow();
  // the page has to be this large before the hole can stand in the middle of the frame without the page's own edge showing
  const reach = Math.max(W / 2 / Math.max(1, h.hx), W / 2 / Math.max(1, W - h.hx), H / 2 / Math.max(1, h.hy), H / 2 / Math.max(1, H - h.hy));
  const smax = Math.min(140, Math.max((H * 0.53) / Math.max(1, h.hh), reach));
  const u = L.clamp((time - P.t0) / (P.tc - P.t0));
  // the push accelerates (the counter rushes at the camera); its centre drifts to the frame centre on the way; at the cut the
  // hole is as large as the frame, so the outgoing scene is gone
  const gone = time >= P.tc - 1e-4;
  const s = Math.exp(Math.log(smax) * Math.pow(u, 2.2));
  const m = L.smooth(0, 1, u);
  const tx = L.clamp(L.lerp(h.hx, W / 2, m) - s * h.hx, W * (1 - s), 0), ty = L.clamp(L.lerp(h.hy, H / 2, m) - s * h.hy, H * (1 - s), 0);
  const sx = tx + s * h.hx, sy = ty + s * h.hy;          // where the hole is now
  if (gone) {
    for (const e of INN) L.back(e);                      // the incoming scene has reached its full size with the cut
    L.hide(S.plates);
    S.shade.style.display = "none";
    S.cur = { tx: 0, ty: 0, s: 1 };
    for (const e of S.plates) { L.set(e, "transform", "none"); }
    return;
  }
  // the incoming scene sits deeper: it scales up more slowly (parallax) and lands at the cut
  const si = L.lerp(0.78, 1, L.p2o(u));
  for (const e of INN) { L.set(e, "transform-origin", sx.toFixed(1) + "px " + sy.toFixed(1) + "px"); L.set(e, "transform", "scale(" + si.toFixed(4) + ")"); }
  if (S.sheet) L.set(S.sheet, "box-shadow", "0 0 0 " + W + "px " + S.around);      // while it is smaller than the frame, its own ground goes on around it
  for (const e of S.shadows) { if (s > 5) L.set(e, "filter", "none"); else L.back(e); }      // a soft shadow enlarged this much is too heavy to draw in time
  const mk = "url(" + h.url + "), linear-gradient(#000, #000)";
  for (const e of S.plates) {
    L.set(e, "clip-path", "none");
    L.set(e, "transform-origin", "0 0");
    const q = pushed(e);
    L.set(e, "transform", "translate(" + (tx + s * q.x).toFixed(2) + "px," + (ty + s * q.y).toFixed(2) + "px) scale(" + (s * q.k).toFixed(5) + ")");
    L.set(e, "mask-image", mk);
    L.set(e, "mask-size", h.w.toFixed(2) + "px " + h.h.toFixed(2) + "px, 100% 100%");
    L.set(e, "mask-position", h.ox.toFixed(2) + "px " + h.oy.toFixed(2) + "px, 0 0");
    L.set(e, "mask-repeat", "no-repeat");
    L.set(e, "mask-composite", "exclude");
  }
  const own = S.page ? pushed(S.page) : { x: 0, y: 0, k: 1 };
  S.cur = { tx: tx + s * own.x, ty: ty + s * own.y, s: s * own.k };
  // depth: the inside of the counter is shaded at its walls (an inner vignette in the shape of the hole)
  const sh = S.shade;
  sh.style.display = "block";
  sh.style.left = (S.cur.tx + S.cur.s * h.ox).toFixed(1) + "px";
  sh.style.top = (S.cur.ty + S.cur.s * h.oy).toFixed(1) + "px";
  sh.style.width = (h.w * S.cur.s).toFixed(1) + "px";
  sh.style.height = (h.h * S.cur.s).toFixed(1) + "px";
  sh.style.maskImage = "url(" + h.url + ")";
  sh.style.maskSize = "100% 100%";
  const hx = ((h.hx - h.ox) / h.w * 100).toFixed(1), hy = ((h.hy - h.oy) / h.h * 100).toFixed(1);
  sh.style.background = "radial-gradient(closest-side at " + hx + "% " + hy + "%, rgba(0,0,0,0) 62%, rgba(0,0,0," + (0.5 * (1 - u)).toFixed(3) + ") 100%)";
}
function reset() {
  resetAll();
  if (S) { for (const e of S.shadows) L.back(e); if (S.extra) S.extra.remove(); box.innerHTML = ""; S = null; }
}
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
function corner(cs, b) {
  // the corner radius in px; "50%" is how most circles are written
  const v = cs.borderTopLeftRadius || "0";
  return v.split(" ")[0].endsWith("%") ? parseFloat(v) / 100 * Math.min(b.w, b.h) : parseFloat(v) || 0;
}
function cutout(cs, b) {
  // the true outline of a box with a clip-path: "circle(…)" and "polygon(…)" can be followed, null = cannot (path, url, a mask)
  const mask = cs.maskImage || cs.webkitMaskImage;
  if (mask && mask !== "none") return null;
  const c = cs.clipPath || "none";
  if (c === "none" || c.indexOf("inset(") === 0) return {};
  const len = (v, whole) => v.endsWith("%") ? parseFloat(v) / 100 * whole : parseFloat(v);
  if (c.indexOf("circle(") === 0) {
    const m = c.match(/circle\(([\d.]+(?:px|%))(?: at ([\d.]+(?:px|%)) ([\d.]+(?:px|%)))?/);
    if (!m) return null;
    const R = Math.min(len(m[1], Math.hypot(b.w, b.h) / Math.SQRT2), Math.min(b.w, b.h) / 2);
    return { ring: { cx: b.x + len(m[2] || "50%", b.w), cy: b.y + len(m[3] || "50%", b.h), R: R } };
  }
  if (c.indexOf("polygon(") === 0) {
    const pts = c.slice(8, -1).replace(/^(nonzero|evenodd),/, "").split(",").map(q => q.trim().split(/\s+/));
    if (pts.length < 3 || pts.some(q => q.length !== 2 || !/^-?[\d.]+(px|%)$/.test(q[0]) || !/^-?[\d.]+(px|%)$/.test(q[1]))) return null;
    return { line: pts.map(q => [b.x + Math.max(0, Math.min(b.w, len(q[0], b.w))), b.y + Math.max(0, Math.min(b.h, len(q[1], b.h)))]) };
  }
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
        const br = corner(cs, b);
        const cut = cutout(cs, b);
        if (!cut) continue;
        const round = br >= 0.45 * Math.min(b.w, b.h) && Math.abs(b.w - b.h) / Math.max(b.w, b.h) < 0.1;
        const bw = parseFloat(cs.borderTopWidth) || 0;
        if (cut.ring) sh = { type: "ring", cx: cut.ring.cx, cy: cut.ring.cy, R: cut.ring.R, r0: 0, col: col, el: el };
        else if (cut.line) sh = { type: "poly", line: null, outline: cut.line, sw: 0, x: b.x, y: b.y, w: b.w, h: b.h, col: col, el: el };
        else if (round) sh = { type: "ring", cx: b.x + b.w / 2, cy: b.y + b.h / 2, R: b.w / 2, r0: L.painted(cs.backgroundColor) ? 0 : Math.max(0, b.w / 2 - bw), col: col, el: el };
        else sh = { type: "rect", x: b.x, y: b.y, w: b.w, h: b.h, r: br, col: col, el: el };
      }
      if (!sh || !sh.col) continue;
      const bb = sh.type === "ring" ? { x: sh.cx - sh.R, y: sh.cy - sh.R, w: sh.R * 2, h: sh.R * 2 } : sh;
      const area = bb.w * bb.h;
      if (area < W * H * 0.003 || (bb.w > W * 0.9 && bb.h > H * 0.9) || bb.w < 6 || bb.h < 6) continue;
      if (bb.x > W || bb.y > H || bb.x + bb.w < 0 || bb.y + bb.h < 0) continue;
      if ((bb.x < W * 0.01 && bb.x + bb.w > W * 0.99) || (bb.y < H * 0.01 && bb.y + bb.h > H * 0.99)) continue;      // from edge to edge: ground, scenery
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
      let a = 0, ch = 0, over = 0, all = 0;                    // things that lie on top of each other (stacked windows) are no run
      for (let i = 0; i < arr.length; i++) {
        all += arr[i].w * arr[i].h;
        for (let j = i + 1; j < arr.length; j++) {
          const p = arr[i], q = arr[j];
          over += Math.max(0, Math.min(p.x + p.w, q.x + q.w) - Math.max(p.x, q.x)) * Math.max(0, Math.min(p.y + p.h, q.y + q.h) - Math.max(p.y, q.y));
        }
      }
      if (over > 0.25 * all) continue;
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
function strip(poly, axis, lo, hi) {
  // the part of an outline between lo and hi along one axis
  const keep = function (pts, at, sign) {
    const out = [];
    for (let i = 0; i < pts.length; i++) {
      const a = pts[i], b = pts[(i + 1) % pts.length];
      const da = (a[axis] - at) * sign, db = (b[axis] - at) * sign;
      if (da >= 0) out.push(a);
      if ((da < 0) !== (db < 0)) { const u = da / (da - db); out.push([a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u]); }
    }
    return out;
  };
  const cut = keep(keep(poly, lo, 1), hi, -1);
  return cut.length > 2 ? cut : null;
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
        const from = (axisHint === "y" ? s.y : s.x) + i * (len + gap);
        const part = s.outline ? strip(s.outline, axisHint === "y" ? 1 : 0, from, from + len) : null;      // a shape of its own: slices of that shape
        const r = Math.min(s.r || 0, len / 2);
        if (part) out.push(resample(part, N));
        else if (axisHint === "y") out.push(rrPts(s.x, from, s.w, len, r, N));
        else out.push(rrPts(from, s.y, len, s.h, r, N));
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
  // the real shape is still being drawn when this one lands: this one thins out over it instead of standing in its place
  for (const e of S.dst) { if (time < P.tm) L.set(e, "visibility", "hidden"); else L.back(e); }
  const fade = S.dst.length ? (handed ? 0 : 1 - L.clamp((time - P.tm - 0.06) / 0.24)) : 1 - L.clamp((time - P.tm) / Math.max(FR, P.t1 - P.tm - FR));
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
  if (S) { for (const e of S.src.concat(S.dst)) L.back(e); box.innerHTML = ""; S = null; }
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
  // a window that ends right after the cut (a word cue follows at once): it stays a wave, and starts earlier
  spread = Math.max(Math.min(0.16, P.t1 - P.t0 - FR - Lf), spread, 0);
  const start0 = Math.max(P.t0, Math.min(P.tc - md * spread - Lf / 2, P.t1 - FR - Lf - spread));
  st.Lf = Lf;
  for (const t of st.tiles) t.s0 = start0 + (t.d / maxd) * spread;
  // the tiles: a dark well (the gap behind a turning tile) and a two-faced card
  for (const t of st.tiles) {
    const cell = document.createElement("div");
    cell.className = "t5-tile";
    cell.style.cssText = "left:" + t.x + "px;top:" + t.y + "px;width:" + t.w + "px;height:" + t.h + "px;display:none;" +
      "background:" + L.mix(gIn, "#000", 0.4) + ";box-shadow:inset 0 0 " + (t.w * 0.16).toFixed(0) + "px rgba(0,0,0,.55);";
    const card = document.createElement("div");
    card.className = "t5-card";
    card.style.cssText = "left:" + t.x + "px;top:" + t.y + "px;width:" + t.w + "px;height:" + t.h + "px;display:none;";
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
    if (q <= 0) { po += rectPath(t); t.cell.style.display = t.card.style.display = "none"; continue; }
    if (q >= 1) { pi += rectPath(t); t.cell.style.display = t.card.style.display = "none"; continue; }
    const th = Math.PI * L.p2io(q);
    const sn = Math.sin(th), cn = Math.cos(th);
    t.cell.style.display = t.card.style.display = "block";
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
    const fs = (parseFloat(cs.fontSize) || 16) * L.pose(node.parentElement, L.root()).k;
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
  if (OUT.length) L.set(L.lowest(OUT), "background-color", S.ground || (S.ground = L.ground(OUT)));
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
function reset() {
  resetAll();
  if (S) { box.innerHTML = ""; S = null; }
}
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
function reset() {
  resetAll();
  if (S) { box.innerHTML = ""; S = null; }
}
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
                          L.set(e, "transform-origin", "50% 50%"); L.set(e, "transform", "scale(" + (1 + 0.035 * ou).toFixed(4) + ")" + L.pushT(e, ou)); }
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
function reset() {
  resetAll();
  if (S) { box.innerHTML = ""; S = null; }
}
"""


# ------------------------------------------------------------------------------------------------ python side
RX = re.compile(r'<(\w+) id="([^"]+)" class="clip ([^"]*)" data-start="([\d.]+)" data-duration="([\d.]+)"')


ROOT = re.compile(r'<(\w+) id="([^"]+)"[^>]*>')
VIDEO = re.compile(r"<video\b[^>]*>")
TIMES = re.compile(r'data-start="([\d.]+)" data-duration="([\d.]+)"')
MEDIA = re.compile(r'data-media-start="([\d.]+)"')
NEAR = 0.05                      # seconds: footage may run one frame on, under the cut


def _layers(X, t):
    """(outgoing, incoming): every layer that ends / starts at the cut (the scene, the clips built with the same window, and the
    screens and footage that stand beside them), as [index in X.els, id, start, duration]."""
    outs, ins, seen = [], [], []

    def take(i, cid, st, du):
        if du <= 0.1:
            return
        ends, starts = abs(st + du - t) < NEAR, abs(st - t) < 0.03
        if (ends or starts) and cid is None:
            cid = fit.boxed(X, i)
        if ends:
            outs.append([i, cid, st, du])
        if starts:
            ins.append([i, cid, st, du])

    for i, el in enumerate(X.els):
        m = RX.match(el)
        if not m or m.group(1) == "video":
            continue
        if not any(c.startswith("tr") or c in ("cap", "mascot") for c in m.group(3).split()):
            take(i, m.group(2), float(m.group(4)), float(m.group(5)))
    pages = tuple(layer[1] + "_" for layer in outs + ins)
    for i, el in enumerate(X.els):
        box = fit.BOX.match(el)
        at = box.end() if box else 0
        m = RX.match(el, at)
        if m:
            if m.group(1) == "video" and "mascot" not in m.group(3).split():
                take(i, None, float(m.group(4)), float(m.group(5)))
            continue
        m = ROOT.match(el, at)
        if m and m.group(2).startswith(pages):
            span = _span(X, m.group(2), el)
            if span:
                take(i, None, span[0], span[1] - span[0])
    return sorted(outs), sorted(ins)       # in the order in which they lie on the page


# ---- layers without times of their own. Footage plays in a <video> under the page's clip, as a rule inside a wrapper that is
# switched on and off (h9/fit.py media(), fx/_media.py and fx/_screens.py stage()). For a transition it belongs to its page: a box
# is put round it, and that box moves, is cut and leaves with the page, while the footage goes on with its own slow push inside.
def _switch(rid):
    return re.compile(r'(tl\.set\("#%s", \{visibility:"(visible|hidden)"[^}]*\}, )([\d.]+)(\))' % re.escape(rid))


def _span(X, rid, el):
    """(first, last) second of the layer #rid: its switches, else the times of the film clips in it; None when it has neither"""
    on, off = [], []
    rx = _switch(rid)
    for line in X.tws:
        for m in rx.finditer(line):
            (on if m.group(2) == "visible" else off).append(float(m.group(3)))
    if on and off:
        return min(on), max(off)
    plays = [TIMES.search(tag) for tag in VIDEO.findall(el)]
    plays = [(float(m.group(1)), float(m.group(1)) + float(m.group(2))) for m in plays if m]
    if not plays:
        return None
    return min(a for a, b in plays), max(b for a, b in plays)


def _move(X, i, t, new, way):
    """the layer X.els[i] comes on ("visible") or goes off ("hidden") at `new` instead of at the cut t. What it holds goes with it:
    a film clip that starts earlier also starts earlier in its file, so that the picture on the cut stays the one that was chosen."""
    el = X.els[i]
    box = fit.BOX.match(el)
    if not box:
        m = TIMES.search(el)
        st, du = float(m.group(1)), float(m.group(2))
        end = new if way == "hidden" else st + du
        st = new if way == "visible" else st
        X.els[i] = el[:m.start()] + f'data-start="{st:.3f}" data-duration="{max(end - st, 0.05):.3f}"' + el[m.end():]
        return

    def play(tag):
        m = TIMES.search(tag.group(0))
        if not m:
            return tag.group(0)
        st, end = float(m.group(1)), float(m.group(1)) + float(m.group(2))
        lead = 0.0
        if way == "visible" and abs(st - t) < NEAR:
            lead = st - new
            st = new
        elif way == "hidden" and abs(end - t) < NEAR:
            end = new
        text = tag.group(0).replace(m.group(0), f'data-start="{st:.3f}" data-duration="{end - st:.3f}"')
        return MEDIA.sub(lambda q: f'data-media-start="{max(0.0, float(q.group(1)) - lead):.3f}"', text)

    X.els[i] = VIDEO.sub(play, el)
    rx = _switch(ROOT.match(el, box.end()).group(2))

    def turn(m):
        if m.group(2) != way or abs(float(m.group(3)) - t) > NEAR:
            return m.group(0)
        return f"{m.group(1)}{new:.3f}{m.group(4)}"

    for k, line in enumerate(X.tws):
        if "visibility" in line:
            X.tws[k] = rx.sub(turn, line)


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


def apart(X, t, kind):
    """say so when a named transition finds no two pages that meet at the cut."""
    print(f"beat {X.beat['i']}: 转场 {kind} 没有画：上一拍的画面要正好在 {t:.2f} 秒结束，这一拍正好从这里开始（检查这两拍的 t 和 d）")


def _prep(X, t, kind, dflt, pre, extend_out=True, hold=0.0):
    """time the window around the cut, clear of both beats' word cues, and let the two scenes overlap inside it.
    Returns the parameters for the page script, or None when the two pages do not meet at the cut."""
    nb = T2._beat(X, 0)
    dur = _dur(X, kind, nb, dflt)
    fps = float(X.fps)
    fr = 1.0 / fps
    outs, ins = _layers(X, t)
    if not outs or not ins:
        apart(X, t, kind)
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
        _move(X, i, st, t0, "visible")
    if extend_out:
        for i, cid, st, du in outs:
            _move(X, i, st + du, t1, "hidden")
    out_ids = [o[1] for o in outs]
    in_ids = [o[1] for o in ins]
    seed = sum(ord(c) for c in kind) * 131 + int(t * 1000)
    tcue = min(later) if later else n_end
    tentr = t + min(1.6, 0.45 * (n_end - t))
    arrive = max(0.0, t0 - fr)                               # both pages are on screen from t0 on: the next one is complete by then
    return {"kind": kind, "t0": round(t0, 4), "tc": round(t, 4), "t1": round(hold_end, 4), "tm": round(t1, 4),
            "W": X.W, "H": X.H, "fps": fps, "portrait": bool(X.portrait), "out": out_ids, "inn": in_ids, "holds": getattr(X, "holds", None), "seed": seed,
            "tin": round(t, 4), "tend": round(n_end, 4), "tcue": round(tcue, 4), "words": [round(c, 4) for c in later if c < n_end],
            "tentr": round(tentr, 4), "tlast": round(t + min(2.2, 0.65 * (n_end - t)), 4), "arrive": round(arrive, 4)}


COPIES = ("grid_flip", "slice_shuffle", "out_of_screen")      # transitions that show copies of the pages instead of the pages


def height(X, P, kind):
    """how high a transition lies. Copies of the pages stay under the film's own grain, vignette and black bars, as the pages do;
    else those would be gone for the length of the transition."""
    if kind not in COPIES:
        return Z
    top = 0
    for el in X.els:
        head = ROOT.match(el)
        if head and head.group(2) in P["out"] + P["inn"]:
            z = re.search(r"z-index:\s*(-?\d+)", head.group(0))
            top = max(top, int(z.group(1)) if z else 0)
    return TRM.Z_OV - 1 if top < TRM.Z_OV - 1 else Z


def _emit(X, P, body, cls):
    X.css("tr5", CSS)
    cid = X.uid("tr5")
    P["cid"] = cid
    X.clip(cid, P["t0"], P["t1"] - P["t0"] + 0.04, "", f"tr5 tr5-{cls}", height(X, P, cls))
    X.tw(LIB + PRE.replace("__P__", json.dumps(P, ensure_ascii=False)) + body + POST)


def _run(X, t, kind, dflt, pre, body, sfx, extend_out=True, hold=0.0, extra=None):
    P = _prep(X, t, kind, dflt, pre, extend_out, hold)
    if P is None:
        return
    if extra:
        P.update(extra)
    _emit(X, P, body, kind)
    arrivals.hush(X, P)                   # the entrances that play unseen make no sound
    role, vol = sfx
    X.sfx(t, role, vol, at="hit")         # the transition's sound peaks on the cut itself
    return P


def through_glyph(X, t):
    """穿字而过 Through Glyph: the camera pushes into the enclosed hole of a letter / digit / glyph of the outgoing
    headline (the one whose hole holds the biggest frame-shaped window) until the hole fills the frame — and the hole
    was the incoming scene all along. No glyph with a hole: a round hole at the headline."""
    _run(X, t, "through_glyph", 0.7, 0.62, JS_GLYPH, ("whoosh", None), extra={"moves": True})      # it moves the outgoing page itself


def chart_morph(X, t):
    """图形变形 Chart Morph: the outgoing beat's main shape (ring, bars, card, number block) lifts off while the rest
    fades, then morphs point by point into the incoming beat's main shape (a ring splits into bars, a bar unrolls into a
    card), keeping its old colour until late, and hands over to the real shape once that is fully built."""
    nb = T2._beat(X, 0)
    _run(X, t, "chart_morph", 0.65, 0.32, JS_MORPH, ("whoosh_soft", None), extend_out=False, hold=0.8,
         extra={"anchor": nb.get("tr_anchor"), "built": True})      # the shape it lands on has to be there, grown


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
    _run(X, t, "focus_pull", 0.6, 0.55, JS_FOCUS, ("whoosh_soft", 0.3), extra={"moves": True})


TRS = {"through_glyph": through_glyph, "chart_morph": chart_morph, "grid_flip": grid_flip, "object_wipe": object_wipe,
       "slice_shuffle": slice_shuffle, "page_peel": page_peel, "liquid_mask": liquid_mask, "focus_pull": focus_pull}
FX = {}
