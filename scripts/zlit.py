# -*- coding: utf-8 -*-
import re, struct, sys
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
from elftools.elf.elffile import ELFFile

SO = r'F:\apk逆向,测试\转转\native\libencryptlog.so'
e = ELFFile(open(SO, 'rb'))
ds = e.get_section_by_name('.dynsym')
t = e.get_section_by_name('.text')
blob = t.data()
segs = [(s['p_vaddr'], s['p_filesz'], s['p_offset']) for s in e.iter_segments() if s['p_type'] == 'PT_LOAD']

def rd(va, n):
    for v, sz, off in segs:
        if v <= va < v + sz:
            f = open(SO, 'rb'); f.seek(off + (va - v)); return f.read(n)
    return b""

name = sys.argv[1]
sym = [s for s in ds.iter_symbols() if s.name == name][0]
start = sym['st_value'] & ~1
code = blob[start - t['sh_addr']: start - t['sh_addr'] + sym['st_size']]
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
for i in md.disasm(code, start):
    note = ""
    s = i.op_str
    if 'pc,' in s and '[pc' in s:
        m = re.search(r'\[pc, #(0x[0-9a-f]+|\d+)\]', s)
        if m:
            imm = int(m.group(1), 0)
            tgt = ((i.address + 4) & ~3) + imm
            note = "  ; LIT@0x%x = %s" % (tgt, rd(tgt, 4)[::-1].hex())
    print("0x%04x: %-9s %-28s%s" % (i.address, i.mnemonic, s, note))
