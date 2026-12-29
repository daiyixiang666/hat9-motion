# 真 3D 引擎 stage3d

一拍画面 = 一个真实的摄影棚：立体字、材质、软箱灯、地面、镜头、运动模糊、景深都按物理方式算，每帧由多次采样平均而成。
任何风格都能用：地面颜色、强调色自动取自当前风格；浅色风格默认是无缝纸棚，深色风格默认是黑棚。

- Python 端：`scripts/h9/stage3d.py`，JS 端：`runtime/stage3d.js`（three.js 0.160，全片只有一个 WebGL 渲染器）
- 网络：three.js 加载失败时渲染立刻停下并说明原因，20 秒没加载完也会停；`snapshot` 只等 5 秒，截图上出现红条就是 three.js 没加载。`scripts/h9/pinned.py` 能在构建时把固定版本放进构建目录，缓存里有这份文件时渲染不再为 three.js 联网
- 先看静帧再做动画：`scripts/stage3d_stills.py`
- 完整的例子：`scripts/h9/fx/fx8_type.py`

## 1 · 最小例子

```python
from h9 import stage3d

SCENE = """
const G = S.text(cfg.text, { size: 1.3, depth: 0.34 });      // 立体字，立在地面上
G.setMaterial(S.mat.gold());
S.frame(G);                                                  // 按画幅把它放好
S.cam.orbit(18);                                             // 镜头绕 18°
const hit = S.cue("hit", 1.2);
return { update(u, t) {                                      // u = 0…1，t = 这一拍里的秒数
  G.chars.forEach((c, i) => {
    const k = S.spring(t - hit + 0.5 - (G.chars.length - i) * 0.12, "heavy");
    c.position.x = c.userData.home.x + (1 - k) * 4;          // 从画外滑进来
  });
} };
"""

def fx_gold_word(X, cid, t, d, p, pal):
    text = str(p.get("text") or "九")
    hit = 1.2                                                # 或从 cue 词的时间算出
    stage3d.scene(X, cid, t, d, js=SCENE, cfg={"text": text}, text=text, cues={"hit": hit}, p=p)
    X.sfx(t + hit, "slam", 0.8, at="hit")                    # 声音在 Python 里放：时间、音效名、音量
```

只看静帧（不用建整部片）：

```bash
python3 scripts/stage3d_stills.py scene.js --text "九" --cfg '{"text":"九"}' --style reel --aspect 9:16 --at 0.3,1.2,2.5 --d 4 --out /tmp/look
```

它会打印显卡名、每帧毫秒数和页面里的所有报错。多个镜头写进一个 `shots.json`，一次打开页面全部拍完。

## 2 · Python：`stage3d.scene(...)`

```python
scene(X, cid, t, d, js, cfg=None, text="", images=None, video=None, cues=None,
      transparent=None, quality=None, font=None, inner="", p=None, cls="", emit=True)
```

| 参数 | 说明 |
|---|---|
| `js` | `(S, cfg, THREE) => { … }` 的函数体，返回 `{ update(u, t) { … } }`；`t` 是拍内秒数 |
| `cfg` | 任意 JSON。`cfg["rig"]` 选灯光（见第 4 节）；字符串里的字会自动进入字体子集 |
| `text` | 所有要变成立体的字。漏写会在页面控制台报错，画面上变成空白 |
| `font` | 字体 id，或 `[中文 id, 拉丁 id]`。默认用风格的标题字体；笔画太细的字体自动换成思源黑体 Black |
| `images` | `{"a": 路径}` → JS 里 `S.image("a")` |
| `video` | 路径，或 `{"src", "start", "fps", "side"}` → JS 里 `S.video()`，逐帧精确 |
| `cues` | `{"hit": 秒}` → JS 里 `S.cue("hit", 默认值)` |
| `transparent` | 不填 = 跟随 `--alpha`；`True` = 背景透明，地面只留影子 |
| `inner` | 叠在画面上的页面 HTML（标题、注释），清晰、可用 CSS 变量和 `X.tw` 动画 |
| `p` | 传进来就套用通用的入场、出场参数；自带镜头运动的拍也应该传 |
| `emit=False` | 不生成片段，只返回 HTML，自己放进别的容器 |

