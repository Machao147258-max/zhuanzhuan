# -*- coding: utf-8 -*-
"""diagnose: ns frida arch/version, process death reason, LSPosed presence, workspace modules"""
import subprocess, os, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
S = 'emulator-5556'

def adb(args, timeout=60):
    p = subprocess.run([ADB, '-s', S] + args, capture_output=True, timeout=timeout)
    return (p.stdout or b'').decode('utf-8', 'ignore'), (p.stderr or b'').decode('utf-8', 'ignore')

# 1. ns binary info
out, err = adb(['shell', 'file /data/local/tmp/x/ns 2>/dev/null || ls -la /data/local/tmp/x/ns'])
print('=== ns file ===\n', out.strip()[:500])

# 2. tombstones / dropbox for zz crash
out, err = adb(['shell', 'ls -t /data/tombstones/ 2>/dev/null | head -8'])
print('=== tombstones ===\n', out.strip())
out, err = adb(['shell', 'ls -t /data/system/dropbox/ 2>/dev/null | grep -iE "crash|anr" | head -8'])
print('=== dropbox ===\n', out.strip())

# 3. LSPosed frames
out, err = adb(['shell', 'pm list packages | grep -iE "lsp|edxposed|riru|zygisk"'])
print('=== lsp packages ===\n', out.strip() or 'none')
out, err = adb(['shell', 'ls /data/adb/ 2>/dev/null'])
print('=== /data/adb ===\n', out.strip()[:400])
out, err = adb(['shell', 'ls /data/adb/modules/ 2>/dev/null'])
print('=== /data/adb/modules ===\n', out.strip())

# 4. check zygote lsp process
out, err = adb(['shell', 'ps -A | grep -iE "lsp|zygisk|riru" | head -5'])
print('=== lsp procs ===\n', out.strip() or 'none')

# 5. dumpsys for zz lmk adj
out, err = adb(['shell', 'dumpsys meminfo com.wuba.zhuanzhuan 2>/dev/null | head -5'])
print('=== meminfo ===\n', out.strip()[:300])

# 6. workspace module search
print()
print('=== workspace frida/lsp modules ===')
roots = [r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19']
for root in roots:
    if not os.path.exists(root):
        continue
    for dp, dn, fn in os.walk(root):
        for f in fn:
            low = f.lower()
            if low.endswith(('.js', '.py', '.zip', '.apk')) and os.path.getsize(os.path.join(dp, f)) < 100_000_000:
                print(os.path.join(dp, f))