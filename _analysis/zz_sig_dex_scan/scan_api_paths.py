# -*- coding: utf-8 -*-
"""扫描 dex 高价值业务接口路径: 用户信息/订单/钱包/发布/私信等。"""
import os, sys
sys.stdout.reconfigure(encoding='utf-8')
DEX_DIR = r'F:\apk逆向,测试\转转\dex'
pats = [
    b'/zz/transfer/', b'/api/', b'/v2/', b'/v3/', b'/v4/',
    b'user', b'order', b'wallet', b'message', b'chat', b'login',
    b'profile', b'detail', b'publish', b'sell', b'buy', b'favorite',
    b'address', b'pay', b'balance', b'credit', b'idcard', b'bankcard',
]
def scan(fn):
    with open(os.path.join(DEX_DIR, fn), 'rb') as f:
        data = f.read()
    hits = {}
    for pat in pats:
        if data.count(pat) > 0:
            hits[pat] = data.count(pat)
    return hits
for fn in sorted(os.listdir(DEX_DIR)):
    if not fn.endswith('.dex'):
        continue
    h = scan(fn)
    if h:
        print(fn, ':', h)