#!/usr/bin/env python3
"""Build manifest.json for Experiment D.

Records SHA-256/MD5/size/source/date for every file in raw/ and for the
deliverable documents. Raw third-party files stay local (gitignored); the
manifest is the redistributable provenance record.
"""
import hashlib
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
RETRIEVED = "2026-12-07"

# Curated source mapping for important captures.
SOURCES = {
    "wb_audio_material_20261129.mp3": (
        "https://web.archive.org/web/20261129130833id_/https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/static/audio_material.mp3",
        "wayback_target_copy",
        "目标文件的 Wayback 副本；SHA-256 与线上一致（E-D01）",
    ),
    "wb_package_20240703.json": (
        "https://web.archive.org/web/20240703045503id_/https://sf3-ttcdn-tos.pstatp.com/obj/ad-pattern/renderer/package.json",
        "wayback_manifest",
        "Renderer 1.0.553 / build 0b9824（E-D03）",
    ),
    "wb_0b9824_index_20240706.js": (
        "https://web.archive.org/web/20240706142436id_/https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/renderer/0b9824/index.js",
        "wayback_renderer_js",
        "MD5 与线上 0b9824 一致（E-D03）",
    ),
    "renderer_0b9824_index.js": (
        "https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/renderer/0b9824/index.js",
        "live_renderer_js",
        "1.0.553；含唯一 audio_material mock 分支（E-D03）",
    ),
    "renderer_bd0d24_index.js": (
        "https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/renderer/bd0d24/index.js",
        "live_renderer_js",
        "1.0.377；无音频代码（E-D06）",
    ),
    "renderer_bd0d24_package.json": (
        "https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/renderer/bd0d24/package.json",
        "live_manifest",
        "version 1.0.377",
    ),
    "live_a1aa15_index.js": (
        "https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/renderer/a1aa15/index.js",
        "live_renderer_js",
        "1.0.317；无音频代码（E-D07）",
    ),
    "live_ec5e2b_index.js": (
        "https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/renderer/ec5e2b/index.js",
        "live_renderer_js",
        "1.0.542；含 mock 音频（E-D05）",
    ),
    "live_c1855e_index.js": (
        "https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/renderer/c1855e/index.js",
        "live_renderer_js",
        "1.0.550；含 mock 音频（E-D05）",
    ),
    "live_v3_31065_index.js": (
        "https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/static/stylex/dynamic/3.1.0.1065/index.js",
        "live_renderer_js",
        "当前 v3 引擎；无 mock 音频分支（阴性对照）",
    ),
    "live_v3_3024_index.js": (
        "https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/renderer-v3-test/3.0.24/index.js",
        "live_renderer_js",
        "2024 v3 引擎；无 mock 音频分支（阴性对照）",
    ),
    "code_context_0b9824.txt": (
        "local:derived from renderer_0b9824_index.js",
        "code_context",
        "audio_material / CDN host / bucket 上下文摘录",
    ),
    "code_context_1aff91.txt": (
        "local:derived from 1aff91 index.js",
        "code_context",
        "国际版 mock 音频上下文摘录",
    ),
    "code_context_2512.txt": (
        "local:derived from live_2512_index.js",
        "code_context",
        "当前版 mock 音频上下文摘录",
    ),
    "live_2512_index.js": (
        "https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/build/renderer/1.0.0.2512/index.js",
        "live_renderer_js",
        "当前 1.0.2512；仍含 mock 音频（E-D04）",
    ),
    "renderer_99093f_index.js": (
        "https://sf3-ttcdn-tos.pstatp.com/obj/ad-pattern/renderer/99093f/index.js",
        "live_renderer_js",
        "1.0.124；无音频代码（E-D08）",
    ),
    "package_current.json": (
        "https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/renderer/package.json",
        "live_manifest",
        "当前 renderer package.json",
    ),
    "sf16-static.i18n-pglstatp.com_obj_ad-pattern-va_renderer_1aff91_index.js": (
        "https://sf16-static.i18n-pglstatp.com/obj/ad-pattern-va/renderer/1aff91/index.js",
        "live_renderer_js",
        "2023-07 国际版；含 mock 音频（E-D09）",
    ),
    "sg_audio_material.mp3": (
        "https://sf16-static.i18n-pglstatp.com/obj/ad-pattern-sg/static/audio_material.mp3",
        "live_target_copy",
        "SG 桶副本；MD5 与目标一致（E-D02）",
    ),
    "mock_game.mp4": (
        "https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/vendor/images/game.mp4",
        "live_mock_video",
        "lavf 56.25.101；Last-Modified 2022-03-11（E-D12）",
    ),
    "control_ffmpeg_current.mp3": (
        "local:ffmpeg -f lavfi -i sine -c:a libmp3lame -b:a 128k -ar 48000",
        "control",
        "当前 FFmpeg 63 对照；Info 帧无 Lavf 串（E-D11）",
    ),
    "headers_mock_audio.txt": (
        "curl -I (多个 CDN URL)",
        "headers",
        "目标/三桶/mock 视频/图标的 HEAD 头（E-D02/E-D12）",
    ),
    "build_hashes.tsv": (
        "local:md5/shasum",
        "hash_table",
        "本轮构建哈希表（附录 B）",
    ),
    "bili_BV1rQM66uEoQ.json": (
        "https://api.bilibili.com/x/web-interface/view?bvid=BV1rQM66uEoQ",
        "community_metadata",
        "拂晓_Music 扒谱视频元数据（E-D15）",
    ),
    "midishow_download_257671.html": (
        "https://www.midishow.com/zh-tw/midi/download?id=257671",
        "access_blocked",
        "下载需 3 积分/登录；未绕过（E-D15）",
    ),
    "easylist_8119.json": (
        "https://api.github.com/repos/easylist/easylist/issues/8119",
        "community_issue",
        "2021-06-16 package.json 路径记录（D-05）",
    ),
    "easylist_8119_comments.json": (
        "https://api.github.com/repos/easylist/easylist/issues/8119/comments",
        "community_issue",
        "comment 记录（D-05）",
    ),
    "bitdefender_zoom_blog.html": (
        "https://www.bitdefender.com/en-gb/blog/labs/infected-zoom-apps-for-android-target-work-from-home-users",
        "vendor_report",
        "2020-03-31；引用 1.0.124/99093f（E-D08）",
    ),
    "tweasel_datasets.json": (
        "https://api.github.com/repos/tweaselORG/data.tweasel.org/contents/datasets.json",
        "dataset_metadata",
        "Tweasel 数据集说明（informed-consent 2022-03/04）",
    ),
    "tweasel_datasets_api.json": (
        "https://api.github.com/repos/tweaselORG/data.tweasel.org/contents/datasets.json",
        "dataset_metadata",
        "GitHub API 原始响应（base64）",
    ),
    "cdx_sf3fetos.json": (
        "https://web.archive.org/cdx/search/cdx?url=sf3-fe-tos.pglstatp-toutiao.com%2Fobj%2Fad-pattern%2F*",
        "cdx",
        "ad-pattern CDX（E-D01/E-D05/E-D09）",
    ),
    "cdx_sf3ttcdn.json": (
        "https://web.archive.org/cdx/search/cdx?url=sf3-ttcdn-tos.pstatp.com%2Fobj%2Fad-pattern%2F*",
        "cdx",
        "ad-pattern CDX（ttcdn）",
    ),
    "cdx_solmire.json": (
        "https://web.archive.org/cdx/search/cdx?url=solmire.com%2F*",
        "cdx",
        "SolMiRe 历史页面列表（E-D14）",
    ),
    "wb_solmire_2.html": (
        "https://web.archive.org/web/20101127191811id_/http://solmire.com/advanced",
        "wayback_service_page",
        "15 个 soundfont 含 EAWPats；128 kbps Stereo；Reverb/Chorus（E-D14）",
    ),
    "wb_solmire_3.html": (
        "https://web.archive.org/web/20101101111057id_/http://solmire.com/?p=2",
        "wayback_service_page",
        "默认 SGM V2.01、128Kbps Stereo、15 sets（E-D14）",
    ),
    "wb_solmire_help.html": (
        "https://web.archive.org/web/20121006002536id_/http://solmire.com/help.php",
        "wayback_service_page",
        "转换/编辑/特效流程（E-D14）",
    ),
    "wb_solmire_mi_2016.html": (
        "https://web.archive.org/web/20161109081811id_/http://solmire.com/midi-info/1000808/rage-of-the-winter-mid.html",
        "wayback_service_page",
        "conversion settings / MP3 波形（E-D14）",
    ),
    "wb_solmire_mp3download.html": (
        "https://web.archive.org/web/20121202012033id_/http://solmire.com/mp3download.php",
        "wayback_service_page",
        "下载 URL /uploads/<name>.mp3；约 1 小时删除（E-D14）",
    ),
}

