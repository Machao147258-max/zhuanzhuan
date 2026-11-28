# -*- coding: utf-8 -*-
"""probe arm64-bit variant of zz main app: UA tricks + filename guessing"""
import re, ssl, urllib.request, io, sys, os, zipfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
wd = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def fetch(url, maxlen=3_000_000, timeout=90, ua=None, cookie=None):
    hdrs = {'User-Agent': ua or 'Mozilla/5.0 (Linux; Android 15) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36'}
    if cookie:
        hdrs['Cookie'] = cookie
    req = urllib.request.Request(url, headers=hdrs)
    r = urllib.request.urlopen(req, timeout=timeout, context=ctx)
    return r.geturl(), r.read(maxlen)

# 1. UA variations on download endpoint
uas = [
    ('arm64-ua', 'Mozilla/5.0 (Linux; Android 15; Pixel 8 Pro Build/AP1A.240505.004; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/126.0.0.0 Mobile Safari/537.36 X86_64'),
    ('zz-app-64', 'okhttp/3.12.2 (Linux; U; Android 15; zhuanzhuan 12.19.0; support64bit=1;is64bit=1)'),
    ('app-t', 'Mozilla/5.0 (Linux; U; Android 15; zh-CN; 2201123C Build/V417IR) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/120.0.0.0 Mobile Safari/537.36'),
]
for name, ua in uas:
    try:
        final, data = fetch('https://app.zhuanzhuan.com/zz/redirect/download?channelId=923', 500_000, 90, ua=ua)
        print(name, '->', final[:180], 'len', len(data))
    except Exception as e:
        print(name, 'ERR', str(e)[:130])

# 2. filename guessing on CDN
print()
print('=== filename guesses ===')
base = 'https://dl.zhuanstatic.com/deeplink/'
names = [
    'zz_market_923_v12.19.0_bit64.apk',
    'zz_market_923_v12.19.0_64.apk',
    'zz_market_923_v12.19.0_arm64.apk',
    'zz_market_923_v12.19.0_x86_64.apk',
    'zz_market_v12.19.0_bit64.apk',
    'zz_market_bit64.apk',
    'zz_market_v12.19.0.apk',
    'zz_market_923_v12.18.5.apk',
    'zz_market_923_v12.18.5_bit64.apk',
    'zz_market_923.apk',
]
for n in names:
    url = base + n
    try:
        final, data = fetch(url, 500_000, 60)
        ok = data[:2] == b'PK'
        print(('  [APK]' if ok else '  [{}]'.format(len(data))), n, '->', final.split('/')[-1][:80])
    except Exception as e:
        print('  [ERR]', n, str(e)[:80])