相对路径从 `video.json` 所在目录找，再从环境变量 `H9_MEDIA` 找。

### 画质

每帧采样数：`draft` 1、`preview` 4、`still` 8、`final` 16，也可以写 1–48 的数字。
优先级：`scene(quality=)` > 环境变量 `H9_3D` > `video.json` 的 `meta.quality3d` > `final`。
抗锯齿、运动模糊（180° 快门）、景深、软阴影都来自这些采样，采样越多越干净。`draft` 也有完整的光影，只是阴影边缘和快速运动粗一些。
没有显卡的机器自动降到 `draft`，并在控制台警告一次。

## 3 · 场景坐标

- 一个字的高度约等于 `size`（1 = 1 个单位）。地面是 y = 0，镜头在 +z 方向，右手坐标。
- 大多数物体控制在 0.2–3 个单位；灯光、阴影、雾的默认值按这个尺度调好。
- `S.W S.H`（像素）、`S.portrait`、`S.d`（秒）、`S.fps`、`S.dark`（深色风格）、`S.transparent`、`S.tokens`（`bg fg accent accent2 muted card`，THREE.Color）。

## 4 · 灯光 `S.rig(名字, 选项)`

不调用时用 `cfg.rig`，再不写就是 `auto`（浅色风格 → `product`，深色风格 → `dark_stage`）。

| 名字 | 样子 | 适合 |
|---|---|---|
| `product` | 与风格同色的无缝纸棚，左上大软箱、长条灯、两侧黑旗 | 产品感、浅色风格 |
| `dark_stage` | 黑棚，两条细长高光，强调色轮廓光，微反光地面 | 深色风格、金属、玻璃 |
| `macro` | 超大软箱 + 浅景深 | 小物件特写 |
| `gallery` | 水泥墙 + 暖射灯 | 雕塑、陈列 |
| `sunset` | 背后低太阳，长影子朝向观众 | 户外、情绪 |
| `noon` | 蓝天硬光 | 明快、户外 |
| `overcast` | 阴天，影子很软 | 冷静、写实 |
| `night_neon` | 两色灯管 + 深色湿沥青，远处虚化的招牌倒映成一条条色带 | 夜景、科技 |

前三个棚的地面在画面边缘等于风格的底色，可以直接和其他拍相接；后五个是满画幅的“地方”，自带天空或墙。

选项会覆盖灯光方案里的同名项：`{ key: { az, el, i, c, size }, dome, amb, bloom, exposure, ground, boxes, addBoxes, page }`。
`az` 方位角（0 = 镜头方向，正 = 右，180 = 背后），`el` 高度角，`i` 强度，`c` 色温（2700–12000）或颜色，`size` 灯的半径角（越大影子越软）。

动画：`S.light.gain`（整体亮度 0–1+）、`S.light.rotate`（度，整个棚绕物体转，高光会在金属上流动）。

### 地面 `S.ground(种类, 选项)`

`sweep` 无缝纸 · `mirror` 抛光 · `wet` 湿沥青带水洼 · `water` 浅水面有波纹 · `matte` 哑光 · `shadow_only` 只有影子 · `none`。
不调用时用灯光方案自带的。选项：`refl` 反射强度、`rough` 反射模糊、`ripple`、`color`（写了就不再等于底色）、`y`。
模糊反射会随距离变软：贴地的部分清楚，高处的部分模糊。

## 5 · 材质 `S.mat.xxx(选项)`

通用选项：`color`（CSS 颜色、THREE.Color 或 `"accent"` 等 token 名）、`rough`、`detail`（花纹大小，1 = 适合 1 个单位大的物体）、`bump`（起伏 0–2）、`three`（直接覆盖 MeshPhysicalMaterial 参数）。