def digest(path):
    h256 = hashlib.sha256()
    h5 = hashlib.md5()
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h256.update(chunk)
            h5.update(chunk)
    return size, h5.hexdigest(), h256.hexdigest()

def main():
    entries = []
    raw_dir = os.path.join(BASE, "raw")
    for name in sorted(os.listdir(raw_dir)):
        path = os.path.join(raw_dir, name)
        if not os.path.isfile(path):
            continue
        size, md5, sha256 = digest(path)
        src, kind, note = SOURCES.get(
            name,
            ("local capture / probe", "other", "见 search_log.md"),
        )
        entries.append({
            "path": "experiments/D/raw/" + name,
            "kind": kind,
            "source": src,
            "retrieved": RETRIEVED,
            "size": size,
            "md5": md5,
            "sha256": sha256,
            "redistribute": False,
            "note": note,
        })
    deliverables = []
    files = [
        ("REPORT_D.md", "deliverable"),
        ("FINDINGS.md", "deliverable"),
        ("EVIDENCE.md", "deliverable"),
        ("candidates.json", "structured_result"),
        ("search_log.md", "deliverable"),
        ("mp3_forensics.py", "script"),
        ("cc_scan.py", "script"),
        ("build_manifest.py", "script"),
        ("results/expD/mp3_tag.json", "structured_result"),
        ("results/expD/mp3_tag_control.json", "structured_result"),
    ]
    for name, kind in files:
        if name.startswith("results/"):
            path = os.path.join(os.path.dirname(os.path.dirname(BASE)), name)
            rel = name
        else:
            path = os.path.join(BASE, name)
            rel = "experiments/D/" + name
        size, md5, sha256 = digest(path)
        deliverables.append({
            "path": rel,
            "kind": kind,
            "source": "self",
            "retrieved": RETRIEVED,
            "size": size,
            "md5": md5,
            "sha256": sha256,
            "redistribute": True,
            "note": "",
        })
    out = {
        "experiment": "D",
        "generated": RETRIEVED,
        "target": {
            "url": "https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/static/audio_material.mp3",
            "sha256": "44c139d9ccd6096ce729ebee8109d57d40c00aef5beea6fe62796ad12008177e",
            "md5": "c6289c44f81267ac6a5b0b99053c61ed",
            "size": 289965,
        },
        "notes": [
            "Raw third-party captures are gitignored and not redistributed.",
            "Retrieved dates are Asia/Shanghai unless the source header is GMT.",
        ],
        "raw": entries,
        "deliverables": deliverables,
    }
    with open(os.path.join(BASE, "manifest.json"), "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("wrote manifest.json with %d raw, %d deliverables" % (len(entries), len(deliverables)))

if __name__ == "__main__":
    main()
