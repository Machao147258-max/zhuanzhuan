# -*- coding: utf-8 -*-
"""push config, restart zhitong, verify dialog suppressed"""
import subprocess, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'
PKG = 'net.unitepower.zhitong'
LOCAL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_cfg_utf8.json'

def p(cmd, t=90):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

def psh(cmd, t=120):
    r = subprocess.run([ADB, '-s', SER, 'shell', 'su -c "%s"' % cmd.replace('"','\\"')], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

# push via /data/local/tmp then su cp (adb root may be unavailable)
r = subprocess.run([ADB, '-s', SER, 'push', LOCAL, '/data/local/tmp/zz_cfg_new.json'], capture_output=True, timeout=120)
print('push:', r.stdout.decode('utf-8','replace'), r.stderr.decode('utf-8','replace'))
print('cp:', psh('cp /data/local/tmp/zz_cfg_new.json /data/local/tmp/lsp_universal/config.json && cat /data/local/tmp/lsp_universal/config.json | grep -c onProcess402'))
print('--- force-stop ---')
p(f'am force-stop {PKG}')
time.sleep(2)
p('logcat -c')
print('--- launch ---')
print(p(f'monkey -p {PKG} -c android.intent.category.LAUNCHER 1'))
time.sleep(12)
print('--- status tail ---')
print(p('tail -18 /data/local/tmp/lsp_universal/status.txt'))
print('--- LSP-U errors ---')
out = p('logcat -d -s LSP-U:* 2>/dev/null')
for ln in out.splitlines():
    low = ln.lower()
    if any(k in low for k in ['fail', 'class not found', 'zhitong', 'mock', 'dialog']):
        print(ln[:400])