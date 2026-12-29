# fx7 type 示例 · 画面上每个事实的出处

《八小时之外：七种字效》用工时制度的公开事实演示七个「字就是画面」的效果。没有照片，画面全部是字。

横屏用 `reel`（深色）渲染，竖屏用 `press`（浅色）渲染：

```
python3 scripts/hat9.py render examples/fx7_type/video.json --aspect 16:9
python3 scripts/hat9.py render examples/fx7_type/video.json --aspect 9:16 --style press
```

字幕时间：这条片没有配音，`python3 examples/fx7_type/make_timing.py` 按每秒 5.6 字排出 `assets/audio/words.json`，每个 `"@词"` 和逐词对时的效果（`center_build`、`reading_block`、`path_text` 的下划线）都有真实时间。

下面每个网页都在 2026-12-27 打开核对过；「原文」一栏是页面上的句子。

| # | 效果 | 画面上的事实 | 原文 | 出处 |
|---|---|---|---|---|
| 1 | `text_ring_3d` | 到 1817 年，罗伯特·欧文的口号：8 小时工作、8 小时休闲、8 小时休息 | "By 1817, he had formulated the goal of the eight-hour day"；口号 "Eight hours' labour, Eight hours' recreation, Eight hours' rest" | https://en.wikipedia.org/wiki/Eight-hour_day |
| 2 | `path_text` | 1994 年：平均每周 44 小时 | 「国家实行职工每日工作8小时、平均每周工作44小时的工时制度。」（国务院令第 146 号，1994 年 2 月 3 日；「本规定自1994年3月1日起施行。」） | https://zh.wikisource.org/wiki/国务院关于职工工作时间的规定_(1994年) |
| 2 | `path_text` | 1995 年：每周 40 小时 | 「职工每日工作8小时、每周工作40小时。」（国务院令第 174 号，1995 年 3 月 25 日；「本规定自1995年5月1日起施行。」） | https://zh.wikisource.org/wiki/国务院关于修改《国务院关于职工工作时间的规定》的决定 |
| 3 | `stretch_word` | 1995 年 5 月 1 日起，双休日；国务院令第 174 号 | 「星期六和星期日为周休息日。」（针对国家机关、事业单位；企业可以灵活安排周休息日）；"China began the two-day Saturday–Sunday weekend on May 1, 1995." | 同上一行；https://en.wikipedia.org/wiki/Workweek_and_weekend |
| 4 | `reading_block` | 《劳动法》第三十六条全文 | 「国家实行劳动者每日工作时间不超过八小时、平均每周工作时间不超过四十四小时的工时制度。」（画面把八、四十四写成数字） | https://zh.wikisource.org/wiki/中华人民共和国劳动法 （2018 年 12 月 29 日修正版） |
| 5 | `cross_tape` | 延长工作时间，每月不得超过 36 小时 | 第四十一条：「……延长工作时间每日不得超过三小时，但是每月不得超过三十六小时。」 | 同上 |
| 6 | `phrase_fill` | 每周至少休息一日 | 第三十八条：「用人单位应当保证劳动者每周至少休息一日。」 | 同上 |
| 7 | `center_build` | 法定休假日工作，不低于工资的 300% | 第四十四条第（三）项：「法定休假日安排劳动者工作的，支付不低于工资的百分之三百的工资报酬。」 | 同上 |

**44 小时和 40 小时是两份不同的文件**：《劳动法》第三十六条写的是平均每周不超过 44 小时，国务院第 174 号令写的是每周 40 小时。画面分别按各自原文写，不合并、不换算。

法律条文是公开的官方文件，不受著作权保护；画面只引用条文本身。
