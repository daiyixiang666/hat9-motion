"""fx3 · one transition: anchor_match — a match cut on a persistent element. Written on the next beat:
"tr": "anchor_match", optional "tr_anchor": a CSS selector or a data-anchor name.

The anchor is found on the transition's own first frame (so every frame is the same however the timeline is seeked):
  outgoing: the element carrying data-anchor (or tr_anchor), else the biggest words that can be seen on the page right then
  incoming: the element with the same data-anchor name (or tr_anchor), else the biggest words that stand still on the
            incoming page once its entrances are over (a label that rides up on a growing bar is no place to land on)
Over 16 frames (the cut is at frame 6): frames 0–6 the incoming ground rises over everything in the outgoing scene except
the anchor (expo.in); frames 4–14 the anchor flies from its old place to its new one on cubic-bezier(0.65, 0, 0.35, 1) and
turns into the new words on the way (the same words: into their new look); frames 10–16 the ground lifts and the incoming
scene builds in around it. What flies is a copy of the words alone (M.solo in fx7), so it works whatever the two scenes
are; the real words take over as soon as they stand in their place (at most 0.8 s after the window).

This module exports no effects (FX = {}); scripts/h9/fx.py's transition() dispatches the id to TRS below.
"""
import importlib.util
import json
import pathlib
import sys

from h9 import fx as TRM

if "h9fx_fx7_transitions" not in sys.modules:
    _s = importlib.util.spec_from_file_location("h9fx_fx7_transitions", pathlib.Path(__file__).with_name("fx7_transitions.py"))
    sys.modules["h9fx_fx7_transitions"] = importlib.util.module_from_spec(_s)
    _s.loader.exec_module(sys.modules["h9fx_fx7_transitions"])
T7 = sys.modules["h9fx_fx7_transitions"]
T5 = T7.T5
T2 = T7.T2

CSS = r"""
.tr3 { pointer-events:none; overflow:hidden; }
.tr3 .tr3-ground { position:absolute; inset:0; overflow:hidden; clip-path:inset(100% 0 0 0); }
.tr3 .tr3-ground > i { position:absolute; display:block; right:auto; bottom:auto; }
.tr3 .t5-snap { transform-origin:0 0; opacity:0; }
"""

