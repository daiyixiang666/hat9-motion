# `chapter_breather` · 章节喘息 · Chapter Breather

<img src="../../assets/previews/fx/chapter_breather.webp" width="480" alt="chapter_breather 横屏"> <img src="../../assets/previews/fx/chapter_breather_v.webp" width="160" alt="chapter_breather 竖屏">

**怎么动**：两章之间歇一口气：上一章的标题打勾、划掉、变暗，它的要点逐条打勾；进度条往前走一格，巨大的章节号从灰色的旧数字翻到强调色的新数字，新一章的大标题从下面升上来。横屏时数字在右侧，竖屏时在最上面。

| 项 | 内容 |
|---|---|
| 类别 | 节奏 |
| 适合的句子 | 「第一部分讲完了，接下来……」；三章以上的长片 |
| 建议时长 | 2.5–5 秒；短于 2 秒会跳过要点 |
| 横屏 / 竖屏 | ✓ / ✓ |

**参数**

| 参数 | 类型 | 默认 | 说明 |
|---|---|---|---|
| `next` | 文字（必填） | — | 下一章的标题 |
| `done` | 文字 | 无 | 刚讲完的那一章 |
| `n` | 数字 | 2 | 下一章是第几章，也就是翻出来的大数字 |
| `total` | 2–12 | 3 | 一共几章，决定进度条分几格 |
| `recap` | 文字列表 | 无 | 上一章的 0–4 条要点 |

```json
{
 "scene": "fx",
 "fx": "chapter_breather",
 "done": "距离怎么定的",
 "next": "纪录怎么降的",
 "n": 2,
 "total": 3,
 "recap": [
  "1908 年：终点在国王包厢前",
  "1921 年：定为 42.195 公里"
 ],
 "line": "1921年，这个距离成了标准。"
}
```

**必填**：`next`；`n` 和 `total` 按自己的章节数写

**最小写法**：

```json
{"scene": "fx", "fx": "chapter_breather", "done": "第一章", "next": "第二章", "n": 2, "total": 3}
```

**已知坑**：整条片子的 `total` 要写成一样，不然进度条的格数会变。

**实现**：`scripts/h9/fx/chapter_breather.py`。
