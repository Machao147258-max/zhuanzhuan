# -*- coding: utf-8 -*-
"""probe unidbg dir + zhuanzhuan download sources + workspace inventory"""
import os, re, ssl, urllib.request, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

wd = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

print('==== unidbg dir ====')
d = os.path.join(wd, 'unidbg')
if os.path.isdir(d):
    for root, dirs, files in os.walk(d):
        depth = root[len(d):].count(os.sep)
        if depth <= 2:
            rel = os.path.relpath(root, wd)
            print(rel, '->', len(files), 'files')
            for f in sorted(files)[:15]:
                p = os.path.join(root, f)
                print('   ', os.path.getsize(p), f)
else:
    print('NO unidbg dir')

print()
print('==== workspace key subdirs ====')
for name in ['native', 'scripts', 'bins', 'zz_so', 'mod_src', 'mod_build', 'reports', 'rootfs', 'tmp']:
    p = os.path.join(wd, name)
    if os.path.isdir(p):
        items = os.listdir(p)
        print(name, '->', len(items), 'items')
        for it in sorted(items)[:10]:
            print('   ', it)

print()
print('==== zhuanzhuan dl probes ====')
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
urls = ['https://app.zhuanzhuan.com/', 'https://m.zhuanzhuan.com/', 'https://www.zhuanzhuan.com/']
for url in urls:
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile'})
        r = urllib.request.urlopen(req, timeout=15, context=ctx)
        body = r.read(8000).decode('utf-8', 'ignore')
        print('===', url, r.status, 'len', len(body))
        for m in re.findall(r'https?://[^\s"\'<>]+', body):
            if '.apk' in m.lower() or 'download' in m.lower() or 'zhuanzhuan.com' in m and 'app' in m:
                print('  link:', m[:140])
        for m in re.findall(r'(?:下载|下载地址|downloadUrl|apkUrl)[^<]{0,80}', body):
            print('  hint:', m[:120])
    except Exception as e:
        print('ERR', url, str(e)[:120])