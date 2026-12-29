# 输入范围：每个效果、每个场景能吃什么素材

素材不会总是刚好合适：字有长有短，条目有多有少，图片有横有竖，有时还是一段视频。这里写清楚每个参数能接受什么，以及超出范围时会发生什么。所有规则都在构建时（Python）算好，渲染结果每次都一样。

实现见 `scripts/h9/fit.py`，验证见 `scripts/stress.py`（每个效果、每个场景都用极端输入横竖屏各跑一遍，结果写在 `examples/stress/report.md`）。

## 通用规则

### 文字（所有标题、标签、字幕）

- **能写的形式**：字符串；`"第一行|第二行"`（`|` 是强制换行）；或字符串列表（等同于用 `|` 连起来）。`*强调*` 在换行后依然成对保留。
- **排版顺序**（`fit.fit_text`）：
  1. 先在一行里放到尽量大，但不超过这个元素的最大字号；
  2. 放不下时，按词换行，最多到这个元素的行数上限。用 jieba 分词，词不会被拆开；标点不会出现在行首；多一行必须换来大 25% 以上的字号才值得；
  3. 到了最小字号还放不下，最后一行才加省略号「…」。
- **字宽估算**：汉字 1em；拉丁大写字母和数字 0.64em，小写字母 0.54em，空格 0.28em；等宽字体中英文统一按 0.6em 算。实际排版会再留 4% 的余量。
- 下表里的 **「字」**，指不超过这个长度时版式和默认一样，超出后开始缩小或换行。

### 图片和视频

- 任何比例都可以（横、竖、方、全景）。
- 默认按 `object-fit: cover` 铺满，可以用 `focus` 指定焦点，避免主体被裁掉：写 `"30% 40%"`、`[30, 40]` 或 `{"x": 30, "y": 40}` 都行。
- 只有当图片比例和画框相差 3.4 倍以上时（比如 4:1 全景放进竖屏），才改为「模糊铺底 + 完整原图」。依赖坐标的效果（视差、穿梭、标注）始终用铺满，因为坐标指的是画面位置。
- **视频**：凡是标注了「支持视频」的参数，都可以直接给 `.mp4`、`.mov`、`.webm`、`.m4v`。视频会作为计时的媒体层放在效果下面，和其他媒体一样逐帧对时。`video_start` 设置从原片第几秒开始取。

### 列表

- 字符串、`a|b|c`、列表都可以。
- 超过上限的部分会被截掉。上限写在下表里。

## 效果（`scene: "fx"`）

| 效果 | 参数 | 接受的范围 | 超出范围时 |
|---|---|---|---|
| `pop` `apple_blur` `flip3d` | `text`、`sub` | 1 字到一整句；最多 3 行；默认字号 15vmin | 缩小字号并换行；逐字错开的总时长不超过本拍时长的 45% |
| `mask_up` | `text`、`sub` | 最多 4 行，`\|` 强制换行 | 同上 |
| `tracking` | `text`、`sub`、`spread` | 最多 2 行；每行围绕自己的中心收拢 | 字越多，散开的距离越小 |
| `blur_focus` | `text` | 有空格时按空格分词，没有空格时用 jieba 分词；最多 3 行 | 出现顺序用固定种子打乱，每次渲染都一样 |
| `typewriter` | `text` | 等宽字体，最多 4 行 | 打字速度自动加快，在本拍 70% 的时间内打完 |
| `scramble` | `text`、`pool` | 等宽字体，最多 3 行 | 每格解码时间按字数压缩 |
| `write_on` | `text` | 最多 3 行；手写体描边后填色 | 画布随最长一行变宽，最宽 86%，高度不超过 64% |
| `slice_text` `shine` `glitch` `impact` `neon` | `text`（`impact` 另有 `sub`） | 最多 3 行 | 缩小字号 |
| `burst` | `text` | 最多 2 行，放在放射线中间 | 缩小字号 |
| `diffuse` | `text`、`sub`、`colors` | `colors` 1–5 个 | 只取前 5 个 |
| `ghost_type` | `ghost`、`text`、`sub` | 背景字 1–10 字（字越多字号越小，可以出血）；前景字最大 7vmin，最多 3 行 | 背景字按设计允许溢出画面 |
| `lockup` | `text`、`sub`、`notes` | `notes` 0–4 条：横屏放在四个角，竖屏排在标题下面 | 只取前 4 条 |
| `odometer` | `value`、`unit`、`sub`、`zh` | 整数、小数、负数，字符串原样显示；数字自动加千分位；`zh:true` 时换算成万、亿 | 位数越多，字号越小 |
| `stomp` | `words` 或 `text` | 1–12 个词；长词自动拆成 2 行；只给 `text` 时自动分词 | 只取前 12 个；每个词的节拍自动压缩 |
| `notify` | `items` | 1–6 条，写法任选：`"应用：消息"`、`[应用, 消息]`、`{app, text}`；消息最多 2 行 | 整组按高度等比缩小；超出 2 行显示省略号 |
| `triple` | `labels`、`icons` | 1–5 个，图标依次是点赞、投币、收藏、转发、评论 | 图标和间距按个数缩放 |
| `lower3` | `text`、`sub` | 名字 1 行，最大 7vmin；身份说明最多 2 行 | 缩小字号 |
| `cartoon` | `text` | 最多 2 行 | 缩小字号 |
| `gooey` | `labels` | 0–2 个词，跟着两个球一起移动 | 缩小字号 |
| `callout` | `image` 或 `video`（支持视频）、`focus`、`x`/`y`/`text`/`sub`，或 `points: [{x,y,text,sub}]` | 1–4 个标注点；点在画面右侧三分之一时标签朝左，在顶部时朝下；标签字号按长度缩小 | 只取前 4 个点 |
| `plate` | `image` 或 `video`（支持视频）、`focus`、`text` | 任何比例；文字最多 3 行 | 极端比例改为模糊铺底 |
| `parallax` | `plate`/`image`/`video`（支持视频）、`fg`（可选的透明抠图）、`text`、`focus` | 标题最多 2 行，夹在两层之间 | 有 `fg` 时始终铺满，保证抠图对位 |
| `portal` | `image`/`video` → `image2`/`video2`（都支持视频）、`x`、`y`、`focus`、`focus2` | A、B 可以是任何比例 | 始终铺满（洞的位置是画面坐标） |
| `mosaic` | `images` | 1–24 张，任何比例。不到 12 张时，铺 12 格并换着裁不同局部；12 张以上每格一张，网格按张数重排；最后推进到中间偏右的一格 | 只取前 24 张 |
| `collage` | `images`、`text` | 1–9 张，每张保持自己的比例（普通横图统一印成 3:2）。1–3 张用设计好的错落版式，4 张以上用带抖动的网格 | 只取前 9 张 |
| `match_cut` | `images`、`text` | 0 到任意多张，轮流使用；文字最多 2 行，最大 20vmin | 没有图时只切色块和字体 |
| `dual` | `img_h`、`img_v`（缺一个就两边用同一张）、`focus`、`text` | 任何比例 | 铺满裁切 |

**每一页的语境层**（`line`、`topic`、`src`、`host`）：
- 字幕 `line` 最多 2 行，横屏从 40px、竖屏从 44px 开始缩小，最小到 28px；
- 页脚的出处过长时显示省略号。

**插件效果**（`scripts/h9/fx/*.py`，由效果作者维护）：输入范围写在各自的文件和交接说明里。`python3 scripts/stress.py --plugins` 会用 `examples/aefx/variants.json` 里的变体测试它们。

## `press` 财经刊的场景

