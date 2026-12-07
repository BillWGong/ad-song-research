<!-- 公开复现副本：本文件为 2026-12-06 实验报告的原文整理，仅移除本机路径与代理地址。 -->

实验 C：EAWPATS SoundFont 转换谱系及渲染管线鉴定
========================================================================
日期：2026-12-06（Asia/Shanghai）
对象：穿山甲广告素材 audio_material.mp3
      289,965 bytes；48 kHz 双声道；128 kbps；18.084 s
      MD5    c6289c44f81267ac6a5b0b99053c61ed
      SHA256 44c139d9ccd6096ce729ebee8109d57d40c00aef5beea6fe62796ad12008177e
方法：基于实验 A/B 的既有事件、MIDI 与指标；只做定向取证、SF2 解析、
      48 kHz 受控渲染与对照实验；不做广撒网检索。
原则：不预设结论；所有“支持/不支持/未证实”均按证据强度标注。
========================================================================


0. 结论摘要（先给五个必须区分的判断）
------------------------------------------------------------------------

0.1 底层 PCM 采样是否同源？
    是，证据强。
    eawpats.sf2 的 program 0（Acoustic Grand Piano）10 个采样与
    EAWPATS 12 的 acpiano.pat 10 层逐样本对应：长度、采样率、根音全部相同；
    PCM 相关系数 ≥ 0.99999997；统一增益 0.501187（-6.00 dB）；残差 ≤ 0.95 LSB。
    这不是“另一架钢琴”或“重新录音”，而是同一批 PCM 的格式转换。
    限制：SF2 不是逐位相同（有 -6 dB 缩放与 16-bit 舍入）；没有黑八侧文件哈希，
    无法证明黑八实际使用的那一份与本次取得的 GitHub 2022 副本逐字节相同。

0.2 SF2 转换是否引入新的声学特征？
    PCM 层：没有。只有 -6.00 dB 增益与舍入；loop 点按“PAT 字节偏移 ÷ 2 =
    SF2 帧偏移”正确换算，未发现重采样、重循环或换采样。
    预设层：有。SF2 增加了音量包络与衰减参数：
      attack = 3.90 ms；decay = 40.0 s（100 dB 标度）；sustain = -30 dB；
      release = 1.21 s；initialAttenuation = +5.2 dB；sampleModes = 1（循环）；
      无 pan、无滤波、无 reverb/chorus send；全部采样为 mono。
    这些参数是否“变成可听差异”，取决于渲染引擎：
      FluidSynth 2.6.3：强烈执行，起音峰值比目标晚约 60 ms，持音以约
        -2.4 dB/s 衰减；
      TiMidity++ 2.15.0：执行得弱得多，起音峰值仍在 0–3 ms，持音仅约
        -0.72 dB/s，接近 PAT 的“几乎不衰减”。
    因此，“SF2 转换改变了渲染结果”这句话在“文件元数据”层面成立，
    在“PCM/音色身份”层面不成立；其可听后果是引擎依赖的。

0.3 哪一种渲染引擎更符合目标？
    TiMidity++ 类引擎，证据强；FluidSynth 2.6.3 不符合，证据强。
    同一 dry 条件下的 2×2 对照：
      TiMidity + SF2：起音相关 0.567，起音峰值中位数 3.3 ms；
      FluidSynth + SF2：起音相关 0.131，起音峰值中位数 62.0 ms；
      TiMidity + PAT：起音相关 0.579，起音峰值中位数 3.3 ms；
      目标：起音相关基准，起音峰值约 0 ± 14 ms。
    同一引擎下 PAT 与 SF2 的起音差只有 0.012；同一 SF2 换引擎的起音差
    是 0.436。因此起音差异的主因是引擎，不是 SF2 转换。
    限制：FluidSynth 2.6.3 不是 2013 年时代的 FluidSynth 1.x；不能据此断言
    “所有 FluidSynth 版本都不符合”。

0.4 是否存在能够解释全部六事件的统一渲染管线？
    存在“一致但不精确”的统一设置，证据中等；不存在已证实的字节级复刻。
    每个候选都只用一套全局参数，不逐事件调参：
      PAT + TiMidity + Freeverb G,32：mean 4.58 dB，max 7.10，起音 0.561；
      PAT + TiMidity + Freeverb G,40：mean 4.76 dB，max 6.90，起音 0.545；
      SF2 + TiMidity + dry：mean 4.21 dB，max 7.62，起音 0.567；
      SF2 + TiMidity + Freeverb G,32：mean 4.89 dB，max 6.84，起音 0.589；
      SF2 + FluidSynth + dry：mean 5.29 dB，max 7.02，起音 0.131。
    六事件可以被同一套 TiMidity 类设置一致地解释，但 mean 残差仍在
    4.2–4.9 dB，明显高于 MP3/重采样的 1.0–1.5 dB 退化底噪；因此是
    “管线类成立、精确参数未闭合”，不是“已复刻”。
    最佳综合类：TiMidity（PAT 或 SF2）+ 中等 Freeverb（G,32–40）+ MP3 128k。

0.5 这些结果能否进一步缩小原始制作软件和 MIDI 来源范围？
    能缩小“引擎类”，不能确定具体软件，也不能确定 MIDI 来源。
    - 引擎类缩小到 TiMidity++/GUS 风格（快速起音、GUS 循环持音），
      而不是 FluidSynth 2.6.3 风格。
    - 立体声宽度不是采样自带（SF2 全 mono），而是混响/后处理；
      与“先渲染干声、再做独立混响/立体声处理”的两阶段流程相容。
    - 时间线存在硬约束：目标 MP3 的编码器 TSSE 指向 2013-06 的
      FFmpeg/Lavf 构建；EAWPATS 转 SF2 的公开发布是 2015-12-24；
      CDN Last-Modified 是 2022-08-08。若目标确实制作于 2013 年，
      2015 年的 SF2 不可能被使用，只能是 GUS PAT；若目标制作/转码于
      2015 之后，则 PAT 与 SF2 都成立。现有证据不能判定。
    - MIDI 来源仍未识别；六事件只覆盖 4 个音高、2 个采样区，
      且后半段不是独立音高样本，统计独立性有限。


1. 来源、版本与时间线
------------------------------------------------------------------------

1.1 目标文件（2026-12-06 HEAD 复核）
    URL:
      https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/static/audio_material.mp3
    HTTP/2 200
    content-length: 289965
    content-type: audio/mpeg
    etag: "c6289c44f81267ac6a5b0b99053c61ed"（等于 MD5）
    content-md5: xiicRPgSZ6xqWwuZBTxh7Q==（Base64 解码同上）
    last-modified: Mon, 08 Aug 2022 11:33:55 GMT
    x-bdcdn-cache-status: TCP_HIT
    x-tos-response-time: Fri, 27 Nov 2026 10:10:07 GMT
    说明：Last-Modified 只作为独立时间线索保存；它可能是 CDN 对象入库/
    缓存时间，不等于作品制作时间，也不等于首次上传时间。ETag=MD5 说明
    该对象按内容 MD5 标识，不代表创作元数据。

