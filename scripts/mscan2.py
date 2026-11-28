# -*- coding: utf-8 -*-
"""宽松扫描：string_ids/type_ids/method_ids 中含 SignUtil 或 sign. 的条目"""
import glob, struct, os, re

def scan(path):
    d = open(path, 'rb').read()
    if d[:4] != b'dex\n':
        return []
    string_size, string_off = struct.unpack_from('<II', d, 56)
    type_size, type_off = struct.unpack_from('<II', d, 64)
    method_size, method_off = struct.unpack_from('<II', d, 80)
    strings = []
    for i in range(string_size):
        off = struct.unpack_from('<I', d, string_off + i * 4)[0]
        u = off
        while d[u] != 0:
            u += 1
        strings.append(d[off:u].decode('utf-8', errors='replace'))
    types = []
    for i in range(type_size):
        idx = struct.unpack_from('<I', d, type_off + i * 4)[0]
        types.append(strings[idx])
    out = {'str': [], 'type': [], 'method': []}
    for s in strings:
        if 'SignUtil' in s or 'sign/Sign' in s or 'sign/SignUtil' in s:
            out['str'].append(s)
    for t in types:
        if 'sign/Sign' in t or 'SignUtil' in t:
            out['type'].append(t)
    for i in range(method_size):
        off = method_off + i * 8
        cls_idx, proto_idx, name_idx = struct.unpack_from('<HHI', d, off)
        cls, name = types[cls_idx], strings[name_idx]
        if 'SignUtil' in cls or (('sign' in cls.lower()) and ('getSign' in name or 'sign' in name.lower())):
            out['method'].append((cls, name))
    return out

files = sorted(glob.glob(r'F:\apk逆向,测试\转转\_analysis\dex_all\*.dex'))
for f in files:
    r = scan(f)
    if any(r.values()):
        print('==', os.path.basename(f))
        if r['str']:
            print('  strings:', sorted(set(r['str']))[:10])
        if r['type']:
            print('  types:', sorted(set(r['type']))[:10])
        for cls, name in r['method'][:15]:
            print('  method:', cls, '->', name)