| 场景 | 参数 | 接受的范围 | 超出范围时 |
|---|---|---|---|
| `hook` | `price`、`value`、`unit`、`unit2`、`item`、`item_en`、`kicker`、`sub` | `price` 任意短串（¥4、$19.9）；`value` 整数、小数或字符串，计数器的小数位与原值一致；`item` 最多 2 行；`sub` 最多 2 行 | 数字按位数缩小，单位按长度缩小 |
| `stores` | `a{name,n}`、`b{name,n}`、`per`、`rows`、`unit`、`diff`、`legend`、`per_label`、`title` | 任意两个数（12 对 3000、850 对 920、百万级都可以）。点的单位自动取 1/2/5×10ⁿ，使点数落在 40–640 之间；行数自动定；多出来的列在较大的一方点亮；差值自动算出 | 标题限 1 行（缩小到 40px，再长才加省略号）；名字和数字按块宽缩小 |
| `turn` | `q`、`pre`、`struck` | 任意长度。放不进一行时，`pre` 和被划掉的部分各占一行；`q` 最多 2 行 | 缩小字号 |
| `split` | `pct`（0.1–99.9）、`items`（1–5 个，`[图标, 字]` 或只写字）、`pl_pre`、`pl`、`pl_sub`、`total`、`small{q,label,tag}`、`title` | 小数位与原值一致；小的那段可以是任何宽度，推进镜头始终对准它的中心；`pl` 和 `label` 最多 2 行；红条太窄放不下 `total` 时省略不画 | 标签字号按总宽度缩小；竖屏标签可以折成两行 |
| `chain` | `nodes`（3–7 个，每个 `{name, sub, icon}`）、`hot`、`title`（`a\|\|b` 表示两句交替出现）、`bracket` | 节点大小和间距按个数计算；名字按间距缩小 | 只取前 7 个 |
| `wheel` | `stations`（3–6 个）、`big`、`q`、`sum`、`center` | 站点等分圆周；彗星依次经过 `at_more`、`at_mat`，之后每站隔 0.75 秒；`big` 最多 2 行；`sum` 最多 4 行，位置跟着 `big` 下移 | 只取前 6 个 |
| `thesis` | `l1`、`em`、`l2`、`struck` | `l1` 横屏最多 2 行、竖屏最多 3 行，`em` 的红色底条跟着换行；`l2` 最多 2 行，位置跟着 `l1` 下移 | 缩小字号 |
| `outro` | `title`、`sub`、`cta` | `title` 最多 2 行，`sub` 和 `cta` 位置跟着下移 | 缩小字号 |

**镜头**：每一页都有推拉调度。推镜幅度上限 1.08，同时以不吃掉左右边距为限（竖屏约 1.03，横屏约 1.065）；页面最上面的小标题不会滑到页眉线下面；左右边距始终留在画面里。

## `poster` 瑞士海报的场景

| 场景 | 参数 | 接受的范围 |
|---|---|---|
| `hundred` | `pre`、`big`、`count`、`en` | `count` 任意整数，补零位数跟着位数走；`big` 最多 3 行，高度不会压到矩阵；`en` 在本栏内换行 |
| `problem` | `big`、`q`、`claim`、`strike` | `big` 最多 2 行；`claim` 最多 3 行，被划掉的部分在哪一行都能找到 |
| `quote` | `year`、`who`、`who_sub`、`q1`、`q2`、`q3`、`en` | 年份可以是任何短串；引语逐行按栏宽缩小；英文原文最多 5 行，缩到页脚时自动算出缩放比例 |
| `price` | `left`、`right`（各为 `[词, 说明]`） | 两栏用同一个字号，按较长的一侧缩小 |
| `keep` | `frames`（2–36）、`keep_i`、`a`、`b` | 帧网格按数量取 3、4 或 6 列；计数器跟着帧数走 |
| `thesis` | `big`、`rest`、`mo` | `big` 最多 2 行，不会压到 `rest`；`rest` 最多 3 行 |
| `outro` | `title`、`sub`、`mo` | 按整栏宽度缩小 |

## 0.6 新增效果

每个效果一个文件，在 `scripts/h9/fx/`。各示例文件夹里的 `variants.json` 是故意换了输入的样例；`python3 scripts/stress.py --plugins` 会把它们和 `examples/stress/targets/*.json` 一起跑一遍。

新效果放进一条示例以后，再跑一次 `python3 scripts/h9/panes.py --write`：它量出哪些效果和口播人同屏时可以放大，写进 `scripts/h9/pane_fits.json`（约 6 分钟）。没量过的效果按完整的 16:9 排，字小一点，但不会被切。

### 按数量换动效 `media`

| 效果 | 参数 | 接受的范围 | 超出范围时 |
|---|---|---|---|
| `media` | `items`（图片路径、视频路径或 `{src\|video, caption, focus, fit}`，可混放）· `hl` · `t_hl` · `count_label` | 0 到 2000 张，任意比例。0 张：骨架占位；1 张：整屏推进（比例不合时变成卡片压在自身模糊底上）；2 张：斜切对决 + 滑杆；3 张：发牌、扇开、拎出一张；4–6 张：杂志式拼版；7–24 张：照片墙拼合、平移、飞向高亮那张；25–99 张：马赛克翻转 + 推镜 + 焦点转移；100 张以上：从一张图拉远成一片画海 + 计数器 | 1–24 张时视频真实播放（7–24 张默认同时播 6 段）；25 张以上视频显示静帧；100 张以上用构建时拼好的缩略图集 |

### 引用 `cite_*`

| 效果 | 参数 | 接受的范围 | 超出范围时 |
|---|---|---|---|
| `cite_pdf` | `pdf`、`page`（或按 `quote` 自动找页）、`quote`、`box`、`cite` | 真实 PDF（需要 PyMuPDF）；引文按原文定位，可跨行；扫描件用 `box` 手动框 | 找不到原文时报错并列出候选页 |
| `cite_paper` | `title`、`authors`、`venue`、`year`、`id`、`abstract`、`hl`、`figure`、`cites` | 作者 1–50+ 人，太多时显示前几位 + 「等 N 人」；摘要高亮一处 | 标题最多 3 行 |
| `cite_article` | `outlet`、`headline`、`dek`、`byline`、`date`、`excerpt`、`hl`，或 `image`（截图）+ `box` | 字段排版或截图滚动高亮；媒体名只显示文字 | 摘录过长时滚动到高亮处 |
| `cite_quote` | `quote`、`translation`、`name`、`role`、`source`、`date`、`portrait` | 一句话到一段；中英双语；没有头像时用首字母章 | 引语按长度缩小字号 |
| `cite_post` | `name`、`handle`、`text`、`time`、`counts`、`avatar` | 平台中立的帖子卡；互动数自动换算万 / 亿 | 正文最多 8 行 |
| `cite_video` | `video`、`title`、`source`、`tc`、`caption` | 横屏或竖屏视频，真实播放；进度条和时间码 | 片段比拍短就停在最后一帧 |
| `cite_stack` | `sources`（1–5 个）、`verdict` | 每个信源可标一致 / 不符 / 存疑 | 超过 5 个折叠 |

### 结构

| 效果 | 参数 | 接受的范围 | 超出范围时 |
|---|---|---|---|
| `list_stack` | `items` · `title` · `style` | 1–14 条（16:9 超过 5 条、9:16 超过 7 条分两栏），每条 1 字到一句，同一字号最多 2 行；"要点：说明" 自动拆成主行 + 小字 | 超过 14 条截断；标题从中间大字缩成角标 |
| `steps` | `items` · `title` · `hl` | 2–12 步，6 步以内一行（竖屏一列），之后蛇形两行（两列），连线绕开标签 | 标签最多 3 行、说明 2 行，同一字号 |
| `ranking` | `items`（第 1 名在前）· `unit` · `hide_top` | 2–15 条（16:9 超过 8 条、9:16 超过 10 条分两栏）；数值可有可无，全都有才画条；百万以下显示精确值并滚动计数，百万以上用万/亿 | 第 1 名先翻成问号卡，再翻开 |
| `term_card` | `term` · `reading` · `pos` · `definition` · `example` · `source` | 术语 1–14 字（1–2 行），释义最多 4 行（*关键词* 被马克笔划出），例句最多 2 行 | 只有术语也能成页 |
| `word_swap` | `pre` · `words` · `post` · `mode` | 2–8 个词，长短不一（槽位随词变宽）；整句放不下时前半句单独一行；`replace` 为「不是 A，是 B」 | — |
| `pros_cons` | `pros` · `cons` · `labels` · `verdict` | 每边 1–8 条，两边可以不一样多；横屏左右、竖屏上下 | 结论最多 2 行 |
| `quadrant` | `items`（x、y 为 0–100）· `x_axis` · `y_axis` · `quads` · `hl` | 1–12 个点，标签自动避让点、轴线和轴标签 | 象限名放在图外四角 |
| `countdown` | `from` · `to` · `question` · `reveal` | 2–12 下，问题和答案最多 2 行 | 不给 `reveal` 就停在最后一个数字 |
| `chapter_bar` | `chapters` · `hl` · `now` | 2–8 章，标题最多 2 行；横屏一条进度条，竖屏竖轨 | — |

