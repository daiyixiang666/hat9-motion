#!/usr/bin/env python3
"""Timed captions for the fx6_ui example (a silent film with captions): writes assets/audio/words.json from the
script below. Each beat starts where the one before it ends (lengths in BEATS); its sentences are laid out from
0.35 s after the beat starts at 5.6 glyphs/s (0.4 s after 。？), so captions and every "@词" cue in video.json have
real times.

  python3 examples/fx6_ui/make_timing.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BEATS = [   # (beat length in s, sentences)
    (3.5, ["按下渲染，", "fx4共1419帧。"]),
    (4.5, ["点开一条示例，", "竖屏，37秒，静音。"]),
    (4.5, ["新文件排第五，", "fx4_work移出。"]),
    (4.5, ["0.20版188个效果，", "每开一组多6个。"]),
    (4.0, ["reel风格的强调色，", "是ff5a1f。"]),
    (7.5, ["六条fx5示例，", "竖屏2条，横屏4条。"]),
    (4.0, ["搜fx5_p，", "只剩physics一条。"]),
    (3.5, ["按拍数排，fx4该在第三。"]),
    (4.0, ["十天里，", "发了五个版本。"]),
    (5.0, ["选风格、画幅、配音，", "出一条37秒的片子。"]),
    (5.5, ["刷新到0.22，", "243个动效。"]),
    (4.0, ["配方卡、转场、音效，", "各在一处。"]),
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