| 材质 | 一句话 |
|---|---|
| `gold` `chrome` `copper` | 抛光金属，反射略有起伏；铜带氧化斑 |
| `brushed_gold` `steel_brushed` | 拉丝，`dir: "x"/"y"/"z"` 选方向 |
| `foil` | 揉皱再抹平的金箔 |
| `ceramic` | 白瓷，釉面高光、细小针孔 |
| `lacquer` | 深红大漆，很深的清漆层 |
| `plastic_gloss` `accent` | 亮面塑料；`accent` 直接取强调色 |
| `rubber` `clay` | 哑光橡胶；带指纹和按压痕迹的黏土 |
| `velvet` `silk` | 丝绒边缘发亮；丝绸有横向高光（双面） |
| `paper` `wood` `concrete` `marble` | 纸纤维；清漆木纹；带气孔水泥；大理石（`vein` 纹理颜色） |
| `pearl` `iridescent` | 珍珠光泽；薄膜彩虹金属 |
| `wax` | 透光的蜡，边缘泛暖（`deep` 内部颜色，`sss` 强度） |
| `neon` | 自发光灯管，`power` 默认 2.6，超过 5 会发白 |
| `glass` | 真正逐光线追踪的玻璃：折射、色散、内部反射 |
| `frosted_glass` `water` `ice` `jelly` | 磨砂；水；带裂纹的冰；半透明果冻 |
| `screen(贴图或颜色, { gain, opacity, transparent })` | 平光画面：照片、屏幕、海报；颜色与原图一致，不受灯光影响 |

玻璃的选项：`color`（厚处的颜色）、`ior`、`disp` 色散、`density` 着色浓度、`thickness`（多厚时达到 `color`）、`rough`、`scatter` 浑浊、`crack`、`wave`、`bounces`。
- 用在 `S.text` 的字上（`G.setMaterial(S.mat.glass())`）自动知道字的形状。
- 压扁、拉长（`scale` 三个方向不一样）照样是玻璃，不用另外处理。
- 会弯的玻璃（果冻、软糖）：`bend: { glsl: "vec3 bend(vec3 p, out mat3 F){ … }", uniforms: { uB: 0.5 } }`（uniform 在 `glsl` 里自己声明，`s3time` 已经有了），要和 `sdf` 一起用（字写 `sdf: c.userData.sdf`）。`bend` 返回静止时的点 `p` 弯到了哪里，`F` 的三列是 `p` 沿 x / y / z 动一点时结果怎么动。折射、影子和 `S.caustics` 都会跟着弯；顶点动得快的时候记得 `S.fast(t0, t1)`。
- 用在别的网格上要说明形状：`sdf: "sphere", r`、`sdf: "box", half: [x,y,z], r`，或一段 GLSL `float s3D(vec3 p){…}`（负 = 内部）。不写也能用，但只追踪两个表面。
- 玻璃看起来像玻璃，靠的是**后面有东西**：放色带、照片或亮灯。空背景里的玻璃只剩边线。
- 地上的光斑：`S.caustics(组, { color, power, gain: (t) => … })`，只对字形玻璃有效。

### 自己写材质 `S.material(three 参数, 钩子)`

光、影、反射、地面遮蔽都保留，只改你要改的部分：

```js
const m = S.material({ color: "accent", roughness: 0.4 }, {
  key: "my-look",                                   // 必填：给这种材质起个名字
  uniforms: { uK: 0 },                              // 之后用 m.userData.s3.uniforms.uK.value 改
  pars: "uniform float uK;",
  color: "diffuseColor.rgb *= 1.0 + 0.3 * s3n(vS3P * 8.0);",
  rough: "roughnessFactor *= 0.8;",
  bump: "return 0.01 * s3fbm(p * 5.0);",            // p 点的高度（世界单位）
  vert: "transformed += normal * uK;",              // 顶点位移（写 vpars 声明顶点用的 uniform）
  post: "totalEmissiveRadiance += vec3(0.0);",
});
```

