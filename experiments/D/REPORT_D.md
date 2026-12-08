# 实验 D：历史制作工具与原始 MIDI 深度溯源报告

**研究者**：BillWGong（失传媒体中文维基用户 billwgong）  
**报告日期**：2026-12-07  
**版本**：D v1.0（实验 D 独立报告；不替代 REPORT.md v1.0）  
**继承**：REPORT.md、sources.md、实验 A/B/C、ERRATA、`results/expB`、`results/expC` 及原始工作目录  
**引用建议**：BillWGong. 实验 D：历史制作工具与原始 MIDI 深度溯源报告, v1.0, 2026-12-07.

> 本报告只写本轮实际取得并复核的证据。**本轮没有 S 级证据**：没有找到原始 MIDI、作曲者或可核验的原始素材来源。A 级证据只回答“目标文件在穿山甲系统中是什么、何时部署、被哪段代码引用”，不回答“谁作曲”。

---

## 摘要

1. **目标文件的平台角色已查清（A）**：穿山甲 Renderer 1.0.553（build `0b9824`）中，`audio_material.mp3` 唯一出现于物料中心（material center）的 mock 取值逻辑：

   ```js
   case dt.AUDIO: return "https://"+n+"/static/audio_material.mp3"  // n = getDefaultCDNBaseUrl()
   ```

   `getDefaultCDNBaseUrl()` 解析为 `//sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern`，与目标 URL 完全一致。当前 Renderer 1.0.2512 仍保留同一分支；1.0.542、1.0.550 也有。它是**物料中心 AUDIO 类型的 mock/预览默认音频**，不是普通广告主上传素材。

2. **目标文件是多区域同步部署的平台资源（A）**：同一 MD5 的文件在 2022-08-08 11:33:55（国内 `ad-pattern`）、11:36:15（`ad-pattern-sg`）、11:36:18（`ad-pattern-va`）入库，三份字节完全相同。Wayback 于 2026-11-29 捕获的副本 SHA-256 与目标完全一致（A）。

3. **音频功能进入 Renderer 的时间窗口为 2022-03-30 至 2023-07-25（B+）**：
   - 1.0.377（build `bd0d24`）在 Tweasel `informed-consent` 数据集中被 2022-03-30 实测请求，`audio`/`AUDIO`/`audio_material` 计数全为 0；
   - 国际版 `1aff91` 在 Tweasel `monkey-july-2023` 中于 2023-07-25/26 实测请求，已含同一 mock 分支；
   - 国内 1.0.542/1.0.550/1.0.553（2024）与当前 1.0.2512 均含该分支。
   目标文件的 2022-08-08 部署时间正好落在窗口内。Android SDK 5.0.0.3（2022-12-19）新增“穿山甲有声广告”，与“为音频广告准备默认素材”的时间线一致（B）。

4. **目标 MP3 的编码链是旧 FFmpeg + 旧 LAME 的一次完整转码（B+）**：
   - ID3 `TSSE=Lavf55.10.100`；
   - `Info`（Xing）帧内偏移 197 也写入 `Lavf55.10.100`（旧版 FFmpeg muxer 写法；当前 FFmpeg 63 对照不再这样写）；
   - 文件尾部连续两个帧的 ancillary data 含 `LAME3.98.2` + `0x55` 填充（libmp3lame 的 LAME tag 帧）；
   - CBR 128 kbps / 48 kHz / 立体声，754 个音频帧，无额外尾部。
   `Lavf55.10.100` 的库版本窗口为 2013-06-24/25（沿用 REPORT.md 已验证结果）。同一 mock 目录的视频 `game.mp4` 是 `Lavf56.25.101`（2015 时代）旧编码、2022-03-11 重传，说明 mock 资产包整体是“旧资产 + 2022 年入库”，不是 2022 年用现代工具新生成（B）。

5. **SolMiRe 升级为有明确能力匹配的候选（B）**：Wayback 的 2010-11-27 Advanced 页显示其 15 个 soundfont 中包含 **EAWPats**，支持 128 kbps Stereo、Reverb/Chorus、Tempo/Key。但它默认音色是 SGM V2.01；转换文件约 1 小时后删除，`/uploads/*` 无 MP3 存档；没有 FFmpeg/LAME 文档或源码。因此不能把目标归因于 SolMiRe。

6. **原始 MIDI 仍不可得（S=0）**：midishow 257671 是 2026-08-25 的社区扒谱（拂晓_Music 谱），不是原件，下载需 3 积分/登录，未绕过；`static/` 下 12 个可能的 `audio_material.mid/.wav` 等兄弟文件名全部 404；没有找到可核验的原始素材。

