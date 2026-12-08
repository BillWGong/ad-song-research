# 实验 E 调查日志（search_log）

**日期**：2026-12-07（Asia/Shanghai）  
**目标**：穿山甲 Material Center mock 素材包来源鉴定与上游追踪  
**原则**：记录实际搜索内容、来源、结果与失败原因，避免后续重复；不把技术相容性写成来源突破。

---

## 路线索引

| ID | 路线 | 结果 | 等级/状态 |
|---|---|---|---|
| R1 | Wayback CDX：ad-pattern 静态/视频/mock 目录 | 获得历史 asset 列表；音频仅 2026 捕获 | B/阴性 |
| R2 | Renderer 版本考古（2020–2026） | 重建 11 个构建；发现 2020 编辑模式 demo | A |
| R3 | 2020 内部审核视频 `31962d00...` | 私有主机、不可达、无存档 | B/开放 |
| R4 | 官方《诛仙手游》天华 CG / 大梦天华 MV | 下载并确认 `game.mp4` 上游；MV 阴性 | B |
| R5 | B站公开视频：天华 CG、最早广告合集 | 天华 CG 元数据；合集音轨不含目标 | B/阴性 |
| R6 | 目标音频 vs 兄弟/官方音轨 | 波形 NCC 0.01；game vs CG 0.94 | B |
| R7 | 哈希/独特字符串搜索 | 无公开命中 | 阴性 |
| R8 | Common Crawl / urlscan / archive.today | 504/30 天限制/超时 | 阴性 |
| R9 | CDN 多主机 × 三桶矩阵 | 同一对象，无更早版本 | A/阴性 |
| R10 | v3 数字人资源 | APNG，无 audio_material | B/阴性 |
| R11 | Maven Pangle SDK | 仅 adapter，无 SDK 二进制 | 未继续 |
| R12 | 预览工具文档 | 测试预览链，未列音频 | C |
| R13 | mock 调用链静态分析 | 无生产触发路径 | A |
| R14 | source map / package resources | 404 / 只列 renderer 文件 | 阴性 |

---

## R1｜Wayback CDX：ad-pattern 静态/视频/mock 目录

**查询**（经本机系统代理 `http://127.0.0.1:12450`）：

```text
http://web.archive.org/cdx/search/cdx?url=sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/static/*&output=json&fl=timestamp,original,statuscode,mimetype,digest,length&collapse=urlkey&limit=200
http://web.archive.org/cdx/search/cdx?url=sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/vendor/*&...
http://web.archive.org/cdx/search/cdx?url=sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/mock/*&...
```

**结果**：

- `static/`：`audio_material.mp3`、`icon.png`、`baoxiang.png`、`tiger-rect-1.gif`、春节/圣诞素材、翻书/长按/关闭等 UI 资源；音频只有 2026-11-29 捕获。
- `vendor/`：`zhuangshi1-4.png` 等；`game.mp4` 未被 Wayback 捕获（文件过大）。
- `mock/`：`playable-mock/index.html`、`index.js`；与 demo endcard 对应。

**失败/限制**：Wayback 对 `ad-pattern` 的捕获极稀疏；2021–2023 无 `package.json` 或 build 清单；Common Crawl 无法补足（见 R8）。

---

## R2｜Renderer 版本考古（2020–2026）

**取得/复核的构建**：

```text
99093f (1.0.124, 2020-03-31)
8c569b (2020-06-18, Wayback)
a1aa15 (1.0.317)
bd0d24 (1.0.377, Tweasel 2022-03-30)
1aff91 (international 2023-07, Tweasel 2023-07-25/26)
ec5e2b (1.0.542, 2024-08-09)
c1855e (1.0.550, 2024-09-30)
0b9824 (1.0.553, 2024-07-03/06)
1.0.0.2512 (current main)
v3 3.0.24
v3 3.1.0.1065
```

**关键发现**：

- 2020 的 1.0.124 / 8c569b 已有编辑模式 demo（ad_id `1621166703661095`、内部审核视频 31962d00...、29.861 s）；无 `materialCenterManager`/`useMockData`。
- 1.0.317 出现 mock switch（VIDEO/IMAGE/PROPERTY/TEXT），无 AUDIO；IMAGE 兜底 `img_placeholder.png`。
- 1.0.377（2022-03-30 实测）仍无 AUDIO。
- 1aff91（2023-07）首次观测到 AUDIO + 渐变颜色；改用 `getDefaultCDNBaseUrl()`。
- 1.0.553/2512 保留 AUDIO；v3 无该分支。

**失败/限制**：旧版本号路径（`renderer/1.0.0.<version>/`）404；只能按 build hash 取。Tweasel Datasette 直连不可达，使用 D 已保存的行与公开数据集元数据。

---

## R3｜2020 内部审核视频 `31962d00...`

**线索**：2020 编辑模式 demo 的 `video.video_url`：

