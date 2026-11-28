# -*- coding: utf-8 -*-
"""SYS 模式下验证 push.w {r1-r11} 真正生效"""
import unicorn, unicorn.arm_const as ac

code_push = b"\x2d\xe9\xfe\x0f"        # push.w {r1-r11}
code_push16 = b"\xf0\xb5"              # push {r4,r5,r6,r7,lr}

for name, code in (("push16", code_push16), ("push.w", code_push)):
    for cpsr in (0x0000003F, 0x000000F3, 0x0000013F):
        uc = unicorn.Uc(unicorn.UC_ARCH_ARM, unicorn.UC_MODE_THUMB)
        BASE = 0x10000000
        uc.mem_map(BASE, 0x1000, perms=7)
        uc.mem_map(0x20000000, 0x100000, perms=7)
        uc.mem_write(BASE, code + b"\x00\xbf" * 8)
        uc.reg_write(ac.UC_ARM_REG_SP, 0x20008000)
        for i in range(0, 12):
            uc.reg_write(ac.UC_ARM_REG_R0 + i, 0x11110000 + i)
        uc.reg_write(ac.UC_ARM_REG_CPSR, cpsr)
        try:
            uc.emu_start(BASE, BASE + len(code), count=1)
            sp = uc.reg_read(ac.UC_ARM_REG_SP)
            print("%-7s cpsr=0x%08x OK sp=0x%x (delta=%d) mem=0x%x"
                  % (name, cpsr, sp, 0x20008000 - sp, int.from_bytes(uc.mem_read(sp, 4), "little")))
        except unicorn.UcError as e:
            print("%-7s cpsr=0x%08x FAIL %s" % (name, cpsr, e))
