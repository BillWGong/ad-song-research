# 实验 D 证据台账（EVIDENCE）

**检索/取证日期**：2026-12-07（Asia/Shanghai）  
**目标文件**：`https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/static/audio_material.mp3`  
**目标 SHA-256**：`44c139d9ccd6096ce729ebee8109d57d40c00aef5beea6fe62796ad12008177e`  
**目标 MD5**：`c6289c44f81267ac6a5b0b99053c61ed`

证据等级：**S** 直接确认原始 MIDI/作者/素材来源；**A** 直接关联目标文件与某历史软件、服务或资源包；**B** 独立技术证据、缩小候选；**C** 技术相容性/间接线索。  
> 本轮没有 S 级证据。A 级证据只证明“目标文件在穿山甲系统中的角色与部署”，不证明作曲者或原始 MIDI。

---

## 一、目标文件与存档

### E-D01｜Wayback 存档中的目标文件与线上文件逐字节一致（A）

| 项目 | 内容 |
|---|---|
| 线上 URL | `https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/static/audio_material.mp3` |
| 线上 HEAD（2026-12-07） | HTTP/2 200；`content-length: 289965`；`etag: "c6289c44f81267ac6a5b0b99053c61ed"`；`last-modified: Mon, 08 Aug 2022 11:33:55 GMT` |
| Wayback 捕获 | `https://web.archive.org/web/20261129130833id_/https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/static/audio_material.mp3` |
| 捕获时间 | 2026-11-29 13:08:33 UTC（CDX） |
| 存档文件 SHA-256 | `44c139d9ccd6096ce729ebee8109d57d40c00aef5beea6fe62796ad12008177e`（与目标一致） |
| CDX digest | `PVH5ABUPROY27K2TLYSGRCG42LZYSJUP` |
| 取证文件 | `raw/wb_audio_material_20261129.mp3`（289,965 bytes） |

**结论**：公开网页存档中存在该文件的独立副本，字节与目标完全相同。该证据把“目标文件的公开可核验性”从单一 CDN 提升到“CDN + 网页存档”双来源；仍不涉及作者。

### E-D02｜同一文件在三个穿山甲资源桶中同时部署，时间集中在 2022-08-08 11:33–11:36 GMT（A）

| 桶 | URL | ETag/MD5 | Last-Modified |
|---|---|---|---|
| 国内 `ad-pattern` | `https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/static/audio_material.mp3` | `c6289c44f81267ac6a5b0b99053c61ed` | 2022-08-08 11:33:55 GMT |
| 国际 `ad-pattern-sg` | `https://sf16-static.i18n-pglstatp.com/obj/ad-pattern-sg/static/audio_material.mp3` | `c6289c44f81267ac6a5b0b99053c61ed` | 2022-08-08 11:36:15 GMT |
| 国际 `ad-pattern-va` | `https://sf16-static.i18n-pglstatp.com/obj/ad-pattern-va/static/audio_material.mp3` | `c6289c44f81267ac6a5b0b99053c61ed` | 2022-08-08 11:36:18 GMT |

**结论**：三份文件 MD5 完全相同，上传时间相差不到 3 分钟，属于同一次多区域发布/迁移批次。`Last-Modified` 是对象入库时间，不是创作时间；但它能证明该文件在 2022-08-08 已被作为平台静态资源部署。

---

## 二、穿山甲 Renderer 代码中的直接引用

### E-D03｜Renderer 1.0.553（build `0b9824`）把 `audio_material.mp3` 用作“物料中心”的 AUDIO mock 默认值（A）

**来源 1（存档清单）**  
`https://web.archive.org/web/20240703045503id_/https://sf3-ttcdn-tos.pstatp.com/obj/ad-pattern/renderer/package.json`

```json
{"name":"ad-pattern-renderer","version":"1.0.553","main":"https://sf3-ttcdn-tos.pstatp.com/obj/ad-pattern/renderer/0b9824/index.js", ...}
```

存档文件：`raw/wb_package_20240703.json`；线上同路径 `https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/renderer/package.json` 当前已更新为 1.0.2512。

**来源 2（存档 JS）**  
`https://web.archive.org/web/20240706142436id_/https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/renderer/0b9824/index.js`  
存档文件 `raw/wb_0b9824_index_20240706.js`，MD5 `c1af1755b44c18c6a139efaadcaaddad`，与线上 `https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/renderer/0b9824/index.js` 的 MD5 完全一致（1,286,455 bytes）。

