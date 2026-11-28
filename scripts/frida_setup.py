import subprocess, sys, io, os, urllib.request
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
def adb(addr, *args):
    r = subprocess.run([ADB, '-s', addr, 'shell', *args], capture_output=True, text=False, timeout=60)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

# 1) App identity
print('=== com.wuba label/process ===')
print(adb('127.0.0.1:16416', 'dumpsys package com.wuba | grep -iE "label|applicationInfo|versionName"' )[:1500])
print('=== running proc ===')
print(adb('127.0.0.1:16416', 'ps -A -o PID,NAME | grep -iE "wuba|zhuan|sandy" | head -8'))

# 2) frida server on device: existing versions
print('=== device frida files ===')
print(adb('127.0.0.1:16416', 'ls -la /data/local/tmp/ | grep -iE "frida|gadget"'))

# 3) download frida-server 17.11.0 x86_64 via python
dest = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\frida-server-17.11.0-android-x86_64.xz'
if os.path.exists(dest) and os.path.getsize(dest) > 1000000:
    print('dst exists', os.path.getsize(dest))
else:
    url = 'https://github.com/frida/frida/releases/download/17.11.0/frida-server-17.11.0-android-x86_64.xz'
    print('downloading...')
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=180) as r, open(dest, 'wb') as f:
            f.write(r.read())
        print('downloaded', os.path.getsize(dest))
    except Exception as e:
        print('DL FAIL', e)