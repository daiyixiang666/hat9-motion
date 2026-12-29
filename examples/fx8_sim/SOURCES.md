# fx8 sim 示例 · 画面上每个说法的出处

《六种材料的脾气》：六个「真模拟」效果，每个讲一件关于它自己那种材料的事。片子不用任何照片或素材，画面全部由效果算出来。

竖屏用 `press`（浅色）渲染，横屏用 `reel`（深色）渲染：

```
python3 scripts/hat9.py render examples/fx8_sim/video.json --aspect 9:16
python3 scripts/hat9.py render examples/fx8_sim/video.json --aspect 16:9 --style reel
```

字幕时间：这条片没有配音，`python3 examples/fx8_sim/make_timing.py` 按每秒 5.6 字排出 `assets/audio/words.json`，每个 `"@词"` 都有真实时间。

| # | 效果 | 画面上的说法 | 出处（打开过的页面） | 页面上的原话 |
|---|---|---|---|---|
| 1 | `silk_unveil` | 一颗蚕茧一根丝，最长约 900 米 | https://en.wikipedia.org/wiki/Bombyx_mori | “The thread is from 300 to about 900 metres” |
| 2 | `ball_pour` | 一样大的球随机堆积，最多占满约 64%（画面里也只装到 64% 的那条线） | https://en.wikipedia.org/wiki/Random_close_pack | “a maximum volume fraction of about 64%” |
| 3 | `slab_shatter` | 玻璃不会流；老窗户下厚上薄，做出来那天就这样 | https://en.wikipedia.org/wiki/Glass | “once solidified, glass stops flowing”；“already there the day it was made” |
| 4 | `ferrofluid` | 磁流体 1963 年发明，为了在失重里把燃料吸向油泵 | https://en.wikipedia.org/wiki/Ferrofluid | “A process for making a ferrofluid was invented in 1963” |
| 5 | `domino_run` | 每块比上一块大一半，约 20 块就能扳倒 112 米高塔那么大的一块 | https://www.aip.org/inside-science/dominoes-more-powerful-than-you-think 和 https://ar5iv.arxiv.org/html/1301.0615 | “about 20 solid dominoes with a growth factor of 1.5”；塔高 “112 meter” |
| 6 | `jelly_drop` | 按质量算，果冻几乎全是液体 | https://en.wikipedia.org/wiki/Gel | “Gels are mostly liquid by mass” |

第 5 条的第一块：同一篇文章写普通多米诺 “just under 2 inches tall”，约 5 厘米。验算：4.8 厘米 × 1.5¹⁹ ≈ 107 米，和 112 米对得上。
画面里的多米诺只是示意一串因果，没有按 1.5 倍逐块放大。
