import subprocess, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
DEV = '127.0.0.1:16480'
def adb(*args, timeout=120):
    try:
        r = subprocess.run([ADB, '-s', DEV, 'shell', *args], capture_output=True, text=False, timeout=timeout)
        return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')
    except Exception as e:
        return f'ERR {e}'

print('--- zz processes ---')
ps = adb('ps', '-A', '-o', 'PID,NAME')
zz = '\n'.join(l for l in ps.splitlines() if 'wuba' in l)
print(zz)
alive = 'com.wuba.zhuanzhuan ' in ps or 'com.wuba.zhuanzhuan:' in ps
print('ALIVE:', alive)
# foreground app
fg = adb('dumpsys', 'window', 'windows')
import re
m = re.search(r'mCurrentFocus=.*?([\w./]+)', fg)
print('focus:', m.group(1) if m else '?')
# relaunch zz to foreground if dead
if not alive:
    print(adb('am', 'start', '-n', 'com.wuba.zhuanzhuan/.presentation.view.activity.LaunchActivity').strip()[:200])
    time.sleep(8)
    ps = adb('ps', '-A', '-o', 'PID,NAME')
    print('after relaunch:\n' + '\n'.join(l for l in ps.splitlines() if 'wuba' in l))
    alive = 'com.wuba.zhuanzhuan ' in ps or 'com.wuba.zhuanzhuan:' in ps
    print('ALIVE now:', alive)
# screenshot + ui dump
if alive:
    adb('screencap', '-p', '/data/local/tmp/zz_v.png')
    r = subprocess.run([ADB, '-s', DEV, 'pull', '/data/local/tmp/zz_v.png', r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_v.png'], capture_output=True)
    print('screenshot pull:', r.returncode)
    adb('uiautomator', 'dump', '/data/local/tmp/zz_v.xml')
    r2 = subprocess.run([ADB, '-s', DEV, 'pull', '/data/local/tmp/zz_v.xml', r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_v.xml'], capture_output=True)
    print('xml pull:', r2.returncode)