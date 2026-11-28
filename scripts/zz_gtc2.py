# -*- coding: utf-8 -*-
"""precisely dump ConfigLoader.getTargetConfig method"""
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
WS = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
f = os.path.join(WS, 'lsp_classes_dis.txt')
lines = open(f, encoding='utf-8', errors='ignore').read().splitlines()

# find method declaration lines
for i, ln in enumerate(lines):
    if 'getTargetConfig' in ln and '.method' in ln:
        s = i
        e = i
        while s > 0 and '.end method' not in lines[s] and not (lines[s].strip().startswith('.method') and s != i and '.end method' in lines[s]):
            pass
        # simpler: find .method start
        s = i
        while s > 0 and '.method' not in lines[s]:
            s -= 1
        e = i
        while e < len(lines) and '.end method' not in lines[e]:
            e += 1
        print('=== decl at %d, block %d..%d ===' % (i, s, e))
        for j in range(s, min(e+1, s+160)):
            print(j, lines[j][:190])
        print()
        break
else:
    print('no .method decl found; search all getTargetConfig lines:')
    for i, ln in enumerate(lines):
        if 'getTargetConfig' in ln:
            print(i, ln[:220])