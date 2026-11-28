# -*- coding: utf-8 -*-
"""download yyb apk via python requests-style + scan workspace for apk urls"""
import re, ssl, urllib.request, io, sys, os, zipfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
wd = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

# 1. download with referer
url = 'http://imtt2.dd.qq.com/sjy.00009/sjy.00004/16891/apk/77961567F5E1D80845616E113E9827C5.apk?fsname=com.wuba.zhuanzhuan_12.19.5.apk'
out = os.path.join(wd, 'zz_12195_yyb.apk')
req = urllib.request.Request(url, headers={
    'User-Agent': 'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36',
    'Referer': 'https://sj.qq.com/myapp/detail.htm?apkName=com.wuba.zhuanzhuan',
    'Accept': '*/*'})
try:
    r = urllib.request.urlopen(req, timeout=300, context=ctx)
    data = r.read()
    open(out, 'wb').write(data)
    print('downloaded', os.path.getsize(out))
except Exception as e:
    print('DL ERR:', str(e)[:200])

if os.path.exists(out) and os.path.getsize(out) > 1_000_000:
    d = zipfile.ZipFile(out)
    libs = {}
    for n in d.namelist():
        if n.startswith('lib/') and n.endswith('.so'):
            abi = n.split('/')[1]
            libs[abi] = libs.get(abi, 0) + 1
    print('ZH 12.19.5 libs:', libs)
    d.close()

# 2. scan workspace for apk urls in logs/har
print()
print('=== scan workspace for apk urls ===')
hits = []
for root, dirs, files in os.walk(wd):
    for f in files:
        low = f.lower()
        if not low.endswith(('.log', '.txt', '.json', '.har', '.md')):
            continue
        p = os.path.join(root, f)
        if os.path.getsize(p) > 60_000_000:
            continue
        try:
            txt = io.open(p, encoding='utf-8', errors='ignore').read()
        except Exception:
            continue
        for m in re.finditer(r'https?://[^\s"\x27<>]+', txt):
            u = m.group(0)
            if '.apk' in u.lower() or 'imtt' in u.lower() or ('download' in u.lower() and 'zhuanzhuan' in u.lower()):
                hits.append((os.path.basename(p), u[:220]))
seen = set()
for base, u in hits[:40]:
    if u not in seen:
        seen.add(u)
        print(base, '::', u)
print('total hits:', len(hits))