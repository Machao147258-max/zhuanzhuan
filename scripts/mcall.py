# -*- coding: utf-8 -*-
"""解码 dex 字节码，找出所有调用 SignUtil 方法（getSign/getSignMD5/*）的调用者。
仅实现所需最小指令解析：遍历 class_data 的 method code，对 invoke-* 指令取 method_idx。"""
import glob, struct, os, sys

TARGET_CLASS = 'Lcom/zhuanzhuan/sign/SignUtil;'

def uleb(d, off):
    v, s = 0, 0
    while True:
        b = d[off]; off += 1
        v |= (b & 0x7f) << s
        if not (b & 0x80):
            return v, off
        s += 7

def scan(path):
    d = open(path, 'rb').read()
    string_size, string_off = struct.unpack_from('<II', d, 56)
    type_size, type_off = struct.unpack_from('<II', d, 64)
    method_size, method_off = struct.unpack_from('<II', d, 88)
    class_size, class_off = struct.unpack_from('<II', d, 96)

    strings = []
    for i in range(string_size):
        off = struct.unpack_from('<I', d, string_off + i * 4)[0]
        p = off
        while True:
            b = d[p]; p += 1
            if not (b & 0x80):
                break
        u = p
        while d[u] != 0:
            u += 1
        strings.append(d[p:u].decode('utf-8', errors='replace'))
    types = [strings[struct.unpack_from('<I', d, type_off + i * 4)[0]] for i in range(type_size)]

    m_cls = []
    m_name = []
    for i in range(method_size):
        off = method_off + i * 8
        cls_idx = struct.unpack_from('<H', d, off)[0]
        name_idx = struct.unpack_from('<I', d, off + 4)[0]
        m_cls.append(types[cls_idx]); m_name.append(strings[name_idx])

    # map class_def -> method_ids 起始不可行（每类 method idx 不连续全局）
    # 改为：先建 method_idx 集合（目标是 SignUtil 的方法）
    target_midx = set()
    for i in range(method_size):
        if m_cls[i] == TARGET_CLASS:
            target_midx.add(i)

    # class_data 遍历
    callers = {}  # (cdef_cls, method_name) -> [target method names]
    for c in range(class_size):
        off = class_off + c * 32
        cls_idx = struct.unpack_from('<I', d, off)[0]
        cdef_cls = types[cls_idx]
        data_off = struct.unpack_from('<I', d, off + 24)[0]
        if data_off == 0:
            continue
        p = data_off
        sf, p = uleb(d, p); if_, p = uleb(d, p); dm, p = uleb(d, p); vm_, p = uleb(d, p)
        # 跳过字段（每个字段 2 个 uleb128）
        for _ in range(sf + if_):
            _, p = uleb(d, p)
            _, p = uleb(d, p)
        # 方法
        idx = 0
        for _ in range(dm + vm_):
            diff, p = uleb(d, p)
            idx += diff
            if idx >= len(m_name):
                raise ValueError('%s idx=%d >= method_size=%d (dm=%d vm=%d sf=%d if=%d data_off=%x)' %
                                 (cdef_cls, idx, len(m_name), dm, vm_, sf, if_, data_off))
            _flags, p = uleb(d, p)
            code_off, p = uleb(d, p)
            if code_off == 0:
                continue
            meth_name = m_name[idx]
            # code_item: regs u2, ins u2, outs u2, tries u2, debug u4, insns_size u4, insns…
            r = code_off
            insns_size = struct.unpack_from('<I', d, r + 12)[0]
            insns = r + 16
            pc = 0
            while pc < insns_size:
                op = d[insns + pc * 2]
                if 0x6e <= op <= 0x72:  # invoke-* 35c
                    midx = struct.unpack_from('<H', d, insns + pc * 2 + 2)[0]
                    A = (d[insns + pc * 2 + 1] >> 4) & 0xF
                    extra = 0 if A == 0 else (1 if A <= 4 else 2)
                    pc += 2 + extra
                    if midx in target_midx:
                        callers.setdefault((cdef_cls, meth_name), set()).add(m_name[midx])
                elif 0x74 <= op <= 0x78:  # invoke-*/range
                    midx = struct.unpack_from('<H', d, insns + pc * 2 + 2)[0]
                    pc += 3
                    if midx in target_midx:
                        callers.setdefault((cdef_cls, meth_name), set()).add(m_name[midx])
                else:
                    L = [1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,
                         1,2,1,2,1,2,1,2,1,2,2,2,2,2,2,2,2,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,
                         1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,
                         1,2,3,4,2,3,4,5,2,2,2,2,3,3,3,3,3,3,3,3,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1]
                    L += [1,2,3,1,2,3,1,2,3,1,2,3,1,2,3] + [1]*120
                    if op < len(L):
                        pc += L[op]
                    else:
                        break
    return callers

def _skip(d, p):
    return None, p

for f in sys.argv[1:]:
    callers = scan(f)
    print('==', os.path.basename(f), 'callers:', len(callers))
    for (cls, m), tgt in sorted(callers.items()):
        print('   %s -> %s : calls %s' % (cls, m, sorted(tgt)))