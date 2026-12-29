"""Effect pages in a style that builds the whole film as one continuous world (atlas, chrome3d, iso3d, studio).

Such a style lays out all beats at once in WORLD(), so the build's per-beat loop never runs, and a beat with
"scene": "fx" has nobody to draw it. The style calls:

    beats, times, pages = worldpages.split(beats, times)      # its own beats, and the effect beats between them
    if beats:
        … build the world from its own beats …
    worldpages.draw(X, pages)                                 # the effect pages, over the world

An effect page fills the frame, as in every other style. While it is up, whatever the world keeps on screen for longer
than one beat (the canvas, a running header, a dimmer) is hidden and the world's sounds are left out; when it ends, the
world is already standing on its next beat (the flight there happened behind the page).
"""
import re

CLIP = re.compile(r'^<\w+ id="([^"]+)" class="[^"]*" data-start="([\d.]+)" data-duration="([\d.]+)"')
EDGE = 0.12          # s: an overlap up to this long is a clip that leads its beat in, not one that runs through the page


def split(beats, times):
    """→ (the world's own beats, their [t, d], pages); a page = {"i": its place in the film, "b", "t", "d"}."""
    own = []
    own_times = []
    pages = []
    for i, (b, (t, d)) in enumerate(zip(beats, times)):
        if b.get("scene") == "fx":
            pages.append({"i": i, "b": b, "t": t, "d": d})
        else:
            own.append(b)
            own_times.append(times[i])
    return own, own_times, pages


def after(pages, t):
    """True when an effect page ends where a beat that starts at t begins: the world opens on that beat, it does not fly in."""
    for p in pages:
        if abs(p["t"] + p["d"] - t) < 0.05:
            return True
    return False


def before(pages, t):
    """True when an effect page starts at t (the end of the world's beat before it): that beat stays whole to its last frame."""
    for p in pages:
        if abs(p["t"] - t) < 0.05:
            return True
    return False


def windows(pages):
    """the times covered by effect pages, neighbours joined: [[start, end], …]."""
    out = []
    for p in pages:
        t0 = p["t"]
        t1 = p["t"] + p["d"]
        if out and t0 - out[-1][1] < 0.05:
            out[-1][1] = t1
        else:
            out.append([t0, t1])
    return out


def cover(X, pages):
    """hide the world's long-running clips and drop its sounds while a page is up."""
    spans = windows(pages)
    for el in X.els:
        m = CLIP.match(el)
        if not m:
            continue
        cid = m.group(1)
        a = float(m.group(2))
        b = a + float(m.group(3))
        for t0, t1 in spans:
            if min(b, t1) - max(a, t0) <= EDGE:
                continue
            X.tw(f'tl.set("#{cid}", {{opacity:0}}, {t0:.3f});')
            if b > t1:
                X.tw(f'tl.set("#{cid}", {{opacity:1}}, {t1:.3f});')
    kept = []
    for ev in X.audio:
        inside = False
        for t0, t1 in spans:
            if t0 - 0.02 <= ev[0] < t1 - 0.02:
                inside = True
        if not inside:
            kept.append(ev)
    X.audio[:] = kept


def page(X, b, t, d, i, n):
    """one "fx" beat: the effect draws its own page, as it does in every other style."""
    from h9 import aefx, apart, cards, needs
    draw = aefx.effect(b.get("fx"))
    needs.check(b, i)
    X.beat = {"t": t, "d": d, "i": i, "n": n, "own_in": True, "own_out": True}
    X.beat_marks = ""
    X.cue_beat = i
    X.cue_kind = "key"
    X.cue_marks = []
    cid = b.get("id") or X.uid("s")
    n_els = len(X.els)
    n_tw = len(X.tws)
    apart.begin(X, i)
    draw(X, cid, t, d, b)
    apart.end(X, i, b, n_els, n_tw)
    cards.fit(X, b, cid, n_els)
    X.cue_beat = None
    if b.get("sfx") in ("off", False):
        X.sfx_muted.add(i)


def draw(X, pages):
    """all effect pages of the film. Call it after the world has put its clips and sounds in place."""
    if not pages:
        return
    cover(X, pages)
    meta = X.v.get("meta", {})
    first = int(meta.get("beat_offset", 0))
    n = int(meta.get("beat_total", len(X.v.get("beats", []))))
    for p in pages:
        page(X, p["b"], p["t"], p["d"], p["i"] + first, n)
