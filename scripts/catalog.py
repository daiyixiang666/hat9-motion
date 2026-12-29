#!/usr/bin/env python3
"""Effect catalog: cut every effect out of the showcase reel as a looping preview, and write docs/effects.md.

  python3 scripts/catalog.py [--recut] [--gif]   (needs examples/aefx/renders/reel_16x9.mp4 [+ reel_9x16.mp4])
  python3 scripts/catalog.py --add=fx5_hooks,fx5_camera   (only those demo reels, added to the existing lists)
  python3 scripts/catalog.py --add=fx7_type --list   (the lists only: no preview is cut, the reel need not be rendered)
  -> assets/previews/fx/<name>.webp (+ .gif)   and   docs/effects.md, gallery/effects.json, gallery/llms.txt
A hand-written card in references/effects/ is never overwritten; previews already cut from the same render are kept.
An effect without an entry in SUIT / DUR / PIT below takes its sentence, length, look and pitfalls from its card.
"""
import json, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
sys.path.insert(0, str(HERE))
from h9 import aefx, fx as hfx  # noqa: E402

EX = SKILL / "examples" / "aefx"
OUT = SKILL / "assets" / "previews" / "fx"
DOC = SKILL / "docs" / "effects.md"
CARDS = SKILL / "references" / "effects"
FLAGS = ("--gif", "--recut", "--list")
for arg in sys.argv[1:] if Path(sys.argv[0]).name == Path(__file__).name else []:   # a typo or --help must not start a full run
    if arg in ("-h", "--help"):
        raise SystemExit(__doc__)
    if arg not in FLAGS and not arg.startswith("--add="):
        raise SystemExit(f"catalog.py: 不认识的参数 {arg}（可用：{'、'.join(FLAGS)}、--add=<示例,…>）")
GIF = "--gif" in sys.argv          # webp only by default (GitHub renders animated webp); --gif adds fallbacks
RECUT = "--recut" in sys.argv      # cut every preview again (default: only previews missing or older than their render)
ADD = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--add=")), None)   # --add=fx5_hooks,…: only these
# demo reels are read; their effects / transitions are ADDED to the existing docs/effects.md, gallery/effects.json and
# gallery/llms.txt (nothing already listed is dropped; categories of listed effects are refreshed)
LIST_ONLY = "--list" in sys.argv    # with --add: write the lists, cut no preview
GALLERY = SKILL / "gallery"
CAT = {   # gallery filter categories
    "字效": ["pop", "mask_up", "tracking", "blur_focus", "apple_blur", "typewriter", "scramble", "write_on", "flip3d", "slice_text", "shine",
             "glitch", "neon", "stomp", "match_cut", "impact", "ghost_type", "lockup"],
    "图形": ["burst", "cartoon", "gooey", "diffuse"],
    "照片": ["parallax", "mosaic", "collage", "portal", "callout", "text_mask"],
    "数据": ["odometer", "bars", "line_draw", "donut", "timeline"],
    "地图": ["earth_zoom", "map_route"],
    "界面": ["notify", "lower3", "triple", "chat", "hud_lock", "glass", "comment_thread", "im_chat", "danmaku", "receipt"],
    "结构": ["list_stack", "steps", "ranking", "pros_cons", "quadrant", "countdown", "chapter_bar"],
    "素材": ["media"],
    "引用": ["cite_pdf", "cite_paper", "cite_article", "cite_quote", "cite_post", "cite_video", "cite_stack"],
    "屏幕": ["scroll_shot", "screencast", "spotlight", "code"],
    "人物": ["profile_card", "equity_tree"],
    "节奏": ["breather", "interlude", "suspense", "cold_open", "beat_cut", "reaction", "loading", "think_loop", "chapter_breather"],
}
CAT["字效"] += ["term_card", "word_swap"]
CAT["数据"] += ["table", "statement_table", "waterfall", "scale_compare", "bar_race", "stacked_bars", "formula", "bars_csv", "line_csv"]
CAT["地图"] += ["china_map"]
CAT["屏幕"] += ["dual"]
def cat_of(fx): return next((k for k, v in CAT.items() if fx in v), "其他")
STYLE_NAMES = {"reel": "动效库", "press": "财经刊", "poster": "瑞士海报", "zine": "拼贴杂志", "screen": "AI 工具台", "hud": "暗场",
               "doc": "实拍纪录", "papercut": "剪纸", "sketch": "手绘白板", "ink": "水墨国风", "flat": "扁平插画", "pixel": "像素复古",
               "riso": "孔版印刷", "yuefen": "月份牌国货", "editorial": "影像杂志", "title": "片头字幕", "bauhaus": "包豪斯构成",
               "thread": "一线长卷", "teleshop": "电视购物", "vapor": "蒸汽波桌面", "minimal": "极简讲述"}


CUT_MAX = 1_700_000        # bytes: a preview over this is cut again with 12 fps, quality 60 and at most CUT_SECONDS
CUT_SECONDS = 5.0


def cut(src, t, d, dst, w=480, fps=15, quality=72, smaller=False):
    """one effect -> animated webp (small, via Pillow) + gif (universal); a little trimmed off each end of the beat."""
    import tempfile
    from PIL import Image
    a, dur = t + 0.12, max(0.6, d - 0.3)
    vf = f"fps={fps},scale={w}:-2:flags=lanczos"
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.2f}", "-t", f"{dur:.2f}", "-i", str(src), "-vf", vf, f"{td}/f%04d.png"], check=True)
        frames = [Image.open(p).convert("RGB") for p in sorted(Path(td).glob("f*.png"))]
        frames[0].save(dst.with_suffix(".webp"), save_all=True, append_images=frames[1:], duration=int(1000 / fps), loop=0, quality=quality, method=5)
    size = dst.with_suffix(".webp").stat().st_size
    if size > CUT_MAX and not smaller:              # a heavy picture (grain, many small things): once more, lighter
        cut(src, t, min(d, CUT_SECONDS + 0.3), dst, w, fps=12, quality=60, smaller=True)
        return
    if not GIF: return
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.2f}", "-t", f"{dur:.2f}", "-i", str(src), "-vf", f"{vf},split[s0][s1];[s0]palettegen=max_colors=96[p];[s1][p]paletteuse=dither=bayer:bayer_scale=4", "-loop", "0", str(dst.with_suffix(".gif"))], check=True)


SUIT = {
    "mask_up": "任何标题、两行观点", "tracking": "电影感标题、一个词", "apple_blur": "结论、产品口吻的判断句",
    "typewriter": "提示词、命令、搜索", "scramble": "技术名词、英文代号", "write_on": "关键词、签名、毛笔字", "flip3d": "账号名、章节名",
    "shine": "收尾、品牌", "glitch": "出错、警告、反转", "neon": "夜景、潮流、店招", "stomp": "节奏快的一句话、金句拆字", "match_cut": "一个词贯穿多个场景",
    "impact": "重点结论、冲击句", "ghost_type": "章节标题 + 小字说明", "lockup": "中英双语标题、字体展示", "burst": "爆款、数字揭晓、强调",
    "cartoon": "搞笑、吐槽、意外", "gooey": "合并、碰撞、两者关系", "diffuse": "安静的过渡、情绪句", "parallax": "开场大图、人物故事",
    "mosaic": "大量案例、作品合集", "collage": "资料拼贴、证据", "portal": "从一个画面进入另一个话题", "callout": "指出图里的细节",
    "odometer": "任何数字、比例", "notify": "平台反馈、增长、消息", "lower3": "人物 / 账号介绍、结尾", "triple": "片尾求三连 / 关注",
    "earth_zoom": "地点揭晓、「在哪里」、开场定位", "map_route": "路线、物流、扩张、从 A 到 B", "bars": "逐年对比、排行、增长 / 下滑",
    "line_draw": "趋势、增长曲线、穿过零线的变化", "donut": "占比、构成、「一半以上」", "timeline": "发展历程、关键年份、复盘",
    "chat": "问 AI、对话、提示词演示", "hud_lock": "锁定目标、指出关键人 / 物、选址", "glass": "一个核心数字浮在实拍上",
    "text_mask": "一个关键词 + 实拍，转场进入画面",
}
DUR = {"stomp": "按口播，每词 0.3–0.5 秒", "portal": "2.5–3 秒", "mosaic": "2.5–3 秒", "match_cut": "2–3 秒（每 0.22 秒一切）", "parallax": "2–4 秒",
       "earth_zoom": "3–4 秒", "map_route": "3–4 秒", "bars": "3 秒起，每多 5 根 +0.5 秒", "line_draw": "3–4 秒", "timeline": "每个节点 ≥ 0.5 秒",
       "chat": "一问一答 3.5 秒；每多一条 +1 秒", "hud_lock": "3 秒", "text_mask": "3 秒（多图每张 ≥ 0.15 秒）"}
PIT = {
    "parallax": "需要先抠图 + 修补背景板（scripts/cutout 流程）；主体太小时视差不明显。",
    "stomp": "词太长会自动缩字号；一页最好 2–4 个字。",
    "portal": "x / y 要对准画面里的「洞」（瞳孔、杯口、窗）；竖屏裁切后坐标会变。",
    "callout": "竖屏时图片裁切不同，x / y 要按竖屏重新给。",
    "match_cut": "每个画面的底色和字色是成对设计的，换图时保持一深一浅交替。",
    "write_on": "笔画描边依赖字体轮廓；毛笔字体（马善政）效果最好。",
    "ghost_type": "虚影字是故意半透明的，check 时已标记为允许重叠。",
    "earth_zoom": "只画陆地不画国界；需要国界时必须换中国视角数据并核对标准地图。d3 / topojson 走 jsdelivr，渲染机要能联网。",
    "map_route": "途经点决定线走哪条走廊，只给起终点会画成大圆航线；跨日期变更线的路线会自动以路线为中心。",
    "bars": "超过 10 根（竖屏 7 根）或标签很长时自动改横向；负数挂在零线下方并换浅色；大于 10 万自动换算万 / 亿。",
    "line_draw": "点很多时横轴标签自动隔几个显示；有负数时画零线，面积填到零线。",
    "donut": "segments 会按总和归一化，最多 6 段。",
    "chat": "文字太多时字号会缩到 2vmin，再多就让旧消息上滚出窗口。",
    "hud_lock": "竖屏会裁图，用 v: {x, y, w, h, ox} 单独给竖屏的框和裁切位置。",
    "glass": "用视频做背景时卡片的模糊依赖 backdrop-filter，渲染里已验证有效。",
    "text_mask": "多图时每张图在字里切换；没有图时用强调色渐变填字、不做穿透。",
}


