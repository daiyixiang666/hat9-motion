#!/usr/bin/env python3
"""Timed captions for the fx7 optical example (a silent film with captions): writes assets/audio/words.json from the
script below. Each beat starts where the one before it ends (lengths in BEATS); its sentences are laid out from
0.35 s after the beat starts at 5.6 glyphs/s (0.4 s after 。？), so captions and every "@词" cue in video.json have
real times.

  python3 examples/fx7_optical/make_timing.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BEATS = [   # (beat length in s, sentences)
    (6.0, ["1969年7月16日，", "阿波罗11号发射。"]),
    (6.5, ["7月20日登月那天，", "休斯敦的人都盯着屏幕。"]),
    (7.0, ["月面上这张照片，主角是谁？", "是奥尔德林，", "拍照的是阿姆斯特朗。"]),
    (6.5, ["他们从月面带回了", "21.5公斤月球样本。"]),
    (6.5, ["三个人飞过去，", "只有两个人走上月面，", "柯林斯留在轨道上。"]),
    (6.0, ["7月24日，", "三个人全部安全返回。"]),
]
PUN = "，。：、？！；"
RATE = 5.6


def main():
    words = []
    start = 0.0
    for i, (d, sents) in enumerate(BEATS):
        t = start + 0.35
        for s in sents:
            toks = [c for c in s if c.strip()]
            k = 0
            while k < len(toks):
                c = toks[k]
                if c in PUN:
                    words.append({"w": c, "s": round(t, 3), "e": round(t, 3)})
                    t += 0.4 if c in "。？！" else 0.2
                    k += 1
                    continue
                if c.isascii() and c.isalnum():
                    j = k
                    while j < len(toks) and toks[j].isascii() and (toks[j].isalnum() or toks[j] in ".%"):
                        j += 1
                    w = "".join(toks[k:j])
                    dur = 0.1 * len(w) + 0.1
                    words.append({"w": w, "s": round(t, 3), "e": round(t + dur, 3)})
                    t += dur
                    k = j
                    continue
                words.append({"w": c, "s": round(t, 3), "e": round(t + 1 / RATE, 3)})
                t += 1 / RATE
                k += 1
        end = start + d
        if t > end - 0.1:
            print(f"beat {i + 1}: script runs to {t:.2f} s, past the beat end {end:.2f} s")
        start = end
    out = HERE / "assets" / "audio"
    out.mkdir(parents=True, exist_ok=True)
    for w in words:
        w["est"] = True          # estimated from the text: a recording added later re-times the film
    (out / "words.json").write_text(json.dumps(words, ensure_ascii=False))
    print(f"{len(words)} tokens, film {start:.1f} s")


if __name__ == "__main__":
    main()
