# -*- coding: utf-8 -*-
"""capture compat-risk toast/dialog from zz + grep smali for risk detection"""
import subprocess, os, sys, io, time, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
S = 'emulator-5556'
wd = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def adb(args, timeout=60):
    p = subprocess.run([ADB, '-s', S] + args, capture_output=True, timeout=timeout)
    return (p.stdout or b'').decode('utf-8', 'ignore'), (p.stderr or b'').decode('utf-8', 'ignore')

# 1. capture logcat while launching (risk toast keyword)
adb(['logcat', '-c'])
out, _ = adb(['shell', 'am force-stop com.wuba.zhuanzhuan'])
out, _ = adb(['shell', 'am start -n com.wuba.zhuanzhuan/.presentation.view.activity.LaunchActivity'])
time.sleep(8)
out, _ = adb(['logcat', '-d', '-t', '2000'])
lines = out.splitlines()
keep = []
for l in lines:
    ll = l.lower()
    if any(k in ll for k in ['risk', '兼容', '风险', 'danger', 'emulat', 'qemu', 'root', 'su ', 'hook', 'frida',
                             'xposed', 'detect', 'warn', 'dialog', 'toast', 'notice']):
        keep.append(l)
print('=== risk-related logcat (%d) ===' % len(keep))
for l in keep[-70:]:
    print(l[:240])

# 2. UI dump for visible dialog
out, _ = adb(['shell', 'uiautomator dump /sdcard/ui.xml 2>/dev/null && cat /sdcard/ui.xml'])
if out:
    import re
    texts = re.findall(r'text="([^"]{2,80})"', out)
    print()
    print('=== UI texts ===')
    for t in texts[:40]:
        print(' ', t)
else:
    print('ui dump empty')

# 3. smali grep for risk/compat
print()
print('=== smali grep risk keywords ===')
smali_dirs = glob.glob(wd + r'\smali*')
print('smali dirs:', smali_dirs[:5])
import re as _re
hits = {}
for root in smali_dirs[:1]:
    for dp, dn, fn in os.walk(root):
        for f in fn:
            if not f.endswith('.smali'):
                continue
            p = os.path.join(dp, f)
            try:
                txt = open(p, 'r', encoding='utf-8', errors='ignore').read()
            except Exception:
                continue
            for kw in ['compat', 'EmulatorDetect', 'isEmulator', 'risk', 'RiskControl', '风控', '兼容']:
                if kw.lower() in txt.lower():
                    hits.setdefault(kw, []).append(p)
                    break
for kw, paths in hits.items():
    print(kw, '->', len(paths), 'files, e.g.', paths[:3])