# -*- coding: utf-8 -*-
import io
p = r'F:\apk逆向,测试\转转\scripts\qiling_sign.py'
s = io.open(p, encoding='utf-8').read()
old = '''    def h_appsign(self):
        self.jni_log.append("get_app_sign_sha1() -> 0x%x" % self.p_sha1)
        self._ret(self.p_sha1)'''
new = '''    def h_appsign(self):
        val = self.p_sha1
        if val < self.base:          # 记录的是镜像内 VA，需要绝对化
            val = self.base + val
        self.jni_log.append("get_app_sign_sha1() -> 0x%x" % val)
        self._ret(val)'''
assert old in s
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)
print("ok")
