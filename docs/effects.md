# 效果目录 · Effects

每个效果都是 `scripts/h9/aefx.py` 里的一个函数，在 `video.json` 里写成一个 beat：

```json
{"scene": "fx", "fx": "stomp", "words": ["大家", "都在用", "AI"], "t": "@大家"}
```

排名和人气依据见 [`references/ae_popular.md`](../references/ae_popular.md)。横屏、竖屏同一套参数。

带「必填」的效果给了最小写法：只含必填内容，能直接构建；每个 beat 再加上开始时间 `"t": "@关键词"`（或秒数），图片、视频、声音换成自己的文件。

## 效果

### `parallax` — 2.5D 照片视差 · Photo Parallax

<img src="../assets/previews/fx/parallax.webp" width="480" alt="parallax">

干净的底图和抠出来的主体放在前后不同的远近上，镜头往前推，主体和背景拉开距离。可以加标题，标题夹在前后两层中间。底层用 `plate`、`image` 或 `video`（可配 `focus`）；前景 `fg` 可不给（一张抠好的透明 PNG）。

- 参数：`fg`, `focus`, `image`, `plate`, `text`, `video`
- 人气：VoluMax 2.64万份 · MDMZ 教程 1171万播放

### `burst` — 放射爆发 · Shape Burst

<img src="../assets/previews/fx/burst.webp" width="480" alt="burst">

大字砸进画面的同时，放射线、圆环和小点一起炸开。

- 参数：—
- 人气：Graphics Pack 2.62万份 · SonduckFilm 321万播放

### `stomp` — 重拍排版 · Stomp

<img src="../assets/previews/fx/stomp.webp" width="480" alt="stomp">

每一拍砸进一个占满画面的词，字号一大一小交替，每逢第三拍画面反色；每砸一下画面抖 2 帧。`words` 给 1–12 个（可以是列表、`"a|b|c"`，或直接给一段文字，会自动拆成词）。长词折成两行。有逐字时间时，每个词在说到的那一刻落下。

- 参数：`beat`, `text`, `words`
- 人气：TypoKing 1.34万份 · B站动态歌词排版 898万播放

### `mask_up` — 行遮罩上移 · Mask Reveal

<img src="../assets/previews/fx/mask_up.webp" width="480" alt="mask_up">

每一行字从自己的遮罩里往上升出来，很快冲出，再慢慢停稳。

- 参数：`sub`
- 人气：YouTube 153万 / 145万播放

### `mosaic` — 照片墙拼合 · Mosaic Reveal

<img src="../assets/previews/fx/mosaic.webp" width="480" alt="mosaic">

小图块从远处飞进来，拼成一面照片墙，然后镜头推向其中一块，直到它铺满画面。`images` 给 1…24 张，比例不限：少于 12 张时用不同的裁切补足；12–24 张时一张占一块，格子排法跟着张数变。可以混入视频片段（最多 6 个同时播放，其余显示静止画面）。

- 参数：`focus`, `image`, `images`, `video`
- 人气：Mosaic Photo Reveal 1.6万份

### `cartoon` — 卡通冲击特效 · Flash FX

<img src="../assets/previews/fx/cartoon.webp" width="480" alt="cartoon">

速度线、锯齿状的冲击星和一团团烟雾，每两帧动一次（每秒 12 帧），一格一格地跳。

- 参数：`text`
- 人气：140 Flash FX 1.47万份

### `apple_blur` — 逐字模糊渐显 · Blur Fade

<img src="../assets/previews/fx/apple_blur.webp" width="480" alt="apple_blur">

字一个一个从柔和的模糊里淡入，同时微微上升，颜色由灰变白。

- 参数：—
- 人气：206.8万播放（2025）

### `portal` — 瞳孔穿梭 · Zoom-Through Portal

<img src="../assets/previews/fx/portal.webp" width="480" alt="portal">

画面 A 的某一点上开出一个洞，洞里能看到画面 B，然后镜头钻进洞里，直到 B 铺满屏幕。画面用 `image` 或 `video`，以及 `image2` 或 `video2`（可配 `focus`、`focus2`）。

- 参数：`focus`, `focus2`, `image`, `image2`, `video`, `video2`, `x`, `y`
- 人气：B站 364.5万播放（2025）

### `shine` — 光泽扫过 · Shine Sweep

<img src="../assets/previews/fx/shine.webp" width="480" alt="shine">

一道亮光从字面上扫过一次。

- 参数：—
- 人气：Gold Simple Titles 1.1万份

### `neon` — 霓虹点亮 · Neon Flicker

<img src="../assets/previews/fx/neon.webp" width="480" alt="neon">

灯管字一顿一顿地闪着亮起来，之后稳定发光。

- 参数：`color`
- 人气：Neon Sign Kit 1万份

### `notify` — 手机通知 · Notifications

<img src="../assets/previews/fx/notify.webp" width="480" alt="notify">

iOS 样式的通知横幅一条接一条掉下来，叠在一起。`items` 给 1–6 条，写法可以是 `"应用：消息"`、`[应用, 消息]` 或 `{app, text}`；长消息折成两行；整叠会缩放到放得下。

- 参数：`items`, `line`
- 人气：Envato Elements「Elements」热门第1

### `lower3` — 下三分之一字条 · Lower Third

<img src="../assets/previews/fx/lower3.webp" width="480" alt="lower3">

画面下三分之一处，一根强调色的条子长出来，名字从遮罩里滑出，身份说明随后跟上。

- 参数：`sub`, `text`
- 人气：Lower Thirds 第1名 6.3K份

### `glitch` — 故障分离 · Glitch

<img src="../assets/previews/fx/glitch.webp" width="480" alt="glitch">

红色和青色的两份重影一格一格地抖动，然后对齐锁定。

- 参数：`text`
- 人气：Video Copilot 198万播放

### `triple` — 三连图标 · Animated Icons

<img src="../assets/previews/fx/triple.webp" width="480" alt="triple">

1–5 个图标依次弹出，每个带一圈爆开的光环，是常见的求三连片尾。`labels` 给 1–5 个（图标按顺序是：点赞、投币、收藏、转发、评论）；`icons` 可不给，用来按序号从这组图标里挑。

- 参数：`icons`, `labels`
- 人气：555 Animated Icons 6.4K份 · B站三连 157万

### `callout` — 引线标注 · Line Callout

<img src="../assets/previews/fx/callout.webp" width="480" alt="callout">

主体上弹出一个点，引线画出去，标签沿着线滑出来。底图用 `image` 或 `video`（可配 `focus`）。标一个点写 `x`、`y`、`text`、`sub`；多个点写 `points: [{x, y, text, sub}, …]`，最多 4 个。点在画面右边三分之一时，标签转向左边；靠近顶部时，标签放到下方。

- 参数：`focus`, `image`, `points`, `sub`, `text`, `video`, `x`, `y`
- 人气：Call-Out Titles 4.5K份

### `odometer` — 数字滚轮 · Odometer

<img src="../assets/previews/fx/odometer.webp" width="480" alt="odometer">

数字像里程表一样，每一位各自往下滚，依次停在自己的数上。`value` 可以写 `46479`、`"46,479"`、`-3.5`、`"97.5"` 或 `1.2e9`；数字自动加千分位，写 `zh:true` 时换成万 / 亿。

- 参数：`unit`, `value`, `zh`
- 人气：YouTube 162.6万播放

### `collage` — 拼贴剪纸 · Collage

<img src="../assets/previews/fx/collage.webp" width="480" alt="collage">

撕边的照片碎片每两帧动一次，一格一格地落在纸面上，配胶带和一支手绘箭头。`images` 给 1–9 张，比例不限（每块保持原图的形状；视频片段在自己的框里播放）；`text` 是手写便条的内容。

- 参数：`focus`, `image`, `images`, `text`, `video`
- 人气：Fakeplastictree 203.5万播放

### `write_on` — 描边书写 · Write-on

<img src="../assets/previews/fx/write_on.webp" width="480" alt="write_on">

字的轮廓线先一笔笔画出来，然后颜色涌进去填满。

- 参数：`text`
- 人气：YouTube 128.5万 / 123.7万播放

### `match_cut` — 文字匹配剪辑 · Text Match Cut

<img src="../assets/previews/fx/match_cut.webp" width="480" alt="match_cut">

一个词的位置纹丝不动，周围的一切硬切变换：背景、色块和字体每隔几帧换一次。每一次切换的底和字体处理都是成对设计好的，所以这个词一直看得清。`images` 给 0 张到任意多张（全部轮流出现；视频片段当底播放）。

- 参数：`focus`, `images`, `text`
- 人气：Envato Elements 标题热门第1、2名

### `impact` — 冲击抖动 · Impact Shake

<img src="../assets/previews/fx/impact.webp" width="480" alt="impact">

标题砸进画面，整个画面跟着震动，震幅逐渐减弱。

- 参数：—
- 人气：Bricks 106.8万播放（2025）

### `typewriter` — 打字机 + 光标

<img src="../assets/previews/fx/typewriter.webp" width="480" alt="typewriter">

字一个一个打出来，每 2 帧一个字，后面跟着闪烁的光标。

- 参数：`text`
- 人气：T5 · 科技 / 教程类必备

### `scramble` — 乱码解码 · Decoder

<img src="../assets/previews/fx/scramble.webp" width="480" alt="scramble">

每个字位都是一条随机字符的转轮，一格一格地跳到正确的字上（不是滑过去），从左到右依次停稳。

- 参数：`pool`, `text`
- 人气：科技类标题高频

### `tracking` — 字距收拢 · Tracking In

<img src="../assets/previews/fx/tracking.webp" width="480" alt="tracking">

字一开始散得很开，一边向中间靠拢一边变清晰。

- 参数：`spread`
- 人气：电影片头经典

### `flip3d` — 逐字三维翻转 · 3D Flip

<img src="../assets/previews/fx/flip3d.webp" width="480" alt="flip3d">

字一个一个以自己的底边为轴，从躺平翻转着立起来，有真实的透视。

- 参数：—
- 人气：文字动效合集高频

### `ghost_type` — 巨型虚影背景字 · Ghost Type

<img src="../assets/previews/fx/ghost_type.webp" width="480" alt="ghost_type">

一个巨大的描边字在后面缓缓飘移，前面是一段小字说明。

- 参数：`ghost`, `text`
- 人气：B站「碰撞吧！」107万播放

### `lockup` — 双语锁定 · Type Lockup

<img src="../assets/previews/fx/lockup.webp" width="480" alt="lockup">

一行大标题，配一行拉丁字母（外文）小字，再加 0–4 条带引线的注释。

- 参数：`notes`
- 人气：B站「碰撞吧！」107万播放

### `diffuse` — 弥散光 · Gradient Blobs

<img src="../assets/previews/fx/diffuse.webp" width="480" alt="diffuse">

1–5 团柔和的色块在安静的标题后面慢慢绕行。

- 参数：`colors`
- 人气：B站「碰撞吧！」107万播放

### `gooey` — 粘性融球 · Goo Blobs

<img src="../assets/previews/fx/gooey.webp" width="480" alt="gooey">

两个球互相靠近，拉出液体般的细颈融在一起，再弹开，过程中被压扁和拉长。`labels` 可不给：`[左, 右]` 两个词跟在两个球下面走（例如 流量 / 供应链）。

- 参数：`labels`
- 人气：S5 · B站「碰撞吧！」107万播放

### `earth_zoom` — 地球推近 · Earth Zoom

<img src="../assets/previews/fx/earth_zoom.webp" width="480" alt="earth_zoom">

地球先转到目标所在的一面，镜头再匀速一路俯冲，直到该区域占满画面，一枚图钉落在地点上并弹出名称。

- 参数：`from_lat`, `from_lon`, `km`, `lat`, `lon`, `sub`, `text`, `zoom`
- 人气：Ultimate Earth Zoom Toolkit 9.5K · Google Earth Studio 缩放教程 207万播放

### `map_route` — 地图路线 · Map Route

<img src="../assets/previews/fx/map_route.webp" width="480" alt="map_route">

地图上从起点沿弧线向终点画出路线，发光端点带着交通工具前进，起终点图钉弹出并标名，行程数字以小标签依次跳入。

- 参数：`chips`, `from`, `from_sub`, `points`, `stops`, `to`, `to_sub`
- 人气：Map Route Generator 3.5K · Ignace Aleya 动画旅行地图 169.5万播放

### `bars` — 柱状图生长 · Bar Chart

<img src="../assets/previews/fx/bars.webp" width="480" alt="bars">

基线和网格线先画出，柱子从零线依次长起、数值跟着滚动，最后重点那根换成强调色弹一下，增长标签落在上面。项目多或名字长时改为横向排行。

- 参数：`compact`, `dec`, `growth`, `hl`, `items`, `note`, `orient`, `title`, `unit`
- 人气：Infographic Maker 2.6K · Mapal VOX 式信息图 34.6万播放

### `line_draw` — 折线描绘 · Line Chart

<img src="../assets/previews/fx/line_draw.webp" width="480" alt="line_draw">

折线带着发光端点从左向右画出，端点上的数值标签边走边变，经过的数据点依次弹出，线下面积填色，最后的数值放大落定。

- 参数：`compact`, `dec`, `note`, `points`, `title`, `unit`
- 人气：Envato Popular「Line Chart Infographic」· SonduckFilm 23.2万播放

### `donut` — 环形占比 · Donut

<img src="../assets/previews/fx/donut.webp" width="480" alt="donut">

圆环扫到对应的比例，环中央数字同步增长，剩余部分留作浅色底轨，说明文字随后出现；分成多段时各段依次扫出并配图例。

- 参数：`center`, `dec`, `segments`, `sub`, `text`, `value`
- 人气：Envato Popular「Infographic Pie Chart 250+」· Move Shapes 17.6万播放

### `timeline` — 时间轴 · Timeline

<img src="../assets/previews/fx/timeline.webp" width="480" alt="timeline">

镜头沿着伸出画外的时间轨道向前移动，节点依次亮出圆点、年份和说明，走过的变暗，最后一个以强调色落定。

- 参数：`hl`, `items`
- 人气：Company Timeline 3.2K（Titles 第 9）· Smertimba 23.9万播放

### `chat` — AI 对话框 · AI Chat

<img src="../assets/previews/fx/chat.webp" width="480" alt="chat">

问题在输入框里打出，发送后变成气泡上移，三个圆点跳动思考，回答逐词出现，最后一处重点被荧光笔扫过；对话变长时旧消息向上滚走。

- 参数：`a`, `hl`, `placeholder`, `q`, `title`, `turns`
- 人气：Envato Elements「Elements」Popular 第 1 · Text Messages 3.8K

### `hud_lock` — HUD 科技界面 · HUD Lock-on

<img src="../assets/previews/fx/hud_lock.webp" width="480" alt="hud_lock">

四个角框从画面四角飞入锁住目标，十字线伸出，虚线圆环转起，周围变暗，框旁逐字打出读数，锁定标签闪烁。

- 参数：`image`, `readouts`, `text`, `v`, `video`, `video_start`
- 人气：Quantum HUD Infographic 5.9K（Infographics 第 1）

### `glass` — 液态玻璃 · Liquid Glass

<img src="../assets/previews/fx/glass.webp" width="480" alt="glass">

一块磨砂玻璃卡片在流动的画面上弹入，背后景物被虚化，边缘发亮，一道高光扫过一次，卡片里的数字滚动增长。

- 参数：`compact`, `dec`, `image`, `kicker`, `rows`, `tag`, `text`, `unit`, `value`, `value_text`, `video`, `video_start`
- 人气：Bricks「Animate Like Apple」76万播放（2025）· Envato「Real Glass FX」Popular 第 4

### `text_mask` — 文字镂空透视频 · Video Inside Text

<img src="../assets/previews/fx/text_mask.webp" width="480" alt="text_mask">

巨大的文字里透出流动的视频或图片，多张图在字内按节奏切换，最后文字猛地向前放大撑开，画面铺满全屏。

- 参数：`image`, `images`, `sub`, `text`
- 人气：SonduckFilm「5 Quick Text Effects」76.7万播放 · Mixkit Video Mask Title

### `media` — 图片视频墙 · Media Layouts

按图片和视频的数量自动换编排：一张铺满推近，两张斜向划开对比，几张发牌或拼格，几十张成墙后飞向重点，上百张则从一张拉远成图海。

- 适合：任意张数的图片 / 视频：1 张、3 张、200 张各是一种编排
- 时长：1–3 张 3–4 秒，几十张以上 4–6 秒
- 参数和示例：见 [配方卡](../references/effects/media.md)

<img src="../assets/previews/fx/media-1.webp" width="320" alt="media 1 张"> 1 张

<img src="../assets/previews/fx/media-2.webp" width="320" alt="media 2 张"> 2 张

<img src="../assets/previews/fx/media-3.webp" width="320" alt="media 3 张"> 3 张

<img src="../assets/previews/fx/media-5.webp" width="320" alt="media 5 张"> 5 张

<img src="../assets/previews/fx/media-12.webp" width="320" alt="media 12 张"> 12 张

<img src="../assets/previews/fx/media-40.webp" width="320" alt="media 40 张"> 40 张

<img src="../assets/previews/fx/media-200.webp" width="320" alt="media 200 张"> 200 张

<img src="../assets/previews/fx/media-video.webp" width="320" alt="media 视频混排"> 视频混排

### `cite_pdf` — 引用 PDF 原文 · Document Zoom

<img src="../assets/previews/fx/cite_pdf.webp" width="480" alt="cite_pdf">

原文页面滑进阅读器，镜头扎到被引用的段落，其余部分淡下去，荧光笔一行行扫过，旁边卡片给出引文、译文和出处。

- 参数：`cite`, `file`, `kicker`, `page_label`, `pdf`, `quote`, `zh`
- 人气：判决书 / 财报 / 研报原文高亮

### `cite_paper` — 引用论文 · Paper Card

<img src="../assets/previews/fx/cite_paper.webp" width="480" alt="cite_paper">

论文首页像一张白纸带着阴影升起，摘要里被引用的句子被荧光笔扫过，旁边显出年份、滚动增长的被引次数、作者字母头像和一句结论。

- 参数：`abstract`, `arxiv`, `authors`, `cites`, `doi`, `figure`, `hl`, `max_authors`, `takeaway`, `title`, `venue`, `year`
- 人气：论文标题页 + 摘要高亮

### `cite_article` — 引用新闻 · Article Card

<img src="../assets/previews/fx/cite_article.webp" width="480" alt="cite_article">

一页报道或网页截图呈现出来，截图会滚到引用段落并框住，正文重点句被荧光笔扫过，旁边的要点逐条打勾出现。横屏要点在右，竖屏在下。

- 参数：`box`, `byline`, `date`, `dek`, `excerpt`, `focus`, `headline`, `hl`, `image`, `kicker`, `outlet`, `points`, `section`, `url`
- 人气：「据某某报道」：标题 + 原文摘录 + 要点

### `cite_quote` — 引用原话 · Quote Card

<img src="../assets/previews/fx/cite_quote.webp" width="480" alt="cite_quote">

大引号摆入画面，原话一个词一个词从模糊中浮现，译文随后在下方升起，说话人的头像、姓名、身份和出处滑入，另一侧立着大号年份。

- 参数：`date`, `hl`, `image`, `name`, `role`, `source`, `text`, `year`, `zh`
- 人气：名人原话 + 出处 + 译文

### `cite_post` — 引用帖子 · Post Card

<img src="../assets/previews/fx/cite_post.webp" width="480" alt="cite_post">

一张帖子卡片落在虚影信息流上，正文逐字打出，时间和互动数字跳动增加，下方可浮出译文，背景衬着大号日期。

- 参数：`avatar`, `counts`, `date`, `handle`, `hl`, `image`, `name`, `stat`, `text`, `time`, `verified`, `zh`
- 人气：平台中立的帖子卡：不用任何平台界面和标志

### `cite_video` — 引用视频 · Embedded Clip

<img src="../assets/previews/fx/cite_video.webp" width="480" alt="cite_video">

引用的视频在播放器框里播放，进度条和时间码跟着走，画面上显示引语或说明，旁边栏列出来源、年份和授权信息。

- 参数：`caption`, `focus`, `hl`, `image`, `kicker`, `license`, `quote`, `source`, `start`, `title`, `video`, `year`
- 人气：片段真实播放 · 进度条 · 时间码

### `cite_stack` — 多方信源 · Source Stack

<img src="../assets/previews/fx/cite_stack.webp" width="480" alt="cite_stack">

论点先出现在上方，多张信源卡片依次发到下面，逐张盖上一致、不符或存疑的章，连线向上接到论点，最后数出有几个来源一致。

- 参数：`claim`, `kicker`, `sources`, `tally`
- 人气：交叉验证：每条来源打勾，连线汇到结论

### `list_stack` — 要点列表 · List Stack

<img src="../assets/previews/fx/list_stack.webp" width="480" alt="list_stack">

标题先大字落下，再缩成角标让位；要点一条条从自己的遮罩里推出来，高亮块滑到正在讲的那条，讲过的变淡退后。

- 参数：`hl`, `items`, `strike`, `style`, `title`
- 人气：Envato Elements「Checklist Pack」热门 · talkcraft numbered-step-stack

### `steps` — 步骤流程 · Process Steps

<img src="../assets/previews/fx/steps.webp" width="480" alt="steps">

编号节点串在一条线上，讲到哪步线就画到哪步，光点沿线前进，当前节点填色放大，走过的变实心，步骤文字在旁升起。

- 参数：`hl`, `items`, `title`
- 人气：talkcraft step-timeline-vertical · 教程类「三步做出……」

### `ranking` — 排行榜倒数 · Countdown Ranking

<img src="../assets/previews/fx/ranking.webp" width="480" alt="ranking">

榜单从末位开始往上填，每行翻入、条形伸长、数值滚动；第一名之前先停在盖住的卡片上，其余变暗，再翻开冠军并炸开光效。

- 参数：`hide_top`, `items`, `title`, `unit`
- 人气：盘点类「年度十大」格式 · talkcraft number-slab-pop

### `term_card` — 名词解释 · Term Card

<img src="../assets/previews/fx/term_card.webp" width="480" alt="term_card">

词条一个字一个字从模糊中落定，读音打出、词性标签弹出，横线画过，释义逐行升起、关键短语被荧光笔扫过，背后飘着大号空心首字。

- 参数：`definition`, `example`, `host`, `pos`, `reading`, `source`, `sub`, `term`, `text`
- 人气：talkcraft info-term-card · 回形针 / 所长林超的概念卡

### `word_swap` — 句中换词 · Word Slot

<img src="../assets/previews/fx/word_swap.webp" width="480" alt="word_swap">

句子里的一个位置像转轮一样滚动换词，每次略微冲过再回稳，下划线宽度跟着变，最后一个词定住变色；也可先划掉错词再转出答案。

- 参数：`host`, `mode`, `post`, `pre`, `words`
- 人气：talkcraft word-slot-cycle · Rotating Words 标题模板

### `pros_cons` — 优缺点两栏 · Pros & Cons

<img src="../assets/previews/fx/pros_cons.webp" width="480" alt="pros_cons">

打勾和打叉两栏标题先立起，优缺点左右交替一条条落入，最后结论条滑上来横跨两栏。横屏左右并排，竖屏上下排列。

- 参数：`cons`, `labels`, `pros`, `verdict`
- 人气：测评类口播标配 · Envato Elements Checklist Pack

### `quadrant` — 象限图 · 2×2 Matrix

<img src="../assets/previews/fx/quadrant.webp" width="480" alt="quadrant">

坐标轴从中心向外画出，轴端文字落位，四个象限名淡淡浮现，项目一个个落到各自位置，重点项泛起光圈，所在象限变暖色。

- 参数：`hl`, `items`, `note`, `quads`, `x_axis`, `y_axis`
- 人气：咨询式 2×2 定位图（BCG 矩阵式）

### `countdown` — 倒计时 · Countdown

<img src="../assets/previews/fx/countdown.webp" width="480" alt="countdown">

圆环每走一圈，数字翻到下一个、画面一震，数到最后圆环炸开，揭晓内容砸下来；不设揭晓时停在最后一个数字上。

- 参数：`ask`, `from`, `question`, `reveal`, `to`
- 人气：VideoHive Elements countdown 大类 · talkcraft countdown-arc-scatter

### `chapter_bar` — 章节进度条 · Chapter Progress

<img src="../assets/previews/fx/chapter_bar.webp" width="480" alt="chapter_bar">

章节分段依次画出，讲完的章节填成实色，当前章节填上强调色、标题放大，「现在」图钉落在上方。横屏是横条，竖屏是竖向导轨。

- 参数：`chapters`, `hl`, `now`, `title`
- 人气：talkcraft chapter-progress-list · B 站分 P 目录

### `table` — 表格聚焦 · Table Focus

<img src="../assets/previews/fx/table.webp" width="480" alt="table">

表头线先画出，各行一格格依次落入、数字滚动，随后某一行、列或单元格被强调色带扫过提起，其余变暗，镜头凑近。

- 参数：`compact`, `header`, `hl_cell`, `hl_col`, `hl_row`, `max_rows`, `note`, `paren`, `title`, `transpose`
- 人气：VideoHive Infographic Maker 2.6K · Mapal VOX 式信息图 34.6万播放

### `statement_table` — 财报表 · Statement

<img src="../assets/previews/fx/statement_table.webp" width="480" alt="statement_table">

一张报表卡片翘起进入画面，科目从上往下逐行打出、金额滚动，关键行被荧光笔扫过、数字变色，旁注沿引线滑入。

- 参数：`dec`, `hl`, `hl_note`, `period`, `title`, `unit`
- 人气：VideoHive Infographic Maker 2.6K · Mapal VOX 式信息图 34.6万播放

### `waterfall` — 瀑布图 · Waterfall

<img src="../assets/previews/fx/waterfall.webp" width="480" alt="waterfall">

起始总数的柱子先从基线长起，之后每一步从上一步终点往下扣或往上加，虚线接续高度，读数跟着变，最后总数以强调色弹出。

- 参数：`compact`, `dec`, `note`, `orient`, `readout`, `title`, `unit`
- 人气：VideoHive Infographic Maker 2.6K · Mapal VOX 式信息图 34.6万播放

### `scale_compare` — 尺度换算 · Scale Compare

<img src="../assets/previews/fx/scale_compare.webp" width="480" alt="scale_compare">

大数字按倍数变成看得见的画面：线绕地球一圈圈缠上去，或参照物一个个复制成阵，或小方块长成大方块，最后倍数放大弹出。

- 参数：`a_label`, `b_label`, `basis`, `dec`, `head`, `icon`, `method`, `mode`, `ratio`, `ratio_label`, `ref_value`, `unit_name`, `value`
- 人气：Envato Popular Infographic · Mapal VOX 式信息图 34.6万播放

### `bar_race` — 柱状图赛跑 · Bar Race

<img src="../assets/previews/fx/bar_race.webp" width="480" alt="bar_race">

横条按数值排名，时间往前走，条形伸长，坐标按领先者缩放，名次变了就互相超车换行；数值在两期之间滚动。竖屏时巨大的期数章放在字幕带下面，一直铺到底边。口播说出某一期（如「2024 年底」）时，那一期就在那一刻开始。

- 参数：`compact`, `csv`, `dec`, `hl`, `note`, `title`, `top`, `transpose`, `unit`
- 人气：—

### `stacked_bars` — 堆叠柱状图 · Stacked Bars

<img src="../assets/previews/fx/stacked_bars.webp" width="480" alt="stacked_bars">

每根柱子从基线起一段段往上叠，段内标数、顶上总数滚动，最后某一类被提到前面、其余变淡，它的占比标签亮起。

- 参数：`compact`, `csv`, `dec`, `hl`, `note`, `orient`, `percent`, `title`, `total_col`, `totals`, `unit`, `x`
- 人气：SonduckFilm Bar Infographics 23.2万播放 · Infographic Maker 2.6K

### `formula` — 公式卡 · Formula

<img src="../assets/previews/fx/formula.webp" width="480" alt="formula">

公式先用文字排出，每一项依次翻面露出数字，运算符跳动着推进计算，最后结果砸在单独一行，数字滚动并划上强调线。

- 参数：`dec`, `lhs`, `note`, `ops`, `result`, `terms`, `unit`
- 人气：YouTube 数字滚动教程 162.6万播放 · Envato Popular Number Counter

### `bars_csv` — 表格直读 · CSV Chart

<img src="../assets/previews/fx/bars_csv.webp" width="480" alt="bars_csv">

直接读取表格数据生成柱状图：基线和网格线先画出，柱子依次长起、数值滚动，重点柱子变色弹出。非时间类别默认从大到小排。

- 参数：`fxid`, `limit`, `scale`, `sort`
- 人气：VideoHive Infographic Maker 2.6K · Mapal VOX 式信息图 34.6万播放

### `scroll_shot` — 长截图滚动 · Website Scroll

<img src="../assets/previews/fx/scroll_shot.webp" width="480" alt="scroll_shot">

长截图装在浏览器或手机框里向下滚动，每到一站停住，框出目标、加上标签、其余变暗，旁边的站点目录同步前进。

- 参数：`dark_chrome`, `frame`, `image`, `shot`, `tab`, `toc`, `url`
- 人气：VideoHive Minimal Website Presentation 1.9K

### `screencast` — 真实录屏推近 · Screencast

<img src="../assets/previews/fx/screencast.webp" width="480" alt="screencast">

真实录屏在浏览器或手机框里播放，每次点击时镜头缓缓推向指针、荡开水波，旁边步骤清单前进一格，重点区域可框出、其余变暗。

- 参数：`clicks`, `clicks_json`, `cursor`, `dark_chrome`, `frame`, `hl`, `image`, `start`, `steps`, `tab`, `url`, `video`
- 人气：VideoHive iTouch 2 App Promo 2.1K

### `spotlight` — 聚光灯 · Spotlight

<img src="../assets/previews/fx/spotlight.webp" width="480" alt="spotlight">

整个画面变暗只留一处亮框，光圈先从全画面收拢到第一个目标，再在各目标间滑动，每处带编号标签。

- 参数：`boxes`, `dark_chrome`, `dim`, `frame`, `image`, `start`, `url`, `video`, `zoom`
- 人气：VideoHive Explainer Video Toolkit 4 2.5K

### `code` — 代码逐行打出 · Code

<img src="../assets/previews/fx/code.webp" width="480" alt="code">

编辑器窗口里代码随光标逐行打出，随后讲到的行亮起、其余变暗；也可把删掉的行划红、新增的行刷绿，或在终端里敲命令、吐出结果。

- 参数：`at_hl`, `cmd`, `hl`, `mode`, `output`, `prompt`, `title`
- 人气：Askiko Typewriter Text Effect 113.3 万播放

### `comment_thread` — 评论楼层 · Comment Thread

<img src="../assets/previews/fx/comment_thread.webp" width="480" alt="comment_thread">

评论一层层弹出，点赞数跳动上涨，回复缩进挂在下面，超出面板就向上滚动，最后热评被单独托起，其余变暗，爱心跳动。

- 参数：`comments`, `hl`, `items`, `mock`, `mock_label`, `placeholder`, `sort`, `text`, `title`, `total`
- 人气：Envato「Social Media Comments」评论截图包常年在社交类前列

### `im_chat` — 聊天记录 · IM Chat

<img src="../assets/previews/fx/im_chat.webp" width="480" alt="im_chat">

聊天气泡按顺序从各自一侧弹出，对方发话前顶部显示「对方正在输入…」，可穿插时间、语音和撤回提示，内容多了向上滚动，末条可变已读。

- 参数：`items`, `messages`, `mock`, `mock_label`, `read`, `title`
- 人气：Envato「Text Messages」3.8K 份

### `profile_card` — 人物名片 · Profile Card

<img src="../assets/previews/fx/profile_card.webp" width="480" alt="profile_card">

头像圆环先画出，头像弹入，姓名从遮罩里升起，身份和简介跟上，数据滚动增长，关注按钮可被按下；多人时并排，再单独打光。

- 参数：`follow`, `hl`, `mock`, `mock_label`
- 人气：Envato「Lower Thirds」6.3K 份 · 社交名片模板

<img src="../assets/previews/fx/profile_card-group.webp" width="320" alt="profile_card 多人并列"> 多人并列

### `equity_tree` — 股权穿透 · Ownership Tree

<img src="../assets/previews/fx/equity_tree.webp" width="480" alt="equity_tree">

公司节点先落下，通向股东的连线一层层伸出，持股比例跟着滚动，子公司在下方分出；最后控股路径亮起，弹出汇总标签。

- 参数：`hl`, `holders`, `mock`, `mock_label`, `mode`, `root`, `subs`, `summary`
- 人气：企查查 / 天眼查式股权图 · Envato「Organizational Chart」

### `china_map` — 中国地图 · 省份高亮

<img src="../assets/previews/fx/china_map.webp" width="480" alt="china_map">

地图轮廓先描出，各省填色，重点省份按名次依次亮起并标出数值，旁边排出榜单；门店圆点可成波冒出，镜头可推近某一区域。

- 参数：`dec`, `dot_unit`, `dots`, `focus`, `highlight`, `hl`, `legend`, `list`, `mock`, `mock_label`, `points`, `seed`, `title`, `top`, `unit`, `values`
- 人气：Envato「China Map」地图信息图包

<img src="../assets/previews/fx/china_map-dots.webp" width="320" alt="china_map 门店撒点"> 门店撒点

### `danmaku` — 弹幕 · Danmaku

<img src="../assets/previews/fx/danmaku.webp" width="480" alt="danmaku">

一条条评论从右向左匀速飞过，彼此不重叠，重点的更大并带颜色；到关键处弹幕铺满屏幕，「前方高能」横幅砸入。

- 参数：`bg`, `count`, `hl_text`, `items`, `mock`, `mock_label`, `seed`, `speed`, `t_hl`
- 人气：B站弹幕刷屏 · 二创与口播常用

### `receipt` — 小票 · Receipt

<img src="../assets/previews/fx/receipt.webp" width="480" alt="receipt">

热敏纸从出票口一行行吐出，列出品名、数量和价格，最后合计放大落下并被荧光笔扫过，条形码收尾；太长时纸张继续上卷。

- 参数：`currency`, `discount`, `items`, `mock`, `mock_label`, `no`, `note`, `paid`, `seed`, `store`, `time`, `total`
- 人气：Envato「Receipt」mockup

### `cold_open` — 无声开场 · Cold Open

<img src="../assets/previews/fx/cold_open.webp" width="480" alt="cold_open">

黑场中亮起一道放映光线，素材碎片越闪越快，标题带着闪光和震动砸下，小字随后落定，画面缓缓推近停住，等旁白开口。

- 参数：`clips`, `grade`, `kicker`, `sub`, `title`
- 人气：电影预告 / 纪录片冷开场

### `suspense` — 揭晓前悬停 · Suspense

<img src="../assets/previews/fx/suspense.webp" width="480" alt="suspense">

铺垫句在上，答案藏在带问号的遮挡卡下，心跳越来越快、刻度环收拢、四周变暗、镜头推近；到点卡片裂开闪光，答案砸出并震一下。

- 参数：`countdown`, `dec`, `q`, `reveal`, `sub`, `unit`, `value`
- 人气：句中停 1.15 秒，再落数字

### `interlude` — 空镜过场 · Interlude

<img src="../assets/previews/fx/interlude.webp" width="480" alt="interlude">

上下黑边合拢，几段素材按节奏切换、每个镜头都在移动，角落画出章节标签、时间码跳动、标出素材来源，最后黑边打开。

- 参数：`beats`, `bpm`, `clips`, `grade`, `kicker`, `letterbox`, `source`, `title`
- 人气：不说话的 2.8 秒

### `beat_cut` — 音乐卡点 · Beat Cut

<img src="../assets/previews/fx/beat_cut.webp" width="480" alt="beat_cut">

画面跟着音乐节拍切换，每张新画面或词卡放大着顶进来，重拍处闪一下，词卡隔拍反色，底部一排节拍刻度逐个亮起。

- 参数：`every`, `items`, `theme`, `ticks`
- 人气：纯音乐 3.6 秒，100 bpm，每拍一切

### `breather` — 留白呼吸页 · Breather

<img src="../assets/previews/fx/breather.webp" width="480" alt="breather">

金句停在屏幕上，镜头缓缓推近，字距微微张开，一道光扫过，浮尘飘动，句下细线慢慢画出，一排停顿圆点随静默逐个填满。

- 参数：`focus`, `held`, `image`, `kicker`, `lift`, `meter`, `mood`, `sub`, `text`, `video`
- 人气：金句后停 2.6 秒

### `pip` — 画中画 · Talking-head PiP

<img src="../assets/previews/fx/pip.webp" width="480" alt="pip">

主讲人先占满画面，随后弹性缩进角落的圆形或圆角小窗，把屏幕让给素材内容，之后可以再弹回全屏。

- 参数：`back_at`, `corner`, `focus`, `host_fit`, `host_focus`, `kicker`, `main`, `main_start`, `name`, `role`, `shape`, `size`, `title`
- 人气：小Lin说、林亦、毕导常用

### `freeze_frame` — 视频定格 + 标注 · Freeze & Annotate

<img src="../assets/previews/fx/freeze_frame.webp" width="480" alt="freeze_frame">

视频播放到关键一帧时白光一闪定住，画面推近、四周变暗，框线和标签逐个画出；随后标注撤掉，视频从定格处继续播放。

- 参数：`hold`, `image`, `mode`, `pin`, `pins`, `resume`, `stamp`, `start`, `video`
- 人气：B站科普常用：关键瞬间定格