7. **综合判断**：目标音频最可能是**穿山甲平台为物料中心/有声广告准备的内部 mock/演示素材**，其 MP3 字节来自**旧 FFmpeg 2.0 时代工具链**（2013 构建 + LAME 3.98.2），2022-08-08 被同步部署到三个区域桶，并在 2022–2026 的多个 Renderer 版本中持续作为 AUDIO mock 默认值。**作曲者、原始 MIDI、实际制作软件仍未确认。**

---

## 1. 研究目标与继承

本轮目标不是重复音色鉴定或音频复刻，而是取得来源突破，优先级为：

1. 穿山甲历史资源考古（P0）；
2. 历史 MIDI 转换服务与制作工具（P0）；
3. 定向追踪原始 MIDI（P1）；
4. 历史编码软件（P1）。

继承的已验证事实（不重复实验）：

- 目标 URL、SHA-256、48 kHz/2ch/128 kbps/18.084 s、`TSSE=Lavf55.10.100`、尾部 `LAME3.98.2`；
- `Last-Modified` 2022-08-08 11:33:55 GMT（仅对象时间）；
- 已知最早公开影像 2023-04-19（B站 `BV1Gs4y1d7t6`）；
- EAWPATS 12 `acpiano` 与 `eawpats.sf2` program 0 的 10/10 采样同源；TiMidity++ 2.15.0 起音最接近；FluidSynth 2.6.3 不符；
- 完整制作管线未闭合；不能把编码器版本出现时间当作创作时间。

---

## 2. 方法与证据等级

| 等级 | 定义 | 本轮数量 |
|---|---|---|
| S | 直接确认原始 MIDI、作者或素材来源 | **0** |
| A | 直接关联目标文件与某历史软件、服务或资源包 | 5 组（E-D01–E-D05） |
| B | 独立技术证据、缩小候选 | 10 组（E-D06–E-D15） |
| C | 技术相容性/间接线索 | 若干（社区线索） |

工具与访问：

- 线上 CDN 直接 HEAD/GET；
- Wayback CDX + `id_` 原文抓取（经本机系统代理；不是绕过访问控制）；
- Tweasel Datasette 搜索索引行 + GitHub `datasets.json` 元数据；
- Bitdefender 2020 报告、EasyList #8119；
- 自写 `mp3_forensics.py` 解析 MP3 帧/Xing/LAME tag；
- 当前 FFmpeg 63 对照编码；
- hard-negative：兄弟文件探测、Wayback `static/*` 列表、SolMiRe `/uploads/*` CDX。

---

## 3. P0：穿山甲历史资源考古

### 3.1 CDN 仍保留历史 build，但旧版本号路径已下线

| build | 版本 | 大小 | MD5 | 来源 |
|---|---|---|---|---|
| `99093f` | 1.0.124 | 245,135 | `0f4eeff8f4ebfa230471c43dbf2e8bae` | Bitdefender 2020-03-31 引用；线上可取 |
| `a1aa15` | 1.0.317 | 937,309 | `1abc31f8e73e99e6be32feef58cffc97` | 国际 package.json 指向；线上可取 |
| `bd0d24` | 1.0.377 | 1,079,691 | `e256d3f55569081f3ba96b2e92ffa4d1` | Tweasel 2022-03-30 实测；线上可取 |
| `1aff91` | 国际 2023-07 | 1,145,816 | `51aa146c5667132c2ad6810deedfd3a3` | Tweasel 2023-07-25/26；线上可取 |
| `ec5e2b` | 1.0.542 | 1,283,172 | `3635d1f849075ef333f78d609509cfc7` | Wayback 2024-08-09；线上可取 |
| `c1855e` | 1.0.550 | 1,286,050 | `c92f5fc7425dacf38483b7af63d74529` | Wayback 2024-09-30；线上可取 |
| `0b9824` | 1.0.553 | 1,286,455 | `c1af1755b44c18c6a139efaadcaaddad` | Wayback 2024-07-03/06；线上可取 |
| `1.0.0.2512` | 1.0.2512 | 1,518,867 | `47c2294b730ce3a15538251f2cfbeab0` | 当前 package.json |

旧版本号路径（`build/renderer/1.0.0.<version>/index.js`）除 2512 外均 404，说明平台已下线旧版本目录，但**按 build hash 的旧构建仍保留在 CDN 上**。这使我们可以直接核验历史代码，而不依赖网页存档。

