#!/usr/bin/env python3
"""video.json -> a HyperFrames project (index.html + assets) in the chosen style.

  python3 scripts/build.py examples/demo/video.json [--style press] [--aspect 9:16] [--out DIR]
  cd DIR && npx --yes hyperframes@0.8.191 check && npx --yes hyperframes@0.8.191 render -o out.mp4

Python standard library only (fontTools optional, for font subsetting).
"""
import argparse, copy, importlib.util, json, os, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
sys.path.insert(0, str(HERE))
from h9 import apart, cards, core, fx, captions, fonts, marks, pacing, delivery, fit, aefx, derive, beatsync, presenter  # noqa: E402
from h9 import autoplan, filmfile, nav, net, sound  # noqa: E402
from h9 import voicesync  # noqa: E402

GSAP = "https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"


def load_mod(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def load_style(sid):
    p = SKILL / "styles" / f"{sid}.py"
    if not p.exists(): raise SystemExit(f"没有叫 {sid!r} 的风格；能用的：{', '.join(sorted(x.stem for x in (SKILL / 'styles').glob('[!_]*.py')))}")
    m = load_mod(p)
    st = dict(m.STYLE); st["_mod"] = m
    st["_chain"] = derive.chain(sid)                     # a custom style also wears its base's root class
    return st


def scene_fn(name, style):
    over = getattr(style["_mod"], "SCENES", {})
    if name in over: return over[name]
    p = SKILL / "scenes" / f"{name}.py"
    if not p.exists():
        names = set(over)
        for file in (SKILL / "scenes").glob("[!_]*.py"):
            names.add(file.stem)
        raise SystemExit(f"这个风格没有叫 {name!r} 的画面（scene）；能用的：{', '.join(sorted(names))}")
    return load_mod(p).build


def probe(path):
    try:
        return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)]).strip())
    except Exception:
        return 0.0


BASE_CSS = """
* { margin:0; padding:0; box-sizing:border-box; }
html, body { width:{W}px; height:{H}px; overflow:hidden; background:var(--bg); }
#root { position:relative; width:{W}px; height:{H}px; overflow:hidden; background:var(--bg); color:var(--fg); font-family:var(--f-body, sans-serif);
  -webkit-font-smoothing:antialiased; text-rendering:geometricPrecision; font-kerning:normal; }
.clip { position:absolute; inset:0; }
/* a clip outside its time takes everything in it along, and so does an effect's own stage (_screens.py / _media.py draw on an
   untimed one, switched by tweens): a child that sets visibility:visible itself would shine through the pages after it.
   ("; " in front: a turning page also carries backface-visibility:hidden, and that one is not hidden) */
[data-hf-clip-hidden][style*="visibility: hidden"] *,
:is(.scr-root, .mx-root):is([style^="visibility: hidden"], [style*="; visibility: hidden"], [style*="; visibility:hidden"]) * { visibility:hidden !important; }
.scene { overflow:hidden; }
.stage { position:absolute; inset:0; }
.cam { position:absolute; inset:0; transform-origin:50% 50%; }
.em { font-style:normal; position:relative; display:inline-block; white-space:nowrap; }
.em .emt { position:relative; z-index:1; }
.em .emb { position:absolute; z-index:0; display:block; pointer-events:none; transform-origin:0 50%; }
i.c { font-style:normal; display:inline-block; }
img { display:block; }
.cap { top:auto; height:auto; bottom:var(--cap-bottom, 56px); left:0; right:0; text-align:center; pointer-events:none; }
.cap .cp { display:inline-block; font-family:var(--f-cap, var(--f-body)); font-size:var(--cap-size, 46px); font-weight:var(--cap-weight, 700); color:var(--cap-fg, #fff);
  text-shadow:var(--cap-shadow, 0 2px 0 rgba(0,0,0,.8), 0 0 18px rgba(0,0,0,.6)); background:var(--cap-bg, none); padding:var(--cap-pad, 0); letter-spacing:.02em; border-radius:var(--cap-radius, 0); }
.cap .em .emb { display:none; } .cap .em .emt { color:var(--cap-em, var(--accent)); }
#root.v .cap { padding-left:120px; padding-right:120px; }   /* 9:16: clear of the platform's right-hand buttons */
.mascot { pointer-events:none; }
.mascot.mf-tv { background:var(--tv-screen, #1d2b2a); border-radius:26px / 22px; padding:10px; object-fit:contain;
  box-shadow:0 0 0 12px var(--tv-bezel, #2a2622), 0 0 0 14px #000, inset 0 0 40px rgba(0,0,0,.8), 0 24px 50px rgba(0,0,0,.55); }
.mascot.mf-circle { background:var(--mascot-bg, var(--accent)); border-radius:50%; object-fit:cover; object-position:50% 20%; box-shadow:var(--mascot-shadow, 0 10px 30px rgba(0,0,0,.35)); }
.mascot.mf-glow { filter:drop-shadow(0 0 30px var(--mascot-glow, rgba(255,200,120,.45))); }
.mascot.mf-sticker { filter:drop-shadow(0 0 0 #fff) drop-shadow(5px 0 0 #fff) drop-shadow(-5px 0 0 #fff) drop-shadow(0 5px 0 #fff) drop-shadow(0 -5px 0 #fff) drop-shadow(6px 10px 0 rgba(0,0,0,.25)); }
/* keep bottom-left text clear of the mascot */
#root.has-mascot .s-quote .L-lower, #root.has-mascot .s-title .L-left { padding-left:calc(var(--pad, 140px) + var(--mascot-w, 300px)); }
"""


