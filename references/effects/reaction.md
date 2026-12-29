# `reaction` · 反应镜头 · Reaction Beat

<img src="../../assets/previews/fx/reaction.webp" width="480" alt="reaction 横屏"> <img src="../../assets/previews/fx/reaction_v.webp" width="160" alt="reaction 竖屏">

**怎么动**：一拍不讲道理、只给情绪的画面。`funny`：画面猛地推近定住，速度线闪一下，三个问号接连弹出，一滴汗滑下来，花字歪着砸上来。`heavy`：颜色慢慢褪成灰，镜头缓缓推近，上下黑边合拢一点，一行宋体字浮出来。

| 项 | 内容 |
|---|---|
| 类别 | 节奏 |
| 适合的句子 | 「等等，这是什么」「大家连起跑都还没统一」；沉重的一句话之后留白 |
| 建议时长 | `funny` 2–4 秒，`heavy` 3–6 秒 |
| 横屏 / 竖屏 | ✓ / ✓ |

**参数**

| 参数 | 类型 | 默认 | 说明 |
|---|---|---|---|
| `mood` | `funny` 或 `heavy` | `funny` | 好笑还是沉重 |
| `text` | 文字 | 无 | 花字或宋体字，不写就只有画面 |
| `text_at` | `bottom` 或 `top` | `bottom` | 花字的位置；人物在画面下半部时写 `top`，不挡脸（只对 `funny` 有效） |
| `image` / `video` | 文件 | 无 | 垫底的图片或视频，铺满画面 |
| `focus` | `[x, y]` | `[50, 50]` | 裁切时保住哪里：0–1 或 0–100 都可以 |
| `fit` | `whole` | 无 | 横图放进竖屏时整张都留着（合影、图表），四周用它自己的虚化版垫满 |

```json
{
 "scene": "fx",
 "fx": "reaction",
 "mood": "funny",
 "image": "assets/start_1896.jpg",
 "fit": "whole",
 "focus": [
  0.5,
  0.36
 ],
 "text": "五个人，五种起跑",
 "text_at": "top",
 "src": "1896 年雅典奥运会百米决赛起跑（画）",
 "line": "1896年，大家连起跑都还没统一。"
}
```

**必填**：无；最好给 `image` 或 `video`

**最小写法**：

```json
{"scene": "fx", "fx": "reaction", "mood": "funny", "image": "shot.jpg", "text": "这也行？"}
```

**已知坑**：没有图片时只是一片底色加问号，尽量配一张真的图。一条片子里用一两次就够，多了就吵。

**实现**：`scripts/h9/fx/reaction.py`。
