# -*- coding: utf-8 -*-
"""confirm 58 on 16416 + list devices + check internet access for apk download"""
import subprocess, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

out = []
log = out.append

r = subprocess.run([ADB, 'devices', '-l'], capture_output=True, timeout=30)
log('DEVICES:\n' + r.stdout.decode('utf-8','replace') + r.stderr.decode('utf-8','replace'))

for dev in ('127.0.0.1:16416', '127.0.0.1:7555'):
    log('#### %s 58 paths ####' % dev)
    rr = subprocess.run([ADB, '-s', dev, 'shell', 'pm path com.wuba; echo ---; dumpsys package com.wuba 2>/dev/null | grep -E "versionName|primaryCpuAbi|codePath"; echo ---; ls -la /data/app/*/com.wuba*/ 2>/dev/null | head -20'], capture_output=True, timeout=60)
    log(rr.stdout.decode('utf-8','replace') + rr.stderr.decode('utf-8','replace'))

# internet check
import socket
log('#### internet ####')
try:
    s = socket.create_connection(('www.baidu.com', 80), 5)
    s.close()
    log('baidu:80 OK')
except Exception as e:
    log('baidu:80 FAIL %s' % e)
try:
    s = socket.create_connection(('104.16.132.229', 443), 5)
    s.close()
    log('cloudflare:443 OK')
except Exception as e:
    log('cloudflare:443 FAIL %s' % e)

with open(os.path.join(DL, 'probe7_out.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')