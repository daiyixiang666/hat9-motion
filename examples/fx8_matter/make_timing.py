#!/usr/bin/env python3
"""Timed captions for the fx8 matter example (a silent film): writes assets/audio/words.json from the script below.
Each beat starts where the one before it ends (lengths in BEATS); its sentences are laid out from 0.35 s after the
beat starts at 5.6 glyphs/s (0.4 s after 。？：, 0.2 s after ，、), so every "@词" cue and every word-timed effect in
video.json has real times.

  python3 examples/fx8_matter/make_timing.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BEATS = [   # (beat length in s, sentences) — must match the `line` of each beat in video.json
    (7.0, ["水银，", "是唯一一种常温常压下呈液态的金属元素。"]),
    (7.5, ["海獭每平方厘米最多有15万根毛，", "是所有动物里最密的。"]),
    (7.8, ["四年以上的老冰，", "1988年占北极海冰的26%，", "2013年只剩7%。"]),
    (7.5, ["1910年12月，", "巴黎车展亮起两根12米长的霓虹灯管。"]),
    (7.8, ["三块2×4的积木，", "一共有1560种拼法。", "六块，超过9亿种。"]),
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
