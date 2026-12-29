#!/usr/bin/env python3
"""审片台 studio — point at the picture instead of describing it; checkpoints; a parameter panel.

  python3 scripts/hat9.py studio <片子目录> [--port N] [--no-open] [--style s]
        local review page (127.0.0.1 only): the film in a frame, scrub bar with beats, markers on the picture,
        versions, and the current beat's parameters written back to video.json (validated by a build first)
  python3 scripts/hat9.py notes <片子目录> [--json] [--all]       the open markers, each tied to beats[i] of video.json
  python3 scripts/hat9.py notes <片子目录> --done <id>|all        close markers (auto-checkpoint when video.json changed)
  python3 scripts/hat9.py snap <片子目录> [-m "说明"]              save a checkpoint of the film's source
  python3 scripts/hat9.py versions <片子目录>                      list checkpoints
  python3 scripts/hat9.py versions <片子目录> --diff A [B]         beat-level diff (B defaults to the current file)
  python3 scripts/hat9.py versions <片子目录> --restore N          restore N (the current state is checkpointed first)

Everything the studio writes lives in <片子目录>/studio/ (notes.json, versions/, its own builds); the live build/ and
renders/ are never touched. Python standard library only; the page is plain HTML/CSS/JS in scripts/h9/studio/.
H9_BUILD_WRAP (optional): a command prefix for every build the studio starts, e.g. a lock or `nice`.
"""
import argparse, ast, difflib, hashlib, http.server, inspect, json, os, secrets, shlex, shutil, socket
import subprocess, sys, threading, time, urllib.parse, webbrowser
from pathlib import Path
from h9 import system  # noqa: E402  (UTF-8 on Windows too)

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
PAGE = HERE / "h9" / "studio"
sys.path.insert(0, str(HERE))
PY = sys.executable
TRY_NAME = ".studio-try.video.json"           # the candidate file a parameter edit is built from (removed right after)
MIME = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8",
        ".json": "application/json; charset=utf-8", ".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg", ".webp": "image/webp", ".gif": "image/gif", ".mp4": "video/mp4", ".webm": "video/webm",
        ".mp3": "audio/mpeg", ".wav": "audio/wav", ".m4a": "audio/mp4", ".woff2": "font/woff2", ".woff": "font/woff",
        ".ttf": "font/ttf", ".otf": "font/otf", ".srt": "text/plain; charset=utf-8", ".txt": "text/plain; charset=utf-8"}
SIZES = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080), "4:3": (1440, 1080), "3:4": (1080, 1440), "4:5": (1080, 1350)}


# ------------------------------------------------------------------ film paths
def film_dir(arg):
    p = Path(arg).expanduser().resolve()
    if p.is_file() and p.suffix == ".json":
        p = p.parent
    if not (p / "video.json").exists():
        raise SystemExit(f"{p} 里没有 video.json")
    return p


def studio_dir(film):
    d = film / "studio"
    d.mkdir(exist_ok=True)
    return d


def tag_of(aspect):
    return aspect.replace(":", "x")


def inside(base, rel):
    """base / rel resolved; None when it leaves base (.., absolute paths, links pointing out)."""
    if "\x00" in rel:
        return None
    try:
        p = (base / rel).resolve()
        p.relative_to(base.resolve())
    except (ValueError, OSError):
        return None
    return p


def read_video(film):
    return json.loads((film / "video.json").read_text(encoding="utf-8-sig"))


def json_style(text):
    """(indent, trailing newline) of a JSON file, so a rewrite keeps the file's look."""
    indent = 2
    for line in text.splitlines()[1:]:
        stripped = line.lstrip(" ")
        if stripped and len(line) > len(stripped):
            indent = len(line) - len(stripped)
            break
    return indent, text.endswith("\n")


def dump_like(obj, old_text):
    indent, nl = json_style(old_text) if old_text else (2, True)
    out = json.dumps(obj, ensure_ascii=False, indent=indent)
    return out + ("\n" if nl else "")


def rel_to_skill(film):
    try:
        return str(film.relative_to(SKILL))
    except ValueError:
        return str(film)


def headline(b):
    for key in ("text", "title", "big", "value", "line", "myth", "object"):
        v = b.get(key)
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            return str(v)
        if isinstance(v, str) and v.strip():
            return v.strip()
    for key, v in b.items():                 # no headline field: the first short words in the beat (small.label …)
        if key in ("scene", "fx", "src", "t", "at", "tr", "id"):
            continue
        if isinstance(v, dict):
            v = next((x for x in v.values() if isinstance(x, str) and x.strip()), None)
        if isinstance(v, str) and v.strip() and not v.startswith(("@", "assets/")):
            return v.strip()
    return ""


def beat_name(b):
    return b.get("fx") or b.get("scene") or "?"


# ------------------------------------------------------------------ build
def wrap_cmd(cmd):
    pre = os.environ.get("H9_BUILD_WRAP", "").strip()
    return (shlex.split(pre) if pre else []) + cmd


def run_build(vpath, out, style=None, aspect=None):
    """build.py into `out`; → (ok, text). Never touches the film's own build/."""
    cmd = [PY, str(HERE / "build.py"), str(vpath), "--out", str(out)]
    if style:
        cmd += ["--style", style]
    if aspect:
        cmd += ["--aspect", aspect]
    r = subprocess.run(wrap_cmd(cmd), capture_output=True, text=True, encoding="utf-8", errors="replace")
    text = (r.stdout + "\n" + r.stderr).strip()
    return r.returncode == 0 and (out / "index.html").exists(), text


def error_text(text):
    """the lines of a failed build worth showing a person: the SystemExit message, else the traceback's last lines."""
    lines = []
    for line in text.splitlines():
        if "pkg_resources" in line or "UserWarning" in line or not line.strip():
            continue
        lines.append(line)
    if not lines:
        return "构建失败（没有输出）"
    tail = lines[-6:]
    for k, line in enumerate(tail):
        if line.startswith("Traceback"):
            tail = tail[k:]
            break
    return "\n".join(tail)[-1200:]


def check_findings(cand, out, style, aspect):
    """brief check's findings for a candidate already built into `out` (in a child process: it imports the gates)."""
    cmd = [PY, str(Path(__file__).resolve()), "_check", str(cand), str(out), style or "", aspect or ""]
    r = subprocess.run(wrap_cmd(cmd), capture_output=True, text=True, encoding="utf-8", errors="replace")
    start = r.stdout.rfind("\n{")
    blob = r.stdout[start + 1:] if start >= 0 else r.stdout[r.stdout.find("{"):]
    try:
        return json.loads(blob)["found"], None
    except Exception:
        return [], error_text(r.stdout + "\n" + r.stderr)