### 数据和表格

| 效果 | 参数 | 接受的范围 | 超出范围时 |
|---|---|---|---|
| `table` | `rows` 或 `csv`+`cols`+`limit`；`title` `note` `hl_row`（序号或首列文字）`hl_col`（序号或表头）`hl_cell` [r,c] `t_hl` `compact` `paren` `transpose` `max_rows` | 2×2 到 8×12+；数字列自动识别、右对齐、逐个计数；单列 ≥10 万自动换 万/亿 并写进表头；负数 −x（`paren`: (x)）；% 保留；文字 1 字到短语 | 字号按框解出（最小 1.5vmin）；超过 `max_rows`（横 10 / 竖 12）折成「…还有 N 行」，高亮行保留；竖屏宽表自动转置 |
| `statement_table` | `items` [[科目, 值或[值…], kind, 同比]] 或 dict（`indent`）或 `csv`（首列科目，每期一列，可选 kind 列）；`cols` `title` `period` `unit` `hl` `hl_note` `t_hl` `dec` | 2–16 行；1–3 期；kind = line / sub（单线小计）/ total（双线合计）；负数记作 (x)；同比列可选 | 超过 16 行截断；字号按行数缩（最小 1.4vmin）；竖屏备注挂到卡片下沿 |
| `waterfall` | `steps` [[名, 值, kind]]（start / delta / sub / end；sub、end 值可空=自动算）或 `csv`+`x`+`y`（空格=自动合计，可选 kind 列）；`unit` `dec` `title` `note` `readout` `orient` `compact` | 3–12+ 步；正负步；小计任意位置；跌破零；大数自动 万/亿 | 步多或标签长（横 >9、竖 >6）自动改横向瀑布 |
| `scale_compare` | `mode` laps / units / area；`ratio`（或 `value`+`ref_value`）`head` `ratio_label` `basis` `method` `icon`（container field earth building car person cup phone box ship plane dam coin）`a_label` `b_label` `unit_name` `dec` | ratio 0.01 到 10 万+ | units：>120 个时每个图标代表 ×10/×100 并加图例；laps：最多画 24 圈并注明；area：小方块最小 1.2vmin 仍可见 |
| `bar_race` | `labels`+`series` {名:[值…]} 或宽表 `csv`（首列时间；`transpose`: 实体在行）；`top` `hl` `unit` `dec` `title` `note` `compact` | 2–12 个实体、2–20 个时间点；负值按 0；大数 万/亿 | 超过 `top`（横 10 / 竖 8）的在下方等待，升进来时滑入；时间预算平分到每一步（移动 62% + 停留） |
| `stacked_bars` | `labels`+`series` 或宽表 `csv`+`series_cols`；`hl` `percent` `unit` `dec` `title` `note` `orient` `total_col` / `totals` | 2–12 个类别、2–6 个系列；100% 堆叠；段内数字放得下才显示 | 类别多或标签长自动横排；超过 6 个系列截断 |
| `formula` | `lhs` `terms` [[名, 值]] `ops` `result` `unit` `dec` `note` `t_flip` `t_result` | 1–5 项，任意运算符；结果为数字（计数）或文字 | 一行放不下（或竖屏）时左边单独一行 |
| `bars_csv` | `csv` `x` `y` + `bars` 的全部参数；`sort`（desc/asc/keep）`limit` `scale` | 任意两列表 | 类别不是时间（品牌、城市）默认从大到小并高亮第一（不出增长角标）|
| `line_csv` | `csv` `x` `y` + `line_draw` 的全部参数；`limit`（最后 N 行）`scale` | 任意两列表 | — |

### 截图、录屏、代码

| 效果 | 参数 | 接受的范围 | 超出范围时 |
|---|---|---|---|
| `scroll_shot` | `image`、`stops`、`frame`、`toc` | 长图 1:1–1:20、横图都行；停点 0–8 个，可按标题 / 找字 / 坐标；标签任意长 | 超过 16000 px 自动缩小；滚不动的图改为推近到停点；不给停点就匀速滚完 |
| `screencast` | `video`、`clicks` 或 `clicks_json`、`steps`、`hl` | 横竖录屏；点击 0–12 次；步骤 0–8 条 | 没有点击就慢推；点击间隔超过 2.6 秒先拉远再推近；录屏比拍短就停在最后一帧 |
| `spotlight` | `image` 或 `video`、`boxes`、`frame` | 任意比例；聚光框 1–8 个，矩形或圆形；标签一行 | 没有框就慢推；标签自动上下翻、贴边收回 |
| `ui_lift` | `image`（整页）、`box`、`piece`、`path`、`frame` | 组件任意比例（宽导航条、高卡片都行）；点击 0–6 步；标签一行 | 组件在页面下方时先滚过去；不给 `piece` 就从整页裁；0 步时组件只轻微推近 |

**只有一个产品网址，要讲它的界面**：用 `python3 scripts/ui_capture.py 网址 --auto --out work/ui`（或 `--pick "CSS 选择器"` 指定组件；**竖屏片加 `--aspect 9:16`**，抓手机版页面，给出的 beat 在手机上字也读得清，不会把整张桌面网页缩成一小条）。它打开真实网页，把首屏、导航、主按钮、卡片组、价格表、表单、代码块、表格各截一张 2 倍清晰图，连同整页截图、每个组件的位置、上面的文字和可点的按钮、主色写进 `ui.json`，再给出能直接贴进 video.json 的 beat（`ui_lift` 组件出框演示、`scroll_shot` 滚到组件、`cursor` 点真实按钮、`spotlight` 只看这几处、横屏另有 `collage` 几张卡片并排）。整页图存成压缩过的 JPG，文件名带输出文件夹名，两个网站放进同一条片子也不会撞名。beat 只引用抓到的图，标签都是页面上原本的字——**不编界面**。只读打开网页，不点击、不登录、不提交。
| `code` | `code` 或 `file`、`mode`、`hl`、`cmd`/`output` | 1–60+ 行；每行约 110 列以内（中文算 2 列）；python / js / bash / json / css / html | 行多就跟着光标滚动，最后滚到高亮行；超长行在右侧淡出；字数过多自动从逐字打出改为逐行出现 |

### 社交、人物、中国地图

| 效果 | 参数 | 接受的范围 | 超出范围时 |
|---|---|---|---|
| `comment_thread` | `items`, `total`, `hl` | 1–20 条，每条 1 字到一段（≤4 行后省略），每条 0–3 条回复 | 超过面板高度自动滚动并保持最新一条在视野里；热评默认取 hot 或点赞最多 |
| `im_chat` | `messages`, `title`, `read` | 2–30 条；文字、语音（秒）、图片、撤回、时间；多人自动显示名字 | 超出窗口自动上滚；两三句时窗口收紧 |
| `profile_card` | `people` 或 `name`/`role`/`bio`/`avatar`/`stats`, `follow`, `hl` | 1–6 人；名字 1 字到长英文名；简介 ≤3 行；0–4 个数字 | 1 人大卡，2–3 人并排，4–6 人网格；数字自动滚动（保留千分位） |
| `equity_tree` | `root`, `holders`, `subs`, `mode`, `hl`, `summary` | 每层 1–8 个，2–4 层；比例可缺省 | 名字自动缩放到节点；`mode:"org"` 变组织架构 |
| `china_map` | `highlight`, `values`, `dots`, `points`, `focus`, `hl` | 1–34 个省；任意子集的数值；撒点几颗到约 600 颗（自动单位） | 省名接受中文全称/简称/英文/ISO；始终带南海诸岛附图 |
| `danmaku` | `items`, `count`, `bg`, `t_hl` | 3–300 条；背景可图可视频 | 条数不足循环补足；同车道不重叠 |
| `receipt` | `items`, `discount`, `total`, `currency` | 1–24 行；名字过长省略 | 合计自动计算；超长小票继续出纸上滚 |

