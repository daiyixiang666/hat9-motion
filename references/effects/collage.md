# `collage` · 拼贴剪纸 · Collage

<img src="../../assets/previews/fx/collage.webp" width="480" alt="collage 横屏"> <img src="../../assets/previews/fx/collage_v.webp" width="160" alt="collage 竖屏">

**怎么动**：撕边的照片碎片每两帧动一次，一格一格地落在纸面上，配胶带和一支手绘箭头。`images` 给 1–9 张，比例不限（每块保持原图的形状；视频片段在自己的框里播放）；`text` 是手写便条的内容。

| 项 | 内容 |
|---|---|
| 类别 | 照片 |
| 适合的句子 | 资料拼贴、证据 |
| 建议时长 | 2–3 秒 |
| 参数 | `focus`, `image`, `images`, `text`, `video` |
| 横屏 / 竖屏 | ✓ / ✓（尺寸用 vmin，竖屏自动缩放） |
| 人气依据 | Fakeplastictree 203.5万播放 |

```json
{
 "scene": "fx",
 "fx": "collage",
 "theme": "paper",
 "topic": "商业拆解",
 "images": [
  "assets/broll/factory.jpg",
  "assets/broll/port.jpg",
  "assets/broll/crossing.jpg"
 ],
 "text": "一条供应链",
 "line": "工厂、港口、人流，拼在一起才是*完整的生意*。",
 "t": "@关键词"
}
```

**已知坑**：无
