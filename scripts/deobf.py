# -*- coding: utf-8 -*-
import os, re
B = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\bins'
p = os.path.join(B, 'libencryptlog.so')
d = open(p, 'rb').read()
out = []
# 1) UTF-16LE ASCII 扫描（可打印低字节 + 0x00 高字节）
print('=== UTF-16LE obfuscated strings ===')
i = 0
while i < len(d) - 1:
    if 32 <= d[i] < 127 and d[i+1] == 0:
        j = i; buf = bytearray()
        while j < len(d) - 1 and 32 <= d[j] < 127 and d[j+1] == 0 and len(buf) < 300:
            buf.append(d[j]); j += 2
        # 双字节对齐可能偏移：探测非对齐起点
        for k in (i-1, i):
            if k >= 0 and 32 <= d[k] < 127 and d[k+1] == 0:
                buf2 = bytearray()
                j2 = k
                while j2 < len(d) - 1 and 32 <= d[j2] < 127 and d[j2+1] == 0 and len(buf2) < 300:
                    buf2.append(d[j2]); j2 += 2
                if len(buf2) >= 4:
                    print('  0x%04x: %r' % (k, bytes(buf2).decode('latin1')))
        if len(buf) >= 4:
            print('  0x%04x: %r' % (i, bytes(buf).decode('latin1')))
        i = j
    else:
        i += 1
# 2) .data.rel.ro 指针区 (vaddr 0x3e34, file 0x2e34, size 0x4c)
print('=== .data.rel.ro pointers (0x3e34-0x3e80) ===')
for off in range(0x2e34, 0x2e34+0x4c, 4):
    val = int.from_bytes(d[off:off+4], 'little')
    note = ''
    if 0x25f0 <= val < 0x25f0+0x61d:
        s = d[val:val+80].split(b'\x00')[0]
        note = ' -> rodata: %r' % s.decode('latin1', 'replace')
    elif 0x0 <= val < len(d):
        s = d[val:min(val+80, len(d))].split(b'\x00')[0]
        try:
            if all(32 <= c < 127 for c in s) and len(s) >= 4:
                note = ' -> str: %r' % s.decode('latin1')
        except Exception:
            pass
    print('  rel.ro[%x] = 0x%08x%s' % (off, val, note))
# 3) GOT (file 0x2fa0) 初始化值
print('=== .got initial values (file 0x2fa0) ===')
for off in range(0x2fa0, 0x2fa0+0x60, 4):
    val = int.from_bytes(d[off:off+4], 'little')
    print('  got[%x] = 0x%08x' % (off, val))