"""Spaces between words, for the scripts that write them (English, Korean, Russian …; Chinese and Japanese have none).

A word list (words.json) has one entry per word or glyph and no spaces, so "Claude Code" would come out as "ClaudeCode"
in the subtitles. An entry that has a space before it carries "sp": true.

  from_script(words, script)   the script is known: a space is where the script has one
  mark(words)                  only the entries are known: a leading space (" Code"), an "sp" already there, or a list
                               without a single Chinese / Japanese glyph (then every entry is a word of its own)
  join(words)                  the entries as they are read, spaces included
"""
import re

UNSPACED = re.compile(r"[\u0e00-\u0eff\u1000-\u109f\u1780-\u17ff\u3040-\u30ff\u3400-\u9fff\uf900-\ufaff]")
CLOSE = ".,!?;:)]%'\"\u2019\u201d\u2026"
OPEN = "([\"'\u2018\u201c$€£#@&+"


def _word_glyph(ch):
    """a letter or digit of a script that puts spaces between its words"""
    return ch.isalnum() and not UNSPACED.match(ch)


def between(before, after):
    """may a space stand between these two pieces of text?"""
    before = before.rstrip()
    after = after.lstrip()
    end = len(before)
    while end > 0 and before[end - 1] in CLOSE:
        end -= 1
    start = 0
    while start < len(after) and after[start] in OPEN:
        start += 1
    if end == 0 or start == len(after):
        return False
    return _word_glyph(before[end - 1]) and _word_glyph(after[start])


def _one_glyph_each(words):
    """a list timed letter by letter: "H" "e" "l" "l" "o" """
    count = 0
    size = 0
    for w in words:
        tok = str(w["w"]).strip()
        if tok and _word_glyph(tok[0]):
            count += 1
            size += len(tok)
    return count > 0 and size / count < 1.5


def mark(words):
    """copies of the entries, "sp": true on every one that has a space before it"""
    told = False
    chinese = False
    for w in words:
        raw = str(w["w"])
        if w.get("sp") or (raw.strip() and raw != raw.strip()):
            told = True
        if UNSPACED.search(raw):
            chinese = True
    guess = not told and not chinese and not _one_glyph_each(words)
    out = []
    before = ""
    trailing = False
    for w in words:
        raw = str(w["w"])
        tok = raw.strip()
        w = dict(w)
        space = bool(w.pop("sp", False))
        if tok:
            if not space and before and between(before, tok):
                if told:
                    space = raw[:1].isspace() or trailing
                elif guess:
                    number = re.search(r"\d[.,]$", before) and tok[0].isdigit()      # 3 . 5 is one number
                    space = not number and not before.endswith("'")
            if space and before:
                w["sp"] = True
            before = (before + tok)[-24:]
            trailing = raw[-1:].isspace()
        else:
            trailing = trailing or bool(raw)
        out.append(w)
    return out


def from_script(words, script):
    """copies of the entries, "sp": true where the script they were spoken from has a space between two words"""
    low = script.lower()
    out = []
    at = 0
    for w in words:
        tok = str(w["w"]).strip()
        w = dict(w)
        hit = low.find(tok.lower(), at) if tok else -1
        if 0 <= hit <= at + 24:
            if hit > 0 and script[hit - 1].isspace() and between(script[:hit], script[hit:hit + 24]):
                w["sp"] = True
            at = hit + len(tok)
        out.append(w)
    return out


def join(words):
    text = ""
    for w in words:
        if w.get("sp") and text:
            text += " "
        text += str(w["w"]).strip()
    return text
