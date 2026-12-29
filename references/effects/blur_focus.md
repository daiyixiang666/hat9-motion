# `blur_focus` · 模糊聚焦 · Blur Focus

<img src="../../assets/previews/fx/blur_focus.webp" width="480" alt="blur_focus 横屏"> <img src="../../assets/previews/fx/blur_focus_v.webp" width="160" alt="blur_focus 竖屏">

**怎么动**：镜头把焦点从远处的灯点拉到字上：灯从细小的亮点化成一片大光斑，变淡、慢慢飘；一句话的每个词从很重的模糊里浮出来，先后顺序打乱，每个词 0.9 秒里从放大、发虚变到清楚、停稳，最后整句同时清晰。

| 项 | 内容 |
|---|---|
| 类别 | 字效 |
| 适合的句子 | 开场的一个问题、金句、需要观众停一下的判断句 |
| 建议时长 | 3–4.5 秒 |
| 横屏 / 竖屏 | ✓ / ✓ |

**参数**

| 参数 | 类型 | 默认 | 说明 |
|---|---|---|---|
| `text` | 文字（必填） | — | `\|` 换行，`*强调*` 变成强调色 |
| `lights` | `true` 或 `false` | `true` | 字背后的光斑，不要就写 `false` |

```json
{
 "scene": "fx",
 "fx": "blur_focus",
 "text": "*两小时*|跑完 42.195 公里？",
 "line": "马拉松能不能跑进两小时？"
}
```

**必填**：`text`

**最小写法**：

```json
{"scene": "fx", "fx": "blur_focus", "text": "*差别*在判断"}
```

**已知坑**：词越多，全部清楚得越晚；超过 12 个词的长句换 `mask_up`。

**实现**：`scripts/h9/aefx.py`。
