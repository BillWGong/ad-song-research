<!-- 公开复现副本：本文件为 2026-12-06 实验报告的原文整理，仅移除本机路径与代理地址。 -->

实验 B：底层采样同源性鉴定
================================================================================
日期：2026-12-06（Asia/Shanghai）
对象：穿山甲广告素材音频 audio_material.mp3（48 kHz / 立体声 / 128 kbps / 18.084 s）
目的：在不预设 EAWPATS 对错的前提下，分别检验
      H1 EAWPATS 音色假说
      H2 TiMidity++ 引擎假说
      H3 完整渲染管线假说
并缩小“原始制作工具 / MIDI 来源”的搜索范围。

================================================================================
0. 结论摘要
================================================================================
1) 在 48 kHz 原始文件上，EAWPATS 的 acpiano 采样音色是已测候选中唯一稳定吻合的：
   - 6/6 个音符事件的谐波包络（H2–H12，dB re H1）误差最小；
   - 用“实验 A 的 acpiano 模板 NNLS 转录”和“无模板谐波梳 NNLS 独立转录”两套 MIDI
     分别重建，acpiano 都是 6/6 第一；
   - 阳性/阴性对照：把已知音色的整曲渲染经 MP3 128k、44.1k 重采样、混响退化后，
     acpiano 与 britepno 的识别均为 8/8 正确；正确音色误差 0.5–2.3 dB，
     错误音色 8.5–14.7 dB。
   因此，“目标使用的是 EAWPATS acpiano 这一采样族”得到中等偏强的支持。
   但这不等于字节级证明，也不能排除未测音色库中存在更近的采样。

2) “完整管线 = 单声道 GUS acpiano + TiMidity++ Freeverb”未被证实：
   - 目标 side/mid = 0.0894，左右声道相干性 0.944–0.973；
     TiMidity Freeverb G,32 的 side/mid = 0.0769、相干性 0.981–0.985；
     Freeverb G,96 的 side/mid = 0.204、相干性 0.870–0.892。
   - 更关键的是尾音：目标 mid/side 衰减斜率 = -2.70 / -2.32 log10/s，
     两者几乎同速衰减；而 Freeverb 的 side 明显比 mid 衰减慢
     （G,32：-1.48 / -0.87），呈现典型的混响尾。
   - 这说明目标的立体声宽度不像“长混响尾”，更可能来自立体声采样（如 SF2 变体）、
     短时立体声装饰（Haas/chorus）或广告系统的后处理。
   因此 H3 只能判定为“部分特征相容，但精确管线不成立”。

3) 黑八的“EAWPats 方向”在 48 kHz 原始文件上得到支持；
   但“TiMidity 管线”应降级为假说，“慢衰减”在本轮干净尾段测量中不成立
   （目标尾段甚至比 acpiano dry 衰减更快；不过尾段可能被淡出处理，不能反过来证明采样衰减）。
   黑八“44.1 kHz 假立体母带”描述的是 2025 年网易云再上传，不是本文件——这一条继续成立。

4) 本轮没有找到任何作者、作曲者或原始 MIDI 身份证据；没有联系作者/公司/社区；
   没有绕过任何登录、验证码或访问控制。

================================================================================
1. 对象与取证元数据
================================================================================
URL:
  https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/static/audio_material.mp3

HEAD 复核（2026-12-06，经 HTTP 代理（地址已移除））:
  HTTP/2 200
  content-type: audio/mpeg
  content-length: 289965
  etag: "c6289c44f81267ac6a5b0b99053c61ed"   （即 MD5）
  last-modified: Mon, 08 Aug 2022 11:33:55 GMT
  x-tos-response-time: Fri, 27 Nov 2026 10:10:07 GMT（CDN 缓存最近回源时间）
  x-bdcdn-cache-status: TCP_HIT

本地文件（2026-12-05 22:10 取得，本轮未重新下载）:
  MD5    c6289c44f81267ac6a5b0b99053c61ed
  SHA256 44c139d9ccd6096ce729ebee8109d57d40c00aef5beea6fe62796ad12008177e
  289,965 bytes

已知音频属性（实验 A，本轮沿用）:
  48 kHz、双声道、128 kbps、18.084 s
  ID3 TSSE = Lavf55.10.100；尾部 LAME3.98.2
  独奏钢琴；2.000/4.011/6.000 s 低频谱自相关 → 每小节 2 s、120 BPM；8 小节 = 16 s
  左右声道相关 0.984025；side/mid = 0.0898（本轮重算 0.0894）

注意：
  “Lavf55.10.100”只把 FFmpeg 编码器构建窗口限定在 2013-06-24/25，
  不等于作品制作时间；本轮不重复该结论。