REELS = [EX] + [SKILL / "examples" / d for d in ("media", "cite", "structure", "data", "screens", "social", "pacing",
                                                   "avmedia", "text2", "charts2", "docs2", "ui2", "genre", "pipeline2", "fx2", "fx3", "fx4",
                                                   "fx5_hooks", "fx5_camera", "fx5_light", "fx5_physics", "fx5_voicetype", "fx5_transitions",
                                                   "fx6_ui", "fx7_paths", "fx7_optical", "fx7_ambient", "fx7_photo", "fx7_measures", "fx7_cards",
                                                   "fx7_type", "fx7_ai", "fx7_toys", "fx7_science", "fx7_transitions",
                                                   "keyinfo", "metaphor", "beatsync", "ui_capture",
                                                   "fx8_data", "fx8_machine", "fx8_matter", "fx8_type", "fx8_particle", "fx8_sim", "fx8_world", "fx8_covers", "fx8_rhythm")]   # every demo reel that feeds the gallery


def beats():
    """(beat, reel_16x9, reel_9x16, style) across every rendered demo reel. The per-style reels (scripts/style_reels.py,
    examples/styled-<style>/) come first, so a card is cut from the style it is meant to be shown in; effects without
    a styled render fall back to the original reels (the default `reel` look)."""
    for ex in sorted((SKILL / "examples").glob("styled-*")):
        if ADD is not None: break
        sid = ex.name[len("styled-"):]
        vj, r = ex / "video.json", ex / "renders" / f"{sid}_16x9.mp4"
        if not (vj.exists() and r.exists()): continue
        for b in json.loads(vj.read_text(encoding="utf-8-sig"))["beats"]:
            yield b, r, ex / "renders" / f"{sid}_9x16.mp4", sid
    for ex in REELS:
        if ADD is not None and ex.name not in ADD: continue
        vj = ex / "video.json"
        if not vj.exists(): continue
        sid = reel_style(ex)
        sid_v = reel_style_v(ex, sid)
        r = ex / "renders" / f"{sid}_16x9.mp4"
        r_v = ex / "renders" / f"{sid_v}_9x16.mp4"
        if not r.exists() and not LIST_ONLY and not all_cut(ex): continue
        for b in timed(ex, json.loads(vj.read_text(encoding="utf-8-sig"))["beats"], sid):
            if ex.name in ONLY and b.get("fx") not in ONLY[ex.name]:     # a showcase film: only its own kit gets cards
                if b.get("tr") in TR_LABEL:                                # … and its transitions get theirs
                    yield dict(b, _tr_only=True), r, r_v, sid
                continue
            if b.get("card") is False: continue                                  # a beat that is not the effect's showcase
            yield b, r, r_v, sid


def all_cut(ex):
    """a demo film that is not rendered here, but whose previews are all in the repository: its rows stay in the lists."""
    for b in json.loads((ex / "video.json").read_text(encoding="utf-8-sig"))["beats"]:
        fx = b.get("fx")
        if ex.name in ONLY and fx not in ONLY[ex.name]: continue
        if fx and not (OUT / f"{fx}.webp").exists():
            return False
    return True


def reel_style(ex):
    """the style a demo reel is rendered in: reel (renders/reel_16x9.mp4), or a showcase film shot in its own
    style (meta.style, e.g. examples/fx5_hooks in press) when only that render exists."""
    if (ex / "renders" / "reel_16x9.mp4").exists():
        return "reel"
    sid = json.loads((ex / "video.json").read_text(encoding="utf-8-sig")).get("meta", {}).get("style") or "reel"
    if not (ex / "renders" / f"{sid}_16x9.mp4").exists():
        found = sorted((ex / "renders").glob("*_16x9.mp4"))
        if found:
            sid = found[0].name[:-len("_16x9.mp4")]
    return sid


def reel_style_v(ex, sid):
    """the style of the 9:16 render: the same as the 16:9 one, or the only 9:16 render there is (some demo reels
    show each aspect in a style of its own, e.g. examples/fx7_type: reel in 16:9, press in 9:16)."""
    if (ex / "renders" / f"{sid}_9x16.mp4").exists():
        return sid
    found = sorted((ex / "renders").glob("*_9x16.mp4"))
    if found:
        return found[0].name[:-len("_9x16.mp4")]
    return sid


def timed(ex, beats, sid="reel"):
    """beats with their resolved start / length: a chained beat (no "t") takes them from the reel's build
    (build/<style>_16x9/timeline.json), else from the beat before it."""
    tl = ex / "build" / f"{sid}_16x9" / "timeline.json"
    times = json.loads(tl.read_text(encoding="utf-8-sig"))["beats"] if tl.exists() else []
    out = []
    end = 0.0
    for i, b in enumerate(beats):
        if "t" not in b or "d" not in b or isinstance(b["t"], str):
            b = dict(b)
            if isinstance(b.get("t"), str): del b["t"]       # a cue ("@词"): the build resolved it
            if i < len(times) and len(times) == len(beats):
                b.setdefault("t", times[i]["t"])
                b.setdefault("d", times[i]["d"])
            else:
                b.setdefault("t", end)
                b.setdefault("d", 4.0)
        end = float(b["t"]) + float(b["d"])
        out.append(b)
    return out

SUIT.update({
    "media": "任意张数的图片 / 视频：1 张、3 张、200 张各是一种编排",
    "cite_pdf": "引用判决书、报告、财报原文", "cite_paper": "引用论文", "cite_article": "引用新闻报道", "cite_quote": "引用某人说过的话",
    "cite_post": "引用一条社交帖子", "cite_video": "引用别人的视频片段", "cite_stack": "多个信源交叉验证",
    "list_stack": "「三个原因」「四个要点」、清单、结尾总结", "steps": "教程、流程、「三步做出……」", "ranking": "盘点、年度十大、门店 / 销量排行",
    "term_card": "名词解释、概念、术语", "word_swap": "「不是 A，是 B」「它能做 X / Y / Z」", "pros_cons": "测评、优缺点、该不该",
    "quadrant": "定位、谁在哪个位置、2×2 矩阵", "countdown": "「给你 5 秒」、悬念、倒数", "chapter_bar": "目录、第几部分、章节过渡",
    "table": "多年财务、对比清单、参数表", "statement_table": "利润表 / 资产负债表里的一行", "waterfall": "从收入一路扣到净利",
    "scale_compare": "「相当于 N 个…」「绕赤道 N 圈」", "bar_race": "排名随时间变化、超车", "stacked_bars": "构成变化、占比",
    "formula": "一个比率怎么算出来", "bars_csv": "手上只有一张表格",
    "scroll_shot": "长截图、网页、长聊天记录", "screencast": "真实录屏、教程、产品演示", "spotlight": "「看这里」「只看这一行」", "code": "代码、命令行、改动前后",
    "comment_thread": "评论区截图、热评", "im_chat": "聊天记录、对话证据", "danmaku": "弹幕刷屏、高能时刻", "receipt": "小票、账单、客单价",
    "profile_card": "人物介绍、创始人、管理层", "equity_tree": "股权穿透、组织架构", "china_map": "省份对比、分级设色、门店撒点",
    "breather": "金句后的停顿、留白", "interlude": "章节之间的空镜、纯音乐段", "suspense": "「答案是……」揭晓数字", "cold_open": "片头先画面后说话",
    "beat_cut": "音乐卡点、快节奏蒙太奇",
})
DUR.update({
    "media": "1–3 张 3–4 秒，几十张以上 4–6 秒", "list_stack": "每条 0.6–1 秒 + 1 秒", "steps": "每步 0.6–1 秒 + 1 秒", "ranking": "每条 0.4–0.6 秒 + 第 1 名 1.5 秒",
    "word_swap": "每个词 0.5–0.8 秒", "countdown": "每下 0.5–1 秒", "term_card": "3.5–5 秒", "table": "3.5–5 秒", "statement_table": "4–5 秒", "waterfall": "4–6 秒",
    "scale_compare": "4–5 秒", "bar_race": "每个时间点 1.5–3 秒", "stacked_bars": "4–5 秒", "formula": "3.5–4.5 秒", "scroll_shot": "每个停点 1–1.5 秒",
    "screencast": "跟录屏一样长（3–10 秒）", "code": "3–6 秒（行多就更长）", "comment_thread": "3.5–5 秒", "im_chat": "4–6 秒", "equity_tree": "4–5 秒", "china_map": "4–5 秒",
    "cite_pdf": "4–5 秒", "cite_video": "跟引用片段一样长", "cite_stack": "每个信源 1–1.5 秒",
    **{k: "1–8 秒（按时长伸缩）" for k in ("breather", "interlude", "cold_open")},
    "suspense": "悬停 1–3 秒最佳", "beat_cut": "按小节，100 bpm 每拍 0.6 秒",
})
PIT.update({
    "media": "items 可以混放图片和视频；几十张以上用缩略图拼图，视频只显示静帧。",
    "cite_pdf": "quote 要和 PDF 里的原文一字不差才能定位；扫描件用 box 手动框。", "cite_video": "视频要能逐帧定位（mp4 / webm）；字幕写原话或描述，别编台词。",
    "list_stack": "条目里的「：」会把后半句拆成小字说明；不想拆就用 [\"整句\", \"\"]。", "ranking": "第 1 名放在 items 第一个；默认先显示问号卡再翻开，hide_top: false 关掉。",
    "countdown": "问题用 question（label 是画廊页脚）。", "quadrant": "x、y 是 0–100 的相对位置，不是原始数值。", "word_swap": "replace 模式只用前两个词。",
    "table": "行数超过上限会折叠；高亮用首列文字比用序号稳。", "statement_table": "负数写成负值即可，显示时自动加括号；值单位用 unit 写明。",
    "waterfall": "最后一行留空就自动算合计；kind 用 sub 插小计。", "scale_compare": "ratio 自己算好写进去，method 写明换算口径。", "bar_race": "不同公司的财年口径要在 note 里写明。",
    "scroll_shot": "停点用 heading / find 时，截图旁要有 webpage.mjs 生成的同名 .json。", "screencast": "clicks 里的 t 是录屏里的秒数，at 是这一拍里的秒数或 \"@关键词\"。",
    "code": "文件参数叫 file（src 是页脚来源）。", "china_map": "需要中国视角数据和南海诸岛附图（已内置）；各省数据要能引用来源。",
    "profile_card": "单人的一句话简介用 bio，line 是口播字幕。", "cold_open": "配音要整体后移（meta.lead），否则会压在开场上。",
    "beat_cut": "要有 meta.bpm 或 beats，否则按 0.5 秒切。", "suspense": "揭晓用 at: \"@词\"，否则在 62% 处。",
})