### `speed_ramp` — 变速 · Speed Ramp

<img src="../assets/previews/fx/speed_ramp.webp" width="480" alt="speed_ramp">

视频在指定片段慢放或快进，每次变速时闪一下、弹出倍速角标，旁边速度曲线上的指针同步移动；慢放时还可加黑边、压低色彩。

- 参数：`badge`, `drama`, `focus`, `graph`, `ramp`, `smooth`, `start`, `video`
- 人气：B站「AE 变速卡点」173.4 万播放

### `footage` — 带字幕素材 · Subtitled Footage

<img src="../assets/previews/fx/footage.webp" width="480" alt="footage">

自带字幕的视频铺满画面缓缓推近，这一段里新加的字幕自动挪开，避开原片字幕所在的区域，两者不叠在一起。

- 参数：`band_label`, `focus`, `image`, `name`, `role`, `show_band`, `start`, `subs`, `video`, `zoom`
- 人气：采访切片、素材自带字幕

### `audio_quote` — 音频引用 · Audio Quote

<img src="../assets/previews/fx/audio_quote.webp" width="480" alt="audio_quote">

引用卡片里原声开始播放，波形随听到的位置逐渐填满，播放指针向前走，原话按说话节奏逐字亮起，一次一行。

- 参数：`a`, `audio`, `avatar`, `b`, `bars`, `date`, `kicker`, `quote`, `role`, `source`, `vol`, `who`, `words`
- 人气：Envato「Audio Visualizer」热门

### `podcast` — 播客切片 · Podcast Clip

<img src="../assets/previews/fx/podcast.webp" width="480" alt="podcast">

播放卡片上唱片转着封面，原声播放时说话人头像外圈随音量跳动，进度条和时间码前进，台词随说话逐字亮起。

- 参数：`a`, `art`, `audio`, `b`, `ep`, `episode`, `hosts`, `show`, `speaker`, `turns`, `vol`, `words`
- 人气：Envato「Audio Visualizer」热门

### `talking_head` — Vlog 口播 · Talking Head

<img src="../assets/previews/fx/talking_head.webp" width="480" alt="talking_head">

主讲人站在布好光的画面中央持续轻微晃动点头，关键词贴纸和气泡随话语拍到头旁，补充画面像拍立得一样斜着落下又飞走。

- 参数：`broll`, `host_fit`, `name`, `stickers`
- 人气：毕导式口播：跳切 + 贴纸

### `host_point` — 主持人指向 · Host Points

<img src="../assets/previews/fx/host_point.webp" width="480" alt="host_point">

主持人站在卡片旁，到关键处一支手绘箭头从主持人甩向目标，主持人探身，目标圈亮、数字滚动，气泡里说出那句话。

- 参数：`card`, `host_fit`, `say`, `side`
- 人气：Vox「Look at this」指哪说哪

### `text_pages` — 分屏读完 · Text Pages

<img src="../assets/previews/fx/text_pages.webp" width="480" alt="text_pages">

长段文字分成几页依次升起，正在讲的句子被荧光笔扫亮，没讲到的呈灰色，读过的保持深色，侧边阅读条和页码跟着前进。

- 参数：`at`, `dir`, `pages`, `paragraph`, `text`, `title`, `trans`, `translation`
- 人气：Envato Elements「Hook & Captions」Titles Popular 第 12 · B 站动态歌词排版 898 万

### `question_card` — 设问卡 · Question Card

<img src="../assets/previews/fx/question_card.webp" width="480" alt="question_card">

带晃动大问号的卡片落下，问题逐行升起；有选项时依次发出，停顿片刻后错的变灰、对的填色打勾；没有选项时卡片翻面露出答案。

- 参数：`answer`, `at_reveal`, `host`, `kicker`, `options`, `q`, `question`, `reveal`, `text`
- 人气：知识区设问手法（小Lin说 / 回形针的问号卡）· Kinetic Typography Pack 4.2K

### `vertical_title` — 竖排古文 · Vertical Classical

<img src="../assets/previews/fx/vertical_title.webp" width="480" alt="vertical_title">

汉字从上到下、从右到左竖排出现：标题模式大字逐个从墨晕里落下，旁边盖红印；古文模式一列列像毛笔写出，末尾题出处、盖章。

- 参数：`font`, `mode`, `seal`, `sub`, `text`
- 人气：国风纪录片 / 片头常用的竖排版式

### `flying_words` — 关键词飞过镜头 · Flying Words

<img src="../assets/previews/fx/flying_words.webp" width="480" alt="flying_words">

镜头在一片词语中向前穿行，关键词从深处由小变大扑面而来、从旁边掠过，最后一个词减速停在中央变清晰，下面划出强调线。

- 参数：`at`, `final`, `items`, `sub`, `words`
- 人气：B 站「PV 中的文字穿梭效果」23 万 · VideoHive Flying Through Words 2.2K

### `number_pages` — 数字拆页 · Number Pages

<img src="../assets/previews/fx/number_pages.webp" width="480" alt="number_pages">

带很多数字的长句在顶部像字幕条一样推进，念到的数字亮起，同时在下方变成滚动增长的大数字卡，每页两三张，逐页翻完。

- 参数：`at`, `items`, `per_page`, `text`
- 人气：Number Counter：YouTube 162.6 万 · Envato Popular「Number Counter」

### `combo` — 计数连击 · Combo

<img src="../assets/previews/fx/combo.webp" width="480" alt="combo">

一次次命中越来越快，每次大号计数加一、光环炸开、画面一震，旁边叠上加一小牌，数字颜色逐渐变亮，最后进度条满格，打出结语。

- 参数：`at`, `count`, `final`, `hits`, `tag`, `unit`
- 人气：Number Counter 162.6 万 · Shape Elements burst（Graphics Pack 26.2K）

### `black_slam` — 黑屏重击 · Black Slam

<img src="../assets/previews/fx/black_slam.webp" width="480" alt="black_slam">

画面切到全黑，白光一闪，大字带着运动模糊砸下，整屏震动后逐渐停稳，关键词压上强调色条，下方小字逐字打出；也可让词语一拍一个砸出。

- 参数：`at`, `hits`, `sub`, `text`, `theme`
- 人气：Camera Move + Impact Shake：Bricks 106.8 万（2025）

### `scribble` — 潦草涂鸦标注 · Scribble

<img src="../assets/previews/fx/scribble.webp" width="480" alt="scribble">

红色马克笔快速在文字或图片上涂画：圈出、划掉、打叉、画波浪线，再从手写批注甩出箭头，笔迹略带抖动，像手画的一样。

- 参数：`at`, `image`, `ink`, `scribbles`, `text`, `theme`
- 人气：B 站「白菜和杜比 手绘科普」69.9 万（2026）· Ben Marriott Hand Drawn 45.4 万

### `scanline` — 扫描线逐块标注 · Scanline

<img src="../assets/previews/fx/scanline.webp" width="480" alt="scanline">

发光扫描线扫过文件或图片，扫过处露出淡淡网格，线一碰到目标区块，四角框扣上、标签弹出读数，其余部分略微变暗。

- 参数：`at`, `blocks`, `dir`, `image`, `text`
- 人气：HUD 扫描界面（Quantum HUD Infographic 5.9K）

### `icon_unit` — 象形单位图 · Icon Unit

<img src="../assets/previews/fx/icon_unit.webp" width="480" alt="icon_unit">

一排排小图标逐行弹出，随后按占比一个个染上强调色，大号百分数同步增长，图例说明一个图标代表多少。

- 参数：`big`, `big_unit`, `groups`, `icon`, `legend`, `per`, `share`, `sub`, `text`, `total`, `unit`, `value`
- 人气：VideoHive「555 Animated Icons」6.4K · Pictogram Infographic Kit 759

### `scatter` — 散点 / 气泡图 · Scatter

<img src="../assets/previews/fx/scatter.webp" width="480" alt="scatter">

坐标轴从原点画出，网格线浮现，数据点或气泡一个个落到图上，名称在旁边错开滑出，最后某一点被圈出并加注。

- 参数：`hl`, `hl_note`, `labels`, `log`, `points`, `quad`, `size_lab`, `xlab`, `xunit`, `ylab`, `yunit`
- 人气：VideoHive「Infographic Maker」2.6K · 「Infographics」2.2K

### `funnel` — 转化漏斗 · Funnel

<img src="../assets/previews/fx/funnel.webp" width="480" alt="funnel">

梯形层从上方逐级落下，宽窄对应数值大小，数字滚动增长，侧边弹出每一级的百分比标签，可单独突出某一级。

- 参数：`dec`, `floor`, `hl`, `mode`, `pct_label`, `stages`, `unit`
- 人气：VideoHive「Simple Infographics」1.9K · 「Infographic Maker」2.6K

### `radar` — 雷达图 · Radar

<img src="../assets/previews/fx/radar.webp" width="480" alt="radar">

圆环和辐条从中心画出，各组数据依次从中心撑开成各自的形状，顶点弹出并标数值，图例说明组别，可单独突出某一项。

- 参数：`axes`, `fmt`, `hl`, `max`, `series`
- 人气：VideoHive「Infographics」2.2K · 「Quantum HUD」5.9K

### `then_now` — 今昔对比 · Then vs Now

<img src="../assets/previews/fx/then_now.webp" width="480" alt="then_now">

旧数字先占满画面，一道斜边把新数字扫进来分成两半，两边数值滚动，倍数或涨跌幅标签落在交界处。横屏左右分，竖屏上下分。

- 参数：`change`, `dec`, `now`, `then`
- 人气：Envato Popular「Vertical Split Screen」· SonduckFilm 分屏教程 23.2 万

### `choose_one` — 多选一 · Choose One

<img src="../assets/previews/fx/choose_one.webp" width="480" alt="choose_one">

问题先落下，选项卡片逐张发出，选择框在卡片间跳动，先快后慢像转盘一样停在答案上；其余变暗，选中的抬起打勾，数值滚动显示。

- 参数：`dec`, `hops`, `options`, `pick`, `q`, `unit`
- 人气：知识区「先猜再揭晓」开场 · 选项卡逐个跳动后落定

### `converge` — 多源汇聚 · Converge

<img src="../assets/previews/fx/converge.webp" width="480" alt="converge">

几张来源卡片先落下，各自向目标画出曲线，颗粒沿曲线流过去，每有一股到达，目标处的总数就往上涨。线的粗细对应占比。

- 参数：`dec`, `sources`, `target`, `total`, `unit`
- 人气：VideoHive「3D Earth Connections」3.4K · 「Infographic Maker」2.6K

### `gantt` — 阶段进度 / 甘特图 · Gantt

<img src="../assets/previews/fx/gantt.webp" width="480" alt="gantt">

时间轴先画出，各项任务的长条按顺序从起点长到终点，里程碑菱形落下，最后一条「现在」线扫到当前位置，点亮已完成部分。

- 参数：`hi`, `hl`, `lo`, `milestones`, `now`, `tasks`, `unit`
- 人气：VideoHive「Company Timeline」3.2K · Envato「Infographics 6 Roadmaps」

### `decision_tree` — 决策树 · Decision Tree

<img src="../assets/previews/fx/decision_tree.webp" width="480" alt="decision_tree">

第一个问题先落下，分支带着是否标签一层层长出，随后一个光点沿选定路线走到底，整条路径亮起，答案弹出，没走的路淡下去。

- 参数：`path`, `tree`
- 人气：Envato「Infographics 6 Roadmaps」· VideoHive「Infographic Maker」2.6K

### `area_overlay` — 面积对比 · Area Overlay

<img src="../assets/previews/fx/area_overlay.webp" width="480" alt="area_overlay">

被比的那一块先描出轮廓、填上颜色，另一块按同一比例尺飞过来叠在它上面，随后比例尺落定，面积倍数滚动增长。

- 参数：`a`, `b`, `ratio_text`, `unit`
- 人气：VideoHive「Infographics 3D Map Kit」3.2K · 「Map Kit」1.4K · Vox 式地图

### `map_timeline` — 逐年撒点 · Map Timeline

<img src="../assets/previews/fx/map_timeline.webp" width="480" alt="map_timeline">

大号年份一年年往上走，当年新增的地点在中国地图上荡开波纹弹出并带名称，旁边累计总数增加，旧的点退成底色。

- 参数：`from`, `labels`, `points`, `to`, `unit`
- 人气：VideoHive「Map Route Generator」3.5K · 「World Map Animation」2.8K

### `street_map` — 街区地图 · Street Map

<img src="../assets/previews/fx/street_map.webp" width="480" alt="street_map">

街区和公园先淡入，街道按主次一条条画出、路名落位，店铺图钉带标签弹出，最后路线亮起，一个小点沿路走过并显示距离。

- 参数：`geojson`, `hl`, `route`, `route_label`
- 人气：VideoHive「Map Kit」1.4K · 「3D Map Generator」1.2K

### `logo_wall` — Logo 墙 · Logo Wall

<img src="../assets/previews/fx/logo_wall.webp" width="480" alt="logo_wall">

一墙标志先以暗色进场，再按打乱的顺序逐个点亮，最后其中一个被抽到中央放大，配上名称和一句说明。

- 参数：`hl`, `kicker`, `logos`, `names`, `sub`, `t_hl`, `title`
- 人气：VideoHive Multi Video & Multi Text Logo Formation 3.8K · Mosaic Photo Reveal 16K

### `halftone` — 低清图做成风格 · Halftone / Duotone

<img src="../assets/previews/fx/halftone.webp" width="480" alt="halftone">

模糊的小图先以马赛克原貌出现并标出实际尺寸，扫描条横扫过去，同一张图变成网点、双色或套色印刷的样子。

- 参数：`cell`, `focus`, `image`, `ink`, `ink2`, `kicker`, `mode`, `paper`, `src`, `title`
- 人气：Ben Marriott「Make ANYTHING Retro」99.6 万 ·「Instant Dither」30.6 万

### `meme_stage` — 梗图舞台 · Meme Stage

<img src="../assets/previews/fx/meme_stage.webp" width="480" alt="meme_stage">

每说到一句，一张图像贴纸一样拍到台上，镜头跟着一震；前面的图留在后面叠成堆，或被新图换掉，可配大字说明。

- 参数：`at`, `captions`, `images`, `items`, `mode`, `title`
- 人气：Fakeplastictree「Collage」203.5 万 · Ben Marriott Paper Cutout 30.7 万

### `gif_clip` — GIF 动图 · GIF Clip

<img src="../assets/previews/fx/gif_clip.webp" width="480" alt="gif_clip">

一张动图装在贴纸、手机或窗口边框里呈现，在整段时间内循环播放，配上标题和说明。竖屏时画面在上、说明在下。

- 参数：`caption`, `fit`, `focus`, `frame`, `gif`, `speed`, `src`, `title`
- 人气：VideoHive Photo Frames Slideshow 3.6K（Openers 第 3）· Mixkit Polaroid Slideshow

### `svg_art` — SVG 矢量插画 · SVG Draw-on

<img src="../assets/previews/fx/svg_art.webp" width="480" alt="svg_art">

矢量插画的线条先一笔笔描出，颜色随后填上并自动贴合页面的配色，中途还可以整套换成另一种色调。

- 参数：`accent`, `bg`, `caption`, `draw`, `fg`, `recolor`, `src`, `svg`, `swap`, `title`
- 人气：「Stroke Logo Animation」128.5 万 · SonduckFilm Stroke Logo Reveal 66.7 万

### `doc_photo` — 拍照文档摆正 · Document Scan

<img src="../assets/previews/fx/doc_photo.webp" width="480" alt="doc_photo">

歪斜带阴影的手机照片先原样落下，四角被找出并连成框，页面拉正成平整清晰的一张，扫描线划过后，重点段落被逐一标出。

- 参数：`caption`, `corners`, `hl`, `image`, `kicker`, `ratio`, `src`, `title`
- 人气：Flat Pack FX「Vox Highlighter Effect」31.3 万 · Motion Street「Motion Graphics Like Vox」83.8 万

### `slides` — 幻灯片翻页 · Slide Deck

<img src="../assets/previews/fx/slides.webp" width="480" alt="slides">

当前幻灯片占满屏幕，下方缩略图条标出位置；页数少时一页页推过，页数多时快速翻动再慢下来停在重点页，并向局部推近。

- 参数：`counter`, `focus`, `pdf`, `slides`, `title`, `zoom`
- 人气：VideoHive Cinematic Parallax Slideshow 5.4K（Openers 第 1）· Photo Slideshow 3D II 2.2K

### `doc_flip` — 多页文档翻阅 · Document Flip

<img src="../assets/previews/fx/doc_flip.webp" width="480" alt="doc_flip">

长文档一页页翻动，先慢、再快成一片虚影、又慢下来，页码同步跳动，停在目标页后镜头推近，引用的段落被标记出来。

- 参数：`caption`, `dpi`, `flips`, `hl`, `of`, `pdf`, `quote`, `range`, `target`, `title`
- 人气：Motion Array「Edit A Documentary Like Johnny Harris」53.9 万

### `doc_pick` — 抽出一页 · Pick a Page

<img src="../assets/previews/fx/doc_pick.webp" width="480" alt="doc_pick">

一叠散开的纸落下，其中一页从中间抽出，转正对着镜头、放大到前面，上面的段落被标记，其余纸张向后退去。

- 参数：`caption`, `hl`, `pdf`, `pick`, `quote`, `tag`, `title`
- 人气：Premiere Gal「3D Paper Highlighter」19.8 万 · Documentary Style Pack（Envato Elements 热门）

### `handwrite` — 手写笔记 · Handwriting

<img src="../assets/previews/fx/handwrite.webp" width="480" alt="handwrite">

一张贴着胶带的本子纸上，笔尖一行行写出笔记，墨迹跟着笔走，写完后重点词被手绘下划线或圆圈标出。

- 参数：`font`, `ink`, `lines`, `mark`, `paper`, `text`, `tilt`, `title`
- 人气：SonduckFilm「Handwriting Effect」123.7 万 · VideoHive Whiteboard Write 2.1K

### `email_card` — 邮件截图 · Email Card

<img src="../assets/previews/fx/email_card.webp" width="480" alt="email_card">

邮件界面打开，从收件箱里点中一封，正文面板滑入，显示发件人、收件人、日期和主题，内容逐段打出，重点句被荧光笔划出。

- 参数：`attachments`, `body`, `date`, `from`, `inbox`, `sender`, `stamp`, `subject`, `to`
- 人气：Envato Elements「Elements」分类热门：手机通知、搜索框打字等界面元素

### `notice_card` — 公告文件 · Notice Card

<img src="../assets/previews/fx/notice_card.webp" width="480" alt="notice_card">

一张公文样式的纸升入画面，发文单位、编号和标题在上，条款一行行排出，重点条款被荧光笔划过，镜头向它推近。

- 参数：`body`, `date`, `kind`, `no`, `numbered`, `org`, `signer`, `title`, `watermark`
- 人气：Johnny Harris / Vox 式报纸文件动画 19.6 万（2024）

### `app_flow` — App 操作流程 · App Flow

<img src="../assets/previews/fx/app_flow.webp" width="480" alt="app_flow">

手机框里先亮出第一屏，一个触点滑到目标处按下、荡开水波，下一屏推入或从底部升起；旁边的步骤清单跟着前进。横屏清单在手机旁，竖屏在手机下。

- 参数：`dark_chrome`, `flow`, `steps`
- 人气：VideoHive Phone 7 App & Gestures 2.6K

### `cursor` — 光标演示 · Cursor Demo

<img src="../assets/previews/fx/cursor.webp" width="480" alt="cursor">

在截图或录屏上，一个指针按讲解移动、点击荡开水波、悬停弹出标签、拖动带着虚影、或在小框里打字，镜头可以跟着它推近。

- 参数：`dark_chrome`, `frame`, `image`, `path`, `start`, `steps`, `tab`, `theme`, `trail`, `url`, `video`, `zoom`
- 人气：VideoHive Phone 7 App & Gestures 2.6K

### `form_fill` — 表单与开关 · Form Fill

<img src="../assets/previews/fx/form_fill.webp" width="480" alt="form_fill">

指针依次走过表单各项：输入框打字、开关滑开、方框打勾、下拉列表展开并选中，最后按下按钮，弹出成功提示。

- 参数：`cursor`, `done`, `fields`, `sub`, `submit`, `title`
- 人气：Envato Elements「Elements」Popular「Checklist Pack」

### `turntable` — 产品转台 · Product Turntable

<img src="../assets/previews/fx/turntable.webp" width="480" alt="turntable">

产品立在发光的转盘上，单张图时带高光和倒影左右摆动，多角度图时依次转过一圈，规格参数沿引线弹出。

- 参数：`image`, `kicker`, `name`, `price`, `specs`, `sway`, `text`, `turns`, `views`
- 人气：VideoHive Product Promo 分类销量榜

### `search_box` — 搜索框打字 · Search Typing

<img src="../assets/previews/fx/search_box.webp" width="480" alt="search_box">

居中的搜索框里逐字打出问题，下拉联想弹出，回车后搜索框上移，结果卡片依次落下、关键词高亮，指针可点开其中一条。

- 参数：`button`, `count`, `engine`, `hl`, `mock`, `pick`, `query`, `results`, `suggest`
- 人气：Envato「Search Screen Pro」Popular 第 7

### `relation_graph` — 关系图 · Relation Graph

<img src="../assets/previews/fx/relation_graph.webp" width="480" alt="relation_graph">

公司和人物卡片自动排开，带金额的箭头连线逐条画出，金额越大线越粗，竞争或合作画成虚线，最后只留一条路径高亮，其余变暗。

- 参数：`hl`, `layout`, `t_hl`
- 人气：VideoHive Infographic Maker 2.6K · Envato Infographics「AI Workflow」

### `dialogue` — 对话卡 · Dialogue

<img src="../assets/previews/fx/dialogue.webp" width="480" alt="dialogue">

两三张人物卡相对而立，谁说话谁抬起、亮圈、跳动声音条，其他人变暗；台词大字出现在中间，说过的话退到上方成小记录。

- 参数：—
- 人气：VideoHive Text Messages 3.8K · Lower Thirds 第 1 名 6.3K

### `interview` — 访谈切片 · Interview

<img src="../assets/previews/fx/interview.webp" width="480" alt="interview">

嘉宾画面嵌在圆角框里，时间码走动，名牌滑入，问题卡落下，回答一行行打成大字幕并标出关键词；角落可放主持人小窗。

- 参数：`a`, `at_a`, `at_q`, `ep`, `focus`, `host`, `image`, `name`, `org`, `q`, `role`, `start`, `tc`, `topic`, `video`
- 人气：VideoHive Lower Thirds 第 1 名 6.3K

### `opener` — 栏目片头 · Series Opener

<img src="../assets/previews/fx/opener.webp" width="480" alt="opener">

辅助线从中心画出，期数像里程表一样滚到位，栏目名展开，本期标题从遮罩里升起，一道光扫过，角标落定，镜头缓缓推近。

- 参数：`channel`, `en`, `ep`, `show`, `sub`, `text`, `title`
- 人气：VideoHive Openers 31,965 个 · Corporate Typography Pack 2.8K · Fast Intro 2.6K

### `news_flash` — 新闻快讯 · News Flash

<img src="../assets/previews/fx/news_flash.webp" width="480" alt="news_flash">

快讯色块闪现，直播红点跳动，时间逐字打出，标题一行行升起并划上红线，后续动态带时间逐条落下，底部字幕持续滚动。

- 参数：`at`, `headline`, `image`, `image_label`, `items`, `kicker`, `live`, `source`, `text`, `theme`, `ticker`, `ticker_label`, `time`
- 人气：talkcraft news-card-desk · 速报类口播

### `deal_card` — 带货价签 · Deal Card

<img src="../assets/previews/fx/deal_card.webp" width="480" alt="deal_card">

原价先出现并被红线划掉，新价格带着光环砸下，省钱标签弹出，优惠券沿齿孔撕入，倒计时逐秒跳动，库存条一点点减少。

- 参数：`at`, `countdown`, `countdown_label`, `coupon`, `cur`, `image`, `note`, `price`, `product`, `stock`, `sub`, `tags`, `title`, `unit`, `was`
- 人气：Envato Infographics「Modern Price Tags & Counters」

### `clip_style` — 直播切片 · Clip Style

<img src="../assets/previews/fx/clip_style.webp" width="480" alt="clip_style">

访谈画面播放时，标题横条砸入，回放红点闪烁，名牌滑出，粗描边大字幕显示说的话，评论沿侧边上飘，爱心从角落冒起。

- 参数：`comments`, `hearts`, `image`, `line`, `live_text`, `name`, `note`, `quote`, `role`, `time`, `title`, `video`, `viewers`
- 人气：直播 / 访谈切片号通用包装 · talkcraft danmu-bubble-praise

### `review_card` — 测评打分卡 · Review Card

<img src="../assets/previews/fx/review_card.webp" width="480" alt="review_card">

产品名升起，总分滚动、星星填满，各项评分条依次伸长，优缺点逐条打勾出现，最后结论章重重盖在卡片上，画面一震。

- 参数：`at`, `cons`, `image`, `labels`, `max`, `note`, `overall`, `product`, `pros`, `scores`, `stars`, `sub`, `text`, `title`, `verdict`, `verdict_kind`
- 人气：数码 / 工具测评号常用版式：评分条 + 星级 + 结论徽章

### `sponsor_card` — 口播广告位 · Sponsor Slot

<img src="../assets/previews/fx/sponsor_card.webp" width="480" alt="sponsor_card">

带「广告」标记的卡片滑入，赞助方标志和名称落下，卖点逐条打勾，优惠码打进虚线框，行动按钮跳动，圆环倒数广告时间。

- 参数：`ad_tag`, `code`, `code_label`, `cta`, `host`, `image`, `lead`, `logo`, `note`, `points`, `sponsor`, `title`
- 人气：口播恰饭段落「本期视频由……支持」

### `poll_card` — 评论投票 · Poll Card

<img src="../assets/previews/fx/poll_card.webp" width="480" alt="poll_card">

问题逐字打出，带字母的选项滑入。征集时高亮在选项间游走、评论提示跳动；公布时比例条填满、数字滚动，最高项打勾，其余变暗。

- 参数：`cta`, `hl`, `host`, `kicker`, `letters`, `mode`, `note`, `options`, `question`, `text`, `total`
- 人气：Envato Elements Popular「YouTube Subscribe」「Checklist Pack」

### `share_card` — 金句分享卡 · Share Card

<img src="../assets/previews/fx/share_card.webp" width="480" alt="share_card">

一张海报式卡片升起，引号落下，金句逐行浮现、关键词标亮，署名落定，最后快门一闪，卡片轻轻歪一下再摆正，示意可以保存。

- 参数：`by`, `date`, `export`, `handle`, `hint`, `host`, `kicker`, `quote`, `text`
- 人气：小红书 / 朋友圈金句图 · scripts/share_card.py 导出单张

### `next_teaser` — 下期预告 · Next Teaser

<img src="../assets/previews/fx/next_teaser.webp" width="480" alt="next_teaser">

白光一闪，下期封面从模糊中闪现抖动，「下期」胶带斜拍在角上，集数跳动上升，标题逐行升起，提示标签亮起，最后砸下播出时间。

- 参数：`ep`, `hints`, `image`, `kicker`, `note`, `text`, `title`, `video`, `when`
- 人气：系列号片尾常用「下期拆 XX」

### `drop_stack` — 掉落堆叠 Drop Stack

<img src="../assets/previews/fx/drop_stack.webp" width="480" alt="drop_stack">

一个个小块受重力落下，弹一下，堆成一根柱子，柱子的高度就是这个数。每落一块计数器跳一次，并报出刚落下那一块的名字（`items`，和口播对齐）。第一帧就有虚线框标出最终高度，眼睛知道会数到哪里。

- 参数：`note`, `title`, `unit`, `value`
- 人气：—

### `pour_fill` — 倒入液面 Pour Fill

<img src="../assets/previews/fx/pour_fill.webp" width="480" alt="pour_fill">

一股液流倒进容器轮廓里，液面升到对应的百分比；液面晃几下后静止（也可以是颗粒堆起来再塌平）。从 `from` 升到 `value`，起点处留一条虚线记号。超过 100 % 时会溢出：液体顺着外壁流下，在地面积成一滩。

- 参数：`at`, `caption`, `from`, `note`, `title`, `unit`, `value`
- 人气：—

### `topple` — 多米诺推倒 Topple

<img src="../assets/previews/fx/topple.webp" width="480" alt="topple">

一排高板子，每块侧脊上写一项。一个球滚进来，第一块倒下撞到下一块，像真的多米诺（每块靠在旁边那块上，不会穿过去）；全部倒平后，这一排从左到右读过去，几项连成一句话。可以再加一个标题从上面砸下来。

- 参数：`hl`, `note`, `text`, `title`
- 人气：—

### `dolly_layers` — 推轨穿层 Dolly Layers

<img src="../assets/previews/fx/dolly_layers.webp" width="480" alt="dolly_layers">

镜头一直往前推，穿过 4–6 层前后真实错开的画面：先是标题，然后每一项，最后是数字。处在焦点距离的那层清晰；前方的层又虚又小，越过镜头的层从旁边掠过后消散。口播说到哪一层，哪一层就正好推到清晰处。

- 参数：`title`, `unit`, `value`
- 人气：—

### `rack_focus` — 焦点转移 Rack Focus

<img src="../assets/previews/fx/rack_focus.webp" width="480" alt="rack_focus">

两层画面一近一远：说法写在靠近镜头的卡片上，事实在后面。焦点从一层移到另一层：近处那层化成模糊并向镜头飘近，远处那层变清晰（焦点稍微冲过头再拉回），然后停稳。口播说到事实时完成移焦。

- 参数：`a`, `a_label`, `at`, `b`, `b_label`
- 人气：—

### `magnet_sort` — 磁极分拣 Magnet Sort

<img src="../assets/previews/fx/magnet_sort.webp" width="480" alt="magnet_sort">

几十个小片散落在整个画面上，两块磁铁通电，每个小片飞向自己那一极（离得近的先飞，冲进堆里会过头一点再弹回），两极随着堆变大各自计数。看到的分堆比例就是数据里的比例：97.5 % 对 2.5 % 落下来是 39 片对 1 片。

- 参数：`a`, `a_value`, `at`, `b`, `b_value`, `chip_a`, `chip_b`, `note`, `title`
- 人气：—

### `orbit_number` — 环绕大数 Orbit Number

<img src="../assets/previews/fx/orbit_number.webp" width="480" alt="orbit_number">

一个用 CSS 3D 做出厚度的巨大数字（由 16 层切片叠成），一边往上数，镜头一边绕着它转 60°；几个标签固定在它周围的空间里，视角转动时一直正对镜头。

- 参数：`note`, `title`, `unit`, `value`
- 人气：—

### `zoom_scale` — 十倍缩放 Zoom Scale

<img src="../assets/previews/fx/zoom_scale.webp" width="480" alt="zoom_scale">

两根柱子画在同一条坐标轴上。一开始的刻度让小的那根看得清，然后按 10 的倍数逐级缩小视野（10 → 100 → 1,000 …），网格线往下滑，每一级换一次刻度，直到小柱子缩成地面上的一个点，大柱子才放得进画面。缩了几级，差距就有多大。

- 参数：`a`, `at`, `b`, `note`, `title`, `unit`
- 人气：—

### `small_multiples` — 小倍数图 Small Multiples

<img src="../assets/previews/fx/small_multiples.webp" width="480" alt="small_multiples">

最多 12 个小图表排成 3 × 4 的格子，共用同一把刻度，按阅读顺序一个接一个画出来。然后单挑出一个，用强调色描边；竖屏时它还会在字幕下方放大成通栏版本，一直伸到画面底边。

- 参数：`at`, `charts`, `hl`, `note`, `title`, `x`
- 人气：—

### `word_mosaic` — 字海成形 Word Mosaic

<img src="../assets/previews/fx/word_mosaic.webp" width="480" alt="word_mosaic">

几百个和主题词有关的小字像噪点一样飘满整个画面，然后飞进标题大字真实笔画形状的格子里（形状取自当前风格的字体），从左到右拼出大字。没用上的小字留下来，作为一层淡淡的底纹铺到画面底边。

- 参数：`at`, `glyphs`, `note`, `text`, `title`
- 人气：—

### `type_mask` — 字形窗口 Type Mask

<img src="../assets/previews/fx/type_mask.webp" width="480" alt="type_mask">

巨大的标题是页面上挖出的一扇窗，这一拍的照片或视频在笔画里播放。接着镜头扎进其中一笔（按真实字形找出笔画内部最深的那一点），窗口扩大到整个画面。

- 参数：`at`, `kicker`, `text`
- 人气：—

### `weight_breath` — 字重呼吸 Weight Breath

<img src="../assets/previews/fx/weight_breath.webp" width="480" alt="weight_breath">

标题一开始又细又灰；口播每说到一个音节，对应的字像吸了一口气：笔画加粗到最黑、字形变宽，然后回落到粗体。底部一排音节跳动条同步起伏。风格字体支持可变字重时直接用它，否则靠加粗笔画实现。

- 参数：`at`, `note`, `text`, `title`
- 人气：—

### `stamp_press` — 盖章 Stamp Press

<img src="../assets/previews/fx/stamp_press.webp" width="480" alt="stamp_press">

一枚橡皮图章悬在文件上方，猛地盖下（图章被压扁，画面一震），再抬起离开，留下一个边缘毛糙、带斑驳颗粒的墨印：结论、日期或总数。口播说到它时盖下。

- 参数：`at`, `sub`, `text`, `tilt`, `title`
- 人气：—

### `unroll` — 卷轴展开 Unroll

<img src="../assets/previews/fx/unroll.webp" width="480" alt="unroll">

一卷纸挂在横杆上，带配重的纸卷一边下落一边转动，把纸一直放到画面底边。标题、各行内容和合计按说到的顺序印在纸上，口播说到哪一行，纸卷正好放到哪一行。

- 参数：`text`, `unit`, `value`
- 人气：—

### `ink_reveal` — 墨迹显影 Ink Reveal

<img src="../assets/previews/fx/ink_reveal.webp" width="480" alt="ink_reveal">

墨滴落到纸面上晕开，墨团边缘湿润、不规则，扩散到连成一片，标题（以及这一拍的画面，如果有）在墨里显出来，字用底色镂空。任何底色都能用：墨用风格的文字颜色或强调色。

- 参数：`at`, `ink`, `sub`, `text`
- 人气：—

### `cube_number` — 方块落数 Cube Number

<img src="../assets/previews/fx/cube_number.webp" width="480" alt="cube_number">

一块从前上方正看的方格板；强调色的小方块一列一列落下，拼成数字（每一笔宽 2 格），落地时微微压扁，带接触阴影。单位（亿、万 …）是平面字，放在数字右端下方，随最后一块方块一起到。给了 `from` 时，板上先是旧数字，旧方块沉到板子下面，新数字的方块再落下来：数字是真的换掉，中间不编造过渡数值。

- 参数：`from`, `sub`, `value`
- 人气：—

### `glyph_sphere` — 代码球成字 Glyph Sphere

<img src="../assets/previews/fx/glyph_sphere.webp" width="480" alt="glyph_sphere">

一个由约 1,100 个小代码字符（0–9、A–F、`{}[]<>/=+`）组成的球，绕着明亮的核心慢慢转；到关键时刻，所有字符飞成主角数字或词的像素形状，再由实心文字接替，读起来清楚。用不上的字符向外飞散淡出。

- 参数：`at`, `sub`, `text`, `value`
- 人气：—

### `wire_resolve` — 线框成形 Wire Resolve

<img src="../assets/previews/fx/wire_resolve.webp" width="480" alt="wire_resolve">

几张卡片先以发光线框的样子出现在压暗的底上，轮廓和长条按阅读顺序画出来，背后飘着淡淡的代码字符雨。接着一条亮线从上往下扫过画面，线上方变成成品卡片，线下方还是线框。最后打头的那张卡片抬起来。

- 参数：`note`, `title`, `tr`
- 人气：—

### `tilt_board` — 组件墙 Tilt Board

<img src="../assets/previews/fx/tilt_board.webp" width="480" alt="tilt_board">

一面做了三维倾斜的大板，上面许多小卡片沿着板面不停滚动，旁边是一个等宽数字的大计数器。横屏：标题和计数器叠放在左边，卡片板从右边出画；竖屏：标题和计数器在上面，卡片板从右下方出画。计数器在这一拍里数到 `value`；数字每往上走几步，就有一张新卡片落到板上，用 4 帧压一下。`value` 不是数字时按文字显示，卡片板照常滚动。

- 参数：`images`, `index`, `items`, `media`, `rows`, `title`, `unit`, `value`
- 人气：—

### `doc_edit` — 改稿窗口 Doc Edit

<img src="../assets/previews/fx/doc_edit.webp" width="480" alt="doc_edit">

一个文档窗口：标题栏里是文件路径，下面是小标题，接着正文带着光标一行行打出来，打字速度自动调节（全部在这一拍的 80 % 之内打完；长文档按规则滚动）。之后每处修改先划掉 `from` 那段（文字变灰），再在后面打出 `to` 的文字并做标记，段落随着变长重新排版。横屏：窗口在右，左栏是几个大动词（写 / 删 / 改），随实时字数统计依次亮起；竖屏：窗口占满宽度，下面是标签和一排动词小块。

- 参数：`edits`, `heading`, `kicker`, `lines`, `path`, `tags`, `text`
- 人气：—

### `time_budget` — 一天的账 Time Budget