def _check_main(argv):
    """internal: brief.check on a candidate whose build is already in `out` (no second build, nothing else written)."""
    cand, out, style, aspect = Path(argv[0]), Path(argv[1]), argv[2] or None, argv[3] or None
    import brief
    tl = json.loads((out / "timeline.json").read_text(encoding="utf-8-sig"))
    brief.build = lambda vpath, s, a: (out, tl)
    found, _ = brief.check(cand, style, aspect)
    print("\n" + json.dumps({"found": [list(x) for x in found]}, ensure_ascii=False))


def p0_counts(found):
    counts = {}
    for lv, rule, _msg in found:
        if lv == "P0":
            counts[rule] = counts.get(rule, 0) + 1
    return counts


# ------------------------------------------------------------------ legal values read from the code
def _key_of(node):
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in ("float", "int", "str") and node.args:
        return _key_of(node.args[0])
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "get" and node.args:
        a = node.args[0]
        if isinstance(a, ast.Constant) and isinstance(a.value, str):
            return a.value
    if isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Constant) and isinstance(node.slice.value, str):
        return node.slice.value
    return None


def _str_tuple(node, consts):
    if isinstance(node, ast.Name) and node.id in consts:
        return consts[node.id]
    if isinstance(node, (ast.Tuple, ast.List, ast.Set)) and node.elts and all(isinstance(e, ast.Constant) and isinstance(e.value, str) for e in node.elts):
        return [e.value for e in node.elts]
    return None


def _num_const(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        v = _num_const(node.operand)
        return -v if v is not None else None
    return None


SCAN_CACHE = {}


def scan_rules(path):
    """{key: {"range": (lo, hi)} | {"enum": [...]}} that a source file enforces: a check that raises when the value is
    outside LOW..HIGH or not in a tuple of words, number(fx, p, "key", d, lo, hi) / _num(...) clamps, and
    choice(fx, p, "key", OPTIONS, d). Only rules the code states are reported; nothing is guessed."""
    path = Path(path)
    if path in SCAN_CACHE:
        return SCAN_CACHE[path]
    rules = {}
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (OSError, SyntaxError):
        SCAN_CACHE[path] = rules
        return rules
    consts = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            vals = _str_tuple(node.value, {})
            if vals:
                consts[node.targets[0].id] = vals
    for fn in ast.walk(tree):
        if not isinstance(fn, ast.FunctionDef):
            continue
        names = {}
        for node in ast.walk(fn):
            if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                k = _key_of(node.value)
                v = node.value
                if k is None and isinstance(v, ast.Call) and isinstance(v.func, ast.Name) and v.func.id in ("float", "int") \
                        and v.args and isinstance(v.args[0], ast.Name):
                    k = names.get(v.args[0].id)
                if k:
                    names[node.targets[0].id] = k
            if isinstance(node, ast.Call) and isinstance(node.func, (ast.Name, ast.Attribute)):
                fname = node.func.id if isinstance(node.func, ast.Name) else node.func.attr
                args = node.args
                if fname in ("number", "_num") and len(args) >= 6 and isinstance(args[2], ast.Constant) and isinstance(args[2].value, str):
                    lo, hi = _num_const(args[4]), _num_const(args[5])
                    if lo is not None and hi is not None:
                        rules[args[2].value] = {"range": (lo, hi)}
                if fname == "choice" and len(args) >= 4 and isinstance(args[2], ast.Constant) and isinstance(args[2].value, str):
                    vals = _str_tuple(args[3], consts)
                    if vals:
                        rules[args[2].value] = {"enum": list(vals)}
        for st in ast.walk(fn):
            if not (isinstance(st, ast.If) and any(isinstance(x, ast.Raise) for x in st.body)):
                continue
            for node in ast.walk(st.test):
                if not isinstance(node, ast.Compare):
                    continue
                if len(node.ops) == 2 and all(isinstance(o, (ast.LtE, ast.Lt)) for o in node.ops):
                    lo, mid, hi = _num_const(node.left), node.comparators[0], _num_const(node.comparators[1])
                    k = names.get(mid.id) if isinstance(mid, ast.Name) else _key_of(mid)
                    if k and lo is not None and hi is not None:
                        rules[k] = {"range": (lo, hi)}
                if len(node.ops) == 1 and isinstance(node.ops[0], ast.NotIn):
                    vals = _str_tuple(node.comparators[0], consts)
                    k = names.get(node.left.id) if isinstance(node.left, ast.Name) else _key_of(node.left)
                    if k and vals:
                        rules[k] = {"enum": list(vals)}
    SCAN_CACHE[path] = rules
    return rules


def transition_names():
    """every value `tr` can take, read from scripts/h9/fx.py (cut + transition) and the build's own cut list."""
    from h9 import fx as fxmod
    names = set(fxmod.TR_FILE)
    tree = ast.parse(Path(fxmod.__file__).read_text(encoding="utf-8"))
    for fn in tree.body:
        if isinstance(fn, ast.FunctionDef) and fn.name in ("cut", "transition"):
            for node in ast.walk(fn):
                if isinstance(node, ast.Compare) and isinstance(node.left, ast.Name) and node.left.id == "kind":
                    for c in node.comparators:
                        if isinstance(c, ast.Constant) and isinstance(c.value, str):
                            names.add(c.value)
                        vals = _str_tuple(c, {})
                        if vals:
                            names.update(vals)
    btree = ast.parse((HERE / "build.py").read_text(encoding="utf-8"))
    for node in ast.walk(btree):
        if isinstance(node, ast.Compare) and isinstance(node.left, ast.Name) and node.left.id == "tr":
            for c in node.comparators:
                vals = _str_tuple(c, {})
                if vals:
                    names.update(vals)
    return sorted(names)


def transition_rules(kind):
    """the tr_* rules one transition states in its own function: _choice(kind, nb, "key", WORDS, …) and
    _num(kind, nb, "key", lo, hi, …). Files that use other checks (fx2 / fx3 / fx5) give nothing here."""
    from h9 import fx as fxmod
    rules = {}
    if kind not in fxmod.TR_FILE:
        return rules
    path = HERE / "h9" / "fx" / (fxmod.TR_FILE[kind] + ".py")
    tree = ast.parse(path.read_text(encoding="utf-8"))
    consts = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            words = _str_tuple(node.value, {})
            if words:
                consts[node.targets[0].id] = words
    for fn in tree.body:
        if not (isinstance(fn, ast.FunctionDef) and fn.name == kind):
            continue
        for node in ast.walk(fn):
            if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and len(node.args) >= 4):
                continue
            key = node.args[2]
            if not (isinstance(key, ast.Constant) and isinstance(key.value, str)):
                continue
            if node.func.id == "_choice":
                words = _str_tuple(node.args[3], consts)
                if words:
                    rules[key.value] = {"enum": list(words)}
            if node.func.id == "_num" and len(node.args) >= 5:
                lo = _num_const(node.args[3])
                hi = _num_const(node.args[4])
                if lo is not None and hi is not None:
                    rules[key.value] = {"range": (lo, hi)}
    return rules


_LEGAL = {}