### 3.2 `audio_material.mp3` 的唯一代码引用

在 1.0.553（`0b9824`）中，`audio_material` 只出现 1 次，` .mp3` 只出现 1 次；`defaultMusic`、`defaultAudio`、`backgroundMusic`、`musicId`、`audioId` 均不存在。真实结构是：

```js
// 物料中心取值：mock 模式按 mediaType 返回占位素材
if (r.useMockData) {
  switch (mediaType) {
    ...
    case dt.AUDIO:
      return "https://" + n + "/static/audio_material.mp3";  // n = getDefaultCDNBaseUrl()
  }
}
```

`getDefaultCDNBaseUrl()`（等价伪代码）：

```js
return "//" + this.getDefaultCDNHost() + "/obj/" + this.getDefaultCDNBucket();
// getDefaultCDNHost() -> "sf3-fe-tos.pglstatp-toutiao.com"  （压缩原文 e.prototype.getDefaultCDNHost=function(){return ft}）
// getDefaultCDNBucket() -> "ad-pattern"                      （压缩原文 e.prototype.getDefaultCDNBucket=function(){return"ad-pattern"}）
```

因此 mock 音频 URL = `https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/static/audio_material.mp3`，与目标文件**逐字符一致**。

`useMockData` 在构造函数中默认 `false`，bundle 内没有设为 `true` 的路径；它由外部预览/编辑器宿主注入。这说明该分支服务于**预览/mock 场景**，而不是普通线上广告的默认取值。

素材 ID 逻辑：mock 分支先按传入的物料 ID 在 `aiMaterialList` 中找到对象，再按 `mediaType` 返回静态占位资源；`audio_material.mp3` 没有固定素材 ID、音乐 ID 或曲库字段。非 mock 分支才读取 `dynamic_creative.material_center` 中该 ID 的 `value`（广告主实际 URL）。因此它是“按类型兜底”的占位默认值，不是曲库中的可检索曲目。

### 3.3 版本时间线：音频功能何时出现

| 构建/版本 | 观测时间与来源 | `audio_material` | 结论 |
|---|---|---|---|
| 1.0.124 `99093f` | 2020-03-31 Bitdefender | 0 | 无音频概念 |
| 1.0.317 `a1aa15` | 国际 package.json | 0 | 有物料中心，无 AUDIO 类型 |
| 1.0.377 `bd0d24` | 2022-03-30 Tweasel | 0 | 无音频 |
| `1aff91`（国际） | 2023-07-25/26 Tweasel | 1 | 有 mock 音频 |
| 1.0.542 `ec5e2b` | 2024-08-09 Wayback | 1 | 有 |
| 1.0.550 `c1855e` | 2024-09-30 Wayback | 1 | 有 |
| 1.0.553 `0b9824` | 2024-07-03 Wayback | 1 | 有 |
| v3 `3.0.24`（2024-07 package） | 2024-07-03 存档 package 指向；线上可取 | 0 | v3 无该 mock 分支 |
| 1.0.2512 | 当前 package `main` | 1 | 有 |
| v3 `3.1.0.1065` | 当前 package `engines.v3` | 0 | v3 无该 mock 分支 |

**结论**：音频能力引入窗口 = **2022-03-30 之后、2023-07-25 之前**。目标文件 2022-08-08 的部署时间落在窗口内。

### 3.4 多区域部署：2022-08-08 的同一次发布

| 桶 | Last-Modified | MD5 |
|---|---|---|
| `ad-pattern`（国内） | 2022-08-08 11:33:55 GMT | `c6289c44f81267ac6a5b0b99053c61ed` |
| `ad-pattern-sg` | 2022-08-08 11:36:15 GMT | 同上 |
| `ad-pattern-va` | 2022-08-08 11:36:18 GMT | 同上 |

三份文件大小均为 289,965 bytes，ETag 均等于 MD5。近 3 分钟内完成三桶部署，属于同一次发布/迁移批次。

### 3.5 与“有声广告”发布的时间关系

穿山甲 Android SDK 版本记录（`https://www.csjplatform.com/supportcenter/5395`）：

```text
| 5.0.0.3 | 2022-12-19 | ... 【新增】穿山甲有声广告； ... |
```

资源部署（2022-08-08）早于 SDK 功能发布（2022-12-19）约 4 个月，符合“先准备默认/演示素材，再上线功能”的发布节奏。

### 3.6 mock 资产包的年代旁证

