# -*- coding: utf-8 -*-
"""反查 dex: 哪个 method 引用了指定字符串（Retrofit path 注解）"""
import struct

dexpath = r'F:\apk逆向,测试\转转\dex\classes8.dex'
d = open(dexpath, 'rb').read()

string_ids_size, string_ids_off = struct.unpack_from('<II', d, 0x38)
type_ids_size, type_ids_off = struct.unpack_from('<II', d, 0x40)
method_ids_size, method_ids_off = struct.unpack_from('<II', d, 0x58)
class_defs_size, class_defs_off = struct.unpack_from('<II', d, 0x60)


def uleb128(p):
    r = 0
    shift = 0
    while True:
        b = d[p]
        p += 1
        r |= (b & 0x7f) << shift
        if not (b & 0x80):
            break
        shift += 7
    return r, p


strs = []
for i in range(string_ids_size):
    off = struct.unpack_from('<I', d, string_ids_off + 4 * i)[0]
    p = off
    l, p = uleb128(p)
    end = d.index(b'\x00', p)
    strs.append(d[p:end].decode('utf-8', 'replace'))

TARGET = '/zz/transfer/search'
target_idx = None
for i, s in enumerate(strs):
    if s == TARGET:
        target_idx = i
        break
print('target string idx =', target_idx)
if target_idx is None:
    raise SystemExit('not found')

types = []
for i in range(type_ids_size):
    desc_idx = struct.unpack_from('<I', d, type_ids_off + 4 * i)[0]
    types.append(strs[desc_idx] if desc_idx < len(strs) else '?')

methods = []
for i in range(method_ids_size):
    c, p, n = struct.unpack_from('<HHI', d, method_ids_off + 12 * i)
    methods.append((c, p, n))


def scan_code(code_off, class_name, method_name):
    regs_size, p = uleb128(code_off)
    ins_size, p = uleb128(p)
    outs_size, p = uleb128(p)
    tries_size, p = uleb128(p)
    debug_off, p = uleb128(p)
    insns_size = struct.unpack_from('<I', d, p)[0]
    p += 4
    insns = d[p:p + insns_size * 2]
    # 扫 const-string (0x1a) / const-string/jumbo (0x1b)
    for off in range(0, len(insns) - 2, 2):
        op = insns[off]
        if op == 0x1a:
            v = insns[off + 1]
            idx = struct.unpack_from('<H', insns, off + 2)[0]
            if idx == target_idx:
                print('  const-string %s.%s -> "%s"' % (class_name, method_name, TARGET))
        elif op == 0x1b:
            idx = struct.unpack_from('<I', insns, off + 2)[0]
            if idx == target_idx:
                print('  const-string/jumbo %s.%s -> "%s"' % (class_name, method_name, TARGET))


print('=== 引用 "%s" 的方法 ===' % TARGET)
found = 0
for cd in range(class_defs_size):
    off = class_defs_off + 32 * cd
    class_idx, access, super_idx, interfaces_off, source_idx, annotations_off, class_data_off, static_values_off = \
        struct.unpack_from('<IIIIIIII', d, off)
    if class_data_off == 0:
        continue
    class_name = types[class_idx] if class_idx < len(types) else '?'
    p = class_data_off
    sf, p = uleb128(p)
    si, p = uleb128(p)
    dm, p = uleb128(p)
    vm, p = uleb128(p)
    for _ in range(sf):
        _, p = uleb128(p)
        _, p = uleb128(p)
    for _ in range(si):
        _, p = uleb128(p)
        _, p = uleb128(p)
    for _ in range(dm + vm):
        mi, p = uleb128(p)
        _, p = uleb128(p)
        code_off, p = uleb128(p)
        if code_off:
            c, pt, n = methods[mi]
            mname = strs[n] if n < len(strs) else '?'
            scan_code(code_off, class_name, mname)
            found += 1
print('scanned methods:', found)