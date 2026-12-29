"""fx7 · six object-carried transitions — something physical carries the eye from one beat into the next:

field_cascade   two colour fields sweep across one after the other (a secondary colour, then the incoming beat's own
                ground, which stays); the outgoing headline stays put and changes colour exactly where each field's
                edge crosses it (two masked copies, never a crossfade)
occluder_pass   during a slow sideways camera move a soft, out-of-focus foreground object (pillar, leaf, card, picture)
                passes close to the lens; behind it the scene has changed, and the incoming one is still drifting
out_of_screen   the outgoing frame becomes a phone / browser screen that falls back; an item on it lifts toward the
                lens and lands in its slot in the next beat as a real object (3 % overshoot)
parade_push     a row of objects (the next beat's own cards / chips / icons) marches in and physically shoves the
                current headline out of frame, then decelerates and spaces itself into the next beat's layout
cube_turn       the frame is one face of a cube; it turns 90° and the next beat is the adjacent face (both faces are the
                live scenes themselves), the turning-away face shaded, a bright edge on the corner
clock_wipe      a clock hand sweeps 360° around a pivot and reveals the next beat behind it (eased angle, not time)

Written on the next beat like every transition: "tr": "cube_turn", optional "tr_dur" (seconds, 0.3–1.2) and the
transition's own "tr_*" params (see each function). Like the fx5 content transitions, both scenes are on screen for the
window (the outgoing clips extended past the cut, the incoming ones started before it; never across a word cue), and
the incoming page's entrances end before the window opens (fx5's L.preroll), so it stands complete in every frame.

This module exports no effects (FX = {}); scripts/h9/fx.py's transition() dispatches the six ids to TRS below.
"""
import importlib.util
import json
import pathlib
import re
import sys

from h9 import fx as TRM

if "h9fx_fx5_transitions" not in sys.modules:
    _s = importlib.util.spec_from_file_location("h9fx_fx5_transitions", pathlib.Path(__file__).with_name("fx5_transitions.py"))
    sys.modules["h9fx_fx5_transitions"] = importlib.util.module_from_spec(_s)
    _s.loader.exec_module(sys.modules["h9fx_fx5_transitions"])
T5 = sys.modules["h9fx_fx5_transitions"]
T2 = T5.T2

DIRS = ("left", "right", "up", "down")

CSS = r"""
.tr7 .t7-abs { position:absolute; left:0; top:0; }
.tr7 .t7-tint, .tr7 .t7-tint * { color:var(--t7c) !important; -webkit-text-fill-color:var(--t7c) !important;
  text-shadow:none !important; caret-color:var(--t7c) !important; }
.tr7 .t7-tint svg *:not(.t7-hollow) { fill:var(--t7c) !important; }
.tr7 .t7-tint svg *:not(.t7-bare) { stroke:var(--t7c) !important; }
.tr7 .t7-coin { position:absolute; border-radius:50%; display:flex; align-items:center; justify-content:center;
  font-weight:900; letter-spacing:-0.02em; white-space:nowrap; }
.tr7 .t7-dust { position:absolute; border-radius:50%; display:block; }
"""

