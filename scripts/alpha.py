#!/usr/bin/env python3
"""alpha — export effects with a transparent background, to lay over your own footage in an editor.

  python3 scripts/hat9.py alpha <film dir | video.json> [--beat N|id ...] [--aspect 16x9|9x16|both]
                                [--format auto|prores|webm|png] [--out DIR] [--whole] [--tail 0.5] [--sfx] [--style s]

  default    every effect beat of the film becomes its own clip, <nn>_<beat id or fx>.<ext> (nn counts beats from 1)
  --beat     only these beats: a number (from 1, as in the clip names) or a beat "id"; repeat or comma-separate
  --whole    the whole timeline as one clip (refused beats are left empty and named)
  --format   prores (= auto): ProRes 4444 .mov with alpha · webm: VP9 with alpha · png: a PNG sequence per clip
  --tail S   hold the last frame S seconds longer (handles for the editor); default 0
  --sfx      also write each clip's effect sounds as <clip>.wav next to it (no voice, no music)
  --out      default <film dir>/alpha/

What is transparent: the style's page ground, paper / grain / vignette layers, the chapter device, captions, nav,
the presenter and transitions are left out (build.py --alpha); the effect's own subject keeps its shadows and glows
as real alpha. Effects that cannot work that way (full-frame footage or photos, WebGL scenes with an opaque canvas,
effects whose look IS the ground) are refused with the reason, never exported wrong (REFUSE below).

How: build.py --alpha → one HyperFrames composition per clip, time-shifted so the beat starts at frame 0 → rendered
as RGBA PNG frames (HyperFrames png-sequence) → encoded here with ffmpeg (prores_ks 4444 yuva444p10le, straight
alpha / libvpx-vp9 yuva420p). Gate: 3 frames of every clip are decoded back and the clip fails when its alpha is
fully opaque (a ground leaked in) or fully empty. Writes <out>/manifest.json and <out>/README.txt.

Exit code: 0 = every selected clip exported or explained; 1 = a render / encode / gate failure; 2 = nothing exportable.
"""
import argparse, json, re, shutil, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
from h9 import filmfile  # noqa: E402
from h9.system import hf  # noqa: E402
PY = sys.executable

# Effects that are refused, with the reason shown to the user. Decided by rendering every effect transparent and
# looking at it over magenta (opaque frame = refused); everything else is exported, and the gate after export still
# fails a clip whose alpha comes out fully opaque or empty.
_FOOTAGE = "整屏是视频或照片本身（画面就是素材），没有可以抠出来的主体；需要的话直接把原素材放进剪辑软件"
_GROUND = "这个效果的样子就是背景本身（暗场 / 光斑 / 折射 / 条纹 / 氛围背景 / 纵深场景 / 蓝图格 / 整页底色），去掉背景就没有效果了"
_PAGE = "效果是铺满整屏的一面墙或一整页（底板就是内容），透明导出只会得到一块不透明的方块"
_CAMERA = "镜头一路推进到设备屏幕里面，后半段整屏都是屏幕画面，透明导出会是一整块不透明画面"
_FLOOR = "画面靠桌面或水面接住光，去掉这一层以后会留下一块暗斑或一条浅色的横带，叠到别的画面上不干净"
_PLACE = "这个真 3D 效果是一整个立体场景（天空、地面、墙或房间就是画面），没有可以单独取出来的主体；真 3D 里主体能单独取出来的见 references/alpha.md"

REFUSE = {
    # full-frame footage / photos
    "parallax": _FOOTAGE, "portal": _FOOTAGE, "plate": _FOOTAGE, "match_cut": _FOOTAGE, "mosaic": _FOOTAGE,
    "callout": _FOOTAGE, "footage": _FOOTAGE, "media": _FOOTAGE, "montage": _FOOTAGE, "beat_cut": _FOOTAGE,
    "pip": _FOOTAGE, "freeze_frame": _FOOTAGE, "speed_ramp": _FOOTAGE, "hud_lock": _FOOTAGE, "glass": _FOOTAGE,
    "text_mask": _FOOTAGE, "type_mask": _FOOTAGE, "interlude": _FOOTAGE, "reaction": _FOOTAGE,
    "earth_zoom": _FOOTAGE, "clip_style": _FOOTAGE, "photo_ripple": _FOOTAGE,
    "ascii_pass": _FOOTAGE, "cinemagraph": _FOOTAGE, "divider_reveal": _FOOTAGE, "slit_time": _FOOTAGE,
    "seg_flood": _FOOTAGE,
    # the look is the ground
    "spotlight_stage": _GROUND, "glass_number": _GROUND, "black_slam": _GROUND, "blueprint_draw": _GROUND,
    "cold_open": _GROUND, "talking_head": _GROUND,
    "aurora_band": _GROUND, "constellation_form": _GROUND, "geo_drift": _GROUND, "marble_flow": _GROUND,
    "orb_tunnel": _GROUND, "rising_dust": _GROUND, "vertigo": _GROUND, "reeded_glass": _GROUND, "moire_lens": _GROUND,
    "wave_interference": _GROUND,
    # full-frame walls / camera inside the device
    "card_wall": _PAGE, "mosaic_number": _PAGE, "device_spin": _CAMERA,
    "lenticular": _PAGE, "wind_poster": _PAGE, "spiral_engrave": _PAGE, "voronoi_split": _PAGE,
    # real 3D: places the camera is in, and pictures that fill the frame
    "night_city": _PLACE, "million_dots": _PLACE, "real_volume": _PLACE, "data_terrain": _PLACE, "liquid_tubes": _PLACE,
    "monolith": _PLACE, "infinity_room": _PLACE, "popup_book": _PLACE, "paper_plane": _PLACE, "gallery_walk": _PLACE,
    "time_tunnel": _PLACE, "sea_mirror": _PLACE, "photo_cloud": _PLACE,
    "vault_open": _PLACE,
}

