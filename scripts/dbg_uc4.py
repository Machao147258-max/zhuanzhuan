# -*- coding: utf-8 -*-
"""逐一验证 Thumb-2 32bit 基本编码"""
import unicorn, unicorn.arm_const as ac
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB

md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
print("unicorn", unicorn.__version__)

TESTS = [
    ("movw r0,#1", "40f20100"),
    ("add.w r0,r1,r2", "01eb020 0".replace(" ", "")),
    ("ldr.w r0,[r1]", "d1f800 0".replace(" ", "")),
    ("push.w {r4-r11,lr}", "2de9f04f"),
    ("bl (32)", "00f0 00f8".replace(" ", "")),
    ("sub.w sp,sp,#0x10", "adf1100d".replace(" ", "")),
]

for name, hx in TESTS:
    try:
        code = bytes.fromhex(hx)
    except ValueError:
        print("  bad hex", name); continue
    ins = next(md.disasm(code, 0), None)
    print("%-22s bytes=%s  capstone=%s %s" % (name, hx, ins.mnemonic if ins else "?", ins.op_str if ins else ""))

    uc = unicorn.Uc(unicorn.UC_ARCH_ARM, unicorn.UC_MODE_THUMB)
    BASE = 0x10000000
    uc.mem_map(BASE, 0x1000)
    uc.mem_map(0x20000000, 0x100000)
    uc.mem_write(BASE, code + b"\x00" * 8)
    uc.reg_write(ac.UC_ARM_REG_SP, 0x20008000)
    uc.reg_write(ac.UC_ARM_REG_R1, 0x20001000)
    try:
        uc.emu_start(BASE, BASE + len(code), count=1)
        print("   -> OK")
    except unicorn.UcError as e:
        print("   -> FAIL", e)
