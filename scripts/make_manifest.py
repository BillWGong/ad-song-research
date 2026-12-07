# -*- coding: utf-8 -*-
"""Generate manifest.json for the public research repository.

Hashes every tracked text/data file, records tool versions, and lists external
sources that are referenced but intentionally NOT redistributed.
Run from the repository root: python3 scripts/make_manifest.py
"""
import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXCLUDE_DIRS = {'.git', '__pycache__', 'data_external'}
EXCLUDE_FILES = {'manifest.json'}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def tool_version(cmd):
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
        text = (out.stdout or out.stderr).strip().splitlines()
        return text[0] if text else None
    except Exception:
        return None


def main():
    files = []
    for p in sorted(ROOT.rglob('*')):
        if not p.is_file():
            continue
        if any(part in EXCLUDE_DIRS for part in p.relative_to(ROOT).parts):
            continue
        if p.name in EXCLUDE_FILES:
            continue
        files.append({
            'path': str(p.relative_to(ROOT)),
            'bytes': p.stat().st_size,
            'sha256': sha256(p),
        })

    manifest = {
        'project': 'ad-song-research',
        'report_title': '《广告の小曲》音源取证、音色库鉴定与渲染管线研究报告',
        'version': 'v1.0',
        'date': '2026-12-06',
        'researcher': 'BillWGong (lost media Chinese wiki user billwgong)',
        'repository_files': files,
        'repository_file_count': len(files),
        'external_sources_not_redistributed': {
            'target_audio': {
                'url': 'https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/static/audio_material.mp3',
                'bytes': 289965,
                'md5': 'c6289c44f81267ac6a5b0b99053c61ed',
                'sha256': '44c139d9ccd6096ce729ebee8109d57d40c00aef5beea6fe62796ad12008177e',
                'license': 'platform asset; redistribution permission not established',
            },
            'eawpats_sf2': {
                'repository': 'https://github.com/jami223/eawpats',
                'commit': '57ce08a2a0d6e308b3be57c2ebcdbe1c3fb45db8',
                'bytes': 34300668,
                'sha256': 'dc11abae7f39240c7b25f67549e9c2fc424f6106ed0358cf80a9d4c628d9b3b3',
                'md5': '3d0c3171dbeea09d7362b4e59b5dfcc8',
                'license': 'no LICENSE in repository; not redistributed',
            },
            'eawpats_zip': {
                'bytes': 32032699,
                'sha256': '19087fa4a40e25ec39a09cffcc9f775fc22d88bc971a7a9831e075cdae2ee1e3',
                'license': 'fameware / non-commercial / credit required (copyrigh.txt)',
            },
            'netease_reupload': {
                'bytes': 761028,
                'sha256': '785ce8caf5111b543574c301d091ba5f79ea9b5faa2475fd9920a75a2501aeb2',
                'md5': 'f330deeb70dcef0af1095746ea4bfb64',
                'note': '44.1 kHz 320 kbps re-upload; NOT the original 48 kHz file',
                'license': 'user re-upload; not redistributed',
            },
        },
        'environment': {
            'python': sys.version.split()[0],
            'platform': platform.platform(),
            'tools': {
                'fluidsynth': tool_version(['fluidsynth', '--version']),
                'timidity': tool_version(['timidity', '--version']),
                'wildmidi': tool_version(['wildmidi', '--version']),
                'ffmpeg': tool_version(['ffmpeg', '-version']),
            },
        },
        'licenses': {
            'report_and_docs': 'CC BY 4.0',
            'scripts': 'MIT',
            'third_party': 'not redistributed; see sources.md',
        },
        'notes': [
            'data_external/ is deliberately excluded from hashing and from the public repository.',
            'Rendered WAV files are not redistributed; re-render with scripts/expB/render_matrix.py and scripts/expC/render_*.py.',
            'CDN Last-Modified 2022-08-08 is an object timestamp, not a creation or first-upload date.',
        ],
    }
    (ROOT / 'manifest.json').write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f"wrote manifest.json with {len(files)} files")


if __name__ == '__main__':
    main()