def legal():
    """the code-declared vocabularies: effects, transitions, sfx levels, styles, page themes, transition-only rules."""
    if _LEGAL:
        return _LEGAL
    from h9 import aefx, sound, fx as fxmod
    _LEGAL["fx"] = sorted(aefx.FX)
    _LEGAL["fx_file"] = {}
    for k, f in aefx.FX.items():
        try:
            _LEGAL["fx_file"][k] = inspect.getsourcefile(f)
        except TypeError:
            pass
    _LEGAL["tr"] = transition_names()
    timed = []
    for kind, family in fxmod.TR_FILE.items():
        if family not in fxmod.TR_FIXED:
            timed.append(kind)
    _LEGAL["tr_timed"] = timed                     # the transitions that read "tr_dur"
    _LEGAL["sfx_level"] = list(sound.PRESETS)
    _LEGAL["styles"] = sorted(p.stem for p in (SKILL / "styles").glob("[!_]*.py"))
    _LEGAL["theme"] = list(aefx.THEMES)
    tr_rules = {}
    for f in (HERE / "h9" / "fx" / "fx5_transitions.py", Path(fxmod.__file__)):
        tr_rules.update(scan_rules(f))
    _LEGAL["tr_rules"] = tr_rules
    return _LEGAL


LABELS = {"t": "开始（秒或 @词）", "d": "时长（秒）", "tr": "转场", "tr_dur": "转场时长（秒）", "tr_dir": "转场方向",
          "tr_anchor": "转场锚点", "sfx": "音效", "fx": "效果", "theme": "配色", "step": "步骤", "pin": "钉住的名字",
          "title": "标题", "text": "大字", "sub": "副标题", "value": "数值", "unit": "单位", "label": "标签",
          "line": "这一句（字幕）", "src": "出处", "topic": "话题", "at": "落点（@词）", "anchor": "按口播推迟",
          "caption": "字幕", "host": "主持人出场", "chapter": "换章节", "mood": "情绪", "hold": "静止"}
META_KEYS = ("style", "sfx_level", "duration", "music_volume", "caption_len")
SKIP_KEYS = ("scene",)
COLOR = __import__("re").compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")


def field_for(path, value, rules, present=True):
    key = path[-1]
    f = {"path": path, "label": LABELS.get(key, key) if len(path) == 1 else ".".join(path), "value": value, "present": present}
    rule = rules.get(key) if len(path) == 1 else None
    if rule and "enum" in rule:
        f.update(kind="enum", options=rule["enum"])
    elif rule and "range" in rule and (value is None or (isinstance(value, (int, float)) and not isinstance(value, bool))):
        lo, hi = rule["range"]
        f.update(kind="range", min=lo, max=hi, step=0.05 if (hi - lo) <= 5 else 1)
    elif isinstance(value, bool):
        f.update(kind="bool")
    elif isinstance(value, (int, float)):
        f.update(kind="number")
    elif isinstance(value, str) and COLOR.match(value):
        f.update(kind="color")
    elif isinstance(value, str):
        f.update(kind="text" if len(value) <= 60 else "longtext")
    elif value is None:
        f.update(kind="number")
    else:
        f.update(kind="readonly", value=(f"列表 {len(value)} 项" if isinstance(value, list) else "对象") + " · 在 video.json 里改")
    return f


def beat_rules(b):
    L = legal()
    rules = {"fx": {"enum": L["fx"]}, "tr": {"enum": L["tr"]}, "theme": {"enum": L["theme"]}}
    if b.get("fx") in L["fx_file"]:
        rules.update(scan_rules(L["fx_file"][b["fx"]]))
    for k, r in L["tr_rules"].items():
        if k.startswith("tr_"):
            rules[k] = r
    rules.update(transition_rules(b.get("tr")))     # "tr_dir" of clock_wipe is cw / ccw, not liquid_mask's four sides
    if not isinstance(b.get("sfx"), list):
        rules["sfx"] = {"enum": ["off"]}            # build.py: "sfx": "off" mutes this beat's effect sounds
    rules["fx"] = {"enum": L["fx"]}                 # an effect file's own rule for a key named fx/tr never wins
    rules["tr"] = {"enum": L["tr"]}
    return rules


def params_for(video, i, resolved_d=None):
    """the editable fields of beats[i] (+ the film-wide ones), with legal values read from the code."""
    beats = video["beats"]
    b = beats[i]
    rules = beat_rules(b)
    fields = []
    order = ["d"] + (["tr"] if i > 0 else [])
    if i > 0 and b.get("tr") in legal()["tr_timed"]:
        order.append("tr_dur")
    if i > 0 and b.get("tr") == "liquid_mask":
        order.append("tr_dir")
    if b.get("scene") == "fx":
        order.append("fx")
    if not isinstance(b.get("sfx"), list):
        order.append("sfx")
    for key in order:
        f = field_for([key], b.get(key), rules, key in b)
        if key == "d" and key not in b and resolved_d is not None:
            f["placeholder"] = f"{resolved_d:.2f}（自动）"
        if key in ("tr", "sfx", "tr_dir", "tr_dur") or (key == "d"):
            f["optional"] = True
        fields.append(f)
    for key, value in b.items():
        if key in order or key in SKIP_KEYS:
            continue
        if isinstance(value, dict) and value and all(not isinstance(x, (dict, list)) for x in value.values()):
            for sub, sv in value.items():
                fields.append(field_for([key, sub], sv, {}))
            continue
        fields.append(field_for([key], value, rules))
    L = legal()
    meta = video.get("meta", {})
    mfields = [field_for(["style"], meta.get("style", "press"), {"style": {"enum": L["styles"]}}, "style" in meta),
               field_for(["sfx_level"], meta.get("sfx_level", "normal"), {"sfx_level": {"enum": L["sfx_level"]}}, "sfx_level" in meta)]
    for key in META_KEYS[2:]:
        if key in meta:
            mfields.append(field_for([key], meta[key], {}))
    for f in mfields:
        f["label"] = {"style": "风格", "sfx_level": "音效响度", "duration": "全片时长（秒）", "music_volume": "音乐音量",
                      "caption_len": "字幕每页字数"}.get(f["path"][0], f["label"])
    return {"beat": i, "id": b.get("id"), "fx": beat_name(b), "fields": fields, "meta": mfields}


def check_value(field, value, unset):
    """type / range / enum check against the field the page was given; → error text or None."""
    if unset:
        return None if field.get("optional") or field.get("present") else "这个参数不能删"
    kind = field["kind"]
    if kind == "readonly":
        return "这个参数是列表或对象，在 video.json 里改"
    if kind == "enum" and value not in field["options"]:
        return f"{field['label']} 只能是 {' / '.join(map(str, field['options']))}，现在是 {value!r}"
    if kind in ("number", "range"):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return f"{field['label']} 要写数字，现在是 {value!r}"
        if kind == "range" and not field["min"] <= value <= field["max"]:
            return f"{field['label']} 超出代码规定的范围 {field['min']}–{field['max']}，现在是 {value}"
    if kind == "bool" and not isinstance(value, bool):
        return f"{field['label']} 要写 true / false"
    if kind in ("text", "longtext", "color") and not isinstance(value, str):
        return f"{field['label']} 要写文字"
    if kind == "color" and not COLOR.match(value):
        return f"{field['label']} 要写 #rrggbb 颜色"
    return None


