# -*- coding: utf-8 -*-
"""try https imtt download + parse zhuanzhuan official site JS for app download link"""
import re, ssl, urllib.request, io, sys, os, zipfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
UA = 'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36'
wd = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def fetch(url, maxlen=3_000_000, timeout=120, referer=None):
    hdrs = {'User-Agent': UA}
    if referer:
        hdrs['Referer'] = referer
    req = urllib.request.Request(url, headers=hdrs)
    r = urllib.request.urlopen(req, timeout=timeout, context=ctx)
    data = r.read(maxlen)
    return r.geturl(), data

# 1. https imtt
for proto in ['https', 'http']:
    url = f'{proto}://imtt2.dd.qq.com/sjy.00009/sjy.00004/16891/apk/77961567F5E1D80845616E113E9827C5.apk?fsname=com.wuba.zhuanzhuan_12.19.5.apk'
    out = os.path.join(wd, f'zz_12195_yyb_{proto}.apk')
    try:
        final, data = fetch(url, 200_000_000, 300, referer='https://sj.qq.com/myapp/detail.htm?apkName=com.wuba.zhuanzhuan')
        print(proto, 'final', final[:150], 'len', len(data))
        if len(data) > 1_000_000:
            open(out, 'wb').write(data)
            d = zipfile.ZipFile(out)
            libs = {}
            for n in d.namelist():
                if n.startswith('lib/') and n.endswith('.so'):
                    abi = n.split('/')[1]
                    libs[abi] = libs.get(abi, 0) + 1
            print('  libs:', libs, 'has libsignLib:', any('libsignLib' in n for n in d.namelist()))
            break
    except Exception as e:
        print(proto, 'ERR:', str(e)[:150])

# 2. official site js
print()
print('=== zz site js ===')
for u in ['https://www.zhuanzhuan.com/', 'https://m.zhuanzhuan.com/']:
    try:
        final, data = fetch(u, 200_000, 30)
        txt = data.decode('utf-8', 'ignore')
        print('---', u, 'final', final, 'len', len(txt))
        # find js bundles
        for m in re.findall(r'(?:src|href)=["\']([^"\']+\.js[^"\']*)["\']', txt)[:8]:
            print('  js:', m[:160])
        for m in re.findall(r'(?:src|href)=["\']([^"\']+\.html[^"\']*)["\']', txt)[:8]:
            print('  html:', m[:160])
        # inline hints
        for m in re.findall(r'https?://[^\s"\'<>]+', txt):
            if any(k in m.lower() for k in ['down', 'apk', 'app']):
                print('  hint:', m[:160])
    except Exception as e:
        print('ERR', u, str(e)[:120])