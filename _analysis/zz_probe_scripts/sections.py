# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from elftools.elf.elffile import ELFFile
SO = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6\libsignLib.so"
with open(SO, 'rb') as f:
    elf = ELFFile(f)
    for sec in elf.iter_sections():
        print('%-20s addr=%08x off=%08x size=%08x' % (sec.name, sec['sh_addr'], sec['sh_offset'], sec['sh_size']))
    print('\nsegments:')
    for seg in elf.iter_segments():
        print('  %s vaddr=%08x off=%08x memsz=%08x filesz=%08x' % (seg['p_type'], seg['p_vaddr'], seg['p_offset'], seg['p_memsz'], seg['p_filesz']))