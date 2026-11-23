# AGENTS.md — 给 Codex / Cursor / WorkBuddy / 任何编码智能体

你在一个 **视频生成技能仓库** 里。用户给你文案或录音，你产出 mp4。

1. 先读 `SKILL.md`（入口），需要细节时再读 `references/` 和 `docs/effects.md`。
2. 最快路径：`python3 scripts/hat9.py quick "文案" --aspect 9:16` —— 自动分镜、配音、渲染。
3. 精修路径：`python3 scripts/hat9.py plan "文案" --out work/` 生成 `work/video.json`，逐句改 beat（换效果、写 `"@关键词"` 对时、加 `marks` 指哪说哪），再 `python3 scripts/hat9.py render work/video.json --aspect 16:9`。
4. 渲染前必须 `npx --yes hyperframes@0.8.191 check` 无 error；渲染后抽帧看一眼再交付。
5. 讲流程 / 「N 步」的稿子：`meta.nav` 开步骤导航，每个 beat 写 `step`；画面先从 `card_wall` `tilt_board` `time_budget` `run_clock` `doc_edit` `wave_align` `qc_sheet` `pair_check` 里挑（见 `references/nav.md` 和各自的配方卡），挑不出再用全屏大字。
6. 前 3 秒先从钩子里挑（`versus_slam` `myth_bust` `tiny_vs_giant` `price_tag_flip` `blank_fill` `receipt_zoom`）；有录音、这句没有数据，用跟口播的字（`word_ride` `karaoke_fill` `stack_slam` `split_flap` `emphasis_cam` `echo_words`），不要再上全屏大字；相关的两拍之间用内容转场（`through_glyph` `chart_morph` `grid_flip` `object_wipe` `slice_shuffle` `page_peel` `liquid_mask` `focus_pull`）；暗场效果（`spotlight_stage`）和镜头空间那组重镜头效果不要连着两拍用。
7. 不要：调用付费生图 / 视频接口（先问用户）、用别人的 AI 图和视频、打包非 OFL/Apache 字体、把 GSAP 源码放进仓库。
8. 有录音就写进 `meta.voice` 再构建，画面会自动按录音逐字对时；不要手动挪 `t` 去凑声音，不要把录音铺到已渲染的画面上，也不要在剪辑软件里变速。构建报「录音和画面对不上」时按它给的命令补逐字时间（`pip install faster-whisper` 或 `scripts/align.py`）。
9. 环境有问题先跑 `python3 scripts/hat9.py doctor`。
