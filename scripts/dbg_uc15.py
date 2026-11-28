# -*- coding: utf-8 -*-
"""unicorn 的 Thumb：begin 地址置位 bit0 是否生效"""
import unicorn, unicorn.arm_const as ac

print("mode const THUMB =", unicorn.UC_MODE_THUMB, "ARM =", unicorn.UC_MODE_ARM)

for begin_odd in (False, True):
    uc = unicorn.Uc(unicorn.UC_ARCH_ARM, unicorn.UC_MODE_ARM)
    BASE = 0x10000000
    uc.mem_map(BASE, 0x1000, perms=7)
    uc.mem_map(0x20000000, 0x100000, perms=7)
    uc.mem_write(BASE, b"\xf0\xb5\x00\xbf\x00\xbf" + b"\x00\xbf" * 4)
    uc.reg_write(ac.UC_ARM_REG_SP, 0x20008000)
    log = []
    def on_code(u, a, s, us):
        log.append((hex(a), s))
        if len(log) >= 4:
            u.emu_stop()
    uc.hook_add(unicorn.UC_HOOK_CODE, on_code)
    begin = BASE | 1 if begin_odd else BASE
    try:
        uc.emu_start(begin, 0, count=0)
        err = "-"
    except unicorn.UcError as e:
        err = str(e)
    print("begin=0x%x sizes=%s sp=0x%x cpsr=0x%x err=%s"
          % (begin, log, uc.reg_read(ac.UC_ARM_REG_SP), uc.reg_read(ac.UC_ARM_REG_CPSR), err))
