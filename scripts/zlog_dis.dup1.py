# -*- coding: utf-8 -*-
import sys
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_ARM
from elftools.elf.elffile import ELFFile

SO = r'F:\apk逆向,测试\转转\native\libencryptlog.so'
e = ELFFile(open(SO, 'rb'))
dynsym = e.get_section_by_name('.dynsym')
want = [s for s in dynsym.iter_symbols() if s.name.startswith('Java_')]
for s in want:
    print("%-56s vaddr=0x%x size=%d shndx=%s" % (s.name, s['st_value'], s['st_size'], s['st_shndx']))

text = max([s for s in e.iter_sections() if s['sh_flags'] & 0x4], key=lambda s: s['sh_size'])
print("text addr=0x%x size=0x%x" % (text['sh_addr'], text['sh_size']))

if len(sys.argv) > 2:
    lo, hi = int(sys.argv[1], 16), int(sys.argv[2], 16)
    blob = text.data()
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    for i in md.disasm(blob[lo - text['sh_addr']:hi - text['sh_addr']], lo):
        print("0x%04x: %-10s %s" % (i.address, i.mnemonic, i.op_str))
