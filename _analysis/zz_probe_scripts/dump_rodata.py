#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""dump 各 section 的字符串常量 (.rodata/.data.rel.ro)"""
import sys, io, struct
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
SO = r"F:\apk逆向,测试\转转\_analysis\apk\lib\armeabi-v7a\libsignLib.so"
data = open(SO, "rb").read()
endian='<'
# sections: name, addr, off, size (从 elf 解析)
def secinfo():
    e_shoff, = struct.unpack_from('<I', data, 32)
    e_shentsize, = struct.unpack_from('<H', data, 46)
    e_shnum, = struct.unpack_from('<H', data, 48)
    e_shstrndx, = struct.unpack_from('<H', data, 50)
    shstr_off, shstr_size = None, None
    secs = []
    for i in range(e_shnum):
        off = e_shoff + i*e_shentsize
        sh_name, sh_type = struct.unpack_from('<II', data, off)
        sh_flags, sh_addr, sh_offset, sh_size = struct.unpack_from('<IIII', data, off+8)
        sh_link, sh_info = struct.unpack_from('<II', data, off+24)
        if i == e_shstrndx:
            shstr_off, shstr_size = sh_offset, sh_size
        secs.append((sh_name, sh_type, sh_flags, sh_addr, sh_offset, sh_size, sh_link, sh_info))
    names = []
    for sh_name, *_ in secs:
        end = data.index(b'\x00', shstr_off + sh_name)
        names.append(data[shstr_off+sh_name:end].decode('utf-8','replace'))
    return [(names[i],) + secs[i][1:] for i in range(len(secs))]

secs = secinfo()
print("=== sections ===")
for s in secs:
    print("%-16s type=%d addr=%08x off=%08x size=%08x" % (s[0], s[1], s[2], s[3], s[4]))

def dump_strings(secname, minlen=4):
    for nm, tp, addr, off, size, lnk, inf in secs:
        if nm == secname:
            print("\n=== strings in %s (addr %08x) ===" % secname)
            i = off
            end = off + size
            while i < end - minlen:
                c = data[i]
                if 0x20 <= c < 0x7f:
                    j = i
                    while j < end and 0x20 <= data[j] < 0x7f:
                        j += 1
                    if j - i >= minlen:
                        print("  %08x: %r" % (addr + (i-off), data[i:j].decode('ascii')))
                    i = j
                else:
                    i += 1

for s in ('rodata','.rodata','data.rel.ro','.data.rel.ro','data','.data'):
    dump_strings(s)