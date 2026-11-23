# fx5 示例 · 画面上每个数字的出处

《前三秒的钩子》六拍，每拍一个开场钩子效果。前五拍的数字全部取自 `examples/mixue` 已经用过、写明出处的蜜雪集团 2024 年度业绩公告数据（门店数另对照麦当劳 2024 年报），没有新数据；第六拍是这个仓库自己量出来的行数。

字幕时间：这条片没有配音，`python3 examples/fx5_hooks/make_timing.py` 按每秒 5.6 字排出 `assets/audio/words.json`，各拍的 `"@词"` 落在这些时间上。

| # | 拍 · 效果 | 画面上的事实 | 出处 / 怎么复现 |
|---|---|---|---|
| 1 | `versus_slam` | 截至 2024 年底全球门店：蜜雪冰城 46,479 家，麦当劳 43,477 家；两个方块面积按这两个数成比例 | 蜜雪集团 2024 年度业绩公告；McDonald's 2024 Form 10-K（同 `examples/mixue/video.json` 第 2 拍 `stores`） |
| 2 | `myth_bust` | 加盟和相关服务收入 6.2 亿元，占全年收入 248.3 亿元的 2.5% | 蜜雪集团 2024 年度业绩公告（同 `examples/mixue` 第 4 拍 `split`） |
| 3 | `tiny_vs_giant` | 一杯冰鲜柠檬水 ¥4；2024 年收入 248.3 亿元；比值 248.3 亿 ÷ 4 = 6,207,500,000（效果自己算的），比例断开 | 蜜雪集团 2024 年度业绩公告；¥4 售价同 `examples/mixue` 第 1 拍 `hook` |
| 4 | `price_tag_flip` | 正面 ¥4（一杯柠檬水），背面 2024 年净利润 44.5 亿元 | 蜜雪集团 2024 年度业绩公告（同 `examples/mixue` 第 1 拍） |
| 5 | `blank_fill` | 2024 年收入的 97.5% 来自卖给加盟店的商品和设备（242.1 亿元 ÷ 248.3 亿元） | 蜜雪集团 2024 年度业绩公告（同 `examples/mixue` 第 4 拍） |
| 6 | `receipt_zoom` | `scripts/h9/fx/` 里按文件名排序从 `footage.py` 到 `fx4_work.py` 的 15 个文件各自的行数；最后一行 `fx4_work.py` 2,242 行，是这个目录里（不算本次新加的 `fx5_*` 文件）最长的效果文件 | `wc -l scripts/h9/fx/footage.py scripts/h9/fx/form_fill.py scripts/h9/fx/formula.py scripts/h9/fx/freeze_frame.py scripts/h9/fx/funnel.py scripts/h9/fx/fx2_*.py scripts/h9/fx/fx3_*.py scripts/h9/fx/fx4_*.py`（0.21.0） |
