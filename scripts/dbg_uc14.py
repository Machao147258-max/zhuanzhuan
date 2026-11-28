# -*- coding: utf-8 -*-
import unicorn, unicorn.arm_const as ac

for mode, cpsr_w in ((unicorn.UC_MODE_THUMB, None),
                     (unicorn.UC_MODE_THUMB, 0x000000F3),
                     (unicorn.UC_MODE_ARM, 0x000000F3),
                     (unicorn.UC_MODE_THUMB, 0x0000003F)):
    uc = unicorn.Uc(unicorn.UC_ARCH_ARM, mode)
    BASE = 0x10000000
    uc.mem_map(BASE, 0x1000, perms=7)
    uc.mem_map(0x20000000, 0x100000, perms=7)
    uc.mem_write(BASE, b"\xf0\xb5\x00\xbf\x00\xbf\x00\xbf")
    if cpsr_w is not None:
        uc.reg_write(ac.UC_ARM_REG_CPSR, cpsr_w)
    uc.reg_write(ac.UC_ARM_REG_SP, 0x20008000)
    cpsr_r = uc.reg_read(ac.UC_ARM_REG_CPSR)
    log = []
    def on_code(u, a, s, us):
        log.append(s)
        if len(log) >= 3:
            u.emu_stop()
    uc.hook_add(unicorn.UC_HOOK_CODE, on_code)
    try:
        uc.emu_start(BASE, 0, count=0)
        err = "-"
    except unicorn.UcError as e:
        err = str(e)
    print("mode=%-5s wrote=%-10s cpsr_read=0x%08x sizes=%s sp=0x%x err=%s"
          % ("THUMB" if mode == unicorn.UC_MODE_THUMB else "ARM",
             hex(cpsr_w) if cpsr_w is not None else "none",
             cpsr_r, log, uc.reg_read(ac.UC_ARM_REG_SP), err))
