# 效果目录 · Effects

每个效果都是 `scripts/h9/aefx.py` 里的一个函数，在 `video.json` 里写成一个 beat：

```json
{"scene": "fx", "fx": "stomp", "words": ["大家", "都在用", "AI"], "t": "@大家"}
```

排名和人气依据见 [`references/ae_popular.md`](../references/ae_popular.md)。横屏、竖屏同一套参数。

## 效果

### `parallax` — 2.5D 照片视差 (#2, VoluMax/Photomotion; MDMZ 1171万播放)

<img src="../assets/previews/fx/parallax.webp" width="480" alt="parallax">

clean plate + cut-out subject on separate depths, the camera dollies in so the subject separates from the background; optional title sits BETWEEN the layers. plate | image | video as the ground (+focus); fg optional (a transparent PNG cut-out).

- 参数：`fg`, `focus`, `image`, `plate`, `text`, `video`
- 人气：VoluMax 2.64万份 · MDMZ 教程 1171万播放

### `burst` — 形状元素爆发 (Shape Elements burst)

<img src="../assets/previews/fx/burst.webp" width="480" alt="burst">

radial lines + ring + dots fire as the word slams in.

- 参数：—
- 人气：Graphics Pack 2.62万份 · SonduckFilm 321万播放

### `stomp` — 重拍排版 Stomp (#4, TypoKing 1.34万份; B站动态歌词排版 898万)

<img src="../assets/previews/fx/stomp.webp" width="480" alt="stomp">

one word per beat slams full-frame, sizes alternate, every third beat inverts the frame; a 2-frame jolt on each hit. words: 1–12 (a list, "a|b|c", or just text → split into words). Long words wrap to two lines. With narration timestamps each word lands the moment it is spoken (like lyric typography).

- 参数：`beat`, `text`, `words`
- 人气：TypoKing 1.34万份 · B站动态歌词排版 898万播放

### `mask_up` — 行遮罩上移 (the most-used title reveal)

<img src="../assets/previews/fx/mask_up.webp" width="480" alt="mask_up">

each line rises out of its own mask, expo.out.

- 参数：`sub`
- 人气：YouTube 153万 / 145万播放

### `mosaic` — 照片墙拼合 (#6, Mosaic Photo Reveal 1.6万份)

<img src="../assets/previews/fx/mosaic.webp" width="480" alt="mosaic">

tiles fly in from depth and assemble a wall, then the camera pushes into one tile until it fills the frame. images: 1…24 of any aspect (fewer than 12 → varied crops; 12–24 → one tile each, the grid re-shapes to the count); clips may be mixed in (up to 6 play, the rest show a still).

- 参数：`focus`, `image`, `images`, `video`
- 人气：Mosaic Photo Reveal 1.6万份

### `cartoon` — 卡通冲击特效 (#7, 140 Flash FX 1.47万份)

<img src="../assets/previews/fx/cartoon.webp" width="480" alt="cartoon">

speed lines, a jagged impact star, smoke puffs — on twos (12 fps steps).

- 参数：`text`
- 人气：140 Flash FX 1.47万份

### `apple_blur` — 苹果式逐字模糊渐显 (#9, 206.8万 2025)

<img src="../assets/previews/fx/apple_blur.webp" width="480" alt="apple_blur">

each glyph fades up out of a soft blur and a small rise, grey→white.

- 参数：—
- 人气：206.8万播放（2025）

### `portal` — 瞳孔穿梭 / 穿洞推进 (#10, B站364.5万 2025)

<img src="../assets/previews/fx/portal.webp" width="480" alt="portal">

a hole opens on a point of frame A showing frame B, then the camera dives through the hole until B fills the screen. image|video and image2|video2 (+focus, focus2).

- 参数：`focus`, `focus2`, `image`, `image2`, `video`, `video2`, `x`, `y`
- 人气：B站 364.5万播放（2025）

### `shine` — 光泽扫过 (Shine / CC Light Sweep) on a title

<img src="../assets/previews/fx/shine.webp" width="480" alt="shine">

a bright band travels across the glyphs once.

- 参数：—
- 人气：Gold Simple Titles 1.1万份

### `neon` — 霓虹点亮 (#12, Neon Sign Kit 1万份)

<img src="../assets/previews/fx/neon.webp" width="480" alt="neon">

tube text stutters on (stepped flicker pattern), then holds with a steady glow.

- 参数：`color`
- 人气：Neon Sign Kit 1万份

### `notify` — 手机通知界面 (#13, Envato Elements「Elements」热门第1)

<img src="../assets/previews/fx/notify.webp" width="480" alt="notify">

iOS-style banners drop in one after another and stack. items: 1–6 of "应用：消息" | [应用, 消息] | {app, text}; long messages wrap to two lines; the stack scales to fit.

- 参数：`items`, `line`
- 人气：Envato Elements「Elements」热门第1

### `lower3` — 下三分之一字条 (#14, Lower Thirds 第1名 6.3K)

<img src="../assets/previews/fx/lower3.webp" width="480" alt="lower3">

accent bar grows, name slides out of a mask, role follows.

- 参数：`sub`, `text`
- 人气：Lower Thirds 第1名 6.3K份

### `glitch` — 故障 RGB 分离 (Glitch / RGB split)

<img src="../assets/previews/fx/glitch.webp" width="480" alt="glitch">

red & cyan copies jitter on stepped frames, then lock.

- 参数：`text`
- 人气：Video Copilot 198万播放

### `triple` — 三连 (like · coin · favourite …)

<img src="../assets/previews/fx/triple.webp" width="480" alt="triple">

1–5 icons pop in sequence, each with a ring burst; the B站/抖音 staple ending. labels: list of 1–5 (icons in order: 点赞 投币 收藏 转发 评论); icons: optional indices into that set.

- 参数：`icons`, `labels`
- 人气：555 Animated Icons 6.4K份 · B站三连 157万

### `callout` — 标注引线 (Callout title)

<img src="../assets/previews/fx/callout.webp" width="480" alt="callout">

a dot pops on the subject, the leader line draws out, the label slides along it. image | video (+focus) as the ground; one point (x, y, text, sub) or points: [{x, y, text, sub}, …] up to 4. Labels turn left when the point is on the right third, and drop below when it is near the top.

- 参数：`focus`, `image`, `points`, `sub`, `text`, `video`, `x`, `y`
- 人气：Call-Out Titles 4.5K份

### `odometer` — 数字滚轮 (Odometer / number wheel)

<img src="../assets/previews/fx/odometer.webp" width="480" alt="odometer">

each digit column spins down to its value, staggered. value: 46479 | "46,479" | -3.5 | "97.5" | 1.2e9 (numbers get thousands separators; zh:true → 万/亿).

- 参数：`unit`, `value`, `zh`
- 人气：YouTube 162.6万播放

### `collage` — 拼贴剪纸 (#21, Fakeplastictree Collage 203.5万)

<img src="../assets/previews/fx/collage.webp" width="480" alt="collage">

