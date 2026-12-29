#!/usr/bin/env python3
"""Class names that a counter can hit by accident.

Effects of different files stand in one film, so they share one page. Many of them number their parts: class="w p{k}"
gives p0, p1, p2 … If another file has a rule for a class that is only letters + digits (`.fx .p7 { position:absolute }`),
the seventh word of the first effect takes that rule. So: the class that scopes a rule never looks like a counted one.

    p7        wrong as a root class: any `p{k}` reaches it
    p7-root   right: no counter ends like that

This file reads the sources (no build) and lists every rule whose scope class is letters + digits only and which a
numbered class somewhere else can produce. The scope class is the first class of the selector that is not page furniture
(.fx, .stage, .st-press …). Rules under an id (#{cid} …, #s3 …) belong to one beat and are safe, and so is a rule below a
named class (`.steps .p3`). The one place that numbers a class may have rules for it only if no other file counts with
the same letters.

    python3 scripts/h9/classcheck.py            # the list; exit 1 if it is not empty
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]

# classes that stand on every page: they do not scope a rule
GENERIC = {"fx", "stage", "scene", "clip", "ctx", "col", "v", "h", "own", "over3d", "photo", "dp", "scr-root", "mx-root", "cap-timed"}
SHORT = re.compile(r"^([A-Za-z]{1,6})(\d{1,3})$")

# class="… p{k} …" in Python (f-strings), class="… p${k}" in JS templates
MADE_ATTR = re.compile(r"""class(?:Name)?\s*=\s*\\?["'`]([^"'`>]*)""")
MADE_IN_ATTR = re.compile(r"(?:^|[\s}])([A-Za-z]{1,6})\$?\{([^{}]+)\}")
# class="… p' + k + '"   ·   classList.add("p" + k)   ·   className = "x p" + k
MADE_JS = re.compile(r"""(?:class(?:Name)?\s*=\s*\\?["'][^"'`<>]*?|classList\.(?:add|toggle)\(\s*["']|className\s*\+?=\s*["'][^"']*?)(?<![\w-])([A-Za-z]{1,6})["']\s*\+""")
# f"p{k}" or f"big p{k}": a class name put together before it is used, or handed to a helper
MADE_VAR = re.compile(r"""\bf["'](?:[A-Za-z][\w-]*\s+)*([A-Za-z]{1,6})\{[^{}"']+\}(?=["'\s])""")


def sources():
    files = []
    for folder in ("scripts/h9", "styles", "runtime"):
        for f in sorted((ROOT / folder).rglob("*")):
            if f.suffix in (".py", ".js") and "__pycache__" not in f.parts and "vendor" not in f.parts:
                if f.name != "classcheck.py":
                    files.append(f)
    files.append(ROOT / "scripts" / "build.py")
    return files


def counted(files):
    """letters -> {file: [line numbers]}: the prefixes that some place puts a number behind"""
    out = {}
    for f in files:
        name = str(f.relative_to(ROOT))
        for number, line in enumerate(f.read_text(errors="replace", encoding="utf-8").split("\n"), 1):
            found = []
            for m in MADE_ATTR.finditer(line):
                for q in MADE_IN_ATTR.finditer(m.group(1)):
                    found.append(q.group(1))
            for rx in (MADE_JS, MADE_VAR):
                for m in rx.finditer(line):
                    found.append(m.group(1))
            for letters in found:
                out.setdefault(letters, {}).setdefault(name, []).append(number)
    return out


def scope_class(selector):
    """the first class of a selector that is not page furniture; None when an id of one beat scopes it"""
    if re.search(r"#(\{|s\d|\$)", selector):
        return None
    for name in re.findall(r"\.([A-Za-z_][\w-]*)", selector):
        if name in GENERIC or name.startswith("st-") or name.startswith("ov-"):
            continue
        return name
    return None


def rules(files):
    """(class, file, line, selector) for every rule whose scope class is letters + digits only"""
    out = []
    for f in files:
        name = str(f.relative_to(ROOT))
        text = f.read_text(errors="replace", encoding="utf-8")
        # what stands before a { : a list of selectors (Python writes {{ in an f-string)
        for m in re.finditer(r"([^{}\"'`;]+)\{", text):
            head = m.group(1)
            if "." not in head or not re.search(r"\.[A-Za-z]{1,6}\d{1,3}(?![\w-])", head):
                continue
            head = head.split("*/")[-1]
            if re.search(r"[=\n]\s*[A-Za-z_][\w.]*\s*(=|\()|=>|//|\b(return|const|let|for|if)\b", head):
                continue                                             # program text, not css
            before = text[max(0, m.start() - 40):m.start()]
            if re.search(r"(?<!\{)\{[\w.]+\}$", before):              # f"{s} .p3": s is the id of one beat
                head = head.split(",", 1)[1] if "," in head else ""
            line = text.count("\n", 0, m.end()) + 1
            for selector in re.sub(r":(?:is|not|where)\(([^)]*)\)", lambda k: k.group(1).split(",")[0], head).split(","):
                if re.search(r"\b(?!(?:div|span|svg|img|em|i|b|p|ul|li|video|canvas|path|rect|circle)\b)[A-Za-z_]\w*\.[A-Za-z]+\d+$", selector.strip().split(" ")[-1]) and ":" in selector:
                    continue                                         # colour: COL.b3
                cls = scope_class(selector)
                if cls and SHORT.match(cls):
                    out.append((cls, name, line, " ".join(selector.split())))
    return out


def clashes():
    files = sources()
    made = counted(files)
    out = []
    for cls, name, line, selector in rules(files):
        letters = SHORT.match(cls).group(1)
        others = {f: n for f, n in made.get(letters, {}).items() if f != name}
        if others:
            out.append((cls, name, line, selector, others))
    return out


def _selftest():
    rows = clashes()
    for cls, name, line, selector, others in rows:
        first = next(iter(others.items()))
        print(f"  .{cls}  {name}:{line}  «{selector[:70]}»  is reached by {SHORT.match(cls).group(1)}{{n}} in {first[0]}:{first[1][0]}"
              + (f" and {len(others) - 1} more files" if len(others) > 1 else ""))
    print("class names:", "ok" if not rows else f"{len(rows)} rules can be hit by a counted class of another file (give the root class a word at its end: p7 -> p7-root)")
    return len(rows)


if __name__ == "__main__":
    sys.exit(1 if _selftest() else 0)
