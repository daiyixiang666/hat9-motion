# fx7 cards 示例 · 画面上每个事实的出处

《太空竞赛：七种卡片编排》用太空竞赛的公开事实和公有领域照片演示七个卡片编排效果。照片来自本地素材库 `$H9_MEDIA/demo/img/`（不随仓库分发；文件名和来源见下表，都是维基共享资源上的公有领域图片）。

横屏用 `reel`（深色）渲染，竖屏用 `press`（浅色）渲染：

```
python3 scripts/hat9.py render examples/fx7_cards/video.json --aspect 16:9
python3 scripts/hat9.py render examples/fx7_cards/video.json --aspect 9:16 --style press
```

字幕时间：这条片没有配音，`python3 examples/fx7_cards/make_timing.py` 按每秒 5.6 字排出 `assets/audio/words.json`，每个 `"@词"` 都有真实时间。

| # | 效果 | 画面上的事实 | 出处 |
|---|---|---|---|
| 1 | `fan_deal` | 加加林 1961 年 4 月 12 日第一个进入太空；谢泼德 1961 年（5 月 5 日）是第一个进入太空的美国人；阿姆斯特朗、奥尔德林、柯林斯 1969 年执行阿波罗 11 号 | https://en.wikipedia.org/wiki/Vostok_1 （"12 April 1961"）；https://en.wikipedia.org/wiki/Mercury-Redstone_3 （"May 5, 1961"）；https://en.wikipedia.org/wiki/Apollo_11 |
| 2 | `stack_cover` | 1957 年 10 月 4 日苏联发射第一颗人造卫星斯普特尼克 1 号；1961 年 4 月 12 日东方 1 号（加加林）首次载人航天；1969 年 7 月 20 日阿波罗 11 号首次载人登月 | https://en.wikipedia.org/wiki/Sputnik_1 （"4 October 1957"）；https://en.wikipedia.org/wiki/Vostok_1 ；https://en.wikipedia.org/wiki/Apollo_11 （"July 20, 1969"） |
| 3 | `cover_flow` | 阿姆斯特朗生于 1930 年 8 月 5 日（指令长）；奥尔德林生于 1930 年 1 月 20 日（登月舱驾驶员）；柯林斯生于 1930 年 10 月 31 日（指令舱驾驶员） | https://en.wikipedia.org/wiki/Neil_Armstrong ；https://en.wikipedia.org/wiki/Buzz_Aldrin ；https://en.wikipedia.org/wiki/Michael_Collins_(astronaut) ；分工见 https://en.wikipedia.org/wiki/Apollo_11 |
| 4 | `shuffle_deck` | 阿波罗 7 号 1968.10 首次载人、地球轨道；8 号 1968.12 首次绕月；9 号 1969.03 在地球轨道测试登月舱；10 号 1969.05 月球轨道彩排、没有着陆；11 号 1969.07.20 登上月面 | https://en.wikipedia.org/wiki/Apollo_7 ；https://en.wikipedia.org/wiki/Apollo_8 ；https://en.wikipedia.org/wiki/Apollo_9 ；https://en.wikipedia.org/wiki/Apollo_10 （"dress rehearsal"）；https://en.wikipedia.org/wiki/Apollo_11 |
| 5 | `filter_collapse` | 水星计划 6 次载人飞行（MR-3、MR-4、MA-6 至 MA-9）+ 双子星 3–12 号 10 次 + 阿波罗 7–17 号 11 次 = 27 次；其中阿波罗 11 次；登上月面的是阿波罗 11、12、14、15、16、17 号共 6 次（1969.07、1969.11、1971.02、1971.07、1972.04、1972.12） | https://en.wikipedia.org/wiki/Project_Mercury ；https://en.wikipedia.org/wiki/Project_Gemini ；https://en.wikipedia.org/wiki/Apollo_program （"six of which landed"，各任务日期见表） |
| 6 | `pack_up` | 阿波罗 11 号在宁静海着陆，带回 21.5 公斤月球样本（岩石、月壤、岩芯） | https://en.wikipedia.org/wiki/Apollo_11 （"Tranquility Base"；"21.5 kg (47.5 lb) of lunar material"；core samples） |
| 7 | `condense_card` | 1969–1972 年共有 12 人登上月球；第一位是阿姆斯特朗（1969），最后离开月面的是塞尔南（阿波罗 17 号，1972）；6 次登月、每次 2 人下到月面；开场的 12 个名字按登月先后排列：阿姆斯特朗、奥尔德林（11 号）、康拉德、比恩（12 号）、谢泼德、米切尔（14 号）、斯科特、欧文（15 号）、约翰·杨、杜克（16 号）、塞尔南、施密特（17 号） | https://en.wikipedia.org/wiki/List_of_people_who_have_walked_on_the_Moon ；https://en.wikipedia.org/wiki/Gene_Cernan （"the last person to walk on the Moon"） |

| 照片 | 来源（公有领域） |
|---|---|
| `shepard_portrait.jpg` | https://commons.wikimedia.org/wiki/File:Alan_Shepard_1962_NASA_portrait.jpg |
| `lss_gagarin.jpg` | https://commons.wikimedia.org/wiki/File:Yuri_Gagarin_(1961)_-_Restoration.jpg |
| `armstrong_portrait.jpg` | https://commons.wikimedia.org/wiki/File:Neil_Armstrong_pose.jpg |
| `aldrin_portrait.jpg` | https://commons.wikimedia.org/wiki/File:Buzz_Aldrin.jpg |
| `collins_portrait.jpg` | https://commons.wikimedia.org/wiki/File:Michael_Collins_(S69-31742,_restoration).jpg |
| `sputnik_replica.jpg` | https://commons.wikimedia.org/wiki/File:Sputnik_asm.jpg |
| `aldrin_moon.jpg` | https://commons.wikimedia.org/wiki/File:Aldrin_Apollo_11_original.jpg （摄影：Neil Armstrong） |
| `earthrise_1968.jpg` | https://commons.wikimedia.org/wiki/File:NASA-Apollo8-Dec24-Earthrise.jpg （阿波罗 8 号，Bill Anders） |
| `lss_apollo_firststep.jpg` | https://commons.wikimedia.org/wiki/File:Apollo_11_first_step.jpg |
