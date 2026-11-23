# fx5_physics 示例 · 画面上每个事实的出处

《这个仓库自己的几个数》只讲这个仓库本身：每个数都能在仓库里数出来或量出来，下面写明怎么复现。

字幕时间：这条片没有配音，`python3 examples/fx5_physics/make_timing.py` 按每秒 5.6 字排出 `assets/audio/words.json`。

| # | 效果 | 画面上的事实 | 怎么复现 |
|---|---|---|---|
| 1 | `shatter_swap` | 0.20.0 时 188 个效果；现在登记了 218 个 | 188：`CHANGELOG.md` 0.20.0「205 个动效（188 个效果 + 17 种转场）」；218：`python3 -c "import sys; sys.path.insert(0, 'scripts'); from h9 import aefx; print(len(set(aefx.FX) - {'plate', 'apply_style', 'ctx_parts'}))"`（2026-11-22，0.22.0 合入 30 个新效果之后） |
| 2 | `coin_pile` | `fx2_physics.py` 710 行、`fx4_flow.py` 1,451 行、`fx4_work.py` 2,242 行；1 枚 = 100 行 | `wc -l scripts/h9/fx/fx2_physics.py scripts/h9/fx/fx4_flow.py scripts/h9/fx/fx4_work.py`（同一天） |
| 3 | `balance_scale` | 撞击声 9 个（hit 4、slam 3、boom 2），风声 8 个（whoosh 3、whoosh_soft 3、whoosh_deep 2） | `ls assets/sfx`，按文件名前缀数 wav |
| 4 | `paper_fold` | video.json 的四块：`meta`、`beats`、`"@词"` 对时、`render` | `references/video-json.md`；`SKILL.md` A 流程第 3–7 步 |
| 5 | `rope_pull` | 67 条示例里 20 条是 9:16（29.9%），47 条是 16:9 | `examples/*/video.json` 的 `meta.aspect`（没写的按 16:9 算）：`python3 -c "import json,glob,collections; c=collections.Counter(json.load(open(f)).get('meta',{}).get('aspect','16:9') for f in glob.glob('examples/*/video.json')); print(c)"`（0.22.0，含本示例和其余 fx5 示例） |
| 6 | `domino_cost` | 9 → 20 → 35 → 98 → 148 → 165 秒 | `examples/fx4/SOURCES.md` 第 6 行：00:06:31 开始，`brief check` 00:06:40、`stills` 00:06:51、`sample` 00:07:06、竖屏 `render` 00:08:09、横屏 `render` 00:08:59、`review` 00:09:16，每一关结束时距开始的累计秒数 |
