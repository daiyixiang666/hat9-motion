# fx7_measures 示例 · 画面上每个数字的出处

《用真实数字量一量》七拍，每拍一个度量效果，数字都是公开的官方统计、公司财报或行业数据，下面写明出处（2026-11-29 打开核对过）。

字幕时间：这条片没有配音，`python3 examples/fx7_measures/make_timing.py` 按每秒 5.6 字排出 `assets/audio/words.json`。

| # | 效果 | 画面上的事实 | 出处 |
|---|---|---|---|
| 1 | `cut_line` | 2023 年全国居民人均可支配收入 39,218 元；上海 84,834、浙江 63,830、广东 49,327、山东 39,890 元（过线），河南 29,933、甘肃 25,011 元（不过线） | 全国：国家统计局《2023 年国民经济和社会发展统计公报》https://www.stats.gov.cn/xxgk/sjfb/tjgb2020/202402/t20240229_1947923.html （「全国居民人均可支配收入39218元」）；各省：见第 2 行 |
| 2 | `hex_cartogram` | 31 个省份 2023 年居民人均可支配收入（上海 84,834 · 北京 81,752 · 浙江 63,830 · 江苏 52,674 · 天津 51,271 · 广东 49,327 · 福建 45,426 · 山东 39,890 · 内蒙古 38,130 · 辽宁 37,992 · 重庆 37,595 · 湖南 35,895 · 湖北 35,146 · 安徽 34,893 · 江西 34,242 · 海南 33,192 · 河北 32,903 · 四川 32,514 · 陕西 32,128 · 宁夏 31,604 · 山西 30,924 · 河南 29,933 · 吉林 29,797 · 黑龙江 29,694 · 广西 29,514 · 西藏 28,983 · 新疆 28,947 · 青海 28,587 · 云南 28,421 · 贵州 27,098 · 甘肃 25,011 元） | 各省 2023 年统计公报汇总表：https://en.wikipedia.org/wiki/List_of_Chinese_administrative_divisions_by_disposable_income_per_capita ；上海、北京、浙江另见第一财经 https://www.yicai.com/news/101964170.html ，福建、山东、内蒙古另见央广网 https://news.cnr.cn/native/gd/20240121/t20240121_526565124.shtml 。其余 25 个省的数值只核对了这一张汇总表 |
| 3 | `cluster_zoom` | 2023 年 GDP 过万亿元的城市 26 座：北京、上海、天津、重庆、苏州、南京、无锡、南通、常州、广州、深圳、佛山、东莞、济南、青岛、烟台、杭州、宁波、福州、泉州、成都、武汉、长沙、郑州、合肥、西安；其中长三角（上海、苏州、南京、无锡、南通、常州、杭州、宁波、合肥）9 座 | 数量：人民网 https://en.people.cn/n3/2024/0126/c90000-20127191.html （「taking the total number of such cities to 26」）；名单：中华网 https://news.china.com/socialgd/10000169/20240122/46108732.html 。城市坐标是各市中心的大致经纬度；底图是仓库自带的 `scripts/h9/fx/data/china-provinces-ne.topo.json`（Natural Earth，公有领域） |
| 4 | `arc_progress` | 2024 年新能源车占新车总销量 40.9% | 中国汽车工业协会数据，人民网报道 https://en.people.cn/n3/2025/0114/c90000-20265719.html （「accounting for 40.9 percent of total new car sales」） |
| 5 | `phase_disc` | 英伟达 2025 财年总收入 1,305 亿美元（130,497 百万），数据中心收入 1,152 亿美元，占 88.3% | 英伟达 2025 财年第四季度及全年财报新闻稿 https://nvidianews.nvidia.com/news/nvidia-announces-financial-results-for-fourth-quarter-and-fiscal-2025 （总收入 $130.5B；数据中心「Full-year revenue rose 142% to a record $115.2 billion」）；115.2 / 130.5 = 88.3% |
| 6 | `signal_trace` | 2025 年 1 月 27 日英伟达成交量 818,830,900 股（8.19 亿股），前一交易日 1 月 24 日 234,657,600 股（2.35 亿股），约 3.5 倍 | StatMuse 日线数据表 https://www.statmuse.com/money/ask/nvda-stock-price-february-2024-to-february-2025 （1 月 27 日、1 月 24 日两行）。这是数据表，不是新闻报道；「平时」用的是前一个交易日，不是均值 |
| 7 | `voronoi_split` | 2024 年中国大陆智能手机出货份额：vivo 17%、华为 16%、苹果 15%、OPPO 15%、荣耀 15%、其他 22%（小米在「其他」里） | Canalys 2024 年第四季度及全年中国智能手机市场报告，转载于 https://www.communicationstoday.co.in/?p=332320 （Canalys 官网页面打不开，这是行业媒体全文转载；vivo、华为两项另见 https://technode.com/2025/01/16/2024-smartphone-shipments-in-china-reach-285-million-units-vivo-leads-the-market/ ） |

图上的比例都按这些数字画：斩杀线的横档高度、波形高度、日弧角度、月相亮面面积、气泡面积、六边形颜色和数值条高度、势力范围的面积，都由上表的数值算出来（映射写在各自的配方卡里）。
