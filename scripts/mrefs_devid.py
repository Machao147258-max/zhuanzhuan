# -*- coding: utf-8 -*-
"""全 dex：getDeviceId 方法定义（含容错）"""
import glob, struct, os, traceback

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
    try:
        d = open(path, 'rb').read()
        if d[:4] != b'dex\n':
            continue
        ss, so = struct.unpack_from('<II', d, 56)
        ts, to = struct.unpack_from('<II', d, 64)
        ms, mo = struct.unpack_from('<II', d, 88)
        strs = [rs(d, struct.unpack_from('<I', d, so + i * 4)[0]) for i in range(ss)]
        types = [strs[struct.unpack_from('<I', d, to + i * 4)[0]] for i in range(ts)]
        for i in range(ms):
            cls, proto, name = struct.unpack_from('<III', d, mo + i * 8)
            if strs[name] == 'getDeviceId':
                print(os.path.basename(path), '|', types[cls], '|', types[proto])
    except Exception as e:
        print(os.path.basename(path), 'ERR', e)