# -*- coding: utf-8 -*-
"""find all zhuanzhuan apk urls in saved page; download 12.19.5 candidate"""
import re, ssl, urllib.request, io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
UA = {'User-Agent': 'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36'}
wd = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

txt = open(os.path.join(wd, 'myapp_zz.html'), encoding='utf-8', errors='ignore').read()
print('page len', len(txt))
# all apk urls mentioning wuba/zhuanzhuan
for m in re.finditer(r'(https?://[^\s"\'<>\\]+\.apk[^\s"\'<>\\]*)', txt):
    u = m.group(0)
    if 'zhuanzhuan' in u or 'wuba' in u:
        print('ZZ APK:', u[:250])

# find by version strings
for m in re.finditer(r'12\.1[0-9]\.[0-9]+', txt):
    seg = txt[max(0, m.start()-120):m.start()+40]
    uu = re.findall(r'https?://[^\s"\'<>\\]+\.apk', seg)
    print('ver', m.group(0), '->', uu[-1] if uu else None)

# myapp detail page may embed 'apkid'. Also search for appid param
for m in re.finditer(r'(?:appid|appId)["\']?\s*[:=]\s*["\']?([0-9]+)', txt)[:10]:
    print('appid:', m.group(1))

print()
# download candidate 12.19.5
url = 'http://imtt2.dd.qq.com/sjy.00009/sjy.00004/16891/apk/77961567F5E1D80845616E113E9827C5.apk?fsname=com.wuba.zhuanzhuan_12.19.5.apk'
out = os.path.join(wd, 'zz_12195_yyb.apk')
try:
    req = urllib.request.Request(url, headers=UA)
    r = urllib.request.urlopen(req, timeout=120, context=ctx)
    data = r.read()
    open(out, 'wb').write(data)
    print('downloaded', out, len(data))
except Exception as e:
    print('DL ERR:', str(e)[:160])