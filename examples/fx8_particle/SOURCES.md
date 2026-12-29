# fx8 particle 示例 · 画面上每个事实的出处

《水晶宫：六种粒子与流体》用伦敦水晶宫的公开史实演示六个效果。两张图片来自本地素材库 `$H9_MEDIA/demo/img/`（不随仓库分发；来源见下表，都是维基共享资源上的公有领域图片）。

横屏用 `reel`（深色）渲染，竖屏用 `press`（浅色）渲染：

```
python3 scripts/hat9.py render examples/fx8_particle/video.json --aspect 16:9
python3 scripts/hat9.py render examples/fx8_particle/video.json --aspect 9:16 --style press
```

字幕时间：这条片没有配音，`python3 examples/fx8_particle/make_timing.py` 按每秒 5.6 字排出 `assets/audio/words.json`，每个 `"@词"` 都有真实时间。

| # | 效果 | 画面上的事实 | 出处 |
|---|---|---|---|
| 1 | `ink_drop` | 1850 年 6 月 11 日，园艺师帕克斯顿在吸墨纸上画了最初的草图 | https://en.wikipedia.org/wiki/The_Crystal_Palace （"he doodled onto a sheet of pink blotting paper"；"head gardener for the Duke of Devonshire"） |
| 2 | `swarm_morph` | 293,000 块玻璃；建筑叫 The Crystal Palace（水晶宫） | 同上（"The 293,000 panes of glass were manufactured by Chance Brothers"） |
| 3 | `snow_globe` | 1851 年立在伦敦海德公园 | 同上（"originally erected in Hyde Park in London to house the Great Exhibition of 1851"） |
| 4 | `photo_cloud` | 1801 年的画：夜里的炼铁炉；1851 年的大厅；相隔 50 年（1851 − 1801） | https://en.wikipedia.org/wiki/Coalbrookdale_by_Night （"an oil painting by Philip James de Loutherbourg, from 1801"；画的是 Madeley Wood Furnaces）；图片 `lss_coalbrookdale.jpg` = https://commons.wikimedia.org/wiki/File:Philipp_Jakob_Loutherbourg_d._J._002.jpg ；`lss_crystal_palace.jpg` = https://commons.wikimedia.org/wiki/File:Crystal_Palace_-_interior.jpg （J. McNeven） |
| 5 | `thread_weave` | 参观者能看到棉花从纺纱到成布的全过程 | https://en.wikipedia.org/wiki/Great_Exhibition （"could watch the entire process of cotton production from spinning to finished cloth"） |
| 6 | `paper_burn` | 1936 年 11 月 30 日起火，几小时内烧毁 | https://en.wikipedia.org/wiki/The_Crystal_Palace （"Within hours, the Palace was destroyed"） |

第 6 拍的 1851 — 1936 是从海德公园建成到烧毁的年份；建筑在 1854 年搬到了西德纳姆山，烧毁的是搬过去的那一座。
