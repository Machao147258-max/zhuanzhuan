# -*- coding: utf-8 -*-
"""定位 push.w reglist 触发异常的规律"""
import unicorn, unicorn.arm_const as ac
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)

VARIANTS = [
    ("push.w {r1-r11}", "2de90ffe"),
    ("push.w {r1-r12}", "2de91ffe"),
    ("push.w {r0-r11}", "2de90fff"),
    ("push.w {r4-r11,lr}", "2de94ff0"),
    ("push.w {r1-r10}", "2de97e0f"),  # placeholder
    ("stmdb sp!,{r1-r11}", "2de90ffe"),
]

for name, hx in VARIANTS:
    code = bytes.fromhex(hx)
    ins = next(md.disasm(code, 0), None)
    uc = unicorn.Uc(unicorn.UC_ARCH_ARM, unicorn.UC_MODE_THUMB)
    BASE = 0x10000000
    uc.mem_map(BASE, 0x1000, perms=7)
    uc.mem_map(0x20000000, 0x100000, perms=7)
    uc.mem_write(BASE, code + b"\x00" * 8)
    uc.reg_write(ac.UC_ARM_REG_SP, 0x20008000)
    uc.reg_write(ac.UC_ARM_REG_CPSR, 0x400001f3)
    try:
        uc.emu_start(BASE, BASE + 4, count=1)
        print("%-22s capstone=%-40s OK sp=0x%x" % (name, (ins.mnemonic + " " + ins.op_str) if ins else "?", uc.reg_read(ac.UC_ARM_REG_SP)))
    except unicorn.UcError as e:
        print("%-22s capstone=%-40s FAIL %s sp=0x%x" % (name, (ins.mnemonic + " " + ins.op_str) if ins else "?", e, uc.reg_read(ac.UC_ARM_REG_SP)))
