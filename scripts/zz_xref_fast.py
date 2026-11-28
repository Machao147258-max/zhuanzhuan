# -*- coding: utf-8 -*-
"""fast xref: regex-scan dex for const-string idx, bisect into code ranges"""
import struct, sys, io, re, bisect
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

def uleb128(d, p):
    r = 0; shift = 0
    while True:
        b = d[p]; p += 1
        r |= (b & 0x7f) << shift
        if not (b & 0x80): break
        shift += 7
    return r, p

JOBS = [
    (r'F:\apk逆向,测试\转转\dex\classes6.dex', ['检测到当前设备存在兼容性风险', '检测到当前设备存在安全风险']),
    (r'F:\apk逆向,测试\转转\dex\classes3.dex', ['您的手机存在安全风险', '安全风险']),
    (r'F:\apk逆向,测试\转转\dex\classes7.dex', ['安全检测-模拟器', '安全检测']),
]

for dexpath, targets in JOBS:
    print('\n========', dexpath.split('\\')[-1], '========')
    d = open(dexpath, 'rb').read()
    string_ids_size, string_ids_off = struct.unpack_from('<II', d, 0x38)
    type_ids_size, type_ids_off = struct.unpack_from('<II', d, 0x40)
    method_ids_size, method_ids_off = struct.unpack_from('<II', d, 0x58)
    class_defs_size, class_defs_off = struct.unpack_from('<II', d, 0x60)

    # strings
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

    # map target -> idx
    want = {}
    for t in targets:
        for i, s in enumerate(strs):
            if s == t:
                want.setdefault(t, []).append(i)
    if not want:
        print('  no targets found')
        continue
    print('  idx map:', {k: v for k, v in want.items()})

    types = []
    for i in range(type_ids_size):
        desc_idx = struct.unpack_from('<I', d, type_ids_off + 4 * i)[0]
        types.append(strs[desc_idx] if desc_idx < len(strs) else '?')

    # build code ranges: list of (start, end, class_name, method_name)
    ranges = []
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
        for _ in range(sf): _, p = uleb128(d, p); _, p = uleb128(d, p)
        for _ in range(si): _, p = uleb128(d, p); _, p = uleb128(d, p)
        midx = 0
        for _ in range(dm + vm):
            diff, p = uleb128(d, p); midx += diff
            acc, p = uleb128(d, p)
            code_off, p = uleb128(d, p)
            if code_off:
                c, pidx, n = methods_tmp if False else (0, 0, 0)
        # need method names; simpler: store (code_off, insns_size, class) then map offset->method separately
    # fallback: iterate again properly storing method names
    ranges = []
    method_ids_size2 = method_ids_size
    methods = []
    for i in range(method_ids_size):
        c, pidx, n = struct.unpack_from('<HHI', d, method_ids_off + 12 * i)
        methods.append((c, pidx, n))
    starts = []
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
        for _ in range(sf): _, p = uleb128(d, p); _, p = uleb128(d, p)
        for _ in range(si): _, p = uleb128(d, p); _, p = uleb128(d, p)
        midx = 0
        for _ in range(dm + vm):
            diff, p = uleb128(d, p); midx += diff
            acc, p = uleb128(d, p)
            code_off, p = uleb128(d, p)
            if code_off and midx < len(methods):
                p2 = code_off
                _, p2 = uleb128(d, p2)  # registers
                _, p2 = uleb128(d, p2)  # ins
                _, p2 = uleb128(d, p2)  # outs
                _, p2 = uleb128(d, p2)  # tries
                _, p2 = uleb128(d, p2)  # debug
                insns_size = struct.unpack_from('<I', d, p2)[0]
                cstart = p2 + 4
                cend = cstart + insns_size * 2
                c, pidx, n = methods[midx]
                mname = strs[n] if n < len(strs) else '?'
                starts.append(cstart)
                ranges.append((cstart, cend, class_name, mname))
            elif midx >= len(methods):
                print('  (skip malformed class data at class_def', cd, class_name, ')')
                break
    starts.sort()
    print('  code ranges:', len(ranges))

    # regex scan for const-string idx patterns
    found = {}
    for t, ids in want.items():
        for idx in ids:
            # const-string: 1a AA idx16
            pat = re.compile(b'\x1a(.)' + struct.pack('<H', idx))
            for m in pat.finditer(d):
                pos = m.start()
                j = bisect.bisect_right(starts, pos) - 1
                if j >= 0:
                    s, e, cn, mn = ranges[j]
                    if s <= pos < e:
                        found.setdefault(t, []).append((cn, mn, 'const-string@%x' % pos))
            # jumbo: 1b AA idx32
            pat2 = re.compile(b'\x1b(.)' + struct.pack('<I', idx))
            for m in pat2.finditer(d):
                pos = m.start()
                j = bisect.bisect_right(starts, pos) - 1
                if j >= 0:
                    s, e, cn, mn = ranges[j]
                    if s <= pos < e:
                        found.setdefault(t, []).append((cn, mn, 'jumbo@%x' % pos))
    for t, lst in found.items():
        print('  ### "%s" refs:' % t)
        for x in lst:
            print('     ', x)
    if not found:
        print('  (no const-string refs found in code)')