### 不说话的时刻

| 效果 | 参数 | 接受的范围 | 超出范围时 |
|---|---|---|---|
| `breather` | text, sub, kicker, image/video, mood | 0 字到一整句（≤3 行）；1–8 秒，越长镜头推得越多 | 1.5 秒以下只推镜和画线 |
| `interlude` | clips, kicker, title, source, bpm | 0–N 段视频或图片，任意比例；镜头数 ≈ 时长 / 1.4 秒 | 没有素材时用光场；超长比例模糊铺底 |
| `suspense` | q, reveal/value, sub, at | 悬停 0.6–8 秒；揭晓数字自动万/亿，或一个词到一句话 | at 给 "@词" 时揭晓落在字上 |
| `cold_open` | title, kicker, sub, clips, at | 1–8 秒；0–N 段素材；标题 ≤2 行 | 需配音后移（见 meta.lead） |
| `beat_cut` | items, bpm/beats, every | 任意时长、任意条目数（循环）；文字 ≤2 行 | 节拍误差 ≤1 帧 |
| `reaction` | mood, text, image/video | funny / heavy；1–8 秒 | — |
| `loading` | label, steps, done, style | 0–6 步；1–8 秒（进度按时长伸缩） | 超过 4 步时列表滚动 |
| `think_loop` | text, orbits, glyph | 0–8 个环绕标记；整数个循环 | — |
| `chapter_breather` | done, next, n, total, recap | 2–12 章；0–4 条回顾；1–8 秒 | 2 秒以下不显示回顾 |


## 0.7 新增效果

第二批补缺。各示例文件夹里的 `variants.json` 是故意换了输入的样例。

### 视频与声音

| 效果 | 参数 | 接受的范围 | 超出范围时 |
|---|---|---|---|
| `pip` | `main`（图或视频）· `host`（默认 meta.host_video；false = 字母头像）· `name` · `role` · `at` · `back_at` · `corner`（br/bl/tr/tl）· `shape`（circle/round）· `host_focus` · `kicker`/`title` · `main_start` · `size` | 任意比例的素材；比例和画面差 1.9 倍以上（如横片进竖屏）做成卡片；缩窗最晚在拍长 45% 处 | 无主持人 → 字母头像；9:16 下方角落的小窗抬到字幕上面 |
| `freeze_frame` | `video`/`image` · `start` · `at` · `hold` · `pins`（0–4，`{box:[x,y,w,h]%, shape:box/circle, label, sub}`，单个可写 `pin`）· `stamp` · `mode`（note/drama）· `resume` | 0–4 个标注；标签依次试右、左、上、下，不压别的标签和别的框；多个标注时推镜朝中心且只推 5% | 超过 4 个截掉；静帧输入没有时间码；`marks` 是引擎保留字 |
| `speed_ramp` | `video` · `start` · `ramp [[a,b,speed]…]`（1–6 段，0.05–16×）· `smooth` · `drama` · `badge` · `graph` | 片段比拍短时停在最后一帧；很短的段（16× 只有几帧）只闪一下 | 速度超出范围被夹住；`label` 是 reel 标签，徽章文字用 `badge` |
| `footage` | `video`/`image` · `start` · `subs`（auto/bottom/top/none）· `show_band` · `band_label` · `name`/`role` · `focus` · `zoom` | 自动识别字幕带：横片看下 25%，竖片看 58–88%；卡片模式不移字幕（不会重叠） | 识别是启发式，原片有大标题时可能误判，知道就直接写 `subs`；原片自带页眉时用 `zoom: 1.1` 推掉 |
| `audio_quote` | `audio` · `words` · `a`/`b` · `quote` · `who` · `role` · `source` · `date` · `avatar` · `kicker` · `bars` · `vol` | 任意长度（播 min(b−a, 拍长)）；卡拉 OK 按词断行，不留单字行 | 没有 words → 整句静态引文（含引号一起排版，最多 3 行 / 竖屏 4 行） |
| `podcast` | `audio` · `words` · `a`/`b` · `show` · `episode` · `ep` · `hosts`（1–4）· `speaker` · `turns [[秒, 序号]…]` · `art` · `vol` | 1–4 位主播；长节目名折 2 行；音量驱动说话人光圈 | 超过 4 位截掉；没有 words 跳过字幕行 |
| `talking_head` | `host` · `stickers`（0–8，字符串或 `{text, at, kind: tag/bubble/note}`）· `broll`（0–4，`{src, at, dur, caption, start}`）· `name` · `host_fit` | 16:9：头旁边，超过 4 个排成 2×4 格；9:16：头上 4 个位置，第 5 个起替换最早的；插入时贴纸让开、竖屏主持人下沉 | 无主持人 → `name` 的字母圆；贴纸时间落在插入期间会顺延到插入之后 |
| `host_point` | `host` · `card`（`kind: number/text/image`，`value`、`unit`、`label`、`sub`、`image`、`box`；文字卡用 `text` 或 `value`）· `say` · `at` · `side` · `src`（显示在页脚） | 数字、短句（3 行内）、图片 + 框；图片按框的位置裁切，框一定在画面内 | 无主持人 → 箭头从角落出发 |

### 文字与强调

| 效果 | 参数 | 接受的范围 | 超出范围时 |
|---|---|---|---|
| `text_pages` | `text`（或 `pages` 列表）、`title`、`translation`、`at`、`dir` | 1 句到约 15 句 / 400 字；简繁、中英混排、emoji、阿拉伯文 / 希伯来文（自动从右往左） | 分到最少的页数，字号不小于 4.4vmin（横屏）/ 5.2vmin（竖屏），各页同一字号；没有 `at` 时按字数分配每句时间 |
| `question_card` | `q`、`options`、`answer`（序号或文字）、`reveal`、`kicker`、`at_reveal` | 问题 1 词到约 60 字；0–5 个选项；没有选项时用 `answer` 文字翻面 | 问题最多 4 行，先缩选项（最小 60%），问题不会被截断；横屏 4–5 个选项排两列；竖屏单列 |
| `vertical_title` | `text`、`mode`（title / classical）、`sub`、`seal`、`font`（serif / display / hand） | 1–200 字；`\|` 强制分列；简繁、日文假名；印章 1–4 字 | 字号按列数求解，长列按页高折列；title 模式的一列放不下时缩字号，不拆列 |
| `flying_words` | `words`、`final`、`sub`、`at` | 2–14 个词，任意长度（emoji、拉丁、繁体） | 最后一个词最多 2 行；飞行时间分摊本拍，最后一个词等前面的词飞过之后才落定 |
| `number_pages` | `text` 或 `items [[label,value,unit]]`、`per_page`、`at` | 1–20 个数字；负数、千分位、小数、亿 / 億 / 万 / 萬 / % / 家 / 个 / 個 等单位 | 超过 20 个截掉；「2024 年」这类年份不算数字；每页 3 个（横屏）/ 2 个（竖屏），标签长时每页 2 个；页数均分 |
| `combo` | `count`、`hits`（标签）、`tag`、`unit`、`final`、`at` | 2–999 次；标签可为每次一个或一个重复 | 最多逐次显示 60 次，并保证每次至少 2 帧，超出时计数器按步跳；`final` 最多 2 行 |
| `black_slam` | `text`（`*强调*`）、`hits`、`sub`、`at` | 1 字到约 40 字；0–8 个 hit 词；任何主题 | 横屏最多 3 行、竖屏最多 4 行，最小 5vmin；页面始终是黑底，主题只决定强调色 |
| `scribble` | `text` 或 `image`、`scribbles [{type,target 或 box%,note}]`、`ink` | 陈述 1–3 行或任意比例图片；1–8 处标注，8 种笔迹 | 注释不压在文字 / 图片上：图片在横屏时放右侧一列，其他情况放上方或下方，放不下就换另一边 |
| `scanline` | `image` 或 `text`、`blocks [{box%,label,value}]`、`dir`（down / right）、`at` | 任意比例的文件页 / 截图 / 照片，或一段文字；1–8 块 | 块按扫描方向自动排序；标签 1 行，最小 2.6vmin，过长时加省略号；竖屏的标签贴着块放在图上 |

