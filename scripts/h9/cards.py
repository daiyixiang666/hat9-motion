"""A card carries its own colours.

A style picks --fg, --muted and --accent for its ground. Most cards are close to the ground in tone, so the same colours
read on them too. Some styles lay a light card on a deep ground (cream on red, white on cobalt): there small print, marks and
numbers in the ground's colours vanish on the card. On a page where that happens every card gets a palette of its own: the
card's ink, a softer tone of it, and the first accent of the style that reads there. A page whose colours read on its cards is
left letter for letter.

    fit(X, b, cid, n_els)      after a beat with an effect is built: works out the palette, marks the page
    css(X)                     the rules that hand the palettes to the cards (after the effects' own CSS)
    accent(colours, more)      the accent for the cards of one theme, for effects that colour things themselves
"""
import re

from h9 import apart

LEAST = {"fg": 2.5, "muted": 2.4, "accent": 1.95}      # contrast on the card under which a colour counts as lost
GOOD = 2.6                                             # contrast a replacement accent must have
TAG = re.compile(r'(<[A-Za-z][\w-]*\b[^<>]*?\sstyle=")([^"]*)(")')
SETS = re.compile(r"--(?:bg|fg|muted|accent|card|card-fg)\s*:")
VARIABLE = re.compile(r"--([\w-]+)\s*:\s*([^;]+)")
CARD = re.compile(r"background(?:-color)?\s*:\s*(?:var\(--card\)|color-mix\(in srgb,\s*(?:var\(--card\)\s*(?:8\d|9\d|100)%|var\(--(?:card-fg|fg)\)\s*(?:1?\d|20)%,\s*var\(--card\)))")
CHIP = re.compile(r"background(?:-color)?\s*:\s*var\(--card-fg\b")
INLINE_CARD = ('[style*="background:var(--card)"]', '[style*="background-color:var(--card)"]')
INLINE_CHIP = ('[style*="background:var(--card-fg)"]',)
NAMES = {"white": (255, 255, 255, 1.0), "black": (0, 0, 0, 1.0), "transparent": (0, 0, 0, 0.0)}


def rgba(text):
    """(r, g, b, alpha) of a colour written as #hex, rgb() or rgba(); None for anything else."""
    s = str(text or "").strip().lower()
    if s in NAMES:
        return NAMES[s]
    if re.fullmatch(r"#(?:[0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})", s):
        h = s[1:]
        if len(h) < 6:
            h = "".join(ch * 2 for ch in h)
        alpha = 1.0
        if len(h) == 8:
            alpha = int(h[6:8], 16) / 255
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)
    m = re.match(r"rgba?\(\s*([\d.]+)[ ,]+([\d.]+)[ ,]+([\d.]+)(?:\s*[,/]\s*([\d.]+)(%?))?", s)
    if not m:
        return None
    alpha = 1.0
    if m.group(4):
        alpha = float(m.group(4))
        if m.group(5):
            alpha = alpha / 100
    return (float(m.group(1)), float(m.group(2)), float(m.group(3)), alpha)


def over(colour, ground):
    """a see-through colour laid on a ground (r, g, b)."""
    a = colour[3]
    out = []
    for k in range(3):
        out.append(colour[k] * a + ground[k] * (1 - a))
    return tuple(out)


def light(c):
    out = []
    for v in c[:3]:
        v = v / 255
        if v <= 0.03928:
            out.append(v / 12.92)
        else:
            out.append(((v + 0.055) / 1.055) ** 2.4)
    return 0.2126 * out[0] + 0.7152 * out[1] + 0.0722 * out[2]


def reads(colour, ground):
    """contrast of a colour (text) on a solid ground (r, g, b); 21 when the colour cannot be read from its text."""
    c = rgba(colour)
    if c is None:
        return 21.0
    a = light(over(c, ground))
    b = light(ground)
    return (max(a, b) + 0.05) / (min(a, b) + 0.05)


