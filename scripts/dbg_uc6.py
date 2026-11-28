# -*- coding: utf-8 -*-
"""push.w reglist 组合测试（正确小端字节序）"""
import unicorn, unicorn.arm_const as ac
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)

CASES = [0x0FFE, 0x4FF0, 0x1FFE, 0x0FFC, 0x07FE, 0x03FE, 0x0800, 0x4000, 0x0FFE]
for reglist in CASES:
    code = b"\x2d\xe9" + reglist.to_bytes(2, "little")
    ins = next(md.disasm(code, 0), None)
    uc = unicorn.Uc(unicorn.UC_ARCH_ARM, unicorn.UC_MODE_THUMB)
    BASE = 0x10000000
    uc.mem_map(BASE, 0x1000, perms=7)
    uc.mem_map(0x20000000, 0x100000, perms=7)
    uc.mem_write(BASE, code + b"\x00\xbf" * 4)
    uc.reg_write(ac.UC_ARM_REG_SP, 0x20008000)
    uc.reg_write(ac.UC_ARM_REG_CPSR, 0x400001f3)
    try:
        uc.emu_start(BASE, BASE + 4, count=1)
        st = "OK  sp=0x%x" % uc.reg_read(ac.UC_ARM_REG_SP)
    except unicorn.UcError as e:
        st = "FAIL %s" % e
    print("reglist=0x%04x capstone=%-42s %s" % (reglist, (ins.mnemonic + " " + ins.op_str) if ins else "?", st))
