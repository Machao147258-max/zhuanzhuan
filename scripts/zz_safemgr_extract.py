# -*- coding: utf-8 -*-
"""extract SafeManager class full disasm + who calls SafeManager.b/d from classes6_dis.txt"""
import sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
src = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\classes6_dis.txt'
TARGET = 'Lcom/wuba/zhuanzhuan/function/safe/SafeManager;'

cur_class = None
capture = False
cls_buf = []
cls_map = {}

with open(src, 'r', encoding='utf-8', errors='replace') as f:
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

print('=== SafeManager full disasm ===')
buf = cls_map.get(TARGET, [])
print('lines:', len(buf))
for l in buf:
    print(l, end='')