可用的 GLSL：`vS3P` 物体坐标、`vS3W` 世界坐标、`s3n(p)` 噪声 −1…1、`s3fbm`、`s3ridge`、`s3vor`（最近两点距离）、`s3h3` 哈希、`s3time` 秒、`s3keyD s3keyC` 主灯方向和颜色。
普通的 three 材质（`MeshStandardMaterial` / `MeshPhysicalMaterial`）放进场景也会自动接上同一套光影。

顶点位移（`vert`）会自动带进影子。

### 没有网格的形体 `S.march(glsl, 选项)`

液体、融化、融合、变形：只写一个距离函数，光、影、反射、玻璃折射照常工作。

```js
const drops = Array.from({ length: 6 }, () => new THREE.Vector4());        // xyz = 位置，w = 半径
const body = S.march(`
  float s3D(vec3 p) {                                                      // 到表面的距离，内部为负
    float d = s3letters(p, 0.34, 0.07);                                    // 立体字：厚 0.34、倒角 0.07
    for (int i = 0; i < 6; i++) d = s3smin(d, length(p - drops[i].xyz) - drops[i].w, uK);
    return d;
  }`, { half: [1.3, 1.6, 0.6], words: "水银", size: 1.2, mat: S.mat.chrome(), uniforms: { drops, uK: 0.3 } });
// 每帧改 drops[i].set(…)、body.uniforms.uK.value = …
```

- `half`：包住形体的盒子的半边长，盒子以物体原点为中心，越紧越快；超出盒子的部分会被切平，控制台会提醒是哪一面、在第几秒（故意切平就传 `cut: true`；贴着地面的底面不提醒）。
- `words`：`"字"` → `s3word(vec2 p)`（二维距离，x 居中、底边 y = 0）和 `s3letters(p, 厚, 倒角)`；多组字写 `{ A: "水", B: "银" }` → `s3wordA`、`s3lettersB`。字也要写进 `text=`。
- `mat`：任何材质，包括 `glass water ice jelly`；一个 `march` 用一个新材质。
- `steps`（默认 80）、`relax`（默认 0.9；形状被切碎或有洞时调小到 0.6）。`s3smin(a, b, k)` 是平滑合并，k 越大粘连越长。
- 需要融化效果就让距离加上随高度变化的量（向内侵蚀），不要缩放整个字。

## 6 · 字

```js
const G = S.text("玻璃", { size: 1.2, depth: 0.5, bevel: 0.08, align: "center", maxWidth: 4, lineHeight: 1.12, tracking: 0, pivot: "base", profile: "round" });
G.chars          // 每个字一个 Mesh；字在自己的底部中心旋转（pivot: "center" 改成中心）
G.chars[0].userData   // { ch, i, line, home, center, w, h, sdf }，home = 排好版的位置
G.setMaterial(材质 或 (字, 序号) => 材质)
G.bbox G.width G.height
```

- 倒角沿轮廓等宽，尖角和细笔画不会破面；`bevel` 最大到 `depth / 2`，也不要超过笔画的一半。
- `\n` 换行，`maxWidth` 自动折行，字距按字体的 kerning。
- 其他取法：`S.glyphPoints(字, n, { size, depth, edge, inset })` → `{ pos, dist, n, w, h }` 均匀填满字形的点；`S.glyphSDF(字)` → 距离场贴图和 `at(x, y)`；`S.glyphShapes(字)` → 轮廓多边形，`hole` 标记孔洞。
- 高瘦的海报数字：`S.text("1280", { stretch: 1.6 })` 把字形只在竖直方向拉高，倒角仍然均匀。
- 自己改过的字形：`S.glyphField(字)` 取出距离场，改完 `d`（记得换一个新的 `str`）交给 `S.glyphSolid(场, { depth, bevel, cx, cy })` 变成网格；`S.dataTexture(Float32Array, 宽, 高)` 把每格 4 个数的场变成着色器能平滑读取的贴图。完整例子见 `scripts/h9/fx/fx8_type.py` 的气球字。

