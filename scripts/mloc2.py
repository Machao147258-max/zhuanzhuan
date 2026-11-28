# -*- coding: utf-8 -*-
"""class_defs 定位 Li/p0/d/y1/w; 与 Li/f/a/a/a; 的定义 dex"""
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

for path in sorted(glob.glob(r'F:\apk逆向,测试\转转\_analysis\dex_all\classes*.dex')):
    d = open(path, 'rb').read()
    if d[:4] != b'dex\n':
        continue
    ss, so = struct.unpack_from('<II', d, 56)
    ts, to = struct.unpack_from('<II', d, 64)
    cs, co = struct.unpack_from('<II', d, 96)
    strs = [rs(d, struct.unpack_from('<I', d, so + i * 4)[0]) for i in range(ss)]
    types = [strs[struct.unpack_from('<I', d, to + i * 4)[0]] for i in range(ts)]
    for c in range(cs):
        ci = struct.unpack_from('<I', d, co + c * 32)[0]
        if types[ci] in ('Li/p0/d/y1/w;', 'Li/f/a/a/a;', 'Li/p0/d/y1/b0;', 'Lcom/zhuanzhuan/sign/SignUtil;'):
            print(os.path.basename(path), 'DEFINES', types[ci])