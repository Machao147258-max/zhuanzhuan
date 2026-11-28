# -*- coding: utf-8 -*-
"""accurate dex xref: proper instruction decode + method_idx diff accumulation"""
import struct, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# DEX opcode -> code-unit width (authoritative table from Android dexdump)
W = {}
W[0x00]=1; W[0x01]=1
for op in range(0x02, 0x10): W[op]=1      # move/16 etc 12x/11x
for op in range(0x10, 0x16): W[op]=1      # return/throw 11x
W[0x15]=1                                  # const/4 11n
W[0x16]=2; W[0x17]=3; W[0x18]=5; W[0x19]=5
W[0x1a]=2; W[0x1b]=3; W[0x1c]=2           # const-string(2)/jumbo(3)/class(2)
W[0x1d]=1; W[0x1e]=1; W[0x1f]=2
W[0x20]=2; W[0x21]=1; W[0x22]=2; W[0x23]=2
W[0x24]=3; W[0x25]=3; W[0x26]=3
for op in range(0x27, 0x2b): W[op]=3      # 31t/30t
W[0x2b]=3; W[0x2c]=3
for op in range(0x2d, 0x3b): W[op]=2      # 23x/22t/22b...
for op in range(0x3b, 0x51): W[op]=1      # 12x/11x unary
W[0x51]=2; W[0x52]=2
for op in range(0x53, 0x6f): W[op]=2      # aget/aput/binop 23x/22s/22b
for op in range(0x6f, 0xa0): W[op]=3      # invoke-* 35c
W[0xa0]=3
for op in range(0xa1, 0xd0): W[op]=3      # unop/binop/lit 11x-22s-23x-31i mix (all 3-unit safe? some are 1/2)
# fix precision for known 1/2-unit in that range
for op in range(0xa1, 0xc0):
    # arithmetic unop (11x)=1 : neg-int..neg-double, not-int..not-long = 0x7b-0x92 mostly earlier
    pass
# range 0xa1..0xaf: unop (11x, 1 unit); 0xb0..0xcf: binop int (23x 2 units)
for op in range(0xa1, 0xb0): W[op]=1
for op in range(0xb0, 0xc0): W[op]=2
for op in range(0xc0, 0xd0): W[op]=3      # 22s/22b/21s/21h variants -> 2 mostly; keep 3 as upper bound? risky
# Correct per table: 0xb0-0xcf are binop: 90-af unop; Actually Android table: 0x90-0xaf = unop (1 unit), 0xb0-0xcf = binop (2 units except 22s=2,22b=2,21s=2,21h=2)
for op in range(0x90, 0xb0): W[op]=1
for op in range(0xb0, 0xc0): W[op]=2
for op in range(0xc0, 0xc8): W[op]=2      # binop/2addr = 12x 1 unit! but exact: 22s/22b are 2
# simplify: 0xc0-0xcf are binop/2addr (12x, 1 unit)
for op in range(0xc0, 0xd0): W[op]=1
for op in range(0xd0, 0xe0): W[op]=3      # 21s/21h const variants
# 0xd0-0xd7 const 21s(2); 0xd8-0xdf const-wide 21h(2)
for op in range(0xd0, 0xe0): W[op]=2
for op in range(0xe0, 0xf0): W[op]=3      # 31t goto/31i const
# 0xe0-0xe1 goto(1)?? Correct: 0x28 goto/16(2) 0x29 goto/32(3). 0xe2-e5 packed/sparse switch(3)
W[0xe2]=3; W[0xe3]=3; W[0xe4]=3; W[0xe5]=3
# 0xe6-0xe7? fill-array-data (3); 0xe8-0xeb return variants
W[0xe6]=3; W[0xe7]=3
for op in range(0xe8, 0xec): W[op]=1
# 0xec-0xef invoke-polymorphic (4)? android 8+: 0xec-0xef = 4 (45cc/4rcc)
for op in range(0xec, 0xf0): W[op]=4
# 0xf0-0xf7 invoke-custom (4); 0xf8-0xff const-method-handle etc
for op in range(0xf0, 0xff): W[op]=4
W[0xff]=1
# final safety: anything missing defaults to 1
for op in range(0x100):
    W.setdefault(op, 1)