================================================================================
2. 实验设计
================================================================================
2.1 事件选择（秒；事件时间来自实验 A 的转录，并由独立方法复核）
  探索集（前半）:
    F4_6.82   pitch 65  t=6.824
    E5_6.31   pitch 76  t=6.306
    B4_4.81   pitch 71  t=4.810
  独立验证集（后半，未参与任何参数选择）:
    B4_9.56   pitch 71  t=9.560
    B4_12.81  pitch 71  t=12.811
    C5_14.81  pitch 72  t=14.810

  0–8 s 与 8–16 s 不是简单重复：lag=0 时 NCC=0.2231。
  因此后半段是音乐上独立的验证材料，不是同一段的复制。

2.2 交叉确认
  - 黑八频谱图标注：B4 @ 12.78 s、F4 @ 6.78 s。
  - 实验 A 的 acpiano 模板 NNLS：B4 12.811、F4 6.824。
  - 本轮无模板谐波梳 NNLS：B4 12.73、F4 6.74。
  - 本轮无模板谐波和显著度：B4 12.82、F4 6.82。
  四种来源在 ±40 ms 内一致。这是本轮选择这两个事件的主要依据。

2.3 音色库
  data_external/eawpats/eawpats.zip
    SHA256 19087fa4a40e25ec39a09cffcc9f775fc22d88bc971a7a9831e075cdae2ee1e3
    32,032,699 bytes；348 个 .pat
  实际参与渲染的 5 个钢琴类 patch：
    acpiano.pat  SHA256 a3702d1febc474106babc76e3b498240b34ae2c815755de0843caa46d36552d0
    britepno.pat SHA256 f5e0172e9d56c1cc787a8d4d20f16bc97a7808de63804c1c07a77a4e1af4a043
    epiano1.pat  SHA256 6cc159965b284f9588578e91ab7d2c6b24a62ffa4e957fdadbb016d3c376856d
    epiano2.pat  SHA256 19474465ea8f1b8621c2d1aa4d0d59ab492c76780ca0e1a55a953bfbf381d1ad
    synpiano.pat SHA256 48054fc0630265d206a8c1890c02fbdd00d881c831dc17d939f0b2e57aa0f9a3

2.4 渲染矩阵
  引擎：TiMidity++ 2.15.0；WildMIDI 0.5.1
  模式：
    tim_dry    TiMidity，-EFreverb=d
    tim_rev32  TiMidity，-EFreverb=G,32
    tim_rev96  TiMidity，-EFreverb=G,96
    tim_lin    TiMidity，-EFreverb=G,32 -EFresamp=l（仅 acpiano）
    wm_dry     WildMIDI，无混响
    wm_rev     WildMIDI，-b
  力度：v90（固定 90）；vmap（按实验 A 音符幅度映射 40–105）
  输出：48 kHz、16-bit、立体声
  完整渲染：5 patch × 6 模式 × 2 力度（部分组合不存在）
  单音渲染：pitch 65/71/72/76，力度 60/75/90/105
  长音渲染：pitch 45/57/69/71/81，3.3 s，用于循环特征
  tail/reverb 扫描：acpiano，Freeverb G,8…72

2.5 指标
  - 事件级谐波包络：H1–H16 的窄带幅度，稳定窗 0.12–0.45 s，dB re H1；
    主判据为 H2–H12 的 RMSE。
  - 起音瞬态：H1–H4 在 -0.01–0.15 s 的归一化包络相关。
  - 谐波相位：φ_k − k·φ_1（对时移不敏感）的圆平均相干。
  - 局部波形：80–3500 Hz 带通后 0–0.33 s 的滑窗 NCC（±31 ms）。
  - 循环特征：H1–H4 包络 0.2–0.9 s 去趋势后的调制谱峰（4–90 Hz）。
  - 各阶谐波衰减：H1–H6 在 0.12–0.80 s 的 log10 幅度斜率。
  - 全局：4 个频段能量、频谱质心、side/mid、左右声道相干性、尾段 mid/side 斜率。

2.6 对照
  阳性/阴性对照使用“已知音色的整曲渲染”作为源，经过：
    D1：48 kHz → MP3 128k → 48 kHz
    D2：48 kHz → 44.1 kHz → MP3 128k → 48 kHz
  再用与目标完全相同的事件特征和最近邻规则识别源音色。
  5 patch × 4 模式 × 2 采样率 = 40 个退化对照。
  另做 3 个关键校准：
    - MP3/重采样本身对谐波包络的改变量；
    - 同一 patch 不同条件之间的离散度；
    - 起音包络的引擎/音色校准。

================================================================================
3. 结果
================================================================================
3.1 音色库取证
  acpiano.pat：10 个采样层；采样率 44,743 / 44,100 / 43,851 Hz；
    loop 长度 0.0127–0.1945 s；根音 32.70–2092.80 Hz。
  britepno.pat：12 个采样层；全部 44,100 Hz；
    loop 长度 0.0085–0.1212 s；根音 82.40–2636.76 Hz。
  epiano1 / epiano2 / synpiano：电钢琴/合成钢琴，采样率 25,000–35,725 Hz，
    在本次渲染中对力度/混响几乎不响应，属于不同音色族。
  跨 patch 完全相同的采样块：0 个。
    → acpiano 与 britepno 不是同一套采样的简单改名；二者是独立采样库。

