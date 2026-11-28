# -*- coding: utf-8 -*-
"""save myapp page, dig apk url patterns; probe mi/huawei stores"""
import re, ssl, urllib.request, io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
UA = {'User-Agent': 'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36'}
wd = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def get(url, maxlen=300000, binary=False):
    try:
        req = urllib.request.Request(url, headers=UA)
        r = urllib.request.urlopen(req, timeout=25, context=ctx)
        data = r.read(maxlen)
        return r.status, data
    except Exception as e:
        return 'ERR', str(e).encode()

# 1. save myapp page
st, data = get('https://sj.qq.com/myapp/detail.htm?apkName=com.wuba.zhuanzhuan')
if isinstance(data, bytes):
    path = os.path.join(wd, 'myapp_zz.html')
    open(path, 'wb').write(data)
    txt = data.decode('utf-8', 'ignore')
    print('saved', path, len(data))
    # dig all patterns
    pats = []
    for m in re.finditer(r'https?://[^\s"\'<>\\]+', txt):
        u = m.group(0)
        if any(k in u.lower() for k in ['apk', 'down', 'dl.', 'imtt', 'cdntip', 'store']):
            pats.append(u)
    for p in sorted(set(pats))[:30]:
        print('URL:', p[:220])
    # search json keys near 'url'
    for kw in ['apkurl', 'apkUrl', 'downloadurl', 'downUrl', 'fileurl', 'appurl', 'pkgurl']:
        for m in re.finditer(re.escape(kw), txt, re.I):
            seg = txt[m.start():m.start()+250]
            uu = re.findall(r'https?://[^\s"\'<>\\]+', seg)
            if uu:
                print(kw, '->', uu[0][:220])
            break
    # count apk occurrences
    print('count ".apk" substring:', txt.lower().count('.apk'))

# 2. mi store
print()
print('===== mi app store =====')
st, data = get('https://app.mi.com/details?id=com.wuba.zhuanzhuan', 200000)
if isinstance(data, bytes):
    txt = data.decode('utf-8', 'ignore')
    print('mi status', st, 'len', len(txt))
    for m in re.findall(r'https?://[^\s"\'<>]+\.apk[^\s"\'<>]*', txt)[:5]:
        print('  APK:', m[:220])
    for m in re.findall(r'"(?:apkUrl|downloadUrl|downUrl|appUrl)"\s*:\s*"([^"]+)"', txt)[:5]:
        print('  json:', m[:220])

# 3. huawei appgallery search
print()
print('===== huawei appgallery api =====')
st, data = get('https://web-dre-urldetect.hicloud.com/appmarket/getAppDetailByPackageName?packageName=com.wuba.zhuanzhuan&appType=0', 100000)
if isinstance(data, bytes):
    txt = data.decode('utf-8', 'ignore')
    print('hw status', st, 'len', len(txt))
    for m in re.findall(r'https?://[^\s"\'<>]+\.apk[^\s"\'<>]*', txt)[:5]:
        print('  APK:', m[:220])
    for m in re.findall(r'"(?:downloadUrl|apkUrl|downloadPath)"\s*:\s*"([^"]+)"', txt)[:5]:
        print('  json:', m[:220])