# ---- second wave (0.7)
CAT["音视频"] = ["pip", "freeze_frame", "speed_ramp", "footage", "audio_quote", "podcast", "talking_head", "host_point"]
SUIT.update({
    "pip": "图形 / 素材占满屏时主持人缩进角落", "freeze_frame": "「停一下，看这里」、关键瞬间标注", "speed_ramp": "慢放看细节、快进跳过",
    "footage": "采访切片、自带字幕的素材", "audio_quote": "引用一段原声、某人在节目里说的话", "podcast": "播客切片、对谈节目",
    "talking_head": "口播段落、Vlog、关键词贴纸", "host_point": "主持人指着数字 / 结论 / 图里的细节",
})
DUR.update({
    "pip": "4–8 秒（缩窗在前 30%）", "freeze_frame": "5–7 秒（定格 2.4–3.4 秒）", "speed_ramp": "按变速后的长度，常见 4–6 秒",
    "footage": "跟素材一样长", "audio_quote": "跟引用的原声一样长 + 0.8 秒", "podcast": "跟切片一样长 + 0.8 秒",
    "talking_head": "每个贴纸 ≥ 0.8 秒，每个插入 2–2.5 秒", "host_point": "5–6 秒",
})
PIT.update({
    "pip": "主画面是自带页眉的成片时，kicker 标签会叠在原片标题上，别加 kicker。",
    "freeze_frame": "box 是原片画面的百分比；先截一帧看准再写，别猜。",
    "speed_ramp": "ramp 用原片秒数；慢放要素材本身有动作，静止镜头慢放看不出来。",
    "footage": "subs:auto 是启发式；原片自带页眉 / 大标题时直接写 subs，并用 zoom 推掉页眉。",
    "audio_quote": "words.json 必须是这段音频自己的时间戳；没有就写 quote（原话，一字不改）。",
    "podcast": "多人 turns 需要真实多人音频；拿单人旁白做多人只能标「示意」。",
    "talking_head": "贴纸每分钟别超过 2–3 个（bench_cn）；8 个只用于压力测试。",
    "host_point": "图片卡的 box 写原图百分比，裁切会自动朝框的方向。",
})
CAT["字效"] += ["text_pages", "vertical_title", "flying_words", "black_slam", "scribble"]
CAT["数据"] += ["number_pages", "combo"]
CAT["结构"] += ["question_card"]
CAT["引用"] += ["scanline"]
SUIT.update({
    "text_pages": "一段话要完整读完（背景介绍、原文、长引用、外文原句）", "question_card": "先抛问题再揭晓（选择题 / 翻面答案）",
    "vertical_title": "国风片名、古文原句、竖排标题", "flying_words": "一串关键词汇成一个结论、开场关键词",
    "number_pages": "一句话里很多数字（财报、快讯）", "combo": "连续累加的次数 / 门店数 / 点赞数",
    "black_slam": "最重的一句结论、反转、冲击金句", "scribble": "推翻一个常见误解、在原文 / 截图上圈重点",
    "scanline": "在文件 / 截图里逐条找出关键句",
})
DUR.update({
    "text_pages": "每句 1.2–2 秒（80–200 字约 6–12 秒，按口播）", "question_card": "4.5–6 秒（揭晓前留 ≥ 1.5 秒）",
    "vertical_title": "title 3–4 秒；classical 5–6 秒", "flying_words": "4–5 秒（每词 0.4–0.6 秒）",
    "number_pages": "每个数字 0.5–0.8 秒（十个数字约 7–8 秒）", "combo": "4–5 秒",
    "black_slam": "3–4 秒（有 hits 时每词 0.3–0.4 秒）", "scribble": "4–5 秒", "scanline": "5–6 秒（每块约 0.6 秒）",
})
PIT.update({
    "text_pages": "长段落用 at 和口播逐句对齐；阿拉伯文 / 希伯来文目前用系统字体。",
    "question_card": "答案要可查；选项 ≤ 5 字才横排。",
    "vertical_title": "古文用通行版本，繁体原文里不要混简体字。",
    "number_pages": "数字口径一致、可查；约数在 src 里注明。",
    "combo": "count 写真实总数；超过逐次显示的上限时计数器按步跳。",
    "black_slam": "一条片子用一两次，多了就不重了。",
    "scribble": "target 要是原文里真实存在的词；图片模式的 box 用百分比。",
    "scanline": "box 要对准原图里的真实位置；标签只是摘要，原文才是证据。",
})
CAT["数据"] += ["icon_unit", "scatter", "funnel", "radar", "then_now", "gantt"]
CAT["地图"] += ["area_overlay", "map_timeline", "street_map"]
CAT["结构"] += ["decision_tree", "converge", "choose_one"]
SUIT.update({
    "icon_unit": "普及率、占比（每 100 人里有几个）", "scatter": "两个指标的关系（店数对收入、价格对销量）",
    "funnel": "转化漏斗、层层筛选", "radar": "多维能力对比（两三家）", "then_now": "今昔对比、前后变化",
    "choose_one": "选择题、先猜再揭晓", "converge": "多个来源汇成一个总数", "gantt": "排期、阶段、并行任务",
    "decision_tree": "如果……就……、判断流程", "area_overlay": "面积有多大（把 A 叠到 B 上）",
    "map_timeline": "逐年扩张、城市名单按年份", "street_map": "街区、门店位置、步行路线（示意或自带数据）",
})
DUR.update({
    "icon_unit": "4–5 秒", "scatter": "4.5–6 秒（点多就更长）", "funnel": "4–5 秒", "radar": "4–5 秒", "then_now": "4–5 秒",
    "choose_one": "4.5–6 秒", "converge": "4.5–6 秒", "gantt": "4.5–6 秒", "decision_tree": "5–6 秒",
    "area_overlay": "5–6 秒", "map_timeline": "6–8 秒（年份多就更长）", "street_map": "5–6 秒",
})
PIT.update({
    "funnel": "mode=share 用于互相包含的人群（不是严格的转化）；conv 才是逐层转化。",
    "radar": "每根轴各自归一，图形只看相对强弱；具体数值看标注。",
    "area_overlay": "面积写官方数字（area）；轮廓只是图。小国家用自带 10m GeoJSON 更准。",
    "map_timeline": "年份和坐标要真实可查；始终带南海诸岛附图。",
    "street_map": "不抓取街道数据：只用你给的 GeoJSON；示意图要加 mock。",
    "then_now": "两个数字口径要一致（同一指标、同一单位）。",
})
CAT["界面"] += ["app_flow", "form_fill", "search_box"]
CAT["屏幕"] += ["cursor"]
CAT["照片"] += ["turntable"]
CAT["人物"] += ["relation_graph", "dialogue", "interview"]
SUIT.update({
    "app_flow": "App 教程、「三步做出……」、新手引导", "cursor": "在截图 / 录屏上指给观众看：点哪里、拖什么、输入什么",
    "form_fill": "「发布前要勾选什么」「这个设置一定要打开」", "turntable": "产品亮相、单品拆解、参数卖点",
    "search_box": "「我搜了一下」、查一手来源", "relation_graph": "谁投资谁、背后都是谁、阵营关系",
    "dialogue": "采访、对谈、两个人的观点交锋", "interview": "访谈 / 播客切片、嘉宾金句",
})
DUR.update({
    "app_flow": "每屏 1.2–1.8 秒（3 屏约 5 秒）", "cursor": "每个动作 0.8–1.2 秒 + 1 秒", "form_fill": "每个字段 0.6–1 秒 + 按钮 1.4 秒",
    "turntable": "4–6 秒", "search_box": "4.5–6 秒（有结果时）", "relation_graph": "每条边 0.5–0.7 秒 + 高亮 1.5 秒",
    "dialogue": "每句 1–1.5 秒", "interview": "4–8 秒（跟片段一样长）",
})
PIT.update({
    "app_flow": "截图和生成页可以混用；tap 是 0–1 的相对坐标；生成页别写真实 App 名字和 logo。",
    "cursor": "path 的坐标是相对原图的（0–1 或原图像素）；静态截图点了不会变，要变化请换成录屏或几张截图。",
    "form_fill": "字段超过 6 个请给 6 秒以上；AI 声明这类开关用 toggle + note 写明平台要求。",
    "turntable": "单张图是伪 3D 摇摆，不是真转；要真转请给多视角 views。抠图（透明底）效果最好。",
    "search_box": "结果写真实标题和网址；示意页面请加 mock；hl 默认取查询里的词。",
    "relation_graph": "金额写清口径和截止时间（src）；不确定的关系用「示意」，别编。",
    "dialogue": "台词要么是真实原话（写 src），要么标 mock「示意对话」；超过 6 句请把时长放到 6 秒以上。",
    "interview": "q / a 要是嘉宾真实说过的话，或标 mock；竖版素材用 focus 选人脸位置。",
})
CAT["类型"] = ["review_card", "news_flash", "deal_card", "next_teaser", "opener", "sponsor_card", "share_card", "poll_card", "clip_style"]
SUIT.update({
    "review_card": "测评、打分、该不该买", "news_flash": "刚刚 / 快讯 / 某公司宣布", "deal_card": "带货、价格对比、限时优惠",
    "next_teaser": "片尾预告下一期", "opener": "系列栏目每期开头 3 秒", "sponsor_card": "口播广告位、恰饭段落",
    "share_card": "结尾金句、可截图转发的结论", "poll_card": "引导评论、你会选哪个", "clip_style": "直播 / 访谈切片包装",
})
DUR.update({
    "review_card": "4.5–6 秒", "news_flash": "4.5–6 秒（滚动条越长越好看）", "deal_card": "4.5–6 秒", "next_teaser": "3.5–5 秒",
    "opener": "3–4.5 秒", "sponsor_card": "4–6 秒（圆环按拍长倒数）", "share_card": "4–5 秒（快门在拍末前 1.1 秒）",
    "poll_card": "4–5 秒", "clip_style": "跟素材一样长（3–8 秒）",
})
PIT.update({
    "review_card": "分数要有出处，没有就写 note: 示意数据；stars: false 关掉星级。",
    "news_flash": "items / ticker 必须是可查的事实并写 src；time 写发布日期，不写就只显示来源。",
    "deal_card": "原价、券、库存如果不是真的就写 note: 示意；countdown 是演示倒计时，不代表真实活动。",
    "next_teaser": "video 封面时页面底色由独立的底色层画出（paint_bg）。",
    "opener": "ep 里第一个数字串会滚动，前后文字照常显示；竖屏不显示 ep 前缀（如「第」）。",
    "sponsor_card": "引导语参数叫 lead（label 是画廊页脚）；广告角标始终显示，不能关。",
    "share_card": "导出单张图用 scripts/share_card.py（3:4 / 4:5 / 1:1 / 9:16）。",
    "poll_card": "result 模式的百分比要真实（写 total 和来源），否则用 ask 模式。",
    "clip_style": "有 line 时本拍的页面字幕被隐藏；不要模仿任何平台的直播界面。",
})
CAT["照片"] += ["logo_wall", "halftone", "meme_stage", "gif_clip", "svg_art"]
CAT["文档"] = ["doc_photo", "slides", "doc_flip", "doc_pick", "handwrite", "email_card", "notice_card"]
SUIT.update({"logo_wall":"这些公司都在用、合作方、投资组合",
"halftone":"老照片、低清截图、档案图",
"meme_stage":"吐槽、一句一张反应图",
"gif_clip":"动图、表情包、短循环",
"svg_art":"图标、插画、品牌色切换",
"doc_photo":"手机拍的文件 / 白板 / 截图证据",
"slides":"PPT、财报会、发布会页",
"doc_flip":"判决书、财报、长文档翻到某页",
"doc_pick":"一叠材料里的关键一页",
"handwrite":"学习笔记、拆解笔记",
"email_card":"邮件证据、offer、通知邮件",
"notice_card":"公告、通知、说明（版式示意）"})
DUR.update({"logo_wall":"4–5 秒","halftone":"3.5–5 秒","meme_stage":"每张 ≥0.6 秒","gif_clip":"3–5 秒",
"svg_art":"4–5 秒（带 swap）","doc_photo":"4.5–5.5 秒","slides":"≤8 页每页 ≥0.6 秒；快翻 4–5 秒",
"doc_flip":"5–6 秒","doc_pick":"4.5–5.5 秒","handwrite":"每行 ≥0.4 秒","email_card":"4.5–5.5 秒","notice_card":"5–6 秒"})
PIT.update({"logo_wall":"只用自己的或虚构的 logo，绝不用真实品牌的标。",
"gif_clip":"转码在构建时做（ffmpeg），GIF 很大时第一次构建慢。",
"svg_art":"自动换色按最深色 → 字色、最饱和色 → 强调色；颜色写在 CSS class 里的 SVG 不会被换色。",
"doc_photo":"自动找角点是启发式（Otsu / Canny 找最大四边形）；背景杂乱时请手动给 corners。",
"doc_flip":"PDF 是节选时用 `of` 写全文页数，否则计数器显示节选的页数。",
"handwrite":"手写字体来自 assets/fonts.json，构建机要能找到字体（设置 H9_MEDIA）。",
"email_card":"示例或虚构邮件必须带「示意」章；界面是中性的，不模仿任何真实邮箱产品。",
"notice_card":"刻意做成普通版式：不要红头、不要公章，保留「版式示意」水印，除非是你自己的文件。"})