1.2 SF2 获取路径
    仓库：https://github.com/jami223/eawpats
    提交：57ce08a2a0d6e308b3be57c2ebcdbe1c3fb45db8
    日期：2022-11-15
    提交说明：Add files via upload / eawpats.sf2 soundfont
    仓库只有 1 个提交、1 个文件、无 tag、无 release：
      eawpats the soundfont.7z
    7z：22,836,886 bytes
        SHA256 677e80be076c29cdb1afb29162a3dbd1108340f21b266a0a2c8c32c032b6a99e
        MD5    243e10a4fb8473dadddfebaf6ab5dda1
    解出：eawpats.sf2
        34,300,668 bytes（32.71 MiB）
        SHA256 dc11abae7f39240c7b25f67549e9c2fc424f6106ed0358cf80a9d4c628d9b3b3
        MD5    3d0c3171dbeea09d7362b4e59b5dfcc8
        7z 归档内时间：2022-11-02 22:19:37
    SF2 内部 INFO 列表为空：没有 name/author/date/version 字符串；
    版本只能靠外部发布史与 PCM 比对推断。

1.3 公开发布史（可核对）
    - ZDoom 论坛：https://forum.zdoom.org/viewtopic.php?t=50217
      作者 Bashe，2015-12-24 00:38 发帖 “eawpats - the soundfont!”
      原话要点：
        “Using tools such as Awave Studio and Viena, I put together a
         soundfont (.sf2) version of eawpats.”
        “Most of the changes involved volume tweaking as well as tweaking
         decay and release times for a lot of the instruments.”
        “The overall sound is a bit drier, given the release times are
         shorter mostly, and also considering the Timidity++ driver added a
         lot of reverb (at least for me) that's no longer there, but
         otherwise it should mostly sound just like the patch set normally
         does.”
      这是“转换确实改了音量/衰减/释放、确实更干”的直接作者自述证据。
    - 原下载 Dropbox 链接已失效；2018-02-07 作者补链：
      https://www.dropbox.com/s/4hftbg8e0erf4fj/eawpats.zip?dl=0
      本环境两次尝试均超时/不可达，未取得 2015/2018 原始包。
    - 同帖 NightFright 反馈“quite accurate”“a bit less than 33 MB”；
      本次 SF2 为 32.71 MiB，与“a bit less than 33 MB”相符。
      Graf Zahl 的“这不再是最好的 soundfont”是主观听感评价，不作为技术证据。
    - Musical Artifacts 条目称 “eawpats.sf2 … emulates eawpats … compiled
      by Eric A. Welsh”，但页面被 Cloudflare 拦截，未能核对；仅作旁证。

1.4 版本不确定性（必须明确）
    - 没有黑八侧的文件、哈希或下载记录；无法证明黑八实际使用的
      EAWPats.sf2 与本次 GitHub 2022 副本逐字节相同。
    - 没有取得 2015-12-24 首发包或 2018-02-07 补链包；无法做首发/补链/
      2022 三版哈希对比。
    - 可确认的只是：文件名、大小描述、作者自述的改动方向、以及
      program 0 的 PCM 与 EAWPATS 12 acpiano 完全同源。
    - 因此本报告的所有“SF2”结论，严格指
      “GitHub jami223/eawpats @ 57ce08a 的 eawpats.sf2”，
      不能自动等同于黑八实际使用的那一份。

1.5 PAT 版本定位
    实验 B 使用的 data_external/eawpats/eawpats.zip 中：
      acpiano.pat、britepno.pat 日期均为 2002-04-10；
      changelog.txt 最后一条是 [eawpats12]；
      v12 对 acpiano 的条目是 “much shorter release”。
    因此该 PAT 包最可能是 EAWPATS 12（2002 最终版）。
    SF2 的 10 个 acpiano 采样与它逐样本一致。changelog 显示 acpiano 在
    v6up1/v7/v8/v9/v10 曾多次改动（v9 重循环第 8 层、v10 最大化第 7 层幅度
    并把第 7 区下沿升半音），v12 又改成 “much shorter release”；
    本次 10/10 与 v12 一致，说明 SF2 的 PCM 已包含这些历史改动，
    来源最可能是 EAWPATS 12，而不是更早版本。
    限制：不能排除“某个未记录版本的 acpiano PCM 恰好与 v12 相同”。

1.6 时间线（分开保存，不合并成“制作时间”）
    2013-06-24/25  FFmpeg/Lavf55.10.100 构建时间窗（仅说明编码器可能来自
                   该构建；不证明音频制作于 2013 年；TSSE 也可能被继承/
                   由转码服务写入）
    2015-12-24     Bashe 在 ZDoom 公开发布 EAWPATS→SF2
    2022-08-08     CDN Last-Modified（独立线索；不等于制作/首传时间）
    2022-11-02     GitHub 7z 归档内时间
    2022-11-15     GitHub 提交 57ce08a
    2026-12-06     本次 HEAD 复核 HTTP/2 200
    逻辑约束：
      若目标确实制作于 2013 年，则 2015 年的 SF2 尚不存在，只能用 GUS PAT；
      若目标制作/转码于 2015-12-24 之后，则 PAT 与 SF2 都可能；
      2022-08-08 只说明该 CDN 对象在 2022 年已存在，不能反推创作时间。
    另一个顺序约束：
      CDN 2022-08-08 早于 GitHub 2022-11-02/15。若（错误地）把 CDN 日期
      当作音频生成日期，则目标不可能使用 GitHub 2022 副本，只能用
      2015 版 SF2 或 PAT；这正说明 CDN 日期不能直接当制作/首传时间。
    这部分只能缩小“可能性组合”，不能给出单一年份。


2. SF2 结构解析
------------------------------------------------------------------------

2.1 总体
    RIFF 结构：LIST INFO（空）/ LIST sdta / LIST pdta。
    preset 137；instrument 137；sample header 580 条，其中
      579 条真实采样，全部 mono；
      1 条终止记录（type=0，EOP）；
      0 条 stereo-linked（无 left/right/link 对）。
    program 0（bank 0）位于 preset index 128：
      名称 "Acoustic Grand Pian"（15 字符截断）
      preset 只有 1 个 zone → instrument 128；
      instrument 128 有 10 个 zone，sampleID 502–511。

2.2 program 0 的 10 个采样
    idx  name      frames   rate   root  loop_rel(frames)  loop_len  type
    502  C1(L)     110097   44743  24    101767–105553      3786     mono
    503  a0        106797   44100  33     96035– 99241      3206     mono
    504  d1         76344   44100  38     72111– 76332      4221     mono
    505  c2         60169   44100  48     59830– 60167       337     mono
    506  f2         68427   44100  53     67410– 68420      1010     mono
    507  d#3        52667   44100  63     51244– 52381      1137     mono
    508  c#4        29884   44100  73     29460– 29857       397     mono
    509  Nd pno     54613   43851  83     41848– 46112      4264     mono
    510  000014     61345   44100  91     41012– 41293       281     mono
    511  000010     47239   44100  96     28418– 28818       400     mono
    全部 pitch_correction=0、sample_link=0、sample_type=mono。
    loop_rel 是“相对 sample 起始的帧偏移”；绝对 shdr 值见
    results/sf2_structure.json。

