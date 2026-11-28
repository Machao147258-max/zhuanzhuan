# -*- coding: utf-8 -*-
import io
p = r'F:\apk逆向,测试\转转\scripts\qiling_sign.py'
s = io.open(p, encoding='utf-8').read()

old = '''    def h_strcmp(self):
        a = self.reg_read("r0")
        b = self.reg_read("r1")
        sa = self.ql.mem.string(a) or ""
        sb = self.ql.mem.string(b) or ""
        r = 0 if sa == sb else (1 if sa > sb else -1)
        self.jni_log.append("strcmp(%r,%r)=%d" % (sa[:16], sb[:16], r))
        self._ret(r & 0xFFFFFFFF)'''
new = '''    def _rdstr(self, addr):
        base = self.ql.loader.load_address
        for cand in (addr, base + addr):
            try:
                s = self.ql.mem.string(cand)
                if s:
                    return s, cand
            except Exception:
                pass
        return "", addr

    def h_strcmp(self):
        a = self.reg_read("r0")
        b = self.reg_read("r1")
        sa, aa = self._rdstr(a)
        sb, bb = self._rdstr(b)
        r = 0 if sa == sb else (1 if sa > sb else -1)
        self.jni_log.append("strcmp(0x%x=%r, 0x%x=%r)=%d" % (a, sa[:24], b, sb[:24], r))
        self._ret(r & 0xFFFFFFFF)'''
assert old in s
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)
print("ok")
