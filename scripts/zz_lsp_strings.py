# -*- coding: utf-8 -*-
"""dump class names + find MainHook/GenericHook with config file strings"""
import sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
data = open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\lsp_classes_dis.txt', encoding='utf-8').read()
classes = re.findall(r"Class descriptor\s*:\s*'([^']*)'", data)
print('total classes:', len(classes))
for c in classes:
    print(c)
print('\n--- string literals (config path etc) ---')
for m in re.finditer(r'const-string [vp]\d+, "([^"]*)"', data):
    print(m.group(1))
print('\n--- methods mentioning GenericHook/config ---')
for m in re.finditer(r"Class descriptor\s*:\s*'([^']*)'", data):
    pass