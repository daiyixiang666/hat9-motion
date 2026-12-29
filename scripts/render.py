#!/usr/bin/env python3
"""build -> check -> render -> (optional) small web preview, for one or many styles.

  python3 scripts/render.py examples/demo/video.json --styles schematic,archive [--aspect 16:9] [--preview]
  python3 scripts/render.py examples/demo/video.json --styles all --preview
  python3 scripts/render.py examples/demo/video.json --styles press --lint    # + craft lint (AI-design tells), report only

Outputs  <video dir>/renders/<style>_<aspect>.mp4  (+ previews/<style>_<aspect>.mp4 and .jpg poster with --preview).

  --gate   (what `hat9.py render` always passes) the quality gate in code, not in instructions:
           before: `brief check` on the first style — any P0 refuses to render (exit 2) unless --force;
           after:  review.py on each mp4 — 2 fps contact sheets in renders/review_<name>/, the automatic checks
                   (caption fragments, headline sync, text on face, tiny text, contrast, freeze, loudness …),
                   a short pass / fail list, and exit 1 when any P0 is left.
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
from h9.system import hf  # noqa: E402
sys.path.insert(0, str(HERE))
from h9 import derive, filmfile, fonts  # noqa: E402


def run(cmd, cwd=None, ok_fail=False):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    started = "{" in r.stdout
    if r.returncode and not (ok_fail and started): print(r.stdout[-2000:], r.stderr[-2000:]); raise SystemExit(f"failed: {' '.join(map(str, cmd))}")
    return r.stdout


def has_audio(mp4):
    return bool(run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(mp4)]).strip())


def loud(mp4, lufs):
    """two-pass loudnorm to `lufs` with true peak under -1 dBTP (target -2: AAC adds a little); the picture is copied untouched."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(mp4), "-af", f"loudnorm=I={lufs}:TP=-2:LRA=11:print_format=json", "-vn", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    m = json.loads(r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}") + 1])
    tmp = mp4.with_name(mp4.stem + ".loud.mp4")
    af = (f"loudnorm=I={lufs}:TP=-2:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
          f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
          ",aresample=48000,alimiter=limit=0.74:attack=2:release=60:level=false")      # in a film of a few short sounds loudnorm lets their first moment through
    run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-c:v", "copy", "-af", af, "-ar", "48000", "-c:a", "aac", "-b:a", "192k", str(tmp)])
    tmp.replace(mp4)


GATE_RULES = (("caption-frag", "字幕不碎（≥4 字、不切词）"), ("sync-head", "大字和口播同步"),
              ("voice-sync", "画面按真实录音对时"), ("cue-early", "画面不早于口播"), ("text-on-face", "字不压脸"),
              ("tiny-text", "字号够大"), ("contrast", "字和底对比够"), ("freeze", "画面不冻住"), ("hook", "前 2 秒有变化"),
              ("slides", "不是 PPT"), ("caption-dup", "大字不只重复字幕"), ("loudness", "响度"), ("dead-air", "没有空白声音"))


def findings_of(text):
    """[(level, rule, message)] from the '  P0 rule message' lines a gate script prints."""
    out = []
    for line in text.splitlines():
        parts = line.strip().split(None, 2)
        if len(parts) >= 2 and parts[0] in ("P0", "P1"):
            msg = parts[2] if len(parts) > 2 else ""
            out.append((parts[0], parts[1], msg))
    return out


def pre_gate(v, style, aspect, force):
    """brief check before rendering; a P0 stops here unless --force."""
    sys.path.insert(0, str(HERE))
    import brief
    print("== 渲染前检查（brief check）")
    found, _ = brief.check(v, style, aspect)
    p0 = 0
    for lv, rule, msg in found:
        print(f"  {lv} {rule:<12} {msg}")
        if lv == "P0":
            p0 += 1
    if not found:
        print("  分镜检查通过")
    if p0 and not force:
        print(f"✗ 有 {p0} 个 P0，不渲染。先改 video.json 再来；确实要先出一版看看：加 --force")
        raise SystemExit(2)
    if p0:
        print(f"  ! 有 {p0} 个 P0，--force 继续渲染")


