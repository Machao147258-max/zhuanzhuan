# -*- coding: utf-8 -*-
"""download zhuanzhuan official apk via redirect links; inspect abi + version"""
import re, ssl, urllib.request, io, sys, os, zipfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
UA = 'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36'
wd = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

urls = [
    'https://app.zhuanzhuan.com/zzmerchant/redirect/download?channelId=923',
    'http://app.zhuanzhuan.com/zzopredirect/ypofflinemart/download?channelId=',
    'https://app.zhuanzhuan.com/zzopredirect/zzgbaselogic/download?channelId=99',
]
for i, u in enumerate(urls):
    out = os.path.join(wd, f'zz_official_{i}.apk')
    print('=====', u)
    try:
        opener = urllib.request.build_opener(
            urllib.request.HTTPRedirectHandler(),
            urllib.request.HTTPSHandler(context=ctx))
        req = urllib.request.Request(u, headers={'User-Agent': UA})
        with opener.open(req, timeout=60) as r:
            final = r.geturl()
            data = r.read()
        print('final URL:', final[:200])
        print('status len:', len(data))
        if len(data) < 100000:
            # maybe json/html error
            print(' body head:', data[:200])
        else:
            open(out, 'wb').write(data)
            print('saved', out, os.path.getsize(out))
            try:
                d = zipfile.ZipFile(out)
                libs = {}
                for n in d.namelist():
                    if n.startswith('lib/') and n.endswith('.so'):
                        abi = n.split('/')[1]
                        libs[abi] = libs.get(abi, 0) + 1
                print('libs:', libs)
                # version from apk
                import struct
                # check if has libsignLib
                print('has libsignLib:', any('libsignLib' in n for n in d.namelist()))
                d.close()
            except Exception as e:
                print('zip err:', str(e)[:100])
    except Exception as e:
        print('ERR:', str(e)[:200])