def card_of(colours):
    """the card as it looks on the page, (r, g, b): a see-through card shows the ground."""
    card = rgba(colours.get("card"))
    if card is None:
        return None
    ground = rgba(colours.get("bg")) or (255, 255, 255, 1.0)
    return over(card, over(ground, (255, 255, 255)))


def mix(a, b, share):
    """share of a colour (text) mixed into b (r, g, b), as #hex."""
    c = rgba(a) or (17, 17, 17, 1.0)
    out = "#"
    for k in range(3):
        out += f"{round(c[k] * share + b[k] * (1 - share)):02x}"
    return out


def legible(colour, ground, want=4.5):
    """a colour with a meaning of its own (a verdict's green, red or amber), mixed towards white or black until it reads on
    `ground` (r, g, b). A mid-tone ground leaves little room either way: there it goes as far as it can."""
    if ground is None or reads(colour, ground) >= want:
        return colour
    way = "#ffffff"
    if light(ground) > 0.4:
        way = "#000000"
    want = min(want, reads(way, ground) * 0.85)
    base = rgba(colour)[:3]
    out = colour
    for step in range(21):
        out = mix(way, base, step / 20)
        if reads(out, ground) >= want:
            break
    return out


def page_of(colours):
    """the page's ground, (r, g, b)."""
    ground = rgba(colours.get("bg")) or (255, 255, 255, 1.0)
    return over(ground, (255, 255, 255))


def accent(colours, more=()):
    """the accent for words and marks ON a card: the page's own if it reads there, else the first of `more` that does, else
    the card's ink."""
    card = card_of(colours)
    own = colours.get("accent")
    ink = colours.get("card-fg") or colours.get("fg") or "#111111"
    if card is None:
        return own or ink
    if own and reads(own, card) >= LEAST["accent"]:
        return own
    for c in more:
        if c and reads(c, card) >= GOOD:
            return c
    return ink


def others(S, themes):
    """a style's accents, those for its light pages first: what a card may borrow."""
    out = []
    for name in ("paper", "lemon", "ink"):
        out.append((themes.get(name) or {}).get("accent"))
    tok = S.get("tokens") or {}
    out.append(tok.get("accent2"))
    out.append(tok.get("alert"))
    return out


def palette(colours, more):
    """the colours of a card on a page with these colours, or None when the page's own ones read there."""
    card = card_of(colours)
    ink = colours.get("card-fg") or colours.get("fg")
    if card is None or not ink or reads(ink, card) < LEAST["fg"]:
        return None
    lost = []
    for key, least in LEAST.items():
        if colours.get(key) and reads(colours[key], card) < least:
            lost.append(key)
    if not lost:
        return None
    out = {}
    for key in ("fg", "muted", "accent", "bg", "line"):
        out[key] = colours.get(key) or ink
    if "fg" in lost:
        out["fg"] = ink
    if "muted" in lost:
        out["muted"] = mix(ink, card, 0.66)
    if "fg" in lost or "muted" in lost:                  # the card is the opposite of the ground: wells and gaps in it follow the card
        out["bg"] = mix(ink, card, 0.07)
        out["line"] = mix(ink, card, 0.2)
    out["accent"] = accent(colours, more)
    solid = over(rgba(out["accent"]) or (17, 17, 17, 1.0), card)
    out["on"] = "#111111" if reads("#111111", solid) >= reads("#ffffff", solid) else "#ffffff"
    dark = over(rgba(ink) or (17, 17, 17, 1.0), card)    # a chip in the card's ink
    out["chip-fg"] = mix(ink, card, 0.0)
    out["chip-muted"] = mix(ink, card, 0.3)
    spark = [colours.get("accent"), *more]
    out["chip-accent"] = out["chip-fg"]
    for c in spark:
        if c and reads(c, dark) >= GOOD:
            out["chip-accent"] = c
            break
    return out


