# `match_cut` · 文字匹配剪辑 · Text Match Cut

<img src="../../assets/previews/fx/match_cut.webp" width="480" alt="match_cut 横屏"> <img src="../../assets/previews/fx/match_cut_v.webp" width="160" alt="match_cut 竖屏">

**怎么动**：一个词的位置纹丝不动，周围的一切硬切变换：背景、色块和字体每隔几帧换一次。每一次切换的底和字体处理都是成对设计好的，所以这个词一直看得清。`images` 给 0 张到任意多张（全部轮流出现；视频片段当底播放）。

| 项 | 内容 |
|---|---|
| 类别 | 字效 |
| 适合的句子 | 一个词贯穿多个场景 |
| 建议时长 | 2–3 秒（每 0.22 秒一切） |
| 参数 | `focus`, `images`, `text` |
| 横屏 / 竖屏 | ✓ / ✓（尺寸用 vmin，竖屏自动缩放） |
| 人气依据 | Envato Elements 标题热门第1、2名 |

```json
{
 "scene": "fx",
 "fx": "match_cut",
 "theme": "ink",
 "topic": "商业拆解",
 "text": "生意",
 "images": [
  "assets/broll/towers.jpg",
  "assets/broll/factory.jpg",
  "assets/broll/port.jpg",
  "assets/broll/crossing.jpg"
 ],
 "line": "写字楼、工厂、港口、街头，说到底都是*生意*。",
 "t": "@关键词"
}
```

**已知坑**：每个画面的底色和字色是成对设计的，换图时保持一深一浅交替。
