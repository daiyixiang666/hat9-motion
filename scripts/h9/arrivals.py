"""Sounds of entrances that nobody sees.

The content transitions (fx5, fx7, fx8) show the next page before it is free, so the page must stand complete by then: the
page script moves its entrances to an earlier time (L.arrive in fx/fx5_transitions.py). The sound of such an entrance would
still play at the old time, up to two seconds after the motion. hush() takes those sounds out. The transition's own sound
stays, and so do the sounds of what still happens in the open: counts, bars that grow with them, moments on a spoken word.

opening() makes the same decision as L.arrive, from the tween lines and the page's html. When one changes, change both.
"""
import math
import re
from html.parser import HTMLParser

from . import sound

GROWTH = {"scaleX", "scaleY", "width", "height", "strokeDashoffset", "strokeDasharray", "clipPath", "r"}
CONTROL = {"duration", "ease", "stagger", "delay", "immediateRender", "startAt", "attr", "onUpdate", "onStart", "onComplete", "overwrite",
           "lazy", "parent", "id", "data", "repeat", "yoyo", "repeatDelay", "defaults", "paused", "keyframes"}
VOID = {"img", "br", "hr", "input", "source", "meta", "link", "col", "area", "wbr"}
NESTED = re.compile(r"\{ const __m = tl;.*?\ntl\.timeScale\(([\d.]+)\); __m\.add\(tl, (-?[\d.]+)\); \} \}", re.S)
ATTR = re.compile(r"\[([\w-]+)(?:=[\\\"']*([^\]\"'\\]*)[\\\"']*)?\]")
NTH = re.compile(r":nth-child\((\d+)\)")
GRID = re.compile(r"grid:\s*\[\s*(\d+)\s*,\s*(\d+)\s*\]")
AXIS = re.compile(r"axis:\s*[\"'](\w)")
EDGE = 0.035      # one frame: a sound sits on the frame its motion lands on


