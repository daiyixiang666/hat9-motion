"""Real 3D for one beat, in any style: the Python side of runtime/stage3d.js (guide: references/stage3d.md).

    from h9 import stage3d
    stage3d.scene(X, cid, t, d, js=SCENE_JS, cfg={"word": "玻璃"}, text="玻璃", cues={"hit": 1.4}, p=p)

`js` is the body of `(S, cfg, THREE) => { ... }`; it builds the scene with the kit `S` and returns `{ update(u, time) {…} }`.
Everything that needs the disk happens here at build time: glyph outlines with kerning, pictures, video frames, cue times,
style colours. One WebGL renderer serves the whole film; each beat owns one 2D canvas inside its clip.

Render quality = light samples per frame: draft 1, preview 4, still 8, final 16. Order of precedence: quality= of the scene,
the environment variable H9_3D, meta.quality3d in video.json, else final. Without a GPU the page itself falls back to draft.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path

from . import fonts, pinned

ROOT = Path(__file__).resolve().parents[2]
RUNTIME = ROOT / "runtime" / "stage3d.js"
CDN = "https://cdn.jsdelivr.net/npm/three@0.160.0/"
LOAD_LIMIT = 20      # seconds the page waits for three.js before it stops the render with an error
LEVELS = {"draft": 1, "preview": 4, "still": 8, "final": 16}
RIGS = ("auto", "product", "dark_stage", "sunset", "noon", "overcast", "night_neon", "gallery", "macro")
SOLID_CATS = ("黑体", "标题展示", "宋体", "圆体与可爱")      # faces with full, sturdy strokes; brush, pen and pixel faces fall back to Noto Sans SC Black
CJK_DEFAULT, LATIN_DEFAULT = "noto-sans-sc", "inter"


# ------------------------------------------------------------------------------------------------ glyph outlines
def _is_cjk(ch):
    return ord(ch) >= 0x2e80


def _cmap(path, _seen={}):
    if path not in _seen:
        from fontTools.ttLib import TTFont
        _seen[path] = set(TTFont(str(path), lazy=True).getBestCmap())
    return _seen[path]


def _axes(fid, path):
    """the heaviest weight that still reads as a solid (Latin 800, Chinese 900) for a variable font, else None."""
    if "VF" not in Path(path).name and "[" not in Path(path).name:
        return None
    lo, _, hi = str(fonts.REG[fid].get("weight", "900")).partition(" ")
    top = float(hi or lo)
    axes = {"wght": min(top, 800.0 if fonts.REG[fid].get("script") == "latin" else 900.0)}
    if "opsz" in Path(path).name:
        axes["opsz"] = 32.0
    if "wdth" in Path(path).name:
        axes["wdth"] = 100.0
    for k, v in (("SOFT", 0.0), ("WONK", 0.0)):
        if k in Path(path).name:
            axes[k] = v
    return axes


def _pairs(font, chars):
    """kerning in font units for the ordered pairs of `chars` (GPOS 'kern' pair adjustment)."""
    if "GPOS" not in font:
        return {}
    table = font["GPOS"].table
    want = set()
    for rec in (table.FeatureList.FeatureRecord if table.FeatureList else []):
        if rec.FeatureTag == "kern":
            want.update(rec.Feature.LookupListIndex)
    cmap = font.getBestCmap()
    names = {ch: cmap[ord(ch)] for ch in chars if ord(ch) in cmap}
    out = {}
    for li in sorted(want):
        done = set()
        for st in table.LookupList.Lookup[li].SubTable:
            st = getattr(st, "ExtSubTable", st)
            if st.LookupType != 2:
                continue
            cov = {g: i for i, g in enumerate(st.Coverage.glyphs)}
            for a, ga in names.items():
                if ga not in cov:
                    continue
                for b, gb in names.items():
                    if (a, b) in done:
                        continue
                    v = None
                    if st.Format == 1:
                        for rec in st.PairSet[cov[ga]].PairValueRecord:
                            if rec.SecondGlyph == gb:
                                v = rec.Value1
                                done.add((a, b))
                    else:
                        c1 = st.ClassDef1.classDefs.get(ga, 0)
                        c2 = st.ClassDef2.classDefs.get(gb, 0)
                        v = st.Class1Record[c1].Class2Record[c2].Value1
                        done.add((a, b))
                    x = getattr(v, "XAdvance", 0) if v else 0
                    if x:
                        out[a + b] = out.get(a + b, 0) + x
    return out


def _face(fid, chars):
    """{"glyphs": {ch: outline}, "kern": {"AV": em}} of one registered font; cached on disk, because instancing a variable Chinese font is slow."""
    from . import glyphs
    path = fonts.find(fonts.REG[fid]["file"])
    if not path:
        fonts.need(fonts.REG[fid]["file"])
    st = os.stat(path)
    axes = _axes(fid, path)
    chars = "".join(sorted(set(chars)))
    tag = hashlib.sha1(f"3|{path.name}|{st.st_size}|{int(st.st_mtime)}|{axes}|{chars}".encode()).hexdigest()[:20]
    cache = Path(tempfile.gettempdir()) / "hat9-glyphs" / f"{tag}.json"
    if cache.exists():
        try:
            return json.loads(cache.read_text(encoding="utf-8-sig"))
        except ValueError:
            pass
    from fontTools import subset
    from fontTools.ttLib import TTFont
    font = TTFont(str(path))
    opt = subset.Options()
    opt.layout_features = ["kern"]
    opt.hinting = False
    opt.notdef_outline = False
    sub = subset.Subsetter(opt)
    sub.populate(text=chars)
    sub.subset(font)
    if axes and "fvar" in font:
        from fontTools.varLib import instancer
        have = {a.axisTag for a in font["fvar"].axes}
        font = instancer.instantiateVariableFont(font, {k: v for k, v in axes.items() if k in have})
        rest = {a.axisTag: a.defaultValue for a in font["fvar"].axes} if "fvar" in font else {}
        if rest:
            font = instancer.instantiateVariableFont(font, rest)
    cache.parent.mkdir(parents=True, exist_ok=True)
    tmp = cache.with_suffix(f".{os.getpid()}.ttf")
    font.save(str(tmp))
    upm = font["head"].unitsPerEm
    try:
        out = {"glyphs": glyphs.outlines(tmp, chars), "kern": {k: round(v / upm, 4) for k, v in _pairs(TTFont(str(tmp)), chars).items()}}
    finally:
        tmp.unlink(missing_ok=True)
    part = cache.with_suffix(f".{os.getpid()}.part")
    part.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    part.replace(cache)
    return out


def faces(X, font=None):
    """(Chinese face id, Latin face id) for solid type: font= wins, then the style's display face when its strokes are sturdy."""
    want = [font] if isinstance(font, str) else list(font or [])
    for fid in want:
        if fid not in fonts.REG:
            raise SystemExit(f"stage3d.scene：没有字体「{fid}」，可用的 id 见 assets/fonts.json")
    disp = (X.S.get("fonts") or {}).get("display")
    disp = disp if isinstance(disp, list) else [disp]
    cjk = latin = None
    for fid in want:
        if fonts.REG[fid].get("script") == "latin":
            latin = latin or fid
        else:
            cjk = cjk or fid
    if not cjk:
        for fid in disp:
            meta = fonts.REG.get(fid) or {}
            if meta.get("script") == "sc" and meta.get("cat") in SOLID_CATS and fid != "smiley-sans" and fonts.find(meta["file"]):
                cjk = fid
                break
    return cjk or CJK_DEFAULT, latin or LATIN_DEFAULT


