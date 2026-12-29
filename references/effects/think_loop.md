# `think_loop` · 想一想 · Think Loop

<img src="../../assets/previews/fx/think_loop.webp" width="480" alt="think_loop 横屏"> <img src="../../assets/previews/fx/think_loop_v.webp" width="160" alt="think_loop 竖屏">

**怎么动**：一个对话气泡在中间轻轻呼吸，三个点轮流跳动，几个大小不一的问号绕着气泡慢慢转。整个循环在这一拍里正好转完整数圈，放在停顿下面不会突然断掉。

| 项 | 内容 |
|---|---|
| 类别 | 节奏 |
| 适合的句子 | 主播停下来想一想、抛出一个问题、「为什么偏偏是……」 |
| 建议时长 | 1.5–4 秒 |
| 横屏 / 竖屏 | ✓ / ✓ |

**参数**

| 参数 | 类型 | 默认 | 说明 |
|---|---|---|---|
| `text` | 文字 | 无 | 气泡里的话，不写就只有三个点 |
| `orbits` | 0–8 | 5 | 绕着转的小东西的个数，一半是问号，一半是小点 |
| `glyph` | 一个字符 | ? | 把问号换成别的，比如 `!` 或 `¥` |

```json
{
 "scene": "fx",
 "fx": "think_loop",
 "theme": "lemon",
 "text": "为什么是 42.195？",
 "line": "马拉松为什么是42.195公里？"
}
```

**必填**：无

**最小写法**：

```json
{"scene": "fx", "fx": "think_loop", "text": "让我想想"}
```

**已知坑**：它是停顿时的垫片，不承载信息；超过 4 秒会显得拖。

**实现**：`scripts/h9/fx/think_loop.py`。