# ---- 0.17: physics, camera, type-as-picture, data, texture (examples/fx2)
CAT["物理"] = ["drop_stack", "pour_fill", "topple", "magnet_sort"]
CAT["镜头"] = ["dolly_layers", "rack_focus", "orbit_number"]
CAT["字效"] += ["word_mosaic", "type_mask", "weight_breath", "unroll"]
CAT["数据"] += ["zoom_scale", "small_multiples"]
CAT["质感"] = ["ink_reveal", "stamp_press"]
SUIT.update({
    "drop_stack": "「到 2023 年已经有 26 座」「一年开了 N 家」——一个可数的总数，最好还能点名每一个",
    "pour_fill": "渗透率、完成率、占比从 A 涨到 B，「已经超了」",
    "topple": "「靠的是三件事」「一个接一个」、因果链、连锁反应",
    "magnet_sort": "「收入里 97.5% 来自……」「多数 vs 少数」二分",
    "dolly_layers": "「工厂、仓配、采购，背后是……」逐层递进、最后落到一个数",
    "rack_focus": "「很多人以为……其实……」、前后对比、表象 vs 真相",
    "orbit_number": "一个值得停下来看的核心数字，配 2–4 个注脚",
    "word_mosaic": "「最后都汇成一条供应链」、由许多个组成一个",
    "type_mask": "开章、点题、「第一件事：自己生产」配一段实拍",
    "weight_breath": "金句、口号、一句要一字一顿说出来的话",
    "unroll": "账单、清单、利润表、「248 亿收入，最后剩多少」",
    "zoom_scale": "「4 块钱一杯，一年净赚 44.5 亿」差几个数量级的两个数",
    "small_multiples": "很多个对象各自的走势、「一座座亮起来」",
    "ink_reveal": "开篇、点题、一个有分量的词",
    "stamp_press": "「已上市」「驳回」「完成」、一个定论或日期",
})
DUR.update({
    "drop_stack": "4–5 秒（单位越多越久）", "pour_fill": "4–5 秒", "topple": "4–5 秒", "magnet_sort": "4–5 秒",
    "dolly_layers": "5 秒左右（每层 ≥ 0.8 秒）", "rack_focus": "4–5 秒", "orbit_number": "4–5 秒",
    "word_mosaic": "4–5 秒", "type_mask": "4–5 秒", "weight_breath": "3.5–5 秒", "unroll": "5 秒左右",
    "zoom_scale": "5 秒左右", "small_multiples": "5 秒左右", "ink_reveal": "4–5 秒", "stamp_press": "4–5 秒",
})
PIT.update({
    "drop_stack": "单位超过 60 块会报错，要设 `per`；items 比单位多也会报错。",
    "pour_fill": "数字在 9:16 会被夹在字幕带上方，液面太低时数字不会沉到字幕后面。",
    "topple": "第一块被推的时刻 = 第一项被说出的时刻（没有字级时间戳时在 30% 处）。",
    "magnet_sort": "筹码数最多 80；百分比按 n 取整，所以显示值请写在 a_value / b_value 里。",
    "rack_focus": "没有字级时间戳时在 45% 处转焦。",
    "word_mosaic": "细笔画字体（毛笔、宋体）会自动加粗采样，保证能认出字形。",
    "weight_breath": "字级时间戳来自 meta.words；对不上时按 rate 均匀排。",
    "zoom_scale": "`show` 写显示用的数（如 \"44.5 亿元\"），value 写换算后的同单位数值。",
    "ink_reveal": "滤镜每帧重算，长时间用会慢一点；建议 ≤ 6 秒。",
})
# ---- 0.18: scene effects (examples/fx3)
CAT["数据"] += ["glyph_sphere", "cube_number"]
CAT["结构"] += ["wire_resolve"]
SUIT.update({
    "glyph_sphere": "一个要郑重揭晓的数字或词：「全年营收 169.9 亿」，科技、数据、AI 话题",
    "cube_number": "一个数从 A 变到 B、「一年从 47.1 亿涨到 66.7 亿」，要一块一块搭出来的分量感",
    "wire_resolve": "2–5 个并列的数「拆开看：国内 93.3 亿，海外 66.7 亿」，从方案到成品、从草图到落地",
})
DUR.update({"glyph_sphere": "4.5–5.5 秒", "cube_number": "4–5 秒（有 from 时 5 秒）", "wire_resolve": "5–6 秒"})
PIT.update({
    "glyph_sphere": "很短的值（2–3 个字）字块会比较窄；细笔画字体会改用粗黑体取字形。",
    "cube_number": "值要以数字开头；数字和 . , % 是方块，亿、万等单位排成平面字；数字越长格子越小。",
    "wire_resolve": "值写成带单位的字符串（\"93.3 亿\"），条形按其中的数字成比例；卡片超过 5 张会报错。",
})
# ---- 0.20: process-explainer kit (examples/fx4), used with meta.nav / beat.pin (references/nav.md)
CAT["流程"] = ["card_wall", "tilt_board", "time_budget", "run_clock", "doc_edit", "wave_align", "qc_sheet", "pair_check"]
SUIT.update({
    "card_wall": "讲作品数量：「我做过 300 多条视频」，一大堆真实作品当底，上面一句话或一个数",
    "tilt_board": "讲规模：「拆成了 400 个组件」，一面不停流动的卡片墙 + 数上去的计数器",
    "time_budget": "讲用时：「一天 24 小时，我只花 30 分钟」，一圈按真实比例切出来的时间",
    "run_clock": "讲一次跑完用了多久：「23:29 发出去，01:23 全做完」，按真实时间排的节点",
    "doc_edit": "讲改稿：文档一字一字写出来，再划掉一段、改成另一段",
    "wave_align": "讲配音和字幕：波形扫过去，字幕一段段对到声音上，错字顺手改掉",
    "qc_sheet": "讲检查：导出前把整条片子逐帧过一遍，哪一项没过就停在哪一帧",
    "pair_check": "讲前后对比：「左边以前、右边现在」，一条条圈出到底好在哪",
})
DUR.update({"card_wall": "4–6 秒", "tilt_board": "4–6 秒", "time_budget": "5–6 秒", "run_clock": "6–8 秒（阶段多时取长）",
            "doc_edit": "5–7 秒", "wave_align": "5–7 秒", "qc_sheet": "5–7 秒", "pair_check": "5–6 秒"})
