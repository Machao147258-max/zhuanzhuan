# -*- coding: utf-8 -*-
import os, re, sys
from capstone import *
B = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\bins'
p = os.path.join(B, 'libencryptlog.so')
d = open(p, 'rb').read()
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB + CS_MODE_LITTLE_ENDIAN)
md.detail = True
out = []
def cstrs(base, size, minlen=4):
    res = []
    i = 0
    while i < size:
        b = d[base+i]
        if b == 0:
            i += 1; continue
        j = i; buf = bytearray()
        while j < size and d[base+j] != 0 and 32 <= d[base+j] < 127 and len(buf) < 200:
            buf.append(d[base+j]); j += 1
        if len(buf) >= minlen:
            res.append((base+i, buf.decode('latin1')))
        i = j + 1
    return res
def dis(fn, s, eend):
    out.append('\n===== %s 0x%x-0x%x =====' % (fn, s, eend))
    code = d[s:eend]
    for ins in md.disasm(code, s):
        line = '  0x%08x  %-28s %s' % (ins.address, ins.mnemonic, ins.op_str)
        if ins.mnemonic == 'ldr' and 'pc' in ins.op_str:
            m2 = re.search(r'\[pc, #(0x[0-9a-fA-F]+)\]', ins.op_str)
            if m2:
                imm = int(m2.group(1), 16)
                tgt = ((ins.address + 4) & ~3) + imm
                if tgt + 4 <= len(d):
                    val = int.from_bytes(d[tgt:tgt+4], 'little')
                    note = ' ; [0x%x]=0x%x' % (tgt, val)
                    if 0x25f0 <= val < 0x25f0+0x61d:
                        note += ' rodata: %r' % (d[val:val+min(48, 0x25f0+0x61d-val)].split(b'\x00')[0].decode('latin1', 'replace'))
                    line += note
        out.append(line)
dis('checkSignature', 0x92c, 0xaec)
dis('createEntity', 0xaec, 0xbac)
dis('generateKey', 0xbac, 0xc1c)
dis('getCipherKey', 0xc1c, 0xca0)
out.append('\n===== rodata strings =====')
for a, s_ in cstrs(0x25f0, 0x61d):
    out.append(' 0x%04x: %r' % (a, s_))
out.append('===== .data string (vaddr 0x4000, file off 0x3000) =====')
for a, s_ in cstrs(0x3000, 0x8):
    out.append(' 0x%04x: %r' % (a, s_))
open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\log_dis.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('OK lines', len(out))