<img src="../assets/previews/fx/time_budget.webp" width="480" alt="time_budget">

一个粗圆环代表整天（总量 `total`，大字放在中心）；`mine` 是其中一小片强调色扇区，从 12 点方向起按真实角度切出，用引线连到标签上。圆环其余部分按小时分段，由一根时钟指针带着顺时针一段段填满（每段 3 帧、响一下嘀嗒），每段把一件做好的成品放到塔上（横屏）或发进一叠扇形卡片（竖屏）；最后 `count` 像盖章一样落下。

- 参数：`count`, `media`, `mine`, `mine_label`, `rest_label`, `thumbs`, `total`, `units`
- 人气：—

### `pair_check` — 前后对照 Pair Check

<img src="../assets/previews/fx/pair_check.webp" width="480" alt="pair_check">

改前、改后两块画面一起进场；然后每讲一点，马克笔在更好的那块上圈出对应区域并编号，下方的要点词亮起、下划线划过，另一块画面再压暗 12 %。圈选区域默认依次是底部横条、中央、右侧三分之一、整个画面（再往后是左侧三分之一），可用 `regions` 改掉。没给素材时，两块画成丰富程度明显不同的示意画面。横屏：左右并排，要点排成一行；竖屏：上下叠放，较差的在上、高 720 px，胜出的在下、高 900 px，要点排成小标签网格。

- 参数：`points`, `regions`
- 人气：—

### `wave_align` — 声画对齐 Wave Align

<img src="../assets/previews/fx/wave_align.webp" width="480" alt="wave_align">

一段配音以波形窗口显示，播放头匀速扫过；扫到每一段时，那一段的字幕框弹到它对应的时间范围上（6 帧，冲过头一点再弹回），用细括线连着。给了 `fix` 时，装着错字的框抖动，错字被划掉，改正的字滑进来。每段的起止优先取这一拍的逐字时间，没有就按各段长度推算。横屏：一个宽窗口，字幕框在下面，改错行在左下；竖屏：窗口里上下两条轨道（字幕框在各自下方），下面一张字幕文件卡片逐行填入带时间码的内容。

- 参数：`chips`, `chunks`, `fix`, `title`, `words`
- 人气：—

### `run_clock` — 夜里跑完 Run Clock

<img src="../assets/previews/fx/run_clock.webp" width="480" alt="run_clock">

一个电子挂钟（等宽数字，逐位滚动）配一条时间轨道。每到一个阶段，时钟滚到它的时间，节点弹出（6 帧内 0 → 1.15 → 1），从上一个节点画线过来，这个阶段的缩略图从节点里滑出；节点在轨道上的位置按真实时间比例排（跨过午夜也不会错）。最后一个括号标出总耗时，由开始和结束时间算出。横屏：时钟在右上，一条通宽的横向轨道，括号在下面。竖屏：时钟在上，竖向轨道每个阶段占一行，镜头跟着最新的节点走，总耗时放在最后一行下面的牌子里。

- 参数：`end`, `items`, `note`, `stages`, `start`, `total_label`
- 人气：—

### `qc_sheet` — 逐帧检查 QC Sheet

<img src="../assets/previews/fx/qc_sheet.webp" width="480" alt="qc_sheet">

窗口里是整条片子的缩略图总表；一条扫描线逐行扫过，每个检查项扫一遍，一遍比一遍快。通过的画面按检查项打小勾；清单里的项在它扫描时亮起，扫完打大勾。给了 `fail` 时，那一项扫到出问题的帧就停下：该帧用警示色框出并加标签，然后翻成改好的画面（绿色，扫描继续）；`fixed` 为 false 时则保持标记。没给 `media` 时，缩略图按当前风格画成通用画面。横屏：总表窗口在左，带大勾的清单在右；竖屏：总表窗口在上，检查项排在下面。

- 参数：`checks`, `count`, `fail`, `media`, `title`
- 人气：—

### `card_wall` — 作品墙 Card Wall

<img src="../assets/previews/fx/card_wall.webp" width="480" alt="card_wall">

一面倾斜、不停移动的墙，铺满真实的缩略图，上面压一行标题。横屏和竖屏各自单独排版。

- 参数：`sub`, `text`, `tilt`, `title`, `value`
- 人气：—

### `versus_slam` — 两相对撞 Versus Slam

<img src="../assets/previews/fx/versus_slam.webp" width="480" alt="versus_slam">

两块厚板从相对的两边飞入（横屏是左右，竖屏是上下），在提示点撞在一起：接缝处一道白热冲击线、一圈冲击波、碎片和镜头震动；两块弹开后继续互相顶磨。每块上有一个大数值、一个短标签，素材可选。`scale: true` 时每块再加一个实心方块，面积就是真实数值（贴着接缝摆放）。这一拍结尾单独突出重点那一块的数值。

- 参数：`hl`, `scale`, `scale_label`, `title`
- 人气：—

### `myth_bust` — 破除误解 Myth Bust

<img src="../assets/previews/fx/myth_bust.webp" width="480" alt="myth_bust">

大家常信的说法工整地写在一张卡片上；到提示点，一个判定章（默认是「错」）盖在上面，卡片被砸裂、变灰、沿裂缝分开掉下去；真正的事实从下面顶上来，放在更大的强调色底板上，板上有一行引题（`verdict_sub`，默认「其实相反」）。结尾单独突出事实里标了重点的词（`*…*`）。

- 参数：`fact`, `kicker`, `myth`, `verdict`, `verdict_sub`
- 人气：—

### `tiny_vs_giant` — 以小见大 Tiny vs Giant

<img src="../assets/previews/fx/tiny_vs_giant.webp" width="480" alt="tiny_vs_giant">

开头紧盯着小的那个（一个带数字的方块），然后镜头一口气往外拉（缩放按对数节奏放缓，同时镜头跟着小方块走到它最终的位置），露出旁边的庞然大物；两者的面积都和数值成正比。小的缩成一个带圈的点，始终看得见，用引线连到标签；大的里面画满和小的一样大的格子。当小的会小于 3 px 时，比例尺会故意打断：两者之间的地面上画一个断开记号，倍数写成 `"×1,112,500,000"` 这样。

- 参数：`note`
- 人气：—

### `price_tag_flip` — 价签翻面 Price Tag Flip

<img src="../assets/previews/fx/price_tag_flip.webp" width="480" alt="price_tag_flip">

一张物品卡片（用户的图片，或在画出的卡片上写名称）挂着一个带绳的价签，像钟摆一样晃动并慢慢减弱（运动只由时间决定）。到提示点，价签翻面露出真实的数（成本 / 利润 / 税 / 时间 …），变重，绳子绷直，卡片被压歪（带回弹；当两个都是数字时，歪多少按 真实值 ÷ 标价 的 log10 决定）。结尾单独突出价签上的数。

- 参数：`image`, `media`, `note`, `object`, `price`, `price_label`, `real`, `real_label`
- 人气：—

### `blank_fill` — 填空揭晓 Blank Fill

<img src="../assets/previews/fx/blank_fill.webp" width="480" alt="blank_fill">

一句带空格的话（在 `text` 里写 `____` 或 `{}`）。约 0.8 秒内，空里滚动数字噪点和问号（或用户自己给的 `guesses`，每个都被划掉），不会自己编看着像真的数字。然后真实的数砸进空里，空格撑到它的大小，整句话一个字一个字地围着它重新排版。结尾单独突出这个数。

- 参数：`guesses`, `note`, `text`, `value`
- 人气：—

### `receipt_zoom` — 单据放大 Receipt Zoom

<img src="../assets/previews/fx/receipt_zoom.webp" width="480" alt="receipt_zoom">

一张只用用户给的行做成的长单据（或表格）在放大镜下滚动，放大镜跟着读到那一行惊人的数据并放大它（镜片里是另一份真实复制的文档，位置始终对齐）。到提示点，其余部分变虚，那一行亮起、从镜片里抬出来，飞上去变成标题（标签加数值，数值用强调色）；单据退到后面继续滚动。

- 参数：`headline`, `hl`, `rows`, `title`, `total`
- 人气：—

### `fly_through` — 穿梭长廊 Fly Through

<img src="../assets/previews/fx/fly_through.webp" width="480" alt="fly_through">

镜头沿着一条长廊往前飞，两侧前后错开地悬着 5–12 张卡片（图片或文字标签）；竖屏时卡片在上下两边，下面那些伸出画面底边。每张卡片按离焦平面的远近变模糊。最后到达结尾的数字或标题，正好在关键词上对焦清晰。

- 参数：`skeleton`, `title`, `unit`, `value`
- 人气：—

### `device_spin` — 设备入镜 Device Spin

<img src="../assets/previews/fx/device_spin.webp" width="480" alt="device_spin">

一台没有品牌标志的手机、平板或笔记本电脑（有真实厚度的机身、转动时滑过的玻璃反光、接触阴影）从斜角转进画面，屏幕上播放用户的图片或视频；然后镜头推进屏幕，直到屏幕内容铺满画面（下一拍可以在里面接着讲）。

- 参数：`device`, `focus`, `image`, `media`, `title`, `video`
- 人气：—

### `stack_explode` — 分层爆炸 Stack Explode

<img src="../assets/previews/fx/stack_explode.webp" width="480" alt="stack_explode">

一个扁平物体（卡片、账单、手机或圆盘）从地面抬起，沿垂直于表面的方向分成 3–7 层有厚度的切片，同时镜头绕它转 24°。每层厚度按它的真实数值来，每层拉一条引线到标签和数值。竖屏：各层向上炸开，地面和物体的影子伸出画面底边。

- 参数：`image`, `layers`, `media`, `object`, `skeleton`, `title`, `unit`
- 人气：—

### `depth_split` — 纵深对比 Depth Split

<img src="../assets/previews/fx/depth_split.webp" width="480" alt="depth_split">

画面分成 2–4 块面板，站在不同的远近；每块的数字冲出自己的框、朝镜头凸出（它单独在前面一层），所以镜头漂移时数字和面板之间有真实的视差。每块带一根按数值真实比例画的长条。到提示点，面板按数值重新排序，胜出者走到前面对上焦，其余后退变虚。

- 参数：`lower_wins`, `title`, `unit`, `winner`
- 人气：—

### `crane_reveal` — 升镜揭示 Crane Reveal

<img src="../assets/previews/fx/crane_reveal.webp" width="480" alt="crane_reveal">

开头是一个细节的特写（表格的一个格子、页面上的一个词、墙上的一块砖），停一拍，然后镜头升高后撤，露出全部 N 个，最初那个一直带着记号。计数器显示「1 / 当前画面里的个数」，在整块板刚好全部入画时落在「1 / N」。N 个格子每一个都真的画出来（画布绘制，任何缩放都清晰）；镜头升高时板面向后倾斜。

- 参数：`count`, `kind`, `pick`, `title`, `unit`
- 人气：—

### `scale_ladder` — 数量级阶梯 Scale Ladder

<img src="../assets/previews/fx/scale_ladder.webp" width="480" alt="scale_ladder">

一个不切镜头的连续拉远，跨过一个又一个数量级：物体缩成下一组排列里的一个单元，那一组又缩成再下一组的一个单元（1 → 10 → 100 → 10,000 …）。每一级的每个单元都真的画出来（画布绘制，任何缩放都清晰）；最初那个从头到尾带着记号；每一级显示真实个数，在关键词上落到总数。

- 参数：`image`, `media`, `steps`, `title`, `unit`
- 人气：—

### `blueprint_draw` — 图纸成真 Blueprint Draw

<img src="../assets/previews/fx/blueprint_draw.webp" width="480" alt="blueprint_draw">

方格纸上自己画出一张工程图：辅助线沿物体边缘划过整张纸，轮廓按用户给的尺寸的真实比例画出来（可以是长方体、用户的 SVG 路径，或图片的剪影），尺寸箭头伸长并标上用户的数字。到提示点，一道光扫过，轮廓变成有光照的实体，在纸上投下影子。横屏：图在左，标题和规格清单在右。竖屏：标题在上，图在下，高度数字沿尺寸线书写；纸面和辅助线延伸出画面底边。

- 参数：`color`, `image`, `media`, `path`, `radius`, `title`
- 人气：—

### `xray_scan` — 透视扫描 X-ray Scan

<img src="../assets/previews/fx/xray_scan.webp" width="480" alt="xray_scan">

一条扫描条从上往下扫过一个物体（用户的图片，或写着名称和总数的卡片），扫过的地方表面变成内部：像 X 光一样，切成几条带，高度就是 1–6 个组成部分的真实占比，每条有自己的斜线纹理。扫到哪一部分，它的标签（原样给的数值加算出的占比）就弹出来。到提示点，X 光窗口收窄到其中一个部分，扫描条停在上面。横屏：物体在左，标签在右边一列，用引线相连。竖屏：物体占左侧 60 %，标签叠放在右边。

- 参数：`focus`, `image`, `media`, `name`, `title`, `total`, `unit`
- 人气：—

### `spotlight_stage` — 聚光舞台 Spotlight Stage

<img src="../assets/previews/fx/spotlight_stage.webp" width="480" alt="spotlight_stage">

一个黑暗的舞台。一束边缘锐利、看得见光锥和浮尘的聚光灯在一侧啪地亮起，四处搜寻，到提示点照在主角上（台座上的数字、卡片或图片），主角在地面的影子随灯光摆动。然后几盏小灯依次亮起，照出陪衬的几项，各有自己的影子。横屏：主角在舞台中央，陪衬项立在左右地面上。竖屏：主角在靠后的台座上，陪衬项在前排站成一行，被照亮的地面延伸出画面底边。

- 参数：`subject`, `title`
- 人气：—

### `glass_number` — 玻璃数字 Glass Number

<img src="../assets/previews/fx/glass_number.webp" width="480" alt="glass_number">

一个厚厚的折射玻璃做的巨大数字，立在流动的背景上（用户的图片，或细网格下的风格色柔和色团）。玻璃在边缘处把背景折弯（按字形自身的斜边做位移，并分出红 / 绿 / 蓝形成彩边），斜边接住一盏绕行的灯光，在后面地上投出焦散光斑。数字从背景里凝结出来，到提示点有光闪过，还能精确地往上数。横屏：数字在画面中央，说明文字在下。竖屏：说明在上，数字站在玻璃地面上，倒影一直延伸到画面底边。

- 参数：`dec`, `from`, `image`, `kicker`, `media`, `note`, `text`, `unit`, `value`
- 人气：—

### `emboss_foil` — 压印烫金 Emboss Foil

<img src="../assets/previews/fx/emboss_foil.webp" width="480" alt="emboss_foil">

一块材料板（纸、皮革或金属）上方有一个黄铜压模。压模落下（越靠近影子越清晰），压住时板子下陷、画面一震，再抬起；文字凹陷压进材料里，上面盖着一层烫金膜，膜揭掉后露出金箔。之后板子缓缓倾斜，一道光一直在金箔上移动。板子四角有套准标记。横屏：画面中间一块横向的板。竖屏：一块竖长的板，从页眉下方一直伸出画面底边，文字在上半部分。

- 参数：`foil`, `marks`, `sub`, `text`, `value`
- 人气：—

### `heat_map` — 热力图 Heat Map

<img src="../assets/previews/fx/heat_map.webp" width="480" alt="heat_map">

一片热力色块从模糊里晕开、逐渐显现，停在真实的色阶上，带图例（从 0 到数据最大值）。到提示点，最热的那一格脉动并弹出标注。输入有三种：`values`（带行、列标签的网格）；`points`（图片或地图上按 x / y 放置的热源，扩散时各自向外铺开，峰值就是它的数值）；`days`（52 周 × 7 天的日历，一周一周填满，下面用每周合计画一条起伏的山脊线）。横屏：热力区做得很宽，图例和标注在周围。竖屏：日历折成两个半年，每周山脊线伸出画面底边。

- 参数：`cols`, `days`, `end`, `focus`, `image`, `legend`, `media`, `points`, `radius`, `rows`, `title`, `unit`, `values`
- 人气：—

### `shatter_swap` — 碎裂换数 Shatter Swap

<img src="../assets/previews/fx/shatter_swap.webp" width="480" alt="shatter_swap">

旧数字是一块实体厚板。第一下撞击让它开裂（裂纹沿实际的碎裂线从撞击点向外延伸），第二下把它撞碎：每块碎片带着旧数字的一部分，有厚度，受重力飞落，在三维里翻转，弹一下，停在地上成为一堆碎块。新数字在自己的底板上从后面升起，在关键词上落定。

- 参数：`from`, `from_label`, `impact`, `note`, `title`, `to`, `to_label`
- 人气：—

### `coin_pile` — 堆币成山 Coin Pile

<img src="../assets/previews/fx/coin_pile.webp" width="480" alt="coin_pile">

小物件（硬币 / 盒子 / 小人）受重力落下，堆成 1–3 堆，堆高就是数值（一个单位代表 `per`，写在图例标签里；不足一个单位的余数是最上面更薄的一块）。几堆以同样的节奏往上长，所以最大的最后完成，正好落在关键词上。每堆的计数器骑在堆顶；每落一个，那一堆震一下；堆越高，镜头越向后仰一点。竖屏：几堆立在画面底边上。

- 参数：`hl`, `icon`, `legend`, `title`, `unit`
- 人气：—

### `balance_scale` — 天平称重 Balance Scale

<img src="../assets/previews/fx/balance_scale.webp" width="480" alt="balance_scale">

一架横梁天平。按真实数值做的砝码（方块面积和数值成正比）一个个落到两个盘里；每落一个横梁被撞一下，摆动逐渐减弱，停在真实比例对应的角度（倾角 = 16° × (b − a) / (a + b)），表盘上的指针指出读数。最后说出两边的差值。

- 参数：`a`, `a_at`, `a_value`, `b`, `b_at`, `b_value`, `result`, `title`, `unit`
- 人气：—

### `paper_fold` — 折纸展开 Paper Fold

<img src="../assets/previews/fx/paper_fold.webp" width="480" alt="paper_fold">

一叠折好的纸（露出纸背的颜色）到场，翻到封面那一面，折页垂落打开成悬挂的之字形（竖屏，向下超出画面底边）或立起的屏风（横屏，向右展开），然后每一折按各自的提示点依次摊平，露出那一页的内容；折缝的明暗跟着每页的实际角度变。折页层层相连：每一页都绕前一页的边转动。

- 参数：`fold_back`, `items`, `kind`, `note`, `panels`, `seal`, `title`
- 人气：—

### `rope_pull` — 拔河比例 Rope Pull

<img src="../assets/previews/fx/rope_pull.webp" width="480" alt="rope_pull">

地面标尺上方在拔河。绳子中间的旗子被拖到每一步的真实份额：先是僵持（绳子发抖，谁也没赢），然后猛地一拉，滑过记号再退回来。标尺上 50 左边读出 a 的份额，右边读出 b 的份额。占上风的一方身体后仰得更厉害，脚下打滑、扬起尘土。给了 `steps`（2021 → 2024 …）时，绳子会来回拉到每一年的数值。

- 参数：`a`, `at`, `b`, `share`, `step_label`, `steps`, `title`
- 人气：—

### `domino_cost` — 连锁代价 Domino Cost

<img src="../assets/previews/fx/domino_cost.webp" width="480" alt="domino_cost">

一串有因果关系的多米诺骨牌，高度就是真实数值（数值写在牌面上）。一个球撞倒第一块，每块撞倒下一块（是真的连锁：每块靠在旁边那块上，高的倒得慢）；镜头跟着正在倒的那块，随着牌越来越高逐渐拉远，一条字条报出当前这一环（前一环 → 这一环）。最后也是最高的一块在关键词上落下，然后镜头拉远看完整条链。

- 参数：`title`, `total`, `unit`
- 人气：—

### `word_ride` — 跟读海报 Word Ride

<img src="../assets/previews/fx/word_ride.webp" width="480" alt="word_ride">

每个词在说出口的那一刻出现，字号按分量定（重音词大 2–3 倍，虚词小），排成一块两端对齐、大小混排、撑满画面的海报；镜头缓缓移动，当前这个词始终是视觉中心。重音词换成强调色，画下划线，并有撞击感。最后一个词说完，镜头拉远看整张海报。竖屏：文字块在纵向 300–1350 之间（x ≤ 960），一块强调色底板随已说出的比例从底边升起，板内用超大描边字写着当前的重点词。

- 参数：`toks`
- 人气：—

### `emphasis_cam` — 一镜跟读 Emphasis Cam

<img src="../assets/previews/fx/emphasis_cam.webp" width="480" alt="emphasis_cam">

整句话是一条长带子上的一行长字；镜头随口播沿着它移动（阅读点按每个词实际说的时长走过这个词），每到重音词猛推近（放大、略微倾斜、带动态模糊拖影），停顿处拉远；镜头到达时重音词发生变化：画出下划线、笔画加粗、变色。整句话另外用小字印成一张地图，说过的部分点亮。横屏：带子在 y ≈ 470，地图在下方（y ≥ 780）。竖屏：带子在 y ≈ 700，地图在 y 1120–1340（x ≤ 960），当前重音词用超大描边字伸出画面底边。

- 参数：`toks`
- 人气：—

### `split_flap` — 机场翻牌 Split Flap

<img src="../assets/previews/fx/split_flap.webp" width="480" alt="split_flap">

像机场出发信息牌一样，每个字格连续翻字（翻几次由随机种子固定，先快后慢），正好在这个词说出口时停在正确的字上，每停一个有一声机械咔嗒。`rows` 是「标签 / 数值」对（价格、日期、排名）：数值在说到它时停下（按数字匹配），标签在它前一刻停下（或在标签被说到时）。没给 `rows` 时，整句话本身一个词一个词地翻到牌上。横屏：每对占一行，标签格在左、数值格在右，牌面在纵向 150–900 之间居中。竖屏：从 y 300 起，每对是一行标签加下面一行大数值；牌面在 y 1350 以下继续铺着静止的空白翻片，直到超出底边。

- 参数：`emphasis`, `loose`, `rows`, `toks`
- 人气：—

### `karaoke_fill` — 卡拉 OK 填色 Karaoke Fill

<img src="../assets/previews/fx/karaoke_fill.webp" width="480" alt="karaoke_fill">

整句话用大号描边字排出来，填色按每个词实际发音的时长扫过它（词时间文件带逐字时间时按字推进，是一道边缘柔亮的连续擦色，不是一词一跳）；正在说的词稍微抬起，有光晕跟着。同时看得到 2–3 行，文字块一行一行往上滚。横屏：最多 3 行，在纵向 150–900 之间居中，下面一条细细的实时声音条。竖屏：3 行在纵向 300–1350 之间（x ≤ 960），实时声音波形填满底部并伸出画面边缘。

- 参数：`source`, `toks`
- 人气：—

### `stack_slam` — 叠字塔 Stack Slam

<img src="../assets/previews/fx/stack_slam.webp" width="480" alt="stack_slam">

按逐字时间里量出的停顿把句子切开；每个短句在它第一个词上砸进来，占满一行（从 2.3 倍大小带模糊落下，触地时压扁，整座塔一震），把前面的行往上顶并缩小；行内每个词说到时从虚影变成实色。最后一句在提示点（`at`，默认是它开始的时刻）落下，砸得最大。横屏：最新一行落在 y ≈ 860 的地面上，旧行往上升、从顶部出画。竖屏：最新一行在 y 1330，底部是一叠地层（每个短句一层，厚度按说它用的时间），伸出画面底边；旧行在进入顶部 260 px 之前淡出。

- 参数：`at`, `toks`
- 人气：—

### `echo_words` — 回声成句 Echo Words

<img src="../assets/previews/fx/echo_words.webp" width="480" alt="echo_words">

每个词在说出口的那一刻，从画面边缘的实时波形（来自实际录音）里飞出来，沿弧线飞到一段逐渐成形的文字里自己的位置，身后拖着回声残影，残影的数量和长度随这个词说得多响而定（没有录音时按时长）；落位时荡开一圈涟漪，一条细线把它和前一个词连起来，像星座。镜头一直贴近最新的词，最后拉远看整句；关键词保持明亮，其余变暗。横屏：波形是左边缘的竖条，段落在 x 330–1800 / y 150–900。竖屏：段落在纵向 300–1300 之间（x ≤ 960），波形横在底部并伸出画面边缘，词从里面升起。

- 参数：`line`, `toks`
- 人气：—

### `stack_build` — 字叠在主体旁

<img src="../assets/previews/fx/stack_build.webp" width="480" alt="stack_build">

主体（实拍 / 录屏 / 吉祥物）占着画面，旁边先出一行小字 kicker，再一行行往下叠大字，每行从自己的槽里升出来；最后一行（或 `*…*` 标的词）套上色块。`variant: "name"` 是名片版：我是 / 名字 / 身份逐行叠出，最后一个关注按钮被点成「已关注」。

- 适合：开场一句定位（「开源的 AI 剪辑竖屏模板」）、人物 / 账号介绍、结尾求关注
- 时长：3–4.5 秒（名片版带按钮 ≥ 4.5 秒）
- 参数和示例：见 [配方卡](../references/effects/stack_build.md)

### `side_stat` — 数字贴在主体旁

<img src="../assets/previews/fx/side_stat.webp" width="480" alt="side_stat">

一个大数字 + 单位 + 小字说明钉在主体旁边，数字会跳（从上一个数接着数），可以再掉下一个红色小标签（「还在涨」）。一拍里几个数字可以在同一个位置轮换，各自对 `@词`；`side: "both"` 时左右交替。

- 适合：「已经收录了一百七十四个动效」「7 天发了 15 个版本」——一个数字配一个人或画面
- 时长：每个数字 ≥ 1 秒，2 个数 4 秒左右
- 参数和示例：见 [配方卡](../references/effects/side_stat.md)

### `key_card` — 重点信息卡

<img src="../assets/previews/fx/key_card.webp" width="480" alt="key_card">

主体先在画面里，然后一张 KEY INFO 卡从主体身后放大出来，四个角标收拢，主体虚化变暗；卡里的数值按 `@词` 轮换（174 → 18 → 15），每次轮换角标弹一下、右上角页码跳一格。

- 适合：一段话里有 2–3 个关键数，要「单独拎出来」给观众看
- 时长：3.5–5 秒（每个数 ≥ 1 秒）
- 参数和示例：见 [配方卡](../references/effects/key_card.md)

### `stamp_compare` — 截图标注对比

<img src="../assets/previews/fx/stamp_compare.webp" width="480" alt="stamp_compare">

真实截图上画干净的标注：矩形或椭圆框住问题，旁边盖一个「× 问题」章；有新版图时箭头画过去，新版的修好处用强调色框出，再一个个叠上 ✓ 标签。干净的界面标注，不是手绘（手绘用 `scribble`）。

- 适合：版本对比、「旧版的问题是……」、指出截图里的一个数字或一块区域
- 时长：4–5 秒
- 参数和示例：见 [配方卡](../references/effects/stamp_compare.md)

### `strike_fix` — 删除线改口

<img src="../assets/previews/fx/strike_fix.webp" width="480" alt="strike_fix">

一句话落下后，其中一个词被划掉、往下沉，改正的词带插入符写在它上方，像校对稿。删除线按风格画：实心条、墨笔、胶带、像素条、细线。

- 适合：口误式的改口、「不是……是……」、「动效不是越多越好」
- 时长：3–4 秒
- 参数和示例：见 [配方卡](../references/effects/strike_fix.md)

### `chip_cycle` — 步骤 + 标签轮换

<img src="../assets/previews/fx/chip_cycle.webp" width="480" alt="chip_cycle">

编号步骤一条条亮起，挂在某一步下面的一排标签（工具名）里，高亮按 `@词` 一个个跳过去；旁边的窗口标题跟着换成当前标签，主体卡压在窗口一角；最后可以掉进一个文件签。

- 适合：「把地址发给 Claude Code、Codex、Cursor」——步骤里有几个可选项
- 时长：4–5 秒（每个标签 ≥ 0.4 秒）
- 参数和示例：见 [配方卡](../references/effects/chip_cycle.md)

### `action_card` — 截图页

<img src="../assets/previews/fx/action_card.webp" width="480" alt="action_card">

可以截图的结尾页：标题（「截图这一页，交给你的 AI 助手」）、网址打进输入框、2–6 条编号步骤逐条亮起、一排缩略图，最后「截图此页」章落下，画面闪一下，快门角标收拢。

- 适合：片尾行动号召：给地址、给步骤、让观众截图
- 时长：5–7 秒
- 参数和示例：见 [配方卡](../references/effects/action_card.md)

### `mosaic_number` — 作品拼数字 · Mosaic Number

<img src="../assets/previews/fx/mosaic_number.webp" width="480" alt="mosaic_number">

上千张真实缩略图铺满画面、近景开场，计数器边跳边拉远镜头；拉到底后，落在数字字形之外的格子熄灭，字形里的格子留亮，强调色描出数字轮廓，副标题落在下面——数字就是用作品拼出来的。

- 适合：「收录了 300 张示例」「覆盖 18 种风格」「服务过 2.6 万人」这类**数量即证据**的句子，手上又有真实作品图时。
- 时长：5–6 秒（拉远 2.4 秒 + 揭示 + 停留）
- 参数和示例：见 [配方卡](../references/effects/mosaic_number.md)

### `card_fan` — 作品扇面 · Card Fan

<img src="../assets/previews/fx/card_fan.webp" width="480" alt="card_fan">

一叠真实卡片（缩略图、封面、截图）从下面升起，在标题后面扇形展开，带一点 3D 倾斜，每张各自轻轻浮动；中间那张抬起，弹出播放按钮和一圈涟漪。标题和强调色小标签在扇面上方。

- 适合：「看看新做的」「全面升级」「我们的作品」：要一次亮出很多作品又不想做成九宫格时。
- 时长：4.5–5.5 秒
- 参数和示例：见 [配方卡](../references/effects/card_fan.md)

### `seat_swarm` — 一个空位 · Seat Swarm

<img src="../assets/previews/fx/seat_swarm.webp" width="480" alt="seat_swarm">

一排排座位几乎坐满，一个空位亮起虚线圈和标签；彩色小点一波一波从四周涌向它、绕着它转，旁边的计数器按锚点一级级跳（28 → 88 → 174），每跳一下都有回弹。

- 适合：稀缺和需求：「只有 1 个名额，100+ 人申请」「首页只有一个推荐位」「每空出一个位置就被抢走」。
- 时长：4.5–6 秒
- 参数和示例：见 [配方卡](../references/effects/seat_swarm.md)

### `scan_field` — 扫描清除 · Scan Field

<img src="../assets/previews/fx/scan_field.webp" width="480" alt="scan_field">

一块几千个点组成的噪点带，一条带拖尾光的扫描线扫过；它经过的被标记的点闪一下强调色后消失，身后的点明显变稀，旁边的计数器跟着扫描同步上涨；扫描头上可以挂一个标签。

- 适合：「清掉了 / 删掉了 / 过滤掉了」：清理不活跃用户、去重、过滤垃圾、扫掉问题。
- 时长：4.5–5.5 秒
- 参数和示例：见 [配方卡](../references/effects/scan_field.md)

### `dial` — 仪表 / 时钟 · Dial

<img src="../assets/previews/fx/dial.webp" width="480" alt="dial">

gauge：240° 仪表刻度点亮，指针带一点过冲扫到数值，数值弧跟着填满，标签落在下面。clock：24 小时（或 12 / 60）表盘，指针走一圈、圆环跟着填满、中间数到 24h，然后「处理好 ✓」章砸下来。可以先掉下一个图标（收件箱等）并让一张便签落进去；可以配一块从白天变黑夜的天空面板。

- 适合：gauge：兼容性、满意度、风险、完成度这类「程度」。clock：「24 小时内处理」「每天 8 小时」「一小时出片」这类「时长承诺」。
- 时长：4–6 秒
- 参数和示例：见 [配方卡](../references/effects/dial.md)

### `log_scroll` — 日志滚动 · Log Scroll

<img src="../assets/previews/fx/log_scroll.webp" width="480" alt="log_scroll">

终端 / 表格窗口里一行行真实日志往上滚，每行经过读线时闪一下强调色；标题栏角上的计数器跟着走（DAY 02 → 13，或 0 → 89 条），最后弹出一个上升标签（「加速提升中 ↑」）。同一版本的行自动归组（隔组底色、重复的版本号变淡），状态词画成小标签。

- 适合：用「量」证明勤奋或规模：更新记录、修过的 bug、处理过的工单、跑过的实验。
- 时长：5–6 秒
- 参数和示例：见 [配方卡](../references/effects/log_scroll.md)

### `one_to_many` — 一个变一群 · One to Many

<img src="../assets/previews/fx/one_to_many.webp" width="480" alt="one_to_many">

一张主体卡独自居中，旁边一个大大的「1」；然后它缩进网格正中的 2×2 位置，几十个小格（终端、卡片、头像或真实图片）从它向外一圈圈弹出，「1」飞到它的角上数到总数，标题落在网格上，小格一直在干活（进度条在走、对勾落下）。

- 适合：「一个人 + 一群 Agent」「一份内容分发到 40 个平台」「1 个模板生出 18 种风格」这类一对多。
- 时长：5–6 秒
- 参数和示例：见 [配方卡](../references/effects/one_to_many.md)

### `montage` — 卡拍快切

<img src="../assets/previews/fx/montage.webp" width="480" alt="montage">

口播停顿处，一串真实画面（成片、素材、录屏）每一刀落在配乐的节拍上（一拍或半拍）。每段自动挑最好看的那一秒：画面完整、读得清、里面没有转场或硬切，略有动作；每刀开头轻推近一下，顶部一块实色标签（≤ 8 个字），不压字幕。这一段配乐自动推上来。

- 适合：「画面基本都有」「同一条文案，完全不同的样子」——说完一句、停一下，把一批画面啪啪啪秀出来
- 时长：3–8 刀，一刀一拍（约 0.5 秒）或半拍
- 参数和示例：见 [配方卡](../references/effects/montage.md)

### `ui_lift` — 真实组件出框

<img src="../assets/previews/fx/ui_lift.webp" width="480" alt="ui_lift">

真实网页装在浏览器框里，先滚到某个组件，框出来、其余变暗；然后这个组件自己的 2 倍高清截图从页面里「拎」出来，放大到画面中间，页面退到后面虚化；光标再去点它真实的按钮，每个标签都是按钮上原本的字。所有画面都是真实截图，不重画界面。

- 适合：「就是这个按钮」「它的价格表长这样」「首页最上面这一块」——讲产品 / 工具时指着真实界面说
- 时长：4–6 秒（出框约在 1.9 秒，之后每个点击 0.7 秒以上）
- 参数和示例：见 [配方卡](../references/effects/ui_lift.md)

### `blur_focus` — 模糊聚焦 · Blur Focus

<img src="../assets/previews/fx/blur_focus.webp" width="480" alt="blur_focus">

镜头把焦点从远处的灯点拉到字上：灯从细小的亮点化成一片大光斑，变淡、慢慢飘；一句话的每个词从很重的模糊里浮出来，先后顺序打乱，每个词 0.9 秒里从放大、发虚变到清楚、停稳，最后整句同时清晰。

- 适合：开场的一个问题、金句、需要观众停一下的判断句
- 时长：3–4.5 秒
- 必填：`text`
- 全部参数：`text`, `lights`（说明见 [配方卡](../references/effects/blur_focus.md)）
- 注意：词越多，全部清楚得越晚；超过 12 个词的长句换 `mask_up`。

```json
{"scene": "fx", "fx": "blur_focus", "text": "*差别*在判断"}
```

### `reaction` — 反应镜头 · Reaction Beat

<img src="../assets/previews/fx/reaction.webp" width="480" alt="reaction">

一拍不讲道理、只给情绪的画面。`funny`：画面猛地推近定住，速度线闪一下，三个问号接连弹出，一滴汗滑下来，花字歪着砸上来。`heavy`：颜色慢慢褪成灰，镜头缓缓推近，上下黑边合拢一点，一行宋体字浮出来。

- 适合：「等等，这是什么」「大家连起跑都还没统一」；沉重的一句话之后留白
- 时长：`funny` 2–4 秒，`heavy` 3–6 秒
- 必填：无；最好给 `image` 或 `video`
- 全部参数：`mood`, `text`, `text_at`, `image`, `video`, `focus`, `fit`（说明见 [配方卡](../references/effects/reaction.md)）
- 注意：没有图片时只是一片底色加问号，尽量配一张真的图。一条片子里用一两次就够，多了就吵。

```json
{"scene": "fx", "fx": "reaction", "mood": "funny", "image": "shot.jpg", "text": "这也行？"}
```

### `think_loop` — 想一想 · Think Loop

<img src="../assets/previews/fx/think_loop.webp" width="480" alt="think_loop">

一个对话气泡在中间轻轻呼吸，三个点轮流跳动，几个大小不一的问号绕着气泡慢慢转。整个循环在这一拍里正好转完整数圈，放在停顿下面不会突然断掉。

- 适合：主播停下来想一想、抛出一个问题、「为什么偏偏是……」
- 时长：1.5–4 秒
- 必填：无
- 全部参数：`text`, `orbits`, `glyph`（说明见 [配方卡](../references/effects/think_loop.md)）
- 注意：它是停顿时的垫片，不承载信息；超过 4 秒会显得拖。

```json
{"scene": "fx", "fx": "think_loop", "text": "让我想想"}
```

### `pop` — 逐字弹出 · Pop

<img src="../assets/previews/fx/pop.webp" width="480" alt="pop">

标题一个字一个字从 0 弹到略大再缩回原大小，每个字 0.42 秒，字和字只差 1 帧，所以看起来像一串气泡接连冒出来；小字随后淡入。

