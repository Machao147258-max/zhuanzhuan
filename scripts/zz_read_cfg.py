# -*- coding: utf-8 -*-
"""pull device config.json (UTF-16LE+BOM) and inspect zhitong target"""
import subprocess, sys, io, os, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'
WS = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
dev_cfg = WS + r'\zz_dev_cfg_remote.json'

def p(cmd, t=60):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

print('--- pull ---')
print(p('cat /data/local/tmp/lsp_universal/config.json > /data/local/tmp/zz_cfg_dump.txt; echo done'))
r = subprocess.run([ADB, '-s', SER, 'pull', '/data/local/tmp/zz_cfg_dump.txt', dev_cfg], capture_output=True, timeout=60)
print(r.stdout.decode('utf-8', errors='replace'), r.stderr.decode('utf-8', errors='replace'))

raw = open(dev_cfg, 'rb').read()
print('--- bytes head ---')
print(raw[:80])
# try decode UTF-16LE
txt = raw.decode('utf-16-le', errors='replace').lstrip('\ufeff')
print('--- JSON (utf16) len ---', len(txt))
try:
    j = json.loads(txt)
    print('--- keys ---', list(j.keys()))
    tgt = j.get('targets', {})
    print('--- targets ---', list(tgt.keys()))
    z = tgt.get('net.unitepower.zhitong')
    print('--- zhitong target ---')
    print(json.dumps(z, ensure_ascii=False, indent=1)[:1500])
except Exception as e:
    print('utf16 parse err:', e)
    try:
        j = json.loads(raw.decode('utf-8', errors='replace'))
        print('utf8 ok, keys:', list(j.keys()))
        tgt = j.get('targets', {})
        z = tgt.get('net.unitepower.zhitong')
        print(json.dumps(z, ensure_ascii=False, indent=1)[:1500])
    except Exception as e2:
        print('utf8 err:', e2)
        # show raw textual tail
        print(txt[:300])
        print('...')
        print(txt[-300:])