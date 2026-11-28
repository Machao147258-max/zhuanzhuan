# -*- coding: utf-8 -*-
import sys, re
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
        if not sec: continue
        for rel in sec.iter_relocations():
            if rel['r_info_sym']:
                sym = dynsym.get_symbol(rel['r_info_sym'])
                got2sym.setdefault(rel['r_offset'], sym.name)
    def read_va(addr, n):
        for sec in elf.iter_sections():
            if sec['sh_addr'] <= addr < sec['sh_addr'] + sec['sh_size']:
                f.seek(sec['sh_offset'] + (addr - sec['sh_addr']))
                return f.read(n)
        return None
    print('== .plt in ARM mode ==')
    for mode in [CS_MODE_ARM, CS_MODE_THUMB]:
        plt = elf.get_section_by_name('.plt')
        f.seek(plt['sh_offset'])
        pdata = f.read(plt['sh_size'])
        md = Cs(CS_ARCH_ARM, mode)
        md.detail = True
        print('--- mode %s ---' % mode)
        insns = list(md.disasm(pdata, plt['sh_addr']))
        for i in insns[:60]:
            print('  %08x  %-28s %s' % (i.address, i.mnemonic+' '+i.op_str, ''))
    # 关键 stub 目标逐一确认：0x73e8/0x7400/0x740c/0x7418/0x7424/0x7430/0x743c/0x7460/0x7448/0x7454 each entry dump 16B
    print('\n== individual stubs ARM ==')
    md = Cs(CS_ARCH_ARM, CS_MODE_ARM); md.detail=True
    for t in [0x73e8,0x73f4,0x7400,0x740c,0x7418,0x7424,0x7430,0x743c,0x7448,0x7454,0x7460,0x746c,0x7478,0x749c,0x74a8,0x74b4,0x734c,0x7358,0x7364,0x737c,0x73b8]:
        d = read_va(t, 16)
        if not d: continue
        ins = list(md.disasm(d, t))
        # ARM ldr pc/ip literal pattern
        got = None
        for i in ins[:3]:
            m = re.search(r'\[pc, #(0x[0-9a-fA-F]+)\]', i.op_str)
            if m: got = ((i.address+8)&~3) + int(m.group(1),16)
        sym = got2sym.get(got if got else 0)
        print('0x%05x: %-70s got=%s -> %s' % (t, ' ; '.join('%s %s'%(i.mnemonic,i.op_str) for i in ins[:3]), ('0x%x'%got) if got else '?', sym or '?'))