# Ground layers that live INSIDE an effect (its own full-frame paper / colour field / dimmer / vignette, or the
# full-bleed subject footage of the beside-subject layouts, which the editor's own footage replaces). Hidden in
# every alpha clip; the effect's subject stays.
GROUND = [
    ".fx .sbg",                 # stomp: the page that flips to the accent colour
    ".fx .cbg",                 # collage: the paper the pieces land on
    ".k-sub.full", ".k-scrim",  # key_card / stack_build / side_stat …: full-bleed subject footage + its scrim
    ".fx .p5re .bgm",           # reaction: the clip behind the stickers (refused anyway; never leaks into --whole)
    ".fx .p5su .vg",            # suspense: vignette over the page
    ".fx .wpd-sh",              # danmaku: shade over the footage
    ".y7-root .y7-floor", ".y7-root .cs-floor",    # the toys (fx7_toys): the painted floor under the objects; their shadows stay
    ".c7-root > div[aria-hidden='true']:not([class])",      # the cards (fx7_cards): the pool of light a dark style puts behind them
    ".c7-root.cf > div:not([class])",                       # cover_flow: the painted floor; the reflections stay
    ".t7b .cb-floor", ".t7b .cb-hz",                   # center_build: the tinted floor and its horizon line; the reflection stays
    ".t7s .sw-ghost",                                  # stretch_word: the huge page-tinted character behind the word
    ".o7-root .sr-bg",                                      # silver_ribbon: the canvas with the pool of light and the 9:16 floor; ribbon and shadow stay
    ".m7-root.apr > svg > rect:not([class])", ".m7-root.apr > svg > g[filter]", ".m7-root.apr .ap-hz", ".m7-root.apr .ap-hl",
    ".m7-root.apr > svg > line",                            # arc_progress: sky, clouds, haze, hills and the horizon line; arc, sun and number stay
    ".m7-root.czr > svg > rect:not([class])",               # cluster_zoom: the sea; the land, the cities and the bubbles stay
    ".m7-root.clr .cl-zone > rect:first-child",             # cut_line: the tinted field under the line; the hatching stays
    ".m7-root.pdr > svg > rect:not([class])", ".m7-root.pdr > svg > line", ".m7-root.pdr .pd-gl",    # phase_disc: the water in 9:16
    ".a7-root .vo-pool",                                    # voice_orb: the wash of light along the bottom in 9:16
    ".s7-root .s7-pocket",                                  # gravity_lens: the page-coloured patch behind the number
    ".s7-root.lf rect[fill^='url(#lfdots']",                # loop_flow: the dotted page
    ".s7-root.pp svg > rect[x='-20']", ".s7-root.pp svg > path[d^='M-20,']",    # paper_puppet: the strip of paper it stands on
]
GROUND_CSS = ("/* alpha: effect grounds (scripts/alpha.py GROUND) */\n#root.alpha :is("
              + ", ".join(GROUND) + ") { display:none !important; }")


PROXY_Q = 13          # --quality proxy: prores_ks qscale + 8-bit alpha (still 4444 with alpha); ~1/4 of normal without backing

FORMATS = {"prores": ".mov", "webm": ".webm", "png": ""}
ENCODER = {"prores": "prores_ks", "webm": "libvpx-vp9"}


def say(msg=""):
    print(msg, flush=True)


def run(cmd, cwd=None):
    return subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def encoders():
    r = run(["ffmpeg", "-hide_banner", "-encoders"])
    have = set()
    for line in r.stdout.splitlines():
        parts = line.split()
        if len(parts) >= 2:
            have.add(parts[1])
    return have


def pick_format(want):
    """the requested format, or the nearest one this ffmpeg can write (with the reason printed)."""
    fmt = "prores" if want == "auto" else want
    if fmt == "png":
        return fmt
    have = encoders()
    if ENCODER[fmt] in have:
        return fmt
    other = "webm" if fmt == "prores" else "prores"
    if ENCODER[other] in have:
        say(f"! 这台机器的 ffmpeg 没有 {ENCODER[fmt]} 编码器，改用 {other}（装带 {ENCODER[fmt]} 的 ffmpeg 才能出 {fmt}）")
        return other
    say(f"! 这台机器的 ffmpeg 既没有 prores_ks 也没有 libvpx-vp9，改出 PNG 序列（剪映 / 达芬奇都能导入图片序列）")
    return "png"


