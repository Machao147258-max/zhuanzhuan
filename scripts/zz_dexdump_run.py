# -*- coding: utf-8 -*-
"""run dexdump -d on classes6.dex, stream parse for risk strings"""
import subprocess, sys, io, re, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
dexdump = r'D:\androidsdk\Sdk\build-tools\36.0.0\dexdump.exe'
dex = r'F:\apk逆向,测试\转转\dex\classes6.dex'

kws = ['兼容性风险', '安全风险', '安全检测-模拟器', '您的手机存在安全风险', '模拟器检测', '检测到模拟器']
cur_class = None
cur_method = None
hits = []
total_lines = 0
p = subprocess.Popen([dexdump, '-d', dex], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
for raw in p.stdout:
    try:
        line = raw.decode('utf-8', 'replace')
    except Exception:
        continue
    total_lines += 1
    m = re.search(r"Class descriptor\s*:\s*'([^']*)'", line)
    if m:
        cur_class = m.group(1)
    m = re.search(r"name\s*:\s*'([^']*)'", line)
    if m:
        cur_method = m.group(1)
    for kw in kws:
        if kw in line:
            hits.append((cur_class, cur_method, kw, line.strip()))
p.wait()
print('total lines:', total_lines)
print('=== hits ===')
for c, m, kw, l in hits:
    print('CLASS=%s METHOD=%s KW=%s : %s' % (c, m, kw, l[:80]))
print('total hits:', len(hits))