# -*- coding: utf-8 -*-
"""反汇编 libdu.so JNI_OnLoad (0x9c5f5)，追踪动态注册的 Java 方法名"""
from elftools.elf.elffile import ELFFile
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_ARM
import re

path = r'F:\apk逆向,测试\转转\native\libdu.so'
e = ELFFile(open(path, 'rb'))
allsec = list(e.iter_sections())
text = e.get_section_by_name('.text') if e.get_section_by_name('.text') else None

# 加载整个文件镜像到内存（按段的 p_vaddr）
import mmap
raw = open(path, 'rb').read()

# JNI_OnLoad 在 0x9c5f5 (thumb)
jni_va = 0x9c5f5
# 找到包含该 VA 的段
seg = None
for s in e.iter_segments():
    vaddr = s['p_vaddr']
    off = s['p_offset']
    filesz = s['p_filesz']
    if vaddr <= jni_va < vaddr + filesz:
        seg = (off, vaddr, filesz)
        break
print('segment:', seg)

# 反汇编 JNI_OnLoad 前 300 条指令（thumb），抓字符串引用
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
md.detail = True

# 收集 .rodata 里的字符串 VA 表（用于解析 ldr 后的常量）
rodata = e.get_section_by_name('.rodata')
str_map = {}
if rodata:
    ro_start = rodata['sh_addr']
    ro_data = rodata.data()
    for m in re.finditer(rb'[\x20-\x7e]{4,80}', ro_data):
        off = m.start()
        str_map[ro_start + off] = m.group(0).decode(errors='replace')

code = raw[seg[0] + (jni_va - seg[1]): seg[0] + (jni_va - seg[1]) + 4000]
out = []
for insn in md.disasm(code, jni_va):
    out.append(insn)
    if len(out) > 180:
        break

print('=== JNI_OnLoad 反汇编 (%d insn) ===' % len(out))
for insn in out[:120]:
    txt = insn.mnemonic + ' ' + insn.op_str
    # 抓 ldr/ldrb 后的 rodata 字符串
    show = '  %08x  %-28s | %s' % (insn.address, txt, '')
    for op in insn.operands:
        if op.type == 2:  # IMM
            imm = op.imm
            for sv, st in str_map.items():
                if abs(imm - sv) < 0x1000:
                    pass
    print(show)
    # ldr rX, =str 形式（thumb: ldr r0, [pc, #imm]）
    if insn.mnemonic.startswith('ldr') and '#0x' in insn.op_str:
        # 解析立即数 -> 看是否指向 rodata 字符串
        mm = re.search(r'#(0x[0-9a-fA-F]+)', insn.op_str)
        if mm:
            imm = int(mm.group(1), 16)
            for sv, st in str_map.items():
                if sv - 8 <= imm <= sv + 8:
                    print('        ^^^ str: %r' % st[:80])
                    break