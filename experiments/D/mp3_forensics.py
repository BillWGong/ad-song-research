#!/usr/bin/env python3
"""Parse MP3 frame headers, Xing/Info and LAME tags for the target file.

Outputs structured JSON to results/expD/mp3_tag.json
"""
import hashlib
import json
import os
import re
import struct
import sys

TARGET = sys.argv[1] if len(sys.argv) > 1 else None
BASE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(BASE))
OUT = os.path.join(REPO, "results", "expD", "mp3_tag.json")
if "--out" in sys.argv:
    OUT = os.path.join(REPO, "results", "expD", sys.argv[sys.argv.index("--out") + 1])

BITRATES_V1L3 = [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320, 0]
SAMPLERATES_V1 = [44100, 48000, 32000, 0]
CHMODES = ["stereo", "joint_stereo", "dual_channel", "mono"]

def parse_frame_header(b, off):
    if off + 4 > len(b):
        return None
    h = b[off:off+4]
    if h[0] != 0xFF or (h[1] & 0xE0) != 0xE0:
        return None
    ver_bits = (h[1] >> 3) & 0x3   # 3=MPEG1, 2=MPEG2, 0=MPEG2.5
    layer_bits = (h[1] >> 1) & 0x3 # 1=LayerIII
    br_idx = (h[2] >> 4) & 0xF
    sr_idx = (h[2] >> 2) & 0x3
    padding = (h[2] >> 1) & 0x1
    ch_mode = (h[3] >> 6) & 0x3
    if ver_bits != 3 or layer_bits != 1:
        return None
    br = BITRATES_V1L3[br_idx] * 1000
    sr = SAMPLERATES_V1[sr_idx]
    if not br or not sr:
        return None
    frame_len = int(144 * br / sr) + padding
    return {
        "offset": off,
        "bitrate": br,
        "sample_rate": sr,
        "padding": padding,
        "channel_mode": CHMODES[ch_mode],
        "frame_length": frame_len,
        "crc": bool((h[1] >> 0) & 0x1) is False,
    }

def id3v2_info(b):
    if b[:3] != b"ID3":
        return None
    ver = (b[3], b[4])
    flags = b[5]
    size = (b[6] & 0x7F) << 21 | (b[7] & 0x7F) << 14 | (b[8] & 0x7F) << 7 | (b[9] & 0x7F)
    tags = {}
    if flags & 0x40:  # extended header
        pass
    pos = 10
    end = 10 + size
    while pos + 10 <= end:
        fid = b[pos:pos+4].decode("latin1")
        if not fid.strip("\x00"):
            break
        fsz = int.from_bytes(b[pos+4:pos+8], "big")
        val = b[pos+10:pos+10+fsz]
        if fid.startswith("T"):
            try:
                enc = val[0]
                if enc == 0:
                    txt = val[1:].decode("latin1")
                elif enc == 1:
                    txt = val[1:].decode("utf-16")
                elif enc == 2:
                    txt = val[1:].decode("utf-16-be")
                else:
                    txt = val[1:].decode("utf-8")
                tags[fid] = txt.strip("\x00")
            except Exception:
                tags[fid] = val.hex()
        else:
            tags[fid] = val[:64].hex()
        pos += 10 + fsz
    return {"version": ver, "flags": flags, "size": size, "tags": tags}