### 数据、图表与地图

| 效果 | 参数 | 接受的范围 | 超出范围时 |
|---|---|---|---|
| `icon_unit` | `total`、`value` / `share` / `groups`、`icon`、`per`、`unit`、`text`、`sub`、`big` | 4–1000 个图标；1–4 组；内置图标 person/cup/store/car/phone/house/coin/box/globe/bolt/heart/chip/check/cross | >1000 自动换 `per`；>400 或格子 <14 px 变圆点；9:16 先量文字块，网格用剩下的高度（至少 38%） |
| `scatter` | `points [[label,x,y,size?,group?]]`、`xlab/ylab`、`xunit/yunit`、`size_lab`、`hl`、`hl_note`、`log`、`quad`、`labels` | 2–60 个点；任意量级（万/亿刻度）；对数轴跨 10 个数量级 | >14 个点只给高亮点写名字；标签互相避让；对数轴超过 7 个数量级隔级标 |
| `funnel` | `stages [[label,value]]`、`unit`、`mode conv/share`、`hl`、`floor`、`pct_label`、`dec` | 2–8 层；每层自己的量级；标签 1 词到 2 行 | 带子太窄时数字和标签放到带子旁边；<1% 的比例保留两位有效数字 |
| `radar` | `axes`、`series [{name,values}]`、`max`、`fmt`、`hl` | 3–10 根轴；1–3 组；轴名可长（换行） | 每根轴按最大值或 `max` 归一，打印原值 |
| `then_now` | `then/now {label,value,unit,caption,image}`、`change`、`dec` | 任意量级（亿/万亿）；可无单位；说明 0–2 行；可加图 | 数字字号按面板宽度算；徽章位置在两边面板里留空 |
| `choose_one` | `q`、`options`（字符串 / [label,value] / {label,sub,value}）、`pick`、`unit`、`hops` | 2–8 个选项；标签 1 字到一句 | 9:16 竖排；跳动路径固定种子 |
| `converge` | `sources [[label,value]]`、`target`、`total`、`unit`、`dec` | 2–8 个来源；标签 1 字到一句 | 卡片矮时标签和数字并成一行；`total` 用于来源加不满总数的情况 |
| `gantt` | `tasks [[label,start,end,group?]]`、`milestones`、`now`、`unit`、`hl`、`lo/hi` | 2–14 个任务；数字或 YYYY-MM(-DD) 日期；最多 4 组 | 日期刻度按跨度选月/季/年；年份轴不加千分位；任务少时整体下移 |
| `decision_tree` | `tree`（{q,yes,no} 或 {q,branches}；叶子为字符串或 {a,good}）、`path` | 2–5 层；最多约 12 个叶子；二叉或多叉；节点 1 词到 2 行 | 9:16 叶子 >4 时改为左→右；未选的路径淡到 0.28 |
| `area_overlay` | `a/b {name, region / geojson, area, label, islands}`、`unit`、`ratio_text` | 省（中文/英文/ISO）、国家（中文/英文/ISO3）或自带 GeoJSON；大小差 1000 倍以内 | 小于主体 0.5% 的小岛不画（`islands:true` 保留）；小到看不见时加一个圈；比例 ≥20 不保留小数 |
| `map_timeline` | `points [[name,lon,lat,year]]`、`from/to`、`unit`、`labels auto/all/none` | 1–300 个点；任意年份跨度 | 空年份快速跳过；标签互不遮挡，放不下就只留点，挪开的标签加引线；北纬 17° 以南的南海点画进附图（只有点、不写名字） |
| `street_map` | `geojson`、`route`（坐标或街道名）、`route_label`、`hl`、`mock` | 用户自带 GeoJSON：LineString 街道（kind major/minor/rail）、Polygon 街区（park/water/block/building）、Point 地点（shop/station/pin/hl） | 街名放在离路口最远的位置，放不下就省掉；距离按路线计算 |

### 图片与文档

| 效果 | 参数 | 接受的范围 | 超出范围时 |
|---|---|---|---|
| `logo_wall` | `logos`、`hl`、`title`、`sub` | 1–60 个；名字（生成字标）或 `{src,name}` 自己的 logo 文件；任意比例 | 网格按面积最大化；>18 个隐藏名字；少于 3 个时格子不超过半宽；拉出的那个不超过画框宽 |
| `halftone` | `image`、`mode`、`ink`/`paper` | 60 px 宽起；任意比例；灰度或彩色 | 墨色和纸色太接近时自动换深 / 浅墨；比画框宽或高 1.6 倍以上的图，画框跟着图片比例 |
| `meme_stage` | `items`、`at`、`mode`、`captions` | 1–12 张任意比例；每张说明 0–2 行 | 每张保持自己的比例；pile 模式里旧图的说明会淡出 |
| `gif_clip` | `gif`、`frame`、`speed`、`fit` | 任意尺寸 / 长度的 GIF 或动图 WebP；透明会铺上底色 | 比这一拍短就循环；横的 GIF 放进 phone 框时手机横过来 |
| `svg_art` | `svg`、`recolor`、`swap` | 任意 viewBox；几百个图形；渐变 | 去掉 script / on* / 外链；错开时间封顶；`recolor:false` 保留原色 |
| `doc_photo` | `image`、`corners`、`hl` | 任意照片；纸张或白板；0–6 处标注 | 找不到四个角时用整张照片（不报错） |
| `slides` | `slides` 或 `pdf`+`range`、`focus`、`zoom` | 1–200 页任意比例 | ≤8 页逐页推，更多页快速翻再减速；缩略条只显示当前附近的几张 |
| `doc_flip` | `pdf`/`pages`、`target`/`quote`、`of`、`hl` | 2 页到几千页；引文几个词到一段 | 最多真翻 `flips` 页（默认 26），计数器显示真实页码；PDF 是节选时用 `of` 写全文页数 |
| `doc_pick` | `pages`/`pdf`、`pick`、`quote`/`hl`、`tag` | 显示 2–12 页（多了抽样）；尺寸可以不一 | 宽页在堆里限宽到 1.45 倍高；`quote` 不在抽出的那页上就不标 |
| `handwrite` | `lines`、`paper`、`ink`、`font`、`mark` | 1–10 行，每行 1–30 字 | 字号跟着最长一行走；只有 1–2 行时纸变短、字变大 |
| `email_card` | `subject`、`sender`、`body`、`attachments`、`inbox` | 主题 1–3 行；正文 1–6 段；附件 0–4 个；任意名字长度 | 正文统一字号缩到 20 px；正文很短时字更大；竖屏不显示收件箱 |
| `notice_card` | `org`、`title`、`body`、`watermark` | 标题 1–3 行；1–8 条，任意长 | 统一字号缩小；机构名太长时缩小字号 |

### 界面、产品与人物

