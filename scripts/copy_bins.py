# -*- coding: utf-8 -*-
import glob, os, shutil
SRC = r'F:\apk逆向,测试\转转\_analysis'
DST = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\bins'
os.makedirs(DST, exist_ok=True)
sos = []
for root, dirs, files in os.walk(SRC):
    for fn in files:
        if fn.endswith('.so'):
            p = os.path.join(root, fn)
            sos.append(p)
            shutil.copy2(p, os.path.join(DST, fn))
print('TOTAL', len(sos))
# 去重打印（同名只取最大）
seen = {}
for p in sos:
    n = os.path.basename(p)
    s = os.path.getsize(p)
    if n not in seen or seen[n][1] < s:
        seen[n] = (p, s)
for n, (p, s) in sorted(seen.items(), key=lambda x: x[1][1]):
    print('%-28s %8d  %s' % (n, s, p))