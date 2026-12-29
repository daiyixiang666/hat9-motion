"""Form-family lint: does the film keep changing the SHAPE of its information, or is it one centred phrase after
another?  Every effect / scene maps to a layout family in form_families.json (one table; new effects add a line).

  form-repeat   the same family on two neighbouring beats                                  (P1)
  slogan-share  share of beats that are full-frame slogans                                 (P1 above 25 %, P0 above 40 %;
                never for a single slogan, never P0 in a film of fewer than four beats)
  form-variety  fewer than 5 distinct families in a film longer than 60 s                  (P1)
  number-repeat two or more neighbouring beats that are each one big number + a small caption (P1)
                (the list is "number_hero" in form_families.json; a different family is not enough: key_card then
                side_stat are different families but the same picture)
  form-unknown  an effect or scene missing from the table (counted as its own family)      (warning)
form-repeat is not reported for one-world styles (WORLD) and footage-led styles (doc).

A slogan effect laid out beside the presenter (beat presenter "card" / "side") counts as "beside", not "slogan".
Used by review.py --video and brief.py check.
"""
import json
from pathlib import Path

TABLE_PATH = Path(__file__).resolve().with_name("form_families.json")
EXAMPLES = Path(__file__).resolve().parents[2] / "examples"

SLOGAN_P1 = 0.25
SLOGAN_P0 = 0.40
SHORT_FILM = 4
MIN_FAMILIES = 5
VARIETY_MIN_SECONDS = 60.0


def is_demo(vpath):
    """True for the films in this repo's own examples/ folder. They show one family of effects after another (all type
    effects, say), so a high slogan share is their subject: slogan-share is reported as P1 there, never as P0. It goes by
    the folder and not by a flag in video.json, so a real film cannot switch the gate off."""
    if vpath is None:
        return False
    return EXAMPLES in Path(vpath).resolve().parents


def load_table():
    return json.loads(TABLE_PATH.read_text(encoding="utf-8-sig"))


def presenter_positions(video):
    """where the presenter sits on each beat (None without a presenter layer), the way the build decides it:
    the film's presenter form, inheritance, and the auto-switch that keeps graphics off a full-frame face."""
    from h9 import presenter
    meta = video.get("meta") or {}
    portrait = str(meta.get("aspect", "9:16")) in ("9:16", "3:4", "4:5")
    out = []
    for place, forced in presenter.effective_places(video, portrait):
        out.append(place)
    return out


def style_chain(style):
    """the style and the bases it was derived from (style_kit), nearest first; [] when unknown."""
    if not style:
        return []
    try:
        from h9 import derive
        return list(derive.chain(style))
    except Exception:
        return [style]


FOOTAGE_LED = ("doc",)        # styles where every beat is a shot of real footage


def continuous_style(style):
    """True for a style built as one continuous set (it defines WORLD: atlas, chrome3d, iso3d, studio, clay) or led by
    footage (doc): form-repeat does not apply there."""
    for sid in style_chain(style):
        if sid in FOOTAGE_LED:
            return True
        try:
            from h9 import derive
            if hasattr(derive.load_base(sid), "WORLD"):
                return True
        except SystemExit:
            return False
    return False


def family_when(beat, table):
    """the family from table["fx_when"] when this beat's params match a rule there, else None."""
    spec = table.get("fx_when") or {}
    for rule in spec.get("rules", []):
        if rule.get("fx") != beat.get("fx"):
            continue
        ok = True
        for cond in rule.get("all", []):
            if not condition_holds(beat, cond):
                ok = False
        if ok:
            return rule.get("family")
    return None


def family_of(beat, table, position=None, style=None):
    """(family, known): the layout family of one beat. A style's own scenes are looked up in style_scenes first."""
    scene = beat.get("scene")
    if scene == "fx":
        name = beat.get("fx")
        fam = family_when(beat, table)
        if fam is None:
            fam = table["fx"].get(name)
        label = f"fx:{name}"
    else:
        name = scene
        fam = None
        own = table.get("style_scenes") or {}
        for sid in style_chain(style):
            fam = (own.get(sid) or {}).get(name)
            if fam:
                break
        if fam is None:
            fam = table["scenes"].get(name)
        label = f"scene:{name}"
    if fam is None:
        return label, False
    if fam == "slogan" and position in table.get("beside_when_presenter", []):
        fam = "beside"
    return fam, True


def condition_holds(beat, cond):
    """one {param, default, is | present} test against a beat's params."""
    name = cond.get("param")
    if cond.get("present"):
        return beat.get(name) is not None
    value = beat.get(name, cond.get("default"))
    return value == cond.get("is")


