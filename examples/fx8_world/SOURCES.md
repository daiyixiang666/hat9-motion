# fx8 world 示例 · 画面上每个事实的出处

《从选择到回家：登月的七个地方》用阿波罗 11 号的公开事实演示七个「镜头走进去的地方」。每个地方的天空、地面、光和物体都由效果实时画出来；照片有六张，全部是公有领域的 NASA / 历史照片，放在素材库里（`$H9_MEDIA/demo/img/`），不随仓库分发，渲染前请换成你自己的照片或设好 `H9_MEDIA`。

横屏用 `reel`（深色）渲染，竖屏用 `riso`（浅色）渲染：

```
python3 scripts/hat9.py render examples/fx8_world/video.json --aspect 16:9
python3 scripts/hat9.py render examples/fx8_world/video.json --aspect 9:16 --style riso
```

字幕时间：这条片没有配音，`python3 examples/fx8_world/make_timing.py` 按每秒 5.6 字排出 `assets/audio/words.json`，每个 `"@词"` 都有真实时间。

| # | 效果 | 画面上的事实 | 出处 |
|---|---|---|---|
| 1 | `monolith` | 1962 年 9 月 12 日，总统在莱斯大学说「我们选择登月」 | https://www.nasa.gov/image-article/president-john-f-kennedy-rice-university/ （"We choose to go to the Moon"；September 12, 1962） |
| 2 | `infinity_room` | 高峰时有 40 万人参与登月计划 | https://www.nasa.gov/history/the-first-step-langleys-contributions-to-apollo/ （"At its peak, the Apollo program employed 400,000 Americans"） |
| 2 | `infinity_room` | 送上去 3 个人 | https://www.nasa.gov/history/apollo-11-mission-overview/ （三人机组） |
| 3 | `popup_book` | 火箭有 36 层楼高 | https://www.nasa.gov/learning-resources/for-kids-and-students/what-was-the-saturn-v-grades-5-8/ （"111 meters (363 feet) tall, about the height of a 36-story-tall building"） |
| 3 | `popup_book` | 1969 年 7 月 20 日那一小步；约 6.5 亿人在电视机前看 | https://www.nasa.gov/history/apollo-11-mission-overview/ （"An estimated 650 million people watched Armstrong's televised image"） |
| 4 | `paper_plane` | 7 月 16 日发射，19 日进入月球轨道，20 日登月，24 日回来 | https://www.nasa.gov/history/apollo-11-mission-overview/ （"launched from Cape Kennedy on July 16, 1969"；first lunar orbit insertion on July 19；landing on July 20；splashdown on July 24） |
| 5 | `gallery_walk` | 1969 年 7 月 16 日，肯尼迪角，发射；1969 年 7 月 20 日，静海 | https://www.nasa.gov/history/apollo-11-mission-overview/ （"Cape Kennedy"；"Sea of Tranquility"） |
| 5 | `gallery_walk` | 1968 年 12 月 24 日，绕月途中拍下「地球升起」 | https://www.nasa.gov/mission/apollo-8/ （"Anders took the 'Earthrise' photo while in lunar orbit on December 24, 1968"） |
| 6 | `time_tunnel` | 1957 年，第一颗人造卫星 | https://www.nasa.gov/history/sputnik//index.html （"History changed on October 4, 1957"；"The world's first artificial satellite"） |
| 6 | `time_tunnel` | 1961 年，人第一次绕地球飞行 | https://science.nasa.gov/resource/yuri-gagarin-first-human-in-space/ （"On April 12, 1961"；"became the first human to orbit the Earth"） |
| 6 | `time_tunnel` | 1968 年，人第一次绕月飞行 | https://www.nasa.gov/mission/apollo-8/ （"the first humans to orbit the Moon"） |
| 6 | `time_tunnel` | 1969 年，人第一次登上月球 | https://www.nasa.gov/history/apollo-11-mission-overview/ （July 20, 1969） |
| 7 | `sea_mirror` | 1969 年 7 月 24 日，落回太平洋 | https://www.nasa.gov/history/apollo-11-mission-overview/ （"splashed down in the Pacific Ocean"） |

`infinity_room` 里 3 和 400,000 之间闪过的数字是动画的中间值，不是数据。`time_tunnel` 里一圈光是固定的年数，门与门的距离按年份等比例画。`popup_book` 和 `paper_plane` 里的房子、灯塔、气球、雪山是示意，不是实景。

| 照片 | 用在 | 授权 |
|---|---|---|
| `apollo11_launch.jpg`（Apollo 11 Launch, GPN-2000-000630） | `gallery_walk` | 公有领域（NASA） |
| `earthrise_1968.jpg`（NASA-Apollo8-Dec24-Earthrise） | `gallery_walk` | 公有领域（NASA） |
| `cde_aldrin_apollo11.jpg`（Aldrin Apollo 11） | `gallery_walk` | 公有领域（NASA） |
| `aldrin_moon.jpg`（Aldrin Apollo 11 original） | `time_tunnel` | 公有领域（NASA） |
| `sputnik_replica.jpg`（Sputnik asm，复制品） | `time_tunnel` | 公有领域 |
| `lss_gagarin.jpg`（Yuri Gagarin 1961, restoration） | `time_tunnel` | 公有领域 |