def glyph_set(X, text, font=None):
    """(key, {char: outline}, {pair: em}) for everything a scene turns into solid type."""
    cjk, latin = faces(X, font)
    chars = {c for c in str(text) if c.strip()}
    if not chars:
        return f"{cjk}+{latin}", {}, {}
    glyphs, kern = {}, {}
    west = "".join(sorted(c for c in chars if not _is_cjk(c)))
    east = "".join(sorted(c for c in chars if _is_cjk(c)))
    for fid, part in ((latin, west), (cjk, east)):
        if not part:
            continue
        path = fonts.find(fonts.REG[fid]["file"]) or fonts.need(fonts.REG[fid]["file"])
        have = _cmap(path)
        ok = "".join(c for c in part if ord(c) in have)
        rest = "".join(c for c in part if ord(c) not in have)
        if ok:
            f = _face(fid, ok)
            glyphs.update(f["glyphs"])
            kern.update(f["kern"])
        if rest:                                     # a sign the face does not have (¥ ℃ ·): take it from Noto Sans SC Black
            back = fonts.find(fonts.REG[CJK_DEFAULT]["file"])
            miss = "".join(c for c in rest if not back or ord(c) not in _cmap(back))
            if miss:
                raise SystemExit(f"stage3d：字体里没有「{miss}」，换一个字或用 font= 指定带这些字的字体")
            f = _face(CJK_DEFAULT, rest)
            glyphs.update(f["glyphs"])
    return f"{cjk}+{latin}", glyphs, kern


