#!/usr/bin/env python3
"""Timed captions for the fx8 data example (a silent film): writes assets/audio/words.json from the script below.
Each beat starts where the one before it ends (lengths in BEATS); its sentences are laid out from 0.35 s after the
beat starts at 5.6 glyphs/s (0.4 s after 。？：, 0.2 s after ，、), so every "@词" cue and every word-timed effect in
video.json has real times.

  python3 examples/fx8_data/make_timing.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BEATS = [   # (beat length in s, sentences) — must match the `line` of each beat in video.json
    (7.8, ["2025年，", "广东GDP14.58万亿，", "江苏紧跟着，14.24万亿。"]),
    (8.0, ["一个点是一万人，", "2025年末一共140489个。", "60岁以上的，占23%。"]),
    (7.6, ["1963年出生了2959万人，", "2025年，只有792万。"]),
    (7.2, ["太阳能一年的发电量，", "已经超过了风电，", "是水电的八成。"]),
    (7.0, ["把全年的电切成一根岩芯，", "火电还是占了快六成。"]),
    (6.8, ["2025年，", "中国卖到美国的货，", "一共3.01万亿元。"]),
    (8.0, ["人类挖出来的全部黄金，", "22.4万吨，", "堆起来只是一个22.6米的方块。"]),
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
                    t += 0.4 if c in "。？！：" else 0.2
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
