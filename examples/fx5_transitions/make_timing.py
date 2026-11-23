#!/usr/bin/env python3
"""Timed captions for the fx5 transitions example: the fx4 film's script (examples/fx4/make_timing.py), with the
opening line dated ("0.20版有188个效果") so it stays true as the library grows. Writes assets/audio/words.json.

  python3 examples/fx5_transitions/make_timing.py
"""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("fx4_timing", HERE.parent / "fx4" / "make_timing.py")
fx4 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fx4)
fx4.HERE = HERE
fx4.BEATS[0] = (5.0, ["0.20版有188个效果。", "外加17种转场。"])

if __name__ == "__main__":
    fx4.main()