# ------------------------------------------------------------------------------------------------ media
def _source(X, path, what):
    p = Path(str(path)).expanduser()
    if not p.is_absolute():
        media = os.environ.get("H9_MEDIA")
        for base in [X.src, *([Path(media)] if media else [])]:
            if (Path(base) / p).exists():
                p = Path(base) / p
                break
    if not p.exists():
        raise SystemExit(f"stage3d.scene：{what}不存在：{path}（相对路径从 video.json 所在目录和 $H9_MEDIA 找）")
    return p


def video_frames(X, path, seconds, start=0.0, side=1080, fps=None):
    """a clip as numbered JPEG frames: the only form a WebGL texture can follow exactly, frame by frame."""
    p = _source(X, path, "视频")
    fps = min(int(fps or X.fps), 30)
    if not shutil.which("ffmpeg"):
        raise SystemExit("stage3d.scene：video= 需要 ffmpeg")
    tag = hashlib.sha1(f"{p}|{p.stat().st_mtime}|{seconds:.2f}|{start}|{side}|{fps}".encode()).hexdigest()[:12]
    dst = Path(X.out) / "assets" / "s3v" / tag
    if not (dst / "ok.json").exists():
        dst.mkdir(parents=True, exist_ok=True)
        vf = f"fps={fps},scale='if(gt(iw,ih),min({side},iw),-2)':'if(gt(iw,ih),-2,min({side},ih))':flags=lanczos"
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-t", f"{seconds + 0.1:.3f}", "-i", str(p), "-an", "-vf", vf, "-q:v", "3", str(dst / "%04d.jpg")], capture_output=True, text=True, encoding="utf-8", errors="replace")
        n = len(list(dst.glob("*.jpg")))
        if r.returncode or not n:
            raise SystemExit(f"stage3d.scene：视频拆帧失败：{path}\n{r.stderr[-400:]}")
        from PIL import Image
        w, h = Image.open(dst / "0001.jpg").size
        (dst / "ok.json").write_text(json.dumps({"n": n, "w": w, "h": h}), encoding="utf-8")
    info = json.loads((dst / "ok.json").read_text(encoding="utf-8-sig"))
    return {"url": f"assets/s3v/{tag}/%d.jpg", "fps": fps, **info}


# ------------------------------------------------------------------------------------------------ the scene
def level(X, quality=None):
    q = quality or os.environ.get("H9_3D") or X.v.get("meta", {}).get("quality3d") or "final"
    if str(q) not in LEVELS and not str(q).isdigit():
        raise SystemExit(f"stage3d：质量「{q}」不认识，可用：{' '.join(LEVELS)}，或 1–48 的采样数")
    return str(q)