- 适合：开场、短标题、报出一个名字或地点
- 时长：2–4 秒
- 必填：`text`
- 全部参数：`text`, `sub`（说明见 [配方卡](../references/effects/pop.md)）
- 注意：字多了就看不出「弹」：一般 4–10 个字最好看。

```json
{"scene": "fx", "fx": "pop", "text": "开始了"}
```

### `chapter_breather` — 章节喘息 · Chapter Breather

<img src="../assets/previews/fx/chapter_breather.webp" width="480" alt="chapter_breather">

两章之间歇一口气：上一章的标题打勾、划掉、变暗，它的要点逐条打勾；进度条往前走一格，巨大的章节号从灰色的旧数字翻到强调色的新数字，新一章的大标题从下面升上来。横屏时数字在右侧，竖屏时在最上面。

- 适合：「第一部分讲完了，接下来……」；三章以上的长片
- 时长：2.5–5 秒；短于 2 秒会跳过要点
- 必填：`next`；`n` 和 `total` 按自己的章节数写
- 全部参数：`next`, `done`, `n`, `total`, `recap`（说明见 [配方卡](../references/effects/chapter_breather.md)）
- 注意：整条片子的 `total` 要写成一样，不然进度条的格数会变。

```json
{"scene": "fx", "fx": "chapter_breather", "done": "第一章", "next": "第二章", "n": 2, "total": 3}
```

### `line_csv` — 表格画折线 · CSV Line

<img src="../assets/previews/fx/line_csv.webp" width="480" alt="line_csv">

直接读一张表格画出折线：线带着发光的端点从左往右走，端点上的数值边走边变，经过的点依次弹出，线下面填色，最后一个数放大落定。

- 适合：手上有一张表，想讲「这些年怎么变的」
- 时长：3–5 秒
- 必填：`csv`，加上 `x` 和 `y` 的列名
- 全部参数：`csv`, `x`, `y`, `unit`, `dec`, `title`, `note`, `limit`, `scale`（说明见 [配方卡](../references/effects/line_csv.md)）
- 注意：横轴按行等距摆，不看年份差多少：年份间隔不一样的表，先整理成等间隔再画。数值轴从 0 开始，变化很小的数据会显得很平。

```json
{"scene": "fx", "fx": "line_csv", "csv": "sales.csv", "x": "年份", "y": "销量", "unit": "万"}
```

### `loading` — 等待加载 · Loading

<img src="../assets/previews/fx/loading.webp" width="480" alt="loading">

一张进度卡把等待的过程演出来：进度条先快走到 38%，顿一下，到 71%，再顿一下，冲到 100%；百分比跟着数，每一步依次变亮、打勾，最后右上角弹出完成标签并停住。

- 适合：「AI 正在生成」「渲染要等一会儿」；也能拿来演一段路程、一个过程
- 时长：2–6 秒（整个过程按这一拍的长度伸缩）
- 必填：无；`label` 不写就是「正在生成」
- 全部参数：`label`, `steps`, `done`, `style`（说明见 [配方卡](../references/effects/loading.md)）
- 注意：它是示意，不是真的进度：不要拿它报真实的百分比。

```json
{"scene": "fx", "fx": "loading", "label": "AI 正在生成", "steps": ["读取文案", "拆分镜", "出画面"]}
```

### `slice_text` — 斜切分割 · Slice Text

<img src="../assets/previews/fx/slice_text.webp" width="480" alt="slice_text">

一行大字被一条斜线切成上下两半：上半从左边、下半从右边冲进来合成完整的字，0.9 秒时两半再错开一下、弹回去。

- 适合：打破纪录的数字、反转、「一分为二」
- 时长：2–4.5 秒
- 必填：`text`
- 全部参数：`text`（说明见 [配方卡](../references/effects/slice_text.md)）
- 注意：切线穿过字的中间，合上之前读不出来，不要在 0.5 秒内就切走。

```json
{"scene": "fx", "fx": "slice_text", "text": "1:59:30"}
```

### `dual` — 横竖双屏 · Two Screens

<img src="../assets/previews/fx/dual.webp" width="480" alt="dual">

一块横屏和一台竖屏手机从两边滑进来，带一点转动，停下时并排放着同一条内容的两种画幅，各自标着 16:9 和 9:16。

- 适合：「横屏竖屏各出一版」「同一条内容发两个平台」；手机和电脑上的同一个产品
- 时长：2.5–4 秒
- 必填：`img_h` 和 `img_v` 至少给一个
- 全部参数：`img_h`, `img_v`, `focus`, `text`（说明见 [配方卡](../references/effects/dual.md)）
- 注意：只给一张图也能用，但横图会在手机里被裁掉两边，最好各给一张。

```json
{"scene": "fx", "fx": "dual", "img_h": "wide.jpg", "img_v": "tall.jpg"}
```

### `tap_press` — 点按换数 · Tap Press

<img src="../assets/previews/fx/tap_press.webp" width="480" alt="tap_press">

指针从右下角走过来（横向和纵向用不同的缓动，路线有一点弧度），按下带名字的按钮：按钮被压到 0.97（snap 弹簧）、松开时回弹（soft 弹簧），按下的地方散开一圈波纹。上面卡片里的数字**就在原地**变：两个都是数字时从旧值滚到新值，落定时轻轻弹一下；是文字时旧的从同一个框里往上退出，新的从下面升上来。按钮变成「完成」状态（打勾 + `done` 文字），备注从按钮下面冒出来（横屏在右栏滑进来）。

- 适合：「按一下，1419 帧渲染完成」「点提交，状态变成已通过」「领完券，余额从 0 变成 12 元」
- 时长：3–6 秒
- 必填：`label`（按钮上的字）、`after`（按完的数或状态）；数字要滚动就再写 `before`
- 全部参数：`label`, `after`, `before`, `caption`, `done`, `note`, `title`, `at`, `history`, `stats`（说明见 [配方卡](../references/effects/tap_press.md)）
- 注意：`before` 和 `after` 一个是数字一个是文字时按文字处理（翻牌，不滚动）。数字很长（9,876,543 这种）会低于 200 px 下限并警告，写成「987 万」更好。

```json
{"scene": "fx", "fx": "tap_press", "label": "开始渲染", "before": "0", "after": "1,419"}
```

### `sheet_rise` — 行展开成面板 · Sheet Rise

<img src="../assets/previews/fx/sheet_rise.webp" width="480" alt="sheet_rise">

一个列表。指针按下其中一行，**这一行本身**长成一块从下往上占满下半屏的面板（共享元素：它的名字一路飞上去变成面板标题，不是淡出淡入），后面的页面压暗。面板里的 2–5 行从标题下面依次落下来；指针再按其中一行，高亮从按下的那一点向两边铺开。

- 适合：「点开一条示例，看它的设置」「点进这一单，运费占了一半」
- 时长：4–7 秒
- 必填：`rows`（2–6 行）、`sheet.lines`（面板里 2–5 行）
- 全部参数：`rows`, `pick`, `sheet.lines`, `sheet.title`, `sheet.highlight`, `note`, `title`, `at`, `more`, `sheet.more`（说明见 [配方卡](../references/effects/sheet_rise.md)）
- 注意：面板标题和行名不一样时没有「飞过去」那一段。高亮的那一行会在指针按下后才亮，`sheet.lines` 里那一行的 `at` 可以对到口播。

```json
{"scene": "fx", "fx": "sheet_rise", "rows": ["第 1 单|¥128", "第 2 单|¥46", "第 3 单|¥89"], "pick": 2, "sheet": {"lines": ["商品|¥22", "运费|¥24"], "highlight": 2}}
```

### `list_insert` — 插入排行 · List Insert

<img src="../assets/previews/fx/list_insert.webp" width="480" alt="list_insert">

一个排好名次的列表。指针按右上角的「+」，新的一行**从这个按钮里长出来**（圆按钮的大小和位置一路变成整行），落到它真正的名次上；下面的行依次让开（前一行先动，后面的晚 40 ms），名次数字跟着翻一格。写了 `leave` 时，那一行随后往右退出（比进场快，加速离开），空位合上，名次再数一遍。标题下的「共 N 个」（横屏是右栏的大数字）跟着每次变化滚动。

- 适合：「新文件排进第五」「这个月新上榜一家，老三掉出去了」
- 时长：4–7 秒
- 必填：`items`（2–6 行，按名次排好）、`new`（`label` + `value`；值不是数字时再写 `rank`）
- 全部参数：`items`, `new`, `leave`, `count_unit`, `title`, `note`, `at`, `leave_at`, `more`（说明见 [配方卡](../references/effects/list_insert.md)）
- 注意：只有所有 `value` 都是数字时才按值排名；有文字值时请写 `new.rank`。

```json
{"scene": "fx", "fx": "list_insert", "items": ["小林|920", "小陈|860", "小周|790"], "new": {"label": "小吴", "value": "880"}}
```

### `toggle_flow` — 开关连锁 · Toggle Flow

<img src="../assets/previews/fx/toggle_flow.webp" width="480" alt="toggle_flow">

一个设置页。指针依次按下 2–4 个开关：开关先被压一下，圆钮用 snap 弹簧滑到另一头，轨道填上强调色；每个开关旁边的「后果」（`+6 个`、`+¥30/月`）跟着翻成新状态（关掉时变灰），最下面的合计（横屏在右栏）滚到新的总数，落定时弹一下。

- 适合：「每多开一组，多 6 个效果」「三个会员一起开，一个月 98 元」「关掉自动续费，一年省 240」
- 时长：4–7 秒
- 必填：`switches`（2–4 个，每个 `label` + `add`）
- 全部参数：`switches`, `flips`, `base`, `prefix`, `suffix`, `total_label`, `title`, `note`, `history`, `stats`（说明见 [配方卡](../references/effects/toggle_flow.md)）
- 注意：合计 = `base` + 打开的 `add` 之和，是算出来的，不要另写。每次翻开关都要 0.75 秒左右，4 秒的拍子最多翻 3–4 次。

```json
{"scene": "fx", "fx": "toggle_flow", "base": 0, "prefix": "¥", "suffix": "/月", "switches": [{"label": "音乐会员", "add": 15}, {"label": "视频会员", "add": 25}, {"label": "网盘会员", "add": 30}]}
```

### `card_expand` — 卡片展开 · Card Expand

<img src="../assets/previews/fx/card_expand.webp" width="480" alt="card_expand">

一格卡片墙。指针按下一张卡，**同一张卡**一镜到底长成整页详情：卡面变大铺满屏、圆角收成直角，它的图片变成顶上的大图，名字和数字各自飞到新位置并放大（数字 ≥ 200 px），没有任何交叉淡化；别的卡按离它的远近依次退场（缩到 0.96、淡出）。落定后详情行从数字下面升上来，左上角出现返回键。写了 `back: true` 时，最后 1.5 秒指针按返回，一切原路收回卡片墙。

- 适合：「reel 风格的强调色是 #ff5a1f」「点开这款，月销 3 万」
- 时长：4–7 秒（收回再加 1.5 秒）
- 必填：`cards`（2–6 张，`名字|值`）
- 全部参数：`cards`, `pick`, `detail.lines`, `detail.note`, `back`, `title`, `at`, `more`, `detail.more`（说明见 [配方卡](../references/effects/card_expand.md)）
- 注意：颜色代码（#ff5a1f）、编号这类不是数量，不会被当成数字滚动。详情行太多会被省略（竖屏约 2–3 行）。

```json
{"scene": "fx", "fx": "card_expand", "cards": ["保温杯|3 万件", "雨伞|8 千件", "台灯|5 千件"], "pick": 1, "detail": {"lines": ["价格|¥59", "评分|4.9"]}}
```

### `swipe_deck` — 左右滑卡 · Swipe Deck

<img src="../assets/previews/fx/swipe_deck.webp" width="480" alt="swipe_deck">

一叠卡片（最多看得到三层）。指针按住最上面那张往左或往右拖，卡片跟着倾斜，那一边的印章显出来；松手后它沿着同方向加速飞出画面，下面一张用 soft 弹簧顶上来。上方两个计数各自 +1 并弹一下。最后一张飞走后，卡堆的位置落下真实的结果「2 : 4」（≥ 200 px）。

- 适合：「六条示例，竖屏 2 条，横屏 4 条」「十个选题，留下 3 个」
- 时长：每张 ≥ 0.9 秒：6 张约 7.5 秒
- 必填：`cards`（3–10 张，每张 `text` + `side`：left / right）
- 全部参数：`cards`, `left_label`, `right_label`, `result`, `title`（说明见 [配方卡](../references/effects/swipe_deck.md)）
- 注意：每张少于 0.9 秒就看不清字：张数 × 0.9 + 2 秒是最短时长（10 张约 11 秒）。

```json
{"scene": "fx", "fx": "swipe_deck", "left_label": "不做", "right_label": "留下", "cards": [{"text": "写读后感", "side": "left"}, {"text": "拆解一家公司", "side": "right"}, {"text": "日常流水账", "side": "left"}, {"text": "算一笔真账", "side": "right"}]}
```

### `type_search` — 边打边筛 · Type Search

<img src="../assets/previews/fx/type_search.webp" width="480" alt="type_search">

指针按下搜索框（框亮起强调色描边、出现光标），字一个一个打进去；每多一个字，结果列表**当场**筛一次：不再匹配的行缩一下退出，剩下的行用 soft 弹簧合上，「N 条结果」（横屏右栏的大数字）跟着滚。最后剩下的那一行被指针按下，高亮从按下的地方铺开。

- 适合：「搜 fx5_p，只剩 physics 一条」「输入城市名，十家店只剩一家」
- 时长：4–6 秒
- 必填：`query`、`items`（3–10 条，至少一条包含 query）
- 全部参数：`query`, `items`, `pick`, `placeholder`, `count_unit`, `title`, `note`（说明见 [配方卡](../references/effects/type_search.md)）
- 注意：筛选是「包含」匹配（不分大小写）。打完还剩好几条时就按 `pick` 那一条；一条都不剩会报错。

```json
{"scene": "fx", "fx": "type_search", "query": "成都", "items": ["成都 · 春熙路店", "上海 · 静安店", "北京 · 国贸店", "广州 · 天河店"]}
```

### `drag_reorder` — 拖动排序 · Drag Reorder

<img src="../assets/previews/fx/drag_reorder.webp" width="480" alt="drag_reorder">

指针按住一行（按下反馈之后停一下），这一行被提起来：放大到 1.04（bounce 弹簧）、投下很深的影子、浮在别的行上面。指针拖着它走到新名次，中间的行在它经过时依次让开；松手时 snap 落下、影子收起，所有变了的名次数字依次翻一格重新数。

- 适合：「渲染要排在小样后面」「把这条需求拖到第一」
- 时长：3.5–6 秒
- 必填：`items`（3–7 行）；拖哪行写 `from`、拖到第几写 `to`
- 全部参数：`items`, `from`, `to`, `title`, `note`, `at`, `more`（说明见 [配方卡](../references/effects/drag_reorder.md)）
- 注意：一次只拖一行；要换好几行请分几拍。

```json
{"scene": "fx", "fx": "drag_reorder", "items": ["改首页", "修登录", "写文档", "退款出错"], "from": 4, "to": 1}
```

### `notif_stack` — 通知堆叠 · Notif Stack

<img src="../assets/previews/fx/notif_stack.webp" width="480" alt="notif_stack">

一块锁屏。通知从屏幕顶边一条一条掉下来（heavy 弹簧，有分量），每条对准它在口播里被说到的那一刻；新的一条占最上面的位置，旧的往下挤；超过三条时最老的缩小、变淡，塞到第三条后面叠成一摞。顶上的角标数字跟着每一条往上滚（最后停在 `badge.value`），每次弹一下。

- 适合：「十天里发了五个版本」「一晚上收到 37 条催单」
- 时长：3.5–7 秒
- 必填：`items`（2–8 条，每条 `app` + `text`）
- 全部参数：`items`, `badge.value`, `badge.label`, `title`, `more`（说明见 [配方卡](../references/effects/notif_stack.md)）
- 注意：通知正文只有一行，太长会省略号截断。

```json
{"scene": "fx", "fx": "notif_stack", "items": [{"app": "订单", "text": "请尽快发货"}, {"app": "订单", "text": "什么时候到？"}, {"app": "售后", "text": "申请退款"}], "badge": {"value": 37, "label": "条催单"}}
```

### `step_form` — 分步表单 · Step Form

<img src="../assets/previews/fx/step_form.webp" width="480" alt="step_form">

一个 3–5 步的流程。顶上是进度条和步骤点；每一步的输入框亮起、字一个一个填进去、右边弹出对勾，指针按下按钮，进度线前进到下一个点（点被填满并弹一下），旧的一步往左退、新的一步从右边进来（同一个方向）。最后一步按钮换成提交的字；按下后结果从按钮的位置升上来：成功（强调色对勾）或失败（警示色叉号）、一句结果、主数字（≥ 200 px，数字会从 0 滚上去）。

- 适合：「选风格、画幅、配音，出一条 37 秒的片子」「填三项，开户失败：余额不足」
- 时长：4–8 秒（每步约 1–1.5 秒）
- 必填：`steps`（2–5 步，`标签|内容`）、`result`（`status` + `text` + `value`）
- 全部参数：`steps`, `result`, `next`, `submit`, `title`, `history`, `stats`（说明见 [配方卡](../references/effects/step_form.md)）
- 注意：每一步的内容会被截成一行。失败状态用风格的警示色（`--k-alert`）。

```json
{"scene": "fx", "fx": "step_form", "steps": ["姓名|王小明", "账户类型|个人", "首存金额|¥10"], "result": {"status": "failed", "text": "开户失败", "value": "余额不足"}}
```

### `pull_refresh` — 下拉刷新 · Pull Refresh

<img src="../assets/previews/fx/pull_refresh.webp" width="480" alt="pull_refresh">

指针按住列表往下拉，列表带着阻力跟下来（只走手指距离的 60%），空出来的地方转起加载圈。松手时列表用 heavy 弹簧弹回去，变了的值翻成新数据，每个变了的格子**闪一次**再静下来；`updated` 的小标签从加载圈的位置落下。竖屏最下面有一张主数字卡（默认最后一行），数字从旧值滚到新值。

- 适合：「刷新到 0.22，243 个动效」「下拉一刷，排名全变了」
- 时长：5–7 秒（拉 1.25 秒 + 读新值 ≥ 1.5 秒）
- 必填：`rows`（2–6 行，每行 `label` + `before` + `after`）
- 全部参数：`rows`, `key`, `updated`, `title`, `note`, `at`, `more`（说明见 [配方卡](../references/effects/pull_refresh.md)）
- 注意：拍子 ≥ 5 秒时拉 1.25 秒；短于 5 秒时拉得快，显得急。

```json
{"scene": "fx", "fx": "pull_refresh", "rows": [{"label": "第一名", "before": "小林", "after": "小吴"}, {"label": "第二名", "before": "小陈", "after": "小林"}]}
```

### `cursor_tour` — 指认界面 · Cursor Tour

<img src="../assets/previews/fx/cursor_tour.webp" width="480" alt="cursor_tour">

一屏界面（自己画的数据块，或你给的一张截图）。指针依次走到 2–4 处，每到一处：一圈强调色的框（截图里是圆圈）从稍大收到刚好框住它，带编号的标签从框角弹出来**并且一直留着**；前一处的框变淡但标签不走。最后一处之后，整屏是一张标好号的地图（横屏右栏同时列出 1、2、3 的说明）。

- 适合：「配方卡、转场、音效，各在一处」「左上角看余额，中间看账单，右下角是客服」
- 时长：3.5–6 秒
- 必填：`spots`（2–4 处）；再给 `blocks`（2–4 块）或 `image`（真实截图）
- 全部参数：`spots`, `blocks`, `image`, `title`, `more`（说明见 [配方卡](../references/effects/cursor_tour.md)）
- 注意：截图模式下框是固定大小的圆（竖屏 170 px），要框住大的区域请用 `blocks`。

```json
{"scene": "fx", "fx": "cursor_tour", "blocks": ["余额|¥1,280", "账单|12 笔", "客服|在线"], "spots": [{"label": "看余额", "block": 1}, {"label": "看账单", "block": 2}, {"label": "找客服", "block": 3}]}
```

### `vertigo` — 滑动变焦

<img src="../assets/previews/fx/vertigo.webp" width="480" alt="vertigo">

经典的「滑动变焦」。主体（一块半透明的大卡片：一个大数字 + 一句话，或一张抠像 / 照片）站在画面中间，**大小一直不变**；镜头一边往前推、一边把视角拉广（`dir: "in"`），身后的世界被拉远、拉长——竖屏是一条两边全是窗格的街道和远处的高楼，横屏是一排柱廊和地面网格。远近的线条一起「甩」开，背景随着变形越来越虚（2–4 px 景深模糊），四周压暗。推镜先慢后快，快到顶的一刻带着一点重量短促地刹住，变形停在那里 0.5 秒；落定时一行小字从左往右擦出来，一道光从卡片上扫过，空中的浮尘越飘越快，镜头继续慢慢往前漂，最后两秒也一直在动。`dir: "out"` 反过来：视角收窄，背景往主体身上压过来。

- 适合：「那一刻他突然意识到，周围的一切都变了」「回头一看，仓库里已经有 243 个效果」——一个认知被突然改写的瞬间
- 时长：5–6 秒（变焦本身 1.8–2.4 秒）
- 必填：`subject`（一句话或一张图）
- 全部参数：`subject`, `value`, `unit`, `label`, `dir`, `strength`, `dur`, `bg`, `title`, `at`（说明见 [配方卡](../references/effects/vertigo.md)）
- 注意：主体卡片挡住了画面中间（消失点就在它后面），变形主要靠卡片上下露出的街道和透过半透明卡片的线条来读。和其它重镜头效果（`fly_through` 等）不要连着两拍用。

```json
{"scene": "fx", "fx": "vertigo", "subject": "周围的一切|都变了"}
```

### `orbit_select` — 环绕选中

<img src="../assets/previews/fx/orbit_select.webp" width="480" alt="orbit_select">

5–9 张卡片在一条倾斜的椭圆轨道上绕着中间的数字（或一两个字）转。卡片始终直立、不自转，越靠后越小（0.7–1.0 倍）、越虚（0–3 px）、越淡；转到中间物体后面的卡片**真的从它背后经过**（过中线时前后顺序交换），前半圈的轨道线画在中间物体前面、后半圈画在它后面。轨道先转起来、再慢慢减速，正好让被选中的那张在口播说到它时停在正前方；它往镜头方向抬起 6%、地上的影子收紧变实、加一圈强调色描边，其余的降到 40% 不透明度，继续慢慢转。

- 适合：「这么多赛道里，真正适合普通人的只有这一个」「26 种风格里，默认的是动效库」——一圈选项里挑出一个
- 时长：5–6 秒（落定前至少 2 秒）
- 必填：`items`（5–9 张）、`center`（中间的数或一两个字）
- 全部参数：`items`, `pick`, `center`, `unit`, `label`, `turns`, `title`, `at`（说明见 [配方卡](../references/effects/orbit_select.md)）
- 注意：中间的数字很长（如 123,456,789）时会缩到 200 px 以下。被选中之外的卡片落定后是淡的，别把要观众读的信息只放在它们身上。

```json
{"scene": "fx", "fx": "orbit_select", "items": ["写作", "剪辑", "带货", "课程", "咨询"], "pick": 2, "center": "5", "unit": "条赛道"}
```

### `spiral_gather` — 旋涡收集

<img src="../assets/previews/fx/spiral_gather.webp" width="480" alt="spiral_gather">

12–30 张小图（或词）一开始散在一条阿基米德螺线的外圈上慢慢绕，然后一张接一张往里旋，越靠近中心转得越快、越小，每张身后拖着 8 帧长的强调色拖尾。小图沿着螺线的切线方向转身，但在路程的最后 15% 摆正。小图不会消失：路程的后半段它们从螺线上拐出去，落进主卡后面和下面的一片扇形卡堆（竖屏一直铺到底边，横屏围成一圈）；最后一张落在中心时是方正的，直接长成主卡（2% 回弹），所有拖尾在同一刻一起消失。拖尾越靠近中心越细越淡，不会结成一张网。落定后主卡缓慢地往前推一点，画面不冻住。

- 适合：「几百条信息，最后汇成一个判断」「25 张风格封面，最后汇成一张首图」——很多东西收拢成一个结论
- 时长：5–6 秒（收集本身约 2.2 秒）
- 必填：`labels` 或 `images`（至少 3 个）、`hero`（最后那句话或那张图）
- 全部参数：`images`, `labels`, `count`, `hero`, `turns`, `dur`, `title`, `at`（说明见 [配方卡](../references/effects/spiral_gather.md)）
- 注意：小图太多（30 张）又全是图片时，中心附近会很挤，这是故意的「漩涡」感；要读的内容只放在主卡上。

```json
{"scene": "fx", "fx": "spiral_gather", "labels": ["新闻", "财报", "评论", "访谈", "数据", "论文"], "hero": "一个判断"}
```

### `curve_conveyor` — 弹性画带

<img src="../assets/previews/fx/curve_conveyor.webp" width="480" alt="curve_conveyor">

一排作品像胶片一样走在一条绷紧的弯曲带子上（带子两边有齿孔，随着胶片前进一起走）。卡片**按弧长等距**排在曲线上并转到切线方向，所以在弯道上会明显挤在一起——这种挤压就是「绷紧」的感觉；整条带子的平面向远处倾斜，远处的卡片更虚。1.4 秒里曲线慢慢拉直、镜头摆正，胶片同时往前滑 1.5 张，到直的那一刻冲过头 3% 再弹回来，中间那张亮起来（强调色描边、放大 6%），其余的变淡。之后胶片继续带着惯性极慢地往前蹭。

- 适合：「一路弯弯绕绕，最后其实是一条直线」「八个关卡，中间最要紧的是静帧板」——一串步骤或作品，最后点出其中一个
- 时长：5–6 秒（拉直前至少 1 秒在弯道上）
- 必填：`items`（4–12 项）
- 全部参数：`items`, `curve`, `hl`, `title`, `at`（说明见 [配方卡](../references/effects/curve_conveyor.md)）
- 注意：竖屏上只有 3–4 张卡片完整落在能放字的区域里，所以最重要的那项要用 `hl` 点出来。第一帧胶片就已经铺到画面下部（送进来的距离会自动截短），不会出现下半屏空着的开头。

```json
{"scene": "fx", "fx": "curve_conveyor", "items": ["选题", "写稿", "录音", "剪辑", "发布"], "hl": 2}
```

### `ring_to_path` — 散点成序

<img src="../assets/previews/fx/ring_to_path.webp" width="480" alt="ring_to_path">

几张卡片一开始乱放在画面里（各自歪 ±12°，轻轻浮动），然后沿着各自的弧线飞进一个圆环上等距的位置（排在环上的顺序就是最终顺序），歪着的摆正。停一下之后，圆环在顶上断开，**像一条链子一样展开**——曲率一点点变小，最后放平成一列（竖屏）或一道缓弧（横屏），卡片同时长成完整大小。落定的那一刻，序号从 1 到 N 依次弹出，每个间隔 40 毫秒。每张卡从头到尾只走一条连续的路径，不换位、不瞬移。竖屏超过 6 项时，镜头沿着列表慢慢往下移。

- 适合：「乱七八糟的十件事，排个序，就清楚了」「六个效果文件，按行数排个序」——把一堆东西排出顺序
- 时长：5–7 秒（落定前至少 2.2 秒）
- 必填：`items`（4–12 项）；要重新排就写 `order`
- 全部参数：`items`, `order`, `final`, `title`, `at`（说明见 [配方卡](../references/effects/ring_to_path.md)）
- 注意：竖屏列表在圆环上时卡片只显示序号位和名字（字约 42 px，数值在展开时才淡入），超过 8 项时环上的字会缩到约 30 px；横屏弧线在环上时字约 33 px。名字太长时先缩到 48 px，再在词的边界截断、只加一个省略号。

```json
{"scene": "fx", "fx": "ring_to_path", "items": ["剪辑", "选题", "发布", "写稿"], "order": [2, 4, 1, 3]}
```

### `squeeze_strips` — 压缩展开

<img src="../assets/previews/fx/squeeze_strips.webp" width="480" alt="squeeze_strips">

4–6 块面板并排（竖屏上下叠），当前的那块是宽的，其余压成细条——细条上仍然有大号序号和书脊一样的竖排标题，观众始终知道后面还有什么。选中项移动时，各块宽度在 0.5 秒里流动过去；新展开那块的图片**是被它的边框揭开的**（图片本身保持完整大小、居中不动，不跟着拉伸），然后从 1.06 倍轻轻落到 1 倍；横屏上它的标题从书脊上的竖排转成横排、放大，展开后再淡入一行说明。整个画面背后铺着当前图片的大面积模糊版，换图时跟着换。

- 适合：「四种方法，我们一个一个展开说」「这四种浅色风格，分别适合什么」——并列的几项，逐个讲
- 时长：每项 1.2–2 秒，4 项约 6–8 秒
- 必填：`items`（4–6 块，每块 `title`，可加 `image` `sub`）
- 全部参数：`items`, `seq`, `hold`, `title`（说明见 [配方卡](../references/effects/squeeze_strips.md)）
- 注意：细条只露出图片中间的一条，图片主体最好在中间。图片本身字很多时，细条上的序号会压在图里的字上（有投影衬着，仍读得清）。

```json
{"scene": "fx", "fx": "squeeze_strips", "items": [{"title": "自己拍", "sub": "成本最低"}, {"title": "找素材", "sub": "速度最快"}, {"title": "做图表", "sub": "说得最清楚"}, {"title": "录屏", "sub": "最直接"}]}
```

### `wind_poster` — 柔性海报 · Wind Poster

<img src="../assets/previews/fx/wind_poster.webp" width="480" alt="wind_poster">

一张海报（照片 + 大标题）被切成一条条，像纸在风里一样起伏：一道行进的正弦波让每一条横向摆动、轻微转动（±4°）、按坡度被压扁和明暗变化，每一条在右下方投一块软阴影，阴影比纸慢 3 帧——这点滞后就是纸的重量感。摆幅按指数衰减（`settle` 秒），在口播关键词那一刻正好拉平，海报 1 帧内从 1.004 弹回 1（绷紧），同时一道光扫过纸面。之后画面慢推，不会冻住。

- 适合：风口 / 热点 / 「来得快去得也快」「风停了，留下来的才是你的」，也适合任何「海报感」的开场：日期 + 事件
- 时长：4–7 秒（至少 2.5 秒）
- 必填：`text` 或 `image`（至少一个）
- 全部参数：`image`, `media`, `text`, `sub`, `kicker`, `hl`, `slices`, `amp`, `settle`, `at`（说明见 [配方卡](../references/effects/wind_poster.md)）
- 注意：起伏时字会被切开错位，这是故意的；要让观众读字，就把 `at` 放在说出标题的那个词上。字画在画布里，布局检查量不到。

```json
{"scene": "fx", "fx": "wind_poster", "text": "风停了|才看得清", "kicker": "2015 — 2025"}
```

### `reeded_glass` — 条纹玻璃 · Reeded Glass

<img src="../assets/previews/fx/reeded_glass.webp" width="480" alt="reeded_glass">

标题或照片隔着一块竖条纹玻璃（长虹玻璃）：每一根玻璃条像一根小圆柱透镜，把后面一段更宽的画面挤进自己这一条里，所以字和图被切成一条条、错开、重复。画面不是模糊加渐变——每一列像素都按它所在那根玻璃条的弧度去取后面的画面，每根条上浅下深、左边一道 1 px 亮边、带一点点不同的色调，玻璃感来自这层明暗。开场 0.6 秒里各条轻微错位；然后一块清透的「窗口」扫过来（横屏从左到右，竖屏从上往下，停在标题上），窗口里的东西是完整的；口播说到关键词时窗口一下撑满全画面，每根玻璃条的边闪一帧高光后淡掉，画面恢复完整。之后画面继续慢推、一道淡光扫过，不会冻住。

- 适合：真相 / 结论 / 「其实一直都在」——先让观众隔着东西看，再一下看清：「真相一直在那儿，只是你隔着一层玻璃在看」
- 时长：4–7 秒（至少 3 秒）
- 必填：`text` 或 `image`（至少一个）
- 全部参数：`text`, `image`, `media`, `sub`, `hl`, `strips`, `offset`, `window`, `power`, `dir`, `at`（说明见 [配方卡](../references/effects/reeded_glass.md)）
- 注意：字是画进画布里的（这样才会被玻璃折射），所以布局检查量不到它；字数超过 30 会直接报错。纯色、没有细节的图看不出折射。窗口停在标题上，标题太靠下时窗口也会停得很低。

```json
{"scene": "fx", "fx": "reeded_glass", "text": "真相一直|在那儿", "hl": "真相"}
```

### `lenticular` — 光栅双面 · Lenticular

<img src="../assets/previews/fx/lenticular.webp" width="480" alt="lenticular">

两张画面（照片或一句话的卡片）交错切成细条，像小时候的光栅卡。一道「倾斜波」扫过画面（0.9 秒，正好在口播关键词那一刻扫完）：每一条像一根三棱镜一样转动——A 面越转越侧、被压扁变暗，B 面同时打开、变亮，转轴处有一道细亮线；波前带一条很淡的彩虹反光（色相 ±20°、8%），真实光栅卡就是这样。扫之前和之后画面像拿在手里一样轻微晃动，偶尔露出另一面的细线，不会冻住。`back: true` 时落定 0.4 秒后再往回转一半逗一下。

- 适合：「同一件事，换个角度答案完全相反」「你以为是 A，其实是 B」「这张照片里的人是谁？」
- 时长：4–7 秒（至少 2.5 秒）
- 必填：`a`、`b`（各是一句话、一张图，或 `text` + `image`）
- 全部参数：`a`, `b`, `strip`, `dir`, `back`, `at`（说明见 [配方卡](../references/effects/lenticular.md)）
- 注意：两面字的位置相同，字数差太多时翻转瞬间会叠在一起不好读——两面尽量同样长短。字画在画布里，布局检查量不到。

```json
{"scene": "fx", "fx": "lenticular", "a": "你以为是运气", "b": "其实是概率"}
```

### `moire_lens` — 摩尔纹透镜 · Moiré Lens

<img src="../assets/previews/fx/moire_lens.webp" width="480" alt="moire_lens">

两层细线互相叠着，慢慢「呼吸」出摩尔纹；第二层转了几度、每秒再转 0.2°。关键词（或数字）**藏在第一层的相位里**——字形里的线错开半个间距，所以平时只能看到干涉纹里一个很淡的字影。一块透镜沿 S 形路线滑进来（横屏 1.6 秒、竖屏 2.2 秒，在口播关键词那一刻停下），透镜里一切放大 1.8 倍、第二层的旋转被抵消，两层线对齐，藏着的字就被「解码」出来；停下时镜框亮一下，字从 0.6 清晰到 1。线是同一种墨色 30–45% 透明度，压在带色的底上（纯黑白在压缩后会频闪）；镜框是 2 px 亮线 + 内阴影。

- 适合：「数据看久了全是噪声，放大一个地方规律就出来了」「答案藏在细节里」——一个藏起来的数字 / 词
- 时长：4.5–7 秒（至少 3 秒）
- 必填：`text`（≤ 6 个字符）
- 全部参数：`text`, `title`, `label`, `pitch`, `angle`, `lens`, `path`, `at`（说明见 [配方卡](../references/effects/moire_lens.md)）
- 注意：线太细、太密的画面在平台二次压缩后会糊，`pitch` 不要小于 5。透镜停的位置是固定的（画面中部偏下 / 偏右），字太长会缩小。

```json
{"scene": "fx", "fx": "moire_lens", "text": "7.8%", "title": "噪声里藏着的数字"}
```

### `photo_ripple` — 照片涟漪 · Photo Ripple

<img src="../assets/previews/fx/photo_ripple.webp" width="480" alt="photo_ripple">

口播说到关键词时，一滴水落在照片上（0.12 秒），2–4 圈涟漪荡开（半径从 0 到对角线的 80%，1.4 秒，先快后慢）。这是逐像素的折射：每个像素沿半径方向被这一圈水面高度的坡度推开，所以照片在水环下面真的被扭弯；每一圈前缘有一道细高光、后缘暗一点（都来自同一个坡度），离得越远、时间越久越弱。最后一圈扫过关键人物 / 物体时，它亮 6% 停 0.5 秒，数字和说明同时落下。之后照片慢推，不会冻住。

- 适合：「一个小决定，影响一圈一圈往外扩」「消息传开了」「从这个人开始」——一张照片里有一个关键人物或物体
- 时长：4.5–7 秒（落点后至少 2.2 秒）
- 必填：`image`；落点写 `x` `y`（照片上的 0–1 比例）
- 全部参数：`image`, `media`, `x`, `y`, `subject`, `focus`, `rings`, `strength`, `value`, `unit`, `label`, `title`, `at`（说明见 [配方卡](../references/effects/photo_ripple.md)）
- 注意：逐像素计算比普通效果慢一些（每帧几十毫秒），但能正常渲染。纯色或很暗的照片看不出折射；数字超过 6 位会缩到 150–200 px。

```json
{"scene": "fx", "fx": "photo_ripple", "image": "assets/photo.jpg", "x": 0.5, "y": 0.35, "value": "3", "unit": "个人"}
```

### `silver_ribbon` — 流银缎带 · Silver Ribbon

<img src="../assets/previews/fx/silver_ribbon.webp" width="480" alt="silver_ribbon">