# ------------------------------------------------------------------------------------------------ shared helpers
LIB7 = r"""
if (!window.H9T7) window.H9T7 = (function () {
  const L = window.H9T5;
  const M = {};
  M.tok = function (name, dflt) {
    const v = getComputedStyle(L.root()).getPropertyValue("--" + name).trim();
    return v || dflt;
  };
  M.ratio = function (a, b) {
    const x = L.lum(a), y = L.lum(b);
    return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05);
  };
  M.pick = function (bg, cands) {
    // the candidate colour that reads best on bg
    let best = cands[0], br = -1;
    for (const c of cands) { if (!c) continue; const r = M.ratio(c, bg); if (r > br) { br = r; best = c; } }
    return best;
  };
  M.sel = function (layers, s) {
    if (!s) return null;
    const q = /^[.#\[]|\s|>/.test(s) ? s : '[data-anchor="' + s + '"]';
    for (const l of layers) {
      let hit = null;
      try { hit = l.querySelector(q); } catch (e) { hit = null; }
      if (hit && L.alpha(hit) > 0.4) return hit;
    }
    // a plain word: the text element that holds it
    if (q !== s) {
      for (const t of L.texts(layers, true)) if (t.el.textContent.indexOf(s) >= 0) return t.el;
    }
    return null;
  };
  M.solo = function (layers, el) {
    // a copy of `el` alone: its whole layer cloned (fonts, inherited styles and layout stay right), everything but el
    // hidden; the copy sits exactly where el is
    let host = null;
    for (const s of layers) if (s === el || s.contains(el)) { host = s; break; }
    if (!host) return null;
    const els = el === host ? [el] : [el].concat(M.mates(host, el));
    const all = [...host.getElementsByTagName("*")];
    const c = { wrap: L.snap([host]), els: els, at: els.map(e => all.indexOf(e)) };
    c.wrap.style.visibility = "hidden";
    M.only(c);
    return c;
  };
  M.only = function (c) {
    // in a copy of a whole layer: show the things it was made for, nothing else
    const top = c.wrap.firstChild, all = top.getElementsByTagName("*");
    c.copies = c.at.map(i => i < 0 ? top : all[i]);
    c.copy = c.copies[0];
    for (const d of [top, ...all]) {
      // hidden by the wrap around them: a stage that says "hidden" itself would take the thing along (see BASE_CSS in build.py)
      if (!d.style || !d.style.visibility || c.copies.some(x => x.contains(d))) continue;
      if (d.style.visibility !== "hidden" || c.copies.some(x => d.contains(x))) d.style.removeProperty("visibility");
    }
    for (const x of c.copies) {
      x.style.visibility = "visible";
      for (const h of x.querySelectorAll('[aria-hidden="true"][data-safe="ignore"]')) h.style.visibility = "hidden";      // words travel without their ornaments
    }
  };
  M.mates = function (host, el) {
    // what goes with a thing though it is an element of its own: the same words printed again in the same place (a second ink
    // plate, the shade behind a number), the other half of a huge number set over two lines
    const words = el.textContent, b = L.rect(el), out = [];
    if (!words.trim()) return out;
    const size = getComputedStyle(el).fontSize;
    const half = /^\d{1,3}$/.test(words.trim()) && parseFloat(size) > 0.18 * Math.min(L.W, L.H);
    for (const x of host.getElementsByTagName(el.tagName)) {
      if (x === el || x.contains(el) || el.contains(x)) continue;
      const again = x.textContent === words, other = half && x.parentElement === el.parentElement && /^\d{1,3}$/.test(x.textContent.trim());
      if (!again && !other) continue;
      const q = L.rect(x);
      const w = Math.min(b.x + b.w, q.x + q.w) - Math.max(b.x, q.x), h = Math.min(b.y + b.h, q.y + q.h) - Math.max(b.y, q.y);
      if (again && w > 0 && h > 0 && w * h > 0.6 * Math.max(b.w * b.h, q.w * q.h)) out.push(x);
      else if (other && w > 0.6 * Math.min(b.w, q.w) && Math.abs(q.y - b.y) < 1.25 * b.h && getComputedStyle(x).fontSize === size) out.push(x);
    }
    return out;
  };
  M.hero = function (layers, live) {
    // the largest real words of a scene (a decorative quote mark or a lone bullet does not count)
    const list = L.texts(layers, live === undefined ? true : live);
    for (const s of layers) {
      for (const el of s.querySelectorAll("[data-word]")) {          // a number whose digits are pictures
        const b = L.rect(el);
        if (L.alpha(el) > 0.5 && L.inView(el) && !list.some(o => !o.ghost && o.fs >= b.h)) return { el: el, fs: b.h, b: b, k: 1, turn: 0, ghost: 0 };
      }
    }
    for (const o of list) if (/[\p{L}\p{N}]/u.test(o.el.textContent) && o.el.textContent.replace(/[^\p{L}\p{N}]/gu, "").length >= 1 && !/^[\s\p{P}\p{S}]*$/u.test(o.el.textContent)) return o;
    return list[0] || null;
  };
  M.whole = function (el) {
    // one letter of a word set letter by letter, one digit of a number that rolls or is laid in tiles: the whole word is the thing to take
    const drawn = el.closest("[data-word]");             // a number whose digits are pictures
    if (drawn) return drawn;
    if (!el.textContent.trim()) return el;
    const end = p => !p || p === L.root() || /\bclip\b|\bstage\b/.test(p.getAttribute("class") || "") || M.area(p) > L.W * L.H * 0.5;
    const size = e => L.seen(e).length;
    let e = el;
    for (let k = 0; k < 7 && size(e) <= 2; k++) {
      const p = e.parentElement;
      if (end(p)) break;
      if ([...p.children].some(x => x !== e && size(x) > 2)) break;          // its neighbours are words of their own
      e = p;
    }
    return size(e) > 2 ? e : el;
  };
  M.lines = function (el) {
    // one line of a headline that is set line by line: all its lines
    const stop = p => !p || p === L.root() || /\bclip\b|\bstage\b/.test(p.getAttribute("class") || "") || L.painted(getComputedStyle(p).backgroundColor);
    let e = el;
    while (!stop(e.parentElement) && e.parentElement.children.length === 1 && !L.ownText(e.parentElement)) e = e.parentElement;
    const p = e.parentElement;
    if (stop(p) || M.area(p) > L.W * L.H * 0.35) return el;
    const rows = [...p.children].filter(x => x.textContent.trim());
    if (rows.length < 2 || rows.length > 3) return el;
    const like = x => x.getAttribute("class") + "|" + getComputedStyle(x).fontSize;
    const mid = x => { const b = L.rect(x); return [b.x + b.w / 2, b.y + b.h / 2]; };
    const step = 1.7 * parseFloat(getComputedStyle(el).fontSize) * L.pose(el, L.root()).k;
    const up = /^vertical/.test(getComputedStyle(el).writingMode);
    for (let i = 0; i < rows.length; i++) {
      if (like(rows[i]) !== like(e)) return el;
      if (i && Math.abs(mid(rows[i])[up ? 0 : 1] - mid(rows[i - 1])[up ? 0 : 1]) > step) return el;      // rows of a list stand further apart
    }
    return p;
  };
  M.area = function (el) { const v = L.viewBox(el); return v.w * v.h; };
  M.grounded = function (el, ground) {
    // words that can only be read on what they stand on (white letters in a red seal on white paper): that thing with them, null when there is none
    const paint = getComputedStyle(el);
    if (M.ratio(L.css([...L.rgba(el instanceof SVGElement ? paint.fill : paint.color).slice(0, 3), 1]), ground) >= 1.5) return el;
    for (let e = el; e && e !== L.root(); e = e.parentElement) {
      if (M.area(e) > L.W * L.H * 0.25) return null;
      const cs = getComputedStyle(e);
      if (L.painted(cs.backgroundColor) || cs.backgroundImage !== "none") return e;
    }
    return null;
  };
  M.block = function (el) {
    // a headline line's whole text block (all its lines), not the card it sits on
    let e = el;
    for (let k = 0; k < 3; k++) {
      const p = e.parentElement;
      if (!p || p === L.root() || /\bclip\b|\bstage\b/.test(p.className || "")) break;
      const b = L.rect(p);
      if (L.painted(getComputedStyle(p).backgroundColor) || b.w * b.h > L.W * L.H * 0.35) break;
      if (p.textContent.trim().length > el.textContent.trim().length * 4 + 8) break;
      e = p;
    }
    return e;
  };
  M.ink = function (el) {
    // the box of the words that can be seen (a block is often much wider than its words; a rolling number shows one digit of ten)
    const rg = document.createRange(), walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9, n;
    while ((n = walk.nextNode())) {
      if (!n.textContent.trim() || L.decor(n.parentElement, el) || !L.inView(n.parentElement)) continue;
      rg.selectNodeContents(n);
      for (const r of rg.getClientRects()) {
        if (r.width < 1 || r.height < 1) continue;
        const q = L.rr(r);
        x0 = Math.min(x0, q.x); y0 = Math.min(y0, q.y); x1 = Math.max(x1, q.x + q.w); y1 = Math.max(y1, q.y + q.h);
      }
    }
    return x1 > x0 ? { x: x0, y: y0, w: x1 - x0, h: y1 - y0 } : L.rect(el);
  };
  M.words = function (el) {
    // a thing without the ornaments that stand round its words: those stay with the page when the words leave it
    if (L.ownText(el) || !el.querySelector('[aria-hidden="true"][data-safe="ignore"]')) return [el];
    let out = [];
    for (const x of el.children) if (!x.matches('[aria-hidden="true"][data-safe="ignore"]')) out = out.concat(M.words(x));
    return out;
  };
  M.conceal = function (el) { if (el) for (const e of M.words(el)) L.set(e, "clip-path", "inset(0 0 100% 0)"); };
  M.show = function (el) { if (el) for (const e of M.words(el)) L.back(e); };
  M.away = function (el, c) { if (c) for (const e of c.els) M.conceal(e); else M.conceal(el); };      // the thing itself, while its copy plays
  M.home = function (el, c) { if (c) for (const e of c.els) M.show(e); else M.show(el); };
  M.tint = function (copy, el, colour) {
    // one colour for a copy of el: words, and what its drawings really paint (a drawn circle keeps its empty inside)
    const self = getComputedStyle(el);
    if (L.painted(self.backgroundColor) || /url\(/.test(self.backgroundImage)) return;      // words on a plate of their own are read on it
    copy.classList.add("t7-tint");
    copy.style.setProperty("--t7c", colour);
    const from = el.getElementsByTagName("*"), to = copy.getElementsByTagName("*");
    if (from.length !== to.length) return;
    for (let i = 0; i < from.length; i++) {
      const cs = getComputedStyle(from[i]);
      if (!(from[i] instanceof SVGElement)) {
        // a letter on a tile of its own is read on that tile: it keeps its colour
        if (L.painted(cs.backgroundColor) || /url\(/.test(cs.backgroundImage)) to[i].style.setProperty("--t7c", cs.color);
        continue;
      }
      to[i].classList.toggle("t7-hollow", !L.painted(cs.fill));
      to[i].classList.toggle("t7-bare", !L.painted(cs.stroke));
    }
  };
  M.soloSync = function (c, el) {
    // keep a solo copy in step with its live element (entrances still playing), then hide the rest of the layer again
    L.sync(c.wrap);
    M.only(c);
    c.els.forEach(function (e, i) {
      const from = [e, ...e.getElementsByTagName("*")], to = [c.copies[i], ...c.copies[i].getElementsByTagName("*")];
      for (const w of M.words(e)) {
        const x = to[from.indexOf(w)], own = L.orig(w, "clip-path");
        if (!x) continue;
        if (own) x.style.setProperty("clip-path", own); else x.style.removeProperty("clip-path");
      }
      if (c.tint) M.tint(c.copies[i], e, c.tint);
    });
  };
  M.over = function (a, b) {
    // is b painted over a? The two branches below their common parent: z-index first, then the order in the page
    let p = a, q = b;
    while (p.parentElement && !p.parentElement.contains(b)) p = p.parentElement;
    while (q.parentElement && !q.parentElement.contains(a)) q = q.parentElement;
    const zp = parseInt(getComputedStyle(p).zIndex) || 0, zq = parseInt(getComputedStyle(q).zIndex) || 0;
    if (zp !== zq) return zq > zp;
    return !!(p.compareDocumentPosition(q) & Node.DOCUMENT_POSITION_FOLLOWING);
  };
  M.findCard = function (layers, avoid) {
    // the main painted box / picture of a scene (a card, a phone, a chart panel), else null; in a pile, one that lies on top
    let best = null, bs = 0;
    const found = [];
    for (const s of layers) {
      for (const el of s.querySelectorAll("*")) {
        if (L.skip(el) || el instanceof SVGElement) continue;
        if (avoid && (avoid === el || el.contains(avoid) || avoid.contains(el))) continue;
        const tag = el.tagName.toLowerCase();
        const cs = getComputedStyle(el);
        const media = tag === "img" || tag === "video" || tag === "canvas";
        const painted = L.painted(cs.backgroundColor) || (cs.backgroundImage && cs.backgroundImage !== "none" && /url\(/.test(cs.backgroundImage));
        if (!media && !painted) continue;
        if (L.alpha(el) < 0.6) continue;
        const b = L.rect(el);
        const a = b.w * b.h;
        if (b.w < 80 || b.h < 60 || a < L.W * L.H * 0.02 || a > L.W * L.H * 0.5) continue;
        if (b.x < -10 || b.y < -10 || b.x + b.w > L.W + 10 || b.y + b.h > L.H + 10) continue;
        if (b.w > L.W * 0.97 || b.h > L.H * 0.97) continue;            // from edge to edge: part of the page, not a thing on it
        const hasText = !!el.textContent.trim();
        const score = a * (media ? 1.2 : 1) * (hasText ? 1.2 : 1) * ((parseFloat(cs.borderTopLeftRadius) || 0) > 0 ? 1.1 : 1);
        found.push({ el: el, b: b, r: parseFloat(cs.borderTopLeftRadius) || 0, score: score, says: hasText || media });
      }
    }
    for (const c of found) {
      const covered = found.some(function (o) {
        if (o === c || o.el.contains(c.el) || c.el.contains(o.el)) return false;
        const w = Math.min(c.b.x + c.b.w, o.b.x + o.b.w) - Math.max(c.b.x, o.b.x), h = Math.min(c.b.y + c.b.h, o.b.y + o.b.h) - Math.max(c.b.y, o.b.y);
        return w > 0 && h > 0 && w * h > 0.4 * c.b.w * c.b.h && M.over(c.el, o.el);
      });
      const score = covered ? c.score * 0.2 : c.score;
      if (score > bs) { bs = score; best = { el: c.el, b: c.b, r: c.r, says: c.says }; }
    }
    if (best) {
      const group = M.withWords(best.el, best.b);
      if (group !== best.el) best.says = true;
      best.el = group;
    }
    return best;
  };
  M.withWords = function (el, b) {
    // an empty sheet whose words are laid over it as its neighbours (not inside it): the group they form is the card
    const p = el.parentElement;
    if (el.firstElementChild || el.textContent.trim() || /^(img|video|canvas)$/i.test(el.tagName)) return el;
    if (!p || p === L.root() || /\bclip\b|\bstage\b/.test(p.className || "") || !p.textContent.trim()) return el;
    for (const k of p.children) {
      const q = L.rect(k);
      if (q.w * q.h > 0 && (q.x < b.x - 12 || q.y < b.y - 12 || q.x + q.w > b.x + b.w + 12 || q.y + q.h > b.y + b.h + 12)) return el;
    }
    return p;
  };
  M.pushes = function (el) {
    // can this thing be seen, and is it big enough to push something? A digit of a number is part of it; small bare labels push nothing
    if (el.closest("[data-word]") || !L.inView(el)) return false;
    const parts = [el, ...el.querySelectorAll("*")];
    const solid = parts.some(function (x) {
      const cs = getComputedStyle(x);
      return /^(img|svg|canvas|video)$/i.test(x.tagName) || L.painted(cs.backgroundColor) || /url\(/.test(cs.backgroundImage);
    });
    if (solid) return true;
    if (/^[\d.,%+\u2212-]$/.test(L.seen(el))) return false;
    return Math.max(0, ...parts.filter(x => L.ownText(x)).map(x => parseFloat(getComputedStyle(x).fontSize) || 0)) >= 0.07 * Math.min(L.W, L.H);
  };
  M.findGroup = function (layers) {
    // the next beat's row of like things: >= 3 visible siblings of one kind and about the same size (cards, chips, icons, bars)
    const rows = new Map();
    for (const s of layers) {
      for (const el of s.querySelectorAll("*")) {
        if (L.skip(el)) continue;
        if (el instanceof SVGElement && el.tagName.toLowerCase() !== "svg") continue;
        if (L.alpha(el) < 0.3) continue;
        const b = L.rect(el);
        const a = b.w * b.h;
        const small = Math.min(L.W, L.H) * 0.05;                     // axis labels and the like push nothing
        if (b.w < small || b.h < small || a < L.W * L.H * 0.0025 || a > L.W * L.H * 0.16) continue;
        if (b.x < -4 || b.y < -4 || b.x + b.w > L.W + 4 || b.y + b.h > L.H + 4) continue;
        const p = el.parentElement;
        if (!p || !M.pushes(el)) continue;
        const kind = el.tagName + "." + (el.getAttribute("class") || "").trim().split(/\s+/)[0].replace(/\d+/g, "");
        if (!rows.has(p)) rows.set(p, new Map());
        if (!rows.get(p).has(kind)) rows.get(p).set(kind, []);
        rows.get(p).get(kind).push({ el: el, b: b });
      }
    }
    let best = null, bs = 0;
    for (const list of [...rows.values()].flatMap(kinds => [...kinds.values()])) {
      if (list.length < 3) continue;
      const ws = list.map(x => x.b.w).sort((a, b) => a - b), hs = list.map(x => x.b.h).sort((a, b) => a - b);
      const mw = ws[Math.floor(ws.length / 2)], mh = hs[Math.floor(hs.length / 2)];
      const like = list.filter(x => Math.abs(x.b.w - mw) <= 0.3 * mw && Math.abs(x.b.h - mh) <= 0.3 * mh);
      if (like.length < 3 || like.length > 12) continue;        // of a wall of a hundred tiles nothing marches
      if (mw > 5 * mh && mw > 0.25 * L.W) continue;              // the lines of a table: they would march through one another
      const items = like;
      let area = 0, over = 0;
      for (let i = 0; i < items.length; i++) {
        const q = items[i].b;
        area += q.w * q.h;
        for (let j = i + 1; j < items.length; j++) {
          const r = items[j].b;
          over += Math.max(0, Math.min(q.x + q.w, r.x + r.w) - Math.max(q.x, r.x)) * Math.max(0, Math.min(q.y + q.h, r.y + r.h) - Math.max(q.y, r.y));
        }
      }
      if (over > 0.3 * area) continue;               // layers of one thing (outline, light and face of a letter), not a row
      const score = area * Math.pow(items.length, 0.6);
      if (score > bs) { bs = score; best = items; }
    }
    return best;
  };
  M.easeExpo = u => u <= 0 ? 0 : u >= 1 ? 1 : (u < 0.5 ? Math.pow(2, 20 * u - 10) / 2 : (2 - Math.pow(2, -20 * u + 10)) / 2);
  M.backOut = function (u, s) { const c = s === undefined ? 1.2 : s; const v = u - 1; return 1 + (c + 1) * v * v * v + c * v * v; };
  return M;
})();
"""


def _emit(X, P, body, kind):
    X.css("tr5", T5.CSS)
    X.css("tr7", CSS)
    cid = X.uid("tr7")
    P["cid"] = cid
    X.clip(cid, P["t0"], P["t1"] - P["t0"] + 0.04, "", f"tr5 tr7 tr7-{kind}", T5.height(X, P, kind))
    pre = T5.PRE.replace("__P__", json.dumps(P, ensure_ascii=False)) + "const M = window.H9T7;\n"
    X.tw(T5.LIB + LIB7 + pre + body + T5.POST)


