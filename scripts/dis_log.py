# -*- coding: utf-8 -*-
import os
from capstone import *
from elftools.elf.elffile import ELFFile
B = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\bins'
p = os.path.join(B, 'libencryptlog.so')
d = open(p, 'rb').read()
with open(p, 'rb') as f:
    e = ELFFile(f)
    text = e.get_section_by_name('.text')
    addr = text['sh_addr']; off = text['sh_offset']
    ro = e.get_section_by_name('.rodata')
    print('text 0x%x-0x%x, rodata 0x%x-0x%x' % (text['sh_addr'], text['sh_addr']+text['sh_size'], ro['sh_addr'], ro['sh_addr']+ro['sh_size']))
# 找 DER hex 字符串位置
hexs = b'3082021d30820186a003020102020455a5f3b5300d06092a864886f70d01010505003053310b300906035504061302383631'
idx = d.find(hexs)
print('DER hex found at file offset:', idx, 'vaddr:', hex(idx + 0) )
# rodata vaddr base 近似：用偏移-文本基址差不好，直接用 ELF 段映射
seg = None
with open(p, 'rb') as f:
    e = ELFFile(f)
    for seg in e.iter_segments():
        if seg['p_type'] == 'PT_LOAD' and seg['p_offset'] <= idx < seg['p_offset'] + seg['p_filesz']:
            print('in segment vaddr base 0x%x -> DER vaddr 0x%x' % (seg['p_vaddr'], seg['p_vaddr'] + (idx - seg['p_offset'])))
            break
# 反汇编 Thumb-2
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB + CS_MODE_LITTLE_ENDIAN)
md.detail = True
def disasm_range(start_off, end_off, label):
    print('----- %s (file 0x%x-0x%x) -----' % (label, start_off, end_off))
    code = d[start_off:end_off]
    for i in md.disasm(code, 0x0):
        pass
# 直接按 vaddr 映射到 file off：text vaddr 起点
t_start_v = text['sh_addr']; t_start_o = text['sh_offset']
fns = [('checkSignature', 0x92d, 0x92d+448), ('generateKey', 0xbad, 0xbad+112), ('createEntity', 0xaed, 0xaed+192), ('getCipherKey', 0xc1d, 0xc1d+132)]
for name, s, eend in fns:
    so = t_start_o + (s - t_start_v)
    eo = t_start_o + (eend - t_start_v)
    code = d[so:eo]
    print('==== %s vaddr 0x%x-0x%x (%d bytes) ====' % (name, s, eend, len(code)))
    for ins in md.disasm(code, s):
        print('  0x%08x  %-28s %s' % (ins.address, ins.mnemonic, ins.op_str))