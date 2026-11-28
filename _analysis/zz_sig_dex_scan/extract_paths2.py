# -*- coding: utf-8 -*-
"""提取 /zz/transfer/、/zz/v2/、/zzx/ 等后的接口名子串（含拼接常量）。"""
import os, sys, re
sys.stdout.reconfigure(encoding='utf-8')
DEX_DIR = r'F:\apk逆向,测试\转转\dex'
# 提取形如 "zz/transfer/xxx" 或 "zz/v2/xxx" 或 "zzx/transfer/xxx" 的可打印串
pat = re.compile(rb'(?<=[=/])[a-zA-Z0-9/]{3,80}')
seen = set()
for fn in sorted(os.listdir(DEX_DIR)):
    if not fn.endswith('.dex'):
        continue
    with open(os.path.join(DEX_DIR, fn), 'rb') as f:
        data = f.read()
    for m in re.finditer(rb'(zz/transfer/[a-zA-Z0-9_/\.]+|zz/v2/[a-zA-Z0-9_/\.]+|zzx/transfer/[a-zA-Z0-9_/\.]+|zzopen/[a-zA-Z0-9_/\.]+|api/[a-zA-Z0-9_/\.]+)', data):
        s = m.group().decode('utf-8', 'replace')
        if s not in seen:
            seen.add(s)
            print(f'{fn}: {s}')