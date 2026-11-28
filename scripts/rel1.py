# -*- coding: utf-8 -*-
import struct
from elftools.elf.elffile import ELFFile

SO = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\libsignLib.so'
e = ELFFile(open(SO, 'rb'))
segs = [(s['p_vaddr'], s['p_filesz'], s['p_offset'], s['p_memsz']) for s in e.iter_segments() if s['p_type'] == 'PT_LOAD']

def rd(va, n=4):
    for v, fsz, fo, msz in segs:
        if v <= va < v + fsz:
            off = fo + (va - v)
            with open(SO, 'rb') as fh:
                fh.seek(off)
                return fh.read(n)
    return None

lit_va = 0x82F0
raw = rd(lit_va, 4)
print("u32@0x82f0 =", raw.hex() if raw else None)
val = struct.unpack('<I', raw)[0]
target = (0x8198 + val) & 0xFFFFFFFF
print("r1 = 0x%x + 0x%x = 0x%x" % (0x8198, val, target))
raw2 = rd(target, 4)
print("u32@0x%x = %s" % (target, raw2.hex() if raw2 else None))
g = struct.unpack('<I', raw2)[0]
raw3 = rd(g, 8) if g else None
print("global 0x%x -> %s" % (g, raw3.hex() if raw3 else None))
# 也看 .rel.dyn
for s in e.iter_sections():
    if s.name in ('.rel.dyn', '.rela.dyn'):
        print(s.name, "entsize", s['sh_entsize'], "size", s['sh_size'])
        ents = list(s.iter_relocations())[:6]
        for r in ents:
            print("   off=0x%x type=%d info=%s" % (r['r_offset'], r['r_info_type'], str(r.entry)[:120]))
