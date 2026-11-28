# -*- coding: utf-8 -*-
"""修正地址反汇编 libdu JNI_OnLoad"""
from elftools.elf.elffile import ELFFile
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB

path = r'F:\apk逆向,测试\转转\native\libdu.so'
e = ELFFile(open(path, 'rb'))

# 从 dynsym 拿 JNI_OnLoad 的 st_value/size
dynsym = e.get_section_by_name('.dynsym')
for s in dynsym.iter_symbols():
    if s.name in ('JNI_OnLoad', 'JNI_UnOnload'):
        print('%s value=0x%x size=%d' % (s.name, s['st_value'], s['st_size']))

raw = open(path, 'rb').read()
seg = None
for s in e.iter_segments():
    if s['p_vaddr'] <= 0x9c5f4 < s['p_vaddr'] + s['p_filesz']:
        seg = (s['p_offset'], s['p_vaddr'], s['p_filesz'])
        break
print('segment:', seg)

md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
code = raw[seg[0] + (0x9c5f4 - seg[1]): seg[0] + (0x9c5f4 - seg[1]) + 1200]
print('=== JNI_OnLoad @0x9c5f4 (thumb) ===')
for insn in md.disasm(code, 0x9c5f4):
    print('  %08x  %-26s %s' % (insn.address, insn.mnemonic + ' ' + insn.op_str, ''))
    if insn.address > 0x9c5f4 + 0x400:
        break