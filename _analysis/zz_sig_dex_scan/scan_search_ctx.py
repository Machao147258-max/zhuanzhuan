# -*- coding: utf-8 -*-
"""class10.dex 中 /zz/transfer/search 上下文 + 周边字符串（找完整接口与参数）。"""
import os, sys
sys.stdout.reconfigure(encoding='utf-8')
DEX_DIR = r'F:\apk逆向,测试\转转\dex'
with open(os.path.join(DEX_DIR, 'classes10.dex'), 'rb') as f:
    data = f.read()
for pat in [b'/zz/transfer/search', b'transfer/search']:
    i = 0
    while True:
        i = data.find(pat, i)
        if i < 0:
            break
        print(f'--- {pat.decode()} @{i} ---')
        print(data[max(0, i-30):i+160])
        i += 1
# 同 dex 中 search 相关参数常量
print('=== nearby search params ===')
for pat in [b'keyword', b'pagesize', b'usePgParam', b'requestmark', b'sessionStr', b'search_9_0_0', b'searchAccurateFilterAB', b'recModelAB', b'changeIntention', b'b2cInfoCardAB', b'searchStandardPropertiesAB', b'searchExpAB', b'wantTypeIds', b'from']:
    cnt = data.count(pat)
    print(f'  {pat.decode()}: {cnt}')