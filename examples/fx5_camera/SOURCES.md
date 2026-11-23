# fx5_camera 示例 · 画面上每个事实的出处

《镜头和空间：六个三维镜头效果》讲的是这个仓库自己。画面上的数字、文件名和图片都来自仓库本身（0.21.0 时量的），下面写明怎么复现。之后仓库改动，这些数字会变。

字幕时间：这条片没有配音，`python3 examples/fx5_camera/make_timing.py` 按每秒 5.6 字排出 `assets/audio/words.json`，所以每个 `"@词"` 都有真实时间。

| # | 效果 | 画面上的事实 | 怎么复现 |
|---|---|---|---|
| 1 | `fly_through` | 26 种风格；飞过的 10 张卡是其中 10 种风格示例片的横屏封面 | `SKILL.md` 和 `references/styles.md` 列出的 26 种内置风格；封面是 `assets/previews/<风格>_16x9.jpg` |
| 2 | `device_spin` | 手机屏幕里是 `reel` 风格示例片的竖屏封面 | `assets/previews/reel_9x16.jpg` |
| 3 | `stack_explode` | `scripts/h9/fx/fx4_flow.py` 共 1451 行，按效果切成四层：共用部分（第 1–309 行）309、`time_budget`（310–637）328、`run_clock` 连同它的辅助函数（638–1129）492、`tilt_board` 连同它的辅助函数（1130–1451）322；层厚按这四个数成比例 | `wc -l scripts/h9/fx/fx4_flow.py`；`grep -n "^def " scripts/h9/fx/fx4_flow.py`（`time_budget` 在 310 行，`_roll_strips` 638，`_relax` 1130） |
| 4 | `depth_split` | 四个三维运行时的大小（KB = 字节 ÷ 1000，保留一位）：`world3d.js` 75.3、`clay3d.js` 68.1、`chrome3d.js` 55.7、`iso3d.js` 51.8 | `ls -l runtime/`：75288、68116、55691、51815 字节 |
| 5 | `crane_reveal` | 0.21.0 时 `assets/previews/` 里一共 54 张封面（0.22.0 又加了 fx5 示例的 12 张，画面和口播都写明是 0.21 版），墙上就是这 54 张（按文件名排序），标出的是第 33 张 `reel_16x9.jpg` | `git ls-tree --name-only 51a3dea assets/previews/ \| grep -c "\.jpg$"` |
| 6 | `scale_ladder` | 成片每秒 30 帧；一分钟 30 × 60 = 1,800 帧；一小时 1,800 × 60 = 108,000 帧 | `scripts/h9/core.py`：`self.fps = meta.get("fps", 30)` |
