#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""capstone Thumb-2 反汇编核心函数，标注 PLT stub 符号"""
import sys, io, struct
from capstone import *
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
SO = r"F:\apk逆向,测试\转转\_analysis\apk\lib\armeabi-v7a\libsignLib.so"
data = open(SO, "rb").read()

# PLT stub -> 符号 (来自 .rel.plt 映射): stub N @ 0x7334+N*12
def stub_sym(addr):
    tbl = {0x7334:0, 0x7340:1, 0x734c:2, 0x7358:3, 0x7364:4, 0x7370:5, 0x737c:6,
           0x7388:7, 0x7394:8, 0x73a0:9, 0x73ac:10, 0x73b8:11, 0x73c4:12,
           0x73d0:13, 0x73dc:14, 0x73e8:15, 0x73f4:16, 0x7400:17, 0x740c:18,
           0x7418:19, 0x7424:20, 0x7430:21}
    names = {0:'__cxa_finalize',1:'__cxa_atexit',2:'CallObjectMethod',3:'__cxa_begin_catch',
             4:'__cxa_end_catch',5:'__gxx_personality_v0',6:'__stack_chk_fail',7:'terminate',
             8:'getPackageName',9:'NewObject',10:'CallStaticObjectMethod',11:'new[]',
             12:'android_log_print',13:'getDigestedBytes',14:'toHex',15:'get_app_sign_sha1',
             16:'strcmp',17:'toBytes',18:'getDevID',19:'malloc',20:'__aeabi_idivmod',21:'getMD5'}
    if addr in tbl:
        return "PLT[%d]=%s" % (tbl[addr], names[tbl[addr]])
    return None

def disasm_range(start, end, label, thumb=True):
    off = start
    code = data[off:end]
    mode = CS_MODE_THUMB if thumb else CS_MODE_ARM
    md = Cs(CS_ARCH_ARM, mode)
    print("\n==== %s (%08x-%08x) ====" % (label, start, end))
    for i in md.disasm(code, start | (1 if thumb else 0)):
        s = stub_sym((i.address + 1) & ~1)
        extra = ("  ; -> " + s) if s else ""
        # 解析立即数加载（PC 相对）也标注
        print("  %08x: %-28s %s%s" % (i.address, i.mnemonic + " " + i.op_str, "", extra))

# 反汇编各函数
disasm_range(0x7a34, 0x7ec1, "get_app_sign_sha1 (0x7a34-0x7ec1)")
disasm_range(0x7f31, 0x7fa9, "toBytes (0x7f31-)")
disasm_range(0x7fa9, 0x804d, "getDigestedBytes (0x7fa9-)")
disasm_range(0x804d, 0x8121, "toHex (0x804d-)")
disasm_range(0x8121, 0x814d, "getMD5 (0x8121-)")
disasm_range(0x814d, 0x817c, "getDevID (0x814d-)")
disasm_range(0x817c, 0x82f9, "Java_getSign (0x817c-0x82f9)")