def slug(s):
    s = re.sub(r"[^0-9A-Za-z_\-一-鿿]+", "_", str(s)).strip("_")
    return s[:40] or "beat"


def aspect_list(arg, meta):
    if not arg:
        return [meta.get("aspect", "16:9")]
    if arg == "both":
        return ["16:9", "9:16"]
    out = []
    for part in arg.split(","):
        part = part.strip().replace("x", ":")
        if part:
            out.append(part)
    return out


def select(beats, wanted):
    """→ [(index, beat, explicit)] for the beats asked for (numbers from 1, or ids), or every effect beat."""
    if not wanted:
        picked = []
        for i, b in enumerate(beats):
            picked.append((i, b, False))
        return picked, []
    keys = []
    for w in wanted:
        for part in str(w).split(","):
            if part.strip():
                keys.append(part.strip())
    picked, unknown = [], []
    for k in keys:
        hit = None
        if k.isdigit() and 1 <= int(k) <= len(beats):
            hit = int(k) - 1
        else:
            for i, b in enumerate(beats):
                if b.get("id") == k:
                    hit = i
                    break
        if hit is None:
            unknown.append(k)
        elif hit not in [p[0] for p in picked]:
            picked.append((hit, beats[hit], True))
    return picked, unknown


def refusal(b, explicit):
    """None when the beat can be exported, else the reason it is skipped."""
    if b.get("scene") != "fx" or not b.get("fx"):
        if explicit:
            return None          # asked for by name: try it (the gate still checks the result)
        return f"不是效果拍（scene={b.get('scene')}），默认只导出效果；确实要试就用 --beat 点名"
    fxid = b["fx"]
    if fxid in REFUSE:
        return f"{fxid}：{REFUSE[fxid]}"
    return None


# ------------------------------------------------------------------ the time-shifted composition
TIMED = re.compile(r'<(\w+)\b[^>]*\bdata-start="([-\d.]+)"[^>]*>')


def window_html(html, t0, t1, keep, all_ids):
    """index.html → a composition that starts at film time t0 and lasts t1 - t0, showing only the clips in `keep`."""
    dur = t1 - t0

    def shift(m):
        tag = m.group(0)
        if 'data-composition-id="main"' in tag:
            return re.sub(r'data-duration="[\d.]+"', f'data-duration="{dur:.3f}"', tag)
        s = float(m.group(2))
        dm = re.search(r'data-duration="([\d.]+)"', tag)
        d = float(dm.group(1)) if dm else 0.0
        e = s + d
        if e <= t0 + 1e-4 or s >= t1 - 1e-4:
            ns, nd = dur + 5.0, 0.05                    # outside the window: parked after the end, never on screen
        else:
            ns = s - t0
            nd = d
            if ns < 0:
                mm = re.search(r'data-media-start="([\d.]+)"', tag)
                if mm:
                    tag = tag.replace(mm.group(0), f'data-media-start="{float(mm.group(1)) - ns:.3f}"')
                elif m.group(1) in ("video", "audio"):
                    tag = tag.replace("data-start=", f'data-media-start="{-ns:.3f}" data-start=', 1)
                nd = e - t0
                ns = 0.0
        tag = re.sub(r'data-start="[-\d.]+"', f'data-start="{ns:.3f}"', tag, count=1)
        if dm:
            tag = re.sub(r'data-duration="[\d.]+"', f'data-duration="{nd:.3f}"', tag, count=1)
        return tag

    out = TIMED.sub(shift, html)
    out = re.sub(r"<audio\b[^>]*>\s*</audio>", "", out)
    out = out.replace("</style></head>", f"\n{GROUND_CSS}\n</style></head>", 1)
    hide = []
    for cid in all_ids:
        if cid not in keep:
            hide.append('[id="' + cid.replace('"', '\\"') + '"]')      # any beat id, even "01 开场"
    if hide:
        css = ", ".join(hide) + " { display:none !important; }"
        out = out.replace("</style></head>", f"\n/* alpha window: other beats */\n{css}\n</style></head>", 1)
    wrap = (f'const __alphaWin = gsap.timeline({{ paused: true }});\n'
            f'__alphaWin.add(tl.tweenFromTo({t0:.4f}, {t1:.4f}, {{ ease: "none" }}), 0);\n'
            f'window.__h9win = [{t0:.4f}, {t1:.4f}];\n'      # stage3d: the 3D stage draws frame 0 at the start of the beat
            f'window.__timelines["main"] = __alphaWin;')
    if 'window.__timelines["main"] = tl;' not in out:
        raise RuntimeError("index.html 里找不到主时间线（build.py 的输出格式变了？）")
    return out.replace('window.__timelines["main"] = tl;', wrap, 1)


