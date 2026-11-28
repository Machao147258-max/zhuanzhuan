# -*- coding: utf-8 -*-
import os
from capstone import *
from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection
B = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\bins'
p = os.path.join(B, 'libencryptlog.so')
d = open(p, 'rb').read()
with open(p, 'rb') as f:
    e = ELFFile(f)
    # PLT 与 GOT
    for name in ('.plt', '.plt.got', '.rel.plt', '.got'):
        s = e.get_section_by_name(name)
        if s:
            print('###', name, hex(s['sh_addr']), hex(s['sh_size']))
            if name == '.rel.plt':
                for rel in s.iter_relocations():
                    sym = rel['r_info_sym']
                    dynsym = e.get_section_by_name('.dynsym')
                    try:
                        symname = dynsym.get_symbol(sym).name
                    except Exception:
                        symname = '?'
                    print('   rel @0x%x -> %s (type %d)' % (rel['r_offset'], symname, rel['r_info_type']))
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB + CS_MODE_LITTLE_ENDIAN)
# 反汇编 0x858/0x864/0x870 附近（先试 Thumb，再试 ARM）
for base in (0x858, 0x864, 0x870):
    blk = d[base-0x10:base+0x40]
    print('==== region 0x%x (raw: %s)' % (base, blk.hex(' ')))
    for mode, lbl in ((CS_MODE_THUMB, 'THUMB'), (CS_MODE_ARM, 'ARM')):
        m2 = Cs(CS_ARCH_ARM, mode + CS_MODE_LITTLE_ENDIAN)
        try:
            insts = list(m2.disasm(blk, base-0x10))
            if insts:
                print('--', lbl)
                for ins in insts[:10]:
                    print('   0x%08x %-28s %s' % (ins.address, ins.mnemonic, ins.op_str))
        except Exception as ex:
            print(lbl, 'err', ex)
# .text 全范围找 blx target 集合
print('=== calls in .text ===')
from collections import Counter
c = Counter()
with open(p, 'rb') as f:
    e = ELFFile(f)
    text = e.get_section_by_name('.text')
    t_v = text['sh_addr']; t_o = text['sh_offset']; t_sz = text['sh_size']
code = d[t_o:t_o+t_sz]
md2 = Cs(CS_ARCH_ARM, CS_MODE_THUMB + CS_MODE_LITTLE_ENDIAN)
md2.detail = True
for ins in md2.disasm(code, t_v):
    if ins.mnemonic in ('bl', 'blx') and len(ins.operands) == 1:
        c[ins.operands[0].imm] += 1
for addr, n in sorted(c.items()):
    if n >= 1 and 0x0 < addr < 0x1000:
        print('  target 0x%x called %d times' % (addr, n))