# -*- coding: utf-8 -*-
"""矩阵：reglist x cpsr，定位 exception 触发条件"""
import unicorn, unicorn.arm_const as ac

CASES = [0x4FF0, 0x0FFE, 0x0FF0, 0x4FFE, 0x40FE, 0x0FFC, 0x4F00, 0x03FE]
CPSRS = {"T+F/M=svc": 0x000000F3, "T/M=svc": 0x00000033}

for cname, cpsr in CPSRS.items():
    print("== cpsr=%s (0x%08x)" % (cname, cpsr))
    for reglist in CASES:
        uc = unicorn.Uc(unicorn.UC_ARCH_ARM, unicorn.UC_MODE_THUMB)
        BASE = 0x10000000
        uc.mem_map(BASE, 0x1000, perms=7)
        uc.mem_map(0x20000000, 0x100000, perms=7)
        uc.mem_write(BASE, b"\x2d\xe9" + reglist.to_bytes(2, "little") + b"\x00\xbf" * 8)
        uc.reg_write(ac.UC_ARM_REG_SP, 0x20008000)
        uc.reg_write(ac.UC_ARM_REG_CPSR, cpsr)
        try:
            uc.emu_start(BASE, BASE + 4, count=1)
            st = "OK   sp=0x%x" % uc.reg_read(ac.UC_ARM_REG_SP)
        except unicorn.UcError as e:
            st = "FAIL %s" % e
        print("  reglist=0x%04x %s" % (reglist, st))