| 资产 | 编码 | Last-Modified | 说明 |
|---|---|---|---|
| `vendor/images/game.mp4` | `Lavf56.25.101`（约 2015 时代），H.264 1080p + AAC 44.1 kHz | 2022-03-11 15:59:52 | 旧编码、2022 重传 |
| `static/icon.png` | PNG | 2022-03-11 04:25:04 | 同批 mock 图 |
| `static/audio_material.mp3` | `Lavf55.10.100`（2013 时代）+ LAME 3.98.2 | 2022-08-08 11:33:55 | 旧编码、2022 重传 |

**解释**：mock 资产包不是 2022 年用新工具生成的，而是历史遗留资产在 2022 年集中入库。这削弱“2022 年平台统一转码产生该指纹”的可能，增强“旧资产/旧工具链产出”的解释（B）。

### 3.7 Wayback 覆盖与局限

Wayback 对 `ad-pattern` 的捕获极稀疏：只有 2020（`8c569b`）、2024（`0b9824`/`ec5e2b`/`c1855e`）与 2026 音频。没有 2021–2023 的 `package.json` 或 build 清单。Common Crawl index 对 `pglstatp` 前缀多次 504，无法补足。Tweasel 的 2022/2023 行是补时间线的关键第三方测量数据。

---

## 4. P0：SolMiRe 与历史 MIDI 转换服务

### 4.1 历史站点事实

| 项目 | 事实 | 来源 |
|---|---|---|
| 服务形态 | 免费在线 MIDI→MP3 转换/编辑器；上传转换、编辑、特效、Karaoke | Wayback Home/Help |
| Soundfont | 15 个，包含 **EAWPats**、FluidR3、Merlin Vienna、SGM V2.01 等 | Wayback Advanced 2010-11-27 |
| 默认音色 | SGM V2.01 | Wayback Home 2010-11-01 |
| 输出 | 64/96/128/192/256 kbps；Stereo/Mono；默认 128 kbps Stereo | 同上 |
| 效果 | Reverb、Chorus | Advanced 页 |
| 控制 | Tempo、Key、静音通道、backing track | Home/Help |
| 文件生命周期 | 转换文件约 1 小时后删除；`/uploads/<name>.mp3` | mp3download.php 2012-12-02 |
| 技术栈 | Apache/PHP（2015 页面 PHP/5.5.31） | 第三方站点档案 |

### 4.2 能力匹配与缺口

**支持**：

- EAWPats 是可选音色，足以产生目标所用 `acpiano` 采样族；
- 128 kbps Stereo 与目标码率/声道一致；
- Reverb/Chorus 可以解释目标的立体声宽度/混响类特征；
- Tempo/Key 调整可以解释社区谱面 116/112 与实测 120 BPM 的差异（若用户改过速度）。

**反对/缺口**：

- 默认是 SGM V2.01，不是 EAWPats；目标需要用户主动选择 EAWPats。
- 没有任何 SolMiRe 输出 MP3 可检验；`/uploads/*` 的 CDX 只有目录页，无 MP3。
- 没有 SolMiRe 使用 FFmpeg/LAME 的文档、源码或服务器配置证据；无法用 `Lavf55.10.100 + LAME3.98.2` 指纹绑定。
- 站点已停服（CNAME 到 `pltraffic7.com`，parking）。

**结论**：SolMiRe 是**有明确能力匹配的 B 级候选**，但不是已证实的制作者。

### 4.3 其他转换服务

本轮没有找到第二个同时满足“EAWPats + 128 kbps 立体声 + 混响”的公开历史服务。EAWPATS 是 GUS patch 集，主要流行于 TiMidity++ 用户与 Linux/复古 MIDI 社区；在线服务默认提供 EAWPats 的很少。SolMiRe 的 EAWPats 选项因此是一个**有辨识度的能力线索**，但仍需输出样本才能升级。

---

## 5. P1：定向追踪原始 MIDI

### 5.1 社区扒谱不是原件

midishow 257671（2026-08-25）：

- 标题：广告の小曲（诡异广告音乐）；
- 说明：由 B站 UP 主拂晓_Music 扒谱，小流汗黄豆转为 MIDI；
- MIDI：GM1、TYPE 1、1.26 KB、16 s、BPM 120、双钢琴轨（60+46 音符，F3–F5 / C2–C4）；
- 下载：需 3 积分/登录；未绕过。

**结论**：该文件只能作为结构交叉校验，不能作为原始 MIDI。其 BPM 120、16 s、双钢琴轨与既有分析一致，说明社区转录与我们的结构结论相容。

### 5.2 已调查的有限 MIDI 集合

