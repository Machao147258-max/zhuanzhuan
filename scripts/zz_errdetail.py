# -*- coding: utf-8 -*-
"""capture the exact error lines seen earlier (err=4) to classify harmless retries vs real failures"""
import subprocess, sys, io, os, time, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def p(cmd, t=40):
    r = subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

out = []
log = out.append

log('=== all recent SSL/connect errors (zhuanzhuan 9185, since 17:54) ===')
ee = p('logcat -d -t 2000 2>/dev/null | grep -E "9185" | grep -iE "SSLHandshake|SocketTimeout|ConnectException|connection closed|EOFException|UnknownHost|failed to connect|Broken pipe|reset" | tail -25')
log(ee if ee.strip() else '(none)')

log('=== background task network activity check: any blocked/queued? ===')
log(p('dumpsys activity processes 2>/dev/null | grep -iE "zhuanzhuan" | head -5') or '(none)')
log('pid alive: ' + p('pidof com.wuba.zhuanzhuan'))

log('=== how many requests completed in last 10s (CHAIN-FINAL count) ===')
log(p('logcat -d -t 500 2>/dev/null | grep -cE "LSP-U.*CHAIN-FINAL"'))

with open(os.path.join(DL, 'test2_errdetail.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')