2.3 instrument 128 的 10 个 zone（关键 generator）
    keyRange 映射（SF2 16-bit amount：低字节=低键，高字节=高键）：
      0–28   → 502 (root 24)
      29–35  → 503 (root 33)
      36–42  → 504 (root 38)
      43–50  → 505 (root 48)
      51–57  → 506 (root 53)
      58–67  → 507 (root 63)
      68–77  → 508 (root 73)
      78–86  → 509 (root 83)
      87–93  → 510 (root 91)
      94–119 → 511 (root 96)

    六个目标事件落入的采样区：
      F4  (MIDI 65) → 507 d#3 (root 63)，向上 2 半音
      E5  (MIDI 76) → 508 c#4 (root 73)，向上 3 半音
      B4  (MIDI 71) → 508 c#4 (root 73)，向下 2 半音
      B4  (MIDI 71) → 508
      B4  (MIDI 71) → 508
      C5  (MIDI 72) → 508 c#4 (root 73)，向下 1 半音
    即 5/6 事件共用同一个采样 508；F4 是唯一使用 507 的事件。
    这一点对“六个独立事件”的统计解释很关键，见 §5.1 与 §8.2。

2.4 包络、声像、滤波、混响
    每个 zone 的 generator（相同）：
      sampleModes        = 1       连续循环
      attackVolEnv       = -9603   时间音分 → 2^(-9603/1200) = 3.90 ms
      decayVolEnv        =  6386   → 2^(6386/1200) = 40.0 s（100 dB 标度）
      sustainVolEnv      =   300   → 300 cB = -30 dB
      releaseVolEnv      =   330   → 2^(330/1200) = 1.21 s
      initialAttenuation =   -52   → -52 cB = +5.2 dB 增益
      freqModLFO         = -7666   → 约 0.0119 Hz（但无 modLfoToPitch 深度）
      freqVibLFO         = -7666   → 约 0.0119 Hz（但无 vibLfoToPitch 深度）
    缺失的 generator（即采用 SF2 缺省）：
      pan (gen17)                 缺省，中央
      initialFilterFc (gen8)      缺省，无低通
      initialFilterQ (gen9)       缺省
      reverbEffectsSend (gen16)   缺省 = 0
      chorusEffectsSend (gen15)   缺省 = 0
    解释：
      - 立体声宽度不可能来自 SF2 采样或 SF2 内置声像；
      - SF2 本身不带混响/合唱发送，混响必须由引擎/外部后处理添加；
      - LFO 频率参数存在但无深度，实际不产生 vibrato；
      - 转换的“新声学特征”主要是包络（attack/decay/sustain/release）
        与 initialAttenuation，而不是滤波/声像/空间效果。

2.5 与作者自述的对应
    Bashe 说改了 volume、decay、release，整体更干：
      volume：PCM -6.00 dB + preset initialAttenuation +5.2 dB（净约 -0.8 dB）；
      decay/release：SF2 包络 40.0 s/100 dB 与 1.21 s；
      drier：无 reverb/chorus send；
    与解析结果一致。这是“转换确实有元数据改动”的独立旁证。


3. 与 acpiano.pat 的逐采样同源比较
------------------------------------------------------------------------

3.1 方法
    - 解析 PAT 的 instrument 层：采样率、根音、loop_start/loop_end、PCM。
    - 关键单位修正：PAT 的 loop_start/loop_end 是“字节偏移”，SF2 是“帧偏移”。
      对 16-bit mono PCM，帧偏移 = 字节偏移 ÷ 2。
      实验 B 曾把 PAT loop 值当帧，导致 loop 长度偏大一倍；本实验已修正。
    - 逐样本比较：长度、采样率、根音、loop、PCM 相关、最佳增益、残差。
    - 加 britepno.pat 作为第二组对照（12 层）。

3.2 acpiano：10/10 全部同源
    layer   frames  rate  root  PAT loop(bytes)   SF2 loop(frames)  corr        gain
    C1(L)   110097  44743 24    203534–211106     101767–105553     0.99999998  0.501187
    a0      106797  44100 33    192070–198482      96035– 99241     0.99999999  0.501187
    d1       76344  44100 38    144222–152664      72111– 76332     0.99999999  0.501187
    c2       60169  44100 48    119660–120334      59830– 60167     0.99999999  0.501188
    f2       68427  44100 53    134820–136840      67410– 68420     0.99999999  0.501187
    d#3      52667  44100 63    102488–104762      51244– 52381     0.99999999  0.501188
    c#4      29884  44100 73     58920– 59714      29460– 29857     0.99999999  0.501187
    Nd pno   54613  43851 83     83694– 92224      41848– 46112     0.99999998  0.501187
    000014   61345  44100 91     82024– 82586      41012– 41293     0.99999997  0.501188
    000010   47239  44100 96     56836– 57636      28418– 28818     0.99999998  0.501188
    说明：
      - 长度、采样率、根音全部相同；
      - 多数 loop 精确满足 SF2 = PAT/2；Nd pno 起点差 1 帧，属 loop 点取整；
      - 统一增益 0.501187–0.501188（-6.000 dB），不是逐样本归一化；
      - PCM 相关最低 0.99999997，最高 0.99999999。

3.3 残差是否能用“缩放+舍入”解释？
    是。
    - 若 SF2 = round(PAT × 0.501187)，则 2×SF2 ≈ PAT × 1.002374；
      两者之差随幅度线性增长，满幅附近约 77.8 LSB。
      实测 2×SF2−PAT 的最大值为 49–79 LSB，均值 3.0–11.8 LSB；
      与“0.501187 缩放后 16-bit 舍入”完全一致。
    - 以 0.501187 缩放后，SF2 与理想缩放 PAT 的残差最大 0.94–0.95 LSB，
      RMS 0.372–0.384 LSB（即小于 1 个 16-bit 量化级）。
    - 没有发现重采样、低通、去噪、重循环或换采样的痕迹。
    因此：SF2 的 PCM 是 EAWPATS acpiano 的“-6 dB + 16-bit 舍入”副本。

3.4 britepno：12/12 同样同源
    长度、采样率、根音全部相同；PCM 相关 0.99999995–0.99999999；
    统一增益同为 0.501187；loop 多数精确，少数差 1–2 帧（取整）。
    这排除了“只有 acpiano 恰好相同”的偶然性，支持“整库批量转换”。

3.5 结论
    底层 PCM 同源，证据强。
    SF2 不是新录音、不是另一架钢琴、不是另一套采样；
    它是 EAWPATS 12 acpiano 的格式转换副本。
    但“同源”不等于“逐位相同”：-6 dB 增益与舍入是确定的差异；
    黑八实际文件与本次 GitHub 副本的逐字节同一性仍未证实。


4. 48 kHz 受控渲染实验
------------------------------------------------------------------------

4.1 渲染设置
    - FluidSynth 2.6.3；48 kHz；16-bit；stereo；-g 1.0；-F 快速渲染。
    - 混响/合唱必须显式开关：
        -o synth.reverb.active=0/1
        -o synth.chorus.active=0/1
      注意：-R 0 不会关闭混响（会被当成位置参数），这是本次修正的一个陷阱。
    - SF2 的 gen16/gen15 缺省为 0，因此需要在 MIDI 中加 CC91/CC93
      才能触发 FluidSynth 的混响/合唱；本次使用
      midi/full_v90_cc91.mid、full_v90_cc93.mid、full_v90_cc91_93.mid。
    - 4 个 MIDI × 4 个效果 = 16 个文件：
        full_v90（a_v90）、full_vmap（a_vmap）、
        full_indep_v90（i_v90）、full_indep_vmap（i_vmap）
        × dry / rev / cho / revcho。
    - 另做 FluidSynth 混响有限扫描：level ∈ {0.40,0.50,0.60,0.70}，
      width ∈ {0.2,0.5,0.8}，共 12 个文件（CC91=127）。
    - TiMidity++ 2.15.0 交叉检验：同一个 eawpats.sf2，
      dry / Freeverb G,32 / G,40 / G,96；48 kHz stereo。
    - TiMidity PAT 对照：实验 B 已生成的 acpiano dry / G,32 / G,40 / G,96。

