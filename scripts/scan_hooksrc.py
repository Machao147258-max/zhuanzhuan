# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
p = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\hooks_src.txt"
keys = ("GenericHook", "action", "mockReturn", "findClass", "BeforeHookedMethod", "AfterHookedMethod", "setResult", "params", "fields", "dumpClass", "getTargetConfig", "autoSyncScope", "XposedHelpers", "clazz", "methodName", "className")
with open(p, encoding='utf-8', errors='replace') as f:
    lines = f.readlines()
print("TOTAL LINES:", len(lines))
# 打印含关键字的行号与内容（截断）
for i, ln in enumerate(lines):
    s = ln.rstrip()
    if any(k in s for k in keys):
        print(f"{i+1}: {s[:200]}")