def _run(X, t, kind, dflt, pre, body, sfx, extend_out=True, hold=0.0, extra=None):
    P = T5._prep(X, t, kind, dflt, pre, extend_out, hold)
    if P is None:
        return None
    if extra:
        P.update(extra)
    _emit(X, P, body, kind)
    T5.arrivals.hush(X, P)
    role, vol = sfx
    X.sfx(t, role, vol, at="hit")
    return P


def _nb(X):
    return T2._beat(X, 0)


def _choice(kind, nb, key, allowed, dflt):
    v = nb.get(key)
    if v is None:
        return dflt
    if v not in allowed:
        raise SystemExit(f"转场 {kind}：{key} 只能是 {' / '.join(map(str, allowed))}，现在是 {v!r}")
    return v


def _num(kind, nb, key, lo, hi, dflt):
    v = nb.get(key)
    if v is None:
        return dflt
    try:
        f = float(v)
    except (TypeError, ValueError):
        raise SystemExit(f"转场 {kind}：{key} 要写数字（{lo}–{hi}），现在是 {v!r}")
    if not lo <= f <= hi:
        raise SystemExit(f"转场 {kind}：{key} = {f} 超出范围，写 {lo}–{hi}（默认 {dflt}）")
    return f


def _str(kind, nb, key):
    v = nb.get(key)
    if v is None:
        return None
    if not isinstance(v, str) or not v.strip():
        raise SystemExit(f"转场 {kind}：{key} 要写一个选择器或上一拍里的一个词（字符串），现在是 {v!r}")
    return v.strip()


COLOR_RX = re.compile(r"^(#[0-9a-fA-F]{3}|#[0-9a-fA-F]{6}|rgba?\([\d\s.,%]+\)|var\(--[\w-]+\))$")


# ------------------------------------------------------------------------------------------------ field_cascade
JS_FIELD = r"""
function groundEl(list) {
  for (const e of list) {
    if (L.painted(getComputedStyle(e).backgroundColor)) return e;
    const st = e.querySelector(".stage, .fx, .scr-root");
    if (st && L.painted(getComputedStyle(st).backgroundColor)) return st;
  }
  return list[0] || null;
}
function build() {
  const st = {};
  const hor = P.dir === "left" || P.dir === "right";
  st.hor = hor;
  st.Lax = hor ? W : H;
  st.sk = 0.07 * (hor ? H : W);            // the field edges lean a little (a sheet, not a wipe bar)
  const gOut = L.ground(OUT), gIn = L.ground(INN);
  const acc = M.tok("accent", "#e2321f");
  let c1 = (P.colors && P.colors[0]) || acc;
  if (/^var\(/.test(c1)) c1 = M.tok(c1.replace(/^var\(--|\)$/g, ""), acc);
  if (!P.colors && (M.ratio(c1, gOut) < 1.3 || M.ratio(c1, gIn) < 1.3)) c1 = M.pick(gOut, [M.tok("accent2", acc), M.tok("fg", "#111"), "#111111", "#f4f1ea"]);
  st.c1 = c1;
  st.c2 = P.colors && P.colors[1] ? P.colors[1] : null;
  if (st.c2 && /^var\(/.test(st.c2)) st.c2 = M.tok(st.c2.replace(/^var\(--|\)$/g, ""), gIn);
  if (st.c2) { st.gEl = groundEl(INN); st.gOrig = st.gEl ? getComputedStyle(st.gEl).backgroundColor : gIn; }
  const cv = document.createElement("canvas");
  cv.className = "t5-cv";
  cv.width = W; cv.height = H;
  box.appendChild(cv);
  st.cv = cv; st.x = cv.getContext("2d");
  let an = P.anchor ? M.sel(OUT, P.anchor) : null;
  if (!an) { const h = M.hero(OUT); if (h) an = M.block(M.whole(h.el)); }
  if (an) {
    const ab = M.ink(an);
    const tIn = M.hero(INN);
    const inkIn = tIn ? getComputedStyle(tIn.el).color : M.tok("fg", "#111");
    const k1 = M.pick(c1, [gOut, getComputedStyle(an).color, "#ffffff", "#111111"]);
    const k2 = M.ratio(inkIn, st.c2 || gIn) >= 3 ? inkIn : M.pick(st.c2 || gIn, ["#ffffff", "#111111", inkIn]);
    const a1 = M.solo(OUT, an), a2 = M.solo(OUT, an);
    for (const [a, k] of [[a1, k1], [a2, k2]]) {
      a.copies.forEach((c, i) => M.tint(c, a.els[i], k));
      a.wrap.style.clipPath = "inset(100% 0 0 0)";
      box.appendChild(a.wrap);
    }
    st.a1 = a1; st.a2 = a2;
    // on the new page the kept word stays for a moment, where that page has no words of its own
    const inWay = q => q.x < ab.x + ab.w && ab.x < q.x + q.w && q.y < ab.y + ab.h && ab.y < q.y + q.h;
    st.room = !L.texts(INN, false).some(w => inWay(w.b));
    // the moment the new page's edge reaches the middle of the kept word
    const cx = ab.x + ab.w / 2, cy = ab.y + ab.h / 2;
    const mid = P.dir === "right" ? cx : P.dir === "left" ? W - cx : P.dir === "down" ? cy : H - cy;
    let a = P.t0, b = P.tm;
    for (let k = 0; k < 24; k++) {
      const t = (a + b) / 2;
      if (fronts(st, t)[1] < mid) a = t; else b = t;
    }
    st.met = b;
  }
  return st;
}
function pt(p, c) {
  // a point on the edge line at axis position p (0 = the side the fields come from), cross fraction c (0..1)
  const a = p + S.sk * (0.5 - c);
  if (P.dir === "right") return [a, c * H];
  if (P.dir === "left") return [W - a, c * H];
  if (P.dir === "down") return [c * W, a];
  return [c * W, H - a];
}
function band(pa, pb) {
  const q = [pt(pa, 0), pt(pb, 0), pt(pb, 1), pt(pa, 1)];
  return q;
}
function poly(q) { return "polygon(" + q.map(v => v[0].toFixed(1) + "px " + v[1].toFixed(1) + "px").join(",") + ")"; }
function fillBand(x, q, style) {
  x.beginPath(); x.moveTo(q[0][0], q[0][1]);
  for (let i = 1; i < q.length; i++) x.lineTo(q[i][0], q[i][1]);
  x.closePath(); x.fillStyle = style; x.fill();
}
function shadowAhead(x, p, len, a) {
  // a soft cast shadow on the scene just ahead of an edge (the field is a sheet lying over it)
  const q = band(p, p + len);
  const g0 = pt(p, 0.5), g1 = pt(p + len, 0.5);
  const g = x.createLinearGradient(g0[0], g0[1], g1[0], g1[1]);
  g.addColorStop(0, "rgba(0,0,0," + a.toFixed(3) + ")");
  g.addColorStop(0.35, "rgba(0,0,0," + (a * 0.45).toFixed(3) + ")");
  g.addColorStop(1, "rgba(0,0,0,0)");
  fillBand(x, q, g);
}
function edgeLine(x, p, col, w) {
  const a = pt(p, -0.05), b = pt(p, 1.05);
  x.beginPath(); x.moveTo(a[0], a[1]); x.lineTo(b[0], b[1]);
  x.strokeStyle = col; x.lineWidth = w; x.stroke();
}
const EZ = u => 0.55 * M.easeExpo(u) + 0.45 * L.p3io(u);
function fronts(st, time) {
  // where the edges of the two fields are along the sweep
  const span = P.tm - P.t0;
  const lag = Math.min(0.1, Math.max(0.05, span * 0.16));
  const u1 = L.clamp((time - P.t0) / (span * 0.76));
  const u2 = L.clamp((time - P.t0 - lag) / (span - lag));
  const full = st.Lax + st.sk;
  const p1 = -st.sk / 2 + EZ(u1) * full;
  // field 2 follows close behind: the secondary band is never wider than 42 % of the frame
  const p2 = Math.min(p1, Math.max(-st.sk / 2 + EZ(u2) * full, p1 - 0.42 * st.Lax));
  return [p1, p2];
}
function draw(time) {
  if (!S) S = build();
  const lo = -S.sk, hi = S.Lax + S.sk;
  const f = fronts(S, time), p1 = f[0], p2 = f[1];
  const done1 = p1 >= S.Lax + S.sk / 2 - 0.5, none2 = p2 <= -S.sk / 2 + 0.5, done2 = p2 >= S.Lax + S.sk / 2 - 0.5;
  for (const e of OUT) L.set(e, "clip-path", done1 ? "inset(100% 0 0 0)" : poly(band(p1, hi)));
  for (const e of INN) L.set(e, "clip-path", none2 ? "inset(100% 0 0 0)" : done2 ? "none" : poly(band(lo, p2)));
  const x = S.x;
  x.clearRect(0, 0, W, H);
  if (!done2) {
    if (p1 > p2 + 0.5) fillBand(x, band(p2, p1), S.c1);
    if (!done1) shadowAhead(x, p1, Math.max(40, S.Lax * 0.045), 0.22);
    if (!none2) {
      shadowAhead(x, p2, Math.max(30, S.Lax * 0.03), 0.32);
      edgeLine(x, p2, "rgba(255,255,255,.28)", 2);
    }
    if (!done1) edgeLine(x, p1, "rgba(255,255,255,.22)", 1.5);
  }
  if (S.a1) {
    S.a1.wrap.style.clipPath = p1 > p2 + 0.5 ? poly(band(p2, p1)) : "inset(100% 0 0 0)";
    S.a2.wrap.style.clipPath = none2 || !S.room ? "inset(100% 0 0 0)" : poly(band(lo, p2));
    // once field 2 has reached it, the kept word bows out (it was the outgoing beat's) and leaves the place to the new page
    S.a2.wrap.style.opacity = (1 - L.smooth(S.met, S.met + 0.2, time)).toFixed(3);
  }
  if (S.c2 && S.gEl) {
    const v = L.smooth(P.tm, P.t1, time);
    L.set(S.gEl, "background-color", v <= 0 ? S.c2 : L.mix(S.c2, S.gOrig, v));
  }
}
function reset() {
  resetAll();
  if (S) { if (S.gEl) L.back(S.gEl); box.innerHTML = ""; S = null; }
}
"""

