# -*- coding: utf-8 -*-
"""check global http proxy on device + connectivity to proxy host + host listening ports"""
import subprocess, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def p(cmd, t=40):
    r = subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

out = []
log = out.append

log('=== global http_proxy ===')
log(p('settings get global http_proxy'))
log('=== global_http_proxy_host/port ===')
log(p('settings get global global_http_proxy_host'))
log(p('settings get global global_http_proxy_port'))
log('=== wifi proxy / connectivity ===')
log(p('dumpsys connectivity 2>/dev/null | grep -iE "proxy|PROXY" | head -10') or '(none)')
log('=== try connect 10.0.2.2:8082 from device ===')
log(p('echo -e "GET http://example.com/ HTTP/1.0\\r\\nHost: example.com\\r\\n\\r\\n" | timeout 3 toybox nc 10.0.2.2 8082 2>&1 | head -5') or '(nc empty/failed)')
log('=== try connect 10.0.2.2:8081 (platform web) ===')
log(p('echo -e "GET / HTTP/1.0\\r\\n\\r\\n" | timeout 3 toybox nc 10.0.2.2 8081 2>&1 | head -3') or '(nc empty/failed)')
log('=== device ip ===')
log(p('ifconfig wlan0 2>/dev/null | grep "inet "') or p('ip addr 2>/dev/null | grep "inet "'))

with open(os.path.join(DL, 'test2_proxy.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')