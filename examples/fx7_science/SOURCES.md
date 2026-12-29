# fx7_science 示例 · 画面上每个事实的出处

《把科学关系画对》六拍，每拍一个科普图解效果，内容都是教科书级的事实；给出处的网页都打开核对过（2026-11-30、2026-12-27），其余的在下面写出计算过程，可以自己重算。

字幕时间：这条片没有配音，`python3 examples/fx7_science/make_timing.py` 按每秒 5.6 字排出 `assets/audio/words.json`。

| # | 效果 | 画面上的事实 | 出处 / 计算 |
|---|---|---|---|
| 1 | `sequence_lanes` | 打开网页前：浏览器向 DNS 查域名拿到 IP（1 次往返）；和服务器三次握手 SYN → SYN+ACK → ACK（第三个报文可以带上请求），服务器回网页；一共 3 次往返 | 三次握手：RFC 9293 §3.5 https://www.rfc-editor.org/rfc/rfc9293 （「The "three-way handshake" is the procedure used to establish a connection」）。往返数 = 画面上的回复条数 3，由效果自己数 |
| 2 | `loop_flow` | 辗转相除求 48 和 18 的最大公约数：48 mod 18 = 12，18 mod 12 = 6，12 mod 6 = 0，三轮后除尽，答案 6 | 算法：https://en.wikipedia.org/wiki/Euclidean_algorithm 。计算：48 = 2×18 + 12；18 = 1×12 + 6；12 = 2×6 + 0 → gcd = 6（可用 `python3 -c "import math; print(math.gcd(48, 18))"` 复核） |
| 3 | `gravity_lens` | 贴着太阳边缘的星光被弯折 1.75 角秒，1919 年 5 月 29 日日全食时由爱丁顿等人观测 | https://en.wikipedia.org/wiki/Tests_of_general_relativity （「1.75 arcseconds for light that grazes the Sun」；「the total solar eclipse of May 29, 1919」）。计算：α = 4GM/(c²R) = 4 × 6.674e-11 × 1.989e30 / ((2.998e8)² × 6.957e8) = 8.49e-6 rad = 1.75″ |
| 4 | `wave_interference` | 路程差是整数个波长处加强、差半个波长处抵消；两波源相距 3.5 个波长时，满足 \|m\| × λ < 3.5λ 的整数 m 有 −3…3，共 7 条加强线 | 条件：https://en.wikipedia.org/wiki/Wave_interference （constructive when the phase difference is an even multiple of π，destructive when odd）。条数由效果按 2 × ⌈3.5⌉ − 1 = 7 算出 |
| 5 | `paper_puppet` | 回形针被磁铁磁化后，吸力 ∝ 1/距离⁷，距离减半吸力 × 2⁷ = 128 | 偶极场 B ∝ 1/r³：https://en.wikipedia.org/wiki/Magnetic_dipole （场公式 B = μ₀/4π · [3r(m·r)/r⁵ − m/r³]）。推导（远场近似）：软铁被磁化 m ∝ B ∝ 1/x³，受力 F ∝ m·dB/dx ∝ (1/x³)(1/x⁴) = 1/x⁷；x 减半 → F × 2⁷ = 128。贴得很近时偶极近似不成立 |
| 6 | `voxel_resolve` | 方块拼的球占外接立方体的比例：81/5³ = 64.8% → 552/10³ = 55.2% → 4,224/20³ = 52.8% → 精确值 π/6 ≈ 52.36% | 球体积 4πr³/3：https://en.wikipedia.org/wiki/Sphere ；立方体 (2r)³ = 8r³ → 比例 π/6。体素数由效果在构建时逐格数出（格子中心在球内算一个） |

图上的几何都按这些关系算：时序图的顺序和往返数、指针的匀速与轮数、透镜方程 β = θ − θE²/θ 下网格与光环的位置、干涉图样的真实叠加与双曲线 \|r₁ − r₂\| = mλ、回形针按 1/x⁷ 吸力的模拟、体素填充比例（映射写在各自的配方卡里）。
