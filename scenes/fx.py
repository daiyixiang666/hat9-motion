"""fx — one effect from the AE 动效库 (scripts/h9/aefx.py) as a beat: {"scene": "fx", "fx": "pop", "text": "...", ...}"""
from h9 import aefx, needs


def build(b, X, t, d, cid):
    draw = aefx.effect(b["fx"])
    needs.check(b, X.cue_beat)
    draw(X, cid, t, d, b)
