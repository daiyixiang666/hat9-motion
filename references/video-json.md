# video.json 格式

```json
{
  "meta": {
    "title": "一杯四块钱的柠檬水",
    "channel": "我的频道",          // 页眉、落版、名牌上的频道名；不写就用 title
    "style": "editorial",            // 风格 id，见 styles.md；命令行 --style 可覆盖
    "aspect": "16:9",                // 16:9（默认）| 9:16 | 1:1 | 4:3 | 3:4
    "voice": "assets/audio/voice.mp3",
    "script": "一杯柠檬水，四块钱。……",     // 念的全文；还没有录音时构建按它估每个字的时间，出静音版（hat9.py plan 会自动写好）
    "words": "assets/audio/words.json",   // 逐字/逐词时间戳 [{w,s,e}]；有它才能写 "@关键词"；有 voice 时构建会按录音重新量
    "mascot": "assets/host.webm",  // 透明底的会说话主持人形象（webm，带 alpha）
    "mascot_mode": "cameo",          // 可选：corner 常驻 | cameo 点名出场 | off 不出；不写按风格（有的风格不出主持人；有 presenter 真人时也不出）
    "music": "assets/audio/bgm.mp3", "music_volume": 0.12,   // 可选
    "caption_mode": "reading",       // reading（横屏默认）| punch（竖屏默认）
    "caption_hl": ["判断", "不能要"],  // 字幕里允许高亮的词（每页最多 1 个，全片 ≤15%）
    "caption_fix": {"错字": "正字"},   // ASR 纠错
    "tail": 0.8                      // 口播结束后多留几秒
  },
  "beats": [ { "scene": "title", "t": 0, ... }, ... ]
}
```

每一段画面是 `beats` 里的一项：`scene` 写画面的名字（下面的通用场景，或者这个风格自带的场景），`fx` 写一个效果的名字；写了 `fx` 可以不写 `scene`。
少写了内容、名字写错、标点不对时，构建会停下来，说明是第几段、缺什么、最接近的名字是什么；画面上不会出现你没写过的文字。要看完整的报错，命令前面加 `H9_TRACE=1`。

## 时间

- `t`：这个画面开始的时间。数字 = 秒；`"@差别"` = 口播说出「差别」的那一刻；`"@海报$"` = 说完「海报」；`"@海报+0.3"` = 再晚 0.3 秒。
- `d`：可省，默认到下一个 beat 开始。
- 场景内部的动作点（`at`、`at_left`、`at_hl`……）同样可以写 `"@词"`。写成 `@` 的入场会**提前 2 帧并按缓动的 90% 点对准这个词**，看起来正好落在字上。
- 关键词要在 words.json 里真的存在（ASR 错字先在 `caption_fix` 外另行核对）。
- **有录音时，时间以录音为准**（构建自动做，不用开关）：`meta.voice` 指向的录音会被拿来量每个字真正说出的时间——words.json 是用 `scripts/align.py` 在这条录音上对出来的就直接用；否则（按字数估的、TTS 自带的、给另一条录音做的）用 words.json 里的文字当稿子，在录音上重新对齐（装了 `faster-whisper` 用它，没装按停顿切分）。落在录音停顿里的字挪到开口那一刻。结果缓存在 `assets/audio/<录音名>.sync-words.json`，换录音或改 words.json 后下次构建自动重算。有录音却既没有 words.json 也没有 `meta.script` 稿子、又没装对齐模型时，构建停下并给出要跑的命令。
- **先出片、后录音**：把录音写进 `meta.voice` 重新构建，画面会按新录音重新对时（`meta.duration` 也跟着录音走）；不要把录音铺到旧画面上，也不要在剪辑软件里变速去凑。
- **还没有录音时**把全文写进 `meta.script`，构建按字数估时间（`hat9.py quick` / `plan` 的静音版就是这样，`plan` 会自动写好）：数字按读法算（「3938」读七个音）、英文按音节、标点后停 0.22 / 0.45 秒，每条带 `"est": true`，以后加录音一定重新对时。
- **检查**（`brief check` 和渲染关卡，P0 不渲染）：`voice-sync` 逐字时间里的话和录音结束时间差超过 max(0.3 秒, 2%)，或一成以上的字落在录音的停顿里；`voice-cut` 口播比画面长；`cue-early` 某个 `"@词"` 的画面比那个词真正说出来早 120 ms 以上（早 80–120 ms 为 P1；入场按设计提前 2 帧落定，晚 150 ms 以内都算落在字上）；`cue-scaled` 对口播的动画被整段加速。
- **不写 `at` 也会跟着口播走**（有 words.json 时）：列表、步骤、排名、数值、对白、勾选项……每一项在这个 beat 里口播**说到它**的那一刻出现（按全文匹配，匹配不上再试前 4/3/2 个字；英文不分大小写、忽略 `-`，`A-Level` = `ALevel`）；没说到的项在相邻项之间均分。写了 `at` 的项以 `at` 为准。整个 beat 也一样：`t` 不是 `"@词"` 时，如果大字（`text` / `title` / `big` / `value`）比 `t` 晚 0.8 秒以上才说到，这个 beat 自动推迟到说出来那一刻（上一个 beat 延长补上，只会推迟、不会越过下一个 beat；`montage` / `plate` / 转场 / `cold_open` 不动），构建时打印 `auto-anchor:` 一行。某个 beat 不想动就写 `"anchor": false`。