PIT.update({
    "card_wall": "给够 6 张以上真实缩略图；标题太长请拆成两拍。",
    "tilt_board": "数字很长时会缩小，想要大字就换大单位（「123 万」）。",
    "time_budget": "切片是真实角度：比例很小时切片很细。",
    "run_clock": "只认 24 小时制「时:分」；竖屏阶段多时镜头跟着最新的节点走。",
    "doc_edit": "超过 60 行只打前 60 行；修改最多 4 条。",
    "wave_align": "波形是示意的，不是真实音频的波形。",
    "qc_sheet": "不给 media 时画通用示意帧；有真实素材请给真实帧。",
    "pair_check": "自定义 regions 要按真实画面里的位置写。",
})
# ---- 0.22: hooks, camera / space, light & texture, physics, voice-timed type, content transitions (examples/fx5_*)
CAT["钩子"] = ["versus_slam", "myth_bust", "tiny_vs_giant", "price_tag_flip", "blank_fill", "receipt_zoom"]
CAT["镜头 · 空间"] = CAT.pop("镜头") + ["fly_through", "stack_explode", "device_spin", "crane_reveal", "depth_split", "scale_ladder"]
CAT["光影质感"] = CAT.pop("质感") + ["blueprint_draw", "xray_scan", "spotlight_stage", "glass_number", "emboss_foil", "heat_map"]
CAT["物理"] += ["shatter_swap", "coin_pile", "balance_scale", "paper_fold", "rope_pull", "domino_cost"]
CAT["跟口播"] = ["word_ride", "karaoke_fill", "stack_slam", "split_flap", "emphasis_cam", "echo_words"]
SUIT.update({
    "versus_slam": "两个本不该同时成立的事实：「四万六对四万三，门店比麦当劳还多」——两个事实正面相撞",
    "myth_bust": "「很多人以为……——错」：误解被盖章、裂开、掉下去，真相顶上来",
    "tiny_vs_giant": "一个荒谬的大小反差「4 块钱对 248.3 亿」：一镜拉出，小的变成一个点，大的按真实面积出现",
    "price_tag_flip": "「标价 99，到手 30」「这杯 4 块钱的柠檬水，成本是……」：价签翻面，变重，把卡片压歪",
    "blank_fill": "先挖空再揭晓「收入里 ____ 来自……」：空里滚噪声，真数砸进去，整句重新排版",
    "receipt_zoom": "「藏在清单最后一行」「账单里最贵的一项」：放大镜读到那一行，把它拎出来当标题",
    "fly_through": "一路列举、最后落到一个数：镜头穿过卡片长廊，停在数字上对焦",
    "stack_explode": "把一个整体拆成组成部分「9 块钱拆开是……」：按真实比例分层炸开，每层拉线标注",
    "device_spin": "从「设备」过渡到「内容」「打开 App 是这样的」：手机 / 平板 / 笔记本转入，镜头推进屏幕铺满",
    "crane_reveal": "以小见大「这只是 2,400 个里的一个」：从一个格子升镜到全部 N 个，计数落在 1 / N",
    "depth_split": "并排比较、最后点出赢家：面板站在不同纵深，赢家走到最前",
    "scale_ladder": "层层累加的数量级「一秒 30 帧，一小时 108,000 帧」：一镜到底拉远，一级缩成下一级的一个单元",
    "blueprint_draw": "讲尺寸、讲东西本身「长 24.2 厘米」：图纸自己画出来，一道光扫过变成实物",
    "xray_scan": "「一杯 18 块的奶茶，钱都去哪了」：扫描条扫过，表面变成按真实份额切开的内部",
    "spotlight_stage": "「真正决定成败的只有一件事」：暗场里一盏聚光灯找到唯一重要的那个",
    "glass_number": "一个数字就是这句话的全部「一共 205 个」：厚玻璃数字，真实折射背景",
    "emboss_foil": "郑重的定论「MIT 许可」「最终定价 1299」：压模压下，凹印 + 烫金 + 扫光",
    "heat_map": "「最忙的是周二中午」「都挤在最后一个月」：热量从数据里扩散出来，最热的那格脉动并标注",
    "shatter_swap": "一个数从 A 变成 B「从 188 涨到 218」：旧数碎成带字的碎片落地，新数升起",
    "coin_pile": "几个量比多少「三个文件，代码量差了三倍」：硬币一枚枚落下堆成柱，柱高就是数值",
    "balance_scale": "两边谁更重「左边三样加起来还没右边一样重」：砝码落盘，横梁摆到真实比例",
    "paper_fold": "一份东西分几块「分镜文件分四块」「合同里写了三条」：三维折页一折一折翻平",
    "rope_pull": "两方抢份额「竖屏从 41% 涨到 63%」：拔河把旗拖到真实份额",
    "domino_cost": "一环压一环的连锁「涨 1 块，到顾客手里变 5 块」：骨牌按数值越来越高，最高的一块落在关键词上",
    "word_ride": "带数字的结论句（有录音）：每个词在说出口那一帧落下，排成撑满画面的海报",
    "karaoke_fill": "一句引言、金句、要观众一起读的话：描边大字，填色按真实发音时长扫过",
    "stack_slam": "有停顿、一层层递进的话：按录音停顿切段，一段一段砸下来",
    "split_flap": "价格、日期、排名、「标签 + 值」：机场翻牌，翻到口播说到它那一刻停下",
    "emphasis_cam": "有一两个重音词的长句：一行长字，镜头跟着口播走，最后折成整段",
    "echo_words": "收尾的对仗句、金句：词从真实波形里飞出，连成整句",
})
DUR.update({
    **{k: "3.5–5 秒" for k in CAT["钩子"]},
    "fly_through": "5–7 秒（落点前至少 1.6 秒的飞行）", "stack_explode": "5–7 秒", "device_spin": "4–6 秒（推进前至少 1.5 秒的转入）",
    "crane_reveal": "5–7 秒", "depth_split": "5–6 秒", "scale_ladder": "每级 1–1.5 秒，4 级约 6–7 秒",
    "blueprint_draw": "5–7 秒", "xray_scan": "5–7 秒", "spotlight_stage": "4–7 秒（每个配角多 0.5 秒）", "glass_number": "3.5–6 秒",
    "emboss_foil": "4–6 秒（压下后至少留 1.4 秒）", "heat_map": "4–6 秒",
    "shatter_swap": "4–6 秒（至少 2.5 秒）", "coin_pile": "5–7 秒", "balance_scale": "5–7 秒", "paper_fold": "每折 1–1.5 秒，4 折 6–8 秒",
    "rope_pull": "每步 1.2–1.5 秒，3 步 6–7 秒", "domino_cost": "6–8 秒（环越多越长）",
    "word_ride": "这一句的长度 + 0.8 秒", "karaoke_fill": "这一句的长度 + 0.5 秒", "stack_slam": "这一句的长度 + 0.8 秒",
    "split_flap": "3–6 秒", "emphasis_cam": "这一句的长度 + 1 秒", "echo_words": "这一句的长度 + 1.2 秒",
})
PIT.update({
    "versus_slam": "比例极端时小方块会小到几个像素（照实画）；差几个数量级请用 tiny_vs_giant。",
    "myth_bust": "章是盖在误解上的，写成「对」会让意思反过来。",
    "tiny_vs_giant": "只按面积画；两个量单位不同（元 vs 杯）时比值没有意义，别用。",
    "price_tag_flip": "real 建议 ≤ 8 个字；价签挡住卡片右侧，物品主体放左半边。",
    "blank_fill": "噪声位数等于真实值的位数（会透露数量级）；钩子句建议 ≤ 24 个字。",
    "receipt_zoom": "单据里的小字是道具，要读的只有放大镜里和标题；只有两行时会报错。",
    "fly_through": "卡片多而拍短时飞得太快，看不清字；卡片标签只有一行。",
    "stack_explode": "各层要是同一种能加起来的量；差得极大时小层只有几个像素厚。",
    "device_spin": "手机屏铺满横屏会裁掉上下大半；不画任何品牌标志。",
    "crane_reveal": "N 极大时落定的格子小于 1 像素，看到的是网格纹理（数是对的）。",
    "depth_split": "输者落定后是虚的，别把要读的信息只放在输者身上。",
    "scale_ladder": "只显示每一级落定的真实值，中间不跑过渡数字。",
    "blueprint_draw": "图片剪影描边靠透明底，不透明的照片只描出一个矩形。",
    "xray_scan": "份额 < 3% 的段只有几像素高，只靠右边标签和引线。",
    "spotlight_stage": "暗场效果，别连着两拍用（也别和别的暗场 / 重镜头效果相邻）。",
    "glass_number": "折射要靠背景里的细节才看得出；超过 9 位请写成「1.2 亿」；渲染比普通效果慢。",
    "emboss_foil": "和 stamp_press（橡皮章）是两回事：这里是凹压 + 烫金，适合郑重的时刻。",
    "heat_map": "色阶从 0 开始，数值接近时颜色差别小（这是真实的）；日历只认「年-月-日」。",
    "shatter_swap": "板子里只放字；from 和 to 尽量同类换同类。",
    "coin_pile": "差距超过约 40 倍时小堆几乎看不见，换 scale_compare；不支持负数。",
    "balance_scale": "倾角是按比例的读数，最多倾 16°，倍数写在结论里。",
    "paper_fold": "一折最好 1–3 行；最快每 0.55 秒一折，拍太短时会挤。",
    "rope_pull": "只表示两方份额，三方以上用 donut；队员人数不代表数量。",
    "domino_cost": "数值都要 > 0 且同一种量；差超过约 40 倍时最小的牌只剩一条线。",
    "word_ride": "一句超过 80 个词会报错（拆两拍）；没有录音时按字数估时。",
    "karaoke_fill": "数字按整个数字的读音时长线性扫；排不进一行的超长英文单词会报错。",
    "stack_slam": "分段取决于录音里的真实停顿，语速平时可以用 | 手动分。",
    "split_flap": "值一个都没在这一拍的口播里说到时会报错。",
    "emphasis_cam": "镜头只看得到当前附近的几个词；一句超过 90 个词会报错。",
    "echo_words": "波形取自 meta.voice；没有录音时按逐字时间画。",
})
# ---- 0.23: interface demos, camera paths, optical surfaces, ambient grounds, photo treatments, measures and maps, card
# staging, type, AI / agent pages, physical toys, science diagrams, object-carried transitions (examples/fx6_ui, fx7_*).
# Their sentence, length and pitfalls are read from the cards (see card_row).
CAT["界面演示"] = ["tap_press", "sheet_rise", "list_insert", "toggle_flow", "card_expand", "swipe_deck", "type_search", "drag_reorder",
                "notif_stack", "step_form", "pull_refresh", "cursor_tour"]
