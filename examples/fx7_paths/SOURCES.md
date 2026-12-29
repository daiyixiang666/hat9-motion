# fx7_paths 示例 · 画面上每个事实的出处

《路径和空间：六个镜头路径效果》讲的是这个仓库自己。画面上的数字、名字和图片都来自仓库本身（0.22.0 时量的），下面写明怎么复现。之后仓库改动，这些数字会变。

横屏用 `minimal`（浅色）、竖屏用 `reel`（深色）渲染：`python3 scripts/hat9.py render examples/fx7_paths/video.json --aspect 16:9 --style minimal`、`--aspect 9:16 --style reel`。

字幕时间：这条片没有配音，`python3 examples/fx7_paths/make_timing.py` 按每秒 5.6 字排出 `assets/audio/words.json`，所以每个 `"@词"` 都有真实时间。

| # | 效果 | 画面上的事实 | 怎么复现 |
|---|---|---|---|
| 1 | `vertigo` | 0.22.0 版 243 个效果、26 种风格 | `SKILL.md` 开头的说明（「内置 26 种风格……和 243 个……动效与转场」），版本号见 `SKILL.md` 的 `metadata.version` |
| 2 | `orbit_select` | 26 种内置风格；转着的 8 张卡是其中 8 种风格示例片的横屏封面；选中的「动效库」是默认风格 | `SKILL.md` 目录一节：`reel` 动效库（默认，快节奏口播）；封面是 `assets/previews/<风格>_16x9.jpg` |
| 3 | `spiral_gather` | 旋进去的 25 张是 `assets/previews/` 里 25 种风格的横屏封面（`press` 没有封面，`mixue` 不算内置风格）；落定的主卡是 README 首图 `assets/previews/wall.webp`（16 种风格的示例成片同时在播） | `ls assets/previews/*_16x9.jpg`；`README.md` 第 12 行的图片说明 |
| 4 | `curve_conveyor` | 整片流程的八个关卡：先定口播、需求单、分镜、配音、静帧板、小样、整片、交付前自检 | `SKILL.md`「A. 整片（默认流程）」第 1–8 步 |
| 5 | `ring_to_path` | 六个 fx5 效果文件的行数：`fx5_voicetype.py`（跟口播的字）2544、`fx5_light.py`（光影质感）2221、`fx5_physics.py`（物理）1867、`fx5_transitions.py`（内容转场）1834、`fx5_hooks.py`（开场钩子）1831、`fx5_camera.py`（镜头空间）1423，按行数从多到少排 | `wc -l scripts/h9/fx/fx5_*.py`（0.22.0，提交 ff422f1） |
| 6 | `squeeze_strips` | 四种浅色风格和它们适合的题材：极简讲述（观点 / 心理 / 认知）、孔版印刷（消费 / 商业拆解）、手绘白板（讲原理）、瑞士海报（观点 / 金句）；图是各自的横屏封面 | `SKILL.md` 目录一节的风格列表；`assets/previews/{minimal,riso,sketch,poster}_16x9.jpg` |
