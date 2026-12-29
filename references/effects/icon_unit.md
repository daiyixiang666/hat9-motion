# `icon_unit` · 象形单位图 · Icon Unit

<img src="../../assets/previews/fx/icon_unit.webp" width="480" alt="icon_unit 横屏"> <img src="../../assets/previews/fx/icon_unit_v.webp" width="160" alt="icon_unit 竖屏">

**怎么动**：一排排小图标逐行弹出，随后一个个染上强调色，大号数字同步增长；右下角有一枚放大的同款图标垫底。可以按占比亮（78%），也可以按个数亮（10 家店亮 3 家），最后一个图标正好在念到那个数时亮起。

| 项 | 内容 |
|---|---|
| 类别 | 数据 |
| 适合的句子 | 「每 100 个人里有 78 个在上网」「10 家店里，只有 3 家能赚钱」「三分之二的用户」；普及率、占比 |
| 建议时长 | 4–5 秒 |
| 参数 | `big`, `big_unit`, `groups`, `icon`, `legend`, `per`, `share`, `sub`, `text`, `total`, `unit`, `value` |
| 横屏 / 竖屏 | ✓ / ✓（尺寸用 vmin，竖屏自动缩放） |
| 人气依据 | VideoHive「555 Animated Icons」6.4K · Pictogram Infographic Kit 759 |

```json
{
 "scene": "fx",
 "fx": "icon_unit",
 "theme": "paper",
 "topic": "商业拆解",
 "title": "互联网普及率",
 "total": 100,
 "share": 78,
 "icon": "person",
 "text": "每 100 个中国人，|78 个是网民",
 "sub": "网民规模 10.9967 亿 · 截至 2024 年 6 月",
 "line": "每 100 个中国人里，有 *78 个* 在上网。",
 "src": "CNNIC 第 54 次《中国互联网络发展状况统计报告》",
 "t": "@关键词"
}
```

**按个数亮**：`total` 是一共多少个，`value` 是亮几个；`unit` 写成 `"/ 10"`，大数字就读作「3 / 10」。

```json
{"scene": "fx", "fx": "icon_unit", "icon": "store", "total": 10, "value": 3, "unit": "/ 10",
 "text": "10 家店里，|只有 3 家能赚钱", "at": "@只有3家$", "caption": false}
```

**停在哪一刻**：`at` 写 `"@词"` 或秒数，最后一个图标和大数字都在那一刻到位（`"@词$"` 是说完那个词）；不写时约在这一拍的六成处。

**图标**：`person` 人 · `store` 店 · `cup` 杯子 · `car` 车 · `phone` 手机 · `house` 房子 · `coin` 钱 · `box` 箱子 · `globe` 地球 · `bolt` 闪电 · `heart` 心 · `chip` 芯片 · `video` 视频 · `page` 文章 · `day` 日历 · `clock` 时钟；也可以直接写一段 SVG 路径（以 `M` 开头，24×24 的画布）。

**已知坑**：`total` 超过 100 时图标会很小，用 `per` 让一个图标代表多个。
