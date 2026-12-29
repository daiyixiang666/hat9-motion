<div align="center">

# 九帽动效 · hat9-motion

**一条口播，变成 AE 级动效成片。**<br>
Turn a voiceover into AE-grade motion graphics — 16:9 and 9:16, from one prompt.

[▶ 看成片](#成片示例) · [🎛 在线看全部 370 个动效](https://daiyixiang666.github.io/hat9-motion/gallery/) · [⚡ 一条命令出片](#一条命令出片) · [🤖 交给 AI 用](#安装) · [📖 效果目录](docs/effects.md)

![MIT](https://img.shields.io/badge/license-MIT-black) ![横竖屏](https://img.shields.io/badge/16%3A9%20%2B%209%3A16-✓-ff6a2b) ![零 key](https://img.shields.io/badge/API%20key-0-green) ![HyperFrames](https://img.shields.io/badge/render-HyperFrames%200.8.191-555) ![version](https://img.shields.io/badge/version-0.23.0-blue)

<a href="https://daiyixiang666.github.io/hat9-motion/gallery/#3d"><img src="assets/previews/wall3d.webp" width="1000" alt="16 个真 3D 效果同时在播：玻璃字、丝绸揭幕、金库开门、钢化玻璃碎开、霓虹灯管、水晶球、小球装满数字、墨入清水、数据夜城、绒毛字、立体书、液柱、镜屋、金砖、果冻字、海上立字"></a>

<sub>十六个真 3D 效果，都是写一句话、给一个数，由代码直接算出来的。</sub>

</div>

---

## 真 3D

字、数字、图表和物件可以做成真的立体物体：玻璃会折射，布会垂、会折，墨在水里散开，几千颗球一颗一颗往下落，镜头能绕着走、能走进去。画面全部由代码在渲染时算出来，不用 After Effects，不用 Blender，也不用准备三维模型：和别的动效一样，写一句话、给一个字或一个数就行。

| | | |
|---|---|---|
| <a href="references/effects/silk_unveil.md"><img src="assets/previews/fx/silk_unveil.webp" width="320" alt="丝绸揭幕"></a><br>**丝绸揭幕** `silk_unveil`<br><sub>一块真的布盖着字，抽走时会折、会垂</sub> | <a href="references/effects/glass_type.md"><img src="assets/previews/fx/glass_type.webp" width="320" alt="玻璃大字"></a><br>**玻璃大字** `glass_type`<br><sub>厚玻璃做的字，光从里面折过去</sub> | <a href="references/effects/ink_drop.md"><img src="assets/previews/fx/ink_drop.webp" width="320" alt="墨入清水"></a><br>**墨入清水** `ink_drop`<br><sub>两股墨在清水里翻卷散开，再收成字</sub> |
| <a href="references/effects/liquid_tubes.md"><img src="assets/previews/fx/liquid_tubes.webp" width="320" alt="液柱对比"></a><br>**液柱对比** `liquid_tubes`<br><sub>彩色液体倒进玻璃管，液面有多高就是多少</sub> | <a href="references/effects/vault_open.md"><img src="assets/previews/fx/vault_open.webp" width="320" alt="金库开门"></a><br>**金库开门** `vault_open`<br><sub>密码盘转三下，十二根门栓缩回，门后是答案</sub> | <a href="references/effects/paper_plane.md"><img src="assets/previews/fx/paper_plane.webp" width="320" alt="纸飞机"></a><br>**纸飞机** `paper_plane`<br><sub>镜头跟着一架纸飞机飞过每一站</sub> |

一共 40 个效果和 5 种转场，横屏竖屏各自构图：数据做成实物、机器和设备、材质字、粒子和流体、物理、走进一个地方。[在画廊里只看真 3D](https://daiyixiang666.github.io/hat9-motion/gallery/#3d)，或者看[效果目录里的这一节](docs/effects.md#真-3d)。

复制这一段，把「」里的内容换成你自己的，发给你的 AI 助手：

```text
用 hat9-motion 做一条 9:16 竖屏视频，用真 3D 效果。第一句「新品今天发布」：一块红绸盖着产品图「product.png」，说到「发布」时把布抽走。第二句「第一天卖了 3680 件」：3680 做成厚玻璃字，说到这个数时到位。先每句出一张静帧给我看，我确认后再渲染。
```

**要等多久**：真 3D 的每一帧都要算 16 遍光线再合成一张，比普通动效慢。实测（1080p、每秒 30 帧）：40 秒左右的片子，全用普通动效大约 40 秒渲染完；一条 42.5 秒、从头到尾都是真 3D 的片子大约 6 分半，每秒画面约慢 9 倍。只在最关键的一两句用，就只多等那一两句的时间。想先看快一点的小样，在 `video.json` 的 `meta` 里写 `"quality3d": "preview"`，动态模糊和虚化会粗一些，出成片前删掉这一行。

## 成片示例

27 条成片，每条都横竖屏各排一版，数据来源印在画面上。点图看成片。

<a href="https://daiyixiang666.github.io/hat9-motion/gallery/"><img src="assets/previews/wall.webp" width="1000" alt="16 种风格的示例成片同时在播：上面两排横屏 16:9，下面一排竖屏 9:16"></a>

<sub>每一格都是仓库里的一条示例成片。上面两排横屏，下面一排竖屏：同一份 video.json，各自排版。</sub>

| | | |
|---|---|---|
| <a href="assets/previews/mixue_16x9.mp4"><img src="assets/previews/mixue_16x9.jpg" height="118" alt="一杯 4 块钱的柠檬水 横屏"></a> <a href="assets/previews/mixue_9x16.mp4"><img src="assets/previews/mixue_9x16.jpg" height="118" alt="一杯 4 块钱的柠檬水 竖屏"></a><br>**一杯 4 块钱的柠檬水**<br><sub>`press` 财经刊</sub> | <a href="assets/previews/screen_16x9.mp4"><img src="assets/previews/screen_16x9.jpg" height="118" alt="8 亿人在用，5% 在付钱 横屏"></a> <a href="assets/previews/screen_9x16.mp4"><img src="assets/previews/screen_9x16.jpg" height="118" alt="8 亿人在用，5% 在付钱 竖屏"></a><br>**8 亿人在用，5% 在付钱**<br><sub>`screen` AI 工具台</sub> | <a href="assets/previews/atlas_16x9.mp4"><img src="assets/previews/atlas_16x9.jpg" height="118" alt="货船为什么不走苏伊士了 横屏"></a> <a href="assets/previews/atlas_9x16.mp4"><img src="assets/previews/atlas_9x16.jpg" height="118" alt="货船为什么不走苏伊士了 竖屏"></a><br>**货船为什么不走苏伊士了**<br><sub>`atlas` 地图纪录</sub> |
| <a href="assets/previews/doc_16x9.mp4"><img src="assets/previews/doc_16x9.jpg" height="118" alt="一个铁箱子 横屏"></a> <a href="assets/previews/doc_9x16.mp4"><img src="assets/previews/doc_9x16.jpg" height="118" alt="一个铁箱子 竖屏"></a><br>**一个铁箱子**<br><sub>`doc` 实拍纪录</sub> | <a href="assets/previews/poster_16x9.mp4"><img src="assets/previews/poster_16x9.jpg" height="118" alt="专注，就是学会说不 横屏"></a> <a href="assets/previews/poster_9x16.mp4"><img src="assets/previews/poster_9x16.jpg" height="118" alt="专注，就是学会说不 竖屏"></a><br>**专注，就是学会说不**<br><sub>`poster` 瑞士海报</sub> | <a href="assets/previews/papercut_16x9.mp4"><img src="assets/previews/papercut_16x9.jpg" height="118" alt="过年看电影，钱押给最好的那一部 横屏"></a> <a href="assets/previews/papercut_9x16.mp4"><img src="assets/previews/papercut_9x16.jpg" height="118" alt="过年看电影，钱押给最好的那一部 竖屏"></a><br>**过年看电影，钱押给最好的那一部**<br><sub>`papercut` 剪纸</sub> |
| <a href="assets/previews/sketch_16x9.mp4"><img src="assets/previews/sketch_16x9.jpg" height="118" alt="Costco 真正卖的是什么 横屏"></a> <a href="assets/previews/sketch_9x16.mp4"><img src="assets/previews/sketch_9x16.jpg" height="118" alt="Costco 真正卖的是什么 竖屏"></a><br>**Costco 真正卖的是什么**<br><sub>`sketch` 手绘白板</sub> | <a href="assets/previews/ink_16x9.mp4"><img src="assets/previews/ink_16x9.jpg" height="118" alt="一只猴子，三天卖出一千万套 横屏"></a> <a href="assets/previews/ink_9x16.mp4"><img src="assets/previews/ink_9x16.jpg" height="118" alt="一只猴子，三天卖出一千万套 竖屏"></a><br>**一只猴子，三天卖出一千万套**<br><sub>`ink` 水墨国风</sub> | <a href="assets/previews/zine_16x9.mp4"><img src="assets/previews/zine_16x9.jpg" height="118" alt="一只怪兽，一年卖了一百四十多亿 横屏"></a> <a href="assets/previews/zine_9x16.mp4"><img src="assets/previews/zine_9x16.jpg" height="118" alt="一只怪兽，一年卖了一百四十多亿 竖屏"></a><br>**一只怪兽，一年卖了一百四十多亿**<br><sub>`zine` 拼贴杂志</sub> |
| <a href="assets/previews/flat_16x9.mp4"><img src="assets/previews/flat_16x9.jpg" height="118" alt="一份外卖背后的城市网络 横屏"></a> <a href="assets/previews/flat_9x16.mp4"><img src="assets/previews/flat_9x16.jpg" height="118" alt="一份外卖背后的城市网络 竖屏"></a><br>**一份外卖背后的城市网络**<br><sub>`flat` 扁平插画</sub> | <a href="assets/previews/pixel_16x9.mp4"><img src="assets/previews/pixel_16x9.jpg" height="118" alt="三千二百亿的游戏账本 横屏"></a> <a href="assets/previews/pixel_9x16.mp4"><img src="assets/previews/pixel_9x16.jpg" height="118" alt="三千二百亿的游戏账本 竖屏"></a><br>**三千二百亿的游戏账本**<br><sub>`pixel` 像素复古</sub> | <a href="assets/previews/iso3d_16x9.mp4"><img src="assets/previews/iso3d_16x9.jpg" height="118" alt="快递的规模账 横屏"></a> <a href="assets/previews/iso3d_9x16.mp4"><img src="assets/previews/iso3d_9x16.jpg" height="118" alt="快递的规模账 竖屏"></a><br>**快递的规模账**<br><sub>`iso3d` 等距微缩</sub> |
| <a href="assets/previews/chrome3d_16x9.mp4"><img src="assets/previews/chrome3d_16x9.jpg" height="118" alt="英伟达：卖铲子的人 横屏"></a> <a href="assets/previews/chrome3d_9x16.mp4"><img src="assets/previews/chrome3d_9x16.jpg" height="118" alt="英伟达：卖铲子的人 竖屏"></a><br>**英伟达：卖铲子的人**<br><sub>`chrome3d` Y2K 镀铬</sub> | <a href="assets/previews/minimal_16x9.mp4"><img src="assets/previews/minimal_16x9.jpg" height="118" alt="棉花糖实验，测的真是自控力吗 横屏"></a> <a href="assets/previews/minimal_9x16.mp4"><img src="assets/previews/minimal_9x16.jpg" height="118" alt="棉花糖实验，测的真是自控力吗 竖屏"></a><br>**棉花糖实验，测的真是自控力吗**<br><sub>`minimal` 极简讲述</sub> | <a href="assets/previews/riso_16x9.mp4"><img src="assets/previews/riso_16x9.jpg" height="118" alt="名创优品 2024：增长的那一半在海外 横屏"></a> <a href="assets/previews/riso_9x16.mp4"><img src="assets/previews/riso_9x16.jpg" height="118" alt="名创优品 2024：增长的那一半在海外 竖屏"></a><br>**名创优品 2024：增长的那一半在海外**<br><sub>`riso` 孔版印刷</sub> |
| <a href="assets/previews/yuefen_16x9.mp4"><img src="assets/previews/yuefen_16x9.jpg" height="118" alt="一瓶白酒的年度账本 横屏"></a> <a href="assets/previews/yuefen_9x16.mp4"><img src="assets/previews/yuefen_9x16.jpg" height="118" alt="一瓶白酒的年度账本 竖屏"></a><br>**一瓶白酒的年度账本**<br><sub>`yuefen` 月份牌国货</sub> | <a href="assets/previews/editorial_16x9.mp4"><img src="assets/previews/editorial_16x9.jpg" height="118" alt="迅销 2024 财年：优衣库的一年 横屏"></a> <a href="assets/previews/editorial_9x16.mp4"><img src="assets/previews/editorial_9x16.jpg" height="118" alt="迅销 2024 财年：优衣库的一年 竖屏"></a><br>**迅销 2024 财年：优衣库的一年**<br><sub>`editorial` 影像杂志</sub> | <a href="assets/previews/title_16x9.mp4"><img src="assets/previews/title_16x9.jpg" height="118" alt="Netflix 2024：3 亿会员这一年 横屏"></a> <a href="assets/previews/title_9x16.mp4"><img src="assets/previews/title_9x16.jpg" height="118" alt="Netflix 2024：3 亿会员这一年 竖屏"></a><br>**Netflix 2024：3 亿会员这一年**<br><sub>`title` 片头字幕</sub> |
| <a href="assets/previews/bauhaus_16x9.mp4"><img src="assets/previews/bauhaus_16x9.jpg" height="118" alt="宜家降价的一年 横屏"></a> <a href="assets/previews/bauhaus_9x16.mp4"><img src="assets/previews/bauhaus_9x16.jpg" height="118" alt="宜家降价的一年 竖屏"></a><br>**宜家降价的一年**<br><sub>`bauhaus` 包豪斯构成</sub> | <a href="assets/previews/thread_16x9.mp4"><img src="assets/previews/thread_16x9.jpg" height="118" alt="小米的 2024：一条线走完年报 横屏"></a> <a href="assets/previews/thread_9x16.mp4"><img src="assets/previews/thread_9x16.jpg" height="118" alt="小米的 2024：一条线走完年报 竖屏"></a><br>**小米的 2024：一条线走完年报**<br><sub>`thread` 一线长卷</sub> | <a href="assets/previews/teleshop_16x9.mp4"><img src="assets/previews/teleshop_16x9.jpg" height="118" alt="一锅火锅的年度账本 横屏"></a> <a href="assets/previews/teleshop_9x16.mp4"><img src="assets/previews/teleshop_9x16.jpg" height="118" alt="一锅火锅的年度账本 竖屏"></a><br>**一锅火锅的年度账本**<br><sub>`teleshop` 电视购物</sub> |
| <a href="assets/previews/vapor_16x9.mp4"><img src="assets/previews/vapor_16x9.jpg" height="118" alt="任天堂 FY2025 账本 横屏"></a> <a href="assets/previews/vapor_9x16.mp4"><img src="assets/previews/vapor_9x16.jpg" height="118" alt="任天堂 FY2025 账本 竖屏"></a><br>**任天堂 FY2025 账本**<br><sub>`vapor` 蒸汽波桌面</sub> | <a href="assets/previews/hud_16x9.mp4"><img src="assets/previews/hud_16x9.jpg" height="118" alt="宁德时代 2024 年报 横屏"></a> <a href="assets/previews/hud_9x16.mp4"><img src="assets/previews/hud_9x16.jpg" height="118" alt="宁德时代 2024 年报 竖屏"></a><br>**宁德时代 2024 年报**<br><sub>`hud` 暗场 HUD</sub> | <a href="assets/previews/reel_16x9.mp4"><img src="assets/previews/reel_16x9.jpg" height="118" alt="拼多多 2024：3938 亿营收这一年 横屏"></a> <a href="assets/previews/reel_9x16.mp4"><img src="assets/previews/reel_9x16.jpg" height="118" alt="拼多多 2024：3938 亿营收这一年 竖屏"></a><br>**拼多多 2024：3938 亿营收这一年**<br><sub>`reel` 动效库</sub> |
| <a href="assets/previews/studio_16x9.mp4"><img src="assets/previews/studio_16x9.jpg" height="118" alt="苹果 2025 财年：一间展厅看完年报 横屏"></a> <a href="assets/previews/studio_9x16.mp4"><img src="assets/previews/studio_9x16.jpg" height="118" alt="苹果 2025 财年：一间展厅看完年报 竖屏"></a><br>**苹果 2025 财年：一间展厅看完年报**<br><sub>`studio` 三维影棚</sub> | <a href="assets/previews/clay_16x9.mp4"><img src="assets/previews/clay_16x9.jpg" height="118" alt="乐高 2024：一块积木的年度账本 横屏"></a> <a href="assets/previews/clay_9x16.mp4"><img src="assets/previews/clay_9x16.jpg" height="118" alt="乐高 2024：一块积木的年度账本 竖屏"></a><br>**乐高 2024：一块积木的年度账本**<br><sub>`clay` 陶土影棚</sub> | <a href="assets/previews/fx4_16x9.mp4"><img src="assets/previews/fx4_16x9.jpg" height="118" alt="一份 video.json 怎么变成成片 横屏"></a> <a href="assets/previews/fx4_9x16.mp4"><img src="assets/previews/fx4_9x16.jpg" height="118" alt="一份 video.json 怎么变成成片 竖屏"></a><br>**一份 video.json 怎么变成成片**<br><sub>`reel` + 讲流程套件</sub> |

<details>
<summary>每条片子用了什么手法（展开）</summary>

| 横屏 16:9 | 竖屏 9:16 | 题材 · 风格 |
|---|---|---|
| <a href="assets/previews/mixue_16x9.mp4"><img src="assets/previews/mixue_16x9.jpg" width="420" alt="一杯 4 块钱的柠檬水 横屏"></a> | <a href="assets/previews/mixue_9x16.mp4"><img src="assets/previews/mixue_9x16.jpg" width="120" alt="一杯 4 块钱的柠檬水 竖屏"></a> | **《一杯 4 块钱的柠檬水》**<br>`press` 财经刊：大字 + 色块，点阵对比、收入构成条一路推进到 2.5%、钱货两条线、飞轮。<br><sub>蜜雪集团 2024 年度业绩公告 · McDonald's 2024 10-K</sub> |
| <a href="assets/previews/screen_16x9.mp4"><img src="assets/previews/screen_16x9.jpg" width="420" alt="8 亿人在用，5% 在付钱 横屏"></a> | <a href="assets/previews/screen_9x16.mp4"><img src="assets/previews/screen_9x16.jpg" width="120" alt="8 亿人在用，5% 在付钱 竖屏"></a> | **《8 亿人在用，5% 在付钱》**<br>`screen` AI 工具台：暖白桌面上的粗线窗口和 Dock，仪表盘、实时日志计数、定价卡、预测图、⌘K 命令面板，光标真的在点，字幕是一条系统通知。<br><sub>OpenAI DevDay 2025 · The Information（路透未能核实，画面已标注）· ChatGPT 官方定价</sub> |
| <a href="assets/previews/atlas_16x9.mp4"><img src="assets/previews/atlas_16x9.jpg" width="420" alt="货船为什么不走苏伊士了 横屏"></a> | <a href="assets/previews/atlas_9x16.mp4"><img src="assets/previews/atlas_9x16.jpg" width="120" alt="货船为什么不走苏伊士了 竖屏"></a> | **《货船为什么不走苏伊士了》**<br>`atlas` 地图纪录：深蓝海面、纸色陆地的一张连续世界地图，带图框刻度和定位小图；镜头推拉，航线实时绘制、船在走，危险区、运河、运价折线叠在地图上。<br><sub>苏伊士运河管理局 · 世界银行 · Drewry WCI · WEF</sub> |
| <a href="assets/previews/doc_16x9.mp4"><img src="assets/previews/doc_16x9.jpg" width="420" alt="一个铁箱子 横屏"></a> | <a href="assets/previews/doc_9x16.mp4"><img src="assets/previews/doc_9x16.jpg" width="120" alt="一个铁箱子 竖屏"></a> | **《一个铁箱子》**<br>`doc` 实拍纪录：2.39 遮幅 + 调色 + 颗粒，1956 档案片接现代港口实拍，年份计数器、衬线数据卡贴在画面上，字幕是遮幅里的白色衬线斜体。<br><sub>Levinson《The Box》· 上港集团 2024 快报 · UNCTAD</sub> |
| <a href="assets/previews/poster_16x9.mp4"><img src="assets/previews/poster_16x9.jpg" width="420" alt="专注，就是学会说不 横屏"></a> | <a href="assets/previews/poster_9x16.mp4"><img src="assets/previews/poster_9x16.jpg" width="120" alt="专注，就是学会说不 竖屏"></a> | **《专注，就是学会说不》**<br>`poster` 瑞士海报：五种网格版式轮流用，超窄巨型数字贴边出血，黑白 + 一个信号蓝，100 格答案矩阵、24 张图扔到只剩 1 张。<br><sub>Steve Jobs，WWDC 1997 收尾问答</sub> |
| <a href="assets/previews/papercut_16x9.mp4"><img src="assets/previews/papercut_16x9.jpg" width="420" alt="过年看电影，钱押给最好的那一部 横屏"></a> | <a href="assets/previews/papercut_9x16.mp4"><img src="assets/previews/papercut_9x16.jpg" width="120" alt="过年看电影，钱押给最好的那一部 竖屏"></a> | **《过年看电影，钱押给最好的那一部》**<br>`papercut` 剪纸：朱砂红、金箔、靛蓝纸层层叠成纸景，电影票、撕日历、窗花、纸台阶，镂空透金的大字，纸页翻折盖住上一页，镜头带纵深视差。<br><sub>国家电影局（新华网 2025-02-05）</sub> |
| <a href="assets/previews/sketch_16x9.mp4"><img src="assets/previews/sketch_16x9.jpg" width="420" alt="Costco 真正卖的是什么 横屏"></a> | <a href="assets/previews/sketch_9x16.mp4"><img src="assets/previews/sketch_9x16.jpg" width="120" alt="Costco 真正卖的是什么 竖屏"></a> | **《Costco 真正卖的是什么》**<br>`sketch` 手绘白板：牛皮纸上黑马克笔和白油漆笔一笔一笔画出价签、会员卡、箭头和圈，红笔圈重点，镜头跟笔，画完的图缩到底部标尺上越攒越满。<br><sub>Costco 2024 财年年报（Form 10-K）</sub> |
| <a href="assets/previews/ink_16x9.mp4"><img src="assets/previews/ink_16x9.jpg" width="420" alt="一只猴子，三天卖出一千万套 横屏"></a> | <a href="assets/previews/ink_9x16.mp4"><img src="assets/previews/ink_9x16.jpg" width="120" alt="一只猴子，三天卖出一千万套 竖屏"></a> | **《一只猴子，三天卖出一千万套》**<br>`ink` 水墨国风：宣纸、层叠远山、大面积留白，书法字一笔一笔写出来，墨点人群、立轴、手卷、对联，数字刻进朱红印块，墨滴晕开转场。<br><sub>游戏科学官方公告 · VG Insights 估算 · 澎湃新闻 · 界面新闻</sub> |
| <a href="assets/previews/zine_16x9.mp4"><img src="assets/previews/zine_16x9.jpg" width="420" alt="一只怪兽，一年卖了一百四十多亿 横屏"></a> | <a href="assets/previews/zine_9x16.mp4"><img src="assets/previews/zine_9x16.jpg" width="120" alt="一只怪兽，一年卖了一百四十多亿 竖屏"></a> | **《一只怪兽，一年卖了一百四十多亿》**<br>`zine` 拼贴杂志：复印纸上每个字是一块剪报，荧光粉、孔雀绿、墨黑孔版色纸轮换，胶带、邮票、邮戳、条码价签，逐两帧定格，撕纸换页。<br><sub>泡泡玛特 2024 / 2025 年度业绩公告 · 观察者网</sub> |
| <a href="assets/previews/flat_16x9.mp4"><img src="assets/previews/flat_16x9.jpg" width="420" alt="一份外卖背后的城市网络 横屏"></a> | <a href="assets/previews/flat_9x16.mp4"><img src="assets/previews/flat_9x16.jpg" width="120" alt="一份外卖背后的城市网络 竖屏"></a> | **《一份外卖背后的城市网络》**<br>`flat` 扁平插画：严格五色的招贴画，几何造型和 45° 长投影，夜色城市、骑手、人群、钱包，数字就是画里的月亮和招牌，色盘转场。<br><sub>商务部研究院《即时零售行业发展报告（2025）》· 美团 2024 社会责任报告 · 王兴内部信</sub> |
| <a href="assets/previews/pixel_16x9.mp4"><img src="assets/previews/pixel_16x9.jpg" width="420" alt="三千二百亿的游戏账本 横屏"></a> | <a href="assets/previews/pixel_9x16.mp4"><img src="assets/previews/pixel_9x16.jpg" width="120" alt="三千二百亿的游戏账本 竖屏"></a> | **《三千二百亿的游戏账本》**<br>`pixel` 像素复古：16 色调色板、整像素移动，? 砖块顶出销量、宝箱、像素世界地图、像素人群、经验条 LEVEL UP、RPG 对话框，芯片音效。<br><sub>《2024年中国游戏产业报告》· 国家统计局</sub> |
| <a href="assets/previews/iso3d_16x9.mp4"><img src="assets/previews/iso3d_16x9.jpg" width="420" alt="快递的规模账 横屏"></a> | <a href="assets/previews/iso3d_9x16.mp4"><img src="assets/previews/iso3d_9x16.jpg" width="120" alt="快递的规模账 竖屏"></a> | **《快递的规模账》**<br>`iso3d` 等距微缩：马卡龙色漂浮小岛连成一个三维微缩世界，包裹堆成山、城市长出来、柱子升起，镜头跟着包裹走完五站。<br><sub>国家邮政局 2014、2015、2020—2024 年邮政行业发展统计公报</sub> |
| <a href="assets/previews/chrome3d_16x9.mp4"><img src="assets/previews/chrome3d_16x9.jpg" width="420" alt="英伟达：卖铲子的人 横屏"></a> | <a href="assets/previews/chrome3d_9x16.mp4"><img src="assets/previews/chrome3d_9x16.jpg" width="120" alt="英伟达：卖铲子的人 竖屏"></a> | **《英伟达：卖铲子的人》**<br>`chrome3d` Y2K 镀铬：天空、橙色地平线和深紫镜面地板，镀铬立体数字和芯片带倒影，穿过环形门换站，$5T、CUDA 上才闪一下。<br><sub>NVIDIA 历年财报（8-K）· Reuters · GTC 2025</sub> |
| <a href="assets/previews/minimal_16x9.mp4"><img src="assets/previews/minimal_16x9.jpg" width="420" alt="棉花糖实验，测的真是自控力吗 横屏"></a> | <a href="assets/previews/minimal_9x16.mp4"><img src="assets/previews/minimal_9x16.jpg" width="120" alt="棉花糖实验，测的真是自控力吗 竖屏"></a> | **《棉花糖实验，测的真是自控力吗》**<br>`minimal` 极简讲述：冷调浅底上的剪影插画，一条钴蓝细线贯穿全片，变成地平线、钟面、坐标轴和柱子轮廓，斜体衬线只给一个重音词。<br><sub>Mischel 等 1972 · Shoda 等 1990 · Kidd 等 2013 · Watts 等 2018</sub> |
| <a href="assets/previews/riso_16x9.mp4"><img src="assets/previews/riso_16x9.jpg" width="420" alt="名创优品 2024：增长的那一半在海外 横屏"></a> | <a href="assets/previews/riso_9x16.mp4"><img src="assets/previews/riso_9x16.jpg" width="120" alt="名创优品 2024：增长的那一半在海外 竖屏"></a> | **《名创优品 2024：增长的那一半在海外》**<br>`riso` 孔版印刷：荧光粉、蓝、黄三块版套印在暖白纸上，叠印圆对比、10×10 网点格占比、刮板色带、裁好的色纸条排行，每页三块版一块一块印上去。<br><sub>名创优品 2024 年第四季度及全年未经审计业绩公告（港交所 9896）</sub> |
| <a href="assets/previews/yuefen_16x9.mp4"><img src="assets/previews/yuefen_16x9.jpg" width="420" alt="一瓶白酒的年度账本 横屏"></a> | <a href="assets/previews/yuefen_9x16.mp4"><img src="assets/previews/yuefen_9x16.jpg" width="120" alt="一瓶白酒的年度账本 竖屏"></a> | **《一瓶白酒的年度账本》**<br>`yuefen` 月份牌国货：玉绿石印卡纸、金线 Art Deco 外框和放射光拱窗，撕页日历、柜台瓶子、铁盒盖珐琅、药房天平、火柴盒贴，翻月历换页。<br><sub>贵州茅台 2024 年年度报告</sub> |
| <a href="assets/previews/editorial_16x9.mp4"><img src="assets/previews/editorial_16x9.jpg" width="420" alt="迅销 2024 财年：优衣库的一年 横屏"></a> | <a href="assets/previews/editorial_9x16.mp4"><img src="assets/previews/editorial_9x16.jpg" width="120" alt="迅销 2024 财年：优衣库的一年 竖屏"></a> | **《迅销 2024 财年：优衣库的一年》**<br>`editorial` 影像杂志：真实照片配巨大衬线标题和数字，四种杂志页面轮流，朱红细线信息图，照片从一道缝打开、标题逐行升起。<br><sub>Fast Retailing FY2024 业绩摘要 · 照片来自 Unsplash</sub> |
| <a href="assets/previews/title_16x9.mp4"><img src="assets/previews/title_16x9.jpg" width="420" alt="Netflix 2024：3 亿会员这一年 横屏"></a> | <a href="assets/previews/title_9x16.mp4"><img src="assets/previews/title_9x16.jpg" width="120" alt="Netflix 2024：3 亿会员这一年 竖屏"></a> | **《Netflix 2024：3 亿会员这一年》**<br>`title` 片头字幕：会呼吸的黑色胶片、颗粒和划痕，手刻数字逐位写出、旧值被红线划掉，计数线、胶片格、手画圆，闪帧跳切。<br><sub>Netflix 2024 年第四季度股东信</sub> |
| <a href="assets/previews/bauhaus_16x9.mp4"><img src="assets/previews/bauhaus_16x9.jpg" width="420" alt="宜家降价的一年 横屏"></a> | <a href="assets/previews/bauhaus_9x16.mp4"><img src="assets/previews/bauhaus_9x16.jpg" width="120" alt="宜家降价的一年 竖屏"></a> | **《宜家降价的一年》**<br>`bauhaus` 包豪斯构成：红、蓝、黄、黑整页轮换，模块搭出的大数字，柱子台阶加跳球、主圆切块、同心圆环、面积成比例的正方形，形状按 45° 一步步转。<br><sub>Inter IKEA Group FY24 财务摘要 · IKEA Newsroom 2024-10-10</sub> |
| <a href="assets/previews/thread_16x9.mp4"><img src="assets/previews/thread_16x9.jpg" width="420" alt="小米的 2024：一条线走完年报 横屏"></a> | <a href="assets/previews/thread_9x16.mp4"><img src="assets/previews/thread_9x16.jpg" width="120" alt="小米的 2024：一条线走完年报 竖屏"></a> | **《小米的 2024：一条线走完年报》**<br>`thread` 一线长卷：一整张暖色长纸上摆着一组组卡片，一根橙线从第一张走到最后一张，镜头不切、沿线滑过去；分支卡按真实比例、勾叉关卡、账本卡，结尾拉远看整条路。<br><sub>小米集团 2024 年度业绩公告</sub> |
| <a href="assets/previews/teleshop_16x9.mp4"><img src="assets/previews/teleshop_16x9.jpg" width="420" alt="一锅火锅的年度账本 横屏"></a> | <a href="assets/previews/teleshop_9x16.mp4"><img src="assets/previews/teleshop_9x16.jpg" width="120" alt="一锅火锅的年度账本 竖屏"></a> | **《一锅火锅的年度账本》**<br>`teleshop` 电视购物：显像管里的 90 年代购物广告，金箔底、红绸题版、立体金红字，爆炸价签、去年对今年分屏、礼盒叠摞、「认准此数」印章，数字一个不改。<br><sub>海底捞 2024 年度业绩公告</sub> |
| <a href="assets/previews/vapor_16x9.mp4"><img src="assets/previews/vapor_16x9.jpg" width="420" alt="任天堂 FY2025 账本 横屏"></a> | <a href="assets/previews/vapor_9x16.mp4"><img src="assets/previews/vapor_9x16.jpg" width="120" alt="任天堂 FY2025 账本 竖屏"></a> | **《任天堂 FY2025 账本》**<br>`vapor` 蒸汽波桌面：霓虹日落网格前的 90 年代桌面，每个数都装在灰色系统对话框里：报错框、安装向导、分段进度条、文件列表、画图程序填格子，光标点一下就换状态。<br><sub>任天堂 FY2025 合并财务摘要 · 业绩说明资料</sub> |
| <a href="assets/previews/hud_16x9.mp4"><img src="assets/previews/hud_16x9.jpg" width="420" alt="宁德时代 2024 年报 横屏"></a> | <a href="assets/previews/hud_9x16.mp4"><img src="assets/previews/hud_9x16.jpg" width="120" alt="宁德时代 2024 年报 竖屏"></a> | **《宁德时代 2024 年报》**<br>`hud` 暗场 HUD：细网格暗底上的黄铜仪表盘，取景框四角常驻；票据主数字逐位滚动、两列逐行对比、270° 弧形表、编号胶囊按真实比例、示波器走势线、10×10 格子点亮，准星锁到关键数上。<br><sub>宁德时代 2024 年年度报告 · 2022 年年度报告摘要</sub> |
| <a href="assets/previews/reel_16x9.mp4"><img src="assets/previews/reel_16x9.jpg" width="420" alt="拼多多 2024：3938 亿营收这一年 横屏"></a> | <a href="assets/previews/reel_9x16.mp4"><img src="assets/previews/reel_9x16.jpg" width="120" alt="拼多多 2024：3938 亿营收这一年 竖屏"></a> | **《拼多多 2024：3938 亿营收这一年》**<br>`reel` 动效库：暖黑底上的超大黑体字和一个橙色强调，标题逐行升起、强调词下划线擦出；横条按真实长度赛跑、一根分段长条裂成一列占比、粗线加面积画出五年走势，字幕是不带底板的白色粗体。<br><sub>PDD Holdings 2024 / 2022 财年业绩公告（SEC Form 6-K）</sub> |
| <a href="assets/previews/studio_16x9.mp4"><img src="assets/previews/studio_16x9.jpg" width="420" alt="苹果 2025 财年：一间展厅看完年报 横屏"></a> | <a href="assets/previews/studio_9x16.mp4"><img src="assets/previews/studio_9x16.jpg" width="120" alt="苹果 2025 财年：一间展厅看完年报 竖屏"></a> | **《苹果 2025 财年：一间展厅看完年报》**<br>`studio` 三维影棚：带倒影的黑漆地板，香槟色拉丝金属立体字、白瓷数字、每段一个朱红物件；斜立圆环滑出占比、地板长条排行、按比例升起的圆柱、踏步柱上滚过的金属球，镜头按每段主体重新取景。<br><sub>Apple Inc. 2021—2025 财年 Form 10-K</sub> |
| <a href="assets/previews/clay_16x9.mp4"><img src="assets/previews/clay_16x9.jpg" width="420" alt="乐高 2024：一块积木的年度账本 横屏"></a> | <a href="assets/previews/clay_9x16.mp4"><img src="assets/previews/clay_9x16.jpg" width="120" alt="乐高 2024：一块积木的年度账本 竖屏"></a> | **《乐高 2024：一块积木的年度账本》**<br>`clay` 陶土影棚：无缝纸背景上的陶土小剧场，一个陶土小人把每句话演出来：拖着数字进场、压泵让柱子升起、从奶酪轮里拉出占比、搭台阶、跳踏脚石，赤陶是唯一的饱和色。<br><sub>乐高集团 2024 年度报告 · 2024 财务摘要</sub> |
| <a href="assets/previews/fx4_16x9.mp4"><img src="assets/previews/fx4_16x9.jpg" width="420" alt="一份 video.json 怎么变成成片 横屏"></a> | <a href="assets/previews/fx4_9x16.mp4"><img src="assets/previews/fx4_9x16.jpg" width="120" alt="一份 video.json 怎么变成成片 竖屏"></a> | **《一份 video.json 怎么变成成片》**<br>`reel` + 讲流程套件：顶部（竖屏是左侧进度轨）一排六关常驻、当前一关高亮，左上角钉着这一关的命令名；组件墙、改稿窗口、用时圆环、静帧对照、声画对齐、运行时钟、逐帧检查、作品墙，屏幕上的数和时间都来自本仓库的真实运行。<br><sub>本仓库实测，见 `examples/fx4/SOURCES.md`</sub> |

</details>

每条片子就是一份 `video.json`（每句一个场景）加配音，源文件在 [`examples/`](examples/)。

## 什么素材都能放

文字长短、条数多少、图片几张、横的竖的、视频、PDF、网址、表格，都能直接放进去，每种情况都有专门设计过的动效。完整清单和参数范围见 [`references/inputs.md`](references/inputs.md)；所有效果都过了压力测试（`scripts/stress.py`），横竖屏各跑一遍。

**前三秒、跟着人声、有分量的数字**

| | | |
|---|---|---|
| <img src="assets/previews/fx/word_ride.webp" width="260" alt="跟读海报"><br>**一句话跟着人声长出来**<br><sub>每个词在说出口那一帧落下，排成海报</sub> | <img src="assets/previews/fx/emboss_foil.webp" width="260" alt="压印烫金"><br>**一个郑重的定论**<br><sub>压模压下：凹印 + 烫金 + 扫光</sub> | <img src="assets/previews/fx/shatter_swap.webp" width="260" alt="碎裂换数"><br>**一个数从 A 变成 B**<br><sub>旧数碎成带字的碎片，新数升起</sub> |

**讲流程：横屏竖屏各一套**

| | | |
|---|---|---|
| <img src="assets/previews/fx/run_clock.webp" width="260" alt="跑完时钟"><br>**挂着让它跑完**<br><sub>时钟滚动，节点按真实时间排开</sub> | <img src="assets/previews/fx/qc_sheet.webp" width="260" alt="逐帧检查"><br>**出片前自检**<br><sub>逐格扫过，有问题的那格标红</sub> | <img src="assets/previews/fx/time_budget.webp" width="260" alt="时间账"><br>**其中多少是这一部分**<br><sub>圆环按真实比例切出一块</sub> |
| <img src="assets/previews/fx/wave_align.webp" width="260" alt="声画对齐"><br>**配音和字幕对齐**<br><sub>字幕一段段对到波形上</sub> | <img src="assets/previews/fx/doc_edit.webp" width="260" alt="改稿窗口"><br>**写稿改稿**<br><sub>划掉旧的，补上新的</sub> | <img src="assets/previews/fx/card_wall.webp" width="260" alt="作品墙"><br>**做了这么多条**<br><sub>一面缓慢移动的缩略图墙</sub> |

**一张图还是两百张，动效不一样**

| | | |
|---|---|---|
| <img src="assets/previews/fx/media-1.webp" width="260" alt="1 张"><br>**1 张**<br><sub>整屏推进</sub> | <img src="assets/previews/fx/media-3.webp" width="260" alt="3 张"><br>**3 张**<br><sub>发牌、扇开、拎出一张</sub> | <img src="assets/previews/fx/media-200.webp" width="260" alt="200 张"><br>**200 张**<br><sub>从一张图拉远成一片海</sub> |

**引用：原文、论文、新闻、原话、视频**

| | | |
|---|---|---|
| <img src="assets/previews/fx/cite_pdf.webp" width="260" alt="PDF 原文"><br>**PDF 原文**<br><sub>定位到那一句，记号笔扫过</sub> | <img src="assets/previews/fx/cite_quote.webp" width="260" alt="某人说的话"><br>**某人说的话**<br><sub>原文 + 译文 + 出处</sub> | <img src="assets/previews/fx/cite_video.webp" width="260" alt="别人的视频"><br>**别人的视频**<br><sub>播放器里真实播放 + 时间码</sub> |

**截图、录屏、聊天、评论**

| | | |
|---|---|---|
| <img src="assets/previews/fx/scroll_shot.webp" width="260" alt="长截图"><br>**长截图**<br><sub>滚动、在目标处停住高亮</sub> | <img src="assets/previews/fx/screencast.webp" width="260" alt="真实录屏"><br>**真实录屏**<br><sub>跟着光标推近、点击涟漪</sub> | <img src="assets/previews/fx/comment_thread.webp" width="260" alt="评论区"><br>**评论区**<br><sub>楼层弹出、热评点亮</sub> |

**数据和表格**

| | | |
|---|---|---|
| <img src="assets/previews/fx/table.webp" width="260" alt="表格"><br>**表格**<br><sub>逐格出现、聚焦一行</sub> | <img src="assets/previews/fx/waterfall.webp" width="260" alt="瀑布图"><br>**瀑布图**<br><sub>从收入一路扣到净利</sub> | <img src="assets/previews/fx/china_map.webp" width="260" alt="中国地图"><br>**中国地图**<br><sub>分级设色、门店撒点</sub> |

**结构**

| | | |
|---|---|---|
| <img src="assets/previews/fx/list_stack.webp" width="260" alt="要点列表"><br>**要点列表**<br><sub>2 条到 10 条以上都排得开</sub> | <img src="assets/previews/fx/ranking.webp" width="260" alt="排行榜"><br>**排行榜**<br><sub>倒数揭晓第一名</sub> | <img src="assets/previews/fx/steps.webp" width="260" alt="步骤"><br>**步骤**<br><sub>当前一步高亮</sub> |

**不说话的时候**

| | | |
|---|---|---|
| <img src="assets/previews/fx/breather.webp" width="260" alt="留白"><br>**留白**<br><sub>金句后停住、画面还在呼吸</sub> | <img src="assets/previews/fx/suspense.webp" width="260" alt="揭晓前悬停"><br>**揭晓前悬停**<br><sub>鼓点渐强，数字落在那个词上</sub> | <img src="assets/previews/fx/interlude.webp" width="260" alt="空镜过场"><br>**空镜过场**<br><sub>按时长自动挑空镜</sub> |

**视频和声音**

| | | |
|---|---|---|
| <img src="assets/previews/fx/freeze_frame.webp" width="260" alt="视频定格"><br>**视频定格**<br><sub>停住、压暗、框出细节再继续</sub> | <img src="assets/previews/fx/audio_quote.webp" width="260" alt="引用一段原声"><br>**引用一段原声**<br><sub>波形跟着声音跳，字一个个亮</sub> | <img src="assets/previews/fx/pip.webp" width="260" alt="主持人画中画"><br>**主持人画中画**<br><sub>全屏和角落小窗之间切换</sub> |

**文档和图片**

| | | |
|---|---|---|
| <img src="assets/previews/fx/doc_flip.webp" width="260" alt="几百页的文档"><br>**几百页的文档**<br><sub>快速翻到要引用的那一页</sub> | <img src="assets/previews/fx/doc_photo.webp" width="260" alt="手机拍的文件"><br>**手机拍的文件**<br><sub>自动摆正、划重点</sub> | <img src="assets/previews/fx/logo_wall.webp" width="260" alt="Logo 墙"><br>**Logo 墙**<br><sub>逐个点亮，一个放大</sub> |

**片子类型**

| | | |
|---|---|---|
| <img src="assets/previews/fx/news_flash.webp" width="260" alt="新闻快讯"><br>**新闻快讯**<br><sub>快讯横幅 + 滚动条</sub> | <img src="assets/previews/fx/review_card.webp" width="260" alt="测评"><br>**测评**<br><sub>评分条、优缺点、结论章</sub> | <img src="assets/previews/fx/deal_card.webp" width="260" alt="带货"><br>**带货**<br><sub>原价划掉、现价砸下</sub> |
全部动效在 [在线画廊](https://daiyixiang666.github.io/hat9-motion/gallery/)，可以按类别筛选、横竖屏切换。

## 装上就有

| | |
|---|---|
| **26 种风格** | `press` 财经刊 · `minimal` 极简讲述 · `poster` 瑞士海报 · `zine` 拼贴杂志 · `screen` AI 工具台 · `hud` 暗场 · `atlas` 地图纪录 · `doc` 实拍纪录 · `papercut` 剪纸 · `sketch` 手绘白板 · `ink` 水墨国风 · `flat` 扁平插画 · `pixel` 像素复古 · `iso3d` 等距微缩 · `chrome3d` Y2K 镀铬 · `riso` 孔版印刷 · `yuefen` 月份牌国货 · `editorial` 影像杂志 · `title` 片头字幕 · `bauhaus` 包豪斯构成 · `thread` 一线长卷 · `teleshop` 电视购物 · `vapor` 蒸汽波桌面 · `studio` 三维影棚 · `clay` 陶土影棚 · `reel` 动效库 |
| **60 款字体** | 黑体、宋体、书法、手写、像素、展示字……按场景挑，[字体样张](https://daiyixiang666.github.io/hat9-motion/gallery/fonts.html) |
| **370 个动效** | 334 个效果 + 36 种转场：开场钩子、跟口播的字、字效、物理、镜头空间、光影质感、光学表面、环境背景、照片、卡片编排、数据图表、度量和地图、引用、截图录屏、界面演示、文档、音视频、社交人物、AI 智能体、科普图解、结构、片子类型、讲流程、不说话的时刻，还有 45 个[真 3D](#真-3d)……换风格时动效跟着换皮。[在线画廊](https://daiyixiang666.github.io/hat9-motion/gallery/)里每个动效用最合适的风格演示，可以按风格筛选 |
| **交付** | 16:9 / 9:16 / 1:1 / 4:5 / 3:4、平台字幕预设、AI 生成标识、品牌包、系列片头、多语言、三比例封面、导出剪辑软件（FCPXML）、长片分章渲染、单个效果透明背景导出（见 [`references/alpha.md`](references/alpha.md)） |
| **审片台** | `hat9.py studio 片子目录` 在浏览器里打开片子：点画面留标记，交给 AI 逐条改；数字、颜色、短文字可以自己在页面里改，构建不过就不写入；每次改动前能存一版，随时对比、恢复。见 [`references/studio.md`](references/studio.md) |
| **什么素材都能放** | 长短文字、1 到几百张图、视频、PDF、论文、新闻、聊天记录、评论区、录屏、长截图、网址、表格，见[下文](#什么素材都能放) |
| **给 AI 的说明** | `SKILL.md`（Claude Code 等）· `AGENTS.md`（Codex / Cursor）· `llms.txt` |
| **做自己的风格** | `hat9.py style new 我的id --from ink`：从任一风格派生，改颜色、字体、质感，或者整份复制改场景；预览、检查、放进画廊各一条命令，见 [`references/styles.md`](references/styles.md#做你自己的风格) |
| **导演关卡** | 每一关一个命令：`brief`（需求单 + 分镜检查）→ `stills`（每个 beat 一张静帧的板）→ `sample`（最难几秒的动画小样）→ `montage`（卡拍快切，自动挑每段最好看的一秒）→ `review`（静帧板 + 自动检查 + 打分关）；`refs` 从参考片量节奏、排参考板、写原则。见 [`references/director.md`](references/director.md) |
| **声音和真实界面** | 配乐旁放 `.beats.json` 就自动卡拍，片中快切 `"fx": "montage"`，说话时配乐压低，渲染自动 -14 LUFS；讲产品用 `scripts/ui_capture.py 网址` 抓真实界面组件，配 `ui_lift` 出框，不编界面 |
| **同一个重点，换着载体说** | 数字可以贴在主体旁、做成信息卡、拼成作品墙、变成仪表或钟、滚成日志；主体（录屏 / 卡通形象 / 真人）常驻画面并换位置，相机或浏览器外框按章节换模式名和底色；`review` 会拦住连续的全屏大字。见 [`references/presenter.md`](references/presenter.md)、[`references/device.md`](references/device.md) |
| **命令行** | `scripts/hat9.py`：自检、一键出片、分镜、渲染、审片台、版本、透明导出 |
| **钩子 · 跟口播 · 内容转场** | 前三秒的六个钩子（两相对撞、破除误解、以小见大、价签翻面、填空揭晓、单据放大）；六种跟着真实录音逐词走的字（跟读海报、卡拉 OK 填色、叠字塔、机场翻牌、一镜跟读、回声成句）；镜头空间、光影质感、物理各六个新效果；八种借画面内容完成的转场（穿字而过、图形变形、翻牌墙、借物擦除、切片错位、揭页、液态遮罩、虚焦）。横屏竖屏各自构图，示例在 `examples/fx5_*` |
| **讲流程的片子** | 「我做一条视频分六步」：`meta.nav` 整章常驻一排步骤、当前步骤高亮，`beat.pin` 把清单里的这一条钉在左上角；八个流程效果（作品墙、组件墙、用时圆环、运行时钟、改稿窗口、声画对齐、逐帧检查、前后对照）横屏和竖屏各自排版，不是一版缩放。见 [`references/nav.md`](references/nav.md) |
| **54 条示例** | `examples/` 里的源文件，改文字就能出自己的片 |

## 复制一句话发给 Agent

装好以后，把「」里的内容换成你自己的，整段发给你的 AI 助手。

**文案变视频**

```text
用 hat9-motion 把下面这段文案做成 9:16 竖屏视频。先给我看分镜：每句话配哪个效果、为什么，我确认后再渲染。文案：「粘贴你的文案」
```

**录音变视频**

```text
用 hat9-motion 给我的录音配画面，做成 16:9 横屏。录音是「voice.wav」，稿子是「稿子.txt」。画面和字幕按录音里每个字的时间走，不要改动我的声音。
```

**只要一个效果**

```text
用 hat9-motion 单独做一个 4 秒的效果：数字从「0」数到「1,419」，说明文字是「开始渲染」。先从效果目录里挑 3 个合适的告诉我各自什么样，我选定后横屏竖屏各出一版 mp4。
```

**透明素材，叠到自己的视频上**

```text
用 hat9-motion 把「第 3 句」的效果导出成透明背景的 .mov，9:16，末尾多停 0.5 秒，音效另存一份。我要放进剪映，叠在自己拍的视频上面。
```

**成片做好了，想自己点着改**

```text
用 hat9-motion 打开「work」这条片子的审片台。先存一版。我会在画面上点着留标记，留完告诉你，你逐条改，改完把标记关掉，再告诉我和上一版比改了哪里。
```

## 你说 → 会发生什么

| 你对 AI 说 | 它会做 |
|---|---|
| 「用 hat9-motion 把这段文案做成竖屏视频：……」 | 拆句分镜 → 每句挑最合适的动效 → 配音 → 字幕 → 出 1080×1920 mp4 |
| 「这是我的录音 voice.wav 和稿子，做成横屏」 | 用你的声音和逐字时间，关键词出现的那一帧画面同时落下 |
| 「第 3 句换成重拍排版，结尾加三连」 | 只改 `video.json` 里对应的两个 beat，重新渲染 |
| 「给这张产品图做个 2.5D 视差开场，标题压在人后面」 | 自动抠出主体、修补背景板，镜头推进，文字夹在两层之间 |
| 「按这个参考视频的节奏做」 | 先拆参考片的句型和剪辑密度，再选对应的效果和转场 |

## 安装

**最省事**：把这段话发给你的 AI 助手（Claude Code、Codex、Cursor、WorkBuddy 都行）：

```text
帮我安装这个 skill：https://github.com/daiyixiang666/hat9-motion
按 README「安装」里的轻量装法来，不用下载预览图。装好后运行 python3 scripts/hat9.py doctor，缺什么按提示补齐。
```

**自己装（轻量装法，约 60 MB）**：仓库里大部分是画廊的预览图，做视频用不到，跳过它们：

```bash
git clone --depth 1 --filter=blob:none --no-checkout https://github.com/daiyixiang666/hat9-motion $HOME/.claude/skills/hat9-motion
cd $HOME/.claude/skills/hat9-motion
git sparse-checkout set --no-cone '*' '!assets/previews/**'
git checkout
```

以后更新，在这个文件夹里运行 `git pull`。不会用 git，就到 [Releases](https://github.com/daiyixiang666/hat9-motion/releases/latest) 下载 `hat9-motion.zip`（约 8 MB），解压后把 `hat9-motion` 文件夹放进 `~/.claude/skills/`。

**第一次用**，先查环境，再下载字体：

```bash
python3 scripts/hat9.py doctor
python3 scripts/hat9.py fonts --get
```

Windows：上面的命令在 PowerShell 里也能用，把 `python3` 换成 `python`；FFmpeg 用 `winget install ffmpeg` 装。

国内网络：官方地址连不上时会自动换，字体走 jsDelivr，页面脚本走 npmmirror，渲染用的浏览器改用电脑里的 Chrome 或 Edge。npm 下载慢，先运行 `npm config set registry https://registry.npmmirror.com`。

`doctor` 会说缺什么，并给出对应你系统的安装命令（Python 包是 fonttools、pillow、numpy，推荐再加 jieba 和 faster-whisper）。`fonts --get` 从官方仓库下载四款开源字体（思源黑体、思源宋体、Inter、JetBrains Mono，共 44 MB），真 3D 的字就是从字体文件里取的形状。需要 Python 3.9+、Node.js 22+、FFmpeg；Chrome 由 HyperFrames 第一次渲染时自动下载。

其他装法：

- **Claude Code 插件**：`claude plugin marketplace add daiyixiang666/hat9-motion`，再 `claude plugin install hat9-motion@hat9-motion`（会连预览图一起下载）。
- **skills CLI**：`npx skills add daiyixiang666/hat9-motion`（同上）。
- **Codex / Cursor / WorkBuddy**：放在哪个文件夹都行，它们会读根目录的 [`AGENTS.md`](AGENTS.md)。
- **只能聊天的助手（豆包、DeepSeek 网页版）**：把 [Releases](https://github.com/daiyixiang666/hat9-motion/releases/latest) 里的单文件 `hat9-motion.skill.md` 发给它。

## 一条命令出片

```bash
python3 scripts/hat9.py quick "2024 年底，蜜雪冰城有 46,479 家店，比麦当劳还多。很多人以为它靠加盟费赚钱，其实它靠卖原料和设备。加盟费只占它全年收入的 2.5%。" --aspect 9:16
```

| 出来的就是这条片子 | 画面是它自己配的 |
|---|---|
| <img src="assets/previews/quick.webp" width="270" alt="上面这条命令渲染出来的竖屏片子：一排数字滚轮停在 46,479，刻着错误说法的玻璃被撞碎，一根岩芯亮起 2.5% 的一小段"> | **「有 46,479 家店」** → 一排真 3D 的数字滚轮，说到这个数时刚好停住<br><br>**「很多人以为……，其实……」** → 错的说法刻在玻璃上，说到「其实」时被对的那一句撞碎<br><br>**「只占 2.5%」** → 从地里拔出一根岩芯，亮起来的那一小段就是 2.5%<br><br>字幕、音效、每个动作落在哪个字上，都已经对好。有自己的录音就加 `--voice 录音.wav`，画面按你的录音走。 |

这条 16 秒的片子，在有显卡的电脑上大约一分半钟渲染完（真 3D 先用预览画质）。电脑没有显卡，或者想更快，就加 `--no-3d`：同样三句话换成普通动效，大约半分钟。

长一点的文案，先出分镜，改到满意再渲染：

```bash
python3 scripts/hat9.py plan "你的文案" --aspect 9:16 --out work/      # 写出 work/video.json：一句一个画面
python3 scripts/hat9.py render work/video.json --aspect 9:16           # 渲染成片（真 3D 用成品画质）
```

它先读每句话在说什么，再配画面：数字、百分比、「不是 A，是 B」、「很多人以为」、因果、清单、提问，各有对应的效果；「10 家店里只有 3 家赚钱」变成十个小店亮起三个；「以前 188 个，现在 218 个」落在新的数字上；一句话里几个数字，念到哪个滚出哪个；连着讲的几个年份变成一条真 3D 的时间隧道（都是数字就变成图表），「第一……第二……第三……」合成一页。数字写成 46,479 还是「四万六千」都认得；都不是的句子，用跟着口播走的字。真 3D 场景只放在合适、时间也够的句子上，写不下或时间不够时自动换成普通动效。这是第一版分镜，哪句不满意就换一个 `fx`，全部效果在[画廊](https://daiyixiang666.github.io/hat9-motion/gallery/)里挑。

## 动效库

第一批照着最受欢迎的 AE 动效做（人气数据见 [`references/ae_popular.md`](references/ae_popular.md)），后来加了界面演示、科普图解、光学表面、物理和真 3D。每个效果都放在一句真实口播里演示：栏目页眉、整句字幕和关键词，纯文字的页面配主持人形象，所以预览看上去就是成片里的一帧。全部效果、竖屏预览、参数和配方卡在 [在线画廊](https://daiyixiang666.github.io/hat9-motion/gallery/) 和 [`docs/effects.md`](docs/effects.md)。

| 照片 | 字效 | 转场 |
|---|---|---|
| <img src="assets/previews/fx/parallax.webp" width="300"><br>**`parallax`** 2.5D 照片视差 · 排名 #2，单条教程 1171 万播放 | <img src="assets/previews/fx/stomp.webp" width="300"><br>**`stomp`** 重拍排版 · #4，B 站动态歌词排版 898 万播放 | <img src="assets/previews/fx/tr_zoomin.webp" width="300"><br>**`zoomin`** 无缝缩放 · #1，VideoHive 销量第一 4.16 万份 |
| <img src="assets/previews/fx/portal.webp" width="300"><br>**`portal`** 瞳孔穿梭 · #10，B 站 364 万播放 | <img src="assets/previews/fx/match_cut.webp" width="300"><br>**`match_cut`** 文字匹配剪辑 · Envato 标题热门第 1 | <img src="assets/previews/fx/tr_whip.webp" width="300"><br>**`whip`** 甩镜 · #25，102 万播放 |
| <img src="assets/previews/fx/mosaic.webp" width="300"><br>**`mosaic`** 照片墙拼合 · #6，1.6 万份 | <img src="assets/previews/fx/apple_blur.webp" width="300"><br>**`apple_blur`** 苹果式逐字模糊 · #9，206 万播放 | <img src="assets/previews/fx/notify.webp" width="300"><br>**`notify`** 手机通知 · Envato Elements 热门第 1 |

写法就一行：

```json
{"scene": "fx", "fx": "stomp", "words": ["大家", "都在用", "AI"], "t": "@大家"}
```

`"@大家"` 的意思是「口播说出『大家』的那一刻」——动作会提前 2 帧、按缓动的 90% 点落在字上（依据 ITU-R BT.1359 音画同步容忍度）。

## 零 key 能得到什么

| 环节 | 不花钱的默认 | 可以换成 |
|---|---|---|
| 配音 | 系统语音 / 本地 TTS / 静音按字数估时 | 你自己的录音（推荐） |
| 画面 | 370 个代码动效（334 效果 + 36 转场）+ 你的图片、视频、PDF、截图、表格、录音 | 任意生图工具的图片（你自己决定，付费接口会先问你） |
| 音效 | `scripts/sfx.py` 现场合成，19 种 | — |
| 背景音乐 | `scripts/music.py` 现场合成（鼓、贝斯、拨弦、铺底，转场处加重音） | 你自己的授权音乐 |
| 字体 | 思源黑体 / 宋体、得意黑、霞鹜文楷等 OFL 字体 | — |
| 渲染 | HyperFrames 本地逐帧渲染 | — |

## 交付物

| 文件 | 说明 |
|---|---|
| `renders/<style>_9x16.mp4` / `_16x9.mp4` | 1080×1920 / 1920×1080，30 fps，H.264 + AAC |
| `alpha/*.mov` | 单个效果的透明背景片段（ProRes 4444），用 `hat9.py alpha` 导出 |
| `build/<style>_<aspect>/` | 可编辑的 HyperFrames 工程（可在 HyperFrames 桌面版里继续改） |
| `build/.../captions.srt` | 逐句字幕，直接导入剪映 / Premiere |
| `previews/*.mp4` | 1280 / 720 宽的网页预览版 |

## 怎么工作

```mermaid
flowchart LR
  A[文案 / 录音] --> B[hat9 plan<br>一句一个 beat]
  B --> C[video.json<br>效果 · 时间 · 转场]
  W[逐字时间戳] --> C
  C --> D[build.py<br>HTML + GSAP]
  L[AE 动效库<br>aefx.py] --> D
  S[风格<br>styles/] --> D
  D --> E[HyperFrames<br>逐帧确定渲染]
  E --> F[mp4 · SRT · 工程]
```

## 目录

```
SKILL.md            给 AI 的入口（路由式）        AGENTS.md / llms.txt   给编码智能体
scripts/hat9.py     命令行：doctor · quick · plan · build · render · fx · styles · studio · notes · snap · versions · alpha · pack
scripts/h9/aefx.py  AE 动效库（每个效果一个函数）  scripts/build.py      video.json → HyperFrames 工程
gallery/            在线画廊（index.html · effects.json · llms.txt）
references/effects/ 每个效果一张配方卡             references/           格式、动效规矩、句型→画面、出图规则
styles/             press 财经刊 · screen AI 工具台 · atlas 地图纪录 · doc 实拍纪录 · poster 瑞士海报 · reel 动效库 · hud 暗场 · studio 三维影棚 · clay 陶土影棚 …（共 26 种）
examples/           每种风格一条成片（mixue · screen · atlas · doc · poster · hud · reel · studio · clay …，共 26 条）· fx4（讲流程套件）· fx5_hooks / camera / light / physics / voicetype / transitions（0.22 新效果和转场）· fx6_ui · fx7_ai / ambient / cards / measures / optical / paths / photo / science / toys / transitions / type · fx8_covers / data / machine / matter / particle / sim / type / world（真 3D）（0.23 新效果和转场）· aefx（动效在真实口播里）· stress（素材压力测试）· demo（旧版）
```

## FAQ

<details><summary>这是 AI 生成视频吗？</summary>不是。画面是代码写的动效（HTML + GSAP），由 HyperFrames 逐帧渲染，每次结果完全一样。你可以把任何图片、截图、AI 图放进去当素材。</details>
<details><summary>要会写代码吗？</summary>不用。对 AI 助手说话就行；想自己动手，改 <code>video.json</code> 里的文字和效果名即可。</details>
<details><summary>能用豆包 / DeepSeek 吗？</summary>能执行命令的助手直接用；只能聊天的，把单文件 <code>hat9-motion.skill.md</code> 发给它，它能照着写出 HTML，但渲染要在你自己电脑上跑。</details>
<details><summary>能商用吗？</summary>代码 MIT，可以。字体都是 OFL / Apache；音效是脚本合成的。你放进去的图片和录音，权利归你自己负责。</details>
<details><summary>竖屏会不会被裁？</summary>效果用 vmin 设计，竖屏自动重排；引线标注、瞳孔穿梭这类依赖图片坐标的效果，竖屏要重新给 x / y（配方卡里写了）。</details>
<details><summary>中文字体显示成方块，或者真 3D 报「需要字体文件」？</summary>运行 <code>python3 scripts/hat9.py fonts --get</code>，四款核心字体会自动下载好。某种风格要用的字体：<code>fonts --get 风格id</code>；看还缺哪些：<code>fonts</code>。</details>
<details><summary>是一键成片吗？</summary><code>quick</code> 能一键出片，但好片子要改分镜：每句话观众看见什么，还是你说了算。</details>

## 许可

- 代码：MIT（[`LICENSE`](LICENSE)）。
- 示例里的实拍空镜来自 Mixkit 免费视频和公有领域档案片，Mixkit 原素材不随仓库分发（见各示例的 `CREDITS.md`）；示例配音为 TTS 合成，背景音乐由 `scripts/music.py` 合成。
- 字体：OFL 1.1 / Apache 2.0；音效：`scripts/sfx.py` 合成，MIT。
- 第三方说明：[`THIRD_PARTY.md`](THIRD_PARTY.md)。对标的创作者和模板只学手法，**不含他们的任何素材、工程文件或预览画面**。
- 本项目免费，谨防倒卖。

## 致谢

学习过这些作品的手法：VideoHive / Envato 的畅销 AE 模板、Animation Composer、Video Copilot、SonduckFilm、Ben Marriott，B 站的 AE 动效作者们；Kurzgesagt、Vox、LEMMiNO、回形针、所长林超、小Lin说；阿杜Next 的 adu-motion-video（MIT）、HeyGen 的 HyperFrames（Apache-2.0）、remotion-dev/skills、video-shotcraft。

## 更新

- **0.23.0** 真 3D：40 个效果和 5 种转场（玻璃、布料、流体、机械、能走进去的场景）；另有 76 个新效果和 6 种带东西过去的转场：界面演示、AI 智能体、科普图解、度量地图、卡片编排、光学表面、照片、环境背景等；审片台（点画面留标记、存版本、改参数）；单个效果透明背景导出；修正双字幕、竖屏图表下半屏空着等问题。
- **0.22.0** 30 个新效果和 8 种内容转场：开场钩子、跟口播的字（按真实录音逐词落下）、镜头空间、光影质感、物理；有逐字时间的片子效果页不再重复画一行字幕，只用了共享效果的竖屏片字幕也在安全区里；示例 `examples/fx5_*`。
- **0.21.0** 声画同步：有配音时画面时间一律从这段录音里量，画面不再比人声早；音效落在动作落地的那一帧，数字滚动和打字逐下出声；音效变体从 31 种到 63 种、按人声自动定音量，新开关 `meta.sfx_level`。
- **0.20.0** 讲流程的片子：步骤导航 `meta.nav`、钉住的标题 `beat.pin`，八个流程效果 `card_wall` `tilt_board` `time_budget` `run_clock` `doc_edit` `wave_align` `qc_sheet` `pair_check`，横竖屏各自构图；示例 `examples/fx4/`。
- **0.19.0** `hud` `reel` `studio` `clay` 按竖屏重做，各带第一条示例成片：`hud` 七种黄铜仪器、`reel` 新场景 `rank` `split` `trend`、`studio` 香槟金属 + 白瓷 + 每站重新取景、`clay` 陶土小人把每句话演出来；示例成片 26 条。
- **0.18.0** 新增 8 种风格：`riso` 孔版印刷、`yuefen` 月份牌国货、`editorial` 影像杂志、`title` 片头字幕、`bauhaus` 包豪斯构成、`thread` 一线长卷、`teleshop` 电视购物、`vapor` 蒸汽波桌面，各带一条示例成片；新效果 `glyph_sphere` `cube_number` `wire_resolve` 和锚点匹配转场 `anchor_match`；无声展示片可写 `meta.silent`。
- **0.17.0** 14 种风格重做画面；新增 15 个效果（物理、镜头、字效、数据、质感）和 4 种转场；竖屏字幕全部避开平台界面并自动检查；不出主持人的风格真的不出；字幕位置可按句指定；缺字体时明确提示。
- **0.16.1** 字直接叠在真人画面上的排版保留不动，字自动换成浅色加阴影，压暗的画面上也读得清。
- **0.16.0** 弱一点的模型也能出好片：字幕整句不切词、动效自动对准口播、真人口播不被字压脸、5 种出镜形式可选、渲染前后自动检查。
- **0.15.1** 第一步先定谁来口播：首选用户自己出镜的口播视频；剪口误时画面和声音一起剪，口型不错位。
- **0.15.0** 新参数 `meta.channel`（页眉、落版里的频道名）；示例换成中性的示例频道和代码绘制的主持人。
- **0.14.4** 统一字幕位置不再被风格覆盖；快切 `zoom` 藏掉素材自带字幕。
- **0.14.3** 字幕可以统一样式（`caption_style`），也可以按 beat 关掉（`caption: false`）。
- **0.14.2** 长片可以按章换风格；修正竖屏画面只占上半屏；`frame_fit` 放大填满。
- **0.14.1** 版式示例换成自己的数据；新增「连续大数字」检查。
- **0.14.0** 14 个新版式和数字画面；常驻主体层、章节外框；版式多样性检查。
- **0.13.0** 新风格「极简讲述」；配乐卡拍（片中快切、说话压低、-14 LUFS）；讲产品只用真实界面（ui_capture + ui_lift）；craft_lint 加工作室规矩。
- **0.12.0** 每个导演关卡都有命令：需求单与分镜检查、静帧板、动画小样、卡拍快切、参考板，自检加上声音和打分关。
- **0.11.0** 导演手册和交付前自检：需求单、关卡流程、画面硬规矩，`hat9.py review` 出静帧板并自动挑刺。
- **0.10.0** 自定义风格：从任一风格派生自己的风格，预览、检查、放进画廊。
- **0.9.0** 动效跟着风格换皮：12 种风格各有自己的动效页面（纸张、页眉、字幕、配色）；画廊加了风格墙，每个动效用最合适的风格演示。
- **0.8.1** 新增两款字体：缝合像素（`pixel` 的中文）和霞鹜漫黑（`sketch`、`zine` 的手写）。
- **0.8.0** 新增 8 种风格：剪纸、手绘白板、水墨国风、拼贴杂志、扁平插画、像素复古、等距微缩、Y2K 镀铬，各带一条示例成片；字体扩到 58 款，附字体样张。
- **0.7.0** 再补 58 个效果：视频定格和变速、播客引用、文档翻页、拍照文档、Logo 墙、漏斗、雷达、面积叠加、逐年扩张、测评卡、带货卡、新闻快讯、片头、预告……；交付支持多画幅、平台字幕预设、AI 标识、品牌包、多语言、剪辑软件导出、长片分章渲染。
- **0.6.0** 新增 50 个效果：按数量换编排、引用、结构、数据表格、截图录屏、社交人物、中国地图、不说话的时刻；动效随句长伸缩、多人字幕、录音对齐、封面、插件安装。
- **0.5.0** 新增 `screen` / `atlas` / `doc` / `poster` 四种风格和 10 个动效；素材自适应。
- **0.4.0** 示例重做，新增 `press` 风格和合成配乐。
- **0.3.0** AE 动效库、命令行、在线画廊。
- **0.2.0** 三维引擎。
- **0.1.0** 首个版本。

详见 [`CHANGELOG.md`](CHANGELOG.md)。

