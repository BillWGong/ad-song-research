#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build results/expE/manifest.json for Experiment E."""
import hashlib
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "results", "expE", "manifest.json")
FETCH = "2026-12-07"

SF3 = "https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern"

SOURCE = {
    # E raw: assets
    "static_icon.png": SF3 + "/static/icon.png",
    "static_images_shouji111.png": SF3 + "/static/images/shouji111.png",
    "static_images_img_placeholder.png": SF3 + "/static/images/img_placeholder.png",
    "static_recommend_app.png": SF3 + "/static/recommend_app.png",
    "static_baoxiang.png": SF3 + "/static/baoxiang.png",
    "static_images_tiger-rect-1.gif": SF3 + "/static/images/tiger-rect-1.gif",
    "static_images_%E9%95%BF%E6%8C%89%E6%8F%90%E7%A4%BA%E5%B0%8F%E6%89%8B%E5%9C%86%E5%9C%88.png": SF3 + "/static/images/%E9%95%BF%E6%8C%89%E6%8F%90%E7%A4%BA%E5%B0%8F%E6%89%8B%E5%9C%86%E5%9C%88.png",
    "static_images_slide_right_to_fullScreen.webp": SF3 + "/static/images/slide_right_to_fullScreen.webp",
    "static_images_slide_right_to_fullScreen.gif": SF3 + "/static/images/slide_right_to_fullScreen.gif",
    "fanshu_anim.webp": SF3 + "/static/images/%E7%BF%BB%E4%B9%A6%E5%8A%A8%E6%80%81%E5%8A%A8%E7%94%BB.webp",
    "fanshu_arrow.webp": SF3 + "/static/images/%E7%BF%BB%E4%B9%A6%E5%8A%A8%E6%80%81%E7%AE%AD%E5%A4%B4.webp",
    "static_lotties_glass-swipe_fingerPointer.png": SF3 + "/static/lotties/glass-swipe/fingerPointer.png",
    "static_lotties_glass-swipe_WaterBackground.png": SF3 + "/static/lotties/glass-swipe/WaterBackground.png",
    "static_lotties_glass-swipe_RectangleBackground.png": SF3 + "/static/lotties/glass-swipe/RectangleBackground.png",
    "static_lotties_playable_gamepad.png": SF3 + "/static/lotties/playable/gamepad.png",
    "static_lotties_playable_line-gamepad.png": SF3 + "/static/lotties/playable/line-gamepad.png",
    "static_lotties_shake-phone_img_0.png": SF3 + "/static/lotties/shake-phone/img_0.png",
    "static_lotties_hand.png": SF3 + "/static/lotties/hand.png",
    "static_lotties_hand-down.png": SF3 + "/static/lotties/hand-down.png",
    "static_images_ecommerce_flip_card_guide_1.png": SF3 + "/static/images/ecommerce_flip_card_guide_1.png",
    "static_images_icon-close.png": SF3 + "/static/images/icon-close.png",
    "vendor_images_image-to-video-cover.webp": SF3 + "/vendor/images/image-to-video-cover.webp",
    "static_images_2025317ai_human_2.png": SF3 + "/static/images/2025317ai_human_2.png",
    "static_images_2025324ai_human_placeholder.png": SF3 + "/static/images/2025324ai_human_placeholder.png",
    "static_images_2025107close_loop_prize.png": SF3 + "/static/images/2025107close_loop_prize.png",
    "black.png": "http://sf6-be-pack.pglstatp-toutiao.com/obj/ad-pattern/vendor/images/black.png",
    "float-layer.png": SF3 + "/static/images/float-layer.png",
    "game_cover.jpeg": SF3 + "/img/ad.union.api/4ed2b1ad2286d35c27e823dd09f68637~tplv-resize:690:0.jpeg",
    "temai_5fee3ed947e01b894bbeea043101626ewww750-668": SF3 + "/obj/temai/5fee3ed947e01b894bbeea043101626ewww750-668",
    "temai_f7635051ff345c188b2887b606106dfdwww800-800": SF3 + "/obj/temai/f7635051ff345c188b2887b606106dfdwww800-800",
    # E raw: renderer/demo
    "renderer_0b9824_index.js": SF3 + "/renderer/0b9824/index.js",
    "renderer_0b9824_index.html": SF3 + "/renderer/0b9824/index.html",
    "renderer_0b9824_fallback.js": SF3 + "/renderer/0b9824/fallback.js",
    "renderer_0b9824_vendors_lp_sdk.js": SF3 + "/renderer/0b9824/vendors~lp-sdk.js",
    "build_renderer_1.0.0.2512_index.html": SF3 + "/build/renderer/1.0.0.2512/index.html",
    "build_renderer_1.0.0.2512_fallback.js": SF3 + "/build/renderer/1.0.0.2512/fallback.js",
    "build_2512_vendors_lp_sdk.js": SF3 + "/build/renderer/1.0.0.2512/vendors~lp-sdk.js",
    "live_2512_index.js": SF3 + "/build/renderer/1.0.0.2512/index.js",
    "mock_playable_index.html": SF3 + "/mock/playable-mock/index.html",
    "mock_playable_index.js": SF3 + "/mock/playable-mock/index.js",
    # E raw: upstream/reference
    "wanmei_zx_thcg_0102.mp4": "https://webdownload.wmupd.com/webdownload/client/zx_thcg_0102.mp4",
    "wanmei_dameng_mv.mp4": "https://zxsyvmg.wmupd.com/game/zxsy/zx/240430news/zx_dmth_0102.mp4",
    "wanmei_tianhua_cg.html": "https://zx.wanmei.com/appreciate/video/20200102/221637.shtml",
    "wanmei_dameng_mv.html": "https://zx.wanmei.com/appreciate/video/20200102/221636.shtml",
    "wanmei_video.html": "https://zx.wanmei.com/appreciate/video/video.html",
    "bili_BV14E411x719.json": "https://api.bilibili.com/x/web-interface/view?bvid=BV14E411x719",
    "bili_BV1Gs4y1d7t6.json": "https://api.bilibili.com/x/web-interface/view?bvid=BV1Gs4y1d7t6",
    "bili_BV1whNR6uEAa.json": "https://api.bilibili.com/x/web-interface/view?bvid=BV1whNR6uEAa",
    "bili_playurl_BV1Gs4y1d7t6.json": "https://api.bilibili.com/x/player/playurl?bvid=BV1Gs4y1d7t6&cid=1101452047&qn=16&fnval=1",
    "bili_BV1Gs4y1d7t6_360p.mp4": "Bilibili public 360p playurl (BV1Gs4y1d7t6)",
    "wb_8c569b_index_20200618.html": "https://web.archive.org/web/20200618115141id_/http://sf3-ttcdn-tos.pstatp.com:80/obj/ad-pattern/renderer/8c569b/index.html",
    # E raw: generated audio/frames (derived)
    "target_mono48.wav": "derived: target mp3 -> 48k mono PCM",
    "target_8k.wav": "derived: target mp3 -> 8k mono PCM",
    "game_audio.wav": "derived: mock_game.mp4 audio -> 48k stereo PCM",
    "game_mono48.wav": "derived: mock_game.mp4 audio -> 48k mono PCM",
    "game_8k.wav": "derived: mock_game.mp4 audio -> 8k mono PCM",
    "wanmei_mono48.wav": "derived: official CG audio -> 48k mono PCM",
    "wanmei_8k.wav": "derived: official CG audio -> 8k mono PCM",
    "wanmei_mv_8k.wav": "derived: official MV audio -> 8k mono PCM",
    "bili_comp_8k.wav": "derived: 2023 ad compilation audio -> 8k mono PCM",
    "game_mp4_ffprobe.json": "derived: ffprobe of mock_game.mp4",
    "wanmei_thcg_ffprobe.json": "derived: ffprobe of official CG",
    "headers_audio_full.txt": "HEAD target audio",
    "headers_game_full.txt": "HEAD mock game.mp4",
    "headers_avatar.txt": "HEAD demo avatar (403)",
    "cdx_d06c8018.json": "Wayback CDX: static/*",
    "cdx_0b9824_prefix.json": "Wayback CDX: renderer/0b9824/*",
    "cdx_voffline.json": "Wayback CDX: 2020 audit video (empty)",
    "urlscan_audio.json": "urlscan search (negative)",
}

