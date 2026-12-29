"""What a film needs from the internet, and what stands in where an address cannot be reached (many networks in mainland China).

  page(html)      while it renders, a page loads GSAP, three.js and d3 from cdn.jsdelivr.net (GSAP's licence does not let the
                  repository carry a copy). When that address does not answer, the build writes a public mirror into the page.
  browser()       the renderer fetches its own browser from storage.googleapis.com on its first run. When that address does not
                  answer, the renderer is told to use the Chrome or Edge that is installed.

An address is asked for its headers only, and the answer is remembered for a while (~/.cache/hat9-motion/net.json).
"""
import json
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

CDN = "https://cdn.jsdelivr.net/npm/"
CDN_TEST = CDN + "gsap@3.14.2/dist/gsap.min.js"
MIRROR_TEST = "https://registry.npmmirror.com/gsap/3.14.2/files/dist/gsap.min.js"
BROWSER_TEST = "https://storage.googleapis.com/chrome-for-testing-public/"
LIMIT = 5                        # seconds for one address, all in all
KEEP = {True: 6 * 3600, False: 1800}        # how long an answer holds, in seconds
_told = []                       # what this run has said already
NOTES = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "hat9-motion" / "net.json"


def _ask(url, proxies):
    """True when the address sends any answer; a thread, because a stalled name lookup ignores every time limit"""
    result = []

    def work():
        opener = urllib.request.build_opener(urllib.request.ProxyHandler(proxies))
        try:
            opener.open(urllib.request.Request(url, method="HEAD"), timeout=LIMIT).close()
            result.append(True)
        except urllib.error.HTTPError:
            result.append(True)               # refused, but reached
        except Exception:
            result.append(False)

    thread = threading.Thread(target=work, daemon=True)
    thread.start()
    thread.join(LIMIT)
    return bool(result and result[0])


def _notes():
    try:
        return json.loads(NOTES.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def answers(url, proxies=None):
    """can this address be reached from here? proxies: None = the system's, else the ones to use"""
    known = _notes().get(url)
    if known and 0 <= time.time() - known["at"] < KEEP[known["ok"]]:
        return known["ok"]
    ok = _ask(url, urllib.request.getproxies() if proxies is None else proxies)
    notes = _notes()
    notes[url] = {"ok": ok, "at": int(time.time())}
    try:
        NOTES.parent.mkdir(parents=True, exist_ok=True)
        NOTES.write_text(json.dumps(notes, indent=1), encoding="utf-8")
    except OSError:
        pass
    return ok


def _mirror(match):
    name, version, path = match.groups()
    if name == "topojson-client":                  # the mirror does not serve this one
        return f"https://fastly.jsdelivr.net/npm/{name}@{version}/{path}"
    return f"https://registry.npmmirror.com/{name}/{version}/files/{path}"


def page(html):
    """the page with addresses that can be reached from here"""
    if CDN not in html or answers(CDN_TEST) or not answers(MIRROR_TEST):
        return html
    if "mirror" not in _told:
        _told.append("mirror")
        print("连不上 cdn.jsdelivr.net：页面改从 npmmirror 镜像加载 GSAP / three.js")
    return re.sub(re.escape(CDN) + r"([a-z0-9-]+)@([0-9.]+)/([\w./-]*)", _mirror, html)


# ------------------------------------------------------------------ the browser that renders
def own_browser():
    """the renderer's own browser when it is on this machine, else None"""
    folder = Path.home() / ".cache" / "hyperframes" / "chrome" / "chrome-headless-shell"
    for name in ("chrome-headless-shell", "chrome-headless-shell.exe"):
        for file in folder.glob(f"*/*/{name}"):
            return file
    return None


def installed_browser():
    """an installed Chrome or Edge, else None"""
    files = []
    if sys.platform == "darwin":
        for name in ("Google Chrome", "Microsoft Edge", "Chromium"):
            files.append(Path("/Applications") / f"{name}.app" / "Contents" / "MacOS" / name)
    elif os.name == "nt":
        for key in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
            folder = os.environ.get(key)
            if folder:
                files.append(Path(folder) / "Google" / "Chrome" / "Application" / "chrome.exe")
        for key in ("ProgramFiles(x86)", "ProgramFiles"):
            folder = os.environ.get(key)
            if folder:
                files.append(Path(folder) / "Microsoft" / "Edge" / "Application" / "msedge.exe")
    else:
        for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge"):
            files.append(Path("/usr/bin") / name)
    for file in files:
        if file.exists():
            return file
    return None


def browser():
    """→ (state, path): "set" by the user, the renderer's "own", "download" (it will fetch it), "installed", or "none" """
    chosen = os.environ.get("HYPERFRAMES_BROWSER_PATH")
    if chosen:
        return "set", chosen
    if own_browser():
        return "own", str(own_browser())
    # the renderer's download goes through a proxy only when the environment names one
    if answers(BROWSER_TEST, urllib.request.getproxies_environment()):
        return "download", ""
    if installed_browser():
        return "installed", str(installed_browser())
    return "none", ""


NO_BROWSER = "渲染要用一个浏览器：下载地址 storage.googleapis.com 连不上，电脑里也没有 Chrome 或 Edge。装一个 Chrome 或 Edge，再运行一次"


def need_browser():
    """before the renderer starts: see to it that it has a browser"""
    if "browser" in _told:
        return
    _told.append("browser")
    state, path = browser()
    if state == "installed":
        os.environ["HYPERFRAMES_BROWSER_PATH"] = path              # programs started from here use it too
        print(f"渲染器自带的浏览器下载不了（连不上 storage.googleapis.com），用电脑里的：{path}", flush=True)
    elif state == "download":
        print("第一次渲染：渲染器先下载自己的浏览器（约 100 MB，只下载一次）", flush=True)
    elif state == "none":
        raise SystemExit(NO_BROWSER)
