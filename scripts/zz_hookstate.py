# -*- coding: utf-8 -*-
"""back to main, check LSP-U log files for hook registration, confirm config on device"""
import subprocess, sys, io, os, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def sh(cmd, t=60):
    r = subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

out = []
log = out.append

# back out of LoginActivity
sh('input keyevent 4'); time.sleep(2)
log('focus: ' + sh('dumpsys activity activities | grep topResumedActivity | head -1').strip())

# config presence + hash on device
log('=== device config ===')
log(sh('ls -la /data/local/tmp/lsp_universal/'))
log('md5: ' + sh('md5sum /data/local/tmp/lsp_universal/config.json').strip())
log('grep login hooks:')
log(sh('grep -E "JumpToLogin|WebViewLogin" /data/local/tmp/lsp_universal/config.json'))

# LSP-U logs dir
log('=== LSP-U log files ===')
log(sh('ls -la /data/local/tmp/lsp_universal/logs/ 2>/dev/null | head -20'))

# search log files for hook registration / errors
log('=== LSP-U log content (login/hook/error) ===')
l = sh('cat /data/local/tmp/lsp_universal/logs/*.log 2>/dev/null | tail -2000')
hits = [ln for ln in l.splitlines() if any(k in ln for k in ['JumpToLogin', 'WebViewLogin', 'LoginActivity', 'hook', 'Hook', 'error', 'Error', 'fail', 'registered', 'mock'])]
for ln in hits[-50:]:
    log(ln[:260])
if not hits:
    log('(no login/hook lines; tail 40:)')
    for ln in l.splitlines()[-40:]:
        log(ln[:260])

with open(os.path.join(DL, 'test2_hookstate.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')