# fx7 photo 示例 · 画面上每个事实的出处

《从加加林到登月：六种照片处理》用太空竞赛的公开事实和公有领域照片演示六个照片处理效果。照片来自本地素材库 `$H9_MEDIA/demo/img/`（不随仓库分发；文件名、来源和授权见下表，都是维基共享资源上的公有领域图片，没有下载新图，也没有生成图）。

横屏用 `reel`（深色）渲染，竖屏用 `press`（浅色）渲染：

```
python3 scripts/hat9.py render examples/fx7_photo/video.json --aspect 16:9
python3 scripts/hat9.py render examples/fx7_photo/video.json --aspect 9:16 --style press
```

字幕时间：这条片没有配音，`python3 examples/fx7_photo/make_timing.py` 按每秒 5.6 字排出 `assets/audio/words.json`，每个 `"@词"` 都有真实时间。

| # | 效果 | 画面上的事实 | 照片（文件 · 来源 · 授权） | 事实出处 |
|---|---|---|---|---|
| 1 | `spiral_engrave` | 1961 年 4 月 12 日加加林乘东方 1 号完成人类第一次太空飞行，历时 108 分钟 | `lss_gagarin.jpg` · https://commons.wikimedia.org/wiki/File:Yuri_Gagarin_(1961)_-_Restoration.jpg （Arto Jousi / 芬兰摄影艺术博物馆，修复版）· 公有领域 | https://en.wikipedia.org/wiki/Vostok_1 （"12 April 1961"，flight duration "1 hour 48 minutes"） |
| 2 | `slit_time` | 23 天后（1961 年 5 月 5 日）谢泼德乘自由 7 号完成美国首次载人亚轨道飞行，全程约 15 分钟 | `freedom7_launch.jpg` · https://commons.wikimedia.org/wiki/File:Launch_of_Freedom_7_-_GPN-2000-000859.jpg （NASA）· 公有领域 | https://en.wikipedia.org/wiki/Mercury-Redstone_3 （"May 5, 1961"，flight "15 minutes 22 seconds"）；4 月 12 日到 5 月 5 日相隔 23 天 |
| 3 | `divider_reveal` | 1962 年肯尼迪在莱斯大学演讲（讲台上是总统徽章）；右边的「轮廓」是本效果在渲染时对同一张照片做的索贝尔边缘运算，不是另一张照片 | `kennedy_rice.jpg` · https://commons.wikimedia.org/wiki/File:Kennedy_at_Rice_University_-_GPN-2000-001618.jpg （NASA）· 公有领域 | 照片说明同上（Kennedy at Rice University, 1962-09-12） |
| 4 | `redact_lift` | 演讲原文片段（"We choose to go to the moon … not because they are easy, but because they are hard …"），中文为本片的翻译 | （无照片，文件页由效果绘制） | JFK 图书馆演讲全文：https://www.jfklibrary.org/learn/about-jfk/historic-speeches/address-at-rice-university-on-the-nations-space-effort （美国政府作品，公有领域） |
| 5 | `cinemagraph` | 1969 年 7 月 16 日阿波罗 11 号由土星五号在肯尼迪航天中心发射；下半部分的烟流动是效果做的位移，照片本身是静止的 | `apollo11_launch.jpg` · https://commons.wikimedia.org/wiki/File:Apollo_11_Launch_-_GPN-2000-000630.jpg （NASA）· 公有领域 | https://www.nasa.gov/mission/apollo-11/ （"launched on July 16, 1969"） |
| 6 | `ascii_pass` | 阿波罗 11 号三名宇航员（左起阿姆斯特朗、柯林斯、奥尔德林）；飞船上的阿波罗导航计算机只有 2048 个字的可擦写内存 | `lss_apollo_crew.jpg` · https://commons.wikimedia.org/wiki/File:Apollo_11_Crew.jpg （NASA）· 公有领域 | https://en.wikipedia.org/wiki/Apollo_Guidance_Computer （"2048 words of erasable magnetic-core memory"） |
