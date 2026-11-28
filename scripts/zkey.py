# -*- coding: utf-8 -*-
"""解析 libencryptlog.so 中 generateKey/getCipherKey 引用的全局字符串（.data 指针链）"""
import struct
from elftools.elf.elffile import ELFFile

SO = r'F:\apk逆向,测试\转转\native\libencryptlog.so'
e = ELFFile(open(SO, 'rb'))
segs = [(s['p_vaddr'], s['p_filesz'], s['p_offset']) for s in e.iter_segments() if s['p_type'] == 'PT_LOAD']

def rd(va, n):
    for v, sz, off in segs:
        if v <= va < v + sz:
            f = open(SO, 'rb'); f.seek(off + (va - v)); return f.read(n)
    return b""

def u32(va):
    return struct.unpack("<I", rd(va, 4))[0]

def cstr(va, n=128):
    b = rd(va, n)
    return b.split(b"\x00")[0]

def resolve(ptr_slot):
    a = u32(ptr_slot)
    print("  slot 0x%x -> 0x%x" % (ptr_slot, a))
    if a == 0:
        return
    p = u32(a)
    print("  *(0x%x) -> 0x%x  str=%r len=%d" % (a, p, cstr(p)[:120], len(cstr(p))))
    if p:
        print("  alt: direct str at 0x%x = %r" % (a, cstr(a)[:60]))

# generateKey: ldr r0,[pc,#0x50] @0xbc4 -> 0xbc8+0x50 = 0xc18 ; add pc(0xbc8)
print("generateKey global:")
resolve((0x0bc4 + 4) + 0x50 + 0x0bc4 + 4)

# getCipherKey: 见反汇编 ldr r0,[pc,#0x64] / ldr r3,[pc,#0x48]
print("getCipherKey global A:")
resolve((0x0c24 + 4) + 0x64 + 0x0c24 + 4)
