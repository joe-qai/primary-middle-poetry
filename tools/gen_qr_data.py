#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
墨韵 · 分享卡二维码位图生成

为 data.js 中全部篇目生成指向 ?id=<篇目id> 的二维码矩阵，
打包成 data/qr.js（id -> [边长, base64 位串]），供浏览器端离线绘制默认分享卡。

用法：
    python tools/gen_qr_data.py
依赖：pip install qrcode
"""
import base64
import json
import subprocess
from pathlib import Path

import qrcode
from qrcode.constants import ERROR_CORRECT_Q

ROOT = Path(__file__).resolve().parent.parent
SITE = 'https://joe-qai.github.io/primary-middle-poetry/?id='


def get_ids():
    """从 data.js 读取全部篇目 id（借 node 执行，避免手工解析）"""
    js = (
        "const fs=require('fs');const win={};"
        "new Function('window',fs.readFileSync('data.js','utf8'))(win);"
        "const d=win.POETRY_DATA;"
        "console.log(JSON.stringify([...d.poems,...d.highschool_poems,...d.modern_poems,"
        "...d.foreign_poems,...d.prose,...d.extras,...d.classics].map(x=>x.id)));"
    )
    out = subprocess.check_output(['node', '-e', js], cwd=ROOT, text=True)
    return json.loads(out)


def main():
    ids = get_ids()
    mat = {}
    for item_id in ids:
        qr = qrcode.QRCode(version=None, error_correction=ERROR_CORRECT_Q, box_size=1, border=0)
        qr.add_data(SITE + item_id)
        qr.make(fit=True)
        m = qr.get_matrix()
        n = len(m)
        bits = ''.join('1' if cell else '0' for row in m for cell in row)
        raw = bytes(int(bits[j:j + 8], 2) for j in range(0, len(bits), 8))
        mat[item_id] = [n, base64.b64encode(raw).decode()]
    out = ROOT / 'data' / 'qr.js'
    out.parent.mkdir(exist_ok=True)
    with open(out, 'w', encoding='utf-8') as f:
        f.write('/* 墨韵 · 各篇二维码位图（由 tools/gen_qr_data.py 生成，id -> [边长, base64位串]） */\n')
        f.write('window.POETRY_QR = ')
        json.dump(mat, f, ensure_ascii=False, separators=(',', ':'))
        f.write(';\n')
    print(f'wrote {out} entries={len(mat)} size={out.stat().st_size // 1024}KB')


if __name__ == '__main__':
    main()