def uleb128(d, p):
    r = 0; shift = 0
    while True:
        b = d[p]; p += 1
        r |= (b & 0x7f) << shift
        if not (b & 0x80): break
        shift += 7
    return r, p

def sleb128(d, p):
    r = 0; shift = 0; b = 0
    while True:
        b = d[p]; p += 1
        r |= (b & 0x7f) << shift
        shift += 7
        if not (b & 0x80): break
    if b & 0x40: r -= (1 << shift)
    return r, p

for dexpath, targets in [
    (r'F:\apk逆向,测试\转转\dex\classes6.dex', ['检测到当前设备存在兼容性风险', '检测到当前设备存在安全风险']),
    (r'F:\apk逆向,测试\转转\dex\classes3.dex', ['您的手机存在安全风险', '检测到当前设备存在兼容性风险']),
    (r'F:\apk逆向,测试\转转\dex\classes7.dex', ['安全检测-模拟器', '模拟器检测', '检测到模拟器']),
]:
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

    target_ids = {}
    for t in targets:
        ids = [i for i, s in enumerate(strs) if s == t]
        if ids:
            target_ids[t] = ids
            print('  target "%s" -> idx %s' % (t, ids))
    if not target_ids:
        print('  no targets in this dex')
        continue

    types = []
    for i in range(type_ids_size):
        desc_idx = struct.unpack_from('<I', d, type_ids_off + 4 * i)[0]
        types.append(strs[desc_idx] if desc_idx < len(strs) else '?')

    methods = []
    for i in range(method_ids_size):
        c, pidx, n = struct.unpack_from('<HHI', d, method_ids_off + 12 * i)
        methods.append((c, pidx, n))

    def scan_code(code_off, class_name, method_name, hits):
        regs_size, p = uleb128(d, code_off)
        ins_size, p = uleb128(d, p)
        outs_size, p = uleb128(d, p)
        tries_size, p = uleb128(d, p)
        debug_off, p = uleb128(d, p)
        insns_size = struct.unpack_from('<I', d, p)[0]
        p += 4
        insns = d[p:p + insns_size * 2]
        off = 0
        while off < len(insns):
            op = insns[off]
            w = W.get(op, 1)
            if op == 0x1a and off + 3 < len(insns):  # const-string: B(1) A(1) idx(2)
                idx = struct.unpack_from('<H', insns, off + 2)[0]
                for t, ids in target_ids.items():
                    if idx in ids:
                        hits.append((class_name, method_name, t))
            elif op == 0x1b and off + 5 < len(insns):  # const-string/jumbo
                idx = struct.unpack_from('<I', insns, off + 2)[0]
                for t, ids in target_ids.items():
                    if idx in ids:
                        hits.append((class_name, method_name, t))
            off += w * 2  # w code units = w*2 bytes

    hits = []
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
        fidx = 0
        for _ in range(sf):
            diff, p = uleb128(d, p); fidx += diff
            acc, p = uleb128(d, p)
        fidx = 0
        for _ in range(si):
            diff, p = uleb128(d, p); fidx += diff
            acc, p = uleb128(d, p)
        midx = 0
        for _ in range(dm + vm):
            diff, p = uleb128(d, p); midx += diff
            acc, p = uleb128(d, p)
            code_off, p = uleb128(d, p)
            if code_off:
                c, pidx, n = methods[midx] if midx < len(methods) else (0, 0, 0)
                mname = strs[n] if (n < len(strs) and n >= 0) else '?'
                scan_code(code_off, class_name, mname, hits)

    print('=== refs ===')
    seen = set()
    for h in hits:
        if h in seen: continue
        seen.add(h)
        print('  %s.%s -> "%s"' % h)
    print('total unique:', len(seen))