JS = r"""
(()=>{
  const P = __P__;
  const L = window.H9T5, M = window.H9T7;
  const box = document.getElementById(P.cid);
  if (!box || !L || !M) return;
  L.on(box, P);
  const OUT = P.holds ? L.els([P.holds.out]) : L.els(P.out);
  const INN = P.holds ? L.els([P.holds.inn]) : L.els(P.inn);
  const ground = box.querySelector(".tr3-ground");
  let S = null;

  function bezier(x1, y1, x2, y2) {
    // cubic-bezier easing, solved for x by bisection (plain and exact enough for 16 frames)
    function at(a, b, s) { return 3 * a * s * (1 - s) * (1 - s) + 3 * b * s * s * (1 - s) + s * s * s; }
    return function (x) {
      if (x <= 0) return 0;
      if (x >= 1) return 1;
      let lo = 0, hi = 1, s = x;
      for (let i = 0; i < 30; i++) {
        s = (lo + hi) / 2;
        if (at(x1, x2, s) < x) lo = s; else hi = s;
      }
      return at(y1, y2, s);
    };
  }
  const move = bezier(0.65, 0, 0.35, 1);
  function expoIn(u) { return u <= 0 ? 0 : Math.pow(2, 10 * u - 10); }

  function pick(list, want) {
    // a selector or a data-anchor name, else anything marked data-anchor
    const sel = !want ? "[data-anchor]" : /^[.#\[]|\s|>/.test(want) ? want : '[data-anchor="' + want + '"]';
    for (const s of list) {
      const hit = s.querySelector(sel);
      if (hit) return hit;
    }
    return null;
  }
  function said(el) {
    // the text nodes of an element that hold words
    const walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT), out = [];
    let n;
    while ((n = walk.nextNode())) if (n.textContent.trim() && !L.decor(n.parentElement, el)) out.push(n);
    return out;
  }
  function place(el) {
    // the box of the words that can be seen: ink, not line boxes, and no digits that wait outside a rolling number's window
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    for (const n of said(el)) {
      const rg = document.createRange();
      rg.selectNodeContents(n);
      const r = L.rr(rg.getBoundingClientRect()), v = L.viewBox(n.parentElement);
      const a = Math.max(r.x, v.x), b = Math.max(r.y, v.y), c = Math.min(r.x + r.w, v.x + v.w), d = Math.min(r.y + r.h, v.y + v.h);
      if (c - a < 1 || d - b < 1) continue;
      x0 = Math.min(x0, a); y0 = Math.min(y0, b); x1 = Math.max(x1, c); y1 = Math.max(y1, d);
    }
    return x1 > x0 ? { x: x0, y: y0, w: x1 - x0, h: y1 - y0 } : L.rect(el);
  }
  function near(p, q) { return Math.abs(p.x + p.w / 2 - q.x - q.w / 2) < 5 && Math.abs(p.y + p.h / 2 - q.y - q.h / 2) < 5 && Math.abs(p.h - q.h) < 5; }
  function heroes(list) {
    // the words of a page that can be seen right now, the biggest first
    const out = [];
    for (const w of L.texts(list, true)) {
      if (w.ghost || !/[\p{L}\p{N}]/u.test(w.el.textContent)) continue;
      const el = M.whole(w.el);
      if (!out.some(o => o.el === el)) out.push({ el: el, at: place(el) });
    }
    return out;
  }
  function lift(list, el) {
    // a copy of the words alone, lying where they lie
    const c = M.solo(list, el);
    if (!c) return null;
    box.appendChild(c.wrap);
    c.home = place(c.copy);
    return c;
  }
  function put(c, a, b, u) {
    // the copy drawn in the box between a and b (the centres travel, one uniform scale)
    const w = L.lerp(a.w, b.w, u), h = L.lerp(a.h, b.h, u);
    const cx = L.lerp(a.x + a.w / 2, b.x + b.w / 2, u), cy = L.lerp(a.y + a.h / 2, b.y + b.h / 2, u);
    const s = Math.min(w / c.home.w, h / c.home.h);
    const x = cx - s * (c.home.x + c.home.w / 2), y = cy - s * (c.home.y + c.home.h / 2);
    c.wrap.style.transform = "translate(" + x.toFixed(2) + "px," + y.toFixed(2) + "px) scale(" + s.toFixed(5) + ")";
  }
  function keepCount(c) {
    // a number that counts under way: the copy says what the page says
    const from = said(c.els[0]), to = said(c.copy);
    if (from.length !== to.length) return;
    for (let i = 0; i < from.length; i++) if (to[i].data !== from[i].data) to[i].data = from[i].data;
  }
  function build() {
    const st = { colour: L.ground(INN) };
    ground.style.backgroundColor = st.colour;
    // the paper on it: a page with a colour of its own that fills the picture has the paper blended with it (beside a
    // speaker it has none); every other page lies on the paper of the film
    const page = L.pageOf(INN), paper = ground.firstElementChild;
    const tone = page ? getComputedStyle(page).backgroundColor : "";
    const own = !!page && L.rgba(tone)[3] > 0.95 && tone === st.colour;
    paper.style.backgroundColor = own ? "inherit" : "";
    paper.style.display = own && P.holds ? "none" : "";
    let src = pick(OUT, P.want);
    const name = src && !P.want ? src.getAttribute("data-anchor") : P.want;
    if (!src) { const h = heroes(OUT); src = h.length ? h[0].el : null; }
    if (!src) return st;
    st.a = place(src);
    st.A = lift(OUT, src);
    st.ink = getComputedStyle(src).color;
    // the incoming page once it stands: looked up there and then, the film goes on from where it was
    const now = tl.totalTime();
    let dst = pick(INN, name);
    tl.totalTime(P.t1 - 0.4, true);
    L.moment(P.t1 - 0.4);
    const early = dst ? [] : heroes(INN);
    tl.totalTime(P.t1, true);
    L.moment(P.t1);
    if (!dst) {
      const late = heroes(INN);
      const still = late.find(w => early.some(e => e.el === w.el && near(e.at, w.at)));
      dst = still ? still.el : late.length ? late[0].el : null;
    }
    if (dst) {
      st.b = place(dst);
      st.B = lift(INN, dst);
      st.ink2 = getComputedStyle(dst).color;
    }
    tl.totalTime(now, true);
    L.moment(now);
    st.dst = dst;
    st.same = !!dst && L.seen(src) === L.seen(dst);
    st.reads = M.ratio(st.ink, st.colour) >= 2.5;
    return st;
  }
  function landed() {
    // the real words stand where the copy has arrived, and read fully
    let op = 1;
    for (let e = S.dst; e && e !== L.root(); e = e.parentElement) op *= parseFloat(getComputedStyle(e).opacity);
    return op > 0.98 && near(place(S.dst), S.b);
  }
  function draw(time) {
    if (!S) S = build();
    const f = (time - P.t0) * P.fps;
    // frames 0–6: the incoming ground rises from the bottom; 10–16: it lifts off the incoming scene
    const rise = expoIn(L.clamp(f / 6));
    ground.style.clipPath = "inset(" + ((1 - rise) * 100).toFixed(2) + "% 0 0 0)";
    ground.style.opacity = (1 - L.clamp((f - 10) / 6)).toFixed(3);
    if (!S.A || !S.B) return;
    if (f >= 14 && (S.done || landed())) S.done = true; else S.done = false;
    const u = move(L.clamp((f - 4) / 10));
    // words that would not read on the new ground change colour as it comes up behind them, not before
    if (!S.reads && rise < 0.04) S.A.copy.classList.remove("t7-tint");
    else if (!S.reads) M.tint(S.A.copy, S.A.els[0], L.mix(S.ink, M.ratio(S.ink2, S.colour) >= 2.5 ? S.ink2 : M.pick(S.colour, ["#ffffff", "#111111"]), L.clamp(rise * 1.6)));
    keepCount(S.B);
    put(S.A, S.a, S.b, u);
    put(S.B, S.a, S.b, u);
    // the same words stay solid while their new look comes in over them; other words change into each other half way
    const late = S.same ? L.clamp((u - 0.35) / 0.5) : L.clamp((u - 0.4) / 0.25);
    S.A.wrap.style.opacity = S.done ? "0" : S.same ? "1" : (1 - late).toFixed(3);
    S.B.wrap.style.opacity = S.done ? "0" : late.toFixed(3);
    M.away(null, S.A);
    if (S.done) M.home(null, S.B); else M.away(null, S.B);
  }
  function reset() {
    ground.style.clipPath = "inset(100% 0 0 0)";
    if (!S) return;
    for (const c of [S.A, S.B]) if (c) { M.home(null, c); c.wrap.remove(); }
    S = null;
  }
  L.add(tl, { kind: P.kind, t0: P.t0, t1: P.t1, els: L.els(P.out.concat(P.inn)), box: box, P: P, draw: draw, reset: reset });
})();
"""