| 集合 | 依据 | 结果 |
|---|---|---|
| EAWPATS 包内 demo | 目标使用 EAWPATS；检查包内容 | 只有 `.pat` 与文档，无 MIDI/MP3，无 demo 曲 |
| TiMidity++ 发行包 | 目标引擎类；检查发行内容 | 无目标曲 |
| midishow 同名/相关条目 | 社区线索 | 只有 2026 年扒谱，无更早原件 |
| 2010–2015 广告模板素材 | 目标结构像通用 8 小节循环 | 尚未定向检索（见 §8 下一步） |

按任务要求，没有无差别下载/扫描整个互联网 MIDI 曲库。

### 5.3 社区来源候选核验

| 候选 | 时间 | 核验 | 结论 |
|---|---|---|---|
| Noriaki 8039《Blue Moon》→《Piano No. 1》 | 2023-05-19 | 发行晚于 2023-04-19 最早广告影像；未取得音频 | 降优先级 |
| Games Station《Level 9》→《America》 | 社区 2026-03-30 | 社区自查无重叠；专辑疑 AI | 排除（弱） |
| 古筝曲《我如古城一般爱你》混入 | 2024-12-31 | 只能证明不晚于 2024-12 | 不作来源 |
| “2019 年听过” | 无日期/作品 | 无链接/录音 | 不写入时间线 |

**结论**：没有 S 级原始 MIDI 线索；社区候选均不足以改变结论。

---

## 6. P1：历史编码软件

### 6.1 目标 MP3 的完整指纹

| 项目 | 值 |
|---|---|
| 容器 | MPEG-1 Layer III，CBR 128 kbps，48 kHz，2 ch |
| ID3v2 | 45 bytes；仅 `TSSE=Lavf55.10.100` |
| 首帧 | 通道模式 `stereo`；帧长 384 bytes |
| `Info`（Xing）头 | `frames=754`、`bytes=289920`、100 字节 TOC；偏移 197 写入 `Lavf55.10.100` |
| 尾部 | 偏移 289,065 / 289,418 的连续两个帧含 `LAME3.98.2` + `0x55` 填充（LAME tag 帧） |
| 帧数/字节 | 755 帧（含 Info 帧）/ 289,920 bytes；ID3 45 bytes；无额外尾部 |
| 时长 | 754 × 1152 / 48000 = 18.096 s（ffprobe 18.084 s，差异为编码延迟计法） |

### 6.2 对照：当前 FFmpeg 63

用当前环境生成 3 s、128 kbps、48 kHz 的 libmp3lame 文件：

- `TSSE=Lavf63.1.102`；
- `Info` 帧内**没有** `Lavf…` 编码器串（`Lavf` 只在 ID3 TSSE）；
- LAME tag 结构相同（`LAME4.0` + `0x55`），但版本串不同。

**结论**：目标的 `Info` 帧内 `Lavf55.10.100` 是旧版 FFmpeg muxer 的写法；当前 FFmpeg 已不复现。目标确为旧版 FFmpeg 2.0 时代构建的一次完整转码，而不是现代 FFmpeg 的 remux/copy。

### 6.3 这一组合更可能来自哪里？

| 可能来源 | 支持 | 反对 | 判定 |
|---|---|---|---|
| 在线 MIDI 转换服务（如 SolMiRe） | 服务端常把 TiMidity 渲染的 WAV 交给 FFmpeg+LAME；SolMiRe 支持 EAWPats | 无 SolMiRe 输出样本/编码器文档；默认 SGM | 不能排除，B 级 |
| 桌面软件导出 | 一些老 MIDI 工具调用外部 LAME/FFmpeg | 桌面 MIDI 软件通常自带编码器，少用 FFmpeg 2.0 | 可能性较低，C |
| 广告平台统一转码 | 平台有转码流水线 | 平台 2022 年通常用现代 FFmpeg；同批 mock 视频是 2015 旧编码，说明是旧资产重传 | 最可能是“旧资产”，不是 2022 新转码，B |
| 旧资产/旧工具链产出，后被平台采用 | 编码器 2013、mock 视频 2015、2022 集中入库 | 无法确定原生产者 | **最合理**，B |

**明确回答**：现有证据**不能区分**“在线服务产出”与“某个旧桌面/脚本工具链产出”；但可以较强地排除“2022 年穿山甲平台用现代 FFmpeg 新转码”。`Lavf55.10.100 + LAME3.98.2` 是“旧工具链”指纹，不是平台新流水线指纹。

---

## 7. 综合结论：最可能的来源链

