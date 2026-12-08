# 实验 E 证据台账（EVIDENCE）

**取证日期**：2026-12-07（Asia/Shanghai）  
**目标文件**：`https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/static/audio_material.mp3`  
**目标 SHA-256**：`44c139d9ccd6096ce729ebee8109d57d40c00aef5beea6fe62796ad12008177e`  
**目标 MD5**：`c6289c44f81267ac6a5b0b99053c61ed`

证据等级：**S** 直接确认目标音频原始文件/作者/素材来源；**A** 直接关联目标文件与历史软件、服务或资源包（或平台角色/部署）；**B** 独立技术证据、缩小候选或确认兄弟素材上游；**C** 技术相容性/间接线索。

> **勘误（2026-12-07，实验 F）**：本文件关于 2023-04-19 广告合集“下载音轨中不存在目标音频”的整段阴性结论已被撤回；短窗口在 38.220625 s / 79.970 s 的 NCC 为 0.964953 / 0.995406。原文保留，详见 [../F/REPORT_F.md](../F/REPORT_F.md) 与 [../ERRATA.md](../ERRATA.md) E/F-1、E/F-2。  
> 本轮目标音频上游 **S=0，A=0**；A 级证据只回答“目标文件在穿山甲系统中是什么、何时部署、被哪段代码引用”，不回答“谁作曲”。

---

## 一、目标文件与部署

### E-E01｜目标文件线上状态与哈希（A）

| 项目 | 值 |
|---|---|
| URL | `https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/static/audio_material.mp3` |
| HEAD（2026-12-07） | HTTP/2 200；`content-type: audio/mpeg`；`content-length: 289965` |
| ETag | `"c6289c44f81267ac6a5b0b99053c61ed"`（= MD5） |
| Content-MD5 | `xiicRPgSZ6xqWwuZBTxh7Q==`（base64，解码后与 ETag 一致） |
| Last-Modified | `Mon, 08 Aug 2022 11:33:55 GMT` |
| 存储类 | `x-tos-storage-class: STANDARD` |
| 线上文件 SHA-256 | `44c139d9ccd6096ce729ebee8109d57d40c00aef5beea6fe62796ad12008177e` |
| 线上文件 MD5 | `c6289c44f81267ac6a5b0b99053c61ed` |
| 参考 | `raw/headers_audio_full.txt`；`experiments/D/raw/headers_mock_audio.txt` |

**说明**：`Last-Modified` 是对象入库/发布批次时间，不是创作时间。

### E-E02｜Wayback 副本与线上文件逐字节一致（A）

| 项目 | 值 |
|---|---|
| 捕获 | `https://web.archive.org/web/20261129130833id_/https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/static/audio_material.mp3` |
| 捕获时间 | 2026-11-29 13:08:33 UTC |
| 存档 SHA-256 | 与目标一致 `44c139d9...` |
| CDX digest | `PVH5ABUPROY27K2TLYSGRCG42LZYSJUP` |
| 文件 | `experiments/D/raw/wb_audio_material_20261129.mp3` |

### E-E06｜三桶同步部署（A）

| 桶 | URL | ETag/MD5 | Last-Modified |
|---|---|---|---|
| `ad-pattern` | `https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/static/audio_material.mp3` | `c6289c44...` | 2022-08-08 11:33:55 GMT |
| `ad-pattern-sg` | `https://sf16-static.i18n-pglstatp.com/obj/ad-pattern-sg/static/audio_material.mp3` | 同上 | 2022-08-08 11:36:15 GMT |
| `ad-pattern-va` | `https://sf16-static.i18n-pglstatp.com/obj/ad-pattern-va/static/audio_material.mp3` | 同上 | 2022-08-08 11:36:18 GMT |

**CDN 多主机矩阵**（2026-12-07）：

- `sf1/sf2/sf3/sf6-fe-tos.pglstatp-toutiao.com`、`sf1/sf2/sf3/sf6-ttcdn-tos.pstatp.com`、`sf3-fe-tos.pglstatp-toutiao-b.com` × `ad-pattern` / `ad-pattern-sg` / `ad-pattern-va`：全部 200，`content-length 289965`，Last-Modified 均为 2022-08-08 11:33:55 GMT，ETag 均为 `c6289c44...`。
- 结论：同一对象在多个 CDN 主机/区域桶上复制，未见更早版本。