CAT["镜头 · 空间"] += ["vertigo", "orbit_select", "spiral_gather", "curve_conveyor", "ring_to_path", "squeeze_strips"]
CAT["光学表面"] = ["reeded_glass", "lenticular", "wind_poster", "silver_ribbon", "moire_lens", "photo_ripple"]
CAT["环境背景"] = ["aurora_band", "constellation_form", "rising_dust", "geo_drift", "marble_flow", "orb_tunnel"]
CAT["照片"] += ["slit_time", "spiral_engrave", "cinemagraph", "ascii_pass", "divider_reveal", "redact_lift"]
CAT["度量 · 地图"] = ["cut_line", "signal_trace", "arc_progress", "phase_disc", "cluster_zoom", "hex_cartogram", "voronoi_split"]
CAT["卡片编排"] = ["fan_deal", "cover_flow", "stack_cover", "shuffle_deck", "filter_collapse", "pack_up", "condense_card"]
CAT["字效"] += ["text_ring_3d", "stretch_word", "cross_tape", "path_text", "phrase_fill", "center_build", "reading_block"]
CAT["AI · 智能体"] = ["agent_trace", "gen_develop", "placeholder_pop", "voice_orb", "multi_cursor", "seg_flood"]
CAT["物理"] += ["sand_away", "confetti_fall", "badge_unlock", "arc_collect", "pinball_path", "coin_spin_settle", "vinyl_drop"]
CAT["重点信息"] = ["key_card", "side_stat", "stack_build", "stamp_compare", "strike_fix", "chip_cycle", "action_card"]
CAT["数字变形状"] = ["mosaic_number", "card_fan", "seat_swarm", "scan_field", "dial", "log_scroll", "one_to_many"]
CAT["节奏"] += ["montage"]
CAT["屏幕"] += ["ui_lift"]
CAT["科普图解"] = ["sequence_lanes", "loop_flow", "gravity_lens", "wave_interference", "paper_puppet", "voxel_resolve"]
# ---- 0.23: real 3D (scripts/h9/stage3d.py). Each effect sits in the category of what it is for; TAGS adds the other words
# a viewer looks for. A tag that is also a category name puts the effect under that category's button too.
TAG_3D = "真 3D"
CAT["数据"] += ["liquid_tubes", "data_terrain", "night_city", "core_sample", "million_dots", "number_wheels", "prism_split"]
CAT["地图"] += ["globe_flow"]
CAT["度量 · 地图"] += ["real_volume"]
CAT["屏幕"] += ["device_hero"]
CAT["结构"] += ["gear_train", "cube_solve", "explode_view"]
CAT["物理"] += ["ball_pour", "slab_shatter", "ferrofluid", "domino_run", "jelly_drop"]
CAT["光影质感"] += ["liquid_metal", "fur_type", "ice_melt", "neon_tube", "brick_type", "glass_type", "foil_balloon"]
CAT["镜头 · 空间"] += ["monolith", "infinity_room", "popup_book", "paper_plane", "gallery_walk", "time_tunnel", "sea_mirror"]
CAT["照片"] += ["photo_cloud"]
CAT["数字变形状"] += ["swarm_morph", "thread_weave"]
CAT["揭晓 · 开场"] = ["silk_unveil", "vault_open", "paper_burn", "snow_globe", "ink_drop"]
TAGS = {
    "liquid_tubes": ["数字", "对比", "排名"], "data_terrain": ["数字", "走势", "年份"], "night_city": ["数字", "排名", "对比"],
    "core_sample": ["数字", "占比"], "million_dots": ["数字", "规模", "占比"], "number_wheels": ["数字", "增长"],
    "prism_split": ["数字", "占比"], "globe_flow": ["数据", "数字", "流向"], "real_volume": ["数据", "数字", "规模", "对比"],
    "device_hero": ["界面", "产品", "开场"], "gear_train": ["因果", "步骤"], "cube_solve": ["步骤", "揭晓"],
    "explode_view": ["清单", "组成"], "ball_pour": ["数据", "数字", "占比"], "slab_shatter": ["对比", "反转", "辟谣"],
    "ferrofluid": ["数字", "年份", "声音"], "domino_run": ["结构", "因果", "步骤", "结论"], "jelly_drop": ["字效", "关键词"],
    "liquid_metal": ["字效", "关键词", "开场"], "fur_type": ["字效", "关键词"], "ice_melt": ["数据", "数字", "对比", "下降"],
    "neon_tube": ["字效", "关键词", "开场"], "brick_type": ["字效", "数字"], "glass_type": ["字效", "数字", "开场"],
    "foil_balloon": ["字效", "数字", "庆祝"], "monolith": ["字效", "金句", "结论"], "infinity_room": ["数字", "对比", "增长"],
    "popup_book": ["故事", "清单"], "paper_plane": ["步骤", "故事", "结尾"], "gallery_walk": ["照片", "清单", "案例"],
    "time_tunnel": ["时间线", "年份", "清单"], "sea_mirror": ["字效", "金句", "结尾"], "photo_cloud": ["回忆", "对比", "开场"],
    "swarm_morph": ["数字", "图标", "变化"], "thread_weave": ["数据", "字效", "走势"], "silk_unveil": ["产品", "发布"],
    "vault_open": ["答案", "门槛", "结论"], "paper_burn": ["对比", "反转", "价格"], "snow_globe": ["年份", "节日"],
    "ink_drop": ["字效", "关键词"],
}


def is_3d(name):
    """True for an effect or a transition drawn as a real 3D scene (scripts/h9/fx/fx8_*.py)."""
    if name in hfx.TR_FAMILIES["fx8_covers"]:
        return True
    if name not in aefx.FX:
        return False
    return Path(aefx.FX[name].__code__.co_filename).stem.startswith("fx8_")


def tags_of(name):
    """the tags of an effect or a transition: 真 3D first, then what it is for."""
    tags = list(TAGS.get(name, []))
    if is_3d(name):
        tags.insert(0, TAG_3D)
    return tags


def cat_label(fx):
    """category and tags in one text, e.g. "数据 · 真 3D · 数字"."""
    return " · ".join([cat_of(fx)] + tags_of(fx))


def with_tags(row, name):
    """a row of gallery/effects.json, with its tags when it has any."""
    tags = tags_of(name)
    if tags:
        row["tags"] = tags
    return row


ONLY = {"fx4": set(CAT["流程"]), "fx5_hooks": set(CAT["钩子"]), "fx5_camera": {"fly_through", "stack_explode", "device_spin", "crane_reveal", "depth_split", "scale_ladder"},
        "fx5_light": set(CAT["光影质感"][2:]),
        "fx5_physics": {"shatter_swap", "coin_pile", "balance_scale", "paper_fold", "rope_pull", "domino_cost"}, "fx5_voicetype": set(CAT["跟口播"]),
        "fx5_transitions": set(), "fx7_transitions": set(), "fx8_covers": set(), "beatsync": {"montage"}, "ui_capture": {"ui_lift"}}     # demo reels that also carry other effects: only their own kit gets cards (*_transitions: transitions only)
# transitions written on an effect beat ("tr" on the next beat, not a plate): how they are listed
PREVIEW_STYLE = {"mosaic_number": "hud", "scan_field": "hud", "dial": "hud", "one_to_many": "hud"}      # previews cut from another style than the demo film's own
PREFER = {"bar_race": "fx2"}      # effects reworked later: cut their card from the newer demo reel
TR_LABEL = {
    "whip_carry": "甩镜带物 · Whip Carry（上一句的重点词锁在画面里带进下一拍）",
    "shape_match": "形状匹配 · Shape Match（A 拍的形状盖满全屏，再收成 B 拍对应的形状）",
    "paper_tear": "撕纸 · Paper Tear（两张纸合拢，再沿斜线撕开）",
    "paint_wipe": "三笔刷屏 · Paint Wipe（三道宽笔刷扫过盖满，再扫出去）",
    "anchor_match": "锚点匹配 · Anchor Match（只留下同一个数字 / 元素，飞到下一拍的位置并换上新样子）",
    "through_glyph": "穿字而过 · Through Glyph（镜头钻进上一拍标题里一个字的字腔，字腔撑满全屏就是下一拍）",
    "chart_morph": "图形变形 · Chart Morph（上一拍的主图形逐点变成下一拍的主图形：圆环变柱子、柱子变卡片）",
    "grid_flip": "翻牌墙 · Grid Flip（画面切成方块，从重点处一波波三维翻过来，背面是下一拍）",
    "object_wipe": "借物擦除 · Object Wipe（画面里已有的卡片 / 图 / 标题放大铺满，它的形状就是露出下一拍的遮罩）",
    "slice_shuffle": "切片错位 · Slice Shuffle（画面切成条，各自按不同速度和方向滑走，再拼成下一拍）",
    "page_peel": "揭页 · Page Peel（上一拍像贴纸一样从角上揭起，卷起的背面和投影，露出下面的下一拍）",
    "liquid_mask": "液态遮罩 · Liquid Mask（带水珠的黏稠液面扫过，把下一拍带进来，方向跟上一拍最后的运动）",
    "focus_pull": "虚焦转场 · Focus Pull（上一拍虚成同色的光斑，光斑漂移后重新聚成清晰的下一拍）",
    "field_cascade": "色场接替 · Field Cascade（两块纯色先后扫过，上一拍的标题留在原地，边缘扫到哪里颜色就换到哪里）",
    "occluder_pass": "前景掠过 · Occluder Pass（一根虚焦的柱子 / 叶子 / 卡片贴着镜头滑过，它后面已经是下一拍）",
    "out_of_screen": "冲出屏幕 · Out of Screen（上一拍缩成手机或浏览器里的画面，屏幕里的一件东西飞出来落进下一拍）",
    "parade_push": "队列推出 · Parade Push（一排物件列队走进来，把上一拍的标题挤出画面，再停成下一拍的排列）",
    "cube_turn": "立方体转面 · Cube Turn（画面是立方体的一面，转 90°，下一拍在相邻的那一面上）",
    "clock_wipe": "时钟擦除 · Clock Wipe（一根表针绕着上一拍的重点转一圈，扫过的地方露出下一拍）",
    "silk_sweep": "丝绸掠过 · Silk Sweep（真 3D：一整块缎子被拉过镜头，盖满时换拍，布边甩开露出下一拍）",
    "ball_flood": "彩球淹没 · Ball Flood（真 3D：大小不一的球从下面涌上来堆满画面，脚下的地板打开，球掉光就是下一拍）",
    "blast_doors": "机械闸门 · Blast Doors（真 3D：两扇带齿的厚钢门撞在一起，手轮转动、钢销锁死，再开锁拉开就是下一拍）",
    "paper_storm": "纸片风暴 · Paper Storm（真 3D：一阵风卷着几百张纸扑来，最后一张拍在镜头上，掀走后是下一拍）",
    "ring_portal": "圆环穿越 · Ring Portal（真 3D：一个金属圆环停在画面前，环里已经是下一拍，镜头从中间穿过去）",
}


