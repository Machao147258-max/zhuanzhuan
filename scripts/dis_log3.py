# -*- coding: utf-8 -*-
import os
from capstone import *
B = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\bins'
p = os.path.join(B, 'libencryptlog.so')
d = open(p, 'rb').read()
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB + CS_MODE_LITTLE_ENDIAN)
md.detail = True
fns = [('checkSignature', 0x92c, 0xaec), ('createEntity', 0xaec, 0xbac), ('generateKey', 0xbac, 0xc1c), ('getCipherKey', 0xc1c, 0xca0)]
for name, s, eend in fns:
    code = d[s:eend]
    print('==== %s vaddr 0x%x-0x%x ====' % (name, s, eend))
    for ins in md.disasm(code, s):
        print('  0x%08x  %-30s %s' % (ins.address, ins.mnemonic, ins.op_str))