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

# wait for privacy dialog / main page
time.sleep(6)
print('--- current top activity ---')
a = adb('dumpsys', 'activity', 'top')
import re
m = re.search(r'ACTIVITY ([\w./]+)', a)
print('top:', m.group(1) if m else '?')
# tap privacy agree if visible (bounds from previous session [720,1985][1360,2169] center 1040,2077)
adb('input', 'tap', '1040', '2077')
time.sleep(3)
# scroll 4 times to trigger image decode (incl GIF)
for i in range(4):
    adb('input', 'swipe', '720', '1400', '720', '400', '250')
    time.sleep(3)
time.sleep(10)  # let decode settle
print('--- zz processes after scroll ---')
ps = adb('ps', '-A', '-o', 'PID,NAME,PPID')
print('\n'.join(l for l in ps.splitlines() if 'wuba' in l))
if 'com.wuba.zhuanzhuan ' in ps:
    print('ZZ ALIVE')
else:
    print('ZZ DEAD/CRASHED')
# crash buffer
print('--- crash buffer (utf-16le handled by python) ---')
cr = adb('logcat', '-b', 'crash', '-d', '-t', '40')
open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\crash_check2.txt', 'wb').write(cr.encode('utf-16-le'))
print('crash buffer saved; len:', len(cr))
# captured growing?
l = adb('cat', '/data/local/tmp/lsp_universal/logs/com.wuba.zhuanzhuan_captured.txt')
open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\captured_after_fix.txt', 'w', encoding='utf-8').write(l)
print('captured bytes:', len(l))