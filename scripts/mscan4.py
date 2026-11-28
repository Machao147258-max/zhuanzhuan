# -*- coding: utf-8 -*-
"""修正版字符串解析 + SignUtil 定义/引用扫描"""
import struct

d = open(r'F:\apk逆向,测试\转转\_analysis\dex_all\classes10.dex', 'rb').read()
string_size, string_off = struct.unpack_from('<II', d, 56)
type_size, type_off = struct.unpack_from('<II', d, 64)
method_size, method_off = struct.unpack_from('<II', d, 80)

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

strings = [read_string(d, struct.unpack_from('<I', d, string_off + i * 4)[0]) for i in range(string_size)]
types = [strings[struct.unpack_from('<I', d, type_off + i * 4)[0]] for i in range(type_size)]

print('--- strings containing SignUtil ---')
for s in strings:
    if 'SignUtil' in s:
        print('   ', repr(s))

print('--- SignUtil 类定义的方法 ---')
for i in range(method_size):
    off = method_off + i * 8
    cls_idx = struct.unpack_from('<H', d, off)[0]
    proto_idx = struct.unpack_from('<H', d, off + 2)[0]
    name_idx = struct.unpack_from('<I', d, off + 4)[0]
    cls, name = types[cls_idx], strings[name_idx]
    if cls == 'Lcom/zhuanzhuan/sign/SignUtil;':
        print('   [%d] %s -> %s' % (i, cls, name))

print('--- 引用 SignUtil 类型的其它 method（调用/字段访问候选） ---')
for i in range(method_size):
    off = method_off + i * 8
    cls_idx = struct.unpack_from('<H', d, off)[0]
    name_idx = struct.unpack_from('<I', d, off + 4)[0]
    cls, name = types[cls_idx], strings[name_idx]
    if cls != 'Lcom/zhuanzhuan/sign/SignUtil;' and 'sign/Sign' in cls:
        print('   [%d] %s -> %s' % (i, cls, name))