一条很粗的液态金属缎带绕着这句话盘旋进来（0–1 秒，一边绕一边扭转，扭到背面时变暗），收成一个闭合的椭圆（1–1.4 秒）；口播说到关键词时，椭圆在 12 点钟方向断开，一道闪光，两半向两边滑开，变成一对括号把关键词框住，之后括号轻轻呼吸、画面慢推。缎带的金属感不是贴图：横截面是五段明暗相间的镜面渐变，亮度随缎带的走向对着一盏灯变化，明暗条纹沿着缎带以和缎带本身不同的速度滑动——所以看起来是反射，不是颜料。竖屏下面是一块亮面地板，倒映着缎带。

- 适合：「所有的线索，最后都绕回到这一个词上」「说到底就是一个字：钱」——一句话里有一个最重要的词
- 时长：4–6 秒（至少 2.5 秒）
- 必填：`text`（≤ 24 字）；关键词写 `hl`
- 全部参数：`text`, `hl`, `tone`, `at`（说明见 [配方卡](../references/effects/silver_ribbon.md)）
- 注意：关键词夹在一行中间时，左右会多出约半个字的空隙放括号，这是故意的。字太多时缎带离字很近，尽量 ≤ 15 个字。

```json
{"scene": "fx", "fx": "silver_ribbon", "text": "说到底就是一个字：钱", "hl": "钱"}
```

### `orb_tunnel` — 光球穿层 · Orb Tunnel

<img src="../assets/previews/fx/orb_tunnel.webp" width="480" alt="orb_tunnel">

黑暗里一个光点（第一帧就已经有淡淡的一圈圈轮廓），绽开成 6–10 层套在一起的发光轮廓——细细的渐变描边带一点光晕，每层有一个缺口和几颗小珠，所以能看出它们在交替反向地慢慢转。然后一颗明亮的小光球（画面里唯一清晰、快速的东西）领着镜头一层一层穿过去，越往里层与层之间越密。落定那一刻最后一层像光圈一样打开，里面是一块纸色的「门」，标题在上面定住；外面剩下的几层继续慢慢转，光球绕着门的边缘转圈。前景字直接写在打开的门上（门是风格纸色，字是前景色），背景永远铺满整个画面、一直在慢慢动。

- 适合：「接下来要说的，是这个行业最核心的秘密。」「1977 年 9 月 5 日，旅行者 1 号出发。」
- 时长：5–8 秒（至少 3.5 秒）
- 必填：`text` 或 `value`（二选一）
- 全部参数：`shape`, `layers`, `color`, `title`, `value`, `unit`, `text`, `label`, `at`（说明见 [配方卡](../references/effects/orb_tunnel.md)）
- 注意：文字要在光圈打开之后才出现，所以它不适合拍子开头就要读到字的句子。别和其他暗场 / 重镜头效果连着两拍用。字越多门越大，门外能看到的层就越少——一句话最好 2 行以内。一拍里有两句话时，在这一拍写 `"caption_until": "@第二句的第一个词"`：第一句用字幕，第二句只写在门上，不会同一句话出现两遍。

```json
{"scene": "fx", "fx": "orb_tunnel", "text": "这个行业|最核心的秘密"}
```

### `aurora_band` — 极光带 · Aurora Band

<img src="../assets/previews/fx/aurora_band.webp" width="480" alt="aurora_band">

一条倾斜的椭圆光带横在画面上部：光带只预先模糊一次，之后只移动它（不动模糊半径），里面一缕缕竖向的光帘慢慢往一边漂，所以读起来像挂着的极光，而不是一团渐变。整拍里光带左右挪 28 px、多倾斜 2°、轻轻拉长；第二条更淡的光带在下方，动作比第一条晚 30 %。关键数字落下的那一刻，光带亮起来一次再慢慢回落。最上面盖一层 0.05 的胶片颗粒。深色风格用「滤色」叠光，浅色风格用「正片叠底」像水彩晕染。前景字压在一块风格纸色的柔边底板上，底板浓度按「背景最亮的颜色也要读得清（对比度 ≥ 4.5:1）」算出来；背景本身永远铺满整个画面、一直在慢慢动（没有任何东西快过约 2 Hz），从第一帧起就不是空画面。

- 适合：「我们先停一下，想一个问题。」「它带着一张唱片，录着 55 种语言的问候。」
- 时长：5–8 秒（至少 3 秒）
- 必填：`text` 或 `value`（二选一），可加 `title`
- 全部参数：`colors`, `intensity`, `y`, `title`, `value`, `unit`, `text`, `label`, `at`（说明见 [配方卡](../references/effects/aurora_band.md)）
- 注意：一拍只用一个环境背景，别把两个环境背景叠着用。`intensity` 开到 0.6 以上时底板会变得很浓（为了字读得清），画面会显得闷——想要强光就换深色风格。

```json
{"scene": "fx", "fx": "aurora_band", "title": "先停一下", "text": "想一个问题"}
```

### `marble_flow` — 流体大理石 · Marble Flow

<img src="../assets/previews/fx/marble_flow.webp" width="480" alt="marble_flow">

一片慢慢流动的大理石：用风格的 2–3 个颜色做的流体，带细细的纹路，是逐像素算出来的噪声场，做了两层「扭曲再扭曲」（所以有大理石那种卷曲的纹理，不是一团渐变）。为了快，按画面的三分之一分辨率计算再放大（柔和正好掩盖）。整拍的运动是一个闭环。数字落定的那一刻，一道涟漪从数字往外推开一次。上面盖一层颗粒，文字后面有一圈很淡的压暗（浅色风格是提亮），再加纸色底板——纯流体看着像屏保。前景字压在一块风格纸色的柔边底板上，底板浓度按「背景最亮的颜色也要读得清（对比度 ≥ 4.5:1）」算出来；背景本身永远铺满整个画面、一直在慢慢动（没有任何东西快过约 2 Hz），从第一帧起就不是空画面。

- 适合：「真正的高端，是看不出来的贵。」「镀金的铜唱片上，还刻着 116 张图片。」
- 时长：5–8 秒
- 必填：`text` 或 `value`（二选一）
- 全部参数：`colors`, `speed`, `scale`, `title`, `value`, `unit`, `text`, `label`, `at`（说明见 [配方卡](../references/effects/marble_flow.md)）
- 注意：这是六个里最「满」的背景，底板会比较浓；别连着两拍用。逐像素计算，渲染比别的效果慢一些，一条片子里用一两次就够。

```json
{"scene": "fx", "fx": "marble_flow", "text": "真正的高端|是看不出来的贵"}
```

### `geo_drift` — 几何慢转 · Geo Drift

<img src="../assets/previews/fx/geo_drift.webp" width="480" alt="geo_drift">

两层巨大的细线几何（同心圆加刻度环、弧线段、极坐标网格，或者你的标志嵌套三层）在内容后面非常慢地反向转：A 层 30 秒一圈，B 层反方向 40 秒一圈，一起按 10 秒一次在 1 ↔ 1.04 之间呼吸，两层之间有 1.5 % 的视差。图形是画面高度（竖屏）/ 宽度（横屏）的 120 %，永远被画面边缘裁掉、看不全——有尺度感但不跟字抢。后面还有一团很淡的光慢慢漂。A 层上有一段强调色的弧，弧头带一颗珠子。落定那一刻两层各被推着多转一点，强调色的弧合成一整圈，一道圆环从中心往外扩一次。前景字压在一块风格纸色的柔边底板上，底板浓度按「背景最亮的颜色也要读得清（对比度 ≥ 4.5:1）」算出来；背景本身永远铺满整个画面、一直在慢慢动（没有任何东西快过约 2 Hz），从第一帧起就不是空画面。

- 适合：「我们来拆一下它的底层逻辑。」「它的电，来自 3 台核电池。」
- 时长：5–10 秒
- 必填：`text` 或 `value`（二选一），可加 `title`
- 全部参数：`shapes`, `color`, `opacity`, `title`, `value`, `unit`, `text`, `label`, `at`（说明见 [配方卡](../references/effects/geo_drift.md)）
- 注意：浅色风格下线很淡（这是故意的，浅色默认 0.16）；嫌空可以把 `opacity` 调到 0.25，再高就开始跟字抢了。别配情绪句——它读起来是「结构」。

```json
{"scene": "fx", "fx": "geo_drift", "title": "拆一下底层逻辑", "value": 3, "unit": "层"}
```

### `rising_dust` — 浮尘上升 · Rising Dust

<img src="../assets/previews/fx/rising_dust.webp" width="480" alt="rising_dust">

细尘 / 光斑在柔光里慢慢往上飘，分三层深度：远处小而清晰，中间柔一点，近处是又大又虚的光斑（带一圈淡淡的亮边）。上升速度 8–25 px/秒按深度递增，只在很长的正弦上左右摆 ±10 px——只往上，从不横着飞（横着的拖影会读成速度或数据，不是空气）。到文字附近的尘埃浓度压到 0.35 以下。落定那一刻光源亮起一次，空气整体往上托一下再慢慢回落。前景字压在一块风格纸色的柔边底板上，底板浓度按「背景最亮的颜色也要读得清（对比度 ≥ 4.5:1）」算出来；背景本身永远铺满整个画面、一直在慢慢动（没有任何东西快过约 2 Hz），从第一帧起就不是空画面。

- 适合：「十年以后再回头看……」「从 60 亿公里外回望，地球不到一个像素。」
- 时长：5–8 秒
- 必填：`text` 或 `value`（二选一）
- 全部参数：`density`, `color`, `depth`, `title`, `value`, `unit`, `text`, `label`, `at`（说明见 [配方卡](../references/effects/rising_dust.md)）
- 注意：浅色风格下尘埃本来就淡，适合「安静」的句子；想要画面满就用深色风格。不要拿它配数据句——它没有任何「数」的意思。

```json
{"scene": "fx", "fx": "rising_dust", "text": "十年以后|再回头看"}
```

### `constellation_form` — 星点连线成形 · Constellation Form

<img src="../assets/previews/fx/constellation_form.webp" width="480" alt="constellation_form">

满屏的点沿着一股平滑的流慢慢漂（约 6 px/秒），彼此靠近时连上线，线的浓淡按距离的平方衰减；每个点按自己的相位微微闪（±15 %），后面还有一层更小、不连线的远处星点填满空隙，一团很淡的强调色光在后面慢慢漂。落定前 1.2 秒，点开始迁移（先慢后快再慢），落到关键数字（或一条 SVG 路径）的轮廓上，用不到的点淡下去但还在漂；落定那一刻轮廓线变亮、数字实心填上。每个点去哪是按迁移开始时的位置就近分配的，所以不会满屏乱飞。前景字压在一块风格纸色的柔边底板上，底板浓度按「背景最亮的颜色也要读得清（对比度 ≥ 4.5:1）」算出来；背景本身永远铺满整个画面、一直在慢慢动（没有任何东西快过约 2 Hz），从第一帧起就不是空画面。

- 适合：「这些看似不相关的点，连起来是一个完整的商业模式。」「2012 年，它进入星际空间。」
- 时长：5–8 秒（至少 3.5 秒，迁移本身要 1.2 秒）
- 必填：`value`（≤ 4 位最清楚）或 `shape`
- 全部参数：`value`, `shape`, `count`, `color`, `title`, `unit`, `text`, `label`, `at`（说明见 [配方卡](../references/effects/constellation_form.md)）
- 注意：数字越长、轮廓越长，用来描边的点就越稀——4 位以内最好看。成形之后大部分点都去描边了，画面里剩下的是远处小点和少量淡点，这是故意的（主角是数字）。说明里写的「实心形状 30 %」只在 SVG 图形时用；数字是全实心，否则读不清。

```json
{"scene": "fx", "fx": "constellation_form", "title": "这些点连起来", "value": "2012"}
```

### `spiral_engrave` — 螺旋刻线 · Spiral Engrave

<img src="../assets/previews/fx/spiral_engrave.webp" width="480" alt="spiral_engrave">

一条连续的阿基米德螺旋线从人物脸上开始向外画（螺距 4–6 px，2–3 秒，笔速恒定）。线在每一处的粗细 = (1 − 亮度) × 螺距 × 0.9，并且封顶在螺距的 82%，相邻两圈永远不会粘在一起——照片就像铜版雕刻一样从一根线里浮出来。逐像素计算（离最近一圈的距离、这一点在螺旋上的位置），全分辨率、可任意跳帧。落定：纸面泛一点暖色，原照片在底下以 15% 显出来，数字落下。

- 适合：「他的一生，其实就是一条线」「一切从这个人开始」——人物肖像、轮廓清楚的物体
- 时长：5–7 秒（落点后至少 1.4 秒）
- 必填：`image`（人像最好）
- 全部参数：`image`, `center`, `pitch`, `dur`, `ink`, `paper`, `title`, `value`, `unit`, `label`, `focus`, `at`（说明见 [配方卡](../references/effects/spiral_engrave.md)）
- 注意：低对比度的照片会自动拉色阶；纯色背景处只剩发丝细线。螺距调到 8 以上会变成粗网点感，失去雕刻味。

```json
{"scene": "fx", "fx": "spiral_engrave", "image": "assets/portrait.jpg", "title": "一切从他开始"}
```

### `slit_time` — 狭缝时间 · Slit Time

<img src="../assets/previews/fx/slit_time.webp" width="480" alt="slit_time">

照片或视频被切成一条条狭缝（宽度按种子随机 ±20%，像模拟狭缝而不是数字网格）。视频时第 i 条显示 i×k 帧之前的画面，动作顺着条带依次拖开；照片时第 i 条沿自己的长度错开 sin(i×相位 + 漂移)×幅度。1.2 秒里 k（或幅度）衰减到 0，在关键词上落定：所有条带对齐，每道缝上闪一帧细亮线。之后视频继续正常播放（照片慢推），数字同时落下。

- 适合：「把时间切开看，你会发现每一刻都在变」「那十几分钟里发生了什么」——一段有动作的视频，或一张有清晰结构的照片
- 时长：5–7 秒（落点后至少 1 秒）
- 必填：`video` 或 `image`
- 全部参数：`video`, `image`, `strips`, `k`, `amp`, `dir`, `dur`, `start`, `at`, `title`, `value`, `unit`, `label`, `place`, `focus`（说明见 [配方卡](../references/effects/slit_time.md)）
- 注意：视频要的画面在构建时用 ffmpeg 一次切好（按 cover + focus 裁），落定那一帧交给真正的视频接着播；视频短于「开始秒数 + 拖影 + 拍长」时最后一帧会停住（构建会提示）。480p 的老片放大到竖屏会偏软，那是素材本身的分辨率。

```json
{"scene": "fx", "fx": "slit_time", "video": "assets/clip.mp4", "title": "那十几分钟"}
```

### `divider_reveal` — 分割线揭示 · Divider Reveal

<img src="../assets/previews/fx/divider_reveal.webp" width="480" alt="divider_reveal">

一张图上一条分割线（2 px 白线 + 带投影的圆形把手）分几步扫过画面，扫过的地方从「之前」变成「之后」。每到一个停顿点，分割线带 4 px 的小回弹停稳（像手拖的），把手脉动一下，那一处弹出一个说明标签。落定（关键词）：分割线走到另一边，完整的「之后」停住，把手淡出。`after` 可以是对齐的另一张图，也可以是对 `before` 做的真实图像运算（全分辨率）：`"edges"` 索贝尔边缘（像墨线画在纸上）或 `"gray"` 灰度。

- 适合：「左边是用 AI 之前，右边是之后」「修复前 / 修复后」「你看到的 vs 机器看到的」
- 时长：5–8 秒
- 必填：`before`、`after`（两张对齐的图；`after` 也可以写 "edges" / "gray"）
- 全部参数：`before`, `after`, `stops`, `labels`, `dir`, `at`, `title`, `value`, `unit`, `label`, `place`, `focus`（说明见 [配方卡](../references/effects/divider_reveal.md)）
- 注意：两张图必须对齐（同一机位、同样裁切），比例不一致会提示。不要把「之后」做成假的 AI 效果图冒充真实结果；用 `edges` / `gray` 时如实说明那是算出来的。

```json
{"scene": "fx", "fx": "divider_reveal", "before": "assets/before.jpg", "after": "assets/after.jpg"}
```

### `redact_lift` — 涂黑揭开 · Redact Lift

<img src="../assets/previews/fx/redact_lift.webp" width="480" alt="redact_lift">

一页文件，开头字还看得见，0.4 秒一条的黑色马克笔涂条从左往右盖上去（错开出场）；涂条两端粗糙、长短不一，一行会断成 1–3 笔，像真的人手涂的。关键词一到，盖在那一句上的涂条向上翻起飞走（rotateX −70°、上移 12 px、淡出，每条 0.3 秒、间隔 50 ms），露出的句子被荧光笔刷一道，镜头朝它推近 1.5%；其余仍然涂黑。

- 适合：「合同里藏着一句话，几乎没人注意」「这篇演讲里，有一句后来被反复引用」——文件、条款、演讲稿、判决书
- 时长：5–8 秒（落点后至少 1 秒）
- 必填：`lines`（原文，≤ 24 句）、`reveal`（揭开哪几句，从 0 数）
- 全部参数：`lines`, `reveal`, `kicker`, `title`, `callout`, `source`, `font`, `paper`, `at`（说明见 [配方卡](../references/effects/redact_lift.md)）
- 注意：文件内容必须是真的（引用原文）；揭开的只能是连续的一句。行数很多时上下的行会出画（本来就是截取一段）。

```json
{"scene": "fx", "fx": "redact_lift", "lines": ["第八条 服务期限", "服务期满后自动续约，", "如需终止须提前六十日书面通知。"], "reveal": [1, 2]}
```

### `cinemagraph` — 动态照片 · Cinemagraph

<img src="../assets/previews/fx/cinemagraph.webp" width="480" alt="cinemagraph">

一张静止的照片里只有一块区域在动——烟、蒸汽、水面、旗子——其余全部凝固。在羽化 20–40 px 的遮罩里，画面沿 `dir` 方向流动：循环的双相位流动位移（2–6 px，每个像素的相位来自带种子的噪声场，另加一点垂直方向的微颤），位移量向遮罩边缘减到 0，所以动与不动的分界看不出来。给 `video` 时，静帧就是这段视频的画面，区域里直接播视频本身，循环处交叉淡化。没有落点：口播下面安静地停着（极慢的推近让画面不冻住）。

- 适合：喘口气、情绪停顿：「那天下午，什么都没有发生」「发射台下的烟还在翻滚」
- 时长：4–8 秒
- 必填：`image` 或 `video`；会动的区域写 `mask`
- 全部参数：`image`, `video`, `mask`, `dir`, `strength`, `speed`, `feather`, `push`, `loop`, `title`, `value`, `unit`, `label`, `place`, `focus`（说明见 [配方卡](../references/effects/cinemagraph.md)）
- 注意：要选画面里本来就会动的东西（烟、水、云、布），人脸、建筑上流动会很怪。逐像素计算只在遮罩范围内做；遮罩越大越慢（整屏也在每帧 1 秒以内）。

```json
{"scene": "fx", "fx": "cinemagraph", "image": "assets/photo.jpg", "mask": "lower", "dir": "up"}
```

### `ascii_pass` — 字符画 · ASCII Pass

<img src="../assets/previews/fx/ascii_pass.webp" width="480" alt="ascii_pass">

照片或视频被实时画成字符：每个格子取画面颜色和亮度（按字形的宽高比修正），从 12–16 级字形里挑一个——字形的「墨量」是用真实字体量出来排序的，所以深浅过渡是真的；视频逐帧采样。0.8 秒里格子从 28 px 一档一档缩到 10 px，字用画面本身的颜色、暗处调暗，底色近黑。然后真实画面按亮度键控溶解进来（亮处先出来），在关键词上干净落定，数字落下。

- 适合：「在程序员眼里，世界就是这样一堆字符」「数据背后是什么」——讲电脑、代码、数据的句子
- 时长：5–8 秒（落点后至少 1 秒）
- 必填：`video` 或 `image`
- 全部参数：`video`, `image`, `ramp`, `cell`, `color`, `resolve`, `start`, `at`, `title`, `value`, `unit`, `label`, `place`, `focus`（说明见 [配方卡](../references/effects/ascii_pass.md)）
- 注意：纯绿字黑底是老套路，除非你就要那个梗，否则用默认的画面原色。画面大面积全黑时字很少，选亮部多的素材。

```json
{"scene": "fx", "fx": "ascii_pass", "image": "assets/photo.jpg"}
```

### `cut_line` — 斩杀线 · Cut Line

<img src="../assets/previews/fx/cut_line.webp" width="480" alt="cut_line">

第一帧就有标题、竖直刻度尺、门槛线和它的说明，第一张卡片已经在往下掉；发光的门槛线随即在中间接上（两端铆钉闪一下），线下面的区域是警示色斜纹。卡片（人、公司、省份、价格）带着重力从画面上方一张张落下，**落到自己数值的高度**：数值够线的弹一下，落在自己那一格横档上；数值不够的会先撞上门槛线——**只在接触那一帧**沿 3–4 条裂纹碎开，碎片翻滚着掉进线下区域堆在底部，原本该在的位置留一个虚线框。之后这条线变成起跑线：一条透视跑道从线上翻起来，过线的卡片排进各自跑道、下蹲、加速冲向远处，最后「过线 N / 总数」盖章落下。

- 适合：「收入低于这条线的人，会被直接淘汰」「六个省里只有四个过了全国平均线」「达不到这个分数线的，直接出局」
- 时长：6–7 秒（起跑段需要 ≥ 6 秒，不够时自动改成 `then: none`）
- 必填：`threshold`、`items`（1–6 项，每项 `label` + `value`）
- 全部参数：`threshold`, `items`, `unit`, `line_label`, `then`, `stamp`, `title`, `at`（说明见 [配方卡](../references/effects/cut_line.md)）
- 注意：数值不能是负数（刻度从 0 开始）。超过 6 项会报错——卡片太窄就读不清，拆成两拍。所有数值都远大于门槛时线会贴近底部，碎片区变窄，这时换 `bars` 更合适。

```json
{"scene": "fx", "fx": "cut_line", "threshold": 60, "unit": "分", "items": [{"label": "小林", "value": 92}, {"label": "小陈", "value": 71}, {"label": "小周", "value": 48}]}
```

### `hex_cartogram` — 六边形地图 · Hex Cartogram

<img src="../assets/previews/fx/hex_cartogram.webp" width="480" alt="hex_cartogram">

34 个省级行政区（31 个省区市加台湾、香港、澳门）是一样大的六边形，按大致的地理位置排好（内置；也可以自己给网格）。第一帧格子已经飞到六成的位置：整张图是松开的，每个省名都读得到，随后收拢拼好，然后从数值最小的开始一格一格沿 Y 轴翻面，翻到背面就是它的颜色；同时 9:16 底部的数值条一根根长起来。最后前 k 名的格子抬起 8 px、带阴影，弹出名次和数字。格子有 3 px 缝和顶部斜面高光。

- 适合：「按人均算，排第一的根本不是你想的那几个省」「31 个省按人均收入上色，前三是上海、北京、浙江」
- 时长：6–7 秒
- 必填：`values`（省名: 数值）
- 全部参数：`values`, `layout`, `top`, `unit`, `name`, `scale`, `at`, `dec`（说明见 [配方卡](../references/effects/hex_cartogram.md)）
- 注意：格子位置是示意，不是真实面积——讲面积的数据（耕地、森林）别用它。省名写错会直接报错并列出写错的名字。

```json
{"scene": "fx", "fx": "hex_cartogram", "values": {"上海": 84834, "北京": 81752, "浙江": 63830, "江苏": 52674, "天津": 51271}, "unit": "元", "top": 3}
```

### `cluster_zoom` — 缩放聚散 · Cluster Zoom

<img src="../assets/previews/fx/cluster_zoom.webp" width="480" alt="cluster_zoom">

地图上的点先聚成带数字的气泡；镜头朝目标推近，每到一个缩放层级，气泡**连续地**分裂：子气泡从父气泡里滑出来（位置 = 中心 + 偏移 × 缩放，不跳），父气泡上的数字随着孩子离开一个个往下减，分开时有一段黏连的「颈」。最后全部变成单个的点，名字按层级淡入；目标点开始脉冲，旁边弹出它的卡片。

- 适合：「放大到城市级别，你会发现门店全挤在这三个区」「26 座万亿城市里，长三角就有 9 座」
- 时长：5.5–7 秒
- 必填：`points`（3–200 个，每个 `label` + `lon` + `lat`）
- 全部参数：`points`, `target`, `focus`, `zoom`, `levels`, `map`, `unit`, `note`, `name`, `title`, `at`（说明见 [配方卡](../references/effects/cluster_zoom.md)）
- 注意：经纬度要自己给（不联网查）。点特别密（几十个挤在一个城市里）时名字会大量省略，只留目标。

```json
{"scene": "fx", "fx": "cluster_zoom", "points": [{"label": "上海", "lon": 121.47, "lat": 31.23}, {"label": "苏州", "lon": 120.58, "lat": 31.3}, {"label": "杭州", "lon": 120.16, "lat": 30.27}, {"label": "成都", "lon": 104.07, "lat": 30.67}, {"label": "广州", "lon": 113.26, "lat": 23.13}], "target": "上海"}
```

### `arc_progress` — 日弧进度 · Arc Progress

<img src="../assets/previews/fx/arc_progress.webp" width="480" alt="arc_progress">

一条虚线半圆从日出画到日落，两端写起点和终点，弧外每 10% 一个刻度。一颗发光的太阳**沿着弧按角度**走到数值的位置（不是走直线），走过的一段变成实线，太阳的光晕把它脚下那一段弧照亮。背后的天空跟着太阳的位置变色：两端是暖色的晨昏，中间是深蓝的正午；下方的山丘跟着天色变暗变亮，薄云一直缓缓飘。落定时太阳放大 15%，弧里的大读数和太阳同步滚到数值。

- 适合：「一个行业的生命周期，现在大概走到下午三点」「新能源车已经占到新车销量的四成」「今年的目标完成了 62%」
- 时长：4.5–6 秒
- 必填：`value`；不是百分数时写 `from` `to`
- 全部参数：`value`, `from`, `to`, `unit`, `labels`, `name`, `palette`, `at`, `dec`（说明见 [配方卡](../references/effects/arc_progress.md)）
- 注意：`value` 超出 from–to 时太阳停在端点并给出提醒。`palette: day` 不跟风格色走（天空就是天空），要统一色调用 `palette: style`。

```json
{"scene": "fx", "fx": "arc_progress", "value": 62, "unit": "%"}
```

### `phase_disc` — 月相比例 · Phase Disc

<img src="../assets/previews/fx/phase_disc.webp" width="480" alt="phase_disc">

第一帧是一个带浅浅环形山的暗月亮，右缘有一道清楚的边缘光；明暗交界线（软边，约 8 px 的过渡）从新月扫到数值，亮面带径向衰减；百分比和亮面同步往上数，落定时一圈边缘光沿亮的那一侧合拢。9:16 的下方是水面，月亮在水里拉出一条波光，**亮得越多波光越宽**，一直在闪。

- 适合：「真正赚到钱的，只有这一小弯」「英伟达一年的收入，88% 来自数据中心」「十个人里只有三个人做到了」
- 时长：4.5–6 秒
- 必填：`value`（0.12 或 "12%"）
- 全部参数：`value`, `name`, `note`, `tone`, `at`, `dec`（说明见 [配方卡](../references/effects/phase_disc.md)）
- 注意：只表达一个占比；多个部分请用 `donut` 或 `voronoi_split`。

```json
{"scene": "fx", "fx": "phase_disc", "value": "12%", "name": "真正赚到钱的人"}
```

### `signal_trace` — 实时波形 · Signal Trace

<img src="../assets/previews/fx/signal_trace.webp" width="480" alt="signal_trace">

一块暗色面板上，一支笔以恒定速度从左扫到右：身后的线是三层发光线（外发光、主线、高光），**像荧光屏一样在 1.2 秒内慢慢变暗**而不是立刻消失；笔前面有一段 4% 宽的擦除缝。波形严格按周期重复。到了口播那一刻，这一个周期的波峰冲到 `peak`，读数从平时的值滚到峰值、锁住、闪一下，一个写着倍数的标签落在尖峰上方，峰值处画一条虚线。

- 适合：「就在那一天，交易量突然放大到 3.5 倍」「心率一下子冲到 180」「订单峰值是平时的 12 倍」
- 时长：5–7 秒
- 必填：`value`（平时）、`peak`（尖峰，≥ value）
- 全部参数：`value`, `peak`, `unit`, `kind`, `points`, `name`, `peak_label`, `base_label`, `color`, `at`, `dec`（说明见 [配方卡](../references/effects/signal_trace.md)）
- 注意：只画向上的尖峰；下跌请用 `then_now` / `stamp_compare`。`value` 是「平时」的读数，别填成坐标轴最小值——高度是从零量的。

```json
{"scene": "fx", "fx": "signal_trace", "value": 72, "peak": 180, "unit": "次/分", "kind": "ecg"}
```

### `voronoi_split` — 势力划分 · Voronoi Split

<img src="../assets/previews/fx/voronoi_split.webp" width="480" alt="voronoi_split">

第一帧就能看到虚线画出的各块领地和名字；种子点一个个弹出来，然后所有领地同时从种子向外长（1.2 秒），两块领地的边界在它们**正面相撞的那一刻**亮一下，再退成细亮线，种子点随之消失；每块里的份额跟着长出来的面积往上数。最后，最大的（或 `hl` 指定的）那块被强调色淹没，它的份额变成全画面最大的数字。

- 适合：「这块市场，最后被这五家瓜分完了」「vivo 以 17% 排第一」「五个渠道各占多少」
- 时长：5.5–7 秒
- 必填：`seeds`（2–8 块，每块 `label` + `weight`）
- 全部参数：`seeds`, `hl`, `unit`, `title`, `at`, `dec`（说明见 [配方卡](../references/effects/voronoi_split.md)）
- 注意：份额不到 3%（只有两三块时 4%）的块会直接报错，请合并成「其他」；最多 8 家。想让大数字醒目，高亮那块最好有 12% 以上。手动给 x/y 时种子挤在一起会让面积误差变大。

```json
{"scene": "fx", "fx": "voronoi_split", "seeds": [{"label": "甲", "weight": 35}, {"label": "乙", "weight": 28}, {"label": "丙", "weight": 22}, {"label": "丁", "weight": 15}]}
```

### `fan_deal` — 扇形发牌 · Fan Deal

<img src="../assets/previews/fx/fan_deal.webp" width="480" alt="fan_deal">

一叠大卡（开场第 0 帧就在画面上，标题也已经在）从第一刻起像手里的一把牌一样展开：转轴在卡片下方 125% 处，所以展开的是一道手持的弧线，不是风车。第 k 张转 k×spread 度、横移一点（横屏 26 px、竖屏 12 px）、往下沉一点，每张相隔 25 ms，用 soft 弹簧落定。每张牌左边的竖排角标写着它的数字和标题。口播说到关键词时，被选中的那张先从手里往上抽出（先在邻居后面滑，抽出来以后才盖到前面），再摆正、放大、往前送（heavy 弹簧），其余几张收拢一点、变暗；它一落定，说明板从牌的上沿落下来：大数字、标题、一行小字，照片同时让到下面。卡片有厚度边、落地时变紧的接触阴影、每张都有一点不同的随机倾角。之后被选中的牌轻轻浮动，照片慢推，不会冻住。

- 适合：「手里有五张牌，最该打的是这一张」/「几个选项里，我们选了它」
- 时长：5–7 秒（至少 4 秒）
- 必填：`items`（3–7 张）；抽哪张写 `pick`
- 全部参数：`items`, `pick`, `title`, `spread`, `at`（说明见 [配方卡](../references/effects/fan_deal.md)）
- 注意：只有被抽出的那张才显示说明板，所以 `sub` 只对它有用。没有图的卡用一块带大数字的色板代替照片。7 张、标题很长时竖排角标会挤，标题最好 2–4 个字。

```json
{"scene": "fx", "fx": "fan_deal", "items": ["涨价", "降本", "换渠道"], "pick": "换渠道"}
```

### `stack_cover` — 叠卡覆盖 · Stack Cover

<img src="../assets/previews/fx/stack_cover.webp" width="480" alt="stack_cover">

卡片一张一张从底边升上来（heavy 弹簧，阴影从虚变实），盖住上一张；被盖住的卡缩到 0.94、往上退一格、变暗，再前一张缩到 0.89，所以之前每一张的上沿都留在后面、带着各自的编号色条，数得清来了几张（间距 ≥ 26 px）。最后一张落定后，整叠卡往后仰 4° 再回来。只改变位置、大小和明暗。

- 适合：「第一个坑……第二个坑……第三个坑更致命」/「三个第一」
- 时长：5–8 秒（每张至少 0.7 秒）
- 必填：`items`（2–6 张，每张 `title`，可加 `kicker` `number`）
- 全部参数：`items`, `max_visible`, `at`（说明见 [配方卡](../references/effects/stack_cover.md)）
- 注意：第一张在第 0 帧已经基本升好（不从空画面开始）。被盖住的卡上的字会隐藏。没有图的卡用一块带大数字的色板。

```json
{"scene": "fx", "fx": "stack_cover", "items": [{"kicker": "第一个坑", "number": "1", "title": "没算运费"}, {"kicker": "第二个坑", "number": "2", "title": "压了库存"}, {"kicker": "第三个坑", "number": "3", "title": "账期太长"}]}
```

### `cover_flow` — 环形轮播 · Cover Flow

<img src="../assets/previews/fx/cover_flow.webp" width="480" alt="cover_flow">

一圈卡片围成环：正前方那张正对你，旁边一张退后 76% 卡宽、缩到 0.85、向外转开 16°、透明度 72%，再外一圈缩到 0.7、35%。每说到下一项，整圈转一格（0.45 秒，soft 弹簧），新转到前面的那张，说明（标题、大数字、一行小字）从下往上遮罩升起。横屏是一圈水平的环，每张卡立在地面上，下面有一道模糊、渐隐的倒影；竖屏是一圈竖着的环，邻居在上下，后面的卡一直延伸出底边。

- 适合：「我们挨个看这几个案例」/「这三个人分别是……」
- 时长：5–8 秒（每项至少 1.2 秒）
- 必填：`items`（2–8 张，每张 `title` / `number` / `image`）
- 全部参数：`items`, `seq`, `at`（说明见 [配方卡](../references/effects/cover_flow.md)）
- 注意：少于 5 张时，环的接缝处那张会淡出再从另一边淡入（不会瞬移）。每张至少给 1.2 秒，不然转得太快看不清。竖屏没有地面倒影。

```json
{"scene": "fx", "fx": "cover_flow", "items": [{"title": "案例一", "number": "3 天"}, {"title": "案例二", "number": "2 周"}, {"title": "案例三", "number": "1 个月"}]}
```

### `shuffle_deck` — 洗牌 · Shuffle Deck

<img src="../assets/previews/fx/shuffle_deck.webp" width="480" alt="shuffle_deck">

一叠有点乱的牌（每张有自己的随机倾角）。每一轮，最上面那张先抬起 8%（0.15 秒），往侧面甩出去一道弧线（横向出去再回来，最多转 10°），在路径中点插到这叠牌的下面（遮挡顺序在这里交换，不会瞬移），落到最底；其余几张一张接一张往上补一格（相隔 30 ms，soft 弹簧）。最后剩下的答案牌留在最上面，亮起强调色的边并扫过一道光。

- 适合：「一个一个排除，最后剩下的这张就是答案」
- 时长：5–8 秒
- 必填：`items`（2–7 张）；答案写 `final`
- 全部参数：`items`, `final`, `cycle`, `at`（说明见 [配方卡](../references/effects/shuffle_deck.md)）
- 注意：每张牌甩一圈要 `cycle` 秒，7 张牌就需要大约 6×0.75 秒，拍要够长。被甩到下面的牌不显示字。

```json
{"scene": "fx", "fx": "shuffle_deck", "items": ["便宜", "好看", "耐用"], "final": "耐用"}
```

### `filter_collapse` — 筛选合拢 · Filter Collapse

<img src="../assets/previews/fx/filter_collapse.webp" width="480" alt="filter_collapse">

一大格子小卡片（6–40 个），每张写着名字。筛选条件（1–3 个）一个接一个亮起；每亮一个，不符合它的卡片就按离条件标签的远近陆续离场，剩下的先合拢一次——横屏是缩到 0.96、朝条件方向挪 12 px 并淡出；竖屏是缩小、沿弧线掉进画面底部的托盘里堆成一堆（变灰）。托盘从第 0 帧就在，写着「淘汰 0」，每掉进一张就加一。说到关键词时，最后留下的卡片滑到一起、居中、变大（FLIP），并显出各自的小字；左上的计数随着离场从 N 减到 k。离场的离场，留下的滑动，没有新东西淡入。

- 适合：「100 个项目里，符合条件的只剩 3 个」
- 时长：5–7 秒
- 必填：`items`（6–40 个，留下的写 `"pass": true`，其余写 `fail` = 被第几个条件淘汰，从 0 数）、`filter`（1–3 个条件）
- 全部参数：`items`, `filter`, `tray`, `count`, `before`, `after`, `at`（说明见 [配方卡](../references/effects/filter_collapse.md)）
- 注意：一行放不下的标签会折成两行（有空格就在空格处断，竖屏 ≥ 40 px、横屏 ≥ 34 px）；折成两行的卡片不显示 `sub`。留给离场的时间至少要 1.3 秒，`at` 太早会被推后。