4.2 FluidSynth 的立体声统计（a_v90 为主）
    setting        side/mid  L/R corr  coherence [50–200,200–800,800–2500,2500–6000]
    a_v90 dry      0.0000    1.0000    [1.000,1.000,1.000,1.000]
    a_v90 rev      0.1233    0.9700    [0.949,0.949,0.944,0.944]
    a_v90 cho      0.3868    0.7400    [0.542,0.553,0.489,0.421]
    a_v90 revcho   0.4024    0.7217    [0.502,0.532,0.468,0.404]
    revscan L0.50 W0.8
                   0.0878*   0.9847    [0.974,0.973,0.971,0.970]
                   *16 s 窗；全曲 0.0886
    目标           0.0894    0.9842    [0.969,0.973,0.960,0.944]
    结论：
      - dry 精确为 0（单声道采样，无内置声像）；
      - rev 的 side/mid 0.1233 高于目标；降低 level 到 0.50 后 0.0878，
        与目标几乎相同；
      - cho 的 0.3868 远高于目标，默认合唱不符合；
      - revscan L0.50 W0.8 的 L/R 相关 0.9847 与目标 0.9842 几乎相同。
    完整 16 个文件的数值见 results/final_metrics.json。

4.3 统一参数下的六事件评分（dB re H1；越低越好）
    setting                              mean   max    attack  wave
    PAT  acpiano/tim_rev32/v90           4.58   7.10   0.561   0.524
    PAT  acpiano/tim_dry/v90             4.71   8.06   0.579   0.509
    PAT  acpiano/tim_G40/v90             4.76   6.90   0.545   0.527
    SF2  FluidSynth a_v90/dry            5.29   7.02   0.131   0.537
    SF2  FluidSynth revscan L0.50 W0.8   5.35   6.82   0.117   —
    SF2  TiMidity dry                    4.21   7.62   0.567   0.516
    SF2  TiMidity G,32                   4.89   6.84   0.589   0.535
    SF2  TiMidity G,40                   5.17   7.36   0.586   0.537
    说明：
      - 每一行都是一套全局设置，作用于全部六个事件；没有逐事件选最优。
      - 最低 mean 是 SF2/TiMidity dry（4.21），但 max 最高（7.62）；
      - 最低 max 是 SF2/FluidSynth revscan（6.82），但 attack 只有 0.117；
      - TiMidity 类的综合最稳：PAT G,32 4.58/7.10/0.561；
        PAT G,40 4.76/6.90/0.545；SF2 G,32 4.89/6.84/0.589。
      - 这些差异（mean 4.2–4.9，max 6.8–7.6）都远大于 PCM 同源所能
        解释的范围，说明剩余差异来自包络/引擎/混响/MIDI/力度/后处理，
        而不是“换了一架钢琴”。

    相位与逐阶衰减（补充用户第 4 条要求的指标）：
      - 相对相位相干性（φ_k−kφ_1）没有稳定方向：
          PAT dry 0.061；PAT rev32 -0.089；PAT G,40 0.002；
          SF2/TiMidity dry 0.001；SF2/TiMidity G,32 0.014；
          SF2/FluidSynth dry -0.177；SF2/FluidSynth rev 0.090。
        符号随设置翻转，不能作为判别依据。
      - 逐阶衰减 RMSE：TiMidity 0.61–0.63；FluidSynth dry 0.80；
        TiMidity 更接近目标，方向与起音一致。
      - 80–3500 Hz 波形 NCC：TiMidity 0.516–0.537；FluidSynth 0.535–0.538；
        两者接近，不能单独判别。
      结论：相位与波形 NCC 不是本轮的主判别量；起音时延/峰值和逐阶衰减
      才是把 TiMidity 与 FluidSynth 分开的主要证据。

4.4 2×2 引擎/格式对照（本实验最关键的控制）
                     TiMidity          FluidSynth
    PAT acpiano      4.71 / 0.579     不支持（FluidSynth 不读 .pat）
    SF2 eawpats      4.21 / 0.567     5.29 / 0.131
    读法：
      - 同一引擎（TiMidity）、同为 dry 时，PAT 与 SF2 的 mean 只差 0.50 dB，
        起音相关只差 0.012；
      - 同一文件（SF2）换引擎，mean 差 1.08 dB，起音相关差 0.436；
      - 因此“起音不匹配”主要是引擎造成的，不是 SF2 转换造成的。
    同引擎直接对比（TiMidity/SF2 dry vs TiMidity/PAT dry）：
      RMS 增益 0.521（约 -5.66 dB，接近 PCM 的 -6.00 dB）；
      六事件 profile 差异 mean 1.57 dB（范围 0.95–2.42）；
      起音相关 mean 0.842（范围 0.49–0.996）；
      80–3500 Hz 波形 NCC mean 0.982（范围 0.973–0.992）。
      即同一引擎下 SF2 与 PAT 的差别很小；B4_9.56/B4_12.81 的起音相关
      较低（0.49/0.69），与 loop/包络/相位差有关，但仍远高于 FluidSynth
      的 0.13。这进一步说明 SF2 转换本身没有“换音色”。
    限制：缺少 PAT × FluidSynth 单元格（FluidSynth 不支持 .pat），
    所以不能做完整的 2×2 方差分解；但现有三格已足以否定
    “SF2 转换必然导致起音变慢”的强命题。

4.5 持音包络（note 69 保持 6 s）
    render            1.0 s    2.0 s    3.0 s    4.0 s    5.0 s    6.0 s   斜率(1–6 s, log10/s)
    FluidSynth/SF2    0.00301  0.00228  0.00173  0.00131  0.00099  0.00076  -0.120
    TiMidity/SF2      0.00099  0.00091  0.00084  0.00077  0.00071  0.00062  -0.036
    TiMidity/PAT      0.00182  0.00182  0.00182  0.00182  0.00182  0.00171  -0.00014
    读法：
      - FluidSynth 严格执行 SF2 的 decay，约 -2.4 dB/s；
      - TiMidity 只执行了约 -0.72 dB/s，接近 PAT 的“几乎不衰减”；
      - 绝对电平受 -6 dB PCM 增益与 initialAttenuation 影响，不能直接比较；
        这里比较的是斜率/形状。
    这与 Bashe 的“改了 decay/release”自述一致，但说明改动在不同引擎下的
    可听后果差别很大。