```text
某首 8 小节、120 BPM、C 大调 ii–V–I 的钢琴 MIDI（作者/来源未知）
        │
        │  TiMidity++ 类引擎 + EAWPATS acpiano（实验 B/C 已验证采样同源）
        ▼
PCM/WAV（可能 44.1 kHz，未定）
        │
        │  旧 FFmpeg（lavf 55.10.100，2013-06-24/25 构建）+ libmp3lame 3.98.2
        ▼
MP3 128 kbps CBR / 48 kHz / 立体声（目标文件）
        │
        │  2022-08-08 11:33–11:36 GMT 同步入库
        ▼
穿山甲 CDN 三桶：ad-pattern / ad-pattern-sg / ad-pattern-va
        │
        │  Renderer 物料中心 AUDIO mock 默认值
        ▼
2022–2026 多个 Renderer 版本（1.0.542/550/553/2512、国际 1aff91）
```

**能确认的**：

- 目标文件是平台 mock/预览素材，不是普通广告主素材（A）；
- 2022-08-08 三桶同步部署（A）；
- 音频功能引入窗口 2022-03-30–2023-07-25（B+）；
- 编码链是 2013 FFmpeg + LAME 3.98.2（B+）；
- SolMiRe 有 EAWPats 能力（B）。

**不能确认的**：

- 作曲者、原始 MIDI、实际制作软件（S=0）；
- 该曲进入真实广告的具体路径（模板默认值/广告主复用/其他）；
- 该文件在 2022-08-08 进入穿山甲之前的原始产出方；`Last-Modified` 只能证明入库/发布，不能证明它此前不在其他平台、素材库或服务中；
- 旧工具链的具体产品名（在线服务 vs 桌面/脚本）。

---

## 8. 五个必答问题

### 8.1 本轮有什么此前没有发现的新证据？

1. **A 级**：目标文件是穿山甲 Renderer 物料中心 AUDIO mock 默认素材；1.0.553 的唯一引用点、URL 推导、当前 1.0.2512 仍保留。
2. **A 级**：目标文件在 2022-08-08 11:33–11:36 GMT 同步部署到国内/SG/VA 三桶，MD5 相同。
3. **A 级**：Wayback 2026-11-29 存档与目标 SHA-256 完全一致。
4. **B+**：音频功能引入窗口 2022-03-30–2023-07-25；1.0.377（2022-03-30 实测）无音频，1aff91（2023-07-25 实测）有。
5. **B**：Android SDK 5.0.0.3（2022-12-19）新增“有声广告”，与 2022-08-08 资源部署吻合。
6. **B+**：目标 MP3 为旧 FFmpeg 55.10.100 + LAME 3.98.2 的一次完整转码；当前 FFmpeg 63 对照不复现 Info 帧编码器串。
7. **B**：同目录 mock 视频 `game.mp4` 为 lavf 56.25 旧编码、2022-03-11 重传，说明 mock 资产包是旧资产。
8. **B**：SolMiRe 的 15 个 soundfont 中包含 EAWPats，支持 128 kbps Stereo/混响；但无输出样本。
9. **B（阴性）**：`static/` 下无源 MIDI/WAV 兄弟文件；midishow 扒谱需 3 积分；SolMiRe `/uploads/*` 无 MP3 存档。

### 8.2 哪些证据可以直接写入失传媒体中文维基？

**可以写入（附证据等级/链接）**：

- 目标文件是穿山甲物料中心 AUDIO mock 默认素材（A）；引用 Renderer 1.0.553/1.0.2512 代码与存档 package.json。
- 2022-08-08 三桶同步部署（A）；列出三个 URL 与 Last-Modified。
- Wayback 2026-11-29 存档 SHA-256 一致（A）。
- 音频功能引入窗口 2022-03-30–2023-07-25（B+）；注明依据 Tweasel 数据集。
- Android SDK 5.0.0.3（2022-12-19）有声广告（B）。
- 目标 MP3 的编码指纹是旧 FFmpeg 55.10.100 + LAME 3.98.2（B+）；注明 `LAME3.98.2` 在尾部音频帧的 ancillary data，不是 ID3。
- 同目录 mock 视频旧编码、2022 重传（B）。

**不应写入/需谨慎**：

- “已找到作曲者/原始 MIDI/制作软件”——没有。
- “SolMiRe 制作了该曲”——只有能力匹配，没有输出样本。
- “2019 年起源”“Noriaki 8039”“Games Station”——C 级/时间不符/无证据。
- 把 `Last-Modified` 当成创作时间——必须明确是入库/发布批次时间。

