# fx5 light 示例 · 画面上每个事实的出处

《光影和质感：六个效果》讲的是这个仓库自己，画面上的数字都来自仓库本身，下面写明怎么复现。

字幕时间：这条片没有配音，`python3 examples/fx5_light/make_timing.py` 按每秒 5.6 字排出 `assets/audio/words.json`，每个 `"@词"` 都有真实时间。

| # | 效果 | 画面上的事实 | 怎么复现 |
|---|---|---|---|
| 1 | `blueprint_draw` | 竖屏画面 1080 × 1920 px（图上的长宽比按这两个数画） | `scripts/h9/core.py` 的 `ASPECTS["9:16"] = (1080, 1920)` |
| 2 | `xray_scan` | `fx4_work.py` 2242 行、`fx4_flow.py` 1451 行，共 3693 行；段高按这两个数的真实比例（61% / 39%） | `wc -l scripts/h9/fx/fx4_work.py scripts/h9/fx/fx4_flow.py` |
| 3 | `spotlight_stage` | 出片不需要任何 API key；配音用本地 TTS、渲染用 HyperFrames、音效由 `scripts/sfx.py` 合成、字体只用 OFL / Apache 等许可 | `SKILL.md`（「零 API key 可出片」「本技能本身不需要任何 key」「音效用 scripts/sfx.py 合成的」「字体只用 assets/fonts.json 里登记的字体（OFL / Apache …）」） |
| 4 | `glass_number` | 243 个动效与转场（218 个效果 + 25 种转场） | `SKILL.md` 的 description：「243 个……AE 动效与转场」；效果数：`python3 -c "import sys; sys.path.insert(0, 'scripts'); from h9 import aefx; print(len(set(aefx.FX) - {'plate', 'apply_style', 'ctx_parts'}))"` → 218；转场：`gallery/effects.json` 的 `transitions` 共 25 项（0.22.0） |
| 5 | `emboss_foil` | MIT 许可，可商用，需保留版权声明 | `LICENSE`（MIT License 原文：允许使用、复制、修改、发布、销售，条件是保留版权和许可声明） |
| 6 | `heat_map` | 截至 0.21.0 共 28 次提交，分布在 11 天，按周（周一开头，10 月 26 日那周到 11 月 16 日那周）× 星期排成 4 × 7 的格子，没有提交的日子是 0；最多的一天 10 月 31 日（周六，5 次，与 11 月 7 日并列，取较早的一天） | `git log --format=%ad --date=short \| sort \| uniq -c`（0.21.0 时的仓库，`git log 51a3dea`） |
