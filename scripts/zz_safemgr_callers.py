# -*- coding: utf-8 -*-
"""find callers of SafeManager (classes6 only)"""
import sys, io, re
from collections import defaultdict
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
src = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\classes6_dis.txt'
calls = defaultdict(list)
cur_class = None
with open(src, encoding='utf-8', errors='replace') as f:
    for line in f:
        m = re.search(r"Class descriptor\s*:\s*'([^']*)'", line)
        if m:
            cur_class = m.group(1)
        if 'SafeManager' in line and ('invoke' in line or 'new-instance' in line):
            cls = cur_class or ''
            if 'SafeManager' in cls:
                continue
            calls[cls].append(line.strip())
for c, lines in calls.items():
    print('## CALLER:', c)
    for l in lines[:15]:
        print('   ', l[:130])
print('total callers:', len(calls))