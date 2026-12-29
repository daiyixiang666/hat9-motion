"""A missing Python package ends in one plain sentence with the command that installs it, instead of a traceback.

Importing anything from h9 switches this on (h9/__init__.py). Nothing is installed by itself.
"""
import importlib.util
import sys
import sysconfig
from pathlib import Path

NEEDED = {"fontTools": "fonttools", "PIL": "pillow", "numpy": "numpy"}      # import name -> pip name; `hat9.py doctor` asks for these
SPECIAL = {"fitz": "pymupdf", "openpyxl": "openpyxl", "cv2": "opencv-python-headless", "faster_whisper": "faster-whisper",
           "whisperx": "whisperx", "edge_tts": "edge-tts", "jieba": "jieba"}      # one feature each


def missing():
    """the pip names of the needed packages this Python does not have"""
    out = []
    for name in NEEDED:
        if importlib.util.find_spec(name) is None:
            out.append(NEEDED[name])
    return out


def managed():
    """True for the Python of Homebrew or of a Linux system, where a plain `pip install` is refused. The packages then go
    into the user's own folder, beside the ones the system looks after."""
    if sys.prefix != sys.base_prefix:               # a virtual environment takes them as usual
        return False
    return (Path(sysconfig.get_path("stdlib")) / "EXTERNALLY-MANAGED").exists()


def command(names):
    """the line that installs them for the Python that is running"""
    flags = "--user --break-system-packages " if managed() else ""
    return f'"{sys.executable}" -m pip install {flags}' + " ".join(names)


def _hook(kind, error, trace):
    name = (getattr(error, "name", None) or "").split(".")[0]
    if not issubclass(kind, ModuleNotFoundError) or name not in {**NEEDED, **SPECIAL}:
        _before(kind, error, trace)
        return
    names = missing() if name in NEEDED else [SPECIAL[name]]
    print(f"缺 Python 包 {'、'.join(names)}。运行：{command(names)}", file=sys.stderr)


_before = sys.excepthook
sys.excepthook = _hook