D_SOURCE = {
    "renderer_99093f_index.js": "sf3-ttcdn-tos.pstatp.com/obj/ad-pattern/renderer/99093f/index.js",
    "live_8c569b_index.js": "sf3-ttcdn-tos.pstatp.com/obj/ad-pattern/renderer/8c569b/index.js",
    "live_a1aa15_index.js": "sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/renderer/a1aa15/index.js",
    "renderer_bd0d24_index.js": "sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/renderer/bd0d24/index.js",
    "renderer_bd0d24_fallback.js": "sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/renderer/bd0d24/fallback.js",
    "sf16-static.i18n-pglstatp.com_obj_ad-pattern-va_renderer_1aff91_index.js": "sf16-static.i18n-pglstatp.com/obj/ad-pattern-va/renderer/1aff91/index.js",
    "live_ec5e2b_index.js": "sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/renderer/ec5e2b/index.js",
    "live_c1855e_index.js": "sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/renderer/c1855e/index.js",
    "live_0b9824_index.js": "sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/renderer/0b9824/index.js",
    "live_v3_3024_index.js": "sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/renderer-v3-test/3.0.24/index.js",
    "live_v3_31065_index.js": "sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/renderer-v3/3.1.0.1065/index.js",
    "sg_audio_material.mp3": SF3 + "/static/audio_material.mp3",
    "wb_audio_material_20261129.mp3": "https://web.archive.org/web/20261129130833id_/https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/static/audio_material.mp3",
    "mock_game.mp4": SF3 + "/vendor/images/game.mp4",
    "headers_mock_audio.txt": "HEAD target audio",
    "build_hashes.tsv": "derived: build MD5 table",
    "tweasel_datasets.json": "https://github.com/tweaselORG/experiments (datasets metadata)",
}


