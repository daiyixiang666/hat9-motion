# fx6_ui 示例 · 画面上每个事实的出处

《这个仓库怎么用》只讲这个仓库本身：界面是自己画的中性 App（舞台），上面的每个数字和名字都能在仓库里数出来或查到，下面写明怎么复现（2026-11-29，0.22.0 之后）。

字幕时间：这条片没有配音，`python3 examples/fx6_ui/make_timing.py` 按每秒 5.6 字排出 `assets/audio/words.json`。

出片：`python3 scripts/hat9.py render examples/fx6_ui/video.json --aspect 9:16`（默认 `reel`，深色）；浅色横屏：`--style screen --aspect 16:9`。

| # | 效果 | 画面上的事实 | 怎么复现 |
|---|---|---|---|
| 1 | `tap_press` | fx4 示例共 1,419 帧（47.3 秒 × 每秒 30 帧） | `examples/fx4/build/reel_16x9/timeline.json` 的 `duration`（47.3）和 `fps`（30） |
| 2 | `sheet_rise` | fx4 9 拍、fx5_physics / fx5_hooks / fx5_camera 各 6 拍；fx5_physics：reel、9:16、37 秒、静音 | 各 `examples/<名>/video.json` 的 `beats` 条数；`examples/fx5_physics/video.json` 的 `meta`（`style`、`aspect`、`duration`、`silent`） |
| 3 | `list_insert` | fx5_voicetype 2,544 行、fx4_work 2,242、fx5_light 2,221、fx5_physics 1,867、fx5_transitions 1,834；去掉不是 fx5 的 fx4_work 后 fx5_transitions 排第四 | `wc -l scripts/h9/fx/fx5_*.py scripts/h9/fx/fx4_work.py` |
| 4 | `toggle_flow` | 0.20.0 时 188 个效果；0.22.0 每一组新效果 6 个（钩子、物理、跟口播各 6 个）；188 + 6 × 3 = 206 是算出来的示意，不是某个版本的数 | `CHANGELOG.md` 0.20.0「205 个动效（188 个效果 + 17 种转场）」；0.22.0 各组列表 |
| 5 | `card_expand` | 强调色 reel `#ff5a1f`、screen `#2f5bff`、press `#d21f1f`、minimal `#2a52e0`；reel 底色 `#121110`、正文字体 `noto-sans-sc` | `styles/reel.py`（`BG`、`ACC`、`fonts.body`）、`styles/screen.py`、`styles/press.py`、`styles/minimal.py` 的 `tokens.accent` |
| 6 | `swipe_deck` | 六条 fx5 示例里 9:16 两条（hooks、physics），16:9 四条（camera、light、transitions、voicetype） | `examples/fx5_*/video.json` 的 `meta.aspect` |
| 7 | `type_search` | 示例目录里有 fx2、fx3、fx4、fx5_camera、fx5_hooks、fx5_light、fx5_physics、fx5_transitions（画面只列这 8 个）；含「fx5_p」的只有 fx5_physics | `ls examples/` |
| 8 | `drag_reorder` | 按拍数排：fx2 16、fx5_transitions 11、fx4 9、fx5_camera / fx5_hooks / fx5_light / fx5_physics / fx5_voicetype 各 6、fx3 3（fx4 从第二拖到第三） | 各 `examples/<名>/video.json` 的 `beats` 条数 |
| 9 | `notif_stack` | 0.18.0（11-13，8 种新风格）、0.19.0（11-13，四种风格重做竖屏）、0.20.0（11-20，讲流程的步骤导航）、0.21.0（11-21，按真实录音对时）、0.22.0（11-22，30 个新效果）：11-13 到 11-22 十天五个版本 | `CHANGELOG.md` 各版本标题和第一条；`git log --oneline` |
| 10 | `step_form` | fx5_physics 示例：风格 reel、画幅 9:16、静音、37 秒 | `examples/fx5_physics/video.json` 的 `meta` |
| 11 | `pull_refresh` | 0.20.0：效果 188、转场 17、合计 205；0.22.0：效果 218、转场 25、合计 243 | `CHANGELOG.md` 0.20.0；0.22.0 提交说明「243 effects and transitions in total (218 + 25)」 |
| 12 | `cursor_tour` | 效果 218、转场 25、音效 56 个 wav；配方卡在 `references/effects`、转场登记在 `scripts/h9/fx.py`、音效在 `assets/sfx` | 同上；`ls assets/sfx/*.wav \| wc -l` |

## 下半屏（9:16，y 1350 以下，作画面用）的数据

| 效果 | 画面上的事实 | 怎么复现 |
|---|---|---|
| `tap_press` | fx4 每一拍的秒数 5.0、6.0、5.5、4.5、5.5、6.0、3.0、6.0、5.8（折线）；9 拍；风格 reel | `examples/fx4/build/reel_16x9/timeline.json` 的 `beats[].d`、`style` |
| `sheet_rise` | 列表接着：fx5_light 6 拍、fx5_transitions 11 拍、fx5_voicetype 6 拍、fx3 3 拍；面板接着：6 拍、字幕每行 16 字 | 各 `video.json` 的 `beats` 条数；`examples/fx5_physics/video.json` 的 `meta.caption_len` |
| `list_insert` | 接着：fx5_hooks 1,831 行、fx5_camera 1,423 行（计数 6 → 7 → 6） | `wc -l scripts/h9/fx/fx5_hooks.py scripts/h9/fx/fx5_camera.py` |
| `toggle_flow` | 0.22.0 新增 30 个效果；0.22.0 合计 218 个效果；动效总数（含转场）0.14.1 174 → 0.20.0 205 → 0.22.0 243（折线） | 0.22.0 提交说明「30 new effects」「218 + 25」；`CHANGELOG.md` 0.14.1（174 个动效）、0.20.0（205 个动效） |
| `card_expand` | 卡片墙接着：atlas `#ffb02e`、doc `#f0a640`、ink `#b2271f`、pixel `#ffec27`；reel 详情接着：文字色 `#f2ede4`、次要色 `#8a847a`、卡片色 `#1b1a18` | 各风格 `tokens.accent`；`styles/reel.py` 的 `FG`、`MUTED`、`CARD` |
| `swipe_deck` | 滑走的六条示例按画幅落进两栏（和上面同一份数据） | 同第 6 行 |
| `type_search` | 屏幕键盘按下 f、x、5、_、p，和搜索框里的字同一帧 | 同第 7 行 |
| `drag_reorder` | 接着：fx5_light、fx5_physics、fx5_voicetype 各 6 拍，fx3 3 拍 | 同第 8 行 |
| `notif_stack` | 锁屏上已有的旧通知：0.17.0（11-12，14 种风格重做画面）、0.16.1（11-11，压暗画面上换浅色字）、0.16.0（11-11，换弱模型也能出合格片） | `CHANGELOG.md` 0.16.0、0.16.1、0.17.0 |
| `step_form` | 6 拍；字幕每行 16 字；每一拍的秒数 5.0、6.0、6.0、7.0、5.5、7.5（折线） | `examples/fx5_physics/video.json` 的 `beats`（`d`）、`meta.caption_len` |
| `pull_refresh` | 钩子 0 → 6、跟口播 0 → 6（0.22.0 新增的两个分类）、风格 26 → 26 | `CHANGELOG.md` 0.22.0（「开场钩子」「跟口播（新分类）」）、0.18.0（「同步到 26 种风格」）、`SKILL.md`（26 种风格） |
| `cursor_tour` | 示例 67 条、风格 26 种 | `git ls-tree HEAD examples/` 里带 `video.json` 的目录数（0.22.0）；`SKILL.md` |
