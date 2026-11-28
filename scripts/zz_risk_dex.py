# -*- coding: utf-8 -*-
"""find compat-risk strings (UTF-8 chinese) in zz dex + locate GenericHook config"""
import subprocess, os, sys, io, re, zipfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
S = 'emulator-5556'
wd = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def adb(args, timeout=60):
    p = subprocess.run([ADB, '-s', S] + args, capture_output=True, timeout=timeout)
    return (p.stdout or b'').decode('utf-8', 'ignore'), (p.stderr or b'').decode('utf-8', 'ignore')

# 1. scan dex for chinese risk strings
z = zipfile.ZipFile(wd + r'\zz12185_base.apk')
dexes = [n for n in z.namelist() if n.endswith('.dex')]
print('dex count:', len(dexes))
kws = ['兼容', '风险', '模拟器', '检测到', '危险环境', '不安全', 'root权限', 'Root权限', '已root', '虚拟机', '非官方', '安全风险', '存在风险', '有风险']
found = {}
for n in dexes:
    d = z.read(n)
    # utf-8 chinese strings
    for m in re.finditer(rb'[\xe4-\xe9][\x80-\xbf][\x80-\xbf](?:[\x20-\x7e\xe4-\xe9][\x80-\xbf][\x80-\xbf]|[\x20-\x7e]){1,30}', d):
        try:
            t = m.group().decode('utf-8')
        except Exception:
            continue
        if any(k in t for k in kws):
            found.setdefault(t, set()).add(n)
print()
print('=== chinese risk strings ===')
for t, srcs in list(found.items())[:80]:
    print(' ', t, '<-', list(srcs)[:2])

# 2. GenericHook config on device
out, _ = adb(['shell', 'ls -la /data/adb/lspd/config/ 2>/dev/null'])
print()
print('=== lspd config ===')
print(out.strip()[:1000])
out, _ = adb(['shell', 'find /data/adb/lspd/config -type f 2>/dev/null | head -20'])
print(out.strip())
# module scope config
out, _ = adb(['shell', 'cat /data/adb/lspd/config/modules_config.json 2>/dev/null | head -60'])
print('modules_config:', out.strip()[:1500])
# kpl.hook own files
out, _ = adb(['shell', 'ls -la /data/user/0/com.kpl.hook/ 2>/dev/null | head -20'])
print('kpl.hook dir:', out.strip()[:600])
out, _ = adb(['shell', 'cat /data/user/0/com.kpl.hook/files/hook_config.json 2>/dev/null | head -80'])
print('kpl config:', out.strip()[:2000])