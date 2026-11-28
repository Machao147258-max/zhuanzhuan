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

# tap 继续使用
adb('input', 'tap', '411', '1481')
time.sleep(5)
# scroll to trigger feed/images/gifs
for i in range(6):
    adb('input', 'swipe', '720', '1500', '720', '400', '220')
    time.sleep(2.5)
time.sleep(12)
print('--- zz alive? ---')
ps = adb('ps', '-A', '-o', 'PID,NAME')
zz = '\n'.join(l for l in ps.splitlines() if 'wuba' in l)
print(zz)
alive = 'com.wuba.zhuanzhuan ' in ps or 'com.wuba.zhuanzhuan:' in ps
print('ALIVE:', alive)
# crash buffer
cr = adb('logcat', '-b', 'crash', '-d', '-t', '50')
open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\crash_check3.txt', 'wb').write(cr.encode('utf-16-le'))
print('crash saved len', len(cr))
# fresh captured
l = adb('cat', '/data/local/tmp/lsp_universal/logs/com.wuba.zhuanzhuan_captured.txt')
open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\captured_after_scroll.txt', 'w', encoding='utf-8').write(l)
print('captured bytes:', len(l))
# screenshot
adb('screencap', '-p', '/data/local/tmp/zz_home.png')
subprocess.run([ADB, '-s', DEV, 'pull', '/data/local/tmp/zz_home.png', r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_home.png'], capture_output=True)
print('shot pulled')