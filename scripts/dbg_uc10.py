# -*- coding: utf-8 -*-
"""定位 CPSR 具体哪一位导致 push.w 异常（带指令计数确认真的执行了）"""
import unicorn, unicorn.arm_const as ac

CASES = [0x000000F3, 0x400000F3, 0x000001F3, 0x400001F3, 0x00000233, 0x800000F3]
code = b"\x2d\xe9\xfe\x0f" + b"\x00\xbf" * 8

for cpsr in CASES:
    uc = unicorn.Uc(unicorn.UC_ARCH_ARM, unicorn.UC_MODE_THUMB)
    BASE = 0x10000000
    uc.mem_map(BASE, 0x1000, perms=7)
    uc.mem_map(0x20000000, 0x100000, perms=7)
    uc.mem_write(BASE, code)
    uc.reg_write(ac.UC_ARM_REG_SP, 0x20008000)
    uc.reg_write(ac.UC_ARM_REG_CPSR, cpsr)
    n = [0]
    pcs = []
    def h(u, a, s, us):
        n[0] += 1
        pcs.append(a)
    uc.hook_add(unicorn.UC_HOOK_CODE, h)
    try:
        uc.emu_start(BASE, BASE + 4, count=1)
        print("cpsr=0x%08x OK insns=%d pcs=%s sp=0x%x" % (cpsr, n[0], [hex(p) for p in pcs], uc.reg_read(ac.UC_ARM_REG_SP)))
    except unicorn.UcError as e:
        print("cpsr=0x%08x FAIL %s insns=%d pcs=%s" % (cpsr, e, n[0], [hex(p) for p in pcs]))
