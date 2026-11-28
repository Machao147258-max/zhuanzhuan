# -*- coding: utf-8 -*-
"""同一条 push.w {r1-r11} 在不同 CPSR 模式下的执行结果"""
import unicorn, unicorn.arm_const as ac

code = b"\x2d\xe9\xfe\x0f"  # push.w {r1-r11}
MODES = {"SVC": 0x400001F3, "SYS": 0x400001DF, "USR": 0x400001D0,
         "ABT": 0x400001D7, "UND": 0x400001DB, "IRQ": 0x400001D2}

for name, cpsr in MODES.items():
    uc = unicorn.Uc(unicorn.UC_ARCH_ARM, unicorn.UC_MODE_THUMB)
    BASE = 0x10000000
    uc.mem_map(BASE, 0x1000, perms=7)
    uc.mem_map(0x20000000, 0x100000, perms=7)
    uc.mem_write(BASE, code + b"\x00\xbf" * 8)
    uc.reg_write(ac.UC_ARM_REG_SP, 0x20008000)
    for i in range(1, 11):
        uc.reg_write(ac.UC_ARM_REG_R0 + i, 0x11110000 + i)
    uc.reg_write(ac.UC_ARM_REG_CPSR, cpsr)
    hook = lambda u, a, s, us: None
    uc.hook_add(unicorn.UC_HOOK_CODE, hook)
    try:
        uc.emu_start(BASE, BASE + 4, count=1)
        print("%-4s cpsr=0x%08x OK sp=0x%x mem@0x20007fd4=%s"
              % (name, cpsr, uc.reg_read(ac.UC_ARM_REG_SP), uc.mem_read(0x20007FD4, 8).hex()))
    except unicorn.UcError as e:
        print("%-4s cpsr=0x%08x FAIL %s pc=0x%x sp=0x%x"
              % (name, cpsr, e, uc.reg_read(ac.UC_ARM_REG_PC), uc.reg_read(ac.UC_ARM_REG_SP)))
