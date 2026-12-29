# `redact_lift` · 涂黑揭开 · Redact Lift

<img src="../../assets/previews/fx/redact_lift.webp" width="480" alt="redact_lift 横屏"> <img src="../../assets/previews/fx/redact_lift_v.webp" width="160" alt="redact_lift 竖屏">

**怎么动**：一页文件，开头字还看得见，0.4 秒一条的黑色马克笔涂条从左往右盖上去（错开出场）；涂条两端粗糙、长短不一，一行会断成 1–3 笔，像真的人手涂的。关键词一到，盖在那一句上的涂条向上翻起飞走（rotateX −70°、上移 12 px、淡出，每条 0.3 秒、间隔 50 ms），露出的句子被荧光笔刷一道，镜头朝它推近 1.5%；其余仍然涂黑。

| 项 | 内容 |
|---|---|
| 类别 | 照片 |
| 适合的句子 | 「合同里藏着一句话，几乎没人注意」「这篇演讲里，有一句后来被反复引用」——文件、条款、演讲稿、判决书 |
| 建议时长 | 5–8 秒（落点后至少 1 秒） |
| 横屏 / 竖屏 | ✓ / ✓（两种构图，见下） |

**参数**

| 参数 | 类型 | 默认 | 说明 |
|---|---|---|---|
| `lines` | 文字列表（必填） | — | 文件里的句子，一项一句（过长自动换行），最多 24 句 |
| `reveal` | 行号列表（必填） | — | 揭开哪几句（从 0 数，连续），如 `[3, 4]` |
| `kicker` / `title` | 文字 | 无 | 文件抬头（小字等宽）和标题 |
| `callout` | 文字 | 无 | 横屏右侧的引文 / 译文（最多 40 字）；竖屏是揭开那句下方的字块 |
| `source` | 文字 | 无 | 横屏引文下的出处 |
| `font` | mono / serif / sans | 英文 mono、中文 sans | 文件字体 |
| `paper` | auto / cream / white / style | auto | 纸：浅色风格用卡片色，深色风格用米色纸 |
| `at` | `"@词"` 或秒数 | 涂完之后约 1 秒 | 涂条翻起的时刻 |

**横屏 vs 竖屏**

- 16:9：纸在左（900 px 宽，上下出界），右边是大引号 + 引文 + 出处。
- 9:16：纸占 85% 宽，只截取相关的一段（上下出界），揭开的句子在画面中部；`callout` 落在它下方，y ≤ 1340。

**跟风格换皮**：纸外是风格底色，引号用强调色，荧光笔是强调色调淡；涂条永远是黑色马克笔。

```json
{
 "scene": "fx",
 "fx": "redact_lift",
 "kicker": "RICE UNIVERSITY · 1962.09.12",
 "lines": ["We choose to go to the moon.", "not because they are easy,", "but because they are hard,", "because that goal will serve to organize"],
 "reveal": [1, 2],
 "callout": "不是因为它们容易，|而是因为它们困难。",
 "source": "肯尼迪 · 莱斯大学演讲",
 "at": "@引用",
 "line": "这篇演讲里，有一句后来被反复引用。"
}
```

**必填**：`lines`（原文，≤ 24 句）、`reveal`（揭开哪几句，从 0 数）

**最小写法**：

```json
{"scene": "fx", "fx": "redact_lift", "lines": ["第八条 服务期限", "服务期满后自动续约，", "如需终止须提前六十日书面通知。"], "reveal": [1, 2]}
```

**已知坑**：文件内容必须是真的（引用原文）；揭开的只能是连续的一句。行数很多时上下的行会出画（本来就是截取一段）。

**实现**：`scripts/h9/fx/fx7_photo.py`。
