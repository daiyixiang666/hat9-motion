#!/usr/bin/env python3
"""Fetch the fonts the styles and the 3D letters need from their official repositories.

  python3 scripts/hat9.py fonts                      缺哪些字体、多大、什么许可
  python3 scripts/hat9.py fonts --get                下载四款核心字体（真 3D 的字、正文、数字都要用）
  python3 scripts/hat9.py fonts --get ink zine       核心字体，加上这两种风格的字体
  python3 scripts/hat9.py fonts --get lxgw-wenkai    只要这一款
  python3 scripts/hat9.py fonts --get all            所有能自动下载的

Only fonts with a "get" entry in assets/fonts.json are fetched: the licence allows it and the file is pinned to one version.
Every file is checked by size and checksum before it is used. Files are kept in ~/.cache/hat9-motion/fonts, so an update of
the skill does not remove them. Slow or blocked connection: the next address is tried by itself; H9_FONT_BASE=<address>
puts a mirror of your own first (it has to serve the files under the names in assets/fonts.json).
"""
import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from h9 import derive, fonts  # noqa: E402

RAW = "https://raw.githubusercontent.com/"
MIRRORS = ("https://cdn.jsdelivr.net/gh/", "https://fastly.jsdelivr.net/gh/")


def megabytes(size):
    if size < 1000000:
        return f"{size / 1000000:.1f} MB"
    return f"{size / 1000000:.0f} MB"


def addresses(meta):
    """every address that serves this exact file, the official one first"""
    url = meta["get"]["url"]
    out = []
    own = os.environ.get("H9_FONT_BASE")
    if own:
        out.append(own.rstrip("/") + "/" + urllib.parse.quote(meta["file"]))
    out.append(url)
    if url.startswith(RAW):
        owner, repo, ref, path = url[len(RAW):].split("/", 3)
        for mirror in MIRRORS:
            out.append(f"{mirror}{owner}/{repo}@{ref}/{path}")
    return out


def is_right(path, get):
    """the size and the checksum of the official file"""
    if path.stat().st_size != get["bytes"]:
        return False
    data = path.read_bytes()
    if "sha256" in get:
        return hashlib.sha256(data).hexdigest() == get["sha256"]
    head = f"blob {len(data)}\0".encode()
    return hashlib.sha1(head + data).hexdigest() == get["git"]


def load(url, target):
    """download one address into target; returns "" or the reason why it failed"""
    curl = shutil.which("curl")
    if curl:                       # follows the proxy settings and has the certificates of the system
        cmd = [curl, "-fsSL", "--connect-timeout", "10", "--speed-limit", "3000", "--speed-time", "20", "-o", str(target), url]
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode:
            return (r.stderr.strip().split("\n")[-1] or f"curl {r.returncode}")[:120]
        return ""
    try:
        with urllib.request.urlopen(url, timeout=30) as answer, open(target, "wb") as out:
            shutil.copyfileobj(answer, out)
    except Exception as error:
        return str(error)[:120]
    return ""


def fetch(fid):
    """bring one font to this machine; True when it is there and correct"""
    meta = fonts.REG[fid]
    get = meta["get"]
    fonts.CACHE.mkdir(parents=True, exist_ok=True)
    print(f"  ↓ {fid}（{meta['file']}，{megabytes(get['bytes'])}，{meta['license']}）", flush=True)
    for url in addresses(meta):
        handle, name = tempfile.mkstemp(dir=fonts.CACHE, suffix=".part")
        os.close(handle)
        part = Path(name)
        host = urllib.parse.urlparse(url).netloc
        try:
            reason = load(url, part)
            if not reason and not is_right(part, get):
                reason = "文件和官方的对不上，没有使用"
            if not reason:
                part.replace(fonts.CACHE / meta["file"])
                print(f"    ✓ 来自 {host}", flush=True)
                return True
            print(f"    · {host}：{reason}", flush=True)
        finally:
            part.unlink(missing_ok=True)
    print(f"    ✗ 几个地址都没有成功。可以手动下载：{meta['url']}，改名为 {meta['file']}，放进 {fonts.CACHE}")
    return False


