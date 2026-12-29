# `slides` · 幻灯片翻页 · Slide Deck

<img src="../../assets/previews/fx/slides.webp" width="480" alt="slides 横屏"> <img src="../../assets/previews/fx/slides_v.webp" width="160" alt="slides 竖屏">

**怎么动**：当前幻灯片占满屏幕，下方缩略图条标出位置；页数少时一页页推过，页数多时快速翻动再慢下来停在重点页，并向局部推近。

| 项 | 内容 |
|---|---|
| 类别 | 文档 |
| 适合的句子 | PPT、财报会、发布会页 |
| 建议时长 | ≤8 页每页 ≥0.6 秒；快翻 4–5 秒 |
| 参数 | `counter`, `focus`, `pdf`, `slides`, `title`, `zoom` |
| 横屏 / 竖屏 | ✓ / ✓（尺寸用 vmin，竖屏自动缩放） |
| 人气依据 | VideoHive Cinematic Parallax Slideshow 5.4K（Openers 第 1）· Photo Slideshow 3D II 2.2K |

```json
{
 "scene": "fx",
 "fx": "slides",
 "theme": "paper",
 "topic": "做内容",
 "slides": [
  "../../assets/previews/mixue_16x9.jpg",
  "../../assets/previews/screen_16x9.jpg",
  "../../assets/previews/atlas_16x9.jpg",
  "../../assets/previews/doc_16x9.jpg",
  "../../assets/previews/poster_16x9.jpg"
 ],
 "focus": 3,
 "title": "五条示例成片",
 "line": "五条成片的封面，*一页页*翻过去。",
 "src": "hat9-motion 示例成片",
 "t": "@关键词"
}
```

**已知坑**：无