4.6 起音时延/峰值诊断（探索性，但方向清楚）
    同一 H1–H4 归一化包络，STFT 8192/hop 256（5.33 ms），
    在 ±107 ms 内搜索最佳相关；峰值取 H1–H4 包络均值的最大值时刻。
    render              zero-lag corr  best-lag corr  平均最佳滞后  峰值中位数
    TiMidity/PAT dry    0.575          0.604          +8.9 ms       3.3 ms
    TiMidity/SF2 dry    0.567          0.596          +7.1 ms       3.3 ms
    TiMidity/SF2 G,32   0.592          0.624          -6.2 ms       3.3 ms
    FluidSynth/SF2 dry  0.141          0.606         +41.8 ms      62.0 ms
    目标                基准           基准           0             约 0 ± 14 ms
    读法：
      - FluidSynth 的起音峰值中位数 62 ms，比目标晚约 60 ms；
        逐事件最佳滞后 +32 至 +53 ms；
      - 对齐后 FS 的相关升到 0.606，说明其起音“形状”并非完全无关，
        主要问题是时间/峰值后移；
      - TiMidity 的峰值中位数 3.3 ms，与目标同量级；
      - 因此目标更像 TiMidity 类引擎，而不是 FluidSynth 2.6.3。
    限制：
      - STFT 窗 170 ms 会平滑峰值时刻；但同一窗用于所有渲染，
        相对差异（60 ms）远大于 hop（5.33 ms），方向可信；
      - E5 事件在 PAT/TiMidity dry 中峰值 147 ms，是相邻音/混响污染，
        所以用中位数而非均值；
      - FluidSynth 的 60 ms 后移的具体成因（包络实现/插值/调度）未在本实验内
        完全分离，只能作为“引擎指纹”使用；
      - 本表的 zero-lag 相关与 unified_compare 的 attack_mean 因包络归一化/窗
        略有不同（PAT 0.575 vs 0.579；FS 0.141 vs 0.131）；TiMidity 两者都在
        0.57 左右，FS 两者都在 0.13–0.14，方向不变。

4.7 结论
    - SF2 的 PCM 与 PAT 同源；
    - SF2 的预设包络确实存在，且 FluidSynth 会把它渲染成明显不同的
      起音/持音行为；
    - TiMidity 对同一 SF2 的渲染更接近 PAT，也更接近目标；
    - 目标与 TiMidity 类引擎一致，与 FluidSynth 2.6.3 不一致。


5. 六事件与统一管线
------------------------------------------------------------------------

5.1 事件独立性（对实验 B 的统计修正）
    六个事件：F4_6.824、E5_6.306、B4_4.810、B4_9.560、B4_12.811、C5_14.810。
    - 不同音高只有 4 个：F4、E5、B4、C5；B4 出现 3 次。
    - 按 SF2/PAT 的采样区：
        F4 → 507 (d#3, root 63)；
        E5、B4×3、C5 → 508 (c#4, root 73)。
      即 5/6 事件共用同一个采样 508。
    - 后半段（9.560/12.811/14.810）与前半段不是重复段落
      （lag0 NCC 0.2231），但它们是同一音高/同一采样区的时间分段，
      不是独立音高样本。
    因此：
      - “6/6 事件”是 6 个事件实例，不是 6 次独立采样重复；
      - 有效独立采样区只有 2 个；
      - held-out 是时间外推，不是独立音高/独立采样外推；
      - 任何“6/6 一致”都应降级为“6 个事件实例一致，其中 5 个共享同一采样”。
    这也解释了 F4 为什么经常是例外：它是唯一使用 507 的事件。

5.2 统一参数结果（不逐事件调参）
    见 §4.3 表。这里只强调“统一性”：
      - 每一行的 attack/decay/reverb/MIDI/力度都是全局的；
      - 没有出现“这个事件用 G,32、那个事件用 G,96”的情况；
      - 因此“统一管线能解释全部六事件”在“类”的层面成立，
        但不是“每个事件都能压到 2–3 dB”的精确复刻。

5.3 逐事件残差（dB re H1）
    event      PAT G,32  SF2 FS dry  SF2 TiM dry  SF2 TiM G,32  PAT G,40
    F4_6.82    5.08      6.63        4.64         4.59          5.13
    E5_6.31    2.98      5.43        2.84         3.18          3.11
    B4_4.81    5.80      7.02        4.90         6.84          6.31
    B4_9.56    2.98      5.85        3.09         3.68          3.07
    B4_12.81   3.52      2.48        2.19         4.41          4.02
    C5_14.81   7.10      4.32        7.62         6.65          6.90
    读法：
      - 最差的两个事件通常是 F4 和 C5；它们分别位于 507 区的上沿
        （F4 距根音 +2 半音）和 508 区的下沿（C5 距根音 -1 半音），
        移调/重采样误差更容易暴露；但这只是相关性，不是因果证明。
      - B4_12.81 在 SF2/FluidSynth 与 SF2/TiMidity dry 中反而最好
        （2.48/2.19），说明“某个事件更好”不能单独用来支持某条管线。
      - 同一事件在不同设置下的波动（例如 C5 从 4.32 到 7.62）
        说明剩余残差对混响/引擎/力度很敏感，不能把单个事件的最优值
        当作管线证据。
    这与用户第 5 条一致：禁止逐事件选最优后声称完整管线成立；
    本报告的所有“统一”结论都基于同一行设置作用于全部六事件。

5.4 残差来源（按可能性排序）
    1) MIDI 力度/时值/踏板：目标没有 MIDI 文件，实验 B 的转录是近似；
       力度影响谐波比例与起音，踏板/音符长度影响尾段与重叠。
    2) 混响/立体声后处理：目标 side/mid 0.0894，需要额外的空间处理；
       不同混响会改变谐波包络的平滑度与尾段。
    3) 引擎/包络：TiMidity vs FluidSynth 的起音时延与持音衰减差异。
    4) MP3 128k：带来约 1.0–1.5 dB 的谱形退化（实验 B 对照），
       但不足以解释 4–7 dB。
    5) 音色库版本：已排除“另一架钢琴”（PCM 同源），但不能排除
       某个未记录版本的 acpiano 有细微 loop/包络差异。
    6) 母带/增益/动态处理：目标可能有整体压缩/限幅/淡出；
       这会影响绝对电平与尾段，但不改变 PCM 同源的结论。

5.5 结论
    统一管线在“TiMidity + EAWPATS 钢琴 + 中等混响 + MP3”这一类上成立；
    在“某个精确的 FluidSynth 参数组合”上不成立（起音时延不符）。
    不能声称“已找到完整管线”；能声称“已把管线类缩小到 TiMidity/GUS 风格，
    并把 SF2 转换从‘换音色’降级为‘元数据/包络改动’”。


6. 立体声、尾段与后处理
------------------------------------------------------------------------

6.1 目标的立体声统计
    - side/mid = 0.0894（全曲）；16 s 窗复算 0.0894。
    - L/R 相关系数 = 0.9842。
    - 四频段相干性：
        实验 B 全曲：[0.969, 0.973, 0.960, 0.944]
        本次 0–16 s：[0.970, 0.970, 0.959, 0.949]
      两者差异来自窗长/解码，量级一致。
    - L/R 互相关峰值在 lag 0 ms，NCC 0.9842；
      交叉谱相位斜率约 0.0017 ms，R²=0.009。
      这说明目标不是“固定延时/Haas”式的左右错位（若为 3 ms 延时，
      相位斜率应约 3 ms 且 R² 高）。
      限制：MP3 joint stereo 会破坏部分相位关系，相位检验只能作探索性证据。