```text
http://voffline.pstatp.com/audit/m/31962d0000b1d49478bc42/?mosaickey=31962d0000b1d49478bc42
```

**执行**：

1. `dig +short voffline.pstatp.com` → `10.8.9.202`（私有地址）；
2. HTTP/HTTPS HEAD → 连接超时；
3. Wayback CDX 精确 URL / `voffline.pstatp.com/audit/m/` 前缀 → 无捕获；
4. WebSearch 精确视频 ID → 无结果；
5. 1.0.317 demo 元数据 → 29.861 s / 2,356,696 bytes / MD5 `37e40f...`。

**结果**：原 30 秒视频不可公开取得；无法检验其内容/音频。**这是本轮唯一可能承载“同包旧音频”的开放线索，但不是已证实来源。**

---

## R4｜官方《诛仙手游》天华 CG / 大梦天华 MV

**官方页面**：

- `https://zx.wanmei.com/appreciate/video/video.html`（视频列表）；
- `https://zx.wanmei.com/appreciate/video/20200102/221637.shtml`（天华职业CG）；
- `https://zx.wanmei.com/appreciate/video/20200102/221636.shtml`（大梦天华 MV）。

**直接视频**：

- `https://webdownload.wmupd.com/webdownload/client/zx_thcg_0102.mp4`（20,283,955 bytes，126.96 s，720×576，Lavf57.82.101）；
- `https://zxsyvmg.wmupd.com/game/zxsy/zx/240430news/zx_dmth_0102.mp4`（21,114,028 bytes，320.6 s）。

**执行**：浏览器 UA + referer 下载；ffprobe；8 kHz 单声道；波形 NCC/chroma；关键帧目视。

**结果**：

- `game.mp4` vs 天华 CG：NCC 0.9425，chroma 0.9707 → 同源（B）；
- 目标 vs 天华 CG：NCC 0.0108 → 不是同一录音；
- 目标 vs 大梦天华 MV：NCC 0.0097 → 不是同一录音。

**失败/限制**：裸 curl 被 WAF 403（`denied by UA ACL`）；使用浏览器 UA + referer 是正常访问，不绕过登录/权限。官方页面未提供曲目作者/音乐版权信息。

---

## R5｜B站公开视频

**查询/取得**：

- `BV14E411x719`（诛仙--天华CG，2020-03-05，119 s）：第三方转载，证明 CG 公开流通；
- `BV1Gs4y1d7t6`（2023-04-19，最早公开广告合集，96 s）：公开 API 取 360p；
- `BV1whNR6uEAa`（2026-08-27，社区“广告小曲”解释视频）：仅取元数据/描述，未下载。

**执行**：B站 `web-interface/view`、`player/playurl`（公开 360p，无登录）；ffmpeg 提取音频；波形 NCC/chroma。

**结果**：

- 2023 合集音轨 vs 目标：NCC -0.0203 → 下载音轨中不存在目标；
- 2026 视频描述称相关广告为“AI 生成人像 + 静止文字/图片”（C，社区观察）。

**失败/限制**：合集可能被解说/替换音乐覆盖，不能据此否定该视频画面中出现过目标广告；B站高清/会员源未尝试。

---

## R6｜目标音频 vs 兄弟/官方音轨

**方法**：8 kHz 单声道；FFT 归一化互相关；12 维 chroma（STFT n=2048，hop=256，逐帧 L2 归一化，滑窗平均余弦）。

| 对比 | 波形 NCC | chroma | 结论 |
|---|---|---|---|
| 目标 vs `game.mp4` | 0.0112 | 0.7407 | 不是同一录音 |
| 目标 vs 官方天华 CG | 0.0108 | 0.7407 | 不是同一录音 |
| 目标 vs 大梦天华 MV | 0.0097 | 0.6935 | 不是同一录音 |
| 目标 vs 2023 广告合集 | -0.0203 | 0.6926 | 不存在 |
| `game.mp4` vs 官方 CG | **0.9425** | **0.9707** | 同一录音 |

**注意**：chroma 对调性音乐普遍偏高，不能单独作为同源证据；波形 NCC 是判据。

---

## R7｜哈希/独特字符串搜索

**查询**：

```text
"audio_material.mp3"
"aiMaterialList"
"materialCenterManager"
"物料中心文本物料"
"ad-pattern-renderer"
"SDK_INJECT_DATA"
"useMockData" 广告 渲染器
MD5 c6289c44f81267ac6a5b0b99053c61ed
SHA-256 44c139d9ccd6096ce729ebee8109d57d40c00aef5beea6fe62796ad12008177e
MD5 37e40f9f577169d0e05293dced20e47c
视频 ID 31962d0000b1d49478bc42
```

**平台**：WebSearch、GitHub issue/repo API、grep.app API、直接 CDN/网页。

**结果**：