def apply_changes(video, changes):
    """changes = [{"beat": i | "meta", "path": [...], "value": v, "unset": bool}] → (new video, error or None)."""
    new = json.loads(json.dumps(video))
    for c in changes:
        where = c.get("beat")
        path = c.get("path") or []
        if not path or not all(isinstance(p, str) for p in path) or len(path) > 2:
            return None, "参数路径不对"
        if where == "meta":
            schema = params_for(new, 0)["meta"]
            target = new.setdefault("meta", {})
        else:
            if not isinstance(where, int) or not 0 <= where < len(new["beats"]):
                return None, f"没有第 {where} 拍"
            schema = params_for(new, where)["fields"]
            target = new["beats"][where]
        field = next((f for f in schema if f["path"] == path), None)
        if field is None:
            return None, f"{'.'.join(path)} 不是这一拍能改的参数"
        value = c.get("value")
        if field["kind"] in ("number", "range") and isinstance(value, float) and value.is_integer() and isinstance(field.get("value"), int):
            value = int(value)
        err = check_value(field, value, bool(c.get("unset")))
        if err:
            return None, err
        if len(path) == 2:
            target = target.setdefault(path[0], {})
        if c.get("unset"):
            target.pop(path[-1], None)
        else:
            target[path[-1]] = value
    return new, None


# ------------------------------------------------------------------ notes
def notes_path(film):
    return studio_dir(film) / "notes.json"


def load_notes(film):
    p = film / "studio" / "notes.json"
    if not p.exists():
        return {"next": 1, "notes": []}
    try:
        data = json.loads(p.read_text(encoding="utf-8-sig"))
    except ValueError:
        return {"next": 1, "notes": []}
    data.setdefault("next", 1)
    data.setdefault("notes", [])
    return data


def save_notes(film, data):
    p = notes_path(film)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(p)


NOTE_FIELDS = ("time", "beat", "beat_id", "fx", "aspect", "x", "y", "element", "text")


def clean_note(n):
    """only the fields a marker has, with sane types (the page is not trusted to send exactly these)."""
    out = {}
    try:
        out["time"] = round(float(n.get("time", 0)), 3)
        out["beat"] = int(n.get("beat", 0))
        out["x"] = round(float(n.get("x", 0)), 1)
        out["y"] = round(float(n.get("y", 0)), 1)
    except (TypeError, ValueError):
        return None
    out["beat_id"] = n.get("beat_id") if isinstance(n.get("beat_id"), str) else None
    out["fx"] = str(n.get("fx") or "")[:60]
    out["aspect"] = str(n.get("aspect") or "16:9")[:8]
    out["text"] = str(n.get("text") or "").strip()[:2000]
    el = n.get("element") if isinstance(n.get("element"), dict) else {}
    box = el.get("box") if isinstance(el.get("box"), list) else []
    out["element"] = {"tag": str(el.get("tag") or "")[:20], "classes": [str(c)[:40] for c in (el.get("classes") or [])][:8],
                      "text": str(el.get("text") or "")[:40],
                      "box": [round(float(v), 1) for v in box[:4] if isinstance(v, (int, float))]}
    return out


def note_line(n, video):
    beats = video.get("beats", [])
    i = n["beat"]
    b = beats[i] if 0 <= i < len(beats) else None
    where = f"video.json beats[{i}]"
    if n.get("beat_id"):
        where += f"（id {n['beat_id']}）"
    now = beat_name(b) if b else "已不存在"
    warn = "" if (b and now == n["fx"]) else f"  ！标记时这一拍是 {n['fx']}，现在是 {now}，先核对"
    el = n.get("element") or {}
    desc = el.get("tag", "")
    if el.get("classes"):
        desc += "." + ".".join(el["classes"])
    if el.get("text"):
        desc += f"「{el['text']}」"
    box = el.get("box") or []
    lines = [f"[{n['id']}] {n['time']:.2f}s · {where} · fx {n['fx']} · {n['aspect']}{warn}",
             f"    意见：{n['text']}",
             f"    位置：x {n['x']:.0f}, y {n['y']:.0f}（{n['aspect']} 画面像素）",
             f"    元素：{desc or '（空白处）'}" + (f"  框 {box[0]:.0f},{box[1]:.0f} {box[2]:.0f}×{box[3]:.0f}" if len(box) == 4 else "")]
    if b:
        hl = headline(b)
        if hl:
            lines.append(f"    这一拍的字：{hl[:50]}")
    return "\n".join(lines)


def cmd_notes(a):
    film = film_dir(a.film)
    data = load_notes(film)
    if a.done:
        ids = [x.strip() for x in a.done.split(",") if x.strip()]
        closed = []
        for n in data["notes"]:
            if n["status"] == "open" and ("all" in ids or n["id"] in ids):
                n["status"] = "done"
                n["done_at"] = now_iso()
                closed.append(n["id"])
        missing = [x for x in ids if x != "all" and x not in [n["id"] for n in data["notes"]]]
        save_notes(film, data)
        print(f"关闭了 {len(closed)} 条：{', '.join(closed) or '无'}" + (f"；没有这些编号：{', '.join(missing)}" if missing else ""))
        if closed and differs_from_last(film):
            n = snap(film, f"关闭标记 {', '.join(closed)} 时自动保存")
            print(f"video.json 和上一个版本不同，已自动存为第 {n} 版")
        return
    video = read_video(film)
    shown = [n for n in data["notes"] if a.all or n["status"] == "open"]
    if a.json:
        out = []
        for n in shown:
            item = dict(n)
            i = n["beat"]
            beats = video.get("beats", [])
            item["beat_now"] = beat_name(beats[i]) if 0 <= i < len(beats) else None
            item["video_json_path"] = f"beats[{i}]"
            out.append(item)
        print(json.dumps({"film": str(film), "video": str(film / "video.json"), "notes": out}, ensure_ascii=False, indent=2))
        return
    if not shown:
        print(f"{rel_to_skill(film)}：没有{'标记' if a.all else '未完成的标记'}")
        return
    print(f"{rel_to_skill(film)}/video.json · {len(shown)} 条{'标记' if a.all else '未完成的标记'}（beats[i] 是 video.json 里 beats 数组的下标，从 0 数）")
    for n in shown:
        print(note_line(n, video) + ("" if n["status"] == "open" else "\n    （已完成）"))
    print(f"改完一条：python3 scripts/hat9.py notes {rel_to_skill(film)} --done <编号>（全部：--done all）")


def now_iso():
    return time.strftime("%Y-%m-%d %H:%M:%S")