def style_of(name):
    """the font ids of a style, or None when there is no such style"""
    if not (fonts.SKILL / "styles" / f"{name}.py").exists():
        return None
    return fonts.style_ids(derive.load_base(name).STYLE)


def wanted(names):
    """font ids for what the user wrote: nothing = the core fonts, all, a style id or a font id"""
    ids = []
    only_fonts = bool(names)
    for name in names:
        if name == "all":
            more = [fid for fid, meta in fonts.REG.items() if not meta.get("optional")]
            only_fonts = False
        elif name in fonts.REG:
            more = [name]
        else:
            more = style_of(name)
            only_fonts = False
            if more is None:
                raise SystemExit(f"没有叫「{name}」的字体或风格。字体 id 见 references/fonts.md，风格 id 见 `hat9.py styles`")
        ids += more
    if not only_fonts:
        ids = list(fonts.CORE) + ids
    out = []
    for fid in ids:
        if fid not in out:
            out.append(fid)
    return out


def show():
    """what is missing, and what to do about it"""
    lost = {}
    for path in sorted((fonts.SKILL / "styles").glob("[!_]*.py")):
        try:
            style = derive.load_base(path.stem).STYLE
        except Exception:
            continue
        for fid, _file, _url in fonts.missing(style):
            lost.setdefault(fid, []).append(path.stem)
    core = [fid for fid in fonts.CORE if not fonts.find(fonts.REG[fid]["file"])]
    if not core and not lost:
        print("字体都在，不用下载。")
        return
    for fid in core:
        lost.setdefault(fid, [])
    auto = [fid for fid in lost if "get" in fonts.REG[fid]]
    hand = [fid for fid in lost if "get" not in fonts.REG[fid]]
    order = [fid for fid in fonts.CORE if fid in auto] + [fid for fid in auto if fid not in fonts.CORE]
    for fid in order:
        meta = fonts.REG[fid]
        use = "核心" if fid in fonts.CORE else "、".join(lost[fid])
        print(f"  {fid:22} {megabytes(meta['get']['bytes']):>7}  {meta['license']:10} {use}")
    if core:
        size = sum(fonts.REG[fid]["get"]["bytes"] for fid in core)
        print(f"核心字体缺 {len(core)} 款，先补这几款：python3 scripts/hat9.py fonts --get（{megabytes(size)}）")
    if auto:
        size = sum(fonts.REG[fid]["get"]["bytes"] for fid in auto)
        print(f"全部补齐：python3 scripts/hat9.py fonts --get all（{len(auto)} 款，{megabytes(size)}）；只补一种风格：fonts --get <风格 id>")
    if hand:
        print("下面几款要自己去官网下载（许可不允许代为分发，或者官方只发压缩包）：")
        for fid in hand:
            meta = fonts.REG[fid]
            print(f"  {fid}（{meta['file']}）← {'、'.join(lost[fid])}：{meta['url']}")
        print(f"  下载后放进 {fonts.CACHE}")


def main():
    ap = argparse.ArgumentParser(prog="hat9.py fonts", description="看缺哪些字体；--get 从官方仓库下载")
    ap.add_argument("--get", nargs="*", metavar="风格或字体 id", help="不写 id 下载四款核心字体；all 下载全部")
    a = ap.parse_args()
    if a.get is None:
        show()
        return
    failed = 0
    by_hand = []
    for fid in wanted(a.get):
        meta = fonts.REG[fid]
        if fonts.find(meta["file"]):
            print(f"  ✓ {fid} 已经有了")
        elif "get" not in meta:
            by_hand.append(fid)
        elif not fetch(fid):
            failed += 1
    for fid in by_hand:
        meta = fonts.REG[fid]
        print(f"  · {fid} 要自己去官网下载：{meta['url']}，文件名 {meta['file']}，放进 {fonts.CACHE}")
    if failed:
        raise SystemExit(f"{failed} 款没有下载成功")
    print(f"好了。字体放在 {fonts.CACHE}")


if __name__ == "__main__":
    main()
