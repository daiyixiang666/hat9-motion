# fx8 machine 示例 · 画面上每个数的出处

《这个仓库的几个数：七台机器》用本仓库自己能数出来的事实演示七个「产品与机械」效果。画面全部由代码画出来；手机里的三张长图由 `make_pages.py` 用仓库自带的效果预览图拼成。

竖屏用 `reel`（深色）渲染，横屏用 `minimal`（浅色）渲染：

```
python3 scripts/hat9.py render examples/fx8_machine/video.json --aspect 9:16
python3 scripts/hat9.py render examples/fx8_machine/video.json --aspect 16:9 --style minimal
```

字幕时间：这条片没有配音，`python3 examples/fx8_machine/make_timing.py` 按每秒 5.6 字排出 `assets/audio/words.json`，每个 `"@词"` 都有真实时间。

所有数字都数的是 0.22.0 版（提交 `ff422f1`），以后加了新效果这些数会变，用下面的命令可以在那个提交上重新数一遍。

| # | 效果 | 画面上的事实 | 怎么数 / 出处 |
|---|---|---|---|
| 1 | `device_hero` | 每个动效都有预览图 | `docs/effects.md` 每一节都有一张 `assets/previews/fx/*.webp`；手机里的三页由 `make_pages.py` 用其中 22 张预览图拼成（页面上写着「节选」） |
| 2 | `number_wheels` | 仓库里一共 1751 个文件 | `git ls-tree -r --name-only ff422f1 \| wc -l` → 1751 |
| 3 | `prism_split` | 画廊登记了 193 个效果，按用途归成 5 组：画面 52、数据 51、文字 46、界面 25、其他 19 | `git show ff422f1:gallery/effects.json`，同一个 `id` 只数一次，按 `cat` 相加，分组见下表 |
| 4 | `gear_train` | 60 种字体、26 种风格、25 种转场（齿数 = 个数） | `assets/fonts.json` 共 60 项；`README.md`「26 种风格」「218 个效果 + 25 种转场」。转速比 60 ÷ 25 = 2.4 是齿数算出来的 |
| 5 | `explode_view` | 一条片子有字幕、动效、画面、声音四层 | 分层是本片自己的说法：`video.json` 每一拍写 `line`（字幕）、`fx`（动效）和图片 / 视频路径（画面），声音来自录音和自动对点的音效（`SKILL.md` 硬规则「音效」一条） |
| 6 | `cube_solve` | 218 个效果 + 25 种转场 = 243 | `README.md`「243 个动效：218 个效果 + 25 种转场」 |
| 7 | `vault_open` | 许可证是 MIT，可以复制、修改、商用 | `LICENSE`：MIT License，「to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies」 |

第 3 条的分组（分组是本片自己归的，括号里是 `cat` 和个数）：

- 画面 52：照片 12、物理 10、镜头 · 空间 9、光影质感 8、音视频 8、图形 4、素材 1
- 数据 51：数据 25、结构 12、流程 8、地图 6
- 文字 46：字效 26、引用 8、跟口播 6、钩子 6
- 界面 25：界面 13、文档 7、屏幕 5
- 其他 19：类型 9、人物 5、节奏 5
