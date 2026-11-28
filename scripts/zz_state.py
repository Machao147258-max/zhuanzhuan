# -*- coding: utf-8 -*-
import subprocess, sys, io, os, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'

def adb(cmd, t=60):
    return subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t).stdout.decode('utf-8', 'replace')

out = []
out.append('=== status ===')
out.append(adb('tail -30 /data/local/tmp/lsp_universal/status.txt 2>/dev/null'))
out.append('=== config targets on device ===')
out.append(adb('cat /data/local/tmp/lsp_universal/config.json 2>/dev/null')[:5000])
out.append('=== procs ===')
out.append(adb('ps -A | grep -E "zhuanzhuan|unitepower|lsp|universal" | head -8'))
out.append('=== top ===')
out.append(adb('dumpsys activity activities | grep -E "topResumedActivity" | head -2'))
out.append(adb('dumpsys window 2>/dev/null | grep -E "mCurrentFocus|mFocusedApp" | head -2'))
open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\test2_state.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('WROTE')