## 每个 beat 都可以带

| 字段 | 作用 |
|---|---|
| `host: true` | cameo 模式的风格里，主持人在这一句出场（说观点、提问、恍然）。建议每 20–40 秒一次；不出主持人的风格（`poster` `flat` `ink` `minimal` `pixel` 等）里不出，确实要就写 `"host": "force"` |
| `least: 4.2` + `else: {"fx": "myth_bust", …}` | 备用画面：录音留给这个画面的时间少于 `least` 秒，或者字太多它放不下时，构建自动换成 `else` 里的画面（`t`、`tr`、`line`、`src` 这些照旧），并在终端里说明换了哪一拍、为什么。`hat9.py plan` / `quick` 给真 3D 场景都写好了 |
| `caption: false` | 这一拍不出字幕（画面上已经写着这句话） |
| `caption_until: "@词"` | 字幕只出到这个词之前，后面的话由画面自己写出来。适合先铺垫、后揭晓的画面，例如 `orb_tunnel`：前半句是字幕，光圈打开时后半句落在画面上 |
| `caption_pos: {"bottom": 300, "align": "left"}` | 这一句的字幕放到离底边 300 px 处、左对齐（`left` / `center` / `right`），压过风格自己的字幕位置 |
| `chapter: true` | 这里换章节：用风格的招牌转场；否则是句间剪辑（多为硬切） |
| `tr: "flash"` | 强制指定这一刀的转场 / 剪辑（新的四种：`whip_carry` 甩镜带物、`shape_match` 形状匹配、`paper_tear` 撕纸、`paint_wipe` 三笔刷屏） |
| `tr: "anchor_match"` + `tr_anchor` | 锚点匹配：上一拍里带 `data-anchor` 的元素（或 `tr_anchor` 写的名字 / CSS 选择器，都没有时取字号最大的文字）飞到下一拍同名元素的位置，其余画面换掉；`glyph_sphere`、`wire_resolve` 的重点数字自带 `data-anchor="value"`，见 `references/effects/anchor_match.md` |
| `tr: "grid_flip"` 等内容转场 | 0.22 新增八种，借两拍画面里的东西完成，两拍在转场期间同时可见：`through_glyph` 穿字而过 · `chart_morph` 图形变形 · `grid_flip` 翻牌墙 · `object_wipe` 借物擦除 · `slice_shuffle` 切片错位 · `page_peel` 揭页 · `liquid_mask` 液态遮罩 · `focus_pull` 虚焦。下一拍的第一个 `"@词"` 不会被转场盖住。配方卡 `references/effects/<id>.md` |
| `tr: "cube_turn"` 等带东西过去的转场 | 换话题、换地点、过了一段时间时用，写在下一个 beat 上：`field_cascade` 色场接替（标题原地变色） · `occluder_pass` 前景掠过 · `out_of_screen` 冲出屏幕 · `parade_push` 队列推出 · `cube_turn` 立方体转面 · `clock_wipe` 时钟擦除。各自的 `tr_*` 参数见[下面](#六种带东西过去的转场) |
| `tr: "silk_sweep"` 等真 3D 转场 | 分量重的转折用，写在下一个 beat 上：`silk_sweep` 丝绸掠过 · `ball_flood` 彩球淹没 · `blast_doors` 机械闸门 · `paper_storm` 纸片风暴 · `ring_portal` 圆环穿越；参数见下面「五种真 3D 转场」 |
| 写了转场名以后 | 这一刀只走你写的转场，风格自己的切法让开。`atlas` `chrome3d` `clay` `iso3d` `studio` `thread` 六种风格是一整个连续的场景，镜头自己走到下一处，不用 `tr`（写了构建会提示）。实拍、照片和三维画面都跟着自己那一拍一起被切开、翻走、带走 |
| `tr_dur` | 内容转场和带东西过去的转场的时长，0.3–1.2 秒（默认：`slice_shuffle` 0.5、`object_wipe` `liquid_mask` `focus_pull` 0.6、`chart_morph` 0.65、`through_glyph` `page_peel` 0.7、`grid_flip` 0.8）；超出范围会报错 |
| `tr_dir` | 对 `liquid_mask`：`left` / `right` / `up` / `down`，液面扫来的方向（默认跟上一拍最后的运动方向） |
| `tr_anchor` | 对 `chart_morph`、`object_wipe`、`field_cascade`、`parade_push`（以及 `anchor_match`）：上一拍里拿来变形 / 放大的那个元素，写 `data-anchor` 的名字或 CSS 选择器；不写时自动挑画面上最主要的形状 |
| `marks: [...]` | 指哪说哪：在画面元素上画圈、下划线、箭头、方框、删除线、荧光笔，见下 |

```json
"marks": [{"on": ".A", "verb": "circle", "at": "@杂志$", "label": "光 · 留白", "side": "top"}]
```
`on` 是场景里的选择器（compare 的左右图是 `.A` / `.B`；标题 `.ttl`；数字 `.val`）。`verb` = circle | underline | box | strike | arrow | highlight | indicate。

## 六种带东西过去的转场

写在**下一个** beat 上，参数都可以不写；写了取值以外的值，构建会报错并说明该怎么写。

```json
{"scene": "fx", "fx": "coin_spin_settle", "face": "MIT", "tr": "clock_wipe", "tr_pivot": "number"}
```

| `tr` | 什么时候用 | 时长 `tr_dur` | 其他参数 |
|---|---|---|---|
| `field_cascade` | 换个角度、翻篇，想让标题留在原处 | 0.7 | `tr_dir` up / down / left / right · `tr_colors` 一到两个颜色 · `tr_anchor` 留在原处的那段字 |
| `occluder_pass` | 同一时间，另一边；换地点 | 0.7 | `tr_shape` pillar / leaf / card / image（image 要写 `tr_image`）· `tr_dir` left / right · `tr_blur` 18–30 · `tr_tint` 颜色 |
| `out_of_screen` | 从手机或网页里到现实里 | 1.0 | `tr_device` phone / browser · `tr_item` 上一拍里浮出来的东西 · `tr_to` 落到下一拍的哪里 |
| `parade_push` | 一大批人或东西涌进来 | 1.0 | `tr_items` 3–12 个短标签 · `tr_count` 6–12 · `tr_dir` up / down / left / right · `tr_anchor` 被推走的标题 |
| `cube_turn` | 但是，还有另一面 | 0.75 | `tr_axis` x / y · `tr_dir` left / right / up / down · `tr_depth` 0.8–0.95 |
| `clock_wipe` | 三个月以后、一年过去了 | 0.7 | `tr_pivot` `[x, y]`（0–1）/ `"number"` / 上一拍里的词 · `tr_dir` cw / ccw · `tr_hand` true / false |

`tr_item`、`tr_to`、`tr_anchor` 写画面里的一个词，或 CSS 选择器。时间不够时转场自动缩短，不会盖住下一拍的第一个 `"@词"`。

## 五种真 3D 转场

一个立体的东西盖满镜头，再让开，露出下一拍。写在**下一个** beat 上，参数都可以不写：

```json
{"scene": "fx", "fx": "vault_open", "text": "MIT", "tr": "blast_doors", "tr_color": "accent2"}
```

| `tr` | 什么时候用 | 时长 `tr_dur` | `tr_color` 染的是 | `tr_dir` |
|---|---|---|---|---|
| `silk_sweep` | 换一种心情、揭晓答案 | 1.30 | 布 | right / left / up / down |
| `ball_flood` | 数量多、热闹、开心的转折 | 1.36 | 主色，其他几种颜色从它推出来 | right / left |
| `blast_doors` | 分界线、规则、上锁和解锁 | 1.40 | 警示条、手轮和灯 | sides / updown |
| `paper_storm` | 资料、文件、数据很多 | 1.32 | 纸上的标题条和柱子 | right / left |
| `ring_portal` | 进入下一章、放大细节 | 1.16 | 刻度和灯圈 | right / left |

`tr_dur` 可写 0.8–1.6 秒。`tr_color` 写颜色（`"#2f5bff"`）或 accent / accent2 / fg / bg / muted / card，不写就用风格的强调色。`tr_seed` 写 0–99 的整数，换一种随机排布，动作和时间不变。分量重，一条片子里用一两次。

## 场景（scenes/）

| scene | 用在哪句 | 主要参数 |
|---|---|---|
| `title` | 开场钩子、章节名 | `title`（`*强调*`、`\|` 换行）、`kicker`、`sub`、`image` |
| `statement` | 一句观点 | `lines: [...]`、`at: [...]`（每行出现时间）、`image`、`label`；行首 `~` = 弱化 |
| `compare` | A / B 对比 | `left/right: {img, label, note, stickers}`、`chip`、`verdict: left\|right`、`at_left/at_right/at_stickers/at_verdict` |
| `number` | 一个数字 | `value`、`unit`、`label`、`sub`、`viz: dots\|bar\|split\|none`、`hl`、`split_labels`、`at`、`at_hl` |
| `quote` | 金句 / 结论 | `text`、`by`、`image`、`at_em` |
| `outro` | 收尾 | `title`、`sub`、`cta` |

字很长时：**拆成两个 beat 或换场景，不要缩字号。** 动效标题每屏 4–12 个汉字。


## 节奏与字幕开关（写在 `meta` 里）

| 开关 | 写法 | 作用 |
|---|---|---|
| `lead` | 秒数 | 配音和所有 `"@关键词"` 整体后移，前面空出来给无声开场（配合 `cold_open`） |
| `gaps` | `[{"after": "@词$", "dur": 1.5}]` | 在那个词说完以后插入静音，不会切在字的中间；后面的词和关键词一起后移（配合 `breather` / `interlude`） |
| `duck` | `true` 或分贝数（默认 10） | 说话时背景音乐自动压低，停顿里恢复 |
| `sfx_level` | `"off"` / `"subtle"` / `"normal"`（默认）/ `"punchy"` | 效果音效的整体轻重。默认就是对的：说话时冲击比人声低约 6–8 LU、嗖声约 10、小声音约 11–14，停顿里再响约 4 LU；`subtle` 全体轻 4 dB，`punchy` 重 3 dB，`off` 不要音效。音效的时间（最响处落在动作落定的那一帧）、变体轮换都是自动的 |
| `music_beats` | beats.json 路径 | 配乐的实测节拍 `{"tempo", "beats": [秒…]}`；不写时自动找配乐旁边的 `<歌名>.beats.json`（素材库 `music/<情绪>/` 里都有） |
| `beat_snap` | 默认开；`false` 关掉；或容差秒数（默认 0.12） | 有节拍时，换画面、转场、`sfx` 音效和它的画面冲击自动挪到最近的拍上。写 `"@词"` 的时间以口播为准：最多晚 0.12 秒、最多早 2 帧，挪不动就不挪。单个 beat 或音效写 `"snap": false` 不动。挪了什么记在构建目录的 `timeline.json` |
| beat `music` | `"up"` 或分贝数 | 这一段配乐推上来（默认 +8 dB，`meta.music_up` 可改），用在无人声段；快切 beat 默认就推，写 `false` 不推 |
| `elastic` | 默认开启；`false` 关掉 | 拍短时入场按比例加快（对在 `"@词"` 上的动画不加速，仍落在词上），拍长时落定后镜头继续推进；单个 beat 写 `"hold": "static"` 关掉 |
| `captions` | `false` | 整片不出字幕 |
| `speakers` | `{"A": {"name": "主持人", "color": "#f6ce3a", "side": "left"}}` | 多人对话：words.json 里每个词带 `spk`，字幕按说话人分色、分左右、带名牌 |
| `caption_mode` | `"reading"` / `"punch"` / `"karaoke"` | 卡拉 OK：整句先暗着，说到哪个字亮哪个字 |
| `caption_tr` | 每句一行 | 第二语言字幕（按 。！？ 切句对齐） |
| `silent` | 默认 `false`；`true` = 无声展示片 | 成片检查不查静音（dead-air）和响度 |

### 片中快切（无人声段，卡拍）

```json
"meta": {"music": "$H9_MEDIA/music/tech/Digital_Lemonade.mp3", "duck": true,
         "gaps": [{"after": "@走得越多$", "dur": 2.6}]},
"beats": [ …,
  {"scene": "fx", "fx": "montage", "t": "@走得越多$", "per": 1, "clips": [
    {"src": "clips/factory.mp4", "in": "auto", "label": "工厂", "line": "原料走得越多"},
    {"src": "clips/harbor.mp4",  "in": "auto", "label": "海运", "line": "原料走得越多"}]},
  {"scene": "thesis", "t": "@看懂谁", …} ]
```

- 快切从下一拍开始（最多等一拍），每 `per` 拍一刀（`0.5` = 半拍），每段自动挑最好看的一截（`"in"` 写秒数则照用），每刀开头轻推一下；`label` 是顶部黄底标签（≤ 8 字，可省）。
- 每段必须写 `line`：它对应哪句话。和口播无关的画面不进快切。
- 配合 `gaps` 在那句话后面空出几拍；不写 `d` 且下一个 beat 没写 `t` 时，这段刚好按段数的拍子长。
- 例子：`examples/beatsync/`。

工具：`scripts/align.py`（录音 + 稿子 → words.json，并记下是在哪条录音上对的）、`scripts/cover.py`（16:9 / 4:3 / 3:4 封面）、`scripts/url_brief.py`（网址 → 长截图 + 引用 beat）、`scripts/h9/data.py`（数据效果直接读 CSV / Excel）。

## 交付开关（写在 `meta` 里，0.7）

| 开关 | 写法 | 作用 |
|---|---|---|
| `breath` | `true` | 旁白 0.25–1.4 秒的停顿里，画面轻轻「吸一口气」 |
| `rate_adapt` | `true` | 语速快（每秒 6 字以上）时入场加速，最多 1.6 倍（对在 `"@词"` 上的动画和它的音效不加速，不会比词早）；语速慢（每秒 3.5 字以下）时镜头推得更开，并加柔光层 |
| beat `sfx` | `[{"at": "@词", "name": "hit", "vol": 0.5, "hit": "flash"}]` | 音效和画面冲击在同一帧（音效最响处对在 `at` 那一帧）；`hit` 可选 flash / dark / shake / punch；`vol` 只在默认音量上微调。写 `"sfx": "off"` = 这个 beat 一个音效都不要 |
| beat `mood` + `music_moods` | `"mood": "heavy"`；`{"heavy": "重.mp3"}` | 沉重段落换深色调和配乐，后面的 beat 沿用 |
| `aspect` | `1:1` / `4:5` / `3:4` | 按 9:16 排版后缩放裁切；`canvas: false` 关掉 |
| `ai_label` | `true` / `"AI 生成"` / `{"text", "pos"}` | 画面角落常驻「AI 生成」标识 |
| `caption_preset` | `douyin` / `shipinhao` / `xiaohongshu` / `bilibili` / `youtube` | 套用对应平台的字幕样式。预设是一整套（字号、颜色、描边、底板、位置），压过风格自己的字幕样子；像素风（`pixel`）的字幕是它画面的一部分，不跟预设走 |
| `brand` | brand.json 路径或对象 | 颜色、字体、圆角、logo 套到任何风格（用 `design_md.py --brand-json` 生成） |
| `series` | `{"name", "ep", "opener": true}` | 加 1.8 秒系列片头，封面眉题自动带期数 |
| `lang` / `--lang` | `"ja"` | 多语言字段 `{"zh", "en", "ja", …}` 里选一种；日文、韩文、繁体、阿拉伯文、希伯来文自动换字体 |
| `offline` | `true` | 地图只用仓库自带的 d3-geo 和 topojson，缺文件就报错 |
| 文字标记 | `CO_{2}`、`mc^{2}` | 下标、上标 |
| `meta.channel` | `"我的频道"` | 页眉、落版、名牌上印的频道名；不写就用 `meta.title`，都没有就留空 |
| `meta.section` · `meta.case` | `"商业拆解"` · `"第 3 例"` | 页眉里的栏目名和本期的名字，有这个位置的风格才印；不写就空着 |
| `meta.issue` · `meta.mast` · `meta.slug` | `3` · `"周刊"` · `"44.5 亿"` | 几个风格自己的小字：`zine` 的期号和刊头，`editorial` 页眉右边的字（`issue`），`bauhaus` 的页角短语（`slug`，也可以写在 beat 上） |
| beat `fxid` | `"原料"` | 效果页页眉上的小标签；不写就没有 |
| `meta.presenter` | `{"src": "assets/host.mp4"}` | 常驻主体（录屏、真人或卡通形象），整片连续播放；详见 `references/presenter.md` |
| beat `presenter` | `"card"` | 这个 beat 里主体的位置：`full` / `card` / `side` / `corner` / `hidden`，换位置时平滑移动 |
| `meta.device` | `"camera"` | 贯穿全片的外框：`camera` / `browser` / `phone`；详见 `references/device.md` |
| `meta.nav` | `{"steps": ["选题", "写稿", "剪辑"]}` | 讲流程的片子：整章常驻的步骤导航（2–8 步），当前步骤高亮；详见 `references/nav.md` |
| beat `step` | `2` 或 `"写稿"` | 这一拍是第几步；没写的拍导航收起 |
| beat `pin` | `{"index": 1, "text": "设备"}` | 钉在左上角的这一条的名字，相邻几拍同一个 pin 时一直留着；上一拍是清单时从清单里飞上去 |
| beat `chapter` | `{"label": "TIME-LAPSE", "bg": "accent"}` | 从这里开始新的一章：外框上的模式名和底色一起换（写 `true` 仍然只是换章转场） |

工具：`scripts/cut_list.py`（长口播挑段精剪）、`scripts/ref_pacing.py`（量参考片的剪辑节奏）、`scripts/export_edit.py`（FCPXML + 分轨音频 + SRT，可导入剪辑软件）、`scripts/longform.py`（长片按章节分段渲染再拼接）、`scripts/share_card.py`（导出单张金句图）、`scripts/audio_tools.py`（降噪、拼接录音、剪口误）。