### E-E12｜未找到 2022-08-08 之前的同源副本（B，阴性）

| 路线 | 结果 |
|---|---|
| Wayback CDX 国内 `ad-pattern` | 仅 2026-11-29 捕获 |
| Wayback CDX `ad-pattern-sg` / `ad-pattern-va` | 无捕获 |
| Wayback CDX 旧主机 `sf3-ttcdn-tos.pstatp.com` | 无捕获 |
| Common Crawl 精确 URL（2022-40/2023-06/2023-50/2024-33） | 索引 504 / 无记录 |
| urlscan | 仅 30 天窗口，无记录 |
| archive.today | 超时/无捕获 |
| 目标 MD5/SHA-256、`audio_material.mp3` 精确搜索 | 无公开结果 |
| GitHub issue/repo、grep.app、WebSearch | 无命中/受限 |

**结论**：没有取得早于 2022-08-08 的副本（A=0）。

---

## 二、代码引用与调用链

### E-E03｜`0b9824`（1.0.553）中 `audio_material.mp3` 的唯一引用（A）

**文件**：`https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/renderer/0b9824/index.js`  
**MD5**：`c1af1755b44c18c6a139efaadcaaddad`；1,286,455 bytes；Wayback 2024-07-06 副本 MD5 相同。

**去混淆后的真实结构**：

```js
if (mgr.useMockData) {
  const m = mgr.aiMaterialList.find(x => x.id === id);
  if (m) {
    const n = getDefaultCDNBaseUrl();       // //sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern
    switch (m.mediaType) {
      case dt.VIDEO:  return "http://" + n + "/vendor/images/game.mp4";
      case dt.IMAGE:  return (APP_ICON || DYNAMIC_ICON) ? "https://" + n + "/static/icon.png" : fallback;
      case dt.PROPERTY: ...
      case dt.TEXT:   return "物料中心文本物料";
      case dt.AUDIO:  return "https://" + n + "/static/audio_material.mp3";
    }
  }
}
return getByPath(creative, "dynamic_creative.material_center").find(x => x.id === id)?.value;
```

**字符串计数**：`audio_material` 1；`.mp3` 1；`defaultMusic` / `defaultAudio` / `backgroundMusic` / `musicId` / `audioId` 均为 0。

**调用链**：

```js
if (hasMaterialCenterData(brick)) {
  const v = getMaterialMockValue(Number(brick.materialCenterData));
  if (!isEmpty(v) && v !== "") return { data: v, key: "material_center" };
}
```

`getDefaultCDNBaseUrl()`：

```js
return "//" + getDefaultCDNHost() + "/obj/" + getDefaultCDNBucket();
// host = ft = Object(u.a)() -> "sf3-fe-tos.pglstatp-toutiao.com"
// bucket = "ad-pattern"
```

### E-E04｜`useMockData` 默认 false，bundle 内无 true 赋值（A）

**文件**：0b9824 index.js / fallback.js；1.0.2512 index.js / fallback.js。

| 构建 | `useMockData` 出现次数 | `=!0` / `=true` | 说明 |
|---|---|---|---|
| 0b9824 index | 4 | 0 | 两处 `!1` 默认；两处读取 |
| 0b9824 fallback | 4 | 0 | 同上 |
| 1.0.2512 index | 4 | 0 | 同上 |
| 1.0.2512 fallback | 4 | 0 | 同上 |

真实代码：

```js
function MaterialCenterManager() {
  this.visible = false;
  this.useMockData = false;      // !1
  this.aiMaterialList = [];
  ...
}
```

第二个带 `useMockData` 的组件同样默认 `false`。`initMaterialList(t)` / `setAiMaterialList(t)` 只注入 `aiMaterialList`，不设置 `useMockData`。

**HTML 注入点**：

`index.html` 包含：

```html
window.SDK_INJECT_DATA="{{SDK_INJECT_DATA}}";
```