def hash_file(path):
    h_md5 = hashlib.md5()
    h_sha = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h_md5.update(chunk)
            h_sha.update(chunk)
    return h_md5.hexdigest(), h_sha.hexdigest()


def is_error_page(path):
    if os.path.getsize(path) > 500:
        return False
    try:
        head = open(path, "rb").read(80)
        return head.startswith(b'{"Success"') or head.startswith(b'[]')
    except Exception:
        return False


files = []


def add_dir(dir_rel, source_map, category, skip_missing=True):
    base = os.path.join(ROOT, dir_rel)
    if not os.path.isdir(base):
        return
    for name in sorted(os.listdir(base)):
        p = os.path.join(base, name)
        if not os.path.isfile(p) or name == ".DS_Store" or is_error_page(p):
            continue
        md5, sha = hash_file(p)
        files.append({
            "path": os.path.relpath(p, ROOT),
            "category": category,
            "size_bytes": os.path.getsize(p),
            "md5": md5,
            "sha256": sha,
            "source": source_map.get(name, "experiment input / derived"),
            "fetched_at": FETCH,
        })


add_dir("experiments/E/raw", SOURCE, "experiment_E_raw")
add_dir("experiments/D/raw", D_SOURCE, "experiment_D_raw_reused")

for rel in [
    "experiments/E/REPORT_E.md", "experiments/E/FINDINGS.md", "experiments/E/EVIDENCE.md",
    "experiments/E/search_log.md", "experiments/E/build_results.py", "experiments/E/audio_compare.py",
    "results/expE/asset_inventory.json", "results/expE/asset_provenance.json",
    "results/expE/renderer_history.json", "results/expE/audio_comparison.json",
]:
    p = os.path.join(ROOT, rel)
    if os.path.exists(p):
        md5, sha = hash_file(p)
        files.append({
            "path": rel,
            "category": "deliverable",
            "size_bytes": os.path.getsize(p),
            "md5": md5,
            "sha256": sha,
            "source": "generated by Experiment E",
            "fetched_at": FETCH,
        })

out = {
    "experiment": "E",
    "generated": FETCH,
    "target": {
        "url": SF3 + "/static/audio_material.mp3",
        "sha256": "44c139d9ccd6096ce729ebee8109d57d40c00aef5beea6fe62796ad12008177e",
        "md5": "c6289c44f81267ac6a5b0b99053c61ed",
    },
    "raw_gitignored": True,
    "note": "experiments/E/raw and experiments/D/raw are intentionally not tracked by Git; they contain third-party/large media. This manifest records their hashes and sources.",
    "files": files,
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print("wrote", OUT, "files", len(files))
