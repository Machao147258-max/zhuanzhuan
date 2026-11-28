# -*- coding: utf-8 -*-
"""run dexdump -d on dex, stream parse for risk strings, save full disasm"""
import subprocess, sys, io, re, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
dexdump = r'D:\androidsdk\Sdk\build-tools\36.0.0\dexdump.exe'
dex = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\classes6.dex'
out = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\classes6_dis.txt'

kws = ['兼容性风险', '安全风险', '安全检测-模拟器', '您的手机存在安全风险', '模拟器检测', '检测到模拟器', '风险']
cur_class = None
cur_method = None
hits = []
total_lines = 0
with open(out, 'wb') as f, open(out + '.scan', 'w', encoding='utf-8') as scan:
    p = subprocess.Popen([dexdump, '-d', dex], stdout=f, stderr=subprocess.DEVNULL)
    p.wait()
print('rc:', p.returncode, 'size:', os.path.getsize(out))
# now scan the file line by line
with open(out, 'r', encoding='utf-8', errors='replace') as f:
    for line in f:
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
                break
print('total lines:', total_lines)
print('=== hits for risk keywords ===')
seen = set()
for c, m, kw, l in hits:
    key = (c, m, kw)
    if key not in seen:
        seen.add(key)
        print('CLASS=%s METHOD=%s KW=%s : %s' % (c, m, kw, l[:100]))
print('total unique:', len(seen))