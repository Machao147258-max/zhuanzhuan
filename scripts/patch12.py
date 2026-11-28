# -*- coding: utf-8 -*-
import io
p = r'F:\apk逆向,测试\转转\scripts\qiling_sign.py'
s = io.open(p, encoding='utf-8').read()

old = '''    def alloc(self, n, align=8):
        p = (self.heap_ptr + align - 1) & ~(align - 1)
        self.heap_ptr = p + n
        if self.heap_ptr > HEAP_BASE + HEAP_SIZE:
            raise RuntimeError("heap exhausted")
        self.ql.mem.map(p & ~0xFFF, 0x1000, perms=7) if p % 0x1000 == 0 else None
        return p'''
new = '''    def _ensure(self, p, n):
        """保证 [p, p+n) 所在页已映射"""
        pg0 = p & ~0xFFF
        pg1 = (p + n + 0xFFF) & ~0xFFF
        pg = pg0
        while pg < pg1:
            try:
                self.ql.mem.map(pg, 0x1000, perms=7)
            except Exception:
                pass
            pg += 0x1000

    def alloc(self, n, align=8):
        p = (self.heap_ptr + align - 1) & ~(align - 1)
        n = max(n, 1)
        self.heap_ptr = p + n
        if self.heap_ptr > HEAP_BASE + HEAP_SIZE:
            raise RuntimeError("heap exhausted")
        self._ensure(p, n)
        return p'''
assert old in s
s = s.replace(old, new, 1)

old2 = '''    def put_bytes(self, b, zero=True):
        p = (self.data_ptr + 7) & ~7
        self.data_ptr = p + len(b) + (1 if zero else 0)
        self.ql.mem.write(p, b + (b"\\x00" if zero else b""))'''
new2 = '''    def put_bytes(self, b, zero=True):
        p = (self.data_ptr + 7) & ~7
        blob = b + (b"\\x00" if zero else b"")
        self.data_ptr = p + len(blob)
        self._ensure(p, len(blob))
        self.ql.mem.write(p, blob)'''
assert old2 in s
s = s.replace(old2, new2, 1)
io.open(p, 'w', encoding='utf-8').write(s)
print("ok")
