#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ARM Thumb-2 反汇编修正：符号地址低bit=1表示Thumb，入口=addr & ~1"""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
from elftools.elf.elffile import ELFFile
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB

SO = r"F:\apk逆向,测试\转转\_analysis\apk\lib\armeabi-v7a\libsignLib.so"
data = open(SO, "rb").read()
elf = ELFFile(open(SO, "rb"))

text_va, text_off = None, None
for sec in elf.iter_sections():
    if sec.name == ".text":
        text_va = sec["sh_addr"]; text_off = sec["sh_offset"]
        print("text va=%x off=%x" % (text_va, text_off))

def disasm_range(va_start, va_end, label=""):
    va_start &= ~1
    print("\n==== %s (%08x-%08x) ====" % (label, va_start, va_end))
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    md.detail = False
    off = va_start - text_va + text_off
    size = va_end - va_start
    code = data[off:off + size]
    n = 0
    for ins in md.disasm(code, va_start):
        print("  %08x:  %-26s %s" % (ins.address, ins.mnemonic, ins.op_str))
        n += 1
        if n > 200:
            print("  ... (truncated)")
            break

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
    disasm_range(va_s, va_e, lab)
print("\nDONE")