3.2 独立转录
  无模板谐波梳 NNLS：264 个音符事件；中位相对残差 0.626。
  无模板谐波和显著度：245 个事件。
  与实验 A 的 153 个强音符直接逐音匹配率不高（NNLS 13.3%、显著度 30.6%），
  原因是峰值阈值/时间网格不同，而不是同一套音符的简单复制。
  但六个目标事件在两个独立方法中都被检出；B4/F4 还与黑八标注一致。

  社区 MIDI：没有找到可下载的 MIDI 文件；目前只有
    - 拂晓_Music 的五线谱 JPG（2026，8 小节，4/4，♩=116）
    - 拂晓_Music 的手写简谱 JPG（1=C，4/4，♩=112）
    - 黑八的频谱对比图 JPG（B4 @12.78 s、F4 @6.78 s）
  本轮没有把图片谱机器转成 MIDI；因此“社区 MIDI”这一项只能算部分满足，
  不能声称使用了社区 MIDI 文件。

3.3 事件级谐波包络（H2–H12，dB re H1；每 patch 取全部渲染条件最优）
  实验 A 的 MIDI：
    事件        acpiano  britepno  其他三族
    F4_6.82      4.82     6.78      33.56
    E5_6.31      2.42     9.39      42.23
    B4_4.81      4.01    11.06      36.52
    B4_9.56      2.91    10.41      46.82
    B4_12.81     2.98    10.78      48.91
    C5_14.81     4.37     8.67      50.85
  独立转录重建的 MIDI：
    F4_6.82      4.61     8.25      33.56
    E5_6.31      6.04    13.21      42.23
    B4_4.81      7.21     9.59      36.52
    B4_9.56      7.73    15.74      46.82
    B4_12.81     6.43    23.05      48.91
    C5_14.81     9.30    16.54      50.85

  谐波范围稳健性（acpiano vs britepno，H2–6 / H2–8 / H2–12 / H2–16）：
    F4   1.13/5.52/4.82/4.24   vs 4.48/4.45/6.78/9.00
    E5   1.77/1.74/2.42/2.13   vs 6.77/6.55/9.00/9.00
    B4_4.81  3.76/3.83/4.01/3.99 vs 4.41/4.02/9.00/9.00
    B4_9.56  3.52/3.04/2.91/2.91 vs 5.67/5.95/9.00/9.00
    B4_12.81 2.21/2.46/2.98/2.71 vs 5.04/5.26/9.00/9.00
    C5   2.47/2.94/4.37/4.20   vs 5.43/5.68/8.67/8.58
  → 在全部 6 事件、全部 4 个谐波范围上，acpiano 都优于 britepno。
     9.00 是“该谐波缺失”的上限值，不是真实误差。

  平均排名（1=最好；实验 A 的 MIDI）：
    profile  acpiano 1.00 / britepno 2.00
    attack   acpiano 1.33 / britepno 1.67
    decay    acpiano 1.83 / britepno 2.17
    phase    acpiano 2.17 / britepno 1.33
    wave     acpiano 1.00 / britepno 2.00
  独立转录 MIDI：
    profile  acpiano 1.00 / britepno 2.00
    attack   acpiano 1.83 / britepno 2.17
    decay    acpiano 3.17 / britepno 2.33
    phase    acpiano 2.17 / britepno 1.83
    wave     acpiano 1.00 / britepno 2.00

  解释：
  - 谐波包络与局部波形一致、且对转录方法稳健地指向 acpiano。
  - 相位指标在两套 MIDI 中都偏向 britepno；衰减指标在独立 MIDI 中偏向 britepno。
    这两项是反向证据，说明“acpiano”不是全指标一致的结论。
  - 相位与衰减都强烈受伴奏重叠、loop 相位、混响和窗口影响，不能单独定案。

3.4 起音瞬态与引擎校准
  目标对候选的平均起音相关：
    acpiano tim_dry   0.579
    acpiano tim_rev32 0.561
    acpiano tim_rev96 0.422
    acpiano wm_dry    0.044
    acpiano wm_rev    0.045
    britepno tim_dry  0.386
    britepno wm_dry   0.237

  校准（把已知音色的 MP3 退化渲染当作“目标”）：
    源 acpiano → vs acpiano tim_dry 1.000；vs acpiano wm_dry -0.045；
                  vs britepno tim_dry 0.509
    源 britepno → vs britepno tim_dry 0.998；vs acpiano tim_dry 0.521
  → 起音包络能清楚区分引擎（TiMidity vs WildMIDI 相关≈0），
    但不能单独区分 acpiano 与 britepno（交叉相关≈0.5）。
    目标 0.58/0.04 的格局支持“TiMidity 风格”，不足以单独证明 acpiano。