def unchanged(colours):
    """a palette that leaves a page's own colours as they are, for a stage that reads on its cards inside a page that does not."""
    out = {}
    ink = colours.get("fg") or "#111111"
    for key in ("fg", "muted", "accent", "bg", "line"):
        out[key] = colours.get(key) or ink
    accent_now = rgba(out["accent"]) or (17, 17, 17, 1.0)
    out["on"] = "#111111" if reads("#111111", accent_now) >= reads("#ffffff", accent_now) else "#ffffff"
    out["chip-fg"] = out["fg"]
    out["chip-muted"] = out["muted"]
    out["chip-accent"] = out["accent"]
    return out


def mark(X, el, number, more):
    """the HTML of one element with a card palette written into every tag that sets page colours: the clip itself (it stands on
    the style's tokens) and the stages inside it that bring a theme of their own."""
    colours = dict(X.S.get("tokens") or {})
    marked = False

    def one(m):
        nonlocal marked
        style = m.group(2)
        if el[:m.start()].strip() and not SETS.search(style):
            return m.group(0)
        for v in VARIABLE.finditer(style):
            colours[v.group(1)] = v.group(2).strip()
        own = palette(colours, more)
        if own is None:
            if not marked:
                return m.group(0)
            own = unchanged(colours)
        marked = True
        extra = ""
        for name, value in own.items():
            extra += f"--cd-{name}:{value};"
        if style and not style.rstrip().endswith(";"):
            style += ";"
        return m.group(1) + style + extra + m.group(3) + f' data-cd="{number}"'

    out = TAG.sub(one, el)
    return out if marked else None


def fit(X, b, cid, n_els):
    """give the cards of the beat just built their own palette where the page's colours do not read on them."""
    if not b.get("fx"):
        return
    from h9 import aefx
    more = others(X.S, aefx.THEMES)
    pages = X.__dict__.setdefault("card_pages", {})
    beat = X.css_pages[-1]["i"] if X.css_pages else None
    keys = []
    for key, page in X.css_asked:
        if page == beat:
            keys.append(key)
    keys = tuple(sorted(keys))
    for k in range(n_els, len(X.els)):
        el = X.els[k]
        head = apart.ROOT_ID.match(el)
        if not head or not head.group(1).startswith(cid):
            continue
        number = pages.get(keys, len(pages) + 1)
        done = mark(X, el, number, more)
        if done is not None:
            pages[keys] = number
            X.els[k] = done


def grounds(css):
    """the selectors of one CSS part that paint a card, and those that paint a chip in the card's ink."""
    cards = []
    chips = []
    for head, block in apart.rules(css):
        if CARD.search(block):
            found = cards
        elif CHIP.search(block):
            found = chips
        else:
            continue
        for selector in apart.split_list(head):
            text = " ".join(selector.split())
            if text and "::" not in text and ":before" not in text and ":after" not in text:
                found.append(text)
    return cards, chips


def css(X):
    """one pair of rules for every group of marked pages."""
    out = []
    for keys, number in (X.__dict__.get("card_pages") or {}).items():
        cards = list(INLINE_CARD)
        chips = list(INLINE_CHIP)
        for key in keys:
            more_cards, more_chips = grounds(X.css_parts.get(key, ""))
            cards.extend(more_cards)
            chips.extend(more_chips)
        page = f':where([data-cd="{number}"] *)'
        out.append(f"{page}:where({', '.join(cards)}) {{ --fg:var(--cd-fg); --muted:var(--cd-muted); --accent:var(--cd-accent); "
                   f"--bg:var(--cd-bg); --line:var(--cd-line); --k-on:var(--cd-on); }}")
        out.append(f"{page}:where({', '.join(chips)}) {{ --fg:var(--cd-chip-fg); --muted:var(--cd-chip-muted); "
                   f"--accent:var(--cd-chip-accent); }}")
    return "\n".join(out)
