# -*- coding: utf-8 -*-
"""clear legacy proxy fields, restart zhuanzhuan, verify network recovery (no SSLHandshake, requests succeed)"""
import subprocess, sys, io, os, time, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def p(cmd, t=60):
    r = subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

out = []
log = out.append

log('=== BEFORE ===')
log('http_proxy      : ' + p('settings get global http_proxy'))
log('legacy host/port: ' + p('settings get global global_http_proxy_host') + ' / ' + p('settings get global global_http_proxy_port'))

log('=== clear proxy fields ===')
log(p('settings delete global global_http_proxy_host'))
log(p('settings delete global global_http_proxy_port'))
log(p('settings put global http_proxy :0'))
log('=== AFTER ===')
log('http_proxy      : ' + p('settings get global http_proxy'))
log('legacy host/port: ' + p('settings get global global_http_proxy_host') + ' / ' + p('settings get global global_http_proxy_port'))

log('=== restart zhuanzhuan ===')
p('logcat -c')
p('am force-stop com.wuba.zhuanzhuan')
time.sleep(2)
p('monkey -p com.wuba.zhuanzhuan -c android.intent.category.LAUNCHER 1')
time.sleep(20)
log('focus: ' + p('dumpsys window 2>/dev/null | grep -iE "mCurrentFocus"'))
log('pid: ' + p('pidof com.wuba.zhuanzhuan'))

log('=== SSL/connect errors since restart ===')
ee = p('logcat -d -t 1200 2>/dev/null | grep -E "zhuanzhuan|VectorLegacy|LSP-U" | grep -iE "SSLHandshake|SocketTimeout|ConnectException|connection closed|EOFException|failed to connect|UnknownHost" | tail -20')
log(ee if ee.strip() else '(none)')

log('=== requests flowing (NetCap CHAIN-FINAL) ===')
nn = p('logcat -d -s LSP-U:* 2>/dev/null | grep -E "CHAIN-FINAL|REQ" | tail -15')
log(nn if nn.strip() else '(none)')

log('=== current UI texts ===')
p('rm -f /data/local/tmp/ui5.xml >/dev/null 2>&1')
p('uiautomator dump /data/local/tmp/ui5.xml >/dev/null 2>&1')
xml = p('cat /data/local/tmp/ui5.xml 2>/dev/null')
if len(xml) > 200:
    texts = re.findall(r'text="([^"]+)"', xml)
    log(' | '.join([t for t in texts if t.strip()][:30]) or '(no texts)')
else:
    log('dump empty')

with open(os.path.join(DL, 'test2_proxyfix.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')