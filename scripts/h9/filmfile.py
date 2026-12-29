"""Reading a film's script (video.json). What is wrong with it is said in plain words, with the place, not as a traceback.

    video = filmfile.read(path)                  the file as it stands
    filmfile.check(video, needs_scene)           beats is a list of {…}, and every beat names its picture
    filmfile.check_times(times, whole)           every beat lasts a while, in the order of the film
"""
import json
from pathlib import Path

SHAPE = '整条片子写成 {"meta": {…}, "beats": [{…}, {…}]}，每一段画面是 beats 里的一项（写法见 references/video-json.md）'


def read(path):
    path = Path(path)
    if not path.is_file():
        raise SystemExit(f"找不到 {path}")
    text = path.read_text(encoding="utf-8-sig")
    try:
        video = json.loads(text)
    except json.JSONDecodeError as error:
        lines = text.split("\n")
        line = lines[error.lineno - 1]
        start = max(0, error.colno - 25)
        near = line[start:error.colno + 15].strip()
        raise SystemExit(f"{path.name} 第 {error.lineno} 行第 {error.colno} 个字附近写法不对：{near}\n"
                         "  常见的原因：最后一项后面多了一个逗号，两项之间少了逗号，引号没有成对，文字里的英文引号前面没加 \\") from None
    if not isinstance(video, dict):
        raise SystemExit(f"{path.name} 最外面要是一对花括号：{SHAPE}")
    if not isinstance(video.get("meta", {}), dict):
        raise SystemExit(f"{path.name} 的 meta 要写成 {{…}}：{SHAPE}")
    return video


def check(video, needs_scene=True):
    """a beat that names an effect needs no "scene" beside it"""
    beats = video.get("beats")
    if not isinstance(beats, list) or not beats:
        raise SystemExit(f"video.json 里没有 beats：{SHAPE}")
    for i, b in enumerate(beats):
        if not isinstance(b, dict):
            raise SystemExit(f'beat {i}（第 {i + 1} 段）要写成 {{"t": 0, "scene": …}} 这样的一项，现在写的是「{str(b)[:30]}」')
        if b.get("fx") and not b.get("scene"):
            b["scene"] = "fx"
        if needs_scene and not b.get("scene"):
            raise SystemExit(f'beat {i}（第 {i + 1} 段）没写用什么画面：加上 "scene"（这个风格自带的画面）或者 "fx"（一个效果的名字）')


def no_start(i):
    raise SystemExit(f'beat {i}（第 {i + 1} 段）不知道从哪里开始：给它写上 "t"（第几秒，或者 "@念到的词"），或者给它前面一段写上 "d"（秒数）')


def check_times(times, whole):
    for i, (t, d) in enumerate(times):
        if d > 0:
            continue
        if i + 1 < len(times):
            raise SystemExit(f"beat {i}（第 {i + 1} 段）从 {t:.2f} 秒开始，它的下一段却从 {times[i + 1][0]:.2f} 秒开始：beats 要按时间先后写")
        if whole > 0:
            raise SystemExit(f"全片只有 {whole:.2f} 秒，最后一段（beat {i}）却从 {t:.2f} 秒才开始：改 meta.duration，或者把这一段提前")
        raise SystemExit(f'不知道片子到哪里结束：给最后一段（beat {i}，从 {t:.2f} 秒开始）写上 "d"（秒数），或者在 meta 里写 "duration"（全片秒数）')
