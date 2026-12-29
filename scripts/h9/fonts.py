"""Font roles -> @font-face. Fonts are looked up by file name in the search roots, then subset to the
glyphs actually used (needs fontTools; without it the whole file is copied)."""
import json, os, re, shutil
from pathlib import Path
from .system import PYTHON

SKILL = Path(__file__).resolve().parents[2]
REG = json.loads((SKILL / "assets" / "fonts.json").read_text(encoding="utf-8-sig"))
CORE = ("noto-sans-sc", "noto-serif-sc", "inter", "jetbrains-mono")      # body, numbers and the solid 3D letters need these
CACHE = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "hat9-motion" / "fonts"      # filled by `hat9.py fonts --get`


def roots():
    r = [SKILL / "assets" / "fonts"]
    r += [Path(p) for p in os.environ.get("H9_FONT_DIRS", "").split(os.pathsep) if p]
    r += [*([Path(os.environ["H9_MEDIA"]) / "fonts"] if os.environ.get("H9_MEDIA") else []), CACHE, Path.home() / "Library/Fonts", Path("/Library/Fonts"),
          Path.home() / ".fonts", Path("/usr/share/fonts"), Path("C:/Windows/Fonts"),
          Path.home() / "AppData/Local/Microsoft/Windows/Fonts"]
    return [p for p in r if p.exists()]


LAST_MISS = ""      # file name of the last font find() could not locate (for readable errors downstream)
OWN = "已经有这些文件：放进 assets/fonts/，或设置 H9_FONT_DIRS=<字体目录>"


def how(fid):
    """the one line that brings a registered font to this machine."""
    meta = REG.get(fid) or {}
    if "get" in meta:
        size = meta["get"]["bytes"] / 1000000
        return f"运行 {PYTHON} scripts/hat9.py fonts --get {fid} 自动下载（{size:.1f} MB，{meta['license']}，官方仓库）"
    return f"从官网下载 {meta.get('url', '')}，文件名 {meta.get('file', '')}，放进 {CACHE}"


def find(fname):
    global LAST_MISS
    for r in roots():
        p = r / fname
        if p.exists(): return p
        for dp, _, fs in os.walk(r):
            if fname in fs: return Path(dp) / fname
    LAST_MISS = fname
    return None


def style_ids(style):
    """every registered font id a style uses: its text roles plus the 3D face(s) of a world style (font3d)."""
    ids = []
    for v in (style.get("fonts") or {}).values():
        for fid in (v if isinstance(v, list) else [v]):
            if fid not in ids: ids.append(fid)
    f3 = style.get("font3d")
    if isinstance(f3, str): f3 = {"cjk": f3}
    for k in ("cjk", "latin"):
        fid = (f3 or {}).get(k)
        if fid and fid not in ids: ids.append(fid)
    return ids


def missing(style):
    """[(id, file, url)] for the style's registered, non-optional fonts that cannot be found on this machine."""
    out = []
    for fid in style_ids(style):
        meta = REG.get(fid)
        if not meta or meta.get("optional"): continue
        if not find(meta["file"]): out.append((fid, meta["file"], meta.get("url", "")))
    return out


def warn_missing(style, label=""):
    """print one clear warning per missing font (the page then uses the next font of its role)."""
    miss = missing(style)
    for fid, fname, _url in miss:
        print(f"  ! 字体 {fid}（{fname}）找不到{f'（风格 {label}）' if label else ''}：画面用别的字体代替。{how(fid)}")
    return miss


def need(fname, what="3D 字形"):
    """a font file that must exist (glyph outlines are cut from it): its path, or a readable error."""
    p = find(fname) if fname else None
    if not p:
        name = fname or LAST_MISS or "?"
        fid = next((k for k, m in REG.items() if m["file"] == name), "")
        raise SystemExit(f"{what}需要字体文件 {name}，本机找不到。\n  {how(fid)}\n  {OWN}")
    return p


_faces = {}


def _face(fid, weight):
    """(units per em, {character: glyph}, glyphs at this weight) of a registered font; None when it cannot be read here"""
    key = (fid, weight)
    if key not in _faces:
        _faces[key] = None
        path = find(REG[fid]["file"]) if fid in REG else None
        try:
            from fontTools.ttLib import TTFont
            font = TTFont(path, lazy=True, fontNumber=0) if path else None
        except Exception:  # noqa: BLE001  (no fontTools, or a file it cannot read: the caller estimates)
            font = None
        if font is not None:
            place = {}
            if "fvar" in font:
                for axis in font["fvar"].axes:
                    if axis.axisTag == "wght":
                        place["wght"] = max(axis.minValue, min(axis.maxValue, weight))
            _faces[key] = (font["head"].unitsPerEm, font.getBestCmap() or {}, font.getGlyphSet(location=place or None))
    return _faces[key]


