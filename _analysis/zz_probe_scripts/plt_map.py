# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from elftools.elf.elffile import ELFFile
from capstone import *
SO = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6\libsignLib.so"

with open(SO, 'rb') as f:
    elf = ELFFile(f)
    dynsym = elf.get_section_by_name('.dynsym')
    got2sym = {}
    for secname in ['.rel.plt', '.rel.dyn']:
        sec = elf.get_section_by_name(secname)
        if not sec:
            continue
        for rel in sec.iter_relocations():
            if rel['r_info_sym']:
                sym = dynsym.get_symbol(rel['r_info_sym'])
                got2sym.setdefault(rel['r_offset'], sym.name)
    plt = elf.get_section_by_name('.plt')
    off = plt['sh_offset']
    f.seek(off)
    data = f.read(plt['sh_size'])
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    md.detail = True
    print('== PLT thunks (addr -> GOT target -> symbol) ==')
    # parse per 16-byte slot (ARM PLT standard: each slot 16 bytes but thumb2 12? we just scan disasm and record ldr pc-relative loads)
    cur = {}
    for i in md.disasm(data, plt['sh_addr']):
        addr = i.address
        # detect pc-relative loads
        if i.mnemonic.startswith('ldr') and '[pc' in i.op_str:
            # parse imm
            import re
            m = re.search(r'\[pc, #(0x[0-9a-fA-F]+)\]', i.op_str)
            if m:
                imm = int(m.group(1), 16)
                got = (addr + 4 + imm) & 0xfffffffe
                cur[addr] = got
        if i.mnemonic == 'bx' and i.op_str in ('r12', 'ip'):
            # a thunk: record
            pass
    # group: find slot start addresses (every 16 bytes from plt start)
    base = plt['sh_addr']
    for slot in range(0, plt['sh_size'] // 16):
        a = base + slot * 16
        got = None
        for ins_addr, g in cur.items():
            if a <= ins_addr < a + 16:
                got = g
                break
        sym = got2sym.get(got & 0xfffffffe) if got else None
        print('slot %02x @%08x -> got=%s sym=%s' % (slot, a, hex(got) if got else '?', sym))