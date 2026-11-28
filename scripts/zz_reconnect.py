# -*- coding: utf-8 -*-
"""reconnect adb to sandbox, verify device online"""
import subprocess, sys, io, os, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'

def sh(cmd, t=60):
    r = subprocess.run(cmd, capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

out = []
log = out.append

log('adb devices:')
log(sh([ADB, 'devices', '-l']))

# reconnect attempts
for i in range(3):
    log('connect try %d: %s' % (i+1, sh([ADB, 'connect', D]).strip()))
    time.sleep(2)
    st = sh([ADB, 'devices']).strip()
    log('devices: %s' % st)
    if D in st and 'offline' not in st:
        break

# maybe restart adb server
if D not in sh([ADB, 'devices']):
    log('kill-server + start-server')
    log(sh([ADB, 'kill-server']))
    time.sleep(2)
    log(sh([ADB, 'start-server']))
    time.sleep(3)
    log('connect: ' + sh([ADB, 'connect', D]).strip())
    time.sleep(2)
    log('devices: ' + sh([ADB, 'devices']).strip())

# check shell works
r = subprocess.run([ADB, '-s', D, 'shell', 'echo OK'], capture_output=True, timeout=30)
log('shell test: ' + (r.stdout + r.stderr).decode('utf-8', errors='replace').strip())

out_text = '\n'.join(out)
open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\test2_adbreconnect.txt', 'w', encoding='utf-8').write(out_text)
print('WROTE'); print(out_text)