3.5 循环特征（负结果）
  长音渲染中，H1–H4 包络的调制谱峰都在 2.18 Hz 左右，
  没有出现在 patch 的 loop 频率（5.1–65.4 Hz）。
  目标六个事件的调制峰在 4.26 Hz / 5.68 Hz，对应音符/拍子速率，而不是 loop 频率。
  → 在这些 GUS patch 的渲染里，loop 周期被交叉淡化/包络掩盖，
    本方法无法用“循环周期”做采样同源鉴定。
    这是本轮明确的阴性结果，不能用它支持或反对 EAWPATS。

3.6 各阶谐波衰减
  事件窗 0.12–0.80 s 内的目标衰减斜率极不稳定：
    F4  [-0.03,-1.61,-0.44,-0.37,-0.57,-0.30]
    E5  [-1.15,-1.76,-1.91,-1.79,-0.19,-0.20]
    B4_4.81  [0.30,0.31,-0.17,1.17,0.72,-1.96]
    B4_9.56  [0.55,-0.04,-0.42,-0.46,0.40,0.02]
    B4_12.81 [0.38,0.28,-0.38,1.13,0.35,0.48]
    C5  [-1.57,-0.13,1.20,-1.65,-1.02,0.16]
  原因是窗口内有新的音符起音和重叠，衰减被编曲而非采样包络支配。
  因此实验 A 的“目标衰减远慢于 acpiano”在这类窗口里不可复现。

  干净尾段（16.1–17.8 s，无新起音）的整曲 RMS 斜率（log10/s）：
    目标                 -2.703
    acpiano tim_dry      -2.096
    acpiano tim_rev32    -1.481
    acpiano tim_rev96    -1.156
    acpiano tim_dry+pedal -0.489
    britepno tim_dry     -2.491
    britepno tim_rev32   -1.472
  → 目标尾段衰减比 acpiano dry 更快，而不是更慢；
    但它可能是广告/文件末尾的淡出（17.8 s 已接近 1e-5），
    所以既不能支持“慢衰减”，也不能用来反证采样衰减。
    “慢衰减”应从已确认结论中移除，至少降级为“未复现”。

3.7 阳性/阴性对照
  40 个退化对照（5 patch × 4 模式 × 2 采样率）：
    acpiano   8/8 正确
    britepno  8/8 正确
    epiano1   8/8 正确
    epiano2   0/8（全部被判为 epiano1）
    synpiano  0/8（全部被判为 epiano1）
    总准确率 0.60；声学钢琴对（acpiano/britepno）准确率 16/16 = 1.00。
  混淆只发生在电钢族内部（epiano2/synpiano → epiano1），
  没有出现“声学钢琴 ↔ 电钢”的混淆。

  正确音色的谐波包络误差 0.5–2.3 dB；
  错误声学音色 8.5–14.7 dB；
  目标对 acpiano 的误差 2.4–4.8 dB（实验 A 的 MIDI）/ 4.6–9.3 dB（独立 MIDI）。
  → 目标的误差高于“同音色同条件退化”的对照，
    但仍明显低于“错误声学音色”的范围。
    这说明：acpiano 是已测最佳，但目标不是任何已测条件的字节级复刻。

  MP3/重采样本身对 acpiano 谐波包络的改变：
    48 kHz：平均 1.04 dB（单事件最高 2.26 dB）
    44.1 kHz：平均 1.47 dB（单事件最高 2.50 dB）
  → MP3/重采样不足以解释目标 2.4–4.8 dB 的残差；
    残差更可能来自编曲/力度/混响/音色版本差异。