**关键代码（去混淆后仍为原始压缩代码，节选）**：

```js
// 物料中心取值逻辑：mock 模式下按媒体类型返回占位素材
if(r.useMockData){
  switch(...){
    ...
    case dt.AUDIO:
      return "https://"+n+"/static/audio_material.mp3";   // n = getDefaultCDNBaseUrl()
  }
}
```

其中（等价伪代码；压缩原文为 `e.prototype.getDefaultCDNHost=function(){return ft}` 等）：

```js
getDefaultCDNBaseUrl = function(){
  return "//" + this.getDefaultCDNHost() + "/obj/" + this.getDefaultCDNBucket();
}
getDefaultCDNHost(){ return ft; }              // ft = Object(u.a)() → "sf3-fe-tos.pglstatp-toutiao.com"
getDefaultCDNBucket(){ return "ad-pattern"; }
```

`u.a` 的定义为：

```js
function r(t,e){
  return "sf" + (e?"1":"3") + "-fe-tos." + (t?"pglstatp-toutiao-b.com":"pglstatp-toutiao.com");
}
```

**字符串计数**：`raw/renderer_0b9824_index.js` 中 `audio_material` 出现 **1 次**；`.mp3` 出现 **1 次**；没有 `defaultMusic`、`defaultAudio`、`backgroundMusic`、`musicId`、`audioId` 字段。

**语义**：`useMockData` 是渲染器的 mock/预览开关。正常线上广告渲染时该旗标默认为 `false`，bundle 内没有把它设为 `true` 的路径；它由外部预览/编辑器宿主注入。该分支的用途是：当物料中心选择“音频”类型但处于 mock/预览模式时，用一个平台内置的示例音频作为占位值。

**素材 ID 逻辑**：mock 分支先按传入的物料 ID `t` 在 `aiMaterialList` 中查找到对象，再按 `mediaType` 返回静态占位资源；`audio_material.mp3` 本身**没有固定素材 ID、音乐 ID 或曲库字段**。非 mock 分支才读取 `dynamic_creative.material_center` 中该 ID 的 `value`（广告主实际上传的 URL）。这进一步说明它是“按类型兜底”的占位默认值，而不是曲库中的一首可检索曲目。

**结论（A）**：目标文件被穿山甲 Renderer 直接引用，角色是**物料中心 AUDIO 类型的 mock/默认示例音频**。这是目前对“该音频进入穿山甲广告系统之前是什么”的最直接回答。

### E-D04｜当前 Renderer 1.0.2512（build `1.0.0.2512`）仍保留同一 mock 分支（A）

| 项目 | 内容 |
|---|---|
| URL | `https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/build/renderer/1.0.0.2512/index.js` |
| 大小/MD5 | 1,518,867 bytes / `47c2294b730ce3a15538251f2cfbeab0` |
| `audio_material` 计数 | 1 |
| 代码 | 与 E-D03 相同的 `case dt.AUDIO: return "https://"+n+"/static/audio_material.mp3"` 结构 |

**结论**：从 1.0.553（2024）到 1.0.2512（当前），该文件一直是渲染器 mock 音频的引用目标；文件在平台侧被长期维护。

**v3 引擎的阴性对照**：2024-07 package.json 中的 v3 构建 `renderer-v3-test/3.0.24`（137,052 bytes，MD5 `4dab511d2b2f812d153fbb6e675cd4cf`）与当前 v3 `3.1.0.1065` 均**不含** `audio_material`/`AUDIO`/`useMockData`。说明该 mock 分支是 **v1 renderer 的物料中心逻辑**，不是所有引擎共有；但当前 package.json 的 `main` 仍指向 v1 `1.0.0.2512`，因此该引用仍在主路径上。

### E-D05｜1.0.542（`ec5e2b`）与 1.0.550（`c1855e`）也包含同一分支（A）

| build | 版本（同目录 package.json） | 大小 | MD5 | Wayback 捕获 |
|---|---|---|---|---|
| `ec5e2b` | 1.0.542 | 1,283,172 | `3635d1f849075ef333f78d609509cfc7` | 2024-08-09 13:25:20 |
| `c1855e` | 1.0.550 | 1,286,050 | `c92f5fc7425dacf38483b7af63d74529` | 2024-09-30 09:47:27 |

两者 `audio_material` 计数均为 1。这排除了“只有 1.0.553 一个偶发构建引用该文件”的可能。

---

## 三、时间窗口：音频功能何时进入 Renderer

