# -*- coding: utf-8 -*-
"""反汇编 getDevID 0x814c / toBytes / getMD5 / toBytes 相关子函数 + dump JNI 常量表。"""
import struct
from elftools.elf.elffile import ELFFile
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB

SO = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6\libsignLib.so"
_F = open(SO, 'rb')
elf = ELFFile(_F)

def va_to_file(va):
    for seg in elf.iter_segments():
        if seg['p_type'] == 'PT_LOAD':
            s, e = seg['p_vaddr'], seg['p_vaddr'] + seg['p_filesz']
            if s <= va < e:
                return seg['p_offset'] + (va - s)
    return None

def read_bytes(va, n):
    off = va_to_file(va)
    if off is None:
        return None
    _F.seek(off)
    return _F.read(n)

def dis(va, n, label):
    print(f"\n== {label} {va:#x} ==")
    b = read_bytes(va, n)
    if not b:
        print("  <unmapped>")
        return
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    for ins in md.disasm(b, va):
        print(f"  {ins.address:08x}: {ins.mnemonic:<9} {ins.op_str}")

# getDevID 0x814c (Thumb), toBytes 需找引用。之前 getSign 调用了 getDevID/toBytes/getMD5/idivmod
dis(0x814C, 96, "getDevID")
dis(0x0, 0, "")  # noop