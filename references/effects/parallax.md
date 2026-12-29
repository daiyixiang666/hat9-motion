# `parallax` · 2.5D 照片视差 · Photo Parallax

<img src="../../assets/previews/fx/parallax.webp" width="480" alt="parallax 横屏"> <img src="../../assets/previews/fx/parallax_v.webp" width="160" alt="parallax 竖屏">

**怎么动**：干净的底图和抠出来的主体放在前后不同的远近上，镜头往前推，主体和背景拉开距离。可以加标题，标题夹在前后两层中间。底层用 `plate`、`image` 或 `video`（可配 `focus`）；前景 `fg` 可不给（一张抠好的透明 PNG）。

| 项 | 内容 |
|---|---|
| 类别 | 照片 |
| 适合的句子 | 开场大图、人物故事 |
| 建议时长 | 2–4 秒 |
| 参数 | `fg`, `focus`, `image`, `plate`, `text`, `video` |
| 横屏 / 竖屏 | ✓ / ✓（尺寸用 vmin，竖屏自动缩放） |
| 人气依据 | VoluMax 2.64万份 · MDMZ 教程 1171万播放 |

```json
{
 "scene": "fx",
 "fx": "parallax",
 "theme": "ink",
 "topic": "商业拆解",
 "text": "成交",
 "plate": "assets/broll/silhou_plate.jpg",
 "fg": "assets/broll/silhou_fg.png",
 "line": "流量再大，最后都要落到*成交*。",
 "t": "@关键词"
}
```

**已知坑**：需要先抠图 + 修补背景板（scripts/cutout 流程）；主体太小时视差不明显。
