# -*- coding: utf-8 -*-
"""download yyb 12.19.5, inspect lib abi; also try huawei/vivo/oppo stores for arm64"""
import re, ssl, urllib.request, io, sys, os, zipfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
UA = {'User-Agent': 'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36'}
wd = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def get(url, maxlen=400000, timeout=25):
    req = urllib.request.Request(url, headers=UA)
    r = urllib.request.urlopen(req, timeout=timeout, context=ctx)
    return r.status, r.read(maxlen)

out = os.path.join(wd, 'zz_12195_yyb.apk')
if not os.path.exists(out) or os.path.getsize(out) < 1_000_000:
    url = 'http://imtt2.dd.qq.com/sjy.00009/sjy.00004/16891/apk/77961567F5E1D80845616E113E9827C5.apk?fsname=com.wuba.zhuanzhuan_12.19.5.apk'
    try:
        st, data = get(url, 200_000_000, 300)
        open(out, 'wb').write(data)
        print('downloaded', os.path.getsize(out))
    except Exception as e:
        print('DL ERR:', str(e)[:160])

if os.path.exists(out) and os.path.getsize(out) > 1_000_000:
    d = zipfile.ZipFile(out)
    libs = {}
    for n in d.namelist():
        if n.startswith('lib/') and n.endswith('.so'):
            abi = n.split('/')[1]
            libs.setdefault(abi, 0)
            libs[abi] += 1
    print('ZZ 12.19.5 yyb libs:', libs)
    info = d.getinfo('lib/armeabi-v7a/libsignLib.so') if 'lib/armeabi-v7a/libsignLib.so' in d.namelist() else None
    print('libsignLib armeabi-v7a:', info.file_size if info else 'MISSING')
    d.close()