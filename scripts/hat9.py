#!/usr/bin/env python3
"""hat9 — 九帽动效的统一命令行。

  python3 scripts/hat9.py doctor                         检查环境（Node / HyperFrames / FFmpeg / Chrome / 字体）
  python3 scripts/hat9.py fonts [--get [风格或字体 id … | all]]   看缺哪些字体；--get 从官方仓库自动下载（不写 id：四款核心字体）
  python3 scripts/hat9.py quick "一段文案" [--aspect 9:16] [--style reel] [--voice my.wav] [--no-3d] [--out dir]
                                                         文案 → 自动分镜 → 配音 → 渲染 mp4（真 3D 用预览画质）
  python3 scripts/hat9.py plan "一段文案" --out dir [--aspect 9:16] [--style reel] [--no-3d]
                                                         只生成 video.json（自动分镜），给 AI / 人再改
  python3 scripts/hat9.py build|render <video.json> [--style s] [--aspect a] [--force]
                                                         render 自带关卡：先 brief check（P0 不渲染，--force 例外），
                                                         渲完自动出每秒 2 帧静帧板 + 自动检查，有 P0 退出码 1
  python3 scripts/hat9.py fx [name]                      列出效果 / 看一个效果的说明和参数
  python3 scripts/hat9.py styles                         列出风格
  python3 scripts/hat9.py review 成片.mp4 --video video.json   交付前自检（静帧板 + 自动检查）
  python3 scripts/hat9.py style new 我的id --from ink    从现有风格派生自己的（再 style preview / check / publish）
  python3 scripts/hat9.py pack                           打包单文件 skill + zip
  python3 scripts/hat9.py alpha <片子目录> [--beat N] [--format prores|webm|png]   透明背景片段（叠到自己的视频上）
"""
import argparse, difflib, json, os, re, shutil, subprocess, sys, wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
sys.path.insert(0, str(HERE))
PY = sys.executable
from h9 import filmfile, net  # noqa: E402
from h9.system import PYTHON, hf  # noqa: E402


def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)


