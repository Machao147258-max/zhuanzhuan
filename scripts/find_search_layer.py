#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从字符串库中筛选 search 网络层相关线索"""
import re, os

base = r"F:\apk逆向,测试\转转\dexstrings"
found = set()
pat = re.compile(r'(?i)search')
for fn in os.listdir(base):
    p = os.path.join(base, fn)
    if not fn.endswith('.txt'):
        continue
    for line in open(p, encoding='utf-8', errors='replace'):
        s = line.strip()
        if not s or s.startswith('#') or s.startswith('L'):
            continue
        if re.search(r'(?i)search.*(request|param|service|api|network|searchparam)|(request|param|suggest).*search', s):
            if len(s) < 150:
                found.add(s)
for s in sorted(found)[:80]:
    print(s)
print("---- total:", len(found))