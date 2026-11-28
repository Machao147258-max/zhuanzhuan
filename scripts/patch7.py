# -*- coding: utf-8 -*-
import io
p = r'F:\apk逆向,测试\转转\scripts\qiling_sign.py'
s = io.open(p, encoding='utf-8').read()

# 1) 插入 _trace 方法（放在 def call_getsign 之前）
anchor = '    def call_getsign(self'
trace = '''    def _trace(self, lo, hi):
        import unicorn
        import unicorn.arm_const as ac
        R = ac.UC_ARM_REG_R0

        def cb(uc, addr, size, user):
            print("TR 0x%04x r0=0x%08x r1=0x%08x r2=0x%08x r3=0x%08x lr=0x%08x"
                  % (addr, uc.reg_read(R), uc.reg_read(R + 1), uc.reg_read(R + 2),
                     uc.reg_read(R + 3), uc.reg_read(ac.UC_ARM_REG_LR)))
        self.ql.uc.hook_add(unicorn.UC_HOOK_CODE, cb, None, self.base + lo, self.base + hi)

'''
assert anchor in s
s = s.replace(anchor, trace + anchor, 1)

# 2) call_getsign 开始时按需挂轨迹
old = '        cpsr0 = self.ql.uc.reg_read(ac.UC_ARM_REG_CPSR)'
new = '''        import os
        if os.environ.get("QTRACE"):
            self._trace(0x8180, 0x81C0)
        cpsr0 = self.ql.uc.reg_read(ac.UC_ARM_REG_CPSR)'''
assert old in s
s = s.replace(old, new, 1)
io.open(p, 'w', encoding='utf-8').write(s)
print("ok")
