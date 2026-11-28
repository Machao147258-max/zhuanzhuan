import subprocess, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ADB = r"D:\MuMuPlayer\nx_main\adb.exe"
def sh(*args, timeout=60):
    try:
        r = subprocess.run([ADB, '-s', '127.0.0.1:7555'] + list(args), capture_output=True, timeout=timeout, encoding='utf-8', errors='replace')
        return (r.stdout or '') + (r.stderr or '')
    except Exception as e:
        return 'ERR: %s' % e
# 启动
print('== launch ==')
print(sh('shell', 'am', 'start', '-n', 'com.wuba.zhuanzhuan/.activity.WelcomeActivity', timeout=60)[-200:])
time.sleep(12)
print('== focus ==')
print(sh('shell', 'dumpsys', 'window', 'displays')[:0] or '')
out = sh('shell', 'dumpsys', 'window')
for l in out.splitlines():
    if 'mCurrentFocus' in l or 'mFocusedApp' in l:
        print('   ', l.strip())
print('== procs ==')
out = sh('shell', 'ps', '-A')
for l in out.splitlines():
    if 'zhuanzhuan' in l:
        print('   ', l[:120])