def parse_xing_lame(b, frame):
    off = frame["offset"] + 4 + (2 if frame["crc"] else 0)
    # side info length
    mode = frame["channel_mode"]
    side = 17 if mode == "mono" else 32
    xoff = off + side
    if b[xoff:xoff+4] not in (b"Xing", b"Info"):
        return None
    tag = b[xoff:xoff+4].decode()
    flags = struct.unpack(">I", b[xoff+4:xoff+8])[0]
    p = xoff + 8
    out = {"tag": tag, "flags": flags}
    if flags & 0x1:
        out["frames"] = struct.unpack(">I", b[p:p+4])[0]; p += 4
    if flags & 0x2:
        out["bytes"] = struct.unpack(">I", b[p:p+4])[0]; p += 4
    if flags & 0x4:
        out["toc"] = list(b[p:p+100]); p += 100
    if flags & 0x8:
        out["quality"] = struct.unpack(">I", b[p:p+4])[0]; p += 4
    # LAME extension: 9 bytes 'LAME' + version
    if b[p:p+4] in (b"LAME", b"L3.9", b"L3.0") or b[p:p+4].startswith(b"LAME"):
        lame_ver = b[p:p+9].decode("latin1", "replace")
        out["lame_version"] = lame_ver
        q = p + 9
        if len(b) < q + 27:
            return out
        rev_vbr = b[q]
        lowpass = b[q+1]
        peak = struct.unpack(">I", b[q+2:q+6])[0]
        rg16 = struct.unpack(">H", b[q+6:q+8])[0]
        ath = b[q+8]
        delay_pad = struct.unpack(">I", b[q+9:q+13])[0]
        misc = b[q+13]
        mp3gain = b[q+14]
        preset_surround = struct.unpack(">H", b[q+15:q+17])[0]
        music_len = struct.unpack(">I", b[q+17:q+21])[0]
        music_crc = struct.unpack(">H", b[q+21:q+23])[0]
        tag_crc = struct.unpack(">H", b[q+23:q+25])[0]
        out["lame"] = {
            "tag_revision": rev_vbr >> 4,
            "vbr_method": rev_vbr & 0x0F,
            "lowpass_hz": lowpass * 100,
            "peak_sample": peak,
            "replaygain": rg16,
            "ath_type": ath >> 4,
            "encoder_delay": delay_pad >> 12,
            "encoder_padding": delay_pad & 0xFFF,
            "misc": misc,
            "mp3gain": mp3gain,
            "surround": preset_surround,
            "music_length": music_len,
            "music_crc": music_crc,
            "tag_crc": tag_crc,
        }
    return out

def main():
    if not TARGET:
        print("usage: mp3_forensics.py <file.mp3>")
        sys.exit(1)
    b = open(TARGET, "rb").read()
    result = {
        "file": os.path.basename(TARGET),
        "size": len(b),
        "md5": hashlib.md5(b).hexdigest(),
        "sha256": hashlib.sha256(b).hexdigest(),
        "id3v2": id3v2_info(b),
        "id3v1": b[-128:-125] == b"TAG" if len(b) > 128 else False,
    }
    # locate first frame after ID3
    start = 0
    if result["id3v2"]:
        start = 10 + result["id3v2"]["size"]
        if b[5] & 0x10:
            start += 10
    first = parse_frame_header(b, start)
    result["first_frame"] = first
    if first:
        result["xing"] = parse_xing_lame(b, first)
        # count frames
        off = start
        frames = 0
        bytes_total = 0
        last = None
        while off + 4 <= len(b):
            f = parse_frame_header(b, off)
            if not f or f["frame_length"] <= 0:
                # try resync
                nxt = b.find(b"\xff", off + 1)
                if nxt < 0:
                    break
                off = nxt
                continue
            frames += 1
            bytes_total += f["frame_length"]
            last = f
            off += f["frame_length"]
        result["frame_count"] = frames
        result["frame_bytes"] = bytes_total
        result["trailing_bytes"] = len(b) - bytes_total - start
        if first["sample_rate"]:
            result["duration_est_s"] = round(frames * 1152 / first["sample_rate"], 6)
        if last:
            result["last_frame"] = last
    # locate LAME encoder strings anywhere in the file (LAME tag frames are
    # written near the end by libmp3lame's flush path in this FFmpeg vintage)
    lame_hits = []
    for m in re.finditer(rb"LAME[0-9]+\.[0-9]+(?:\.[0-9]+)?", b):
        lame_hits.append({
            "offset": m.start(),
            "string": m.group(0).decode("latin1"),
        })
    result["lame_strings"] = lame_hits
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