3.8 引擎（TiMidity++ vs WildMIDI）
  引擎间差异（同 patch、同力度，tim_dry vs wm_dry，6 事件平均）：
    acpiano：谐波包络 RMSE 4.56 dB；起音相关 -0.073；衰减 RMSE 0.701；相位 0.017
    britepno：5.68 dB；0.075；0.523；0.098
  目标对 acpiano 的最佳残差：4.58 dB（TiMidity G,32）vs 4.96 dB（WildMIDI rev）。
  → 引擎间的谐波差异（4.56 dB）与目标到 acpiano 的残差（4.58 dB）同量级，
    所以仅凭谐波包络不能唯一确定引擎。
  但起音相关给出方向：目标 0.58（TiMidity）vs 0.04（WildMIDI），
    且校准显示同引擎起音相关≈1、跨引擎≈0。
    这支持“目标更像 TiMidity 渲染”，但仍不是排他证明。

  立体声/混响：
    目标 side/mid 0.0894；L/R 相干性 [0.969,0.973,0.960,0.944]（50–200/200–800/800–2500/2500–6000 Hz）。
    acpiano tim_dry：side/mid 0.0009；相干性 1.000（单声道）。
    acpiano tim_rev32：0.0769；相干性 0.981–0.985。
    acpiano tim_rev40：0.0950（本轮补充扫描）。
    acpiano tim_rev96：0.2040；相干性 0.870–0.892。
    WildMIDI rev：0.0065–0.0087；相干性 0.997–0.999。
  → 目标的宽度/相干性落在 Freeverb G,32–G,40 附近，
    WildMIDI 的 -b 混响几乎不产生目标所需的宽度。

  但尾段 mid/side 斜率：
    目标            mid -2.703 / side -2.320
    acpiano rev32   mid -1.481 / side -0.866
    acpiano rev96   mid -1.156 / side -0.874
    acpiano dry     mid -2.096 / side -0.161
  → Freeverb 的 side 比 mid 衰减慢得多（混响尾），
    目标的 side 与 mid 几乎同速衰减。
    这与“单声道 GUS acpiano + Freeverb”作为精确管线不一致。
  可能的解释（尚未验证）：
    (a) 目标是 EAWPats 的立体声/SF2 变体，宽度来自立体声采样而不是混响；
    (b) 使用了短时立体声装饰（Haas/chorus）或广告系统后处理；
    (c) 文件末尾的淡出同时压低了 mid 和 side，掩盖了混响尾。
  目前无法在 (a)(b)(c) 之间定案。

3.9 全局管线
  4 频段能量（0–200 / 200–800 / 800–2500 / 2500–8000 Hz）：
    目标             [0.117, 0.760, 0.119, 0.003]
    acpiano tim_dry  [0.122, 0.768, 0.107, 0.003]   L1 距离 0.025
    acpiano rev32    [0.120, 0.779, 0.099, 0.003]   L1 距离 0.042
    britepno dry     [0.302, 0.597, 0.081, 0.021]   L1 距离 0.404
    britepno rev32   [0.305, 0.600, 0.075, 0.020]   L1 距离 0.409
  → 频段平衡强烈偏向 acpiano；britepno 在 0–200 Hz 过多、2.5–8 kHz 也过多。

  频谱质心：
    目标 494.8 Hz；acpiano 475–490 Hz；britepno 481–504 Hz。
  → 质心不具判别力。

  side/mid 与频段联合：
    acpiano Freeverb G,32–40 可以同时接近目标的频段平衡（0.042–0.045）
    与 side/mid（0.077–0.095）；
    但尾段 mid/side 衰减不同速，精确管线仍不成立。

================================================================================
4. 三个假说的判定
================================================================================
H1 EAWPATS 音色假说
  判定：支持（中等偏强），但不是字节级证明。
  支持：
    - 6/6 事件、两套 MIDI、4 个谐波范围，acpiano 都优于 britepno；
    - 对照实验在 MP3/44.1k 退化下对 acpiano vs britepno 16/16 正确，
      正确/错误音色误差差 8–12 dB；
    - 全局频段平衡与 acpiano 的距离（0.025–0.042）远小于 britepno（0.40+）；
    - 与黑八用 sf2 库得到的“EAWPats 远优于其他库”方向一致。
  反向/未决：
    - 相位指标偏向 britepno；独立 MIDI 的衰减指标也偏向 britepno；
    - 没有原始 MIDI/工程文件/历史哈希，不能证明字节级同源；
    - 只测了 5 个 EAWPATS patch，没有测 EAWPats.sf2，也没有测 AWE32/GeneralUser 等库。

H2 TiMidity++ 引擎假说
  判定：部分支持（低–中等）。
  支持：
    - 目标起音包络与 TiMidity acpiano 的相关 0.56–0.58，
      与 WildMIDI 只有 0.04；引擎校准显示同引擎≈1、跨引擎≈0；
    - 目标的 side/mid 0.089 与 TiMidity Freeverb G,32–40 的 0.077–0.095 同量级；
      WildMIDI 的 -b 只有 0.007。
  反向：
    - 引擎间谐波差异 4.56 dB ≈ 目标残差 4.58 dB，谐波不能唯一确定引擎；
    - 目标尾段 side/mid 衰减同速，不符合 Freeverb 的长混响尾；
    - 没有测试其他 SoundFont 引擎/FluidSynth。

H3 完整渲染管线假说（MIDI → 单声道 GUS acpiano → TiMidity → 48k → MP3）
  判定：不成立为“精确管线”；只能成立为“部分特征相容”。
  支持：
    - 频段平衡、谐波包络、起音方向、side/mid 量级都与 acpiano+TiMidity 相容。
  反向：
    - 目标 side 与 mid 同速衰减，Freeverb 的 side 明显更慢；
    - 目标相干性 0.944–0.973，介于 Freeverb G,32（0.981–0.985）
      与 G,96（0.870–0.892）之间，但尾音又不像 G,32；
    - 目标残差 2.4–4.8 dB 高于“同音色同条件 MP3 退化”的 1.0–1.5 dB；
    - 目标可能是立体声 SF2 变体、其他引擎或广告系统后处理。
  结论：如果目标是 EAWPATS 采样族，它更可能不是“单声道 GUS .pat + TiMidity Freeverb”
        这一条精确链路；需要测试 EAWPats.sf2 / 立体声采样 / 其他引擎。

