# -*- coding: utf-8 -*-
"""1) confirm host 8082 listener pid via netstat; 2) test HTTPS CONNECT through proxy from device; 3) probe direct TLS to v6.zhuanzhuan.com"""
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

log('=== host netstat 8082 ===')
try:
    r = subprocess.run(['netstat', '-ano'], capture_output=True, timeout=30)
    for line in r.stdout.decode('gbk', errors='replace').splitlines():
        if '8082' in line or '8081' in line:
            log(line)
except Exception as e:
    log('netstat fail: %s' % e)

log('=== host tasklist for 8082 pid ===')
try:
    r = subprocess.run(['tasklist', '/FI', 'PID eq %s' % os.environ.get('ZZP', '36580'), '/FO', 'LIST'], capture_output=True, timeout=20)
    log(r.stdout.decode('gbk', errors='replace').strip() or '(none)')
except Exception as e:
    log('fail %s' % e)

log('=== HTTPS CONNECT via 10.0.2.2:8082 (expect tunnel then TLS bytes) ===')
probe = ("printf 'CONNECT v6.zhuanzhuan.com:443 HTTP/1.1\\r\\nHost: v6.zhuanzhuan.com:443\\r\\n\\r\\n' "
         "| timeout 6 toybox nc 10.0.2.2 8082 2>&1 | head -c 400 | xxd | head -8")
log(p(probe))

log('=== plain HTTP via proxy (control, should 200) ===')
log(p("printf 'GET http://example.com/ HTTP/1.0\\r\\nHost: example.com\\r\\n\\r\\n' | timeout 6 toybox nc 10.0.2.2 8082 2>&1 | head -5"))

log('=== direct TLS to v6.zhuanzhuan.com:443 (no proxy) ===')
log(p("printf '\\x16\\x03\\x01\\x02\\x00\\x01\\x00\\x01\\xfc\\x03\\x03' | timeout 6 toybox nc v6.zhuanzhuan.com 443 2>&1 | head -c 64 | xxd | head -3"))

with open(os.path.join(DL, 'test2_proxy4.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')