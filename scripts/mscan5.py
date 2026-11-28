# -*- coding: utf-8 -*-
"""全 dex：找 1) 定义 getSign* 方法的类；2) 字段名含 SIGN_KEY/SING_KEY 的定义"""
import glob, struct, os

def read_string(d, off):
    l = 0; s = 0; p = off
    while True:
        b = d[p]; p += 1
        l |= (b & 0x7f) << s
        if not (b & 0x80):
            break
        s += 7
    u = p
    while d[u] != 0:
        u += 1
    return d[p:u].decode('utf-8', errors='replace')

for path in sorted(glob.glob(r'F:\apk逆向,测试\转转\_analysis\dex_all\classes*.dex')):
    d = open(path, 'rb').read()
    if d[:4] != b'dex\n':
        continue
    string_size, string_off = struct.unpack_from('<II', d, 56)
    type_size, type_off = struct.unpack_from('<II', d, 64)
    field_size, field_off = struct.unpack_from('<II', d, 88)
    method_size, method_off = struct.unpack_from('<II', d, 80)
    strings = [read_string(d, struct.unpack_from('<I', d, string_off + i * 4)[0]) for i in range(string_size)]
    types = [strings[struct.unpack_from('<I', d, type_off + i * 4)[0]] for i in range(type_size)]
    got = set()
    for i in range(method_size):
        off = method_off + i * 8
        cls_idx = struct.unpack_from('<H', d, off)[0]
        name_idx = struct.unpack_from('<I', d, off + 4)[0]
        cls, name = types[cls_idx], strings[name_idx]
        if 'getsign' in name.lower() or 'sign' == name.lower():
            got.add((cls, name))
    fld = set()
    for i in range(field_size):
        off = field_off + i * 8
        cls_idx = struct.unpack_from('<H', d, off)[0]
        name_idx = struct.unpack_from('<I', d, off + 4)[0]
        cls, name = types[cls_idx], strings[name_idx]
        if 'SING_KEY' in name or 'SIGN_KEY' in name or 'SIGN_RESPONSE' in name:
            fld.add((cls, name))
    if got or fld:
        print('==', os.path.basename(path))
        for c, n in sorted(got):
            print('   method-def:', c, '->', n)
        for c, n in sorted(fld):
            print('   field-def :', c, '->', n)