6.2 SF2 是 mono，宽度不可能来自采样
    - 579 条真实采样全部 mono，0 条 stereo-linked；
    - program 0 的 10 个采样全部 mono；
    - FluidSynth dry 的 side/mid 精确为 0；
    - TiMidity/SF2 dry 的 side/mid 仅 0.0163（接近单声道，可能是轻微声道/
      数值差异），远低于目标 0.0894。
    因此实验 B 提出的“目标可能是 SF2 的立体声采样变体”不成立。
    宽度只能来自：引擎混响、外部混响/立体声处理、或编码/母带处理。

6.3 混响能否匹配目标的全局立体声统计？
    能，但不是唯一解。
    FluidSynth 混响扫描（4 level × 3 width，CC91=127）：
      最佳 L=0.50, W=0.8：
        side/mid 0.0886（目标 0.0894）
        L/R corr 0.9847（目标 0.9842）
        coherence [0.974,0.973,0.971,0.970]
      MP3 128k 后：
        coherence [0.972,0.972,0.961,0.940]
        目标 [0.969,0.973,0.960,0.944]
      几乎逐项重合。但该设置的六事件 attack 只有 0.117，
      与目标的 TiMidity 类起音不符。
    TiMidity Freeverb 扫描（G,8…72，利用实验 B 已有渲染）：
      G,32：side/mid 0.0769；MP3 后 coherence [0.986,0.981,0.973,0.964]
      G,40：side/mid 0.0950；MP3 后 coherence [0.977,0.972,0.960,0.946]
      目标：0.0894；[0.969,0.973,0.960,0.944]
      G,40 的 side/mid 略高 6%，但中高频相干性几乎重合；
      G,32 的宽度略窄、相干性略高。
    SF2 + TiMidity：
      G,32：side/mid 0.0799；MP3 后 [0.985,0.981,0.972,0.961]
      G,40：side/mid 0.0976；MP3 后 [0.977,0.971,0.957,0.944]
    结论：
      - 目标的全局立体声统计可以被“中等 Freeverb + MP3”解释；
      - G,32–40 是最接近的区间；
      - 但全局统计不是唯一指纹：FluidSynth L0.50 W0.8 也能匹配，
        所以不能据此单独判定引擎/混响品牌。

6.4 MP3 会不会凭空制造宽度？
    不会。
    - 把 TiMidity/PAT dry（side/mid 0.0009）编码成 MP3 128k 再解码：
      side/mid = 0.00005；L/R corr ≈ 1；相干性仍接近 1。
    - MP3 128k 对已有混响的渲染：side/mid 基本不变，
      高频段相干性下降约 0.01–0.03。
    因此：
      - 目标的 0.0894 不是 MP3 joint stereo 凭空产生的；
      - MP3 能解释一部分“高频相干性偏低”，但不能解释宽度本身。

6.5 “短时立体声处理”（Haas/延时）能否解释？
    不能作为主解释。
    - 用 SF2 dry 构造 R = L + 0.18×delay(L, 3 ms)：
        side/mid 0.0898（与目标几乎相同）
        L/R corr 0.9840（与目标几乎相同）
        但 M→S 的 10.7 ms 因果 FIR 可预测性 R² = 1.000，
        且 FIR 峰值在 3 ms；
    - 目标：
        M→S 的 10.7 ms FIR R² = 0.139，
        峰值在 10.6 ms（滤波器边缘，无明确延时峰）；
        L/R 互相关峰值在 lag 0；
    - FluidSynth 混响的 R² = 0.113；
      FluidSynth 合唱的 R² = 0.016。
    读法：
      - 目标与“长混响/去相关”的 R²（0.11–0.14）接近；
      - 与“简单 Haas/延时”的 R²（1.00）完全不同；
      - 所以目标的宽度更像混响/去相关处理，而不是一个固定的短延时。
    限制：10.7 ms FIR 只能排除“短 FIR 可描述的简单处理”，
    不能排除更复杂的短混响/全通网络；R²=0.139 是“低可预测性”，
    不是“证明是混响”。

6.6 尾段：目标到底是不是“淡出”？
    目标尾段（50 ms 窗、10 ms 步长、16.1–17.8 s 线性拟合）：
      mid 斜率 -2.108 log10/s；side 斜率 -2.029 log10/s；
      两者接近，但 mid/side 比值随时间上升：
        15.5 s ≈ 0.095
        15.75 s ≈ 0.098
        16.0 s ≈ 0.156
        16.5 s ≈ 0.509
        17.0 s ≈ 0.473
        17.5 s ≈ 0.523
    对照：
      PAT dry：mid -2.066；side ≈ 0（15.5–16.5 s 比值 0.001–0.002；
                 17.5 s mid 接近零，比值失真为 0.389，不可用）
      FluidSynth dry：mid -2.264
      FluidSynth rev：mid -1.342；side -0.823；比值 0.253→0.987
      TiMidity/SF2 G,32：mid -1.465；side -0.881；比值约 0.12→0.57
      FluidSynth revscan L0.50 W0.8：mid -1.464；side -0.823；比值 0.18→1.00
    关键受控实验：
      把目标的 mid 衰减包络（15.0–18.0 s，归一化后）乘到 FluidSynth rev
      渲染上，再拟合 16.1–17.8 s：
        mid -3.449；side -2.930；差值 -0.519
      目标差值：-2.108 − (-2.029) = -0.079。
      一个共同的乘法包络会给 mid 和 side 加上相同的斜率，
      因此不改变两者的斜率差（-0.519 仍是 -0.519）；
      它不能把 -0.519 变成 -0.079。
    结论：
      - “整体淡出掩盖了混响尾的 mid/side 不同速衰减”这一假设不成立；
      - 目标尾段的绝对衰减更像干声（PAT dry -2.066 / FS dry -2.264），
        而不是 FluidSynth 默认混响尾（-1.34/-0.82）；
      - 但 mid/side 比值从 0.10 升到 0.50，说明仍有相对更持久的 side
        成分（混响/空间处理），只是绝对电平被干声/衰减主导；
      - 因此目标更像“短/弱混响 + 干声主导的尾段”，
        而不是“长 Freeverb 尾 + 整体淡出”。
    重要混淆：
      实验 B 的 MIDI 最后和弦 note-off 在 16.8–17.0 s，而目标在 16.0 s
      之后 mid 已快速下降；目标最后和弦可能更短/更早释放。
      因此尾段差异不能全部归因于混响，MIDI 时值/踏板是未受控变量。
      这也是为什么本报告不把尾段当作“判定引擎”的主证据。

6.7 立体声/后处理结论
    - 宽度不是采样自带（SF2 全 mono）；
    - 不是 MP3 凭空产生；
    - 不是简单 Haas/固定延时；
    - 与“中等混响/去相关处理”一致，G,32–40 + MP3 能匹配全局统计；
    - 尾段不支持“FluidSynth 默认长混响 + 整体淡出”；
    - 最相容的两阶段流程：TiMidity 类引擎渲染干声 → 外部混响/立体声处理
      → MP3 128k。此流程是“相容”，不是“已证明”。


7. 五个最终区分（逐项给证据强度）
------------------------------------------------------------------------

7.1 底层 PCM 采样是否同源？
    是。强度：强。
    证据：10/10 acpiano、12/12 britepno；长度/采样率/根音相同；
    PCM 相关 ≥0.99999997；统一 -6.00 dB；loop 字节→帧换算一致；
    残差可由缩放+舍入解释。
    限制：非逐位相同；黑八侧文件未取得。

