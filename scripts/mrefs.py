# -*- coding: utf-8 -*-
"""修正偏移：method_ids@88/92, field_ids@80/84。
全 dex 扫：所有方法引用（含 invoke/getSign 定义）与字段引用，按 class 列出调用方"""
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

TGT = 'Lcom/zhuanzhuan/sign/SignUtil;'
for path in sorted(glob.glob(r'F:\apk逆向,测试\转转\_analysis\dex_all\classes*.dex')):
    d = open(path, 'rb').read()
    if d[:4] != b'dex\n':
        continue
    ss, so = struct.unpack_from('<II', d, 56)
    ts, to = struct.unpack_from('<II', d, 64)
    fids_size, fids_off = struct.unpack_from('<II', d, 80)
    mids_size, mids_off = struct.unpack_from('<II', d, 88)
    strs = [rs(d, struct.unpack_from('<I', d, so + i * 4)[0]) for i in range(ss)]
    types = [strs[struct.unpack_from('<I', d, to + i * 4)[0]] for i in range(ts)]
    mrefs = []   # (class_idx, name) — 本 dex 所有指向 SignUtil 的方法引用
    for i in range(mids_size):
        off = mids_off + i * 8
        ci = struct.unpack_from('<H', d, off)[0]
        ni = struct.unpack_from('<I', d, off + 4)[0]
        if types[ci] == TGT:
            mrefs.append((i, strs[ni]))
    frefs = []
    for i in range(fids_size):
        off = fids_off + i * 8
        ci = struct.unpack_from('<H', d, off)[0]
        ni = struct.unpack_from('<I', d, off + 4)[0]
        if types[ci] == TGT:
            frefs.append((i, strs[ni]))
    if mrefs or frefs:
        print('==', os.path.basename(path))
        for i, n in sorted(frefs):
            print('   field-ref[%d]:  %s' % (i, n))
        for i, n in sorted(mrefs):
            print('   method-ref[%d]: %s' % (i, n))