# -*- coding: utf-8 -*-
"""精确提取真实 API endpoint: zz/transfer/zzx/zzopen/zz/ 前缀的小写路径常量。"""
import os, sys, re
sys.stdout.reconfigure(encoding='utf-8')
DEX_DIR = r'F:\apk逆向,测试\转转\dex'
# 接口路径特征: 全部小写 + 数字, 长度>=8, 含 / 但排除包名(包名通常首字母或含大写/驼峰)
pat = re.compile(rb'(?<![a-zA-Z0-9])((?:zzx|zzopen|zz|api|v2|v3|guang)/[a-z0-9_/\.]{4,60})')
seen = set()
for fn in sorted(os.listdir(DEX_DIR)):
    if not fn.endswith('.dex'):
        continue
    with open(os.path.join(DEX_DIR, fn), 'rb') as f:
        data = f.read()
    for m in pat.finditer(data):
        s = m.group(1).decode('utf-8', 'replace')
        if any(c.isupper() for c in s):
            continue
        # 过滤明显是包名/类名: 包含 . 的视为类引用
        if '.' in s and not s.endswith(('.json', '.html', '.do', '.jsp', '.png', '.apk')):
            continue
        if s not in seen:
            seen.add(s)
            print(f'{fn}: {s}')