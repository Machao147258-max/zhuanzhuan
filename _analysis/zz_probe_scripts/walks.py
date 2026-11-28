#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
base = r"F:\apk逆向,测试\转转"
for root, dirs, files in os.walk(base):
    depth = root[len(base):].count(os.sep)
    if depth <= 3:
        print('  '*depth + os.path.basename(root) + '/')