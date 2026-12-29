# `stack_cover` · 叠卡覆盖 · Stack Cover

<img src="../../assets/previews/fx/stack_cover.webp" width="480" alt="stack_cover 横屏"> <img src="../../assets/previews/fx/stack_cover_v.webp" width="160" alt="stack_cover 竖屏">

**怎么动**：卡片一张一张从底边升上来（heavy 弹簧，阴影从虚变实），盖住上一张；被盖住的卡缩到 0.94、往上退一格、变暗，再前一张缩到 0.89，所以之前每一张的上沿都留在后面、带着各自的编号色条，数得清来了几张（间距 ≥ 26 px）。最后一张落定后，整叠卡往后仰 4° 再回来。只改变位置、大小和明暗。

| 项 | 内容 |
|---|---|
| 类别 | 卡片编排 |
| 适合的句子 | 「第一个坑……第二个坑……第三个坑更致命」/「三个第一」 |
| 建议时长 | 5–8 秒（每张至少 0.7 秒） |
| 横屏 / 竖屏 | ✓ / ✓（两种构图，见下） |

**参数**

| 参数 | 类型 | 默认 | 说明 |
|---|---|---|---|
| `items` | 列表 | — | 2–6 张卡 `{kicker, number, unit, title, sub, image, at}`，title ≤ 12 字 |
| `max_visible` | 整数 | 3 | 后面最多留几层边，夹在 2–5 |
| 每项 `at` | `"@词"` 或秒数 | 说到它的 title 时 | 这一张落定的时刻 |

**横屏 vs 竖屏**

- 16:9：宽卡 1240×1000，从 y 262 开始一直到底边下面，左边数字（≤ 180 px）+ 标题 + 小字，右边照片；之前的卡边叠在上方。
- 9:16：高卡 940×1540，从 y 470 开始出底边：上面是编号色条、数字（220 px）、标题（64–96 px）、小字，下面是照片，铺满到底边。
- 1:1 / 4:5 / 3:4 用竖屏构图。

**跟风格换皮**：卡面用风格的 `--card` / `--card-fg`，数字用强调色（对比不够时用卡面字色），字体用 `--f-display` / `--f-body` / `--f-num`，圆角跟风格（8–30 px）；深色风格里阴影更深，卡片边缘有 1 px 亮边、顶边更亮，和底色分得开。

```json
{
 "scene": "fx", "fx": "stack_cover",
 "items": [
  {"kicker": "第一颗人造卫星", "number": "1957", "title": "斯普特尼克 1 号", "image": "assets/sputnik.jpg", "at": "@卫星"},
  {"kicker": "第一次载人航天", "number": "1961", "title": "东方 1 号", "image": "assets/gagarin.jpg", "at": "@太空"},
  {"kicker": "第一次载人登月", "number": "1969", "title": "阿波罗 11 号", "image": "assets/moon.jpg", "at": "@月面"}
 ],
 "line": "1957年第一颗卫星，1961年第一个人进入太空，1969年第一次登上月面。"
}
```

**必填**：`items`（2–6 张，每张 `title`，可加 `kicker` `number`）

**最小写法**：

```json
{"scene": "fx", "fx": "stack_cover", "items": [{"kicker": "第一个坑", "number": "1", "title": "没算运费"}, {"kicker": "第二个坑", "number": "2", "title": "压了库存"}, {"kicker": "第三个坑", "number": "3", "title": "账期太长"}]}
```

**已知坑**：第一张在第 0 帧已经基本升好（不从空画面开始）。被盖住的卡上的字会隐藏。没有图的卡用一块带大数字的色板。

**实现**：`scripts/h9/fx/fx7_cards.py`。
