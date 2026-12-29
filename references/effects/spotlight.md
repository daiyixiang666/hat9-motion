# `spotlight` · 聚光灯 · Spotlight

<img src="../../assets/previews/fx/spotlight.webp" width="480" alt="spotlight 横屏"> <img src="../../assets/previews/fx/spotlight_v.webp" width="160" alt="spotlight 竖屏">

**怎么动**：整个画面变暗只留一处亮框，光圈先从全画面收拢到第一个目标，再在各目标间滑动，每处带编号标签。

| 项 | 内容 |
|---|---|
| 类别 | 屏幕 |
| 适合的句子 | 「看这里」「只看这一行」 |
| 建议时长 | 2–3 秒 |
| 参数 | `boxes`, `dark_chrome`, `dim`, `frame`, `image`, `start`, `url`, `video`, `zoom` |
| 横屏 / 竖屏 | ✓ / ✓（尺寸用 vmin，竖屏自动缩放） |
| 人气依据 | VideoHive Explainer Video Toolkit 4 2.5K |

```json
{
 "scene": "fx",
 "fx": "spotlight",
 "theme": "ink",
 "topic": "怎么用",
 "image": "assets/gallery_top.jpg",
 "frame": "browser",
 "url": "daiyixiang666.github.io/hat9-motion/gallery/",
 "boxes": [
  {
   "box": [
    16,
    238,
    240,
    194
   ],
   "label": "讲数据"
  },
  {
   "box": [
    16,
    652,
    240,
    194
   ],
   "label": "讲文化"
  },
  {
   "box": [
    520,
    652,
    240,
    194
   ],
   "label": "讲游戏"
  }
 ],
 "line": "看这里：讲数据、讲文化、讲游戏，*各有各的画面*。",
 "t": "@关键词"
}
```

**已知坑**：无
