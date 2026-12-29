# fx7 optical 示例 · 画面上每个事实的出处

《阿波罗 11 号：六种光学表面》用阿波罗 11 号任务的公开事实和 NASA 公有领域照片演示六个光学表面效果。照片来自本地素材库 `$H9_MEDIA/demo/img/`（不随仓库分发；文件名和来源见下表，都是维基共享资源上的公有领域图片）。

横屏用 `reel`（深色）渲染，竖屏用 `press`（浅色）渲染：

```
python3 scripts/hat9.py render examples/fx7_optical/video.json --aspect 16:9
python3 scripts/hat9.py render examples/fx7_optical/video.json --aspect 9:16 --style press
```

字幕时间：这条片没有配音，`python3 examples/fx7_optical/make_timing.py` 按每秒 5.6 字排出 `assets/audio/words.json`，每个 `"@词"` 都有真实时间。

| # | 效果 | 画面上的事实 | 出处 |
|---|---|---|---|
| 1 | `wind_poster` | 1969 年 7 月 16 日，阿波罗 11 号由土星五号在肯尼迪航天中心发射 | NASA 任务页 https://www.nasa.gov/mission/apollo-11/ （"Apollo 11 launched on July 16, 1969"）；照片 `apollo11_launch.jpg` = https://commons.wikimedia.org/wiki/File:Apollo_11_Launch_-_GPN-2000-000630.jpg （NASA，公有领域） |
| 2 | `reeded_glass` | 7 月 20 日登月；休斯敦任务控制中心在登月舱外活动时的照片 | 登月日期：https://en.wikipedia.org/wiki/Apollo_11 （"July 20 at 20:17 UTC"）；照片 `lss_apollo_mcc.jpg` = https://commons.wikimedia.org/wiki/File:View_of_Mission_Control_during_lunar_surface_Apollo_11_EVA_(S69-39593).jpg |
| 3 | `lenticular` | 月面上那张著名的宇航员照片拍的是奥尔德林，摄影者是阿姆斯特朗 | 照片 `aldrin_moon.jpg` = https://commons.wikimedia.org/wiki/File:Aldrin_Apollo_11_original.jpg （作者栏：Neil Armstrong）；A 面 `armstrong_portrait.jpg` = https://commons.wikimedia.org/wiki/File:Neil_Armstrong_pose.jpg |
| 4 | `moire_lens` | 带回 21.5 公斤（47.5 磅）月球样本 | https://en.wikipedia.org/wiki/Apollo_11 （"21.5 kg (47.5 lb) of lunar material"） |
| 5 | `photo_ripple` | 三名宇航员中两人走上月面，柯林斯（照片中间，胸牌 COLLINS）留在月球轨道的指令舱 | https://en.wikipedia.org/wiki/Apollo_11 （Collins "remained in lunar orbit aboard the CM Columbia"）；照片 `lss_apollo_crew.jpg` = https://commons.wikimedia.org/wiki/File:Apollo_11_Crew.jpg （左起 Armstrong、Collins、Aldrin，胸牌可见） |
| 6 | `silver_ribbon` | 7 月 24 日三人全部安全返回（溅落） | NASA 任务页 https://www.nasa.gov/mission/apollo-11/ （splashdown July 24, 1969） |
