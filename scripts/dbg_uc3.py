# -*- coding: utf-8 -*-
"""用 ctl_set_cpu_model 验证 Thumb-2 是否依赖 CPU 型号"""
import unicorn, unicorn.arm_const as ac

print("unicorn", unicorn.__version__)
print("has ctl_set_cpu_model:", hasattr(unicorn.Uc, "ctl_set_cpu_model"))
print("CORTEX_A15 const:", getattr(ac, "UC_CPU_ARM_CORTEX_A15", None))

CODE = bytes.fromhex("f0b503af2de9fe0f6ab10e46194615460446fff72ce930b1")
BASE = 0x10000000

for model in [None, getattr(ac, "UC_CPU_ARM_CORTEX_A15", None),
              getattr(ac, "UC_CPU_ARM_CORTEX_A9", None),
              getattr(ac, "UC_CPU_ARM_ANY", None)]:
    uc = unicorn.Uc(unicorn.UC_ARCH_ARM, unicorn.UC_MODE_THUMB)
    tag = "default" if model is None else "model=%s" % model
    if model is not None:
        try:
            uc.ctl_set_cpu_model(model)
        except Exception as e:
            print("  set model %s failed: %s" % (tag, e)); continue
    uc.mem_map(BASE, 0x1000)
    uc.mem_write(BASE, CODE)
    uc.mem_map(0x20000000, 0x10000)
    uc.reg_write(ac.UC_ARM_REG_SP, 0x20008000)
    uc.reg_write(ac.UC_ARM_REG_R0, 0x40000000)
    uc.reg_write(ac.UC_ARM_REG_R2, 0x8888)
    uc.reg_write(ac.UC_ARM_REG_R3, 0x9999)
    uc.reg_write(ac.UC_ARM_REG_CPSR, 0x400001f3)
    n = [0]
    uc.hook_add(unicorn.UC_HOOK_CODE, lambda uc, a, s, u: n.__setitem__(0, n[0] + 1))
    try:
        uc.emu_start(BASE, BASE + 5 * 2, count=6)
        print("  %-24s OK insns=%d pc=0x%x" % (tag, n[0], uc.reg_read(ac.UC_ARM_REG_PC)))
    except unicorn.UcError as e:
        print("  %-24s FAIL %s (insns=%d pc=0x%x)" % (tag, e, n[0], uc.reg_read(ac.UC_ARM_REG_PC)))
