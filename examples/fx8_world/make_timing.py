#!/usr/bin/env python3
"""Timed captions for the fx8 world example (a silent film with captions): writes assets/audio/words.json from the
script below. Each beat starts where the one before it ends (lengths in BEATS); its sentences are laid out from
0.35 s after the beat starts at 5.6 glyphs/s (0.4 s after 。？), a pair (second, sentence) starts at that second; so captions and every "@词" cue in video.json have
real times.

  python3 examples/fx8_world/make_timing.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BEATS = [   # (beat length in s, sentences)
    (5.6, ["1962年9月12日，", "总统说，", "我们选择登月。"]),
    (5.0, ["把3个人送上去，", "背后有多少人？", "40万人。"]),
    (7.8, ["工厂造出36层楼高的火箭。", "7月20日，走出那一小步，", "约6.5亿人守在电视机前。"]),
    (10.4, ["任务，写在一张信纸上。", (3.2, "16日发射，"), (4.8, "19日绕月，"), (6.4, "20日登月，"), (8.4, "24日回家。")]),
    (7.6, [(0.75, "第一张，火箭发射。"), (2.75, "第二张，地球升起。"), (4.75, "第三张，月面上的人。")]),
    (9.2, ["1957年，第一颗卫星。", "1961年，人绕地球飞行。", "1968年，人绕月飞行。", "1969年，登上月球。"]),
    (5.2, ["7月24日，太平洋。", "他们平安回来。"]),
]
PUN = "，。：、？！；"
RATE = 5.6


def main():
    words = []
    start = 0.0
    for i, (d, sents) in enumerate(BEATS):
        t = start + 0.35
        for s in sents:
            if isinstance(s, tuple):
                t = start + s[0]
                s = s[1]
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
