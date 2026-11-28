# -*- coding: utf-8 -*-
"""convert pulled utf16le config -> utf8 no BOM, push, restart zhitong, verify"""
import subprocess, sys, io, os, json, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'
WS = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def p(cmd, t=60):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

# 1. convert raw text utf16le -> utf8 (preserve raw JSON layout)
raw = open(WS + r'\zz_cfg_pull.bin', 'rb').read()
txt = raw.decode('utf-16-le').lstrip('\ufeff')
# sanity: must be valid JSON
j = json.loads(txt)
print('JSON valid, targets:', list(j['targets'].keys()))
out = WS + r'\zz_cfg_utf8.json'
open(out, 'w', encoding='utf-8', newline='\n').write(txt)
print('utf8 wrote:', out, 'bytes:', os.path.getsize(out))

# 2. push + verify on device
r = subprocess.run([ADB, '-s', SER, 'push', out, '/data/local/tmp/lsp_universal/config.json'], capture_output=True, timeout=60)
print(r.stdout.decode('utf-8', errors='replace'), r.stderr.decode('utf-8', errors='replace'))
print('device head bytes:')
print(p('head -c 60 /data/local/tmp/lsp_universal/config.json | xxd | head -4'))

# 3. force-stop + restart zhitong
print('--- force-stop ---')
print(p('am force-stop net.unitepower.zhitong'))
time.sleep(2)
print('--- start ---')
print(p('monkey -p net.unitepower.zhitong -c android.intent.category.LAUNCHER 1'))
time.sleep(12)
print('--- status tail ---')
print(p('tail -8 /data/local/tmp/lsp_universal/status.txt'))