def anchor_match(X, t):
    """锚点匹配 Anchor Match: a match cut on one persistent element — the outgoing scene is covered by the incoming ground
    except the anchor (a number, a word, a card), which flies to its place in the next beat and takes on its new look."""
    outs, ins = T5._layers(X, t)
    if not outs or not ins:
        T5.apart(X, t, "anchor_match")
        return
    X.css("tr5", T5.CSS)
    X.css("tr7", T7.CSS)
    X.css("tr3", CSS)
    fps = float(X.fps)
    t0 = round(t - 6.0 / fps, 4)
    t1 = round(t0 + 16.0 / fps + 0.8, 4)
    cid = X.uid("tr3a")
    # the ground that rises is a page of the incoming beat: it has the style's paper on it, lying where the page's own lies
    holds = getattr(X, "holds", None)
    x, y, w, h = holds["paper"] if holds else (0, 0, X.W, X.H)
    paper = f'<i class="fx pz-paper" style="left:{-x}px; top:{-y}px; width:{w}px; height:{h}px;"></i>'
    X.clip(cid, t0, t1 - t0 + 0.05, f'<div class="tr3-ground">{paper}</div>', "tr5 tr7 tr3", TRM.Z_TR)
    page = {"kind": "anchor_match", "cid": cid, "t0": t0, "t1": t1, "fps": fps, "W": X.W, "H": X.H, "holds": holds,
            "want": T2._beat(X, 0).get("tr_anchor"), "out": [layer[1] for layer in outs], "inn": [layer[1] for layer in ins]}
    X.tw(T5.LIB + T7.LIB7 + JS.replace("__P__", json.dumps(page, ensure_ascii=False)))
    X.sfx(t0, "whoosh_soft")


TRS = {"anchor_match": anchor_match}      # dispatched by fx.transition()
FX = {}