torn-edge photo pieces land on paper on twos, tape, a hand-drawn arrow. images: 1–9 of any aspect (each piece keeps its picture's shape; clips play inside their frames); text: the handwritten note.

- 参数：`focus`, `image`, `images`, `text`, `video`
- 人气：Fakeplastictree 203.5万播放

### `write_on` — 描边书写 → 填色 (Trim Paths on text / 手写签名)

<img src="../assets/previews/fx/write_on.webp" width="480" alt="write_on">

glyph outlines draw on, then the fill floods in.

- 参数：`text`
- 人气：YouTube 128.5万 / 123.7万播放

### `match_cut` — 文字匹配剪辑 Text Match Cut (#23, Envato Elements 标题热门第1/2)

<img src="../assets/previews/fx/match_cut.webp" width="480" alt="match_cut">

the word holds its exact place while everything around it hard-cuts — background, colour field and typeface change every few frames. Each cut is a designed pair (ground + type treatment), so the word always reads. images: 0…N (all are cycled; clips play as grounds).

- 参数：`focus`, `images`, `text`
- 人气：Envato Elements 标题热门第1、2名

### `impact` — 冲击抖动 (#24, Bricks 106.8万 2025)

<img src="../assets/previews/fx/impact.webp" width="480" alt="impact">

the title slams in and the whole frame takes a decaying camera shake.

- 参数：—
- 人气：Bricks 106.8万播放（2025）

### `typewriter` — 打字机 + 光标

<img src="../assets/previews/fx/typewriter.webp" width="480" alt="typewriter">

one glyph per 2 frames, blinking caret (deterministic blink on the timeline).

- 参数：`text`
- 人气：T5 · 科技 / 教程类必备

### `scramble` — 乱码解码 (Decoder / Scramble)

<img src="../assets/previews/fx/scramble.webp" width="480" alt="scramble">

every slot is a reel of random glyphs that steps (not slides) onto its real character, slots settling left→right. Pure transforms with a steps() ease, so it seeks in any order.

- 参数：`pool`, `text`
- 人气：科技类标题高频

### `tracking` — 字距收拢 (Tracking In)

<img src="../assets/previews/fx/tracking.webp" width="480" alt="tracking">

glyphs start spread wide and drift together while sharpening — done with transforms (x offset ∝ distance from the centre of its own line), so it never snaps to whole pixels like letter-spacing would.

- 参数：`spread`
- 人气：电影片头经典

### `flip3d` — 逐字三维翻转 (3D Flip per character)

<img src="../assets/previews/fx/flip3d.webp" width="480" alt="flip3d">

rotateX from -100°, transform-origin bottom, perspective on the line.

- 参数：—
- 人气：文字动效合集高频

### `ghost_type` — 巨型虚影背景字 (Ghost / outline background type)

<img src="../assets/previews/fx/ghost_type.webp" width="480" alt="ghost_type">

a huge outlined word drifts behind small foreground copy.

- 参数：`ghost`, `text`
- 人气：B站「碰撞吧！」107万播放

### `lockup` — 中英双语锁定 + 注释引线 (type specimen lockup)

<img src="../assets/previews/fx/lockup.webp" width="480" alt="lockup">

headline, latin line, 0–4 leader-line annotations.

- 参数：`notes`
- 人气：B站「碰撞吧！」107万播放

### `diffuse` — 弥散光 (diffuse gradient blobs)

<img src="../assets/previews/fx/diffuse.webp" width="480" alt="diffuse">

1–5 soft colour blobs orbit slowly behind a calm title.

- 参数：`colors`
- 人气：B站「碰撞吧！」107万播放

### `gooey` — 粘性碰撞 (gooey metaballs)

<img src="../assets/previews/fx/gooey.webp" width="480" alt="gooey">

two balls approach, merge with a liquid neck, bounce apart; squash & stretch. labels: optional [左, 右] — two words that ride under the balls (e.g. 流量 / 供应链).

- 参数：`labels`
- 人气：S5 · B站「碰撞吧！」107万播放

### `earth_zoom` — 

<img src="../assets/previews/fx/earth_zoom.webp" width="480" alt="earth_zoom">



- 参数：`from_lat`, `from_lon`, `km`, `lat`, `lon`, `sub`, `text`, `zoom`
- 人气：Ultimate Earth Zoom Toolkit 9.5K · Google Earth Studio 缩放教程 207万播放

### `map_route` — 

<img src="../assets/previews/fx/map_route.webp" width="480" alt="map_route">



- 参数：`chips`, `from`, `from_sub`, `points`, `stops`, `to`, `to_sub`
- 人气：Map Route Generator 3.5K · Ignace Aleya 动画旅行地图 169.5万播放

### `bars` — 

<img src="../assets/previews/fx/bars.webp" width="480" alt="bars">



- 参数：`compact`, `dec`, `growth`, `hl`, `items`, `note`, `orient`, `title`, `unit`
- 人气：Infographic Maker 2.6K · Mapal VOX 式信息图 34.6万播放

### `line_draw` — 

<img src="../assets/previews/fx/line_draw.webp" width="480" alt="line_draw">



- 参数：`compact`, `dec`, `note`, `points`, `title`, `unit`
- 人气：Envato Popular「Line Chart Infographic」· SonduckFilm 23.2万播放

### `donut` — 

<img src="../assets/previews/fx/donut.webp" width="480" alt="donut">



- 参数：`center`, `dec`, `segments`, `sub`, `text`, `value`
- 人气：Envato Popular「Infographic Pie Chart 250+」· Move Shapes 17.6万播放

### `timeline` — 

<img src="../assets/previews/fx/timeline.webp" width="480" alt="timeline">



- 参数：`hl`, `items`
- 人气：Company Timeline 3.2K（Titles 第 9）· Smertimba 23.9万播放

### `chat` — 

<img src="../assets/previews/fx/chat.webp" width="480" alt="chat">



- 参数：`a`, `hl`, `placeholder`, `q`, `title`, `turns`
- 人气：Envato Elements「Elements」Popular 第 1 · Text Messages 3.8K

### `hud_lock` — 

<img src="../assets/previews/fx/hud_lock.webp" width="480" alt="hud_lock">



- 参数：`image`, `readouts`, `text`, `v`, `video`, `video_start`
- 人气：Quantum HUD Infographic 5.9K（Infographics 第 1）

### `glass` — 

<img src="../assets/previews/fx/glass.webp" width="480" alt="glass">



- 参数：`compact`, `dec`, `image`, `kicker`, `rows`, `tag`, `text`, `unit`, `value`, `value_text`, `video`, `video_start`
- 人气：Bricks「Animate Like Apple」76万播放（2025）· Envato「Real Glass FX」Popular 第 4

### `text_mask` — 

<img src="../assets/previews/fx/text_mask.webp" width="480" alt="text_mask">



- 参数：`image`, `images`, `sub`, `text`
- 人气：SonduckFilm「5 Quick Text Effects」76.7万播放 · Mixkit Video Mask Title

<img src="../assets/previews/fx/media-1.webp" width="320" alt="media 1 张"> 1 张

<img src="../assets/previews/fx/media-2.webp" width="320" alt="media 2 张"> 2 张

<img src="../assets/previews/fx/media-3.webp" width="320" alt="media 3 张"> 3 张

<img src="../assets/previews/fx/media-5.webp" width="320" alt="media 5 张"> 5 张

<img src="../assets/previews/fx/media-12.webp" width="320" alt="media 12 张"> 12 张

<img src="../assets/previews/fx/media-40.webp" width="320" alt="media 40 张"> 40 张

<img src="../assets/previews/fx/media-200.webp" width="320" alt="media 200 张"> 200 张

<img src="../assets/previews/fx/media-video.webp" width="320" alt="media 视频混排"> 视频混排

### `cite_pdf` — 

<img src="../assets/previews/fx/cite_pdf.webp" width="480" alt="cite_pdf">



- 参数：`cite`, `file`, `kicker`, `page_label`, `pdf`, `quote`, `zh`
- 人气：判决书 / 财报 / 研报原文高亮

### `cite_paper` — 

<img src="../assets/previews/fx/cite_paper.webp" width="480" alt="cite_paper">



- 参数：`abstract`, `arxiv`, `authors`, `cites`, `doi`, `figure`, `hl`, `max_authors`, `takeaway`, `title`, `venue`, `year`
- 人气：论文标题页 + 摘要高亮

### `cite_article` — 

<img src="../assets/previews/fx/cite_article.webp" width="480" alt="cite_article">



- 参数：`box`, `byline`, `date`, `dek`, `excerpt`, `focus`, `headline`, `hl`, `image`, `kicker`, `outlet`, `points`, `section`, `url`
- 人气：「据某某报道」：标题 + 原文摘录 + 要点

### `cite_quote` — 

<img src="../assets/previews/fx/cite_quote.webp" width="480" alt="cite_quote">



- 参数：`date`, `hl`, `image`, `name`, `role`, `source`, `text`, `year`, `zh`
- 人气：名人原话 + 出处 + 译文

### `cite_post` — 

<img src="../assets/previews/fx/cite_post.webp" width="480" alt="cite_post">



- 参数：`avatar`, `counts`, `date`, `handle`, `hl`, `image`, `name`, `stat`, `text`, `time`, `verified`, `zh`
- 人气：平台中立的帖子卡：不用任何平台界面和标志

### `cite_video` — 

<img src="../assets/previews/fx/cite_video.webp" width="480" alt="cite_video">



- 参数：`caption`, `focus`, `hl`, `image`, `kicker`, `license`, `quote`, `source`, `start`, `title`, `video`, `year`
- 人气：片段真实播放 · 进度条 · 时间码

### `cite_stack` — 

<img src="../assets/previews/fx/cite_stack.webp" width="480" alt="cite_stack">



- 参数：`claim`, `kicker`, `sources`, `tally`
- 人气：交叉验证：每条来源打勾，连线汇到结论

### `list_stack` — 

<img src="../assets/previews/fx/list_stack.webp" width="480" alt="list_stack">



- 参数：`hl`, `items`, `strike`, `style`, `title`
- 人气：Envato Elements「Checklist Pack」热门 · talkcraft numbered-step-stack

### `steps` — 

<img src="../assets/previews/fx/steps.webp" width="480" alt="steps">



- 参数：`hl`, `items`, `title`
- 人气：talkcraft step-timeline-vertical · 教程类「三步做出……」

### `ranking` — 

<img src="../assets/previews/fx/ranking.webp" width="480" alt="ranking">



- 参数：`hide_top`, `items`, `title`, `unit`
- 人气：盘点类「年度十大」格式 · talkcraft number-slab-pop

### `term_card` — 

<img src="../assets/previews/fx/term_card.webp" width="480" alt="term_card">



- 参数：`definition`, `example`, `host`, `pos`, `reading`, `source`, `sub`, `term`, `text`
- 人气：talkcraft info-term-card · 回形针 / 所长林超的概念卡

### `word_swap` — 

<img src="../assets/previews/fx/word_swap.webp" width="480" alt="word_swap">



- 参数：`host`, `mode`, `post`, `pre`, `words`
- 人气：talkcraft word-slot-cycle · Rotating Words 标题模板

### `pros_cons` — 

<img src="../assets/previews/fx/pros_cons.webp" width="480" alt="pros_cons">



- 参数：`cons`, `labels`, `pros`, `verdict`
- 人气：测评类口播标配 · Envato Elements Checklist Pack

### `quadrant` — 

<img src="../assets/previews/fx/quadrant.webp" width="480" alt="quadrant">



- 参数：`hl`, `items`, `note`, `quads`, `x_axis`, `y_axis`
- 人气：咨询式 2×2 定位图（BCG 矩阵式）

### `countdown` — 

<img src="../assets/previews/fx/countdown.webp" width="480" alt="countdown">



- 参数：`ask`, `from`, `question`, `reveal`, `to`
- 人气：VideoHive Elements countdown 大类 · talkcraft countdown-arc-scatter

### `chapter_bar` — 

<img src="../assets/previews/fx/chapter_bar.webp" width="480" alt="chapter_bar">



- 参数：`chapters`, `hl`, `now`, `title`
- 人气：talkcraft chapter-progress-list · B 站分 P 目录

### `table` — 

<img src="../assets/previews/fx/table.webp" width="480" alt="table">



- 参数：`compact`, `header`, `hl_cell`, `hl_col`, `hl_row`, `max_rows`, `note`, `paren`, `title`, `transpose`
- 人气：VideoHive Infographic Maker 2.6K · Mapal VOX 式信息图 34.6万播放

### `statement_table` — 

<img src="../assets/previews/fx/statement_table.webp" width="480" alt="statement_table">



- 参数：`dec`, `hl`, `hl_note`, `period`, `title`, `unit`
- 人气：VideoHive Infographic Maker 2.6K · Mapal VOX 式信息图 34.6万播放

### `waterfall` — 

<img src="../assets/previews/fx/waterfall.webp" width="480" alt="waterfall">



- 参数：`compact`, `dec`, `note`, `orient`, `readout`, `title`, `unit`
- 人气：VideoHive Infographic Maker 2.6K · Mapal VOX 式信息图 34.6万播放

### `scale_compare` — 

<img src="../assets/previews/fx/scale_compare.webp" width="480" alt="scale_compare">



- 参数：`a_label`, `b_label`, `basis`, `dec`, `head`, `icon`, `method`, `mode`, `ratio`, `ratio_label`, `ref_value`, `unit_name`, `value`
- 人气：Envato Popular Infographic · Mapal VOX 式信息图 34.6万播放

### `bar_race` — 柱状图赛跑

<img src="../assets/previews/fx/bar_race.webp" width="480" alt="bar_race">



- 参数：`compact`, `csv`, `dec`, `hl`, `note`, `title`, `top`, `transpose`, `unit`
- 人气：—

### `stacked_bars` — 

<img src="../assets/previews/fx/stacked_bars.webp" width="480" alt="stacked_bars">



- 参数：`compact`, `csv`, `dec`, `hl`, `note`, `orient`, `percent`, `title`, `total_col`, `totals`, `unit`, `x`
- 人气：SonduckFilm Bar Infographics 23.2万播放 · Infographic Maker 2.6K

### `formula` — 

<img src="../assets/previews/fx/formula.webp" width="480" alt="formula">



- 参数：`dec`, `lhs`, `note`, `ops`, `result`, `terms`, `unit`
- 人气：YouTube 数字滚动教程 162.6万播放 · Envato Popular Number Counter

### `bars_csv` — 

<img src="../assets/previews/fx/bars_csv.webp" width="480" alt="bars_csv">



- 参数：`fxid`, `limit`, `scale`, `sort`
- 人气：VideoHive Infographic Maker 2.6K · Mapal VOX 式信息图 34.6万播放

### `scroll_shot` — 

<img src="../assets/previews/fx/scroll_shot.webp" width="480" alt="scroll_shot">



- 参数：`dark_chrome`, `frame`, `image`, `shot`, `tab`, `toc`, `url`
- 人气：VideoHive Minimal Website Presentation 1.9K

### `screencast` — 

<img src="../assets/previews/fx/screencast.webp" width="480" alt="screencast">



- 参数：`clicks`, `clicks_json`, `cursor`, `dark_chrome`, `frame`, `hl`, `image`, `start`, `steps`, `tab`, `url`, `video`
- 人气：VideoHive iTouch 2 App Promo 2.1K

### `spotlight` — 

<img src="../assets/previews/fx/spotlight.webp" width="480" alt="spotlight">



- 参数：`boxes`, `dark_chrome`, `dim`, `frame`, `image`, `start`, `url`, `video`, `zoom`
- 人气：VideoHive Explainer Video Toolkit 4 2.5K

### `code` — 

<img src="../assets/previews/fx/code.webp" width="480" alt="code">



- 参数：`at_hl`, `cmd`, `hl`, `mode`, `output`, `prompt`, `title`
- 人气：Askiko Typewriter Text Effect 113.3 万播放

### `comment_thread` — 

<img src="../assets/previews/fx/comment_thread.webp" width="480" alt="comment_thread">



- 参数：`comments`, `hl`, `items`, `mock`, `mock_label`, `placeholder`, `sort`, `text`, `title`, `total`
- 人气：Envato「Social Media Comments」评论截图包常年在社交类前列

### `im_chat` — 

<img src="../assets/previews/fx/im_chat.webp" width="480" alt="im_chat">



- 参数：`items`, `messages`, `mock`, `mock_label`, `read`, `title`
- 人气：Envato「Text Messages」3.8K 份

### `profile_card` — 

<img src="../assets/previews/fx/profile_card.webp" width="480" alt="profile_card">



- 参数：`follow`, `hl`, `mock`, `mock_label`
- 人气：Envato「Lower Thirds」6.3K 份 · 社交名片模板

<img src="../assets/previews/fx/profile_card-group.webp" width="320" alt="profile_card 多人并列"> 多人并列

### `equity_tree` — 

<img src="../assets/previews/fx/equity_tree.webp" width="480" alt="equity_tree">



- 参数：`hl`, `holders`, `mock`, `mock_label`, `mode`, `root`, `subs`, `summary`
- 人气：企查查 / 天眼查式股权图 · Envato「Organizational Chart」

### `china_map` — 

<img src="../assets/previews/fx/china_map.webp" width="480" alt="china_map">



- 参数：`dec`, `dot_unit`, `dots`, `focus`, `highlight`, `hl`, `legend`, `list`, `mock`, `mock_label`, `points`, `seed`, `title`, `top`, `unit`, `values`
- 人气：Envato「China Map」地图信息图包

<img src="../assets/previews/fx/china_map-dots.webp" width="320" alt="china_map 门店撒点"> 门店撒点

### `danmaku` — 

<img src="../assets/previews/fx/danmaku.webp" width="480" alt="danmaku">



- 参数：`bg`, `count`, `hl_text`, `items`, `mock`, `mock_label`, `seed`, `speed`, `t_hl`
- 人气：B站弹幕刷屏 · 二创与口播常用

### `receipt` — 

<img src="../assets/previews/fx/receipt.webp" width="480" alt="receipt">



- 参数：`currency`, `discount`, `items`, `mock`, `mock_label`, `no`, `note`, `paid`, `seed`, `store`, `time`, `total`
- 人气：Envato「Receipt」mockup

### `cold_open` — 

<img src="../assets/previews/fx/cold_open.webp" width="480" alt="cold_open">



- 参数：`clips`, `grade`, `kicker`, `sub`, `title`
- 人气：电影预告 / 纪录片冷开场

### `suspense` — 

<img src="../assets/previews/fx/suspense.webp" width="480" alt="suspense">



- 参数：`countdown`, `dec`, `q`, `reveal`, `sub`, `unit`, `value`
- 人气：句中停 1.15 秒，再落数字

### `interlude` — 

<img src="../assets/previews/fx/interlude.webp" width="480" alt="interlude">



- 参数：`beats`, `bpm`, `clips`, `grade`, `kicker`, `letterbox`, `source`, `title`
- 人气：不说话的 2.8 秒

### `beat_cut` — 

<img src="../assets/previews/fx/beat_cut.webp" width="480" alt="beat_cut">



- 参数：`every`, `items`, `theme`, `ticks`
- 人气：纯音乐 3.6 秒，100 bpm，每拍一切

### `breather` — 

<img src="../assets/previews/fx/breather.webp" width="480" alt="breather">



- 参数：`focus`, `held`, `image`, `kicker`, `lift`, `meter`, `mood`, `sub`, `text`, `video`
- 人气：金句后停 2.6 秒

### `pip` — 

<img src="../assets/previews/fx/pip.webp" width="480" alt="pip">



- 参数：`back_at`, `corner`, `focus`, `host_fit`, `host_focus`, `kicker`, `main`, `main_start`, `name`, `role`, `shape`, `size`, `title`
- 人气：小Lin说、林亦、毕导常用

### `freeze_frame` — 

<img src="../assets/previews/fx/freeze_frame.webp" width="480" alt="freeze_frame">



- 参数：`hold`, `image`, `mode`, `pin`, `pins`, `resume`, `stamp`, `start`, `video`
- 人气：B站科普常用：关键瞬间定格

### `speed_ramp` — 

<img src="../assets/previews/fx/speed_ramp.webp" width="480" alt="speed_ramp">



- 参数：`badge`, `drama`, `focus`, `graph`, `ramp`, `smooth`, `start`, `video`
- 人气：B站「AE 变速卡点」173.4 万播放

### `footage` — 

<img src="../assets/previews/fx/footage.webp" width="480" alt="footage">



- 参数：`band_label`, `focus`, `image`, `name`, `role`, `show_band`, `start`, `subs`, `video`, `zoom`
- 人气：采访切片、素材自带字幕

### `audio_quote` — 

<img src="../assets/previews/fx/audio_quote.webp" width="480" alt="audio_quote">



- 参数：`a`, `audio`, `avatar`, `b`, `bars`, `date`, `kicker`, `quote`, `role`, `source`, `vol`, `who`, `words`
- 人气：Envato「Audio Visualizer」热门

### `podcast` — 

<img src="../assets/previews/fx/podcast.webp" width="480" alt="podcast">



- 参数：`a`, `art`, `audio`, `b`, `ep`, `episode`, `hosts`, `show`, `speaker`, `turns`, `vol`, `words`
- 人气：Envato「Audio Visualizer」热门

### `talking_head` — 

<img src="../assets/previews/fx/talking_head.webp" width="480" alt="talking_head">



- 参数：`broll`, `host_fit`, `name`, `stickers`
- 人气：毕导式口播：跳切 + 贴纸

### `host_point` — 

<img src="../assets/previews/fx/host_point.webp" width="480" alt="host_point">



- 参数：`card`, `host_fit`, `say`, `side`
- 人气：Vox「Look at this」指哪说哪

### `text_pages` — 

<img src="../assets/previews/fx/text_pages.webp" width="480" alt="text_pages">



- 参数：`at`, `dir`, `pages`, `paragraph`, `text`, `title`, `trans`, `translation`
- 人气：Envato Elements「Hook & Captions」Titles Popular 第 12 · B 站动态歌词排版 898 万

### `question_card` — 

<img src="../assets/previews/fx/question_card.webp" width="480" alt="question_card">



- 参数：`answer`, `at_reveal`, `host`, `kicker`, `options`, `q`, `question`, `reveal`, `text`
- 人气：知识区设问手法（小Lin说 / 回形针的问号卡）· Kinetic Typography Pack 4.2K

### `vertical_title` — 

<img src="../assets/previews/fx/vertical_title.webp" width="480" alt="vertical_title">



- 参数：`font`, `mode`, `seal`, `sub`, `text`
- 人气：国风纪录片 / 片头常用的竖排版式

### `flying_words` — 

<img src="../assets/previews/fx/flying_words.webp" width="480" alt="flying_words">



- 参数：`at`, `final`, `items`, `sub`, `words`
- 人气：B 站「PV 中的文字穿梭效果」23 万 · VideoHive Flying Through Words 2.2K

### `number_pages` — 

<img src="../assets/previews/fx/number_pages.webp" width="480" alt="number_pages">



- 参数：`at`, `items`, `per_page`, `text`
- 人气：Number Counter：YouTube 162.6 万 · Envato Popular「Number Counter」

### `combo` — 

<img src="../assets/previews/fx/combo.webp" width="480" alt="combo">



- 参数：`at`, `count`, `final`, `hits`, `tag`, `unit`
- 人气：Number Counter 162.6 万 · Shape Elements burst（Graphics Pack 26.2K）

### `black_slam` — 

<img src="../assets/previews/fx/black_slam.webp" width="480" alt="black_slam">



- 参数：`at`, `hits`, `sub`, `text`, `theme`
- 人气：Camera Move + Impact Shake：Bricks 106.8 万（2025）

### `scribble` — 

<img src="../assets/previews/fx/scribble.webp" width="480" alt="scribble">



- 参数：`at`, `image`, `ink`, `scribbles`, `text`, `theme`
- 人气：B 站「白菜和杜比 手绘科普」69.9 万（2026）· Ben Marriott Hand Drawn 45.4 万

### `scanline` — 

<img src="../assets/previews/fx/scanline.webp" width="480" alt="scanline">



- 参数：`at`, `blocks`, `dir`, `image`, `text`
- 人气：HUD 扫描界面（Quantum HUD Infographic 5.9K）

### `icon_unit` — 

<img src="../assets/previews/fx/icon_unit.webp" width="480" alt="icon_unit">



- 参数：`big`, `big_unit`, `groups`, `icon`, `legend`, `per`, `share`, `sub`, `text`, `total`, `unit`, `value`
- 人气：VideoHive「555 Animated Icons」6.4K · Pictogram Infographic Kit 759

### `scatter` — 

<img src="../assets/previews/fx/scatter.webp" width="480" alt="scatter">



- 参数：`hl`, `hl_note`, `labels`, `log`, `points`, `quad`, `size_lab`, `xlab`, `xunit`, `ylab`, `yunit`
- 人气：VideoHive「Infographic Maker」2.6K · 「Infographics」2.2K

### `funnel` — 

<img src="../assets/previews/fx/funnel.webp" width="480" alt="funnel">



- 参数：`dec`, `floor`, `hl`, `mode`, `pct_label`, `stages`, `unit`
- 人气：VideoHive「Simple Infographics」1.9K · 「Infographic Maker」2.6K

### `radar` — 

<img src="../assets/previews/fx/radar.webp" width="480" alt="radar">



- 参数：`axes`, `fmt`, `hl`, `max`, `series`
- 人气：VideoHive「Infographics」2.2K · 「Quantum HUD」5.9K

### `then_now` — 

<img src="../assets/previews/fx/then_now.webp" width="480" alt="then_now">



- 参数：`change`, `dec`, `now`, `then`
- 人气：Envato Popular「Vertical Split Screen」· SonduckFilm 分屏教程 23.2 万

### `choose_one` — 

<img src="../assets/previews/fx/choose_one.webp" width="480" alt="choose_one">



- 参数：`dec`, `hops`, `options`, `pick`, `q`, `unit`
- 人气：知识区「先猜再揭晓」开场 · 选项卡逐个跳动后落定

### `converge` — 

<img src="../assets/previews/fx/converge.webp" width="480" alt="converge">



- 参数：`dec`, `sources`, `target`, `total`, `unit`
- 人气：VideoHive「3D Earth Connections」3.4K · 「Infographic Maker」2.6K

### `gantt` — 

<img src="../assets/previews/fx/gantt.webp" width="480" alt="gantt">



- 参数：`hi`, `hl`, `lo`, `milestones`, `now`, `tasks`, `unit`
- 人气：VideoHive「Company Timeline」3.2K · Envato「Infographics 6 Roadmaps」

### `decision_tree` — 

<img src="../assets/previews/fx/decision_tree.webp" width="480" alt="decision_tree">



- 参数：`path`, `tree`
- 人气：Envato「Infographics 6 Roadmaps」· VideoHive「Infographic Maker」2.6K

### `area_overlay` — 

<img src="../assets/previews/fx/area_overlay.webp" width="480" alt="area_overlay">



- 参数：`a`, `b`, `ratio_text`, `unit`
- 人气：VideoHive「Infographics 3D Map Kit」3.2K · 「Map Kit」1.4K · Vox 式地图

### `map_timeline` — 

<img src="../assets/previews/fx/map_timeline.webp" width="480" alt="map_timeline">



- 参数：`from`, `labels`, `points`, `to`, `unit`
- 人气：VideoHive「Map Route Generator」3.5K · 「World Map Animation」2.8K

### `street_map` — 

<img src="../assets/previews/fx/street_map.webp" width="480" alt="street_map">



- 参数：`geojson`, `hl`, `route`, `route_label`
- 人气：VideoHive「Map Kit」1.4K · 「3D Map Generator」1.2K

### `logo_wall` — 

<img src="../assets/previews/fx/logo_wall.webp" width="480" alt="logo_wall">



- 参数：`hl`, `kicker`, `logos`, `names`, `sub`, `t_hl`, `title`
- 人气：VideoHive Multi Video & Multi Text Logo Formation 3.8K · Mosaic Photo Reveal 16K

### `halftone` — 

<img src="../assets/previews/fx/halftone.webp" width="480" alt="halftone">



- 参数：`cell`, `focus`, `image`, `ink`, `ink2`, `kicker`, `mode`, `paper`, `src`, `title`
- 人气：Ben Marriott「Make ANYTHING Retro」99.6 万 ·「Instant Dither」30.6 万

### `meme_stage` — 

<img src="../assets/previews/fx/meme_stage.webp" width="480" alt="meme_stage">



- 参数：`at`, `captions`, `images`, `items`, `mode`, `title`
- 人气：Fakeplastictree「Collage」203.5 万 · Ben Marriott Paper Cutout 30.7 万

### `gif_clip` — 

<img src="../assets/previews/fx/gif_clip.webp" width="480" alt="gif_clip">



- 参数：`caption`, `fit`, `focus`, `frame`, `gif`, `speed`, `src`, `title`
- 人气：VideoHive Photo Frames Slideshow 3.6K（Openers 第 3）· Mixkit Polaroid Slideshow

### `svg_art` — 

<img src="../assets/previews/fx/svg_art.webp" width="480" alt="svg_art">



- 参数：`accent`, `bg`, `caption`, `draw`, `fg`, `recolor`, `src`, `svg`, `swap`, `title`
- 人气：「Stroke Logo Animation」128.5 万 · SonduckFilm Stroke Logo Reveal 66.7 万

### `doc_photo` — 

<img src="../assets/previews/fx/doc_photo.webp" width="480" alt="doc_photo">



- 参数：`caption`, `corners`, `hl`, `image`, `kicker`, `ratio`, `src`, `title`
- 人气：Flat Pack FX「Vox Highlighter Effect」31.3 万 · Motion Street「Motion Graphics Like Vox」83.8 万

### `slides` — 

<img src="../assets/previews/fx/slides.webp" width="480" alt="slides">



- 参数：`counter`, `focus`, `pdf`, `slides`, `title`, `zoom`
- 人气：VideoHive Cinematic Parallax Slideshow 5.4K（Openers 第 1）· Photo Slideshow 3D II 2.2K

### `doc_flip` — 

<img src="../assets/previews/fx/doc_flip.webp" width="480" alt="doc_flip">



- 参数：`caption`, `dpi`, `flips`, `hl`, `of`, `pdf`, `quote`, `range`, `target`, `title`
- 人气：Motion Array「Edit A Documentary Like Johnny Harris」53.9 万

### `doc_pick` — 

<img src="../assets/previews/fx/doc_pick.webp" width="480" alt="doc_pick">



- 参数：`caption`, `hl`, `pdf`, `pick`, `quote`, `tag`, `title`
- 人气：Premiere Gal「3D Paper Highlighter」19.8 万 · Documentary Style Pack（Envato Elements 热门）

### `handwrite` — 

<img src="../assets/previews/fx/handwrite.webp" width="480" alt="handwrite">



- 参数：`font`, `ink`, `lines`, `mark`, `paper`, `text`, `tilt`, `title`
- 人气：SonduckFilm「Handwriting Effect」123.7 万 · VideoHive Whiteboard Write 2.1K

### `email_card` — 

<img src="../assets/previews/fx/email_card.webp" width="480" alt="email_card">



- 参数：`attachments`, `body`, `date`, `from`, `inbox`, `sender`, `stamp`, `subject`, `to`
- 人气：Envato Elements「Elements」分类热门：手机通知、搜索框打字等界面元素

### `notice_card` — 

<img src="../assets/previews/fx/notice_card.webp" width="480" alt="notice_card">



- 参数：`body`, `date`, `kind`, `no`, `numbered`, `org`, `signer`, `title`, `watermark`
- 人气：Johnny Harris / Vox 式报纸文件动画 19.6 万（2024）

### `app_flow` — 

<img src="../assets/previews/fx/app_flow.webp" width="480" alt="app_flow">



- 参数：`dark_chrome`, `flow`, `steps`
- 人气：VideoHive Phone 7 App & Gestures 2.6K

### `cursor` — 

<img src="../assets/previews/fx/cursor.webp" width="480" alt="cursor">



- 参数：`dark_chrome`, `frame`, `image`, `path`, `start`, `steps`, `tab`, `theme`, `trail`, `url`, `video`, `zoom`
- 人气：VideoHive Phone 7 App & Gestures 2.6K

### `form_fill` — 

<img src="../assets/previews/fx/form_fill.webp" width="480" alt="form_fill">



- 参数：`cursor`, `done`, `fields`, `sub`, `submit`, `title`
- 人气：Envato Elements「Elements」Popular「Checklist Pack」

### `turntable` — 

<img src="../assets/previews/fx/turntable.webp" width="480" alt="turntable">



- 参数：`image`, `kicker`, `name`, `price`, `specs`, `sway`, `text`, `turns`, `views`
- 人气：VideoHive Product Promo 分类销量榜

### `search_box` — 

<img src="../assets/previews/fx/search_box.webp" width="480" alt="search_box">



- 参数：`button`, `count`, `engine`, `hl`, `mock`, `pick`, `query`, `results`, `suggest`
- 人气：Envato「Search Screen Pro」Popular 第 7

### `relation_graph` — 

<img src="../assets/previews/fx/relation_graph.webp" width="480" alt="relation_graph">



- 参数：`hl`, `layout`, `t_hl`
- 人气：VideoHive Infographic Maker 2.6K · Envato Infographics「AI Workflow」

### `dialogue` — 

<img src="../assets/previews/fx/dialogue.webp" width="480" alt="dialogue">



- 参数：—
- 人气：VideoHive Text Messages 3.8K · Lower Thirds 第 1 名 6.3K

### `interview` — 

<img src="../assets/previews/fx/interview.webp" width="480" alt="interview">



- 参数：`a`, `at_a`, `at_q`, `ep`, `focus`, `host`, `image`, `name`, `org`, `q`, `role`, `start`, `tc`, `topic`, `video`
- 人气：VideoHive Lower Thirds 第 1 名 6.3K

### `opener` — 

<img src="../assets/previews/fx/opener.webp" width="480" alt="opener">



- 参数：`channel`, `en`, `ep`, `show`, `sub`, `text`, `title`
- 人气：VideoHive Openers 31,965 个 · Corporate Typography Pack 2.8K · Fast Intro 2.6K

### `news_flash` — 

<img src="../assets/previews/fx/news_flash.webp" width="480" alt="news_flash">



- 参数：`at`, `headline`, `image`, `image_label`, `items`, `kicker`, `live`, `source`, `text`, `theme`, `ticker`, `ticker_label`, `time`
- 人气：talkcraft news-card-desk · 速报类口播

### `deal_card` — 

<img src="../assets/previews/fx/deal_card.webp" width="480" alt="deal_card">



- 参数：`at`, `countdown`, `countdown_label`, `coupon`, `cur`, `image`, `note`, `price`, `product`, `stock`, `sub`, `tags`, `title`, `unit`, `was`
- 人气：Envato Infographics「Modern Price Tags & Counters」

### `clip_style` — 

<img src="../assets/previews/fx/clip_style.webp" width="480" alt="clip_style">



- 参数：`comments`, `hearts`, `image`, `line`, `live_text`, `name`, `note`, `quote`, `role`, `time`, `title`, `video`, `viewers`
- 人气：直播 / 访谈切片号通用包装 · talkcraft danmu-bubble-praise

### `review_card` — 

<img src="../assets/previews/fx/review_card.webp" width="480" alt="review_card">



- 参数：`at`, `cons`, `image`, `labels`, `max`, `note`, `overall`, `product`, `pros`, `scores`, `stars`, `sub`, `text`, `title`, `verdict`, `verdict_kind`
- 人气：数码 / 工具测评号常用版式：评分条 + 星级 + 结论徽章

### `sponsor_card` — 

<img src="../assets/previews/fx/sponsor_card.webp" width="480" alt="sponsor_card">



- 参数：`ad_tag`, `code`, `code_label`, `cta`, `host`, `image`, `lead`, `logo`, `note`, `points`, `sponsor`, `title`
- 人气：口播恰饭段落「本期视频由……支持」

### `poll_card` — 

<img src="../assets/previews/fx/poll_card.webp" width="480" alt="poll_card">



- 参数：`cta`, `hl`, `host`, `kicker`, `letters`, `mode`, `note`, `options`, `question`, `text`, `total`
- 人气：Envato Elements Popular「YouTube Subscribe」「Checklist Pack」

### `share_card` — 

<img src="../assets/previews/fx/share_card.webp" width="480" alt="share_card">



- 参数：`by`, `date`, `export`, `handle`, `hint`, `host`, `kicker`, `quote`, `text`
- 人气：小红书 / 朋友圈金句图 · scripts/share_card.py 导出单张

### `next_teaser` — 

<img src="../assets/previews/fx/next_teaser.webp" width="480" alt="next_teaser">



- 参数：`ep`, `hints`, `image`, `kicker`, `note`, `text`, `title`, `video`, `when`
- 人气：系列号片尾常用「下期拆 XX」

### `drop_stack` — 掉落堆叠 Drop Stack

<img src="../assets/previews/fx/drop_stack.webp" width="480" alt="drop_stack">

units fall with gravity, bounce once and stack into a column whose height IS the number; a counter ticks on every landing and names the unit that just landed (items, synced to the narration). A dashed outline shows the final height from the first frame, so the eye knows where the count is going.

- 参数：`note`, `title`, `unit`, `value`
- 人气：—

### `pour_fill` — 倒入液面 Pour Fill

<img src="../assets/previews/fx/pour_fill.webp" width="480" alt="pour_fill">

a stream pours into a container outline and the level rises to the percentage; the surface sloshes and settles (or grains heap up and slump flat). From `from` to `value`, with a dashed mark where it started. Over 100 % it overflows: the liquid runs down the outside and pools on the floor.

- 参数：`at`, `caption`, `from`, `note`, `title`, `unit`, `value`
- 人气：—

### `topple` — 多米诺推倒 Topple

<img src="../assets/previews/fx/topple.webp" width="480" alt="topple">

a row of tall slabs, one item written up each spine; a ball rolls in, the first slab tips and knocks the next — a real domino chain (each one leans on its neighbour, never through it) — and as they land flat the row reads left to right: the items become the sentence. An optional headline slams down on top.

- 参数：`hl`, `note`, `text`, `title`
- 人气：—

### `dolly_layers` — 推轨穿层 Dolly Layers

<img src="../assets/previews/fx/dolly_layers.webp" width="480" alt="dolly_layers">

one continuous camera push through 4–6 planes standing at real depth — the title, each item, then the number. The plane at the focal distance is sharp; planes ahead are soft and small, planes behind the lens sweep past and dissolve. Each plane arrives in focus when the narration says it.

- 参数：`title`, `unit`, `value`
- 人气：—

### `rack_focus` — 焦点转移 Rack Focus

<img src="../assets/previews/fx/rack_focus.webp" width="480" alt="rack_focus">

two planes at different depths — the claim on a card close to the lens, the fact further back. The focus pulls from one to the other: the near plane melts into blur and drifts toward camera, the far one sharpens (with a small focus-hunt overshoot) and settles. The pull lands when the narration says the fact.

- 参数：`a`, `a_label`, `at`, `b`, `b_label`
- 人气：—

### `magnet_sort` — 磁极分拣 Magnet Sort

<img src="../assets/previews/fx/magnet_sort.webp" width="480" alt="magnet_sort">

dozens of chips lie scattered over the whole frame; two magnets switch on and every chip flies to its pole (closest first, overshooting into the pile), each pole tallying as its pile grows. The split you see IS the split in the data: 97.5 % vs 2.5 % lands as 39 chips against 1.

- 参数：`a`, `a_value`, `at`, `b`, `b_value`, `chip_a`, `chip_b`, `note`, `title`
- 人气：—

### `orbit_number` — 环绕大数 Orbit Number

<img src="../assets/previews/fx/orbit_number.webp" width="480" alt="orbit_number">

a huge number extruded in real CSS 3D (sixteen stacked slices), the camera orbiting 60° around it while it counts up; labels are pinned in space around it and keep facing the lens as the view turns.

- 参数：`note`, `title`, `unit`, `value`
- 人气：—

### `zoom_scale` — 十倍缩放 Zoom Scale

<img src="../assets/previews/fx/zoom_scale.webp" width="480" alt="zoom_scale">

two bars on one axis. The axis starts where the small one is easy to see, then zooms out by powers of ten — 10 → 100 → 1,000 … — gridlines sliding down and relabelling each step — until the small bar is a dot on the floor and the big one finally fits beside it. The number of steps IS the gap.

- 参数：`a`, `at`, `b`, `note`, `title`, `unit`
- 人气：—

### `small_multiples` — 小倍数图 Small Multiples

<img src="../assets/previews/fx/small_multiples.webp" width="480" alt="small_multiples">

up to twelve mini-charts on one shared scale in a 3 × 4 grid, drawing one after another in reading order; then one is singled out — outlined in the accent and, in 9:16, lifted into a full-width version under the caption that runs to the bottom edge.

- 参数：`at`, `charts`, `hl`, `note`, `title`, `x`
- 人气：—

### `word_mosaic` — 字海成形 Word Mosaic

<img src="../assets/previews/fx/word_mosaic.webp" width="480" alt="word_mosaic">

hundreds of small glyphs related to the word drift over the whole frame as noise, then fly into the cells of the headline's real letter shapes (rasterised from the style's font) and assemble it, left to right; the leftover glyphs stay as a faint field to the bottom edge.

