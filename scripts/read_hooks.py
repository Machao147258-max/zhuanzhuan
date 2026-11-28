# -*- coding: utf-8 -*-
import sys, os
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
srcs = [
    r"D:\汇总\lsp模块\test\src\com\lsp\universal\hooks\GenericHook.java",
    r"D:\汇总\lsp模块\test\src\com\lsp\universal\MainHook.java",
]
for s in srcs:
    print("=" * 20, os.path.basename(s), "=" * 20)
    if os.path.exists(s):
        print(open(s, encoding='utf-8', errors='ignore').read())
    else:
        print("MISSING:", s)