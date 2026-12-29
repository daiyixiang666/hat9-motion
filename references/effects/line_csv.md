# `line_csv` · 表格画折线 · CSV Line

<img src="../../assets/previews/fx/line_csv.webp" width="480" alt="line_csv 横屏"> <img src="../../assets/previews/fx/line_csv_v.webp" width="160" alt="line_csv 竖屏">

**怎么动**：直接读一张表格画出折线：线带着发光的端点从左往右走，端点上的数值边走边变，经过的点依次弹出，线下面填色，最后一个数放大落定。

| 项 | 内容 |
|---|---|
| 类别 | 数据 |
| 适合的句子 | 手上有一张表，想讲「这些年怎么变的」 |
| 建议时长 | 3–5 秒 |
| 横屏 / 竖屏 | ✓ / ✓ |

**参数**

| 参数 | 类型 | 默认 | 说明 |
|---|---|---|---|
| `csv` | 文件（必填） | — | CSV、TSV 或 xlsx，路径相对 `video.json` |
| `x` / `y` | 列名或第几列 | 第 1 / 2 列 | 横轴和数值各用哪一列 |
| `unit` | 文字 | 无 | 单位 |
| `dec` | 数字 | 自动 | 小数位数 |
| `title` / `note` | 文字 | 无 | 标题和旁边的一句说明 |
| `limit` | 数字 | 全部 | 只画最后 N 行 |
| `scale` | 数字 | 1 | 整列除以这个数，比如 10000 把元换成万元 |

```json
{
 "scene": "fx",
 "fx": "line_csv",
 "theme": "paper",
 "csv": "assets/marathon_record.csv",
 "x": "年份",
 "y": "世界纪录（分钟）",
 "unit": " 分钟",
 "dec": 1,
 "title": "男子马拉松世界纪录",
 "note": "每十年末，最后一点是 2026 年",
 "line": "世界纪录，116年快了41分钟。"
}
```

**必填**：`csv`，加上 `x` 和 `y` 的列名

**最小写法**：

```json
{"scene": "fx", "fx": "line_csv", "csv": "sales.csv", "x": "年份", "y": "销量", "unit": "万"}
```

**已知坑**：横轴按行等距摆，不看年份差多少：年份间隔不一样的表，先整理成等间隔再画。数值轴从 0 开始，变化很小的数据会显得很平。

**实现**：`scripts/h9/fx/line_csv.py`。