# ------------------------------------------------------------------ versions
def versions_dir(film):
    d = studio_dir(film) / "versions"
    d.mkdir(exist_ok=True)
    return d


def source_files(film, video=None):
    """video.json + the JSON files its meta / beats point to inside the film dir (word timings, beat maps …)."""
    video = video if video is not None else read_video(film)
    found = ["video.json"]

    def visit(v):
        if isinstance(v, dict):
            for x in v.values():
                visit(x)
        elif isinstance(v, list):
            for x in v:
                visit(x)
        elif isinstance(v, str) and v.endswith(".json") and not v.startswith(("http:", "https:")):
            p = inside(film, v)
            if p and p.is_file() and "studio" not in p.relative_to(film).parts[:1]:
                rel = str(p.relative_to(film))
                if rel not in found:
                    found.append(rel)
    visit(video.get("meta", {}))
    visit(video.get("beats", []))
    return found


def list_versions(film):
    out = []
    d = film / "studio" / "versions"
    if not d.exists():
        return out
    for p in d.iterdir():
        if p.is_dir() and p.name.isdigit() and (p / "meta.json").exists():
            try:
                out.append(json.loads((p / "meta.json").read_text(encoding="utf-8-sig")))
            except ValueError:
                pass
    return sorted(out, key=lambda m: m["n"])


def file_digest(film, rels):
    h = hashlib.sha1()
    for rel in rels:
        p = film / rel
        h.update(rel.encode())
        h.update(p.read_bytes() if p.exists() else b"")
    return h.hexdigest()


def differs_from_last(film):
    vs = list_versions(film)
    if not vs:
        return True
    last = film / "studio" / "versions" / str(vs[-1]["n"])
    return (film / "video.json").read_bytes() != (last / "video.json").read_bytes()


def snap(film, note=""):
    video = read_video(film)
    rels = source_files(film, video)
    vs = list_versions(film)
    n = (vs[-1]["n"] + 1) if vs else 1
    dst = versions_dir(film) / str(n)
    dst.mkdir()
    for rel in rels:
        target = dst / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(film / rel, target)
    dur = (video.get("meta") or {}).get("duration")
    tl = None
    for cand in sorted((film / "studio" / "build").glob("*/timeline.json")) if (film / "studio" / "build").exists() else []:
        tl = json.loads(cand.read_text(encoding="utf-8-sig"))
        break
    if not dur and tl:
        dur = tl.get("duration")
    meta = {"n": n, "time": now_iso(), "note": note, "beats": len(video.get("beats", [])), "duration": dur,
            "files": rels, "digest": file_digest(film, rels)}
    (dst / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return n


def restore(film, n):
    src = film / "studio" / "versions" / str(n)
    if not (src / "meta.json").exists():
        raise SystemExit(f"没有第 {n} 版")
    meta = json.loads((src / "meta.json").read_text(encoding="utf-8-sig"))
    before = snap(film, f"恢复第 {n} 版之前自动保存")
    for rel in meta["files"]:
        p = inside(film, rel)
        if p is None:
            continue
        p.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src / rel, p)
    return before


def short(v, n=40):
    if isinstance(v, list):
        return f"列表 {len(v)} 项"
    if isinstance(v, dict):
        s = json.dumps(v, ensure_ascii=False)
    else:
        s = json.dumps(v, ensure_ascii=False) if not isinstance(v, str) else v
    return s if len(s) <= n else s[:n - 1] + "…"


def key_changes(a, b, prefix=""):
    out = []
    for k in list(a) + [k for k in b if k not in a]:
        if k not in b:
            out.append(f"删了 {prefix}{k}（原来 {short(a[k])}）")
        elif k not in a:
            out.append(f"加了 {prefix}{k} = {short(b[k])}")
        elif a[k] != b[k]:
            if isinstance(a[k], dict) and isinstance(b[k], dict):
                out += key_changes(a[k], b[k], f"{prefix}{k}.")
            elif isinstance(a[k], list) and isinstance(b[k], list):
                out.append(f"{prefix}{k}：列表 {len(a[k])} 项 → {len(b[k])} 项" + ("（内容改了）" if len(a[k]) == len(b[k]) else ""))
            else:
                out.append(f"{prefix}{k}：{short(a[k])} → {short(b[k])}")
    return out


def diff_text(va, vb, name_a, name_b):
    lines = [f"{name_a} → {name_b}"]
    mc = key_changes(va.get("meta", {}), vb.get("meta", {}))
    if mc:
        lines.append("  全片 meta：" + "；".join(mc))
    A, B = va.get("beats", []), vb.get("beats", [])

    def sig(b):
        return json.dumps([b.get("id"), beat_name(b), headline(b)[:20]], ensure_ascii=False)
    sm = difflib.SequenceMatcher(a=[sig(b) for b in A], b=[sig(b) for b in B], autojunk=False)
    n_changed = 0
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal" or (op == "replace" and i2 - i1 == j2 - j1):
            for i, j in zip(range(i1, i2), range(j1, j2)):
                ch = key_changes(A[i], B[j])
                if ch:
                    n_changed += 1
                    pos = f"beats[{j}]" if i == j else f"beats[{i}]→[{j}]"
                    lines.append(f"  ~ {pos} {beat_name(B[j])}：" + "；".join(ch))
            continue
        for i in range(i1, i2):
            lines.append(f"  - 删掉 {name_a} 的 beats[{i}] {beat_name(A[i])}「{headline(A[i])[:24]}」")
        for j in range(j1, j2):
            lines.append(f"  + 新增 beats[{j}] {beat_name(B[j])}「{headline(B[j])[:24]}」")
    if len(lines) == 1:
        lines.append("  没有改动")
    else:
        lines.append(f"  共 {len(A)} 拍 → {len(B)} 拍，改了 {n_changed} 拍")
    return "\n".join(lines)


def version_video(film, n):
    p = film / "studio" / "versions" / str(n) / "video.json"
    if not p.exists():
        raise SystemExit(f"没有第 {n} 版")
    return json.loads(p.read_text(encoding="utf-8-sig"))


def cmd_snap(a):
    film = film_dir(a.film)
    n = snap(film, a.m or "")
    print(f"已保存第 {n} 版：{film / 'studio' / 'versions' / str(n)}")


