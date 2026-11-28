# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from elftools.elf.elffile import ELFFile
from capstone import *

SO = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6\libsignLib.so"

with open(SO, 'rb') as f:
    elf = ELFFile(f)
    dynsym = elf.get_section_by_name('.dynsym')
    dynstr = elf.get_section_by_name('.dynstr')
    print('== DYNSYM (imports/exports) ==')
    targets = {}
    for sym in dynsym.iter_symbols():
        if sym.name:
            print('  %08x %s' % (sym['st_value'], sym.name))
            targets.setdefault(sym['st_value'], sym.name)
    # PLT mapping: find .plt and .text addresses of helper calls
    # helpers used at 0x73e8,0x73f4,0x7400,0x740c,0x7418,0x7424,0x7430,0x743c,0x7448,0x7454,0x7460,0x746c,0x7478,0x749c,0x74a8,0x74b4,0x7358,0x7364,0x737c,0x73b8
    print('\n== helper addr -> dynsym name ==')
    for addr in [0x7358,0x7364,0x737c,0x73b8,0x73e8,0x73f4,0x7400,0x740c,0x7418,0x7424,0x7430,0x743c,0x7448,0x7454,0x7460,0x746c,0x7478,0x749c,0x74a8,0x74b4,0x7550,0x75b0,0x7600,0x76b0]:
        name = targets.get(addr)
        # try resolving through .rel.plt
        print('  0x%x: %s' % (addr, name or '?'))
    print('\n== rel.plt (PLT thunk -> symbol) ==')
    for secname in ['.rel.plt', '.rel.dyn']:
        sec = elf.get_section_by_name(secname)
        if not sec:
            continue
        for rel in sec.iter_relocations():
            # rel: r_offset(plt slot addr), r_info, r_info_sym, r_info_type
            try:
                s = rel['r_info_sym']
                sym = dynsym.get_symbol(s)
                print('  %s: off=%08x sym=%s' % (secname, rel['r_offset'], sym.name))
            except Exception as e:
                print('  err', e)