# ------------------------------------------------------------------ render + encode
def render_frames(build, comp, frames, workers):
    if frames.exists():
        shutil.rmtree(frames)
    cmd = hf(["render", str(build), "-c", comp, "--format", "png-sequence", "-o", str(frames),
                "--quality", "standard", "--workers", str(workers), "--quiet"])
    r = run(cmd, cwd=build)
    pngs = sorted(frames.glob("*.png")) if frames.exists() else []
    if r.returncode or not pngs:
        tail = (r.stdout[-1500:] + "\n" + r.stderr[-1500:]).strip()
        raise RuntimeError(f"HyperFrames 渲染失败：\n{tail}")
    return pngs


def encode(pngs, fmt, dst, fps, tail, quality="normal"):
    """PNG frames (straight alpha, sRGB) → the clip file / folder. → path written."""
    pattern = None
    first = pngs[0].name
    m = re.match(r"^(.*?)(\d+)(\.png)$", first)
    if not m:
        raise RuntimeError(f"认不出帧文件名：{first}")
    digits = len(m.group(2))
    pattern = str(pngs[0].parent / f"{m.group(1)}%0{digits}d{m.group(3)}")
    start = int(m.group(2))
    n_tail = int(round(tail * fps))
    if fmt == "png":
        if dst.exists():
            shutil.rmtree(dst)
        dst.mkdir(parents=True)
        k = 0
        for p in pngs:
            shutil.copy2(p, dst / f"{dst.name}_{k:05d}.png")
            k += 1
        for _ in range(n_tail):
            shutil.copy2(pngs[-1], dst / f"{dst.name}_{k:05d}.png")
            k += 1
        return dst
    vf = []
    if n_tail:
        vf.append(f"tpad=stop_mode=clone:stop={n_tail}")
    cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-start_number", str(start), "-i", pattern]
    if fmt == "prores":
        vf.append("scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int")
        vf.append("format=yuva444p10le")
        cmd += ["-vf", ",".join(vf), "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le",
                "-alpha_bits", "8" if quality == "proxy" else "16", "-vendor", "apl0"] + (["-qscale:v", str(PROXY_Q)] if quality == "proxy" else []) + [
                "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
                "-movflags", "+write_colr", str(dst)]
    else:
        vf.append("scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd")
        vf.append("format=yuva420p")
        cmd += ["-vf", ",".join(vf), "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "24",
                "-row-mt", "1", "-deadline", "good", "-cpu-used", "2", "-auto-alt-ref", "0",
                "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                "-metadata:s:v:0", "alpha_mode=1", str(dst)]
    r = run(cmd)
    if r.returncode or not dst.exists():
        raise RuntimeError(f"ffmpeg 编码失败：{r.stderr[-1500:]}")
    return dst


def probe_video(path, fmt):
    """(pix_fmt, width, height, duration) of the encoded clip."""
    if fmt == "png":
        files = sorted(path.glob("*.png"))
        r = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=pix_fmt,width,height",
                 "-of", "json", files[0]])
        st = json.loads(r.stdout)["streams"][0]
        return st.get("pix_fmt"), st.get("width"), st.get("height"), None
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
             "stream=pix_fmt,width,height:stream_tags:format=duration", "-of", "json", path])
    j = json.loads(r.stdout)
    st = j["streams"][0]
    pix = st.get("pix_fmt")
    tags = {}
    for k, v in (st.get("tags") or {}).items():
        tags[k.lower()] = v
    if fmt == "webm" and tags.get("alpha_mode") == "1" and pix == "yuv420p":
        pix = "yuva420p"               # libvpx keeps alpha in a side channel; the tag says it is there
    return pix, st.get("width"), st.get("height"), float(j["format"].get("duration", 0) or 0)


def alpha_stats(path, fmt, t, fps):
    """(min, mean, max) of the alpha channel of one decoded frame (0..255)."""
    if fmt == "png":
        files = sorted(path.glob("*.png"))
        k = min(len(files) - 1, max(0, int(round(t * fps))))
        cmd = ["ffmpeg", "-v", "error", "-i", files[k]]
    else:
        pre = ["-c:v", "libvpx-vp9"] if fmt == "webm" else []
        cmd = ["ffmpeg", "-v", "error"] + pre + ["-ss", f"{t:.3f}", "-i", path, "-frames:v", "1"]
    cmd += ["-vf", "format=rgba,alphaextract,format=gray,signalstats,metadata=print:file=-", "-f", "null", "-"]
    r = run(cmd)
    vals = {}
    for key in ("YMIN", "YAVG", "YMAX"):
        m = re.search(rf"lavfi\.signalstats\.{key}=([\d.]+)", r.stdout)
        vals[key] = float(m.group(1)) if m else None
    if None in vals.values():
        return None
    return vals["YMIN"], vals["YAVG"], vals["YMAX"]


def gate(path, fmt, dur, fps):
    """3 frames decoded back: fail when the alpha is fully opaque (a ground leaked in) or empty in all of them."""
    stats = []
    for q in (0.25, 0.55, 0.85):
        s = alpha_stats(path, fmt, dur * q, fps)
        if s is None:
            return False, "读不出 alpha（解码失败或没有 alpha 通道）", stats
        stats.append(s)
    for lo, avg, hi in stats:
        if lo >= 250 or avg >= 252:
            return False, "整帧不透明：背景没有去掉（这个效果大概要加进 REFUSE）", stats
    empty = True
    for lo, avg, hi in stats:
        if hi > 8:
            empty = False
    if empty:
        return False, "整帧全透明：什么都没画出来", stats
    return True, "", stats