# ------------------------------------------------------------------ doctor
def doctor(_):
    ok = True
    def line(name, good, hint=""):
        nonlocal ok
        ok &= bool(good)
        print(f"  {'✓' if good else '✗'} {name}" + ("" if good else f"   → {hint}"))
    print("九帽动效 · 环境检查")
    line(f"Python {sys.version.split()[0]}", sys.version_info >= (3, 9), "需要 Python 3.9+")
    node = shutil.which("node"); line(f"Node.js {sh(['node', '-v']).stdout.strip() if node else ''}", node, "安装 Node.js 22+ (https://nodejs.org)")
    line("FFmpeg", shutil.which("ffmpeg"), "macOS: brew install ffmpeg · Windows: winget install ffmpeg")
    if node:
        r = sh(hf(["--version"])); line(f"HyperFrames {r.stdout.strip()[:20]}", r.returncode == 0, "首次会自动下载；检查网络后重试")
    state, path = net.browser()
    seen = {"own": "已经在这台电脑上", "set": path, "download": "第一次渲染时自动下载（约 100 MB）", "installed": f"下载地址连不上，用电脑里的 {path}"}
    line(f"渲染用的浏览器：{seen.get(state, '没有')}", state != "none", net.NO_BROWSER)
    from h9 import fonts, packages
    lost = packages.missing()
    line("Python 包 fonttools / pillow / numpy（真 3D 的字、照片类效果、成片检查都要用）", not lost, f"缺 {'、'.join(lost)}。运行：{packages.command(lost)}")
    miss = [k for k in fonts.CORE if not fonts.find(fonts.REG[k]["file"])]
    size = sum(fonts.REG[k]["get"]["bytes"] for k in miss) / 1000000
    line("核心字体（思源黑体 / 思源宋体 / Inter / JetBrains Mono）", not miss, f"缺 {', '.join(miss)}。运行 {PYTHON} scripts/hat9.py fonts --get 自动下载（{size:.0f} MB，开源，官方仓库）")
    # every style's registered fonts: a missing one is replaced by the next font of its role, so say how many there are
    from h9 import derive
    by_font = {}
    for p in sorted((SKILL / "styles").glob("[!_]*.py")):
        try:
            st = derive.load_base(p.stem).STYLE
        except Exception:
            continue
        for fid, fname, _url in fonts.missing(st):
            by_font.setdefault((fid, fname), []).append(p.stem)
    if by_font:
        print(f"  ! 风格字体缺 {len(by_font)} 款：用到它们的风格先拿别的字体代替，字形和示例不一样")
        print(f"    看清单和大小：{PYTHON} scripts/hat9.py fonts；补一种风格：fonts --get <风格 id>；全部补齐：fonts --get all")
    else:
        print("  ✓ 所有风格的字体都找得到")
    # recommended: the caption gate and word timings depend on these two
    missing = []
    for mod, pkg, why in (("jieba", "jieba", "中文分词：字幕按词断页，渲染关卡用它查「切在词中间」的字幕"),
                          ("faster_whisper", "faster-whisper", "有录音时构建自动按录音对齐逐字时间（画面不早于口播）；没装只能按停顿粗对")):
        try:
            __import__(mod)
            print(f"  ✓ {pkg}（推荐）")
        except ImportError:
            missing.append(pkg)
            print(f"  ✗ {pkg} 未安装（推荐）：{why}")
    if missing:
        print(f"    一次装齐：{packages.command(lost + missing)}")
    for mod, pkg, why in (("whisperx", "whisperx", "更准的强制对齐，和 faster-whisper 二选一即可"),):
        try: __import__(mod); print(f"  ✓ {mod}（可选）")
        except ImportError: print(f"  · {mod} 未安装（可选：pip install {pkg}，{why}）")
    print("  · 没装对齐模型也行：scripts/align.py --backend silence 按停顿切分（也可用 --transcript 导入已有逐字时间）")
    opt = [k for k in ("noto-sans-jp", "noto-sans-kr", "noto-sans-tc") if k in fonts.REG and not fonts.find(fonts.REG[k]["file"])]
    if opt: print(f"  · 可选字体未装：{', '.join(opt)}（做日文 / 韩文 / 繁体版时用：fonts --get <字体 id>；不装也能显示，用系统字体）")
    ven = Path(__file__).resolve().parent.parent / "assets" / "vendor"
    have = all((ven / f).exists() for f in ("d3-array.min.js", "d3-geo.min.js", "topojson-client.min.js"))
    print(f"  {'✓' if have else '·'} 地图库本地副本（assets/vendor，离线也能渲染地图）" + ("" if have else "：没有时从 jsdelivr 加载"))
    print("  · 渲染时要联网加载 GSAP（许可不允许随仓库分发）；jsdelivr 连不上会自动换 npmmirror 镜像")
    print("全部就绪 ✓" if ok else "有缺项，按提示补齐后再试")


# ------------------------------------------------------------------ voice: user file > local TTS > macOS say > silent
def voice_for(text, outdir, user=None):
    a = outdir / "assets" / "audio"; a.mkdir(parents=True, exist_ok=True)
    if user:
        # your recording: the script with estimated times ("est") — the build re-times it on the recording
        dst = a / ("voice" + Path(user).suffix); shutil.copy2(user, dst)
        return dst, _estimate_words(text, a)
    r = sh([PY, str(HERE / "voice.py"), text, str(a)])                       # edge-tts (word timings)
    if r.returncode == 0 and (a / "words.json").exists(): return a / "voice.mp3", a / "words.json"
    if shutil.which("say"):                                                   # macOS built-in: re-timed on the audio by the build
        aiff = a / "voice.aiff"
        r = sh(["say", "-v", "Tingting", "-r", "210", "-o", str(aiff), text])
        if r.returncode == 0:
            wav = a / "voice.wav"; sh(["ffmpeg", "-v", "error", "-y", "-i", str(aiff), "-ar", "48000", str(wav)]); aiff.unlink(missing_ok=True)
            return wav, _estimate_words(text, a)
    return None, _estimate_words(text, a)                                    # silent: honest text-only estimate


def _estimate_words(text, a):
    """the script with estimated word times (digits read out, Latin words by syllable, pauses after punctuation),
    every entry marked "est": a voice added later always re-times the film (h9/voicesync.py)."""
    from h9 import voicesync
    words = voicesync.estimate(text.strip())
    p = a / "words.json"; p.write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8"); return p


def recorded(wav, words):
    """how long the voice speaks, in seconds: its last word when the voice came with word times, else the audio file;
    None without a voice"""
    if not wav:
        return None
    said = json.loads(words.read_text(encoding="utf-8-sig"))
    if said and not said[-1].get("est"):
        return float(said[-1]["e"])
    r = sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)])
    try:
        return float(r.stdout.strip())
    except ValueError:
        return None