```json
{"scene": "fx", "fx": "filter_collapse", "items": [{"label": "项目一", "fail": 0}, {"label": "项目二", "fail": 0}, {"label": "项目三", "fail": 1}, {"label": "项目四", "fail": 1}, {"label": "项目五", "fail": 0}, {"label": "项目六", "pass": true}], "filter": ["一个人能做", "三个月回本"]}
```

### `pack_up` — 打包收纳 · Pack Up

<img src="../assets/previews/fx/pack_up.webp" width="480" alt="pack_up">

散落的素材（照片、便签）铺满一只打开的 3D 纸箱旁边的空处（竖屏在上方、横屏在左边）（真实的前、后、左、右、底面和两片盖板，镜头在上方，看得见箱子里面）。它们一件接一件（相隔 70 ms）沿弧线飞进箱口，缩到 0.3，从前壁后面落进去——它们真的在箱子的体积里，所以前壁会挡住它们；每落进一件，箱子被压一下（1.03 / 0.97）。最后一件落进去的同时，箱子滑到画面中间并变大；两片盖板合上（soft 弹簧），箱子转四分之一圈露出贴着标签的那一面（heavy 弹簧），标签「啪」地贴上，箱子震两帧。`container` 可选 box（纸箱）/ folder（档案盒）/ bag（纸袋）。

- 适合：「把这些素材打包，就是一套能卖的课程」/「带回来的一共 21.5 公斤」
- 时长：5–7 秒（至少 4 秒）
- 必填：`items`（2–8 件）、`label`（包好之后贴的标签）
- 全部参数：`items`, `label`, `container`, `at`（说明见 [配方卡](../references/effects/pack_up.md)）
- 注意：`label` 在这里是箱子的标签，不是画面角上的标签。标签纸固定是米白色。

```json
{"scene": "fx", "fx": "pack_up", "items": ["讲义", "案例", "模板"], "label": "一套课程"}
```

### `condense_card` — 色块凝卡 · Condense Card

<img src="../assets/previews/fx/condense_card.webp" width="480" alt="condense_card">

开场是一整页素材：流动的渐变色场上，`from` 里的词用大字排满画面（第 0 帧就在），一个接一个亮起、轻轻漂移。说到关键词前 0.9 秒，这一页带着字一起收窄，四角一边收一边变圆，最后凝成一张卡（会员卡、银行卡、票）——动的是宽高和圆角本身，不是缩放，所以圆角始终是真的、渐变不会被压扁。落定时卡片朝镜头仰 6°，一道高光扫过，那些字收进大数字的位置（和卡上某一行相同的，就直接落到那一行），卡上的字随即显出来；之后卡片悬浮在自己的倒影上方轻轻摆动。

- 适合：「所有这些，最后浓缩成一张会员卡」/「一共只有 12 个人」
- 时长：4–7 秒
- 必填：`card`（至少 `title` 或 `number`）；铺满画面的词写 `from`
- 全部参数：`card`, `from`, `colors`, `ratio`, `at`（说明见 [配方卡](../references/effects/condense_card.md)）
- 注意：字的颜色按渐变最深的那一端自动选白或黑，左边加了一层压暗；全是浅色的 `colors` 会用黑字。卡号芯片是装饰，数字太宽时会让位不显示。

```json
{"scene": "fx", "fx": "condense_card", "card": {"title": "年度会员", "number": "365", "unit": "天"}, "from": ["选题", "写稿", "剪辑", "配音", "封面", "复盘"]}
```

### `text_ring_3d` — 文字环 · Text Ring

<img src="../assets/previews/fx/text_ring_3d.webp" width="480" alt="text_ring_3d">

一句短语沿一个三维的环重复排一圈，环向上倾 12°、以每秒约 40° 转动。转到背面的字是**镜像**的、变暗（像隔着环看过去），正面的字上有一道随转动滑过的高光。到了落点前 1 秒开始减速，正好在口播说到 `hl` 的那一帧把它转到正前方停住：`hl` 变成强调色、轻轻鼓一下，背面暗到 25%。停住后高光每 2.4 秒扫过一次，镜头慢推，画面不会静止。

- 适合：「所有人都在重复同一句话：副业要趁早」「8 小时工作，8 小时休闲，8 小时休息」「全网都在喊：降本增效」
- 时长：4–7 秒（至少 2.5 秒，落点前要有转动的时间）
- 必填：`text`（几句用 `|` 分开，每句 ≤ 10 字）
- 全部参数：`text`, `hl`, `label`, `shape`, `copies`, `tilt`, `speed`, `at`（说明见 [配方卡](../references/effects/text_ring_3d.md)）
- 注意：短语越长，每个字在环上占的角度越大，`hl` 两头的字会转到侧面变窄——`hl` 控制在 5 个字以内。背面镜像字在浅色风格里会透出来一层灰，这是故意的「透过去看」；觉得乱就把 `tilt` 调小。不要拿它放长句。

```json
{"scene": "fx", "fx": "text_ring_3d", "text": "全网都在喊|降本增效", "hl": "降本增效"}
```

### `path_text` — 路径文字 · Path Text

<img src="../assets/previews/fx/path_text.webp" width="480" alt="path_text">

一条弯弯曲曲的路（带虚线中线），一句话沿着路一个字一个字排着走：从路的远端流进来（第一帧已经有三分之一在路上），0.8 秒进完，之后像河水一样慢慢漂。中文字保持直立，只跟着路的方向歪一点点（最多 10°）。到落点前约 0.9 秒，弯路一次性松开、拉直，字跟着路一起变直，同时离开路面，按顺序落进大字排版里；说到关键词的那一帧，关键词下面划出强调色的下划线。拉直后的路面上印着这句话的字痕，和中线虚线一起一直往前走，画面不会停。

- 适合：「这条路，一开始弯弯曲曲，后来越走越直」「1994年平均每周44小时，1995年每周40小时」
- 时长：5–7 秒
- 必填：`text`（≤ 20 字；有录音时写这一拍真正说的话）；重点写 `hl`
- 全部参数：`text`, `hl`, `path`, `straighten`, `at`（说明见 [配方卡](../references/effects/path_text.md)）
- 注意：句子越长，在路上的字越小（路只有那么长）——20 个字以内最好；句子太长排不下时，每行字号会低于上面的下限，构建会提示。不要把整段话塞进来。

```json
{"scene": "fx", "fx": "path_text", "text": "从每周44小时，到每周40小时", "hl": "40小时"}
```

### `stretch_word` — 拉伸字 · Stretch Word

<img src="../assets/previews/fx/stretch_word.webp" width="480" alt="stretch_word">

拉伸就是这一拍的主角。一个短词浮上来；说到要拉长的那个字之前，整个词先压扁 8%（0.25 秒蓄力），然后这个字 0.35 秒内往两头拉开——竖屏往下冲出底边、往上从标题行后面穿出顶边，横屏往左右铺满整个画面宽，前后的字被推到两边。拉开后停 1.2–2.4 秒：一片片带描边的字一直从中间往外跑，整体像橡皮筋一样轻轻抖。最后 0.25 秒弹回、过冲一下，再来两次小一号的回声。`mode: "scale"` 时改成把这个字本身拉长（最多 5 倍）。

- 适合：「这钱来得太——慢——了」「从此有了双休日」「等了好——久」
- 时长：4.5–6 秒（那个字说出来之后至少留 2.5 秒，才能停够 1.2 秒再弹回）
- 必填：`text`（≤ 8 个字）；拉哪个字写 `glyph`
- 全部参数：`text`, `glyph`, `index`, `pre`, `sub`, `copies`, `mode`, `at`（说明见 [配方卡](../references/effects/stretch_word.md)）
- 注意：要拉长的字最好在这一拍的前三分之一说出来；太晚说，拉伸会被提前，好留出停住和弹回的时间。这一拍短于 4 秒时，停住的时间会缩短，回声可能省掉。

```json
{"scene": "fx", "fx": "stretch_word", "text": "太慢了", "glyph": "慢"}
```

### `reading_block` — 逐行高亮块 · Reading Block

<img src="../assets/previews/fx/reading_block.webp" width="480" alt="reading_block">

一张纸上排着一段原文（4–6 行，最多 14 行）。一个圆角的高亮块（半径 12、12% 强调色，是真的色块垫在字下面，不是改字色）跟着口播一行一行走：先把**朝下一行的那条边拉过去**，另一条边再跟上，0.26 秒到位，落下时纵向一压（0.92→1）。当前行放大到 1.04、全色，其它行淡下去；数字用强调色、大一号。读到最后一行时高亮块闪一下强调色。竖屏读到 y≈1050 才开始往上滚，读过的行留在上面；页脚有一个很大的条号，读到最后一行时亮起来。

- 适合：「原文是这么写的……」「《劳动法》第三十六条：国家实行……」
- 时长：跟着口播，每行约 1–1.5 秒
- 必填：`lines` 或 `text`（原文，有录音时连起来就是这一拍说的话）
- 全部参数：`lines`, `text`, `title`, `hl`, `foot`, `color`（说明见 [配方卡](../references/effects/reading_block.md)）
- 注意：没有数字的段落里，最大的字只有正文大小（竖屏 100 px）——要一个视觉重点就用 `hl`。淡下去的行在浅色风格里比较浅，原文要整段可读时把这一拍放长一点。

```json
{"scene": "fx", "fx": "reading_block", "title": "《劳动法》第三十六条", "lines": ["国家实行劳动者", "每日工作时间", "不超过8小时"]}
```

### `cross_tape` — 交叉胶带 · Cross Tape

<img src="../assets/previews/fx/cross_tape.webp" width="480" alt="cross_tape">

第一帧就有两条（竖屏四条）像警戒线一样的长胶带斜着横在画面上滚动；0.34 秒时主胶带从上面**砸**下来压住它们，其余胶带被震得抖一下。每条胶带上重复滚动自己的短语，中间用 ✳ / ↗ 隔开，方向和速度各不相同，边上有警示斜纹、1 px 的高光边和软阴影，叠压顺序看得出来。到落点时主胶带减速，把关键短语正好停在画面中央，往前顶一下（放大到 1.04、阴影变深），其余胶带盖上一层底色压暗、慢下来继续走。

- 适合：「警告：这不是一个适合所有人的赚钱方法」「注意：延长工作时间，每月不得超过36小时」
- 时长：4–6 秒
- 必填：`tapes`（2–3 条，每条 ≤ 14 字）；停在中央的词写 `hl`
- 全部参数：`tapes`, `hl`, `hero`, `color`, `speed`, `angle`, `at`（说明见 [配方卡](../references/effects/cross_tape.md)）
- 注意：关键短语太长会被缩字号，竖屏低于 96 px 直接报错——`hl` 保持 3–5 个字。胶带文字是装饰性的重复，别指望观众读懂第二、三条上的长句。

```json
{"scene": "fx", "fx": "cross_tape", "tapes": ["注意 延长工作时间", "每月不得超过36小时"], "hl": "36小时"}
```

### `phrase_fill` — 文字成像 · Phrase Fill

<img src="../assets/previews/fx/phrase_fill.webp" width="480" alt="phrase_fill">

一个剪影（房子、水滴、瓶子、电池、箭头、圆、海面，或你给的多边形）完全由一行行重复的短语填出来——字就是画面。每一行按自己的速度滚动，相邻行方向相反；**字号跟着这一行剪影的宽度走**（宽的地方字大，尖的地方字小），所以剪影有分量而不是一层均匀的纹理。0 → 1.2 秒内一行行从上往下出现（第一帧已有最上面几行）。到落点时所有行一起减速到几乎停住，最宽的一行里有一份 `hl` 正好停在剪影中央、亮成强调色并带一点光晕，其余行盖一层底色压暗；之后各行以 3% 的速度蠕动，画面不静止。

- 适合：「温水、温水、温水……这片海就是这么慢慢变热的」「每周至少休息一日」
- 时长：4.5–7 秒
- 必填：`text`（≤ 10 字）；形状写 `shape`
- 全部参数：`text`, `hl`, `shape`, `title`, `speed`, `at`（说明见 [配方卡](../references/effects/phrase_fill.md)）
- 注意：剪影尖端的几行会被轮廓裁掉一半，这是剪影的一部分；`hl` 比亮起那一行还宽时会被裁边（构建会警告）。只能用内置形状或多边形，不支持图片蒙版。电池、海面这类宽度不变的形状字号变化小——想要「有分量」优先选水滴、房子、瓶子。

```json
{"scene": "fx", "fx": "phrase_fill", "text": "每周休息一日", "hl": "休息", "shape": "house"}
```

### `center_build` — 居中生长 · Center Build

<img src="../assets/previews/fx/center_build.webp" width="480" alt="center_build">

画面中央先只有一个强调色的输入光标。句子从中心往外长：每说出一个词（2–4 个字一块，按录音逐词对时），它只做很小的进场（模糊 3→0、上移 8 px、0.25 秒），已经在的词**平滑滑开**让位、整行重新居中（0.3 秒）；新起一行时已有的行先往上让、新行在下面接上，整块字**每一刻都以画面中心为准**上下对称地长。光标始终跟在最新那个词后面。最后一个词（或 `hl`）用强调色、比所在行大一号落下。地面上有整块字的倒影，从地平线一直铺到底边（字少的时候倒影拉长）。动的主要是「让位」，不是新词的入场。

- 适合：「不是你不努力，是方向错了」「法定休假日工作，不低于工资的300%」
- 时长：3.5–6 秒（跟着录音）
- 必填：`text`（有录音时写这一拍真正说的话，可以省略）；重点写 `hl`
- 全部参数：`text`, `words`, `hl`（说明见 [配方卡](../references/effects/center_build.md)）
- 注意：没有录音时按字数估时间（每秒约 4.6 字），节奏会比真人平均；词块超过 16 个会报错——拆成两拍。第一个词出现之前只有光标和地面，开头别留太久的空白（第一个字最好在 0.4 秒内说出来）。

```json
{"scene": "fx", "fx": "center_build", "text": "不是你不努力，是方向错了", "hl": "方向"}
```

### `agent_trace` — 智能体运行日志 · Agent Trace

<img src="../assets/previews/fx/agent_trace.webp" width="480" alt="agent_trace">

一块中性的面板（颜色、字体、圆角全部来自当前风格，不模仿任何真实产品）里是一个智能体的运行日志。**第一帧就是满的**：标题下面一行「任务：……」，下面是整份计划——每一步一行，灰着、空心圆圈、用时写「—」。然后一步一步跑：这一行亮起来，按高度展开（0.25 秒）露出参数（等宽字），左边转圈；转完打勾（勾是画出来的，0.2 秒），行里出现结果和**这一步用了多久**（等宽数字，在行的最右边）。参数不收起（这一拍够长时每步至少留 1.2 秒），一行行叠着往下长，正在跑的那一步始终在视窗里，旧的从上面滑出。总用时一直在跳。最后一步收起后，**回答卡从最后一行的位置长出来**（同一块形状变大，横屏还会飞到右边一栏），回答按 3–8 个字一块一块流进来，每块带 2 px 的模糊淡入。

- 适合：「你只说了一句话，它自己查了 5 个网站、写了表格、还发了邮件」「整个流程它自己跑完了，一共 6 步」
- 时长：5–8 秒（步骤越多越长；8 步至少 6 秒）
- 必填：`steps`（1–8 步，每步 `tool`，可加 `args` `result` `time`）、`answer`
- 全部参数：`steps`, `steps[].time`, `answer`, `ask`, `title`, `done`, `answer_at`（说明见 [配方卡](../references/effects/agent_trace.md)）
- 注意：别编造步骤和用时——`time` 写真实测到的数（比如你自己跑命令的耗时），讲的是别人的产品就截真实录屏用 `screencast`。工具名用通用写法，不要写成某个真实产品的名字和图标。

```json
{"scene": "fx", "fx": "agent_trace", "steps": [{"tool": "search", "args": "竞品价格", "result": "5 个网站", "time": 12}, {"tool": "write", "args": "表格.csv", "result": "28 行", "time": 6}], "answer": "表格写好了，最低价在第 9 行。"}
```

### `gen_develop` — 生成显影 · Gen Develop

<img src="../assets/previews/fx/gen_develop.webp" width="480" alt="gen_develop">

先留好一个最终比例的画框，框里是细细流动的**彩色颗粒**——颗粒的颜色取自这张图自己的主色，不是灰色雪花——底下是这张图糊成一团的色块。上方的提示词一个字一个字打出来。然后「进度」开始走：前 35% 只有颗粒在流（40% 不透明）；35%–90% 模糊从 40 px 降到 0、颗粒淡掉、画面从 1.03 倍沉到 1；画框底边有一条细进度线跟着跑，竖屏画面中间有一个大的百分比在数（快清楚时淡掉）。最后 4–5 帧一道光斜着扫过整张图，左上角出现「完成」标签。之后画面慢慢推近，不会冻住。

- 适合：「输入一句话，十秒钟，一张商品图就出来了」「画面是从它自己的颜色里长出来的」
- 时长：4.5–7 秒（显影本身 2–4 秒）
- 必填：`image`；打出来的那句写 `prompt`
- 全部参数：`image`, `prompt`, `kicker`, `dur`, `ratio`, `focus`, `label`, `at`（说明见 [配方卡](../references/effects/gen_develop.md)）
- 注意：这个效果只是「显影」的样子，不会真的生成图片——用真实照片演示时把 `kicker` 写成「图片说明」并在出处里写清楚，别把照片说成 AI 生成的。颗粒是构建时按图片做的 6 张小图轮播，图片很素（大片纯色）时颗粒也会很素。

```json
{"scene": "fx", "fx": "gen_develop", "image": "assets/photo.jpg", "prompt": "一杯珍珠奶茶，木桌，自然光"}
```

### `placeholder_pop` — 占位成形 · Placeholder Pop

<img src="../assets/previews/fx/placeholder_pop.webp" width="480" alt="placeholder_pop">

第一帧工作台就是满的：旁边几张真实的卡片（`neighbors`，55% 浓度）已经在那里，新卡片**一开始就是完整大小**，只是一圈虚线（8/6，慢慢绕着走），里面就是**真实内容本身的草稿态**：标题已经能读，下面每一行真字（或图片、表格）还没对上焦，一道亮光不停地从字上扫过，没有灰条；右下角一个小胶囊转着圈，写「正在生成文档…」和一直在跳的秒数。到了口播说到它的那一刻，**内容对上焦、落成**：宽、高、圆角从 97% 弹到 100%（冲过头最多 4%，从不用 `scale`），字从上到下一行行变清楚，虚线变成实线，右上角弹出一个勾。`content.more` 里的后续真实内容以 55% 浓度继续往下排，跑出画面底边。

- 适合：「三分钟后，一份完整的竞品分析报告就生成好了」「等它几秒，表格自己出来了」
- 时长：4–7 秒
- 必填：`content`（文档写 `title` + `lines`；也可以是图片或表格）
- 全部参数：`kind`, `content`, `neighbors`, `image`, `wait`, `at`, `label`, `caption`, `sub`（说明见 [配方卡](../references/effects/placeholder_pop.md)）
- 注意：内容要是真的（真实报告的标题和要点、真实表格），别为了「看起来完整」编数字。一行放不下会折成两行，整张卡放不下时才会出现省略号——写短句。

```json
{"scene": "fx", "fx": "placeholder_pop", "kind": "doc", "content": {"title": "竞品分析报告", "lines": ["一、价格", "二、功能", "三、评价"]}}
```

### `voice_orb` — 语音球 · Voice Orb

<img src="../assets/previews/fx/voice_orb.webp" width="480" alt="voice_orb">

第一帧球、那句话和音量柱就都在（球从 0.93 倍轻轻弹到 1），之后一直慢慢呼吸。一段声音在说话时，球的大小**跟着这段录音真实的响度**起伏（大小 = 1 + 0.16 × 平滑后的音量，最响时大 16%），球里三团颜色以 7 / 11 / 13 秒的周期错开转动，轮廓的四个角各自以 2.4 秒左右的周期轻轻变形（±8%）。声音停了，球在 0.4 秒内回到原大小、暗下去 10%，只剩慢呼吸。写了 `text` 时，这句话按录音的逐字时间一个字一个字亮起来（大字，刚说到的字是强调色）。下面是上下对称的高音量柱，随录音从右往左滚：正中间是现在，左边是说过的（亮），右边是马上要说的（淡）——也是真实音量。

- 适合：「现在你可以直接跟它说话，它听得懂语气」「这句配音是 AI 合成的」
- 时长：声音长度 + 1.5–3 秒
- 必填：`audio`，或已有的 `meta.voice`；并写 `"anchor": false`
- 全部参数：`audio`, `delay`, `start`, `len`, `play`, `gain`, `colors`, `text`, `caption`, `kicker`（说明见 [配方卡](../references/effects/voice_orb.md)）
- 注意：用 `text` 时这一拍要写 `"anchor": false`，否则构建会按这句话被说出的时刻自动挪动这一拍的开头。球只认真实音量——没有 `audio` 也没有 `meta.voice` 时它只会慢慢呼吸（构建时会提示），不会假装在说话。用了 `meta.voice` 又插了停顿（`meta.gaps`）时读不到对应的音量，也只呼吸。

```json
{"scene": "fx", "fx": "voice_orb", "audio": "assets/audio/clip.mp3", "caption": "这句话是合成的", "anchor": false}
```

### `multi_cursor` — 多人同屏 · Multi Cursor

<img src="../assets/previews/fx/multi_cursor.webp" width="480" alt="multi_cursor">

第一帧文档就是满的——标题、每一段的小标题和已有的字都在，光标停在文档右边各自那一段旁边。然后 2–5 个带名字的光标各自一个颜色、各管一段，同时干活：有的在打字（字是它的颜色，后面跟着闪烁的光标竖线），有的在选中一段字（它颜色的高亮从左往右铺开），有的从文档顶上的素材栏拖一个标签或小图放进自己那段的空位（拿起来会抬起、带阴影、微微转一下）。光标沿带弧度、有快慢的路线走，名字标签比光标慢 4 帧跟着，身后有一点点拖影，停着时也会轻轻漂 1–2 px——完全不动的光标看起来是死的。全部做完后所有光标停下，整份文档被一道光从上到下扫过一次。

- 适合：「五个 AI 同时开工：一个找数据，一个写文案，一个做图」「四个分工同时写一份清单」
- 时长：5–8 秒
- 必填：`doc`（`title` + `blocks`）、`agents`（2–5 个，每个 `name` + 一个动作 `type` / `select` / `drag`）
- 全部参数：`doc`, `agents`（说明见 [配方卡](../references/effects/multi_cursor.md)）
- 注意：两个光标不能在同一段（会互相挡住，构建会报错）；`select` 的字必须在那一段已有的 `text` 里。名字用角色或分工，不要写真实产品或真人的名字。

```json
{"scene": "fx", "fx": "multi_cursor", "doc": {"title": "交付清单", "blocks": [{"h": "数据", "text": "价格表.csv"}, {"h": "文案", "text": "第一段"}]}, "agents": [{"name": "找数据", "select": "价格表.csv"}, {"name": "写文案", "type": "，第二段也写好了"}]}
```

### `seg_flood` — 智能抠图 · Seg Flood

<img src="../assets/previews/fx/seg_flood.webp" width="480" alt="seg_flood">

照片上「点」了一下——一个种子点弹出来（0.12 秒）、一圈波纹散开。然后一层强调色的填充（60% 浓度）从这一点沿着主体的真实轮廓**往外漫开**（0.8 秒），最前沿是一道亮边；漫开的前沿不是一个正圆，而是按主体形状和一点噪声走的（构建时算好的「主体内最短距离」）。主体被填满后轮廓变成走动的虚线。落定：背景饱和度降到 30%、暗 40%（或整片去掉 / 换成另一张图），主体抬起 2%、带一圈柔和的投影，填充收成 25% 的淡色加一圈强调色实线轮廓，主体占整张照片的比例（真实算出来的）作为大数字出现在一块深色底板上。手写的 `poly` 构建时会做三轮圆角细分（Chaikin），边缘是平滑的曲线。

- 适合：「点一下，AI 就把人从背景里完整抠出来」「这张图里真正的主角只占 11%」
- 时长：4–7 秒
- 必填：`image`，加 `poly`（主体轮廓点，0–1）或 `matte`（黑白蒙版）
- 全部参数：`image`, `matte`, `poly`, `seed`, `after`, `bg`, `label`, `share`, `at`（说明见 [配方卡](../references/effects/seg_flood.md)）
- 注意：蒙版的精度就是你给的精度——`poly` 会被细分成平滑曲线，但点太少时轮廓仍然只是大致形状，要干净的边缘就给一张真正的蒙版 PNG（任何抠图工具导出的都行）。这个效果不在构建时跑任何模型。

```json
{"scene": "fx", "fx": "seg_flood", "image": "assets/portrait.jpg", "poly": [[0.35, 0.1], [0.65, 0.1], [0.75, 0.95], [0.25, 0.95]]}
```

### `vinyl_drop` — 黑胶落针 · Vinyl Drop

<img src="../assets/previews/fx/vinyl_drop.webp" width="480" alt="vinyl_drop">

第一帧就是标题和一张大专辑封面。封面一边缩小一边滑到一侧（重弹簧），黑胶唱片从它后面滑出来、从 0.6 倍长到原大（轻微回弹），然后在 0.8 秒内转到**真实转速**（33⅓ 转/分，即每秒 200°；可选 45 / 78）。唱臂从外侧摆进来，0.4 秒摆 25°，在 `at` 那一刻落在唱片最外圈的引入槽上，带 1° 的小回弹，唱臂的影子同时贴近唱片。两道相对的高光楔固定不动，唱片在它们下面转（中间的标签和几粒灰尘能看出它在转）。标题先出现，数字和标签跟着落针一起落下。之后唱片一直在转。

- 适合：「那首歌，十年后突然又火了」「这个播客已经录了 300 期」「音效全部是代码合成的」
- 时长：5–6 秒（至少 4 秒）
- 必填：`title` 或 `value`（至少一个）
- 全部参数：`title`, `value`, `unit`, `label`, `sub`, `cover`, `rpm`, `at`（说明见 [配方卡](../references/effects/vinyl_drop.md)）
- 注意：`cover` 只用自己有权使用的图（本仓库不分发别人的专辑封面）；不给时生成的封面只写 `sub` / 标题。竖屏标题 + 数字 + 标签太长会压到封面，构建时直接报错。

```json
{"scene": "fx", "fx": "vinyl_drop", "title": "那首歌", "value": 10, "unit": "年"}
```

### `arc_collect` — 飞入计数 · Arc Collect

<img src="../assets/previews/fx/arc_collect.webp" width="480" alt="arc_collect">

开场有计数器（标签 + 起始数）、一只空玻璃罐和第一颗药丸。每一笔进账是一颗「+¥300」药丸：在画面中间弹出来（0.85 → 1 弹簧，停 0.3 秒），然后沿**真正的抛物线**（恒定重力，最高点比起点高出行程的 14%）飞进罐子，飞的途中顺着方向拉长（1.14 / 0.88）、缩小，进罐口前变成一层；这一层的**厚度就是这笔钱的多少**，一层层叠起来，罐子装满 = 总数。每落一层，这层压扁一下再弹回（≤ 12%），计数器跟着一顿（1.12 / 0.9）并滚到新数。最后一笔落定后总数发一次光。

- 适合：「每卖出一单就进账 300 块，一个月下来……」「三版加了 46 个效果」「三个渠道的钱加起来」
- 时长：5–7 秒（每笔约 0.5 秒间隔，12 笔需要 7 秒以上）
- 必填：`items`（1–12 个大于 0 的数）
- 全部参数：`items`, `start`, `label`, `unit`, `title`, `at`（说明见 [配方卡](../references/effects/arc_collect.md)）
- 注意：笔数太多、拍太短时间隔会小于 0.32 秒（构建时警告），药丸会重叠；拆成两拍或合并几笔。金额差太多时小的那层按最小 10 px 画，比例会略偏。

```json
{"scene": "fx", "fx": "arc_collect", "items": ["¥300", "¥300", "¥450"], "label": "本月收入"}
```

### `badge_unlock` — 成就解锁 · Badge Unlock

<img src="../assets/previews/fx/badge_unlock.webp" width="480" alt="badge_unlock">

一枚灰色奖章挂在绶带上（饱和度 0、半透明），按单摆的周期轻轻晃。地面上铺着一格一格的方块，**一格 = 一个真实单位**（一天、一单、一种）；方块一格格亮起来，越亮越快，奖章外圈的进度环跟着填，奖章上的数字跟着数。最后一格亮起的那一刻（且达到目标），奖章转到侧面（0 → 90°），**正好侧面朝前时换成彩色**，再转回来（−90 → 0°，同时 0.92 → 1），一道 115° 的高光扫过一次，六颗火花按 60° 间隔飞出、0.6 秒内消失；绶带受这一下推动，按阻尼单摆来回摆；标题一开场就在，解锁时轻轻一顿，副标题上移 8 px 淡入。没达到目标时奖章保持灰色，副标题写「还差 N」。

- 适合：「坚持到第 30 天，你就解锁了第一份被动收入」「风格凑满了 26 种」「累计 5000 单」
- 时长：5–7 秒（至少 4 秒）
- 必填：`value`；目标不同就写 `goal`
- 全部参数：`value`, `goal`, `unit`, `title`, `sub`, `icon`, `at`（说明见 [配方卡](../references/effects/badge_unlock.md)）
- 注意：数字最多约 3 位才能在奖章里 ≥ 260 px；更长的数会缩小并给出警告。翻面和摆动是一个强调动作，同一拍不要再叠别的强调。

```json
{"scene": "fx", "fx": "badge_unlock", "value": 30, "unit": "天"}
```

### `pinball_path` — 弹球接力 · Pinball Path

<img src="../assets/previews/fx/pinball_path.webp" width="480" alt="pinball_path">

开场有一串编号的弹板（2–5 个，名字在旁边，每个都由一根立柱撑在地面上）、一颗停在小台子上的球，和一只还没点亮的结果灯箱。球滚下台子，**沿真实的抛物线**从一个弹板跳到下一个——重力恒定，所以在最高处最慢、碰到弹板时最快。每碰一下：球沿接触方向压扁（≤ 12%）、弹板放大到 1.1 再回弹并亮起来、向外扩一圈光环，光沿着立柱一路亮到地面；球身后画出一条淡淡的轨迹。离开最后一个弹板后，**球掉进灯箱顶上的投球口，灯箱当场点亮、弹出结果**，球从灯箱底下掉出来，在地面弹几下（恢复系数 0.45）再滚着停下；之后弹板和灯箱的小灯泡轮流亮。整条路线一直看得见，球不会从名字上面经过。

- 适合：「一个动作触发下一个，环环相扣」「曝光、点击、下单、复购」「文案、分镜、构建、渲染」
- 时长：6–7 秒（至少 5 秒）
- 必填：`nodes`（2–5 个环节）、`result`
- 全部参数：`nodes`, `result`, `title`, `at`（说明见 [配方卡](../references/effects/pinball_path.md)）
- 注意：五个环节、拍又很短时重力会被调得很大，球跳得很急——给 6 秒以上；横屏五个环节时名字只有约 130 px 宽，写短词。

```json
{"scene": "fx", "fx": "pinball_path", "nodes": ["曝光", "点击", "下单"], "result": "复购"}
```

### `sand_away` — 化沙消散 · Sand Away

<img src="../assets/previews/fx/sand_away.webp" width="480" alt="sand_away">

开场就是一张清单（2–4 行），或者一张写着一句说法的卡。到了拍子的 27% 左右（或 `at` 那一刻），被点名的那一行碎成 4 px 的颗粒（只有一张卡时 6 px），**每颗都带着这一行自己那个位置的颜色**（字的颜色、卡片底色）。颗粒从下风那一侧开始一颗颗离开，前沿参差不齐，被风一推再按重力往下落。落地的颗粒**一颗一颗堆成沙堆**：落在哪儿、坡太陡就往下滚，直到坡度不超过 34°，所以沙堆是跟着沙子到达慢慢长高的，能看出一层层落下来的颜色；沙子落完后还有零星几颗从坡顶滚到坡脚。颗粒走完后，下面几行用弹簧滑上来补位。清单有数时，下面的合计**按这一行的真实数值往下减**，减的进度跟颗粒离开的进度同步。只有一张卡时，原位留下一圈虚线空位，`note` 在空位里大字淡入。

- 适合：「这个所谓的红利，一夜之间就没了」「平台补贴一停，收入少了一半多」「这一版把那行重复字幕去掉了」
- 时长：5–6 秒（至少 4 秒）
- 必填：`items`（2–4 行，每行 `label` + `value`）或 `text`；哪一行化沙写 `target`
- 全部参数：`items`, `text`, `value`, `target`, `title`, `total_label`, `note`, `dir`, `dur`, `at`（说明见 [配方卡](../references/effects/sand_away.md)）
- 注意：颗粒在页面里实时从画布取色，清单的一行约 1.3 万颗，竖屏整张大卡约 2.4 万颗，比一般效果重；行里只放字，不放图片。合计的数字很长时（如 `¥1,234,567`）会自动缩小，竖屏可能小于 260 px。被点名的不是最后一行时才会有补位动作。

```json
{"scene": "fx", "fx": "sand_away", "items": [{"label": "平台补贴", "value": "¥4,000"}, {"label": "带货佣金", "value": "¥2,600"}], "target": 1}
```

### `coin_spin_settle` — 尘埃落定 · Coin Spin Settle

<img src="../assets/previews/fx/coin_spin_settle.webp" width="480" alt="coin_spin_settle">

第一帧硬币就立在地面上转（倾角 70°），像一枚快停下的硬币：**倾角越来越小，晃动却越来越快**——倾角按 (剩余时间)^⅓ 的规律减小，晃动角速度 ∝ 1/√sin(倾角)，到最后几乎贴地时快得发抖，而正面本身几乎不转。一道高光每半圈扫过一次正面，地上的影子按硬币的投影变化（立着时是一条细线，躺平时是整圆）。到 `at` 那一刻硬币平躺下来，弹两下（3 px、1 px），地面荡开两圈波纹；随后镜头升起来往下看，正面的字正着朝上，`note` 淡入。

- 适合：「吵了半年，这件事终于尘埃落定」「许可证早就定了：MIT」「最后的价格定在 243」
- 时长：5–6 秒（至少 4 秒）
- 必填：`face`（≤ 6 个字符）
- 全部参数：`face`, `face_sub`, `title`, `label`, `note`, `material`, `at`（说明见 [配方卡](../references/effects/coin_spin_settle.md)）
- 注意：正面最多 6 个字符；超过 3 位数字时竖屏字号会小于 260 px（构建时警告）。这是三维 CSS 效果，不要和镜头空间那一组重镜头效果连着两拍用。

```json
{"scene": "fx", "fx": "coin_spin_settle", "face": "MIT"}
```

### `confetti_fall` — 彩纸飘落 · Confetti Fall

<img src="../assets/previews/fx/confetti_fall.webp" width="480" alt="confetti_fall">

开场就有标题、从 0 开始的数字和两只立在地上的礼花筒。数字往上滚，**滚到真实结果的那一帧**礼花筒先一缩、再往后一顿，筒口一闪、冒一团烟，喷出一次密集的彩纸——只喷一次。彩纸分三层远近：远处 8–12 px，中间 18–30 px，近处 40–70 px（虚焦、带拖影，从镜头前掠过）；除了 2:1 的长方形纸片，还有卷纸和长飘带。每片正面亮、背面暗，翻滚时一闪一闪；速度掉下来以后按各自的终端速度边飘边侧滑，最后落在地上：后落的压在先落的上面，每片带一点小影子，堆成一层看得见的纸。0.7 秒以后，数字和标题前面不再有纸经过。

- 适合：「第一个月，他就回本了」「现在一共 243 个」「播放量破了一百万」
- 时长：5–6 秒（至少 4 秒）
- 必填：`value` 或 `text`
- 全部参数：`value`, `unit`, `text`, `title`, `label`, `goal`, `count`, `colors`, `at`（说明见 [配方卡](../references/effects/confetti_fall.md)）
- 注意：一拍只用一次，不要连着两拍放庆祝；没达到目标时片数会很少，这是故意的（庆祝跟结果成比例）。彩纸是画布画的，不会被字幕检查当成文字。

```json
{"scene": "fx", "fx": "confetti_fall", "value": 9800, "unit": "元"}
```

### `sequence_lanes` — 时序泳道 · Sequence Lanes

<img src="../assets/previews/fx/sequence_lanes.webp" width="480" alt="sequence_lanes">

第一帧就有「角色」名牌、虚线竖线（生命线）和正在画的第一条消息。消息**按顺序**一条条画过去：箭头 0.3–0.55 秒画完，一个小圆点（数据包）跟着箭头头部跑，后面拖着三小段渐隐的短划；接收方的生命线上长出一条激活条，消息名在箭头走到一半时出现在箭头上方。新消息一开始，旧箭头就退到 50%，字变灰，当前这一步一眼就能看出。回复用虚线；角上的大数字数「往返」次数（每到一条回复 +1）。最后一条（或 `hl` 指定那条）到达时变成强调色——通常就是回到第一位角色的那条回复。横屏右侧是往返跑道（见下），竖屏在消息下面是「往返回路」：每一次往返是一条连着两条生命线的粗回路，去程发出后慢慢画到一半、回复到达时画满，画满几条就是往返几次；画满后有小光点沿回路流动。接收方位置一圈圈小波纹。

