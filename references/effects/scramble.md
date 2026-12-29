# `scramble` · 乱码解码 · Decoder

<img src="../../assets/previews/fx/scramble.webp" width="480" alt="scramble 横屏"> <img src="../../assets/previews/fx/scramble_v.webp" width="160" alt="scramble 竖屏">

**怎么动**：每个字位都是一条随机字符的转轮，一格一格地跳到正确的字上（不是滑过去），从左到右依次停稳。

| 项 | 内容 |
|---|---|
| 类别 | 字效 |
| 适合的句子 | 技术名词、英文代号 |
| 建议时长 | 2–3 秒 |
| 参数 | `pool`, `text` |
| 横屏 / 竖屏 | ✓ / ✓（尺寸用 vmin，竖屏自动缩放） |
| 人气依据 | 科技类标题高频 |

```json
{
 "scene": "fx",
 "fx": "scramble",
 "theme": "ink",
 "topic": "AI 与判断",
 "text": "JUDGMENT",
 "line": "AI 时代最贵的能力，叫*判断力*。",
 "host": true,
 "t": "@关键词"
}
```

**已知坑**：无
