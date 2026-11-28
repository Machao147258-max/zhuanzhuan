# -*- coding: utf-8 -*-
import os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
roots = [r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations"]
pat = ('ZLogConceal', 'getCipherKey', 'locallog')
hits = {}
for base in roots:
    for d0 in (os.listdir(base) if os.path.isdir(base) else []):
        d = os.path.join(base, d0)
        for root, dirs, files in os.walk(d):
            # 跳过巨目录
            if any(x in root for x in ('node_modules', '.git', 'build')):
                continue
            for f in files:
                if not f.endswith(('.java', '.txt', '.md', '.smali', '.json', '.log')):
                    continue
                p = os.path.join(root, f)
                try:
                    if os.path.getsize(p) > 4_000_000:
                        continue
                    with open(p, encoding='utf-8', errors='ignore') as fh:
                        for i, line in enumerate(fh):
                            if any(k in line for k in pat):
                                key = os.path.basename(p)
                                hits.setdefault(key, []).append(f"{p}:{i+1}: {line.strip()[:150]}")
                except Exception:
                    pass
for k, v in list(hits.items())[:20]:
    print(f"##### {k} ({len(v)} hits)")
    for line in v[:8]:
        print("  " + line)