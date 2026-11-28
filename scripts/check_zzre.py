# -*- coding: utf-8 -*-
import os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
# 检查 D:\zzre 反编译目录
for base in (r"D:\zzre\jadx_out", r"D:\zzre\jadx_sel"):
    print("=" * 20, base, "=" * 20)
    if not os.path.isdir(base):
        print("MISSING")
        continue
    cnt = 0
    for root, dirs, files in os.walk(base):
        # 限制深度防止巨量输出
        rel = os.path.relpath(root, base)
        if rel.count(os.sep) > 4:
            dirs[:] = []
            continue
        for f in files:
            p = os.path.join(root, f)
            try:
                with open(p, encoding='utf-8', errors='ignore') as fh:
                    head = fh.read(2000)
                if 'ZLogConceal' in head or 'getCipherKey' in head or 'locallog' in p.replace('\\','/'):
                    print("HIT:", p)
                    cnt += 1
            except Exception:
                pass
        if cnt > 30:
            break
    print("total hits:", cnt)