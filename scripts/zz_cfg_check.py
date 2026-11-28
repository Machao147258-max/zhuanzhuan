# -*- coding: utf-8 -*-
"""1) logcat confirm Config load error; 2) pull cfg decode utf16 -> utf8 -> push"""
import subprocess, sys, io, os, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'
WS = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def p(cmd, t=60):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

print('--- logcat LSP-U / config ---')
print(p('logcat -d -s LSP-U:* 2>/dev/null | tail -25'))

# pull binary config
r = subprocess.run([ADB, '-s', SER, 'pull', '/data/local/tmp/lsp_universal/config.json', WS + r'\zz_cfg_pull.bin'], capture_output=True, timeout=60)
print(r.stdout.decode('utf-8', errors='replace'), r.stderr.decode('utf-8', errors='replace'))
raw = open(WS + r'\zz_cfg_pull.bin', 'rb').read()
print('pulled bytes:', len(raw), 'head:', raw[:40])
txt = None
# try utf-16-le (BOM)
if raw[:2] == b'\xff\xfe':
    txt = raw.decode('utf-16-le').lstrip('\ufeff')
    print('decoded utf-16le len', len(txt))
elif raw[:3] == b'\xef\xbb\xbf':
    txt = raw.decode('utf-8-sig')
    print('decoded utf-8-bom len', len(txt))
else:
    txt = raw.decode('utf-8', errors='replace')
    print('decoded utf-8 len', len(txt))
# validate json
try:
    j = json.loads(txt)
    print('JSON OK keys:', list(j.keys()), 'targets:', list(j.get('targets', {}).keys()))
except Exception as e:
    print('JSON FAIL:', e)
    print(txt[:400])