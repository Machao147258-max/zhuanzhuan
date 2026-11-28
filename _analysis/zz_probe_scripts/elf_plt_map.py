#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""解析 libsignLib.so 的 ELF 导入表(.rel.plt/.dynsym/.plt)，映射 PLT stub 地址 -> 导入符号名"""
import sys, io, struct, subprocess
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

SO = r"F:\apk逆向,测试\转转\_analysis\apk\lib\armeabi-v7a\libsignLib.so"
data = open(SO, "rb").read()

# ELF header
magic = data[:4]
assert magic == b'\x7fELF', magic
is64 = data[4] == 2
endian = '<' if data[5] == 1 else '>'
print("ELF", "64" if is64 else "32", "endian", endian)

if not is64:
    # Elf32_Ehdr
    e_shoff, = struct.unpack_from(endian+'I', data, 32)         # section header offset
    e_shentsize, = struct.unpack_from(endian+'H', data, 46)
    e_shnum, = struct.unpack_from(endian+'H', data, 48)
    e_shstrndx, = struct.unpack_from(endian+'H', data, 50)
else:
    e_shoff, = struct.unpack_from(endian+'Q', data, 40)
    e_shentsize, = struct.unpack_from(endian+'H', data, 58)
    e_shnum, = struct.unpack_from(endian+'H', data, 60)
    e_shstrndx, = struct.unpack_from(endian+'H', data, 62)

def sec_info(i):
    off = e_shoff + i*e_shentsize
    if not is64:
        sh_name, sh_type = struct.unpack_from(endian+'II', data, off)
        sh_flags, sh_addr, sh_offset, sh_size = struct.unpack_from(endian+'IIII', data, off+8)
        sh_link, sh_info = struct.unpack_from(endian+'II', data, off+24)
        return sh_name, sh_type, sh_flags, sh_addr, sh_offset, sh_size, sh_link, sh_info
    sh_name, sh_type = struct.unpack_from(endian+'II', data, off)
    sh_flags, sh_addr, sh_offset, sh_size = struct.unpack_from(endian+'QQQQ', data, off+8)
    sh_link, sh_info = struct.unpack_from(endian+'II', data, off+40)
    return sh_name, sh_type, sh_flags, sh_addr, sh_offset, sh_size, sh_link, sh_info

shstr_off, shstr_size = 0, 0
for i in range(e_shnum):
    n, t, f, a, o, s, lnk, inf = sec_info(i)
    if i == e_shstrndx:
        shstr_off, shstr_size = o, s
        break

def sec_name(i):
    n, *_ = sec_info(i)
    off = shstr_off + n
    end = data.index(b'\x00', off)
    return data[off:end].decode('utf-8', 'replace')

secs = {}
for i in range(e_shnum):
    nm = sec_name(i)
    _, t, f, a, o, s, lnk, inf = sec_info(i)
    secs[nm] = dict(type=t, addr=a, off=o, size=s, link=lnk, info=inf, idx=i)
    print("sec", i, nm, "type", t, "addr=%08x" % a, "off=%08x" % o, "size=%08x" % s, "link", lnk, "info", inf)

# .dynsym
dynsym = secs.get('.dynsym'); dynstr = secs.get('.dynstr')
if dynsym:
    entsize = 16 if not is64 else 24
    syms = []
    for i in range(dynsym['size'] // entsize):
        off = dynsym['off'] + i*entsize
        if not is64:
            st_name, st_value, st_size = struct.unpack_from(endian+'III', data, off)
            st_info_, st_other_, st_shndx = struct.unpack_from(endian+'BBH', data, off+12)
        else:
            st_name, st_info_, st_other_, st_shndx = struct.unpack_from(endian+'IBBH', data, off)
            st_value, st_size = struct.unpack_from(endian+'QQ', data, off+8)
        try:
            s_end = data.index(b'\x00', dynstr['off']+st_name)
            name = data[dynstr['off']+st_name:s_end].decode('utf-8', 'replace')
        except Exception:
            name = '?'
        bind = st_info_ >> 4; typ = st_info_ & 0xf
        syms.append((name, st_value, st_shndx, bind, typ, i))
    print("\n=== .dynsym ===")
    for name, val, shndx, bind, typ, i in syms:
        if name:
            print(i, name, "val=%08x" % val, "shndx=%d" % shndx, "bind", bind, "type", typ)

# .rel.plt / .rela.plt
for rn in ('.rel.plt', '.rela.plt', '.rel.dyn', '.rela.dyn'):
    sec = secs.get(rn)
    if not sec: continue
    print("\n=== %s ===" % rn)
    tab = secs.get('.dynsym'); slab = secs.get('.dynstr')
    if sec['type'] == 4:   # SHT_RELA
        ents = 12 if not is64 else 24
        for i in range(sec['size'] // ents):
            off = sec['off'] + i*ents
            if not is64:
                r_offset, r_info = struct.unpack_from(endian+'II', data, off)
                r_addend, = struct.unpack_from(endian+'i', data, off+8)
            else:
                r_offset, r_info, r_addend = struct.unpack_from(endian+'QQq', data, off)
            sym_idx = r_info >> (8 if not is64 else 32)
            typ = r_info & 0xff
            name = syms[sym_idx][0] if sym_idx < len(syms) else '?'
            print("off=%08x plt=%08x sym=%d %s type=%d add=%d" % (r_offset, r_offset+8, sym_idx, name, typ, r_addend))
    else:  # SHT_REL
        ents = 8 if not is64 else 16
        for i in range(sec['size'] // ents):
            off = sec['off'] + i*ents
            if not is64:
                r_offset, r_info = struct.unpack_from(endian+'II', data, off)
            else:
                r_offset, r_info = struct.unpack_from(endian+'QQ', data, off)
            sym_idx = r_info >> (8 if not is64 else 32)
            typ = r_info & 0xff
            if typ in (2, 4) and r_offset < 0x10000:  # JMP_SLOT, GLOB_DAT for stubs
                name = syms[sym_idx][0] if sym_idx < len(syms) else '?'
                print("rel@%08x -> stub_addr=%08x sym=%d %s type=%d" % (r_offset, r_offset+8, sym_idx, name, typ))

# try objdump readelf fallback
print("\n=== readelf ===")
try:
    r = subprocess.run(["readelf", "-rW", SO], capture_output=True, text=True)
    print(r.stdout[:4000])
except Exception as e:
    print("readelf err", e)