### E-D06｜1.0.377（`bd0d24`）没有音频支持；该构建在 2022-03-30 被 Tweasel 数据集实际观测（B+）

| 项目 | 内容 |
|---|---|
| URL | `https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/renderer/bd0d24/index.js` |
| 大小/MD5 | 1,079,691 bytes / `e256d3f55569081f3ba96b2e92ffa4d1` |
| 同目录 package.json | `{"name":"ad-pattern-renderer","version":"1.0.377", ...}`（线上可取，200） |
| 字符串计数 | `audio` 0；`AUDIO` 0；`audio_material` 0；`getDefaultCDNBaseUrl` 0 |
| Tweasel 观测 | dataset `informed-consent`，行号 102337/102339 等，`startTime=2022-03-30T15:02:16.784775+00:00`，iOS `FlipClock/3`，请求 `/obj/ad-pattern/renderer/package.json?aid=5000546&version_code=4.1.0.2`、`bd0d24/index.html`、`bd0d24/index.js`、`bd0d24/fallback.js`、`bd0d24/vendors~lp-sdk.js` |
| 数据集说明 | “A Study of ‘Consent Dialogs’ on Android and iOS”，数据采集 **2022 年 3–4 月**（Tweasel 官网与 `datasets.json`） |

**结论**：2022-03-30 实际投放使用的 Pangle SDK 4.1.0.2 对应 renderer 1.0.377，**完全没有音频类型**。这给“音频功能引入”提供了下界（不早于 2022-03-30 的实际构建）。

### E-D07｜1.0.317（`a1aa15`）同样没有音频支持（B）

| 项目 | 内容 |
|---|---|
| 来源 | 国际 `package.json`：`https://sf16-static.i18n-pglstatp.com/obj/ad-pattern-sg/renderer/package.json`，version 1.0.317，build `a1aa15` |
| URL | `https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/renderer/a1aa15/index.js` |
| 大小/MD5 | 937,309 bytes / `1abc31f8e73e99e6be32feef58cffc97` |
| 字符串计数 | `audio` 0；`AUDIO` 0；`getDefaultCDNBaseUrl` 0；`material_center` 存在 |

**结论**：物料中心已经存在，但音频媒体类型尚未加入。进一步支持“音频是物料中心后续扩展”的判断。

### E-D08｜1.0.124（`99093f`）无任何音频代码；Bitdefender 2020-03-31 记录（B）

| 项目 | 内容 |
|---|---|
| Bitdefender 博客 | `https://www.bitdefender.com/en-gb/blog/labs/infected-zoom-apps-for-android-target-work-from-home-users`，2020-03-31 |
| 博客引用 | `{"name":"ad-pattern-renderer","version":"1.0.124","main":"https://sf3-ttcdn-tos.pstatp.com/obj/ad-pattern/renderer/99093f/index.js"}` |
| 我们的复核 | `https://sf3-ttcdn-tos.pstatp.com/obj/ad-pattern/renderer/99093f/index.js`，245,135 bytes，MD5 `0f4eeff8f4ebfa230471c43dbf2e8bae`，与博客一致；`audio` 0 次 |

**结论**：2020 年的 renderer 没有音频概念；音频能力是 2022 年之后新增的。

### E-D09｜2023-07 的国际 Renderer `1aff91` 已包含 mock 音频分支（B+）

| 项目 | 内容 |
|---|---|
| Tweasel 观测 | dataset `monkey-july-2023`，2023-07-25/26，`sf16-static.i18n-pglstatp.com/obj/ad-pattern-va/renderer/1aff91/index-va.html`、`index.js`、`vendors~lp-sdk.js`；`sf16-static.i18n-pglstatp.com/obj/ad-pattern-sg/renderer/1aff91/...` |
| 线上文件 | `https://sf16-static.i18n-pglstatp.com/obj/ad-pattern-va/renderer/1aff91/index.js`，1,145,816 bytes，MD5 `51aa146c5667132c2ad6810deedfd3a3` |
| 字符串计数 | `audio_material` 1；`AUDIO` >0；`getDefaultCDNBaseUrl` >0 |
| 代码 | `case dt.AUDIO: return "https://"+n+"/static/audio_material.mp3"`；国际版同样通过 `getDefaultCDNBaseUrl()` 构造 `/static/audio_material.mp3`；SG/VA 桶中的同名文件与国内 MD5 相同（E-D02） |

