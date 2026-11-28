# -*- coding: utf-8 -*-
"""1) full download merchant apk (test CDN big file) 2) parse m.zz JS bundle 3) search capture for update/download api"""
import re, ssl, urllib.request, io, sys, os, zipfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
UA = 'Mozilla/5.0 (Linux; Android 15) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36'
wd = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def fetch(url, maxlen=300_000_000, timeout=300):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    r = urllib.request.urlopen(req, timeout=timeout, context=ctx)
    return r.geturl(), r.read(maxlen)

# 1. merchant apk full (from channelId=923 redirect)
u = 'https://dl.zhuanstatic.com/androidseller/2.8.0/zhuanzhuanseller_market_923.apk'
out = os.path.join(wd, 'zz_seller_923.apk')
if not os.path.exists(out) or os.path.getsize(out) < 1_000_000:
    try:
        final, data = fetch(u)
        open(out, 'wb').write(data)
        print('seller saved', len(data))
    except Exception as e:
        print('seller ERR:', str(e)[:150])
try:
    d = zipfile.ZipFile(out)
    libs = {}
    for n in d.namelist():
        if n.startswith('lib/') and n.endswith('.so'):
            abi = n.split('/')[1]
            libs[abi] = libs.get(abi, 0) + 1
    print('seller libs:', libs)
    print('has libsignLib:', any('libsignLib' in n for n in d.namelist()))
except Exception as e:
    print('zip err:', str(e)[:80])

# 2. m.zhuanzhuan.com js bundle
print()
print('=== m.zz js ===')
try:
    final, data = fetch('https://m.zhuanzhuan.com/', 200_000, 60)
    txt = data.decode('utf-8', 'ignore')
    print('page len', len(txt))
    scripts = re.findall(r'(?:src|href)=["\']([^"\']+\.js[^"\']*)["\']', txt)
    print('scripts:', [s[:120] for s in scripts][:10])
    for s in scripts[:3]:
        su = s if s.startswith('http') else ('https://m.zhuanzhuan.com' + ('' if s.startswith('/') else '/') + s)
        try:
            _, jd = fetch(su, 1_000_000, 60)
            js = jd.decode('utf-8', 'ignore')
            m = re.search(r'https?://[^\s"\'<>]+(?:apk|download)[^\s"\'<>]*', js)
            print('  in', su[:80], '->', m.group(0)[:200] if m else 'no apk url')
            # also generic dl.zhuanstatic
            for mm in re.findall(r'https?://[^\s"\'<>]+', js):
                if 'zhuanstatic' in mm and ('apk' in mm.lower() or 'android' in mm.lower()):
                    print('   zs:', mm[:200])
        except Exception as e:
            print('  js ERR', su[:80], str(e)[:80])
except Exception as e:
    print('page ERR:', str(e)[:120])

# 3. search capture for update/download endpoints
print()
print('=== capture search ===')
for root, dirs, files in os.walk(wd):
    for f in files:
        if not f.lower().endswith(('.txt', '.log', '.json', '.har')):
            continue
        fp = os.path.join(root, f)
        if os.path.getsize(fp) > 80_000_000:
            continue
        try:
            txt = io.open(fp, encoding='utf-8', errors='ignore').read()
        except Exception:
            continue
        for m in re.finditer(r'https?://[^\s"\'<>\\]+', txt):
            uu = m.group(0)
            if re.search(r'(update|upgrade|version|checkversion|download|apk)', uu, re.I) and 'zhuanzhuan' in uu:
                print(os.path.basename(fp), '::', uu[:230])