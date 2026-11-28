# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from elftools.elf.elffile import ELFFile
SO = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6\libsignLib.so"
with open(SO, 'rb') as f:
    elf = ELFFile(f)
    dynsym = elf.get_section_by_name('.dynsym')
    got2sym = {}
    for secname in ['.rel.plt', '.rel.dyn']:
        sec = elf.get_section_by_name(secname)
        if not sec: continue
        for rel in sec.iter_relocations():
            if rel['r_info_sym']:
                sym = dynsym.get_symbol(rel['r_info_sym'])
                got2sym.setdefault(rel['r_offset'], sym.name)
    # stub addr -> (ldr imm)
    stubs = {
        0x73e8: 0xac4, 0x73f4: 0xabc, 0x7400: 0xab4, 0x740c: 0xaac,
        0x7418: 0xaa4, 0x7424: 0xa9c, 0x7430: 0xa94, 0x743c: 0xa8c,
        0x7448: 0xa84, 0x7454: 0xa7c, 0x7460: 0xa74, 0x746c: 0xa6c,
        0x7478: 0xa64, 0x749c: 0xa4c, 0x74a8: 0xa44, 0x74b4: 0xa3c,
        0x73b8: 0xae4, 0x73e0: 0xacc, 0x734c: 0xb2c, 0x7358: 0xb24,
        0x7364: 0xb1c, 0x737c: 0xb0c, 0x7394: 0xb04,
    }
    for a, imm in sorted(stubs.items()):
        got = (a + 8 + 0x12000) + imm
        print('0x%05x -> got 0x%06x -> %s' % (a, got, got2sym.get(got, '?')))
    # 输出全部 got2sym 便于对照
    print('\n== all GOT->sym ==')
    for g, s in sorted(got2sym.items()):
        print('  0x%06x %s' % (g, s))