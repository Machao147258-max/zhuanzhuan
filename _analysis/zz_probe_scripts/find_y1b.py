#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
roots = [r"F:\apk逆向,测试\转转\jadx_sel", r"F:\apk逆向,测试\转转\_analysis\jadx_api\sources", r"F:\apk逆向,测试\转转\_analysis\jadx_d6\sources", r"F:\apk逆向,测试\转转\jadx_out"]
targets = [r"i\p0\d\y1\w.java", r"i\p0\d\y1\b0.java", r"i\p0\d\y1"]
for base in roots:
    if not os.path.isdir(base):
        print("MISS", base); continue
    for root, dirs, files in os.walk(base):
        for f in files:
            if f == 'w.java' or f == 'b0.java':
                p = os.path.join(root, f)
                if 'y1' in p.replace(os.sep, '/'):
                    print("FOUND:", p)
        # 打印 y1 目录
        if root.endswith('y1'):
            print("DIR y1:", root, os.listdir(root)[:20])