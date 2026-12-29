// 审片台 page script: plain JS, no dependencies. Talks only to the local server that served it.
(function () {
  "use strict";
  const TOKEN = document.querySelector('meta[name="studio-token"]').content;
  const $ = (id) => document.getElementById(id);
  const S = {
    aspects: [], aspect: null, film: null, tl: null, beats: [], notes: [], versions: [],
    t: 0, playing: false, mode: "play", sel: null, view: null, w: 1920, h: 1080, scale: 1,
    win: null, clips: [], medias: [], voice: null, beat: -1, paramsFor: null, mtimeSeen: null, busy: 0, undo: 0,
    draft: null, lastTick: 0,
  };

  // ------------------------------------------------------------ server
  async function api(path, body) {
    const opt = { headers: { "X-Studio-Token": TOKEN } };
    if (body !== undefined) {
      opt.method = "POST";
      opt.headers["Content-Type"] = "application/json";
      opt.body = JSON.stringify(body);
    }
    const r = await fetch(path, opt);
    let data = null;
    try { data = await r.json(); } catch (e) { data = { ok: false, error: "服务器没有回应" }; }
    data._status = r.status;
    return data;
  }
  function busy(on, text) {
    S.busy += on ? 1 : -1;
    $("busy").hidden = S.busy <= 0;
    if (text) $("busyText").textContent = text;
  }
  let toastTimer = 0;
  function toast(text) {
    const el = $("toast");
    el.textContent = text;
    el.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { el.hidden = true; }, 2200);
  }
  function banner(html, bad) {
    const el = $("banner");
    if (!html) { el.hidden = true; el.innerHTML = ""; return; }
    el.innerHTML = html;
    el.classList.toggle("bad", !!bad);
    el.hidden = false;
  }
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  }
  function fmt(t) {
    const m = Math.floor(t / 60);
    const s = t - m * 60;
    return m + ":" + (s < 10 ? "0" : "") + s.toFixed(2);
  }

  // ------------------------------------------------------------ film frame
  function duration() { return S.tl ? S.tl.duration : 0; }
  function beatAt(t) {
    if (!S.tl) return -1;
    let k = 0;
    const bs = S.tl.beats;
    for (let i = 0; i < bs.length; i++) if (bs[i].t <= t + 1e-6) k = i;
    return k;
  }

  async function loadFilm(aspect, keepT) {
    const t = keepT ? S.t : 0;
    busy(true, "构建中…");
    const res = await api("/api/timeline?aspect=" + encodeURIComponent(aspect));
    busy(false);
    if (!res.ok && !res.timeline) {
      banner("<div>这个画幅还构建不出来：</div><pre>" + esc(res.error) + "</pre>", true);
      return;
    }
    S.aspect = aspect;
    S.view = null;
    S.w = res.w; S.h = res.h; S.tl = res.timeline;
    if (res.error) banner("<div>最新改动构建失败，画面还是上一次成功的版本：</div><pre>" + esc(res.error) + "</pre>", true);
    else banner("");
    await setFrame(res.url, t);
    renderAspects(); renderVersions();
    S.paramsFor = null;
    loadParams();
  }

  function setFrame(url, t) {
    return new Promise((resolve) => {
      const f = $("film");
      f.onload = () => {
        prepFrame().then(() => { seek(Math.min(t, duration())); resolve(); });
      };
      f.width = S.w; f.height = S.h;
      f.style.width = S.w + "px"; f.style.height = S.h + "px";
      fit();
      f.src = url;
      renderSegs();
    });
  }

  function prepFrame() {
    const f = $("film");
    S.win = f.contentWindow;
    return new Promise((resolve) => {
      const started = performance.now();
      (function wait() {
        const w = S.win;
        if (w && w.__timelines && w.__timelines.main) {
          const doc = w.document;
          S.clips = [];
          doc.querySelectorAll("[data-start][data-duration]").forEach((el) => {
            if (el.hasAttribute("data-composition-id") || el.tagName === "AUDIO") return;
            S.clips.push({ el: el, s: parseFloat(el.dataset.start), d: parseFloat(el.dataset.duration), media: el.tagName === "VIDEO" });
          });
          S.voice = doc.getElementById("voice");
          doc.querySelectorAll("video").forEach((v) => { v.muted = true; v.pause(); });
          w.__timelines.main.pause();
          resolve();
          return;
        }
        if (performance.now() - started > 15000) { banner("<div>画面里的时间轴没有加载出来（需要联网取 GSAP）</div>", true); resolve(); return; }
        setTimeout(wait, 40);
      })();
    });
  }

  function seek(t) {
    t = Math.max(0, Math.min(t, duration()));
    S.t = t;
    const w = S.win;
    if (w && w.__timelines && w.__timelines.main) {
      for (const c of S.clips) {
        const on = t >= c.s && t < c.s + c.d;
        c.el.style.visibility = on ? "visible" : "hidden";
        c.el.toggleAttribute("data-hf-clip-hidden", !on);      // the render runtime's marker: children go with their clip
        if (on && c.media) {
          const ms = parseFloat(c.el.dataset.mediaStart || "0");
          const want = t - c.s + ms;
          if (Math.abs((c.el.currentTime || 0) - want) > (S.playing ? 0.25 : 0.02)) { try { c.el.currentTime = want; } catch (e) { /* not loaded */ } }
        }
      }
      try { w.__timelines.main.seek(t, false); } catch (e) { /* page script error: still move the UI */ }
    }
    paintTime();
  }

  function fit() {
    const st = $("stage");
    const pad = 28;
    const sw = st.clientWidth - pad * 2, sh = st.clientHeight - pad * 2;
    S.scale = Math.max(0.05, Math.min(sw / S.w, sh / S.h));
    const wrap = $("frameWrap");
    wrap.style.width = Math.round(S.w * S.scale) + "px";
    wrap.style.height = Math.round(S.h * S.scale) + "px";
    $("film").style.transform = "scale(" + S.scale + ")";
    renderPins();
  }
  window.addEventListener("resize", fit);

  // ------------------------------------------------------------ transport
  function paintTime() {
    $("tNow").textContent = fmt(S.t);
    $("tEnd").textContent = fmt(duration());
    const D = duration() || 1;
    $("head").style.left = (S.t / D * 100) + "%";
    const k = beatAt(S.t);
    if (k !== S.beat) {
      S.beat = k;
      document.querySelectorAll(".segs .sg").forEach((el, i) => el.classList.toggle("cur", i === k));
      const b = S.beats[k] || {};
      $("beatNow").innerHTML = k >= 0 ? "第 <b>" + k + "</b> 拍 · <b>" + esc(b.name || (S.tl.beats[k] || {}).fx || "") + "</b>" : "";
      if (!S.playing) loadParams();
    }
    renderPins();
  }
  function renderSegs() {
    const box = $("segs");
    box.innerHTML = "";
    if (!S.tl) return;
    const D = S.tl.duration || 1;
    const bs = (S.view ? S.view.beats : S.beats);
    S.tl.beats.forEach((x, i) => {
      const el = document.createElement("div");
      el.className = "sg";
      el.style.width = (x.d / D * 100) + "%";
      const name = (bs[i] && bs[i].name) || x.fx || x.scene || "";
      el.innerHTML = "<b>" + i + "</b>" + esc(name);
      el.title = "第 " + i + " 拍 · " + name + " · " + x.t.toFixed(2) + "s 起 " + x.d.toFixed(2) + "s" + ((bs[i] && bs[i].head) ? "\n" + bs[i].head : "");
      box.appendChild(el);
    });
    S.beat = -1;
    renderScrubMarks();
    paintTime();
  }
  function renderScrubMarks() {
    const box = $("scrubMarks");
    box.innerHTML = "";
    const D = duration() || 1;
    for (const n of S.notes) {
      if (n.aspect !== S.aspect) continue;
      const i = document.createElement("i");
      if (n.status === "done") i.className = "done";
      i.style.left = (n.time / D * 100) + "%";
      i.title = n.id + " " + n.text;
      box.appendChild(i);
    }
  }
  function play(on) {
    if (on === undefined) on = !S.playing;
    if (on && S.t >= duration() - 0.02) seek(0);
    S.playing = on;
    $("playIcon").innerHTML = on ? '<path d="M6 5h4v14H6zM14 5h4v14h-4z"/>' : '<path d="M7 5v14l12-7z"/>';
    const v = S.voice;
    if (v) {
      try {
        if (on) { v.currentTime = Math.max(0, S.t - parseFloat(v.dataset.start || "0")); v.play().catch(() => {}); } else v.pause();
      } catch (e) { /* no audio */ }
    }
    if (on) { S.lastTick = performance.now(); requestAnimationFrame(tick); }
    else loadParams();
  }
  function tick(now) {
    if (!S.playing) return;
    const dt = (now - S.lastTick) / 1000;
    S.lastTick = now;
    const t = S.t + dt;
    if (t >= duration()) { seek(duration()); play(false); return; }
    seek(t);
    requestAnimationFrame(tick);
  }
  $("playBtn").onclick = () => play();
  (function scrubbing() {
    const sc = $("scrub");
    let down = false;
    const at = (e) => {
      const r = sc.getBoundingClientRect();
      return Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)) * duration();
    };
    sc.addEventListener("pointerdown", (e) => { down = true; sc.setPointerCapture(e.pointerId); if (S.playing) play(false); seek(at(e)); });
    sc.addEventListener("pointermove", (e) => { if (down) seek(at(e)); });
    sc.addEventListener("pointerup", () => { down = false; loadParams(); });
  })();

  // ------------------------------------------------------------ aspect / mode / tabs
  function renderAspects() {
    const seg = $("aspectSeg");
    seg.hidden = S.aspects.length < 2;
    seg.innerHTML = "";
    for (const a of S.aspects) {
      const b = document.createElement("button");
      b.textContent = a;
      b.className = a === S.aspect ? "on" : "";
      b.onclick = () => { if (a !== S.aspect || S.view) { play(false); S.aspect = a; loadFilm(a, true); } };
      seg.appendChild(b);
    }
  }
  function setMode(m) {
    S.mode = m;
    document.body.classList.toggle("mark", m === "mark");
    document.querySelectorAll("#modeSeg button").forEach((b) => b.classList.toggle("on", b.dataset.mode === m));
    if (m !== "mark") closeDraft();
  }
  document.querySelectorAll("#modeSeg button").forEach((b) => { b.onclick = () => setMode(b.dataset.mode); });
  function setTab(name) {
    document.querySelectorAll("#tabs button").forEach((b) => b.classList.toggle("on", b.dataset.tab === name));
    for (const p of ["notes", "params", "versions"]) $("pane-" + p).hidden = p !== name;
    if (name === "params") loadParams(true);
  }
  document.querySelectorAll("#tabs button").forEach((b) => { b.onclick = () => setTab(b.dataset.tab); });

  // ------------------------------------------------------------ markers
  function elementAt(x, y) {
    const w = S.win;
    if (!w) return null;
    const doc = w.document;
    const st = doc.createElement("style");
    st.textContent = "*{pointer-events:auto !important}";
    doc.head.appendChild(st);
    let list = [];
    try { list = doc.elementsFromPoint(x, y); } catch (e) { list = []; }
    st.remove();
    const area = S.w * S.h;
    const skip = (el) => el === doc.documentElement || el === doc.body || el.id === "root" || el.id === "canvas";
    const ownText = (el) => Array.from(el.childNodes).some((n) => n.nodeType === 3 && n.textContent.trim());
    const isMedia = (el) => /^(IMG|VIDEO|CANVAS|SVG|PATH|RECT|CIRCLE|POLYGON|LINE|POLYLINE|ELLIPSE)$/i.test(el.tagName);
    let pick = null;
    for (const el of list) {
      if (skip(el)) continue;
      const r = el.getBoundingClientRect();
      if (r.width * r.height > area * 0.7) continue;
      if (ownText(el) || isMedia(el)) { pick = el; break; }
    }
    if (!pick) pick = list.find((el) => !skip(el) && el.getBoundingClientRect().width * el.getBoundingClientRect().height < area * 0.9) || null;
    let whole = false;
    if (!pick) {                                                 // only full-frame layers here: name the beat's scene
      pick = list.find((el) => !skip(el) && el.classList && el.classList.contains("scene")) || list.find((el) => !skip(el)) || null;
      whole = true;
    }
    if (!pick) return null;
    // a glyph wrapped in its own <i class="c">: describe the word/line it belongs to
    let el = pick;
    for (let k = 0; k < 3 && el.parentElement && (el.textContent || "").trim().length <= 1 && !isMedia(el); k++) {
      if (skip(el.parentElement)) break;
      el = el.parentElement;
    }
    const r = el.getBoundingClientRect();
    let text = (el.textContent || "").replace(/\s+/g, " ").trim();
    const src = el.getAttribute && (el.getAttribute("src") || el.getAttribute("href"));
    if (!text && src) text = src.split("/").pop();               // a picture: its file name says which one
    if (whole) text = "整个画面（点在空白处）";
    return {
      tag: el.tagName.toLowerCase(),
      classes: Array.from(el.classList || []).slice(0, 8),
      text: text.slice(0, 40),
      box: [r.left, r.top, r.width, r.height].map((v) => Math.round(v * 10) / 10),
    };
  }

  function describe(el) {
    if (!el) return "空白处";
    let s = el.tag + (el.classes.length ? "." + el.classes.join(".") : "");
    if (el.text) s += "「" + el.text + "」";
    return s;
  }

  $("hit").addEventListener("click", (e) => {
    if (S.view) { toast("正在看旧版本：回到当前再标记"); return; }
    if (S.mode !== "mark") { play(); return; }
    if (S.playing) play(false);
    const r = $("frameWrap").getBoundingClientRect();
    const x = (e.clientX - r.left) / S.scale, y = (e.clientY - r.top) / S.scale;
    const k = beatAt(S.t);
    const b = S.beats[k] || {};
    S.draft = { time: S.t, beat: k, beat_id: b.id || null, fx: b.name || "", aspect: S.aspect, x: x, y: y, element: elementAt(x, y) };
    renderPins();
  });

  function closeDraft() { S.draft = null; renderPins(); }

  function renderPins() {
    const box = $("pins");
    box.innerHTML = "";
    if (!S.tl) return;
    const k = beatAt(S.t);
    for (const n of S.notes) {
      if (n.aspect !== S.aspect || S.view) continue;
      if (n.status === "done" && !$("showDone").checked && S.sel !== n.id) continue;
      const near = Math.abs(n.time - S.t) < 0.05;
      if (!(near || n.beat === k)) continue;          // pins of this beat only: a pin on another beat's picture misleads
      const p = document.createElement("div");
      p.className = "pin" + (n.status === "done" ? " done" : "") + (near || S.sel === n.id ? "" : " far") + (S.sel === n.id ? " sel" : "");
      p.style.left = n.x * S.scale + "px";
      p.style.top = n.y * S.scale + "px";
      p.innerHTML = "<span>" + esc(n.id.replace(/^n/, "")) + "</span>";
      p.title = n.text;
      p.onclick = (e) => { e.stopPropagation(); select(n.id, true); };
      box.appendChild(p);
    }
    if (S.draft) {
      const d = S.draft;
      const p = document.createElement("div");
      p.className = "pin draft";
      p.style.left = d.x * S.scale + "px";
      p.style.top = d.y * S.scale + "px";
      p.innerHTML = "<span>+</span>";
      box.appendChild(p);
      const pop = document.createElement("div");
      pop.className = "pop";
      const W = S.w * S.scale, H = S.h * S.scale;
      let left = d.x * S.scale + 16, top = d.y * S.scale - 20;
      if (left + 290 > W) left = Math.max(4, d.x * S.scale - 296);
      if (top + 150 > H) top = Math.max(4, H - 154);
      pop.style.left = left + "px";
      pop.style.top = Math.max(4, top) + "px";
      pop.innerHTML = '<div class="where">' + fmt(d.time) + " · 第 " + d.beat + " 拍 " + esc(d.fx) + " · " + esc(describe(d.element)) + "</div>" +
        '<textarea id="draftText" placeholder="这里要改什么？比如：数字太小，放大一倍"></textarea>' +
        '<div class="row"><span>回车保存 · Shift+回车换行 · Esc 取消</span><button class="btn small" id="draftSave">保存</button></div>';
      pop.addEventListener("click", (e) => e.stopPropagation());
      box.appendChild(pop);
      const ta = pop.querySelector("textarea");
      if (d.text) ta.value = d.text;
      ta.addEventListener("input", () => { d.text = ta.value; });
      ta.addEventListener("keydown", (e) => {
        if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); saveDraft(); }
        if (e.key === "Escape") closeDraft();
      });
      pop.querySelector("#draftSave").onclick = saveDraft;
      setTimeout(() => ta.focus(), 0);
    }
  }

  async function saveDraft() {
    const d = S.draft;
    if (!d || !(d.text || "").trim()) { toast("先写一句要改什么"); return; }
    const res = await api("/api/notes", { op: "add", note: d });
    if (!res.ok) { toast(res.error || "没保存上"); return; }
    S.notes = res.notes;
    S.draft = null;
    S.sel = S.notes[S.notes.length - 1].id;
    renderNotes(); renderPins(); renderScrubMarks();
    toast("已保存标记 " + S.sel);
  }

  function select(id, seekTo) {
    const n = S.notes.find((x) => x.id === id);
    if (!n) return;
    S.sel = id;
    if (seekTo) {
      if (S.playing) play(false);
      if (n.aspect !== S.aspect && S.aspects.includes(n.aspect)) { S.t = n.time; loadFilm(n.aspect, true); }
      else seek(n.time);
    }
    renderNotes(); renderPins();
  }

  function renderNotes() {
    const box = $("notes");
    box.innerHTML = "";
    const showDone = $("showDone").checked;
    const list = S.notes.slice().sort((a, b) => a.time - b.time);
    const open = S.notes.filter((n) => n.status === "open").length;
    $("noteCount").textContent = open;
    $("notesHint").hidden = S.notes.length > 0;
    for (const n of list) {
      if (n.status === "done" && !showDone) continue;
      const li = document.createElement("li");
      li.className = "note" + (n.status === "done" ? " done" : "") + (S.sel === n.id ? " sel" : "");
      li.innerHTML = '<div class="nh"><span class="num">' + esc(n.id.replace(/^n/, "")) + "</span><span>" + fmt(n.time) + "</span><span>第 " + n.beat +
        " 拍 · " + esc(n.fx) + "</span><span>" + esc(n.aspect) + "</span></div>" +
        '<div class="nt">' + esc(n.text) + "</div>" +
        '<div class="ne">' + esc(describe(n.element)) + "</div>" +
        '<div class="na"><button data-a="edit">改</button><button data-a="done">' + (n.status === "done" ? "重新打开" : "完成") +
        '</button><button data-a="del">删除</button></div>';
      li.onclick = () => select(n.id, true);
      li.querySelectorAll(".na button").forEach((b) => {
        b.onclick = async (e) => {
          e.stopPropagation();
          const a = b.dataset.a;
          if (a === "edit") return editNote(li, n);
          if (a === "del" && !confirm("删除标记 " + n.id + "？")) return;
          const body = a === "del" ? { op: "delete", id: n.id } : { op: "update", id: n.id, status: n.status === "done" ? "open" : "done" };
          const res = await api("/api/notes", body);
          if (res.ok) { S.notes = res.notes; renderNotes(); renderPins(); renderScrubMarks(); }
        };
      });
      box.appendChild(li);
    }
  }
  function editNote(li, n) {
    const t = li.querySelector(".nt");
    const ta = document.createElement("textarea");
    ta.value = n.text;
    t.replaceWith(ta);
    ta.focus();
    ta.onclick = (e) => e.stopPropagation();
    ta.onkeydown = async (e) => {
      if (e.key === "Escape") renderNotes();
      if (e.key === "Enter" && !e.shiftKey && !e.isComposing) {
        e.preventDefault();
        const res = await api("/api/notes", { op: "update", id: n.id, text: ta.value });
        if (res.ok) { S.notes = res.notes; renderNotes(); }
      }
    };
  }
  $("showDone").onchange = () => { renderNotes(); renderPins(); };

  // ------------------------------------------------------------ parameters
  let paramSeq = 0;
  async function loadParams(force) {
    if ($("pane-params").hidden && !force) return;
    if (S.view) { $("phead").innerHTML = '<span class="pt">旧版本只读</span>'; $("fields").innerHTML = ""; return; }
    const k = beatAt(S.t);
    if (k < 0) return;
    if (!force && S.paramsFor === k) return;
    S.paramsFor = k;
    const seq = ++paramSeq;
    const d = S.tl && S.tl.beats[k] ? S.tl.beats[k].d : "";
    const res = await api("/api/params?beat=" + k + "&d=" + d);
    if (seq !== paramSeq || !res.fields) return;
    renderParams(res);
  }
  function renderParams(p) {
    $("phead").innerHTML = '<span class="pt">第 ' + p.beat + " 拍 · " + esc(p.fx) + '</span><span class="pi">video.json beats[' + p.beat + "]" + (p.id ? " id " + esc(p.id) : "") + "</span>";
    const box = $("fields");
    box.innerHTML = "";
    for (const f of p.fields) box.appendChild(fieldEl(f, p.beat));
    const g = document.createElement("div");
    g.className = "group";
    g.textContent = "全片";
    box.appendChild(g);
    for (const f of p.meta) box.appendChild(fieldEl(f, "meta"));
    $("undoBtn").disabled = S.undo <= 0;
  }
  function fieldEl(f, beat) {
    const row = document.createElement("div");
    row.className = "field" + (f.kind === "longtext" ? " wide" : "");
    const lab = document.createElement("label");
    lab.textContent = f.label;
    lab.title = f.path.join(".");
    row.appendChild(lab);
    const ctl = document.createElement("div");
    ctl.className = "ctl";
    row.appendChild(ctl);
    const send = (value, unset) => commit([{ beat: beat, path: f.path, value: value, unset: !!unset }]);
    if (f.kind === "enum") {
      const s = document.createElement("select");
      const opts = (f.optional || !f.present) ? [""].concat(f.options) : f.options;
      for (const o of opts) {
        const op = document.createElement("option");
        op.value = o;
        op.textContent = o === "" ? "（默认）" : o;
        if ((f.present ? f.value : "") === o || (o === "" && f.value == null)) op.selected = true;
        s.appendChild(op);
      }
      s.onchange = () => (s.value === "" ? send(null, true) : send(s.value));
      ctl.appendChild(s);
    } else if (f.kind === "number" || f.kind === "range") {
      const n = document.createElement("input");
      n.type = "number";
      n.step = f.step || "any";
      if (f.value != null) n.value = f.value;
      if (f.placeholder) n.placeholder = f.placeholder;
      if (f.kind === "range") {
        const r = document.createElement("input");
        r.type = "range";
        r.min = f.min; r.max = f.max; r.step = f.step;
        r.value = f.value != null ? f.value : f.min;
        r.oninput = () => { n.value = r.value; };
        r.onchange = () => send(parseFloat(r.value));
        n.min = f.min; n.max = f.max;
        ctl.appendChild(r);
        n.oninput = () => { r.value = n.value; };
      }
      n.onchange = () => {
        if (n.value === "") { if (f.present) send(null, true); return; }
        const v = parseFloat(n.value);
        if (!isNaN(v)) send(v);
      };
      n.onkeydown = (e) => { if (e.key === "Enter") n.blur(); };
      if (f.kind === "number") { n.style.flex = "1"; n.style.width = "auto"; }
      ctl.appendChild(n);
      if (f.placeholder && f.value == null) { /* auto value shown as placeholder */ }
    } else if (f.kind === "bool") {
      const t = document.createElement("button");
      t.className = "toggle" + (f.value ? " on" : "");
      t.title = f.value ? "开" : "关";
      t.onclick = () => send(!f.value);
      ctl.appendChild(t);
    } else if (f.kind === "color") {
      const c = document.createElement("input");
      c.type = "color";
      c.value = f.value.length === 4 ? "#" + f.value.slice(1).split("").map((x) => x + x).join("") : f.value;
      c.onchange = () => send(c.value);
      ctl.appendChild(c);
      const tx = document.createElement("span");
      tx.className = "ro";
      tx.textContent = f.value;
      ctl.appendChild(tx);
    } else if (f.kind === "text" || f.kind === "longtext") {
      const i = document.createElement(f.kind === "text" ? "input" : "textarea");
      if (f.kind === "text") i.type = "text";
      i.value = f.value == null ? "" : f.value;
      i.onchange = () => send(i.value);
      if (f.kind === "text") i.onkeydown = (e) => { if (e.key === "Enter") i.blur(); };
      ctl.appendChild(i);
    } else {
      const ro = document.createElement("span");
      ro.className = "ro";
      ro.textContent = f.value;
      ctl.appendChild(ro);
    }
    if (f.optional && f.present && f.kind !== "enum") {
      const u = document.createElement("button");
      u.className = "unset";
      u.textContent = "×";
      u.title = "删掉这个参数（用默认）";
      u.onclick = () => send(null, true);
      ctl.appendChild(u);
    }
    return row;
  }
  async function commit(changes) {
    $("perr").hidden = true; $("pok").hidden = true;
    busy(true, "检查并构建…");
    const res = await api("/api/param", { aspect: S.aspect, changes: changes });
    busy(false);
    afterWrite(res);
  }
  async function afterWrite(res) {
    if (typeof res.undo === "number") S.undo = res.undo;
    if (!res.ok) {
      $("perr").textContent = res.error || "没有写入";
      $("perr").hidden = false;
      S.paramsFor = null;
      loadParams(true);
      return;
    }
    $("pok").textContent = res.message || "已写入";
    $("pok").hidden = false;
    await refreshState();
    await loadFilm(S.aspect, true);
    S.paramsFor = null;
    loadParams(true);
  }
  async function undo() {
    if (S.view) return;
    busy(true, "撤销中…");
    const res = await api("/api/undo", { aspect: S.aspect });
    busy(false);
    if (!res.ok) { toast(res.error); return; }
    toast("已撤销");
    afterWrite(res);
  }
  $("undoBtn").onclick = undo;

  // ------------------------------------------------------------ versions
  function renderVersions() {
    const box = $("versions");
    box.innerHTML = "";
    $("verCount").textContent = S.versions.length;
    for (const v of S.versions.slice().reverse()) {
      const li = document.createElement("li");
      li.className = "ver" + (S.view && S.view.n === v.n ? " viewing" : "");
      const dur = v.duration ? Number(v.duration).toFixed(1) + " 秒" : "";
      li.innerHTML = '<div class="vh"><span class="vn">第 ' + v.n + ' 版</span><span class="vt">' + esc(v.time) + "</span></div>" +
        '<div class="vnote">' + (v.note ? esc(v.note) : '<span class="vm">（没写说明）</span>') + "</div>" +
        '<div class="vm">' + v.beats + " 拍 · " + dur + "</div>" +
        '<div class="va"><button class="btn ghost small" data-a="view">' + (S.view && S.view.n === v.n ? "回到当前" : "查看") +
        '</button><button class="btn ghost small" data-a="diff">和当前比</button><button class="btn ghost small" data-a="restore">恢复</button></div>';
      li.querySelectorAll("button").forEach((b) => {
        b.onclick = () => versionAction(b.dataset.a, v);
      });
      box.appendChild(li);
    }
  }
  async function versionAction(a, v) {
    if (a === "view") {
      if (S.view && S.view.n === v.n) return loadFilm(S.aspect, true);
      play(false);
      busy(true, "构建第 " + v.n + " 版…");
      const res = await api("/api/version/view", { n: v.n, aspect: S.aspect });
      busy(false);
      if (!res.ok) { banner("<pre>" + esc(res.error) + "</pre>", true); return; }
      S.view = res;
      S.tl = res.timeline;
      banner('<span>正在看 <b>第 ' + v.n + ' 版</b>（只读，不影响当前文件）</span><button class="btn small" id="backLive">回到当前</button>');
      $("backLive").onclick = () => loadFilm(S.aspect, true);
      await setFrame(res.url, S.t);
      renderVersions(); loadParams(true);
    } else if (a === "diff") {
      const res = await api("/api/diff?a=" + v.n);
      $("diff").textContent = res.text || res.error;
      $("diff").hidden = false;
    } else if (a === "restore") {
      if (!confirm("恢复到第 " + v.n + " 版？\n当前的 video.json 会先自动存成一个新版本，不会丢。")) return;
      busy(true, "恢复中…");
      const res = await api("/api/version/restore", { n: v.n });
      busy(false);
      if (!res.ok) { toast(res.error); return; }
      toast("已恢复第 " + v.n + " 版（之前的状态存为第 " + res.before + " 版）");
      await refreshState();
      await loadFilm(S.aspect, true);
    }
  }
  $("snapForm").onsubmit = async (e) => {
    e.preventDefault();
    const res = await api("/api/snap", { note: $("snapNote").value });
    if (res.ok) { S.versions = res.versions; $("snapNote").value = ""; renderVersions(); toast("已存为第 " + res.n + " 版"); }
  };

  // ------------------------------------------------------------ state + reload
  async function refreshState() {
    const st = await api("/api/state");
    if (!st.beats) return st;
    S.film = st.film;
    S.aspects = st.aspects;
    S.beats = st.beats;
    S.notes = st.notes;
    S.versions = st.versions;
    S.undo = st.undo;
    S.prompt = st.agent_prompt;
    S.mtimeSeen = st.mtime;
    renderNotes(); renderVersions(); renderScrubMarks(); renderAspects();
    return st;
  }
  async function poll() {
    try {
      const st = await api("/api/state");
      if (st.beats) {
        if (st.changed_on_disk && !S.view && S.busy <= 0) {
          banner('<span>video.json 在磁盘上改过了</span><button class="btn small" id="reloadBtn">重新构建并刷新</button>');
          $("reloadBtn").onclick = async () => {
            banner("");
            busy(true, "构建中…");
            const r = await api("/api/build", { aspect: S.aspect });
            busy(false);
            await refreshState();
            if (r.error) banner("<div>构建失败：</div><pre>" + esc(r.error) + "</pre>", true);
            await loadFilm(S.aspect, true);
            S.paramsFor = null; loadParams(true);
          };
        }
        if (JSON.stringify(st.notes) !== JSON.stringify(S.notes)) { S.notes = st.notes; renderNotes(); renderPins(); renderScrubMarks(); }
        if (st.versions.length !== S.versions.length) { S.versions = st.versions; renderVersions(); }
      }
    } catch (e) { /* server gone */ }
    setTimeout(poll, 1500);
  }

  $("copyAgent").onclick = async () => {
    const text = S.prompt || "";
    try { await navigator.clipboard.writeText(text); }
    catch (e) {
      const ta = document.createElement("textarea");
      ta.value = text; document.body.appendChild(ta); ta.select();
      try { document.execCommand("copy"); } catch (e2) { /* ignore */ }
      ta.remove();
    }
    toast("已复制：" + text.slice(0, 40) + "…");
  };

  document.addEventListener("keydown", (e) => {
    const tag = (e.target.tagName || "").toLowerCase();
    const typing = tag === "input" || tag === "textarea" || tag === "select";
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "z" && !typing) { e.preventDefault(); undo(); return; }
    if (typing) return;
    if (e.key === " ") { e.preventDefault(); play(); }
    else if (e.key === "m" || e.key === "M") setMode(S.mode === "mark" ? "play" : "mark");
    else if (e.key === "ArrowRight") seek(S.t + (e.shiftKey ? 1 : 1 / 30));
    else if (e.key === "ArrowLeft") seek(S.t - (e.shiftKey ? 1 : 1 / 30));
    else if (e.key === "Escape") closeDraft();
  });

  // debugging / automated checks read this; nothing in the page depends on it
  window.__studio = { S: S, seek: seek, play: play, setMode: setMode, setTab: setTab, select: select, loadFilm: loadFilm };

  (async function start() {
    const st = await refreshState();
    if (!st.beats) { banner("<pre>" + esc(st.error || "打不开") + "</pre>", true); return; }
    await loadFilm(st.aspects[0], false);
    poll();
  })();
})();
