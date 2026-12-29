# fx8 type 示例 · 画面上每个事实的出处

《玻璃和铝膜：两种立体字》用玻璃和铝膜气球自己的历史演示 `glass_type` 和 `foil_balloon`。

竖屏用 `reel`（深色）渲染，横屏用 `press`（浅色）渲染：

```
python3 scripts/hat9.py render examples/fx8_type/video.json --aspect 9:16
python3 scripts/hat9.py render examples/fx8_type/video.json --aspect 16:9 --style press
```

字幕时间：这条片没有配音，`python3 examples/fx8_type/make_timing.py` 按每秒 5.6 字排出 `assets/audio/words.json`，每个 `"@词"` 都有真实时间。

第一拍玻璃后面的夜景车流来自 Mixkit（素材编号 4240，Mixkit 免费许可），不随仓库再分发：放进 `$H9_MEDIA/broll/city/`，或删掉 `media` 这一行，改用风格色的光带。

| # | 效果 | 画面上的事实 | 出处 |
|---|---|---|---|
| 2 | `glass_type` | 已知最早的玻璃制品是珠子，约公元前三千纪中期，距今约 4500 年 | https://en.wikipedia.org/wiki/Glass （"The earliest known glass objects, of the mid-third millennium BC, were beads"） |
| 3 | `foil_balloon` | 铝膜气球从 1970 年代末开始生产 | https://en.wikipedia.org/wiki/Balloon （"Beginning in the late 1970s"） |
| 4 | `foil_balloon` | 金属化薄膜能让氦气几周不漏掉 | https://en.wikipedia.org/wiki/Balloon （"ability to keep the helium gas from escaping for several weeks"） |