# ---- alpha (transparent) build: meta.alpha / --alpha, used by scripts/alpha.py. Only the effects' own subject is
# drawn: no page ground, style texture layers, effect page frame, captions, nav, presenter, transitions or sound.
# Every alpha branch below is marked "alpha:"; with the switch off the build is byte-for-byte the normal one.
ALPHA_CSS = """
/* alpha: transparent page — only the effect's subject paints */
html, body, #root, #canvas { background:transparent !important; background-image:none !important; }
#root.alpha .clip.scene, #root.alpha .clip.scene.fx { background:none !important; background-image:none !important; box-shadow:none !important; }
#root.alpha .clip.scene::before, #root.alpha .clip.scene::after { display:none !important; }
#root.alpha .fx-tag, #root.alpha .gx, #root.alpha .odg, #root.alpha .sb-sk, #root.alpha .sf-slab { display:none !important; }
"""


BEFORE_ZERO = re.compile(r"\}, ?-\d+(?:\.\d+)?\);")


def _from_zero(tw):
    """a tween placed before 0 s (a lead-in on the first beat) starts at 0 s. GSAP would otherwise move every tween of the
    film right by that amount, away from the clips and the voice."""
    if not tw.startswith("tl."):
        return tw
    return BEFORE_ZERO.sub("}, 0);", tw)


# Beats the automatic anchor leaves at their written start. The rule: an effect whose number or key word is the END of a
# motion (it travels, fills, gathers, scans … and lands on its own cue) needs that lead-in before the word is spoken, so
# its beat must not wait for the word. Only an effect that shows its headline first, or word by word with the voice, is
# anchored (of the fx6 / fx7 families: center_build, path_text, reading_block, cinemagraph).
ANCHOR_SKIP = {"montage", "plate", "transition", "cold_open"}
ANCHOR_SKIP.update((
    # fx6_ui: the pointer travels and works through the steps; the result is the last thing to change
    "card_expand", "cursor_tour", "drag_reorder", "list_insert", "notif_stack", "pull_refresh", "sheet_rise", "step_form",
    "swipe_deck", "tap_press", "toggle_flow", "type_search",
    # fx7_ai: a process runs, then lands
    "agent_trace", "gen_develop", "multi_cursor", "placeholder_pop", "seg_flood", "voice_orb",
    # fx7_ambient: the ground builds up to the number's own cue
    "aurora_band", "constellation_form", "geo_drift", "marble_flow", "orb_tunnel", "rising_dust",
    # fx7_cards: cards are dealt, sorted or packed before the chosen one shows its number
    "condense_card", "cover_flow", "fan_deal", "filter_collapse", "pack_up", "shuffle_deck", "stack_cover",
    # fx7_measures: the value is where the travel ends
    "arc_progress", "cluster_zoom", "cut_line", "hex_cartogram", "phase_disc", "signal_trace", "voronoi_split",
    # fx7_optical: the picture or lens moves until the words can be read
    "lenticular", "moire_lens", "photo_ripple", "reeded_glass", "silver_ribbon", "wind_poster",
    # fx7_paths: things travel along a path, the last stop is the point
    "curve_conveyor", "orbit_select", "ring_to_path", "spiral_gather", "squeeze_strips", "vertigo",
    # fx7_photo: the picture resolves, then the number comes (a cinemagraph only holds: anchored)
    "ascii_pass", "divider_reveal", "redact_lift", "slit_time", "spiral_engrave",
    # fx7_science: the mechanism is shown first, its result is the number
    "gravity_lens", "loop_flow", "paper_puppet", "sequence_lanes", "voxel_resolve", "wave_interference",
    # fx7_toys: the object plays its physics and settles on the number
    "arc_collect", "badge_unlock", "coin_spin_settle", "confetti_fall", "pinball_path", "sand_away", "vinyl_drop",
    # fx7_type: the type moves first and lands on the key word (the three that follow the voice word by word are anchored)
    "cross_tape", "phrase_fill", "stretch_word", "text_ring_3d",
))


def headline(b):
    """the beat's main on-screen words: text / title / big / value (the first one that is a plain string or number)."""
    for key in ("text", "title", "big", "value"):
        v = b.get(key)
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            return str(v)
        if isinstance(v, str) and v.strip():
            return v
    return None


def beat_start(X, cue, before):
    """when a beat starts. "@词" is the next time the word is said after the beat before began, so a phrase that was
    already said earlier in the film does not pull the cut back; a word that is only said earlier still counts."""
    if before is None:
        return X.T(cue)
    try:
        return X.T(cue, after=before + 0.15)
    except SystemExit:
        return X.T(cue)


