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
adb('input', 'tap', '1040', '1766')  # 同意
time.sleep(2)
adb('input', 'tap', '1228', '975')  # 获取验证码 again
time.sleep(6)
l = adb('cat', '/data/local/tmp/lsp_universal/logs/com.wuba.zhuanzhuan_captured.txt')
open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\captured_login2.txt', 'w', encoding='utf-8').write(l)
print('captured bytes:', len(l))
# find new CHAIN-FINAL near tail
tails = l[-10000:]
for m in re.finditer(r'\[NetCap\]\[CHAIN-FINAL\] (\w+) (https?://[^\s\]]+)', tails):
    print('FINAL:', m.group(1), m.group(2)[:150])
# sms keywords
for kw in ['sms', 'smscode', 'sendcode', 'getcode', 'verify', '13800138000', 'authcode', 'captcha']:
    print(f'{kw}: {l.count(kw)}')
# UI state
adb('uiautomator', 'dump', '/data/local/tmp/zz_login3.xml')
subprocess.run([ADB, '-s', DEV, 'pull', '/data/local/tmp/zz_login3.xml', r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_login3.xml'], capture_output=True)
xml = open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_login3.xml', encoding='utf-8', errors='replace').read()
for m in re.finditer(r'<node[^>]*text="([^"]*)"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
    t, x1, y1, x2, y2 = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5))
    if t.strip():
        print(f'UI [{x1},{y1}][{x2},{y2}] {t[:60]}')