================================================================================
5. 对词条与黑八结论的影响
================================================================================
1) 继续成立：
   - “44.1 kHz、L/R=1.000000、假立体单声道”描述的是 2025-12-14 网易云再上传
     （节目 3709588533，Mn_miY），不是 48 kHz 穿山甲原始文件。
   - 48 kHz 原始文件是立体声，side/mid≈0.089，L/R 相关≈0.984。
   - 2013-06-24/25 只是编码器构建窗口，不是制作时间。

2) 应加强：
   - “EAWPATS acpiano”可以作为“最接近的已测采样族”写入，但要注明：
     只测了 GUS .pat，不是黑八使用的 EAWPats.sf2；
     不能证明字节级同源。

3) 应降级/修正：
   - “TiMidity++ 管线”应写成“部分特征与 TiMidity 相容，但精确管线未证实”。
   - “目标衰减很慢/与 acpiano 不符”在本轮干净尾段测量中不成立；
     应从确定结论中移除，或写成“事件窗内不可测，尾段可能被淡出”。
   - “黑八的 EAWPats 结论基于网易云文件”这一疑虑，本轮在 48 kHz 原始文件上
     复核后，方向仍支持 EAWPats；但黑八的具体 sf2 文件/引擎仍未复现。

4) 不应写入：
   - 任何作者、作曲者、公司、MIDI 文件名；
   - “已证实使用 EAWPATS/TiMidity”；
   - “已找到原始 MIDI”。

================================================================================
6. 局限
================================================================================
- 只测了 5 个 EAWPATS 钢琴 patch；没有 EAWPats.sf2，没有 FluidSynth，
  没有 AWE32/GeneralUser/PerfectPiano 等库的独立复核。
- 没有社区 MIDI 文件；只有五线谱/简谱/频谱图 JPG，未机器转谱。
- 目标是对白/广告混音中的钢琴，多个音符的谐波互相重叠；
  单音谐波包络被伴奏污染（最干净的事件也有约 31% 谐波重叠），
  因此本轮主要用“同一 MIDI 的整曲渲染”做对照，让重叠结构相互抵消。
- 目标的真实力度、踏板、混响、音色版本、MIDI 音符时值未知；
  渲染矩阵是有限网格，不能覆盖全部生产条件。
- MP3 对照使用 LAME 4.0 / libmp3lame 3.100，不是目标的 LAME 3.98.2；
  退化幅度可能略有差异。
- 尾段衰减受文件淡出影响，不能作为采样衰减的干净证据。
- 没有历史哈希；除当前 URL 文件外，没有 2023 年前的字节证据。
- 没有联系作者/公司/社区；没有绕过登录、验证码或访问控制。

================================================================================
7. 下一项最有判别力的实验
================================================================================
优先 P1：拿到黑八使用的 EAWPats.sf2（或其同源 sf2），用 FluidSynth/其他 SF2 引擎
  渲染同一 MIDI，重点比较：
    - side/mid 与 L/R 相干性（立体声采样 vs 混响）；
    - 尾段 mid/side 衰减是否同速；
    - 起音包络是否仍接近 TiMidity 风格。
  这是区分 H2/H3 的最直接实验：如果 sf2 渲染能同时复现 0.089 的宽度和同速衰减，
  则“立体声 SF2 变体”成立；如果仍不能，则目标可能经过广告系统后处理。

优先 P2：取得社区 MIDI 或把拂晓_Music 的 8 小节谱机器转成 MIDI，
  消除转录/音符时值的不确定性；本轮已证明音符集不是主要误差源，
  但它仍限制残差的解释。

不建议：继续扩大曲库扫描。当前证据已把范围缩小到
  “EAWPATS acpiano 采样族 + 非单纯 Freeverb 的立体声/引擎/后处理”，
  再扫无关曲库的命中概率低。

================================================================================
8. 复现与文件清单
================================================================================
工作目录：
  <original-local-workdir>

脚本（scripts/expB/）：
  patch_inventory.py          解析 .pat、采样率/loop/根音/采样哈希
  transcribe_independent.py   无模板谐波梳 NNLS + 谐波和显著度
  build_midi.py               生成 full_v90/full_vmap/full_v90_pedal/single_*
  render_matrix.py            TiMidity/WildMIDI × 5 patch × 模式 × 力度
  analyze_events.py           六事件局部特征与排名
  controls.py                 MP3 128k / 44.1k 退化阳性阴性对照
  independent_robustness.py   独立转录 MIDI 重建 + 重渲染 + 复核
  global_compare.py           频段/质心/side-mid 全局比较
  engine_compare.py           引擎间差异与目标归属
  make_manifest.py            全文件哈希与工具版本清单