def auto_anchor(X, beats, times, D, pinned):
    """beats timed by sentence (no "@" cue) whose headline is said > 0.8 s after the beat starts: start the beat
    when the headline is said and let the previous beat run until then. Never earlier, never past the next beat's
    start; the beats of ANCHOR_SKIP, pinned beats and "anchor": false are left alone."""
    if not X.chars:
        return
    for i in range(1, len(beats)):
        b = beats[i]
        if b.get("anchor") is False or i in pinned:
            continue
        cue = b.get("t")
        if isinstance(cue, str) and cue.strip().startswith("@"):
            continue
        if b.get("fx") in ANCHOR_SKIP or b.get("scene") in ANCHOR_SKIP:
            continue
        text = headline(b)
        if not text:
            continue
        t = times[i][0]
        d = times[i][1]
        if i + 1 < len(times):
            nxt = times[i + 1][0]
        elif D:
            nxt = D
        else:
            nxt = t + (float(d) if d else 6.0)
        end = nxt
        if d:
            end = min(end, t + float(d))
        need = 3
        if len(X.spoken_units(text)) <= 3:
            need = 2                                   # a short headline ("名校offer"): its first two units may do
        hit = X.spoken_at(text, t, end, min_units=need)
        if hit is None:
            continue
        if hit <= t + 0.8:
            continue
        if hit > end - 0.6:
            continue                                   # too late to leave the beat on screen long enough
        if d:
            times[i][1] = t + float(d) - hit           # keep where it ends
        pt, pd = times[i - 1]
        if pd and pt + float(pd) >= t - 0.05:
            times[i - 1][1] = hit - pt                 # the previous beat stays up until this one starts
        times[i][0] = hit
        print(f"auto-anchor: beat {i} ({b.get('fx') or b.get('scene')}) {t:.2f}s -> {hit:.2f}s, when \"{text}\" is said")


def field_of(wanted, part):
    """the name of the field that holds this value somewhere in a beat, or None"""
    if isinstance(part, dict):
        for name, value in part.items():
            if value == wanted:
                return name
            found = field_of(wanted, value)
            if found:
                return found
    elif isinstance(part, (list, tuple)):
        for value in part:
            found = field_of(wanted, value)
            if found:
                return found
    return None


def plain_error(error, beats):
    """a picture that cannot be drawn from what its beat holds: which beat, which field, in one or two plain lines"""
    where, here = "", None
    step = error.__traceback__
    while step:                                          # the innermost line of this skill, and the beat being drawn there
        file = Path(step.tb_frame.f_code.co_filename)
        if SKILL in file.parents:
            where = f"{file.relative_to(SKILL)} 第 {step.tb_lineno} 行"
        for name in ("b", "p"):
            value = step.tb_frame.f_locals.get(name)
            if isinstance(value, dict) and any(value is one for one in beats):
                here = value
        step = step.tb_next
    title = "这条片子"
    if here:
        number = [here is one for one in beats].index(True)
        kind = f"效果 {here['fx']}" if here.get("fx") else f"画面 {here.get('scene')}"
        line = fit.plain(fit.as_text(here.get("line") or here.get("text") or "", ""))
        title = f"beat {number}（第 {number + 1} 段，{kind}" + (f"，「{line[:24]}」" if line else "") + "）"
    chosen = field_of(error.args[0], here) if isinstance(error, KeyError) and error.args and here else None
    if chosen:                                           # not a missing field: a name this picture does not know
        problem = f"\"{chosen}\" 写的「{error.args[0]}」没有这一种"
    elif isinstance(error, KeyError) and error.args:
        problem = f"少写了 \"{error.args[0]}\"：这个画面要靠它才能画，写进 video.json 里这一段（或它的列表项）再来一次"
    else:
        problem = f"画不出来：{type(error).__name__}: {error}。多半是某个列表空着，或者该写数字的地方写了别的"
    return f"{title}{problem}。\n  出错的位置：{where}（要看完整的报错：H9_TRACE=1）"


def draw_scene(X, b, style, t, d, cid):
    """one beat's picture; a field that is missing or cannot be drawn stops the build with a plain message"""
    try:
        scene_fn(b["scene"], style)(b, X, t, d, cid)
    except Exception as error:
        if os.environ.get("H9_TRACE"):
            raise
        raise SystemExit(plain_error(error, X.v["beats"])) from None


