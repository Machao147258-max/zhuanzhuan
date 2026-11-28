#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读取 report 目录所有 md 文件（自动检测编码）并输出到 stdout(UTF-8)"""
import os, sys

base = r"F:\apk逆向,测试\转转\report"
out = []
for fn in sorted(os.listdir(base)):
    if not fn.endswith('.md'):
        continue
    p = os.path.join(base, fn)
    raw = open(p, 'rb').read()
    txt = None
    for enc in ('utf-8', 'gbk', 'gb18030'):
        try:
            txt = raw.decode(enc)
            break
        except Exception:
            continue
    out.append("=" * 70)
    out.append("FILE: " + fn)
    out.append(txt if txt else raw[:500])
    out.append("")

sys.stdout.buffer.write("\n".join(out).encode('utf-8'))