def mix_sfx(build, sounds, t0, t1, dst, length):
    """the effect sounds that start inside [t0, t1) mixed into one wav `length` s long, as long as the clip (48 kHz stereo)."""
    pick = []
    for s in sounds:
        if t0 - 0.02 <= s["t"] < t1:
            pick.append(s)
    if not pick:
        return None
    cmd = ["ffmpeg", "-v", "error", "-y"]
    parts = []
    k = 0
    for s in pick:
        cmd += ["-ss", f"{s['ms']:.4f}", "-i", str(build / s["src"])]
        delay = int(round(max(0.0, s["t"] - t0) * 1000))
        parts.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={s['vol']},adelay={delay}|{delay}[a{k}]")
        k += 1
    labels = ""
    for j in range(k):
        labels += f"[a{j}]"
    graph = ";".join(parts) + f";{labels}amix=inputs={k}:normalize=0:dropout_transition=0,apad,atrim=0:{length:.3f}[out]"
    cmd += ["-filter_complex", graph, "-map", "[out]", "-ar", "48000", "-c:a", "pcm_s16le", str(dst)]
    r = run(cmd)
    if r.returncode:
        raise RuntimeError(f"音效混音失败：{r.stderr[-800:]}")
    return dst


# ------------------------------------------------------------------ backing (readability over any footage)
def _hex_rgb(c):
    c = str(c).strip()
    if c.startswith("#") and len(c) == 4:
        c = "#" + c[1] * 2 + c[2] * 2 + c[3] * 2
    if not (c.startswith("#") and len(c) == 7):
        return None
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def _lum(rgb):
    return (0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]) / 255.0


DARK_SUBJECT = 0.3     # mean luminance of the opaque subject below which it counts as dark (gets a light backing)


def subject_luma(pngs, np, Image):
    """mean luminance (0..1) of the subject's opaque pixels, over up to 8 frames of the clip."""
    total, n = 0.0, 0
    step = max(1, len(pngs) // 8)
    for p in pngs[::step]:
        a = np.asarray(Image.open(p).convert("RGBA")).astype(np.float32)
        m = a[:, :, 3] >= 250
        if m.any():
            rgb = a[:, :, :3][m]
            total += float((0.2126 * rgb[:, 0] + 0.7152 * rgb[:, 1] + 0.0722 * rgb[:, 2]).sum() / 255.0)
            n += int(m.sum())
    return total / n if n else 0.5


def apply_backing(pngs, mode, style, np, Image, ImageFilter, ImageDraw, fps):
    """paint a contrasting backing under the subject, in place, on the PNG frames → description for the manifest.
    shadow: a soft halo from the clip's own alpha (light halo under a dark subject, dark under a light one);
    plate: a rounded panel in the style's paper colour (86 %) behind the subject's bounding box, fading in with it."""
    lum = subject_luma(pngs, np, Image)
    first = Image.open(pngs[0])
    W, H = first.size
    k = min(W, H) / 1080.0
    if mode == "shadow":
        light = lum < DARK_SUBJECT          # only a clearly dark subject gets a light halo; mid tones read best on dark
        color = (255, 255, 255) if light else (0, 0, 0)
        info = {"mode": "shadow", "halo": "light" if light else "dark", "subject_luma": round(lum, 3),
                "blur_px": round(18 * k, 1), "strength": 0.55}
    else:
        tok = {}
        try:
            sys.path.insert(0, str(HERE))
            from h9 import derive
            tok = derive.load_base(style).STYLE.get("tokens", {})
        except Exception:
            tok = {}
        cands = []
        for key in ("paper", "bg", "card"):
            rgb = _hex_rgb(tok.get(key, ""))
            if rgb:
                cands.append((key, rgb))
        if not cands:
            cands = [("default", (240, 236, 227)), ("default-dark", (18, 17, 16))]
        # the paper colour, unless the subject is light too: then the darkest of the style's grounds
        want_light = lum < DARK_SUBJECT
        pick = cands[0]
        if (_lum(pick[1]) >= 0.5) != want_light:
            best = None
            for c in cands:
                if (_lum(c[1]) >= 0.5) == want_light:
                    best = c
                    break
            if best is None:
                best = ("fallback", (240, 236, 227) if want_light else (18, 17, 16))
            pick = best
        color = pick[1]
        info = {"mode": "plate", "color": "#%02x%02x%02x" % color, "token": pick[0], "alpha": 0.86,
                "radius_px": round(36 * k), "pad_px": round(48 * k), "subject_luma": round(lum, 3)}
    # plate geometry: the union of the subject's box over the clip, and the first frame anything shows
    box, first_vis = None, None
    if mode == "plate":
        for i, p in enumerate(pngs):
            a = np.asarray(Image.open(p).convert("RGBA"))[:, :, 3]
            ys, xs = np.nonzero(a > 128)           # solid subject only: faint ghosts / glows do not stretch the plate
            if len(xs):
                if first_vis is None:
                    first_vis = i
                b = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
                box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
        if box is None:
            return {**info, "note": "nothing visible, no plate"}
        pad = 48 * k
        box = (max(0, box[0] - pad), max(0, box[1] - pad), min(W - 1, box[2] + pad), min(H - 1, box[3] + pad))
        info["box"] = [round(v) for v in box]
        plate = Image.new("L", (W, H), 0)
        ImageDraw.Draw(plate).rounded_rectangle(box, radius=36 * k, fill=255)
        plate_a = np.asarray(plate).astype(np.float32) / 255.0 * 0.86
        ramp = max(1, int(round(0.3 * fps)))
    for i, p in enumerate(pngs):
        im = Image.open(p).convert("RGBA")
        src = np.asarray(im).astype(np.float32) / 255.0
        sa = src[:, :, 3:4]
        if mode == "shadow":
            alpha = im.getchannel("A").filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(18 * k))
            ua = np.clip(np.asarray(alpha).astype(np.float32) / 255.0 * 2.0, 0, 1)[:, :, None] * 0.55
        else:
            if first_vis is None or i < first_vis:
                continue
            q = min(1.0, (i - first_vis + 1) / ramp)
            q = 1 - (1 - q) ** 3                              # ease out
            ua = (plate_a * q)[:, :, None]
        oa = sa + ua * (1 - sa)
        crgb = np.array(color, dtype=np.float32)[None, None, :] / 255.0
        rgb = (src[:, :, :3] * sa + crgb * ua * (1 - sa)) / np.maximum(oa, 1e-6)
        out = np.concatenate([rgb, oa], axis=2)
        Image.fromarray(np.clip(out * 255.0 + 0.5, 0, 255).astype(np.uint8), "RGBA").save(p)
    return info