- 参数：`at`, `glyphs`, `note`, `text`, `title`
- 人气：—

### `type_mask` — 字形窗口 Type Mask

<img src="../assets/previews/fx/type_mask.webp" width="480" alt="type_mask">

the headline, huge, is a window cut in the page — the beat's photo or footage plays through the letters. Then the camera dives into a stroke (the point deepest inside the letters, found from the real glyph shapes) and the window opens to the full frame.

- 参数：`at`, `kicker`, `text`
- 人气：—

### `weight_breath` — 字重呼吸 Weight Breath

<img src="../assets/previews/fx/weight_breath.webp" width="480" alt="weight_breath">

the headline is set thin and grey; as the narration says each syllable, that glyph inhales — weight swells to black and width stretches, then settles to bold — while a syllable meter along the bottom pulses in step. Uses the style's variable-weight font when it has one; otherwise thickens the strokes.

- 参数：`at`, `note`, `text`, `title`
- 人气：—

### `stamp_press` — 盖章 Stamp Press

<img src="../assets/previews/fx/stamp_press.webp" width="480" alt="stamp_press">

a rubber stamp hangs over the document, then slams down — the stamp squashes, the frame jolts — and lifts away, leaving an inked mark with a rough, speckled texture (turbulence-eroded ink): the verdict, a date, a total. The slam lands when the narration says it.

