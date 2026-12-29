#!/usr/bin/env python3
"""Timed captions for the fx7 photo example (a silent film with captions): writes assets/audio/words.json from the
script below. Each beat starts where the one before it ends (lengths in BEATS); its sentences are laid out from
0.35 s after the beat starts at 5.6 glyphs/s (0.4 s after 。？), so captions and every "@词" cue in video.json have
real times.

  python3 examples/fx7_photo/make_timing.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BEATS = [   # (beat length in s, sentences)
    (6.5, ["1961年4月12日，", "加加林第一个飞进太空，", "只用了108分钟。"]),
    (6.5, ["23天后，", "谢泼德乘自由7号升空，", "整个飞行只有15分钟。"]),
    (7.0, ["1962年，肯尼迪在莱斯大学演讲。", "左边是照片，", "右边是电脑算出的轮廓。"]),
    (7.0, ["这篇演讲里，", "有一句后来被反复引用。"]),
    (6.5, ["1969年7月16日，", "阿波罗11号离开发射台。"]),
    (8.0, ["在程序员眼里，世界就是一堆字符。", "他们登月时，飞船电脑只有2048个字的内存。"]),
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
