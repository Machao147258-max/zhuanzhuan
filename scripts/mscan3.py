# -*- coding: utf-8 -*-
"""列出 classes10.dex 中所有含 SignUtil / sign/ 的 type 与 method 完整条目"""
import struct

d = open(r'F:\apk逆向,测试\转转\_analysis\dex_all\classes10.dex', 'rb').read()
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
types = [strings[struct.unpack_from('<I', d, type_off + i * 4)[0]] for i in range(type_size)]

print('--- types containing sign/ or Sign ---')
for t in types:
    if 'sign/' in t or 'SignUtil' in t:
        print('  ', t)

print('--- methods where class or method name match ---')
for i in range(method_size):
    off = method_off + i * 8
    cls_idx = struct.unpack_from('<H', d, off)[0]
    name_idx = struct.unpack_from('<I', d, off + 4)[0]
    cls, name = types[cls_idx], strings[name_idx]
    if 'sign/' in cls or 'SignUtil' in cls or ('sign' in name.lower() and 'sign' in cls.lower()):
        print('  [%d] %s -> %s' % (i, cls, name))