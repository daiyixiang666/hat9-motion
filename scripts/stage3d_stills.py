#!/usr/bin/env python3
"""Look at a stage3d scene without building a film: one page load, as many stills as you like.

  python3 scripts/stage3d_stills.py scene.js --text "玻璃" --style reel --aspect 9:16 --at 0.4,1.2,2.5 --d 4 --out /tmp/look
  python3 scripts/stage3d_stills.py shots.json --out /tmp/look

scene.js   = the js= body given to stage3d.scene (see references/stage3d.md)
shots.json = [{"name", "js": "file.js" or source, "cfg", "text", "style", "aspect", "d", "at": [seconds], "cues", "images", "video",
               "quality", "transparent", "size": [w, h]}, …]; anything missing is taken from the command line
Prints the graphics card, the time per frame and every console message; writes <name>_<seconds>.png in full size.
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build  # noqa: E402
from h9 import core, net, stage3d  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source")
    ap.add_argument("--out", required=True)
    ap.add_argument("--text", default="")
    ap.add_argument("--cfg", default="{}")
    ap.add_argument("--cues", default="{}")
    ap.add_argument("--style", default="reel")
    ap.add_argument("--aspect", default="9:16")
    ap.add_argument("--at", default="1.0")
    ap.add_argument("--d", type=float, default=4.0)
    ap.add_argument("--quality", default="still")
    ap.add_argument("--only", default="", help="names to shoot, comma separated")
    ap.add_argument("--times", action="store_true", help="also time every frame three times and print the median")
    a = ap.parse_args()

    src = Path(a.source)
    base = {"text": a.text, "cfg": json.loads(a.cfg), "cues": json.loads(a.cues), "style": a.style, "aspect": a.aspect, "d": a.d,
            "at": [float(x) for x in a.at.split(",")], "quality": a.quality}
    if src.suffix == ".json":
        shots = [{**base, **s} for s in json.loads(src.read_text(encoding="utf-8-sig"))]
    else:
        shots = [{**base, "name": src.stem, "js": src.name}]
    if a.only:
        shots = [s for s in shots if s["name"] in a.only.split(",")]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="stage3d-"))
    styles, root, plan, t = {}, None, [], 0.0
    for i, s in enumerate(shots):
        if s["style"] not in styles:
            styles[s["style"]] = build.load_style(s["style"])
        X = core.Ctx({"meta": {}, "beats": []}, styles[s["style"]], work, src.parent, aspect=s["aspect"])
        X.extra_head = X.extra_body = ""
        if s.get("size"):
            X.W, X.H = s["size"]
            X.portrait = X.H > X.W
        if root is None:
            root = X
            stage3d.setup(X)
        else:
            X._stage3d = root._stage3d
        js = s["js"]
        if len(js) < 200 and js.endswith(".js"):
            js = (src.parent / js).read_text(encoding="utf-8")
        cid = f"s{i}"
        stage3d.scene(X, cid, t, s["d"], js, cfg=s["cfg"], text=s["text"], cues=s["cues"], images=s.get("images"), video=s.get("video"),
                      transparent=s.get("transparent", False), quality=s["quality"], font=s.get("font"))
        if X is not root:
            root.extra_body += X.extra_body
            root.els += X.els
        for at in s["at"]:
            plan.append({"cid": cid, "t": t + float(at), "w": X.W, "h": X.H, "file": str(out / f"{s['name']}_{float(at):.2f}.png"), "alpha": bool(s.get("transparent"))})
        t += s["d"] + 5
    W = max(p["w"] for p in plan)
    H = max(p["h"] for p in plan)
    tok = "".join(f"--{k}:{v};" for k, v in styles[shots[0]["style"]]["tokens"].items())
    html = f"""<!doctype html><html><head><meta charset="utf-8">{root.extra_head}<style>:root{{{tok}}} html,body{{margin:0;background:transparent}} .clip{{position:absolute;left:0;top:0;display:none}} .stage{{position:absolute;inset:0}}
{root.css_parts['stage3d']}</style></head><body>{''.join(root.els)}<script>window.__T=-99;window.__h9tl={{time:()=>window.__T}};</script>{root.extra_body}</body></html>"""
    (work / "index.html").write_text(net.page(html), encoding="utf-8")
    (work / "plan.json").write_text(json.dumps({"W": W, "H": H, "shots": plan, "times": a.times}), encoding="utf-8")
    r = subprocess.run(["node", str(HERE / "stage3d_stills.mjs"), str(work)])
    raise SystemExit(r.returncode)


if __name__ == "__main__":
    main()
