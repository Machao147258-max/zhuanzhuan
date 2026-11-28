# -*- coding: utf-8 -*-
import os
from capstone import *
from elftools.elf.elffile import ELFFile
B = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\bins'
p = os.path.join(B, 'libencryptlog.so')
d = open(p, 'rb').read()
with open(p, 'rb') as f:
    e = ELFFile(f)
    text = e.get_section_by_name('.text')
    t_v = text['sh_addr']; t_o = text['sh_offset']
md = Cs(CS_ARCH_ARM, CS_MODE_ARM + CS_MODE_LITTLE_ENDIAN)
md.detail = True
fns = [('checkSignature', 0x92d, 0x9c5), ('generateKey', 0xbad, 0xc1d), ('createEntity', 0xaed, 0xbad), ('getCipherKey', 0xc1d, 0xca1)]
for name, s, eend in fns:
    so = t_o + (s - t_v); eo = t_o + (eend - t_v)
    code = d[so:eo]
    print('==== %s vaddr 0x%x-0x%x ====' % (name, s, eend))
    for ins in md.disasm(code, s):
        print('  0x%08x  %-30s %s' % (ins.address, ins.mnemonic, ins.op_str))