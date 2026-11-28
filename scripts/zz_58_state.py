# -*- coding: utf-8 -*-
"""test-1 (emulator-5560): com.wuba status, launchability, lsp config sync, login UI"""
import subprocess, sys, io, time, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = 'emulator-5560'

def p(cmd, t=90):
    r = subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

print('===== com.wuba installed? =====')
print(p('pm path com.wuba'))
print(p('dumpsys package com.wuba | grep -E "versionName|primaryCpuAbi|secondaryCpuAbi"'))
print('===== clear log, launch =====')
p('logcat -c')
print(p('monkey -p com.wuba -c android.intent.category.LAUNCHER 1'))
time.sleep(14)
print('===== focus =====')
print(p('dumpsys window | grep -E "mCurrentFocus|mFocusedApp"'))
print('===== crash? =====')
out = p('logcat -d -s AndroidRuntime:E 2>/dev/null | tail -40')
print(out if out.strip() else '(no crash)')
print('===== current UI =====')
p('rm -f /data/local/tmp/ui58.xml'); p('uiautomator dump /data/local/tmp/ui58.xml')
xml = p('cat /data/local/tmp/ui58.xml')
for m in re.finditer(r'<node[^>]*/?>', xml):
    n = m.group(0)
    t = re.search(r'text="([^"]*)"', n); d = re.search(r'resource-id="([^"]*)"', n)
    b = re.search(r'bounds="([^"]*)"', n); cl = re.search(r'class="([^"]*)"', n)
    txt = t.group(1) if t else ''; rid = d.group(1) if d else ''; bnd = b.group(1) if b else ''
    if txt or rid:
        print('text=%r id=%r cls=%s bounds=%s' % (txt, rid, cl.group(1) if cl else '', bnd))
print('===== lsp status / config =====')
print(p('tail -15 /data/local/tmp/lsp_universal/status.txt 2>/dev/null'))
print(p('grep -c "com.wuba" /data/local/tmp/lsp_universal/config.json 2>/dev/null; grep -c "zhitong" /data/local/tmp/lsp_universal/config.json 2>/dev/null'))