DOC_NOTE = ('带「必填」的效果给了最小写法：只含必填内容，能直接构建；每个 beat 再加上开始时间 `"t": "@关键词"`（或秒数），'
            '图片、视频、声音换成自己的文件。')


HEAD_3D = "## 真 3D"
NOTE_3D = ("真的几何体、材质、灯光和影子，一帧一帧算出来，不是贴图旋转。一条片子里一两次就够；渲染比平面效果慢，"
           "先看静帧（`hat9.py stills`）再渲染。")


def hand_written(path):
    """True for a card someone wrote or edited by hand (it carries fields this script never writes, or lacks the
    popularity row it always writes): catalog.py leaves those alone and only (re)writes its own cards."""
    if not path.exists():
        return False
    text = path.read_text(encoding="utf-8")
    if "| 人气依据 |" not in text:
        return True
    for mark in ("| 跟风格换皮 |", "| 什么时候用 |", "| 同步口播 |", "| 写法 |"):
        if mark in text:
            return True
    return False


def card_title(fx):
    """the title line of an effect's card (its first line, "# `id` · 标题"), for effects whose docstring gives none."""
    p = CARDS / f"{fx}.md"
    if not p.exists():
        return ""
    first = p.read_text(encoding="utf-8").splitlines()[0]
    return first.partition("·")[2].strip()


def is_chinese(text):
    """True for a sentence written for Chinese readers (parameter names and numbers may stand in it)."""
    glyphs = len(re.findall(r"[\u4e00-\u9fff]", text))
    return glyphs > 0 and glyphs >= len(text) * 0.15


def for_readers(fx, title, how):
    """(title, description) as the card gives them: the docstring is written for the code, the card for people."""
    named = card_title(fx)
    if re.search(r"[\u4e00-\u9fff]", named) and "(" not in named:
        title = named
    told = card_line(fx, "怎么动")
    if told and is_chinese(told) and not is_chinese(how):
        how = told
    return title, how


def card_text(fx):
    """the whole recipe card of an effect, "" when it has none."""
    p = CARDS / f"{fx}.md"
    if not p.exists():
        return ""
    return p.read_text(encoding="utf-8")


def card_row(fx, name):
    """one cell of the card's first table, e.g. card_row("tap_press", "适合的句子"); "" when the card has no such row."""
    m = re.search(r"^\| " + re.escape(name) + r" \| (.*) \|$", card_text(fx), re.M)
    return m.group(1).strip() if m else ""


def card_line(fx, name):
    """a labelled paragraph of the card: card_line("tap_press", "怎么动") for the text after "**怎么动**："."""
    m = re.search(r"^\*\*" + re.escape(name) + r"\*\*：(.+)$", card_text(fx), re.M)
    return m.group(1).strip() if m else ""


def card_params(fx):
    """the parameter names in the card's parameter table, in the card's order."""
    names = []
    inside = False
    for line in card_text(fx).splitlines():
        if line.startswith("| 参数 | 类型 |"):
            inside = True
            continue
        if not line.startswith("|"):
            inside = False
        if inside and not line.startswith("|---"):
            cell = line.split("|")[1]
            for name in re.findall(r"`([^`]+)`", cell):
                if name not in names:
                    names.append(name)
    return names


def card_minimal(fx):
    """the shortest working JSON of the card (the block after "**最小写法**"), "" when it has none."""
    m = re.search(r"\*\*最小写法\*\*：\s*```json\n(.*?)\n```", card_text(fx), re.S)
    return m.group(1).strip() if m else ""


def suit_of(fx):
    return SUIT.get(fx) or card_row(fx, "适合的句子") or card_line(fx, "什么时候用")


def dur_of(fx):
    return DUR.get(fx) or card_row(fx, "建议时长")


def doc_entry(fx, title, how, keys, ref):
    """the lines of one effect in docs/effects.md. A card with a "最小写法" block gives the fuller entry: look, sentence,
    length, required fields, the shortest JSON and the pitfalls."""
    lines = [f"### `{fx}` — {title}", "", f'<img src="../assets/previews/fx/{fx}.webp" width="480" alt="{fx}">', "", how, ""]
    minimal = card_minimal(fx)
    if not minimal and not ref and suit_of(fx):          # no popularity source: say when to use it, the example is in the card
        lines.append(f"- 适合：{suit_of(fx)}")
        lines.append(f"- 时长：{dur_of(fx)}")
        lines += [f"- 参数和示例：见 [配方卡](../references/effects/{fx}.md)", ""]
        return lines
    if not minimal:
        lines += [f"- 参数：{', '.join(f'`{k}`' for k in keys) or '—'}", f"- 人气：{ref or '—'}", ""]
        return lines
    lines.append(f"- 适合：{suit_of(fx)}")
    lines.append(f"- 时长：{dur_of(fx)}")
    if tags_of(fx):
        lines.append(f"- 分类：{cat_label(fx)}")
    must = card_line(fx, "必填")
    if must:
        lines.append(f"- 必填：{must}")
    names = ", ".join(f"`{k}`" for k in card_params(fx))
    lines.append(f"- 全部参数：{names}（说明见 [配方卡](../references/effects/{fx}.md)）")
    pit = card_line(fx, "已知坑")
    if pit:
        lines.append(f"- 注意：{pit}")
    lines += ["", "```json", minimal, "```", ""]
    return lines


def heading_row(rows):
    """{id: row} of the effects that are listed only by their variants (media-1, media-200 …): the first variant."""
    own = {r[0] for r in rows if r[6] == r[0]}
    first = {}
    for r in rows:
        if r[0] not in own:
            first.setdefault(r[0], r)
    return first


def variant_entry(fx, title, how):
    """the heading above the variants of such an effect in docs/effects.md"""
    return [f"### `{fx}` — {title}", "", how, "", f"- 适合：{suit_of(fx)}", f"- 时长：{dur_of(fx)}",
            f"- 参数和示例：见 [配方卡](../references/effects/{fx}.md)", ""]


def index_line(fx, title):
    """the effect's line in gallery/llms.txt, with its required fields when the card names them."""
    line = f"- {fx} [{cat_label(fx)}]: {title} — {suit_of(fx)}"
    must = card_line(fx, "必填")
    if must:
        line += f" · 必填：{must}"
    return line


TR_HEAD = ["| 转场 | 预览 | 说明 |", "|---|---|---|"]


def tr_section(ids):
    """the text above the transition table in docs/effects.md: how to write one, and when to use which (from the cards of
    the transitions that have one)."""
    lines = ["## 转场", "", "写在下一个 beat 上：", "",
             '```json', '{"scene": "statement", "text": "但是，硬币还有另一面", "tr": "cube_turn", "t": "@硬币"}', '```', "",
             "借画面内容或物体完成的转场，按这句话的意思选；能改的参数（`tr_dur` 时长等）见各自的配方卡：", "",
             "| 转场 | 适合 | 时长 |", "|---|---|---|"]
    for k in ids:
        suit = card_row(k, "适合")
        if suit:
            lines.append(f'| [`{k}`](../references/effects/{k}.md) | {suit} | {card_row(k, "时长")} |')
    lines.append("")
    return lines


def tr_window(name):
    """(seconds before the cut, length) of a transition's preview: the 3D objects take longer to cross the picture."""
    if is_3d(name):
        return 0.85, 1.7
    return 0.45, 1.2


def fresh(dst, src):
    """an existing preview cut from this same render (newer than it) is kept; --recut cuts every preview again."""
    if LIST_ONLY:
        return True                                     # nothing is cut
    if not src.exists():
        return dst.with_suffix(".webp").exists()       # the film is not rendered here: the preview in the repository stays
    if RECUT:
        return False
    return dst.with_suffix(".webp").exists() and dst.with_suffix(".webp").stat().st_mtime >= src.stat().st_mtime


