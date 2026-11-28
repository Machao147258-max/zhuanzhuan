# -*- coding: utf-8 -*-
# ELF 段/节/符号完整映射 + 定位 GOT[0] 语义
import os
from elftools.elf.elffile import ELFFile
B = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\bins'
p = os.path.join(B, 'libencryptlog.so')
f = open(p, 'rb')
elf = ELFFile(f)
print('=== PHDR ===')
for seg in elf.iter_segments():
    print('  %-10s vaddr=0x%08x filesz=0x%08x memsz=0x%08x flags=%s' % (
        seg.header.p_type, seg['p_vaddr'], seg['p_filesz'], seg['p_memsz'], seg['p_flags']))
print('=== SECTIONS ===')
for sec in elf.iter_sections():
    print('  %-16s vaddr=0x%08x off=0x%08x size=0x%08x' % (
        sec.name, sec['sh_addr'], sec['sh_offset'], sec['sh_size']))
print('=== SYMBOLS (dynamic + symtab) ===')
seen = set()
for secname in ('.dynsym', '.symtab'):
    sec = elf.get_section_by_name(secname)
    if sec is None:
        continue
    for sym in sec.iter_symbols():
        if sym.name and sym['st_value'] and sym.name not in seen:
            seen.add(sym.name)
            print('  %-30s vaddr=0x%08x size=%d type=%s' % (
                sym.name, sym['st_value'], sym['st_size'], sym['st_info']['type']))
print('=== REL.PLT ===')
for secname in ('.rel.plt', '.rela.plt', '.rel.dyn', '.rela.dyn'):
    sec = elf.get_section_by_name(secname)
    if sec is None:
        continue
    print('  [%s]' % secname)
    for rel in sec.iter_relocations():
        sym = rel['r_info_sym']
        print('    0x%08x -> symidx %d (%s)' % (rel['r_offset'], sym, rel['r_info_type']))
f.close()
print('OK')