**建议措辞**：

> 2026-12 的取证发现，该音频是穿山甲广告渲染器（Renderer）物料中心的 AUDIO 类型 mock/预览默认素材，文件于 2022-08-08 同步部署到国内、新加坡、弗吉尼亚三个资源桶；其 MP3 由旧版 FFmpeg（Lavf55.10.100，2013 年构建）与 LAME 3.98.2 转码。原始 MIDI、作曲者与实际制作软件仍未确认。

### 8.3 是否找到原始 MIDI、作者或实际制作软件？

- **原始 MIDI**：没有。midishow 257671 是 2026 年社区扒谱，不是原件；`static/` 下无 `.mid/.wav` 兄弟文件。
- **作者**：没有。没有 ID3 作者字段、版权记录、平台元数据或可核验的作曲者信息。
- **实际制作软件**：没有确认。只能确认编码器类别（旧 FFmpeg + LAME）与音色/引擎类别（EAWPATS + TiMidity 类）；SolMiRe 是能力匹配候选，但未证实。

**S 级证据 = 0。**

### 8.4 哪些候选已经可以排除或降低优先级？

| 候选/假设 | 处理 | 理由 |
|---|---|---|
| FluidSynth 2.6.3 作为目标引擎 | 排除 | 实验 C 起音晚约 60 ms（既有成果） |
| 立体声 SF2 采样变体解释宽度 | 排除 | eawpats.sf2 579 条采样全 mono（既有成果） |
| 简单 Haas/固定延时 | 排除 | 目标 M→S R²=0.139，无固定延时峰（既有成果） |
| Games Station《Level 9》 | 排除（弱） | 社区自查无重叠；专辑疑 AI |
| Noriaki 8039《Blue Moon》 | 降优先级 | 2023-05-19 晚于最早广告影像 2023-04-19 |
| “2019 年起源” | 不采信 | 无具体作品/链接 |
| SolMiRe 默认音色直接产出 | 降优先级 | 默认 SGM，不是 EAWPats |
| 2022 年平台现代 FFmpeg 新转码 | 基本排除 | 目标编码器 2013；同批 mock 视频 2015；旧资产重传 |

### 8.5 下一条最有价值的调查路线是什么？

**第一优先：补 2022-08 至 2022-12 的国内 Renderer 构建/模板配置。**

- 目标：找到音频功能刚上线时的 Renderer 版本（build hash）、物料中心/模板默认值逻辑，确认 `audio_material.mp3` 是否从“有声广告”发布起就是默认 mock；
- 方法：Tweasel 其他数据集、第三方 APK/HAR 归档、Pangle SDK 预览工具、公开沙箱报告；不用暴力枚举版本号；
- 价值：把 B+ 时间线收紧到月/周，并可能找到模板默认值，解释该曲如何进入真实广告。

**第二优先：找 2013–2015 年 SolMiRe 用户转换成品。**

- 目标：找到带 `Lavf55.10.100 + LAME3.98.2` 的 SolMiRe 输出 MP3；
- 方法：老论坛附件、网盘镜像、用户上传的“MIDI 转 MP3”成品；检查 TSSE/LAME/帧结构；
- 价值：若同指纹，SolMiRe 从 B 升 A；若不同，排除 SolMiRe。

**第三优先：定向检索 2010–2015 年中文广告模板/素材站的钢琴 BGM 目录。**

- 目标：寻找 8 小节、120 BPM、ii–V–I 的相同循环；
- 方法：限定有明确年代和目录结构的素材站/模板包，不做全网 MIDI 扫描；
- 价值：若找到同一曲目，可能指向素材供应商/原始 MIDI。

---

## 9. 局限

1. `Last-Modified` 不是创作时间；2022-08-08 只是入库/发布批次。
2. `Lavf55.10.100` 是库版本窗口，不是编码日期；旧二进制可在多年后使用。
3. `audio_material.mp3` 是 mock 默认值；真实广告使用该文件的具体路径未闭合。
4. Tweasel 完整行数据不可达；我们只能使用搜索索引中的行与 GitHub 元数据，无法做全量统计。
5. Wayback 对 `ad-pattern` 覆盖稀疏；没有 2021–2023 的构建/清单。
6. SolMiRe 无输出样本；能力匹配不等于产出证据。
7. 社区线索（Noriaki/Games Station/2019/古筝）均未达到 B 级以上。

---

## 10. 复现

### 10.1 脚本