# ------------------------------------------------------------------------------------------------ occluder_pass
JS_OCC = r"""
function build() {
  const st = {};
  const gOut = L.ground(OUT), gIn = L.ground(INN);
  const dark = L.lum(gOut) <= L.lum(gIn) ? gOut : gIn;
  // the occluder is as dark as the darker beat (a near object in shade): the frame it covers never flashes
  const base = P.tint || L.mix(dark, "#000", L.lum(dark) > 0.4 ? 0.12 : 0.2);
  st.base = base;
  const Wo = (P.portrait ? 0.46 : 0.42) * W;
  st.Wo = Wo;
  const blur = P.blur;
  st.sgn = P.dir === "left" ? -1 : 1;
  const sh = (c, k) => k < 0 ? L.mix(c, "#000", -k) : L.mix(c, "#fff", k);
  // a broad dark halo around the object: near the lens it takes light off the scene behind it
  const halo = document.createElement("div");
  halo.className = "t7-abs";
  halo.style.cssText += "width:" + (Wo * 2.6).toFixed(0) + "px;height:" + (H * 1.2).toFixed(0) + "px;top:" + (-H * 0.1).toFixed(0) + "px;" +
    "background:radial-gradient(ellipse 50% 60% at 50% 50%, rgba(0,0,0,.30), rgba(0,0,0,.12) 55%, rgba(0,0,0,0) 75%);";
  box.appendChild(halo);
  const occ = document.createElement("div");
  occ.className = "t7-abs";
  occ.style.cssText += "width:" + Wo.toFixed(0) + "px;height:" + (H * 1.24).toFixed(0) + "px;top:" + (-H * 0.12).toFixed(0) + "px;" +
    "filter:blur(" + blur + "px);";
  const shape = P.shape;
  if (shape === "pillar") {
    // a round column: dark rims, a lit flank, a narrow specular stripe
    occ.style.background = "linear-gradient(90deg, " + sh(base, -0.5) + " 0%, " + sh(base, -0.18) + " 14%, " + base + " 30%, " +
      sh(base, 0.16) + " 47%, " + sh(base, 0.3) + " 52%, " + sh(base, 0.1) + " 58%, " + base + " 72%, " + sh(base, -0.35) + " 90%, " + sh(base, -0.6) + " 100%)";
  } else if (shape === "card") {
    const cc = L.mix(M.tok("card", base), base, 0.55);
    occ.style.background = "linear-gradient(100deg, " + sh(cc, -0.25) + ", " + cc + " 35%, " + sh(cc, 0.12) + " 60%, " + sh(cc, -0.3) + ")";
    occ.style.borderRadius = (Wo * 0.08).toFixed(0) + "px";
    occ.style.boxShadow = "inset 6px 0 0 " + sh(cc, 0.35) + ", inset -10px 0 18px rgba(0,0,0,.35)";
    occ.style.transform = "rotate(7deg)";
    st.rot = 7;
  } else if (shape === "leaf") {
    const ns = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(ns, "svg");
    svg.setAttribute("viewBox", "0 0 100 240");
    svg.setAttribute("preserveAspectRatio", "none");
    svg.style.cssText = "position:absolute;left:-30%;top:0;width:160%;height:100%;overflow:visible;";
    const gid = P.cid + "_lg";
    svg.innerHTML = '<defs><linearGradient id="' + gid + '" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="' + sh(base, -0.4) + '"/>' +
      '<stop offset="0.5" stop-color="' + sh(base, 0.14) + '"/><stop offset="1" stop-color="' + sh(base, -0.45) + '"/></linearGradient></defs>' +
      '<path d="M50 -10 C 92 40, 96 150, 52 250 C 6 150, 8 40, 50 -10 Z" fill="url(#' + gid + ')"/>' +
      '<path d="M8 60 C 40 80, 60 120, 96 200 L 70 240 C 40 170, 20 120, -6 100 Z" fill="' + sh(base, -0.25) + '" opacity=".9"/>' +
      '<path d="M50 -6 C 54 80, 52 160, 50 248" stroke="' + sh(base, 0.3) + '" stroke-width="1.6" fill="none"/>';
    occ.appendChild(svg);
    occ.style.transform = "rotate(-10deg)";
    st.rot = -10;
  } else {
    occ.style.background = "url(" + P.image + ") center / cover no-repeat, " + base;
    const dim = document.createElement("i");
    dim.className = "t7-abs";
    dim.style.cssText += "width:100%;height:100%;background:linear-gradient(90deg, rgba(0,0,0,.55), rgba(0,0,0,.25) 40%, rgba(0,0,0,.6));";
    occ.appendChild(dim);
  }
  box.appendChild(occ);
  st.occ = occ; st.halo = halo;
  st.v = W * 0.09;                                   // the camera's truck: 9 % of the frame width per second
  return st;
}
function draw(time) {
  if (!S) S = build();
  const T = P.t1 - P.t0;
  const u = L.clamp((time - P.t0) / T);
  // the near object crosses at an almost constant speed (a camera move, not a wipe), centred on the cut
  const m = 0.8 * u + 0.2 * L.p2io(u);
  const a0 = -S.Wo * 0.75, a1 = W + S.Wo * 0.75;
  const pos = L.lerp(a0, a1, m);                       // centre of the object along its travel, from its entry side
  const cx = S.sgn > 0 ? pos : W - pos;
  S.occ.style.left = (cx - S.Wo / 2).toFixed(1) + "px";
  S.halo.style.left = (cx - S.Wo * 1.3).toFixed(1) + "px";
  // both scenes truck the same way as the object, much slower (parallax); the incoming one eases to rest
  const dt = time - P.t0;
  const offOut = S.sgn * S.v * dt;
  const Din = S.v * T / 2;
  const offIn = -S.sgn * Din * (1 - u) * (1 - u);
  for (const e of OUT) {
    L.set(e, "transform", "translateX(" + offOut.toFixed(2) + "px)" + L.pushT(e, u));
    const lx = cx - offOut;
    L.set(e, "clip-path", S.sgn > 0 ? "inset(0 0 0 " + Math.max(0, lx).toFixed(1) + "px)" : "inset(0 " + Math.max(0, W - lx).toFixed(1) + "px 0 0)");
  }
  for (const e of INN) {
    L.set(e, "transform", "translateX(" + offIn.toFixed(2) + "px)");
    const lx = cx - offIn;
    L.set(e, "clip-path", S.sgn > 0 ? "inset(0 " + Math.max(0, W - lx).toFixed(1) + "px 0 0)" : "inset(0 0 0 " + Math.max(0, lx).toFixed(1) + "px)");
  }
}
function reset() {
  resetAll();
  if (S) { box.innerHTML = ""; S = null; }
}
"""