- 适合：「打开一个网页，浏览器要先问 DNS，再和服务器握三次手」「你下单之后，钱是这样在平台、商家、银行之间走的」「审批要先过组长，再过财务，最后回到你手里」
- 时长：每条消息 ≥ 0.7 秒；6 条消息约 6–7 秒
- 必填：`actors`（2–5 个，竖屏最多 4 个）、`messages`（1–8 条，每条 `from` + `to` + `label`）；并写 `"anchor": false`
- 全部参数：`actors`, `messages`, `hl`, `counter`, `counter_label`, `title`, `at`（说明见 [配方卡](../references/effects/sequence_lanes.md)）
- 注意：消息名写短（≤ 8 个字），太长会缩到最小字号再超出箭头。竖屏超过 4 个角色会直接报错（泳道太窄）。消息之间没有真实时长比例——它画的是顺序，不是毫秒数。

```json
{"scene": "fx", "fx": "sequence_lanes", "actors": ["你", "平台", "商家"], "messages": [{"from": "你", "to": "平台", "label": "付款"}, {"from": "平台", "to": "商家", "label": "通知发货"}, {"from": "商家", "to": "你", "label": "发货", "reply": true}], "anchor": false}
```

### `loop_flow` — 回环流程 · Loop Flow

<img src="../assets/previews/fx/loop_flow.webp" width="480" alt="loop_flow">

第一帧整张流程图已经在画面上（圆角卡片节点、菱形判断、点阵底），节点按阅读顺序轻轻落定。一个指针（默认三角形，也可以是圆点）从起点出发，**全程匀速**沿边走，每到一个节点停 0.3 秒、节点亮起；某一步写了 `note` 时，这个节点里那一行数值**原地更新**（比如「48 mod 18 = 12」→「18 mod 12 = 6」）。到判断节点，三角形在节点上转向，走「否」那条**单独的回环泳道**回去（泳道偏开，永远不和前进的线重叠），回环处的「第 N 轮」徽章跳一下。走过的路线留下一条强调色的轨迹，越走越完整。最后一轮走「是」，到终点：终点卡片填满强调色，结果 `value` 出现，右上角画出一个对勾。竖屏的终点是一整块伸出画面底边的面板，里面一圈圈粗弧线就是轮数——指针每走一轮，画满一圈。之后整图极慢地推近。边上没有固定箭头——方向由走动的指针表示。

- 适合：「余数不是零就再除一次，直到除尽为止」「证据不够就补充实验，再重新判断，直到通过」「测试没过就改代码再跑，第三轮才过」
- 时长：6–8 秒（路径每一步 ≥ 0.8 秒）
- 必填：`nodes`（3–6 个，判断节点以「？」结尾）；往回走的线写 `edges`；并写 `"anchor": false`
- 全部参数：`nodes`, `edges`, `path`, `cursor`, `value`, `title`, `at`（说明见 [配方卡](../references/effects/loop_flow.md)）
- 注意：竖屏判断节点右边放 `否` 的位置约 210 px 宽，分支名写 4 个字以内。回环 / 跳转的边最多 3 条。`note` 写成能一行放下的短算式。前进的边只连相邻节点，`nodes` 的顺序就是画面顺序，按讲的顺序写。

```json
{"scene": "fx", "fx": "loop_flow", "nodes": ["改代码", "跑测试", "通过了？", "上线"], "edges": [{"from": 3, "to": 1, "label": "没过"}], "value": "3 轮", "anchor": false}
```

### `gravity_lens` — 引力透镜 · Gravity Lens

<img src="../assets/previews/fx/gravity_lens.webp" width="480" alt="gravity_lens">

第一帧是一张铺满画面的背景网格（或点阵），平平整整，正在极慢地漂移。大质量物体第一帧就在，背后是一片星星；接着它的「爱因斯坦半径」从一开始慢慢长大，在 `at` 之前长到设定值：网格上每一个点都画在**点透镜方程**算出来的位置上——线条绕着质量弯过去，越靠近越亮、略细（放大率越大越亮）；圆内还有一圈倒过来的暗淡「次像」。正后方的背景光源（`source`）先被拉成两道弧，最后合成一个光环（爱因斯坦环），环上淡淡发光。卫星标签（`satellites`）贴在它们被透镜挪动后的位置上，旁边的空心圈是这颗星**本来的方向**，箭头指到**看到的位置**（弯折后往外挪）。数值跟着质量一起长（偏折角 ∝ 质量 ∝ θE²）。之后背景继续漂移，弯曲的线条一直绕着质量流动。

- 适合：「光经过太阳边缘会被弯折 1.75 角秒」「质量越大，背后的星光被弯得越厉害，会变成一个光环」；比喻用 `mode: "pull"`：「一个巨头出现，周围的小公司都被吸过去」
- 时长：4–7 秒
- 必填：`mass`（≤ 4 个字）；用作比喻时写 `"mode": "pull"`；并写 `"anchor": false`
- 全部参数：`mass`, `value`, `value_label`, `strength`, `grid`, `source`, `satellites`, `mode`, `title`, `at`（说明见 [配方卡](../references/effects/gravity_lens.md)）
- 注意：这是示意图——网格的尺度和真实角度不成比例（1.75 角秒在画面上看不见），数值另写。`pull` 模式不是光学，不要拿它讲引力透镜。

```json
{"scene": "fx", "fx": "gravity_lens", "mass": "太阳", "value": "1.75″", "anchor": false}
```

### `wave_interference` — 波的叠加 · Wave Interference

<img src="../assets/previews/fx/wave_interference.webp" width="480" alt="wave_interference">

第一帧第一个波源的波已经传开，第二个波源的波也追了上来。波源各自发出一圈圈匀速扩散的波（柔和的明暗带，没有硬线）；两列波一相遇，重叠区里出现亮带和暗带。随着「曝光」累积，画面从瞬时的波纹过渡到稳定的干涉图样——亮带不动了，波纹仍在亮带里往外流。图样一稳定（拍长约 40%），「叠加放大」标签就指到中间的亮线上，0.8 秒后「相互抵消」指到真实的暗线上（标签自动避开波源）；落定时其余加强线（虚线双曲线）从里往外一条条亮起，加强线条数作为关键数值出现，背后的波同时压暗让字清楚。画面边缘慢慢淡出。

- 适合：「两列波路程差是波长整数倍的地方互相加强，差半个波长的地方互相抵消」「两个趋势叠在一起，效果不是相加，是相乘」
- 时长：5–7 秒（至少 4 秒，波要传过去）
- 必填：没有必填；间距写 `separation`（单位：波长，用 3.5 这样的非整数）；并写 `"anchor": false`
- 全部参数：`separation`, `count`, `sources`, `wavelength`, `labels`, `value`, `value_label`, `colors`, `title`, `at`（说明见 [配方卡](../references/effects/wave_interference.md)）
- 注意：画面按半分辨率逐像素计算再放大（明暗带本来就柔和，看不出），标签和虚线是矢量。三个波源时不画双曲线，标签放在算出的最亮 / 最暗点上。

```json
{"scene": "fx", "fx": "wave_interference", "separation": 3.5, "anchor": false}
```

### `paper_puppet` — 纸偶表演 · Paper Puppet

<img src="../assets/previews/fx/paper_puppet.webp" width="480" alt="paper_puppet">

一个用纸剪出来的小人（机器人或人），每块零件用铆钉连着，**每秒 12 个姿势、一拍两帧**地演这句话：先预备（身体往后一缩、手往回收），再动作（俯身、手伸过去），最后反应（歪头），反应姿势停 0.4 秒，之后一直有一点一顿一顿的呼吸，画面不冻住。伸手用两节手臂的反向运动学算出来，手真的落在目标上方。默认的「磁铁」表演：小人拿磁铁扫过箱子上的回形针，回形针按真实的力学规律**一根根**跳起来吸在磁极上、挂成一串，然后小人把磁铁举起来、歪头。纸片有固定种子的纤维纹理、浅色的剪切边和往右下偏的硬阴影；平滑补间会破坏纸偶的质感，所以全程都是分步的。

- 适合：「磁铁能吸起回形针——距离减半，吸力变成 128 倍」「打个比方：你就像一块磁铁，客户就是回形针」「先指给你看这里」（`act: "point"`）、「跟大家打个招呼」（`act: "wave"`）
- 时长：4–7 秒（至少 3.2 秒）
- 必填：没有必填；动作写 `act`（magnet / point / wave）；并写 `"anchor": false`
- 全部参数：`act`, `rig`, `paper`, `props`, `clips`, `actions`, `value`, `value_label`, `title`, `at`（说明见 [配方卡](../references/effects/paper_puppet.md)）
- 注意：分步动画是故意的，不要改成平滑。`actions` 自己排时，相邻两个姿势间隔 ≥ 0.25 秒，否则一拍两帧看不出动作。纸偶不会说话，嘴不动。

```json
{"scene": "fx", "fx": "paper_puppet", "act": "magnet", "value": "×128", "value_label": "距离减半，吸力变成", "anchor": false}
```

### `voxel_resolve` — 体素成形 · Voxel Resolve

<img src="../assets/previews/fx/voxel_resolve.webp" width="480" alt="voxel_resolve">

第一帧就有虚线画出的外接立方体、地面网格和正在飞进来的方块。四五十到八十个方块沿各自错开的弧线飞进来，很快拼成一个很粗的方块版物体。然后分辨率翻倍：每个方块「咔」地裂成 8 个小块——先空开一道两帧的缝，再合拢——物体外面的小块掉落消失；再翻倍一次。最后一道光从左往右扫过，光扫过的地方台阶状的方块变成光滑的实体，边缘一道轮廓光。整个过程中镜头一直极慢地绕着物体转。读数是**每一级分辨率下真实的填充比例**（体素数 ÷ 格子数），最后落在精确值上（球是 π/6 ≈ 52.4%）。

- 适合：「格子越细，方块拼出来的球就越接近真实的球：它占外接立方体的 π/6」「零散的信息，一步步拼成一个清楚的判断」
- 时长：5–7 秒（至少 4 秒）
- 必填：没有必填；物体写 `target`（sphere / cylinder / cone / pyramid）；并写 `"anchor": false`
- 全部参数：`target`, `steps`, `value`, `value_label`, `colors`, `title`, `at`（说明见 [配方卡](../references/effects/voxel_resolve.md)）
- 注意：只支持这四种实体（能算出精确比例）；要拼公司 logo 一类的任意图形，这个效果不合适。细分第二次时有几千个方块，渲染较慢，属正常。

```json
{"scene": "fx", "fx": "voxel_resolve", "target": "sphere", "anchor": false}
```

## 真 3D

真的几何体、材质、灯光和影子，一帧一帧算出来，不是贴图旋转。一条片子里一两次就够；渲染比平面效果慢，先看静帧（`hat9.py stills`）再渲染。

### `night_city` — 数据夜城 · Night City

<img src="../assets/previews/fx/night_city.webp" width="480" alt="night_city">

每个数值是夜里的一栋楼，占地一样大，**楼高 = 数值**，层数也是数出来的：画面上写着「1 层楼 = 多少」。镜头从湿漉漉的街面、两排楼中间出发，路灯和车灯从身边过去，一路升到天上；**被问到的那栋楼从下往上一层层亮灯，在口播说到它的那一刻点亮楼顶**，名字和大数字落在楼冠上方。旁边几栋的名字和数随后出现，车流继续走。

- 适合：「31 个省的 GDP，广东第一」「十家公司里，它一家顶三家」「全国前二十的城市」
- 时长：7–8 秒（至少 4 秒）
- 分类：数据 · 真 3D · 数字 · 排名 · 对比
- 必填：`items`（3–60 项 `["名字", 数值]`，数值大于 0）
- 全部参数：`items`, `unit`, `focus`, `focus_show`, `per_floor`, `label`, `cue`（说明见 [配方卡](../references/effects/night_city.md)）
- 注意：楼的占地全部一样大，只比高度；不要用它比面积或人口密度。数值差 100 倍以上时最矮的只剩一两层，这是真实比例，不会替你拉高。镜头是透视的，近处的楼看起来更高，所以大数字和名字都直接写出来。

```json
{"scene": "fx", "fx": "night_city", "items": [["甲店", 320], ["乙店", 210], ["丙店", 90]]}
```

### `million_dots` — 百万个点 · Million Dots

<img src="../assets/previews/fx/million_dots.webp" width="480" alt="million_dots">

第一帧只有一颗强调色的小球，旁边写「1 个点 = 1 万人」。镜头往后退，球一圈圈铺出去，近处看得见球的影子，远处变成一片沙；**计数器数的是此刻真的在画面里的点数**，退到头时正好是总数。给了 `groups`，点群再分开成 2–4 个环，**每一环的点数就是那一组的数**，占比写在环心。

- 适合：「一个点是一万人，中国一共十四万个点」「一年 792 万个新生儿」「每一百个人里有 23 个过了 60 岁」
- 时长：带 `groups` 7–8.5 秒（至少 6.5 秒），不带 5–7 秒（至少 4 秒）
- 分类：数据 · 真 3D · 数字 · 规模 · 占比
- 必填：`total`（要数的总数；÷ `per` 后在 300–100 万个点之间，不写 `per` 会自动取整）
- 全部参数：`total`, `unit`, `per`, `groups`, `focus`, `label`, `split`, `cue`（说明见 [配方卡](../references/effects/million_dots.md)）
- 注意：`per` 不是 1 时一定要在口播里说「一个点代表多少」。退到最远时单个点不到 2 px，只能看出密度，这时读数靠计数器。1:1 和 4:5 用竖屏构图。

```json
{"scene": "fx", "fx": "million_dots", "total": 10000}
```

### `data_terrain` — 数据山脉 · Data Terrain

<img src="../assets/previews/fx/data_terrain.webp" width="480" alt="data_terrain">

一串时间数据变成一条山脊：横向是时间，**山脊线的高度就是数值**，和折线图一模一样；前后两面是同一条线被风化出来的沟壑，永远不会高过山脊。镜头贴着山从第一个点飞到最后一个点，标记的地方插着小旗，云在脚下；**口播说到的那一刻镜头已经拉开**，整条山脉立在云海上，引线从大数字连到那面红旗。最高的三成时间有雪。

- 适合：「1963 年出生了 2959 万人，去年只有 792 万」「这只股票三年走出一座山」「二十年的房价」
- 时长：7–8 秒（至少 5 秒）
- 分类：数据 · 真 3D · 数字 · 走势 · 年份
- 必填：`data`（12–400 个点 `["名称", 数值]`，或 CSV 文件名）；数值不能全都一样
- 全部参数：`data`, `unit`, `what`, `focus`, `flags`, `base`, `label`, `say`, `cue`（说明见 [配方卡](../references/effects/data_terrain.md)）
- 注意：`base` 不是 0 时差距会显得更大，画面上会写「从多少起」，口播里最好也提一句。点很密（300 个以上）时山脊很碎，先按月合并更好看。飞行途中是近景，看不全整条线，读数等拉开以后。

```json
{"scene": "fx", "fx": "data_terrain", "data": [["2014", 1897], ["2015", 1655], ["2016", 1786], ["2017", 1723], ["2018", 1523], ["2019", 1465], ["2020", 1202], ["2021", 1062], ["2022", 956], ["2023", 902], ["2024", 954], ["2025", 792]], "unit": "万人"}
```

### `liquid_tubes` — 液柱对比 · Liquid Tubes

<img src="../assets/previews/fx/liquid_tubes.webp" width="480" alt="liquid_tubes">

2–5 根同样粗的玻璃量筒立在实验台上，不锈钢龙头同时开，**每根流量一样**：所以小的先满先停，最大的最后停。液面有涟漪、贴壁有弯月、气泡往上跑，后面的窗格透过液体左右颠倒，有颜色的光落在台面上。镜头贴着筒底往后退，筒脚始终停在原处；**最大的那根停住的一刻**，水柱断开，大数字出现。液面高度 = 数值，管上刻着一样的刻度，写着一大格是多少。

- 适合：「太阳能发的电已经超过风电」「三个年龄段，差多少」「A 款卖的是 B 款的两倍」
- 时长：6.5–8 秒（至少 4 秒）
- 分类：数据 · 真 3D · 数字 · 对比 · 排名
- 必填：`items`（2–5 项 `["名字", 数值]`，数值大于 0，最小的不低于最大的 1.5%）
- 全部参数：`items`, `unit`, `max`, `focus`, `label`, `cue`（说明见 [配方卡](../references/effects/liquid_tubes.md)）
- 注意：落地是**最大的那根停住**的时刻，不是 `focus` 停住的时刻；两者不同时，口播最好在说完重点以后落。量筒前面的刻度才是读数的地方，镜头略微俯视，液面后沿看起来会高一点。名字太长会折成两到三行，三行还放不下就报错，请缩短。

```json
{"scene": "fx", "fx": "liquid_tubes", "items": [["A 款", 200], ["B 款", 100]]}
```

### `core_sample` — 岩芯占比 · Core Sample

<img src="../assets/previews/fx/core_sample.webp" width="480" alt="core_sample">

占比图是从地里钻出来的一根岩芯：钻头转着往上退，每一项是一层真的材料——煤、大理石、孔雀石、砂岩、黄金——湿的、有划痕。**每一层的厚度严格等于它的占比**，薄的也不加厚。钻完停转，**被问到的那一层滑出来落定**，大百分比写在旁边，其他层用细线引出名字。

- 适合：「发一度电，将近六成还是火电」「收入里七成来自一个客户」「一百块里，房租占 31 块」
- 时长：6.5–8 秒（至少 4 秒）
- 分类：数据 · 真 3D · 数字 · 占比
- 必填：`items`（2–7 项 `["名字", 数值]`，最小的一项占 0.8% 以上）
- 全部参数：`items`, `total`, `focus`, `label`, `cue`（说明见 [配方卡](../references/effects/core_sample.md)）
- 注意：为了给滑出的那层和名字留位置，列表可能从另一头开始叠（顺序整体倒过来，不会打乱）。竖屏的岩芯高度会随 `focus` 的位置变化，但同一根里各层的比例不变。透视让滑出来的一层看起来略大一点。

```json
{"scene": "fx", "fx": "core_sample", "items": [["房租", 31], ["其他", 69]]}
```

### `globe_flow` — 地球飞线 · Globe Flow

<img src="../assets/previews/fx/globe_flow.webp" width="480" alt="globe_flow">

一颗深色的地球，陆地是两万多颗立着的小圆钉，受光、有影子，海面有薄云和一圈大气光。地球转到出发的地方，**弧线带着亮头飞出去，粗细 = 数值，弧高随距离**，落地处荡开几圈波纹；镜头跟着重点那条越过地平线，**它落地的那一刻，数字数到头**。落地后线上还有光点继续流。

- 适合：「中国卖到美国的货，一年三万亿」「这批芯片从荷兰出发」「总部在新加坡，用户在巴西」
- 时长：6–8 秒（至少 4 秒）
- 分类：地图 · 真 3D · 数据 · 数字 · 流向
- 必填：`routes`（1–24 条，每条 `from`、`to`、`value`；国家名直接写，其他地方写 `{name, lon, lat}`）
- 全部参数：`routes`, `from`, `to`, `unit`, `focus`, `label`, `cue`（说明见 [配方卡](../references/effects/globe_flow.md)）
- 注意：地球只画陆地，**不画国界**，圆钉约 90 公里一颗，小岛可能只有一颗或没有。国家名对应的是这个国家范围的中点，不是首都也不是港口；城市请自己写经纬度。落地后在背面或挤不下的名字不显示。落地后镜头正对重点弧线的中点，两头都看得见；两地相距超过约 116°（比如中国到巴西）时只保证起点在画面里，弧线从地球边缘翻过去。

```json
{"scene": "fx", "fx": "globe_flow", "routes": [{"from": "中国", "to": "巴西", "value": 100}]}
```

### `real_volume` — 真实体积 · Real Volume

<img src="../assets/previews/fx/real_volume.webp" width="480" alt="real_volume">

把一个吨数或立方米数按真实尺寸堆出来：600 块金砖、钢锭、木料一层层码成正方体，水从上面灌满一个水方，粮食堆成 30° 的圆锥。旁边永远站着 1.70 米的人，再大就有汽车、28×15 米的篮球场、30 米的十层楼，**全部按米画**。堆完镜头拉远，**边长在落定那一刻锁住**，算式写在下面：吨数 ÷ 密度 = 体积。

- 适合：「人类挖出来的全部黄金，只有 22.6 米见方」「一万吨水有多大」「一亿张纸币堆起来」
- 时长：7–8 秒（至少 4 秒）
- 分类：度量 · 地图 · 真 3D · 数据 · 数字 · 规模 · 对比
- 必填：三选一：`mass_t`（吨，再写 `material` 或 `density`）、`volume_m3`（立方米）、`count`（件数，再写 `unit_m3` 或 `unit_size`）
- 全部参数：`mass_t`, `volume_m3`, `count`, `material`, `density`, `shape`, `label`, `cue`（说明见 [配方卡](../references/effects/real_volume.md)）
- 注意：固体永远画 600 块（12 层 × 50 块），块数不是真实的件数，画面上写着每块多少。密度是常用值，对不上你的来源就自己写 `density`。人和车是简单模型，只当尺子用。

```json
{"scene": "fx", "fx": "real_volume", "mass_t": 224200, "material": "黄金"}
```

### `device_hero` — 设备亮相 · Device Hero

<img src="../assets/previews/fx/device_hero.webp" width="480" alt="device_hero">

第一帧就是一台关着屏的手机，边框只有一道光沿着走。机身从侧背转到正面，玻璃上扫过一条灯带；在 `cue` 那一刻屏幕亮起来，露出你的截图或录屏，颜色和原图一模一样（不受灯光影响）。亮屏后页面像被拇指划了一下那样滚动、慢慢停住；0.6 秒后另外几台从后面依次展开成一排，各自亮着自己的画面。手机、平板、电脑都是通用造型，没有任何品牌标志。

- 适合：「打开就是这个页面」「我做了三个小工具」「这个后台长这样」
- 时长：5–7 秒（至少 3.5 秒）
- 分类：屏幕 · 真 3D · 界面 · 产品 · 开场
- 必填：`screens`（1–5 项，每项 `media` = 截图或录屏的路径）
- 全部参数：`screens`, `device`, `count`, `color`, `title`, `cue`（说明见 [配方卡](../references/effects/device_hero.md)）
- 注意：截图要和设备的方向一致：手机和平板用竖图（比屏幕长会自动滚动），电脑用横图，不然只露出中间一块。屏幕里的小字手机上看不清，重点写在 `title` 和 `label` 里。

```json
{"scene": "fx", "fx": "device_hero", "screens": [{"media": "assets/photo.jpg"}]}
```

### `number_wheels` — 机械滚轮 · Number Wheels

<img src="../assets/previews/fx/number_wheels.webp" width="480" alt="number_wheels">

第一帧就是一台黄铜笼子里的机械计数器，每个滚筒刻着 0–9。一开动，最右边的滚筒转得看不清数字，左边的只有在它从 9 走到 0 时才被小齿轮带着走一格——**进位是真的**。中间那一行是满光，两边框上各有一个强调色箭头指着它，上下两行压暗，一眼就知道读哪一行。速度被摩擦一点点耗掉，最后几格一格一格「哒哒」落位，最后一下在 `cue` 那一刻咬住，轻轻过冲再回来。背景里传动轴上的大齿轮跟着转，灯带在滚筒上慢慢滑过。

- 适合：「现在一共有46479家」「从197个到243个」「粉丝到十万了」
- 时长：4.5–6 秒（至少 3 秒）
- 分类：数据 · 真 3D · 数字 · 增长
- 必填：`to`（停住的数，最多 8 位）
- 全部参数：`to`, `from`, `unit`, `comma`, `ink`, `title`, `cue`（说明见 [配方卡](../references/effects/number_wheels.md)）
- 注意：滚动过程中经过的数字是机械上真实经过的，但不代表时间上的增长过程，别配「一年一年涨上来」这种话。超过 8 位先换成「万 / 亿」。`cue` 太靠前（不到 1.3 秒）会自动往后放，留出滚动时间。

```json
{"scene": "fx", "fx": "number_wheels", "to": 1751}
```

### `prism_split` — 棱镜分光 · Prism Split

<img src="../assets/previews/fx/prism_split.webp" width="480" alt="prism_split">

第一帧是一块玻璃三棱镜，一束白光正朝它走来。`cue` 那一刻光打在玻璃上，一闪，光在玻璃里面就已经散开，从另一面像扇子一样打开成光谱；随后光谱收成几条清楚的色带，**每条的宽度就是它占的比例**，数字和名字落在各自的色带上。玻璃是逐光线追踪的，颜色顺序和真实光谱一致。

- 适合：「193个效果，都用在哪」「一块钱拆开看」「一天的时间去哪了」
- 时长：5–6 秒（至少 3.5 秒）
- 分类：数据 · 真 3D · 数字 · 占比
- 必填：`parts`（2–7 项 `label` + `value`，每项占 2% 以上）
- 全部参数：`parts`, `input`, `unit`, `focus`, `title`, `cue`（说明见 [配方卡](../references/effects/prism_split.md)）
- 注意：数据要有来源。真实棱镜的色散角很小，这里把扇面画宽了才看得清，宽度只表示占比。竖屏 5 项时名字最多 4 个字，6–7 项最多 3 个字。每一项的颜色由位置决定，别在口播里用颜色指代。透明导出保留玻璃、光带、名字和影子，光带是半透明的，叠在深色画面上最好看。

```json
{"scene": "fx", "fx": "prism_split", "parts": [{"label": "房租", "value": 40}, {"label": "人工", "value": 35}, {"label": "原料", "value": 25}]}
```

### `gear_train` — 齿轮传动 · Gear Train

<img src="../assets/previews/fx/gear_train.webp" width="480" alt="gear_train">

镜头贴着第一个齿轮，第一帧它的轴上就有一个钢飞轮在转；飞轮「咔」地落下来贴住齿轮，打滑一瞬间，把转劲交给它。齿轮先转过一点点空隙（真实的齿隙），齿碰到齿，下一个才动，一个推一个传到最后；`cue` 那一刻最后一个转起来，轴心的灯环亮了，镜头退出来看到整条传动。齿形是渐开线、模数相同，**齿数比就是真实的转速比**：小齿轮转得更快，方向一正一反。每个齿轮上一条黑色夹板，刻着凸起的名字，要给数的时候，名字旁边是一个更大的强调色数字。

- 适合：「选题带动点击，点击带动完播」「前面慢一点，后面快三倍」「60种字体、26种风格、25种转场」
- 时长：5–7 秒（至少 3.5 秒）
- 分类：结构 · 真 3D · 因果 · 步骤
- 必填：`gears`（2–6 个，每个 `label` + `teeth`（10–80），或全部写 `value`）
- 全部参数：`gears`, `numbers`, `title`, `note`, `sense`, `cue`（说明见 [配方卡](../references/effects/gear_train.md)）
- 注意：最大和最小的齿数最多差 6 倍，差得更多请用数据类效果。齿轮越多每个越小，竖屏 3–4 个最好看。中间的齿轮不改变首尾的转速比，这是真实规律，别在口播里说它「放大了」。透明导出只留齿轮和名牌，去掉金属底板、板上的螺丝和灰尘。

```json
{"scene": "fx", "fx": "gear_train", "gears": [{"label": "选题", "teeth": 40}, {"label": "点击", "teeth": 16}]}
```

### `explode_view` — 爆炸图 · Explode View

<img src="../assets/previews/fx/explode_view.webp" width="480" alt="explode_view">

第一帧是一个合着的整体，近近地转着。`cue` 那一刻两头的零件先离开，中间的跟上，沿着同一根轴一层层拉开，四根细线连着角，名字一个个出现；说到哪一层，哪一层就往前站一步。**之后一直开着，整摞慢慢转到结束**，所以最后一帧还能读到每一层；最底下一层亮着一圈灯，照在地面上。写了 `close` 才会在那一刻「啪」地合上。每一层都是真做出来的零件：带走线和芯片的电路板、会转的齿轮板、铣过的金属底壳、有褶皱的电池、玻璃，或者印着名字的彩色板、你的图片。

- 适合：「一条片子拆开就四层」「这东西里面是什么」「一门生意有三层」
- 时长：5–8 秒
- 分类：结构 · 真 3D · 清单 · 组成
- 必填：`layers`（2–7 层，从上到下，每层 `name`）
- 全部参数：`layers`, `layers[].kind`, `layers[].cue`, `close`, `title`, `cue`（说明见 [配方卡](../references/effects/explode_view.md)）
- 注意：这是示意的零件，不是某个真实产品的拆解图，别配具体型号。层数多于 5 时每层变小，名字尽量两个字。`media` 会被裁成板子的比例（竖屏约 3:2，横屏约 3:4）。

```json
{"scene": "fx", "fx": "explode_view", "layers": ["字幕", "动效", "画面", "声音"]}
```

### `cube_solve` — 魔方还原 · Cube Solve

<img src="../assets/previews/fx/cube_solve.webp" width="480" alt="cube_solve">

第一帧是一个打乱的三阶魔方，已经能看到散落的笔画。然后一层一层地转：几下快的、停一下看一眼、再几下快的，前一层还没停稳下一层就开始（真实的手法），整个魔方跟着每一下轻轻反冲。最后一层在 `cue` 那一刻合上，正面拼成你的字，魔方转正给你看。**打乱就是还原步骤倒着走**，中间每一刻都是真魔方会出现的状态。

- 适合：「看着乱，其实就几步」「218加25，拼成243」「把这九件事理顺了」
- 时长：5–7 秒（至少 3.5 秒）
- 分类：结构 · 真 3D · 步骤 · 揭晓
- 必填：`front`（1–6 个字 / 数字，或正好 9 个字）
- 全部参数：`front`, `right`, `top`, `faces`, `moves`, `title`, `cue`（说明见 [配方卡](../references/effects/cube_solve.md)）
- 注意：笔画多的字横跨九格时会被格缝切断，三个字以内最清楚；要放一整句就凑满 9 个字，一格一个。侧面的字是斜着看的，只当补充信息。

```json
{"scene": "fx", "fx": "cube_solve", "front": "243"}
```

### `vault_open` — 金库开门 · Vault Open

<img src="../assets/previews/fx/vault_open.webp" width="480" alt="vault_open">

第一帧是一扇圆形金库门占满画面。密码盘依次转三下，每下「咔」一声（`clicks` 的词跟着亮出来）；中间的轮子转一圈，带动螺旋槽盘，**十二根门栓一根接一根缩回来**；门沿着轴退出门洞，再绕铰链慢慢甩开，光先从门缝漏出来，到 `cue` 那一刻照到镜头，里面大理石台上立着你的数字。门没有解锁就不会开，每一步都是上一步推动的。

- 适合：「真正的门槛是这三样」「打开之后只剩一个数」「许可证是 MIT，打开就能用」
- 时长：6–7 秒（少于 4 秒时整段动作按比例加快）
- 分类：揭晓 · 开场 · 真 3D · 答案 · 门槛 · 结论
- 必填：`text`（最多 4 个汉字，或 7 个数字 / 字母）
- 全部参数：`text`, `clicks`, `light`, `title`, `cue`（说明见 [配方卡](../references/effects/vault_open.md)）
- 注意：`cue` 早于拍子开头 3.2 秒以内时，三次拨盘会加快；想要完整的机械过程，让关键词落在 3.3 秒以后。`text` 只放一个数或一个短词。

```json
{"scene": "fx", "fx": "vault_open", "text": "MIT"}
```

### `liquid_metal` — 液态金属字 · Liquid Metal

<img src="../assets/previews/fx/liquid_metal.webp" width="480" alt="liquid_metal">

一滴一滴的液态金属从高处落下来，砸出水冠和一圈圈涟漪，汇成一汪镜面。然后这汪金属**自己往上爬**，先鼓成几个包，再拉成笔画，洞一个个打开，字立起来。相邻两个字之间一直连着一根越来越细的丝，**在口播说到它的那一刻断开**，断点弹出一颗小珠，落回池面荡开一圈。字立稳后，池面继续微微起伏，偶尔再落一滴，字的倒影跟着晃。整个身体（池子、水滴、字）是同一团金属，所以它们会真的融在一起。

- 适合：「钱要动起来才是钱」「关键就两个字：流动」「水银是唯一一种常温常压下呈液态的金属元素」
- 时长：5–8 秒（至少 4 秒，字要 1.9 秒才站得起来）
- 分类：光影质感 · 真 3D · 字效 · 关键词 · 开场
- 必填：`text`（1–4 个汉字，或最多 6 个数字 / 字母）
- 全部参数：`text`, `tint`, `label`, `cue`（说明见 [配方卡](../references/effects/liquid_metal.md)）
- 注意：汉字的圆边会自动收窄，留出平的字面；笔画特别密的字（如「赢」「囊」）仍然容易糊，换笔画少的字。每帧要算光线和这团金属的交点，是五个里最慢的一个；开头落水滴的一秒采样更多，也最慢。一条片用一次就够。

```json
{"scene": "fx", "fx": "liquid_metal", "text": "流动"}
```

### `fur_type` — 绒毛字 · Fur Type

<img src="../assets/previews/fx/fur_type.webp" width="480" alt="fur_type">

字和毛球一共 28 万根毛，每一根都是真的：根部深，毛尖亮，逆光时边缘发光。先有一阵风从左到右吹过，毛一片片倒下去再弹回来；接着一只看不见的手**顺着字抚过去**，被压过的毛翻出底下的第二种颜色，**在口播说到它的那一刻抚完**。之后毛慢慢立回来一些，颜色留在上面，风隔几秒又轻轻吹过一次，几颗同样材质的毛球在字前慢慢滚过，最近的一颗虚在镜头前。

- 适合：「好的服务，要更柔软」「摸一下就知道不一样」「海獭每平方厘米最多有 15 万根毛」
- 时长：5–8 秒（至少 3.5 秒）
- 分类：光影质感 · 真 3D · 字效 · 关键词
- 必填：`text`（1–4 个汉字，或最多 6 个数字 / 字母）
- 全部参数：`text`, `stroke`, `color`, `color2`, `label`, `cue`（说明见 [配方卡](../references/effects/fur_type.md)）
- 注意：笔画之间的缝会被毛填掉一点，笔画很密的字认不清；四个字横排时手机上偏小。文字里有小数点或冒号时，中间那颗小毛球会让开，不会被看成一个点。

```json
{"scene": "fx", "fx": "fur_type", "text": "柔软"}
```

### `ice_melt` — 冰融数字 · Ice Melt

<img src="../assets/previews/fx/ice_melt.webp" width="480" alt="ice_melt">

一个数字用透明的冰雕成，里面有气泡、裂纹和一团白心，后面的光穿过它弯折。它**从上往下化**，边缘先变圆，水珠顺着笔画淌下来，脚下的水洼越铺越大，照出它自己。旁边立着一把钢尺，尺顶是原来的数，刻线跟着冰面往下走。**在口播说到新数字的那一刻停住**：剩下的冰高度正好是 `to ÷ from`，新数字从水里升上来，水面映出它。

- 适合：「老冰从 26% 只剩 7%」「两千多人，最后只剩一半」「账上 12 万，花到一分不剩」
- 时长：6–8 秒（至少 4 秒）
- 分类：光影质感 · 真 3D · 数据 · 数字 · 对比 · 下降
- 必填：`from`、`to`（数字，`to` 至少比 `from` 少 2%）
- 全部参数：`from`, `to`, `unit`, `label`, `cue`（说明见 [配方卡](../references/effects/ice_melt.md)）
- 注意：只能变少，变多会直接报错。比例很小（低于 10%）时剩下的冰只是几小块，这是对的，数字由旁边的大字说清楚。千分位逗号不冻进冰里，只写在尺子和新数字上。

```json
{"scene": "fx", "fx": "ice_melt", "from": 100, "to": 30, "unit": "%"}
```

### `neon_tube` — 霓虹灯管 · Neon Tube

<img src="../assets/previews/fx/neon_tube.webp" width="480" alt="neon_tube">

一块真的霓虹招牌：玻璃管沿着字的轮廓弯成型，两头是黑色电极，用支架撑在墙前，后面拖着电线。开场灯没亮，只有街上的光扫过玻璃。通电，两头闪一下，灭了；再试一次，管子里一段光乱跳，又灭了；**在口播说到它的那一刻，光从两头跑通整根管子**，先过亮一下，再稳下来带一点嗡嗡的抖动。灯光照亮砖缝，映在湿地上，镜头一直从侧面滑过，玻璃和它在墙上的影子错开。

- 适合：「凌晨一点，它还在营业」「1910 年，巴黎亮起两根霓虹灯管」「今晚九点半，开播」
- 时长：5–8 秒（至少 3.5 秒，两次点不亮需要 1.5 秒）
- 分类：光影质感 · 真 3D · 字效 · 关键词 · 开场
- 必填：`text`（1–4 个汉字，或最多 6 个数字 / 字母）
- 全部参数：`text`, `sub`, `colors`, `surface`, `label`, `cue`（说明见 [配方卡](../references/effects/neon_tube.md)）
- 注意：画的是空心轮廓，不是单线书写，笔画很密的字内圈会挤在一起；这是实物招牌；只要一行发光的平面字，用 `neon`。

```json
{"scene": "fx", "fx": "neon_tube", "text": "营业"}
```

### `brick_type` — 积木拼字 · Brick Type

<img src="../assets/previews/fx/brick_type.webp" width="480" alt="brick_type">

