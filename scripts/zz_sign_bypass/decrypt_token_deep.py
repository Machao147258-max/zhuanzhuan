# -*- coding: utf-8 -*-
"""解密 zzopen/token 返回串 + 深挖用户接口路径。"""
import base64, json, sys, time, uuid
from urllib.parse import quote_plus, urlencode
import requests, urllib3
urllib3.disable_warnings()

tok = "zcvPxsXHns3HxcjNzZvFyJzPz8XInMvOxZnKycjFmZuamcWex5s="
raw = base64.b64decode(tok)
print("token raw bytes:", raw)
print("token raw hex  :", raw.hex())
# 常见 XOR 探测: 与 deviceId 或固定 key
dev = b"C8EF9D3388394ACE8A48C973A8D51BD4"
data = raw
n = len(data)
stream = bytes(data[(2*i) % n] ^ dev[(2*i+1) % 32] for i in range(n))
print("xor-with-devId:", stream)
for key in [b"smiletozz", b"zztk", b"zz", b"jiami", b"token"]:
    m = len(key)
    out = bytes(data[i] ^ key[i % m] for i in range(n))
    if all(32 <= b < 127 for b in out):
        print(f"xor-with-{key}:", out)
# AES? 长度 40 bytes -> 非 AES 块
print("len:", len(data))

# 深挖用户接口: 在 dex 找 usercenter/profile/mine 相关完整路径
import os, re
DEX_DIR = r'F:\apk逆向,测试\转转\dex'
pat = re.compile(rb'(?<![a-zA-Z0-9])((?:zzx|zzopen|zz|api)/[a-z0-9_/\.]{4,60})')
seen = set()
for fn in sorted(os.listdir(DEX_DIR)):
    if not fn.endswith('.dex'):
        continue
    with open(os.path.join(DEX_DIR, fn), 'rb') as f:
        data = f.read()
    for m in pat.finditer(data):
        s = m.group(1).decode('utf-8', 'replace')
        if any(c.isupper() for c in s): continue
        if '.' in s and not s.endswith(('.json','.html','.do','.jsp','.png','.apk')): continue
        if s in seen: continue
        if any(k in s.lower() for k in ['user','profile','mine','order','sell','buy','info','account','msg','im_','chat','favorite','collect','address','record']):
            seen.add(s)
            print(f'{fn}: {s}')