- 参数：`at`, `sub`, `text`, `tilt`, `title`
- 人气：—

### `unroll` — 卷轴展开 Unroll

<img src="../assets/previews/fx/unroll.webp" width="480" alt="unroll">

a scroll hangs from a rod; its weighted roll drops and turns, paying out paper that runs to the bottom edge, and the headline, the rows and the total are printed on it in the order they are said — the roll reaches each line as the narration does.

- 参数：`text`, `unit`, `value`
- 人气：—

### `ink_reveal` — 墨迹显影 Ink Reveal

<img src="../assets/previews/fx/ink_reveal.webp" width="480" alt="ink_reveal">

ink drops hit the page and bloom — blots with turbulent, wet edges (SVG turbulence displacing the shapes) spread until they join, and the headline (and the beat's picture, if any) is revealed inside the ink, knocked out in the ground colour. Works on any ground: the ink is the style's text colour or its accent.

- 参数：`at`, `ink`, `sub`, `text`
- 人气：—

### `cube_number` — 方块落数 Cube Number

<img src="../assets/previews/fx/cube_number.webp" width="480" alt="cube_number">

a tile board seen straight on from above-front; the digits of the number are built from accent cubes (2 cells per stroke) that fall onto it column by column, each landing with a little squash and a contact shadow. The unit (亿, 万 …) is set as flat type under the right end of the digits and arrives with the last cube. With `from`, the board first shows the old number, its cubes sink through the board, and the new number's cubes fall in — a real change, no made-up in-between values.

- 参数：`from`, `sub`, `value`
- 人气：—

### `glyph_sphere` — 代码球成字 Glyph Sphere

<img src="../assets/previews/fx/glyph_sphere.webp" width="480" alt="glyph_sphere">

a sphere of ~1,100 small code glyphs (0–9 A–F {}[]<>/=+) turns slowly around a bright core; at the key moment every glyph flies into the pixel shape of the hero number or word, and the solid text takes over so it reads cleanly. Glyphs that are not needed fly outwards and fade.

- 参数：`at`, `sub`, `text`, `value`
- 人气：—

### `wire_resolve` — 线框成形 Wire Resolve

<img src="../assets/previews/fx/wire_resolve.webp" width="480" alt="wire_resolve">

the cards appear first as a glowing wireframe on a dimmed ground — outlines and bars draw on in reading order over a faint rain of code glyphs; then a bright line sweeps down the frame and everything above it is the finished card, everything below still wire. The leading card lifts at the end.

- 参数：`note`, `title`, `tr`
- 人气：—

### `tilt_board` — 组件墙 Tilt Board

<img src="../assets/previews/fx/tilt_board.webp" width="480" alt="tilt_board">

a 3D-tilted board of many small cards that scroll along it continuously, a big tabular counter beside it (16:9: title + counter stacked left, the board bleeding off the right edge; 9:16: title and counter on top, the board bleeding off the bottom right). The counter climbs to `value` over the beat; every k-th step a new card drops on to the board with a 4-frame squash. A non-numeric `value` is shown as text and the board still runs.

- 参数：`images`, `index`, `items`, `media`, `rows`, `title`, `unit`, `value`
- 人气：—

### `doc_edit` — 改稿窗口 Doc Edit

<img src="../assets/previews/fx/doc_edit.webp" width="480" alt="doc_edit">

a document window — path in the title bar, a heading, then the lines type in with a caret at an adaptive speed (all done by 80 % of the beat; long documents scroll by rule). Each edit then strikes its `from` span (the text greys) and types the `to` text in after it, marked; the paragraph reflows as it grows. 16:9: window right, a left column of big verbs (写 / 删 / 改) lighting in step with a live character count; 9:16: window full width, tags and a verb-chip row under it.

- 参数：`edits`, `heading`, `kicker`, `lines`, `path`, `tags`, `text`
- 人气：—

### `time_budget` — 一天的账 Time Budget

<img src="../assets/previews/fx/time_budget.webp" width="480" alt="time_budget">

a thick ring is the whole day (`total`, big in the centre); `mine` is one thin accent slice at its TRUE angle from 12 o'clock, with a leader line out to its label; the rest of the ring is 24 − x segments that fill clockwise one by one (3 frames and a tick each, led by a clock hand), each dropping a finished piece on to a tower (16:9) or dealing one into a fan of cards (9:16); then `count` lands as a stamp.

- 参数：`count`, `media`, `mine`, `mine_label`, `rest_label`, `thumbs`, `total`, `units`
- 人气：—

### `pair_check` — 前后对照 Pair Check

<img src="../assets/previews/fx/pair_check.webp" width="480" alt="pair_check">

two panels — before and after — enter together; then for each point a marker circles the matching region of the better panel (numbered), the point word lights under the panels with an underline wipe, and the other panel dims another 12 %. Regions default to bottom strip, centre, right third, whole frame (then left third); `regions` overrides them. Without media, the panels are drawn frames of visibly different richness. 16:9: side by side, points in one row; 9:16: stacked — the loser on top at 720 px, the winner under it at 900 px — points as a grid of chips.

- 参数：`points`, `regions`
- 人气：—

### `wave_align` — 声画对齐 Wave Align

<img src="../assets/previews/fx/wave_align.webp" width="480" alt="wave_align">

a voice clip as a waveform window; a playhead sweeps it at constant speed and as it reaches each chunk the chunk's caption box snaps up onto its exact span (6 frames, overshoot) tied by a thin bracket. With `fix`, the box holding the wrong word shakes, the word is struck and the correction slides in. Chunk spans come from the film's word timestamps when the beat has them, else from the chunks' lengths. 16:9: one wide window with the boxes under it and the fix line at the bottom left; 9:16: two stacked lanes inside the window (boxes under each) and a caption-file card below that fills with timecoded rows.

- 参数：`chips`, `chunks`, `fix`, `title`, `words`
- 人气：—

### `run_clock` — 夜里跑完 Run Clock

<img src="../assets/previews/fx/run_clock.webp" width="480" alt="run_clock">

a digital wall clock (tabular, digits roll per column) and a track. For every stage the clock rolls to its time, the node pops (0 → 1.15 → 1 in 6 frames), a line draws from the previous node and the stage's thumbnail slides out of the node; positions along the track are proportional to real time (midnight-safe). A bracket then totals the elapsed time, computed from start → end. 16:9: clock top right, a full-width horizontal track, bracket under it. 9:16: clock on top, a vertical track with one row per stage, a camera that follows the newest node, the total in a plate under the last row.

- 参数：`end`, `items`, `note`, `stages`, `start`, `total_label`
- 人气：—

### `qc_sheet` — 逐帧检查 QC Sheet

<img src="../assets/previews/fx/qc_sheet.webp" width="480" alt="qc_sheet">

a contact sheet of the film in a window; a scan bar sweeps it row by row, once per check, each sweep faster than the last. Frames it passes get a small tick per check; each check in the list lights while its sweep runs and gets a big tick when it completes. With `fail`, that check's sweep stops on that frame: the frame is outlined in the alert colour and labelled, it flips to a corrected frame (green, the scan resumes) — or stays flagged when `fixed` is false. Without `media`, the frames are drawn generically from the style. 16:9: grid window left, checklist right with big ticks; 9:16: grid window on top, the checks stacked under it.

- 参数：`checks`, `count`, `fail`, `media`, `title`
- 人气：—

### `card_wall` — 作品墙 Card Wall

<img src="../assets/previews/fx/card_wall.webp" width="480" alt="card_wall">

a tilted moving wall of real thumbnails under a headline (16:9 and 9:16 composed apart).

- 参数：`sub`, `text`, `tilt`, `title`, `value`
- 人气：—

### `versus_slam` — 两相对撞 Versus Slam

<img src="../assets/previews/fx/versus_slam.webp" width="480" alt="versus_slam">

two slabs fly in from opposite sides (left/right in 16:9, top/bottom in 9:16) and slam together at the cue: a white-hot shock line on the seam, a ring wave, shards and a camera jolt; they recoil and keep grinding. Each slab holds a big value, a short label and optional media. scale: true adds a solid block per slab whose AREA is the true value (anchored on the seam). The beat ends with the stressed slab's value isolated.

- 参数：`hl`, `scale`, `scale_label`, `title`
- 人气：—

### `myth_bust` — 破除误解 Myth Bust

<img src="../assets/previews/fx/myth_bust.webp" width="480" alt="myth_bust">

the common belief sits as a clean statement on a card; at the cue a verdict die (default 错) stamps across it, the card cracks from the impact, greys, splits along the crack and falls away; the real fact pushes up from underneath on a bigger accent plate (verdict_sub, default 其实相反, as its kicker). It ends with the fact's stressed words (*…*) isolated.

- 参数：`fact`, `kicker`, `myth`, `verdict`, `verdict_sub`
- 人气：—

### `tiny_vs_giant` — 以小见大 Tiny vs Giant

<img src="../assets/previews/fx/tiny_vs_giant.webp" width="480" alt="tiny_vs_giant">

tight on the small thing (a block with its number), one continuous camera move out — the scale eases logarithmically while the camera tracks the small one into its final place — reveals the giant beside it, both drawn with AREA proportional to the value. The small one stays visible as a ringed dot with a leader to its label; the giant carries a grid of small-sized cells. When the small one would be under 3 px, the scale is broken on purpose: a break mark sits on the ground between them and the ratio shows as "×1,112,500,000".

- 参数：`note`
- 人气：—

### `price_tag_flip` — 价签翻面 Price Tag Flip

<img src="../assets/previews/fx/price_tag_flip.webp" width="480" alt="price_tag_flip">

an object card (the user's picture, or its name on a drawn card) with a price tag on a string, swinging as a damped pendulum (a pure function of time). At the cue the tag flips over to the real number (cost / margin / tax / time …), grows heavy, the string snaps taut and the card tilts under the weight (a damped spring; how far follows log10 of real ÷ price when both are numbers). It ends with the tag's number isolated.

- 参数：`image`, `media`, `note`, `object`, `price`, `price_label`, `real`, `real_label`
- 人气：—

### `blank_fill` — 填空揭晓 Blank Fill

<img src="../assets/previews/fx/blank_fill.webp" width="480" alt="blank_fill">

a sentence with a blank (____ or {} in `text`). For ~0.8 s the slot ticks through digit noise and question marks (or the user's own `guesses`, each struck out); never invented plausible numbers. Then the true value drops into the blank with a hit, the slot widens to its size and the whole sentence re-flows glyph by glyph around it. It ends with the value isolated.

- 参数：`guesses`, `note`, `text`, `value`
- 人气：—

### `receipt_zoom` — 单据放大 Receipt Zoom

<img src="../assets/previews/fx/receipt_zoom.webp" width="480" alt="receipt_zoom">

a long receipt (or table) built only from the user's rows; the document scrolls under a loupe, which reads along to the one shocking row and magnifies it (a real second copy of the document inside the lens, kept in register). At the cue the rest blurs, the row lights up and lifts out of the lens, flying up to become the headline (label + value, the value in the accent); the document recedes and keeps scrolling.

- 参数：`headline`, `hl`, `rows`, `title`, `total`
- 人气：—

### `fly_through` — 穿梭长廊 Fly Through

<img src="../assets/previews/fx/fly_through.webp" width="480" alt="fly_through">

the camera flies forward down a corridor of 5–12 floating cards (pictures or labels) at staggered depths on both sides (9:16: above and below, the lower ones bleeding off the bottom edge), every card blurred by its distance from the focal plane, and arrives on the final number / title, which locks into focus exactly on the cue word.

- 参数：`skeleton`, `title`, `unit`, `value`
- 人气：—

### `device_spin` — 设备入镜 Device Spin

<img src="../assets/previews/fx/device_spin.webp" width="480" alt="device_spin">

an unbranded phone / tablet / laptop — a real extruded body, glass glare that slides as it turns, a contact shadow — rotates in from an angle with the user's picture or clip playing on its screen, then the camera pushes into the screen until the screen content fills the frame (the next beat can carry on inside it).

- 参数：`device`, `focus`, `image`, `media`, `title`, `video`
- 人气：—

### `stack_explode` — 分层爆炸 Stack Explode

<img src="../assets/previews/fx/stack_explode.webp" width="480" alt="stack_explode">

one flat object (a card, a bill, a phone, a disc) lifts off its floor and separates into 3–7 extruded layers along its normal while the camera orbits 24° around it; every layer's thickness follows its true value, and each gets a leader line to its label and value. 9:16: the layers explode upward, the floor and the object's shadow run off the bottom edge.

- 参数：`image`, `layers`, `media`, `object`, `skeleton`, `title`, `unit`
- 人气：—

### `depth_split` — 纵深对比 Depth Split

<img src="../assets/previews/fx/depth_split.webp" width="480" alt="depth_split">

the frame splits into 2–4 panels standing at different depths; each panel's number breaks out of its frame toward the lens (it lives on its own plane in front), so the drifting camera opens real parallax between subject and panel. Each panel carries a bar at the true scale of its value. On the cue the panels re-order by value and the winner comes forward into focus while the others step back and soften.

- 参数：`lower_wins`, `title`, `unit`, `winner`
- 人气：—

### `crane_reveal` — 升镜揭示 Crane Reveal

<img src="../assets/previews/fx/crane_reveal.webp" width="480" alt="crane_reveal">

starts macro on one detail — a cell of a table, a word of a page, a tile of a wall — holds a beat, then the camera cranes up and back to reveal all N of them with that first one still marked; a counter runs "1 / (cells in view)" and lands on "1 / N" exactly as the whole board comes into view. Every one of the N cells is drawn (canvas, crisp at every zoom); the board tilts away as the camera rises.

- 参数：`count`, `kind`, `pick`, `title`, `unit`
- 人气：—

### `scale_ladder` — 数量级阶梯 Scale Ladder

<img src="../assets/previews/fx/scale_ladder.webp" width="480" alt="scale_ladder">

one continuous zoom-out through orders of magnitude — the object shrinks into one unit of the next arrangement, that arrangement into one unit of the next (1 → 10 → 100 → 10,000 …), the camera never cuts. Every unit of every level is really there (canvas, crisp at any zoom); the original stays marked all the way down; each rung shows its true count, ending on the total on the cue word.

- 参数：`image`, `media`, `steps`, `title`, `unit`
- 人气：—

### `blueprint_draw` — 图纸成真 Blueprint Draw

<img src="../assets/previews/fx/blueprint_draw.webp" width="480" alt="blueprint_draw">

a technical drawing builds itself on grid paper — construction lines shoot across the sheet at the object's edges, the outline draws (a box, the user's SVG path, or a picture's silhouette) at the TRUE proportions of the user's measurements, dimension arrows grow and carry the user's numbers; then on the cue a light sweeps across and the outline becomes a solid, lit object casting a shadow on the paper. 16:9: drawing left, title and a spec list on the right. 9:16: title on top, the drawing below with the height written along its dimension line; the paper and construction lines run past the bottom edge.

- 参数：`color`, `image`, `media`, `path`, `radius`, `title`
- 人气：—

### `xray_scan` — 透视扫描 X-ray Scan

<img src="../assets/previews/fx/xray_scan.webp" width="480" alt="xray_scan">

a scan bar passes down an object (the user's picture, or a card with its name and total); behind the bar the surface turns into its inside — an X-ray view cut into bands whose heights are the TRUE shares of 1–6 components, each with its own hatching. Each component's label (value as given + computed share) pops out as the bar reaches it. On the cue the X-ray window narrows on to one component and the bar parks on it. 16:9: object left, labels in a column on the right with leaders. 9:16: object left 60 %, labels stacked on the right.

- 参数：`focus`, `image`, `media`, `name`, `title`, `total`, `unit`
- 人气：—

### `spotlight_stage` — 聚光舞台 Spotlight Stage

<img src="../assets/previews/fx/spotlight_stage.webp" width="480" alt="spotlight_stage">

a dark stage. A hard-edged spot with a volumetric cone and drifting dust strikes off to one side, searches across and lands on the subject (a number, a card or a picture on a plinth) on the cue; the subject's floor shadow swings with the light. Then smaller lights come up one by one on the supporting items, each with its own shadow. 16:9: subject centre stage, items standing on the floor left and right. 9:16: subject on a plinth upstage, items in a front row; the lit floor runs past the bottom edge.

- 参数：`subject`, `title`
- 人气：—

### `glass_number` — 玻璃数字 Glass Number

<img src="../assets/previews/fx/glass_number.webp" width="480" alt="glass_number">

a huge number of thick refractive glass over a moving field (the user's picture, or soft blobs of the style colours under a fine grid). The glass bends the field at its edges (displacement from the glyph's own bevel, split into red / green / blue for a chromatic edge), its bevel catches an orbiting light, and it throws a caustic on the ground behind. It condenses out of the field, the light flashes across it on the cue, and it can count up exactly. 16:9: number centred on the frame, caption under it. 9:16: caption on top, the number standing on a glass floor with its reflection running down to the bottom edge.

- 参数：`dec`, `from`, `image`, `kicker`, `media`, `note`, `text`, `unit`, `value`
- 人气：—

### `emboss_foil` — 压印烫金 Emboss Foil

<img src="../assets/previews/fx/emboss_foil.webp" width="480" alt="emboss_foil">

a plate of material (paper, leather, metal) under a brass die. The die comes down (its shadow sharpening as it nears), presses — the plate gives, the frame jolts — and lifts; the words are left debossed into the material, under a foil carrier sheet that peels away to show the foil. The foil then catches a light that keeps travelling while the plate tilts slowly. Registration marks sit in the plate corners. 16:9: a landscape plate in the middle of the frame. 9:16: a tall plate from under the header down past the bottom edge, the words in its upper half.

- 参数：`foil`, `marks`, `sub`, `text`, `value`
- 人气：—

### `heat_map` — 热力图 Heat Map

<img src="../assets/previews/fx/heat_map.webp" width="480" alt="heat_map">

a thermal field whose values diffuse in — they bloom out of a blur and settle on a TRUE colour scale with a legend (0 → max of the data). The hottest cell pulses and gets a callout on the cue. Three inputs: `values` (a grid, with row / column labels), `points` (heat sources at x / y over a picture or map: each spreads as it diffuses, its peak is its value), `days` (a calendar of 52 weeks × 7 days that fills week by week, with the weekly totals as a ridge under it). 16:9: field wide, legend and callout around it. 9:16: the calendar folds into two half-years; the weekly ridge runs off the bottom edge.

- 参数：`cols`, `days`, `end`, `focus`, `image`, `legend`, `media`, `points`, `radius`, `rows`, `title`, `unit`, `values`
- 人气：—

### `shatter_swap` — 碎裂换数 Shatter Swap

<img src="../assets/previews/fx/shatter_swap.webp" width="480" alt="shatter_swap">

the old number is a slab of material. An impact cracks it (the cracks run along the real fracture lines, outward from the impact point), a second impact shatters it: every shard carries its own piece of the old text, has thickness, flies off with gravity, spins in 3D, bounces once and comes to rest as rubble on the floor. The new number rises from behind on its own plate and lands on the cue word.

- 参数：`from`, `from_label`, `impact`, `note`, `title`, `to`, `to_label`
- 人气：—

### `coin_pile` — 堆币成山 Coin Pile

<img src="../assets/previews/fx/coin_pile.webp" width="480" alt="coin_pile">

units (coins / boxes / people) fall with gravity and stack into 1–3 piles whose heights ARE the values (one unit = `per`, stated in a legend chip; a remainder is a thinner last unit). The piles race at the same pace, so the biggest finishes last — on the cue word. Each pile's counter rides on its top; every landing jolts the stack; the camera tilts back a little as the piles grow. 9:16: the piles stand on the bottom edge.

- 参数：`hl`, `icon`, `legend`, `title`, `unit`
- 人气：—

### `balance_scale` — 天平称重 Balance Scale

<img src="../assets/previews/fx/balance_scale.webp" width="480" alt="balance_scale">

a beam balance. Weights of true value (block area ∝ value) drop one by one on to the two pans; every landing kicks the beam, which swings with damped oscillation to the angle of the true ratio (tilt = 16° × (b − a) / (a + b)); a needle on the dial reads it. At the end the difference is stated.

- 参数：`a`, `a_at`, `a_value`, `b`, `b_at`, `b_value`, `result`, `title`, `unit`
- 人气：—

### `paper_fold` — 折纸展开 Paper Fold

<img src="../assets/previews/fx/paper_fold.webp" width="480" alt="paper_fold">

a folded packet (paper back colour showing) arrives and flips to its cover panel, the folds drop open into a hanging zig-zag (9:16, downward past the bottom edge) or a standing folding screen (16:9, to the right), then each fold flattens in turn on its cue, revealing that panel's content; hinge shading follows each panel's real angle. Nested hinges: every panel turns about the edge of the one before it.

- 参数：`fold_back`, `items`, `kind`, `note`, `panels`, `seal`, `title`
- 人气：—

### `rope_pull` — 拔河比例 Rope Pull

<img src="../assets/previews/fx/rope_pull.webp" width="480" alt="rope_pull">

a tug of war over a ground ruler. The rope's centre flag is dragged — strain (the rope trembles, nobody gains), then a pull with a slip past the mark and back — to each step's true share; the ruler reads a's share to the left of 50 and b's to the right. Teams lean harder while they gain, their feet slide and kick up dust. With `steps` (2021 → 2024 …) it is pulled back and forth to each year's value.

- 参数：`a`, `at`, `b`, `share`, `step_label`, `steps`, `title`
- 人气：—

### `domino_cost` — 连锁代价 Domino Cost

<img src="../assets/previews/fx/domino_cost.webp" width="480" alt="domino_cost">

a causal chain of dominoes whose heights are the true values (each labelled with its value on the face). A ball tips the first; each knocks the next (a real chain: every domino leans on its neighbour, tall ones fall slower); the camera tracks the falling one and zooms out as they grow, a ticker names the link (前一环 → 这一环). The last and tallest lands on the cue word, then the camera pulls back over the whole chain.

- 参数：`title`, `total`, `unit`
- 人气：—

### `word_ride` — 跟读海报 Word Ride

<img src="../assets/previews/fx/word_ride.webp" width="480" alt="word_ride">

every word appears exactly as it is spoken, sized by its weight (emphasis 2–3× larger, function words small), in a justified poster block of mixed sizes that fills the frame; the camera eases so the current word is always the visual centre; emphasised words take the stressed colour, draw an underline and hit. After the last word the camera pulls back to the whole poster. 9:16: block y 300–1350 (x ≤ 960), an accent slab rises from the bottom edge with the spoken share, the hot word huge in outline inside it.

- 参数：`toks`
- 人气：—

### `emphasis_cam` — 一镜跟读 Emphasis Cam

<img src="../assets/previews/fx/emphasis_cam.webp" width="480" alt="emphasis_cam">

the sentence is one long line on a ribbon; the camera travels along it with the speech (the reading point moves through each word across its spoken duration), punches in on every emphasis word (scale + a slight roll + a motion-blur trail) and pulls back in the pauses; as the camera arrives the emphasis word transforms — underline draws, stroke thickens, colour changes. The whole sentence is printed small as a map with the spoken part lit. 16:9: ribbon at y ≈ 470, map under it (y ≥ 780). 9:16: ribbon at y ≈ 700, map in y 1120–1340 (x ≤ 960), the current emphasis word huge in outline bleeding off the bottom edge.

- 参数：`toks`
- 人气：—

### `split_flap` — 机场翻牌 Split Flap

<img src="../assets/previews/fx/split_flap.webp" width="480" alt="split_flap">

an airport departures board. Every character cell flips through characters (a seeded, deterministic number of flips, faster then slowing) and settles on its character exactly when that word is spoken; a mechanical tick on each settle. `rows` = label / value pairs (prices, dates, rankings): the value settles on its spoken word (numbers matched by value), the label just before it (or when it is said). Without rows the sentence itself is set on the board, word by word. 16:9: one board line per row, label cells left, value cells right, the board centred in y 150–900. 9:16: label line over a big value line per row from y 300; the board keeps going under y 1350 with idle blank flaps and runs off the bottom edge.

- 参数：`emphasis`, `loose`, `rows`, `toks`
- 人气：—

### `karaoke_fill` — 卡拉 OK 填色 Karaoke Fill

<img src="../assets/previews/fx/karaoke_fill.webp" width="480" alt="karaoke_fill">

the whole sentence set large in outline; the fill sweeps through each word across exactly its spoken duration (glyph by glyph where the words file has per-glyph times — a continuous wipe with a soft lit edge, not word jumps); the word being spoken lifts a little and a glow follows it; 2–3 lines visible, the block scrolls a line at a time. 16:9: up to 3 lines centred in y 150–900 with a thin live voice strip under them. 9:16: 3 lines in y 300–1350 (x ≤ 960), the live voice waveform fills the bottom and bleeds off the edge.

- 参数：`source`, `toks`
- 人气：—

### `stack_slam` — 叠字塔 Stack Slam

<img src="../assets/previews/fx/stack_slam.webp" width="480" alt="stack_slam">

the sentence is split at the pauses measured in the word times; each phrase slams in as a full-width line on its first word (from 2.3× with blur, a squash on contact and a jolt through the tower), pushing the earlier lines up and shrinking them; inside a line each word turns from ghost to ink as it is spoken. The last phrase lands biggest on the cue (`at`, default: when it starts). 16:9: the newest line sits on a floor at y ≈ 860, older lines rise and bleed off the top. 9:16: the newest line sits on y 1330, a stack of strata (one per phrase, thickness ∝ its spoken length) fills the bottom and runs off the edge; lines fade out before they reach the top 260 px.

- 参数：`at`, `toks`
- 人气：—

### `echo_words` — 回声成句 Echo Words

<img src="../assets/previews/fx/echo_words.webp" width="480" alt="echo_words">

each word leaves the voice — out of a live waveform of the actual recording at the frame edge — at the moment it is spoken and flies on a curve to its place in a growing paragraph, trailing echoes whose number and length follow how loud that word was said (its duration when there is no recording); it lands with a ripple and a thin line ties it to the word before (a constellation). The camera stays close on the newest words, then pulls back to show the whole sentence; key words stay lit, the rest dim. 16:9: waveform as a vertical strip on the left edge, paragraph in x 330–1800 / y 150–900. 9:16: paragraph in y 300–1300 (x ≤ 960), waveform across the bottom bleeding off the edge, words rising out of it.

- 参数：`line`, `toks`
- 人气：—

## 转场

写在下一个 beat 上：`"tr": "zoomin"`。

| 转场 | 预览 | 说明 |
|---|---|---|
| `zoomin` | <img src="../assets/previews/fx/tr_zoomin.webp" width="240"> | #1 无缝缩放 · Seamless Zoom（VideoHive 销量第1 · 4.16万份） |
| `spin` | <img src="../assets/previews/fx/tr_spin.webp" width="240"> | #1 无缝旋转 · Seamless Spin（Motion Bro 免费包 >100万下载） |
| `whip` | <img src="../assets/previews/fx/tr_whip.webp" width="240"> | #25 甩镜 · Whip Pan（SonduckFilm 102.8万播放） |
| `wipe` | <img src="../assets/previews/fx/tr_wipe.webp" width="240"> | 色块擦除 · Shape Wipe |
| `bars` | <img src="../assets/previews/fx/tr_bars.webp" width="240"> | 色条 · Bars |
| `iris` | <img src="../assets/previews/fx/tr_iris.webp" width="240"> | 圆形开合 · Iris |
| `glitch` | <img src="../assets/previews/fx/tr_glitch.webp" width="240"> | 故障转场 · Glitch（4.5K份） |
| `flash` | <img src="../assets/previews/fx/tr_flash.webp" width="240"> | 闪白 · Flash |
| `leak` | <img src="../assets/previews/fx/tr_leak.webp" width="240"> | 漏光 · Light Leak |
| `burn` | <img src="../assets/previews/fx/tr_burn.webp" width="240"> | 胶片烧 · Film Burn |
| `ink` | <img src="../assets/previews/fx/tr_ink.webp" width="240"> | 墨晕 · Ink |
| `shutter` | <img src="../assets/previews/fx/tr_shutter.webp" width="240"> | 快门 · Shutter |
| `paint_wipe` | <img src="../assets/previews/fx/tr_paint_wipe.webp" width="240"> | 三笔刷屏 · Paint Wipe（三道宽笔刷扫过盖满，再扫出去） |
| `whip_carry` | <img src="../assets/previews/fx/tr_whip_carry.webp" width="240"> | 甩镜带物 · Whip Carry（上一句的重点词锁在画面里带进下一拍） |
| `shape_match` | <img src="../assets/previews/fx/tr_shape_match.webp" width="240"> | 形状匹配 · Shape Match（A 拍的形状盖满全屏，再收成 B 拍对应的形状） |
| `paper_tear` | <img src="../assets/previews/fx/tr_paper_tear.webp" width="240"> | 撕纸 · Paper Tear（两张纸合拢，再沿斜线撕开） |
| `anchor_match` | <img src="../assets/previews/fx/tr_anchor_match.webp" width="240"> | 锚点匹配 · Anchor Match（只留下同一个数字 / 元素，飞到下一拍的位置并换上新样子） |
| `through_glyph` | <img src="../assets/previews/fx/tr_through_glyph.webp" width="240"> | 穿字而过 · Through Glyph（镜头钻进上一拍标题里一个字的字腔，字腔撑满全屏就是下一拍） |
| `object_wipe` | <img src="../assets/previews/fx/tr_object_wipe.webp" width="240"> | 借物擦除 · Object Wipe（画面里已有的卡片 / 图 / 标题放大铺满，它的形状就是露出下一拍的遮罩） |
| `chart_morph` | <img src="../assets/previews/fx/tr_chart_morph.webp" width="240"> | 图形变形 · Chart Morph（上一拍的主图形逐点变成下一拍的主图形：圆环变柱子、柱子变卡片） |
| `grid_flip` | <img src="../assets/previews/fx/tr_grid_flip.webp" width="240"> | 翻牌墙 · Grid Flip（画面切成方块，从重点处一波波三维翻过来，背面是下一拍） |
| `liquid_mask` | <img src="../assets/previews/fx/tr_liquid_mask.webp" width="240"> | 液态遮罩 · Liquid Mask（带水珠的黏稠液面扫过，把下一拍带进来，方向跟上一拍最后的运动） |
| `slice_shuffle` | <img src="../assets/previews/fx/tr_slice_shuffle.webp" width="240"> | 切片错位 · Slice Shuffle（画面切成条，各自按不同速度和方向滑走，再拼成下一拍） |
| `page_peel` | <img src="../assets/previews/fx/tr_page_peel.webp" width="240"> | 揭页 · Page Peel（上一拍像贴纸一样从角上揭起，卷起的背面和投影，露出下面的下一拍） |
| `focus_pull` | <img src="../assets/previews/fx/tr_focus_pull.webp" width="240"> | 虚焦转场 · Focus Pull（上一拍虚成同色的光斑，光斑漂移后重新聚成清晰的下一拍） |