| 效果 | 参数 | 接受的范围 | 超出范围时 |
|---|---|---|---|
| `app_flow` | `screens`, `flow`, `steps`, `mock` | 1–8 屏；每屏是截图路径，或 `{img, tap, label, at}`，或生成页 `{title, rows, hero, cta, tap, tap_row, label, at}`；生成页 0–8 行（`"主｜副"`）；`flow`: push / sheet / fade | 手机按第一张截图的比例（0.38–0.75）；1 屏时整屏慢推；行高自动分配；标签 ≤2 行；`steps: false` 去掉步骤列表；停留超过 1 秒的屏会轻微推近 |
| `cursor` | `image` / `video`, `start`, `frame`, `url`, `tab`, `path`, `zoom`, `trail` | 任意比例截图或录屏；0–12 步，`act`: move / click / hover / drag / type；坐标用 0–1 或原图像素；`frame`: none / browser / phone | 0 步 = 光标停住、画面慢推；步与步至少隔 0.6 秒（拖动、输入后 1.25 秒）；`zoom` 1.3–2 跟随每个点，镜头移动不重叠；标签一行，靠边自动翻向内侧 |
| `form_fill` | `title`, `sub`, `fields`, `submit`, `done`, `cursor`, `mock` | 1–10 个字段；`kind`: text / password / textarea / toggle / check / radio / select；`"标签：值"` 字符串 = 文本框；select 0–6 个选项 | 16:9 超过 6 个字段分两栏；值 1 行（textarea ≤3 行）；字段多时光标跳得更快、动作不重叠；没有 `submit` 就不按按钮、不弹提示 |
| `turntable` | `image` / `views`, `name`, `kicker`, `price`, `specs`, `turns`, `sway`, `mock` | 一张抠图（PNG / SVG / 任意图）或 1–36 张多视角图；0–6 条参数 | 单图 = 透视摇摆（rotateY + 高光 + 地面阴影 + 倒影，伪 3D）；多图 = 按顺序逐帧转；参数 ≤2 行，16:9 左右引线，9:16 两列列表 |
| `search_box` | `query`, `engine`, `suggest`, `results`, `count`, `hl`, `pick`, `button`, `mock` | 查询 1–40 字；0–8 条联想；0–10 条结果（`"标题｜网址｜摘要"` 或 `{title, url, snippet}`）；`pick` = 点第几条 | 输入框字号自动；联想放不下时行变矮、再减少条数（不压字幕）；结果行高按条数分配，9:16 最多 6 条；关键词自动标色 |
| `relation_graph` | `nodes`, `edges`, `layout`, `hl`, `t_hl` | 2–12 个节点（字符串或 `{id, name, sub, img}`；边里出现的名字自动加节点）；1–20 条边，`kind`: invest / own / partner / compete，`value` 决定线宽 | 两边分明时左右两列，否则中心 + 环形；标签一行，碰撞时上下错开；箭头在连线画完后才出现；`hl` 只留一条路径或一个节点的关系 |
| `dialogue` | `speakers`, `lines`, `mock` | 2–3 人；1–12 句，`[谁, 话]` 或 `{who, text, at}`（`who` 可用名字或 0/1/2） | 3 人或 9:16 时名片排在上方；主句 ≤4 行；每句至少约 0.9 秒，句子太多时前面的句子当作「已说过」放进上方记录，只播后几句 |
| `interview` | `video` / `image`, `focus`, `start`, `name`, `role`, `org`, `q`, `a`, `topic`, `ep`, `tc`, `host`, `mock` | 横 / 竖 / 方素材（按 `focus` 裁）；问题 ≤3 行；回答 ≤5 行（`*关键词*` 标色）；`host` 小窗可用图片或视频 | 没有问题或回答时那一栏收起；名字条一行自动缩字；时间码从 `tc` 开始走；短于 4 秒的 beat 里问题和回答更早出现，回答逐行升起在 beat 过半前落定 |

### 片子类型与叙事

| 效果 | 参数 | 接受的范围 | 超出范围时 |
|---|---|---|---|
| `review_card` | `product`、`sub`、`image`、`scores`（`[[名, 分]]` 或 `{名: 分}`，1–8 项）、`max`（默认 10）、`overall`、`stars`（数字或 `false`）、`pros` / `cons`（各 ≤4）、`verdict`、`verdict_kind`（good / bad / mixed，默认按字推断）、`note` | 名字 ≤2 行；分数小数最多显示 2 位；总分不写就取平均 | 评分项多时行高收缩；名字缩字号到 3 行（竖屏）；没有优缺点时评分条居中 |
| `news_flash` | `headline`、`kicker`（快讯）、`live`（true）、`time`、`source`、`items`（≤5，`"时间：内容"` 或 `[时间, 内容]`）、`ticker`（≤10）、`image`、`image_label` | 标题 ≤3 行；`theme: red` 时红色元素改黑 | 太高时先缩图，再压缩更新行；来源放不下才省略；没有时间和来源时横幅只剩 kicker |
| `deal_card` | `product`、`sub`、`image`、`price`、`was`、`cur`（¥）、`unit`、`coupon`（`[文字, 按钮]`）、`tags`（≤4）、`countdown`（秒或 `"HH:MM:SS"`）、`stock`（`[剩, 总]` 或文字）、`note` | 价格任意位数和小数；竖屏图高随字段多少 0.34 / 0.26 / 0.2 屏 | 价格字号按剩余高度算；省钱金额超过 6 个字符时徽章只显示百分比 |
| `next_teaser` | `title`、`kicker`（下期预告）、`ep`、`when`、`image` 或 `video`（支持视频）、`hints`（≤3）、`note` | 标题 1–40 字，≤3 行；没有图时是字形问号封面 | 竖屏文字块放不下时封面变矮（最低 0.2 屏） |
| `opener` | `show`、`ep`（任意含数字的串：「第 07 期」「EP.07」「Vol.3」，1–4 位滚动）、`title`、`sub`、`channel`、`en` | 栏目名 1–12 字；标题 ≤2 行（竖屏 3 行） | 期数字号按横屏左栏宽度、竖屏全宽算；整组在竖屏垂直居中 |
| `sponsor_card` | `sponsor`、`lead`（默认「本期内容由 X 支持」）、`ad_tag`（广告，始终显示）、`points`（≤4）、`code`、`code_label`、`cta`、`logo`、`image`、`note` | 卡片高度贴合内容；16:9 带 `host` 时卡片靠左 | 卖点缩字号；16:9 有 host 时不显示侧图 |
| `share_card` | `quote`（`*关键词*` 上马克笔）、`by`、`handle`、`kicker`（引文上面的小字）、`date`、`hint`（卡片旁的小标签）、`export` | 1–120 字，≤8 行；≤3 字时用大字 | 缩到 3.6% 卡宽为止，之后才省略 |
| `poll_card` | `question`、`options`（2–6，文字或 `[文字, 百分比]`）、`mode`（ask / result，默认有百分比就是 result）、`hl`（从 0 开始的序号，默认最高票）、`letters`（默认 A–F；`false` 用 1–6；也可给列表或「甲乙丙」）、`cta`、`total`、`kicker`、`note` | 问题 ≤3 行 | 选项多时行高收缩；ask 模式高亮循环到拍末 |
| `clip_style` | `video` 或 `image`（支持视频，任意比例；.webm 透明底按 contain 贴底）、`title`、`quote`（默认本拍 `line`）、`name`、`role`、`live_text`（直播回放）、`viewers`、`time`、`comments`（≤8，`[用户, 内容]` 或 `"用户：内容"`）、`hearts`（true）、`note` | 标题 ≤2 行（竖屏 3 行）；字幕 ≤2 行 | 有 `line` 时隐藏本拍页面字幕（避免重复）；评论列超高时裁掉 |

## 0.23 新增效果

必填字段和条数上限如下，条数或字数超出时，构建会指出是哪个字段。其余参数和最小写法在各自的配方卡里。

### 界面演示

