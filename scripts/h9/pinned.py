"""Browser libraries with a fixed version, served from the build folder instead of a CDN.

    path = pinned.place(X.out, "three")      # "assets/vendor/three.module.js", or None: the page then loads it from its address

A render that waits for a stalled CDN connection never ends. So each file is fetched once, at build time, with a time limit,
checked against the size and SHA-256 below, kept in a per-user cache and copied byte for byte (licence header included).
Nothing is stored in the repository. To add a library, add one line to FILES.
"""
import hashlib
import os
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

# name: (address, size in bytes, SHA-256); size and hash as published by data.jsdelivr.com for this version
FILES = {
    "three": ("https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js", 1272972, "76dea8151bc9352aef3528b4262e249b2604f62543828328db978d060d61a495"),
}
FETCH = False                    # False: use a file that is already in the cache, but never fetch one
LIMIT = 20                       # seconds for one file, all in all
PAUSE = 600                      # after a failed fetch, do not try again for so many seconds
CACHE = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "hat9-motion"


def _good(data, size, sha):
    return len(data) == size and hashlib.sha256(data).hexdigest() == sha


def _fetch(url, size):
    """the bytes behind url, or an exception; a thread, because a stalled name lookup ignores every socket timeout."""
    result = {}

    def work():
        try:
            with urllib.request.urlopen(url, timeout=LIMIT) as answer:
                result["data"] = answer.read(size + 1)
        except Exception as error:
            result["error"] = error

    thread = threading.Thread(target=work, daemon=True)
    thread.start()
    thread.join(LIMIT)
    if "error" in result:
        raise result["error"]
    if "data" not in result:
        raise TimeoutError
    return result["data"]


def _reason(error):
    """the plain words for a failed fetch."""
    if isinstance(error, urllib.error.HTTPError):
        return f"服务器回答 {error.code}"
    if isinstance(error, TimeoutError) or isinstance(getattr(error, "reason", None), TimeoutError):
        return f"{LIMIT} 秒内没有下载完"
    if isinstance(error, urllib.error.URLError):
        return "连不上服务器"
    if isinstance(error, ValueError):
        return str(error)
    return f"出错：{type(error).__name__}"


def _cached(name):
    """(path in the cache, None), or (None, why not); why is "" when nothing was tried."""
    url, size, sha = FILES[name]
    path = CACHE / f"{sha[:12]}-{url.rsplit('/', 1)[1]}"
    if path.exists() and _good(path.read_bytes(), size, sha):
        return path, None
    if not FETCH:
        return None, ""
    failed = path.with_suffix(".failed")
    if failed.exists() and time.time() - failed.stat().st_mtime < PAUSE:
        return None, "几分钟前刚失败过，先不重试"
    try:
        CACHE.mkdir(parents=True, exist_ok=True)
        data = _fetch(url, size)
        if not _good(data, size, sha):
            raise ValueError("下载到的文件和固定版本不一致")
        part = path.with_suffix(f".{os.getpid()}.part")
        part.write_bytes(data)
        part.replace(path)                                 # several builds at once: the last one wins, all are the same bytes
        failed.unlink(missing_ok=True)
        return path, None
    except Exception as error:
        try:
            failed.touch()
        except OSError:
            pass
        return None, _reason(error)


def place(out, name):
    """copy the library into the build folder → its path for the page, or None after one plain line that says why."""
    path, why = _cached(name)
    if path is None:
        if why:
            print(f"没能把 {name} 存到本机（{why}），这次仍由页面从 {FILES[name][0].split('/')[2]} 加载，渲染时需要联网。")
        return None
    target = Path(out) / "assets" / "vendor" / FILES[name][0].rsplit("/", 1)[1]
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(path.read_bytes())
    return target.relative_to(out).as_posix()
