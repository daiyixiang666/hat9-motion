#!/usr/bin/env python3
"""Timed captions for the fx7 AI example (a silent film with captions; the voice_orb beat plays one real clip):
writes assets/audio/words.json from the script below. Each beat starts where the one before it ends (lengths in
BEATS); its sentences are laid out from 0.35 s after the beat starts at 5.6 glyphs/s (0.4 s after 。？), so
captions and every "@词" cue in video.json have real times. The voice_orb beat uses the clip's own word times
instead (examples/fx5_voicetype/assets/audio/voice.sync-words.json, 20.55 s → 0, played from 0.9 s into the beat).

  python3 examples/fx7_ai/make_timing.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent.parent
BEATS = [   # (beat length in s, sentences or "clip")
    (8.6, ["只说了一句话，", "它自己跑完了五步，", "最后交出两条成片。"]),
    (6.2, ["一张真实照片，", "从它自己的颜色里显影出来。"]),
    (6.2, ["三秒后，", "一张完整的配方卡就生成好了。"]),
    (5.6, "clip"),
    (7.6, ["四个分工同时写一份清单：", "卡片、测试、示例、出处。"]),
    (6.4, ["点一下，", "人就从月面上完整抠出来。"]),
]
CLIP = (20.55, 0.9)   # clip start in the source voice, delay of the clip inside its beat
PUN = "，。：、？！；"
RATE = 5.6


def lay(words, t, sents):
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
                while j < len(toks) and toks[j].isascii() and (toks[j].isalnum() or toks[j] in ".%:"):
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
    return t


def main():
    src = json.loads((SKILL / "examples/fx5_voicetype/assets/audio/voice.sync-words.json").read_text())
    words = []
    start = 0.0
    for i, (d, sents) in enumerate(BEATS):
        if sents == "clip":
            c0, delay = CLIP
            for w in src:
                if c0 <= w["s"] < c0 + 2.9:
                    words.append({"w": w["w"], "s": round(start + delay + w["s"] - c0, 3), "e": round(start + delay + w["e"] - c0, 3), "est": False})
            t = words[-1]["e"]
        else:
            t = lay(words, start + 0.35, sents)
            for w in words:
                w.setdefault("est", True)
        end = start + d
        if t > end - 0.1:
            print(f"beat {i + 1}: script runs to {t:.2f} s, past the beat end {end:.2f} s")
        start = end
    out = HERE / "assets" / "audio"
    out.mkdir(parents=True, exist_ok=True)
    (out / "words.json").write_text(json.dumps(words, ensure_ascii=False, indent=0))
    print(f"{len(words)} words, film {start:.1f} s -> {out / 'words.json'}")


if __name__ == "__main__":
    main()
