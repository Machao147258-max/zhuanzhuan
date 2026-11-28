# -*- coding: utf-8 -*-
import subprocess, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def sh(args, t=60):
    return subprocess.run(args, capture_output=True, timeout=t).stdout.decode('utf-8', 'replace') + subprocess.run(args, capture_output=True, timeout=t).stderr.decode('utf-8', 'replace')

def adb(cmd, t=60):
    r = subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', 'replace')

out = []
log = out.append
log('=== reconnect ===')
log(subprocess.run([ADB, 'connect', '127.0.0.1:16416'], capture_output=True, timeout=30).stdout.decode('utf-8', 'replace').strip())
log(adb('getprop ro.product.model').strip())
log('=== lsp files ===')
log(adb('ls -la /data/local/tmp/lsp_universal/ 2>&1'))
log('=== config on device ===')
log(adb('cat /data/local/tmp/lsp_universal/config.json 2>&1')[:4000])
log('=== procs ===')
log(adb('ps -A 2>/dev/null | grep -E "zhuanzhuan|unitepower|lsp|universal" | head -8'))
log('=== top/focus ===')
log(adb('dumpsys activity activities 2>/dev/null | grep -E "topResumedActivity" | head -2'))
log(adb('dumpsys window 2>/dev/null | grep -E "mCurrentFocus|mFocusedApp" | head -2'))
open(os.path.join(DL, 'test2_state.txt'), 'w', encoding='utf-8').write('\n'.join(out))
print('WROTE')