# fx7 AI 示例 · 画面上每个事实的出处

《AI 与智能体：六个效果》讲的是这个仓库自己和两张公开授权的照片，下面写明每个画面上的东西从哪里来、怎么复查。片子按 `press`（浅色）构建，第 2、4、6 拍写了 `"theme": "ink"`（深色），所以一条片里两种底色都有。

字幕时间：这条片没有旁白，`python3 examples/fx7_ai/make_timing.py` 按每秒 5.6 字排出 `assets/audio/words.json`；第 4 拍（`voice_orb`）用的是那段真实录音自己的逐字时间。

| # | 效果 | 画面上的事实 | 怎么复查 |
|---|---|---|---|
| 1 | `agent_trace` | 做这条示例片的五步真实命令和各自耗时：`build.py` 16:9 用 1.62 秒、9:16 用 1.69 秒（都是 6 拍），`hyperframes render --quality standard` 16:9 用 30.51 秒、9:16 用 33.14 秒，两条片各跑一次 `freezedetect=n=0.003:d=1.5` 共 2.08 秒、都是 0 段静止；页头总用时是这五个数相加 | 用 `/usr/bin/time -p` 量的墙钟时间（同一台 16 GB Mac）。这些数量的是**本片上一版**（39.4 秒，第 1 拍 6 步）的构建和渲染——片子里显示自己的耗时，只能用上一次真实跑出来的数；回答卡里的「各 40.6 秒」是这一版成片的长度（`meta.duration`，`ffprobe` 可查） |
| 2 | `gen_develop` | 一张珍珠奶茶的照片（真实照片，不是 AI 生成）；标签写「图片说明」，没写成提示词 | Wikimedia Commons「Pearl Milk Tea in Chun Shui Tang.jpg」，作者 Battlesnake1，CC0：https://commons.wikimedia.org/wiki/File:Pearl_Milk_Tea_in_Chun_Shui_Tang.jpg （本地素材库 `demo/img/cde_bubble_tea.jpg`） |
| 3 | `placeholder_pop` | 新卡片「智能抠图 · 配方卡」的四行要点和下面淡色的六行后续内容（after 三种背景、seed 默认位置、share 面积占比、三个音效、竖屏读数位置、实现文件）；上面两张邻居卡片「生成显影 · 配方卡：颗粒取自图片主色」「语音球 · 配方卡：大小跟着响度走」 | `references/effects/seg_flood.md`（参数表、声音、横屏 vs 竖屏、实现四节）；`references/effects/gen_develop.md` 和 `references/effects/voice_orb.md` 的「怎么动」 |
| 4 | `voice_orb` | 「大作负责名气，小游戏负责现金流。」这句配音；大字按这段录音的逐字时间亮起，球的大小和下面的音量柱按这段录音的真实响度变化 | 录音剪自 `examples/pixel/assets/audio/voice.mp3` 的 20.55–23.45 秒（`assets/audio/orb_clip.mp3`），那条配音是本地语音模型合成的（见 `examples/pixel/tts_win.py`）；逐字时间来自 `examples/fx5_voicetype/assets/audio/voice.sync-words.json` |
| 5 | `multi_cursor` | 这个效果家族交付的四样东西：`references/effects/` 里 6 张配方卡（`agent_trace` `gen_develop` `placeholder_pop` `voice_orb` `multi_cursor` `seg_flood`），压力测试 `examples/stress/targets/fx7_ai.json`，示例片横屏 + 竖屏各 40.6 秒，这份出处表 6 条（本表 6 行）；下面淡色接着的五段也是这个家族的真实文件：`scripts/h9/fx/fx7_ai.py`、`examples/fx7_ai/make_timing.py`、`assets/audio/orb_clip.mp3`（2.9 秒）、素材库 `demo/img` 的 2 张照片、构建目录 `build/press_16x9` 和 `build/press_9x16` | `ls references/effects/{agent_trace,gen_develop,placeholder_pop,voice_orb,multi_cursor,seg_flood}.md \| wc -l` → 6；`examples/fx7_ai/video.json` 的 `meta.duration` = 40.6；本文件表格 6 行；`ffprobe examples/fx7_ai/assets/audio/orb_clip.mp3` → 2.9 秒 |
| 6 | `seg_flood` | 照片里主体（宇航员）占整张照片 11%（10.92%） | 照片：Wikimedia Commons「Aldrin Apollo 11 original.jpg」，Neil Armstrong 摄，公有领域：https://commons.wikimedia.org/wiki/File:Aldrin_Apollo_11_original.jpg （本地素材库 `demo/img/aldrin_moon.jpg`）。主体轮廓是 `video.json` 里手写的 54 个点（`poly`），构建时做三轮圆角细分（Chaikin），面积占比由 `scripts/h9/fx/fx7_ai.py` 的 `_seg_field` 按这个轮廓在构建时算出（蒙版像素均值 0.1092）；轮廓是手描的，边缘有几个像素的误差 |
