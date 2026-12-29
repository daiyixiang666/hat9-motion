# fx7 ambient 示例 · 画面上每个事实的出处

《旅行者 1 号：六种环境背景》用旅行者 1 号任务的公开事实演示六个环境背景效果。这条片子不用任何照片或素材，背景全部由效果实时画出来。

横屏用 `reel`（深色）渲染，竖屏用 `riso`（浅色）渲染：

```
python3 scripts/hat9.py render examples/fx7_ambient/video.json --aspect 16:9
python3 scripts/hat9.py render examples/fx7_ambient/video.json --aspect 9:16 --style riso
```

字幕时间：这条片没有配音，`python3 examples/fx7_ambient/make_timing.py` 按每秒 5.6 字排出 `assets/audio/words.json`，每个 `"@词"` 都有真实时间。

| # | 效果 | 画面上的事实 | 出处 |
|---|---|---|---|
| 1 | `orb_tunnel` | 1977 年 9 月 5 日，旅行者 1 号发射 | https://en.wikipedia.org/wiki/Voyager_1 （"launched by NASA on September 5, 1977"） |
| 2 | `aurora_band` | 金唱片上录有 55 种古代和现代语言的问候 | https://en.wikipedia.org/wiki/Voyager_Golden_Record （"spoken greetings in 55 ancient and modern languages"） |
| 3 | `marble_flow` | 镀金铜唱片上有 116 张图片，其中 1 张用于校准 | https://en.wikipedia.org/wiki/Voyager_Golden_Record （"116 images (one used for calibration)"；唱片为镀金铜质） |
| 4 | `geo_drift` | 电力来自 3 台放射性同位素温差发电机（RTG），燃料是钚-238 | https://en.wikipedia.org/wiki/Voyager_1 （"three radioisotope thermoelectric generators (RTGs)"；"plutonium-238"） |
| 5 | `rising_dust` | 1990 年 2 月 14 日从 60 多亿公里外拍摄的「暗淡蓝点」，地球约占 0.12 个像素 | https://en.wikipedia.org/wiki/Pale_Blue_Dot （taken February 14, 1990；"over 6 billion kilometers"；Earth "0.12 of a pixel"） |
| 6 | `constellation_form` | 2012 年 8 月 25 日越过日球层顶，进入星际空间 | https://en.wikipedia.org/wiki/Voyager_1 （"entered interstellar space on August 25, 2012"） |
