# -*- coding: utf-8 -*-
"""dump getTargetConfig body in ConfigLoader"""
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
WS = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
f = os.path.join(WS, 'lsp_classes_dis.txt')
lines = open(f, encoding='utf-8', errors='ignore').read().splitlines()

idx = [i for i, ln in enumerate(lines) if 'getTargetConfig' in ln]
for gi in idx:
    # find enclosing .method
    s = gi
    while s > 0 and '.method' not in lines[s]:
        s -= 1
    e = gi
    while e < len(lines) and '.end method' not in lines[e]:
        e += 1
    print('=== enclosing method at %d..%d (hit %d) ===' % (s, e, gi))
    print(lines[s][:120])
    for j in range(s, min(e+1, s+100)):
        print(j, lines[j][:190])
    print()
    if e - s < 120:
        break