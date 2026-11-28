# -*- coding: utf-8 -*-
"""capture full logcat around login: net_capture body, job5156 requests"""
import subprocess, sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'

def p(cmd, t=60):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

# full logcat dump, grep for job5156 / eyasapi / login / netcap patterns
out = p('logcat -d 2>/dev/null')
lines = out.splitlines()
print('total lines:', len(lines))
pats = ['job5156', 'eyasapi', 'dynamic/login', 'NetCap', 'net_capture', 'NetworkCapture', 'response', 'Response', '402', 'isCheckAccount', 'mobile=138', 'token', 'sms']
seen = set()
for ln in lines:
    low = ln.lower()
    for pat in pats:
        if pat.lower() in low and (ln[:19] not in seen):
            seen.add(ln[:19])
            print(ln[:400])
            break