**结论**：到 2023-07-25，国际版 renderer 已经在使用同一 mock 音频路径；对应桶中的文件与国内文件 MD5 相同（E-D02）。**音频功能引入窗口 = 2022-03-30（1.0.377 无）至 2023-07-25（1aff91 有）**。

### E-D10｜穿山甲 Android SDK 5.0.0.3（2022-12-19）新增“有声广告”（B）

来源：`https://www.csjplatform.com/supportcenter/5395`（SDK 版本发布记录）

```text
| 5.0.0.3 | 2022-12-19 | ... 【新增】媒体是否允许SDK申请使用录音权限，录音权限用于语音互动，增加广告趣味性；
【新增】穿山甲有声广告； ... |
```

**结论**：平台在 2022-12-19 正式发布“有声广告”能力；目标资源在 2022-08-08 已部署，时间上符合“为音频广告/物料中心提前准备默认素材”。

---

## 四、文件自身的技术指纹

### E-D11｜目标 MP3 是 FFmpeg 55.10.100 + libmp3lame 3.98.2 的一次完整转码（B+）

用 `mp3_forensics.py` 解析（结果 `results/expD/mp3_tag.json`）：

| 项目 | 值 |
|---|---|
| 容器 | MPEG-1 Layer III，CBR 128 kbps，48 kHz |
| ID3v2 | 45 bytes，仅 `TSSE=Lavf55.10.100` |
| 首帧 | 通道模式 `stereo`；帧长 384 bytes；CRC 关闭 |
| `Info`（Xing）头 | 存在，`frames=754`、`bytes=289920`、含 100 字节 TOC |
| Xing 帧内编码器串 | 偏移 197 处为 `Lavf55.10.100`（FFmpeg 2.0 时代 muxer 写法） |
| 尾部 LAME tag | 两个 `LAME3.98.2` 字符串（偏移 289,065 / 289,418），后接 `0x55` 填充，位于文件尾部连续两个帧的 ancillary data 内（其后的最后一帧仍为音频数据） |
| 总帧数/总字节 | 755 帧（含 Info 帧）/ 289,920 bytes；ID3 45 bytes；无额外尾部 |
| 时长（帧计） | 754 × 1152 / 48000 = 18.096 s（ffprobe 报 18.084 s，差异为编码延迟/padding 计法） |

**对照实验**：用当前环境 FFmpeg 生成 3 s、128 kbps、48 kHz 的 libmp3lame 文件（`raw/control_ffmpeg_current.mp3`）：

- `TSSE=Lavf63.1.102`；
- `Info` 帧内**没有** `Lavf…` 编码器串（`Lavf` 只出现在 ID3 TSSE）；
- LAME tag 的结构相同（`LAME4.0` + `0x55` 填充），但版本串不同。

**结论**：目标文件符合“旧版 FFmpeg（lavf 55.10.100）调用 libmp3lame 3.98.2，一次 CBR 128 kbps / 48 kHz 立体声转码”的完整指纹；不是现代 FFmpeg（63.x）转码，也不是简单 remux/copy。`Lavf55.10.100` 的库版本窗口为 2013-06-24/25（沿用仓库既有验证），说明编码器属于 FFmpeg 2.0 时代构建。

### E-D12｜同一资源目录的 mock 视频由旧版 FFmpeg（Lavf56.25.101）编码，说明 mock 素材包是“旧资产 + 2022 年重新上传”（B）

| 项目 | 内容 |
|---|---|
| URL | `https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/vendor/images/game.mp4` |
| 大小/ETag | 66,406,909 bytes / `847ba7af9a759e958f01701144ada633` |
| Last-Modified | 2022-03-11 15:59:52 GMT |
| 编码 | H.264 1080p + AAC 128 kbps 44.1 kHz；`format_tags.encoder = Lavf56.25.101` |
| 同类 mock 图 | `.../static/icon.png`，7,796 bytes，Last-Modified 2022-03-11 04:25:04 GMT |

**结论**：平台 mock 素材并非 2022 年用新工具生成：视频是 FFmpeg 2.7/2.8 时代（lavf 56.25）的旧编码，却在 2022-03-11 重新上传；图片同批上传。音频（lavf 55.10，2013 时代）与视频（lavf 56.25，2015 时代）共同支持“mock 资产是历史遗留素材，2022 年集中入库”的解释。这是 B 级旁证，不能单独证明音频的创作年代。

### E-D13｜目标目录没有源 MIDI/WAV 等兄弟文件（B，阴性）

