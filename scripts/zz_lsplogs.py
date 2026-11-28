# -*- coding: utf-8 -*-
"""check LSP-U logs dir + logcat for hook registration results"""
import subprocess, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def adb(cmd, t=60):
    return subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t).stdout.decode('utf-8', errors='replace')

out = []
log = out.append

log('=== LSP-U logs dir ===')
log(adb('ls -la /data/local/tmp/lsp_universal/logs/ 2>&1'))
for f in adb('ls /data/local/tmp/lsp_universal/logs/ 2>/dev/null').split():
    log('--- %s (tail) ---' % f)
    log(adb('tail -c 4000 /data/local/tmp/lsp_universal/logs/%s 2>&1' % f))

log('=== logcat: LSP_U tags ===')
log(adb('logcat -d -t 3000 2>&1 | grep -a -i -E "LSP_U|lsp_universal|ShPP|SharedPrefs|getString|hook#|hook|register" | tail -80', t=90))

log('=== utp process alive ===')
log(adb('ps -A | grep -a zhitong'))

log('=== top activity ===')
log(adb('dumpsys activity activities 2>&1 | grep -a -E "topResumedActivity|ResumedActivity" | head -5', t=60))

with open(os.path.join(DL, 'test17_lsplogs.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')