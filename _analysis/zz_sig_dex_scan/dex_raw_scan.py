# -*- coding: utf-8 -*-
"""纯字节扫描 dex 字符串池（不依赖 androguard），找 deviceId 相关常量。"""
import os, sys, re
sys.stdout.reconfigure(encoding='utf-8')
DEX_DIR = r'F:\apk逆向,测试\转转\dex'
pats = [b'deviceid', b'deviceId', b'device_id', b'deviceID', b'DEVICEID',
        b'devid', b'devId', b'dev-id', b'DEV_ID', b'dev_id',
        b'x-device', b'device-no', b'device_no', b'DeviceId',
        b'ZHUANZHUAN_UNIQUE_ID', b'INCOGNITO_DEVICE_ID',
        b'AddHeadersInterceptor', b'addDeviceId', b'deviceId']
def dex_strings(path):
    with open(path, 'rb') as f:
        data = f.read()
    # 提取 MUTF-8 字符串：长度前缀 + ascii/utf8 内容
    out = []
    # 简单方式：直接搜索模式字节（const-string 常量在 dex 中以 MUTF-8 存储）
    return data

for fn in sorted(os.listdir(DEX_DIR)):
    if not fn.endswith('.dex'):
        continue
    p = os.path.join(DEX_DIR, fn)
    data = dex_strings(p)
    hits = []
    for pat in pats:
        # MUTF-8 存储：长度 + 字节，搜索原始字节即可（ascii 模式字节不变）
        idx = 0
        while True:
            i = data.find(pat, idx)
            if i < 0:
                break
            # 读取周围上下文（向前找长度字节：前 1-4 字节为变长长度）
            start = max(0, i-8)
            end = min(len(data), i+len(pat)+64)
            ctx = data[start:end]
            hits.append((pat.decode(), i, ctx))
            idx = i + 1
            if len(hits) > 6:
                break
    if hits:
        print(f'=== {fn}: {len(hits)} hits')
        for h in hits[:6]:
            pat, off, ctx = h
            printable = ''.join(chr(b) if 32 <= b < 127 else '.' for b in ctx)
            print(f'  [{pat}] @{off}: ...{printable}...')