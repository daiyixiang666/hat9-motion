"""The effects of one film keep their looks to themselves.

Every effect brings its own CSS, and short class names (.nt, .sp, .dot) repeat among effects. Left alone, a rule of one
effect also restyles the page of another one in the same film: the card of a notification turned the trailer page after it
white. So a rule stays away from the pages of the effects that never asked for it:

    .fx .nt { … }    →    .fx .nt:where(:not([data-fx="next_teaser"], [data-fx="next_teaser"] *)) { … }

:where() weighs nothing, so what wins between an effect and its style stays as it was. Only a rule whose class names do
stand on such a page is changed; a film without a clash keeps its page letter for letter.

    begin(X, i)  …the beat's scene is built…  end(X, i, b, n_els, n_tw)      which rules and which pages belong together
    css = keep(X)                                                            the film's CSS parts, in their order
"""
import re

ROOT_ID = re.compile(r'\s*<[\w-]+[^>]*?\sid="([^"]+)"')
WORD = re.compile(r"[A-Za-z_][\w-]*")
CLASS = re.compile(r"\.(-?[A-Za-z_][\w-]*)")
PSEUDO_END = re.compile(r"(?:::[\w-]+(?:\([^()]*\))?|:(?:before|after|first-line|first-letter))+\s*$")
ONE_CLIP = re.compile(r"#(?!root\b|canvas\b)[A-Za-z]|\[id\b")        # a rule for the clips of one beat
WHOLE_FRAME = re.compile(r"\s*#root(?:\.[\w-]+)*\s*$")               # a value set on the frame itself
SCENES = "scenes"                        # the name of the pages without an effect
FRAME = {"v", "h", "alpha", "has-mascot", "clip", "scene", "stage"}      # classes round a page or on every page


def begin(X, i):
    """from here on, whatever CSS is asked for belongs to beat i."""
    X.css_page = i
    X.css_body = len(X.extra_body)


def end(X, i, b, n_els, n_tw):
    """beat i is built: remember its clips and the words on its page."""
    X.css_page = None
    ids = []
    for el in X.els[n_els:]:
        m = ROOT_ID.match(el)
        if m:
            ids.append(m.group(1))
    text = " ".join(X.els[n_els:]) + " ".join(X.tws[n_tw:]) + X.extra_body[X.css_body:]
    X.css_pages.append({"i": i, "name": b.get("fx") or SCENES, "ids": ids, "words": set(WORD.findall(text))})


def groups(X):
    """beats of one effect that asked for the same CSS are one group: {"label", "beats", "ids", "words", "keys"}. The pages a
    style draws itself (no effect on them) are one group too: they are made together, and what they share is often asked
    for by the first of them only."""
    asked = {}
    for key, page in X.css_asked:
        asked.setdefault(page, set()).add(key)
    out = []
    for page in X.css_pages:
        keys = asked.get(page["i"], set())
        same = None
        number = 1
        for g in out:
            if g["name"] != page["name"]:
                continue
            number = number + 1
            if g["keys"] == keys or page["name"] == SCENES:
                same = g
                same["keys"] = g["keys"] | keys
        if same is None:
            label = page["name"] if number == 1 else f"{page['name']}-{number}"
            same = {"name": page["name"], "label": label, "keys": keys, "ids": [], "words": set()}
            out.append(same)
        same["ids"].extend(page["ids"])
        same["words"].update(page["words"])
    return out


def split_list(head):
    """a selector list at its own commas: "a, :is(b, c) d" → ["a", " :is(b, c) d"]."""
    parts = []
    depth = 0
    quote = ""
    start = 0
    for k, ch in enumerate(head):
        if quote:
            if ch == quote:
                quote = ""
        elif ch in "\"'":
            quote = ch
        elif ch in "([":
            depth = depth + 1
        elif ch in ")]":
            depth = depth - 1
        elif ch == "," and depth == 0:
            parts.append(head[start:k])
            start = k + 1
    parts.append(head[start:])
    return parts


def plain(selector):
    """the selector without what stands in brackets and strings: only the classes an element must carry are left."""
    out = []
    depth = 0
    for ch in selector:
        if ch in "([":
            depth = depth + 1
        elif ch in ")]":
            depth = depth - 1
        elif depth == 0:
            out.append(ch)
    return "".join(out)