def scenes_3d(v):
    """how many beats of a storyboard are real 3D scenes"""
    from h9 import autoplan
    return sum(1 for b in v["beats"] if b.get("fx") in autoplan.REAL_3D)


def quick(a):
    out = Path(a.out or f"hat9-out/{re.sub(r'[^0-9A-Za-z一-龥]', '', a.text)[:8] or 'video'}").resolve()
    out.mkdir(parents=True, exist_ok=True)
    from h9 import autoplan
    print("① 配音 …", flush=True)
    wav, words = voice_for(a.text, out, a.voice)
    v = autoplan.plan(a.text, a.aspect, seconds=recorded(wav, words), three_d=not a.no_3d)
    print(f"② 分镜：{len(autoplan.sentences(a.text))} 句 → {len(v['beats'])} 个画面，其中真 3D 场景 {scenes_3d(v)} 个")
    v["meta"]["style"] = a.style                          # so that a later `render` keeps the look
    if wav: v["meta"]["voice"] = wav.relative_to(out).as_posix()
    v["meta"]["words"] = words.relative_to(out).as_posix()
    if not wav:
        v["meta"]["duration"] = round(json.loads(words.read_text(encoding="utf-8-sig"))[-1]["e"] + v["meta"]["tail"], 2)
        print("   （没有可用的 TTS，先出静音版；加 --voice 你的录音.wav 即可带声音）")
    (out / "video.json").write_text(json.dumps(v, ensure_ascii=False, indent=1), encoding="utf-8")
    print("③ 渲染 …", flush=True)
    env = dict(os.environ)
    env.setdefault("H9_3D", "preview")                    # a first look: 4 light samples a frame, not the 16 of the final film
    mp4 = out / "renders" / f"{a.style}_{a.aspect.replace(':', 'x')}.mp4"
    before = mp4.stat().st_mtime_ns if mp4.exists() else 0
    subprocess.run([PY, str(HERE / "render.py"), str(out / "video.json"), "--styles", a.style, "--aspect", a.aspect], env=env)
    if not mp4.exists() or mp4.stat().st_mtime_ns == before:          # a film of an earlier run is not this one
        raise SystemExit("渲染没有完成，看上面的报错")
    print(f"✓ {mp4}")
    print(f"  想改哪一句：编辑 {out / 'video.json'} 后运行  {PYTHON} scripts/hat9.py render {out / 'video.json'}")
    if scenes_3d(v) and env["H9_3D"] == "preview":
        print("  真 3D 场景现在是预览画质；上面这条 render 命令出的是最终画质，会慢几倍")


def cmd_plan(a):
    out = Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True)
    from h9 import autoplan
    v = autoplan.plan(a.text, a.aspect, three_d=not a.no_3d)
    v["meta"]["style"] = a.style or ("reel" if a.aspect == "9:16" else "press")          # build and render take the look from here
    v["meta"]["script"] = a.text.strip()                # "@词" needs word times: estimated from the script until a voice is set
    (out / "video.json").write_text(json.dumps(v, ensure_ascii=False, indent=1), encoding="utf-8")
    print(out / "video.json")
    print("  还没有录音：时间按字数估，渲染出来是静音版。有录音就写进 meta.voice 再构建，画面会按录音重新对时。")


def effect_card(name):
    """the recipe card of an effect or a transition (references/effects/<name>.md) without its preview pictures; "" = none"""
    path = SKILL / "references" / "effects" / f"{name}.md"
    if not path.exists():
        return ""
    rows = []
    for row in path.read_text(encoding="utf-8").splitlines():
        if row.startswith("<img"):
            continue
        if not row.strip() and rows and not rows[-1].strip():
            continue                                  # one blank line is enough where the pictures were
        rows.append(row.replace("\\|", "|"))          # escaped only for the tables on GitHub
    return "\n".join(rows).strip()


def effect_groups():
    """{effect or transition: its category in the gallery}"""
    path = SKILL / "gallery" / "effects.json"
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    groups = {}
    for entry in data.get("effects", []):
        groups[entry["id"]] = entry.get("cat") or "其他"
    for entry in data.get("transitions", []):
        groups[entry["id"]] = "转场"
    return groups


