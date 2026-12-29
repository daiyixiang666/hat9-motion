# fx8 立体转场示例 · 出处

《五种立体转场》：11 拍，共 34.9 秒、无配音，五种转场每种用两次，第二次换了方向、颜色或随机种子。同一份 `video.json` 出两个版本：竖屏深色 `reel`（默认）和横屏浅色 `poster`（`--style poster --aspect 16:9`）。

## 数字

| 拍 | 画面 | 数字 | 怎么数 |
|---|---|---|---|
| 1、2 | 标题、玻璃字 | 5 种转场 | `scripts/h9/fx.py` 的 `TR_FAMILIES["fx8_covers"]` 有 5 个名字 |
| 3 | 材质墙 | 材质 28、灯光 8、地面 6 | `references/stage3d.md`：第 5 节材质表里的名字 28 个（27 种实物材质加平光画面 `screen`），第 4 节灯光表 8 行，「地面」一段列出 6 种（`none` 是不要地面，不算） |
| 4 | 分割线扫过同一堆小球 | 「颜色自动跟着风格走」 | 没写 `tr_color` 时颜色取自当前风格。两张图是同一个 `ball_flood`、同一个时刻，只把风格从 `reel`（深色）换成 `poster`（浅色） |
| 6 | 气球字 | 16 遍 | `references/stage3d.md` 第 2 节：成片每帧 16 次采样；动得快的几帧会自动加倍，所以写「至少」 |
| 7 | 五张卡 | 丝绸、小球、闸门、纸张、圆环 | 五种转场各自挡住镜头的东西 |
| 8 | 格子图 | 12 个方向 | 每种转场可选的方向数：丝绸 4，其余四种各 2（`scripts/h9/fx/fx8_covers.py` 的 `KINDS`） |
| 10 | 两根柱子 | 0.8 秒、1.6 秒 | `tr_dur` 的最小值和最大值（同一个文件的 `_params`） |

## 照片和画

来自本地素材库 `$H9_MEDIA/demo/img/`，不随仓库分发；自己渲染这个示例时，把同名文件放进素材库，或者把路径换成自己的图片。年份都写在来源页上。

| 拍 | 画面上的字 | 文件 | 来源、作者、许可 |
|---|---|---|---|
| 1 | 开场底图 | `apollo11_launch.jpg` | https://commons.wikimedia.org/wiki/File:Apollo_11_Launch_-_GPN-2000-000630.jpg · NASA · 公有领域 |
| 5 | 1968 年，地球升起 | `earthrise_1968.jpg` | https://commons.wikimedia.org/wiki/File:NASA-Apollo8-Dec24-Earthrise.jpg （"Taken on 24 December 1968"）· NASA / Bill Anders · 公有领域 |
| 5 | 1969 年，人在月面 | `aldrin_moon.jpg` | https://commons.wikimedia.org/wiki/File:Aldrin_Apollo_11_original.jpg （"21 July 1969"）· Neil Armstrong · 公有领域 |
| 5 | 2010 年，空间站 | `cde_iss_sts132.jpg` | https://commons.wikimedia.org/wiki/File:International_Space_Station_after_undocking_of_STS-132.jpg （"23 May 2010"）· NASA / STS-132 机组 · 公有领域 |
| 9 | 约 1830 年，神奈川冲浪里 | `cde_great_wave.jpg` | https://commons.wikimedia.org/wiki/File:The_Great_Wave_off_Kanagawa.jpg （"original was created between 1829-1832"，所以写「约」）· 葛饰北斋原作的后世翻刻 · 公有领域 |
| 9 | 1844 年，雨、蒸汽和速度 | `lss_rain_steam_speed.jpg` | https://commons.wikimedia.org/wiki/File:Turner_-_Rain,_Steam_and_Speed_-_National_Gallery_file.jpg （"Rain, Steam and Speed – The Great Western Railway (1844)"）· J. M. W. Turner · 公有领域 |
| 9 | 1851 年，水晶宫 | `lss_crystal_palace.jpg` | https://commons.wikimedia.org/wiki/File:Crystal_Palace_-_interior.jpg （"coloured lithograph, 1851"）· J. McNeven · 公有领域 |
| 11 | 结尾底图 | `cde_blue_sky.jpg` | https://commons.wikimedia.org/wiki/File:Blue_Sky_with_Clouds.jpg · Jeffrey Betts · CC0 |

`assets/` 里的 34 张图都是这个仓库自己的代码画出来的：`material_*.jpg` 是 27 种材质的样张（第 28 种 `screen` 用来显示照片和屏幕，本身没有样子，没有样张），`cover_*.jpg` 是五种转场各一帧，`balls_*.jpg` 是小球转场在两种风格下的同一帧。丝绸、小球、闸门、纸张和圆环也都由代码实时画出。

## 转场顺序（写在下一拍上）

2 `silk_sweep` · 3 `ball_flood` · 4 `blast_doors` · 5 `paper_storm` · 6 `ring_portal` · 7 `silk_sweep`（向下，金色）· 8 `blast_doors`（上下）· 9 `ring_portal`（从右边来）· 10 `ball_flood`（右边先涌上来，另一种堆法）· 11 `paper_storm`（向左）。第 2、6 拍本身是三维画面，用来检查前后都是三维时也能接。
