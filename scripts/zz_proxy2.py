# -*- coding: utf-8 -*-
"""host 8082 listener + device current UI + recent zz io errors"""
import subprocess, sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def p(cmd, t=40):
    r = subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

out = []
log = out.append

# host listener for 8082 / 8081
log('=== host listeners 808x ===')
try:
    r = subprocess.run(['powershell', '-NoProfile', '-Command',
        'Get-NetTCPConnection -State Listen | Where-Object {$_.LocalPort -in 8081,8082,8083,8888,8080} | Select-Object LocalAddress,LocalPort,OwningProcess | ConvertTo-Json -Compress'],
        capture_output=True, timeout=30)
    host = r.stdout.decode('utf-8', errors='replace').strip()
    log(host if host else '(no 808x listener via powershell)')
except Exception as e:
    log('powershell fail: %s' % e)

log('=== pid -> process mapping for ports ===')
try:
    r = subprocess.run(['powershell', '-NoProfile', '-Command',
        'Get-Process | Where-Object {$_.Id -in (Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue | Where-Object {$_.LocalPort -in 8081,8082,8083} | Select-Object -ExpandProperty OwningProcess -Unique)} | Select-Object Id,ProcessName,Path | Format-List'],
        capture_output=True, timeout=30)
    log(r.stdout.decode('utf-8', errors='replace').strip() or '(cannot map)')
except Exception as e:
    log('map fail: %s' % e)

log('=== zz UI texts (current) ===')
p('rm -f /data/local/tmp/ui4.xml >/dev/null 2>&1')
p('uiautomator dump /data/local/tmp/ui4.xml >/dev/null 2>&1')
xml = p('cat /data/local/tmp/ui4.xml 2>/dev/null')
if len(xml) > 200:
    texts = re.findall(r'text="([^"]+)"', xml)
    log(' | '.join([t for t in texts if t.strip()]) or '(no texts)')
else:
    log('dump empty')

log('=== recent zz io errors (10min) ===')
ee = p('logcat -d -t 2000 2>/dev/null | grep -E "6233 " | grep -iE "SocketTimeout|ConnectException|UnknownHost|SSLHandshake|TLS|refused|reset|abort|Broken pipe|Could not|failed to connect|ERR_CLEARTEXT|cleartext" | tail -30')
log(ee if ee.strip() else '(none)')

with open(os.path.join(DL, 'test2_proxy2.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')