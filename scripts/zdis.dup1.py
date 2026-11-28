# -*- coding: utf-8 -*-
import sys
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
from elftools.elf.elffile import ELFFile

SO = r'F:\apk逆向,测试\转转\native\libencryptlog.so'
e = ELFFile(open(SO, 'rb'))
ds = e.get_section_by_name('.dynsym')
t = e.get_section_by_name('.text')
blob = t.data()
name = sys.argv[1]
limit = int(sys.argv[2]) if len(sys.argv) > 2 else 200
sym = [s for s in ds.iter_symbols() if s.name == name][0]
start = sym['st_value'] & ~1
code = blob[start - t['sh_addr']: start - t['sh_addr'] + sym['st_size']]
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
for i in md.disasm(code, start):
    print("0x%04x: %-10s %s" % (i.address, i.mnemonic, i.op_str))
    if i.address - start > limit:
        break
