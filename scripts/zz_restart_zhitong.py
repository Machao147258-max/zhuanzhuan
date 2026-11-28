# -*- coding: utf-8 -*-
"""restart zhitong to load new config, then verify mock takes effect"""
import subprocess, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'
PKG = 'net.unitepower.zhitong'

def p(cmd, t=90):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

print('--- force-stop ---')
print(p(f'am force-stop {PKG}'))
time.sleep(3)
print('--- clear log ---')
p('logcat -c')
print('--- launch ---')
print(p(f'monkey -p {PKG} -c android.intent.category.LAUNCHER 1'))
time.sleep(12)
print('--- pid ---')
print(p(f'pidof {PKG}'))
print('--- status tail (zhitong) ---')
print(p('tail -30 /data/local/tmp/lsp_universal/status.txt'))
print('--- LSP-U logcat (zhitong/hook/mock) ---')
out = p('logcat -d 2>/dev/null')
for ln in out.splitlines():
    low = ln.lower()
    if any(k in low for k in ['zhitong', 'lsp-u', 'hook', 'mock', 'onprocess402', 'registerlogin']):
        print(ln[:400])