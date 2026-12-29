#!/usr/bin/env python3
"""Timed captions for the fx7 type example (a silent film): writes assets/audio/words.json from the script below.
Each beat starts where the one before it ends (lengths in BEATS); its sentences are laid out from 0.35 s after the
beat starts at 5.6 glyphs/s (0.4 s after 。？：, 0.2 s after ，、), so every "@词" cue and every word-timed effect in
video.json has real times.

  python3 examples/fx7_type/make_timing.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BEATS = [   # (beat length in s, sentences) — must match the `line` of each beat in video.json
    (6.5, ["到1817年，欧文已提出：", "8小时工作，8小时休闲，8小时休息。"]),
    (6.5, ["1994年平均每周44小时，", "1995年每周40小时。"]),
    (5.5, ["从此有了双休日，", "1995年5月1日起。"]),
    (8.0, ["国家实行劳动者每日工作时间不超过8小时、", "平均每周工作时间不超过44小时的工时制度。"]),
    (6.0, ["注意：延长工作时间，", "每月不得超过36小时。"]),
    (6.0, ["法律写明：", "用人单位应当保证劳动者每周至少休息一日。"]),
    (5.5, ["法定休假日工作，", "不低于工资的300%。"]),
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
