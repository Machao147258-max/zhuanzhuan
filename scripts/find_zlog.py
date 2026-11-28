# -*- coding: utf-8 -*-
import os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
base = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\f8d94af1-c69e-4a5d-a756-6a407d04236e"
hits = []
for root, dirs, files in os.walk(base):
    for f in files:
        if not f.endswith(('.java', '.txt', '.smali')):
            continue
        p = os.path.join(root, f)
        try:
            with open(p, encoding='utf-8', errors='ignore') as fh:
                for i, line in enumerate(fh):
                    if 'ZLogConceal' in line or 'getCipherKey' in line:
                        hits.append((p, i + 1, line.strip()[:160]))
        except Exception:
            pass
for p, ln, txt in hits[:40]:
    print(f"{p}:{ln}: {txt}")
print("total hits:", len(hits))