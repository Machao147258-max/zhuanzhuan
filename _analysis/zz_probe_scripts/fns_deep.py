# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from elftools.elf.elffile import ELFFile
from capstone import *
SO = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6\libsignLib.so"
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB); md.detail = True
with open(SO, 'rb') as f:
    elf = ELFFile(f)
    def read_va(addr, n):
        for sec in elf.iter_sections():
            if sec['sh_addr'] <= addr < sec['sh_addr'] + sec['sh_size']:
                f.seek(sec['sh_offset'] + (addr - sec['sh_addr']))
                return f.read(n)
        return None
    # 反汇编 getDevID @0x814d 区域 (0x8140-0x8180)
    print('== getDevID @ 0x814d ==')
    d = read_va(0x8140, 0x60)
    for i in md.disasm(d, 0x8140):
        print('  %08x  %-14s %s' % (i.address, i.mnemonic, i.op_str))
    # toBytes @0x7f31 区域
    print('\n== toBytes @ 0x7f31 ==')
    d = read_va(0x7f20, 0x100)
    for i in md.disasm(d, 0x7f20):
        print('  %08x  %-14s %s' % (i.address, i.mnemonic, i.op_str))
        if i.mnemonic == 'bx' and i.op_str == 'lr': break
    # get_app_sign_sha1：找其地址（GOT 0x19eb4 -> 指向的函数）。从 dynsym 找 st_value
    dynsym = elf.get_section_by_name('.dynsym')
    for sym in dynsym.iter_symbols():
        if sym.name in ('_Z17get_app_sign_sha1P7_JNIEnvP8_jobject',):
            print('\nget_app_sign_sha1 st_value = 0x%x size=%d' % (sym['st_value'], sym['st_size']))
            d = read_va(sym['st_value'] & 0xfffffffe, sym['st_size'] or 0x200)
            for i in md.disasm(d, sym['st_value'] & 0xfffffffe):
                print('  %08x  %-14s %s' % (i.address, i.mnemonic, i.op_str))