宿主替换该占位符；creative 数据本身没有 `useMockData` 读取路径。

### E-E05｜`getDefaultCDNBaseUrl()` 与区域桶（A）

- `getDefaultCDNHost()` 返回 `sf3-fe-tos.pglstatp-toutiao.com`（国内）或对应国际 host；
- `getDefaultCDNBucket()` 返回 `ad-pattern`；国际版通过 host/bucket 配置返回 `ad-pattern-sg` / `ad-pattern-va`；
- 1aff91 起 AUDIO 分支使用该函数，因此国际版会指向区域桶中的同名文件；三桶 MD5 相同（E-E06）。

### E-E39｜当前 1.0.2512 仍保留同一分支（A）

| 项目 | 值 |
|---|---|
| URL | `https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/build/renderer/1.0.0.2512/index.js` |
| 大小/MD5 | 1,518,867 bytes / `47c2294b730ce3a15538251f2cfbeab0` |
| `audio_material` 计数 | 1 |
| 代码 | 与 0b9824 相同的 `case dt.AUDIO` 结构 |

### E-E40｜fallback.js 同样包含 mock 分支（A）

- 0b9824 fallback.js：`audio_material` 1 次，`useMockData` 4 次，无 true 赋值；
- 1.0.2512 fallback.js：同上；
- 说明主 bundle 与回退 bundle 行为一致，排除了“只有某个偶发文件引用”的可能。

### E-E37｜无公开 source map / 资源清单（B，阴性）

- `renderer/0b9824/index.js.map`、`bd0d24/index.js.map`、`1.0.0.2512/index.js.map` 均 404；
- `package.json` 的 `resources` 列表只包含 renderer HTML/JS/fallback/vendors，不包含 mock 素材清单；
- 因此无法通过 source map/资源清单直接取得原始模块名或注释。

---

## 三、时间线与 demo 谱系

### E-E15｜1.0.124（`99093f`，2020-03-31）已有编辑模式 demo（A）

**来源**：Bitdefender 2020-03-31 博客引用 package.json；线上 `renderer/99093f/index.js` 245,135 bytes，MD5 `0f4eeff8f4ebfa230471c43dbf2e8bae`。

**代码**：

```js
this._creative_ = {
  ad_id: "1621166703661095",
  button_text: "点击下载",
  icon: "https://sf3-ttcdn-tos.pstatp.com/obj/ad-pattern/static/icon.png",
  app: { app_name: "穿山甲App", app_size: 10432, comment_num: 8888, score: 4 },
  dynamic_creative: { price: ["10","200","3000"], color: "#CC00FF" },
  image: [{ url: u }, { url: u }, { url: u }],
  video: {
    video_url: "http://voffline.pstatp.com/audit/m/31962d0000b1d49478bc42/?mosaickey=31962d0000b1d49478bc42",
    video_duration: 29.861
  },
  title: "穿山甲，让全球app更有价值",
  description: "穿山甲，让全球app更有价值",
  source: "穿山甲"
};
```

`u = "https://sf3-ttcdn-tos.pstatp.com/obj/ad-pattern/vendor/images/img_placeholder.png"`。

`useMockData` / `audio` / `material_center` 计数均为 0；`ad_id` 计数 2。

### E-E09｜`8c569b`（2020-06-18）同一 demo，仍无物料中心（A）

- Wayback：`renderer/8c569b/index.html` 捕获 20200618115141；
- 本地 `live_8c569b_index.js`；`useMockData` / `audio` / `material_center` 计数 0；
- 同一 ad_id、icon.png、内部审核视频 31962d00...、29.861 s；
- 结论：2020 年的编辑模式 demo 早于 `materialCenterManager`/mock switch。

### E-E10｜1.0.317 的 demo 对象与素材字段（A）

`a1aa15`（1.0.317，937,309 bytes，MD5 `1abc31f8e73e99e6be32feef58cffc97`）：

