# -*- coding: utf-8 -*-
"""locate compat-risk prompt source: apk strings + GenericHook module files + process state"""
import subprocess, os, sys, io, time, glob, re, zipfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
S = 'emulator-5556'
wd = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def adb(args, timeout=60):
    p = subprocess.run([ADB, '-s', S] + args, capture_output=True, timeout=timeout)
    return (p.stdout or b'').decode('utf-8', 'ignore'), (p.stderr or b'').decode('utf-8', 'ignore')

# 1. process state
out, _ = adb(['shell', 'pidof com.wuba.zhuanzhuan'])
print('zz pid now:', out.strip() or 'NONE')
out, _ = adb(['shell', 'ps -A | grep -iE "lspd|daemon|zygisk" | head'])
print('lspd procs:', out.strip()[:300] or 'none')

# 2. locate LSPosed modules on device
out, _ = adb(['shell', 'ls /data/adb/modules/ 2>/dev/null'])
print('modules dir:', out.strip())
out, _ = adb(['shell', 'ls -la /data/adb/lspd/ 2>/dev/null | head -20'])
print('lspd dir:', out.strip()[:800])
out, _ = adb(['shell', 'pm list packages -3 | head -30'])
print('3rd party pkgs:', out.strip())

# 3. APK strings for risk keywords: search dex strings by unzipping and grepping classes.dex
def apk_scan(apk_path, kws, max_hits=40):
    out = []
    try:
        z = zipfile.ZipFile(apk_path)
        names = [n for n in z.namelist() if n.endswith('.dex')]
        for n in names[:12]:
            d = z.read(n)
            # extract printable strings quickly
            strs = re.findall(rb'[\x20-\x7e]{4,80}', d)
            for s in strs:
                t = s.decode('latin1')
                if any(k in t for k in kws):
                    out.append((n, t))
                    if len(out) >= max_hits:
                        return out
    except Exception as e:
        out.append(('ERR', repr(e)))
    return out

for apk in [wd + r'\zz12185_base.apk']:
    print()
    print('=== risk strings in', os.path.basename(apk), '===')
    hits = apk_scan(apk, ['兼容风险', '模拟器', '风险提示', 'root', 'ROOT', 'isRoot', 'emulator', 'Emulator', '风险', 'hook检测', 'xposed', 'Frida'])
    for n, t in hits[:50]:
        print(' ', n, '|', t)

# 4. workspace files about lsp/generichook/module
print()
print('=== workspace lsp/generichook files ===')
for dp, dn, fn in os.walk(wd):
    for f in fn:
        low = f.lower()
        if any(k in low for k in ['hook', 'lsp', 'module', 'xposed', 'generic', 'frida']):
            print(os.path.join(dp, f))