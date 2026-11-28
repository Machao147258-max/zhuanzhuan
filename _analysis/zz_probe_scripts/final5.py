# -*- coding: utf-8 -*-
"""dump rodata 0x14d40-0x14f60 字符串区完整 ASCII。"""
import struct
from elftools.elf.elffile import ELFFile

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

b = read_bytes(0x14d30, 0x14f80 - 0x14d30)
print(f"dump 0x14d30..0x14f80 ({len(b)}B)")
# 分段打印可打印 ASCII 字符串
cur = []
out = []
for i, c in enumerate(b):
    if 32 <= c < 127:
        cur.append(chr(c))
    else:
        if cur:
            s = ''.join(cur)
            if len(s) >= 3:
                out.append((0x14d30 + i - len(cur), s))
            cur = []
if cur:
    s = ''.join(cur)
    if len(s) >= 3:
        out.append((0x14d30 + len(b) - len(cur), s))
for va, s in out:
    print(f"  {va:#x}: {s!r}")