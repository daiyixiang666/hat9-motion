# `gooey` · 粘性融球 · Goo Blobs

<img src="../../assets/previews/fx/gooey.webp" width="480" alt="gooey 横屏"> <img src="../../assets/previews/fx/gooey_v.webp" width="160" alt="gooey 竖屏">

**怎么动**：两个球互相靠近，拉出液体般的细颈融在一起，再弹开，过程中被压扁和拉长。`labels` 可不给：`[左, 右]` 两个词跟在两个球下面走（例如 流量 / 供应链）。

| 项 | 内容 |
|---|---|
| 类别 | 图形 |
| 适合的句子 | 合并、碰撞、两者关系 |
| 建议时长 | 2–3 秒 |
| 参数 | `labels` |
| 横屏 / 竖屏 | ✓ / ✓（尺寸用 vmin，竖屏自动缩放） |
| 人气依据 | S5 · B站「碰撞吧！」107万播放 |

```json
{
 "scene": "fx",
 "fx": "gooey",
 "theme": "paper",
 "topic": "商业拆解",
 "line": "流量和供应链*一碰*，生意就成了。",
 "t": "@关键词"
}
```

**已知坑**：无