def scene_or_spare(X, b, spare, style, t, d, cid):
    """build one beat's scene and return the beat as built: a scene that refuses its words (too long, too many) gives way to
    the picture in the beat's "else", when it has one; without an "else" the build stops with the scene's own message"""
    if not spare or spare.get("fx") == b.get("fx"):
        draw_scene(X, b, style, t, d, cid)
        return b
    before = {}
    for key, value in X.__dict__.items():
        before[key] = (value, copy.copy(value) if isinstance(value, (list, dict, set)) else None)
    try:
        draw_scene(X, b, style, t, d, cid)
        return b
    except SystemExit as refusal:
        print(f"beat {X.cue_beat}: {refusal}——换成 {spare.get('fx')}")
    for key in list(X.__dict__):                     # take back what the scene had already put on the page
        if key not in before:
            del X.__dict__[key]
    for key, (value, content) in before.items():
        if isinstance(value, list):
            value[:] = content
        elif isinstance(value, (dict, set)):
            value.clear()
            value.update(content)
        X.__dict__[key] = value
    for key in ("least", "else"):
        spare.pop(key, None)
    draw_scene(X, spare, style, t, d, cid)
    return spare


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--style"); ap.add_argument("--aspect"); ap.add_argument("--out")
    ap.add_argument("--lang", help="pick this language from multilingual fields (default meta.lang, else zh)")
    ap.add_argument("--alpha", action="store_true", help="transparent build for scripts/alpha.py (same as meta.alpha)")
    a = ap.parse_args()
    vpath = Path(a.video).resolve()
    video = filmfile.read(vpath)
    lang = a.lang or (video.get("meta") or {}).get("lang") or "zh"
    video = delivery.resolve_lang(video, lang)          # {"zh": …, "en": …} anywhere in the file -> one language
    meta = video.setdefault("meta", {})
    if SKILL / "examples" in vpath.parents:
        meta.setdefault("fx_names", True)               # the films that show the effects off print each effect's name in the corner
    meta["lang"] = lang
    alpha = bool(a.alpha or meta.get("alpha"))           # alpha: transparent build (see ALPHA_CSS)
    sid = a.style or meta.get("style", "press")
    style = load_style(sid)
    brand = delivery.apply_brand(style, meta, vpath.parent)
    aefx.apply_style(style)                                               # effects' page themes follow the style's palette
    series = meta.get("series") or {}
    if series.get("opener") and not meta.get("lead"):
        meta["lead"] = float(series.get("opener_dur", 1.8))     # the narration starts after the series card
    aspect = a.aspect or meta.get("aspect", "16:9")
    out = Path(a.out).resolve() if a.out else vpath.parent / "build" / f"{sid}_{aspect.replace(':', 'x')}"
    out.mkdir(parents=True, exist_ok=True)
    X = core.Ctx(video, style, out, vpath.parent, aspect)
    if alpha:
        X.alpha = True                                   # alpha: aefx._context leaves out the effect page frame
        if getattr(style["_mod"], "WORLD", None):
            raise SystemExit(f"alpha: 风格 {sid} 把整片做成一个连续的三维场景，没有可以单独透明导出的效果层；换一个风格再导出")
    if isinstance(meta.get("music"), str) and meta["music"][:1] in ("$", "~"):      # "$H9_MEDIA/music/…" library paths
        meta["music"] = os.path.expandvars(os.path.expanduser(meta["music"]))
    # measured music beats (meta.music_beats or <music>.beats.json): cuts, sfx and quick-cut runs land on them
    X.music_beats = beatsync.load(meta, vpath.parent)
    X.snapper = beatsync.Snapper(X.music_beats, X.fps) if X.music_beats else None

    # narration + timing
    voice = meta.get("voice")
    # with a voice file the word times always come from that recording (verified, or re-aligned on it); a words.json
    # estimated from the text or made for another take is never laid under a real voice (h9/voicesync.py)
    words_path = voicesync.resolve(vpath, meta)
    if words_path:
        X.load_words(words_path)
        X._words = X.words
    else:
        X._words = []
    # time edits: inserted silences (meta.gaps) and a silent lead-in (meta.lead) move the voice and every cue
    voice_url = X.asset(voice, "audio") if voice else None
    voice_url, lead, _ = pacing.time_edits(X, meta, voice_url)
    D = float(meta.get("duration") or 0) or (lead + probe(out / voice_url) + float(meta.get("tail", 0.6)) if voice else 0)
    if voice and meta.get("duration"):
        need = lead + probe(out / voice_url)
        if D < need - 0.05 or voicesync.estimated_meta(vpath, meta):
            # a duration written before the recording existed (or estimated from the text) follows the recording
            print(f"voice-sync: meta.duration {D:.2f}s 是录音之前定的，按录音改为 {need + float(meta.get('tail', 0.6)):.2f}s")
            D = need + float(meta.get("tail", 0.6))
    if not D and X.chars:                                # no recording and no duration: the (estimated) words say how long it is
        D = X.chars[-1][2] + float(meta.get("tail", 0.8))
    filmfile.check(video, needs_scene=not getattr(style["_mod"], "WORLD", None))
    beats = video["beats"]
    fx.check_tr(beats)                               # a misspelt transition name stops the build
    marks.check(beats)                               # so does a `marks` that cannot be drawn
    times = []
    pinned = set()
    for i, b in enumerate(beats):
        if b.get("t") is not None:
            t = beat_start(X, b["t"], times[-1][0] if times else None)
        elif i == 0:
            t = 0.0                                  # the first beat may leave out its start
        else:
            if not times[-1][1]:
                filmfile.no_start(i)
            t = times[-1][0] + times[-1][1]
        d = b.get("d")
        if b.get("fx") == "montage" and not d and (i + 1 == len(beats) or beats[i + 1].get("t") is None):
            # a quick-cut run followed by a chained beat: start it on a beat and make it exactly as long as the run
            if X.snapper and i and b.get("snap") is not False:
                t = X.snapper.snap(t, b.get("t"), f"beat {i} (montage)", times[-1][0] + 4 / X.fps, None, X.snapper.period() * 1.02)
            d = beatsync.run_end(X, b, t) - t
            pinned.add(i)
        times.append([t, d])
    if series.get("opener") and times and times[0][0] < lead:     # the first page starts when the series card ends
        times[0][0] = lead
    if X.snapper:
        beatsync.snap_beats(beats, times, X.snapper, lead if series.get("opener") else 0.0, skip=pinned)
    auto_anchor(X, beats, times, D, pinned)          # a beat's headline appears when it is said, not at the sentence start
    for i, (t, d) in enumerate(times):
        nxt = times[i + 1][0] if i + 1 < len(times) else D
        times[i][1] = float(d) if d else nxt - t
    filmfile.check_times(times, D)
    if not D: D = times[-1][0] + times[-1][1]
    spares = []
    for i, b in enumerate(beats):                    # a storyboard made before the recording: a scene it leaves too little
        spares.append(autoplan.spare_of(b))
        b = autoplan.quicker(b, round(times[i][1], 3))            # time gives way to the quicker picture in its "else"
        if b is not beats[i]:
            print(f"beat {i}: {beats[i].get('fx')} 至少要 {beats[i]['least']} 秒，录音只留了 {times[i][1]:.1f} 秒，换成 {b.get('fx')}")
        beats[i] = {k: v for k, v in b.items() if k not in ("least", "else")}
    X.duration = D
    X.beat_times = times
    for i, b in enumerate(beats):              # beat cuts on "@词": checked against the voice like every other cue
        cue = b.get("t")
        if isinstance(cue, str) and cue.strip().startswith("@"):
            X.cue_log.append({"beat": i, "cue": cue.strip(), "t": round(times[i][0], 3), "kind": "cut"})

    # a "world" style builds the whole film as one continuous set (e.g. the 3D studio); otherwise scene by scene
    X.extra_head = X.extra_body = ""
    world = getattr(style["_mod"], "WORLD", None)
    X.sfx_muted, X.sfx_quiet = set(), set()
    if world:
        try:
            world(beats, times, X, D)
        except Exception as error:
            if os.environ.get("H9_TRACE"):
                raise
            raise SystemExit(plain_error(error, beats)) from None
        sound.snap(X, 0, len(X.tws), 0)
        unused = [str(i) for i, b in enumerate(beats) if i and isinstance(b.get("tr"), str) and b["tr"] not in fx.CUTS]
        if unused:
            print(f"beat {'、'.join(unused)}: tr 没有用上，{sid} 整片是一个连续的场景，镜头自己走到下一句；要用转场就换一个一拍一页的风格")
        beside = [name for key, name in (("presenter", "真人（meta.presenter）"), ("device", "设备外壳（meta.device）")) if meta.get(key)]
        if beside:
            print(f"{'和'.join(beside)}没有画：{sid} 整片是一个连续的场景，放不下它；要用就换一个一拍一页的风格（reel、press、minimal、flat、ink……）")
    # presenter layer + chapter device (meta.presenter / meta.device / beat "chapter": {...}); None when absent
    layers = None
    if not world and not alpha:                          # alpha: no presenter / chapter device
        layers = presenter.plan(X, video, beats, times, D, style)
    prev, mood, spans = None, None, []
    alpha_beats = []                                     # alpha: [{"i", "t", "d", "fx", "ids"}] the clips each beat made
    for i, (b, (t, d)) in enumerate(zip(beats, times)):
        if world: break
        # scenes + seams: inside a chapter = (velocity-matched) cut; a new chapter = the style's signature transition
        cid = b.get("id") or X.uid("s")
        X.beat = {"t": t, "d": d, "i": i + int(meta.get("beat_offset", 0)), "n": int(meta.get("beat_total", len(beats)))}   # longform chapters keep global page numbers
        # does the style play its own cut at this beat's start / end, or does a transition named in "tr" play there instead?
        X.beat["own_in"] = fx.own_cut(b)
        X.beat["own_out"] = i + 1 >= len(beats) or fx.own_cut(beats[i + 1])
        X.beat_marks = marks.build(X, cid, b)
        if layers:
            layers.begin(X, i)                                            # the beat lays out in the space the presenter leaves
        n_tw, n_audio, n_els = len(X.tws), len(X.audio), len(X.els)
        X.cue_beat, X.cue_kind, X.cue_marks = i, "key", []                # word-anchored moments of this beat (core.T / enter)
        X.stage_fit = b.get("frame_fit")                                  # {"scale", "x", "y"}: zoom the scene to fill the frame
        apart.begin(X, i)
        b = beats[i] = scene_or_spare(X, b, spares[i], style, t, d, cid)
        apart.end(X, i, b, n_els, n_tw)                                   # its CSS stays off the other pages
        if b.get("fx") and hasattr(style["_mod"], "FX_DONE"):
            style["_mod"].FX_DONE(X, cid, n_els)                          # a style that fits effect pages into a window of its own
        X.stage_fit = None
        sound.snap(X, n_tw, len(X.tws), n_els)                            # each sound onto the frame its motion lands
        if b.get("sfx") in ("off", False): X.sfx_muted.add(X.beat["i"])   # "sfx": "off" = this beat makes no effect sounds
        if b.get("mood") == "heavy" or b.get("fx") in sound.QUIET_FX: X.sfx_quiet.add(X.beat["i"])   # quiet beats stay quiet
        mood = b.get("mood", mood) if i else b.get("mood")
        delivery.paint_mood(X, cid, n_els, mood)                          # "mood": "heavy" → the dark token set for this beat
        cards.fit(X, b, cid, n_els)                                       # small print and marks read on this page's cards
        pacing.rate_adapt(X, b, t, d, cid, n_tw, n_audio, n_els)          # speaking rate sets the tempo (meta.rate_adapt)
        pacing.elastic(X, b, t, d, cid, n_tw, n_audio, n_els, i)     # keep the beat alive / fit a short entrance
        pacing.sound_moments(X, b, t, d, cid)                             # "sfx": sound + visual hit on one frame
        if layers:
            layers.end(X, i)
        spans.append((cid, t, d, b.get("hold") == "static"))
        X.__dict__.setdefault("cue_marks_by_beat", []).append([i, sorted(set(X.cue_marks))])
        X.cue_beat = None
        if alpha:                                        # alpha: record this beat's clips; hard cuts only
            ids = []
            for el in X.els[n_els:]:
                m = re.search(r'\bid="([^"]+)"', el)
                if m:
                    ids.append(m.group(1))
            alpha_beats.append({"i": i, "id": b.get("id"), "scene": b.get("scene"), "fx": b.get("fx"),
                                "t": round(t, 3), "d": round(d, 3), "ids": ids})
            prev = cid
            continue
        if i > 0:
            tr = b.get("tr")
            if isinstance(tr, str) and tr not in fx.CUTS:
                if layers: layers.transition(X, i, t, tr)                 # beside a presenter: in the graphics' part of the frame
                else: fx.transition(X, t, tr)
            elif layers and layers.owns_transition(b): pass               # the chapter device changes chapter itself
            elif b.get("chapter") or tr is True: fx.transition(X, t, None)
            else: fx.cut(X, prev, cid, t, tr if isinstance(tr, str) else None)
        prev = cid
    pacing.breaths(X, spans, D)                                           # a small inhale in each narration pause (meta.breath)
    if layers:
        layers.build(X)                                                   # the presenter + the device chrome and grounds
    if not alpha:                                                         # alpha: no nav, labels, texture layers, captions
        nav.build(X, video, beats, times, D, style, [s[0] for s in spans])   # step navigator + pinned header (meta.nav / beat "pin")
    fit.scope_media(X)                                                    # video wrappers only while their video plays
    if not alpha:
        if series.get("opener"): delivery.series_opener(X, meta, float(meta.get("lead") or 1.8))
        delivery.ai_label(X, D, meta)
        delivery.logo_mark(X, D, brand)
        fx.overlays(X, D)
        # beats with "caption": false (their screen already shows the words) get no subtitle pages
        # "caption_until": "@词" = subtitles up to that word, then the picture says the rest
        X.caption_mute = []
        for b, (t, d) in zip(beats, times):
            if b.get("caption_until") is not None:
                X.caption_mute.append((min(t + d, max(t, float(X.T(b["caption_until"], t)))), t + d))
            elif b.get("caption") is False:
                X.caption_mute.append((t, t + d))
        # "caption_pos": {"bottom": px, "align": …}: this beat's subtitle pages sit there, whatever the style pins
        X.caption_pos = [(t, t + d, b["caption_pos"]) for b, (t, d) in zip(beats, times) if isinstance(b.get("caption_pos"), dict)]
        captions.build(X, D, meta.get("caption_fix"), meta.get("caption_len"))
        captions.srt(X, D, out / "captions.srt", meta.get("caption_fix"))

    # mascot (faceless host): a transparent talking video. corner = always on; cameo = only on beats with "host": true + the outro;
    # off (style mode "none" / "off", or meta.mascot_mode "off") = no host, except beats that ask with "host": "force"
    mmode = core.mascot_mode(style, meta)
    if meta.get("mascot") and not meta.get("mascot_mode") and core.has_speaker(style, meta) and not alpha:
        print('mascot: 画面里已经有真人口播（meta.presenter），主持人形象不再出场；某一拍还要它，在那一拍写 "host": "force"')
    wins = []
    if meta.get("mascot") and not alpha:                 # alpha: no host
        if mmode == "corner":
            wins = [(0.0, D)]
        elif mmode == "off":
            wins = [(t, d) for b, (t, d) in zip(beats, times) if b.get("host") == "force"]
        else:
            wins = [(t, d) for b, (t, d) in zip(beats, times) if b.get("host") or b["scene"] == "outro"]
    if wins:
        m = style.get("mascot", {})
        url = X.asset(meta["mascot"], "video")
        frame = m.get("frame", "none")
        src_d = probe(X.out / url) or D
        for k, (a, dur) in enumerate(wins):
            mid = "mascot" if a + dur >= D - 0.01 else f"mascot{k}"
            ms = a % src_d if a + dur <= src_d or src_d <= dur else min(a % src_d, max(0.0, src_d - dur))   # a short talking loop: start inside it
            X.clip(mid, a, dur, "", f"mascot mf-{frame}", 45, track=13 + k % 2, tag="video", attrs=f'src="{url}" muted playsinline data-media-start="{ms:.3f}"')
            if a > 0.01:
                X.tw(f'tl.from("#{mid}", {{scale:0.6, yPercent:20, opacity:0, transformOrigin:"50% 100%", duration:0.45, ease:"back.out(1.7)"}}, {a:.3f});')
                X.sfx(a, "mascot")
        key = "portrait" if X.portrait else "landscape"
        pos = m.get(key, m.get("landscape", {"left": 24, "bottom": 0, "h": 380}))
        X.css("mascot-pos", ".mascot { top:auto; right:auto; left:auto; bottom:auto; " + " ".join(f"{k}:{v}px;" for k, v in pos.items() if k != "h") + f" width:{pos['h']}px; height:{pos['h']}px; }}")

    # audio
    aud = []
    X.music_up = beatsync.up_windows(beats, times, meta) if meta.get("music") else []
    mvol = meta.get("music_volume", 0.12)
    if voice:
        aud.append(f'<audio id="voice" class="clip" src="{voice_url}" data-start="{(f"{lead:.3f}" if lead else "0")}" data-duration="{D - lead:.3f}" data-track-index="40" data-volume="1"></audio>')
    mm = meta.get("music_moods") or {}
    if meta.get("music") and mm and not world:
        # mood changes swap the music bed: one clip per segment, each starting at the same point of its own track, crossfaded
        for k, (m0, m1, md) in enumerate(delivery.mood_segments(beats, times, D)):
            src = mm.get(md, meta["music"])
            url = pacing.duck(X, meta, X.asset(src, "audio"))
            a0, a1 = max(0.0, m0 - (0.4 if k else 0)), min(D, m1 + 0.4)
            aud.append(f'<audio id="music{k}" class="clip" src="{url}" data-start="{a0:.3f}" data-duration="{a1 - a0:.3f}" data-media-start="{a0:.3f}" data-track-index="{41 if k % 2 == 0 else 39}" '
                       f'data-volume="{beatsync.bed_volume(X, mvol)}" data-fade-in="{0.8 if k == 0 else 0.4}" data-fade-out="{2 if a1 >= D - 0.01 else 0.4}"></audio>')
    elif meta.get("music"):
        music_url = pacing.duck(X, meta, X.asset(meta["music"], "audio"))
        aud.append(f'<audio id="music" class="clip" src="{music_url}" data-start="0" data-duration="{D:.3f}" data-track-index="41" data-volume="{beatsync.bed_volume(X, mvol)}" data-fade-in="0.8" data-fade-out="2"></audio>')
    # effect sounds: peak on the motion's landing frame, variants rotated, levels set against the voice (h9/sound.py)
    placed, sfx_plan, sfx_ref = sound.schedule(X, D, (out / voice_url) if voice else None,
                                               pacing.speech_spans(X._words) if X._words else [])
    lanes = []   # greedy lane allocation so no two SFX share a track while overlapping
    for i, (t, url, vol, ms) in enumerate(placed):
        if t >= D - 0.05: continue
        t = max(t, 0); dur = min((probe(out / url) or 1.0) - ms, D - t)
        k = next((j for j, end in enumerate(lanes) if end <= t), None)
        if k is None: lanes.append(0); k = len(lanes) - 1
        lanes[k] = t + dur
        mst = f' data-media-start="{ms:.3f}"' if ms > 0 else ""
        aud.append(f'<audio id="fx{i}" class="clip" src="{url}" data-start="{t:.3f}" data-duration="{dur:.3f}"{mst} data-track-index="{42 + k}" data-volume="{vol}"></audio>')
    if alpha:                                            # alpha: silent page; the placed effect sounds go to alpha.json
        aud = []
        X.alpha_sfx = [{"t": round(max(t, 0), 4), "src": url, "vol": vol, "ms": round(ms, 4)} for t, url, vol, ms in placed if t < D - 0.05]

    # css: tokens + fonts + base + transitions + scenes + style
    for s in style.get("folio", []): X.used_text.update(s)
    tok = style["tokens"]
    tok_css = ":root { " + " ".join(f"--{k}:{v};" for k, v in tok.items()) + " }"
    X.used_text.update(fonts.page_text(X))               # whatever stands on the page is in the font subset
    font_css = fonts.build(X, "".join(X.used_text))
    base_css = BASE_CSS.replace("{W}", str(X.W)).replace("{H}", str(X.H))
    TW, TH = X.target
    if X.canvas:     # laid out as the base aspect, shown through a window of the target size
        sc, tx, ty = X.canvas
        # the runtime sizes #root and its timed children to the target, so the base-size page lives in an untimed
        # #canvas inside it (timed clips nested in an untimed wrapper keep their own timing); audio stays at the root
        base_css = base_css.replace(f"html, body {{ width:{X.W}px; height:{X.H}px;", f"html, body {{ width:{TW}px; height:{TH}px;")
        base_css = base_css.replace(f"#root {{ position:relative; width:{X.W}px; height:{X.H}px;", f"#root {{ position:relative; width:{TW}px; height:{TH}px;")
        base_css += (f"\n#canvas {{ position:absolute; left:0; top:0; width:{X.W}px; height:{X.H}px; overflow:hidden; background:var(--bg);"
                     f" transform:translate({tx:.2f}px, {ty:.2f}px) scale({sc}); transform-origin:0 0; }}\n")
    if lang in delivery.RTL:     # Arabic / Hebrew lines run right to left (punctuation on the correct side); the layout itself is not mirrored
        base_css += "\n#root :is(h1, h2, h3, p, div, span, b, em, i, li, td, th) { unicode-bidi:plaintext; }\n"
    base_css += "\nsup.ss, sub.ss { font-size:.58em; line-height:0; position:relative; vertical-align:baseline; } sup.ss { top:-.62em; } sub.ss { top:.24em; }\n"
    css = "\n".join([font_css, tok_css, base_css, fx.TR_CSS,
                     *apart.keep(X), cards.css(X), style.get("css", "")])
    if style.get("circles"):      # a style that squares every corner keeps the round things round: a medal, a coin, a record
        css = css.replace("border-radius:50%", "border-radius:50% !important")
        X.els = [el.replace("border-radius:50%", "border-radius:50% !important") for el in X.els]
    if alpha:
        css += ALPHA_CSS                                 # alpha: last, so it wins over style grounds and textures
    if layers:      # regions: effects' aspect rules and viewport units follow the region they sit in
        css = presenter.scope_css(css)
        scoped = []
        for el in X.els:
            scoped.append(presenter.scope_units(el))
        X.els = scoped
    page = f"""<!doctype html>
<html lang="{ {"zh": "zh-CN", "en": "en", "ja": "ja", "ko": "ko"}.get(lang, lang) }"><head><meta charset="UTF-8"><meta name="viewport" content="width={TW}, height={TH}">
<title>{core.esc(meta.get('title', 'hat9'))} · {sid}</title>
<script src="{GSAP}"></script>
{X.extra_head}
<style>{css}</style></head>
<body>
<div id="root" class="{' '.join('st-' + c for c in style['_chain'])} {'v' if X.portrait else 'h'}{' has-mascot' if meta.get('mascot') and mmode == 'corner' else ''}{' alpha' if alpha else ''}" data-composition-id="main"{' data-motion-blur="on"' if style.get("motion_blur", False) else ''} data-start="0" data-duration="{D:.3f}" data-width="{TW}" data-height="{TH}">
{(f'<div id="canvas">' + chr(10).join(X.els) + '</div>') if X.canvas else chr(10).join(X.els)}
{chr(10).join(aud)}
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(_from_zero(tw) for tw in X.tws)}
tl.set({{}}, {{}}, {D:.3f});
for (const tw of tl.getChildren(true, true, false)) if (!tw.targets().length) tw.kill();   // an animation whose element is not on this page must not stop the others
tl.totalTime(0.0001, true);   // a timeline that never moved ignores seek(0): whatever is switched on at 0 s (the first beat's stage) would stay off
window.__timelines["main"] = tl;
</script>
{X.extra_body}
</body></html>
"""
    (out / "index.html").write_text(net.page(page), encoding="utf-8")
    (out / "hyperframes.json").write_text(json.dumps({"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
        "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"}, "media": {"autoProxy": True}}, indent=2), encoding="utf-8")
    (out / "meta.json").write_text(json.dumps({"id": f"hat9-{sid}", "name": f"{meta.get('title', 'hat9')} · {style['name']}"}, ensure_ascii=False), encoding="utf-8")
    (out / "package.json").write_text(json.dumps({"name": f"hat9-{sid}", "private": True, "type": "module"}, indent=2), encoding="utf-8")
    # resolved beat times, for the storyboard check, the stills board and samples (scripts/brief.py, stills.py, sample.py)
    tl_json = {"duration": round(D, 3), "lead": lead, "style": sid, "beats": [
        {"i": i, "t": round(t, 3), "d": round(d, 3), "scene": b.get("scene"), "fx": b.get("fx")} for i, (b, (t, d)) in enumerate(zip(beats, times))]}
    if X.music_beats:      # beat sync: what moved onto the music's beats, and what review.py's av-sync check needs
        beatsync.record(X, tl_json, beats, D)
    tl_json["fps"] = X.fps
    tl_json["sfx_level"] = meta.get("sfx_level", "normal")
    tl_json["sfx_voice_lufs"] = sfx_ref
    tl_json["sfx_plan"] = sfx_plan
    # voice <-> picture: every word-anchored moment and the word times the film was timed by (h9/voicesync.check)
    tl_json["cues"] = X.cue_log
    tl_json["cue_marks"] = X.__dict__.get("cue_marks_by_beat", [])
    starts, said = [], []
    for w in voicesync.voiced(X._words):
        starts.append(round(float(w["s"]), 3))
        said.append([str(w["w"]), round(float(w["s"]), 3), round(float(w["e"]), 3)])
    tl_json["words"] = said                              # every spoken word in film time, also where the captions are off
    tl_json["voice_sync"] = {"words": str(words_path.name) if words_path else None,
                             "words_end": round(float(voicesync.voiced(X._words)[-1]["e"]), 3) if starts else None,
                             "word_starts": starts}
    (out / "timeline.json").write_text(json.dumps(tl_json, ensure_ascii=False, indent=1), encoding="utf-8")
    if alpha:                                            # alpha: per-beat clip ids + placed sounds for scripts/alpha.py
        (out / "alpha.json").write_text(json.dumps({"duration": round(D, 3), "fps": X.fps, "width": TW, "height": TH,
                                                    "style": sid, "beats": alpha_beats, "sfx": getattr(X, "alpha_sfx", [])},
                                                   ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{out}  {TW}x{TH}{f' (laid out as {X.layout})' if X.canvas else ''}  {D:.2f}s  {len(X.els)} clips  {len(X.tws)} tweens  style={sid}")


if __name__ == "__main__":
    main()