- `experiments/D/mp3_forensics.py`：解析 ID3/Xing/LAME tag/帧结构；
- `experiments/D/cc_scan.py`：Common Crawl 索引扫描（本轮因 504 未产出有效结果，保留脚本）；
- `experiments/D/build_manifest.py`：生成 `manifest.json`。

### 10.2 关键命令

```bash
# 目标文件
curl -I https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/static/audio_material.mp3

# 历史 build（示例）
curl -I https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/renderer/0b9824/index.js
curl -I https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/renderer/bd0d24/index.js

# MP3 指纹
python3 experiments/D/mp3_forensics.py <audio_material.mp3>
```

### 10.3 结构化结果

- `results/expD/mp3_tag.json`：目标 MP3 帧/Xing/LAME 解析；
- `manifest.json`：取得文件的 SHA-256/MD5/大小/来源/日期；
- `candidates.json`：候选软件/服务及支持/反证；
- `EVIDENCE.md`：证据台账；
- `FINDINGS.md`：新增发现；
- `search_log.md`：检索路线与失败原因。

### 10.4 第三方资源

本轮取得的 renderer JS、mock 视频、SolMiRe 页面、社区页面均为第三方内容，**只保存本地 `raw/` 并记录哈希/URL，不随仓库再分发**。`raw/` 已在 `.gitignore` 中排除。

---

## 附录 A：本轮关键 URL

| 用途 | URL |
|---|---|
| 目标文件 | `https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/static/audio_material.mp3` |
| 当前 package.json | `https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/renderer/package.json` |
| 1.0.553 package 存档 | `https://web.archive.org/web/20240703045503id_/https://sf3-ttcdn-tos.pstatp.com/obj/ad-pattern/renderer/package.json` |
| 1.0.553 JS 存档 | `https://web.archive.org/web/20240706142436id_/https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/renderer/0b9824/index.js` |
| 目标文件存档 | `https://web.archive.org/web/20261129130833id_/https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/static/audio_material.mp3` |
| Bitdefender 2020 | `https://www.bitdefender.com/en-gb/blog/labs/infected-zoom-apps-for-android-target-work-from-home-users` |
| EasyList #8119 | `https://github.com/easylist/easylist/issues/8119` |
| Tweasel 数据说明 | `https://data.tweasel.org/`；`https://github.com/tweaselORG/data.tweasel.org` |
| Pangle Android SDK 记录 | `https://www.csjplatform.com/supportcenter/5395` |
| SolMiRe Advanced 存档 | `https://web.archive.org/web/20101127191811id_/http://solmire.com/advanced` |
| midishow 扒谱 | `https://www.midishow.com/zh-tw/midi/257671.html` |
| 已知最早影像 | `https://www.bilibili.com/video/BV1Gs4y1d7t6` |
| wiki 研究视频 | `https://www.bilibili.com/video/BV1whNR6uEAa` |

## 附录 B：构建哈希表

见 `raw/build_hashes.tsv`（本地）与 `manifest.json`。核心值：

| build | MD5 | SHA-256 |
|---|---|---|
| 99093f | `0f4eeff8f4ebfa230471c43dbf2e8bae` | `9447dbc68a6b84d81a2f2a794f8be753d553ec581e9055f4c30c054a873571dc` |
| bd0d24 | `e256d3f55569081f3ba96b2e92ffa4d1` | `7c9fe1655b0852c7a2ce082a9cc138afea2ce6df3383c0be08b1e3fae62541d5` |
| a1aa15 | `1abc31f8e73e99e6be32feef58cffc97` | `6e5707b97f0dc50c0acc4de41f95c454c82acd98138de80b21219c9955e52971` |
| 1aff91 | `51aa146c5667132c2ad6810deedfd3a3` | `839ff5c8a71e34225a05e357ca102c8f3a848772ec28c0e511ab85c13c8e3764` |
| ec5e2b | `3635d1f849075ef333f78d609509cfc7` | `f1480555d3bd1cfc47f13714fc39eb74d98ed5632ffa040f63d39dfeecc85f93` |
| c1855e | `c92f5fc7425dacf38483b7af63d74529` | `ae27767b5485f608d86abec27b717fa1bb875cb02db529abdce3396ff2f7b5a6` |
| 0b9824 | `c1af1755b44c18c6a139efaadcaaddad` | `9842cdfc1931aac4d9a7b457ff19a70601da3468f462aec2993e05026f2651de` |
| 2512 | `47c2294b730ce3a15538251f2cfbeab0` | `7ba2897e62a3e541f2fa20ad0808f6e3ea5685578bc74ed35eaa54e21028de33` |