- `video.video_url = "http://"+g.b+"/obj/ad-pattern/vendor/images/game.mp4"`；
- `video.video_duration = 29.861`；`size = 2,356,696`；`file_hash = 37e40f9f577169d0e05293dced20e47c`；
- `dpa_images` 4× `shouji111.png`；
- `image[].url` 默认 `img_placeholder.png`；
- `relative_recommend[].icon = recommend_app.png`；
- `endcard = mock/playable-mock/index.html`；
- `live_room_data` 含 Temai 商品图、抖音头像。

### E-E18｜原 30 秒 demo 视频的元数据（B）

| 字段 | 值 |
|---|---|
| URL（2020） | `http://voffline.pstatp.com/audit/m/31962d0000b1d49478bc42/?mosaickey=31962d0000b1d49478bc42` |
| duration | 29.861 s |
| size（1.0.317 demo） | 2,356,696 bytes |
| MD5（1.0.317 demo） | `37e40f9f577169d0e05293dced20e47c` |
| 分辨率（1.0.317 demo） | 1280×720 |

**当前 `game.mp4`**：

| 项目 | 值 |
|---|---|
| URL | `https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/vendor/images/game.mp4` |
| 大小/ETag | 66,406,909 bytes / `847ba7af9a759e958f01701144ada633` |
| Last-Modified | 2022-03-11 15:59:52 GMT |
| ffprobe | 127.52 s；1920×1080；H.264 + AAC 44.1 kHz；`Lavf56.25.101` |
| SHA-256 | `b47a5df7447bef60f5667b82f93a589b4bc979b53e13ad708ad86d562887e2f1` |

**结论**：元数据与当前文件不符，说明同一路径发生过素材替换；原 30 秒文件不可得。

### E-E36｜2020 内部审核视频不可公开取得（B，阴性）

- `voffline.pstatp.com` DNS 解析到 `10.8.9.202`（私有地址）；
- HTTP/HTTPS HEAD 超时；
- Wayback CDX 精确/前缀查询均无捕获；
- 精确视频 ID `31962d0000b1d49478bc42` 搜索无公开结果；
- 因此无法检验其内容/音频，也不能证明目标音频来自该视频。

### E-E13｜mock 分支变体（A）

| 版本 | 返回类型 | IMAGE 兜底 | CDN |
|---|---|---|---|
| 1.0.317 | VIDEO / IMAGE / PROPERTY(CALC_COLOR) / TEXT | `img_placeholder.png` | 硬编码 host + `/obj/ad-pattern` |
| 1.0.377 | 同上 | `img_placeholder.png` | 硬编码 host + `/obj/ad-pattern` |
| 1aff91 | 上述 + CALC_GRADIENT_COLOR + **AUDIO** | 空 | `getDefaultCDNBaseUrl()` |
| 0b9824 | 同 1aff91 | 空 | 同上 |
| 1.0.2512 | 同 1aff91 | 空 | 同上 |

**时间窗**：

- mock 分支：2020-06-18（无）至 1.0.317（有）；
- AUDIO case：2022-03-30（1.0.377 无）至 2023-07-25（1aff91 有）；
- 音频资源部署：2022-08-08。

### E-E07｜1.0.377（`bd0d24`）无 AUDIO，且被 2022-03-30 实测使用（B+）

- URL：`renderer/bd0d24/index.js`，1,079,691 bytes，MD5 `e256d3f55569081f3ba96b2e92ffa4d1`；
- 同目录 package.json：`1.0.377`；
- `audio` / `AUDIO` / `audio_material` 计数 0；`useMockData` 存在；
- Tweasel `informed-consent`：2022-03-30 15:02:16 UTC，SDK 4.1.0.2 请求 `bd0d24/index.html`、`index.js`、`fallback.js`、`vendors~lp-sdk.js`。

### E-E08｜v3 无 AUDIO mock 分支（B）

- v3 `3.0.24`（137,052 bytes，MD5 `4dab511d2b2f812d153fbb6e675cd4cf`）：`audio_material` / `AUDIO` / `useMockData` 均 0；
- v3 `3.1.0.1065`：同上；
- v3 有 `aiHuman` 数字人组件，默认 APNG/PNG 资源，无音频引用。

### E-E14｜demo 创意的移除与素材替换（B）

