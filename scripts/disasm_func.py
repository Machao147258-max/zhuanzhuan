#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Disassemble one exported function of an ARM .so with capstone and dump .rodata strings.
Usage: disasm_func.py <so> <symbol> [count]
"""
import sys, re, io
from elftools.elf.elffile import ELFFile
from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM, CS_MODE_THUMB

path, sym = sys.argv[1], sys.argv[2]
limit = int(sys.argv[3]) if len(sys.argv) > 3 else 400

f = open(path, 'rb')
ef = ELFFile(f)
dynsym = ef.get_section_by_name('.dynsym')

addr = None
size = None
for s in dynsym.iter_symbols():
    if s.name == sym:
        addr, size = s['st_value'], s['st_size']
print("symbol %s @ 0x%x size=%s" % (sym, addr or 0, size))

# PLT 名称映射
pltmap = {}
for sec in ef.iter_sections():
    if sec.name == '.rel.plt':
        for r in sec.iter_relocations():
            idx = r['r_info_sym']
            nm = dynsym.get_symbol(idx).name
            pltmap[r['r_offset']] = nm

# 节区映射
segs = []
for s in ef.iter_sections():
    if s['sh_flags'] & 0x4 and s['sh_size']:
        segs.append((s['sh_addr'], s['sh_addr'] + s['sh_size'], s.data(), s.name))

def read(va, n):
    for a, b, d, nm in segs:
        if a <= va < b:
            off = va - a
            return d[off:off + n]
    return b''

thumb = bool(addr & 1)
va = addr & ~1 if addr else 0
code = read(va, size if size else 0x600)
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB if thumb else CS_MODE_ARM)
md.detail = False
print("thumb=%s va=0x%x" % (thumb, va))
for ins in md.disasm(code, va):
    line = "0x%x:\t%-10s %s" % (ins.address, ins.mnemonic, ins.op_str)
    if "bl" in ins.mnemonic or "b" == ins.mnemonic:
        m = re.search(r"#(0x[0-9a-f]+)", ins.op_str)
        if m:
            tgt = int(m.group(1), 16)
            if tgt in pltmap:
                line += "   ; -> %s" % pltmap[tgt]
            elif tgt % 2 == 0 and pltmap:
                pass
    print(line)
    limit -= 1
    if limit <= 0:
        break
