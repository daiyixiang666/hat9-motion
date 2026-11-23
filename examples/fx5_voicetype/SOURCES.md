# fx5 voice_type 示例 · 出处

《三千二百亿的游戏账本》用的是 `examples/pixel` 那条片子的配音和逐字时间（`assets/audio/` 里的 `voice.mp3`、`words.json`、`words.align.json` 和构建时量出的 `voice.sync-words.json` 都是从 `examples/pixel/assets/audio/` 原样复制的，没有重新配音）。六个效果各跟读其中一句，画面上的字就是这一句真实说出来的话；口播里的中文数字显示成阿拉伯数字（三千二百五十七亿 → 3257亿，六亿七千四百万 → 6.74亿）。

| # | 拍 · 效果 | 画面上的事实 | 出处 |
|---|---|---|---|
| 1 | `word_ride` | 2024 年中国游戏市场实际销售收入 3257 亿元，再创新高 | 《2024年中国游戏产业报告》· 中国音数协游戏工委（`examples/pixel/video.json` 第 1 拍：3257.83 亿元） |
| 2 | `emphasis_cam` | 其中 2600 多亿是国产（自研）游戏在国内的收入 | 同上（`examples/pixel` 第 2 拍：自研游戏国内实际销售收入 2607.36 亿元） |
| 3 | `split_flap` | 自研游戏 · 海外 · 实际销售收入 185.57 亿美元（翻牌显示报告原值，停在口播说「一百八十五亿美元」的那一刻） | 同上（`examples/pixel` 第 3 拍：185.57 亿美元） |
| 4 | `karaoke_fill` | 玩家 6.74 亿 | 同上（`examples/pixel` 第 4 拍：6.74 亿人） |
| 5 | `stack_slam` | 这一年涨得最快的是小程序游戏，翻了一倍 | 同上（`examples/pixel` 第 6 拍：小程序游戏收入增速 99.18%） |
| 6 | `echo_words` | 「大作负责名气，小游戏负责现金流。」 | 原片的结论句（观点，不是数据） |

逐字落点误差：`fx5_voicetype_sync.json`（构建目录里）记下每个词的落定时间，和 `voice.sync-words.json` 里这个词的开口时间比较。