| 效果 | 必填 |
|---|---|
| [`tap_press`](effects/tap_press.md) | `label`（按钮上的字）、`after`（按完的数或状态）；数字要滚动就再写 `before` |
| [`sheet_rise`](effects/sheet_rise.md) | `rows`（2–6 行）、`sheet.lines`（面板里 2–5 行） |
| [`list_insert`](effects/list_insert.md) | `items`（2–6 行，按名次排好）、`new`（`label` + `value`；值不是数字时再写 `rank`） |
| [`toggle_flow`](effects/toggle_flow.md) | `switches`（2–4 个，每个 `label` + `add`） |
| [`card_expand`](effects/card_expand.md) | `cards`（2–6 张，`名字\|值`） |
| [`swipe_deck`](effects/swipe_deck.md) | `cards`（3–10 张，每张 `text` + `side`：left / right） |
| [`type_search`](effects/type_search.md) | `query`、`items`（3–10 条，至少一条包含 query） |
| [`drag_reorder`](effects/drag_reorder.md) | `items`（3–7 行）；拖哪行写 `from`、拖到第几写 `to` |
| [`notif_stack`](effects/notif_stack.md) | `items`（2–8 条，每条 `app` + `text`） |
| [`step_form`](effects/step_form.md) | `steps`（2–5 步，`标签\|内容`）、`result`（`status` + `text` + `value`） |
| [`pull_refresh`](effects/pull_refresh.md) | `rows`（2–6 行，每行 `label` + `before` + `after`） |
| [`cursor_tour`](effects/cursor_tour.md) | `spots`（2–4 处）；再给 `blocks`（2–4 块）或 `image`（真实截图） |

### 镜头 · 空间

| 效果 | 必填 |
|---|---|
| [`vertigo`](effects/vertigo.md) | `subject`（一句话或一张图） |
| [`orbit_select`](effects/orbit_select.md) | `items`（5–9 张）、`center`（中间的数或一两个字） |
| [`spiral_gather`](effects/spiral_gather.md) | `labels` 或 `images`（至少 3 个）、`hero`（最后那句话或那张图） |
| [`curve_conveyor`](effects/curve_conveyor.md) | `items`（4–12 项） |
| [`ring_to_path`](effects/ring_to_path.md) | `items`（4–12 项）；要重新排就写 `order` |
| [`squeeze_strips`](effects/squeeze_strips.md) | `items`（4–6 块，每块 `title`，可加 `image` `sub`） |

### 光学表面

| 效果 | 必填 |
|---|---|
| [`reeded_glass`](effects/reeded_glass.md) | `text` 或 `image`（至少一个） |
| [`lenticular`](effects/lenticular.md) | `a`、`b`（各是一句话、一张图，或 `text` + `image`） |
| [`wind_poster`](effects/wind_poster.md) | `text` 或 `image`（至少一个） |
| [`silver_ribbon`](effects/silver_ribbon.md) | `text`（≤ 24 字）；关键词写 `hl` |
| [`moire_lens`](effects/moire_lens.md) | `text`（≤ 6 个字符） |
| [`photo_ripple`](effects/photo_ripple.md) | `image`；落点写 `x` `y`（照片上的 0–1 比例） |

### 环境背景

| 效果 | 必填 |
|---|---|
| [`aurora_band`](effects/aurora_band.md) | `text` 或 `value`（二选一），可加 `title` |
| [`constellation_form`](effects/constellation_form.md) | `value`（≤ 4 位最清楚）或 `shape` |
| [`rising_dust`](effects/rising_dust.md) | `text` 或 `value`（二选一） |
| [`geo_drift`](effects/geo_drift.md) | `text` 或 `value`（二选一），可加 `title` |
| [`marble_flow`](effects/marble_flow.md) | `text` 或 `value`（二选一） |
| [`orb_tunnel`](effects/orb_tunnel.md) | `text` 或 `value`（二选一） |

### 照片

| 效果 | 必填 |
|---|---|
| [`slit_time`](effects/slit_time.md) | `video` 或 `image` |
| [`spiral_engrave`](effects/spiral_engrave.md) | `image`（人像最好） |
| [`cinemagraph`](effects/cinemagraph.md) | `image` 或 `video`；会动的区域写 `mask` |
| [`ascii_pass`](effects/ascii_pass.md) | `video` 或 `image` |
| [`divider_reveal`](effects/divider_reveal.md) | `before`、`after`（两张对齐的图；`after` 也可以写 "edges" / "gray"） |
| [`redact_lift`](effects/redact_lift.md) | `lines`（原文，≤ 24 句）、`reveal`（揭开哪几句，从 0 数） |

### 度量 · 地图

| 效果 | 必填 |
|---|---|
| [`cut_line`](effects/cut_line.md) | `threshold`、`items`（1–6 项，每项 `label` + `value`） |
| [`signal_trace`](effects/signal_trace.md) | `value`（平时）、`peak`（尖峰，≥ value） |
| [`arc_progress`](effects/arc_progress.md) | `value`；不是百分数时写 `from` `to` |
| [`phase_disc`](effects/phase_disc.md) | `value`（0.12 或 "12%"） |
| [`cluster_zoom`](effects/cluster_zoom.md) | `points`（3–200 个，每个 `label` + `lon` + `lat`） |
| [`hex_cartogram`](effects/hex_cartogram.md) | `values`（省名: 数值） |
| [`voronoi_split`](effects/voronoi_split.md) | `seeds`（2–8 块，每块 `label` + `weight`） |

### 卡片编排

| 效果 | 必填 |
|---|---|
| [`fan_deal`](effects/fan_deal.md) | `items`（3–7 张）；抽哪张写 `pick` |
| [`cover_flow`](effects/cover_flow.md) | `items`（2–8 张，每张 `title` / `number` / `image`） |
| [`stack_cover`](effects/stack_cover.md) | `items`（2–6 张，每张 `title`，可加 `kicker` `number`） |
| [`shuffle_deck`](effects/shuffle_deck.md) | `items`（2–7 张）；答案写 `final` |
| [`filter_collapse`](effects/filter_collapse.md) | `items`（6–40 个，留下的写 `"pass": true`，其余写 `fail` = 被第几个条件淘汰，从 0 数）、`filter`（1–3 个条件） |
| [`pack_up`](effects/pack_up.md) | `items`（2–8 件）、`label`（包好之后贴的标签） |
| [`condense_card`](effects/condense_card.md) | `card`（至少 `title` 或 `number`）；铺满画面的词写 `from` |

### 字效

| 效果 | 必填 |
|---|---|
| [`text_ring_3d`](effects/text_ring_3d.md) | `text`（几句用 `\|` 分开，每句 ≤ 10 字） |
| [`stretch_word`](effects/stretch_word.md) | `text`（≤ 8 个字）；拉哪个字写 `glyph` |
| [`cross_tape`](effects/cross_tape.md) | `tapes`（2–3 条，每条 ≤ 14 字）；停在中央的词写 `hl` |
| [`path_text`](effects/path_text.md) | `text`（≤ 20 字；有录音时写这一拍真正说的话）；重点写 `hl` |
| [`phrase_fill`](effects/phrase_fill.md) | `text`（≤ 10 字）；形状写 `shape` |
| [`center_build`](effects/center_build.md) | `text`（有录音时写这一拍真正说的话，可以省略）；重点写 `hl` |
| [`reading_block`](effects/reading_block.md) | `lines` 或 `text`（原文，有录音时连起来就是这一拍说的话） |

### AI · 智能体

| 效果 | 必填 |
|---|---|
| [`agent_trace`](effects/agent_trace.md) | `steps`（1–8 步，每步 `tool`，可加 `args` `result` `time`）、`answer` |
| [`gen_develop`](effects/gen_develop.md) | `image`；打出来的那句写 `prompt` |
| [`placeholder_pop`](effects/placeholder_pop.md) | `content`（文档写 `title` + `lines`；也可以是图片或表格） |
| [`voice_orb`](effects/voice_orb.md) | `audio`，或已有的 `meta.voice`；并写 `"anchor": false` |
| [`multi_cursor`](effects/multi_cursor.md) | `doc`（`title` + `blocks`）、`agents`（2–5 个，每个 `name` + 一个动作 `type` / `select` / `drag`） |
| [`seg_flood`](effects/seg_flood.md) | `image`，加 `poly`（主体轮廓点，0–1）或 `matte`（黑白蒙版） |

### 物理