- 1.0.542（`ec5e2b`，2024-08-09）起 demo 对象已移除（`ad_id` 计数 0）；
- 2.0.553/1.0.550/2512 均无 demo 对象；
- 当前 mock VIDEO 仍指向 `game.mp4`（127.52 s），与 demo 元数据（29.861 s）不一致。

---

## 四、兄弟素材上游

### E-E20｜官方《天华职业CG》来源（B）

| 项目 | 值 |
|---|---|
| 页面 | `https://zx.wanmei.com/appreciate/video/20200102/221637.shtml` |
| 视频 | `https://webdownload.wmupd.com/webdownload/client/zx_thcg_0102.mp4` |
| HEAD | 200（需浏览器 UA + referer）；`content-length: 20283955`；ETag `"5e0db5fa-1358233"`；Last-Modified 2020-01-02 09:20:58 GMT |
| ffprobe | 126.96 s；720×576；H.264；AAC 44.1 kHz 2ch；`Lavf57.82.101` |
| MD5 | `52fc9dc301bc544bac308176798d286e` |
| SHA-256 | `bb3629e94678286d6c7ad0ec152744d4bd3afde2b7a2ae61342f10a8c57e3bb7` |
| 本地 | `experiments/E/raw/wanmei_zx_thcg_0102.mp4` |

**活动背景**：

- 新《诛仙手游》“大梦天华”版本 2019-06-06 上线；
- 官方新闻 2019-05-31、2019-06-04、2019-06-06；
- 视频页路径日期 2020-01-02。

### E-E21｜`game.mp4` 与官方 CG 同源核验（B）

| 指标 | 结果 |
|---|---|
| 波形 NCC | **0.9425**，滞后 +0.0745 s |
| chroma 最大平均余弦 | **0.9707** |
| 时长 | 126.96 vs 127.52 s |
| 画面 | 720×576 4:3 → 1920×1080 16:9 裁切/放大；1/20/40/60/80/100/120 s 场景对应 |
| 编码器 | 官方 `Lavf57.82.101`；mock `Lavf56.25.101` |

**结论**：同一录音/同一视频内容的重编码；`game.mp4` 上游确认（B）。

### E-E22｜官方页面日期与活动（B）

- 官方视频页：`https://zx.wanmei.com/appreciate/video/20200102/221637.shtml`；
- 官方新闻：`https://zx.wanmei.com/news/gamenews/20190531/218371.shtml`、`20190604/218424.shtml`、`20190606/218474.shtml`；
- B站第三方转载 `BV14E411x719`（2020-03-05，119 s），说明 CG 在公开渠道流通。

### E-E23｜`icon.png` 为穿山甲品牌 logo（A）

- URL：`.../static/icon.png`；7,796 bytes；840×870；Last-Modified 2022-03-11 04:25:04；ETag/MD5 `2c756aaf54a1c443cd327443d6778a31`；
- 视觉：四竖条（蓝/青）+ 穿山甲文字；
- demo `app_name = 穿山甲App`，icon 指向同一文件；
- 结论：平台品牌素材，非第三方广告素材。

### E-E24｜30 秒旧视频元数据与当前文件矛盾（B）

见 E-E18；补充：

- `file_hash 37e40f9f577169d0e05293dced20e47c` 在 WebSearch/GitHub/公开 CDN 搜索无结果；
- 当前 `game.mp4` ETag `847ba7af9a759e958f01701144ada633`，MD5 与 ETag 相同；
- 两个哈希不同，证明不是同一文件。

### E-E25｜demo 图片为手工拼装/第三方素材（B/C）

| 素材 | 事实 | 判定 |
|---|---|---|
| `shouji111.png` | 690×388；三台手机产品图；无 EXIF/上游 | C（stock/e-commerce） |
| `img_placeholder.png` | 680×380；雪山占位图；2020 年路径为 `vendor/images/`，后为 `static/images/` | C（stock） |
| `black.png` | 125 bytes 黑色图 | 合成占位 |
| `float-layer.png` | 促销浮层 | 内部 demo UI |

### E-E26｜`recommend_app.png` 为《纪念碑谷》图标（B，视觉）