def effect_line(name, text):
    """(category of the card, "name  Chinese title — the sentences it fits") from a recipe card"""
    title = ""
    group = "其他"
    fits = ""
    for row in text.splitlines():
        if row.startswith("# ") and "·" in row and not title:
            title = row.split("·", 1)[1].split("(")[0].split("（")[0].strip()
        if row.startswith("| 类别 |"):
            group = row.split("|")[2].strip()
        if row.startswith("| 适合的句子 |"):
            fits = row.split("|")[2].strip()
    if group.startswith("转场"):
        group = "转场"
    if len(fits) > 46:
        fits = fits[:45] + "…"
    return group, f"  {name:<18} {title} — {fits}" if fits else f"  {name:<18} {title}"


def fx(a):
    """no name: every effect and transition by category; a name: its recipe card; any other word: the effects whose card
    has it in its title or its sentences"""
    names = sorted(p.stem for p in (SKILL / "references" / "effects").glob("[!_]*.md"))
    if a.name:
        text = effect_card(a.name)
        if not text:
            from h9 import aefx
            f = aefx.FX.get(a.name)
            text = (f.__doc__ or "").strip() if f else ""
        if text:
            print(text)
            return
    known = effect_groups()
    groups = {}
    for name in names:
        group, line = effect_line(name, effect_card(name))
        if a.name and a.name not in line:
            continue
        groups.setdefault(known.get(name, group), []).append(line)
    if a.name and not groups:
        near = difflib.get_close_matches(a.name, names, 3, 0.6)
        print(f"没有 {a.name}" + (f"，是不是要找 {' / '.join(near)}？" if near else "。不带名字运行 fx 可以列出全部效果"))
        return
    for group in sorted(groups, key=lambda g: (g == "转场", -len(groups[g]))):
        print(f"{group}（{len(groups[group])}）")
        print("\n".join(groups[group]))
    if not a.name:
        print(f"看一个效果的说明、参数和可以直接复制的写法：{PYTHON} scripts/hat9.py fx 名字；按意思找：fx 价格")


def styles(_):
    import importlib.util
    for p in sorted((SKILL / "styles").glob("[!_]*.py")):
        spec = importlib.util.spec_from_file_location(p.stem, p); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        st = m.STYLE
        base = getattr(m, "BASE", None) or getattr(m, "FORKED_FROM", None)
        print(f"  {p.stem:<10} {st.get('name', ''):<8} {f'（自定义，底稿 {base}）' if base else ' · '.join(st.get('benchmarks', [])[:3])}")


def raise_code(rc):
    if rc: raise SystemExit(rc)


def cmd_build(a):
    cmd = [PY, str(HERE / "build.py"), a.video]
    if a.style:
        cmd += ["--style", a.style]
    if a.aspect:
        cmd += ["--aspect", a.aspect]
    raise_code(subprocess.run(cmd).returncode)


def cmd_render(a):
    """render through the quality gate: brief check first (P0 → no render unless --force), review after."""
    cmd = [PY, str(HERE / "render.py"), a.video, "--gate"]
    if a.style:
        cmd += ["--styles", a.style]
    else:
        style = filmfile.read(a.video).get("meta", {}).get("style")
        if not style:
            style = "press"          # one film, one style: never fall through to rendering every style
            print("没有写 meta.style，用 press 财经刊渲染（换风格：--style <id>，见 references/styles.md）")
        cmd += ["--styles", style]
    if a.aspect:
        cmd += ["--aspect", a.aspect]
    if a.preview:
        cmd.append("--preview")
    if a.force:
        cmd.append("--force")
    raise_code(subprocess.run(cmd).returncode)


PASS = {"brief": "brief.py", "stills": "stills.py", "sample": "sample.py", "montage": "montage.py",
        "review": "review.py", "refs": "ref_board.py", "style": "style_kit.py", "fonts": "font_get.py"}


STUDIO = ("studio", "notes", "snap", "versions")     # review page, markers, checkpoints: scripts/studio.py
ALPHA = "alpha"                                       # transparent clips for editors: scripts/alpha.py