README = """透明背景片段 · 使用说明
==========================

这里的每个片段都只有效果本身（数字、卡片、图表、物件和它们自己的阴影 / 光晕），背景是透明的，
可以直接叠在你自己的视频上。{fmt_line}
{backing_line}
衬底（导出时用 --backing 选）：
- shadow：主体背后一圈柔和的反差光晕（深色字配浅光晕、浅色字配深光晕），叠在任何画面上都看得清，文件约大 2.5 倍。
- plate：主体背后一块半透明圆角底板（风格的纸色），随主体一起出现，适合画面很花的时候。
- none：不加衬底，只有效果本身，文件最小（默认）。
片段默认没有声音；导出时加了 --sfx 的，同名 .wav 是这个片段的音效，和片段同时放到时间线上即可。

剪映专业版 / CapCut 桌面版
1. 「导入」把 .mov 片段（或 PNG 序列文件夹里的第一张图，勾选按序列导入）拖进素材区。
2. 先把你的视频放在主轨，再把片段拖到它上面一条轨道（画中画轨），对齐开始位置。
3. 片段默认铺满画面；需要挪位置、缩放，在右侧「画面」里调，透明的地方会露出下面的视频。

DaVinci Resolve 达芬奇
1. 媒体页导入 .mov（PNG 序列：在媒体池里按序列显示后导入，或导入文件夹）。
2. 剪辑页把你的视频放在 V1，片段放在 V2，对齐开始位置。
3. 如果边缘发暗或发亮：在片段上右键「片段属性」→「Alpha 模式」选「直通（Straight）」。本目录的 ProRes 是直通 alpha。

其它
- Premiere / Final Cut Pro：直接导入 .mov 放到上层轨道即可（Final Cut 的「Alpha 处理」保持「直通」）。
- .webm 是 VP9 带透明，适合网页和部分剪辑软件；剪映、达芬奇优先用 .mov。
- manifest.json 列出每个片段对应第几拍、时长、尺寸、帧率和格式。
"""

FMT_LINE = {"prores": "格式：ProRes 4444 带 alpha（.mov），剪映专业版 / CapCut 桌面版、达芬奇、Premiere、Final Cut 都能直接用。",
            "webm": "格式：VP9 带 alpha（.webm）。",
            "png": "格式：PNG 序列（每个片段一个文件夹，每帧一张带透明的 PNG）。"}


# ------------------------------------------------------------------ main
def film_paths(arg):
    p = Path(arg).expanduser().resolve()
    if p.is_dir():
        p = p / "video.json"
    if not p.exists():
        raise SystemExit(f"找不到 {p}：给一个影片目录（里面有 video.json）或 video.json 的路径")
    return p


def build_alpha(vpath, style, aspect, bdir):
    cmd = [PY, str(HERE / "build.py"), str(vpath), "--style", style, "--aspect", aspect, "--out", str(bdir), "--alpha"]
    r = run(cmd)
    if r.returncode:
        msg = (r.stderr.strip().splitlines() or r.stdout.strip().splitlines() or ["构建失败"])[-1]
        return None, msg
    return json.loads((bdir / "alpha.json").read_text(encoding="utf-8-sig")), ""


