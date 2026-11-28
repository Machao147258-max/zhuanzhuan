# -*- coding: utf-8 -*-
"""最后一个确认: getDigestedBytes (0x7fa9) / toHex (0x804d) 内部; app_sing_str 初始化值; rodata 签名串。"""
import sys, struct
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

# 1) getDigestedBytes 0x7fa9 (164B)
dis(0x7fa9, 164, "getDigestedBytes")
# 2) toHex 0x804d (212B)
dis(0x804d, 212, "toHex")
# 3) app_sing_str .data @0x1A004 初始值
b = read_bytes(0x1A004, 8)
print(f"\napp_sing_str @0x1A004 init: {b.hex() if b else None}")
if b:
    ptr = struct.unpack('<I', b)[0]
    print(f"  -> points to {ptr:#x}")
    s = read_bytes(ptr, 48)
    print(f"  content: {s!r}" if s else "  unmapped")
# 4) rodata 签名串确认
for va in (0x14b40, 0x14b58, 0x14f60):
    s = read_bytes(va, 48)
    if s:
        print(f"rodata {va:#x}: {s!r}")
# 5) get_app_sign_sha1 尾部（0x7a35+1160）
dis(0x7ebd, 120, "get_app_sign_sha1 tail (0x7ebd-0x7f35)")