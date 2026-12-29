"""What differs between Windows and macOS / Linux, in one place.

Importing anything from h9 switches the first part on (h9/__init__.py): Chinese Windows reads, writes and prints in GBK,
while every file of this skill, and every tool it runs, speaks UTF-8. (Files are opened with encoding="utf-8" everywhere;
pack.py refuses code that leaves it out.)
"""
import os
import shutil
import sys
import time

from . import net


def speak_utf8():
    """print in UTF-8 (a pipe on Chinese Windows takes GBK and stops at the first ✓), also in the Python programs started from here"""
    for stream in (sys.stdout, sys.stderr):
        name = str(getattr(stream, "encoding", "") or "").lower().replace("-", "")
        if name != "utf8" and hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    os.environ.setdefault("PYTHONUTF8", "1")


def tool(name):
    """the full path of a command line tool: on Windows npx is npx.cmd, which starts only by its full name"""
    if os.name == "nt" and shutil.which(name + ".cmd"):
        return shutil.which(name + ".cmd")
    return shutil.which(name) or name


def hf(args):
    """the command line that runs the renderer with these arguments"""
    if args[0] not in ("--version", "browser"):
        net.need_browser()
    return [tool("npx"), "--yes", "hyperframes@0.8.191"] + args


PYTHON = "python" if os.name == "nt" else "python3"          # how the hints name it: Windows has no python3


def borrow(src, dst):
    """src stands at dst too: as a link where the system allows it, else (Windows without developer mode) as a copy"""
    try:
        dst.symlink_to(src)
    except OSError:
        if src.is_dir():
            shutil.copytree(src, dst)
        else:
            shutil.copy2(src, dst)


def put(path, text):
    """write a file that another build may be reading right now (both shapes of a film built side by side share its word times):
    whole under a name of its own first, then renamed, so nobody ever reads half of it"""
    part = path.with_name(f"{path.name}.{os.getpid()}.part")
    part.write_text(text, encoding="utf-8")
    for attempt in range(20):
        try:
            part.replace(path)
            return
        except PermissionError:                       # Windows, while the other one has it open
            time.sleep(0.1)
    part.replace(path)


def move(src, dst):
    """rename a folder. Windows refuses while a browser still reads a file in it, so try for two seconds"""
    for attempt in range(20):
        try:
            src.rename(dst)
            return
        except PermissionError:
            time.sleep(0.1)
    src.rename(dst)
