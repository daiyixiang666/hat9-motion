# fx7 转场示例 · 出处

《物体承载的六种转场 · 这个仓库的几个数》：13 拍（标题 2 秒，第 2–7 拍各 3.2 秒，第 8–13 拍各 2.8 秒）、无配音，六种转场每种用两次，每次接的两拍都不一样。同一份 `video.json` 出四个版本：浅色 `poster` 和深色 `reel`（`--style reel`），各自竖屏（`"aspect": "9:16"`）和横屏（`--aspect 16:9`）。

画面里的数字都是这个仓库 0.22.0（提交 `ff422f1`）里能数出来的：

| 拍 | 画面 | 数字 / 内容 | 怎么数 |
|---|---|---|---|
| 1 | 标题 | hat9-motion 0.22.0 | `SKILL.md` 的 `metadata.version` |
| 2 | 玻璃数字（`glass_number`） | 243 个动效和转场 | `SKILL.md` 的 description：「243 个……AE 动效与转场」 |
| 3 | 格子图（`icon_unit`） | 26 种内置风格，其中 14 种在这条片里出现 | `SKILL.md` 的 description：「内置 26 种风格」；14 = 第 4 拍 6 种 + 第 10 拍 8 种 |
| 4 | 风格墙 | press、reel、poster、ink、pixel、clay | `styles/` 里同名的 6 个文件（只用风格名，没有任何品牌标志） |
| 5 | 圆环（`donut`） | 25 种转场：fx.py 内置 12 · fx2 4 · fx3 1 · fx5 8 | `CHANGELOG.md`：0.20.0 时 17 种（「205 个动效（188 个效果 + 17 种转场）」= `scripts/h9/fx.py` 内置 12 + `fx2_transitions.py` 4 + `fx3_transitions.py` 1），0.21.0 没有新增转场，0.22.0「新转场 8 种」（`fx5_transitions.py`） |
| 6 | 聊天窗口 | 「效果长什么样？」「每个都有预览图」 | **示意对话**（画面带「示意」标），不是真实聊天 |
| 7 | 三张图 | receipt、parallax、halftone 的预览帧 | `examples/fx4/assets/fx/receipt.jpg` `parallax.jpg` `halftone.jpg`（仓库自带的效果截图） |
| 8 | 玻璃数字 | 222 张效果配方卡 | `git ls-tree --name-only ff422f1 references/effects/ \| wc -l` = 222 |
| 9 | 格子图 | 57 个音效文件，tick / pop / key / hit / click 五类各 4 个 | `git ls-tree --name-only ff422f1 assets/sfx/ \| wc -l` = 57；按文件名前缀数，这五类各 4 个（其余每类 1–3 个） |
| 10 | 风格墙 | editorial、minimal、zine、riso、vapor、hud、sketch、papercut | `styles/` 里同名的 8 个文件 |
| 11 | 聊天窗口 | 「竖屏横屏要做两遍吗？」「同一份 video.json，换个 --aspect 就行」 | **示意对话**；做法本身见 `AGENTS.md` 第 3 条 |
| 12 | 三张图 | glass、mosaic、spotlight 的预览帧 | `examples/fx4/assets/fx/glass.jpg` `mosaic.jpg` `spotlight.jpg` |
| 13 | 碎裂换数（`shatter_swap`） | 188 → 218 个效果（0.20.0 → 0.22.0，新加 30 个） | `CHANGELOG.md` 0.20.0「188 个效果」；0.22.0「新效果 30 个」（0.21.0 没有新增效果） |

转场顺序（写在下一拍上）：2 `field_cascade` · 3 `cube_turn` · 4 `parade_push` · 5 `clock_wipe` · 6 `occluder_pass` · 7 `out_of_screen` · 8 `occluder_pass` · 9 `field_cascade` · 10 `parade_push` · 11 `cube_turn` · 12 `out_of_screen` · 13 `clock_wipe`。

没有下载或生成任何素材；图片都是仓库里已有的文件。