复现命令（在项目根目录执行）：
  PYTHONPATH=. python3 scripts/expB/patch_inventory.py
  PYTHONPATH=. python3 scripts/expB/transcribe_independent.py
  PYTHONPATH=. python3 scripts/expB/build_midi.py
  PYTHONPATH=. python3 scripts/expB/render_matrix.py
  PYTHONPATH=. python3 scripts/expB/analyze_events.py
  PYTHONPATH=. python3 scripts/expB/controls.py
  PYTHONPATH=. python3 scripts/expB/independent_robustness.py
  PYTHONPATH=. python3 scripts/expB/global_compare.py
  PYTHONPATH=. python3 scripts/expB/engine_compare.py
  PYTHONPATH=. python3 scripts/expB/make_manifest.py

关键数据：
  results/expB/patch_inventory.json
  results/expB/independent_notes_nnls.json
  results/expB/independent_notes_salience.json
  results/expB/event_analysis.json
  results/expB/event_analysis_indep.json
  results/expB/controls.json
  results/expB/engine_compare.json
  results/expB/global_compare.json
  results/expB/render_matrix.json
  results/expB/render_matrix_indep.json
  results/expB/manifest.json（447 个文件的大小/SHA256、工具版本、目标 HTTP 元数据）

渲染与日志：
  experiments/B/renders/  （full_* / full_indep_* / single_* / long_* / revscan_*）
  experiments/B/logs/     （每条 timidity/wildmidi 命令及退出码）

工具版本：
  TiMidity++ 2.15.0
  WildMIDI 0.5.1
  FFmpeg 9.0.2（libmp3lame）
  LAME 4.0

================================================================================
9. 一句话给调查的下一步
================================================================================
“音色已经指向 EAWPATS acpiano 采样族，但制作链路还没有闭合；
下一步不要再扫曲库，去拿 EAWPats.sf2 并用 SF2 引擎复现立体声/尾音，
或用短时立体声装饰解释 0.089 的 side/mid，才能把 H2/H3 定案。”
================================================================================


勘误（实验 C 复核，2026-12-06 追加）
================================================================================

说明：以下不覆盖原文，只追加勘误。实验 C 报告见
outputs/实验C_SoundFont转换谱系_2026-12-06.txt。

C-1  F4 的 H2–H8 例外（修正 §3.3 表 / §4 H1 的“全部 4 个谐波范围”表述）
     原文容易被读成 24/24 个“事件×谐波范围”单元格 acpiano 全优。
     实际 F4（349.23 Hz）的 H2–H8：
       acpiano 5.52 dB vs britepno 4.45 dB，britepno 更好 1.07 dB。
     其余 23/24 个单元格是 acpiano 更好；唯一例外是 F4 的 H2–H8。
     正确写法：“24 个单元格中 23 个 acpiano 更好；F4 H2–H8 例外。”

