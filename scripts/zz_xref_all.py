# -*- coding: utf-8 -*-
"""xref lookup: which class.method references given strings, across multiple dex"""
import struct, os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DEXDIR = r'F:\apk逆向,测试\转转\dex'

TARGETS = {
    '检测到当前设备存在兼容性风险': None,
    '检测到当前设备存在安全风险': None,
    '您的手机存在安全风险': None,
    '安全检测-模拟器': None,
    '安全检测': None,
    '模拟器检测': None,
    '检测到模拟器': None,
    '风险提示': None,
}

def uleb128(d, p):
    r = 0; shift = 0
    while True:
        b = d[p]; p += 1
        r |= (b & 0x7f) << shift
        if not (b & 0x80): break
        shift += 7
    return r, p

def load_strings(d, string_ids_size, string_ids_off):
    strs = []
    for i in range(string_ids_size):
        off = struct.unpack_from('<I', d, string_ids_off + 4*i)[0]
        p = off
        l, p = uleb128(d, p)
        end = d.index(b'\x00', p)
        try:
            strs.append(d[p:end].decode('utf-8', 'replace'))
        except Exception:
            strs.append('')
    return strs

def scan_dex(path):
    d = open(path, 'rb').read()
    string_ids_size, string_ids_off = struct.unpack_from('<II', d, 0x38)
    type_ids_size, type_ids_off = struct.unpack_from('<II', d, 0x40)
    method_ids_size, method_ids_off = struct.unpack_from('<II', d, 0x58)
    class_defs_size, class_defs_off = struct.unpack_from('<II', d, 0x60)
    strs = load_strings(d, string_ids_size, string_ids_off)

    # map target idx
    tidx = {}
    for t in TARGETS:
        for i, s in enumerate(strs):
            if s == t:
                tidx.setdefault(t, []).append(i)
    if not tidx:
        return {}, []
    print(path, '->', {k: v for k, v in tidx.items()})

    types = []
    for i in range(type_ids_size):
        desc_idx = struct.unpack_from('<I', d, type_ids_off + 4*i)[0]
        types.append(strs[desc_idx] if desc_idx < len(strs) else '?')
    methods = []
    for i in range(method_ids_size):
        c, p, n = struct.unpack_from('<HHI', d, method_ids_off + 12*i)
        methods.append((c, p, n))

    hits = []
    def scan_code(code_off, class_name, method_name):
        regs_size, p = uleb128(d, code_off)
        ins_size, p = uleb128(d, p)
        outs_size, p = uleb128(d, p)
        tries_size, p = uleb128(d, p)
        debug_off, p = uleb128(d, p)
        insns_size = struct.unpack_from('<I', d, p)[0]
        p += 4
        insns = d[p:p + insns_size*2]
        for off in range(0, len(insns) - 2, 2):
            op = insns[off]
            if op == 0x1a:
                idx = struct.unpack_from('<H', insns, off + 2)[0]
                for t, il in tidx.items():
                    if idx in il:
                        hits.append((class_name, method_name, t))
            elif op == 0x1b:
                idx = struct.unpack_from('<I', insns, off + 2)[0]
                for t, il in tidx.items():
                    if idx in il:
                        hits.append((class_name, method_name, t))

    for cd in range(class_defs_size):
        off = class_defs_off + 32*cd
        class_idx, access, super_idx, interfaces_off, source_idx, annotations_off, class_data_off, static_values_off = \
            struct.unpack_from('<IIIIIIII', d, off)
        if class_data_off == 0: continue
        class_name = types[class_idx] if class_idx < len(types) else '?'
        p = class_data_off
        sf, p = uleb128(d, p); si, p = uleb128(d, p)
        dm, p = uleb128(d, p); vm, p = uleb128(d, p)
        for _ in range(sf):
            _, p = uleb128(d, p); _, p = uleb128(d, p)
        for _ in range(si):
            _, p = uleb128(d, p); _, p = uleb128(d, p)
        for _ in range(dm + vm):
            mi, p = uleb128(d, p)
            accessf, p = uleb128(d, p)
            code_off, p = uleb128(d, p)
            if code_off:
                scan_code(code_off, class_name, methods[mi][1] if mi < len(methods) else '?')
    return tidx, hits

for f in sorted(os.listdir(DEXDIR)):
    if not f.endswith('.dex'): continue
    tidx, hits = scan_dex(os.path.join(DEXDIR, f))
    if hits:
        print('  HITS:')
        for h in hits:
            print('   ', h[0], '#', h[1], '->', h[2])