def _js(v):
    return json.dumps(v, ensure_ascii=False).replace("</", "<\\/")


def _words(v):
    if isinstance(v, str):
        yield v
    elif isinstance(v, dict):
        for x in v.values():
            yield from _words(x)
    elif isinstance(v, (list, tuple)):
        for x in v:
            yield from _words(x)


# three.js missing or stalled: write it on the picture after 4 s (`hyperframes snapshot` waits only 5 s and then saves what it sees),
# and after LIMIT seconds end the page load with an error, which stops a render
GUARD = """
window.__h9s3Fail=(why)=>{
  const B=window.__H9S3;
  if(B.up||B.failed) return;
  B.failed="stage3d："+why+"，渲染已停止。请检查网络后重试。";
  window.__hfStartupError=B.failed;
  console.error(B.failed);
  window.__h9s3No(new Error(B.failed));
  window.stop();
};
setTimeout(()=>{
  if(window.__H9S3.up) return;
  const note=document.createElement("b");
  note.className="s3-wait";
  note.textContent="three.js 没有加载，3D 画面缺失。请检查网络后重试。";
  document.body.append(note);      // on the page itself: no beat is visible yet
},4000);
setTimeout(()=>window.__h9s3Fail("three.js 在 LIMIT 秒内没有加载完"),LIMIT*1000);
"""


def importmap(three):
    return ('<script type="importmap">{"imports":{"three":"' + three + '","three/addons/":"' + CDN + 'examples/jsm/"}}</script>')


def setup(X):
    """for every 3D page the rules of its box; once per film: import map (only if the style did not bring one), the runtime
    module and the ready promise."""
    X.css("stage3d", ".s3-box{position:absolute;inset:0;overflow:hidden;} .s3-cv{position:absolute;left:0;top:0;display:block;} .s3-wait{position:fixed;z-index:9999;left:8%;right:8%;top:45%;padding:.5em;font:700 44px/1.3 sans-serif;color:#fff;background:#b3261e;}")
    if getattr(X, "_stage3d", None) is not None:
        return X._stage3d
    if "importmap" not in getattr(X, "extra_head", ""):
        local = pinned.place(X.out, "three")
        X.extra_head = getattr(X, "extra_head", "") + importmap("./" + local if local else pinned.FILES["three"][0])
    X._stage3d = {"glyphs": {}, "kern": {}}
    q = level(X)
    X.extra_body = getattr(X, "extra_body", "") + (
        '<script>window.__hf=window.__hf||{};window.__hf.buildReady=window.__hf.buildReady||{};'
        'window.__hf.buildReady.stage3d=new Promise((yes,no)=>{window.__h9s3Ready=yes;window.__h9s3No=no;});window.__hf.buildReady.stage3d.catch(()=>{});'
        f'window.__H9S3={{beats:[],glyphs:{{}},kern:{{}},quality:{_js(q)}}};'
        + GUARD.replace("LIMIT", str(LOAD_LIMIT)) + '</script>'
        '<script type="module" onerror="window.__h9s3Fail(\'three.js 加载失败\')">window.__H9S3.up=true;document.querySelectorAll(".s3-wait").forEach(e=>e.remove());\n' + RUNTIME.read_text(encoding="utf-8") + '</script>')
    X.tw("window.__h9tl = tl;")
    return X._stage3d


def tokens(X, p=None):
    """the colours of the page this beat stands on: the style's, or the theme the beat asked for."""
    tok = {k: v for k, v in X.S["tokens"].items() if re.match(r"#|rgb", str(v))}
    if p and p.get("theme"):
        from . import aefx
        tok.update({k: v for k, v in (aefx.THEMES.get(p["theme"]) or {}).items() if re.match(r"#|rgb", str(v))})
    return tok


