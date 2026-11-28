# -*- coding: utf-8 -*-
"""hunt zhuanzhuan arm64-v8a apk download links"""
import re, ssl, urllib.request, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
UA = {'User-Agent': 'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36',
      'Referer': 'https://www.zhuanzhuan.com/'}

def get(url, maxlen=30000):
    try:
        req = urllib.request.Request(url, headers=UA)
        r = urllib.request.urlopen(req, timeout=20, context=ctx)
        return r.status, r.read(maxlen).decode('utf-8', 'ignore')
    except Exception as e:
        return 'ERR', str(e)

candidates = [
    'https://www.zhuanzhuan.com/',
    'https://www.zhuanzhuan.com/download',
    'https://www.zhuanzhuan.com/app/download',
    'https://m.zhuanzhuan.com/',
    'https://m.zhuanzhuan.com/download',
    'https://app.zhuanzhuan.com/',
]
for u in candidates:
    st, txt = get(u)
    print('=====', u, '|', st, '| len', len(txt))
    if isinstance(txt, str) and len(txt) > 100:
        for m in re.findall(r'https?://[^\s"\'<>]+\.apk[^\s"\'<>]*', txt)[:5]:
            print('  APK:', m[:200])
        for m in re.findall(r'(?:href|src|data-url|data-link)=["\']([^"\']+)["\']', txt):
            if any(k in m.lower() for k in ['apk', 'down', 'app']):
                print('  link:', m[:160])
        i = txt.lower().find('application/vnd.android')
        if i >= 0:
            print('  android mime at', i, txt[max(0,i-150):i+150])

# also try MyApp wap detail API
print()
print('===== sj.qq.com wap/api =====')
for u in ['https://sj.qq.com/myapp/appdetail/com.wuba.zhuanzhuan',
          'https://sj.qq.com/myapp/detail.htm?apkName=com.wuba.zhuanzhuan&via=detail']:
    st, txt = get(u, 100000)
    print('-----', u, st, len(txt))
    if isinstance(txt, str):
        for m in re.findall(r'https?://[^\s"\'<>]+', txt):
            if '.apk' in m.lower():
                print('  APK:', m[:220])
        for m in re.findall(r'"versionName"\s*:\s*"([^"]+)"', txt)[:3]:
            print('  version:', m)
        for m in re.findall(r'"packageName"\s*:\s*"([^"]+)"', txt)[:3]:
            print('  pkg:', m)
        for m in re.findall(r'"apkUrl"\s*:\s*"([^"]+)"', txt)[:3]:
            print('  apkUrl:', m[:220])
        for m in re.findall(r'"url"\s*:\s*"([^"]*apk[^"]*)"', txt)[:3]:
            print('  url:', m[:220])