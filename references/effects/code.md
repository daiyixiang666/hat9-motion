# `code` · 代码逐行打出 · Code

<img src="../../assets/previews/fx/code.webp" width="480" alt="code 横屏"> <img src="../../assets/previews/fx/code_v.webp" width="160" alt="code 竖屏">

**怎么动**：编辑器窗口里代码随光标逐行打出，随后讲到的行亮起、其余变暗；也可把删掉的行划红、新增的行刷绿，或在终端里敲命令、吐出结果。

| 项 | 内容 |
|---|---|
| 类别 | 屏幕 |
| 适合的句子 | 代码、命令行、改动前后 |
| 建议时长 | 3–6 秒（行多就更长） |
| 参数 | `at_hl`, `cmd`, `hl`, `mode`, `output`, `prompt`, `title` |
| 横屏 / 竖屏 | ✓ / ✓（尺寸用 vmin，竖屏自动缩放） |
| 人气依据 | Askiko Typewriter Text Effect 113.3 万播放 |

```json
{
 "scene": "fx",
 "fx": "code",
 "theme": "paper",
 "topic": "怎么做的",
 "file": "scripts/h9/fit.py#fit_text",
 "hl": "if px < min_px: .. wem = max(",
 "line": "放不下时先缩字号、再换行，*实在不行*才加省略号。",
 "src": "scripts/h9/fit.py",
 "t": "@关键词"
}
```

**只讲文件里的一段**：`file` 写成 `路径#函数名`，显示的就是那个函数，以后文件上面加了行也不会错位；也可以按行号写 `路径#L10-L40`。`hl` 写行号（`"3-5"`），或者直接写代码里的字：`"if px < min_px"` 点亮含这几个字的行，`"从这行 .. 到那行"`（两个点左右各一个空格）点亮一整段。

**已知坑**：文件参数叫 file（src 是页脚来源）。