# ------------------------------------------------------------------------------------------------ out_of_screen
JS_OOS = r"""
const PERS = 1600;
function build() {
  const st = {};
  st.dev = P.device || (P.portrait ? "phone" : "browser");
  let it = P.item ? M.sel(OUT, P.item) : null;
  let cardOut = null, cardIn = null;
  const main = function (list) {
    // the card of a page, or its largest words when the only box on it is a plain shape
    const h = M.hero(list), big = !!h && h.fs > Math.min(W, H) * 0.06;
    let card = M.findCard(list);
    if (card) {
      const w = M.whole(card.el);                        // a tile of a number laid in tiles: the number
      if (w !== card.el) card = { el: w, b: L.rect(w), r: card.r, says: true };
      if (card.says || !big) return { card: card, el: card.el };
    }
    if (!h || h.fs <= Math.min(W, H) * 0.035) return { card: null, el: null };                 // a page number is no slot to fly to
    const w = M.whole(h.el), g = M.grounded(w, L.ground(list));
    return { card: null, el: g === w ? M.lines(w) : g };
  };
  if (!it) { const m = main(OUT); cardOut = m.card; it = m.el; }
  let to = P.to ? M.sel(INN, P.to) : null;
  if (!to && it) { const m = main(INN); cardIn = m.card; to = m.el; }      // nothing flies: the page just falls back
  st.it = it; st.to = to;
  const solid = el => L.painted(getComputedStyle(el).backgroundColor);
  const image = el => /^(img|video|canvas|svg)$/i.test(el.tagName);
  // what throws the shadow: a painted card is a plain rectangle; words and pictures (a cut-out person) throw their own shape
  const cast = (el, card) => !el ? "" : solid(el) ? "box" : card || image(el) ? "picture" : "words";
  st.cast = cast(it, cardOut); st.toCast = cast(to, cardIn);
  st.type = st.cast === "words";
  st.ib = cardOut ? cardOut.b : it ? (st.type ? M.ink(it) : L.rect(it)) : { x: W * 0.3, y: H * 0.38, w: W * 0.4, h: H * 0.18 };
  st.tb = cardIn ? cardIn.b : to ? L.rect(to) : (P.portrait ? { x: W * 0.12, y: H * 0.58, w: W * 0.76, h: H * 0.2 } : { x: W * 0.55, y: H * 0.3, w: W * 0.36, h: H * 0.4 });
  st.kmax = Math.max(1.06, Math.min(1.3, W * 0.96 / Math.max(1, st.ib.w), H * 0.8 / Math.max(1, st.ib.h)));
  st.dimMax = L.lum(L.ground(INN)) > 0.45 ? 0.3 : 0.55;
  st.radius = cardOut ? cardOut.r : it ? (parseFloat(getComputedStyle(it).borderTopLeftRadius) || 0) : 18;
  const gIn = L.ground(INN);
  // the dim over the incoming scene while the device is still in front of it
  const dim = document.createElement("div");
  dim.className = "t7-abs";
  dim.style.cssText += "width:" + W + "px;height:" + H + "px;background:#000;";
  box.appendChild(dim);
  st.dim = dim;
  // the device: a live copy of the outgoing frame in a bezel (the item's place on it left empty)
  if (it) st.ic = M.solo(OUT, it);
  if (to) st.tc = M.solo(INN, to);
  const plane = document.createElement("div");
  plane.className = "t7-abs";
  plane.style.cssText += "width:" + W + "px;height:" + H + "px;transform-origin:50% 50%;";
  const scr = document.createElement("div");
  scr.className = "t7-abs";
  scr.style.cssText += "width:" + W + "px;height:" + H + "px;overflow:hidden;background:" + L.ground(OUT) + ";";
  const snap = L.snap(OUT);
  scr.appendChild(snap);
  const shade = document.createElement("i");
  shade.className = "t7-abs";
  shade.style.cssText += "width:100%;height:100%;display:block;background:#000;opacity:0;";
  scr.appendChild(shade);
  const glare = document.createElement("i");
  glare.className = "t7-abs";
  glare.style.cssText += "width:100%;height:100%;display:block;opacity:0;background:linear-gradient(160deg, rgba(255,255,255,.22), rgba(255,255,255,0) 38%);";
  scr.appendChild(glare);
  const bez = document.createElement("div");
  bez.className = "t7-abs";
  bez.style.cssText += "width:" + W + "px;height:" + H + "px;opacity:0;";
  plane.appendChild(bez);
  plane.appendChild(scr);
  if (st.dev === "browser") {
    const bar = document.createElement("div");
    bar.className = "t7-abs";
    const bh = Math.round(H * 0.075);
    bar.style.cssText += "width:" + W + "px;height:" + bh + "px;top:" + (-bh) + "px;background:#1b1c20;border-radius:" + Math.round(bh * 0.5) + "px " + Math.round(bh * 0.5) + "px 0 0;opacity:0;";
    bar.innerHTML = '<i style="position:absolute;left:' + bh * 0.55 + 'px;top:' + bh * 0.36 + 'px;width:' + bh * 0.28 + 'px;height:' + bh * 0.28 + 'px;border-radius:50%;background:#ff5f57;display:block"></i>' +
      '<i style="position:absolute;left:' + bh * 1.0 + 'px;top:' + bh * 0.36 + 'px;width:' + bh * 0.28 + 'px;height:' + bh * 0.28 + 'px;border-radius:50%;background:#febc2e;display:block"></i>' +
      '<i style="position:absolute;left:' + bh * 1.45 + 'px;top:' + bh * 0.36 + 'px;width:' + bh * 0.28 + 'px;height:' + bh * 0.28 + 'px;border-radius:50%;background:#28c840;display:block"></i>' +
      '<i style="position:absolute;left:' + bh * 2.3 + 'px;right:' + bh * 2.3 + 'px;top:' + bh * 0.25 + 'px;height:' + bh * 0.5 + 'px;border-radius:' + bh * 0.25 + 'px;background:#2c2d33;display:block"></i>';
    plane.appendChild(bar);
    st.bar = bar;
  } else {
    const notch = document.createElement("i");
    notch.className = "t7-abs";
    notch.style.cssText += "left:" + (W / 2 - W * 0.09) + "px;top:" + (H * 0.018) + "px;width:" + (W * 0.18) + "px;height:" + (W * 0.05) + "px;border-radius:" + (W * 0.025) + "px;background:#0b0b0d;display:block;opacity:0;";
    plane.appendChild(notch);
    st.notch = notch;
  }
  box.appendChild(plane);
  st.plane = plane; st.scr = scr; st.snap = snap; st.shade = shade; st.glare = glare; st.bez = bez;
  // the flying item: its contact shadow, its copy, and the slot's copy it turns into
  const shadow = document.createElement("div");
  shadow.className = "t7-abs";
  shadow.style.cssText += "background:rgba(0,0,0,.55);";
  box.appendChild(shadow);
  st.shadow = shadow;
  if (st.ic) { st.ic.wrap.style.transformOrigin = "0 0"; box.appendChild(st.ic.wrap); }
  if (st.tc) { st.tc.wrap.style.transformOrigin = "0 0"; st.tc.wrap.style.opacity = "0"; box.appendChild(st.tc.wrap); }
  return st;
}
function place(wrap, src, cx, cy, k, op) {
  // draw the copy whose element sits at rect src so that its centre is at (cx, cy) and it is k times its size
  const tx = cx - k * (src.x + src.w / 2), ty = cy - k * (src.y + src.h / 2);
  wrap.style.transform = "translate(" + tx.toFixed(2) + "px," + ty.toFixed(2) + "px) scale(" + k.toFixed(5) + ")";
  if (op !== undefined) wrap.style.opacity = op.toFixed(3);
}
function draw(time) {
  if (!S) S = build();
  L.hide(OUT);
  if (S.it) M.away(S.it, S.ic);
  if (S.to) M.away(S.to, S.tc);
  if (S.tc) M.soloSync(S.tc, S.to);
  const T = P.t1 - P.t0;
  const u = L.clamp((time - P.t0) / T);
  // phases on the window (0..1): lift 0–0.42 · device falls 0.3–0.74 · flight 0.62–0.92 · settle to 1
  const lift = L.p2o(L.clamp(u / 0.42));
  const fall = L.p2io(L.clamp((u - 0.3) / 0.44));
  const fly = L.clamp((u - 0.62) / 0.3);
  const settle = L.clamp((u - 0.62) / 0.38);
  // ---- the device plane: recedes a little at once (the next scene shows around it), then hinges back on its bottom edge
  const s0 = L.lerp(1, P.portrait ? 0.74 : 0.7, L.p2o(L.clamp(u / 0.5)));
  const ang = 40 * fall + 22 * L.p2i(L.clamp((u - 0.7) / 0.3));
  const drop = H * 0.16 * L.p2i(L.clamp((u - 0.62) / 0.38));
  const ty = (P.portrait ? -H * 0.02 : 0) + drop;
  const tx = P.portrait ? 0 : -W * 0.08 * L.smooth(0, 0.5, u);
  S.plane.style.transform = "translate(" + tx.toFixed(1) + "px," + ty.toFixed(1) + "px) scale(" + s0.toFixed(4) + ") perspective(" + PERS + "px) translateY(" + (H / 2) + "px) rotateX(" + ang.toFixed(2) + "deg) translateY(" + (-H / 2) + "px)";
  S.plane.style.opacity = (1 - L.smooth(0.8, 1, u)).toFixed(3);
  const bz = L.smooth(0, 0.3, u);
  const rad = (S.dev === "phone" ? W * 0.075 : W * 0.012) * bz;
  S.scr.style.borderRadius = rad.toFixed(1) + "px";
  S.bez.style.opacity = bz.toFixed(3);
  S.bez.style.borderRadius = rad.toFixed(1) + "px";
  const ring = (S.dev === "phone" ? W * 0.028 : W * 0.006);
  S.bez.style.boxShadow = "0 0 0 " + ring.toFixed(1) + "px #0d0e11, 0 0 0 " + (ring + 2).toFixed(1) + "px #3a3c42, 0 " + (H * 0.05).toFixed(0) + "px " + (H * 0.08).toFixed(0) + "px rgba(0,0,0,.55)";
  if (S.notch) S.notch.style.opacity = bz.toFixed(3);
  if (S.bar) S.bar.style.opacity = bz.toFixed(3);
  S.shade.style.opacity = (0.5 * fall).toFixed(3);
  S.glare.style.opacity = (0.9 * L.smooth(0.1, 0.5, u) * (1 - fall * 0.6)).toFixed(3);
  L.sync(S.snap);
  // ---- the scene behind comes up as the device leaves
  S.dim.style.opacity = (S.dimMax * (1 - L.smooth(0.55, 0.9, u))).toFixed(3);
  // ---- the item: z-lift only (its size grows by perspective about the frame centre), then a raised arc into its slot
  const ib = S.ib, tb = S.tb;
  const kz = 1 + (S.kmax - 1) * lift;                 // = PERS / (PERS - z): 1 → 1.3 (less for an item that already fills the frame)
  const inside = function (c, half, near, far, size) {      // it comes forward but does not leave the frame
    const lo = Math.min(near, size * 0.02) + half, hi = size - Math.min(far, size * 0.02) - half;
    return lo > hi ? c : L.clamp(c, lo, hi);
  };
  const c0x = inside(W / 2 + (ib.x + ib.w / 2 - W / 2) * kz, ib.w * kz / 2, ib.x, W - ib.x - ib.w, W);
  const c0y = inside(H / 2 + (ib.y + ib.h / 2 - H / 2) * kz, ib.h * kz / 2, ib.y, H - ib.y - ib.h, H);
  const fx = L.p2io(fly), fy = L.p3io(fly);
  const c1x = tb.x + tb.w / 2, c1y = tb.y + tb.h / 2;
  const arc = -Math.min(H, W) * 0.08 * Math.sin(Math.PI * fly);
  const cx = L.lerp(c0x, c1x, fx), cy = L.lerp(c0y, c1y, fy) + arc;
  // the size: the item's (×1.3) to the slot's, landing with a 3 % overshoot
  const kItem0 = kz;
  const kTo = Math.min(tb.w / Math.max(1, ib.w), tb.h / Math.max(1, ib.h));
  const sz = M.backOut(L.clamp(settle / 0.82), 1.0);
  const kI = L.lerp(kItem0, kTo, fly < 1 ? L.p2io(fly) : 1) * (fly < 1 ? 1 : 1 + (sz - 1));
  const hand = L.smooth(0.35, 0.8, fly);              // the item turns into the slot's own element in flight
  if (S.ic) place(S.ic.wrap, ib, cx, cy, kI * (1 + 0.0 * hand), 1 - hand);
  if (S.tc) {
    const kT0 = Math.min(ib.w * kItem0 / Math.max(1, tb.w), ib.h * kItem0 / Math.max(1, tb.h));
    const over = fly >= 1 ? sz : 1;
    const kT = L.lerp(kT0, 1, fly < 1 ? L.p2io(fly) : 1) * over;
    place(S.tc.wrap, tb, cx, cy, kT, S.ic ? hand : L.smooth(0.0, 0.4, fly));
  }
  // ---- contact shadow: wide and soft while lifted, tight at the landing
  const z = 1 - 1 / kz;
  const hgt = Math.max(z * 3, fly > 0 ? (1 - fly) * 0.9 : 0);
  const wNow = (fly > 0.5 && S.tc ? tb.w : ib.w) * (fly > 0.5 && S.tc ? 1 : kI);
  const hNow = (fly > 0.5 && S.tc ? tb.h : ib.h) * (fly > 0.5 && S.tc ? 1 : kI);
  const sd = S.shadow.style;
  sd.left = (cx - wNow / 2 + 6).toFixed(1) + "px";
  sd.top = (cy - hNow / 2 + 10 + 60 * hgt).toFixed(1) + "px";
  sd.width = wNow.toFixed(1) + "px"; sd.height = hNow.toFixed(1) + "px";
  sd.borderRadius = (S.radius * kI).toFixed(1) + "px";
  sd.filter = "blur(" + (8 + 40 * hgt).toFixed(1) + "px)";
  const deep = 0.55 * (1 - 0.45 * hgt) * (1 - L.smooth(0.9, 1, u));
  sd.opacity = (fly > 0.5 && S.tc ? S.toCast : S.cast) === "box" ? deep.toFixed(3) : "0";
  const shape = function (kind) {
    if (kind !== "words" && kind !== "picture") return "none";
    const big = kind === "picture";
    const low = big ? 8 + 44 * hgt : 4 + 26 * hgt, soft = big ? 6 + 26 * hgt : 3 + 14 * hgt, dark = big ? deep : deep * 0.8;
    return "drop-shadow(0 " + low.toFixed(1) + "px " + soft.toFixed(1) + "px rgba(0,0,0," + dark.toFixed(3) + "))";
  };
  if (S.ic) S.ic.wrap.style.filter = shape(S.cast);
  if (S.tc) S.tc.wrap.style.filter = u < 1 ? shape(S.toCast) : "none";
}
function reset() {
  resetAll();
  if (S) { M.home(S.it, S.ic); M.home(S.to, S.tc); box.innerHTML = ""; S = null; }
}
"""