def custom_styles():
    """styles made with style_kit.py whose showcase film was published to assets/previews: they join the gallery's style wall."""
    import style_kit
    out = []
    for p in sorted((SKILL / "styles").glob("[!_]*.py")):
        sid = p.stem
        if not (SKILL / "assets" / "previews" / f"{sid}_16x9.mp4").exists(): continue
        lin = style_kit.lineage(sid)
        if len(lin) < 2: continue                      # built-in styles are listed by the gallery itself
        st = style_kit.derive.load_base(sid).STYLE
        title = json.loads(style_kit.showcase(sid).read_text(encoding="utf-8-sig")).get("meta", {}).get("title", "")
        out.append({"id": sid, "name": st.get("name", sid), "fits": st.get("fits", ""), "base": lin[1], "title": title})
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True); DOC.parent.mkdir(parents=True, exist_ok=True)
    CARDS.mkdir(parents=True, exist_ok=True); GALLERY.mkdir(parents=True, exist_ok=True)
    rows, trans = [], []
    seen, carded = set(), set()
    ORIG = {}
    for ex_dir in REELS:
        vj = ex_dir / "video.json"
        if not vj.exists(): continue
        for ob in json.loads(vj.read_text(encoding="utf-8-sig"))["beats"]:
            if ob.get("scene") == "fx" and ob.get("card") is not False:
                ORIG.setdefault(f"{ob['fx']}-{ob['preview']}" if ob.get("preview") else ob["fx"], ob)
    tr_seen = set()
    for b, reel, reel_v, sid in beats():
        fx = b["fx"]
        tr = b.get("tr")
        if fx != "plate" and tr in TR_LABEL and tr not in tr_seen:      # a transition written on an effect beat (examples/fx2)
            tr_seen.add(tr)
            name = f"tr_{tr}"
            if not fresh(OUT / name, reel): cut(reel, b["t"] - tr_window(tr)[0], tr_window(tr)[1], OUT / name, w=360)
            if reel_v.exists() and not fresh(OUT / f"{name}_v", reel_v): cut(reel_v, b["t"] - tr_window(tr)[0], tr_window(tr)[1], OUT / f"{name}_v", w=200)
            trans.append((tr, TR_LABEL[tr], name))
        if b.get("_tr_only"): continue
        if fx in PREFER and reel.parent.parent.name != PREFER[fx]: continue
        if fx == "plate":
            if b.get("tr") and b["tr"] != "hard":
                name = f"tr_{b['tr']}"
                if not fresh(OUT / name, reel): cut(reel, b["t"] - tr_window(tr)[0], tr_window(tr)[1], OUT / name, w=360)
                if reel_v.exists() and not fresh(OUT / f"{name}_v", reel_v): cut(reel_v, b["t"] - tr_window(tr)[0], tr_window(tr)[1], OUT / f"{name}_v", w=200)
                trans.append((b["tr"], b.get("label", ""), name))
            continue
        band = b.get("preview")                 # a variant worth its own card (e.g. media with 3 vs 200 items)
        key = f"{fx}-{band}" if band else fx
        if key in seen: continue
        seen.add(key)
        if not fresh(OUT / key, reel): cut(reel, b["t"], b["d"], OUT / key)
        if reel_v.exists() and not fresh(OUT / f"{key}_v", reel_v): cut(reel_v, b["t"], b["d"], OUT / f"{key}_v", w=240)
        doc = (aefx.FX[fx].__doc__ or "").strip().replace("\n", " ")
        title, _, how = doc.partition(":")
        if not title.strip() or not how.strip():
            title = title.strip() or card_title(fx)
        if is_3d(fx):
            title = card_title(fx)                      # the docstring only lists the parameters
        if card_minimal(fx) or not how.strip():
            how = card_line(fx, "怎么动") or how        # the card says it for readers; the docstring is for the code
        title, how = for_readers(fx, title, how)
        sid = PREVIEW_STYLE.get(fx, sid)
        import inspect
        params = sorted(set(re.findall(r'p\[["\'](\w+)["\']\]|p\.get\(["\'](\w+)["\']', inspect.getsource(aefx.FX[fx]))))
        keys = sorted({a or b_ for a, b_ in params} - {"label", "ref"})
        rows.append((fx, title.strip(), how.strip(), keys, b.get("label", ""), b.get("ref", ""), key, b.get("band_label", ""), sid))
        if fx in carded: continue
        carded.add(fx)
        if hand_written(CARDS / f"{fx}.md"): continue      # written / edited by hand: keep it
        src_b = ORIG.get(key, b)               # the example shows the beat as written in its demo reel (original asset paths)
        ex = {k: v for k, v in src_b.items() if k not in ("t", "d", "tr", "label", "ref")}
        ex = {"scene": "fx", **{k: v for k, v in ex.items() if k != "scene"}, "t": "@关键词"}
        (CARDS / f"{fx}.md").write_text(f"""# `{fx}` · {title.strip()}

<img src="../../assets/previews/fx/{fx}.webp" width="480" alt="{fx} 横屏"> <img src="../../assets/previews/fx/{fx}_v.webp" width="160" alt="{fx} 竖屏">

**怎么动**：{how.strip()}

| 项 | 内容 |
|---|---|
| 类别 | {cat_of(fx)} |
| 适合的句子 | {SUIT.get(fx, '—')} |
| 建议时长 | {DUR.get(fx, '2–3 秒')} |
| 参数 | {', '.join(f'`{k}`' for k in keys) or '—'} |
| 横屏 / 竖屏 | ✓ / ✓（尺寸用 vmin，竖屏自动缩放） |
| 人气依据 | {b.get('ref', '—')} |

```json
{json.dumps(ex, ensure_ascii=False, indent=1)}
```

**已知坑**：{PIT.get(fx, '无')}
""", encoding="utf-8")
    order = {k: i for i, k in enumerate(ORIG)}          # list cards in demo-reel order, so neighbours come in different styles
    rows.sort(key=lambda r: order.get(r[6], len(order)))
    if ADD is not None:
        return merge(rows, trans)
    md = ["# 效果目录 · Effects", "", "每个效果都是 `scripts/h9/aefx.py` 里的一个函数，在 `video.json` 里写成一个 beat：", "",
          '```json\n{"scene": "fx", "fx": "stomp", "words": ["大家", "都在用", "AI"], "t": "@大家"}\n```', "",
          "排名和人气依据见 [`references/ae_popular.md`](../references/ae_popular.md)。横屏、竖屏同一套参数。", "", DOC_NOTE, "", "## 效果", ""]
    lead = heading_row(rows)
    for fx, title, how, keys, label, ref, key, band, sid in rows:
        if is_3d(fx) and HEAD_3D not in md:
            md += [HEAD_3D, "", NOTE_3D, ""]
        if key != fx:      # band variants: one extra preview line under the effect
            if fx in lead and lead[fx][6] == key:
                md += variant_entry(fx, title, how)
            md += [f'<img src="../assets/previews/fx/{key}.webp" width="320" alt="{fx} {band}"> {band}', ""]
            continue
        md += doc_entry(fx, title, how, keys, ref)
    md += tr_section([k for k, label, name in trans]) + TR_HEAD
    for k, label, name in trans:
        md.append(f'| `{k}` | <img src="../assets/previews/fx/{name}.webp" width="240"> | {label} |')
    DOC.write_text("\n".join(md) + "\n", encoding="utf-8")
    # agent index: one line per effect, pick by name without reading the library
    idx = ["# 九帽动效 · 效果索引（给 AI 读）", "", "在 video.json 里写 {\"scene\": \"fx\", \"fx\": \"<id>\", ...}；转场写在下一个 beat：\"tr\": \"<id>\"。配方卡：references/effects/<id>.md", ""]
    idx += [index_line(r[0], r[1]) for r in rows if r[6] == r[0] or lead.get(r[0]) is r]
    idx += ["", "## 转场"] + [f"- {k}: {label}" for k, label, _ in trans]
    (GALLERY / "llms.txt").write_text("\n".join(idx) + "\n", encoding="utf-8")
    (GALLERY / "effects.json").write_text(json.dumps(
        {"effects": [with_tags({"id": fx, "file": key, "band": band, "title": title, "how": how, "cat": cat_of(fx), "ref": ref, "label": label, "suit": suit_of(fx),
                                "style": sid, "style_name": STYLE_NAMES.get(sid, sid)}, fx)
                     for fx, title, how, keys, label, ref, key, band, sid in rows],
         "transitions": [with_tags({"id": k, "label": label, "file": name}, k) for k, label, name in trans],
         "styles": custom_styles()}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(DOC, len({r[0] for r in rows}), "effects,", len(rows), "cards,", len(trans), "transitions")


def merge(rows, trans):
    """--add: append the new rows / transitions to the lists already written (same formats as main()), keep every
    entry that is there, refresh the category of listed effects (a category can be renamed or merged)."""
    data = json.loads((GALLERY / "effects.json").read_text(encoding="utf-8-sig"))
    have = {e["file"] for e in data["effects"]}
    have_tr = {x["id"] for x in data["transitions"]}
    new_rows = [r for r in rows if r[6] not in have]
    new_tr = [x for x in trans if x[0] not in have_tr]
    for e in data["effects"]:
        e["cat"] = cat_of(e["id"])
    data["effects"] += [with_tags({"id": fx, "file": key, "band": band, "title": title, "how": how, "cat": cat_of(fx), "ref": ref, "label": label,
                                   "suit": suit_of(fx), "style": sid, "style_name": STYLE_NAMES.get(sid, sid)}, fx)
                        for fx, title, how, keys, label, ref, key, band, sid in new_rows]
    data["transitions"] += [with_tags({"id": k, "label": label, "file": name}, k) for k, label, name in new_tr]
    (GALLERY / "effects.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    md = DOC.read_text(encoding="utf-8")
    head, sep, tail = md.partition("\n## 转场\n")
    tail = tail[tail.index(TR_HEAD[0]):]                      # the table; the text above it is written again
    add = []
    lead = heading_row(new_rows)
    for fx, title, how, keys, label, ref, key, band, sid in new_rows:
        if is_3d(fx) and HEAD_3D not in head and HEAD_3D not in add:
            add += [HEAD_3D, "", NOTE_3D, ""]
        if key != fx:
            if fx in lead and lead[fx][6] == key and f"### `{fx}` " not in head:
                add += variant_entry(fx, title, how)
            add += [f'<img src="../assets/previews/fx/{key}.webp" width="320" alt="{fx} {band}"> {band}', ""]
            continue
        add += doc_entry(fx, title, how, keys, ref)
    tail = tail.rstrip("\n").split("\n") + [f'| `{k}` | <img src="../assets/previews/fx/{name}.webp" width="240"> | {label} |' for k, label, name in new_tr]
    body = head.rstrip("\n") + "\n" + ("\n" + "\n".join(add).rstrip("\n") + "\n" if add else "")
    top = tr_section([x["id"] for x in data["transitions"]])
    DOC.write_text(body + "\n" + "\n".join(top + tail) + "\n", encoding="utf-8")
    idx = (GALLERY / "llms.txt").read_text(encoding="utf-8").rstrip("\n").split("\n")
    out = []
    for ln in idx:
        m = re.match(r"- (\w+) \[[^\]]*\]:", ln)
        out.append(re.sub(r"\[[^\]]*\]", f"[{cat_label(m.group(1))}]", ln, count=1) if m else ln)
    k = out.index("## 转场")
    while k > 0 and out[k - 1] == "": k -= 1
    lines = [index_line(r[0], r[1]) for r in new_rows if r[6] == r[0] or (lead.get(r[0]) is r and f"- {r[0]} [" not in "\n".join(idx))]
    out = out[:k] + lines + out[k:] + [f"- {kk}: {label}" for kk, label, _ in new_tr]
    (GALLERY / "llms.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(DOC, f"+{len({r[0] for r in new_rows})} effects, +{len(new_tr)} transitions")


if __name__ == "__main__":
    main()
