# -*- coding: utf-8 -*-
"""check package name of downloaded apk; search workspace capture for main zz apk download urls"""
import re, os, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
wd = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

# 1. package name via aapt if available
for aapt in [r'C:\Users\20751\AppData\Local\Android\Sdk\build-tools\33.0.2\aapt.exe',
             r'C:\Users\20751\AppData\Local\Android\Sdk\build-tools\34.0.0\aapt.exe']:
    if os.path.exists(aapt):
        print('aapt:', aapt)
        break
else:
    # fallback: parse binary manifest package name
    print('no aapt, parse binary manifest')
    aapt = None

p = os.path.join(wd, 'zz_official_1.apk')
if os.path.exists(p):
    if aapt:
        r = os.popen(f'"{aapt}" dump badging "{p}"').read()
        for line in r.splitlines()[:6]:
            if line.startswith(('package:', 'sdkVersion:', 'targetSdkVersion:')):
                print(line[:160])
    else:
        import zipfile, struct
        d = zipfile.ZipFile(p)
        man = d.read('AndroidManifest.xml')
        # search package= string
        for m in re.finditer(rb'package="([^"]+)"', man):
            print('pkg attr:', m.group(1)[:60])
        print('manifest size', len(man))

# 2. search urls.txt and captures for zhuanzhuan apk download
print()
print('=== search workspace text for zhuanzhuan apk/deeplink/download ===')
for root, dirs, files in os.walk(wd):
    for f in files:
        if not f.lower().endswith(('.txt', '.log', '.json', '.har', '.md')):
            continue
        fp = os.path.join(root, f)
        if os.path.getsize(fp) > 80_000_000:
            continue
        try:
            txt = io.open(fp, encoding='utf-8', errors='ignore').read()
        except Exception:
            continue
        lows = txt.lower()
        if 'zhuanstatic' in lows or 'deeplink' in lows or ('download' in lows and 'zhuanzhuan' in lows):
            for m in re.finditer(r'https?://[^\s"\'<>\\]+', txt):
                u = m.group(0)
                if any(k in u.lower() for k in ['zhuanstatic', 'deeplink', 'apk', 'download']):
                    print(os.path.basename(fp), '::', u[:200])
                    if 'zz' in u.lower() and 'apk' in u.lower():
                        pass