# ------------------------------------------------------------------------------------------------ parade_push
JS_PARADE = r"""
function build() {
  const st = {};
  const d = P.dir;                     // travel direction of the parade
  st.ax = d === "left" || d === "right" ? "x" : "y";
  st.sg = d === "right" || d === "down" ? 1 : -1;
  let hl = P.anchor ? M.sel(OUT, P.anchor) : null;
  if (!hl) { const h = M.hero(OUT); if (h) hl = M.block(M.whole(h.el)); }
  st.hl = hl;
  st.hb = hl ? M.ink(hl) : { x: W * 0.2, y: H * 0.4, w: W * 0.6, h: H * 0.1 };
  if (hl) { st.hc = M.solo(OUT, hl); st.hc.wrap.style.transformOrigin = "0 0"; }
  // the parade: the next beat's own row of like things, else tokens made here
  const grp = P.tokens ? null : M.findGroup(INN);
  st.items = [];
  const ink = M.tok("fg", "#111"), acc = M.tok("accent", "#e2321f");
  if (grp) {
    for (const g of grp) {
      const c = M.solo(INN, g.el);
      if (!c) continue;
      c.wrap.style.transformOrigin = "0 0";
      st.items.push({ el: g.el, slot: g.b, w: g.b.w, h: g.b.h, copy: c, real: true });
    }
  }
  if (!st.items.length) {
    const labels = P.labels && P.labels.length ? P.labels : null;
    const n = labels ? labels.length : P.count;
    const per = P.portrait ? Math.min(n, 5) : Math.min(n, 8);
    const rows = Math.ceil(n / per);
    const sz = P.portrait ? Math.min(W * 0.17, 900 / (per * 1.12)) : Math.min(H * 0.16, W * 0.76 / (per * 1.14));
    const gIn = L.ground(INN);
    const face = M.ratio(acc, gIn) > 1.6 ? acc : ink;
    const txt = M.pick(face, ["#ffffff", "#111111"]);
    // the row settles in the lower middle, on the band where it covers the least of the next beat's words (where they will stand)
    const occ = L.texts(INN).map(o => L.bare(o.el, () => L.viewBox(o.el)));
    const bandH = rows * sz * 1.14;
    let yRow = H * 0.62, least = Infinity;
    for (const f of (P.portrait ? [0.62, 0.7, 0.78, 0.54, 0.46] : [0.62, 0.72, 0.8, 0.5, 0.4])) {
      const y0 = H * f - bandH / 2, y1 = y0 + bandH;
      let hit = 0;
      for (const o of occ) hit += Math.max(0, Math.min(y1, o.y + o.h) - Math.max(y0, o.y)) * o.w;
      if (hit < least - 1) { least = hit; yRow = H * f; }
    }
    for (let i = 0; i < n; i++) {
      const r = Math.floor(i / per), k = i % per, inRow = Math.min(per, n - r * per);
      const gap = sz * 0.14;
      const rowW = inRow * sz + (inRow - 1) * gap;
      const cy = yRow + (r - (rows - 1) / 2) * (sz + gap);
      const x0 = W / 2 - rowW / 2 + k * (sz + gap);
      const el = document.createElement("div");
      el.className = "t7-coin";
      const lab = labels ? String(labels[i]) : "";
      el.style.cssText += "left:0;top:0;width:" + sz + "px;height:" + sz + "px;color:" + txt + ";font-size:" + (sz * (lab.length > 2 ? 0.26 : 0.36)).toFixed(0) + "px;" +
        "background:radial-gradient(circle at 34% 28%, " + L.mix(face, "#fff", 0.42) + ", " + face + " 46%, " + L.mix(face, "#000", 0.3) + " 100%);" +
        "box-shadow:inset 0 0 0 " + (sz * 0.06).toFixed(1) + "px " + L.mix(face, "#000", 0.18) + ", inset 0 " + (-sz * 0.05).toFixed(1) + "px 0 " + (sz * 0.07).toFixed(1) + "px " + L.mix(face, "#000", 0.35) + ", 0 " + (sz * 0.12).toFixed(1) + "px " + (sz * 0.18).toFixed(1) + "px rgba(0,0,0,.35);";
      el.textContent = lab;
      const wrap = document.createElement("div");
      wrap.className = "t7-abs";
      wrap.style.transformOrigin = "0 0";
      wrap.appendChild(el);
      st.items.push({ el: null, slot: { x: x0, y: cy - sz / 2, w: sz, h: sz }, w: sz, h: sz, copy: { wrap: wrap, copy: el }, real: false, home: true });
    }
    st.tokens = true;
  }
  // the order of march. Balls: nearest to the headline's centre line first. The next beat's own things: as they are read, so
  // the characters of a word march as that word (when the file goes right or down its last one leads)
  const hcx = st.hb.x + st.hb.w / 2, hcy = st.hb.y + st.hb.h / 2;
  if (st.tokens) {
    st.items.sort((a, b) => st.ax === "y" ? Math.abs(a.slot.x + a.w / 2 - hcx) - Math.abs(b.slot.x + b.w / 2 - hcx) : Math.abs(a.slot.y + a.h / 2 - hcy) - Math.abs(b.slot.y + b.h / 2 - hcy));
  } else {
    st.items.sort((a, b) => (a.slot.y + a.h / 2) - (b.slot.y + b.h / 2));
    const rows = [];
    for (const it of st.items) {
      const cy = it.slot.y + it.h / 2, row = rows[rows.length - 1];
      if (row && cy - row.cy < 0.6 * it.h) row.list.push(it);
      else rows.push({ cy: cy, list: [it] });
    }
    st.items = [];
    for (const row of rows) {
      row.list.sort((a, b) => a.slot.x - b.slot.x);
      st.items.push(...row.list);
    }
    if (st.sg > 0) st.items.reverse();
  }
  // the file they march in: along the travel axis, on a line a little off the headline's centre (so the push turns it)
  const lead = st.items[0];
  const crossC = st.ax === "y" ? hcx + Math.min(st.hb.w * 0.2, W * 0.12) : hcy + Math.min(st.hb.h * 0.25, H * 0.06);
  let acc0 = 0;
  for (const it of st.items) {
    const len = st.ax === "y" ? it.h : it.w;
    it.back = acc0;                      // distance behind the lead's leading edge to this item's leading edge
    acc0 += len + Math.max(len * 0.16, 14);
    it.cross = crossC - (st.ax === "y" ? it.w : it.h) / 2;
  }
  for (const it of st.items) box.appendChild(it.copy.wrap);
  if (st.hc) box.appendChild(st.hc.wrap);
  // contact geometry: the lead's leading edge from just outside the frame to the headline's trailing edge
  const hb = st.hb;
  const entry = st.ax === "y" ? (st.sg < 0 ? H + 4 : -4) : (st.sg < 0 ? W + 4 : -4);
  const contact = st.ax === "y" ? (st.sg < 0 ? hb.y + hb.h : hb.y) : (st.sg < 0 ? hb.x + hb.w : hb.x);
  st.entry = entry; st.contact = contact;
  st.tcon = P.tc;
  st.v = Math.abs(contact - entry) / Math.max(0.1, st.tcon - P.t0);       // px/s, constant until contact
  st.v = Math.max(st.v, (st.ax === "y" ? H : W) * 0.9);
  st.entry = contact - st.sg * st.v * (st.tcon - P.t0);
  // the headline: knocked out with the parade's speed, a little faster each frame, until it has left the frame
  const T2 = P.tm - st.tcon;
  const exitD = st.ax === "y" ? (st.sg < 0 ? hb.y + hb.h + H * 0.04 : H - hb.y + H * 0.04) : (st.sg < 0 ? hb.x + hb.w + W * 0.04 : W - hb.x + W * 0.04);
  // the knock: it leaves with 1.2× the parade's speed and accelerates out within 55 % of the time after contact, so the
  // parade (still settling into the next beat's layout, often where the headline was) never catches it
  const Te = Math.max(0.12, T2 * 0.55);
  st.vh = st.v * 1.2;
  st.acc = Math.max(0, 2 * (exitD - st.vh * Te) / (Te * Te));
  st.T2 = T2;
  // dust
  const cv = document.createElement("canvas");
  cv.className = "t5-cv";
  cv.width = W; cv.height = H;
  box.appendChild(cv);
  st.cv = cv; st.x = cv.getContext("2d");
  const rnd = L.rng(P.seed);
  st.dust = [];
  for (let i = 0; i < 14; i++) st.dust.push({ side: i % 2 ? 1 : -1, sp: 0.45 + rnd() * 0.8, r: 6 + rnd() * 14, off: (rnd() - 0.5) * 0.6, up: rnd() });
  st.dustCol = L.mix(M.tok("fg", ink), L.ground(OUT), 0.5);
  return st;
}
function setItem(it, x, y, sx, sy, rot, op) {
  // put the copy of it so that its box's top-left is at (x, y), scaled about its centre
  const cx = x + it.w / 2, cy = y + it.h / 2;
  const sl = it.slot;
  const ocx = sl.x + sl.w / 2, ocy = sl.y + sl.h / 2;
  if (it.home) {
    it.copy.copy.style.transform = "translate(" + (x).toFixed(1) + "px," + (y).toFixed(1) + "px) rotate(" + rot.toFixed(2) + "deg) scale(" + sx.toFixed(4) + "," + sy.toFixed(4) + ")";
    if (op !== undefined) it.copy.wrap.style.opacity = op.toFixed(3);
    return;
  }
  it.copy.wrap.style.transform = "translate(" + cx.toFixed(1) + "px," + cy.toFixed(1) + "px) rotate(" + rot.toFixed(2) + "deg) scale(" + sx.toFixed(4) + "," + sy.toFixed(4) + ") translate(" + (-ocx).toFixed(1) + "px," + (-ocy).toFixed(1) + "px)";
  if (op !== undefined) it.copy.wrap.style.opacity = op.toFixed(3);
}
function draw(time) {
  if (!S) S = build();
  M.away(S.hl, S.hc);
  for (const it of S.items) if (it.real) M.away(it.el, it.copy);
  const sg = S.sg, ax = S.ax;
  const dtc = time - S.tcon;
  // the scenes: the outgoing one hands its ground to the incoming one as the headline goes
  const v = L.smooth(S.tcon - 0.06, S.tcon + Math.max(0.12, (P.tm - S.tcon) * 0.7), time);
  for (const e of OUT) L.set(e, "opacity", (1 - v).toFixed(3));
  for (const e of INN) { L.set(e, "opacity", v.toFixed(3)); L.set(e, "transform", "translateY(" + (26 * (1 - L.p2o(v))).toFixed(1) + "px)"); }
  // the lead's leading edge: constant speed, then (after contact) a quick deceleration
  const tau = 0.11;
  const lead = dtc <= 0 ? S.entry + sg * S.v * (time - P.t0) : S.contact + sg * S.v * tau * (1 - Math.exp(-dtc / tau));
  const tset = Math.max(0.12, (P.t1 - S.tcon) * 0.9);
  const step = Math.floor(time * P.fps / 2) * 2 / P.fps;     // the bob is on twos
  for (let k = 0; k < S.items.length; k++) {
    const it = S.items[k];
    const len = ax === "y" ? it.h : it.w;
    const lead_k = lead - sg * it.back;                 // this item's leading edge on the travel axis
    const near = sg < 0 ? lead_k : lead_k - len;        // its box's low coordinate on the axis
    const fx = ax === "x" ? near : it.cross, fy = ax === "y" ? near : it.cross;
    const q = L.clamp((dtc - 0.04 - k * 0.035) / tset);
    const e = q <= 0 ? 0 : 1 - Math.pow(1 - q, 3);
    const bobA = (1 - e) * (ax === "x" ? H * 0.02 : W * 0.012);
    const bob = Math.sin(step * 17 + k * 1.3) * bobA;
    const rot = (1 - e) * Math.sin(step * 13 + k * 0.9) * (ax === "y" ? 2.5 : 1.5);
    const at = it.real ? L.rect(it.el) : it.slot;       // its place now: the page may drift or scroll
    let x = L.lerp(fx, at.x + (at.w - it.w) / 2, e), y = L.lerp(fy, at.y + (at.h - it.h) / 2, e);
    if (ax === "x") y += bob; else x += bob;
    // contact: one frame of squash on the lead (along the travel axis)
    let sx = 1, sy = 1;
    if (k === 0 && dtc >= 0 && dtc < 1.5 / P.fps) { if (ax === "x") { sx = 0.92; sy = 1.05; } else { sy = 0.92; sx = 1.05; } }
    let op = 1;
    if (it.home) op = 1 - L.smooth(P.tm, P.t1, time);   // tokens made here leave as the beat takes over
    setItem(it, x, y, sx, sy, rot, op);
  }
  // the headline
  if (S.hc) {
    const hb = S.hb;
    let d = 0, rot = 0, op = 1;
    if (dtc > 0) {
      d = S.vh * dtc + 0.5 * S.acc * dtc * dtc;
      rot = -4 * L.smooth(0, 0.6, dtc / Math.max(0.05, S.T2));
    }
    const dx = ax === "x" ? sg * d : 0, dy = ax === "y" ? sg * d : 0;
    const pcx = hb.x + hb.w / 2, pcy = hb.y + hb.h / 2;
    S.hc.wrap.style.transform = "translate(" + (pcx + dx).toFixed(1) + "px," + (pcy + dy).toFixed(1) + "px) rotate(" + rot.toFixed(2) + "deg) translate(" + (-pcx).toFixed(1) + "px," + (-pcy).toFixed(1) + "px)";
    S.hc.wrap.style.opacity = op;
  }
  // dust puff at the contact point
  const x = S.x;
  x.clearRect(0, 0, W, H);
  if (dtc >= 0 && dtc < 0.42) {
    const hb = S.hb;
    const it = S.items[0];
    const pcx = ax === "y" ? it.cross + it.w / 2 : S.contact, pcy = ax === "y" ? S.contact : it.cross + it.h / 2;
    const g = dtc / 0.42;
    for (const p of S.dust) {
      const dist = p.sp * (1 - Math.exp(-dtc / 0.09)) * Math.min(W, H) * 0.16;
      const px = ax === "y" ? pcx + p.side * dist + p.off * 40 : pcx - sg * p.up * 30 * g + p.off * 30;
      const py = ax === "y" ? pcy - sg * p.up * 30 * g + p.off * 20 : pcy + p.side * dist + p.off * 30;
      const r = p.r * (0.6 + 1.4 * g);
      x.beginPath(); x.arc(px, py, r, 0, Math.PI * 2);
      const c = L.rgba(S.dustCol);
      x.fillStyle = "rgba(" + c[0].toFixed(0) + "," + c[1].toFixed(0) + "," + c[2].toFixed(0) + "," + (0.5 * (1 - g)).toFixed(3) + ")";
      x.fill();
    }
  }
}
function reset() {
  resetAll();
  if (S) { M.home(S.hl, S.hc); for (const it of S.items) if (it.el) M.home(it.el, it.copy); box.innerHTML = ""; S = null; }
}
"""