C-2  事件独立性（修正“6/6 事件”的统计强度）
     6 个事件不是 6 次独立采样重复：
       - 不同音高只有 4 个（F4、E5、B4、C5）；B4 出现 3 次；
       - 按 SF2/PAT 采样区只有 2 个：F4→507(d#3)，其余 5 个→508(c#4)；
       - held-out（B4_9.56、B4_12.81、C5_14.81）是时间分段，
         不是独立音高/独立采样外推。
     正确写法：“6 个事件实例、4 个音高、2 个采样区；5 个实例共享采样 508；
     held-out 只验证时间外推，不验证音高/采样独立性。”
     这降低统计强度，但不推翻“acpiano 与目标一致”的方向。

C-3  对照准确率 0.60 的适用范围（澄清 §3.7/§4 的引用）
     §3.7 已经写了“总准确率 0.60；声学钢琴对 16/16 = 1.00”，
     这个限定是正确的；需要补的是对外引用时的适用范围：
     0.60 只适用于那 5 个音色的小库，不是方法的一般准确率，
     也不能直接套到目标。
     实际：声学钢琴对（acpiano vs britepno）16/16 全对；
     混淆只发生在 epiano2/synpiano → epiano1。
     建议在摘要/对外表述中写：“5-patch 库总体 0.60；声学钢琴二分类 16/16；
     混淆集中在电钢琴组。”不要只引 0.60。

C-4  PAT loop 单位错误（修正 §3.1 的 loop 长度）
     PAT 的 loop_start/loop_end 是“字节偏移”，不是“采样帧”。
     对 16-bit mono PCM：帧 = 字节 ÷ 2。
     因此原文的 loop 长度全部偏大一倍：
       acpiano：报告 0.0127–0.1945 s → 修正 0.0064–0.0973 s；
       britepno：报告 0.0085–0.1212 s → 修正 0.0042–0.0606 s。
     修正后与 SF2 的 loop 帧偏移一致（多数精确，少数差 1–2 帧），
     反而加强同源结论。

C-5  “立体声采样变体”假设被否定（修正 §3.8/H3）
     原文提出目标宽度“更可能来自立体声采样（如 SF2 变体）”。
     实验 C 已确认：eawpats.sf2 的 579 条真实采样全部 mono，
     0 条 stereo-linked；program 0 的 10 个采样全部 mono；
     FluidSynth dry side/mid 精确为 0。
     因此宽度不可能来自 SF2 采样，只能来自混响/后处理/编码。
     原文 H3 的“立体声采样”分支应删除或降为“已被否定”。

C-6  “整体淡出掩盖混响尾”假设不成立（修正 §3.8 的 (c)）
     实验 C 把目标 mid 衰减包络乘到 FluidSynth rev 渲染上：
       mid -3.449，side -2.930，斜率差 -0.519；
     目标：mid -2.108，side -2.029，斜率差 -0.079。
     一个共同的乘法包络会给 mid/side 加相同斜率，不改变斜率差；
     因此 (c) 不能把 -0.519 变成 -0.079。
     目标尾段更像“干声主导 + 较短/较弱混响”，而不是
     “FluidSynth 默认长混响 + 整体淡出”。
     注意：实验 B 的 MIDI 最后和弦 note-off 在 16.8–17.0 s，
     目标在 16.0 s 后 mid 已快速下降；MIDI 时值/踏板是未受控变量，
     所以尾段不能作为判定引擎的主证据。

C-6b 对 §3.8 假设 (b) 的有限检验
     (b) 提出“短时立体声装饰（Haas/chorus）或广告系统后处理”。
     实验 C 的简单 Haas 对照：R = L + 0.18×delay(L, 3 ms)
       side/mid 0.0898（匹配）、L/R 相关 0.9840（匹配），
       但 M→S 的 10.7 ms FIR R² = 1.000（可完全预测）；
     目标：R² = 0.139；FluidSynth 混响 R² = 0.113；
     FluidSynth 合唱 R² = 0.016。
     因此 (b) 的“简单固定延时/Haas”版本不成立；
     更复杂的短混响/全通网络仍可能，但不能用“Haas”一词概括。
     “广告系统后处理”仍是开放假设，未能直接取证。

C-7  “TiMidity 管线应降级”的措辞（修正摘要 / §5.3）
     原文因 PAT/TiMidity 残差 4.6–9.3 dB 而建议“TiMidity 管线降级”。
     实验 C 的同一 SF2 交叉检验：
       TiMidity/SF2 dry：起音 0.567，mean 4.21；
       FluidSynth/SF2 dry：起音 0.131，mean 5.29；
       TiMidity/PAT dry：起音 0.579，mean 4.71。
     应改为：“TiMidity 引擎方向得到加强；精确管线（力度/混响/后处理）
     仍未闭合，不能把残差全部归因于引擎。”
     不是“TiMidity 被否定”，而是“精确管线未证明”。

C-8  尾段斜率数值差异（方法说明）
     原文：mid -2.703、side -2.320 log10/s。
     实验 C 复算（50 ms 窗/10 ms 步长/16.1–17.8 s 线性拟合）：
     mid -2.108、side -2.029。
     差异来自窗长、频带、解码/拟合区间；量级一致，但不应把原文数值
     当作唯一标准。后续引用请注明方法，或统一使用 C 的
     results/tail_slopes.json。

C-9  “残差 2.4–4.8 dB”与 C 的 mean 4.2–5.3 dB 不是同一统计量
     原文 2.4–4.8 dB 是逐事件范围（expA MIDI 的某个设置）；
     实验 C 的 4.2–5.3 dB 是六事件 mean（不同 MIDI/设置）。
     引用时应说明“逐事件 vs 均值”，不能直接比较。

C-10 对原文“下一步”的更新
     原文建议“去拿 EAWPats.sf2 并用 SF2 引擎复现”。实验 C 已执行：
       - 已取得 GitHub jami223/eawpats @ 57ce08a 的 eawpats.sf2；
       - 10/10 acpiano 采样与 PAT 同源（-6.00 dB + 舍入）；
       - FluidSynth 2.6.3 的起音峰值比目标晚约 60 ms，不符；
       - TiMidity++ 2.15.0 渲染同一 SF2 的起音与目标同量级。
     因此下一步不应再把 FluidSynth 当作默认 SF2 引擎；
     若要继续闭合管线，优先做：
       (a) TiMidity/SF2 + 不同 Freeverb/外部混响的联合拟合；
       (b) 力度/时值/踏板的反演；
       (c) 外部混响/立体声处理的短时特征检验。
     不建议扩展到 EAWPATS 10/EAWPlus：PCM 差异已由增益/舍入/loop 单位
     完全解释，未触发用户第 7 条的历史版本调查条件。

================================================================================
勘误结束
================================================================================