def export_aspect(vpath, video, style, aspect, picked, fmt, out, a, manifest, skipped, failed):
    tag = aspect.replace(":", "x")
    bdir = out / ".build" / f"{style}_{tag}"
    say(f"== {aspect} · 构建透明版（{style}）")
    info, err = build_alpha(vpath, style, aspect, bdir)
    if info is None:
        say(f"  ✗ {err}")
        for i, b, _ in picked:
            skipped.append({"beat": i + 1, "fx": b.get("fx"), "aspect": aspect, "why": err})
        return
    html = (bdir / "index.html").read_text(encoding="utf-8")
    all_ids = []
    for ab in info["beats"]:
        all_ids += ab["ids"]
    fps = int(info.get("fps", 30))
    jobs = []
    if a.whole:
        keep = set()
        empty = []
        for i, b, explicit in picked:
            why = refusal(b, True)
            if why:
                empty.append(f"第 {i + 1} 拍 {b.get('fx')}（{why}）")
                continue
            keep.update(info["beats"][i]["ids"])
        for e in empty:
            say(f"  · 整片里留空：{e}")
        name = f"{slug(video.get('meta', {}).get('title') or vpath.parent.name)}_whole_{tag}"
        jobs.append((name, 0.0, float(info["duration"]), keep, None))
    else:
        for i, b, explicit in picked:
            ab = info["beats"][i]
            name = f"{i + 1:02d}_{slug(b.get('id') or b.get('fx') or b.get('scene'))}"
            if len(a.aspects) > 1:
                name += f"_{tag}"
            jobs.append((name, float(ab["t"]), float(ab["t"]) + float(ab["d"]), set(ab["ids"]), i))
    for name, t0, t1, keep, bi in jobs:
        t_start = time.time()
        comp = f"alpha_{name}.html"
        (bdir / comp).write_text(window_html(html, t0, t1, keep, all_ids), encoding="utf-8")
        frames = bdir / "frames" / name
        dst = out / (name + FORMATS[fmt])
        label = name if bi is None else f"{name}（第 {bi + 1} 拍，{t0:.2f}–{t1:.2f}s）"
        say(f"  → {label}")
        try:
            pngs = render_frames(bdir, comp, frames, a.workers)
            backing = {"mode": "none"}
            if a.backing != "none":
                backing = apply_backing(pngs, a.backing, style, *a.imaging, fps)
            encode(pngs, fmt, dst, fps, a.tail, a.quality)
            pix, w, h, dur = probe_video(dst, fmt)
            if dur is None:
                dur = len(list(dst.glob("*.png"))) / fps
            ok, why, stats = gate(dst, fmt, dur, fps)
            if fmt != "png" and pix not in ("yuva444p10le", "yuva444p12le", "yuva420p"):
                ok, why = False, f"输出没有 alpha 通道（pix_fmt={pix}）"
            if not ok:
                failed.append({"clip": dst.name, "aspect": aspect, "why": why})
                say(f"    ✗ 关卡没过：{why}  alpha(min/avg/max)={[tuple(round(v) for v in s) for s in stats]}")
                continue
            wav = None
            if a.sfx:
                wav = mix_sfx(bdir, info.get("sfx", []), t0, t1, out / f"{name}.wav", dur)
                if wav is None:
                    say("    · 这个片段没有音效，不写 wav")
            size = sum(f.stat().st_size for f in dst.glob("*.png")) if fmt == "png" else dst.stat().st_size
            rec = {"clip": dst.name, "beat": None if bi is None else bi + 1,
                   "beat_id": None if bi is None else video["beats"][bi].get("id"),
                   "fx": None if bi is None else video["beats"][bi].get("fx"),
                   "aspect": aspect, "film_time": [round(t0, 3), round(t1, 3)], "tail": a.tail,
                   "duration": round(dur, 3), "size": [w, h], "fps": fps, "format": fmt, "pix_fmt": pix,
                   "bytes": size, "sfx": wav.name if wav else None, "backing": backing,
                   "quality": a.quality if fmt == "prores" else None,
                   "alpha_check": [[round(v, 1) for v in s] for s in stats]}
            manifest.append(rec)
            say(f"    ✓ {dst}  {w}x{h} {dur:.2f}s {pix} {size / 1e6:.1f} MB（{time.time() - t_start:.0f}s）")
        except Exception as e:      # one clip failing never stops the others
            failed.append({"clip": dst.name, "aspect": aspect, "why": str(e)[:400]})
            say(f"    ✗ {e}")
        finally:
            if frames.exists() and not a.keep_frames:
                shutil.rmtree(frames)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="hat9 alpha", description="透明背景导出：把效果叠到自己的视频上")
    ap.add_argument("film", help="影片目录（有 video.json）或 video.json")
    ap.add_argument("--beat", action="append", help="第几拍（从 1 数）或 beat id；可重复或逗号分隔")
    ap.add_argument("--aspect", help="16x9 / 9x16 / both（默认 meta.aspect）")
    ap.add_argument("--format", default="auto", choices=["auto", "prores", "webm", "png"])
    ap.add_argument("--out", help="输出目录（默认 <影片目录>/alpha/）")
    ap.add_argument("--whole", action="store_true", help="整条时间线导出成一个片段")
    ap.add_argument("--tail", type=float, default=0.0, help="末帧多停几秒，给剪辑留余量（默认 0）")
    ap.add_argument("--sfx", action="store_true", help="每个片段的音效另存一个同名 wav")
    ap.add_argument("--style", help="风格（默认 meta.style，没有就 press）")
    ap.add_argument("--workers", default="3", help="HyperFrames 渲染进程数（默认 3）")
    ap.add_argument("--backing", default="none", choices=["shadow", "plate", "none"],
                    help="主体背后的衬底：none 不加（默认，文件最小）/ shadow 柔和反差光晕，深色字叠深色素材时用，文件约大 2.5 倍 / plate 半透明圆角底板")
    ap.add_argument("--quality", default="normal", choices=["normal", "proxy"],
                    help="ProRes 码率：normal（默认）/ proxy 文件约小 4 倍，仍是 4444 带 alpha")
    ap.add_argument("--keep-frames", action="store_true", help="保留中间 PNG 帧（调试用）")
    a = ap.parse_args(argv)
    if a.tail < 0:
        raise SystemExit("--tail 不能是负数")
    vpath = film_paths(a.film)
    video = filmfile.read(vpath)
    meta = video.get("meta", {})
    style = a.style or meta.get("style") or "press"
    a.aspects = aspect_list(a.aspect, meta)
    for asp in a.aspects:
        if asp not in ("16:9", "9:16", "1:1", "4:3", "3:4", "4:5"):
            raise SystemExit(f"不认识的画幅 {asp}：用 16x9 / 9x16 / both")
    fmt = pick_format(a.format)
    a.imaging = None
    if a.backing != "none":
        try:
            import numpy
            from PIL import Image, ImageFilter, ImageDraw
            a.imaging = (numpy, Image, ImageFilter, ImageDraw)
        except ImportError:
            say(f"! --backing {a.backing} 需要 numpy 和 Pillow（pip install numpy pillow）；这次不加衬底（none）")
            a.backing = "none"
    out = Path(a.out).expanduser().resolve() if a.out else vpath.parent / "alpha"
    out.mkdir(parents=True, exist_ok=True)
    if not a.out:
        gi = out / ".gitignore"
        if not gi.exists():
            gi.write_text("# exported clips are not source: never committed\n*\n", encoding="utf-8")
    beats = video.get("beats", [])
    picked, unknown = select(beats, a.beat)
    skipped, failed, manifest = [], [], []
    for k in unknown:
        skipped.append({"beat": k, "why": f"没有这一拍（共 {len(beats)} 拍，按 1…{len(beats)} 或 beat id 选）"})
    todo = []
    for i, b, explicit in picked:
        why = refusal(b, explicit)
        if why and not a.whole:
            skipped.append({"beat": i + 1, "fx": b.get("fx"), "why": why})
        else:
            todo.append((i, b, explicit))
    say(f"透明导出 · {vpath.parent.name} · {style} · {', '.join(a.aspects)} · {fmt}"
        f" · 衬底 {a.backing}{' · proxy' if a.quality == 'proxy' and fmt == 'prores' else ''}"
        f"{' · 整片' if a.whole else f' · {len(todo)} 个片段'}{f' · 末帧多停 {a.tail}s' if a.tail else ''}")
    if todo:
        for asp in a.aspects:
            export_aspect(vpath, video, style, asp, todo, fmt, out, a, manifest, skipped, failed)
    if skipped:
        say("\n跳过：")
        for s in skipped:
            say(f"  · 第 {s['beat']} 拍{' ' + s['aspect'] if s.get('aspect') else ''}：{s['why']}")
    if manifest:
        old = []
        mp = out / "manifest.json"
        if mp.exists():
            try:
                old = json.loads(mp.read_text(encoding="utf-8-sig")).get("clips", [])
            except Exception:
                old = []
        names = set(r["clip"] for r in manifest)
        merged = [r for r in old if r.get("clip") not in names and (out / r.get("clip", "")).exists()] + manifest
        mp.write_text(json.dumps({"film": str(vpath), "style": style, "clips": merged}, ensure_ascii=False, indent=1), encoding="utf-8")
        bl = {"shadow": "这批片段用的衬底：shadow（柔和反差光晕）。", "plate": "这批片段用的衬底：plate（半透明圆角底板）。",
              "none": "这批片段没有加衬底（none）。"}[a.backing]
        (out / "README.txt").write_text(README.format(fmt_line=FMT_LINE[fmt], backing_line=bl), encoding="utf-8")
        say(f"\n✓ {len(manifest)} 个片段 → {out}（README.txt 讲怎么放进剪映 / 达芬奇，manifest.json 是清单）")
    if failed:
        say("\n失败：")
        for f in failed:
            say(f"  ✗ {f['clip']} {f['aspect']}：{f['why']}")
        return 1
    if not manifest:
        say("\n没有可导出的片段（见上面跳过的原因）")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