# ------------------------------------------------------------------------------------------------ cube_turn
JS_CUBE = r"""
const PERS = 1600;
function build() {
  const st = {};
  st.axis = P.axis;                                 // "y": turns sideways · "x": tumbles vertically
  st.R = (st.axis === "y" ? W : H) / 2;
  // incoming face: from the right / left (axis y) or from below / above (axis x)
  const sg = P.dir === "left" || P.dir === "up" ? 1 : -1;
  st.s2 = st.axis === "y" ? sg : -sg;              // rotateX turns the other way round from rotateY
  // a face must be solid: a scene drawn on the page ground (transparent layer) gets that ground painted on its lowest layer
  st.pOut = L.lowest(OUT); st.pIn = L.lowest(INN);
  st.gOut = L.ground(OUT); st.gIn = L.ground(INN);
  const root = L.root();
  const gOut = L.ground(OUT);
  const back = document.createElement("div");
  back.style.cssText = "position:absolute;left:0;top:0;width:" + W + "px;height:" + H + "px;z-index:0;pointer-events:none;" +
    "background:radial-gradient(ellipse 70% 60% at 50% 48%, " + L.mix(gOut, "#000", 0.55) + ", " + L.mix(gOut, "#000", 0.8) + ");";
  const floor = document.createElement("i");
  floor.style.cssText = "position:absolute;left:12%;right:12%;bottom:" + (P.portrait ? "3%" : "1%") + ";height:9%;display:block;border-radius:50%;" +
    "background:radial-gradient(ellipse at center, rgba(0,0,0,.55), rgba(0,0,0,0) 70%);";
  back.appendChild(floor);
  const under = P.holds ? L.sheet(OUT[0]) : root;           // beside a presenter: in the window of the lower page
  under.insertBefore(back, under.firstChild);
  st.back = back; st.floor = floor;
  const edge = document.createElement("div");
  edge.className = "t7-abs";
  edge.style.cssText += "transform-origin:0 50%;height:3px;border-radius:2px;background:linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,.95) 20%, rgba(255,255,255,.95) 80%, rgba(255,255,255,0));" +
    "box-shadow:0 0 14px rgba(255,255,255,.7), 0 0 3px rgba(255,255,255,.9);";
  box.appendChild(edge);
  st.edge = edge;
  return st;
}
function faceT(a, s) {
  // a face of the cube turned by a degrees about the cube's centre (R behind the screen), projected, then scaled
  const rot = S.axis === "y" ? "rotateY(" + a.toFixed(3) + "deg)" : "rotateX(" + a.toFixed(3) + "deg)";
  return "scale(" + s.toFixed(5) + ") perspective(" + PERS + "px) translateZ(" + (-S.R) + "px) " + rot + " translateZ(" + S.R + "px)";
}
function proj(a, px, py, s) {
  // the screen position of face point (px, py) (relative to the frame centre) on a face turned by a degrees
  const r = a * Math.PI / 180, R = S.R;
  let x, y, z;
  if (S.axis === "y") { x = px * Math.cos(r) + R * Math.sin(r); y = py; z = -px * Math.sin(r) + R * Math.cos(r) - R; }
  else { x = px; y = py * Math.cos(r) - R * Math.sin(r); z = py * Math.sin(r) + R * Math.cos(r) - R; }
  const k = PERS / (PERS - z);
  return [W / 2 + s * x * k, H / 2 + s * y * k];
}
function draw(time) {
  if (!S) S = build();
  const T = P.tm - P.t0;
  const Tr = T * 0.78;                                   // the turn; the rest is the settle
  const ur = L.clamp((time - P.t0) / Tr);
  const th = 90 * L.p3io(ur);
  // pull back to `depth` at the half-turn, then back to 1 with a 1.5 % overshoot
  let s;
  if (ur < 0.5) s = L.lerp(1, P.depth, L.p2io(ur * 2));
  else {
    const v = L.clamp((time - P.t0 - Tr * 0.5) / Math.max(0.05, P.t1 - P.t0 - Tr * 0.5));
    const b = M.backOut(v, 1.0);                         // peaks ~1.10 of the way: 0.12 × 0.125 ≈ 1.5 %
    s = P.depth + (1 - P.depth) * b;
  }
  const aOut = -S.s2 * th, aIn = S.s2 * (90 - th);
  if (S.pOut && !L.painted(getComputedStyle(S.pOut).backgroundColor)) L.set(S.pOut, "background-color", S.gOut);
  if (S.pIn && !L.painted(getComputedStyle(S.pIn).backgroundColor)) L.set(S.pIn, "background-color", S.gIn);
  for (const e of OUT) {
    L.set(e, "transform-origin", "50% 50%");
    L.set(e, "transform", faceT(aOut, s) + L.pushT(e, ur));
    L.set(e, "backface-visibility", "hidden");
    // the face turning away from the light goes darker (up to 35 %)
    L.set(e, "filter", "brightness(" + (1 - 0.35 * Math.sin(th * Math.PI / 180)).toFixed(3) + ")");
  }
  for (const e of INN) {
    L.set(e, "transform-origin", "50% 50%");
    L.set(e, "transform", faceT(aIn, s));
    L.set(e, "backface-visibility", "hidden");
    L.set(e, "filter", "brightness(" + (1 - 0.35 * Math.cos(th * Math.PI / 180)).toFixed(3) + ")");
  }
  L.raise(INN, OUT);
  // the corner the two faces share: a thin bright edge, brightest at the half-turn
  const half = S.axis === "y" ? H / 2 : W / 2;
  // the outgoing face's edge toward the incoming face
  const p0 = S.axis === "y" ? proj(aOut, S.s2 * S.R, -half, s) : proj(aOut, -half, -S.s2 * S.R, s);
  const p1 = S.axis === "y" ? proj(aOut, S.s2 * S.R, half, s) : proj(aOut, half, -S.s2 * S.R, s);
  const len = Math.hypot(p1[0] - p0[0], p1[1] - p0[1]);
  const ang = Math.atan2(p1[1] - p0[1], p1[0] - p0[0]) * 180 / Math.PI;
  const es = S.edge.style;
  es.left = p0[0].toFixed(1) + "px"; es.top = (p0[1] - 1.5).toFixed(1) + "px";
  es.width = len.toFixed(1) + "px";
  es.transform = "rotate(" + ang.toFixed(3) + "deg)";
  es.opacity = (ur > 0 && ur < 1 ? Math.pow(Math.sin(th * Math.PI / 90), 0.7) : 0).toFixed(3);
  S.floor.style.opacity = Math.min(1, Math.max(0, (1 - s) * 6)).toFixed(3);
}
function reset() {
  resetAll();
  if (S) { if (S.back && S.back.parentNode) S.back.parentNode.removeChild(S.back); box.innerHTML = ""; S = null; }
}
"""

# ------------------------------------------------------------------------------------------------ clock_wipe
JS_CLOCK = r"""
function build() {
  const st = {};
  let pv = null;
  if (P.pivot && typeof P.pivot === "object") pv = { x: P.pivot[0] * W, y: P.pivot[1] * H };
  else if (P.pivot) {
    const hh = M.hero(OUT);
    const el = P.pivot === "number" ? (hh ? M.block(M.whole(hh.el)) : null) : M.sel(OUT, P.pivot);
    if (el) { const b = L.rect(el); pv = { x: b.x + b.w / 2, y: b.y + b.h / 2 }; }
  }
  if (!pv) pv = { x: W / 2, y: H / 2 };
  st.pv = pv;
  // the hand reaches past the farthest corner
  st.len = Math.max(Math.hypot(pv.x, pv.y), Math.hypot(W - pv.x, pv.y), Math.hypot(pv.x, H - pv.y), Math.hypot(W - pv.x, H - pv.y)) + 40;
  const acc = M.tok("accent", "#e2321f");
  const gOut = L.ground(OUT), gIn = L.ground(INN);
  const col = M.ratio(acc, gOut) > 1.8 && M.ratio(acc, gIn) > 1.8 ? acc : M.pick(gOut, ["#ffffff", "#111111"]);
  st.col = col;
  // a light trail swept behind the hand (on the revealed side)
  const trail = document.createElement("div");
  trail.className = "t7-abs";
  trail.style.cssText += "width:" + W + "px;height:" + H + "px;";
  box.appendChild(trail);
  st.trail = trail;
  // the hand: its shadow, the blade, a short counterweight tail, and a domed pivot cap
  const hand = document.createElement("div");
  hand.className = "t7-abs";
  const th = Math.max(3, Math.round(Math.min(W, H) * 0.0045));
  hand.style.cssText += "left:" + pv.x + "px;top:" + pv.y + "px;width:0;height:0;";
  const sh = document.createElement("i");
  sh.style.cssText = "position:absolute;display:block;left:" + (-th / 2 + 10) + "px;top:" + (-st.len + 12) + "px;width:" + (th + 2) + "px;height:" + (st.len + Math.min(W, H) * 0.06) + "px;background:rgba(0,0,0,.45);filter:blur(6px);border-radius:" + th + "px;";
  const blade = document.createElement("i");
  blade.style.cssText = "position:absolute;display:block;left:" + (-th / 2) + "px;top:" + (-st.len) + "px;width:" + th + "px;height:" + (st.len + Math.min(W, H) * 0.06) + "px;border-radius:" + th + "px;" +
    "background:linear-gradient(90deg, " + L.mix(col, "#000", 0.25) + ", " + L.mix(col, "#fff", 0.35) + " 50%, " + L.mix(col, "#000", 0.2) + ");box-shadow:0 0 10px " + L.mix(col, "#fff", 0.2) + ";";
  const capR = Math.round(Math.min(W, H) * 0.024);
  const cap = document.createElement("i");
  cap.style.cssText = "position:absolute;display:block;left:" + (-capR) + "px;top:" + (-capR) + "px;width:" + capR * 2 + "px;height:" + capR * 2 + "px;border-radius:50%;" +
    "background:radial-gradient(circle at 35% 30%, " + L.mix(col, "#fff", 0.6) + ", " + col + " 55%, " + L.mix(col, "#000", 0.4) + ");box-shadow:4px 6px 10px rgba(0,0,0,.45);";
  hand.appendChild(sh); hand.appendChild(blade); hand.appendChild(cap);
  box.appendChild(hand);
  st.hand = hand;
  return st;
}
// ease the ANGLE (slow start, fast middle, slow arrival), with a hair of linear so the first frames already open
const EA = u => 0.9 * M.easeExpo(u) + 0.1 * u;
function draw(time) {
  if (!S) S = build();
  const Ts = (P.tm - P.t0);
  const u = L.clamp((time - P.t0) / Ts);
  const a = 360 * EA(u);
  const cw = P.cw;
  const pv = S.pv;
  const from = cw ? 0 : -a;
  const at = pv.x.toFixed(1) + "px " + pv.y.toFixed(1) + "px";
  L.raise(INN, OUT);
  // the two sectors as polygons (clip-path, so layout checks see what is really visible): the incoming scene in the
  // swept sector, the outgoing one in the rest; straight edges from the pivot, the arc far outside the frame
  function sector(a0, a1) {
    const R = S.len * 1.6, pts = [pv.x.toFixed(1) + "px " + pv.y.toFixed(1) + "px"];
    const n = Math.max(2, Math.ceil((a1 - a0) / 6));
    for (let k = 0; k <= n; k++) {
      const th = (a0 + (a1 - a0) * k / n) * Math.PI / 180;
      pts.push((pv.x + R * Math.sin(th)).toFixed(1) + "px " + (pv.y - R * Math.cos(th)).toFixed(1) + "px");
    }
    return "polygon(" + pts.join(",") + ")";
  }
  if (u >= 1) { for (const e of INN) L.set(e, "clip-path", "none"); L.hide(OUT); }
  else {
    const inA = cw ? [0, a] : [360 - a, 360], outA = cw ? [a, 360] : [0, 360 - a];
    for (const e of INN) L.set(e, "clip-path", a < 0.05 ? "inset(100% 0 0 0)" : sector(inA[0], inA[1]));
    for (const e of OUT) L.set(e, "clip-path", sector(outA[0], outA[1]));
  }
  const ha = cw ? a : -a;
  S.hand.style.transform = "rotate(" + ha.toFixed(3) + "deg)";
  // the hand-line fades 0.1 s after the sweep completes
  const fade = 1 - L.smooth(P.tm, P.t1, time);
  S.hand.style.opacity = fade.toFixed(3);
  // the trail: a short light wedge on the revealed side, longer when the hand is fast
  const sp = 360 * (EA(L.clamp(u + 0.02)) - EA(L.clamp(u - 0.02))) / 0.04 / 360;    // turns per window
  const tw = Math.min(70, 6 + 26 * sp);
  const c = L.rgba(S.col);
  const cc = "rgba(" + c[0].toFixed(0) + "," + c[1].toFixed(0) + "," + c[2].toFixed(0) + ",";
  if (u > 0 && u < 1) {
    S.trail.style.display = "block";
    S.trail.style.background = cw
      ? "conic-gradient(from " + (a - tw).toFixed(2) + "deg at " + at + ", " + cc + "0) 0deg, " + cc + "0.32) " + tw.toFixed(2) + "deg, transparent " + (tw + 0.3).toFixed(2) + "deg)"
      : "conic-gradient(from " + (360 - a).toFixed(2) + "deg at " + at + ", " + cc + "0.32) 0deg, " + cc + "0) " + tw.toFixed(2) + "deg, transparent " + (tw + 0.3).toFixed(2) + "deg)";
  } else S.trail.style.display = "none";
}
function reset() {
  resetAll();
  if (S) { box.innerHTML = ""; S = null; }
}
"""


