# -*- coding: utf-8 -*-
"""find ConfigLoader.getTargetConfig + file read logic in disassembly"""
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
WS = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
f = os.path.join(WS, 'lsp_classes_dis.txt')
lines = open(f, encoding='utf-8', errors='ignore').read().splitlines()
print('lines:', len(lines))

# locate ConfigLoader class region and getTargetConfig method
idx = [i for i, ln in enumerate(lines) if 'Lcom/lsp/universal/ConfigLoader;' in ln and ('.method' in ln or 'getTargetConfig' in ln or 'load' in ln.lower())]
print('hits:', idx[:40])

# find getTargetConfig method block
g = [i for i, ln in enumerate(lines) if 'getTargetConfig' in ln]
print('getTargetConfig hits:', g[:10])
for gi in g[:2]:
    # find enclosing .method start and .end method
    s = gi
    while s > 0 and '.method' not in lines[s]:
        s -= 1
    e = gi
    while e < len(lines) and '.end method' not in lines[e]:
        e += 1
    print('=== getTargetConfig block lines %d..%d ===' % (s, e))
    for j in range(s, min(e+1, s+140)):
        print(j, lines[j][:200])
    break