def cmd_versions(a):
    film = film_dir(a.film)
    if a.restore is not None:
        before = restore(film, a.restore)
        print(f"已恢复到第 {a.restore} 版（恢复前的状态存为第 {before} 版，想回去：versions {rel_to_skill(film)} --restore {before}）")
        return
    if a.diff:
        A = int(a.diff[0])
        va = version_video(film, A)
        if len(a.diff) > 1:
            B = int(a.diff[1])
            print(diff_text(va, version_video(film, B), f"第 {A} 版", f"第 {B} 版"))
        else:
            print(diff_text(va, read_video(film), f"第 {A} 版", "当前 video.json"))
        return
    vs = list_versions(film)
    if not vs:
        print(f"{rel_to_skill(film)}：还没有版本（python3 scripts/hat9.py snap {rel_to_skill(film)} -m \"说明\"）")
        return
    print(f"{rel_to_skill(film)} · {len(vs)} 个版本")
    for m in vs:
        dur = f"{float(m['duration']):.1f}s" if m.get("duration") else "?"
        print(f"  第 {m['n']:>2} 版  {m['time']}  {m['beats']} 拍 · {dur}  {m.get('note') or ''}")
    now = (film / "video.json").read_bytes()
    same = [m["n"] for m in vs if (film / "studio" / "versions" / str(m["n"]) / "video.json").read_bytes() == now]
    if same and same[-1] == vs[-1]["n"]:
        print("  当前 video.json 和最新版本相同")
    elif same:
        print(f"  当前 video.json 和第 {same[-1]} 版相同（不是最新的一版）")
    else:
        print("  当前 video.json 有没存成版本的改动（snap 存一版）")


# ------------------------------------------------------------------ the studio server
class Studio:
    def __init__(self, film, style=None):
        self.film = film
        self.style_arg = style
        self.token = secrets.token_urlsafe(24)
        self.lock = threading.Lock()                 # one build / write at a time
        self.undo = []                               # previous video.json texts (this session)
        self.edited = False                          # first parameter edit of the session auto-checkpoints
        self.builds = {}                             # aspect -> {"ok", "error", "nonce", "src"}
        self.own_mtime = self.mtime()
        self.port = None
        self.baseline = {}                           # aspect -> P0 counts of the file the session started with

    # --- facts
    def mtime(self):
        return (self.film / "video.json").stat().st_mtime

    def style(self, video=None):
        video = video or read_video(self.film)
        return self.style_arg or (video.get("meta") or {}).get("style", "press")

    def aspects(self, video=None):
        video = video or read_video(self.film)
        meta = video.get("meta") or {}
        main = meta.get("aspect", "16:9")
        have = [main]
        for a in meta.get("aspects", []) if isinstance(meta.get("aspects"), list) else []:
            if a in SIZES and a not in have:
                have.append(a)
        sid = self.style(video)
        for a in ("16:9", "9:16"):
            if a not in have and (self.film / "build" / f"{sid}_{tag_of(a)}" / "index.html").exists():
                have.append(a)
        return have

    def build_dir(self, aspect, video=None):
        return self.film / "studio" / "build" / f"{self.style(video)}_{tag_of(aspect)}"

    # --- building
    def build(self, aspect, force=False):
        """the studio's own build of the current video.json for one aspect (cached while video.json is unchanged)."""
        video = read_video(self.film)
        out = self.build_dir(aspect, video)
        src = (self.mtime(), self.style(video))
        have = self.builds.get(aspect)
        if have and have["src"] == src and not force and (have["ok"] or have.get("error")):
            return have
        studio_dir(self.film)
        tmp = self.film / "studio" / "try" / f"{self.style(video)}_{tag_of(aspect)}"
        if tmp.exists():
            shutil.rmtree(tmp)
        ok, text = run_build(self.film / "video.json", tmp, self.style_arg, aspect)
        if ok:
            self.swap_in(tmp, out)
            st = {"ok": True, "error": None, "nonce": secrets.token_hex(4), "src": src}
            self.own_mtime = src[0]                  # the page now shows this file: no "changed on disk" offer for it
        else:
            st = {"ok": out.exists(), "error": error_text(text), "nonce": (have or {}).get("nonce", "0"), "src": src}
        self.builds[aspect] = st
        return st

    @staticmethod
    def swap_in(tmp, out):
        out.parent.mkdir(parents=True, exist_ok=True)
        old = out.with_name(out.name + ".old")
        if old.exists():
            shutil.rmtree(old)
        if out.exists():
            system.move(out, old)
        system.move(tmp, out)
        if old.exists():
            shutil.rmtree(old, ignore_errors=True)

    def timeline(self, aspect):
        with self.lock:
            st = self.build(aspect)
        out = self.build_dir(aspect)
        tl = json.loads((out / "timeline.json").read_text(encoding="utf-8-sig")) if (out / "timeline.json").exists() else None
        w, h = SIZES.get(aspect, (1920, 1080))
        return {"aspect": aspect, "tag": tag_of(aspect), "ok": st["ok"], "error": st["error"], "nonce": st["nonce"],
                "w": w, "h": h, "timeline": tl, "url": f"/film/{tag_of(aspect)}/index.html?b={st['nonce']}"}

    # --- the one write path
    def write_video(self, new_text, aspect, reason):
        """every change to video.json goes through here: build the candidate, run the brief-check gates on it, and
        only then write the file and swap the new build in. → (ok, message, findings)."""
        film = self.film
        try:
            new_video = json.loads(new_text)
            assert isinstance(new_video.get("beats"), list) and new_video["beats"]
        except Exception:
            return False, "不是合法的 video.json", []
        old_text = (film / "video.json").read_text(encoding="utf-8")
        if new_text == old_text:
            return True, "没有改动", []
        cand = film / TRY_NAME
        style = self.style_arg or (new_video.get("meta") or {}).get("style", "press")
        tmp = film / "studio" / "try" / f"cand_{tag_of(aspect)}"
        try:
            if aspect not in self.baseline:
                base_build = self.build(aspect)
                if base_build["ok"]:
                    found, _err = check_findings(film / "video.json", self.build_dir(aspect), self.style_arg, aspect)
                    self.baseline[aspect] = p0_counts(found)
                else:
                    self.baseline[aspect] = {}
            cand.write_text(new_text, encoding="utf-8")
            if tmp.exists():
                shutil.rmtree(tmp)
            ok, text = run_build(cand, tmp, self.style_arg, aspect)
            if not ok:
                return False, "构建拒绝了这个值，没有写入：\n" + error_text(text), []
            found, err = check_findings(cand, tmp, self.style_arg, aspect)
            if err:
                return False, "检查没跑完，没有写入：\n" + err, []
            base = self.baseline.get(aspect, {})
            new_p0 = [f for f in found if f[0] == "P0" and p0_counts(found).get(f[1], 0) > base.get(f[1], 0)]
            if new_p0:
                return False, "brief check 出现新的 P0，没有写入：\n" + "\n".join(f"P0 {r} {m}" for _l, r, m in new_p0), found
        finally:
            if cand.exists():
                cand.unlink()
        if reason == "edit" and not self.edited:
            self.edited = True
            if differs_from_last(film):
                snap(film, "工作室第一次改参数前自动保存")
        if reason == "edit":
            self.undo.append(old_text)
        (film / "video.json").write_text(new_text, encoding="utf-8")
        self.own_mtime = self.mtime()
        self.swap_in(tmp, self.film / "studio" / "build" / f"{style}_{tag_of(aspect)}")
        self.builds = {aspect: {"ok": True, "error": None, "nonce": secrets.token_hex(4), "src": (self.mtime(), style)}}
        return True, "已写入 video.json 并重新构建", [f for f in found if f[0] == "P0"]

    def edit(self, changes, aspect):
        with self.lock:
            old_text = (self.film / "video.json").read_text(encoding="utf-8")
            new, err = apply_changes(json.loads(old_text), changes)
            if err:
                return False, err, []
            return self.write_video(dump_like(new, old_text), aspect, "edit")

    def undo_last(self, aspect):
        with self.lock:
            if not self.undo:
                return False, "这次打开审片台以来没有可撤销的修改", []
            prev = self.undo.pop()
            ok, msg, found = self.write_video(prev, aspect, "undo")
            if not ok:
                self.undo.append(prev)
            return ok, ("已撤销上一步" if ok else msg), found

    def view_version(self, n, aspect):
        """build an old version read-only into studio/vbuild/<n>_<tag> (never over the live build)."""
        film = self.film
        src = film / "studio" / "versions" / str(n)
        if not (src / "meta.json").exists():
            return None, f"没有第 {n} 版"
        meta = json.loads((src / "meta.json").read_text(encoding="utf-8-sig"))
        video = json.loads((src / "video.json").read_text(encoding="utf-8-sig"))

        def repoint(v):            # the version's own word timings, not today's
            if isinstance(v, dict):
                return {k: repoint(x) for k, x in v.items()}
            if isinstance(v, list):
                return [repoint(x) for x in v]
            if isinstance(v, str) and v in meta.get("files", []) and v != "video.json":
                return f"studio/versions/{n}/{v}"
            return v
        video = repoint(video)
        out = film / "studio" / "vbuild" / f"{n}_{tag_of(aspect)}"
        cand = film / TRY_NAME
        with self.lock:
            try:
                cand.write_text(json.dumps(video, ensure_ascii=False, indent=1), encoding="utf-8")
                if out.exists():
                    shutil.rmtree(out)
                ok, text = run_build(cand, out, self.style_arg, aspect)
            finally:
                if cand.exists():
                    cand.unlink()
        if not ok:
            return None, "旧版本构建失败：\n" + error_text(text)
        tl = json.loads((out / "timeline.json").read_text(encoding="utf-8-sig"))
        w, h = SIZES.get(aspect, (1920, 1080))
        return {"n": n, "aspect": aspect, "w": w, "h": h, "timeline": tl, "beats": [beat_summary(b) for b in video["beats"]],
                "url": f"/ver/{n}_{tag_of(aspect)}/index.html?b={secrets.token_hex(3)}"}, None

    def state(self):
        video = read_video(self.film)
        return {"film": rel_to_skill(self.film), "title": (video.get("meta") or {}).get("title", self.film.name),
                "aspects": self.aspects(video), "mtime": self.mtime(), "own_mtime": self.own_mtime,
                "beats": [beat_summary(b) for b in video["beats"]], "notes": load_notes(self.film)["notes"],
                "versions": list_versions(self.film), "undo": len(self.undo),
                "changed_on_disk": abs(self.mtime() - self.own_mtime) > 1e-6,
                "agent_prompt": agent_prompt(self.film)}


