# -*- coding: utf-8 -*-
"""download main zz app via official zz/redirect/download; inspect abi"""
import re, ssl, urllib.request, io, sys, os, zipfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
UA = 'Mozilla/5.0 (Linux; Android 15) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36'
wd = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def fetch(url, maxlen=300_000_000, timeout=400):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    r = urllib.request.urlopen(req, timeout=timeout, context=ctx)
    return r.geturl(), r.read(maxlen)

urls = [
    'https://app.zhuanzhuan.com/zz/redirect/download?channelId=923',
    'https://app.zhuanzhuan.com/zz/redirect/download',
    'https://app.zhuanzhuan.com/zz/redirect/download?channelId=914',
]
for i, u in enumerate(urls):
    out = os.path.join(wd, f'zz_main_{i}.apk')
    print('=====', u)
    try:
        final, data = fetch(u)
        print('  final:', final[:180])
        print('  len:', len(data), 'PK?', data[:2] == b'PK')
        if data[:2] == b'PK':
            open(out, 'wb').write(data)
            try:
                d = zipfile.ZipFile(out)
                libs = {}
                for n in d.namelist():
                    if n.startswith('lib/') and n.endswith('.so'):
                        abi = n.split('/')[1]
                        libs[abi] = libs.get(abi, 0) + 1
                print('  libs:', libs)
                print('  libsignLib:', [n for n in d.namelist() if 'libsignLib' in n])
                d.close()
            except Exception as e:
                print('  zip err:', str(e)[:100])
            break
        else:
            print('  body:', data[:300])
    except Exception as e:
        print('  ERR:', str(e)[:160])