7.2 SF2 转换是否引入新的声学特征？
    PCM：否。强度：强。
    预设/元数据：是。强度：强（解析+作者自述）。
    可听后果：引擎依赖。强度：中–强（2×2 对照）。
    FluidSynth 2.6.3 会把 SF2 渲染成明显更慢的起音/更快的持音衰减；
    TiMidity++ 2.15.0 渲染得更接近 PAT。
    因此不能笼统说“SF2 转换毁了音色”；应说“SF2 增加了包络/衰减元数据，
    其可听效果取决于引擎”。

7.3 哪一种渲染引擎更符合目标？
    TiMidity++/GUS 类。强度：强（起音时延/峰值）。
    FluidSynth 2.6.3 不符合。强度：强。
    限制：FluidSynth 2.6.3 ≠ 2013 年 FluidSynth 1.x；
    未测试其他 SF2 引擎（BASSMIDI、SynthFont、VirtualMIDISynth 等）。

7.4 是否存在能够解释全部事件的统一渲染管线？
    有“一致但不精确”的统一设置。强度：中。
    最佳类：TiMidity + acpiano/SF2 + Freeverb G,32–40 + MP3 128k。
    一套全局设置可把六事件压到 mean 4.2–4.9 dB、max 6.8–7.6 dB；
    没有逐事件调参。
    但不能声称“完整管线成立”：残差仍高于 MP3/重采样底噪，
    且 MIDI 力度/时值/踏板未知。

7.5 这些结果能否进一步缩小原始制作软件和 MIDI 来源范围？
    能缩小引擎类，不能确定具体软件/MIDI 来源。强度：中。
    - 引擎类：TiMidity++/GUS 风格，而非 FluidSynth 2.6.3；
    - 流程类：干声渲染 + 外部混响/立体声处理 + MP3，相容；
    - 时间线：2013 编码器 vs 2015 SF2 vs 2022 CDN，存在硬约束；
    - MIDI：仍未知；六事件不是独立样本，不能据此反推唯一 MIDI 文件；
    - 黑八的 SF2 说法：与 PCM 同源一致，但未被哈希证实；
      若目标制作于 2013 年，则 2015 SF2 不可能，只能是 PAT。

7.6 对“历史版本调查”的处理
    用户第 7 条要求：仅当 SF2 与现有 PAT 存在无法解释的采样差异时，
    才调查 EAWPATS 10、EAWPATS 12、EAWPlus 等历史版本。
    本次 10/10 采样差异全部可由“-6 dB 缩放 + 16-bit 舍入 + loop 字节/帧
    单位”解释；没有无法解释的 PCM 差异。
    因此：未触发历史版本扩展调查；未调查 EAWPATS 10、EAWPlus。
    现有 PAT 包已定位为 EAWPATS 12（changelog 最后版本），
    SF2 的 PCM 与它一致，版本链已经足够。


8. 对实验 B 报告的勘误（同时追加到 B 报告末尾）
------------------------------------------------------------------------

8.1 F4 的 H2–H8 例外
    B 报告 §4 H1 的表述“6/6 事件、两套 MIDI、4 个谐波范围，acpiano 都优于
    britepno”（以及 §3.3 的表）不成立。
    实际：F4（349.23 Hz）的 H2–H8 范围：
      acpiano 5.52 dB vs britepno 4.45 dB → britepno 更好 1.07 dB。
    其余 23/24 个“事件×谐波范围”单元格是 acpiano 更好；
    例外只有 F4 的 H2–H8。
    正确写法：“24 个单元格中 23 个 acpiano 更好；唯一例外是 F4 的 H2–H8。”

