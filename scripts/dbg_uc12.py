# -*- coding: utf-8 -*-
"""CPSR 先写、SP 后写 —— 验证 bank 关系"""
import unicorn, unicorn.arm_const as ac

for name, code in (("push16", b"\xf0\xb5"), ("push.w", b"\x2d\xe9\xfe\x0f")):
    for cpsr in (0x0000003F, 0x000000F3, 0x000001F3, 0x00000013 | 0x20):
        uc = unicorn.Uc(unicorn.UC_ARCH_ARM, unicorn.UC_MODE_THUMB)
        BASE = 0x10000000
        uc.mem_map(BASE, 0x1000, perms=7)
        uc.mem_map(0x20000000, 0x100000, perms=7)
        uc.mem_write(BASE, code + b"\x00\xbf" * 8)
        uc.reg_write(ac.UC_ARM_REG_CPSR, cpsr)          # 先写 CPSR
        uc.reg_write(ac.UC_ARM_REG_SP, 0x20008000)      # 再写 SP（当前 bank）
        for i in range(0, 12):
            uc.reg_write(ac.UC_ARM_REG_R0 + i, 0x11110000 + i)
        try:
            uc.emu_start(BASE, BASE + len(code), count=1)
            sp = uc.reg_read(ac.UC_ARM_REG_SP)
            print("%-7s cpsr=0x%08x OK sp=0x%x delta=%d" % (name, cpsr, sp, 0x20008000 - sp))
        except unicorn.UcError as e:
            print("%-7s cpsr=0x%08x FAIL %s" % (name, cpsr, e))