# ------------------------------------------------------------------------------------------------ python side
def field_cascade(X, t):
    """色场接替 Field Cascade: two colour fields sweep in one after the other (a secondary colour, then the incoming
    beat's own ground, which stays as its ground); the outgoing headline stays in place and flips colour exactly where
    each field's edge crosses it. "tr_dir" (9:16 up, 16:9 right), "tr_colors" ([secondary] or [secondary, primary]),
    "tr_anchor" (the word / element kept in place)."""
    kind = "field_cascade"
    nb = _nb(X)
    d = _choice(kind, nb, "tr_dir", DIRS, "up" if X.portrait else "right")
    cols = nb.get("tr_colors")
    if cols is not None:
        if isinstance(cols, str):
            cols = [cols]
        if not isinstance(cols, list) or not 1 <= len(cols) <= 2 or not all(isinstance(c, str) and COLOR_RX.match(c.strip()) for c in cols):
            raise SystemExit(f"转场 {kind}：tr_colors 写一到两个颜色，如 [\"#f5d63d\"] 或 [\"#f5d63d\", \"#111111\"]（第二个是下一拍的底色），现在是 {cols!r}")
        cols = [c.strip() for c in cols]
    _run(X, t, kind, 0.7, 0.5, JS_FIELD, ("whoosh", None), hold=0.2,
         extra={"dir": d, "colors": cols, "anchor": _str(kind, nb, "tr_anchor")})


def occluder_pass(X, t):
    """前景掠过 Occluder Pass: during a slow sideways camera move a soft, out-of-focus foreground object passes close to
    the lens; the scene behind it has changed, and the incoming one is still drifting and comes to rest. "tr_shape"
    (pillar / leaf / card / image + "tr_image"), "tr_dir" (left / right: the way it crosses), "tr_blur" (18–30 px),
    "tr_tint" (its colour; default: the darker beat's ground, so the covered frame does not flash)."""
    kind = "occluder_pass"
    nb = _nb(X)
    shape = _choice(kind, nb, "tr_shape", ("pillar", "leaf", "card", "image"), "pillar")
    d = _choice(kind, nb, "tr_dir", ("left", "right"), "right")
    blur = _num(kind, nb, "tr_blur", 18, 30, 24)
    tint = nb.get("tr_tint")
    if tint is not None and not (isinstance(tint, str) and COLOR_RX.match(tint.strip())):
        raise SystemExit(f"转场 {kind}：tr_tint 写一个颜色（#rrggbb），现在是 {tint!r}")
    image = None
    if shape == "image":
        src = nb.get("tr_image")
        if not isinstance(src, str) or not src:
            raise SystemExit(f"转场 {kind}：tr_shape 是 image 时要写 tr_image（一张图的路径）")
        image = X.asset(src)
    _run(X, t, kind, 0.7, 0.5, JS_OCC, ("whoosh_soft", None),
         extra={"shape": shape, "dir": d, "blur": blur, "tint": tint.strip() if tint else None, "image": image, "moves": True})


def out_of_screen(X, t):
    """冲出屏幕 Out of Screen: the outgoing frame becomes a phone (9:16) / browser (16:9) screen that falls back; an item
    on it lifts toward the lens (its size grows by depth only) and lands in its slot in the next beat as that beat's real
    element, with a 3 % overshoot. "tr_device" (phone / browser), "tr_item" (the item on the outgoing beat: selector or a
    word; default its main card / picture), "tr_to" (its slot in the next beat; default that beat's main card / picture)."""
    kind = "out_of_screen"
    nb = _nb(X)
    dev = _choice(kind, nb, "tr_device", ("phone", "browser"), None)
    _run(X, t, kind, 1.0, 0.5, JS_OOS, ("whoosh_deep", None), hold=0.15,
         extra={"device": dev, "item": _str(kind, nb, "tr_item"), "to": _str(kind, nb, "tr_to"), "built": True})      # the slot it lands in is there


def parade_push(X, t):
    """队列推出 Parade Push: a row of objects — the next beat's own cards / chips / icons, else tokens — marches in
    (9:16 from the bottom, 16:9 from the right) and physically shoves the current headline out of frame (one frame of
    squash and a dust puff at the contact), then decelerates and spaces itself into the next beat's layout.
    "tr_items" (labels for tokens, forces tokens), "tr_count" (6–12 tokens when the next beat has no row), "tr_dir"
    (the way the parade travels), "tr_anchor" (the headline to push)."""
    kind = "parade_push"
    nb = _nb(X)
    d = _choice(kind, nb, "tr_dir", DIRS, "up" if X.portrait else "left")
    items = nb.get("tr_items")
    if items is not None:
        if not isinstance(items, list) or not 3 <= len(items) <= 12 or not all(isinstance(s, (str, int, float)) for s in items):
            raise SystemExit(f"转场 {kind}：tr_items 写 3–12 个短标签（如 [\"¥\", \"¥\", \"¥\"]），现在是 {items!r}")
        items = [str(s) for s in items]
    count = int(_num(kind, nb, "tr_count", 6, 12, 8))
    _run(X, t, kind, 1.0, 0.5, JS_PARADE, ("whoosh", None), hold=0.25,
         extra={"dir": d, "labels": items, "tokens": items is not None, "count": count, "anchor": _str(kind, nb, "tr_anchor"),
                "built": True})                                               # the row that marches in is the next page's own
    X.sfx(t, "hit", 0.5, at="hit")


def cube_turn(X, t):
    """立方体转面 Cube Turn: the whole frame is one face of a cube; it turns 90° (power3.inOut, pulling back to "tr_depth"
    at the half-turn, landing with a 1.5 % overshoot) and the next beat is the adjacent face. Both faces are the live
    scenes. "tr_axis" (9:16 x = vertical tumble, 16:9 y), "tr_dir" (left / right on y, up / down on x: the way the old
    face leaves), "tr_depth" (0.8–0.95, default 0.88)."""
    kind = "cube_turn"
    nb = _nb(X)
    axis = _choice(kind, nb, "tr_axis", ("x", "y"), "x" if X.portrait else "y")
    d = _choice(kind, nb, "tr_dir", ("left", "right", "up", "down"), "left" if axis == "y" else "up")
    if d in ("left", "right") and axis == "x" or d in ("up", "down") and axis == "y":
        if nb.get("tr_axis") is not None:
            raise SystemExit(f"转场 {kind}：tr_axis = {axis} 时 tr_dir 只能是 {'up / down' if axis == 'x' else 'left / right'}，现在是 {d!r}")
        # one video.json renders both aspects: on the aspect's own axis, left ↔ up and right ↔ down
        d = {"left": "up", "right": "down", "up": "left", "down": "right"}[d]
    depth = _num(kind, nb, "tr_depth", 0.8, 0.95, 0.88)
    _run(X, t, kind, 0.75, 0.5, JS_CUBE, ("whoosh_deep", None), hold=0.12,
         extra={"axis": axis, "dir": d, "depth": depth, "moves": True})


def clock_wipe(X, t):
    """时钟擦除 Clock Wipe: a clock hand sweeps 360° around a pivot and reveals the next beat behind it — the angle is
    eased (slow start, fast middle, slow arrival), a light trail behind the hand, the hand fading 0.1 s after the sweep.
    "tr_pivot" ([x, y] as 0–1 fractions, "number" = the outgoing beat's key number, or a selector / word; default the
    centre), "tr_dir" (cw / ccw), "tr_hand" (true / false)."""
    kind = "clock_wipe"
    nb = _nb(X)
    d = _choice(kind, nb, "tr_dir", ("cw", "ccw"), "cw")
    pv = nb.get("tr_pivot")
    if pv is not None:
        ok = (isinstance(pv, list) and len(pv) == 2 and all(isinstance(v, (int, float)) and 0 <= v <= 1 for v in pv)) or (isinstance(pv, str) and pv.strip())
        if not ok:
            raise SystemExit(f"转场 {kind}：tr_pivot 写 [x, y]（0–1 的比例，如 [0.5, 0.5]）、\"number\"（上一拍的大数字）或一个选择器 / 词，现在是 {pv!r}")
    hand = nb.get("tr_hand", True)
    if not isinstance(hand, bool):
        raise SystemExit(f"转场 {kind}：tr_hand 写 true 或 false，现在是 {hand!r}")
    body = JS_CLOCK if hand else JS_CLOCK.replace("box.appendChild(hand);", "")
    _run(X, t, kind, 0.7, 0.5, body, ("whoosh", None), hold=0.1,
         extra={"pivot": pv, "cw": d == "cw"})


TRS = {"field_cascade": field_cascade, "occluder_pass": occluder_pass, "out_of_screen": out_of_screen,
       "parade_push": parade_push, "cube_turn": cube_turn, "clock_wipe": clock_wipe}
TR7 = tuple(TRS)
FX = {}