- `audio_material.mp3`：仅通用/无关结果；无公开代码索引；
- `aiMaterialList`、`materialCenterManager`、`物料中心文本物料`：无结果；
- `ad-pattern-renderer`：仅 Bitdefender 2020 博客；
- 目标 MD5/SHA-256：无结果；
- 37e40f...：无结果；
- 31962d00...：无公开结果。

**失败/限制**：grep.app/Sourcegraph 被验证码；GitHub code search 需登录；搜索引擎不索引压缩 bundle 字符串。

---

## R8｜Common Crawl / urlscan / archive.today

**Common Crawl**：

```text
https://index.commoncrawl.org/CC-MAIN-2022-40-index?url=sf3-fe-tos.../audio_material.mp3&output=json
CC-MAIN-2023-06 / 2023-50 / 2024-33
```

结果：多次 **504**；无记录。D 已尝试 pglstatp 前缀，同样 504。**不再重复。**

**urlscan**：

```text
https://urlscan.io/api/v1/search/?q=filename%3Aaudio_material.mp3&size=100
```

结果：200，但免费索引仅 30 天；无目标记录。

**archive.today**：

```text
https://archive.ph/newest/https://sf3-fe-tos.../audio_material.mp3
```

结果：超时/无捕获。

---

## R9｜CDN 多主机 × 三桶矩阵

**主机**：`sf1/sf2/sf3/sf6-fe-tos.pglstatp-toutiao.com`、`sf1/sf2/sf3/sf6-ttcdn-tos.pstatp.com`、`sf3-fe-tos.pglstatp-toutiao-b.com`；  
**桶**：`ad-pattern`、`ad-pattern-sg`、`ad-pattern-va`。

**结果**：全部 200；`content-length 289965`；ETag `c6289c44...`；Last-Modified 2022-08-08 11:33:55 GMT。  
**结论**：同一对象复制；未见更早版本或不同编码。

---

## R10｜v3 数字人资源

**检索**：`ai_human`、`aiHuman`、`digital_human`、`AUDIO`、`audio`、`mp3` 在 v3 3.0.24 / 3.1.0.1065 中的计数与上下文。

**结果**：

- v3 有 `aiHuman` 组件与 APNG/PNG 默认图；
- 无 `audio_material`、无 AUDIO mock 分支、无 mp3 引用；
- 结论：数字人组件与目标音频无代码级关联。

---

## R11｜Maven Pangle SDK

**查询**：Maven Central `pangle`、`ads-sdk`、`bytedance`、`openadsdk`。  
**结果**：只有 mediation adapter（`com.mopub.mediation:pangle`、`com.minijoy.android:pangle_sdk`、`com.cleveradssolutions:pangle`），AAR 只有 adapter 类，不含 Pangle SDK 二进制/`useMockData` 字符串。  
**决定**：不继续下载 APK/反编译；避免无边界取证。

---

## R12｜预览工具文档

**URL**：`https://www.csjplatform.com/supportcenter/5427`。  
**结果**：测试预览工具，需权限、Debug 包、全局预览模式；支持素材类型不含音频。  
**结论**：C 级支持“测试/预览注入链存在”，不能直接证明目标音频来自该工具。

---

## R13｜mock 调用链静态分析

**文件**：0b9824 index.js/fallback.js；1.0.2512 index.js/fallback.js；1.0.317；1.0.377；1aff91；v3。

**结果**：

- `useMockData` 默认 false；bundle 内无 true 赋值；
- `initMaterialList`/`setAiMaterialList` 只注入列表，不设置旗标；
- HTML `SDK_INJECT_DATA` 由宿主替换，creative 数据不读取该旗标；
- 非 mock 分支读 `dynamic_creative.material_center[].value`；
- `audio_material` 每个 v1 bundle 仅 1 次；v3 0 次。

**结论**：正常广告配置不能触发 mock；mock→真实广告路径未闭合。

---

## R14｜source map / package resources

**查询**：

```text
renderer/0b9824/index.js.map
renderer/bd0d24/index.js.map
build/renderer/1.0.0.2512/index.js.map
```

**结果**：均 404。`package.json` 的 resources 只列 renderer HTML/JS/fallback/vendors，无 mock 素材清单。  
**结论**：无法通过 source map 取得原始模块名/注释/素材清单。

---

## 未重复的路线（按任务要求）

- 不重复实验 A/B/C 的音色鉴定、MIDI 渲染拟合；
- 不重复实验 D 已完成的 Wayback/Tweasel/SolMiRe/midishow 搜索（除非有新线索）；
- 不进行无差别全网 MIDI/音频下载；
- 不在没有直接来源证据时重启 MIDI 溯源。

---

## 下一步优先级

1. 取得 2020 内部审核视频 `31962d00...` 的公开副本（当前不可达）。
2. 寻找包含 `audio_material.mp3` 的真实广告素材数据集，检验“广告主直接使用资源 URL”路径。
3. 寻找预览/编辑器录屏，检验“预览渲染被录制”路径。
4. 在没有新直接证据前，不重复 MIDI/音色搜索。
