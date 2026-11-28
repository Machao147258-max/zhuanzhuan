# -*- coding: utf-8 -*-
import os, re
from capstone import *
B = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\bins'
p = os.path.join(B, 'libencryptlog.so')
d = open(p, 'rb').read()
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB + CS_MODE_LITTLE_ENDIAN)
md.detail = True
# 常量池字符串引用: ldr rX, [pc, #imm] 在 Thumb 下 pc=addr+4
# 先dump .rodata/.data 字符串
def cstrs(base, size, minlen=4):
    out = []
    i = 0
    while i < size:
        s = d[base+i:base+i+1]
        if s and s[0] != 0:
            j = i
            buf = bytearray()
            while j < size:
                b = d[base+j]
                if b == 0: break
                if 32 <= b < 127: buf.append(b)
                else: break
                j += 1
            if len(buf) >= minlen:
                out.append((base+i, bytes(buf).decode('latin1')))
            i = j
        else:
            i += 1
    return out
print('=== rodata strings ===')
for a, s in cstrs(0x25f0, 0x500):
    print(' 0x%04x: %r' % (a, s))
print('=== data strings ===')
for a, s in cstrs(0x3fa0, 0x80):
    print(' 0x%04x: %r' % (a, s))

# 完整反汇编 checkSignature + generateKey + createEntity + getCipherKey，带 pc 相对字面量解析
def dis(fn, s, eend):
    print('\n===== %s 0x%x-0x%x =====' % (fn, s, eend))
    code = d[s:eend]
    # 预取 pc 相对 ldr 目标
    for ins in md.disasm(code, s):
        m = ins.mnemonic; op = ins.op_str
        if m == 'ldr' and op.startswith('[') and 'pc' in op:
            # 解析 [pc, #imm]
            m2 = re.search(r'\[pc, #(0x[0-9a-fA-F]+)\]', op)
            if m2:
                imm = int(m2.group(1), 16)
                tgt = ((ins.address + 4) & ~3) + imm
                word = d[tgt:tgt+4]
                if len(word) == 4:
                    val = int.from_bytes(word, 'little')
                    print('  0x%08x  %-28s %s   ; -> [0x%x] = 0x%x %s' % (ins.address, m, op, tgt, val, (repr(d[val:val+40]) if 0x25f0 <= val < 0x3000 else '')))
                    continue
        print('  0x%08x  %-28s %s' % (ins.address, m, op))
dis('checkSignature', 0x92c, 0xaec)
dis('createEntity', 0xaec, 0xbac)
dis('generateKey', 0xbac, 0xc1c)
dis('getCipherKey', 0xc1c, 0xca0)