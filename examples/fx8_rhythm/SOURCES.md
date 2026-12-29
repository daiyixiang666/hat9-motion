# fx8 rhythm 示例 · 画面上每个事实的出处

《跑进两小时》用男子马拉松世界纪录的公开数据演示九个「节奏和基础」效果：`blur_focus` `reaction` `think_loop` `pop` `chapter_breather` `line_csv` `loading` `slice_text` `dual`。

横屏用 `reel` 渲染，竖屏用 `press` 渲染：

```
python3 scripts/hat9.py render examples/fx8_rhythm/video.json --aspect 16:9
python3 scripts/hat9.py render examples/fx8_rhythm/video.json --aspect 9:16 --style press
```

字幕时间：这条片没有配音，`python3 examples/fx8_rhythm/make_timing.py` 按每秒 5.6 字排出 `assets/audio/words.json`。改了哪一句或哪一拍的长度，重跑一次这个脚本。

下面每个网页都在 2026-12-28 打开核对过；「原文」一栏是页面上的说法。

| # | 效果 | 画面上的事实 | 原文 | 出处 |
|---|---|---|---|---|
| 1 | `blur_focus` | 马拉松全程 42.195 公里 | 页面写明标准距离 42.195 km | https://en.wikipedia.org/wiki/Marathon |
| 2 | `reaction` | 1896 年雅典奥运会百米决赛起跑，五个人，姿势各不相同 | 图注："Artist's rendering of the start of the 100 metres final"；六人进决赛，一人退出，五人参赛；冠军 Thomas Burke 的蹲踞式起跑 "was uncommon at that time" | https://en.wikipedia.org/wiki/Athletics_at_the_1896_Summer_Olympics_–_Men%27s_100_metres ；https://en.wikipedia.org/wiki/Thomas_Burke_(athlete) |
| 4 | `pop` | 1908 年伦敦奥运会，终点定在国王包厢前 | 赛程 26 英里 385 码，终点在王室包厢前 | https://en.wikipedia.org/wiki/Marathon ；https://en.wikipedia.org/wiki/Athletics_at_the_1908_Summer_Olympics_–_Men%27s_marathon |
| 5 | `chapter_breather` | 1921 年，这个距离成为标准 | 1921 年 5 月由国际田联定为标准距离 | https://en.wikipedia.org/wiki/Marathon |
| 6 | `line_csv` | 1910–2026 年每十年末的男子世界纪录；116 年快了 41 分钟（160.57 → 119.50 分钟） | 逐条见 `assets/marathon_record.csv` 的成绩、日期、选手三列 | https://en.wikipedia.org/wiki/Marathon_world_record_progression |
| 7 | `loading` | 跑到 30 公里左右「撞墙」，原因是糖原耗尽 | 页面写明通常在 30 公里前后发生，由肝脏和肌肉里的糖原耗尽引起 | https://en.wikipedia.org/wiki/Hitting_the_wall |
| 8 | `slice_text` | 2026 年伦敦，萨维跑出 1:59:30 | "First man to break 2:00:00 in a record-eligible marathon"（Sabastian Sawe，2026 年 4 月 26 日） | https://en.wikipedia.org/wiki/Marathon_world_record_progression |

**表格怎么来的**：每一行取那一年年底有效的世界纪录，所以 1970 和 1980 两行是同一个成绩（2:08:33.6，1969 年创造）；最后一行是 2026 年的现行纪录。分钟数由成绩换算，保留两位小数。

**`loading` 的百分比是演示用的进度**，不是任何测量结果。

## 图片

- `assets/start_1896.jpg`：1896 年雅典奥运会百米决赛起跑的上色画，作者不详，公有领域。https://commons.wikimedia.org/wiki/File:100m_sprint_1896_Olympics.jpg
- `assets/still_16x9.jpg`、`assets/still_9x16.jpg`：这条片自己的两帧画面（第 2 拍），给最后一拍的横竖双屏用。
