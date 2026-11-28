# -*- coding: utf-8 -*-
"""download zz 12.18.5 bit64 variant + restart ns with correct quoting"""
import subprocess, os, sys, io, time, ssl, urllib.request, zipfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
S = 'emulator-5556'
wd = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE

# 1. download 12.18.5 bit64 candidates
cands = ['zz_market_923_v12.18.5_bit64.apk', 'zz_market_v12.18.5_bit64.apk', 'zz_market_923_v12.18.5_64.apk']
for n in cands:
    out = os.path.join(wd, ('zz_12185_' + n.replace('.apk', '').split('_')[-1] + '.apk'))
    out = os.path.join(wd, 'zz_12185_bit64.apk' if '12.18.5' in n else 'zz_alt.apk')
    if os.path.exists(out) and os.path.getsize(out) > 5_000_000:
        print(n, 'already have', os.path.getsize(out))
        continue
    try:
        url = 'https://dl.zhuanstatic.com/deeplink/' + n
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Linux; Android 15) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36'})
        r = urllib.request.urlopen(req, timeout=60, context=ctx)
        data = r.read(300_000_000)
        open(out, 'wb').write(data)
        print(n, 'saved', len(data))
        break
    except Exception as e:
        print(n, 'ERR', str(e)[:120])

out = os.path.join(wd, 'zz_12185_bit64.apk')
if os.path.exists(out) and os.path.getsize(out) > 5_000_000:
    d = zipfile.ZipFile(out)
    libs = {}
    for zi in d.infolist():
        if zi.filename.startswith('lib/') and zi.filename.endswith('.so'):
            abi = zi.filename.split('/')[1]
            libs[abi] = libs.get(abi, 0) + 1
    print('12.18.5 bit64 libs:', libs, '| libsignLib:', any('libsignLib' in zi.filename for zi in d.infolist()))
    d.close()

# 2. restart ns via correct quoting (single shell string)
def adb(args, timeout=90):
    p = subprocess.run([ADB, '-s', S, 'shell'] + args, capture_output=True, timeout=timeout)
    return p.returncode, (p.stdout or b'').decode('utf-8','ignore'), (p.stderr or b'').decode('utf-8','ignore')

rc, out, err = adb(['"nohup /data/local/tmp/x/ns -l 0.0.0.0:45681 >/data/local/tmp/x/ns.log 2>&1 &"'])
print('ns start rc', rc, '|', out.strip(), '|', err.strip())
time.sleep(3)
for cmd in ['ps -A | grep -w ns | head -3', 'cat /data/local/tmp/x/ns.log 2>/dev/null | head -5']:
    rc, out, err = adb([cmd])
    print('>>>', cmd, '=>', out.strip() or '(empty)')
rc, out, err = adb(['cat /proc/net/tcp | grep -i ":B28F" | head -3'])
print('port 45681:', 'LISTEN' if out.strip() else 'NO')