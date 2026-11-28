# -*- coding: utf-8 -*-
import os, sys, glob
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
base = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\reduction\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\clear"
for f in sorted(glob.glob(os.path.join(base, "call_*"))):
    sz = os.path.getsize(f)
    if sz > 4000:
        print(f"### {os.path.basename(f)} ({sz}B)")
        with open(f, encoding='utf-8', errors='ignore') as fh:
            print(fh.read()[:3500])
        print()