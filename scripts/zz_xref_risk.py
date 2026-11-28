# -*- coding: utf-8 -*-
"""xref: which class.method references risk strings in classes3/6/7.dex"""
import struct, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

JOBS = [
    (r'F:\apk逆向,测试\转转\dex\classes6.dex', ['检测到当前设备存在兼容性风险', '检测到当前设备存在安全风险', '兼容风险', '兼容性风险']),
    (r'F:\apk逆向,测试\转转\dex\classes3.dex', ['您的手机存在安全风险', '安全风险', '风险提示']),
    (r'F:\apk逆向,测试\转转\dex\classes7.dex', ['安全检测-模拟器', '安全检测', '模拟器']),
]

def uleb128(d, p):
    r = 0; shift = 0
    while True:
        b = d[p]; p += 1
        r |= (b & 0x7f) << shift
        if not (b & 0x80): break
        shift += 7
    return r, p

for dexpath, targets in JOBS:
    print('\n========', dexpath.split('\\')[-1], '========')
    d = open(dexpath, 'rb').read()
    string_ids_size, string_ids_off = struct.unpack_from('<II', d, 0x38)
    type_ids_size, type_ids_off = struct.unpack_from('<II', d, 0x40)
    method_ids_size, method_ids_off = struct.unpack_from('<II', d, 0x58)
    class_defs_size, class_defs_off = struct.unpack_from('<II', d, 0x60)

    strs = []
    for i in range(string_ids_size):
        off = struct.unpack_from('<I', d, string_ids_off + 4 * i)[0]
        p = off
        l, p = uleb128(d, p)
        end = d.index(b'\x00', p)
        try:
            strs.append(d[p:end].decode('utf-8'))
        except Exception:
            strs.append('')
    print('strings total:', len(strs))

    target_ids = {}
    for t in targets:
        ids = [i for i, s in enumerate(strs) if s == t]
        if ids:
            target_ids[t] = ids
            print('  target "%s" -> idx %s' % (t, ids))
    if not target_ids:
        print('  no target strings found in this dex')
        continue

    types = []
    for i in range(type_ids_size):
        desc_idx = struct.unpack_from('<I', d, type_ids_off + 4 * i)[0]
        types.append(strs[desc_idx] if desc_idx < len(strs) else '?')

    methods = []
    for i in range(method_ids_size):
        c, p, n = struct.unpack_from('<HHI', d, method_ids_off + 12 * i)
        methods.append((c, p, n))

    def scan_code(code_off, class_name, method_name):
        regs_size, p = uleb128(d, code_off)
        ins_size, p = uleb128(d, p)
        outs_size, p = uleb128(d, p)
        tries_size, p = uleb128(d, p)
        debug_off, p = uleb128(d, p)
        insns_size = struct.unpack_from('<I', d, p)[0]
        p += 4
        insns = d[p:p + insns_size * 2]
        for off in range(0, len(insns) - 4):
            op = insns[off]
            if op == 0x1a:
                idx = struct.unpack_from('<H', insns, off + 2)[0]
                for t, ids in target_ids.items():
                    if idx in ids:
                        print('  const-string %s.%s -> "%s"' % (class_name, method_name, t))
            elif op == 0x1b:
                idx = struct.unpack_from('<I', insns, off + 2)[0]
                for t, ids in target_ids.items():
                    if idx in ids:
                        print('  jumbo %s.%s -> "%s"' % (class_name, method_name, t))

    print('=== refs ===')
    found = 0
    for cd in range(class_defs_size):
        off = class_defs_off + 32 * cd
        class_idx, access, super_idx, interfaces_off, source_idx, annotations_off, class_data_off, static_values_off = \
            struct.unpack_from('<IIIIIIII', d, off)
        if class_data_off == 0:
            continue
        class_name = types[class_idx] if class_idx < len(types) else '?'
        p = class_data_off
        sf, p = uleb128(d, p); si, p = uleb128(d, p)
        dm, p = uleb128(d, p); vm, p = uleb128(d, p)
        for _ in range(sf): uleb128(d, p); uleb128(d, p)
        for _ in range(si): uleb128(d, p); uleb128(d, p)
        for _ in range(dm + vm):
            mi, p = uleb128(d, p)
            _, p = uleb128(d, p)
            code_off, p = uleb128(d, p)
            if code_off:
                c, pt, n = methods[mi]
                mname = strs[n] if n < len(strs) else '?'
                scan_code(code_off, class_name, mname)
                found += 1
    print('scanned methods:', found)