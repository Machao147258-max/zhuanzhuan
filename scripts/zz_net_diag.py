# -*- coding: utf-8 -*-
"""diagnose zhuanzhuan network loading issues: process state, net_capture errors, failed requests, UI"""
import subprocess, sys, io, os, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def p(cmd, t=60):
    r = subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

out = []
log = out.append

log('=== focus ===')
log(p('dumpsys window 2>/dev/null | grep -iE "mCurrentFocus"'))
log('=== pid ===')
log(p('pidof com.wuba.zhuanzhuan'))

log('=== recent LSP-U net logs (last 30) ===')
ll = p('logcat -d -s LSP-U:* 2>/dev/null | tail -30')
log(ll if ll.strip() else '(none)')

log('=== errors/exceptions in logcat (zhuanzhuan, last 200 lines filter) ===')
ee = p('logcat -d 2>/dev/null | grep -E "zhuanzhuan|AndroidRuntime|OKHttp|okhttp|SocketTimeout|ConnectException|UnknownHost|SSL|TLS|ERR_|NetworkDispatcher|Chatty" | grep -iE "error|exception|fail|timeout|refused|reset|closed|unreachable" | tail -40')
log(ee if ee.strip() else '(none)')

log('=== zz app process crash/ANR? ===')
log(p('dumpsys activity processes 2>/dev/null | grep -iE "zhuanzhuan" | head -10') or '(no process entry)')

with open(os.path.join(DL, 'test2_zznets.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')