对 `obj/ad-pattern/static/` 下 12 个合理候选名（`audio_material.mid`、`audio_material.wav`、`audio_material`、`audio.mid`、`audio.mp3`、`music.mid`、`music.mp3`、`default_audio.mp3`、`default_music.mp3`、`bgm.mp3`、`audio_material_1.mp3`、`audio_material_source.mp3`）逐一 HEAD：全部 **404**。Wayback 的 `static/*` 列表中也只有 `audio_material.mp3` 一个音频文件。

**结论**：源 MIDI/WAV 不在同一公开静态目录；不能通过猜路径取得工程文件。

---

## 五、SolMiRe 与历史 MIDI 转换服务

### E-D14｜SolMiRe 确实支持 EAWPats，并提供 128 kbps 立体声、混响/合唱、移调/变速（B）

来源（Wayback，均取 `id_` 原文）：

| 页面 | 存档 URL | 关键内容 |
|---|---|---|
| Advanced（2010-11-27） | `https://web.archive.org/web/20101127191811id_/http://solmire.com/advanced` | Soundfont 下拉列表包含 **`EAWPats`**、`FluidR3`、`Merlin Vienna`、`SGM V2.01` 等 15 个；Encoding options：`64Kbps`/`96Kbps`/`128Kbps`/`192Kbps`/`256Kbps`、`Stereo`/`Mono`；Effects：`Reverb`、`Chorus` |
| Home（2010-11-01） | `https://web.archive.org/web/20101101111057id_/http://solmire.com/?p=2` | 默认 Soundfont 为 `SGM V2.01`；默认 `128Kbps Stereo`；支持 Tempo/Key 调整；15 个 instrument sets |
| Help（2012-10-06） | `https://web.archive.org/web/20121006002536id_/http://solmire.com/help.php` | 说明上传、转换、编辑、特效、Karaoke 等流程 |
| 2016 midi-info 页 | `https://web.archive.org/web/20161109081811id_/http://solmire.com/midi-info/1000808/rage-of-the-winter-mid.html` | 展示 “conversion settings”（Soundfont、Tempo、Key、Bitrate 128Kbps）与 MP3 波形图 |
| MP3 download 页（2012-12-02） | `https://web.archive.org/web/20121202012033id_/http://solmire.com/mp3download.php` | 下载链接指向 `http://solmire.com/uploads/<name>.mp3`；上传文件 **约 1 小时后删除** |

**能力匹配**：EAWPats + 128 kbps Stereo + Reverb/Chorus + Tempo/Key，足以产生与目标“EAWPATS acpiano + TiMidity 类引擎 + 混响/立体声”相容的结果。

**反证/缺口**：
- 默认音色是 SGM V2.01，不是 EAWPats；用户必须主动选择 EAWPats。
- 没有任何 SolMiRe 输出 MP3 留存：`/uploads/*` 的 CDX 仅有目录页（301/200），无 MP3 文件；站点声明转换文件约 1 小时后删除。
- 没有找到 SolMiRe 使用 FFmpeg/LAME 的文档、源码或服务器配置；因此无法把 `Lavf55.10.100 + LAME3.98.2` 指纹归因于 SolMiRe。
- 2026 年 `solmire.com` 已不再提供原服务（CNAME 到 `pltraffic7.com`，返回 parking 页面）。

**结论（B）**：SolMiRe 从“纯猜测”升级为**有明确能力匹配的候选服务**，但仍是 B 级，不能写成“目标由 SolMiRe 制作”。

---

## 六、原始 MIDI 与社区线索

### E-D15｜社区 MIDI 是 2026 年的扒谱，不是原件；下载需 3 积分（B，阴性）

| 项目 | 内容 |
|---|---|
| 页面 | `https://www.midishow.com/zh-tw/midi/257671.html`（2026-12-07 可访问） |
| 标题 | 广告の小曲（诡异广告音乐） |
| 上传者/日期 | 小流汗黄豆，2026/8/25 |
| 说明 | “由B站UP主拂晓_Music扒谱，我转为MIDI上传。（曲谱：https://www.bilibili.com/video/BV1rQM66uEoQ）” |
| MIDI 属性 | GM1；MIDI TYPE 1；1.26 KB；00:16；BPM 120；2 个有音符音轨（Piano 1：60 音符，F3–F5；Piano 2：46 音符，C2–C4） |
| 下载 | `https://www.midishow.com/zh-tw/midi/download?id=257671` 返回页面提示需要 **3 积分/登录**；未绕过 |
| 许可 | 页面标注 CC0 |

