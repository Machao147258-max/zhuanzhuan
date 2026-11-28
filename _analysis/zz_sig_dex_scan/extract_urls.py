# -*- coding: utf-8 -*-
"""提取 dex 中的 /zz/transfer/ 完整路径常量 + 常见高价值接口。"""
import os, sys, re
sys.stdout.reconfigure(encoding='utf-8')
DEX_DIR = r'F:\apk逆向,测试\转转\dex'
url_re = re.compile(rb'https?://[a-zA-Z0-9\.\-/_:]{8,160}')
paths = set()
for fn in sorted(os.listdir(DEX_DIR)):
    if not fn.endswith('.dex'):
        continue
    with open(os.path.join(DEX_DIR, fn), 'rb') as f:
        data = f.read()
    for m in url_re.finditer(data):
        s = m.group().decode('utf-8', 'replace')
        if 'zhuanzhuan.com' in s or '/zz/' in s or 'transfer' in s.lower():
            paths.add((fn, s))
for fn, s in sorted(paths):
    print(f'{fn}: {s}')