- 248×248；视觉识别为 Monument Valley（ustwo games）应用图标；
- demo 中 `relative_recommend[].app_name = "小狐狸2"`，与图标不符；
- 结论：真实第三方游戏图标被用于假 demo 数据；无文件级来源 URL。

### E-E27｜demo UI 素材（C）

- `black.png`、`float-layer.png` 等为内部 demo UI；
- 不承载来源信息。

### E-E28｜`game_cover.jpeg` 为视频封面（C）

- URL：`.../img/ad.union.api/4ed2b1ad2286d35c27e823dd09f68637~tplv-resize:690:0.jpeg`；
- 690×319；CDN 图片处理路径；
- 视觉/格式与 `game.mp4` 封面一致，但未做哈希级比对。

### E-E29｜Temai 商品图（B/C）

- `live_room_data.product_infos[0].image`：`.../obj/temai/5fee3ed947e01b894bbeea043101626ewww750-668`（小鱼干）；
- `[1].image`：`.../obj/temai/f7635051ff345c188b2887b606106dfdwww800-800`（蟹黄罐）；
- 均为抖音电商 Temai 资源；与音频无来源关系。

### E-E30｜抖音头像 URL 失效（C，阴性）

- `https://p29-dy.byteimg.com/img/tos-cn-i-0813/282f98eed8fc4f51a8e20b00da4b2903~c5_168x168.webp?from=4010531038`；
- 2026-12-07 HEAD 403；签名/权限失效；
- 无法取得头像内容，不影响音频结论。

### E-E31｜互动试玩 mock 无音频（B）

- `mock/playable-mock/index.html` 8,785 bytes；`index.js` 230 KB；
- controlMap 只有图片和 2 s 视频（`剧情选择1-0.mp4`、`1-0成功.mp4`）；
- 运行时代码支持 AUDIO 类型，但 demo 数据无音频条目；
- 结论：不是目标音频来源。

### E-E32｜UI 静态资源路径修正（B）

- `static/lotties/glass-swipe/fingerPointer.png`、`WaterBackground.png`、`RectangleBackground.png`；
- `static/lotties/playable/gamepad.png`、`line-gamepad.png`；
- `static/lotties/shake-phone/img_0.png`、`hand.png`、`hand-down.png`；
- `static/images/slide_right_to_fullScreen.webp` / `.gif`、翻书动画 webp、长按提示小手、ecommerce guide、icon-close；
- 全部 200（2026-12-07）；说明 D 的 404 是路径拼接错误，不是文件缺失。

### E-E33｜v3 数字人资源（B）

- `2025317ai_human_2.png`、`2025324ai_human_placeholder.png`、`2025107close_loop_prize.png` 等；
- v3 `aiHuman` 组件使用 APNG/PNG，无 `audio_material`/AUDIO 引用；
- 结论：数字人组件与目标音频无代码级关联。

---

## 五、音频技术指纹与同源核验

### E-E11｜目标 MP3 的编码链（B+）

沿用 D 的 `mp3_forensics.py` 与 `results/expD/mp3_tag.json`：

| 项目 | 值 |
|---|---|
| 容器 | MPEG-1 Layer III，CBR 128 kbps，48 kHz，stereo |
| ID3v2 | 45 bytes；仅 `TSSE=Lavf55.10.100` |
| 首帧 | 帧长 384 bytes；CRC 关闭；stereo |
| `Info`（Xing） | `frames=754`、`bytes=289920`、100 字节 TOC；偏移 197 处 `Lavf55.10.100` |
| LAME tag | 文件尾部连续帧 ancillary data：`LAME3.98.2` + `0x55` 填充 |
| 帧数 | 755（含 Info）/ 289,920 bytes |
| 时长 | 754 × 1152 / 48000 = 18.096 s（ffprobe 18.084 s） |

**结论**：旧 FFmpeg（lavf 55.10.100，2013 构建）+ libmp3lame 3.98.2 的一次 CBR 转码；不是现代 FFmpeg 63，也不是简单 remux。编码器版本不等于创作时间（见 `game.mp4` 反例）。

### E-E34｜目标 vs 官方 CG/MV（B，阴性）

