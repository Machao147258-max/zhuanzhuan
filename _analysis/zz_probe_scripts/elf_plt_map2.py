#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""精确映射 PLT stub 地址 -> 导入符号名"""
import sys, io, struct
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

SO = r"F:\apk逆向,测试\转转\_analysis\apk\lib\armeabi-v7a\libsignLib.so"
data = open(SO, "rb").read()
endian = '<'

# sections (from previous run)
# .dynsym addr=1f0 off=1f0 size=1690 (entsize 16 for 32bit)
# .dynstr off=1880 size=186a
# .rel.plt addr=7010 off=7010 size=310
# .plt addr=7320 off=7320 size=4ac
# .got addr=19dfc off=18dfc size=204
# .rel.dyn off=4818 size=27f8

def read_cstr(off):
    end = data.index(b'\x00', off)
    return data[off:end].decode('utf-8', 'replace')

# dynsym
dynstr_off = 0x1880
syms = []
for i in range(0x1690 // 16):
    off = 0x1f0 + i*16
    st_name, st_value, st_size = struct.unpack_from(endian+'III', data, off)
    st_info_, st_other_, st_shndx = struct.unpack_from(endian+'BBH', data, off+12)
    name = read_cstr(dynstr_off + st_name) if st_name else ''
    syms.append((name, st_value, st_shndx, st_info_, i))
print("dynsym total", len(syms))
# print exported/local defined syms with shndx=13 (.text) or 16 (.rodata)
print("\n=== defined syms (.text/.rodata) ===")
for name, val, shndx, info, i in syms:
    if shndx in (13, 16) and name:
        print("  %08x  %s" % (val, name))

# .rel.plt: r_offset(4) r_info(4); sym_idx = r_info>>8
relplt_off = 0x7010
relplt_size = 0x310
print("\n=== .rel.plt entries ===")
entries = []
for i in range(relplt_size // 8):
    off = relplt_off + i*8
    r_offset, r_info = struct.unpack_from(endian+'II', data, off)
    sym_idx = r_info >> 8
    typ = r_info & 0xff
    name = syms[sym_idx][0] if sym_idx < len(syms) else '?'
    entries.append((r_offset, sym_idx, name, typ, i))
    print("  rel#%02d r_offset=%08x sym=%d %-32s type=%d" % (i, r_offset, sym_idx, name, typ))

# PLT stubs: standard ARM plt: first 2 slots at 0x7320 (resolver + dummy). 
# Each stub at 0x7330 + i*16 corresponds to rel.plt entry i? Let's decode .plt bytes.
plt_off = 0x7320
plt_addr = 0x7320
print("\n=== .plt layout ===")
print("plt raw:")
raw = data[plt_off:plt_off+0x4ac]
for a in range(0, len(raw), 4):
    w = struct.unpack_from('<I', raw, a)[0]
    print("%08x: %08x" % (plt_addr+a, w))

# Build stub->entry mapping: each rel.plt entry i has got_slot = 0x19dfc + ...
# For ARM, the GOT slot for entry i is placed right after each stub. But simpler:
# stub addresses in code are 0x73e8 etc. Map via got slot values.
print("\n=== GOT slots (.rel.plt) ===")
for r_offset, sym_idx, name, typ, i in entries:
    got_val = struct.unpack_from('<I', data, 0x18dfc + (r_offset-0x19dfc))[0]
    print("got slot @%08x (=stub%02d): val=%08x name=%s" % (r_offset, i, got_val, name))