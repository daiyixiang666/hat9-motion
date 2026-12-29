#!/usr/bin/env python3
"""Timed captions for the fx8 rhythm example (a silent film): writes assets/audio/words.json from the lines and
lengths in video.json. Each sentence is laid out from 0.35 s after its beat starts at 5.6 glyphs/s (0.4 s after 。？：,
0.2 s after ，、). Run it again after changing a line or the length of a beat.

  python3 examples/fx8_rhythm/make_timing.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PUN = "，。：、？！；"
RATE = 5.6


def is_latin(glyph):
    return glyph.isascii() and glyph.isalnum()


def words_of(sentence, start):
    """[{w, s, e}] of one sentence and the time at which it ends."""
    words = []
    now = start
    at = 0
    while at < len(sentence):
        glyph = sentence[at]
        if glyph == " ":
            at += 1
            continue
        if glyph in PUN:
            words.append({"w": glyph, "s": round(now, 3), "e": round(now, 3), "est": True})
            now += 0.4 if glyph in "。？！：" else 0.2
            at += 1
            continue
        if is_latin(glyph):
            end = at
            while end < len(sentence) and (is_latin(sentence[end]) or sentence[end] in ".:%"):
                end += 1
            word = sentence[at:end]
            length = 0.1 * len(word) + 0.1
        else:
            end = at + 1
            word = glyph
            length = 1 / RATE
        words.append({"w": word, "s": round(now, 3), "e": round(now + length, 3), "est": True})
        now += length
        at = end
    return words, now


def main():
    film = json.loads((HERE / "video.json").read_text(encoding="utf-8"))
    words = []
    start = 0.0
    for number, beat in enumerate(film["beats"], 1):
        length = float(beat["d"])
        spoken, end = words_of(beat["line"], start + 0.35)
        words += spoken
        if end > start + length - 0.1:
            print(f"beat {number}: the words run to {end:.2f} s, past the end of the beat at {start + length:.2f} s")
        start += length
    out = HERE / "assets" / "audio"
    out.mkdir(parents=True, exist_ok=True)
    (out / "words.json").write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")
    print(f"{len(words)} words, film {start:.1f} s")


if __name__ == "__main__":
    main()
