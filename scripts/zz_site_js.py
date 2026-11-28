# -*- coding: utf-8 -*-
"""fetch full zz official site js bundles and search download logic"""
import re, ssl, urllib.request, io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
UA = 'Mozilla/5.0 (Linux; Android 15) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36'
wd = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def fetch(url, maxlen=8_000_000, timeout=90):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    r = urllib.request.urlopen(req, timeout=timeout, context=ctx)
    return r.geturl(), r.read(maxlen)

# get page again to capture all scripts
_, data = fetch('https://www.zhuanzhuan.com/', 400_000, 60)
txt = data.decode('utf-8', 'ignore')
scripts = re.findall(r'<script[^>]+src=([^ >]+)', txt)
print('scripts:')
for s in scripts:
    print(' ', s)

base = 'https://www.zhuanzhuan.com'
for s in scripts:
    su = s if s.startswith('http') else (base + s)
    fname = su.split('/')[-1].split('?')[0]
    out = os.path.join(wd, 'zz_site_' + fname)
    try:
        _, jd = fetch(su, 8_000_000, 120)
        open(out, 'wb').write(jd)
        js = jd.decode('utf-8', 'ignore')
        print()
        print('=====', fname, len(js))
        # search patterns
        for kw in ['download', 'apk', 'zhuanstatic', 'deeplink', 'channelId', 'redirect']:
            idxs = [m.start() for m in re.finditer(kw, js, re.I)]
            if idxs:
                print('  kw', kw, 'count', len(idxs))
        # print contexts around 'download'
        seen = set()
        for m in re.finditer(r'download', js, re.I):
            a, b = max(0, m.start()-130), min(len(js), m.start()+180)
            seg = js[a:b].replace('\n', ' ')
            key = seg[:90]
            if key in seen:
                continue
            seen.add(key)
            print('  ctx:', seg[:260])
    except Exception as e:
        print('ERR', fname, str(e)[:120])