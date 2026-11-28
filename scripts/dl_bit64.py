# -*- coding: utf-8 -*-
"""download bit64 candidate fully, inspect lib abi vs base"""
import re, ssl, urllib.request, io, sys, os, zipfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
UA = 'Mozilla/5.0 (Linux; Android 15) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36'
wd = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def fetch(url, maxlen=300_000_000, timeout=400):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    r = urllib.request.urlopen(req, timeout=timeout, context=ctx)
    return r.geturl(), r.read(maxlen)

cands = [
    'zz_market_923_v12.19.0_bit64.apk',
    'zz_market_923_v12.19.0_64.apk',
]
for i, n in enumerate(cands):
    out = os.path.join(wd, f'zz_bit64_{i}.apk')
    if os.path.exists(out) and os.path.getsize(out) > 5_000_000:
        pass
    else:
        try:
            final, data = fetch('https://dl.zhuanstatic.com/deeplink/' + n)
            open(out, 'wb').write(data)
            print(n, 'downloaded', len(data))
        except Exception as e:
            print(n, 'ERR', str(e)[:150])
            continue
    try:
        d = zipfile.ZipFile(out)
        libs = {}
        has_sl = False
        for zi in d.infolist():
            if zi.filename.startswith('lib/') and zi.filename.endswith('.so'):
                abi = zi.filename.split('/')[1]
                libs[abi] = libs.get(abi, 0) + 1
                if 'libsignLib' in zi.filename:
                    has_sl = True
        print(n, 'libs:', libs, '| libsignLib:', has_sl)
        d.close()
    except Exception as e:
        print(n, 'zip err:', str(e)[:120])