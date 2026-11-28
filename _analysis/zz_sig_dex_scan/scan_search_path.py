# -*- coding: utf-8 -*-
"""扫描 dex 中的 search 接口路径常量 + id58 cookie 名确认。"""
import os, sys
sys.stdout.reconfigure(encoding='utf-8')
DEX_DIR = r'F:\apk逆向,测试\转转\dex'
pats = [b'/zz/', b'search', b'transfer/search', b'recommend', b'zzReqT', b'zzReqSign', b'zzReqAllParam', b'id58', b'zauth', b'zzht']
for fn in sorted(os.listdir(DEX_DIR)):
    if not fn.endswith('.dex'):
        continue
    p = os.path.join(DEX_DIR, fn)
    with open(p, 'rb') as f:
        data = f.read()
    for pat in [b'/zz/transfer/search', b'/zz/search', b'/api/search', b'search/v', b'zzReqAllParam', b'zzReqSign', b'zzReqT', b'"id58"', b'id58']:
        cnt = data.count(pat)
        if cnt:
            print(f'{fn}: {pat.decode()} x{cnt}')
print('--- idx ctx ---')
with open(os.path.join(DEX_DIR, 'classes6.dex'), 'rb') as f:
    data = f.read()
for pat in [b'zzReqAllParam', b'zzReqSign', b'zzReqT', b'zzht']:
    i = data.find(pat)
    if i >= 0:
        print(pat.decode(), 'ctx:', data[max(0,i-40):i+60])