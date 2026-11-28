# -*- coding: utf-8 -*-
import os, re
from capstone import *
B = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\bins'
p = os.path.join(B, 'libencryptlog.so')
d = open(p, 'rb').read()
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB + CS_MODE_LITTLE_ENDIAN)
md.detail = True
out = []
# 1) dump rodata 0x25f0 起 600 字节，按 ASCII 分组
def hexdump(off, size):
    for i in range(0, size, 16):
        chunk = d[off+i:off+i+16]
        hexs = ' '.join('%02x' % b for b in chunk)
        asc = ''.join(chr(b) if 32 <= b < 127 else '.' for b in chunk)
        out.append('%04x: %-48s |%s|' % (off+i, hexs, asc))
out.append('=== rodata 0x25f0 hex ===')
hexdump(0x25f0, 0x400)
# 2) 解析三个函数的 pc 相对加载
def trace(fn, s, eend):
    out.append('\n=== %s ===' % fn)
    code = d[s:eend]
    for ins in md.disasm(code, s):
        if ins.mnemonic == 'ldr' and 'pc' in ins.op_str:
            m2 = re.search(r'\[pc, #(0x[0-9a-fA-F]+)\]', ins.op_str)
            if m2:
                imm = int(m2.group(1), 16)
                tgt = ((ins.address + 4) & ~3) + imm
                val = int.from_bytes(d[tgt:tgt+4], 'little')
                # 模拟 add rX, pc: 下一指令的 pc
                out.append('  %04x: ldr [pc,#0x%x] -> tgt 0x%x = 0x%08x' % (ins.address, imm, tgt, val))
        elif ins.mnemonic == 'add' and ins.op_str == 'r0, pc':
            out.append('  %04x: add r0, pc -> r0 = r0 + %04x' % (ins.address, (ins.address+4)&~3))
trace('createEntity', 0xaec, 0xbac)
trace('generateKey', 0xbac, 0xc1c)
trace('getCipherKey', 0xc1c, 0xca0)
# 3) 打印 vaddr 0x3498 附近 + GOT 0x3fa0 区域原始字节（用于人工核实）
out.append('\n=== 0x3490-0x34c0 ===')
hexdump(0x3490, 0x30)
out.append('\n=== 0x3f90-0x3fe0 (GOT) ===')
hexdump(0x3f90, 0x50)
out.append('\n=== 0x2e30-0x2e80 (rel.ro) ===')
hexdump(0x2e30, 0x50)
open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\log_rodata.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('OK')