| 效果 | 必填 |
|---|---|
| [`sand_away`](effects/sand_away.md) | `items`（2–4 行，每行 `label` + `value`）或 `text`；哪一行化沙写 `target` |
| [`confetti_fall`](effects/confetti_fall.md) | `value` 或 `text` |
| [`badge_unlock`](effects/badge_unlock.md) | `value`；目标不同就写 `goal` |
| [`arc_collect`](effects/arc_collect.md) | `items`（1–12 个大于 0 的数） |
| [`pinball_path`](effects/pinball_path.md) | `nodes`（2–5 个环节）、`result` |
| [`coin_spin_settle`](effects/coin_spin_settle.md) | `face`（≤ 6 个字符） |
| [`vinyl_drop`](effects/vinyl_drop.md) | `title` 或 `value`（至少一个） |

### 科普图解

| 效果 | 必填 |
|---|---|
| [`sequence_lanes`](effects/sequence_lanes.md) | `actors`（2–5 个，竖屏最多 4 个）、`messages`（1–8 条，每条 `from` + `to` + `label`）；并写 `"anchor": false` |
| [`loop_flow`](effects/loop_flow.md) | `nodes`（3–6 个，判断节点以「？」结尾）；往回走的线写 `edges`；并写 `"anchor": false` |
| [`gravity_lens`](effects/gravity_lens.md) | `mass`（≤ 4 个字）；用作比喻时写 `"mode": "pull"`；并写 `"anchor": false` |
| [`wave_interference`](effects/wave_interference.md) | 没有必填；间距写 `separation`（单位：波长，用 3.5 这样的非整数）；并写 `"anchor": false` |
| [`paper_puppet`](effects/paper_puppet.md) | 没有必填；动作写 `act`（magnet / point / wave）；并写 `"anchor": false` |
| [`voxel_resolve`](effects/voxel_resolve.md) | 没有必填；物体写 `target`（sphere / cylinder / cone / pyramid）；并写 `"anchor": false` |

### 真 3D · 立体数据

| 效果 | 必填 |
|---|---|
| [`liquid_tubes`](effects/liquid_tubes.md) | `items`（2–5 项 `["名字", 数值]`，数值大于 0，最小的不低于最大的 1.5%） |
| [`data_terrain`](effects/data_terrain.md) | `data`（12–400 个点 `["名称", 数值]`，或 CSV 文件名）；数值不能全都一样 |
| [`night_city`](effects/night_city.md) | `items`（3–60 项 `["名字", 数值]`，数值大于 0） |
| [`globe_flow`](effects/globe_flow.md) | `routes`（1–24 条，每条 `from`、`to`、`value`；国家名直接写，其他地方写 `{name, lon, lat}`） |
| [`real_volume`](effects/real_volume.md) | 三选一：`mass_t`（吨，再写 `material` 或 `density`）、`volume_m3`（立方米）、`count`（件数，再写 `unit_m3` 或 `unit_size`） |
| [`core_sample`](effects/core_sample.md) | `items`（2–7 项 `["名字", 数值]`，最小的一项占 0.8% 以上） |
| [`million_dots`](effects/million_dots.md) | `total`（要数的总数；÷ `per` 后在 300–100 万个点之间，不写 `per` 会自动取整） |

### 真 3D · 机器和设备

| 效果 | 必填 |
|---|---|
| [`device_hero`](effects/device_hero.md) | `screens`（1–5 项，每项 `media` = 截图或录屏的路径） |
| [`vault_open`](effects/vault_open.md) | `text`（最多 4 个汉字，或 7 个数字 / 字母） |
| [`gear_train`](effects/gear_train.md) | `gears`（2–6 个，每个 `label` + `teeth`（10–80），或全部写 `value`） |
| [`number_wheels`](effects/number_wheels.md) | `to`（停住的数，最多 8 位） |
| [`cube_solve`](effects/cube_solve.md) | `front`（1–6 个字 / 数字，或正好 9 个字） |
| [`prism_split`](effects/prism_split.md) | `parts`（2–7 项 `label` + `value`，每项占 2% 以上） |
| [`explode_view`](effects/explode_view.md) | `layers`（2–7 层，从上到下，每层 `name`） |

### 真 3D · 材质字

| 效果 | 必填 |
|---|---|
| [`liquid_metal`](effects/liquid_metal.md) | `text`（1–4 个汉字，或最多 6 个数字 / 字母） |
| [`fur_type`](effects/fur_type.md) | `text`（1–4 个汉字，或最多 6 个数字 / 字母） |
| [`ice_melt`](effects/ice_melt.md) | `from`、`to`（数字，`to` 至少比 `from` 少 2%） |
| [`neon_tube`](effects/neon_tube.md) | `text`（1–4 个汉字，或最多 6 个数字 / 字母） |
| [`brick_type`](effects/brick_type.md) | `text`（1–4 个汉字，或最多 6 个数字 / 字母） |
| [`glass_type`](effects/glass_type.md) | `text`（1–4 个汉字，或最多 6 个数字 / 字母） |
| [`foil_balloon`](effects/foil_balloon.md) | `text`（1–4 个汉字，或最多 6 个数字 / 字母） |

### 真 3D · 粒子、火和水

| 效果 | 必填 |
|---|---|
| [`snow_globe`](effects/snow_globe.md) | `text`（1–4 个汉字，或最多 6 个数字 / 字母）或 `image`（剪影图片） |
| [`thread_weave`](effects/thread_weave.md) | `text`（1–4 个汉字，或最多 6 个数字 / 字母）或 `data`（3–7 个点 `["名称", 数值]`） |
| [`paper_burn`](effects/paper_burn.md) | `top`（被烧掉的那张：1–6 行文字，或一张图片）、`bottom`（露出来的关键字，最多 8 个汉字） |
| [`ink_drop`](effects/ink_drop.md) | `text`（1–4 个汉字，或最多 6 个数字 / 字母） |
| [`photo_cloud`](effects/photo_cloud.md) | `images`（1–3 张照片的路径） |
| [`swarm_morph`](effects/swarm_morph.md) | `states`（2–4 项：文字、`{icon}` 或 `{svg, viewBox}`） |

### 真 3D · 揭晓、打破、装满

| 效果 | 必填 |
|---|---|
| [`silk_unveil`](effects/silk_unveil.md) | `text`（1–4 个汉字，或最多 6 个数字 / 字母）或 `image`（图片路径） |
| [`slab_shatter`](effects/slab_shatter.md) | `wrong`（最多 16 个字）、`right`（最多 12 个字） |
| [`ball_pour`](effects/ball_pour.md) | `text`（最多 5 个数字 / 字母，或 2 个汉字） |
| [`domino_run`](effects/domino_run.md) | `chain`（1–5 个原因，每个最多 8 个字）、`result`（最多 12 个字） |
| [`ferrofluid`](effects/ferrofluid.md) | `text`（最多 5 个数字 / 字母，或 2 个汉字） |
| [`jelly_drop`](effects/jelly_drop.md) | `text`（1–4 个汉字，或最多 6 个数字 / 字母） |

### 真 3D · 走进一个地方

| 效果 | 必填 |
|---|---|
| [`gallery_walk`](effects/gallery_walk.md) | `items`（3–6 项，每项 `media` 和 `title`） |
| [`popup_book`](effects/popup_book.md) | `title`（最多 10 个字）、`spreads`（2–4 页，每页 `scene` 和 `title`） |
| [`monolith`](effects/monolith.md) | `text`（最多 16 个汉字） |
| [`paper_plane`](effects/paper_plane.md) | `letter`（最多 20 个字）、`stops`（2–5 站）、`end`（最多 6 个字） |
| [`sea_mirror`](effects/sea_mirror.md) | `text`（最多 8 个字） |
| [`infinity_room`](effects/infinity_room.md) | `text`（最多 6 个字），或 `from` 加 `to` |
| [`time_tunnel`](effects/time_tunnel.md) | `items`（3–12 项，每项 `year` 和 `text`，从早到晚） |
