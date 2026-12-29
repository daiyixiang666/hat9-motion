# 透明背景导出：把效果叠到自己的视频上

只想要一个数字、一张图表或一段字，放进剪映、达芬奇、Premiere、Final Cut 里和自己的画面叠在一起时用。

```bash
python3 scripts/hat9.py alpha 片子目录                          # 每个效果拍各出一段透明 .mov
python3 scripts/hat9.py alpha 片子目录 --beat 5 --aspect both    # 只要第 5 拍，横竖屏各一段
python3 scripts/hat9.py alpha 片子目录 --whole --tail 0.5 --sfx  # 整条时间线一段，末帧多停 0.5 秒，另存音效
```

只有一个效果时，写一份只有一个 beat 的 `video.json`（最小写法见 `references/effects/<id>.md`）再导出。

## 选项

| 选项 | 作用 |
|---|---|
| `--beat` | 第几拍（从 1 数）或 beat 的 `id`；可以重复写或用逗号分隔。不写就导出全部效果拍 |
| `--aspect` | `16x9` / `9x16` / `both`；不写按 `meta.aspect` |
| `--format` | `prores`（默认）= ProRes 4444 带 alpha 的 .mov；`webm` = VP9 带 alpha，文件小，适合网页；`png` = 每段一个 PNG 序列文件夹 |
| `--quality` | `normal`（默认）/ `proxy`：文件约为四分之一到一半（看画面内容），仍带 alpha |
| `--backing` | 主体背后的衬底。默认 `none` 不加；`shadow` 柔和光晕，深色字要叠在深色画面上时用（文件约大 2.5 倍）；`plate` 半透明圆角底板 |
| `--whole` | 整条时间线导出成一段 |
| `--tail 0.5` | 最后一帧多停 0.5 秒，给剪辑留余量 |
| `--sfx` | 把这段的音效另存成同名 .wav（只有音效，没有人声和音乐） |
| `--out` | 输出到哪个目录；默认 `<片子目录>/alpha/` |
| `--style` | 用哪种风格的颜色和字体；默认 `meta.style` |

## 会得到什么

- 片段里只有效果本身：数字、卡片、图表、物件，连同它们自己的阴影。页面底色、纸纹、页眉、字幕、步骤导航、主持人和转场都不在里面。
- 片段长度等于这一拍的长度，入场动画从第一帧开始。
- 输出目录里还有 `README.txt`（怎么放进剪辑软件）和 `manifest.json`（每段对应第几拍、时长、尺寸、帧率、格式）。
- 每段导出后自动抽 3 帧检查透明通道：整帧不透明或整帧全透明都算失败，命令的退出码非 0。

## 哪些底会自动去掉

有些效果自己画了地面、天空或底纹，导出时只去掉这一层，主体照常：

| 效果 | 去掉的 | 留下的 |
|---|---|---|
| `arc_progress` | 天空、云、山 | 弧线、太阳、数字 |
| `cluster_zoom` | 海面底色 | 陆地、城市、气泡 |
| `cut_line` | 线下方的底色 | 分数线、斜纹、卡片 |
| `phase_disc` | 竖屏下方的水面 | 圆盘、数字 |
| `cover_flow` `center_build` | 地面 | 主体和倒影 |
| `paper_puppet` | 脚下的纸条地面 | 纸偶、道具、图表 |
| `stretch_word` | 背后的超大淡字 | 被拉长的词 |
| `silver_ribbon` | 背后的光晕 | 丝带、文字 |
| `voice_orb` | 竖屏下方的光 | 小球和它的光晕、文字 |
| `loop_flow` `gravity_lens` | 点阵底、数字后的底色 | 流程图、网格、数字 |
| 大多数真 3D 效果 | 天空、墙、地面 | 立体的字和物件、它们落在地上的影子 |
| `snow_globe` | 房间和桌子 | 水晶球和底座 |
| `brick_type` | 积木底板 | 积木字和影子 |
| `neon_tube` | 砖墙 | 灯管、支架和电线 |
| `core_sample` `liquid_metal` | 背景 | 主体，连同左边的土层、字脚下的水银面 |

`cover_flow` 两侧的卡片、`sequence_lanes` 的泳道本来就是半透明的，会透出你的画面。真 3D 的玻璃也是真透明的：你的画面会从玻璃里透出来，但不会被折弯；高光、边缘和光斑保留。真 3D 每一秒要算的时间比普通效果长得多，先只导出一拍看看。

## 哪些不能透明导出

会直接拒绝并说明原因，不会给你一段错的：

- 整屏就是照片或视频的效果：`parallax` `portal` `plate` `match_cut` `mosaic` `callout` `footage` `media` `montage` `beat_cut` `pip` `freeze_frame` `speed_ramp` `hud_lock` `glass` `text_mask` `type_mask` `interlude` `reaction` `earth_zoom` `clip_style` `photo_ripple` `ascii_pass` `cinemagraph` `divider_reveal` `slit_time` `seg_flood`
- 样子就是背景本身的效果：`spotlight_stage` `glass_number` `black_slam` `blueprint_draw` `cold_open` `talking_head` `aurora_band` `constellation_form` `geo_drift` `marble_flow` `orb_tunnel` `rising_dust` `vertigo` `reeded_glass` `moire_lens` `wave_interference`
- 铺满整屏的墙、整页和推进到屏幕里的镜头：`card_wall` `mosaic_number` `device_spin` `lenticular` `wind_poster` `spiral_engrave` `voronoi_split`
- 整个画面是一个立体场景的真 3D 效果：`night_city` `million_dots` `real_volume` `data_terrain` `liquid_tubes` `monolith` `infinity_room` `popup_book` `paper_plane` `gallery_walk` `time_tunnel` `sea_mirror` `photo_cloud` `vault_open`
- 整片是一个连续场景的风格（`studio` `clay` `atlas` `iso3d` `chrome3d` `thread`）：加 `--style` 换一个风格再导出

## 常见问题

- **提示「整帧不透明：背景没有去掉」**：这个效果自己带着铺满画面的底，这一段不能用来叠加。换一个意思相近的效果再导出（在 `references/sentence-to-visual.md` 里找同一句型）。
- **深色字叠在深色画面上看不清**：放到画面亮一点的位置，或加 `--backing shadow`。
- **达芬奇里边缘发暗或发亮**：片段右键「片段属性」→「Alpha 模式」选「直通」。
- **剪映里怎么放**：剪映专业版（桌面版）导入 .mov，拖到主视频上面的轨道。