**结论**：该 MIDI 是社区对目标录音的二次扒谱，**不能作为原始 MIDI**；其 BPM 120、16 s、双钢琴轨与既有分析一致，可作为结构交叉校验。下载受积分/登录限制，按规则记录障碍，不绕过。

### E-D16｜社区其他“来源”线索均为 C 级，未验证

| 线索 | 日期/来源 | 状态 |
|---|---|---|
| Noriaki 8039《Blue Moon》→《Piano No. 1》 | 2023-05-19，Apple Music/Gaana | 发行晚于已知最早广告影像（2023-04-19），不可能是更早来源；未取得音频做波形比对 |
| Games Station《Level 9 (Classic edition)》→《America》 | 社区 2026-03-30 说法 | 社区自查“无重叠”，专辑疑为 AI 生成；C 级 |
| 古筝曲《我如古城一般爱你》1:27–1:30 混入本曲 | 陈新《remember No.1》，2024-12-31；2026-04-03 社区发现 | 只能证明本曲不晚于 2024-12；不指向原始来源；C 级 |
| “2019 年就听过” | B站视频标题 `[U|S?] "广告の小曲" (~2019/-2023)` | 无具体作品/链接；C 级 |
| 2023-04-19 B站广告合集 | `BV1Gs4y1d7t6` | 已知最早公开影像；B 级（既有成果） |

---

## 七、检索基础设施与失败记录（摘要）

| 路线 | 结果 |
|---|---|
| `web.archive.org` 直连 | 超时；通过本机系统代理 `127.0.0.1:12450` 成功（非绕过访问控制，仅使用本机网络代理） |
| Wayback CDX `ad-pattern/*` | 仅覆盖 2020（`8c569b`）、2024（`0b9824`/`ec5e2b`/`c1855e`）、2026 音频；**没有 2021–2023 的 package.json/构建** |
| Common Crawl index（pglstatp 前缀） | 多次 504 Gateway Time-out；`sf3-ttcdn` 精确查询无相关捕获 |
| `data.tweasel.org` HTTPS | 连接超时；通过搜索索引中的 Datasette 行与 GitHub `datasets.json` 元数据交叉确认 |
| `grep.app` / Sourcegraph 代码搜索 | 被安全验证/登录阻断，无结果 |
| urlscan.io API | 免费窗口仅近 30 天，无 2022–2024 命中 |
| AlienVault OTX | URL 指标页可读；`url_list` 需授权（403），未绕过 |
| `solmire.com` 现站 | 已停服，DNS 指向 parking；历史页面全部来自 Wayback |
| SolMiRe `/uploads/*` MP3 | 无任何存档；转换文件约 1 小时后删除 |

---

## 八、证据分级汇总

| ID | 等级 | 一句话 |
|---|---|---|
| E-D01 | A | Wayback 存档与线上目标文件 SHA-256 完全相同 |
| E-D02 | A | 目标文件在三桶同日同时段部署，MD5 相同 |
| E-D03 | A | Renderer 1.0.553 直接把 `audio_material.mp3` 用作物料中心 AUDIO mock 默认值 |
| E-D04 | A | 当前 1.0.2512 仍保留同一引用 |
| E-D05 | A | 1.0.542/1.0.550 也保留同一引用 |
| E-D06 | B+ | 1.0.377（2022-03-30 实测在用）没有任何音频代码 |
| E-D07 | B | 1.0.317 有物料中心但无 AUDIO 类型 |
| E-D08 | B | 1.0.124（2020）无音频概念 |
| E-D09 | B+ | 2023-07 国际版 1aff91 已有 mock 音频分支 |
| E-D10 | B | Android SDK 5.0.0.3（2022-12-19）新增有声广告 |
| E-D11 | B+ | 目标 MP3 为 FFmpeg 55.10.100 + LAME 3.98.2 的一次完整转码 |
| E-D12 | B | 同批 mock 视频为 lavf 56.25 旧编码，2022-03-11 重传 |
| E-D13 | B（阴性） | 同目录无源 MIDI/WAV 兄弟文件 |
| E-D14 | B | SolMiRe 支持 EAWPats/128 kbps 立体声/混响，但无输出样本与编码器证据 |
| E-D15 | B（阴性） | 社区 MIDI 是 2026 年扒谱，下载受积分限制 |
| E-D16 | C | 社区来源线索均未验证或时间不符 |

**S 级证据：0 项。** 本轮没有找到原始 MIDI、作曲者或可核验的原始素材来源。