## 7 · 物体、群体、画面

| 方法 | 说明 |
|---|---|
| `S.mesh(几何, 材质, { pos, rot, scale, parent, shadow })` | 普通网格 |
| `S.rbox(w, h, d, r)` | 圆角盒 |
| `S.instances(几何, 材质, n)` → `.update((i, o) => { o.pos.set(…); o.rot.set(…); o.scale = 1; o.color = … })` | 几千到几万个相同物体 |
| `S.points(n, { array 或 pos(i, out), color, size, kind, gain, opacity, scale })` | 最多约 50 万个点；`bead` 受光小珠、`glow` 发光叠加、`dust` 柔边 |
| `S.image(名)` `S.video()` `S.picture(贴图或名, w, h, { bend })` | 图片按 cover 裁切，可弯成弧面 |
| `S.label(文字, { at, dx, dy, size, color, anchor, opacity(t) })` | 钉在 3D 点上的清晰页面文字；`at` 可以是坐标、物体或函数 |
| `S.project(点)` → `{ x, y, z, visible }` | 3D → 画面像素 |
| `S.reflections(物体或数组, { size, radius })` | 让它映出周围的真实物体（默认只映出灯箱） |
| `S.volumetric({ density, power, beam, noise, height, from, ambient })` | 空气里的光束，物体会投出影子轴；主灯在侧后方（`az` 120–165）最明显；`beam: false` = 整片雾 |

自己做动画的点：改 `points.geometry.attributes.position.array`，然后 `needsUpdate = true`。

## 8 · 镜头

```js
S.frame(物体或 Box3, { fill, fillH, x, y, el, az, fov, blur });   // fill = 占画面宽度的比例，y = 中心落在 1920 / 1080 高画面里的像素行
S.cam.orbit(18).crane(6).dolly(0.85, { t0: 0, t1: 3, ease: "cubicInOut" });
S.cam.pan([1, 0, 0]); S.cam.zoom(1.2); S.cam.shake(6, { t0: hit, decay: 6 });
S.cam.path([[0, 1, 8], [2, 0.6, 5]], { look: [0, 0.6, 0] });
S.cam.set({ target, dist, az, el, fov, roll }); S.cam.still();
S.lens.blur = 20; S.focus(物体或点或距离);                        // 景深：blur = 失焦处的最大模糊（像素，按 1920 计）
```

竖屏和横屏的默认取景不同；两种画幅请各自构图。没有写镜头时有一个很慢的 7° 弧线。`S.cam.still()` 才是真正静止。

## 9 · 时间与动作

- 画面必须只由时间决定：同一时刻跳转多少次都一样。不要用 `Math.random`、`Date`、累加状态。
- 随机：`const r = S.random(3); r()`。噪声：`S.noise3(x, y, z)`、`S.curl(x, y, z, out)`。
- 缓动：`S.ease.cubicOut(u)`（`linear quad* cubic* quint* expoOut expoIn sine* backOut`）；弹簧：`S.spring(秒, "snap" | "soft" | "bounce" | "heavy" | "wobble")`，从 0 到 1。
- 物理（碰撞、布料、倒球）：先算好再读取。

```js
const at = S.bake({ dt: 1 / 240, duration: 3, init: () => new Float32Array(n * 6), step: (s, dt, t) => { … }, sample: (s) => 只存要用的部分 });
return { update(u, t) { const s = at(t); … } };
```

