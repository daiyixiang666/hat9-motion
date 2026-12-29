# fx7 toys 示例 · 画面上每个数的出处

《这个仓库的几个数：七个物理玩具》用本仓库自己能数出来的事实演示七个「物理玩具」效果。片子不用任何照片或素材，画面全部由效果画出来；每个数都可以在仓库里重新数一遍。

竖屏用 `press`（浅色）渲染，横屏用 `reel`（深色）渲染：

```
python3 scripts/hat9.py render examples/fx7_toys/video.json --aspect 9:16
python3 scripts/hat9.py render examples/fx7_toys/video.json --aspect 16:9 --style reel
```

字幕时间：这条片没有配音，`python3 examples/fx7_toys/make_timing.py` 按每秒 5.6 字排出 `assets/audio/words.json`，每个 `"@词"` 都有真实时间。

| # | 效果 | 画面上的事实 | 怎么数 / 出处 |
|---|---|---|---|
| 1 | `vinyl_drop` | 音效库有 56 个 wav 文件，全部是代码合成的 | `ls assets/sfx/*.wav \| wc -l` → 56；`SKILL.md` 硬规则「音效用 `scripts/sfx.py` 合成的」 |
| 2 | `arc_collect` | 动效和转场从 197 个加到 243 个：+8、+30、+8 | `CHANGELOG.md` 0.20.0「新效果 8 个」、同步到「205 个动效（188 个效果 + 17 种转场）」（加之前 205 − 8 = 197）；0.22.0「新效果 30 个、新转场 8 种」（205 + 38 = 243） |
| 3 | `badge_unlock` | 风格 26 种，每种一条示例片（一格 = 一种风格） | `CHANGELOG.md` 0.18.0「同步到 26 种风格」；0.19.0「示例成片 26 条，每种风格一条」；`SKILL.md` 简介「内置 26 种风格」 |
| 4 | `pinball_path` | 文案 → video.json → build.py → 渲染 → mp4 | `SKILL.md`「A. 整片」第 3–7 步；`AGENTS.md` 第 3 条（`plan` 出 `video.json`，`render` 出片）；`SKILL.md` 目录「`scripts/build.py` video.json → HyperFrames 工程」 |
| 5 | `sand_away` | 0.22.0 去掉了效果页画面中间那行重复字幕，只留按时间走的字幕 | `CHANGELOG.md` 0.22.0「效果页不再在画面中间多画一行同样的字幕，只留按时间走的字幕」 |
| 6 | `coin_spin_settle` | 许可证是 MIT | `LICENSE` 第 1 行「MIT License」；`SKILL.md` 头部 `license: MIT` |
| 7 | `confetti_fall` | 0.22.0 一共 243 个动效和转场；`goal` 也写 243，所以彩纸是满额 520 片 | `SKILL.md` 简介「243 个……AE 动效与转场」；`CHANGELOG.md` 0.22.0 |
