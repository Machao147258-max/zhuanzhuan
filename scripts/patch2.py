# -*- coding: utf-8 -*-
"""打补丁：Thumb 启动方式 + _ret 强制 T 位"""
import io

p = r'F:\apk逆向,测试\转转\scripts\qiling_sign.py'
s = io.open(p, encoding='utf-8').read()

old_emu = '        self.ql.emu_start(fn, SENTINEL, count=max_insn)'
new_emu = ('        # unicorn 规定：ARM 下 Thumb 需 begin 地址 bit0=1\n'
           '        self.ql.uc.emu_start(fn | 1, SENTINEL, count=max_insn)')
assert old_emu in s
s = s.replace(old_emu, new_emu)

# _ret：写回 pc 后强制 CPSR.T=1，保证继续以 Thumb 解码
if 'def _ret(' in s:
    print("_ret exists")
io.open(p, 'w', encoding='utf-8').write(s)
print("patched emu_start")
