# -*- coding: utf-8 -*-
"""给主脚本加一个可选的 Thumb 指令轨迹（QTRACE=1）"""
import io
p = r'F:\apk逆向,测试\转转\scripts\qiling_sign.py'
s = io.open(p, encoding='utf-8').read()

anchor = '    def run(self, target, max_insn=200000):'
add = '''    def add_trace(self, lo, hi):
        """QTRACE=1 时打印 [lo,hi) 区间的寄存器轨迹"""
        import os
        if not os.environ.get("QTRACE"):
            return
        import unicorn
        import unicorn.arm_const as ac
        R = ac.UC_ARM_REG_R0

        def cb(uc, addr, size, user):
            print("TR 0x%04x r0=0x%08x r1=0x%08x r2=0x%08x r3=0x%08x lr=0x%08x sp=0x%08x"
                  % (addr, uc.reg_read(R), uc.reg_read(R + 1), uc.reg_read(R + 2),
                     uc.reg_read(R + 3), uc.reg_read(ac.UC_ARM_REG_LR),
                     uc.reg_read(ac.UC_ARM_REG_SP)))
        self.ql.uc.hook_add(unicorn.UC_HOOK_CODE, cb, None, self.base + lo, self.base + hi)

'''
assert anchor in s
s = s.replace(anchor, add + anchor, 1)
io.open(p, 'w', encoding='utf-8').write(s)
print("ok")
