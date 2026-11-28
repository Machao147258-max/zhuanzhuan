# -*- coding: utf-8 -*-
"""replay getPatch exactly; check hunter pkg name; try channelId=914; dump zz SPA html"""
import re, ssl, urllib.request, io, sys, os, zipfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
wd = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def fetch(url, maxlen=20_000_000, timeout=60, cookie=None):
    hdrs = {'User-Agent': 'Mozilla/5.0 (Linux; Android 15) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36'}
    if cookie:
        hdrs['Cookie'] = cookie
    req = urllib.request.Request(url, headers=hdrs)
    r = urllib.request.urlopen(req, timeout=timeout, context=ctx)
    return r.geturl(), r.read(maxlen), dict(r.headers)

# 1. replay getPatch exact
u = 'https://app.zhuanzhuan.com/zzx/transfer/getPatch?osVersion=35&channel=market_914&robust=1&sk=ee73132187e9b2093cfbf76b64b2e3fa&patchVer=-1'
for ck in ['t=15;v=12.18.5;', 't=15;v=12.18.5;channelid=market_914;']:
    try:
        final, data, hdrs = fetch(u, 200_000, 60, cookie=ck)
        print('getPatch', ck[:40], '->', hdrs.get('Content-Type'), '|', data[:400])
        print()
    except Exception as e:
        print('getPatch ERR', str(e)[:120])

# 2. hunter pkg name
print('=== hunter pkg ===')
p = os.path.join(wd, 'zz_official_1.apk')
if os.path.exists(p):
    d = zipfile.ZipFile(p)
    print('has libsignLib:', any('libsignLib' in n for n in d.namelist()))
    # binary manifest pkg: use apktool? just dump string around 'package'
    man = d.read('AndroidManifest.xml')
    # find printable package name patterns
    for m in re.finditer(rb'([a-z][a-z0-9_.]{5,40})', man):
        s = m.group(1).decode('ascii', 'ignore')
        if s.count('.') >= 2 and 'wuba' in s or 'zhuan' in s:
            print('pkg candidate:', s[:80])
    d.close()

# 3. channelId=914
print()
print('=== channelId=914 ===')
for u in ['https://app.zhuanzhuan.com/zzopredirect/zzgbaselogic/download?channelId=914',
          'https://app.zhuanzhuan.com/zzopredirect/zzgbaselogic/download?channelId=market_914',
          'http://app.zhuanzhuan.com/zzopredirect/ypofflinemart/download?channelId=914']:
    try:
        final, data, hdrs = fetch(u, 3_000_000, 60)
        print(u, '->', final[:120], hdrs.get('Content-Type'), len(data))
    except Exception as e:
        print(u, 'ERR', str(e)[:100])

# 4. dump SPA html
print()
print('=== www.zhuanzhuan.com SPA ===')
final, data, hdrs = fetch('https://www.zhuanzhuan.com/', 400_000, 60)
txt = data.decode('utf-8', 'ignore')
print('len', len(txt))
print(txt[:3500])