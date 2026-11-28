import subprocess, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ADB = r"D:\MuMuPlayer\nx_main\adb.exe"
def sh(*args, timeout=60):
    try:
        r = subprocess.run([ADB, '-s', '127.0.0.1:7555'] + list(args), capture_output=True, timeout=timeout, encoding='utf-8', errors='replace')
        return (r.stdout or '') + (r.stderr or '')
    except Exception as e:
        return 'ERR: %s' % e
time.sleep(20)
out = sh('shell', 'dumpsys', 'window')
for l in out.splitlines():
    if 'mCurrentFocus' in l:
        print('FOCUS:', l.strip())
out = sh('shell', 'ps', '-A')
procs = [l for l in out.splitlines() if 'zhuanzhuan' in l]
print('PROCS:', len(procs))
for l in procs[:3]:
    print('  ', l[:110])
# crash 检查
out = sh('shell', 'logcat', '-d', '-t', '200')
crashes = [l for l in out.splitlines() if ('FATAL' in l or 'AndroidRuntime' in l) and 'zhuanzhuan' in l]
print('CRASH lines:', len(crashes))
for l in crashes[:5]:
    print('  ', l[:200])
# 截屏看看界面
sh('shell', 'screencap', '-p', '/sdcard/zz.png')
sh('pull', '/sdcard/zz.png', r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6\zz_screen.png')