8.2 事件独立性
    B 报告的“6/6 事件”容易被读成 6 次独立重复。实际：
      - 只有 4 个不同音高（F4、E5、B4、C5）；B4 出现 3 次；
      - 按采样区只有 2 个：F4→507(d#3)，其余 5 个→508(c#4)；
      - held-out（B4_9.56、B4_12.81、C5_14.81）是时间分段，
        不是独立音高/独立采样外推。
    正确写法：“6 个事件实例、4 个音高、2 个采样区；其中 5 个实例共享
    同一采样 508；held-out 只验证时间外推，不验证音高/采样独立性。”
    这不会推翻“acpiano 与目标一致”的方向，但会降低统计强度。

8.3 对照准确率 0.60 的适用范围
    B 报告 §3.7 已经写了“总准确率 0.60；声学钢琴对 16/16 = 1.00”，
    这个限定是正确的；需要补的是对外引用时的适用范围：
    “5-patch 对照准确率 0.60”只适用于该 5 个音色的小库，
    不能作为方法的一般准确率，也不能直接套到目标。
    实际：
      - 声学钢琴对（acpiano vs britepno）16/16 全对；
      - 混淆只发生在 epiano2/synpiano → epiano1；
      - 0.60 是包含 3 个电钢琴音色的总体准确率。
    正确写法：“在 5-patch 库中总体 0.60；声学钢琴二分类 16/16；
    混淆集中在电钢琴组。”

8.4 PAT loop 单位错误
    B 报告把 PAT 的 loop_start/loop_end 当成“采样帧”，实际是“字节偏移”。
    对 16-bit mono PCM，帧 = 字节 ÷ 2。
    因此 B 报告的 loop 长度全部偏大一倍：
      acpiano：报告 0.0127–0.1945 s → 修正 0.0064–0.0973 s；
      britepno：报告 0.0085–0.1212 s → 修正 0.0042–0.0606 s。
    修正后与 SF2 的 loop 帧偏移一致（多数精确，少数差 1–2 帧），
    这反而加强了同源结论。

8.5 “立体声采样变体”假设被否定
    B 报告 §3.8/H3 提出目标宽度“更可能来自立体声采样（如 SF2 变体）”。
    C 已确认：SF2 579 条真实采样全部 mono，0 条 stereo-linked；
    program 0 的 10 个采样全部 mono；FluidSynth dry side/mid=0。
    因此该假设不成立。宽度来自混响/后处理/编码，不是采样。

8.6 “整体淡出掩盖混响尾”假设不成立
    B 报告把“(c) 整体淡出掩盖了混响尾的 mid/side 不同速衰减”列为可能解释。
    C 的受控实验：把目标包络乘到 FluidSynth rev 上，mid/side 斜率差
    仍为 -0.519，而目标是 -0.079；共同乘法包络不改变斜率差。
    因此 (c) 不成立。目标尾段更像“干声主导 + 较短/较弱混响”，
    但受 MIDI 音符时值混淆，不能进一步定量。

8.7 “TiMidity 管线应降级”的措辞
    B 报告因 PAT/TiMidity 残差 4.6–9.3 dB 而建议“TiMidity 管线降级”。
    C 的交叉检验显示：
      - 同一 SF2，TiMidity 起音 0.567 vs FluidSynth 0.131；
      - TiMidity/SF2 dry 的 mean 4.21，低于 TiMidity/PAT dry 的 4.71
        （也低于 TiMidity/PAT rev32 的 4.58）。
    因此应改为：“TiMidity 引擎方向得到加强；精确管线（力度/混响/后处理）
    仍未闭合，不能把残差全部归因于引擎。”
    不是“TiMidity 被否定”，而是“精确管线未证明”。

8.8 尾段斜率数值的差异
    B 报告：mid -2.703、side -2.320 log10/s；
    C 复算（50 ms 窗/10 ms 步长/16.1–17.8 s）：mid -2.108、side -2.029。
    差异来自窗长、频带、解码/拟合区间；量级一致，但不应把 B 的数值
    当作唯一标准。建议后续统一使用 C 的可复现参数，或在引用时注明方法。

8.9 “残差 2.4–4.8 dB”与 C 的 mean 4.2–5.3 dB
    B 的 2.4–4.8 dB 是逐事件范围（expA MIDI 的某个设置），
    C 的 4.2–5.3 dB 是六事件 mean（不同 MIDI/设置）。
    两者不是同一统计量，不能直接比较；引用时应说明“逐事件 vs 均值”。


9. 局限
------------------------------------------------------------------------

9.1 没有黑八侧文件/哈希，无法证明“同一份 SF2”。
9.2 没有取得 2015/2018 原始包；GitHub 2022 副本是唯一实物。
9.3 FluidSynth 2.6.3 不是 2013 年时代的 1.x；引擎结论不能外推到所有版本。
9.4 TiMidity++ 2.15.0 的 SF2 支持不一定完整实现所有 generator；
    它可能忽略了 initialAttenuation 或部分包络，因此“TiMidity/SF2 接近 PAT”
    既可能是引擎行为，也可能是 SF2 支持不完整。两者在本实验内不能完全分离。
9.5 没有 BASSMIDI、SynthFont、VirtualMIDISynth 等其他 SF2 引擎对照。
9.6 MIDI 力度、时值、踏板未知；尾段和重叠音受此影响。
9.7 目标 MP3 的编码器是 LAME3.98.2；本实验用当前 ffmpeg 的 libmp3lame，
    版本不同，MP3 退化底噪不能逐位对齐。
9.8 六事件只有 4 个音高、2 个采样区；统计独立性有限。
9.9 没有原始工程、DAW、音序器文件；不能确定具体制作软件。
9.10 没有 2013 年 TiMidity/FluidSynth 的二进制复现；时间线只能做约束，
     不能做“2013 年现场复刻”。


10. 复现与文件清单
------------------------------------------------------------------------

10.1 工具版本（记录于 results/manifest.json）
    FluidSynth 2.6.3
    TiMidity++ 2.15.0
    ffmpeg（当前环境版本，libmp3lame）
    Python 3 + numpy + scipy

10.2 关键脚本（scripts/expC/）
    parse_sf2.py                SF2 RIFF 解析
    compare_sf2_pat.py          SF2 vs PAT 逐采样同源比较
    render_fs_matrix.py         FluidSynth 4 MIDI × 4 效果矩阵
    unified_compare.py          统一参数六事件评分
    final_metrics.py            全局 side/mid、相干性、持音、尾段、Haas 扫描
    render_rev_scan.py          FluidSynth 混响 4×3 有限扫描
    stereo_predictability.py    M→S 10.7 ms FIR 可预测性 + L/R 互相关
    render_timidity_sf2.py      TiMidity 渲染同一 SF2 并评分
    tim_sf2_hold.py             TiMidity/FluidSynth 持音包络对比
    tim_reverb_scan.py          TiMidity Freeverb G,8…72 的立体声统计
    mp3_coh.py                  MP3 128k 对立体声统计的影响
    attack_lag.py               起音包络最佳滞后/峰值时刻
    make_manifest.py            哈希与清单

10.3 关键结果（results/expC/）
    sf2_structure.json          SF2 结构、preset/instrument/sample
    sample_homology.json        SF2 vs acpiano/britepno 逐采样
    fs_render_matrix.json       FluidSynth 16 文件矩阵
    unified_compare.json        统一参数六事件评分
    final_metrics.json          全局立体声/持音/尾段/Haas
    revscan.json                FluidSynth 混响扫描
    stereo_predictability.json  M→S FIR、L/R 互相关
    tim_sf2_compare.json        TiMidity/SF2 评分
    tim_sf2_hold.json           持音包络、TiMidity/SF2 vs TiMidity/PAT
    tim_reverb_scan.json        TiMidity Freeverb 扫描
    mp3_coh.json                MP3 对照
    attack_lag.json             起音滞后/峰值
    tail_slopes.json            尾段 mid/side 斜率
    tail_ratio.json             尾段 mid/side 比值
    manifest.json               全部文件哈希/工具版本

10.4 关键复现命令
    # SF2 解析
    PYTHONPATH=. python3 scripts/expC/parse_sf2.py

    # 同源比较
    PYTHONPATH=. python3 scripts/expC/compare_sf2_pat.py

    # FluidSynth 矩阵（示例：dry）
    fluidsynth -ni -F out.wav -T wav -r 48000 -g 1.0 \
      -o synth.reverb.active=0 -o synth.chorus.active=0 \
      data_external/eawpats/eawpats.sf2 experiments/MIDI/expC/full_v90_cc91.mid

    # FluidSynth 混响扫描（示例：L=0.50 W=0.8）
    fluidsynth -ni -F out.wav -T wav -r 48000 -g 1.0 \
      -o synth.reverb.active=1 -o synth.chorus.active=0 \
      -o synth.reverb.level=0.50 -o synth.reverb.width=0.8 \
      data_external/eawpats/eawpats.sf2 experiments/MIDI/expC/full_v90_cc91.mid

    # TiMidity + SF2（示例：G,40）
    timidity -Ow -o out.wav -s 48000 --output-stereo -EFreverb=G,40 \
      -x 'soundfont data_external/eawpats/eawpats.sf2' \
      experiments/MIDI/expB/full_v90.mid

    # 统一评分
    PYTHONPATH=. python3 scripts/expC/render_timidity_sf2.py

10.5 哈希
    目标 MP3      MD5 c6289c44f81267ac6a5b0b99053c61ed
                  SHA256 44c139d9ccd6096ce729ebee8109d57d40c00aef5beea6fe62796ad12008177e
    SF2           34,300,668 bytes
                  SHA256 dc11abae7f39240c7b25f67549e9c2fc424f6106ed0358cf80a9d4c628d9b3b3
                  MD5 3d0c3171dbeea09d7362b4e59b5dfcc8
    7z            22,836,886 bytes
                  SHA256 677e80be076c29cdb1afb29162a3dbd1108340f21b266a0a2c8c32c032b6a99e
                  MD5 243e10a4fb8473dadddfebaf6ab5dda1
    全部脚本/渲染/日志/JSON 的 SHA256 见 results/manifest.json。


11. 一句话总结
------------------------------------------------------------------------
底层 PCM 已确认同源：eawpats.sf2 的钢琴就是 EAWPATS 12 acpiano 的
“-6 dB + 舍入”副本；SF2 转换改的是包络/衰减元数据，不是采样；
目标更像 TiMidity++/GUS 风格引擎（快速起音、GUS 循环持音），
而不是 FluidSynth 2.6.3；一套 TiMidity + 中等 Freeverb + MP3 的全局设置
可以一致地解释全部六事件，但残差仍有 4–7 dB，不能称为完整复刻；
结果把“制作软件/引擎类”缩小到 TiMidity/GUS 风格，但没有确定具体软件、
没有确定 MIDI 来源，也没有用哈希证明黑八实际使用的那份 SF2。
========================================================================