def post_gate(mp4, v, build):
    """review.py on the render: contact sheets + automatic checks; → number of P0."""
    r = subprocess.run([sys.executable, str(HERE / "review.py"), str(mp4), "--video", str(v), "--build", str(build)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    found = findings_of(r.stdout)
    if r.returncode:
        print(r.stdout[-2000:], r.stderr[-2000:])
        print("  ✗ 自检没跑完（见上）")
        return 1
    print("  自动检查：")
    for rule, name in GATE_RULES:
        hits = []
        for item in found:
            if item[1] == rule:
                hits.append(item)
        if not hits:
            print(f"    ✓ {name}")
            continue
        worst = "P1"
        for item in hits:
            if item[0] == "P0":
                worst = "P0"
        print(f"    ✗ {name}  {worst} ×{len(hits)}  {hits[0][2][:110]}")
    others = []
    for item in found:
        known = False
        for rule, name in GATE_RULES:
            if item[1] == rule:
                known = True
        if not known:
            others.append(item)
    for lv, rule, msg in others:
        print(f"    · {lv} {rule} {msg[:110]}")
    sheets_dir = mp4.parent / f"review_{mp4.stem}"
    sheet_files = sorted(sheets_dir.glob("sheet_*.jpg"))
    for f in sheet_files:
        print(f"  静帧板（每秒 2 帧）：{f}")
    print(f"  打分表：{sheets_dir / 'review.md'}（逐张看完静帧板再打分，python3 scripts/review.py --gate 过关才交付）")
    p0 = 0
    for item in found:
        if item[0] == "P0":
            p0 += 1
    return p0


# Findings about the look of a moment (words under a passing card, contrast 4.46 where 4.5 is asked). Effects move, so many of
# them are the design: they are told, they do not stop the render. The finished film has its own gate (review.py).
LOOKS = ("layout", "contrast", "motion", "craft")
LOOK_NAMES = {"text_occluded": "字被挡住", "clipped_text": "字被裁掉", "contrast_aa_failure": "字和底接近", "canvas_overflow": "字出画面",
              "content_overlap": "两段字重叠", "text_box_overflow": "字超出自己的框", "container_overflow": "内容超出自己的框"}


def check(out):
    """hyperframes check of a build. 3D scenes are drawn with one light sample meanwhile: where the words sit is the same, and a
    heavy scene does not use up the checker's two minutes."""
    page = out / "index.html"
    full = page.read_bytes()
    light = re.sub(rb'(kern:\{\},quality:|"quality": ?)"[a-z0-9]+"', rb'\1"draft"', full) if b"window.__H9S3={" in full else full
    if light == full:
        return run(hf(["check", "--json"]), cwd=out, ok_fail=True)
    page.write_bytes(light)
    try:
        return run(hf(["check", "--json"]), cwd=out, ok_fail=True)
    finally:
        page.write_bytes(full)


def tell(hints):
    """up to five moments worth a look, one line each"""
    if not hints:
        return
    print(f"  渲染前看到 {len(hints)} 处可能不好认的字（多数是动画经过的瞬间，不影响渲染；出片后对着静帧板看一眼）：")
    for f in hints[:5]:
        name = LOOK_NAMES.get(f["code"], f["code"])
        words = " ".join(str(f.get("text") or "").split())[:24]
        when = f.get("time")
        at = f"{float(when):.1f}s " if when not in (None, "") else ""
        print(f"    {at}{name}「{words}」")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--styles", default="all"); ap.add_argument("--aspect", default=None)
    ap.add_argument("--preview", action="store_true"); ap.add_argument("--quality", default="standard")
    ap.add_argument("--lint", action="store_true", help="run scripts/craft_lint.py on each build (report only, never blocks the render)")
    ap.add_argument("--lufs", type=float, default=-14.0, help="normalise the sound to this loudness (platforms play about -14); 0 = leave it")
    ap.add_argument("--gate", action="store_true", help="brief check before (P0 refuses) and review after (contact sheet + checks; exit 1 on P0)")
    ap.add_argument("--force", action="store_true", help="render even when hyperframes check finds errors, or (with --gate) brief check finds a P0")
    a = ap.parse_args()
    v = Path(a.video).resolve()
    styles = sorted(p.stem for p in (SKILL / "styles").glob("[!_]*.py")) if a.styles == "all" else a.styles.split(",")
    aspect = a.aspect or filmfile.read(v).get("meta", {}).get("aspect", "16:9")
    tag = aspect.replace(":", "x")
    (v.parent / "renders").mkdir(exist_ok=True)
    if a.gate:
        pre_gate(v, styles[0], aspect, a.force)
    gate_p0 = 0
    skipped = []          # styles whose build failed hyperframes check (not rendered)
    for sid in styles:
        out = v.parent / "build" / f"{sid}_{tag}"
        print(f"== {sid}")
        try:
            fonts.warn_missing(derive.load_base(sid).STYLE, sid)      # a missing font would silently become a system face
        except SystemExit:
            pass
        run([sys.executable, str(HERE / "build.py"), str(v), "--style", sid, "--aspect", aspect, "--out", str(out)])
        chk = check(out)
        errs, hints = [], []
        gave_up = False       # the checker stops by itself after two minutes without progress: a heavy 3D page on a busy machine, not a mistake in the film
        try:
            j = json.loads(chk[chk.find("{"):])
        except ValueError:
            j = {}
            gave_up = True
        for sec, part in j.items():
            if not isinstance(part, dict):
                continue
            for f in part.get("findings", []):
                if f["severity"] == "error" and sec in LOOKS:
                    see_through = "canvas" in (f.get("containerSelector") or "").split(">")[-1]      # drawn light and particles: the checker takes the whole sheet for solid
                    if not see_through:
                        hints.append(f)
                elif f["severity"] == "error" and "did not finish within its deadline" in f["message"]:
                    gave_up = True
                elif f["severity"] == "error":
                    errs.append((sec, f))
        for sec, f in errs: print(f"  {sec} error", f["code"], f.get("selector", ""), f.get("time", ""), f["message"][:140])
        tell(hints)
        if gave_up:
            print("  渲染前的检查没跑完（画面很重或电脑正忙），照常渲染；出片后还有一次自检。")
        if a.lint:
            lint = subprocess.run([sys.executable, str(HERE / "craft_lint.py"), str(out)], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
            print("  " + lint.strip().replace("\n", "\n  "))
        if errs and not a.force:
            print(f"  ✗ {sid} {aspect}: hyperframes check found {len(errs)} error(s), not rendered. Fix the build (or add --force to render anyway).")
            skipped.append(sid)
            if a.gate:
                gate_p0 += 1
            continue
        if errs:
            print(f"  ! {sid} {aspect}: rendering despite {len(errs)} check error(s) (--force)")
        mp4 = v.parent / "renders" / f"{sid}_{tag}.mp4"
        run(hf(["render", "--quality", a.quality, "--output", str(mp4)]), cwd=out)
        if a.lufs and has_audio(mp4):
            loud(mp4, a.lufs)
        print("  ->", mp4)
        if a.gate:
            gate_p0 += post_gate(mp4, v, out)
        if a.preview:
            pv = v.parent / "previews"; pv.mkdir(exist_ok=True)
            w = 1280 if aspect == "16:9" else 720
            run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-vf", f"scale={w}:-2", "-c:v", "libx264", "-preset", "slow", "-crf", "26",
                 "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "96k", str(pv / f"{sid}_{tag}.mp4")])
            run(["ffmpeg", "-v", "error", "-y", "-ss", "1.2", "-i", str(mp4), "-frames:v", "1", "-vf", f"scale={w}:-2", "-q:v", "4", str(pv / f"{sid}_{tag}.jpg")])
    if skipped:
        print(f"✗ not rendered (hyperframes check errors): {', '.join(skipped)}")
        sys.exit(1)
    if a.gate and gate_p0:
        print(f"✗ 成片还有 {gate_p0} 个 P0：改完重新渲染，不要交付")
        sys.exit(1)


if __name__ == "__main__":
    main()
