# -*- coding: utf-8 -*-
"""搜索 jadx 输出中 deviceId/udid/device_id 相关的 header 名称字符串。"""
import os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
root = r'F:\apk逆向,测试\转转\_analysis\jadx_api\sources'
pats = re.compile(r'"(deviceid|deviceId|devicename|udid|device_id|deviceID|DEVICE_ID|DEVID|device_no|deviceNo)"')
cnt = 0
hits = []
for dp, dn, fn in os.walk(root):
    for f in fn:
        if not f.endswith('.java'):
            continue
        p = os.path.join(dp, f)
        try:
            with open(p, 'r', encoding='utf-8', errors='replace') as fh:
                for i, line in enumerate(fh, 1):
                    if pats.search(line):
                        rel = os.path.relpath(p, root)
                        hits.append(f'{rel}:{i}: {line.strip()[:150]}')
                        cnt += 1
        except Exception:
            pass
print('TOTAL:', cnt)
for h in hits[:50]:
    print(h)