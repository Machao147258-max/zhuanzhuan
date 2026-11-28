# -*- coding: utf-8 -*-
"""检查 nsfull/nosuke-server 监听端口 + App 进程 + libsignLib 位置。"""
import subprocess, sys, time
sys.stdout.reconfigure(encoding='utf-8')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'

def adb(*a):
    r = subprocess.run([ADB, '-s', '127.0.0.1:7555'] + list(a), capture_output=True, timeout=60)
    return r.stdout.decode('utf-8', 'replace')

print('=== netstat listen ===')
print(adb('shell', 'su', '-c', 'netstat -tlnp 2>/dev/null | grep -E "456|8080"'))
print('=== app proc ===')
time.sleep(3)
out = adb('shell', 'ps', '-A')
for l in out.splitlines():
    if 'zhuanzhuan' in l or 'wuba' in l:
        print(l)
print('=== lib dir ===')
print(adb('shell', 'su', '-c', 'ls -la /data/app/~~9zPnd7SJr-lvGI9zpsXjFw==/com.wuba.zhuanzhuan-ds-bCceEsovTpZ9KDij-eQ==/lib/arm64/ 2>/dev/null | head -40'))
print('=== ns file real path ===')
print(adb('shell', 'su', '-c', 'ls -la /data/local/tmp/ns* 2>/dev/null; ls -la /data/local/tmp/*ns* 2>/dev/null; which ns nsfull 2>/dev/null'))
print('=== nsfull cmdline ===')
print(adb('shell', 'su', '-c', 'cat /proc/2796/cmdline 2>/dev/null; echo; ls -la /proc/2796/exe 2>/dev/null'))