# -*- coding: utf-8 -*-
"""定位 SignInterceptor / SignResponseInterceptor / i-p0 / i-f 定义 dex"""
import glob, struct, os

def rs(d, off):
    p = off
    while True:
        b = d[p]; p += 1
        if not (b & 0x80):
            break
    u = p
    while d[u] != 0:
        u += 1
    return d[p:u].decode('utf-8', 'replace')

TARGETS = {
    'Lcom/wuba/zhuanzhuan/framework/network/interceptor/SignInterceptor;': 'SignInterceptor',
    'Lcom/wuba/zhuanzhuan/framework/network/interceptor/SignResponseInterceptor;': 'SignResponseInterceptor',
    'Li/p0/d/y1/w;': 'w(deviceId)',
    'Li/f/a/a/a;': 'p1',
    'Lcom/wuba/zhuanzhuan/framework/network/interceptor/HttpHeaderInterceptor;': 'HttpHeaderInterceptor',
}
for path in sorted(glob.glob(r'F:\apk逆向,测试\转转\_analysis\dex_all\classes*.dex')):
    d = open(path, 'rb').read()
    if d[:4] != b'dex\n':
        continue
    ss, so = struct.unpack_from('<II', d, 56)
    ts, to = struct.unpack_from('<II', d, 64)
    cs, co = struct.unpack_from('<II', d, 96)
    strs = [rs(d, struct.unpack_from('<I', d, so + i * 4)[0]) for i in range(ss)]
    types = [strs[struct.unpack_from('<I', d, to + i * 4)[0]] for i in range(ts)]
    hit = []
    for c in range(cs):
        ci = struct.unpack_from('<I', d, co + c * 32)[0]
        if types[ci] in TARGETS:
            hit.append(TARGETS[types[ci]])
    if hit:
        print(os.path.basename(path), 'DEFINES:', ', '.join(sorted(set(hit))))