# ---------------------------------------------------------------- the page: just enough of a DOM to answer a selector
class _Page(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.nodes = []
        self.open = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        a = {}
        for name, value in attrs:
            a[name] = value or ""
        up = self.open[-1] if self.open else None
        node = {"i": len(self.nodes), "tag": tag, "id": a.get("id", ""), "cls": a.get("class", "").split(), "attr": a, "up": up, "text": False, "n": 1, "kids": 0}
        if up:
            up["kids"] += 1
            node["n"] = up["kids"]
        self.nodes.append(node)
        if tag not in VOID:
            self.open.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if self.open and self.open[-1] is self.nodes[-1]:
            self.open.pop()

    def handle_endtag(self, tag):
        for k in range(len(self.open) - 1, -1, -1):
            if self.open[k]["tag"] == tag:
                del self.open[k:]
                return

    def handle_data(self, data):
        if data.strip():
            for node in self.open:
                node["text"] = True


def _is(node, part):
    """does this node match one simple part of a selector (tag, #id, .class, [attr=…], :nth-child)?"""
    for name, value in ATTR.findall(part):
        if name not in node["attr"] or (value and node["attr"][name] != value):
            return False
    nth = NTH.search(part)
    if nth and node["n"] != int(nth.group(1)):
        return False
    bare = re.sub(r"\[.*?\]|::?[\w-]+(\([^)]*\))?", "", part)
    for mark, name in re.findall(r"([#.]?)([\w-]+)", bare):
        if mark == "#" and node["id"] != name:
            return False
        if mark == "." and name not in node["cls"]:
            return False
        if mark == "" and node["tag"] != name.lower():
            return False
    return True


def _match(node, parts):
    """parts: the selector split at spaces, ">" kept."""
    if not _is(node, parts[-1]):
        return False
    rest = parts[:-1]
    if not rest:
        return True
    if rest[-1] == ">":
        return node["up"] is not None and _match(node["up"], rest[:-1])
    up = node["up"]
    while up is not None:
        if _match(up, rest):
            return True
        up = up["up"]
    return False


def _find(page, selector):
    out = {}
    for one in selector.split(","):
        parts = one.replace(">", " > ").split()
        if not parts:
            continue
        for node in page.nodes:
            if node["i"] not in out and _match(node, parts):
                out[node["i"]] = node
    return list(out.values())


# ---------------------------------------------------------------- the tweens of the incoming beat
def _records(lines):
    """every tween with its start on the film's clock. A beat that plays faster stands in a nested timeline (h9/pacing.py)."""
    out = []
    for line in lines:
        nested = NESTED.match(line)
        if not nested:
            for tw in sound.tweens([line]):
                out.append(dict(tw, line=line, speed=1.0))
            continue
        speed, add = float(nested.group(1)), float(nested.group(2))
        for inner in line.split("\n")[1:]:
            for tw in sound.tweens([inner]):
                out.append(dict(tw, line=inner, speed=speed, start=add + tw["start"] / speed))
    return out


def _spread(tw, n):
    """how much later the last of n staggered elements starts than the first"""
    if tw["amount"]:
        return tw["amount"]
    each = tw["each"] or 0
    grid = GRID.search(tw["line"])
    if not grid:
        return each * (n - 1)
    rows, cols = int(grid.group(1)) - 1, int(grid.group(2)) - 1
    axis = AXIS.search(tw["line"])
    if not axis:
        return each * math.hypot(rows, cols)
    return each * (cols if axis.group(1) == "x" else rows)


def _layer(node, ids):
    up = node["up"]
    return node["id"] in ids or bool(up) and "fxo" in up["cls"] and up["id"] in ids


def opening(X, P):
    """the tweens that start in the opening of the incoming beat, each with "moved": it plays before the page is shown."""
    html = ""
    for el in X.els:
        for cid in P["inn"]:
            if f'id="{cid}"' in el:
                html += el
                break
    page = _Page(html)
    fps = P["fps"]
    word = P["tcue"] - 2 / fps
    lim = min(word, P["tentr"])
    last = min(word, P["tlast"])
    longest = min(2.5, 0.6 * (P["tend"] - P["tin"]))
    items = []
    beyond = []
    for tw in _records(X.tws):
        start = tw["start"]
        if start < P["tin"] - 0.5 or start >= last + 0.3:
            continue
        on_page = tw["sel"][:1] in "#." or bool(re.match(r"[a-z]", tw["sel"])) and not tw["counter"]
        nodes = _find(page, tw["sel"]) if on_page else []
        if start >= last - 1e-4:
            beyond.append({"start": start, "nodes": nodes, "props": set(tw["keys"]) - CONTROL})
            continue
        if on_page and not nodes:
            continue                                            # another layer, or a selector that finds nothing
        if start < P["tin"] - 1e-3 and not nodes:
            continue                                            # just before the cut only what stands on the new page belongs to it
        if tw["meth"] == "set" and "visibility" in tw["keys"] and any(_layer(node, P["inn"]) for node in nodes):
            continue                                            # the on / off switch of the page or of the footage under it
        n = max(1, len(nodes))
        spread = _spread(tw, n)
        turns = 1
        if tw["repeat"] and re.match(r"^-?\d+$", tw["repeat"].strip()):
            turns = int(tw["repeat"]) + 1
        loops = tw["repeat"] is not None and turns != 1
        length = (tw["dur"] * max(turns, 1) + spread) / tw["speed"]
        it = {"line": tw["line"], "start": start, "len": length, "end": start + length, "nodes": nodes, "props": set(tw["keys"]) - CONTROL}
        it["slow"] = length > longest or loops
        it["count"] = not nodes
        it["text"] = any(node["text"] for node in nodes)
        it["grows"] = bool(nodes) and not it["text"] and bool(it["props"] & GROWTH)
        it["moved"] = False
        items.append(it)
    items.sort(key=lambda it: it["start"])
    counts = [it for it in items if it["count"] and not it["slow"] and it["len"] > 0]

    def on_word(it):
        for w in P["words"]:
            if it["start"] + 0.4 * it["len"] < w < it["end"] + 2.5 / fps:
                return True
        return False

    def with_count(it):
        """it shows the same value as the number: a bar, a ring, icons lighting up"""
        if it["count"] or it["text"] or it["len"] <= 0:
            return False
        for c in counts:
            shared = min(c["end"], it["end"]) - max(c["start"], it["start"])
            if it["grows"] and shared > 0.6 * min(c["len"], it["len"]):
                return True
            if not it["grows"] and abs(c["start"] - it["start"]) < 0.06 and it["len"] > 0.6 * c["len"]:
                return True
        return False

    def one_series(k, it):
        a, b = k["nodes"][0], it["nodes"][0]
        kin = a["up"] is b["up"] or (a["cls"][:1] and a["cls"][:1] == b["cls"][:1])
        return bool(kin) and bool(k["props"] & it["props"])

    def same(a, b):
        mine = {node["i"] for node in a["nodes"]}
        return bool(a["props"] & b["props"]) and any(node["i"] in mine for node in b["nodes"])

    def clash(it):
        return any(same(k, it) for k in kept)

    def left_on(it):
        """a switch that is turned back at once, but after the opening"""
        if it["len"] > 0 or it["count"] or not any(b["start"] - it["start"] < 0.3 and same(b, it) for b in beyond):
            return False
        return not any(o["start"] > it["start"] + 1e-3 and same(o, it) for o in items)

    kept, moving, series = [], [], []
    built = P.get("built")
    for it in items:
        stays = it["slow"] or on_word(it)
        if not built:
            if it["count"]:
                stays = True
            if with_count(it) or (it["grows"] and any(one_series(k, it) for k in series)):
                stays = True
                if it["grows"]:
                    series.append(it)
        if not stays and (clash(it) or left_on(it)):
            stays = True
        (kept if stays else moving).append(it)
    if not moving:
        return items
    # a switch that is turned back at once, and a move that runs straight into the next one of the same thing, are one move
    about = {}
    for it in moving:
        for node in it["nodes"]:
            about.setdefault(node["i"], []).append(it)
    links = []
    for it in moving:
        for node in it["nodes"]:
            after = [n for n in about[node["i"]] if n["start"] > it["start"] + 1e-3 and n["start"] > it["end"] - 1e-3 and n["props"] & it["props"]]
            if not after or after[0]["start"] - it["end"] > (0.04 if it["len"] > 0 else 0.3):
                continue
            links.append({"start": it["start"], "end": after[0]["end"]})
            if it["len"] == 0:
                it["until"] = after[0]["start"]
            if after[0]["len"] == 0:
                after[0]["closes"] = True
            break
    quiet = []
    for q in sorted(it["end"] for it in moving):
        if q > last or q <= P["tin"] + 0.25:
            continue
        if not any(it["start"] < q - 1e-3 and it["end"] > q + 1e-3 for it in moving + links):
            quiet.append(q)
    early = [q for q in quiet if q <= lim]
    poster = None
    if built:
        poster = early[-1] if early else (quiet[0] if quiet else None)
    else:
        for q in quiet:
            if q >= P["tm"] - 1e-3:
                poster = q
                break
    if poster is None:
        poster = early[-1] if early else lim
    if built:
        grown = [it for it in moving if it["grows"]]
        for it in grown:
            if it["start"] >= poster and any(k["start"] < poster and one_series(k, it) for k in grown):
                poster = it["end"]
    for it in moving:
        it["moved"] = it["start"] < poster - 1e-4 or bool(it.get("closes")) and it["start"] < poster + 1e-3
        if it.get("until", 0) > poster + 1e-3:
            it["moved"] = False                                 # on before it, off after it: both keep their time
    return items


# ---------------------------------------------------------------- the sounds
def hush(X, P):
    """drop the sounds of the incoming beat whose motion has already played when the page is shown."""
    items = opening(X, P)
    if not any(it["moved"] for it in items):
        return
    until = max(it["end"] for it in items if it["moved"]) + EDGE
    keep = []
    for event in X.audio:
        t, u = event[0], event[1]
        if t < P["tin"] - EDGE or t > until or getattr(u, "said", False) or not _gone(P, items, t, u):
            keep.append(event)
    X.audio[:] = keep


def _gone(P, items, t, u):
    for w in P["words"]:
        if abs(w - t) < 2.5 / P["fps"]:
            return False                                        # it lands on a spoken word
    own = [it for it in items if it["line"] == getattr(u, "follows", None)]      # h9/sound.py paired it with one line
    found = False
    for it in own or items:
        if not it["start"] - EDGE <= t <= it["end"] + EDGE:
            continue
        if not it["moved"]:
            return False                                        # something still moves in the open at this moment
        found = True
    return found
