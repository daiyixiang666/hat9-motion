# `mosaic` · 照片墙拼合 · Mosaic Reveal

<img src="../../assets/previews/fx/mosaic.webp" width="480" alt="mosaic 横屏"> <img src="../../assets/previews/fx/mosaic_v.webp" width="160" alt="mosaic 竖屏">

**怎么动**：小图块从远处飞进来，拼成一面照片墙，然后镜头推向其中一块，直到它铺满画面。`images` 给 1…24 张，比例不限：少于 12 张时用不同的裁切补足；12–24 张时一张占一块，格子排法跟着张数变。可以混入视频片段（最多 6 个同时播放，其余显示静止画面）。

| 项 | 内容 |
|---|---|
| 类别 | 照片 |
| 适合的句子 | 大量案例、作品合集 |
| 建议时长 | 2.5–3 秒 |
| 参数 | `focus`, `image`, `images`, `video` |
| 横屏 / 竖屏 | ✓ / ✓（尺寸用 vmin，竖屏自动缩放） |
| 人气依据 | Mosaic Photo Reveal 1.6万份 |

```json
{
 "scene": "fx",
 "fx": "mosaic",
 "theme": "ink",
 "topic": "商业拆解",
 "images": [
  "assets/broll/towers.jpg",
  "assets/broll/tokyo.jpg",
  "assets/broll/trails.jpg",
  "assets/broll/factory.jpg",
  "assets/broll/port.jpg",
  "assets/broll/meeting.jpg",
  "assets/broll/crossing.jpg",
  "assets/broll/office.jpg",
  "assets/broll/screens.jpg",
  "assets/broll/cranes.jpg",
  "assets/broll/nightroad.jpg",
  "assets/broll/charts.jpg"
 ],
 "line": "写字楼、工厂、港口、街头，每个画面后面*都是一门生意*。",
 "t": "@关键词"
}
```

**已知坑**：无