def beat_summary(b):
    return {"name": beat_name(b), "id": b.get("id"), "head": headline(b)[:40]}


def agent_prompt(film):
    rel = rel_to_skill(film)
    return (f"请在 hat9-motion 仓库里运行 python3 scripts/hat9.py notes {rel} ，按列出的每条标记（时间、beats[i]、画面位置、元素、意见）"
            f"修改 {rel}/video.json，改完一条就运行 python3 scripts/hat9.py notes {rel} --done <编号> 关闭它。")


def make_handler(S):
    class H(http.server.BaseHTTPRequestHandler):
        server_version = "hat9-studio"

        def log_message(self, fmt, *args):
            if os.environ.get("H9_STUDIO_LOG"):
                sys.stderr.write("studio " + (fmt % args) + "\n")

        # --- replies
        def send(self, code, body, ctype="application/json; charset=utf-8"):
            data = body if isinstance(body, bytes) else (json.dumps(body, ensure_ascii=False) if not isinstance(body, str) else body).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(data)

        def deny(self, code, msg):
            self.send(code, {"ok": False, "error": msg})

        def host_ok(self):
            host = self.headers.get("Host", "")
            return host in (f"127.0.0.1:{S.port}", f"localhost:{S.port}")

        def file(self, base, rel):
            p = inside(base, rel)
            if p is not None:
                try:
                    p.relative_to(S.film.resolve())        # and, whatever the base, never outside the film dir
                except ValueError:
                    p = None
            if p is None:
                return self.deny(403, "路径不在片子目录里")
            if not p.is_file():
                return self.deny(404, "没有这个文件")
            self.send(200, p.read_bytes(), MIME.get(p.suffix.lower(), "application/octet-stream"))

        # --- GET
        def do_GET(self):
            if not self.host_ok():
                return self.deny(403, "只接受本机地址")
            raw = self.path.split("?", 1)[0]
            if "\x00" in raw or "%00" in raw:
                return self.deny(400, "路径不对")
            path = urllib.parse.unquote(raw)
            qs = urllib.parse.parse_qs(self.path.split("?", 1)[1]) if "?" in self.path else {}
            if path == "/favicon.ico":
                self.send_response(204)
                self.end_headers()
                return
            if path in ("/", "/index.html"):
                page = (PAGE / "index.html").read_text(encoding="utf-8")
                page = page.replace("{{TOKEN}}", S.token).replace("{{FILM}}", rel_to_skill(S.film).replace("<", ""))
                return self.send(200, page, MIME[".html"])
            if path.startswith("/assets/"):
                p = inside(PAGE, path[len("/assets/"):])
                if p is None:
                    return self.deny(403, "路径不对")
                if not p.is_file():
                    return self.deny(404, "没有这个文件")
                return self.send(200, p.read_bytes(), MIME.get(p.suffix.lower(), "application/octet-stream"))
            if path.startswith("/film/"):
                tag, _, rel = path[len("/film/"):].partition("/")
                aspect = tag.replace("x", ":")
                if aspect not in SIZES:
                    return self.deny(400, "画幅不对")
                return self.file(S.build_dir(aspect), rel)
            if path.startswith("/ver/"):
                name, _, rel = path[len("/ver/"):].partition("/")
                return self.file(S.film / "studio" / "vbuild" / name, rel) if inside(S.film / "studio" / "vbuild", name) else self.deny(403, "路径不对")
            if path.startswith("/api/") and self.headers.get("X-Studio-Token") != S.token:
                return self.deny(403, "缺少口令")
            if path == "/api/state":
                return self.send(200, S.state())
            if path == "/api/timeline":
                aspect = (qs.get("aspect") or [""])[0]
                if aspect not in SIZES:
                    return self.deny(400, "画幅不对")
                return self.send(200, S.timeline(aspect))
            if path == "/api/params":
                try:
                    i = int((qs.get("beat") or ["0"])[0])
                    video = read_video(S.film)
                    d = qs.get("d")
                    return self.send(200, params_for(video, i, float(d[0]) if d else None))
                except (ValueError, IndexError):
                    return self.deny(400, "没有这一拍")
            if path == "/api/diff":
                try:
                    a = int((qs.get("a") or ["0"])[0])
                    return self.send(200, {"text": diff_text(version_video(S.film, a), read_video(S.film), f"第 {a} 版", "当前")})
                except SystemExit as e:
                    return self.deny(404, str(e))
            return self.deny(404, "没有这个地址")

        # --- POST (writes)
        def do_POST(self):
            if not self.host_ok():
                return self.deny(403, "只接受本机地址")
            origin = self.headers.get("Origin")
            if origin is not None and origin not in (f"http://127.0.0.1:{S.port}", f"http://localhost:{S.port}"):
                return self.deny(403, "来源不对")
            if self.headers.get("X-Studio-Token") != S.token:
                return self.deny(403, "缺少口令")
            if not (self.headers.get("Content-Type", "").split(";")[0].strip() == "application/json"):
                return self.deny(415, "只接受 JSON")
            try:
                n = int(self.headers.get("Content-Length", "0"))
                if n > 2_000_000:
                    return self.deny(413, "太大")
                body = json.loads(self.rfile.read(n) or b"{}")
                assert isinstance(body, dict)
            except Exception:
                return self.deny(400, "JSON 不对")
            path = self.path.split("?", 1)[0]
            aspect = body.get("aspect") if body.get("aspect") in SIZES else None
            if path == "/api/notes":
                return self.notes(body)
            if path == "/api/build":
                if not aspect:
                    return self.deny(400, "画幅不对")
                with S.lock:
                    S.build(aspect, force=True)
                S.own_mtime = S.mtime()
                return self.send(200, S.timeline(aspect))
            if path == "/api/param":
                if not aspect or not isinstance(body.get("changes"), list):
                    return self.deny(400, "参数不对")
                ok, msg, found = S.edit(body["changes"], aspect)
                return self.send(200 if ok else 422, {"ok": ok, "message": msg if ok else None, "error": None if ok else msg,
                                                     "p0": found, "undo": len(S.undo)})
            if path == "/api/undo":
                if not aspect:
                    return self.deny(400, "画幅不对")
                ok, msg, found = S.undo_last(aspect)
                return self.send(200 if ok else 422, {"ok": ok, "message": msg if ok else None, "error": None if ok else msg, "undo": len(S.undo)})
            if path == "/api/snap":
                with S.lock:
                    n = snap(S.film, str(body.get("note") or "")[:200])
                return self.send(200, {"ok": True, "n": n, "versions": list_versions(S.film)})
            if path == "/api/version/view":
                if not aspect or not isinstance(body.get("n"), int):
                    return self.deny(400, "参数不对")
                res, err = S.view_version(body["n"], aspect)
                return self.send(200, {"ok": True, **res}) if res else self.send(422, {"ok": False, "error": err})
            if path == "/api/version/restore":
                if not isinstance(body.get("n"), int):
                    return self.deny(400, "参数不对")
                with S.lock:
                    try:
                        before = restore(S.film, body["n"])
                    except SystemExit as e:
                        return self.send(404, {"ok": False, "error": str(e)})
                    S.builds = {}
                    S.own_mtime = S.mtime()
                return self.send(200, {"ok": True, "before": before, "versions": list_versions(S.film)})
            return self.deny(404, "没有这个地址")

        def notes(self, body):
            op = body.get("op")
            with S.lock:
                data = load_notes(S.film)
                if op == "add":
                    n = clean_note(body.get("note") or {})
                    if n is None or not n["text"]:
                        return self.deny(400, "标记要有文字")
                    n["id"] = f"n{data['next']}"
                    data["next"] += 1
                    n["status"] = "open"
                    n["created"] = now_iso()
                    data["notes"].append(n)
                else:
                    hit = next((x for x in data["notes"] if x["id"] == body.get("id")), None)
                    if hit is None:
                        return self.deny(404, "没有这条标记")
                    if op == "update":
                        if isinstance(body.get("text"), str) and body["text"].strip():
                            hit["text"] = body["text"].strip()[:2000]
                        if body.get("status") in ("open", "done"):
                            hit["status"] = body["status"]
                            if body["status"] == "done":
                                hit["done_at"] = now_iso()
                    elif op == "delete":
                        data["notes"].remove(hit)
                    else:
                        return self.deny(400, "操作不对")
                save_notes(S.film, data)
            return self.send(200, {"ok": True, "notes": data["notes"]})
    return H


