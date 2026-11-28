#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
base = r"F:\apk逆向,测试\转转\_analysis\jadx_api\sources\i\p0"
if not os.path.isdir(base):
    print("NO i/p0"); raise SystemExit
for root, dirs, files in os.walk(base):
    depth = root[len(base):].count(os.sep)
    if depth <= 2:
        print('  '*depth + os.path.basename(root) + '/ (' + str(len(dirs)) + ' dirs, ' + str(len(files)) + ' files)')
# 找 y1
for root, dirs, files in os.walk(base):
    for d in dirs:
        if d == 'y1':
            print("Y1 DIR:", os.path.join(root, d))