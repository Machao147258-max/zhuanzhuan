# -*- coding: utf-8 -*-
"""轻量 dex method_ids 扫描：找出引用指定类的所有方法签名（类名.方法名 + 所在 dex）"""
import glob, struct, os

TARGET = b'Lcom/zhuanzhuan/sign/SignUtil;'

def scan(path):
    d = open(path, 'rb').read()
    if d[:8] != b'dex\n035\x00' and d[:8] != b'dex\n037\x00':
        return None
    # header: string_ids_size@56, string_ids_off@60, type_ids_size@64, type_ids_off@68,
    #         proto_ids_size@72, proto_ids_off@76, method_ids_size@80, method_ids_off@84,
    #         class_defs_size@96, class_defs_off@100, data_size@108, data_off@112
    string_size, string_off = struct.unpack_from('<II', d, 56)
    type_size, type_off = struct.unpack_from('<II', d, 64)
    method_size, method_off = struct.unpack_from('<II', d, 80)

    # 字符串表（UTF-16LE, MUTF-8）
    strings = []
    for i in range(string_size):
        off = struct.unpack_from('<I', d, string_off + i * 4)[0]
        u = off
        while d[u] != 0:
            u += 1
        # MUTF-8 解码（简化：直接 ASCII/UTF-8，中文跳过）
        s = d[off:u].decode('utf-8', errors='replace')
        strings.append(s)

    # type_ids -> string_idx
    types = []
    for i in range(type_size):
        idx = struct.unpack_from('<I', d, type_off + i * 4)[0]
        types.append(strings[idx])

    hits = []
    for i in range(method_size):
        off = method_off + i * 8
        cls_idx, proto_idx, name_idx = struct.unpack_from('<HHI', d, off)
        cls = types[cls_idx]
        if cls == TARGET:
            hits.append((i, cls, strings[name_idx]))
    return hits

files = sorted(glob.glob(r'F:\apk逆向,测试\转转\_analysis\dex_all\*.dex'))
for f in files:
    hits = scan(f)
    if hits:
        print(os.path.basename(f), len(hits))
        for i, cls, name in hits:
            print('   ', cls, '->', name)
    else:
        print(os.path.basename(f), '0')