def main():
    if len(sys.argv) > 1 and sys.argv[1] == ALPHA:
        raise_code(subprocess.run([PY, str(HERE / "alpha.py")] + sys.argv[2:]).returncode)
        return
    if len(sys.argv) > 1 and sys.argv[1] in STUDIO:
        raise_code(subprocess.run([PY, str(HERE / "studio.py")] + sys.argv[1:]).returncode)
        return
    # gate and style commands hand every argument (including leading --options) straight to their script
    if len(sys.argv) > 2 and sys.argv[1] in PASS:
        raise_code(subprocess.run([PY, str(HERE / PASS[sys.argv[1]])] + sys.argv[2:]).returncode)
        return
    ap = argparse.ArgumentParser(prog="hat9", description="九帽动效：文案 → 动效视频")
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("doctor").set_defaults(fn=doctor)
    q = sp.add_parser("quick"); q.add_argument("text"); q.add_argument("--aspect", default="16:9"); q.add_argument("--style", default="reel")
    q.add_argument("--voice"); q.add_argument("--out"); q.set_defaults(fn=quick)
    q.add_argument("--no-3d", action="store_true", help="分镜里不用真 3D 场景（没有显卡的机器渲染快很多）")
    p = sp.add_parser("plan"); p.add_argument("text"); p.add_argument("--aspect", default="16:9"); p.add_argument("--out", required=True); p.set_defaults(fn=cmd_plan)
    p.add_argument("--style", help="风格，写进 meta.style；不写时竖屏用 reel、横屏用 press")
    p.add_argument("--no-3d", action="store_true", help="分镜里不用真 3D 场景（没有显卡的机器渲染快很多）")
    x = sp.add_parser("build")
    x.add_argument("video")
    x.add_argument("--style")
    x.add_argument("--aspect")
    x.set_defaults(fn=cmd_build)
    x = sp.add_parser("render", help="渲染（自动关卡：先 brief check，P0 不渲染；渲完出静帧板 + 自动检查，有 P0 退出码 1）")
    x.add_argument("video")
    x.add_argument("--style")
    x.add_argument("--aspect")
    x.add_argument("--preview", action="store_true")
    x.add_argument("--force", action="store_true", help="brief check 有 P0 也先渲染出来看")
    x.set_defaults(fn=cmd_render)
    f = sp.add_parser("fx", help="列出全部效果 / 看一个效果的说明和写法 / 按一个词找效果")
    f.add_argument("name", nargs="?")
    f.set_defaults(fn=fx)
    sp.add_parser("styles").set_defaults(fn=styles)
    k = sp.add_parser("fonts", help="看缺哪些字体；--get 从官方仓库自动下载（见 scripts/font_get.py）")
    k.add_argument("rest", nargs=argparse.REMAINDER)
    k.set_defaults(fn=lambda a: raise_code(subprocess.run([PY, str(HERE / "font_get.py")] + a.rest).returncode))
    gates = [("brief", "关卡 1：需求单 new / 分镜检查 check（见 scripts/brief.py）"),
             ("stills", "关卡 2：每个 beat 一张静帧的板（见 scripts/stills.py）"),
             ("sample", "关卡 3：最难的几秒出动画小样（见 scripts/sample.py）"),
             ("montage", "快切：卡拍、自动挑好看的一段、放进成片（见 scripts/montage.py）"),
             ("review", "交付前自检：静帧板 + 自动检查 + --gate 打分关（见 scripts/review.py）"),
             ("refs", "从参考片学风格：节奏 + 参考板 + 原则表（见 scripts/ref_board.py）")]
    for name, help_text in gates:
        g = sp.add_parser(name, help=help_text)
        g.add_argument("rest", nargs=argparse.REMAINDER)
        script = "ref_board.py" if name == "refs" else f"{name}.py"
        g.set_defaults(fn=lambda a, script=script: raise_code(subprocess.run([PY, str(HERE / script)] + a.rest).returncode))
    k = sp.add_parser("style", help="自定义风格：new / preview / check / publish（见 scripts/style_kit.py）")
    k.add_argument("rest", nargs=argparse.REMAINDER)
    k.set_defaults(fn=lambda a: raise_code(subprocess.run([PY, str(HERE / "style_kit.py")] + a.rest).returncode))
    sp.add_parser("pack").set_defaults(fn=lambda a: subprocess.run([PY, str(HERE / "pack.py")]))
    for name, help_text in (("studio", "审片台：本机网页里点画面留标记、看版本、改参数（见 scripts/studio.py）"),
                            ("notes", "列出审片台的标记给 agent 读；--done 编号 关闭"),
                            ("snap", "保存一个版本：snap 片子目录 -m 说明"),
                            ("versions", "列出版本；--diff A [B] 逐拍对比；--restore N 恢复")):
        sp.add_parser(name, help=help_text).add_argument("rest", nargs=argparse.REMAINDER)
    sp.add_parser(ALPHA, help="透明背景导出：效果叠到自己的视频上（剪映 / 达芬奇；见 scripts/alpha.py）").add_argument("rest", nargs=argparse.REMAINDER)
    a = ap.parse_args(); a.fn(a)


if __name__ == "__main__":
    main()