def free_port(want=None):
    if want:
        return want
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def cmd_studio(a):
    film = film_dir(a.film)
    S = Studio(film, a.style)
    video = read_video(film)
    main_aspect = S.aspects(video)[0]
    print(f"构建 {rel_to_skill(film)}（{main_aspect}）…")
    st = S.build(main_aspect)
    if st["error"]:
        print("构建失败，审片台照样打开，页面上会显示错误：\n" + st["error"])
    S.port = free_port(a.port)
    try:
        httpd = http.server.ThreadingHTTPServer(("127.0.0.1", S.port), make_handler(S))
    except OSError:
        raise SystemExit(f"端口 {S.port} 已经被占用：换一个，或者不写 --port（自动找空的）")
    url = f"http://127.0.0.1:{S.port}/"
    print(f"审片台：{url}   （只在本机；Ctrl+C 退出）", flush=True)
    if not a.no_open:
        webbrowser.open(url)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "_check":
        return _check_main(argv[1:])
    ap = argparse.ArgumentParser(prog="hat9", description="审片台：标记、版本、参数")
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("studio", help="本机审片台：在画面上点标记、看版本、改参数")
    s.add_argument("film")
    s.add_argument("--port", type=int)
    s.add_argument("--no-open", action="store_true")
    s.add_argument("--style")
    s.set_defaults(fn=cmd_studio)
    n = sp.add_parser("notes", help="列出审片台里的标记（给 agent 读）；--done 关闭")
    n.add_argument("film")
    n.add_argument("--json", action="store_true")
    n.add_argument("--all", action="store_true", help="连已完成的一起列")
    n.add_argument("--done", help="关闭标记：编号（逗号分隔）或 all")
    n.set_defaults(fn=cmd_notes)
    p = sp.add_parser("snap", help="保存一个版本（video.json + 逐字时间等）")
    p.add_argument("film")
    p.add_argument("-m", help="这一版的说明")
    p.set_defaults(fn=cmd_snap)
    v = sp.add_parser("versions", help="列出版本；--diff A [B] 逐拍对比；--restore N 恢复")
    v.add_argument("film")
    v.add_argument("--diff", nargs="+", metavar="N")
    v.add_argument("--restore", type=int, metavar="N")
    v.set_defaults(fn=cmd_versions)
    a = ap.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
