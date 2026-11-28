# -*- coding: utf-8 -*-
"""从 dex 提取类 i/r0/q0/g/e 的定义（字段/方法/常量 字符串）"""
import struct

dexpath = r'F:\apk逆向,测试\转转\dex\classes10.dex'
d = open(dexpath, 'rb').read()

string_ids_size, string_ids_off = struct.unpack_from('<II', d, 0x38)
type_ids_size, type_ids_off = struct.unpack_from('<II', d, 0x40)
method_ids_size, method_ids_off = struct.unpack_from('<II', d, 0x58)
class_defs_size, class_defs_off = struct.unpack_from('<II', d, 0x60)
field_ids_size, field_ids_off = struct.unpack_from('<II', d, 0x50)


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

types = []
for i in range(type_ids_size):
    desc_idx = struct.unpack_from('<I', d, type_ids_off + 4 * i)[0]
    types.append(strs[desc_idx] if desc_idx < len(strs) else '?')

TARGET = 'Li/r0/q0/g/e;'
tid = None
for i, t in enumerate(types):
    if t == TARGET:
        tid = i
        break
print('type idx =', tid)
if tid is None:
    raise SystemExit('not found in classes10')

# 找 class_def 指向该 type
fields = []
for i in range(field_ids_size):
    c, t, n = struct.unpack_from('<HHI', d, field_ids_off + 8 * i)
    fields.append((c, t, n))

methods = []
for i in range(method_ids_size):
    c, p, n = struct.unpack_from('<HHI', d, method_ids_off + 12 * i)
    methods.append((c, p, n))


def scan_code(code_off, label):
    regs_size, p = uleb128(code_off)
    ins_size, p = uleb128(p)
    outs_size, p = uleb128(p)
    tries_size, p = uleb128(p)
    debug_off, p = uleb128(p)
    insns_size = struct.unpack_from('<I', d, p)[0]
    p += 4
    insns = d[p:p + insns_size * 2]
    out = []
    for off in range(0, len(insns) - 2, 2):
        if insns[off] == 0x1a:
            idx = struct.unpack_from('<H', insns, off + 2)[0]
            if idx < len(strs) and 0 < len(strs[idx]) < 100:
                out.append(strs[idx])
        elif insns[off] == 0x1b:
            idx = struct.unpack_from('<I', insns, off + 2)[0]
            if idx < len(strs) and 0 < len(strs[idx]) < 100:
                out.append(strs[idx])
    return out


for cd in range(class_defs_size):
    off = class_defs_off + 32 * cd
    class_idx, access, super_idx, interfaces_off, source_idx, annotations_off, class_data_off, static_values_off = \
        struct.unpack_from('<IIIIIIII', d, off)
    if class_idx != tid:
        continue
    print('=== class_def found: %s ===' % types[class_idx])
    print('super =', types[super_idx] if super_idx < len(types) else '?')
    if class_data_off == 0:
        continue
    p = class_data_off
    sf, p = uleb128(p)
    si, p = uleb128(p)
    dm, p = uleb128(p)
    vm, p = uleb128(p)
    print('static_fields=%d instance_fields=%d direct_methods=%d virtual_methods=%d'
          % (sf, si, dm, vm))
    print()
    print('--- fields ---')
    for _ in range(sf + si):
        fi, p = uleb128(p)
        _, p = uleb128(p)
        c, t, n = fields[fi]
        print('  %s %s' % (types[t] if t < len(types) else '?', strs[n] if n < len(strs) else '?'))
    print()
    print('--- methods (const-string 体) ---')
    for _ in range(dm + vm):
        mi, p = uleb128(p)
        _, p = uleb128(p)
        code_off, p = uleb128(p)
        c, pt, n = methods[mi]
        print('  %s.%s(): %d insn' % (types[c] if c < len(types) else '?', strs[n] if n < len(strs) else '?', 0))
        if code_off:
            for s in scan_code(code_off, 'x'):
                print('      str: %r' % s)