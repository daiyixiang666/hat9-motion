# `dual` · 横竖双屏 · Two Screens

<img src="../../assets/previews/fx/dual.webp" width="480" alt="dual 横屏"> <img src="../../assets/previews/fx/dual_v.webp" width="160" alt="dual 竖屏">

**怎么动**：一块横屏和一台竖屏手机从两边滑进来，带一点转动，停下时并排放着同一条内容的两种画幅，各自标着 16:9 和 9:16。

| 项 | 内容 |
|---|---|
| 类别 | 屏幕 |
| 适合的句子 | 「横屏竖屏各出一版」「同一条内容发两个平台」；手机和电脑上的同一个产品 |
| 建议时长 | 2.5–4 秒 |
| 横屏 / 竖屏 | ✓ / ✓ |

**参数**

| 参数 | 类型 | 默认 | 说明 |
|---|---|---|---|
| `img_h` | 图片 | 用 `img_v` | 横屏里的画面 |
| `img_v` | 图片 | 用 `img_h` | 竖屏里的画面 |
| `focus` | `[x, y]` | `[50, 50]` | 裁切时保住哪里：0–1 或 0–100 都可以 |
| `text` | 文字 | 无 | 一行说明 |

```json
{
 "scene": "fx",
 "fx": "dual",
 "img_h": "assets/still_16x9.jpg",
 "img_v": "assets/still_9x16.jpg",
 "text": "同一份分镜，两种画幅",
 "line": "这条片，横屏竖屏各出一版。"
}
```

**必填**：`img_h` 和 `img_v` 至少给一个

**最小写法**：

```json
{"scene": "fx", "fx": "dual", "img_h": "wide.jpg", "img_v": "tall.jpg"}
```

**已知坑**：只给一张图也能用，但横图会在手机里被裁掉两边，最好各给一张。

**实现**：`scripts/h9/aefx.py`。
