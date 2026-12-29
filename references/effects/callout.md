# `callout` · 引线标注 · Line Callout

<img src="../../assets/previews/fx/callout.webp" width="480" alt="callout 横屏"> <img src="../../assets/previews/fx/callout_v.webp" width="160" alt="callout 竖屏">

**怎么动**：主体上弹出一个点，引线画出去，标签沿着线滑出来。底图用 `image` 或 `video`（可配 `focus`）。标一个点写 `x`、`y`、`text`、`sub`；多个点写 `points: [{x, y, text, sub}, …]`，最多 4 个。点在画面右边三分之一时，标签转向左边；靠近顶部时，标签放到下方。

| 项 | 内容 |
|---|---|
| 类别 | 照片 |
| 适合的句子 | 指出图里的细节 |
| 建议时长 | 2–3 秒 |
| 参数 | `focus`, `image`, `points`, `sub`, `text`, `video`, `x`, `y` |
| 横屏 / 竖屏 | ✓ / ✓（尺寸用 vmin，竖屏自动缩放） |
| 人气依据 | Call-Out Titles 4.5K份 |

```json
{
 "scene": "fx",
 "fx": "callout",
 "theme": "ink",
 "topic": "商业拆解",
 "image": "assets/broll/charts.jpg",
 "x": 24,
 "y": 36,
 "text": "增长 ≠ 利润",
 "sub": "GROWTH IS NOT PROFIT",
 "line": "注意这里：*增长*，不等于赚钱。",
 "t": "@关键词"
}
```

**已知坑**：竖屏时图片裁切不同，x / y 要按竖屏重新给。