def scene(X, cid, t, d, js, cfg=None, text="", images=None, video=None, cues=None, transparent=None, quality=None, font=None, inner="", p=None, cls="", emit=True):
    """one 3D beat. Emits the clip (canvas + `inner`, page HTML on top of the picture) unless emit=False, which returns the HTML.

    js           body of (S, cfg, THREE) => { …; return { update(u, time) {…} } }   u = 0…1 over the beat, time = seconds in it
    cfg          any JSON; cfg["rig"] picks the light (auto product dark_stage sunset noon overcast night_neon gallery macro)
    text         every character that becomes solid type; font = a font id or [Chinese id, Latin id]
    images       {"name": path} → S.image("name");  video = path or {"src", "start", "fps"} → S.video()
    cues         {"hit": seconds inside the beat} → S.cue("hit")
    transparent  None = follow `--alpha`; True = empty background and a ground that only catches shadows
    """
    st = setup(X)
    cfg = dict(cfg or {})
    if cfg.get("rig", "auto") not in RIGS:
        raise SystemExit(f"stage3d.scene：没有灯光「{cfg['rig']}」，可用：{' '.join(RIGS)}")
    alpha = bool(getattr(X, "alpha", False)) if transparent is None else bool(transparent)
    key, glyphs, kern = glyph_set(X, text, font)
    have, havek = st["glyphs"].setdefault(key, {}), st["kern"].setdefault(key, {})
    fresh = {c: g for c, g in glyphs.items() if c not in have}
    newkern = {c: k for c, k in kern.items() if c not in havek}
    have.update(fresh)
    havek.update(newkern)
    imgs = {n: X.asset(str(_source(X, f, f"图片「{n}」")), "s3") for n, f in (images or {}).items() if f}
    vid = None
    if video:
        v = video if isinstance(video, dict) else {"src": video}
        vid = video_frames(X, v["src"], d, float(v.get("start", 0)), int(v.get("side", 1080)), v.get("fps"))
    seed = zlib.crc32(f"{X.v.get('meta', {}).get('seed', 9)}|{cid}".encode()) & 0x7fffffff
    beat = {"cid": cid, "t": round(float(t), 4), "d": round(float(d), 4), "w": int(X.W), "h": int(X.H), "fps": X.fps, "font": key, "cfg": cfg,
            "cues": {k: round(float(v), 4) for k, v in (cues or {}).items() if v is not None}, "tokens": tokens(X, p),
            "images": imgs, "seed": seed, "transparent": alpha}
    if vid:
        beat["video"] = vid
    if quality:
        beat["quality"] = level(X, quality)
    for w in _words(cfg):
        X.used_text.update(w)
    body = js.strip()
    X.extra_body += (f'<script>(()=>{{const B={_js(beat)};Object.assign(__H9S3.glyphs[{_js(key)}]=__H9S3.glyphs[{_js(key)}]||{{}},{_js(fresh)});Object.assign(__H9S3.kern[{_js(key)}]=__H9S3.kern[{_js(key)}]||{{}},{_js(newkern)});'
                     f'B.fn=(S,cfg,THREE)=>{{\n{body}\n}};__H9S3.beats.push(B);}})();</script>').replace("</script>)", "</script>")
    html = f'<div class="s3-box"><canvas class="s3-cv" width="{int(X.W)}" height="{int(X.H)}" style="width:{int(X.W)}px;height:{int(X.H)}px"></canvas></div>{inner}'
    X.tw(f'tl.set("#{cid}", {{ "--s3": 1 }}, {float(t):.3f});')      # this clip moves its own picture: the page must not rescale it
    if not emit:
        return html
    if p is not None:
        from . import aefx
        aefx._clip(X, cid, t, d, html, p, f"s3 {cls}".strip())
    else:
        X.clip(cid, t, d, html, f"scene fx s3 {cls}".strip(), 3)
    return None
