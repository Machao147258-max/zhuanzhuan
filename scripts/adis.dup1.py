# -*- coding: utf-8 -*-
"""通用 Thumb 反汇编（按 dynsym 名），打印 PC 相对字面量取值"""
import re, sys
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_ARM
from elftools.elf.elffile import ELFFile

SO = sys.argv[1]
NAME = sys.argv[2]
MODE = CS_MODE_ARM if (len(sys.argv) > 3 and sys.argv[3] == 'arm') else CS_MODE_THUMB

e = ELFFile(open(SO, 'rb'))
ds = e.get_section_by_name('.dynsym')
text = max([s for s in e.iter_sections() if s['sh_flags'] & 0x4 and s['sh_type'] == 'SHT_PROGBITS'],
           key=lambda s: s['sh_size'])
segs = [(s['p_vaddr'], s['p_filesz'], s['p_offset']) for s in e.iter_segments() if s['p_type'] == 'PT_LOAD']

def rd(va, n):
    for v, sz, off in segs:
        if v <= va and va + n <= v + sz:
            f = open(SO, 'rb'); f.seek(off + (va - v)); return f.read(n)
    return b"\x00" * n

sym = [s for s in ds.iter_symbols() if s.name == NAME][0]
start = sym['st_value'] & ~1
code = rd(start, sym['st_size'])
md = Cs(CS_ARCH_ARM, MODE)
for i in md.disasm(code, start):
    note = ""
    if '[pc' in i.op_str:
        m = re.search(r'\[pc, #(0x[0-9a-f]+|\d+)\]', i.op_str)
        if m:
            tgt = ((i.address + 4) & ~3) + int(m.group(1), 0)
            w = rd(tgt, 4)
            note = "  ; LIT@0x%x = 0x%s" % (tgt, w[::-1].hex())
    print("0x%04x: %-9s %-26s%s" % (i.address, i.mnemonic, i.op_str, note))