俯看一块满是凸点的底板，前面一堆散落的积木。积木一块块从堆里飞出来，划一道弧，转正，**按行咔嗒扣到底板上**，从下往上，越来越快；全部到位后停一下，最后一块单独落下，**在口播说到它的那一刻按紧**，整个字跟着沉一下，一道宽而柔的光慢慢扫过所有凸点，只扫一次。积木大小从 1×1 到 2×4，每一颗都是独立的一块。给了 `unit_value`，积木的块数就等于 `text ÷ unit_value`，下面写明一块代表多少，可以数。

- 适合：「2180 单，是一单一单做出来的」「流量变现，得一块一块搭」「三块积木有 1560 种拼法」
- 时长：6–9 秒（至少 4 秒）
- 分类：光影质感 · 真 3D · 字效 · 数字
- 必填：`text`（1–4 个汉字，或最多 6 个数字 / 字母）
- 全部参数：`text`, `unit_value`, `unit`, `colors`, `label`, `cue`（说明见 [配方卡](../references/effects/brick_type.md)）
- 注意：堆里那些不飞的积木只是布景，不算在块数里。`unit_value` 除不尽或块数太多太少会报错，并告诉你能用的范围。笔画很密的汉字会自动换更小的积木，单块就看不太清了。

```json
{"scene": "fx", "fx": "brick_type", "text": "2180"}
```

### `glass_type` — 玻璃大字 · Glass Type

<img src="../assets/previews/fx/glass_type.webp" width="480" alt="glass_type">

一块块厚玻璃字沿着地面滑进来，带着惯性减速、停下时轻轻一晃，后面的一块推着前面的一块靠拢。第一个字从第一帧起就站在画面里，其余的从右边进来，永远按阅读顺序到位；竖屏四个字时，上一行先到、悬着等，下一行整块滑到它下面，上一行再落下，嵌进下面的轮廓。背后是慢慢移动的彩色光带（或你的照片 / 视频），透过玻璃看被折弯、翻转，边缘散出彩虹色。最后一块到位的那一刻，灯光穿过玻璃打在地上的光斑猛地亮一下，然后镜头继续绕着字走 24°，高光沿着倒角滑过去。

- 适合：「先看本质。」「这件事，要透明。」「大约 4500 年前，人类就会做玻璃了。」
- 时长：4–7 秒（至少 3 秒）
- 分类：光影质感 · 真 3D · 字效 · 数字 · 开场
- 必填：`text`（1–4 个汉字，或最多 6 个数字 / 字母）
- 全部参数：`text`, `unit`, `media`, `label`, `tint`, `cue`（说明见 [配方卡](../references/effects/glass_type.md)）
- 注意：笔画很密的字（「赢」「疆」）在玻璃里不好认，换一个笔画少的词，或者把它放进 `label`。背后的 `media` 要有大块明暗和颜色，满屏小细节的画面折射以后会很乱。透明导出时玻璃是真透明的，背后的光带不画，叠上去的素材会透出来，但不会被折弯。这是最慢的一类画面（见 `references/stage3d.md` 的速度表），一条片子用一两次就够。

```json
{"scene": "fx", "fx": "glass_type", "text": "透明"}
```

### `foil_balloon` — 铝膜气球字 · Foil Balloon

<img src="../assets/previews/fx/foil_balloon.webp" width="480" alt="foil_balloon">

几片又扁又皱的铝膜躺在地上。它们一个接一个被一口一口吹起来：先鼓，再把自己拉直站起来，皱纹从接缝处往回缩，最后「砰」地绷紧，拖着卷卷的丝带升到半空，和旁边的轻轻碰一下。镜头一开始俯看地面，跟着它们一起升起来。落定是最后一个绷紧的那一刻，之后每个气球按自己的节奏浮动，镜面一样的铝膜一直映着灯箱和彼此。

- 适合：「今天是第 100 天。」「粉丝破万了。」「新年快乐。」
- 时长：5–7 秒（至少 4 秒）
- 分类：光影质感 · 真 3D · 字效 · 数字 · 庆祝
- 必填：`text`（1–4 个汉字，或最多 6 个数字 / 字母）
- 全部参数：`text`, `color`, `label`, `cue`（说明见 [配方卡](../references/effects/foil_balloon.md)）
- 注意：气质是喜庆的，别用在严肃的句子上。`cue` 太早会被推迟，因为几个气球要依次吹完。透明导出保留气球、丝带、坠子和地上的影子。笔画很密的字鼓起来以后会糊，优先用数字或笔画少的字。

```json
{"scene": "fx", "fx": "foil_balloon", "text": "100"}
```

### `ink_drop` — 墨入清水 · Ink Drop

<img src="../assets/previews/fx/ink_drop.webp" width="480" alt="ink_drop">

两股墨从上面注入清水，往下沉，头部翻卷成蘑菇状的云，边缘拉出一层层薄纱；两种颜色碰到一起慢慢互相渗。云先悬着让人看够，再很快收拢，**落点那一刻收成字**。之后字的笔画下沿一直有细墨丝离开、卷走，画面不会停住。墨的流动是真的流体解算，不是贴图。

- 适合：「先把念头放下」「一张草图开始的」「安静」「2026，慢慢来」
- 时长：5.5–8 秒（至少 4.2 秒）
- 分类：揭晓 · 开场 · 真 3D · 字效 · 关键词
- 必填：`text`（1–4 个汉字，或最多 6 个数字 / 字母）
- 全部参数：`text`, `label`, `colors`, `ground`, `cue`（说明见 [配方卡](../references/effects/ink_drop.md)）
- 注意：每一拍开头要先解算一次流体（显卡上约 3–10 秒），之后每帧才快。笔画特别密的字（如「藏」）单字用，不要四个连排。没有独立显卡或核显的机器会自动用粗网格，只适合看位置。

```json
{"scene": "fx", "fx": "ink_drop", "text": "草图"}
```

### `swarm_morph` — 粒子聚形 · Swarm Morph

<img src="../assets/previews/fx/swarm_morph.webp" width="480" alt="swarm_morph">

几十万颗粒子站成一个立体的字或图形，颗粒看得见，边上有风格色。它从一侧开始松开，粒子拧成一条很长的绸带绕一大圈，再从另一侧倒进下一个形状，**落点时整个形状轻轻一顿、收紧**，最后一小批粒子拖在后面补进来。飞的时候是两种强调色，停下来能看清一颗一颗的珠子。一条拍子里能连着变 2–4 次。

- 适合：「每天一点，365 天，就是千里之行」「二十九万块玻璃搭成一座房子」
- 时长：2 个状态 4–5 秒，3 个 6.5–8 秒，4 个 8.5–11 秒
- 分类：数字变形状 · 真 3D · 数字 · 图标 · 变化
- 必填：`states`（2–4 项：文字、`{icon}` 或 `{svg, viewBox}`）
- 全部参数：`states`, `icon`, `svg`, `label`, `cue`（说明见 [配方卡](../references/effects/swarm_morph.md)）
- 注意：图标要写成 `{"icon": "star"}`，直接写 `"star"` 会当成英文单词。两个落点之间至少留 2.2 秒：飞一次约 1.5 秒，还要停下来让人看清。

```json
{"scene": "fx", "fx": "swarm_morph", "states": ["一滴水", "大海"]}
```

### `snow_globe` — 水晶球 · Snow Globe

<img src="../assets/previews/fx/snow_globe.webp" width="480" alt="snow_globe">

木底座上一只玻璃水晶球，背后是虚化的房间和灯。它被拿起来**摇了一下**，放回桌上；雪在水里打着旋，越转越慢。镜头推向玻璃，直到球里的小山、房子和树占满画面，雪落到屋顶和字上；**落点时字前面的雪散开，窗户亮灯**。球里看到的房间是倒过来的，这是真实的折射。

- 适合：「1851 年，它立在海德公园」「新年快乐」「把这一天留住」
- 时长：5.5–8 秒（至少 3.8 秒）
- 分类：揭晓 · 开场 · 真 3D · 年份 · 节日
- 必填：`text`（1–4 个汉字，或最多 6 个数字 / 字母）或 `image`（剪影图片）
- 全部参数：`text`, `image`, `season`, `label`, `cue`（说明见 [配方卡](../references/effects/snow_globe.md)）
- 注意：这个效果有自己的房间背景，不会显示风格底色，透明导出时只剩水晶球和底座。`image` 用没有抠过的照片时，会是一块立着的长方形牌子。

```json
{"scene": "fx", "fx": "snow_globe", "text": "1851"}
```

### `photo_cloud` — 照片点云 · Photo Cloud

<img src="../assets/previews/fx/photo_cloud.webp" width="480" alt="photo_cloud">

照片先是原样、清楚的一张。它散成约五十万颗带颜色的粒子，每颗退到自己的远近；镜头往里飞，**从粒子中间穿过去**，近处的粒子变成大而软的光斑；另一边的粒子边飞边对齐，落点那一刻又是一张清楚的照片。只给一张时，照片散开、镜头探进去、再合上。

- 适合：「从炉火走到玻璃大厅」「五十年后，这里变成了这样」「回到那张照片里」
- 时长：1 张 5–6 秒，2 张 6–8 秒，3 张 9–12 秒
- 分类：照片 · 真 3D · 回忆 · 对比 · 开场
- 必填：`images`（1–3 张照片的路径）
- 全部参数：`images`, `captions`, `depth`, `cue`（说明见 [配方卡](../references/effects/photo_cloud.md)）
- 注意：大片纯黑或纯色的照片（如太空照）飞行中段会比较空，换成颜色丰富的那张当起点。照片短边最好不小于 1080 px，否则落定后看得出糊。

```json
{"scene": "fx", "fx": "photo_cloud", "images": ["assets/photo.jpg"]}
```

### `thread_weave` — 万缕成线 · Thread Weave

<img src="../assets/previews/fx/thread_weave.webp" width="480" alt="thread_weave">

几千根细线像水里的头发一样从画面外飘进来，一束一束，边走边散；它们绕上字的笔画（或折线），先是毛茸茸的一团绳，**落点那一刻猛地拉紧**，变成一股股拧好的线。丝线的高光顺着绳子走。文字下面留着没收进去的线头，一直轻轻晃。给 `data` 时，这根绳就是折线图，钉子钉在真实数值的位置上。

- 适合：「千丝万缕」「把零散的时间拧成一股」「五年，从 12 涨到 167」
- 时长：5–7 秒（至少 3 秒）
- 分类：数字变形状 · 真 3D · 数据 · 字效 · 走势
- 必填：`text`（1–4 个汉字，或最多 6 个数字 / 字母）或 `data`（3–7 个点 `["名称", 数值]`）
- 全部参数：`text`, `data`, `unit`, `colors`, `label`, `cue`（说明见 [配方卡](../references/effects/thread_weave.md)）
- 注意：笔画很密的字（如「缕」「赢」）四个连排时笔画会粘在一起，改成 1–2 个字。`data` 不支持负数。

```json
{"scene": "fx", "fx": "thread_weave", "text": "千丝万缕"}
```

### `paper_burn` — 纸张燃烧 · Paper Burn

<img src="../assets/previews/fx/paper_burn.webp" width="480" alt="paper_burn">

一张印着旧说法的纸，从一个角烧起来。火线不规则地往里走：先发黄，再焦黑，边上一圈发亮的余烬，烧透的地方是洞；焦边**真的卷起来**，投下影子，碎成黑色的灰片往下掉，带几点火星和一缕烟，火光在纸面上一闪一闪。**落点时，下面那张纸上的关键字完整露出来**。

- 适合：「以前要 1999，现在 0 元」「这份合同作废了」「一场大火把它烧毁了」
- 时长：5.5–8 秒（至少 3.4 秒）
- 分类：揭晓 · 开场 · 真 3D · 对比 · 反转 · 价格
- 必填：`top`（被烧掉的那张：1–6 行文字，或一张图片）、`bottom`（露出来的关键字，最多 8 个汉字）
- 全部参数：`top`, `bottom`, `note`, `from`, `label`, `cue`（说明见 [配方卡](../references/effects/paper_burn.md)）
- 注意：`top` 的字会被烧掉，重要的话要放在 `bottom`。从 `bl` 或 `br` 起火最好看，热气往上走；从上面的角起火会慢一点露出关键字。

```json
{"scene": "fx", "fx": "paper_burn", "top": ["原价", "¥1999"], "bottom": "¥0"}
```

### `silk_unveil` — 丝绸揭幕 · Silk Unveil

<img src="../assets/previews/fx/silk_unveil.webp" width="480" alt="silk_unveil">

一块真的布盖在字上面：一万六千多个点的布料解算，会折、会垂、会自己压住自己。先是一口气吹过来，丝绸贴住字，**数字的轮廓从布底下浮出来**；接着一只角被拽住，整块布从镜头旁边抽走，滑过字的棱角，掉出画面。布离开的那一刻主光打开，字（或产品图）立在石台上。布薄的地方透光，褶子的高光顺着织纹走。

- 适合：「答案是 900 米」「今天正式发布」「就是这个数」
- 时长：5–7 秒（至少 3.2 秒）
- 分类：揭晓 · 开场 · 真 3D · 产品 · 发布
- 必填：`text`（1–4 个汉字，或最多 6 个数字 / 字母）或 `image`（图片路径）
- 全部参数：`text`, `image`, `color`, `material`, `side`, `label`, `cue`（说明见 [配方卡](../references/effects/silk_unveil.md)）
- 注意：打开页面时要先算一遍布料，第一帧约 3–6 秒，之后任何一帧都是直接读结果。揭开之前别在口播里先把答案念出来。

```json
{"scene": "fx", "fx": "silk_unveil", "text": "900米"}
```

### `ball_pour` — 万球成字 · Ball Pour

<img src="../assets/previews/fx/ball_pour.webp" width="480" alt="ball_pour">

四千多颗小球从上面倒进一个透明的空心数字里，每一颗都真的在滚、在挤、在堆。装不进去的弹出来，几颗大的一路滚到镜头前，虚成光斑。写了 `fill` 就只装到那么高：**球面真的停在这个比例上**，一圈细光标出水位。装满时最后一颗落在最高的平处，弹两下停住。

- 适合：「最多占满 64%」「我们已经有 5000 个」「满了」
- 时长：5–7 秒（至少 3.4 秒）
- 分类：物理 · 真 3D · 数据 · 数字 · 占比
- 必填：`text`（最多 5 个数字 / 字母，或 2 个汉字）
- 全部参数：`text`, `fill`, `colors`, `label`, `cue`（说明见 [配方卡](../references/effects/ball_pour.md)）
- 注意：`text` 写了百分比又没写 `fill`，会装满整个数字，看起来像 100%——占比一定要写 `fill`。笔画很细的字体球会很小。

```json
{"scene": "fx", "fx": "ball_pour", "text": "64%", "fill": 0.64}
```

### `slab_shatter` — 子弹时间 · Bullet-Time Shatter

<img src="../assets/previews/fx/slab_shatter.webp" width="480" alt="slab_shatter">

一句错的话刻在一整块厚玻璃上。正确的那一句是实心的金属字，从后面撞上来：裂纹三帧之内跑满整块板，然后**时间几乎停住**，镜头绕着悬空的碎片走 60 度——每一片都有真实的厚度、会折射、带着自己那一块刻字。时间恢复，碎片像雨一样落下、翻滚、堆在地上，只剩正确的那一句立着。

- 适合：「都说玻璃会流，其实不会」「不是要更努力，是要换方法」
- 时长：5.5–7 秒（至少 3.9 秒）
- 分类：物理 · 真 3D · 对比 · 反转 · 辟谣
- 必填：`wrong`（最多 16 个字）、`right`（最多 12 个字）
- 全部参数：`wrong`, `right`, `note`, `material`, `cue`（说明见 [配方卡](../references/effects/slab_shatter.md)）
- 注意：撞上去的瞬间错的和对的两句叠在一起，是故意的；要让观众先读完错的那句，`cue` 前至少留 1.5 秒。

```json
{"scene": "fx", "fx": "slab_shatter", "wrong": "玻璃会慢慢流动", "right": "玻璃不会流"}
```

### `ferrofluid` — 磁流体 · Ferrofluid

<img src="../assets/previews/fx/ferrofluid.webp" width="480" alt="ferrofluid">

一盘黑亮的磁流体，底下有磁铁：尖刺按六角形一根根站起来，高低跟着**配音的音量**走，一圈一圈往外传。然后所有尖刺向中间围成一圈，数字从液体里升上来，带着一身黑油，油从上往下流干净，露出金属。尖刺躺平，液面荡两下，静下来像一面镜子。

- 适合：「磁流体是 1963 年发明的」「一共 61%」
- 时长：5–7 秒（至少 3.4 秒）
- 分类：物理 · 真 3D · 数字 · 年份 · 声音
- 必填：`text`（最多 5 个数字 / 字母，或 2 个汉字）
- 全部参数：`text`, `level`, `material`, `label`, `cue`（说明见 [配方卡](../references/effects/ferrofluid.md)）
- 注意：`level` 是画面节奏，不是数据；要表达一组真实的数请用图表。尖刺只在前半段，数字太早出现就看不到了，`cue` 别小于 2.3 秒。

```json
{"scene": "fx", "fx": "ferrofluid", "text": "1963"}
```

### `domino_run` — 多米诺 · Domino Run

<img src="../assets/previews/fx/domino_run.webp" width="480" alt="domino_run">

三排小骨牌沿着弯道倒过去，每隔一段撞上一块写着原因的大牌：小牌快、大牌慢，「咚」一声躺平，再推下一排。镜头贴着浪头跑，每过一块大牌换一边；牌上的字等整块牌进了画面才顶出来，画面边上不会有半句话。最后一块是一整面墙，正面只有一个问号；它朝镜头倒下来拍在地上，**背面写着结果**。倒下的角度是一块压一块算出来的，不是播动画。

- 适合：「标题平淡 → 没人点开 → 数据更差 → 系统不再推荐」
- 时长：每个原因约 1.5 秒，再加 3.5 秒（至少 3 + 原因数 秒）
- 分类：物理 · 真 3D · 结构 · 因果 · 步骤 · 结论
- 必填：`chain`（1–5 个原因，每个最多 8 个字）、`result`（最多 12 个字）
- 全部参数：`chain`, `result`, `label`, `start`, `cue`（说明见 [配方卡](../references/effects/domino_run.md)）
- 注意：`chain` 要真的有因果，并列的几件事别用它。每块大牌只在镜头里停 1 秒左右，字多了读不完。

```json
{"scene": "fx", "fx": "domino_run", "chain": ["标题平淡", "没人点开"], "result": "不再推荐"}
```

### `jelly_drop` — 果冻字 · Jelly Drop

<img src="../assets/previews/fx/jelly_drop.webp" width="480" alt="jelly_drop">

半透明的果冻字一个一个从上面掉下来：先压扁，再粘着地面拉长，晃着停下来，碰到旁边的字会把它挤开；竖屏四个汉字时分两行同时落下，上一行直接压在下一行身上。每个字是一块真的软体（体积不变，越压越宽），光从背后穿过去，里面有小气泡，有的裹着一粒粒糖，地上是带颜色的光斑。**最后一个落地，其余的都跟着抖一下**，1.6 秒左右安静下来。

- 适合：「果冻」「好软」「一起晃」「好吃」
- 时长：4.5–6 秒（至少 3.2 秒）
- 分类：物理 · 真 3D · 字效 · 关键词
- 必填：`text`（1–4 个汉字，或最多 6 个数字 / 字母）
- 全部参数：`text`, `colors`, `sugar`, `label`, `cue`（说明见 [配方卡](../references/effects/jelly_drop.md)）
- 注意：笔画很密的字（「磁」「繁」）做成透明的会糊在一起，挑笔画少的字，或者写 `"sugar": "all"` 让它不那么透。一行超过四个字符时，竖屏里的字会偏小。落稳以后字会微微塌一点，这是软体本来的样子。

```json
{"scene": "fx", "fx": "jelly_drop", "text": "果冻"}
```

### `monolith` — 巨碑 · Monolith

<img src="../assets/previews/fx/monolith.webp" width="480" alt="monolith">

一块几层楼高的石板立在荒原上，太阳在它背后。整句话是真的凿穿石板的洞：前面几行一开始就透着光，关键词还堵着石头。说到关键词那一刻，石头碎裂掉下来，阳光从字里穿过来，光柱扫过空气和沙地。碑脚下站着一个人，用来看出碑有多大。镜头从低处慢慢往前走，落定后还在很慢地靠近。

- 适合：「时间会给出答案。」「我们选择登月。」
- 时长：5–8 秒（至少 3.2 秒）
- 分类：镜头 · 空间 · 真 3D · 字效 · 金句 · 结论
- 必填：`text`（最多 16 个汉字）
- 全部参数：`text`, `key`, `setting`, `cue`, `birds`, `coat`（说明见 [配方卡](../references/effects/monolith.md)）
- 注意：`key` 必须是 `text` 里的一段原文。一句话超过 10 个字时每个字会变小，能短就短。整个画面很重，一条片子里用一次。

```json
{"scene": "fx", "fx": "monolith", "text": "时间会给出答案"}
```

### `infinity_room` — 无限镜屋 · Infinity Room

<img src="../assets/previews/fx/infinity_room.webp" width="480" alt="infinity_room">

一间六面都是镜子的屋子，中间挂着一个发光的数字，它的倒影一层套一层排到看不见的地方，一层正一层反，越远越暗、越糊、越绿。镜头从两扇镜门之间滑进去，说到关键处，数字开始变化，而且从最近的那个一层一层往远处变——就像光走过去需要时间。旁边有一个人的剪影，也被照出无数个。

- 适合：「从 1200 步到 3000 步。」「背后是 40 万人。」
- 时长：5–7 秒（至少 3.6 秒）
- 分类：镜头 · 空间 · 真 3D · 数字 · 对比 · 增长
- 必填：`text`（最多 6 个字），或 `from` 加 `to`
- 全部参数：`from`, `to`, `unit`, `text`, `label`, `colors`, `cue`（说明见 [配方卡](../references/effects/infinity_room.md)）
- 注意：数字最多约 8 位，更长请换单位（1.2 亿）。画面里全是重复的数字，这一拍不要再放别的数字。中间经过的数是动画，不是数据。

```json
{"scene": "fx", "fx": "infinity_room", "from": 1200, "to": 3000}
```

### `popup_book` — 立体书 · Pop-up Book

<img src="../assets/previews/fx/popup_book.webp" width="480" alt="popup_book">

一本布面精装书放在木桌上，旁边有铅笔、纸屑和一杯咖啡。封面翻开，纸做的房子、山、舞台从两页之间立起来：每一片纸都按书页的夹角算位置，和真的立体书一样，书一合就能收平。纸片有厚度，看得见粘在书页上的纸舌和拉条；书页停下时，后排的纸片晚一点到，还会抖几下。翻到下一页时，这一页先折回去，下一页再立起来。

- 适合：「工厂造出了火箭，全世界在看，他们坐在电视机前。」
- 时长：每页 2.8–3.5 秒（至少 1.9 秒）
- 分类：镜头 · 空间 · 真 3D · 故事 · 清单
- 必填：`title`（最多 10 个字）、`spreads`（2–4 页，每页 `scene` 和 `title`）
- 全部参数：`title`, `spreads`, `spreads[].scene`, `spreads[].title`, `spreads[].text`, `spreads[].at`（说明见 [配方卡](../references/effects/popup_book.md)）
- 注意：场景只有这七种，是示意，不是实景；选和这句话对得上的那一种，对不上就用照片类效果。页面上的一句话是躺在纸上的，超过 10 个字会变小。

```json
{"scene": "fx", "fx": "popup_book", "title": "1969年的夏天", "spreads": [{"scene": "工厂", "title": "造火箭"}, {"scene": "家", "title": "电视机前"}]}
```

### `paper_plane` — 纸飞机 · Paper Plane

<img src="../assets/previews/fx/paper_plane.webp" width="480" alt="paper_plane">

一张写着字的航空信纸自己折起来：七道真的折痕，一道接一道，折成纸飞机。飞机起飞，穿过一片撕纸做的云海，依次飞过 2–5 个折纸做的地标；每到一个地标，它的名字用线吊下来，只有当前这一站是亮的。镜头跟着飞机倾斜、从云边擦过去。最后飞机落在一张横格纸上，停在一个很大的词前面，影子和飞机碰到一起。

- 适合：「从上海出发，经过三个城市，最后回家。」「16 日发射，20 日登月，最后回家。」
- 时长：9–14 秒（至少 6 秒；每站约 1.6 秒，放得下的最短时长是 2.7 + 1.15 × 站数）
- 分类：镜头 · 空间 · 真 3D · 步骤 · 故事 · 结尾
- 必填：`letter`（最多 20 个字）、`stops`（2–5 站）、`end`（最多 6 个字）
- 全部参数：`letter`, `stops`, `stops[].shape`, `end`, `time`, `loop`, `cue`（说明见 [配方卡](../references/effects/paper_plane.md)）
- 注意：飞机接近一站的时候会短暂挡住站名的一角，到站时让开。5 站需要 14 秒左右，时间不够会报错。

```json
{"scene": "fx", "fx": "paper_plane", "letter": "登上月球，再平安回来", "stops": ["16日发射", "20日落月"], "end": "回家"}
```

### `gallery_walk` — 美术馆长廊 · Gallery Walk

<img src="../assets/previews/fx/gallery_walk.webp" width="480" alt="gallery_walk">

几间连在一起的展厅：橡木地板打过蜡、映着模糊的倒影，天窗是冷光，每件作品上方一盏暖色的轨道射灯，灯光在墙上画出一个锥形，画框在墙上投下影子。镜头像一个观众：走到作品前停下、灯亮起来，看一会儿，转身穿过旁边的门洞走进下一间，墙的颜色也跟着换。前面一间里总有另一个观众的背影，没有对上焦。

- 适合：「三张照片，讲完一件事。」「他开过三家店。」
- 时长：每件 2.5–3 秒（至少 1.7 秒）
- 分类：镜头 · 空间 · 真 3D · 照片 · 清单 · 案例
- 必填：`items`（3–6 项，每项 `media` 和 `title`）
- 全部参数：`items`, `items[].media`, `items[].title`, `items[].note`, `items[].at`, `walls`（说明见 [配方卡](../references/effects/gallery_walk.md)）
- 注意：照片会被裁成接近方形，主体要在中间。照片里本来就有很多字的不适合。

```json
{"scene": "fx", "fx": "gallery_walk", "items": [{"media": "assets/before.jpg", "title": "开工"}, {"media": "assets/photo.jpg", "title": "一半"}, {"media": "assets/after.jpg", "title": "完工"}]}
```

### `time_tunnel` — 时间隧道 · Time Tunnel

<img src="../assets/previews/fx/time_tunnel.webp" width="480" alt="time_tunnel">

一条深色的隧道，两边是一圈一圈的光，一圈就是固定的年数（1 年、2 年、5 年……自动选）。镜头沿着地面往前冲，光圈被拉成线；到了一个年份就慢下来，停在一道金属门前：年份立在门上，门板上是那一年的一句话，也可以是一张照片。然后门打开，接着往下一个年份走。门和门之间的距离按真实年份画，隔 20 年就真的比隔 1 年远 20 倍。最后一道门旁边站着一个人。

- 适合：「从 1957 年的第一颗卫星，到 1969 年登上月球。」
- 时长：每道门 2–2.6 秒（至少 1.55 秒，保证每道门都有约 1 秒是清楚、几乎不动的）
- 分类：镜头 · 空间 · 真 3D · 时间线 · 年份 · 清单
- 必填：`items`（3–12 项，每项 `year` 和 `text`，从早到晚）
- 全部参数：`items`, `items[].year`, `items[].text`, `items[].media`, `items[].focus`, `items[].at`, `colors`（说明见 [配方卡](../references/effects/time_tunnel.md)）
- 注意：间隔相差太大（比如隔 1 年和隔 2000 年放在一起）会报错，请拆成两拍。照片别放字多的图，门上还要压一句话。

```json
{"scene": "fx", "fx": "time_tunnel", "items": [{"year": 1957, "text": "第一颗人造卫星"}, {"year": 1961, "text": "人第一次绕地球飞行"}, {"year": 1969, "text": "人第一次落在月球"}]}
```

### `sea_mirror` — 海上立字 · Sea Mirror

<img src="../assets/previews/fx/sea_mirror.webp" width="480" alt="sea_mirror">

黄昏（或清晨、夜晚）的海面上立着几个房子那么高的字，下面一行直接站在水里，上面一行用钢架撑着。一道涌浪过来，在字脚下碎成白沫，把字打湿；水退下去之后，字的边缘一个一个亮起来，灯光拉长在水面上，天上出现第一颗星。前面有一条小船，船夫提着灯，用来看出字有多大。第二行小字在灯亮的前后从水里升起来，浮在水面上，小船让开它。

- 适合：「把日子过慢一点。」「他们平安回来。」
- 时长：5–8 秒（至少 3.6 秒）
- 分类：镜头 · 空间 · 真 3D · 字效 · 金句 · 结尾
- 必填：`text`（最多 8 个字）
- 全部参数：`text`, `sub`, `time`, `light`, `cue`（说明见 [配方卡](../references/effects/sea_mirror.md)）
- 注意：字越少越好看，2–4 个字最好。字要等灯亮了才最清楚，所以关键词别放在这一拍的第一秒。

```json
{"scene": "fx", "fx": "sea_mirror", "text": "平安回来"}
```

## 转场

写在下一个 beat 上：

```json
{"scene": "statement", "text": "但是，硬币还有另一面", "tr": "cube_turn", "t": "@硬币"}
```

借画面内容或物体完成的转场，按这句话的意思选；能改的参数（`tr_dur` 时长等）见各自的配方卡：

| 转场 | 适合 | 时长 |
|---|---|---|
| [`paint_wipe`](../references/effects/paint_wipe.md) | 节奏快的转段、手作感 | 剪辑点前后约 0.3 + 0.6 秒 |
| [`whip_carry`](../references/effects/whip_carry.md) | 前一拍的结论要带进下一拍（「加盟费只占 2.5%」→ 下一拍拆收入） | 剪辑点前后约 0.3 + 0.6 秒 |
| [`shape_match`](../references/effects/shape_match.md) | 前后两拍有形状呼应（圆章 → 纸条、圆环 → 卡片） | 剪辑点前后约 0.3 + 0.6 秒 |
| [`paper_tear`](../references/effects/paper_tear.md) | 换章、换话题、拼贴感的片子 | 剪辑点前后约 0.3 + 0.6 秒 |
| [`anchor_match`](../references/effects/anchor_match.md) | 同一个数字 / 词换一种讲法：大数字揭晓 → 拆解卡片 | 16 帧（30 fps 约 0.53 秒） |
| [`through_glyph`](../references/effects/through_glyph.md) | 标题里有带封闭字腔的字：数字 0 6 8 9、字母 A B D O P Q R、汉字 口 日 目 回 田 四 中 | 0.7 秒（剪辑点前 0.43 + 后 0.27） |
| [`object_wipe`](../references/effects/object_wipe.md) | 上一拍是一张卡片 / 一张截图 / 一个大数字，下一拍是它的展开 | 0.6 秒（剪辑点前 0.43 + 后 0.17） |
| [`chart_morph`](../references/effects/chart_morph.md) | 图表接图表：占比环 → 分项柱子、单根柱子 → 拆解卡片、卡片 → 圆环 | 0.65 秒（剪辑点前 0.21 + 后 0.44）+ 最多 0.8 秒交接 |
| [`grid_flip`](../references/effects/grid_flip.md) | 换一个话题、换一组数据：要一个明显的「翻篇」，又想让两拍的内容都看得见 | 0.8 秒（剪辑点前后各 0.4） |
| [`liquid_mask`](../references/effects/liquid_mask.md) | 柔和的换场：情绪、生活、产品质感；上一拍有明确的运动方向时最顺 | 0.6 秒（剪辑点前后各 0.3） |
| [`slice_shuffle`](../references/effects/slice_shuffle.md) | 节奏快、两拍是并列的两件事；音乐卡点的位置 | 0.5 秒（剪辑点前后各 0.25） |
| [`page_peel`](../references/effects/page_peel.md) | 翻到下一章、下一个清单项；纸张、手账、杂志类风格最自然 | 0.7 秒（剪辑点前后各 0.35） |
| [`focus_pull`](../references/effects/focus_pull.md) | 安静、抒情的段落；回忆、转折；两拍颜色有关联 | 0.6 秒（剪辑点前 0.33 + 后 0.27） |
| [`field_cascade`](../references/effects/field_cascade.md) | 换章节、换角度：「好，我们换个角度。」两拍之间要一个干净利落的「翻篇」，又想让观众的眼睛一直钉在标题上 | 0.7 秒（剪辑点前后各一半，标题停留的拷贝再淡出 0.2 秒） |
| [`cube_turn`](../references/effects/cube_turn.md) | 转折、对比、另一面：「但是，硬币还有另一面。」 | 0.75 秒（转动占 78%，其余是回弹） |
| [`parade_push`](../references/effects/parade_push.md) | 一群人 / 一堆东西涌进来：「然后，一大批跟风的人就来了。」 | 1.0 秒（剪辑点 = 接触那一帧；之后 0.25 秒归位） |
| [`clock_wipe`](../references/effects/clock_wipe.md) | 跟时间有关的切换：「三个月以后……」「一年过去了」 | 0.7 秒（0.6 秒扫一圈 + 0.1 秒表针淡出） |
| [`occluder_pass`](../references/effects/occluder_pass.md) | 换地点、换时间、平行叙事：「同一时间，另一边……」 | 0.7 秒（前景物的中心在剪辑点正好经过画面中央） |
| [`out_of_screen`](../references/effects/out_of_screen.md) | 从线上到线下、从屏幕里到现实里：「从手机里的一个链接，变成你手上真金白银的订单。」 | 1.0 秒（浮起 0–0.42 · 屏幕后倒 0.3–0.74 · 飞行 0.62–0.92 · 落位到结束；剪辑点在中间） |
| [`silk_sweep`](../references/effects/silk_sweep.md) | 换一种心情、揭晓、从问题到答案：「其实，答案一直在这儿。」 | 1.30 秒（剪辑点前 0.60、后 0.70） |
| [`ball_flood`](../references/effects/ball_flood.md) | 数量多、热闹、开心的转折：「然后，订单就来了。」 | 1.36 秒（剪辑点前 0.62、后 0.74） |
| [`blast_doors`](../references/effects/blast_doors.md) | 分界线、规则、上锁和解锁：「这一步没过，后面全都不算。」 | 1.40 秒（剪辑点前 0.62、后 0.78） |
| [`paper_storm`](../references/effects/paper_storm.md) | 资料、文件、数据很多：「我把这些报告全看了一遍。」 | 1.32 秒（剪辑点前 0.66、后 0.66） |
| [`ring_portal`](../references/effects/ring_portal.md) | 进入下一章、放大细节、「我们进去看看」 | 1.16 秒（剪辑点前 0.82、后 0.34） |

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
| `field_cascade` | <img src="../assets/previews/fx/tr_field_cascade.webp" width="240"> | 色场接替 · Field Cascade（两块纯色先后扫过，上一拍的标题留在原地，边缘扫到哪里颜色就换到哪里） |
| `cube_turn` | <img src="../assets/previews/fx/tr_cube_turn.webp" width="240"> | 立方体转面 · Cube Turn（画面是立方体的一面，转 90°，下一拍在相邻的那一面上） |
| `parade_push` | <img src="../assets/previews/fx/tr_parade_push.webp" width="240"> | 队列推出 · Parade Push（一排物件列队走进来，把上一拍的标题挤出画面，再停成下一拍的排列） |
| `clock_wipe` | <img src="../assets/previews/fx/tr_clock_wipe.webp" width="240"> | 时钟擦除 · Clock Wipe（一根表针绕着上一拍的重点转一圈，扫过的地方露出下一拍） |
| `occluder_pass` | <img src="../assets/previews/fx/tr_occluder_pass.webp" width="240"> | 前景掠过 · Occluder Pass（一根虚焦的柱子 / 叶子 / 卡片贴着镜头滑过，它后面已经是下一拍） |
| `out_of_screen` | <img src="../assets/previews/fx/tr_out_of_screen.webp" width="240"> | 冲出屏幕 · Out of Screen（上一拍缩成手机或浏览器里的画面，屏幕里的一件东西飞出来落进下一拍） |
| `silk_sweep` | <img src="../assets/previews/fx/tr_silk_sweep.webp" width="240"> | 丝绸掠过 · Silk Sweep（真 3D：一整块缎子被拉过镜头，盖满时换拍，布边甩开露出下一拍） |
| `ball_flood` | <img src="../assets/previews/fx/tr_ball_flood.webp" width="240"> | 彩球淹没 · Ball Flood（真 3D：大小不一的球从下面涌上来堆满画面，脚下的地板打开，球掉光就是下一拍） |
| `blast_doors` | <img src="../assets/previews/fx/tr_blast_doors.webp" width="240"> | 机械闸门 · Blast Doors（真 3D：两扇带齿的厚钢门撞在一起，手轮转动、钢销锁死，再开锁拉开就是下一拍） |
| `paper_storm` | <img src="../assets/previews/fx/tr_paper_storm.webp" width="240"> | 纸片风暴 · Paper Storm（真 3D：一阵风卷着几百张纸扑来，最后一张拍在镜头上，掀走后是下一拍） |
| `ring_portal` | <img src="../assets/previews/fx/tr_ring_portal.webp" width="240"> | 圆环穿越 · Ring Portal（真 3D：一个金属圆环停在画面前，环里已经是下一拍，镜头从中间穿过去） |
