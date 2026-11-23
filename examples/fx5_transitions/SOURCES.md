# fx5 转场示例 · 出处

这条片是 `examples/fx4`《一份 video.json 怎么变成成片》的同一组 9 拍，画面、字幕时间和素材都原样取自那里（素材按 `../fx4/assets/…` 引用，没有复制）。每个事实的出处见 `examples/fx4/SOURCES.md`。改动：开场一句写明是「0.20 版有 188 个效果」（那句话说的是 0.20.0 的数，本示例自己的 `make_timing.py` 用 fx4 的稿子排出 `assets/audio/words.json`，只改这一句）；第 8 拍的逐帧检查只留前两项检查（「画面不冻住」「字号够大」，都是 fx4 实测里的检查项），停在出错帧的那一下落在口播「字号不够」上；第 2–9 拍各加了一个新转场，八个各用一次；片尾加了两拍（见下表最后两行），`chart_morph` 在那里再用一次，演示圆环 → 柱子。

| 剪辑点 | 上一拍 → 下一拍 | 转场 | 接的是什么 |
|---|---|---|---|
| 1 | `tilt_board`（188 个效果）→ `doc_edit` | `through_glyph` | 穿过大数字「188」里一个字腔 |
| 2 | `doc_edit` → `time_budget` | `object_wipe` | 文档卡片放大成下一拍的窗口 |
| 3 | `time_budget`（时间环）→ `pair_check` | `chart_morph` | 环上真实的那段弧变成下一拍的两张图卡 |
| 4 | `pair_check` → `wave_align` | `grid_flip` | 从标题处翻起的一墙牌 |
| 5 | `wave_align` → `run_clock` | `liquid_mask` | 液面按上一拍的运动方向扫入 |
| 6 | `run_clock` → `card_wall` | `slice_shuffle` | 横条错位滑走 |
| 7 | `card_wall` → `qc_sheet` | `page_peel` | 从离标题最远的角揭起 |
| 8 | `qc_sheet` → `card_wall` | `focus_pull` | 散景光斑从检查表的颜色里开出来 |

| 9 | `card_wall` → `donut`（新加的拍） | 硬切 | — |
| 10 | `donut`（25 种里 8 种新）→ `bars`（每个文件几种） | `chart_morph` | 环上强调色那段弧切成四段，变成四根柱子，落在强调色的 fx5 柱上 |

最后两拍是新加的，事实来自仓库：0.21.0 的 17 种转场 = `scripts/h9/fx.py` 内置 12 种（zoomin spin whip wipe bars iris glitch flash leak burn ink shutter）+ `fx2_transitions.py` 4 种 + `fx3_transitions.py` 1 种；`fx5_transitions.py` 新加 8 种，共 25 种，8/25 = 32%。

注意：字幕里的「188个效果」「17种转场」都是 0.20.0 的数量（开场写明了「0.20版」）；0.22.0 是 218 个效果、25 种转场。