def guard(selector, others, used):
    """one selector, kept off the pages of `others` (groups) on which it would find something."""
    bare = plain(selector)
    if not bare.strip() or ONE_CLIP.search(selector) or WHOLE_FRAME.match(bare):
        return selector
    need = set()
    for name in CLASS.findall(bare):
        if name not in FRAME and not name.startswith(("st-", "pz-")):
            need.add(name)
    shut = []
    for g in others:
        if need <= g["words"]:
            shut.append(g["label"])
    if not shut:
        return selector
    used.update(shut)
    names = []
    for label in shut:
        names.append(f'[data-fx="{label}"], [data-fx="{label}"] *')
    fence = f":where(:not({', '.join(names)}))"
    tail = selector[len(selector.rstrip()):]
    body = selector.rstrip()
    m = PSEUDO_END.search(body)
    if m:
        return body[:m.start()] + fence + body[m.start():] + tail
    return body + fence + tail


def close_of(css, start):
    """the place of the } that ends the block opened at `start`."""
    depth = 0
    quote = ""
    k = start
    while k < len(css):
        ch = css[k]
        if quote:
            if ch == "\\":
                k = k + 1
            elif ch == quote:
                quote = ""
        elif css.startswith("/*", k):
            k = css.find("*/", k + 2)
            if k < 0:
                return len(css)
            k = k + 1
        elif ch in "\"'":
            quote = ch
        elif ch == "{":
            depth = depth + 1
        elif ch == "}":
            depth = depth - 1
            if depth == 0:
                return k
        k = k + 1
    return len(css)


def rules(css):
    """(selector list, block) of every rule in a CSS part, also those inside @media … (comments and strings are skipped)."""
    out = []
    at = 0
    while at < len(css):
        k = at
        head = ""
        while k < len(css) and css[k] not in "{;":
            if css.startswith("/*", k):
                stop = css.find("*/", k + 2)
                if stop < 0:
                    return out
                head += css[at:k]
                k = stop + 2
                at = k
                continue
            k = k + 1
        if k >= len(css):
            break
        head += css[at:k]
        if css[k] == ";":
            at = k + 1
            continue
        last = close_of(css, k)
        inner = css[k + 1:last]
        name = head.strip()
        if name.startswith(("@media", "@supports", "@container", "@layer")):
            out.extend(rules(inner))
        elif not name.startswith("@"):
            out.append((head, inner))
        at = last + 1
    return out


def fence_css(css, others, used):
    """every rule of one CSS part, kept off the pages of `others`."""
    out = []
    at = 0
    while True:
        k = at
        while k < len(css) and css[k] not in "{;":              # the next block, or a statement without one (@import …;)
            if css.startswith("/*", k):
                stop = css.find("*/", k + 2)
                if stop < 0:
                    break
                out.append(css[at:stop + 2])
                k = stop + 2
                at = k
                continue
            k = k + 1
        if k >= len(css) or css[k] == ";":
            out.append(css[at:k + 1])
            at = k + 1
            if at >= len(css):
                break
            continue
        head = css[at:k]
        last = close_of(css, k)
        block = css[k:last + 1]
        name = head.strip()
        if name.startswith(("@media", "@supports", "@container", "@layer")):
            out.append(head + "{" + fence_css(block[1:-1], others, used) + "}")
        elif name.startswith("@"):                              # @keyframes, @font-face, @property: no elements in them
            out.append(head + block)
        else:
            parts = []
            for selector in split_list(head):
                parts.append(guard(selector, others, used))
            out.append(",".join(parts) + block)
        at = last + 1
        if at >= len(css):
            break
    return "".join(out)


def keep(X):
    """the film's CSS parts in their order, each kept to the pages that asked for it; marks the pages it names."""
    asked_outside = set()
    for key, page in X.css_asked:
        if page is None:                                        # captions, overlays, cuts …
            asked_outside.add(key)
    pages = groups(X)
    used = set()
    out = []
    for key, css in X.css_parts.items():
        if key not in asked_outside:
            others = [g for g in pages if key not in g["keys"]]
            if others:
                css = fence_css(css, others, used)
        out.append(css)
    label_of = {}
    for g in pages:
        if g["label"] in used:
            for cid in g["ids"]:
                label_of[cid] = g["label"]
    if label_of:
        for k, el in enumerate(X.els):
            m = ROOT_ID.match(el)
            if not m:
                continue
            cid = m.group(1)
            if cid not in label_of and cid.endswith("_o"):      # a footage layer in its box (fit.boxed)
                cid = cid[:-2]
            if cid in label_of:
                cut = m.end()
                X.els[k] = el[:cut] + f' data-fx="{label_of[cid]}"' + el[cut:]
    return out
