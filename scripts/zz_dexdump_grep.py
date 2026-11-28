# -*- coding: utf-8 -*-
"""stream dexdump output; find lines containing risk strings, print owning class+method"""
import sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
kws = ['兼容性风险', '安全风险', '安全检测-模拟器', '您的手机存在安全风险', '模拟器检测', '检测到模拟器']
cur_class = None
cur_method = None
hits = []
buf = []
for line_raw in sys.stdin.buffer:
    try:
        line = line_raw.decode('utf-8', 'replace')
    except Exception:
        continue
    # track class context
    m = re.search(r"Class descriptor\s*:\s*'([^']*)'", line)
    if m:
        cur_class = m.group(1)
    m = re.search(r"name\s*:\s*'([^']*)'", line)
    if m:
        cur_method = m.group(1)
    for kw in kws:
        if kw in line:
            hits.append((cur_class, cur_method, kw, line.strip()))
print('=== dexdump hits ===')
for c, m, kw, l in hits:
    print('CLASS=%s METHOD=%s KW=%s : %s' % (c, m, kw, l))
print('total:', len(hits))