| 对比 | 波形 NCC | chroma | 判定 |
|---|---|---|---|
| 目标 vs 官方天华 CG | 0.0108 | 0.7407 | 不是同一录音 |
| 目标 vs 《大梦天华》MV | 0.0097 | 0.6935 | 不是同一录音/片段 |

MV：`https://zxsyvmg.wmupd.com/game/zxsy/zx/240430news/zx_dmth_0102.mp4`，320.6 s，21,114,028 bytes，Last-Modified 2024-04-30；官方页面 `.../221636.shtml`。

### E-E35｜目标 vs 2023-04-19 最早广告合集（B，阴性）

- B站 `BV1Gs4y1d7t6`，2023-04-19，96 s；
- 公开 API 取得 360p（2.6 MB），转 8 kHz 单声道；
- 波形 NCC 最大 **-0.0203**；chroma 0.6926（无意义的高相似）；
- 结论：下载音轨中不存在目标音频（可能被解说/替换音乐覆盖，或该合集并非目标片段）。

### E-E16｜`img_placeholder.png` 旧路径（C）

- 2020 代码：`.../vendor/images/img_placeholder.png`；
- 当前 `.../vendor/images/img_placeholder.png` 与 `.../static/images/img_placeholder.png` 均 200，大小 303,983 bytes；
- 说明同一占位图在两个路径下都有副本；不是音源线索。

### E-E17｜`game.mp4` 当前文件头（B）

见 E-E18；ETag `847ba7af9a759e958f01701144ada633`，Last-Modified 2022-03-11 15:59:52 GMT，`Lavf56.25.101`，66,406,909 bytes。

---

## 六、预览工具与社区线索

### E-E38｜穿山甲 SDK 预览工具文档（C）

- `https://www.csjplatform.com/supportcenter/5427`；
- 预览工具仅用于测试（Debug 包）、需申请权限、开启“全局广告预览模式”；
- 支持素材类型：小图、横版大图、组图、横版视频、竖版视频、竖版大图、直播拉流；**未列出音频**；
- 结论：存在独立测试/预览注入链，但不能直接证明目标音频来自该工具。

### E-E41｜2026 年社区视频描述（C）

- B站 `BV1whNR6uEAa`（2026-08-27）描述：相关广告“画面通常呈现为 AI 生成的人像……静止的文字和图片”；
- 这是社区观察，不是代码/文件证据；可用于提出“AI 数字人模板默认音频”假说，但不能作为来源结论。

---

## 七、证据等级汇总

| 等级 | 条目 | 说明 |
|---|---|---|
| A | E-E01、E-E02、E-E06、E-E15、E-E09、E-E10、E-E23、E-E13、E-E39、E-E40、E-E03、E-E04、E-E05 | 目标角色/部署/代码路径/2020 demo 谱系 |
| B | E-E20、E-E21、E-E22、E-E24、E-E18、E-E36、E-E26、E-E31、E-E32、E-E33、E-E11、E-E34、E-E35、E-E07、E-E08、E-E14 | 兄弟素材上游、时间线、音频指纹、阴性比对 |
| C | E-E25、E-E27、E-E28、E-E29、E-E30、E-E16、E-E17、E-E38、E-E41 | 间接/视觉/文档/社区 |
| S | — | **0** |

---

## 八、可直接引用的结论

1. `audio_material.mp3` 是穿山甲 renderer v1 物料中心 `case dt.AUDIO` 的 mock 默认值，不是广告主素材（A）。
2. `useMockData` 默认 false，bundle 内无 true 赋值；正常广告配置不能触发 mock（A）。
3. mock 机制可追溯到 2020 年编辑模式 demo（ad_id `1621166703661095`，内部审核视频 31962d00...，29.861 s）（A）。
4. `game.mp4` 是《诛仙手游》官方天华职业 CG 的 1080p 重编码（波形 NCC 0.9425）（B）。
5. 目标音频与 `game.mp4`、官方 CG、大梦天华 MV、2023 广告合集音轨均不是同一录音（B，阴性）。
6. 未找到 2022-08-08 之前的同源副本，也未找到原始 MIDI/作者/曲名（S=0，A=0）。
