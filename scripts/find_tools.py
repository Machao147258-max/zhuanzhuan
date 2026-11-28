# -*- coding: utf-8 -*-
import os, sys, glob
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
# 全盘找 baksmali / jadx / apktool
pats = [
    r"C:\Users\20751\Desktop\cyberstrikeai\**\baksmali*.jar",
    r"C:\Users\20751\Desktop\cyberstrikeai\**\jadx*",
    r"C:\Users\20751\Desktop\cyberstrikeai\**\apktool*.jar",
    r"C:\Users\20751\Desktop\cyberstrikeai\**\dex2jar*",
    r"D:\*\baksmali*.jar",
    r"D:\*\jadx*",
]
for pat in pats:
    try:
        for p in glob.glob(pat, recursive=True):
            print(p)
    except Exception as e:
        print("ERR", pat, e)
# 检查 f8d94af1 会话目录里的 jadx 输出结构
ws = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations"
for d in os.listdir(ws):
    dd = os.path.join(ws, d)
    if not os.path.isdir(dd):
        continue
    for sub in ("jadx", "jadx_single", "tools", "dl_so"):
        sp = os.path.join(dd, sub)
        if os.path.isdir(sp):
            print("DIR:", sp)
            for x in os.listdir(sp)[:20]:
                print("   ", x)