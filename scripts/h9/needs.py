"""What an effect cannot do without. A beat that leaves it out stops the build with one plain line, instead of a page
that shows nothing or words nobody wrote.

    check(b, i)          beat i with its effect ("skeleton": true draws the empty page on purpose)

"a|b" = one of the two is enough. An effect that is not listed asks for its content itself, or needs none.
"""
NEEDS = {
    # one line of type
    "apple_blur": ["text"], "blur_focus": ["text"], "burst": ["text"], "cartoon": ["text"], "diffuse": ["text"],
    "flip3d": ["text"], "glitch": ["text"], "impact": ["text"], "lockup": ["text"], "lower3": ["text"], "mask_up": ["text"],
    "match_cut": ["text"], "neon": ["text"], "pop": ["text"], "scramble": ["text"], "shine": ["text"], "slice_text": ["text"],
    "strike_fix": ["text"], "tracking": ["text"], "typewriter": ["text"], "vertical_title": ["text"], "write_on": ["text"],
    "black_slam": ["text|hits"], "ghost_type": ["text|ghost"], "handwrite": ["text|lines"], "stomp": ["words|text"],
    "flying_words": ["words|items"], "word_swap": ["words"], "text_pages": ["text|pages|paragraph"],
    "stack_build": ["lines|name|text"], "question_card": ["q|question|text"], "suspense": ["q|reveal|value"],
    "term_card": ["term|text"], "share_card": ["quote|text"], "opener": ["title|show|text"], "next_teaser": ["title|text"],
    "notice_card": ["title|body"], "news_flash": ["headline|text"], "chapter_breather": ["next"], "chapter_bar": ["chapters"],
    # figures
    "odometer": ["value"], "side_stat": ["values|value"], "key_card": ["values|value"], "dial": ["value|hours"],
    "icon_unit": ["value|share|groups|text"], "scale_compare": ["ratio|value"], "scan_field": ["ratio|value"],
    "seat_swarm": ["value|steps"], "number_pages": ["text|items"], "formula": ["terms"], "combo": ["hits|count"],
    "one_to_many": ["subject|one", "count|items|folder|names|lines"], "time_budget": ["total", "mine"],
    "bar_race": ["series|csv"], "stacked_bars": ["series|csv"], "bars_csv": ["csv"], "line_csv": ["csv"], "table": ["rows|csv"],
    "statement_table": ["items|csv"], "ranking": ["items"], "quadrant": ["items"],
    # lists and steps
    "list_stack": ["items"], "steps": ["items"], "pros_cons": ["pros|cons"], "beat_cut": ["items"], "qc_sheet": ["checks"],
    # screens, messages, documents
    "app_flow": ["screens"], "danmaku": ["items"], "comment_thread": ["items|comments|text"], "im_chat": ["messages|items"],
    "notify": ["items"], "search_box": ["query"], "form_fill": ["fields"], "poll_card": ["question|text", "options"], "receipt": ["items"],
    "deal_card": ["product|title"], "review_card": ["product|title|text"], "profile_card": ["people|name"],
    "sponsor_card": ["sponsor|title"], "email_card": ["subject|body"], "equity_tree": ["root", "holders|subs"], "logo_wall": ["logos"],
    "dialogue": ["lines"], "audio_quote": ["quote|words|audio"], "cite_article": ["headline|title|image|url"], "cite_paper": ["title|figure"],
    "cite_post": ["text|image"], "cite_quote": ["text"], "cite_stack": ["sources"], "host_point": ["card"],
    # pictures and clips
    "callout": ["points|text"], "cite_video": ["video|image"], "clip_style": ["video|image"], "cold_open": ["clips|title"],
    "collage": ["images|image|video"], "dual": ["image|img_h|img_v"], "earth_zoom": ["lon", "lat"], "footage": ["video|image"],
    "freeze_frame": ["video|image"], "hud_lock": ["image|video|text"], "interlude": ["clips|title|kicker"],
    "interview": ["video|image|q|a|name"], "media": ["items|images|media|video|image|src"], "mosaic": ["images|image|video"],
    "parallax": ["image|video|plate"], "pip": ["main"], "plate": ["image|video|text"], "podcast": ["show|episode|words|audio"],
    "portal": ["image|video", "image2|video2"], "scanline": ["text|image"], "scribble": ["text|image"],
}


def given(value):
    return value is not None and value != "" and value != [] and value != {}


def missing(b):
    """the fields the beat still has to write: ["text"], ["words|text"], …"""
    out = []
    for group in NEEDS.get(b.get("fx"), []):
        found = False
        for name in group.split("|"):
            if given(b.get(name)):
                found = True
        if not found:
            out.append(group)
    return out


def check(b, i):
    if b.get("skeleton") is True:
        return
    lacks = missing(b)
    if not lacks:
        return
    names = []
    for group in lacks:
        names.append(" 或 ".join(f'"{name}"' for name in group.split("|")))
    place = f"beat {i}（第 {i + 1} 段）" if i is not None else "这一段"
    raise SystemExit(f"{place}的效果 {b['fx']} 没写内容，还缺 {'，和 '.join(names)}。写法和例子：hat9.py fx {b['fx']}")
