# 实验 H 搜索与核查日志

日期：2026-12-08。原则：先复用 A–G 数据；只在 Task 2 出现可辨别特征后做定向工具核查；不扫描新曲库；不联系第三方；不推送。

## 复用与复核

1. 读取 `experiments/A/README.md`、`experiments/B/experiment_B_report.md`、`experiments/C/experiment_C_report.md`、`experiments/F/REPORT_F.md`、`experiments/G/REPORT_G.md`、`experiments/G/structure.py`、`experiments/G/templates.py`。
2. 读取 `results/inferred_notes.json`（399）、`results/strong_inferred_notes.json`（153）、`results/expB/independent_notes_nnls.json`（264）、`results/expB/independent_notes_salience.json`（245）、`results/expG/structure_summary.json`、`results/expG/template_screen.json`、`results/expG/mma_v16_timing.json`。
3. 确认旧 `pat_fit.npz` 的 `activation` 为 53×907、20 ms 帧；旧分析使用 11.025 kHz/4096 点 STFT（372 ms 窗），这是后文时间修正的根源。
4. 未重新扫描 Lakh MIDI；未重复 A–G 的音色/渲染拟合；未继续 Renderer 考古。

## 时间网格复核

1. 对 48 kHz 目标做 21 ms 谱通量，检测到 0.499、0.997、1.497、2.0、2.5、2.75、3.0、3.5… 的攻击。
2. 发现旧 153 强音头相对 0.25 s 网格中位滞后 75 ms；用 0.08 s 偏移后“误差”21 ms，说明旧偏移是 NNLS 峰值滞后。
3. 用 0.25 s 网格扫描（偏移 0、+62.5、+125 ms）：偏移 0 的差分谱新能量中位 0.62，+62.5 ms 中位 0.19，+125 ms 中位 0.03。支持直八分/四分网格，不支持 16 分反拍。
4. 检查 0.875/0.917/0.997/7.0 s：0.917 为 85 ms 高分辨率差分谱的弱泄漏，真实攻击在 1.0；7.0 s 有弱重击（F5 差分 0.67），低于通量阈值，记为边界。

## 高分辨率转录

1. 从 `eawpats/acpiano.pat` 读 10 个样本，按旧规则重采样到 48 kHz，构建 53 个音高模板（65–3500 Hz，权重指数 0.55，列归一化）。
2. 对 18.09 s 音频逐帧 NNLS（4096 点/85 ms 窗，hop 128）。中位残差 0.31。
3. 攻击同步双谱拟合：raw + diff，drop-one，泄漏过滤。得到 42 攻击、179 事件、143 个置信度 ≥0.5。
4. 另做 64 个 0.25 s 网格点的发声层，保存 `sonority_grid.json`。

## 工具核查

### MMA

1. 旧工作区 `work/mma_g` 只有 swing/mellowjazz/piano/jazz 四个样式，且 v16.06 tarball 下载被截断；不完整。
2. 通过 GitHub API 列出 `infojunkie/mma` v16.06 的 111 个 stdlib 样式，定向取 9 个候选：evansish、bossanova、modernjazz、nitejazz、jazzcombo、jazz-54、pianoballad、slowjazz、folkyjazz；详细核查 6 个，另 3 个只做快速序列检查，未发现更密集的直拍型。
3. 实际读取样式文本，记录 Chord-Piano/Chord 序列、Voicing、PUSH0 默认值（见 `results/expH/tool_checks.json` 和 `EVIDENCE.md`）。
4. 结果：evansish 约 3 攻击/小节且 swing；bossanova 为固定两小节型；modernjazz/pianoballad/jazzcombo/slowjazz 稀疏。没有样式复现目标的每拍密集 + 逐小节变化 + 直八分。
5. 未运行 MMA 生成音频：样式事件规则已足以排除这些默认样式；避免无目的拟合。

### ChordPulse

1. 复用旧实验保存的 191 个样式块；读取 block_188/190/333/350/376 的 `stepsPerBar`、默认 BPM、钢琴 type=3/prog=0 的 `<arp>` 触发位置。
2. 计算与目标 8 小节（16 分位置）的最佳循环 Jaccard：Bossa 0.551，Steady Beat 0.656（全八分密度假象），Quarter Rock 0.583，Swing - 2 Feel 0.207，Simple Way 0.158。
3. 检查会话 block_118：D–G–C–A、140 BPM、rootlessVoicing=true、autoBass=true；确认功能存在，但不是目标的 D–G–C–C / 120 BPM。
4. 未重新运行 ChordPulse（Windows 安装包，未在此环境运行）；未做无根据的模板枚举。

### 其他

1. Band-in-a-Box、iReal Pro：无可用样式源码/默认输出，未做事件比对；不列为候选。
2. 未重复 A–G 的 SolMiRe/TiMidity 服务调查、Renderer 考古、广告传播史或大型曲库扫描；本轮只做可验证的样式/事件规则比对。
3. 未搜索新的 MIDI 曲库、音频库或广告传播记录；未联系任何第三方；未绕过访问限制。
3. 未推送 GitHub、未修改维基、未发布群消息。

## 停止理由

- 目标为通用的 8 小节 C 大调 ii–V–I 爵士钢琴伴奏；直八分量化、rootless、低音接近音均可由多种工具或人工 MIDI 产生。
- 可验证的 MMA/ChordPulse 默认样式均无唯一匹配；专有工具无法核对源码/默认输出。
- MP3 不含 MIDI 元数据、力度、note-off；继续枚举软件不会提高识别率。按用户停止条件结束。