def advance(role, text, weight=900):
    """the real width of a Latin text in em, read from the fonts of a style's role (an id or a list of ids, the first one
    that has the character), or None when that cannot be told: estimates are up to a quarter off for bold faces."""
    total = 0.0
    for ch in text:
        width = None
        for fid in role if isinstance(role, (list, tuple)) else [role]:
            face = _face(fid, weight) if fid else None
            if face and ord(ch) in face[1]:
                width = face[2][face[1][ord(ch)]].width / face[0]
                break
        if width is None:
            return None
        total += width
    return total


def letters(fid):
    """the font file the solid letters of a 3D style are cut from. A face that has to be fetched by hand from its own site
    is replaced by Noto Sans SC (cut it at wght 900) until it is here, so that every style builds after `fonts --get`."""
    path = find(REG[fid]["file"])
    if path:
        return path
    if "get" in REG[fid]:
        return need(REG[fid]["file"])                   # one command brings it: stop and say which
    stand = need(REG["noto-sans-sc"]["file"])
    print(f"  ! 三维字的字体 {fid} 本机没有，这次用思源黑体 Black 代替。想要原来的字形：{how(fid)}")
    return stand


def page_text(X):
    """Every non-ASCII character that stands anywhere on the page: markup, timelines, scene scripts and video.json.

    Effects write their own markup and may forget to register it in X.used_text. A character missing from the subset
    falls back to a system font, and one word then shows two weights. So the page itself is the source of truth."""
    parts = list(X.els) + list(X.tws)
    for name in ("extra_head", "extra_body"):
        parts.append(str(getattr(X, name, "") or ""))
    for rule in X.css_parts.values():
        parts.append(str(rule))
    parts.append(json.dumps(X.v, ensure_ascii=False, default=str))
    found = set()
    for part in parts:
        text = str(part)
        for code in re.findall(r"\\u([0-9a-fA-F]{4})", text):      # characters escaped inside scripts
            value = int(code, 16)
            if value < 0xD800 or value > 0xDFFF:
                found.add(chr(value))
        for ch in set(text):
            if ord(ch) > 126:
                found.add(ch)
    return found


def build(X, text):
    """returns CSS: @font-face rules + role variables (--f-display etc.)."""
    faces, roles = [], {}
    out = X.out / "assets" / "fonts"; out.mkdir(parents=True, exist_ok=True)
    chars = "".join(sorted(set(text))) + "".join(chr(c) for c in range(32, 127)) + "，。、：；！？“”‘’（）《》·—…「」"
    done = {}
    # other scripts: the language's font joins every role's stack (optional fonts; the system font covers a missing file)
    lang = X.v.get("meta", {}).get("lang", "zh")
    extra = {"ja": "noto-sans-jp", "ko": "noto-sans-kr", "zh-TW": "noto-sans-tc", "zh-HK": "noto-sans-tc",
             "ar": "noto-sans-arabic", "fa": "noto-sans-arabic", "ur": "noto-sans-arabic", "he": "noto-sans-hebrew"}.get(lang)
    for role, ids in X.S.get("fonts", {}).items():
        ids = ids if isinstance(ids, list) else [ids]
        if extra and extra not in ids: ids = ids + [extra]
        stack = []
        spare = [] if "noto-sans-sc" in ids else ["noto-sans-sc"]
        for fid in ids + spare:
            if fid in spare and stack:
                continue                                # only a role without any of its own fonts takes the core face
            meta = REG.get(fid)
            if not meta: raise SystemExit(f"unknown font id {fid!r} (see assets/fonts.json)")
            fam = f"h9-{fid}"
            if fid not in done:
                src = find(meta["file"])
                if not src:
                    if not meta.get("optional") or fid == extra:
                        print(f"  ! 字体 {fid}（{meta['file']}）本机找不到，用别的字体代替。{how(fid)}")
                    done[fid] = None
                else:
                    dst = out / f"{fid}.ttf"
                    try:
                        from fontTools import subset
                        opts = subset.Options(); opts.layout_features = ["*"]; opts.notdef_outline = True
                        f = subset.load_font(str(src), opts)
                        s = subset.Subsetter(opts); s.populate(text=chars); s.subset(f)
                        subset.save_font(f, str(dst), opts)
                    except ImportError:
                        shutil.copy2(src, dst)
                    w = meta.get("weight", "400")
                    st = meta.get("style", "normal")
                    faces.append(f"@font-face {{ font-family:'{fam}'; src:url('assets/fonts/{fid}.ttf'); font-weight:{w}; font-style:{st}; }}")
                    done[fid] = fam
            if done[fid]: stack.append(f"'{done[fid]}'")
        stack.append(REG.get(ids[-1], {}).get("fallback", "sans-serif") if not extra else REG.get(extra, {}).get("fallback", "sans-serif") + ", " + REG.get(ids[0], {}).get("fallback", "sans-serif"))
        roles[role] = ", ".join(stack)
    css = "\n".join(faces) + "\n:root { " + " ".join(f"--f-{k}:{v};" for k, v in roles.items()) + " }"
    return css
