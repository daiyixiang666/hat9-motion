# `interlude` · 空镜过场 · Interlude

<img src="../../assets/previews/fx/interlude.webp" width="480" alt="interlude 横屏"> <img src="../../assets/previews/fx/interlude_v.webp" width="160" alt="interlude 竖屏">

**怎么动**：上下黑边合拢，几段素材按节奏切换、每个镜头都在移动，角落画出章节标签、时间码跳动、标出素材来源，最后黑边打开。

| 项 | 内容 |
|---|---|
| 类别 | 节奏 |
| 适合的句子 | 章节之间的空镜、纯音乐段 |
| 建议时长 | 1–8 秒（按时长伸缩） |
| 参数 | `beats`, `bpm`, `clips`, `grade`, `kicker`, `letterbox`, `source`, `title` |
| 横屏 / 竖屏 | ✓ / ✓（尺寸用 vmin，竖屏自动缩放） |
| 人气依据 | 不说话的 2.8 秒 |

```json
{
 "scene": "fx",
 "fx": "interlude",
 "clips": [
  "assets/clips/taxis.mp4",
  "assets/clips/avenue.mp4",
  "assets/clips/shoppers.mp4"
 ],
 "kicker": "Chapter 02",
 "title": "它真正卖的是什么",
 "source": "档案片 · Prelinger Archives（公有领域）",
 "t": "@关键词"
}
```

**已知坑**：无
