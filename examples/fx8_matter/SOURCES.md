# fx8 matter 示例 · 画面上每个事实的出处

《五种材质，五个真数字》让五种材质各说一件关于自己的事：水银、毛、冰、霓虹灯管、积木。没有照片，画面全部由代码画出。

竖屏用 `reel`（深色）渲染，横屏用 `press`（浅色）渲染：

```
python3 scripts/hat9.py render examples/fx8_matter/video.json --aspect 9:16
python3 scripts/hat9.py render examples/fx8_matter/video.json --aspect 16:9 --style press
```

字幕时间：这条片没有配音，`python3 examples/fx8_matter/make_timing.py` 按每秒 5.6 字排出 `assets/audio/words.json`，每个 `"@词"` 都有真实时间。

下面每个网页都在 2026-12-27 打开核对过；「原文」一栏是页面上的句子。

| # | 效果 | 画面上的事实 | 原文 | 出处 |
|---|---|---|---|---|
| 1 | `liquid_metal` | 水银是唯一一种常温常压下是液体的金属元素 | "mercury is the only metallic element that is known to be liquid at standard temperature and pressure" | https://en.wikipedia.org/wiki/Mercury_(element) |
| 2 | `fur_type` | 海獭每平方厘米最多有 15 万根毛，是所有动物里最密的 | "With up to 150,000 strands of hair per square centimetre (970,000/in2), its fur is the densest of any animal." | https://en.wikipedia.org/wiki/Sea_otter |
| 3 | `ice_melt` | 四年以上的老冰占北极海冰的比例：1988 年 26%，2013 年 7% | "In 1988, ice that was at least 4 years old accounted for 26% of the Arctic's sea ice. By 2013, ice that age was only 7% of all Arctic sea ice." | https://en.wikipedia.org/wiki/Arctic_sea_ice_decline |
| 4 | `neon_tube` | 1910 年 12 月，巴黎车展，两根 12 米长的红色霓虹灯管 | "From December 3 to 18, 1910, Claude demonstrated two large (12-metre (39 ft) long), bright red neon tubes at the Paris Motor Show" | https://en.wikipedia.org/wiki/Neon_lighting |
| 5 | `brick_type` | 三块 2×4 积木有 1560 种拼法；六块超过 9 亿种 | 数列第 3 项 1560，第 6 项 915103765；"Number of ways, counted up to symmetry, to build a contiguous building with n … blocks of size 2 X 4" | https://oeis.org/A112389 |

第 5 条的数法：能靠旋转重合的只算一种，积木要连成一体。画面里的字用 156 块积木拼成，每块代表 10 种，可以逐块数。
