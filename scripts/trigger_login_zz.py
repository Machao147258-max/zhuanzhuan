import subprocess, sys, io, time, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
DEV = '127.0.0.1:16480'
def adb(*args, timeout=120):
    try:
        r = subprocess.run([ADB, '-s', DEV, 'shell', *args], capture_output=True, text=False, timeout=timeout)
        return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')
    except Exception as e:
        return f'ERR {e}'
# tap 立即登录
adb('input', 'tap', '1217', '2138')
time.sleep(4)
# dump ui
adb('uiautomator', 'dump', '/data/local/tmp/zz_login.xml')
r = subprocess.run([ADB, '-s', DEV, 'pull', '/data/local/tmp/zz_login.xml', r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_login.xml'], capture_output=True)
print('pull:', r.returncode)
xml = open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_login.xml', encoding='utf-8', errors='replace').read()
print('--- visible text nodes (login dialog?) ---')
for m in re.finditer(r'<node[^>]*text="([^"]+)"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"[^>]*/?>', xml):
    t, x1, y1, x2, y2 = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5))
    if t.strip():
        print(f'{t[:40]:42s} center=({(x1+x2)//2},{(y1+y2)//2})')
# logcat login-related
print('--- logcat login class tail ---')
lg = adb('logcat', '-d', '-t', '200')
lgs = [l for l in lg.splitlines() if any(k in l.lower() for k in ['login', 'auth', 'zhuanzhuan', 'wuba'])]
print('\n'.join(lgs[-25:]))