# 审片台：在画面上指，不用描述

看片时发现问题，不用再写「第 12 秒那个数字太小」。打开审片台，在画面上点一下、写一句，AI 助手就知道是哪一拍、哪个元素；简单的参数可以自己在页面里改；改坏了能回到之前任何一版。

```bash
python3 scripts/hat9.py studio 片子目录              # 构建 HTML，在浏览器里打开本机网页
python3 scripts/hat9.py studio 片子目录 --no-open --port 8800
```

「片子目录」就是放 `video.json` 的文件夹，例如 `work/`。页面里有成片画面、播放 / 暂停（空格）、带每一拍边界和编号的进度条。横竖两版可以切换。只构建 HTML，不渲染 mp4，所以打开很快。按 Ctrl+C 关闭。

## 1. 标记：点哪儿改哪儿

1. 右上角切到「标记」（或按 M），在画面上点一下，写要改什么，回车保存。Shift+回车换行，Esc 取消。
2. 右侧「标记」页点一条，跳到那一刻并显示图钉；可以改字、标完成、删除。
3. 点「复制给 Agent」，粘贴给 AI 助手。

每条标记记下时间、第几拍、效果名、画幅、点到的位置和元素。存在 `<片子目录>/studio/notes.json`。

AI 助手这样读、这样关：

```bash
python3 scripts/hat9.py notes 片子目录               # 未完成的标记，逐条写明 beats[i]（从 0 数）
python3 scripts/hat9.py notes 片子目录 --json        # 同样内容，JSON
python3 scripts/hat9.py notes 片子目录 --all         # 连已完成的一起列
python3 scripts/hat9.py notes 片子目录 --done n2     # 改完关闭；多条用逗号分隔，--done all 全部关闭
```

`video.json` 在别处改过以后，页面顶上会出现「重新构建并刷新」，刷新后停在原来的时间。

## 2. 版本：随时回去

```bash
python3 scripts/hat9.py snap 片子目录 -m "改字号前"      # 存一版
python3 scripts/hat9.py versions 片子目录                # 列出所有版本
python3 scripts/hat9.py versions 片子目录 --diff 1       # 第 1 版和现在比：哪一拍加了、删了、改了哪些参数
python3 scripts/hat9.py versions 片子目录 --diff 1 3     # 两版之间比
python3 scripts/hat9.py versions 片子目录 --restore 2    # 回到第 2 版（先把现在的状态自动存一版）
```

- 存的是 `video.json` 和它用到的逐字时间等 JSON，放在 `<片子目录>/studio/versions/<编号>/`；图片、录音、`build/`、`renders/` 不存。
- 这些时候会自动存版：在审片台里第一次改参数之前；用 `notes --done` 关闭标记、而 `video.json` 和上一版不同时；恢复旧版之前。
- 页面「版本」页可以只读播放旧版本、和当前比、恢复。

## 3. 参数面板：自己改几个数

「参数」页列出当前这一拍在 `video.json` 里的参数：数字、颜色、开关、下拉选项、短文字都能直接改；列表和嵌套对象只显示，要改就改 `video.json`。

- 每改一个值，先用新值构建并跑分镜检查：构建报错，或者多出原来没有的 P0，就不写入，面板上显示原因。
- 通过了才写回 `video.json`（保持原来的缩进和顺序），画面停在原来的时间。
- ⌘Z / Ctrl+Z 撤销这次打开以来的修改。

改完要出成片，照常 `python3 scripts/hat9.py render 片子目录/video.json`。

## 安全

网页只在你自己的电脑上能打开（127.0.0.1），只读片子目录里的文件，写入只接受这个页面发出的请求。审片台自己的文件都在 `<片子目录>/studio/` 里，删掉这个文件夹不影响片子。