- 关键瞬间要更干净：`S.boost(t0, t1, 2)` 让这段采样翻倍。
- 快速运动不会出现“一排重影”：引擎每帧量出每个物体在快门时间里走了多远，沿运动方向把每次采样补满一格，网格、`S.instances`、`S.points` 都自动处理，每帧只多几毫秒。
- 引擎看不见的快速运动要说一声：`S.fast(t0, t1)`。包括 `S.march` 内部的运动、着色器里的位移、自写的点着色器、每帧改顶点的网格。这段时间采样提高到 8 / 24 / 48（preview / still / final），时间约为原来的 2–3 倍，只圈住真正快的那一段。
- `S.fast(false)` 关掉自动测量（`update` 里 JS 很重、又没有快速运动时可以省两次计算）。
- 跟风格走的颜色：`S.palette(5)` 给出强调色和它的邻色（明度一致）；`S.hue(颜色, { shift: 30, l: 0.7, c: 0.1 })` 转色相、改明度和彩度。
- 自己新建的贴图、材质、渲染目标用 `S.own(x)` 登记，场景卸载时一起释放，长片子不会越占越多。
- 调色：`S.grade({ exposure, saturation, contrast, vignette, grain, gain })`，`S.bloom(强度, 阈值)`；纯色物体想精确显示某个颜色用 `S.flat("accent")`。

## 10 · 配方

- **落地的重量**：`spring(…, "heavy")` + 触地那一刻 `S.cam.shake(5, { t0: hit, decay: 7 })` + 地面影子自己会收紧。
- **金属扫光**：不要加白条。`S.light.rotate = 40 * S.ease.sineInOut(u)`，灯箱会沿倒角走过去。
- **开灯**：`S.light.gain = 0.05 + 0.95 * S.ease.expoOut((t - hit) / 0.6)`。
- **玻璃广告感**：字 `depth 0.5, bevel 0.08`，背后 3–5 条移动色带，`S.caustics`，`dark_stage` 或 `product`。
- **前中后三层**：离镜头很近的地方放一两个虚焦物体，`S.lens.blur = 24`，焦点在主角。
- **一堆小方块拼成字**：`S.glyphPoints` 给目标位置，`S.instances` 画，出发时间按到字中心的距离错开。

## 11 · 速度（1080×1920，`final` = 16 次采样，参考值）

| 场景 | draft | preview | final |
|---|---|---|---|
| 立体字 + 几个物体 | 约 10 ms | 约 30 ms | 约 85 ms |
| 两个中文玻璃字 + 光斑 | 约 50 ms | 约 200 ms | 0.6–0.95 s |
| 三个铝膜气球，互相映照（`S.reflections`） | 约 45 ms | 约 70 ms | 约 0.15 s |
| 融合液体字（`S.march`，金属） | 约 25 ms | 约 85 ms | 约 0.26 s |
| 30 万个点，每帧重算位置 | 约 90 ms | 约 350 ms | 约 1.5 s |

第一次绘制一种材质会多花 0.1–1 秒编译。预算：一帧不超过 1.2 秒。
费时的东西：玻璃占满画面、`update` 里很重的 JS（每帧要算“采样数 + 1”次，能提前算的提前算）、超过 100 万个三角形。

## 12 · 容易踩的坑

- `update` 会被乱序调用，而且一帧调用多次：每次都从 `t` 算出全部状态，不要依赖上一次。
- 位置写成 `c.userData.home.x + 偏移`，不要 `+=`。
- 全黑或全白的背景里金属和玻璃没有东西可映：换灯光，或用 `addBoxes` 加灯箱。
- 自己写的着色器里，负数的 `pow`、`sqrt`、除以 0 会得到无效值。引擎会用旁边的像素补上，不会再扩散成一大块黑，但那里的画面还是错的：先 `max(x, 0.0)` 或 `clamp`。
- `S.text` 默认立在地面上。要悬空就抬高整个组，影子会自然变软。
- 半透明平面（`screen` + `transparent`）不投影子，也不进玻璃的折射。
- 物体进出画面很远时，阴影范围会变大变糊：用 `S._shadowBox = new THREE.Box3(…)` 限定主要区域。
- 透明输出时没有天空和墙，地面只剩影子；玻璃是真透明的，叠上去的画面会透出来（不会被折弯，因为导出时还看不到它），高光、边缘和光斑保留。
- 全片同时只保留相邻两拍的 3D 数据，拍数多少不影响内存；不要自己 `new WebGLRenderer`。
