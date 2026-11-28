#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ARM 反汇编 libsignLib.so 核心函数 + 字符串交叉引用"""
import sys, io, struct
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
from elftools.elf.elffile import ELFFile
from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM, CS_MODE_THUMB

SO = r"F:\apk逆向,测试\转转\_analysis\apk\lib\armeabi-v7a\libsignLib.so"
data = open(SO, "rb").read()
elf = ELFFile(open(SO, "rb"))

# 符号表
syms = {}
for sec in elf.iter_sections():
    if sec.name == ".symtab":
        for s in sec.iter_symbols():
            if s["st_value"]:
                syms[s["st_value"]] = s.name
print("=== 符号（含地址）===")
for addr in sorted(syms):
    if any(k in syms[addr] for k in ("getSign", "getMD5", "sha1", "toHex", "toBytes", "getDev", "getPackage", "Digested", "JNI")):
        print("  %08x  %s" % (addr, syms[addr]))

# 找到 .text 段虚拟地址
text_va, text_off = None, None
for sec in elf.iter_sections():
    if sec.name == ".text":
        text_va = sec["sh_addr"]
        text_off = sec["sh_offset"]
        print("\n.text va=%08x off=%08x size=%08x" % (text_va, text_off, sec["sh_size"]))

def disasm_range(va_start, va_end, mode=CS_MODE_ARM, label=""):
    print("\n==== %s (%08x-%08x) ====" % (label, va_start, va_end))
    md = Cs(CS_ARCH_ARM, mode)
    md.detail = False
    off = va_start - text_va + text_off
    size = va_end - va_start
    code = data[off:off + size]
    for ins in md.disasm(code, va_start):
        print("  %08x:  %-24s %s" % (ins.address, ins.mnemonic, ins.op_str))

# 关键函数
targets = [
    (0x817d, 0x82f9, "Java_getSign"),
    (0x7a35, 0x7ec1, "get_app_sign_sha1"),
    (0x8121, 0x814d, "getMD5"),
    (0x804d, 0x8121, "toHex"),
    (0x7fa9, 0x804d, "getDigestedBytes"),
    (0x7f31, 0x7fa9, "toBytes"),
    (0x7811, 0x78dd, "getPackageName"),
    (0x78dd, 0x7a35, "getPackageVersionName"),
    (0x814d, 0x817d, "getDevID"),
]
for va_s, va_e, lab in targets:
    disasm_range(va_s, va_e, CS_MODE_ARM, lab)
print("\nDONE")