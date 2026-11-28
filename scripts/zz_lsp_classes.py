# -*- coding: utf-8 -*-
"""list classes in lsp_classes_dis.txt"""
import sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
data = open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\lsp_classes_dis.txt', encoding='utf-8').read()
classes = re.findall(r"Class descriptor\s*:\s*'([^']*)'", data)
print('total:', len(classes))
for c in classes:
    print(c)
print('--- xposed_init references ---')
for m in re.finditer(r"(MainHook|XposedInit|handleLoadPackage)", data):
    s = max(0, m.start()-80)
    print(data[s:m.end()+60].replace('\n', ' ')[:200])