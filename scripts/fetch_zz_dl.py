# -*- coding: utf-8 -*-
"""fetch zhuanzhuan page JS, find apk download link; check split needs"""
import os, re, ssl, urllib.request, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
UA = {'User-Agent': 'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36'}

def get(url, binary=False, maxlen=20000):
    try:
        req = urllib.request.Request(url, headers=UA)
        r = urllib.request.urlopen(req, timeout=20, context=ctx)
        data = r.read(maxlen)
        return r.status, data
    except Exception as e:
        return 'ERR', str(e).encode()

urls = ['https://www.zhuanzhuan.com/', 'https://m.zhuanzhuan.com/', 'https://app.zhuanzhuan.com/']
for u in urls:
    st, data = get(u)
    print('=====', u, st, len(data))
    if isinstance(data, bytes):
        txt = data.decode('utf-8', 'ignore')
        # find script src / iframe / apk links
        for m in re.findall(r'(?:src|href)=["\']([^"\']+)["\']', txt):
            if any(k in m.lower() for k in ['js', 'app', 'down', 'apk', 'wap']):
                print('  link:', m[:150])
        for m in re.findall(r'https?://[^\s"\'<>]+', txt):
            if 'apk' in m.lower() or 'down' in m.lower() or 'imtt' in m or 'myapp' in m:
                print('  dl:', m[:160])
        # myapp / apkpure style
        for m in re.findall(r'apkName[=:][\w.]+', txt):
            print('  apkName:', m)
print()
print('===== try tencent myapp detail =====')
st, data = get('https://sj.qq.com/myapp/detail.htm?apkName=com.wuba.zhuanzhuan')
if isinstance(data, bytes):
    txt = data.decode('utf-8', 'ignore')
    print('status', st, 'len', len(txt))
    for m in re.findall(r'https?://[^\s"\'<>]+\.apk[^\s"\'<>]*', txt)[:5]:
        print('  apk:', m[:200])
    for m in re.findall(r'apkUrl[^,]{0,200}', txt)[:5]:
        print('  apkUrl:', m[:200])
print()
print('===== check zz.apk split/android:extractNativeLibs =====')
import zipfile
z = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz.apk'
d = zipfile.ZipFile(z)
man = d.read('AndroidManifest.xml')
print('manifest has isSplitRequired:', b'isSplitRequired' in man)
print('manifest has <uses-native-library keyword:', b'uses-native-library' in man)
print('SKIPPED app split files:', [n for n in d.namelist() if 'split_' in n][:10])