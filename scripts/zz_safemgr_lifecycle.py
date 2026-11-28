# -*- coding: utf-8 -*-
"""extract SafeManager$b (lifecycle callbacks) + list all SafeManager-> invoke refs w/ classes"""
import sys, io, re
from collections import defaultdict
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
src = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\classes6_dis.txt'
TARGET = 'Lcom/wuba/zhuanzhuan/function/safe/SafeManager$b;'

cur_class = None
capture = False
cls_buf = []
cls_map = {}
with open(src, encoding='utf-8', errors='replace') as f:
    for line in f:
        m = re.search(r"Class descriptor\s*:\s*'([^']*)'", line)
        if m:
            if capture and cls_buf:
                cls_map[cur_class] = cls_buf
            cur_class = m.group(1)
            capture = (cur_class == TARGET)
            cls_buf = []
            if capture:
                cls_buf.append(line)
            continue
        if capture:
            cls_buf.append(line)
if capture and cls_buf:
    cls_map[cur_class] = cls_buf

print('=== SafeManager$b disasm ===')
for l in cls_map.get(TARGET, []):
    print(l, end='')

print()
print('=== all lines mentioning SafeManager-> (invoke sites) with class context ===')
cur2 = None
inv = defaultdict(list)
with open(src, encoding='utf-8', errors='replace') as f:
    for line in f:
        m = re.search(r"Class descriptor\s*:\s*'([^']*)'", line)
        if m:
            cur2 = m.group(1)
        if 'SafeManager;->' in line and 'invoke' in line:
            inv[cur2].append(line.strip())
for c, ls in inv.items():
    print('--', c)
    for l in ls[:20]:
        print('   ', l[:140])