def is_hero_number(beat, table):
    """True when the beat's picture is one big number with a small caption (table["number_hero"])."""
    spec = table.get("number_hero") or {}
    scene = beat.get("scene")
    if scene != "fx":
        return scene in spec.get("scenes", [])
    name = beat.get("fx")
    if name in spec.get("fx", []):
        return True
    for rule in spec.get("when", []):
        if rule.get("fx") != name:
            continue
        ok = True
        for cond in rule.get("all", []):
            if not condition_holds(beat, cond):
                ok = False
        if ok:
            return True
    return False


def film_seconds(video, timeline=None):
    if timeline and timeline.get("duration"):
        return float(timeline["duration"])
    meta = video.get("meta") or {}
    if meta.get("duration"):
        return float(meta["duration"])
    last = 0.0
    for b in video.get("beats") or []:
        t = b.get("t")
        if isinstance(t, (int, float)):
            end = float(t) + float(b.get("d") or 0)
            if end > last:
                last = end
    return last


def beat_where(i, times):
    if i < len(times) and times[i] is not None:
        return f"#{i} {times[i]:.1f}s"
    return f"#{i}"


def lint(video, timeline=None, style=None, vpath=None):
    """[(level, rule, message)] for one video.json (timeline = the build's timeline.json, for beat times;
    style = the style it is built in, default meta.style; vpath = where the file is, see is_demo)."""
    from h9 import autoplan
    table = load_table()
    style = style or (video.get("meta") or {}).get("style") or "press"
    video = autoplan.as_built(video, timeline)
    beats = video.get("beats") or []
    found = []
    if not beats:
        return found
    positions = presenter_positions(video)
    times = []
    if timeline and timeline.get("beats"):
        for x in timeline["beats"]:
            times.append(x.get("t"))
    families = []
    unknown = []
    for i, b in enumerate(beats):
        fam, known = family_of(b, table, positions[i], style)
        families.append(fam)
        if not known and fam not in unknown:
            unknown.append(fam)

    if unknown:
        found.append(("WARN", "form-unknown", "不在 form_families.json 里（各算一个家族，请补表）：" + "、".join(unknown)))

    one_set = continuous_style(style)      # one world / one footage film: the same layout family all through is the design
    run_start = 0
    for i in range(1, len(families) + 1):
        same = i < len(families) and families[i] == families[i - 1]
        if same:
            continue
        run_len = i - run_start
        if run_len >= 2 and not one_set:
            fam = families[run_start]
            found.append(("P1", "form-repeat", f"{beat_where(run_start, times)} 起连续 {run_len} 个 beat 都是「{fam}」版式：换一种载体（贴人 / 图表 / 界面 / 比喻）"))
        run_start = i

    hero = []
    for b in beats:
        hero.append(is_hero_number(b, table))
    run_start = 0
    for i in range(1, len(hero) + 1):
        if i < len(hero) and hero[i] and hero[i - 1]:
            continue
        run_len = i - run_start
        if run_len >= 2 and hero[run_start]:
            found.append(("P1", "number-repeat", f"{beat_where(run_start, times)} 起连续 {run_len} 个 beat 都是大数字 + 小字：换一种载体（图表 / 比喻 / 截图 / 贴人）"))
        run_start = i

    n_slogan = 0
    for fam in families:
        if fam == "slogan":
            n_slogan += 1
    share = n_slogan / len(families)
    if n_slogan < 2:                       # one slogan is not "one phrase after another", however short the film
        share = 0.0
    short = len(families) < SHORT_FILM     # one to three beats: worth a hint, not a refusal
    if share > SLOGAN_P0 and not is_demo(vpath) and not short:
        found.append(("P0", "slogan-share", f"{n_slogan}/{len(families)} 个 beat（{share:.0%}）是全屏大字：最多 25%，其余换成贴人排版、数据、界面或比喻"))
    elif share > SLOGAN_P1:
        found.append(("P1", "slogan-share", f"{n_slogan}/{len(families)} 个 beat（{share:.0%}）是全屏大字（上限 25%）"))

    seconds = film_seconds(video, timeline)
    distinct = []
    for fam in families:
        if fam not in distinct:
            distinct.append(fam)
    if seconds > VARIETY_MIN_SECONDS and len(distinct) < MIN_FAMILIES:
        found.append(("P1", "form-variety", f"{seconds:.0f} 秒只用了 {len(distinct)} 种版式（{'、'.join(distinct)}）：至少 {MIN_FAMILIES} 种"))
    return found


def summary(video, style=None):
    """'slogan ×12 · ui ×3 …' for printing."""
    table = load_table()
    style = style or (video.get("meta") or {}).get("style") or "press"
    positions = presenter_positions(video)
    counts = {}
    order = []
    for i, b in enumerate(video.get("beats") or []):
        fam, _ = family_of(b, table, positions[i], style)
        if fam not in counts:
            counts[fam] = 0
            order.append(fam)
        counts[fam] += 1
    parts = []
    for fam in order:
        parts.append(f"{fam} ×{counts[fam]}")
    return " · ".join(parts)
