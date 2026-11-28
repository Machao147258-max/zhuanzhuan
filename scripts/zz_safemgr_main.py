# -*- coding: utf-8 -*-
"""extract SafeManager main class full disasm (methods a/b/c/d/init/exit)"""
import sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
src = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\classes6_dis.txt'
TARGET = 'Lcom/wuba/zhuanzhuan/function/safe/SafeManager;'

cur_class = None
capture = False
cls_buf = []
with open(src, encoding='utf-8', errors='replace') as f:
    for line in f:
        m = re.search(r"Class descriptor\s*:\s*'([^']*)'", line)
        if m:
            if capture and cls_buf:
                break
            cur_class = m.group(1)
            capture = (cur_class == TARGET)
            cls_buf = []
            if capture:
                cls_buf.append(line)
            continue
        if capture:
            cls_buf.append(line)
if capture and cls_buf:
    print('total lines:', len(cls_buf))
    for l in cls_buf:
        print(l, end='')