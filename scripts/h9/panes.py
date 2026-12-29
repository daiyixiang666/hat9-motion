#!/usr/bin/env python3
"""Effects beside a presenter: how large they may be shown.

  python3 scripts/h9/panes.py            check pane_fits.json: every effect in it keeps its words and pictures whole
  python3 scripts/h9/panes.py --write    measure all effects again and write the lists new (after adding effects)

A graphic beside a presenter (bubble, split, small window, card) is laid out on a whole 1920 × 1080 page and shown smaller,
so nothing is ever cut off. Two things make it larger, and which effects can take them is measured, not declared:
  follow   the effect works on a page narrower than 16:9; its page takes the shape of the free region (up to 40 % larger)
  bare     the effect keeps to the middle of its page (presenter.BARE): when no other words stand on the page, the empty
           strips above and below are left out (up to 20 % larger)
Every example film is built with a presenter, each effect on the whole page and on the smaller one; an effect passes when
nothing more of it is cut off on the smaller one. Pictures drawn on a canvas cannot be measured that way: those effects
keep the whole page, like every new effect until it is measured.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parents[1]
sys.path.insert(0, str(HERE.parent))
from h9 import presenter  # noqa: E402
LIST = HERE / "pane_fits.json"
PAGES = {"narrow": ["0-1080"], "whole": ["0-1080"], "bare": ["0-1080", "40-930"]}      # what is built, and the parts of its pages that are measured
HOST = SKILL / "assets" / "host.webm"


def absolute(value, base):
    """the same beat with its files written as whole paths, so the film can be built from another folder"""
    if isinstance(value, dict):
        return {key: absolute(one, base) for key, one in value.items()}
    if isinstance(value, list):
        return [absolute(one, base) for one in value]
    if isinstance(value, str) and 3 < len(value) < 200 and "\n" not in value:
        path = base / value
        if ("." in value and path.is_file()) or ("/" in value and path.is_dir()):
            return str(path.resolve())
    return value


def films():
    """[(name, video.json as a dict)]: every example film with effects and without a presenter of its own"""
    found = []
    for path in sorted((SKILL / "examples").glob("*/video.json")):
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        meta = data.get("meta", {})
        if meta.get("presenter") or meta.get("chapters") or path.parent.name.startswith("styled-"):
            continue
        if any(beat.get("scene") == "fx" for beat in data["beats"]):
            found.append((path.parent.name, absolute(data, path.parent)))
    return found


def build(job):
    """one film with a presenter in a small window, all its graphics on the page that is measured"""
    work, name, data, page = job
    film = json.loads(json.dumps(data))
    film["meta"]["presenter"] = {"src": str(HOST), "form": "pip", "fit": "contain"}
    said = []
    for beat in film["beats"]:
        beat.pop("presenter", None)
        if page == "bare":                                 # no line, source or topic on its pages: only the graphics
            said.append(re.sub(r"[*|。]", "", str(beat.get("line") or "这一句没有字幕")).strip() + "。")
            for key in ("line", "src", "topic"):
                beat.pop(key, None)
            if beat.get("scene") == "fx" and presenter.page_words(beat):
                beat.pop("label")
    if said and not film["meta"].get("words"):
        film["meta"]["script"] = "".join(said)            # timed captions, as with a real voice
    source = work / f"{name}_{page}.json"
    source.write_text(json.dumps(film, ensure_ascii=False), encoding="utf-8")
    env = dict(os.environ, H9_PANE_PAGE="narrow" if page == "narrow" else "whole", H9_3D="draft")
    command = [sys.executable, "-W", "ignore", str(HERE.parent / "build.py"), str(source), "--aspect", "9:16", "--out", str(work / f"{name}_{page}")]
    done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    if done.returncode:
        return f"{name} ({page}): {(done.stderr or done.stdout).strip()[-200:]}"
    return None


def measure(work, folders, page):
    """panes.cjs on these builds: {part of the page: {(film, beat): what it found}}"""
    import stress
    tools = stress.safe_tools()
    if not tools:
        raise SystemExit("panes: 找不到浏览器，先跑一次 python3 scripts/hat9.py doctor")
    out = work / "panes.json"
    env = dict(os.environ, H9_PUPPETEER=tools[0], H9_CHROME=tools[1])
    done = subprocess.run(["node", str(HERE / "panes.cjs"), str(out), ",".join(PAGES[page])] + [str(one) for one in folders], capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    if done.returncode:
        raise SystemExit("panes: " + (done.stderr or done.stdout)[-400:])
    table = {part: {} for part in PAGES[page]}
    for row in json.loads(out.read_text(encoding="utf-8-sig")):
        film = row["name"][:-len(page) - 1]
        for text in row["errors"]:
            print(f"  {row['name']}: {text}")
        for beat in row["beats"]:
            table[beat["part"]][(film, beat["i"])] = beat
    return table


def compare(small, whole):
    """{effect: True when nothing more of it is cut off on the small page}, [what is, in words]"""
    passes, notes = {}, []
    for key, one in small.items():
        if key not in whole:
            continue
        lost = one["lost"] - whole[key]["lost"]
        gone = one["gone"] - whole[key]["gone"]
        fine = lost <= 1 and not (gone >= 1 and (gone > 5 or gone > 0.04 * one["parts"]))
        name = one["fx"]
        passes[name] = passes.get(name, True) and fine and not one["drawn"]
        if not fine and not one["drawn"]:
            notes.append((name, f"{key[0]} beat {key[1]}: {lost} letters, {gone} of {one['parts']} shapes cut off {one['cut']}"))
    return passes, notes


def result():
    """{"follow": compare(…), "bare": compare(…)}"""
    work = Path(tempfile.mkdtemp(prefix="hat9_panes_"))
    try:
        jobs = [(work, name, data, page) for name, data in films() for page in PAGES]
        with ThreadPoolExecutor(3) as pool:
            failed = [text for text in pool.map(build, jobs) if text]
        for text in failed:
            print("  build failed:", text)
        tables = {}
        for page in PAGES:
            folders = [work / f"{job[1]}_{page}" for job in jobs if job[3] == page and (work / f"{job[1]}_{page}" / "timeline.json").exists()]
            tables[page] = measure(work, folders, page)
        whole = "0-1080"
        middle = tables["bare"]["40-930"]
        return {"follow": compare(tables["narrow"][whole], tables["whole"][whole]), "bare": compare(middle, tables["bare"][whole])}
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    found = result()
    if args.write:
        lists = {"about": "how large an effect may be shown beside a presenter; measured by scripts/h9/panes.py --write"}
        for key in ("follow", "bare"):
            passes = found[key][0]
            lists[key] = sorted(name for name in passes if passes[name])
            print(f"{key}: {len(lists[key])} of {len(passes)} effects")
        LIST.write_text(json.dumps(lists, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        return 0
    lists = json.loads(LIST.read_text(encoding="utf-8-sig"))
    wrong = 0
    for key in ("follow", "bare"):
        passes, notes = found[key]
        bad = [name for name in lists[key] if passes.get(name) is False]
        wrong += len(bad)
        for name, text in notes:
            if name in bad:
                print(f"FAIL {key} {name}: {text}")
        print(f"{key}: {len(lists[key]) - len(bad)} of {len(lists[key])} effects keep everything")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
