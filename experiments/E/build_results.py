#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build Experiment E structured results from local evidence and HTTP HEAD metadata.
No network mutation; only HEAD requests. Run from repo root.
"""
import hashlib
import json
import os
import re
import subprocess
from datetime import datetime, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
D_RAW = os.path.join(ROOT, "experiments", "D", "raw")
E_RAW = os.path.join(ROOT, "experiments", "E", "raw")
OUT = os.path.join(ROOT, "results", "expE")
os.makedirs(OUT, exist_ok=True)

FETCH_DATE = "2026-12-07"
SF3 = "https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern"


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ffprobe(path):
    try:
        p = subprocess.run(
            ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", path],
            capture_output=True, text=True, timeout=60,
        )
        return json.loads(p.stdout) if p.stdout.strip() else None
    except Exception:
        return None


def media_info(path):
    d = ffprobe(path)
    if not d:
        return {}
    fmt = d.get("format", {})
    out = {
        "format_name": fmt.get("format_name"),
        "duration_s": round(float(fmt["duration"]), 3) if fmt.get("duration") else None,
        "bit_rate": int(fmt["bit_rate"]) if fmt.get("bit_rate") else None,
        "format_tags": fmt.get("tags", {}),
    }
    v = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), None)
    a = next((s for s in d.get("streams", []) if s.get("codec_type") == "audio"), None)
    if v:
        out["video"] = {
            "codec": v.get("codec_name"),
            "width": v.get("width"),
            "height": v.get("height"),
            "profile": v.get("profile"),
            "nb_frames": v.get("nb_frames"),
            "duration_s": round(float(v["duration"]), 3) if v.get("duration") else None,
        }
        if v.get("tags"):
            out["video"]["tags"] = v.get("tags")
    if a:
        out["audio"] = {
            "codec": a.get("codec_name"),
            "sample_rate": int(a["sample_rate"]) if a.get("sample_rate") else None,
            "channels": a.get("channels"),
            "bit_rate": int(a["bit_rate"]) if a.get("bit_rate") else None,
            "duration_s": round(float(a["duration"]), 3) if a.get("duration") else None,
            "tags": a.get("tags", {}),
        }
    return out


def head(url, timeout=25):
    try:
        p = subprocess.run(
            ["curl", "-sS", "-I", "--max-time", str(timeout), url],
            capture_output=True, text=True, timeout=timeout + 5,
        )
        raw = p.stdout
        status = None
        m = re.match(r"HTTP/\S+\s+(\d+)", raw)
        if m:
            status = int(m.group(1))
        h = {}
        for line in raw.splitlines()[1:]:
            if ":" in line:
                k, v = line.split(":", 1)
                h[k.strip().lower()] = v.strip()
        return {
            "status": status,
            "content_type": h.get("content-type"),
            "content_length": int(h["content-length"]) if h.get("content-length", "").isdigit() else None,
            "etag": h.get("etag"),
            "last_modified": h.get("last-modified"),
            "content_md5": h.get("content-md5"),
            "x_tos_storage_class": h.get("x-tos-storage-class"),
        }
    except Exception as e:
        return {"status": None, "error": str(e)}


def asset(aid, category, name, role, url, local=None, code_ref="", notes="", provenance=None, children=None, http_override=None):
    rec = {
        "id": aid,
        "category": category,
        "name": name,
        "role": role,
        "code_reference": code_ref,
        "url": url,
        "local_file": None,
        "fetched_at": FETCH_DATE,
        "http": None,
        "hashes": {"md5": None, "sha256": None},
        "size_bytes": None,
        "media": {},
        "provenance": provenance or {"status": "unknown", "notes": notes},
        "notes": notes,
    }
    if local:
        path = local if os.path.isabs(local) else os.path.join(ROOT, local)
        if os.path.exists(path):
            rec["local_file"] = os.path.relpath(path, ROOT)
            rec["size_bytes"] = os.path.getsize(path)
            rec["hashes"] = {"md5": md5(path), "sha256": sha256(path)}
            rec["media"] = media_info(path)
        else:
            rec["notes"] = (rec["notes"] + " | local file missing: " + local).strip(" |")
    if url:
        rec["http"] = http_override if http_override is not None else head(url)
        if rec["size_bytes"] is None and rec["http"].get("content_length"):
            rec["size_bytes"] = rec["http"]["content_length"]
    if children:
        rec["children"] = children
    return rec


def virtual(aid, category, name, value, code_ref, notes=""):
    return {
        "id": aid,
        "category": category,
        "name": name,
        "role": "mock value (not a file)",
        "code_reference": code_ref,
        "value": value,
        "provenance": {"status": "synthetic_placeholder", "notes": notes},
        "fetched_at": FETCH_DATE,
    }


# ---------------------------------------------------------------- assets
assets = []

# P0: Material Center mock branch, build 0b9824 (1.0.553)
assets.append(asset(
    "E-A01", "mock_branch", "audio_material.mp3",
    "AUDIO media-type placeholder returned by Ce() when useMockData=true",
    SF3 + "/static/audio_material.mp3",
    local="experiments/D/raw/sg_audio_material.mp3",
    code_ref="0b9824: Ce() -> case dt.AUDIO: return 'https://'+n+'/static/audio_material.mp3'",
    notes="Target file. Single audio reference in every v1 build that has AUDIO. No title/artist metadata; ID3 TSSE=Lavf55.10.100; LAME3.98.2 LAME-tag frames.",
    provenance={"status": "unknown_upstream", "evidence_ids": ["E-E01", "E-E02", "E-E11", "E-E12"], "notes": "No pre-2022-08 copy found; no upstream asset package identified."},
))
assets.append(asset(
    "E-A02", "mock_branch", "game.mp4",
    "VIDEO media-type placeholder returned by Ce() when useMockData=true",
    SF3 + "/vendor/images/game.mp4",
    local="experiments/D/raw/mock_game.mp4",
    code_ref="0b9824: Ce() -> case dt.VIDEO: return 'http://'+n+'/vendor/images/game.mp4'",
    notes="127.52 s 1080p H.264/AAC re-encode of the official 新诛仙手游 天华职业CG (126.96 s, 720x576). Demo metadata says 29.861 s / 2,356,696 bytes / MD5 37e40f... (stale or earlier cut).",
    provenance={"status": "verified_upstream", "upstream": "https://webdownload.wmupd.com/webdownload/client/zx_thcg_0102.mp4", "upstream_page": "https://zx.wanmei.com/appreciate/video/20200102/221637.shtml", "evidence_ids": ["E-E20", "E-E21", "E-E22"], "notes": "Waveform NCC 0.9425 at +0.0745 s; chroma 0.9604; same scenes. B-level sibling provenance, not audio provenance."},
))
assets.append(asset(
    "E-A03", "mock_branch", "icon.png",
    "IMAGE APP_ICON/DYNAMIC_ICON placeholder returned by Ce()",
    SF3 + "/static/icon.png",
    local="experiments/E/raw/static_icon.png",
    code_ref="0b9824: Ce() -> case dt.IMAGE: APP_ICON|DYNAMIC_ICON -> 'https://'+n+'/static/icon.png'",
    notes="840x870 Pangle/穿山甲 logo (four bars + wordmark). Last-Modified 2022-03-11 04:25:04 GMT. Not an advertiser asset.",
    provenance={"status": "platform_brand_asset", "evidence_ids": ["E-E23"], "notes": "Visually identified as Pangle logo; no third-party upstream."},
))
assets.append(virtual("E-A04", "mock_branch", "PROPERTY CALC_COLOR value", "[200, 122, 133]",
                      "0b9824: case dt.PROPERTY: i===ft.CALC_COLOR -> '[200, 122, 133]'",
                      "Mock colour value, not a file."))
assets.append(virtual("E-A05", "mock_branch", "PROPERTY CALC_GRADIENT_COLOR value",
                      '["linear-gradient","to right","rgb(17,8,53)","rgb(255,99,99)"]',
                      "0b9824: case dt.PROPERTY: i===ft.CALC_GRADIENT_COLOR -> gradient array",
                      "Mock gradient value, not a file."))
assets.append(virtual("E-A06", "mock_branch", "TEXT value", "物料中心文本物料",
                      "0b9824: case dt.TEXT: return '物料中心文本物料'",
                      "Chinese test string used as mock text material."))

# Demo creative in 1.0.317 / 1.0.377
assets.append(asset(
    "E-B01", "mock_demo_creative", "game.mp4 (demo creative reference)",
    "video_url in demo creative object j (1.0.317/1.0.377)",
    SF3 + "/vendor/images/game.mp4",
    local="experiments/D/raw/mock_game.mp4",
    code_ref="a1aa15: j.dynamic_creative.video.video_url = 'http://'+g.b+'/obj/ad-pattern/vendor/images/game.mp4'",
    notes="Demo metadata: size 2,356,696; duration 29.861; 1280x720; file_hash 37e40f9f577169d0e05293dced20e47c. The 29.861 s metadata matches the 2020 editor-mode demo video URL voffline.pstatp.com/audit/m/31962d00... (E-B16); the current object at this URL is a 66,406,909-byte / 127.52 s / 1920x1080 file (MD5 847ba7af9a759e958f01701144ada633), a later overwrite.",
    provenance={"status": "verified_upstream", "duplicate_of": "E-A02", "evidence_ids": ["E-E20", "E-E24", "E-E36"], "notes": "30 s variant hash 37e40f... not found publicly; original demo video host is internal."},
))
assets.append(asset(
    "E-B02", "mock_demo_creative", "icon.png (demo creative reference)",
    "icon in demo creative object j",
    SF3 + "/static/icon.png",
    local="experiments/E/raw/static_icon.png",
    code_ref="a1aa15: j.icon = 'https://'+g.b+'/obj/ad-pattern/static/icon.png'",
    notes="Same Pangle logo as E-A03; demo app_name is '穿山甲App'.",
    provenance={"status": "platform_brand_asset", "duplicate_of": "E-A03", "evidence_ids": ["E-E23"]},
))
assets.append(asset(
    "E-B03", "mock_demo_creative", "shouji111.png",
    "DPA demo image (4x repeated in dpa_images)",
    SF3 + "/static/images/shouji111.png",
    local="experiments/E/raw/static_images_shouji111.png",
    code_ref="a1aa15: dpa_images = ['https://'+g.b+'/obj/ad-pattern/static/images/shouji111.png', ...]",
    notes="690x388 product photo of three smartphones (iPhone/OPPO/Huawei style). Generic name shouji111 = 'phone 111'. Stock/e-commerce demo image; no metadata.",
    provenance={"status": "third_party_stock_or_demo", "evidence_ids": ["E-E25"], "notes": "No upstream URL or EXIF; likely copied from an e-commerce listing."},
))
assets.append(asset(
    "E-B04", "mock_demo_creative", "img_placeholder.png",
    "default image placeholder (m = imageBase + 'img_placeholder.png')",
    SF3 + "/static/images/img_placeholder.png",
    local="experiments/E/raw/static_images_img_placeholder.png",
    code_ref="a1aa15: m=b+'img_placeholder.png'; image:[{url:m,...}]",
    notes="680x380 snowy mountain photo, used as the demo image. Generic stock placeholder.",
    provenance={"status": "third_party_stock_or_demo", "evidence_ids": ["E-E25"], "notes": "No EXIF/upstream; stock-photo style."},
))
assets.append(asset(
    "E-B05", "mock_demo_creative", "recommend_app.png",
    "relative_recommend app icon (demo '小狐狸2')",
    SF3 + "/static/recommend_app.png",
    local="experiments/E/raw/static_recommend_app.png",
    code_ref="a1aa15: v='//'+g.b+'/obj/ad-pattern/static/recommend_app.png'; relative_recommend[].icon.url=v",
    notes="248x248 icon visually identifiable as Monument Valley (ustwo games). Demo app_name '小狐狸2' is fake; icon is a real third-party game icon.",
    provenance={"status": "third_party_app_icon", "upstream": "Monument Valley app icon (ustwo games)", "evidence_ids": ["E-E26"], "notes": "Visual identification only; no file-level source URL."},
))
assets.append(asset(
    "E-B06", "mock_demo_creative", "black.png",
    "cover_blur placeholder for demo video",
    "http://sf6-be-pack.pglstatp-toutiao.com/obj/ad-pattern/vendor/images/black.png",
    local="experiments/E/raw/black.png",
    code_ref="a1aa15: cover_blur:'http://sf6-be-pack.pglstatp-toutiao.com/obj/ad-pattern/vendor/images/black.png'",
    notes="125-byte black image; UI placeholder.",
    provenance={"status": "synthetic_placeholder", "evidence_ids": ["E-E27"]},
))
assets.append(asset(
    "E-B07", "mock_demo_creative", "game cover JPEG",
    "video.cover_url for demo video",
    "https://sf3-fe-tos.pglstatp-toutiao.com/img/ad.union.api/4ed2b1ad2286d35c27e823dd09f68637~tplv-resize:690:0.jpeg",
    local="experiments/E/raw/game_cover.jpeg",
    code_ref="a1aa15: video.cover_url = 'https://'+g.b+'/img/ad.union.api/4ed2b1ad2286d35c27e823dd09f68637~tplv-resize:690:0.jpeg'",
    notes="690x319 cover image; likely derived from the game video. CDN image-processing path.",
    provenance={"status": "derived_from_sibling_video_candidate", "evidence_ids": ["E-E28"], "notes": "Visual/format consistent with a frame of the 诛仙 CG; not hash-matched."},
))
assets.append(asset(
    "E-B08", "mock_demo_creative", "float-layer.png",
    "component_info demo image",
    SF3 + "/static/images/float-layer.png",
    local="experiments/E/raw/float-layer.png",
    code_ref="a1aa15: component_info[].image_infos[].url = 'https://sf3-fe-tos.../static/images/float-layer.png'",
    notes="Demo promo float layer; UI asset.",
    provenance={"status": "internal_demo_ui", "evidence_ids": ["E-E27"]},
))
assets.append(asset(
    "E-B09", "mock_demo_creative", "temai product image 1",
    "live_room_data.product_infos[0].image",
    "https://sf3-fe-tos.pglstatp-toutiao.com/obj/temai/5fee3ed947e01b894bbeea043101626ewww750-668",
    local="experiments/E/raw/temai_5fee3ed947e01b894bbeea043101626ewww750-668",
    code_ref="a1aa15: live_room_data.product_infos[0].image = 'https://'+g.b+'/obj/temai/5fee3ed947e01b894bbeea043101626ewww750-668'",
    notes="E-commerce product image (dried fish). Third-party Temai asset; no link to audio.",
    provenance={"status": "third_party_ecommerce", "evidence_ids": ["E-E29"]},
))
assets.append(asset(
    "E-B10", "mock_demo_creative", "temai product image 2",
    "live_room_data.product_infos[1].image",
    "https://sf3-fe-tos.pglstatp-toutiao.com/obj/temai/f7635051ff345c188b2887b606106dfdwww800-800",
    local="experiments/E/raw/temai_f7635051ff345c188b2887b606106dfdwww800-800",
    code_ref="a1aa15: live_room_data.product_infos[1].image = 'https://'+g.b+'/obj/temai/f7635051ff345c188b2887b606106dfdwww800-800'",
    notes="E-commerce product image (crab roe can). Third-party Temai asset.",
    provenance={"status": "third_party_ecommerce", "evidence_ids": ["E-E29"]},
))
assets.append(asset(
    "E-B11", "mock_demo_creative", "Douyin avatar (demo live room)",
    "live_room_data.avata_url",
    "https://p29-dy.byteimg.com/img/tos-cn-i-0813/282f98eed8fc4f51a8e20b00da4b2903~c5_168x168.webp?from=4010531038",
    code_ref="a1aa15: live_room_data.avata_url",
    notes="HTTP 403 at retrieval (2026-12-07); signed/expired URL. Demo avatar for '耀琦优选'.",
    provenance={"status": "expired_external_url", "evidence_ids": ["E-E30"]},
))
assets.append(asset(
    "E-B12", "mock_demo_creative", "playable-mock index.html",
    "endcard of demo creative",
    SF3 + "/mock/playable-mock/index.html",
    local="experiments/E/raw/mock_playable_index.html",
    code_ref="a1aa15: video.endcard = 'http://'+g.b+'/obj/ad-pattern/mock/playable-mock/index.html?is_dynamic_iframe=1'",
    notes="Generic interactive-story playable template; 8.6 KB; no audio controls (type 4 absent). Loads playable-sdk.js from sf3-ttcdn-tos.",
    provenance={"status": "internal_mock_demo", "evidence_ids": ["E-E31"]},
))
assets.append(asset(
    "E-B13", "mock_demo_creative", "playable-mock index.js",
    "playable runtime for demo endcard",
    SF3 + "/mock/playable-mock/index.js",
    local="experiments/E/raw/mock_playable_index.js",
    code_ref="index.html <script src=index.js>",
    notes="230 KB React/playable runtime; supports AUDIO type in generic preload/render code, but the demo controlMap contains only images and 2 s videos, no audio.",
    provenance={"status": "internal_mock_demo", "evidence_ids": ["E-E31"]},
))
assets.append({
    "id": "E-B14",
    "category": "mock_demo_creative",
    "name": "playable-mock video/poster assets",
    "role": "2-second interactive-story clips referenced by controlMap",
    "code_reference": "mock_playable_index.html window.playable.controlMap",
    "children": [
        {"src": "834439afd46c180ffad9e89c300397ef.mp4", "name": "剧情选择1-0.mp4", "size": 76402, "duration_s": 2.006, "mime": "video/mp4", "poster": "3df78a85bdcaa9b513e171ac16dd34c8.jpeg"},
        {"src": "f39294ef94445c0dc035c83e5f9a6f4b.mp4", "name": "1-0成功.mp4", "size": 68802, "duration_s": 2.006, "mime": "video/mp4", "poster": "97465342f6bceb7f3a221163d1db6775.jpeg"},
    ],
    "notes": "Relative to the mock/playable-mock/ directory. No audio entries in controlMap.",
    "provenance": {"status": "internal_mock_demo", "evidence_ids": ["E-E31"]},
    "fetched_at": FETCH_DATE,
})
assets.append(virtual("E-B15", "mock_demo_creative", "demo creative text/config",
                      {"ad_id": "1621166703661095", "app_name": "穿山甲App", "button_text": "点击下载",
                       "title": "穿山甲，让全球app更有价值", "description": "穿山甲，让全球app更有价值",
                       "source": "穿山甲", "dpa_product_name": "瓜瓜龙英语趣味启蒙动画课",
                       "dpa_brand_name": "瓜瓜龙英语", "developer_name": "北京昆仑万维之剑创业游戏科技股份有限公司",
                       "app_version": "5.21", "long_phrase": ["投放策略中台能够提供更多的动态文本信息，并提供给穿山甲接入使用", "可以作为副标题，或者是较大空间的场景，多个组合使用"],
                       "short_phrase": ["惊喜红包免费领", "生活太好用了", "好的东西一定要买", "不能再便宜了", "好好照顾自己的身体"],
                       "danmu": ["abc", "111111111111111111", "lll", "kkk"], "color": "#CC00FF",
                       "activity_title": "皇室战争 新用户专享礼包"},
                      "a1aa15: demo creative object j",
                      "Mixed real brands (皇室战争, 瓜瓜龙, 昆仑万维) and placeholder strings; confirms hand-assembled demo data, not a coherent advertiser creative."))
assets.append({
    "id": "E-B16",
    "category": "mock_demo_creative",
    "name": "2020 editor-mode demo video (internal audit upload)",
    "role": "original 29.861 s demo video referenced by renderer editor mode before game.mp4 migration",
    "url": "http://voffline.pstatp.com/audit/m/31962d0000b1d49478bc42/?mosaickey=31962d0000b1d49478bc42",
    "code_reference": "8c569b (2020-06-18): init(10001) demo creative video.video_url; video_duration 29.861",
    "local_file": None,
    "fetched_at": FETCH_DATE,
    "http": {"status": None, "error": "connection timeout; DNS resolves to private 10.8.9.202"},
    "hashes": {"md5": None, "sha256": None},
    "size_bytes": None,
    "media": {"duration_s": 29.861},
    "provenance": {
        "status": "internal_private_unreachable",
        "evidence_ids": ["E-E36"],
        "notes": "Internal audit host; no Wayback capture; exact video ID search returned no public copy. Its 29.861 s duration and 2,356,696-byte metadata were carried into later game.mp4 demo data (file_hash 37e40f9f577169d0e05293dced20e47c), showing asset migration and later overwrite."
    },
    "notes": "This is the strongest code-level link between the 2020 editor demo and the later Material Center mock package, but the file itself is not publicly retrievable."
})

# UI/static siblings (not mock branch; same directories)
ui = [
    ("E-C01", "baoxiang.png", SF3 + "/static/baoxiang.png", "experiments/E/raw/static_baoxiang.png"),
    ("E-C02", "tiger-rect-1.gif", SF3 + "/static/images/tiger-rect-1.gif", "experiments/E/raw/static_images_tiger-rect-1.gif"),
    ("E-C03", "长按提示小手圆圈.png", SF3 + "/static/images/%E9%95%BF%E6%8C%89%E6%8F%90%E7%A4%BA%E5%B0%8F%E6%89%8B%E5%9C%86%E5%9C%88.png", "experiments/E/raw/static_images_%E9%95%BF%E6%8C%89%E6%8F%90%E7%A4%BA%E5%B0%8F%E6%89%8B%E5%9C%86%E5%9C%88.png"),
    ("E-C04", "slide_right_to_fullScreen.webp", SF3 + "/static/images/slide_right_to_fullScreen.webp", "experiments/E/raw/static_images_slide_right_to_fullScreen.webp"),
    ("E-C05", "slide_right_to_fullScreen.gif", SF3 + "/static/images/slide_right_to_fullScreen.gif", "experiments/E/raw/static_images_slide_right_to_fullScreen.gif"),
    ("E-C06", "翻书动态动画.webp", SF3 + "/static/images/%E7%BF%BB%E4%B9%A6%E5%8A%A8%E6%80%81%E5%8A%A8%E7%94%BB.webp", "experiments/E/raw/fanshu_anim.webp"),
    ("E-C07", "翻书动态箭头.webp", SF3 + "/static/images/%E7%BF%BB%E4%B9%A6%E5%8A%A8%E6%80%81%E7%AE%AD%E5%A4%B4.webp", "experiments/E/raw/fanshu_arrow.webp"),
    ("E-C08", "glass-swipe/fingerPointer.png", SF3 + "/static/lotties/glass-swipe/fingerPointer.png", "experiments/E/raw/static_lotties_glass-swipe_fingerPointer.png"),
    ("E-C09", "glass-swipe/WaterBackground.png", SF3 + "/static/lotties/glass-swipe/WaterBackground.png", "experiments/E/raw/static_lotties_glass-swipe_WaterBackground.png"),
    ("E-C10", "glass-swipe/RectangleBackground.png", SF3 + "/static/lotties/glass-swipe/RectangleBackground.png", "experiments/E/raw/static_lotties_glass-swipe_RectangleBackground.png"),
    ("E-C11", "playable/gamepad.png", SF3 + "/static/lotties/playable/gamepad.png", "experiments/E/raw/static_lotties_playable_gamepad.png"),
    ("E-C12", "playable/line-gamepad.png", SF3 + "/static/lotties/playable/line-gamepad.png", "experiments/E/raw/static_lotties_playable_line-gamepad.png"),
    ("E-C13", "shake-phone/img_0.png", SF3 + "/static/lotties/shake-phone/img_0.png", "experiments/E/raw/static_lotties_shake-phone_img_0.png"),
    ("E-C14", "hand.png", SF3 + "/static/lotties/hand.png", "experiments/E/raw/static_lotties_hand.png"),
    ("E-C15", "hand-down.png", SF3 + "/static/lotties/hand-down.png", "experiments/E/raw/static_lotties_hand-down.png"),
    ("E-C16", "ecommerce_flip_card_guide_1.png", SF3 + "/static/images/ecommerce_flip_card_guide_1.png", "experiments/E/raw/static_images_ecommerce_flip_card_guide_1.png"),
    ("E-C17", "icon-close.png", SF3 + "/static/images/icon-close.png", "experiments/E/raw/static_images_icon-close.png"),
    ("E-C18", "image-to-video-cover.webp", SF3 + "/vendor/images/image-to-video-cover.webp", "experiments/E/raw/vendor_images_image-to-video-cover.webp"),
]
for aid, name, url, local in ui:
    assets.append(asset(aid, "ui_static", name, "renderer UI/interaction asset, not a mock material",
                        url, local=local, code_ref="0b9824 strings",
                        notes="Listed for completeness; not returned by the Material Center mock branch.",
                        provenance={"status": "internal_ui_asset", "evidence_ids": ["E-E32"]}))

# v3 digital-human UI assets (2025 builds)
for aid, name, url in [
    ("E-D01", "2025317ai_human_2.png", SF3 + "/static/images/2025317ai_human_2.png"),
    ("E-D02", "2025324ai_human_placeholder.png", SF3 + "/static/images/2025324ai_human_placeholder.png"),
    ("E-D03", "2025107close_loop_prize.png", SF3 + "/static/images/2025107close_loop_prize.png"),
]:
    assets.append(asset(aid, "digital_human_ui", name,
                        "default APNG/placeholder for v3 AI-human (数字人) interaction component",
                        url, local="experiments/E/raw/static_images_" + name,
                        code_ref="v3 3.1.0.1065: aiHumanImg / aiHumanImgPlaceholder defaults",
                        notes="APNG-based digital human lottery UI; no audio reference in v3.",
                        provenance={"status": "internal_ui_asset", "evidence_ids": ["E-E33"]}))

# Provenance references
assets.append(asset(
    "E-P01", "provenance_reference", "zx_thcg_0102.mp4 (official 天华职业CG)",
    "official upstream video for mock game.mp4",
    "https://webdownload.wmupd.com/webdownload/client/zx_thcg_0102.mp4",
    local="experiments/E/raw/wanmei_zx_thcg_0102.mp4",
    code_ref="https://zx.wanmei.com/appreciate/video/20200102/221637.shtml (video source)",
    notes="126.96 s, 720x576, 20,283,955 bytes, Lavf57.82.101; Last-Modified 2020-01-02. Waveform NCC 0.9425 vs mock game.mp4.",
    provenance={"status": "official_upstream", "evidence_ids": ["E-E20", "E-E21"], "notes": "新诛仙手游 天华职业CG; campaign '大梦天华' launched 2019-06-06."},
    http_override={"status": 200, "content_type": "video/mp4", "content_length": 20283955,
                   "etag": '"5e0db5fa-1358233"', "last_modified": "Thu, 02 Jan 2020 09:20:58 GMT",
                   "note": "HEAD requires browser UA + referer; 403 with bare curl"},
))
assets.append(asset(
    "E-P02", "provenance_reference", "zx_dmth_0102.mp4 (大梦天华 MV)",
    "official 大梦天华 MV, checked as a possible audio source (negative)",
    "https://zxsyvmg.wmupd.com/game/zxsy/zx/240430news/zx_dmth_0102.mp4",
    local="experiments/E/raw/wanmei_dameng_mv.mp4",
    code_ref="https://zx.wanmei.com/appreciate/video/20200102/221636.shtml",
    notes="320.6 s MV; waveform/chroma comparison to target shows no match (max mean cosine 0.044 in 18 s sliding windows).",
    provenance={"status": "official_reference_negative", "evidence_ids": ["E-E34"], "notes": "Target audio is not a segment of the MV."},
    http_override={"status": 200, "content_type": "video/mp4", "content_length": 21114028,
                   "etag": '"faa1cb3190eb9a7c0505bf0dc3cacbb0-3"', "last_modified": "Tue, 30 Apr 2024 02:02:00 GMT",
                   "note": "HEAD requires browser UA + referer; 403 with bare curl"},
))
assets.append(asset(
    "E-P03", "provenance_reference", "official CG page HTML",
    "official page metadata/date",
    "https://zx.wanmei.com/appreciate/video/20200102/221637.shtml",
    local="experiments/E/raw/wanmei_tianhua_cg.html",
    code_ref="page lists 天华职业CG and direct mp4",
    notes="Page path date 2020-01-02; campaign news dated 2019-05-31 and 2019-06-06.",
    provenance={"status": "official_reference", "evidence_ids": ["E-E20"]},
))
assets.append(asset(
    "E-P04", "provenance_reference", "official MV page HTML",
    "official page metadata/date",
    "https://zx.wanmei.com/appreciate/video/20200102/221636.shtml",
    local="experiments/E/raw/wanmei_dameng_mv.html",
    code_ref="page lists 《大梦天华》敦煌MV and direct mp4",
    notes="Same page date; MV by 萨顶顶.",
    provenance={"status": "official_reference", "evidence_ids": ["E-E34"]},
))
assets.append(asset(
    "E-P05", "provenance_reference", "Bilibili BV14E411x719 metadata",
    "third-party re-upload of 天华CG (2020-03-05, 119 s)",
    "https://www.bilibili.com/video/BV14E411x719/",
    local="experiments/E/raw/bili_BV14E411x719.json",
    code_ref="Bilibili web-interface view API",
    notes="Third-party upload 2020-03-05; duration 119 s, shorter than official 126.96 s. Supports public circulation of the CG.",
    provenance={"status": "third_party_reference", "evidence_ids": ["E-E21"]},
))
assets.append(asset(
    "E-P06", "provenance_reference", "Bilibili BV1Gs4y1d7t6 metadata/audio",
    "earliest public ad compilation (2023-04-19), checked for target audio (negative)",
    "https://www.bilibili.com/video/BV1Gs4y1d7t6/",
    local="experiments/E/raw/bili_BV1Gs4y1d7t6_360p.mp4",
    code_ref="Bilibili view/playurl APIs (public 360p)",
    notes="96 s compilation; sliding waveform NCC vs target max 0.021; target audio not present in the downloaded audio track.",
    provenance={"status": "community_reference_negative", "evidence_ids": ["E-E35"], "notes": "Earliest public image record, but the audio track is not the target (commentary/music replacement or different episode)."},
))

# ---------------------------------------------------------------- renderer history
builds = [
    {
        "build": "99093f", "version": "1.0.124", "date_observed": "2020-03-31",
        "observed_via": "Bitdefender blog (package.json) + live CDN",
        "local_file": "experiments/D/raw/renderer_99093f_index.js",
        "size": 245135, "md5": "0f4eeff8f4ebfa230471c43dbf2e8bae",
        "sha256": "9447dbc68a6b84d81a2f2a794f8be753d553ec581e9055f4c30c054a873571dc",
        "mock_branch": False, "audio_case": False, "use_mock_data": False,
        "demo_creative": True, "material_center": False,
        "notes": "Earliest observed build (2020-03-31). Contains editor-mode demo creative: ad_id 1621166703661095, icon.png, title 穿山甲, internal audit video voffline.pstatp.com/audit/m/31962d00... (29.861 s). No materialCenterManager/useMockData, no audio.",
    },
    {
        "build": "8c569b", "version": "unknown (2020-06 build)", "date_observed": "2020-06-18",
        "observed_via": "Wayback CDX renderer/8c569b/index.html (20200618115141)",
        "local_file": "experiments/D/raw/live_8c569b_index.js",
        "size": None, "md5": None, "sha256": None,
        "mock_branch": False, "audio_case": False, "use_mock_data": False,
        "demo_creative": True, "material_center": False,
        "notes": "Editor-mode bundle with hardcoded demo creative: ad_id 1621166703661095, icon.png, title 穿山甲, and internal audit video voffline.pstatp.com/audit/m/31962d00... (29.861 s). No materialCenterManager/useMockData. This predates and plausibly seeds the later Material Center mock branch.",
    },
    {
        "build": "a1aa15", "version": "1.0.317", "date_observed": "2021-2022 (unknown exact)",
        "observed_via": "international package.json + live CDN",
        "local_file": "experiments/D/raw/live_a1aa15_index.js",
        "size": 937309, "md5": "1abc31f8e73e99e6be32feef58cffc97",
        "sha256": "6e5707b97f0dc50c0acc4de41f95c454c82acd98138de80b21219c9955e52971",
        "mock_branch": True, "audio_case": False, "use_mock_data": True,
        "demo_creative": True, "material_center": True,
        "notes": "Mock switch VIDEO/IMAGE/PROPERTY/TEXT; demo creative object with game.mp4, icon.png, shouji111, recommend_app, img_placeholder, Temai products; no AUDIO case.",
    },
    {
        "build": "bd0d24", "version": "1.0.377", "date_observed": "2022-03-30",
        "observed_via": "Tweasel informed-consent dataset + live CDN",
        "local_file": "experiments/D/raw/renderer_bd0d24_index.js",
        "size": 1079691, "md5": "e256d3f55569081f3ba96b2e92ffa4d1",
        "sha256": "7c9fe1655b0852c7a2ce082a9cc138afea2ce6df3383c0be08b1e3fae62541d5",
        "mock_branch": True, "audio_case": False, "use_mock_data": True,
        "demo_creative": True, "material_center": True,
        "notes": "Tweasel 2022-03-30 observed SDK 4.1.0.2 requesting this build. Mock branch present in index and fallback; no AUDIO. Demo fragments (recommend_app, img_placeholder) remain.",
    },
    {
        "build": "1aff91", "version": "international 2023-07", "date_observed": "2023-07-25/26",
        "observed_via": "Tweasel monkey-july-2023 + live CDN (VA/SG)",
        "local_file": "experiments/D/raw/sf16-static.i18n-pglstatp.com_obj_ad-pattern-va_renderer_1aff91_index.js",
        "size": 1145816, "md5": "51aa146c5667132c2ad6810deedfd3a3",
        "sha256": "839ff5c8a71e34225a05e357ca102c8f3a848772ec28c0e511ab85c13c8e3764",
        "mock_branch": True, "audio_case": True, "use_mock_data": True,
        "demo_creative": False, "material_center": True,
        "notes": "First observed build with the AUDIO mock case; international VA/SG buckets. Audio capability window closes at 2023-07-25.",
    },
    {
        "build": "ec5e2b", "version": "1.0.542", "date_observed": "2024-08-09",
        "observed_via": "Wayback + live CDN",
        "local_file": "experiments/D/raw/live_ec5e2b_index.js",
        "size": 1283172, "md5": "3635d1f849075ef333f78d609509cfc7",
        "sha256": "f1480555d3bd1cfc47f13714fc39eb74d98ed5632ffa040f63d39dfeecc85f93",
        "mock_branch": True, "audio_case": True, "use_mock_data": True,
        "demo_creative": False, "material_center": True,
        "notes": "AUDIO case present; demo creative removed.",
    },
    {
        "build": "c1855e", "version": "1.0.550", "date_observed": "2024-09-30",
        "observed_via": "Wayback + live CDN",
        "local_file": "experiments/D/raw/live_c1855e_index.js",
        "size": 1286050, "md5": "c92f5fc7425dacf38483b7af63d74529",
        "sha256": "ae27767b5485f608d86abec27b717fa1bb875cb02db529abdce3396ff2f7b5a6",
        "mock_branch": True, "audio_case": True, "use_mock_data": True,
        "demo_creative": False, "material_center": True,
        "notes": "AUDIO case present.",
    },
    {
        "build": "0b9824", "version": "1.0.553", "date_observed": "2024-07-03/06",
        "observed_via": "Wayback + live CDN",
        "local_file": "experiments/D/raw/live_0b9824_index.js",
        "size": 1286455, "md5": "c1af1755b44c18c6a139efaadcaaddad",
        "sha256": "9842cdfc1931aac4d9a7b457ff19a70601da3468f462aec2993e05026f2651de",
        "mock_branch": True, "audio_case": True, "use_mock_data": True,
        "demo_creative": False, "material_center": True,
        "notes": "Primary evidence build; full mock function and call chain recovered.",
    },
    {
        "build": "1.0.0.2512", "version": "1.0.2512", "date_observed": "2026 (current package main)",
        "observed_via": "current package.json + live CDN",
        "local_file": "experiments/D/raw/live_2512_index.js",
        "size": 1518867, "md5": "47c2294b730ce3a15538251f2cfbeab0",
        "sha256": "7ba2897e62a3e541f2fa20ad0808f6e3ea5685578bc74ed35eaa54e21028de33",
        "mock_branch": True, "audio_case": True, "use_mock_data": True,
        "demo_creative": False, "material_center": True,
        "notes": "Current v1 main; audio_material count 1; same case AUDIO branch.",
    },
    {
        "build": "3.0.24", "version": "v3 3.0.24", "date_observed": "2024-07-03 package",
        "observed_via": "2024 package.json engines.v3 + live CDN",
        "local_file": "experiments/D/raw/live_v3_3024_index.js",
        "size": 137052, "md5": "4dab511d2b2f812d153fbb6e675cd4cf",
        "sha256": None,
        "mock_branch": False, "audio_case": False, "use_mock_data": False,
        "demo_creative": False, "material_center": False,
        "notes": "v3 renderer has no v1 Material Center mock branch / audio_material.",
    },
    {
        "build": "3.1.0.1065", "version": "v3 3.1.0.1065", "date_observed": "2026 current package engines.v3",
        "observed_via": "current package.json + live CDN",
        "local_file": "experiments/D/raw/live_v3_31065_index.js",
        "size": 2051718, "md5": "e85c45907139060f3e5e8d4720da2b11",
        "sha256": "c92b3a6734e389c5f4d0d8c868614384a3fad758af97e6ac1e13cd7ddba83dbf",
        "mock_branch": False, "audio_case": False, "use_mock_data": False,
        "demo_creative": False, "material_center": False,
        "notes": "v3 has APNG digital-human (aiHuman) components, no audio_material.",
    },
]

# Fill missing local hashes for 8c569b / v3_3024
for b in builds:
    lf = os.path.join(ROOT, b["local_file"]) if b.get("local_file") else None
    if lf and os.path.exists(lf):
        b["size"] = os.path.getsize(lf)
        b["md5"] = md5(lf)
        b["sha256"] = sha256(lf)
        s = open(lf, encoding="utf-8", errors="ignore").read()
        b["audio_material_count"] = s.count("audio_material")
        b["useMockData_count"] = s.count("useMockData")
        b["aMaterialList_count"] = s.count("aiMaterialList")
        b["game_mp4_count"] = s.count("game.mp4")
        b["demo_ad_id_count"] = s.count("1621166703661095")
        b["material_center_count"] = s.count("material_center")

renderer_history = {
    "experiment": "E",
    "generated": FETCH_DATE,
    "target_build_for_code": "0b9824 (1.0.553)",
    "timeline": builds,
    "conclusions": {
        "mock_branch_introduced_between": ["8c569b (2020-06-18; demo editor mode, no materialCenterManager/useMockData)", "a1aa15 (1.0.317; mock switch present, no AUDIO)"],
        "audio_case_introduced_between": ["bd0d24 (1.0.377, 2022-03-30; absent)", "1aff91 (international, 2023-07-25; present)"],
        "audio_asset_deployed": "2022-08-08 11:33:55 GMT (ad-pattern), 11:36:15 (sg), 11:36:18 (va)",
        "demo_creative_lifetime": "editor-mode demo object present 2020-06 (8c569b) and 1.0.317/1.0.377; removed by 1.0.542 (2024-08)",
        "demo_video_migration": "2020: internal audit video 31962d00... (29.861 s, 2,356,696 bytes, MD5 37e40f...) -> 1.0.317: same metadata on game.mp4 -> 2022-03-11: game.mp4 overwritten by 127.52 s / 66 MB 1080p 诛仙 CG re-encode",
        "v3_relationship": "v3 3.0.24 / 3.1.0.1065 have no v1 Material Center mock branch or audio_material; v3 has APNG digital-human components instead",
        "use_mock_data_default": False,
        "use_mock_data_in_bundle_true_path": False,
        "use_mock_data_set_by": "external editor/preview host via materialCenterManager singleton",
        "injection_template": "window.SDK_INJECT_DATA=\"{{SDK_INJECT_DATA}}\" in index.html; host replaces placeholder",
    },
    "mock_branch_variants": {
        "a1aa15 (1.0.317)": {
            "cases": ["VIDEO", "IMAGE", "PROPERTY(CALC_COLOR)", "TEXT"],
            "image_fallback": "static/images/img_placeholder.png",
            "audio": False,
            "cdn": "hardcoded g.b + /obj/ad-pattern",
        },
        "bd0d24 (1.0.377)": {
            "cases": ["VIDEO", "IMAGE", "PROPERTY(CALC_COLOR)", "TEXT"],
            "image_fallback": "static/images/img_placeholder.png",
            "audio": False,
            "cdn": "hardcoded m.b + /obj/ad-pattern",
        },
        "1aff91 (international 2023-07)": {
            "cases": ["VIDEO", "IMAGE", "PROPERTY(CALC_COLOR)", "PROPERTY(CALC_GRADIENT_COLOR)", "TEXT", "AUDIO"],
            "image_fallback": "empty string",
            "audio": True,
            "cdn": "getDefaultCDNBaseUrl() (regional bucket aware)",
        },
        "0b9824 (1.0.553)": {
            "cases": ["VIDEO", "IMAGE", "PROPERTY(CALC_COLOR)", "PROPERTY(CALC_GRADIENT_COLOR)", "TEXT", "AUDIO"],
            "image_fallback": "empty string",
            "audio": True,
            "cdn": "getDefaultCDNBaseUrl() (regional bucket aware)",
        },
        "1.0.2512 (current)": {
            "cases": ["VIDEO", "IMAGE", "PROPERTY(CALC_COLOR)", "PROPERTY(CALC_GRADIENT_COLOR)", "TEXT", "AUDIO"],
            "image_fallback": "empty string",
            "audio": True,
            "cdn": "getDefaultCDNBaseUrl() (regional bucket aware)",
        },
    },
}

# ---------------------------------------------------------------- write
with open(os.path.join(OUT, "asset_inventory.json"), "w", encoding="utf-8") as f:
    json.dump({
        "experiment": "E",
        "generated": FETCH_DATE,
        "target": {
            "url": SF3 + "/static/audio_material.mp3",
            "sha256": "44c139d9ccd6096ce729ebee8109d57d40c00aef5beea6fe62796ad12008177e",
            "md5": "c6289c44f81267ac6a5b0b99053c61ed",
        },
        "categories": {
            "mock_branch": "assets returned by the Material Center mock switch",
            "mock_demo_creative": "assets referenced by the built-in demo creative object (1.0.317/1.0.377)",
            "ui_static": "renderer UI/interaction assets in the same CDN directories (not mock materials)",
            "digital_human_ui": "v3 APNG digital-human UI defaults (not audio)",
            "provenance_reference": "upstream/reference files used for provenance checks",
        },
        "assets": assets,
    }, f, ensure_ascii=False, indent=2)

with open(os.path.join(OUT, "renderer_history.json"), "w", encoding="utf-8") as f:
    json.dump(renderer_history, f, ensure_ascii=False, indent=2)

print("wrote", os.path.join(OUT, "asset_inventory.json"), len(assets), "assets")
print("wrote", os.path.join(OUT, "renderer_history.json"), len(builds), "builds")
