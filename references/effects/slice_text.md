# `slice_text` · 斜切分割 · Slice Text

<img src="../../assets/previews/fx/slice_text.webp" width="480" alt="slice_text 横屏"> <img src="../../assets/previews/fx/slice_text_v.webp" width="160" alt="slice_text 竖屏">

**怎么动**：一行大字被一条斜线切成上下两半：上半从左边、下半从右边冲进来合成完整的字，0.9 秒时两半再错开一下、弹回去。

| 项 | 内容 |
|---|---|
| 类别 | 字效 |
| 适合的句子 | 打破纪录的数字、反转、「一分为二」 |
| 建议时长 | 2–4.5 秒 |
| 横屏 / 竖屏 | ✓ / ✓ |

**参数**

| 参数 | 类型 | 默认 | 说明 |
|---|---|---|---|
| `text` | 文字（必填） | — | `\|` 换行，`*强调*` 变成强调色；越短字越大 |

```json
{
 "scene": "fx",
 "fx": "slice_text",
 "theme": "red",
 "text": "1:59:30",
 "line": "2026年伦敦，萨维跑进了两小时。"
}
```

**必填**：`text`

**最小写法**：

```json
{"scene": "fx", "fx": "slice_text", "text": "1:59:30"}
```

**已知坑**：切线穿过字的中间，合上之前读不出来，不要在 0.5 秒内就切走。

**实现**：`scripts/h9/aefx.py`。
