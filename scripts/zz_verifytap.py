# -*- coding: utf-8 -*-
"""tap 立即登录 button -> check if LoginActivity still opens (hook should block static JumpToLoginActivity)"""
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

log('before: ' + sh('dumpsys activity activities | grep topResumedActivity | head -1').strip())

# tap center of 立即登录 [1071,2084][1363,2192] -> (1217, 2138)
r = subprocess.run([ADB, '-s', D, 'shell', 'input tap 1217 2138'], capture_output=True, timeout=60)
log('tap: ' + (r.stdout + r.stderr).decode('utf-8', errors='replace').strip())
time.sleep(6)

log('after tap: ' + sh('dumpsys activity activities | grep topResumedActivity | head -1').strip())
log('focus: ' + sh('dumpsys window windows | grep mCurrentFocus | head -1').strip())

# LSP-U logs around mock hits
log('=== LSP-U mock/jump logs ===')
l = sh('logcat -d -t 500 -s LSP-U:*')
cnt = 0
for ln in l.splitlines():
    if any(k in ln for k in ['JumpToLogin', 'MOCK', 'mock', 'LoginActivity', 'show', 'Dialog']):
        log(ln[:240]); cnt += 1
        if cnt > 25: break
log('(lsp lines checked: %d, hits %d)' % (len(l.splitlines()), cnt))

with open(os.path.join(DL, 'test2_verify_tap.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')