# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from elftools.elf.elffile import ELFFile
from capstone import *

SO = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6\libsignLib.so"

with open(SO, 'rb') as f:
    elf = ELFFile(f)
    # symbol table
    symtab = elf.get_section_by_name('.symtab')
    if symtab:
        print('== symbols of interest ==')
        for sym in symtab.iter_symbols():
            n = sym.name
            if ('getSign' in n or 'Java' in n or 'getDevID' in n or 'toBytes' in n or 'getPackageName' in n) and sym['st_value']:
                print('  %-60s %08x size=%x' % (n, sym['st_value'], sym['st_size']))
    text = elf.get_section_by_name('.text')
    print('text addr=%08x off=%08x size=%08x' % (text['sh_addr'], text['sh_offset'], text['sh_size']))
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    md.detail = True

    def disasm_func(addr, size=0, maxins=400):
        off = addr - text['sh_addr'] + text['sh_offset']
        if size == 0:
            size = text['sh_size'] - (addr - text['sh_addr'])
        data = None
        f.seek(off)
        data = f.read(min(size, 4096))
        lines = []
        for i in md.disasm(data, addr):
            lines.append('0x%08x  %-24s %s %s' % (i.address, i.mnemonic.encode().decode(), i.op_str.encode().decode(), ''))
            if len(lines) >= maxins:
                break
        return lines

    # main targets: getSign at 0x817d, getPackageName 0x7811, getDevID 0x814d, toBytes 0x7f31
    for name, addr in [('getPackageName', 0x7811), ('toBytes', 0x7f31), ('getDevID', 0x814d), ('getSign', 0x817d)]:
        print('\n==== %s @ %08x ====' % (name, addr))
        try:
            for l in disasm_func(addr & ~1, maxins=300):
                print(l)
        except Exception as e:
            print('ERR', e)