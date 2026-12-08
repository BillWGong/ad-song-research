# 《广告の小曲》音源取证、音色库鉴定与渲染管线研究报告

**研究者**：BillWGong（失传媒体中文维基用户 billwgong）  
**报告日期**：2026-12-06（v1.0）；2026-12-08（v2.0 追加 D–I）  
**版本**：v2.0（2026-12-08）；v1.0 原文与 `v1.0` 标签保留  
**引用建议**：BillWGong. 《广告の小曲》音源取证、音色库鉴定与渲染管线研究报告, v2.0, 2026-12-08.  
**许可**：正文采用 CC BY 4.0；实验脚本采用 MIT。第三方音频、视频、MIDI 与音色库不随本仓库再分发，见 [sources.md](sources.md)。

> v2.0 保留 v1.0 第 1–12 章原文与实验 A/B/C 结论，追加实验 D–I、勘误与 2026-12-08 的研究状态；不开展新实验，不扩大检索范围。文中所有“支持/不支持/未证实”均按证据强度表述；不把相似听感、有限对照或阴性检索包装成突破。v1.0 的固定引用仍可通过 `v1.0` 标签取得。

**目录**：[摘要](#摘要) · [1 背景](#1-研究背景与目的) · [2 取证](#2-目标音频文件取证) · [3 编码器](#3-编码器与年代分析) · [4 结构](#4-音乐结构分析) · [5 实验A](#5-实验-a真实-midi-渲染复核) · [6 实验B](#6-实验-b底层采样特征鉴定) · [7 实验C](#7-实验-csoundfont-转换谱系) · [8 穿山甲](#8-穿山甲广告资源相关调查) · [9 结论](#9-综合结论) · [10 维基勘误](#10-对失传媒体中文维基现有词条的勘误建议) · [11 参考与复现](#11-参考资料与实验复现) · [12 一句话总结](#12-一句话总结v10保留原文) · [13 实验D](#13-实验-d历史制作工具与原始-midi-深度溯源) · [14 实验E](#14-实验-emock-素材包来源与上游追踪) · [15 实验F](#15-实验-f历史音频检索与-ef-冲突复核) · [16 实验G](#16-实验-g创作来源midi-指纹与自动伴奏模板) · [17 实验H](#17-实验-h音乐生成机制逆向工程) · [18 实验I](#18-实验-iimpro-visor-历史伴奏算法定向验证) · [19 v2.0 综合结论](#19-v20-综合结论与研究状态)

---

## 摘要

1. **目标音频**是穿山甲（Pangle）广告素材链路中的一段 48 kHz、双声道、128 kbps、18.084 s 的 MP3，`MD5 c6289c44f81267ac6a5b0b99053c61ed`，与 2023-04-19 B 站广告合集视频中的两处录音近乎逐字节同源（1 s 窗口 NCC 0.995）。
2. **底层采样**：`eawpats.sf2` 的 program 0 与 EAWPATS 12 的 `acpiano.pat` 十层采样 **10/10 同源**；PCM 相关 ≥0.99999997，统一增益 0.501187（−6.00 dB），loop 点按“PAT 字节偏移 ÷ 2 = SF2 帧偏移”换算一致。SF2 不是新录音，也不是另一架钢琴。
3. **SF2 转换**只改变增益/量化与预设包络（attack 3.90 ms、decay 40.0 s、sustain −30 dB、release 1.21 s、+5.2 dB 初始衰减补偿），不改 PCM；全部 579 条真实采样为 **mono**，没有立体声链接。
4. **引擎**：同一 SF2 的对照显示，TiMidity++ 2.15.0 的起音、持音与目标同量级；FluidSynth 2.6.3 的起音峰值比目标晚约 60 ms，不符。WildMIDI 0.5.1 不加载 SF2，其 PAT 渲染起音相关仅 0.044，也不符。目标更像 **TiMidity/GUS 风格**，而不是 FluidSynth 2.6.3。
5. **统一管线**：一套全局设置（TiMidity + EAWPATS 钢琴 + 中等 Freeverb G,32–40 + MP3 128k）能一致地解释全部六个事件实例，但六事件平均残差仍有 4.2–4.9 dB、最大 6.8–7.6 dB。结论是 **“管线类成立、精确参数未闭合”**，不是“已复刻”。
6. **立体声宽度**不是采样自带，也不是 MP3 凭空产生，也不是简单 Haas/固定延时；与“干声渲染 + 外部混响/去相关处理”的两阶段流程相容。
7. **时间线**只能给约束：编码器构建窗口 2013-06-24/25（Lavf55.10.100）、SF2 公开发布 2015-12-24、CDN Last-Modified 2022-08-08。三者都不是音乐创作时间；若作品确为 2013 年制作，则 2015 年的 SF2 不可能被使用，只能用 GUS PAT。
8. **未解决**：原作者、作曲者、原始 MIDI、黑八实际使用的 SF2 文件哈希、具体制作软件，均未确认。

### v2.0 更新摘要（2026-12-08）

v2.0 保留以上 v1.0 摘要与第 1–12 章原文，追加 D–I。新增结论按证据强度概括如下：

- **D（平台角色与编码链）**：目标文件是穿山甲 Renderer 物料中心 `AUDIO` mock 分支的默认值；三个 CDN 桶于 2022-08-08 11:33:55–11:36:18 UTC 同步出现同一 MD5；音频功能进入 Renderer 的实测窗口为 2022-03-30 至 2023-07-25。目标 MP3 的 `Lavf55.10.100` / `LAME3.98.2` 只说明旧 FFmpeg+LAME 转码链，不是创作时间。
- **E（兄弟素材）**：Material Center mock 机制可追溯到 2020 年编辑模式 demo；`game.mp4` 已确认为《诛仙手游》“大梦天华”官方天华职业 CG 的重编码，波形 NCC 0.9425、chroma 0.9707。目标音频与兄弟素材没有已证实的共同上游；正常广告 JSON 没有直接触发 mock 的路径。
- **F（历史音频与冲突复核）**：清点 449 个媒体文件并补齐 38 个短查询；未发现早于 2023-04-19 的强匹配。B 站 `BV1Gs4y1d7t6` 在 38.220625 s、79.970 s 的 1 s 窗口 NCC 分别为 0.964953、0.995406，支持局部录音同源；实验 E 对该视频“不是同一录音”的判断撤回，但不等于逐字节一致或证明历史换源。
- **G（原曲/MIDI/模板检索）**：完成 Lakh MIDI 子集 17,256 个文件的遍历（17,182 成功评分，99.57%）；最高候选 Eurythmics《Here Comes the Rain Again》综合分 0.407，逐小节音高重合仅 0.057–0.235，不构成原曲。早期指纹互相匹配仅 1 个命中，说明其阴性结果不可靠，已修订。MMA v16.06、ChordPulse 默认模板均无辨识度匹配；不能据此排除完整 Lakh 或所有历史版本。
- **H（生成机制）**：42 个可检测攻击全部落在 120 BPM 的 0.25 s 网格，偏差中位 3.0 ms、最大 6 ms；和声为 Dm7/Dm9 → G7/G9 → Cmaj7/C6，低音 D–G–C–C；8 小节有 7 种节奏型。严格量化支持数字编排/量化处理，但无法区分人工 MIDI、量化演奏、规则生成或练习 MIDI。
- **I（Impro-Visor）**：核查 2019 年 Impro-Visor 10.2 源码与 145 个发行样式；swing 样式会把八分反拍推后 25–83 ms，直拍样式无法产生目标的逐小节起音集合。未发现有效对应；不排除自定义样式、后期量化或未测历史版本。
- **状态**：A–I 暂告一段落，结论为 **Suspended / Unresolved**；原始曲名、作者、制作软件、原始 MIDI/工程与进入穿山甲前的来源仍未解决。

---

## 1. 研究背景与目的

### 1.1 媒体的获取状态与来源问题

目标音频当前可从穿山甲/CDN 公开地址直接取得：

```
https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/static/audio_material.mp3
```

2026-12-06 HEAD 复核为 HTTP/2 200，`content-length: 289965`，`content-type: audio/mpeg`，`etag` 等于文件 MD5。该地址位于广告物料中心的静态资源路径下，文件名 `audio_material.mp3` 是平台侧的通用命名，不含曲名、作者、版权或 MIDI 元数据。文件 ID3 只有 `TSSE=Lavf55.10.100`，尾部含 `LAME3.98.2`，没有标题、艺术家、专辑或注释字段。

因此，“从哪里拿到文件”已经解决；“这段音乐是谁做的、用什么做、原始 MIDI 是什么”仍未解决。公开可得的只是平台分发后的成品字节，不是工程文件或原始素材。

### 1.2 此前社区调查与音色鉴定

此前的社区调查（包括用户“黑八即幽默”的频谱与音色比对）提出了两个方向性判断：

- 目标是一段 **独奏钢琴**、约 **120 BPM**、8 小节循环的广告配乐；
- 音色接近 **EAWPATS** 系列，尤其是 `acpiano`，并进一步指向 `EAWPats.sf2` 与 SoundFont/TiMidity 类渲染。

同时，社区曾把“44.1 kHz、左右声道相关 1.00000、假立体单声道”描述为“母带”属性。本轮复核发现，这组属性对应的是 **2025-12-14 网易云再上传**，不是 48 kHz 的穿山甲原始文件。这一区分是后续所有声学结论的前提。

社区还提供了拂晓_Music 的五线谱 JPG（8 小节、4/4、♩=116）与手写简谱 JPG（1=C、4/4、♩=112），以及黑八的频谱标注（B4 @12.78 s、F4 @6.78 s）。这些材料是“人耳/谱面线索”，不是可下载的原始 MIDI；本报告只把它们当作交叉校验，不作为音符真值。

### 1.3 本次独立复核的目的

本轮不复述社区结论，而是把它拆成三个可检验的假说：

| 假说 | 内容 | 本报告对应实验 |
|---|---|---|
| H1 | 目标使用 EAWPATS `acpiano` 采样族 | 实验 B、实验 C |
| H2 | 目标使用 TiMidity++ 类引擎渲染 | 实验 B、实验 C |
| H3 | 存在一条完整的“MIDI → GUS/SF2 → 引擎 → 48 kHz → MP3”管线 | 实验 A/B/C 联合 |

目标不是“证明黑八对/错”，而是回答：**采样是否同源、转换是否引入新特征、哪种引擎更像、是否存在统一管线、能否缩小制作软件与 MIDI 来源范围。**

---

## 2. 目标音频文件取证

### 2.1 CDN 原始资源

| 项目 | 值 |
|---|---|
| URL | `https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/static/audio_material.mp3` |
| HTTP 状态（2026-12-06） | HTTP/2 200 |
| Content-Length | 289,965 bytes |
| Content-Type | audio/mpeg |
| ETag | `"c6289c44f81267ac6a5b0b99053c61ed"`（等于 MD5） |
| Last-Modified | `Mon, 08 Aug 2022 11:33:55 GMT` |
| CDN 缓存状态 | `TCP_HIT`；`x-tos-response-time: Fri, 27 Nov 2026 10:10:07 GMT` |

### 2.2 文件级哈希与音频属性

| 项目 | 值 |
|---|---|
| 大小 | 289,965 bytes |
| MD5 | `c6289c44f81267ac6a5b0b99053c61ed` |
| SHA-256 | `44c139d9ccd6096ce729ebee8109d57d40c00aef5beea6fe62796ad12008177e` |
| 容器/编码 | MP3；ID3 `TSSE=Lavf55.10.100`；尾部 `LAME3.98.2` |
| 采样率 | 48,000 Hz |
| 声道 | 2（立体声） |
| 比特率 | 128 kbps |
| 时长 | 18.084 s |

### 2.3 立体声统计

| 指标 | 值 | 说明 |
|---|---|---|
| 左右声道相关系数 | 0.984025 | 全曲 |
| side/mid | 0.0894（实验 B 重算；早期 0.0898） | 不是假立体 |
| L/R 相干性（50–200 Hz） | 0.969 | 实验 B 全曲 |
| L/R 相干性（200–800 Hz） | 0.973 | 同上 |
| L/R 相干性（800–2500 Hz） | 0.960 | 同上 |
| L/R 相干性（2500–6000 Hz） | 0.944 | 同上 |
| L/R 互相关峰值 | lag 0 ms，NCC 0.9842 | 无固定延时峰 |

这组数据说明：目标有真实但较窄的立体声宽度，左右高度相关，且不是“左右样本完全相同”的假立体。

### 2.4 与网易云 44.1 kHz 版本的差异

社区所称“母带”文件实际是网易云节目再上传：

| 项目 | 网易云 ADSONG.wav | 穿山甲原始文件 |
|---|---|---|
| 实际容器 | MP3（扩展名 .wav） | MP3 |
| 采样率 | 44,100 Hz | 48,000 Hz |
| 声道 | 2 | 2 |
| 比特率 | 320 kbps | 128 kbps |
| 时长 | 18.599 s | 18.084 s |
| 编码器 | Lavf58.76.100 | Lavf55.10.100 + LAME3.98.2 |
| 大小 | 761,028 bytes | 289,965 bytes |
| MD5 | `f330deeb70dcef0af1095746ea4bfb64` | `c6289c44f81267ac6a5b0b99053c61ed` |
| SHA-256 | `785ce8caf5111b543574c301d091ba5f79ea9b5faa2475fd9920a75a2501aeb2` | `44c139d9...08177e` |
| L/R 相关 | 1.000000 | 0.984025 |
| side/mid | 0 | 0.0894 |
| 与目标波形 | 16 s NCC 0.983，lag 0.0835 s | — |

网易云元数据：`title=广告的小曲`、`artist=Mn_miY`、`album=喜欢的`；解密 163 key 得 `programId=3709588533`、`musicId=3328467461`、`djId=3400843517`、`radioId=979875251`、`createTime=1765659822167`（2025-12-14，Asia/Shanghai）。

**结论**：网易云版是同一录音的再编码，但被做成了左右完全相同的假立体单声道；“44.1 kHz、L/R=1.00000”只能描述这个 2025 年再上传，不能描述 48 kHz 原始文件。

### 2.5 Last-Modified 的证据局限

`Last-Modified: 2022-08-08 11:33:55 GMT` 是 CDN/TOS 对象的修改时间声明，可能来自对象入库、覆盖上传、缓存刷新或平台迁移。它不能证明：

- 2022-08-08 当天有人公开播放或上传该曲；
- 该曲创作/制作于 2022 年；
- 2022 年之前不存在更早版本。

同样的教训来自历史 JS：`renderer/99093f/index.js` 内容与 2020 年 Bitdefender 报告记录的 MD5 一致，但当前 `Last-Modified` 是 2022-03-11。可见 CDN 日期会被后续操作刷新，不能替代代码/音频历史日期。

---

## 3. 编码器与年代分析

### 3.1 完整标识

- ID3 `TSSE`：`Lavf55.10.100`
- 文件尾：`LAME3.98.2`

`Lavf55.10.100` 是 FFmpeg 的 libavformat 版本号，不是“FFmpeg 55.10.100”这种独立产品版本；它对应 FFmpeg 2.x 时代的库版本。

### 3.2 历史版本与源码提交

对公开 FFmpeg 源码的 `libavformat/version.h` 比对得到：

| 提交 | `MAJOR/MINOR/MICRO` |
|---|---|
| `bc35df29c1` | 55 / 10 / 100 |
| `a92fbe1` | 55 / 10 / 101 |

因此 `Lavf55.10.100` 只存在于这两个提交之间的时间窗，约 **28.6 小时**，落在 **2013-06-24/25**。这是本报告能给出的最硬的编码器构建窗口。

`LAME3.98.2` 属于 LAME 3.98 系列（2008 年前后）。LAME 的官方源码发布在 SourceForge 的 LAME 项目；本项目未取得 3.98.2 对应的源码提交/构建哈希，因此 **不给出提交号，也不把 LAME 版本用于年代推断**，只把它当作编码链指纹。

### 3.3 四种时间必须分开

| 时间类型 | 本项目证据 | 能证明什么 | 不能证明什么 |
|---|---|---|---|
| 编码器版本出现时间 | FFmpeg 提交 `bc35df29c1`–`a92fbe1`，2013-06-24/25 | 该版本库在此时存在 | 音频在此时编码 |
| 程序编译时间 | 同上（构建窗口） | 某个 FFmpeg 构建可能编译于此 | 该构建被用于本文件 |
| 音频编码时间 | 无独立时间戳 | 只能说不早于所用构建 | 具体编码日期 |
| 音乐创作时间 | 无任何直接证据 | 未知 | 2013 年或 2022 年 |

关键逻辑：**旧构建可以在多年后继续使用**。2013 年的 FFmpeg 完全可能在 2015、2018 甚至 2022 年仍被某条转码流水线调用。因此“Lavf55.10.100”只能把“编码器来源”限定到 2013 年构建，不能把“作品”限定到 2013 年。

`LAME3.98.2` 与 `Lavf55.10.100` 的组合说明编码链是“旧版 FFmpeg 调用旧版 LAME”，这在批量转码/老工具链中常见，也不能单独证明创作年代。

---

## 4. 音乐结构分析

### 4.1 速度、拍号、小节

| 项目 | 值 | 证据强度 |
|---|---|---|
| BPM | 120 | 已验证（低频谱自相关在 2.000/4.011/6.000 s 出现峰值） |
| 每小节 | 2.000 s | 已验证 |
| 拍号 | 4/4 | 高置信推断（与 2 s/小节、社区谱面一致） |
| 小节数 | 8 | 已验证（8 × 2 s = 16 s） |
| 调性 | C 大调 | 高置信推断（听感/谱面/和声功能） |
| 和声 | ii–V–I 循环（Dm–G–C 功能） | 推断；首小节可用 Dm9 排列解释 |
| 配器 | 独奏钢琴（左手低音） | 已验证（20–80 Hz 几乎无能量；无鼓点瞬态；无独立贝斯） |

需特别说明：社区谱面标注 ♩=116 / ♩=112，与实测 120 BPM 不一致；本报告以音频实测的 120 BPM 为准，不把谱面速度当作真值。

### 4.2 首和弦与和声排列

实验 A 对开头 0.10–0.55 s 的分析显示：

- 目标首和弦质心 927.5 Hz；
- `acpiano` 的 D2+C3 两音渲染 NCC=+0.4576，质心 1051.7 Hz；
- `britepno` 的同一两音 NCC=+0.2697，质心 1426.4 Hz；
- 完整 Dm9 排列（D2/A2/C3/E3/F3/A3/C4/E4/F4）的 `acpiano` 质心 907.8 Hz，已接近目标。

这说明“首和弦不是单纯 D2+C3，而是更完整的 Dm9 排列”是一个合理推断；但它仍是推断，不是从原始 MIDI 得到的真值。

### 4.3 有效演奏、尾音与静音

| 区间 | 时间 | 说明 |
|---|---|---|
| 有效演奏 | 0–16.0 s | 8 小节，最后一个和弦在 16 s 附近 |
| 尾音/衰减 | 16.0–约 17.8 s | 50 ms 窗 RMS 从 0.0778 降到接近 0 |
| 文件结束 | 18.084 s | 末尾接近数字静音（约 1e-5） |

目标尾段是 **淡出**，不是“自然混响尾”：15.75 s 仍有 0.0778，16.0 s 降到 0.0328，17.25 s 接近 0。实验 B 的 MIDI 最后和弦 note-off 在 16.8–17.0 s，而目标在 16.0 s 后已快速下降，说明目标的最后和弦可能更短/更早释放。**MIDI 时值/踏板是未受控变量**，不能把尾段差异全部归因于混响或采样。

### 4.4 为什么不能仅凭自然尾音证明“不是更长曲目的截取/重渲染”

- 文件末尾有明显淡出，淡出会掩盖原始尾音长度；
- 18.084 s 的 MP3 时长包含编码器 padding，不等于音乐自然结束；
- 若原曲更长，截取者在 16–18 s 做淡出，也会得到同样“自然衰减”的外观；
- 若原曲被重新渲染/母带处理，尾音形状会再次改变；
- 因此“有自然尾音”既不能证明它是完整独立作品，也不能证明它不是更长曲目的片段。它只能说明当前文件在 18.084 s 内结束。

---

## 5. 实验 A：真实 MIDI 渲染复核

### 5.1 目的与环境

实验 A 回答一个有限问题：**在 48 kHz 原始文件上，用 EAWPATS 钢琴 + TiMidity 渲染一份“近似转录 MIDI”，能否同时复现目标的频谱、起音、衰减与立体声宽度？**

| 项目 | 设置 |
|---|---|
| 引擎 | TiMidity++ 2.15.0 |
| 音色 | EAWPATS `acpiano.pat`、`britepno.pat`（另有 epiano1/epiano2/synpiano 作对照） |
| 采样率 | 48,000 Hz |
| 输出 | 16-bit 立体声 |
| MIDI 来源 | 从目标音频用 acpiano 频谱模板做 NNLS 得到的近似转录（约 144 个强音符），**不是原始 MIDI** |
| 力度 | 50/70/90/110，以及按音符幅度映射的 vmap（40–105） |
| 混响 | Freeverb 0/32/64/96/127 |
| 特殊 MIDI | 首和弦 D2+C3、加 CC64 踏板、完整 Dm9 排列 |

### 5.2 主要数据

| 指标 | 目标 | acpiano | britepno |
|---|---|---|---|
| 全曲波形 NCC | — | +0.1436 | −0.1030 |
| log-mel 距离 | — | 0.8949 | 0.8925 |
| 频谱质心 | 877.5 Hz | 904.8 Hz | 1320.5 Hz |
| 四频段能量（0–200/200–800/800–2500/2500–8000 Hz） | [0.0921, 0.6079, 0.2918, 0.0073] | [0.0759, 0.6307, 0.2842, 0.0073] | [0.1764, 0.5570, 0.2338, 0.0312] |
| 首和弦 NCC | — | +0.4576 | +0.2697 |
| 力度 110 质心 | — | 951.5 Hz | 1556.6 Hz |
| 完整 Dm9 质心 | — | 907.8 Hz | — |
| 衰减（首和弦） | −0.264 /s | −1.571 /s | −1.206 /s |
| 完整 Dm9 衰减 | −0.264 /s | −1.051 /s | — |
| crest factor | 4.38 | 4.61 | 4.52 |

Freeverb 扫描：side/mid≈0.09（G,32）时 decay=−1.599/s；要把 decay 拉到 −0.26/s 需要 side/mid≈0.27（G,127 时 decay=−0.92/s）。**没有档位能同时匹配目标的衰减与立体声宽度。**

### 5.3 实验 A 的结论与后续修正

实验 A 的结论是：

- `acpiano` 的频谱质心、频段平衡、首和弦 NCC 明显优于 `britepno`，是当时最接近的已测音色；
- 但简单 TiMidity + Freeverb 不能复现目标的“慢衰减 + side/mid”组合；
- 因此不能把“EAWPATS acpiano”写成已证实事实，只能写“最接近的候选，未完全复现”。

后续实验对 A 的修正（必须与 A 一起阅读）：

1. **“目标衰减很慢/远慢于 acpiano”被撤回。** 实验 B 在 0.12–0.80 s 事件窗内发现衰减斜率极不稳定（受新音符起音/重叠支配），无法复现 A 的慢衰减；干净尾段 16.1–17.8 s 的衰减反而比 acpiano dry 更快，且尾段是淡出，不能作为采样衰减证据。
2. **“立体声宽度可能来自立体声 SF2 变体”被否定。** 实验 C 确认 `eawpats.sf2` 579 条真实采样全部 mono，program 0 的 10 个采样全部 mono，FluidSynth dry 的 side/mid 精确为 0。
3. **“简单 Freeverb 不能匹配”仍成立，但解释改变。** 实验 C 显示目标宽度更像混响/去相关处理，而不是简单 Haas；中等 Freeverb + MP3 可以匹配全局立体声统计，但尾段仍不像长混响。
4. **“acpiano 是最接近的已测音色”被实验 B 加强。** B 用六事件谐波包络、两套 MIDI、阳性/阴性对照，把 H1 从“有限相容”提升到“中等偏强支持”。

---

## 6. 实验 B：底层采样特征鉴定

### 6.1 独立转录方法

为避免“用 acpiano 模板找 acpiano”的循环论证，实验 B 使用两套不依赖目标音色的方法：

1. **无模板谐波梳 NNLS**：在 65–3500 Hz 上按候选 F0 的整数倍谐波建模，做非负最小二乘，得到 264 个音符事件；
2. **无模板谐波和显著度**：直接在窄带谐波位置计算显著度，得到 245 个事件。

两套方法与实验 A 的 153 个强音符直接逐音匹配率不高（13.3% / 30.6%），原因是峰值阈值与时间网格不同，而不是同一套音符的复制。但六个目标事件在两种方法中都被检出；B4/F4 还与黑八标注（B4 @12.78 s、F4 @6.78 s）在 ±40 ms 内一致。

### 6.2 音符事件选择

| 集合 | 事件 | 音高 | 时间 |
|---|---|---|---|
| 探索集 | F4_6.82 | 65（F4） | 6.824 s |
| 探索集 | E5_6.31 | 76（E5） | 6.306 s |
| 探索集 | B4_4.81 | 71（B4） | 4.810 s |
| 验证集 | B4_9.56 | 71（B4） | 9.560 s |
| 验证集 | B4_12.81 | 71（B4） | 12.811 s |
| 验证集 | C5_14.81 | 72（C5） | 14.810 s |

0–8 s 与 8–16 s 不是简单重复（lag 0 的 NCC=0.2231），所以后半段是音乐上独立的验证材料；但它 **不是独立音高样本**：六个事件只有 4 个不同音高，B4 出现 3 次。

按 EAWPATS/`eawpats.sf2` 的采样区映射：

- F4（65）→ 采样 507（d#3，root 63），向上 2 半音；
- E5（76）、B4（71）×3、C5（72）→ 采样 508（c#4，root 73），分别 +3、−2、−1 半音。

即 **6 个事件实例只覆盖 2 个采样区，其中 5 个共享采样 508**。任何“6/6 一致”都应降级为“6 个事件实例一致，其中 5 个共享同一采样”。

### 6.3 阳性/阴性对照

对照方法：把已知音色的整曲渲染当作“目标”，经过两种退化，再用与目标完全相同的事件特征和最近邻规则识别源音色：

- D1：48 kHz → MP3 128k → 48 kHz；
- D2：48 kHz → 44.1 kHz → MP3 128k → 48 kHz。

5 patch × 4 模式 × 2 采样率 = 40 个退化对照：

| 源音色 | 正确识别 |
|---|---|
| acpiano | 8/8 |
| britepno | 8/8 |
| epiano1 | 8/8 |
| epiano2 | 0/8（全部判为 epiano1） |
| synpiano | 0/8（全部判为 epiano1） |
| **总准确率** | **0.60** |
| **声学钢琴二分类（acpiano vs britepno）** | **16/16 = 1.00** |

正确音色的谐波包络误差 0.5–2.3 dB；错误声学音色 8.5–14.7 dB；目标对 acpiano 的误差 2.4–4.8 dB（实验 A MIDI）/ 4.6–9.3 dB（独立 MIDI）。目标的误差高于“同音色同条件退化”的 1.0–1.5 dB，但仍明显低于“错误声学音色”的范围。

**适用范围**：0.60 只适用于这 5 个音色的小库，不是方法的一般准确率，不能直接套到目标；对外引用时必须同时给出“声学钢琴对 16/16”。

### 6.4 谐波包络、局部波形、起音、相位、衰减

**谐波包络（H2–H12，dB re H1；每 patch 取全部渲染条件最优）**

实验 A 的 MIDI：

| 事件 | acpiano | britepno | 其他三族 |
|---|---|---|---|
| F4_6.82 | 4.82 | 6.78 | 33.56 |
| E5_6.31 | 2.42 | 9.39 | 42.23 |
| B4_4.81 | 4.01 | 11.06 | 36.52 |
| B4_9.56 | 2.91 | 10.41 | 46.82 |
| B4_12.81 | 2.98 | 10.78 | 48.91 |
| C5_14.81 | 4.37 | 8.67 | 50.85 |

独立转录重建的 MIDI：

| 事件 | acpiano | britepno |
|---|---|---|
| F4_6.82 | 4.61 | 8.25 |
| E5_6.31 | 6.04 | 13.21 |
| B4_4.81 | 7.21 | 9.59 |
| B4_9.56 | 7.73 | 15.74 |
| B4_12.81 | 6.43 | 23.05 |
| C5_14.81 | 9.30 | 16.54 |

谐波范围稳健性（acpiano vs britepno，H2–6 / H2–8 / H2–12 / H2–16）：

| 事件 | acpiano | britepno |
|---|---|---|
| F4 | 1.13 / 5.52 / 4.82 / 4.24 | 4.48 / 4.45 / 6.78 / 9.00 |
| E5 | 1.77 / 1.74 / 2.42 / 2.13 | 6.77 / 6.55 / 9.00 / 9.00 |
| B4_4.81 | 3.76 / 3.83 / 4.01 / 3.99 | 4.41 / 4.02 / 9.00 / 9.00 |
| B4_9.56 | 3.52 / 3.04 / 2.91 / 2.91 | 5.67 / 5.95 / 9.00 / 9.00 |
| B4_12.81 | 2.21 / 2.46 / 2.98 / 2.71 | 5.04 / 5.26 / 9.00 / 9.00 |
| C5 | 2.47 / 2.94 / 4.37 / 4.20 | 5.43 / 5.68 / 8.67 / 8.58 |

**勘误（实验 C）**：原文“在全部 6 事件、全部 4 个谐波范围上 acpiano 都优于 britepno”不成立。24 个“事件×谐波范围”单元格中 23 个 acpiano 更好；唯一例外是 **F4 的 H2–H8：acpiano 5.52 vs britepno 4.45，britepno 更好 1.07 dB**。9.00 是“该谐波缺失”的上限值，不是真实误差。

**平均排名（1=最好）**

| 指标 | 实验 A MIDI | 独立 MIDI |
|---|---|---|
| profile | acpiano 1.00 / britepno 2.00 | acpiano 1.00 / britepno 2.00 |
| attack | 1.33 / 1.67 | 1.83 / 2.17 |
| decay | 1.83 / 2.17 | 3.17 / 2.33（反向） |
| phase | 2.17 / 1.33（反向） | 2.17 / 1.83（反向） |
| wave | 1.00 / 2.00 | 1.00 / 2.00 |

解释：谐波包络与局部波形一致、且对转录方法稳健地指向 acpiano；相位指标偏向 britepno，独立 MIDI 的衰减指标也偏向 britepno，这是 **反向证据**，说明“acpiano”不是全指标一致，不能单独定案。

**起音瞬态与引擎校准**

| 条件 | 目标对候选的平均起音相关 |
|---|---|
| acpiano tim_dry | 0.579 |
| acpiano tim_rev32 | 0.561 |
| acpiano tim_rev96 | 0.422 |
| acpiano wm_dry | 0.044 |
| acpiano wm_rev | 0.045 |
| britepno tim_dry | 0.386 |
| britepno wm_dry | 0.237 |

校准：源 acpiano → vs acpiano tim_dry 1.000；vs acpiano wm_dry −0.045；vs britepno tim_dry 0.509。源 britepno → vs britepno tim_dry 0.998；vs acpiano tim_dry 0.521。

→ 起音包络能清楚区分引擎（TiMidity vs WildMIDI 相关≈0），但不能单独区分 acpiano 与 britepno（交叉相关≈0.5）。目标 0.58/0.04 的格局支持“TiMidity 风格”，不足以单独证明 acpiano。

**循环特征（阴性结果）**

长音渲染中 H1–H4 包络的调制谱峰都在 2.18 Hz 左右，没有出现在 patch 的 loop 频率（5.1–65.4 Hz）；目标六事件调制峰在 4.26/5.68 Hz，对应音符/拍子速率。→ 在这些 GUS patch 的渲染里，loop 周期被交叉淡化/包络掩盖，本方法 **不能** 用“循环周期”做采样同源鉴定。这是明确的阴性结果。

**各阶谐波衰减**

事件窗 0.12–0.80 s 的目标衰减斜率极不稳定（例如 F4：−0.03, −1.61, −0.44, −0.37, −0.57, −0.30；B4_4.81：0.30, 0.31, −0.17, 1.17, 0.72, −1.96），原因是窗口内有新音符起音和重叠，衰减被编曲而非采样包络支配。因此实验 A 的“目标衰减远慢于 acpiano”在这类窗口里不可复现。

干净尾段（16.1–17.8 s，整曲 RMS，log10/s）：

| 条件 | 斜率 |
|---|---|
| 目标 | −2.703 |
| acpiano tim_dry | −2.096 |
| acpiano tim_rev32 | −1.481 |
| acpiano tim_rev96 | −1.156 |
| acpiano tim_dry + pedal | −0.489 |
| britepno tim_dry | −2.491 |
| britepno tim_rev32 | −1.472 |

→ 目标尾段衰减比 acpiano dry 更快，而不是更慢；但它是淡出，所以既不能支持“慢衰减”，也不能反证采样衰减。“慢衰减”应从已确认结论中移除。

### 6.5 全局管线与三个假说

四频段能量（0–200/200–800/800–2500/2500–8000 Hz）：

| 条件 | 频段能量 | L1 距离 |
|---|---|---|
| 目标 | [0.117, 0.760, 0.119, 0.003] | — |
| acpiano tim_dry | [0.122, 0.768, 0.107, 0.003] | 0.025 |
| acpiano rev32 | [0.120, 0.779, 0.099, 0.003] | 0.042 |
| britepno dry | [0.302, 0.597, 0.081, 0.021] | 0.404 |
| britepno rev32 | [0.305, 0.600, 0.075, 0.020] | 0.409 |

频谱质心：目标 494.8 Hz；acpiano 475–490 Hz；britepno 481–504 Hz → 质心不具判别力。

| 假说 | 判定 | 主要依据 |
|---|---|---|
| H1 EAWPATS 音色 | **支持（中等偏强）** | 6/6 事件、两套 MIDI、4 个谐波范围中 23/24 单元格 acpiano 更好；对照 16/16；频段距离 0.025–0.042 vs 0.40+ |
| H2 TiMidity 引擎 | **部分支持（低–中等）** | 起音 0.58 vs WildMIDI 0.04；side/mid 0.077–0.095 vs WildMIDI 0.007；但引擎间谐波差 4.56 dB ≈ 残差 4.58 dB |
| H3 完整管线 | **不成立为精确管线** | 目标尾段 side/mid 同速衰减，Freeverb 的 side 明显更慢；残差高于 MP3 退化底噪 |

### 6.6 本节必须保留的修正

- “6/6 事件”不是 6 次独立重复：4 个音高、2 个采样区，5/6 共用采样 508；held-out 只验证时间外推。
- F4 的 H2–H8 是唯一例外，不能写“全部范围 acpiano 全优”。
- 对照 0.60 只是 5-patch 库总体，声学钢琴对是 16/16。
- PAT loop 值在实验 B 中被当作“帧”，实际是“字节偏移”；loop 长度应减半（acpiano 0.0064–0.0973 s；britepno 0.0042–0.0606 s）。
- “目标衰减慢”已撤回；“尾段可证明采样/混响”不成立。

---

## 7. 实验 C：SoundFont 转换谱系

### 7.1 EAWPATS 12 与 eawpats.sf2 的历史来源

**EAWPATS（GUS patch 集）**：由 Eric A. Welsh 编译，源自 Gravis Ultrasound 时代的公开 patch 归档。压缩包内 `copyrigh.txt` 明确说明：

- 整套为 “fameware”，非商业使用需署名，不得转售；
- 除 Analog drumset、pistol/pistol2、machgun1 等少数文件外，其余 patch “fully public domain as far as I know”；
- `acpiano.pat` 属于可公开使用/需署名的范围。

本项目的 PAT 包来自 `data_external/eawpats/eawpats.zip`（32,032,699 bytes，SHA-256 `19087fa4a40e25ec39a09cffcc9f775fc22d88bc971a7a9831e075cdae2ee1e3`），changelog 最后一条为 `[eawpats12]`，`acpiano.pat`/`britepno.pat` 日期 2002-04-10。因此版本定位为 **EAWPATS 12**（2002 最终版）。`acpiano.pat` SHA-256：`a3702d1febc474106babc76e3b498240b34ae2c815755de0843caa46d36552d0`。

**eawpats.sf2**：由 ZDoom 论坛用户 Bashe 转换并在 2015-12-24 发布（帖子 `https://forum.zdoom.org/viewtopic.php?t=50217`）。作者自述使用 Awave Studio 与 Viena，明确说：

> “Most of the changes involved volume tweaking as well as tweaking decay and release times for a lot of the instruments.”
>
> “The overall sound is a bit drier, given the release times are shorter mostly, and also considering the Timidity++ driver added a lot of reverb (at least for me) that's no longer there…”

本次取得的 SF2 来自 GitHub `jami223/eawpats`，commit `57ce08a2a0d6e308b3be57c2ebcdbe1c3fb45db8`（2022-11-15，提交说明 “Add files via upload / eawpats.sf2 soundfont”），仓库只有 1 个提交、1 个文件 `eawpats the soundfont.7z`。

| 文件 | 大小 | SHA-256 | MD5 |
|---|---|---|---|
| `eawpats the soundfont.7z` | 22,836,886 | `677e80be076c29cdb1afb29162a3dbd1108340f21b266a0a2c8c32c032b6a99e` | `243e10a4fb8473dadddfebaf6ab5dda1` |
| `eawpats.sf2` | 34,300,668 | `dc11abae7f39240c7b25f67549e9c2fc424f6106ed0358cf80a9d4c628d9b3b3` | `3d0c3171dbeea09d7362b4e59b5dfcc8` |

**版本不确定性（必须明确）**：

- 没有黑八侧的文件、哈希或下载记录；无法证明黑八实际使用的 SF2 与本次 GitHub 2022 副本逐字节相同。
- 没有取得 2015-12-24 首发包或 2018-02-07 补链包（原 Dropbox 链接在当前环境不可达）。
- SF2 内部 INFO 为空，没有 name/author/date/version 字符串；版本只能靠外部发布史与 PCM 比对推断。
- 因此本报告所有“SF2”结论，严格指 **GitHub `jami223/eawpats` @ `57ce08a` 的 `eawpats.sf2`**。

### 7.2 SF2 结构解析

| 项目 | 结果 |
|---|---|
| RIFF 结构 | LIST INFO（空）/ LIST sdta / LIST pdta |
| preset / instrument | 137 / 137 |
| sample header | 580 条（579 条真实采样 + 1 条终止记录） |
| 声道类型 | 579 条全部 mono；0 条 stereo-linked |
| program 0 | preset index 128，名称 `Acoustic Grand Pian`（截断） |
| preset → instrument | 1 个 zone → instrument 128 |
| instrument 128 | 10 个 zone，sampleID 502–511 |

program 0 的 10 个采样：

| idx | name | frames | rate | root | loop_rel（帧） | loop_len | type |
|---|---|---|---|---|---|---|---|
| 502 | C1(L) | 110,097 | 44,743 | 24 | 101,767–105,553 | 3,786 | mono |
| 503 | a0 | 106,797 | 44,100 | 33 | 96,035–99,241 | 3,206 | mono |
| 504 | d1 | 76,344 | 44,100 | 38 | 72,111–76,332 | 4,221 | mono |
| 505 | c2 | 60,169 | 44,100 | 48 | 59,830–60,167 | 337 | mono |
| 506 | f2 | 68,427 | 44,100 | 53 | 67,410–68,420 | 1,010 | mono |
| 507 | d#3 | 52,667 | 44,100 | 63 | 51,244–52,381 | 1,137 | mono |
| 508 | c#4 | 29,884 | 44,100 | 73 | 29,460–29,857 | 397 | mono |
| 509 | Nd pno | 54,613 | 43,851 | 83 | 41,848–46,112 | 4,264 | mono |
| 510 | 000014 | 61,345 | 44,100 | 91 | 41,012–41,293 | 281 | mono |
| 511 | 000010 | 47,239 | 44,100 | 96 | 28,418–28,818 | 400 | mono |

键区映射：0–28→502，29–35→503，36–42→504，43–50→505，51–57→506，58–67→507，68–77→508，78–86→509，87–93→510，94–119→511。

六个目标事件的落区：F4→507；E5、B4×3、C5→508。

**包络与 generator（每个 zone 相同）**：

| generator | 值 | 解释 |
|---|---|---|
| sampleModes | 1 | 连续循环 |
| attackVolEnv | −9603 tc | 3.90 ms |
| decayVolEnv | 6386 tc | 40.0 s（100 dB 标度） |
| sustainVolEnv | 300 cB | −30 dB |
| releaseVolEnv | 330 tc | 1.21 s |
| initialAttenuation | −52 cB | +5.2 dB |
| freqModLFO / freqVibLFO | −7666 tc | 约 0.0119 Hz，但无深度 |
| pan / filter / reverb send / chorus send | 缺省 | 中央 / 无低通 / 0 / 0 |

结论：SF2 没有立体声采样、没有内置声像、没有混响/合唱发送；宽度不可能来自 SF2 采样或预设。

### 7.3 PCM 同源性、增益与量化残差

逐样本比较 `eawpats.sf2` program 0 与 `acpiano.pat` 十层：

| layer | frames | rate | root | PAT loop（bytes） | SF2 loop（frames） | corr | gain |
|---|---|---|---|---|---|---|---|
| C1(L) | 110,097 | 44,743 | 24 | 203,534–211,106 | 101,767–105,553 | 0.99999998 | 0.501187 |
| a0 | 106,797 | 44,100 | 33 | 192,070–198,482 | 96,035–99,241 | 0.99999999 | 0.501187 |
| d1 | 76,344 | 44,100 | 38 | 144,222–152,664 | 72,111–76,332 | 0.99999999 | 0.501187 |
| c2 | 60,169 | 44,100 | 48 | 119,660–120,334 | 59,830–60,167 | 0.99999999 | 0.501188 |
| f2 | 68,427 | 44,100 | 53 | 134,820–136,840 | 67,410–68,420 | 0.99999999 | 0.501187 |
| d#3 | 52,667 | 44,100 | 63 | 102,488–104,762 | 51,244–52,381 | 0.99999999 | 0.501188 |
| c#4 | 29,884 | 44,100 | 73 | 58,920–59,714 | 29,460–29,857 | 0.99999999 | 0.501187 |
| Nd pno | 54,613 | 43,851 | 83 | 83,694–92,224 | 41,848–46,112 | 0.99999998 | 0.501187 |
| 000014 | 61,345 | 44,100 | 91 | 82,024–82,586 | 41,012–41,293 | 0.99999997 | 0.501188 |
| 000010 | 47,239 | 44,100 | 96 | 56,836–57,636 | 28,418–28,818 | 0.99999998 | 0.501188 |

- 长度、采样率、根音全部相同；
- 多数 loop 精确满足 SF2 = PAT/2；`Nd pno` 起点差 1 帧，属取整；
- 统一增益 0.501187–0.501188，即 −6.000 dB，不是逐样本归一化；
- PCM 相关 0.99999997–0.99999999。

**残差能否由“缩放 + 舍入”解释？** 能：

- 若 SF2 = round(PAT × 0.501187)，则 2×SF2 ≈ PAT × 1.002374；两者之差随幅度线性增长，满幅附近约 77.8 LSB。实测 2×SF2−PAT 最大值 49–79 LSB，均值 3.0–11.8 LSB；
- 以 0.501187 缩放后，SF2 与理想缩放 PAT 的残差最大 0.94–0.95 LSB，RMS 0.372–0.384 LSB（小于 1 个 16-bit 量化级）。

没有发现重采样、低通、去噪、重循环或换采样的痕迹。`britepno` 12/12 也全部同源（长度/采样率/根音相同，PCM 相关 0.99999995–0.99999999，同一增益），排除了“只有 acpiano 恰好相同”的偶然性。

**结论**：`eawpats.sf2` 的钢琴 PCM 是 EAWPATS 12 `acpiano` 的“−6 dB + 16-bit 舍入”副本。同源，但不是逐位相同。

### 7.4 TiMidity++、WildMIDI、FluidSynth 对照

| 维度 | TiMidity++ 2.15.0 | WildMIDI 0.5.1 | FluidSynth 2.6.3 |
|---|---|---|---|
| 读取 PAT | 是 | 是 | 否 |
| 读取 SF2 | 是（支持不完整） | 否 | 是 |
| 目标六事件 mean profile（dB re H1） | PAT dry 4.71；PAT G,32 4.58；SF2 dry 4.21；SF2 G,32 4.89 | acpiano dry 5.08；最佳 rev 4.96 | SF2 dry 5.29；rev 5.31；revscan 5.35 |
| 起音相关（目标 vs 渲染） | PAT dry 0.579；SF2 dry 0.567 | 0.044 | 0.131 |
| 起音峰值中位数 | 3.3 ms | — | 62.0 ms |
| side/mid | dry 0.0009–0.016；G,32 0.0769；G,40 0.0950 | 0.0065–0.0087 | dry 0；rev 0.1233；L0.50/W0.8 0.0886 |
| 持音 1–6 s 斜率（log10/s） | PAT −0.00014；SF2 −0.036 | — | −0.120 |
| 结论 | 最接近目标 | 不加载 SF2；PAT 渲染起音/宽度均不符 | 起音明显偏晚；宽度需大幅调参 |

**2×2 引擎/格式对照（关键控制）**

|  | TiMidity | FluidSynth |
|---|---|---|
| PAT acpiano | 4.71 / 0.579 | 不支持（不读 .pat） |
| SF2 eawpats | 4.21 / 0.567 | 5.29 / 0.131 |

读法：

- 同一引擎（TiMidity）、同为 dry 时，PAT 与 SF2 的 mean 只差 0.50 dB，起音相关只差 0.012；
- 同一文件（SF2）换引擎，mean 差 1.08 dB，起音相关差 0.436；
- 因此“起音不匹配”主要是引擎造成的，不是 SF2 转换造成的。

同引擎直接对比（TiMidity/SF2 dry vs TiMidity/PAT dry）：RMS 增益 0.521（约 −5.66 dB，接近 PCM 的 −6.00 dB）；六事件 profile 差异 mean 1.57 dB（0.95–2.42）；起音相关 mean 0.842（0.49–0.996）；80–3500 Hz 波形 NCC mean 0.982（0.973–0.992）。

**持音包络（note 69 保持 6 s）**

| 渲染 | 1.0 s | 2.0 s | 3.0 s | 4.0 s | 5.0 s | 6.0 s | 斜率（log10/s） |
|---|---|---|---|---|---|---|---|
| FluidSynth/SF2 | 0.00301 | 0.00228 | 0.00173 | 0.00131 | 0.00099 | 0.00076 | −0.120 |
| TiMidity/SF2 | 0.00099 | 0.00091 | 0.00084 | 0.00077 | 0.00071 | 0.00062 | −0.036 |
| TiMidity/PAT | 0.00182 | 0.00182 | 0.00182 | 0.00182 | 0.00182 | 0.00171 | −0.00014 |

绝对电平受 −6 dB PCM 增益与 initialAttenuation 影响，不能直接比较；比较的是斜率/形状。FluidSynth 严格执行 SF2 decay（约 −2.4 dB/s），TiMidity 只执行约 −0.72 dB/s，接近 PAT 的“几乎不衰减”。

### 7.5 立体声、尾段与后处理

**宽度不是采样自带**：SF2 579 条真实采样全部 mono；FluidSynth dry side/mid 精确为 0；TiMidity/SF2 dry 仅 0.0163。

**不是 MP3 凭空产生**：把 TiMidity/PAT dry（side/mid 0.0009）编码成 MP3 128k 再解码，side/mid=0.00005，L/R 相关≈1；MP3 只能让已有混响的高频相干性下降约 0.01–0.03。

**不是简单 Haas/固定延时**：用 SF2 dry 构造 R = L + 0.18×delay(L, 3 ms)，side/mid 0.0898、L/R 相关 0.9840，与目标几乎相同；但 M→S 的 10.7 ms 因果 FIR 可预测性 R²=1.000，FIR 峰值在 3 ms。目标 R²=0.139，峰值在 10.6 ms（滤波器边缘，无明确延时峰）；FluidSynth 混响 R²=0.113；合唱 R²=0.016。→ 目标更像长混响/去相关，而不是固定延时。

**尾段受控实验**：把目标 mid 衰减包络（15.0–18.0 s）乘到 FluidSynth rev 渲染上，再拟合 16.1–17.8 s：

- mid −3.449；side −2.930；斜率差 −0.519；
- 目标：mid −2.108；side −2.029；斜率差 −0.079。

一个共同的乘法包络会给 mid/side 加相同斜率，不改变斜率差；因此它不能把 −0.519 变成 −0.079。**“整体淡出掩盖混响尾”不成立。** 目标尾段更像“干声主导 + 较短/较弱混响”，但受 MIDI 音符时值混淆，不能进一步定量。

**混响能否匹配全局统计？** 能，但不是唯一解：

| 设置 | side/mid | L/R corr | 相干性（MP3 后） |
|---|---|---|---|
| 目标 | 0.0894 | 0.9842 | [0.969, 0.973, 0.960, 0.944] |
| FluidSynth L0.50/W0.8 | 0.0886 | 0.9847 | [0.972, 0.972, 0.961, 0.940] |
| TiMidity G,32 | 0.0769 | — | [0.986, 0.981, 0.973, 0.964] |
| TiMidity G,40 | 0.0950 | — | [0.977, 0.972, 0.960, 0.946] |
| TiMidity/SF2 G,32 | 0.0799 | — | [0.985, 0.981, 0.972, 0.961] |
| TiMidity/SF2 G,40 | 0.0976 | — | [0.977, 0.971, 0.957, 0.944] |

G,32–40 是最接近的区间；但 FluidSynth L0.50/W0.8 也能匹配全局统计，所以不能据此单独判定引擎/混响品牌。综合起音证据，TiMidity 类更合理。

### 7.6 为什么完整管线尚未闭合

统一参数下，六事件评分（每行一套全局设置，不逐事件调参）：

| 设置 | mean | max | attack | wave |
|---|---|---|---|---|
| PAT acpiano/tim_rev32/v90 | 4.58 | 7.10 | 0.561 | 0.524 |
| PAT acpiano/tim_dry/v90 | 4.71 | 8.06 | 0.579 | 0.509 |
| PAT acpiano/tim_G40/v90 | 4.76 | 6.90 | 0.545 | 0.527 |
| SF2 FluidSynth a_v90/dry | 5.29 | 7.02 | 0.131 | 0.537 |
| SF2 FluidSynth revscan L0.50/W0.8 | 5.35 | 6.82 | 0.117 | — |
| SF2 TiMidity dry | 4.21 | 7.62 | 0.567 | 0.516 |
| SF2 TiMidity G,32 | 4.89 | 6.84 | 0.589 | 0.535 |
| SF2 TiMidity G,40 | 5.17 | 7.36 | 0.586 | 0.537 |

六事件可以被同一套 TiMidity 类设置一致地解释，但 mean 残差 4.2–4.9 dB、max 6.8–7.6 dB，明显高于 MP3/重采样的 1.0–1.5 dB 退化底噪。因此是 **“管线类成立、精确参数未闭合”**，不是“已复刻”。

未闭合的原因（按可能性排序）：

1. **MIDI 力度/时值/踏板未知**：影响谐波比例、起音与尾段；
2. **混响/立体声后处理**：目标宽度需要额外空间处理，不同混响改变谐波包络平滑度与尾段；
3. **引擎/包络**：TiMidity vs FluidSynth 的起音时延与持音衰减差异；
4. **MP3 128k**：约 1.0–1.5 dB 谱形退化，不足以解释 4–7 dB；
5. **音色库版本**：PCM 同源已排除“另一架钢琴”，但不能排除某个未记录版本的细微 loop/包络差异；
6. **母带/增益/动态处理**：目标可能有整体压缩/限幅/淡出，影响绝对电平与尾段，但不改变 PCM 同源结论。

**历史版本调查未触发**：按用户第 7 条，仅当 SF2 与 PAT 存在无法解释的采样差异时才调查 EAWPATS 10、EAWPlus 等。本次 10/10 差异全部可由“−6 dB 缩放 + 16-bit 舍入 + loop 字节/帧单位”解释，因此 **未调查** EAWPATS 10/EAWPlus，也不扩展到无关音色库。

---

## 8. 穿山甲广告资源相关调查

### 8.1 Renderer、Package 与静态音频资源的关系

穿山甲广告物料中心的 Web renderer 通过 `package.json` 清单指向某次构建的 `index.js`。音频位于同一 `ad-pattern` 对象前缀下的静态路径：

```
/obj/ad-pattern/static/audio_material.mp3
```

代码关系（当前/2024/fallback 三份 JS 一致）：

```js
if (manager.useMockData) {
  switch (mediaType) {
    case AUDIO:
      return "https://" + CDN + "/static/audio_material.mp3";
  }
}
// 正常分支：
creative.dynamic_creative.material_center.find(...).value
```

`useMockData` 初始化为 `false`，当前入口另有 `false` 设置。同一 mock 分支还使用 `/vendor/images/game.mp4`、`/static/icon.png`、固定颜色值和文本“物料中心文本物料”。

### 8.2 已取得的历史版本与源码线索

| 时间/版本 | 证据 | 结果 |
|---|---|---|
| 2020-03-31 | Bitdefender 报告记录 renderer 1.0.124、`99093f`、JS MD5 `0f4eeff8f4ebfa230471c43dbf2e8bae` | 实取 `https://sf3-ttcdn-tos.pstatp.com/obj/ad-pattern/renderer/99093f/index.js`，245,135 bytes，MD5 完全相符；该 JS 中 `audio_material`/`useMockData`/`material_center` 字面串均为 0 次 |
| 2021-06-16 | EasyList issue #8119 | 只记录 `renderer/package.json` 地址，未记录本曲；证明清单路径当时已出现 |
| 2024-07-03 | Wayback `20240703045503` 的旧 CDN `renderer/package.json` | 恢复 renderer 1.0.553、build `0b9824`；`index.js` HTTP 200，1,286,455 bytes，MD5 `c1af1755b44c18c6a139efaadcaaddad`，引用 `/static/audio_material.mp3` |
| 当前 | 清单 renderer 1.0.2512、build 1.0.0.2512；另有 v3 3.0.1065 | 主 JS/fallback/2024 主 JS 均有 mock 分支；v3 主文件没有 `audio_material` 字面串 |

`99093f` 的当前 `Last-Modified` 是 2022-03-11，但内容与 2020 年报告记录一致，说明 CDN 日期会被后续操作刷新。同理，2024-07-03 的清单只能证明“不晚于该日期的版本包含引用”，不是首次引入日期。

### 8.3 真实源码证据与推测的边界

**可核对的事实**：

- 至少三个版本的 renderer JS 在 `useMockData` 的 AUDIO 分支返回 `static/audio_material.mp3`；
- 2024-07-03 的 package.json 与对应 `index.js` 字节可由 Wayback 与现网交叉验证（MD5 一致）；
- 2020 年历史 JS 的字节与 Bitdefender 报告记录一致，但该版本没有本曲字面串；
- `audio_material.mp3` 与 `game.mp4`、`icon.png` 同属 mock 素材组。

**仍是推测**：

- “生产环境在无 BGM 时自动读取同一地址”：当前 Web renderer 只有 mock 分支可证，未找到独立的生产分支字符串；
- “平台级默认 BGM”：可能来自另一个 SDK/版本，或对 mock 分支的解读，现有 Web renderer 不能证实；
- “renderer 存在时间 = 本曲使用时间”：不成立。renderer 引用只能给“不晚于某版本已引用”的上界，不能给首次使用/创作时间。

### 8.4 时间线不能等同

- 2020 年的 renderer 1.0.124 不含本曲字面串 → 不能据此说“2020 年还没有这首音乐”，只能说“该版本未发现直接引用”；
- 2024-07-03 的 renderer 1.0.553 含引用 → 只能证明“不晚于 2024-07-03 已在物料中心 mock 素材中”；
- 2023-04-19 的 B 站广告合集已出现该录音 → 证明“不晚于 2023-04-19 已在公开广告中传播”；
- 2022-08-08 的 CDN Last-Modified → 只证明对象在 2022 年已存在。

这几条时间线互相独立，不能合并成“制作时间”。

---

## 9. 综合结论

### 9.1 已验证事实

1. 目标文件可从 CDN 公开取得；大小 289,965 bytes；MD5/SHA-256 如 §2.2；48 kHz、双声道、128 kbps、18.084 s。
2. 目标 L/R 相关 0.984025，side/mid 0.0894；不是假立体。
3. 网易云 ADSONG.wav 是 44.1 kHz、320 kbps、18.599 s、Lavf58.76.100 的再上传；L/R 相关 1.000000、side/mid 0；createTime 2025-12-14；与目标 16 s NCC 0.983。
4. 目标 ID3 `TSSE=Lavf55.10.100`，尾部 `LAME3.98.2`。
5. `Lavf55.10.100` 对应 FFmpeg 提交 `bc35df29c1`–`a92fbe1` 之间约 28.6 小时窗口（2013-06-24/25）。
6. 目标 120 BPM、2 s/小节、8 小节、16 s 有效演奏；20–80 Hz 几乎无能量，无鼓点，独奏钢琴。
7. `eawpats.sf2` program 0 与 EAWPATS 12 `acpiano.pat` 10/10 采样同源：长度/采样率/根音相同、PCM 相关 ≥0.99999997、增益 0.501187、loop 字节→帧一致、残差 ≤0.95 LSB。
8. `britepno` 12/12 同样同源；SF2 转换是整库批量的，不是单曲特例。
9. `eawpats.sf2` 579 条真实采样全部 mono，0 条 stereo-linked；program 0 十个采样全部 mono。
10. SF2 program 0 包络：attack 3.90 ms、decay 40.0 s（100 dB 标度）、sustain −30 dB、release 1.21 s、initialAttenuation +5.2 dB；无 pan/filter/reverb/chorus send。
11. 2023-04-19 B 站视频（BV1Gs4y1d7t6）在 38.22 s 与 79.97 s 两处出现目标录音；1 s 窗口 NCC 0.995。
12. 2024-07-03 renderer 1.0.553/build 0b9824 的 `index.js` 含 `/static/audio_material.mp3`；字节与存档清单 MD5 一致。
13. CDN Last-Modified 为 2022-08-08 11:33:55 GMT；它不等于制作/首传时间。

### 9.2 获得实验支持的假说

1. **H1 底层采样**：目标使用 EAWPATS `acpiano` 采样族（中等偏强）。六事件谐波包络、两套 MIDI、阳性/阴性对照、频段平衡共同支持；但仍有相位/衰减反向指标，且不是字节级证明。
2. **SF2 同源**：黑八所说的 `EAWPats.sf2` 与实验 B 的 `acpiano.pat` 在 PCM 层同源（强）。SF2 不是另一架钢琴，也不是新录音。
3. **引擎类**：目标更像 TiMidity++/GUS 风格，而不是 FluidSynth 2.6.3（强，基于起音时延/峰值与持音斜率）。WildMIDI 0.5.1 不符（起音 0.044、宽度 0.007）。
4. **两阶段流程**：干声渲染 + 外部混响/去相关处理 + MP3 128k 与目标的立体声统计相容（中）。G,32–40 是最接近的混响区间。
5. **平台素材属性**：该音频是穿山甲物料中心 mock/预览素材组的一部分，至少在 2023-04-19 已进入公开广告（中–强）。

### 9.3 未得到支持的假说

1. **“目标宽度来自 SF2 立体声采样”**：否定。SF2 全 mono；FluidSynth dry side/mid=0。
2. **“简单 Haas/固定延时产生宽度”**：否定。目标 M→S FIR R²=0.139，Haas 为 1.000；目标互相关峰值在 lag 0。
3. **“MP3 joint stereo 凭空产生 0.089 宽度”**：否定。纯单声道渲染经 MP3 后 side/mid≈0.00005。
4. **“整体淡出掩盖了混响尾的 mid/side 不同速衰减”**：否定。共同乘法包络不改变斜率差（−0.519 vs 目标 −0.079）。
5. **“目标衰减很慢/远慢于 acpiano”**：撤回。事件窗内不可测；尾段是淡出，且比 acpiano dry 更快。
6. **“简单 TiMidity + Freeverb 就是完整管线”**：不成立为精确管线；只能成立为“部分特征相容”。
7. **“44.1 kHz、L/R=1.00000 是原始母带属性”**：否定。那是 2025-12-14 网易云再上传。
8. **“2013 年制作”**：不成立为事实。2013-06-24/25 只是编码器构建窗口。
9. **“renderer 存在时间 = 本曲使用时间”**：否定。2020 版无字面串，2024 版有引用，只能给上界。

### 9.4 尚无法确认的问题

1. 原作者、作曲者、版权方；
2. 原始 MIDI/工程文件；
3. 黑八实际使用的 `EAWPats.sf2` 文件哈希；
4. 具体制作软件/DAW/音序器；
5. 目标的确切力度、踏板、音符时值、混响参数；
6. 目标是否经过广告系统的母带/压缩/立体声后处理；
7. 目标是否为更长曲目的截取或重新渲染版本；
8. 首次公开上传/首次使用时间；
9. 2015/2018 原始 SF2 包与 2022 GitHub 副本是否逐字节相同；
10. 2013 年时代的 FluidSynth 1.x 是否会给出与 2.6.3 不同的结果。

### 9.5 对制作软件与 MIDI 来源范围的缩小

- **引擎类**：缩小到 TiMidity++/GUS 风格；FluidSynth 2.6.3 与 WildMIDI 0.5.1 均不符。
- **流程类**：缩小到“干声渲染 + 外部混响/立体声处理 + MP3”，而不是“立体声采样 + 长混响”。
- **音色类**：缩小到 EAWPATS 12 `acpiano` 采样族；SF2 与 PAT 的 PCM 同源。
- **时间类**：若作品确为 2013 年制作，则 2015-12-24 才发布的 SF2 不可能被使用，只能是 GUS PAT；若制作/转码在 2015 之后，则 PAT 与 SF2 都可能。现有证据不能判定。
- **MIDI 类**：仍未识别。六事件只覆盖 4 个音高、2 个采样区，不能据此反推唯一 MIDI 文件；Lakh clean 子集 17,256 条扫描未发现严格节奏一致的候选，但这是有限阴性检索，不是全库排除。

---

## 10. 对失传媒体中文维基现有词条的勘误建议

> 原则：保留此前社区搜寻者（黑八即幽默、拂晓_Music、词条编辑者等）的贡献；本报告是对具体技术表述的复核，不是对整个既有研究的否定。以下“原有表述”按现有词条/社区讨论的常见写法概括，不逐字引用。

| # | 原有表述 | 问题 | 支持修正的证据 | 建议 |
|---|---|---|---|---|
| 1 | “母带 44.1 kHz、L/R=1.00000、假立体单声道” | 把 2025 年网易云再上传当成了 48 kHz 原始文件 | 原始文件 48 kHz、L/R 0.984025、side/mid 0.0894；网易云 44.1 kHz、L/R 1.000000、side/mid 0、createTime 2025-12-14 | **可以修正**：明确区分两个文件；删除“原始母带假立体”的表述 |
| 2 | “使用 EAWPATS acpiano / EAWPats.sf2” | 把“最接近的已测采样族”写成已证实事实；未区分 PAT 与 SF2 版本 | 10/10 采样同源；六事件谐波/对照支持；但无黑八侧哈希、无原始 MIDI、残差 4–7 dB | **降低确定性**：写“最接近的已测采样族；SF2 与 PAT PCM 同源，但未证明黑八实际文件与引擎” |
| 3 | “TiMidity++ 管线” | 精确管线未闭合；FluidSynth 2.6.3 与 WildMIDI 均不符，但 TiMidity 也只是同量级 | 起音：TiMidity 0.567–0.579 vs WildMIDI 0.044 vs FluidSynth 0.131；mean 4.2–4.9 dB | **保留为假说**：写“与 TiMidity/GUS 风格相容，精确参数未证实” |
| 4 | “作品制作于 2013 年” | 把编码器构建窗口当成创作时间 | Lavf55.10.100 仅存在于 2013-06-24/25 的 28.6 小时窗口；旧构建可后用 | **可以修正**：改为“编码器构建窗口为 2013-06-24/25；编码/创作时间未知” |
| 5 | “目标是平台默认 BGM” | 只能证实 mock 分支引用 | 当前/2024/fallback 的 `useMockData` AUDIO 分支；生产分支 `material_center.value` 未证实 | **降低确定性**：写“物料中心 mock/预览素材；生产默认 BGM 未证实” |
| 6 | “目标衰减很慢，与 acpiano 不符” | 事件窗受重叠音污染；尾段是淡出 | 0.12–0.80 s 斜率极不稳定；16.1–17.8 s 目标 −2.70 vs acpiano dry −2.10；尾段淡出 | **撤回**：从确定结论移除，或写“未复现；尾段为淡出” |
| 7 | “目标宽度来自立体声采样/SF2 变体” | SF2 全 mono；dry 无宽度 | 579 条真实采样全 mono；FluidSynth dry side/mid=0；TiMidity dry 0.016 | **撤回**：写“宽度来自混响/后处理，不是采样” |
| 8 | “已找到/已排除某曲库来源” | 阴性检索范围和准确率有限 | FreePD 12 首、V.Fine 20/109、Incompetech 31 首、Lakh clean 17,256 条；Shazam 多窗口冲突为假阳性 | **降低确定性**：写“有限阴性覆盖，不构成全库排除” |
| 9 | “对照准确率 0.60” | 被当作方法一般准确率 | 0.60 仅 5-patch 库；声学钢琴对 16/16；混淆只在电钢组 | **可以修正**：同时给出适用范围与 16/16 |
| 10 | “6/6 事件独立验证” | 6 个事件只有 4 个音高、2 个采样区 | F4→507；E5/B4×3/C5→508；5/6 共享采样 508 | **可以修正**：写“6 个事件实例、4 个音高、2 个采样区；held-out 为时间外推” |
| 11 | “Lakh 全库已排除” | 只扫描 clean 子集 17,256 条 | 官方完整 Lakh 176,581 份；本轮未扫全量 | **可以修正**：写“clean 子集有限扫描，未发现严格节奏一致候选” |
| 12 | “2013 年 FFmpeg 证明作品年代” | 编码器时间 ≠ 创作时间 | 见 #4 | **可以修正**：分开四种时间 |

### 10.1 可以修正 vs 只能降低确定性

**可以较明确修正的**：

- 44.1 kHz/假立体“母带”归属（#1）；
- 2013 年“制作时间”（#4）；
- “宽度来自立体声采样”（#7）；
- “慢衰减”（#6）；
- 对照 0.60 的适用范围（#9）；
- 6/6 事件的独立性（#10）；
- Lakh 扫描范围（#11）。

**只能降低确定性、不能给唯一答案的**：

- EAWPATS acpiano 的具体文件/版本（#2）；
- TiMidity 管线的具体参数（#3）；
- 平台默认 BGM 的生产行为（#5）；
- 首次上传/首次使用时间；
- 作者、MIDI、制作软件。

### 10.2 对社区贡献的保留

- 黑八即幽默最早把方向指向 EAWPATS/SF2 与频谱特征，本报告在 48 kHz 原始文件上复核后，**方向得到支持**；需要修正的是“母带属性”“慢衰减”“立体声采样”等具体表述，不是其探索本身。
- 拂晓_Music 的谱面提供了 8 小节/4/4/和声功能的独立线索；其 ♩=116/112 与实测 120 BPM 不符，应视为抄谱误差，而不是对谱面工作的否定。
- 词条编辑者记录的 B 站 38–40 s 出现点，本轮补上了 79.97 s 的第二次出现；这是增量，不是否定。

---

## 11. 参考资料与实验复现

### 11.1 真实来源链接

| 来源 | 链接 | 用途 | 许可/再分发 |
|---|---|---|---|
| 目标音频 | `https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/static/audio_material.mp3` | 取证对象 | 平台素材，许可不明；**不随仓库再分发**，仅链接+哈希 |
| eawpats.sf2 仓库 | `https://github.com/jami223/eawpats` | SF2 文件来源 | 仓库无 LICENSE；**不再分发** |
| ZDoom 发布帖 | `https://forum.zdoom.org/viewtopic.php?t=50217` | SF2 作者自述/发布史 | 论坛内容，仅引用 |
| EAWPATS 原包 | 项目内 `eawpats.zip`（来源链接已失效，见下） | PAT 音色 | `copyrigh.txt`：fameware，非商业、需署名；**不再分发** |
| B 站视频 | `https://www.bilibili.com/video/BV1Gs4y1d7t6` | 2023-04-19 公开传播证据 | 平台内容，仅引用 |
| Bitdefender 报告 | `https://www.bitdefender.com/en-gb/blog/labs/infected-zoom-apps-for-android-target-work-from-home-users` | 2020 renderer 记录 | 仅引用 |
| EasyList #8119 | `https://github.com/easylist/easylist/issues/8119` | 2021 清单路径 | 仅引用 |
| Wayback 2024 清单 | `https://web.archive.org/web/20240703045503id_/https://sf3-ttcdn-tos.pstatp.com/obj/ad-pattern/renderer/package.json` | 2024-07-03 renderer 1.0.553 | 仅引用 |
| Lakh 官方说明 | `https://colinraffel.com/projects/lmd/` | MIDI 检索语料 | 仅引用 |
| V.Fine API | `https://pro-api.vfinemusic.com/web/music/list` | 阴性覆盖 | 仅引用 |

EAWPATS 原始下载：2015 年 Dropbox 原链已失效；2018-02-07 补链为 `https://www.dropbox.com/s/4hftbg8e0erf4fj/eawpats.zip?dl=0`，当前环境不可达。项目内使用的是 `data_external/eawpats/eawpats.zip`，SHA-256 `19087fa4a40e25ec39a09cffcc9f775fc22d88bc971a7a9831e075cdae2ee1e3`。

### 11.2 工具版本

| 工具 | 版本 |
|---|---|
| TiMidity++ | 2.15.0 |
| WildMIDI | 0.5.1 |
| FluidSynth | 2.6.3 |
| FFmpeg | 当前环境版本（libmp3lame） |
| Python | 3.x + numpy + scipy |
| 7-Zip | 7zz（解压 SF2） |

### 11.3 文件哈希

| 文件 | 大小 | SHA-256 / MD5 |
|---|---|---|
| 目标 `audio_material.mp3` | 289,965 | SHA-256 `44c139d9ccd6096ce729ebee8109d57d40c00aef5beea6fe62796ad12008177e`；MD5 `c6289c44f81267ac6a5b0b99053c61ed` |
| `eawpats.sf2` | 34,300,668 | SHA-256 `dc11abae7f39240c7b25f67549e9c2fc424f6106ed0358cf80a9d4c628d9b3b3`；MD5 `3d0c3171dbeea09d7362b4e59b5dfcc8` |
| `eawpats the soundfont.7z` | 22,836,886 | SHA-256 `677e80be076c29cdb1afb29162a3dbd1108340f21b266a0a2c8c32c032b6a99e`；MD5 `243e10a4fb8473dadddfebaf6ab5dda1` |
| `eawpats.zip`（PAT 包） | 32,032,699 | SHA-256 `19087fa4a40e25ec39a09cffcc9f775fc22d88bc971a7a9831e075cdae2ee1e3` |
| `acpiano.pat` | — | SHA-256 `a3702d1febc474106babc76e3b498240b34ae2c815755de0843caa46d36552d0` |
| `britepno.pat` | — | SHA-256 `f5e0172e9d56c1cc787a8d4d20f16bc97a7808de63804c1c07a77a4e1af4a043` |
| 网易云 `ADSONG.wav` | 761,028 | SHA-256 `785ce8caf5111b543574c301d091ba5f79ea9b5faa2475fd9920a75a2501aeb2`；MD5 `f330deeb70dcef0af1095746ea4bfb64` |
| 2024 renderer `index.js` | 1,286,455 | MD5 `c1af1755b44c18c6a139efaadcaaddad` |
| 2020 renderer `99093f/index.js` | 245,135 | MD5 `0f4eeff8f4ebfa230471c43dbf2e8bae` |

### 11.4 实验脚本

| 目录 | 脚本 | 用途 |
|---|---|---|
| `scripts/expB` | `patch_inventory.py` | 解析 `.pat`、采样率/loop/根音/采样哈希 |
| `scripts/expB` | `transcribe_independent.py` | 无模板谐波梳 NNLS + 谐波和显著度 |
| `scripts/expB` | `build_midi.py` | 生成 full/single/长音 MIDI |
| `scripts/expB` | `render_matrix.py` | TiMidity/WildMIDI × 5 patch × 模式 × 力度 |
| `scripts/expB` | `analyze_events.py` | 六事件局部特征与排名 |
| `scripts/expB` | `controls.py` | MP3 128k / 44.1k 退化对照 |
| `scripts/expB` | `independent_robustness.py` | 独立转录 MIDI 重建与复核 |
| `scripts/expB` | `global_compare.py` | 频段/质心/side-mid 全局比较 |
| `scripts/expB` | `engine_compare.py` | 引擎间差异与目标归属 |
| `scripts/expC` | `parse_sf2.py` | SF2 RIFF 解析 |
| `scripts/expC` | `compare_sf2_pat.py` | SF2 vs PAT 逐样本同源 |
| `scripts/expC` | `render_fs_matrix.py` | FluidSynth 4 MIDI × 4 效果 |
| `scripts/expC` | `unified_compare.py` | 统一参数六事件评分 |
| `scripts/expC` | `final_metrics.py` | 全局立体声/持音/尾段/Haas |
| `scripts/expC` | `render_rev_scan.py` | FluidSynth 混响 4×3 扫描 |
| `scripts/expC` | `stereo_predictability.py` | M→S FIR、L/R 互相关 |
| `scripts/expC` | `render_timidity_sf2.py` | TiMidity 渲染同一 SF2 |
| `scripts/expC` | `tim_sf2_hold.py` | 持音包络对照 |
| `scripts/expC` | `tim_reverb_scan.py` | TiMidity Freeverb G,8…72 |
| `scripts/expC` | `mp3_coh.py` | MP3 对立体声统计影响 |
| `scripts/expC` | `attack_lag.py` | 起音滞后/峰值 |

### 11.5 实验数据索引

| 文件 | 内容 |
|---|---|
| `results/expB/patch_inventory.json` | PAT 分层、采样率、loop、根音、采样哈希 |
| `results/expB/independent_notes_nnls.json` | 无模板 NNLS 264 事件 |
| `results/expB/independent_notes_salience.json` | 无模板显著度 245 事件 |
| `results/expB/event_analysis.json` | 六事件谐波/起音/相位/波形/衰减 |
| `results/expB/event_analysis_indep.json` | 独立 MIDI 复核 |
| `results/expB/controls.json` | 40 个退化对照 |
| `results/expB/engine_compare.json` | TiMidity/WildMIDI 引擎差异 |
| `results/expB/global_compare.json` | 频段/质心/side-mid/相干性 |
| `results/expC/sf2_structure.json` | SF2 结构、preset/instrument/sample |
| `results/expC/sample_homology.json` | SF2 vs acpiano/britepno 逐样本 |
| `results/expC/fs_render_matrix.json` | FluidSynth 16 文件矩阵 |
| `results/expC/unified_compare.json` | 统一参数六事件评分 |
| `results/expC/final_metrics.json` | 全局立体声/持音/尾段/Haas |
| `results/expC/revscan.json` | FluidSynth 混响扫描 |
| `results/expC/stereo_predictability.json` | M→S FIR、L/R 互相关 |
| `results/expC/tim_sf2_compare.json` | TiMidity/SF2 评分 |
| `results/expC/tim_sf2_hold.json` | 持音包络 |
| `results/expC/tim_reverb_scan.json` | TiMidity Freeverb 扫描 |
| `results/expC/mp3_coh.json` | MP3 对照 |
| `results/expC/attack_lag.json` | 起音滞后/峰值 |
| `results/expC/tail_slopes.json` | 尾段 mid/side 斜率 |
| `results/expC/tail_ratio.json` | 尾段 mid/side 比值 |
| `results/first_chord_waveform_test.json` | 实验 A 首和弦波形余弦 |
| `results/first_chord_two_note_fit.json` | 实验 A 两音拟合残差 |
| `results/pat_fit_summary.json` | 实验 A NNLS 转录摘要 |
| `results/inferred_notes.json` | 实验 A 推断音符 |

### 11.6 复现步骤

```bash
# 1. 准备外部数据（不随仓库再分发）
mkdir -p data_external/target data_external/eawpats
curl -L 'https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/static/audio_material.mp3' \
  -o data_external/target/audio_material.mp3
# 校验 SHA-256 应为 44c139d9...08177e
ffmpeg -i data_external/target/audio_material.mp3 -ar 48000 -ac 2 \
  data_external/target/target48.wav

# 2. EAWPATS：按 sources.md 的链接与哈希自行取得 eawpats.zip / eawpats.sf2，
#    放到 data_external/eawpats/；本仓库不再分发。

# 3. 运行示例（Python 依赖 numpy/scipy）
PYTHONPATH=scripts/expB python3 scripts/expB/patch_inventory.py
PYTHONPATH=scripts/expC python3 scripts/expC/parse_sf2.py
PYTHONPATH=scripts/expC python3 scripts/expC/compare_sf2_pat.py
```

FluidSynth 关键陷阱：`-R 0` 不会关闭混响（会被当成位置参数），必须用：

```bash
fluidsynth -ni -F out.wav -T wav -r 48000 -g 1.0 \
  -o synth.reverb.active=0 -o synth.chorus.active=0 \
  data_external/eawpats/eawpats.sf2 <midi>
```

SF2 的 gen16/gen15 缺省为 0，需在 MIDI 中加入 CC91/CC93 才能触发 FluidSynth 混响/合唱。

### 11.7 研究局限

1. 没有黑八侧文件/哈希，无法证明“同一份 SF2”。
2. 没有取得 2015/2018 原始包；GitHub 2022 副本是唯一实物。
3. FluidSynth 2.6.3 不是 2013 年时代的 1.x；引擎结论不能外推到所有版本。
4. TiMidity++ 2.15.0 的 SF2 支持不一定完整实现所有 generator；它可能忽略 initialAttenuation 或部分包络，“TiMidity/SF2 接近 PAT”既可能是引擎行为，也可能是支持不完整。
5. 没有 BASSMIDI、SynthFont、VirtualMIDISynth 等其他 SF2 引擎对照。
6. MIDI 力度、时值、踏板未知；尾段与重叠音受此影响。
7. 目标 MP3 编码器是 LAME3.98.2；本实验用当前 libmp3lame，版本不同，退化底噪不能逐位对齐。
8. 六事件只有 4 个音高、2 个采样区；统计独立性有限。
9. 没有原始工程、DAW、音序器文件；不能确定具体制作软件。
10. 没有 2013 年 TiMidity/FluidSynth 的二进制复现；时间线只能做约束。
11. 阴性检索（FreePD/V.Fine/Incompetech/Lakh clean）均为有限覆盖，不构成全库排除。
12. 没有联系作者、公司或社区成员；没有绕过登录、验证码或访问控制。

---

## 12. 一句话总结（v1.0，保留原文）

底层 PCM 已确认同源：`eawpats.sf2` 的钢琴就是 EAWPATS 12 `acpiano` 的“−6 dB + 舍入”副本；SF2 转换改的是包络/衰减元数据，不是采样；目标更像 TiMidity++/GUS 风格引擎，而不是 FluidSynth 2.6.3；一套 TiMidity + 中等 Freeverb + MP3 的全局设置可以一致地解释全部六事件，但残差仍有 4–7 dB，不能称为完整复刻；结果把“制作软件/引擎类”缩小到 TiMidity/GUS 风格，但没有确定具体软件、没有确定 MIDI 来源，也没有用哈希证明黑八实际使用的那份 SF2。

---

---

## 13. 实验 D：历史制作工具与原始 MIDI 深度溯源

### 13.1 目标文件的平台角色

穿山甲 Renderer 1.0.553（build `0b9824`）中，`audio_material.mp3` 唯一出现于物料中心（Material Center）的 mock 取值逻辑：

```js
case dt.AUDIO: return "https://"+n+"/static/audio_material.mp3"  // n = getDefaultCDNBaseUrl()
```

`getDefaultCDNBaseUrl()` 解析为 `//sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern`，与目标 URL 一致。当前 Renderer 1.0.2512 仍保留同一分支；1.0.542、1.0.550 也有。因此它是物料中心 AUDIO 类型的 mock/预览默认音频，不是普通广告主上传素材。`useMockData` 默认 `false`，真实广告调用路径尚未闭合。

### 13.2 三桶同步部署与时间线

同一 MD5 的文件在 2022-08-08 11:33:55（国内 `ad-pattern`）、11:36:15（`ad-pattern-sg`）、11:36:18（`ad-pattern-va`）入库，三份字节完全相同；Wayback 2026-11-29 捕获的副本 SHA-256 与目标完全一致。时间戳支持“同一次同步部署”的假说，不等同于独立证实首次部署日期。

音频功能进入 Renderer 的实测窗口为 2022-03-30 至 2023-07-25：

- 1.0.377（`bd0d24`）在 Tweasel `informed-consent` 中于 2022-03-30 被请求，`audio`/`AUDIO`/`audio_material` 计数全为 0；
- 国际版 `1aff91` 在 Tweasel `monkey-july-2023` 中于 2023-07-25/26 被请求，已含同一 mock 分支；
- 国内 1.0.542/1.0.550/1.0.553（2024）与当前 1.0.2512 均含该分支。

目标文件 2022-08-08 的部署时间正好落在窗口内。Android SDK 5.0.0.3（2022-12-19）新增“穿山甲有声广告”，与“为音频广告准备默认素材”的时间线一致（B）。

### 13.3 编码链

目标 MP3 的编码链是旧 FFmpeg + 旧 LAME 的一次完整转码（B+）：

- ID3 `TSSE=Lavf55.10.100`；
- `Info`（Xing）帧内偏移 197 也写入 `Lavf55.10.100`（旧版 FFmpeg muxer 写法；当前 FFmpeg 63 对照不再这样写）；
- 文件尾部连续两个帧的 ancillary data 含 `LAME3.98.2` + `0x55` 填充；
- CBR 128 kbps / 48 kHz / 立体声，754 个音频帧，无额外尾部。

`Lavf55.10.100` 的库版本窗口为 2013-06-24/25。同一 mock 目录的视频 `game.mp4` 是 `Lavf56.25.101`（2015 时代）旧编码、2022-03-11 重传，说明 mock 资产包整体是“旧资产 + 2022 年入库”，不是 2022 年用现代工具新生成（B）。编码器版本不是创作时间。

### 13.4 SolMiRe 与原始 MIDI

Wayback 的 2010-11-27 Advanced 页显示 SolMiRe 的 15 个 soundfont 中包含 EAWPats，支持 128 kbps Stereo、Reverb/Chorus、Tempo/Key；但其默认音色是 SGM V2.01，转换文件约 1 小时后删除，`/uploads/*` 无 MP3 存档，也没有 FFmpeg/LAME 文档或源码。因此 SolMiRe 是有明确能力匹配的候选，但不能把目标归因于它。

原始 MIDI 仍不可得（S=0）：midishow 257671 是 2026-08-25 的社区扒谱，不是原件；`static/` 下 12 个可能的 `audio_material.mid/.wav` 等兄弟文件名全部 404；未找到可核验的原始素材。

### 13.5 实验 D 结论

目标音频最可能是穿山甲平台为物料中心/有声广告准备的内部 mock/演示素材；其 MP3 字节来自旧 FFmpeg 2.0 时代工具链（2013 构建 + LAME 3.98.2），2022-08-08 被同步部署到三个区域桶，并在 2022–2026 的多个 Renderer 版本中持续作为 AUDIO mock 默认值。作曲者、原始 MIDI、实际制作软件仍未确认。

---

## 14. 实验 E：Mock 素材包来源与上游追踪

### 14.1 Mock 素材集合

实验 E 完整重建了 Material Center mock 分支：目标音频不是孤立字符串，而是 renderer v1 物料中心 mock 开关 `useMockData` 下 `case dt.AUDIO` 的默认占位值。同一函数还返回 `game.mp4`（VIDEO）、`icon.png`（IMAGE）、两个颜色值（PROPERTY）和“物料中心文本物料”（TEXT）。v1 的 `index.js`、`fallback.js` 均有该分支；v3 3.0.24/3.1.0.1065 没有。

### 14.2 2020 demo 到 2022 mock 的迁移链

2020-03-31 的 1.0.124（`99093f`）和 2020-06-18 的 `8c569b` 已包含硬编码 demo 创意（ad_id `1621166703661095`、`穿山甲App`、`icon.png`、内部审核视频 `voffline.pstatp.com/audit/m/31962d00...`，29.861 s）。1.0.317 才出现 `materialCenterManager` 与 mock switch。物料中心 mock 不是凭空出现的测试代码，而是从早期广告创意编辑器的演示数据演化而来。

### 14.3 兄弟素材 `game.mp4`

当前 mock 视频是《诛仙手游》“大梦天华”版本官方《天华职业CG》的 1080p 16:9 重编码：

- 官方 CG：126.96 s / 720×576 / 20,283,955 bytes / `Lavf57.82.101`；
- mock：127.52 s / 1920×1080 / 66,406,909 bytes / `Lavf56.25.101`；
- 波形归一化互相关 **0.9425**（滞后 +0.0745 s），chroma **0.9707**，关键帧场景一致；
- 官方页面日期 2020-01-02，活动“大梦天华”上线 2019-06-06。

2020 年 demo 使用内部审核视频 `31962d00...`（29.861 s）；1.0.317 的 demo 数据把 `video_url` 改到 `game.mp4`，但保留 29.861 s / 2,356,696 bytes / MD5 `37e40f9f...` 元数据。当前 `game.mp4` 却是 127.52 s / 66 MB 的诛仙 CG，最合理的解释是同一路径上发生过素材替换；原 30 秒文件已不可公开取得（内部主机 `10.8.9.202`，无 Wayback 捕获）。

### 14.4 目标音频的上游与 mock 触发路径

`useMockData` 在所有 bundle 中默认 `false`，bundle 内没有任何设为 `true` 的路径；它由外部编辑器/预览宿主通过 `materialCenterManager` 单例注入。正常广告 JSON 只能走 `dynamic_creative.material_center[].value`，不能触发 mock 分支。因此，代码层面“测试素材被广告配置直接触发”的路径不成立；真实广告中出现该音频，较可能来自：预览/编辑器渲染被录制、广告主直接使用该资源 URL、或 renderer 之外的服务端默认值。这三条只是已识别的候选，不是对外部运行时、宿主注入或服务端配置的封闭枚举；均未获实证。

目标与 mock 视频、官方 CG、官方《大梦天华》MV 的音轨均不是同一录音（波形 NCC 0.01 量级）。未找到 2022-08-08 之前的同源副本；CDN 多主机/多桶均为同一对象；Common Crawl/urlscan/archive.today 无更早记录。实验 E 曾据整段比较把 2023-04-19 最早公开广告合集判为“不存在目标音频”，该判断已由实验 F 撤回：短窗口在 38.220625 s / 79.970 s 的 NCC 为 0.964953 / 0.995406（见 §15）；整段低相关不能排除 1 秒截取。目标音频从何处进入穿山甲仍未解决（S=0，A=0）。

### 14.5 实验 E 结论

目标音频的上游来源仍未找到（S=0，A=0）。已取得 B 级成果：mock 视频上游确认、2020 demo 素材迁移链确认；但“目标音频从何处进入穿山甲”仍未知。

---

## 15. 实验 F：历史音频检索与 E/F 冲突复核

### 15.1 库存恢复

Codex 接管 TRAE 留下的实验现场：清点并保存 449 个媒体文件的哈希；补测 38 个尚未完成短片段分析的文件；未发现早于 2023-04-19 的强匹配；发现两份 2019 年巨量创意音乐商店试听资源实际是同一个文件（`ms2019_a.mp3` 与 `ms2019_b.mp3` 同 SHA-256 `ef036651...`，51.0955 s），属于一份重复录音而非两个候选。

未重新下载已有文件，未修改原有脚本，未推送 GitHub。2022 组某文件解码有重复时间戳警告，保留来源，其阴性不能视为完全排除。

### 15.2 BV1Gs4y1d7t6 的短片段匹配

争议视频 `https://www.bilibili.com/video/BV1Gs4y1d7t6`，公开 API `pubdate=1681894978`（2023-04-19）。重新复核当前保存版本后，确认目标音乐出现于两个位置：

| 时间点 | 1 秒窗口 NCC |
|---|---:|
| 38.220625 s | 0.964953 |
| 79.970 s | 0.995406 |

对应幅度谱相似度分别为 0.999631、0.999632；79.970 s 位置可用约 0.03490 倍目标波形解释，残差约 9.57%。左右声道分别用 `numpy.corrcoef` 独立验证，频谱与声道证据均支持匹配。

因此，实验 E 中“该视频音轨与目标音乐不是同一录音”的判断应撤回。整段 18 秒查询的最大 NCC 仅 0.120832，不能用整段低相关排除 1 秒截取。上述结果支持局部录音同源，不代表视频中使用的文件与 CDN MP3 逐字节一致。

旧 Codex 保存音轨与 E 保存视频容器哈希不同，但解码后均 96.23475 秒、全长零延迟余弦相似度 0.997727；未观察到足以解释矛盾的版本替换，但不能推断历史上绝无换源。视频 SHA-256 `2753c658...`，旧音轨 SHA-256 `586dfd0f...`，目标 MP3 SHA-256 `44c139d9...`。

### 15.3 检索覆盖与局限

独立新扫描采用 8 kHz 单声道浮点 PCM、每采样点正确去均值 NCC；取目标 0、4、8、12 秒开始的 1 秒窗口，速率 0.98/1/1.02。覆盖 38 个文件，不是全音频任意片段穷尽检索。自匹配约 1.0；固定随机种子插入目标并加噪的阳性 NCC 0.989987 且准确定位；随机噪声阴性最大 0.039006。

实验 F 没有刷新最早出现日期，没有找到作者或原始 MIDI。历史音乐商店完整 API 映射、尚未下载的视频、人工听审及更早历史音轨存档仍未完成；不将实验 F 标为整个调查已穷尽完成。

---

## 16. 实验 G：创作来源、MIDI 指纹与自动伴奏模板

### 16.1 ChordPulse 默认工程

ChordPulse 的 `Jazz Loop.cps` 工程包含四个等长和弦，根音为 **D–G–C–A**；目标音频按相同长度分组的推断低音为 **D–G–C–C**。对照工程调用的 `Swing - 2 Feel` 钢琴轨，在同一连续播放相位下，四个两小节窗口中最弱一段的触发点重合度最高仅 **0.250**。因此降低该默认工程原样生成目标音乐的可能性，但不能排除剪接、重新配音、修改工程或其他模板；本轮没有在软件内实际导出 MIDI 验证最终配音。

### 16.2 MIDI 指纹算法修正

早期两份独立转录分别包含 60 及 56 组音头；自匹配分别得到 228 及 212 个命中，相互匹配却各仅得到 1 个命中。早期指纹算法对转录误差过于敏感，其阴性结果不能可靠排除原始 MIDI 已存在于数据集中的可能性。随后修订算法：保留和弦组，以局部音头最低音相对音程、组内跨度及时间间隔比例建立指纹，允许跳过一个相邻音头与 0.13 的节奏比例偏差。

阳性控制把查询嵌入更长序列、整体升五个半音并拉伸，保留 228 个命中；每七组删除一组并删减部分中间音后保留 129 个命中；100 次组序打乱最高 3 个。另一独立转录对该阳性为 0，提示两种自动转录差异很大，不能把双通道低分用来排除来源。

### 16.3 Lakh MIDI 子集检索

| 项目 | 数量 |
|---|---:|
| 遍历文件 | 17,256 |
| 成功评分 | 17,182 |
| 解析失败 | 65 |
| 无合格窗口 | 9 |
| 四路特征复筛 | 125 个不同文件 |
| 逐小节重点复核 | 12 个 |

成功评分覆盖率约 99.57%。注意：17,256 个文件只是 Lakh MIDI Dataset 的一个子集，不是包含 176,581 个去重 MIDI 文件的完整 LMD-full。

最高分候选为 Eurythmics《Here Comes the Rain Again》（Lakh 收录的第 2 版 MIDI），综合评分 **0.407**；沿同一对齐延伸至八小节，完整音高逐小节重合度仅 **0.057–0.235**，没有形成可信的连续乐句对应证据，不构成可信原曲候选。合成移调阳性对照 0.997，乱序对照 0.314；阳性对照由现有转录生成，不能证明真实转录误差下的召回率。两阶段筛选仍可能遗漏转录误差较大、改编较多或位于未入选声部中的版本；未完成人工听辨。

### 16.4 MMA 历史模板

对 Musical MIDI Accompaniment（MMA）v16.06 进行定向比较。在允许整体移动相位的条件下：

- MellowJazz：八小节平均落点重合度最高 **0.301**；
- Swing1：八小节平均落点重合度最高 **0.231**。

未获得具有辨识度的对应关系。仅比较静态默认触发序列，未验证全部随机琶音变体或实际生成配音。

### 16.5 实验 G 结论

在已检索范围内未找到可信原曲，不能据此彻底排除整个 Lakh 数据集，也不能排除未下载/未入选的 MIDI 版本。ChordPulse 默认工程与 MMA 默认模板均不构成来源证据。

---

## 17. 实验 H：音乐生成机制逆向工程

### 17.1 时间网格修正

检测到 **42 个**可辨识的攻击位置，全部符合 120 BPM 下的 **250 ms** 时间网格：

- 时间偏差中位数 **3.0 ms**，p90 3 ms，最大 **6 ms**；
- 相邻攻击间隔（IOI）为 0.25 秒或 0.50 秒；
- 未检测到 16 分音符反拍。

旧报告中提到的 21 ms 误差及约 0.08 秒偏移，主要来自旧 NNLS 方法使用 372 ms 分析窗造成的峰值滞后，而不是实际演奏偏移。此项已在 [ERRATA.md](experiments/ERRATA.md) 记录。

### 17.2 八小节和声结构

| 小节 | 推断和声 |
|---|---|
| 1–2 | Dm7 / Dm9 |
| 3–4 | G7 / G9 |
| 5–8 | Cmaj7 / C6 |

低音按两小节聚合为 **D–G–C–C**。末尾停留于 Cmaj7，最高声部为 B。

### 17.3 音符事件与节奏变奏

- 42 个可检测攻击；179 个推断音符事件；143 个较高置信音符事件。
- 八小节存在 **七种不同节奏型**；只有第 2 及第 6 小节节奏完全相同，但和声不同（Dm7 vs Cmaj7）。
- 第 7 及第 8 小节音高集合 Jaccard 为 0.83，节奏 Jaccard 仅为 0.50。
- 同根音段落内的音高材料相对稳定，但节奏逐小节变化；不支持“同一小节固定伴奏循环简单复制”的解释。

### 17.4 音乐纹理

- 约 95% 的检测音属于相应和弦组成音或 9/6 扩展音。
- 17/42 个攻击未检测到根音；低音根音、三音、五音、七音转位均出现。
- 第 4 拍反拍常见 A→G、B→C 接近音。
- 检测到的 MIDI 音高范围为 36–82；较高置信事件主体为 36–79。
- 每次攻击常见 2–4 个检测音，跨度中位约 18 半音；采样漏检使音符数与跨度只能视为下限。

### 17.5 创作方式假说

严格的时间网格支持数字化编排或量化处理，并显著削弱“未经量化的自由人工演奏”假说。但现有音频不能进一步区分：

- 人工逐音符 MIDI 编曲；
- 人工演奏后量化；
- 规则或模式生成的自动伴奏；
- 经过量化的八小节练习 MIDI。

不能将“程序生成”认定为事实。MP3 不含 MIDI 轨道、力度、note-off、音源名称或元数据，这些信息不可恢复。

### 17.6 历史软件补充核查

- **MMA v16.06**：核查 evansish、bossanova、modernjazz、pianoballad、jazzcombo、slowjazz 等默认 Chord-Piano 序列，未发现同时复现每拍密集、逐小节变化、直八分特征的默认样式。例如 Bossa 使用固定两小节触发模式。
- **ChordPulse 2.6**：Bossa Nova 固定四小节型最接近，八小节平均 Jaccard 0.551，第 8 小节 0.833；但默认速度 140 BPM，且未表现目标相同的逐小节变化。Swing - 2 Feel 为 12 步 swing 网格，匹配指标 0.207；Steady Beat 的高分主要来自每个八分位置均触发的密度效应。默认 BPM 差异仅为辅助信息，不应单独用于排除软件。
- **Band-in-a-Box、iReal Pro**：因缺少可用历史源码或默认输出数据，未作排除结论。

### 17.7 数据性质

`results/expH/events_v2.json` 是当前较重要的音乐事件研究数据，但它是从 MP3 推断的结果，不是实际取得的原始 MIDI。攻击表记录“新击发”的音；持续音层见 `sonority_grid.json`。模板 NNLS 激活不是 MIDI 力度，时值是“可听衰减时长”，不是键释放时间。

---

## 18. 实验 I：Impro-Visor 历史伴奏算法定向验证

### 18.1 历史版本

仓库 `https://github.com/Impro-Visor/Impro-Visor` 只有 `master` 一个分支，所测试源码提交为 `550bbb554962249aceb0e82a72142e3e5b3c0d4a`，提交日期 2019-06-19；README 标注 Version 10.2, June 12, 2019。仓库无 tags、无 releases；该快照早于 2022 年，但不代表 Impro-Visor 全部历史发行版本。

实际核查了 **145 个**伴奏样式文件。此前 A–H 没有对 Impro-Visor 开展专门验证。

### 18.2 源码机制

Impro-Visor 根据样式文件中的 chord-pattern 和 bass-pattern 按权重随机选择伴奏型，并在和弦边界切分（[Style.java L1108-L1199](https://github.com/Impro-Visor/Impro-Visor/blob/550bbb554962249aceb0e82a72142e3e5b3c0d4a/src/imp/style/Style.java#L1108-L1199)、[L1293-L1430](https://github.com/Impro-Visor/Impro-Visor/blob/550bbb554962249aceb0e82a72142e3e5b3c0d4a/src/imp/style/Style.java#L1293-L1430)、[L1513-L1560](https://github.com/Impro-Visor/Impro-Visor/blob/550bbb554962249aceb0e82a72142e3e5b3c0d4a/src/imp/style/Style.java#L1513-L1560)）。

`ChordForm.generateVoicings` 可以去掉根音，并采用 priority/color tones 进行配音；低音规则支持 B/C/S/A 等多个音级类型（[ChordForm.java L870-L878](https://github.com/Impro-Visor/Impro-Visor/blob/550bbb554962249aceb0e82a72142e3e5b3c0d4a/src/imp/data/ChordForm.java#L870-L878)）。这些功能与目标的无根音和弦、扩展音及低音转位定性相容，但不具备来源鉴别力。

### 18.3 Swing 时间偏移不匹配

`Part.makeSwing` 根据 `comp-swing` 参数改变半拍音符的起始时间（[Part.java L1436-L1465](https://github.com/Impro-Visor/Impro-Visor/blob/550bbb554962249aceb0e82a72142e3e5b3c0d4a/src/imp/data/Part.java#L1436-L1465)）。120 BPM 下：

| comp-swing | 半拍音符偏移 |
|---|---:|
| 0.55 | +25 ms |
| 0.60 | +50 ms |
| 0.65 | +75 ms |
| 0.67 | 约 +83–85 ms，取决于整数 tick 处理 |

目标反拍最大偏差仅 6 ms。145 种样式中：

- 104 种 `comp-swing` 为 0.5；
- 41 种 `comp-swing` 超出上述时间容差。

swing-BudPowell、HoraceSilver、BobbyTimmons 等密集爵士伴奏样式采用约 0.67 的 swing 参数，在原样使用且未经重新量化的条件下，与目标节奏不符。

### 18.4 直拍样式不匹配

按源码规则逐小节枚举后：

- `comp-swing=0.5` 的样式最多精确覆盖 3/8 个目标小节，候选为 oldtime1-A；
- 放宽任意相位后，oldtime1-A 可分别覆盖 8/8 个单独小节，但在统一连续八小节条件下无精确解；
- Latin 系列在放宽条件下最多覆盖 5/8 个小节。

未找到能够在测试条件下产生全部 **43 个**目标起音位置的直拍样式。43 个位置包括实验 H 的 42 个可检测攻击，以及开头第 1 拍已经发声的起音；42 与 43 不冲突。

### 18.5 其他配置差异

源码默认 chord 乐器为 1，bass 为 33，默认 tempo 为 160。目标速度为 120 BPM，配器主要表现为单钢琴。乐器与速度可以调整，因此这些配置差异仅为辅助证据。

### 18.6 实验 I 结论

未发现 Impro-Visor 2019 年源码快照及已测默认伴奏样式与目标音频存在有效对应。不能排除所有自定义样式、后期量化、修改工程及未经测试的历史版本。本轮没有扩大软件候选范围，没有再次扫描曲库，也没有重复音色鉴定。

---

## 19. v2.0 综合结论与研究状态

### 19.1 已确认或获得实验支持的核心成果

| 结论 | 证据强度 | 主要来源 |
|---|---|---|
| 目标文件是穿山甲 Material Center 的 AUDIO mock 默认素材 | A | D |
| 三桶资源于 2022-08-08 11:33:55–11:36:18 UTC 同步出现同一 MD5 | A/B | D |
| 音频功能进入 Renderer 的实测窗口为 2022-03-30 至 2023-07-25 | B+ | D |
| `game.mp4` 是《诛仙手游》天华职业 CG 的重编码 | B | E |
| BV1Gs4y1d7t6 在 38.22 s / 79.97 s 存在目标短录音 | B | F |
| 底层 PCM 与 EAWPATS 12 `acpiano` 同源 | A/强 | C |
| 目标更像 TiMidity/GUS 风格渲染，FluidSynth 2.6.3 不符 | B/中 | C |
| 目标为 120 BPM、8 小节、严格 8 分/4 分网格、ii–V–I | A（音频） | H |
| 已测 Lakh 子集与默认自动伴奏模板中无可信原曲/机制 | B（有限阴性） | G/H/I |

### 19.2 仍未解决

- 原始曲名、作曲者、实际制作软件；
- 原始 MIDI 或工程文件（如存在）；
- 进入穿山甲系统之前的音乐来源；
- 真实广告中调用该 mock 音频的完整路径；
- 黑八实际使用的 SF2 文件哈希与精确混响/后处理参数；
- 2023-04-19 视频音轨的历史换源风险；
- Lakh 完整数据集、未测历史软件版本与自定义样式的覆盖。

### 19.3 研究状态

截至 2026-12-08，实验 A–I 暂告一段落。状态为 **Suspended / Unresolved（暂缓调查、未解决）**，不是“已寻回”，也不是“永久终止”。本版不开展实验 J，不重新执行已完成的实验。

### 19.4 引用与版本

- v2.0 固定引用：BillWGong. 《广告の小曲》音源取证、音色库鉴定与渲染管线研究报告, v2.0, 2026-12-08.
- v1.0 原文与既有脚注：保留在 `v1.0` 标签/Release 中，内容不改；新版本不覆盖旧版本的固定链接。
- 勘误历史：见 [experiments/ERRATA.md](experiments/ERRATA.md)。旧结论不被静默覆盖，修正以追加方式记录。

---

*本报告为 v2.0 公开整理版；v1.0 固定版本仍保留。引用请优先使用对应版本的标签/Release 永久链接。*