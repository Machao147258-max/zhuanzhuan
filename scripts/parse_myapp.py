# -*- coding: utf-8 -*-
"""deep parse tencent myapp page for apk download url"""
import re, ssl, urllib.request, io, sys, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
UA = {'User-Agent': 'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36'}

def get(url, maxlen=200000):
    req = urllib.request.Request(url, headers=UA)
    r = urllib.request.urlopen(req, timeout=25, context=ctx)
    return r.status, r.read(maxlen).decode('utf-8', 'ignore')

for u in ['https://sj.qq.com/myapp/detail.htm?apkName=com.wuba.zhuanzhuan']:
    st, txt = get(u)
    print('status', st, 'len', len(txt))
    # find all apk-ish urls
    seen = set()
    for m in re.findall(r'["\'](https?://[^"\']+?\.apk[^"\']*)["\']', txt):
        if m not in seen:
            seen.add(m); print('APK:', m[:220])
    for m in re.findall(r'["\'](//[^"\']+?\.apk[^"\']*)["\']', txt):
        if m not in seen:
            seen.add(m); print('APK:', ('https:'+m)[:220])
    for m in re.findall(r'apkUrl["\']?\s*[:=]\s*["\']([^"\']+)["\']', txt):
        if m not in seen:
            seen.add(m); print('apkUrl:', m[:220])
    for m in re.findall(r'filePath["\']?\s*[:=]\s*["\']([^"\']+)["\']', txt):
        print('filePath:', m[:220])
    for m in re.findall(r'__INITIAL_STATE__\s*=\s*({.*?})</script>', txt, re.S)[:1]:
        print('INITIAL_STATE found, len', len(m))
        for k in ['apkUrl', 'url', 'downloadUrl']:
            for mm in re.finditer(r'"(' + k + r')"\s*:\s*"([^"]+)"', m):
                print('  ', k, ':', mm.group(2)[:200])
    for m in re.findall(r'imtt[^"\']+', txt):
        if m not in seen:
            seen.add(m); print('imtt:', m[:200])
    for m in re.findall(r'versionName["\']?\s*[:=]\s*["\']([^"\']+)', txt)[:3]:
        print('versionName:', m)
    for m in re.findall(r'apkSize["\']?\s*[:=]\s*["\']?([^"\',}]+)', txt)[:3]:
        print('apkSize:', m)
    print('--- sample around apkUrl ---')
    i = txt.find('apkUrl')
    if i >= 0:
        print(txt[i-100:i+300])