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
# screenshot login dialog
adb('screencap', '-p', '/data/local/tmp/zz_login.png')
subprocess.run([ADB, '-s', DEV, 'pull', '/data/local/tmp/zz_login.png', r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_login.png'], capture_output=True)
print('login png pulled')
# type test phone number into field
adb('input', 'tap', '765', '755')  # phone field
adb('input', 'text', '13800138000')
time.sleep(1)
adb('input', 'tap', '1228', '975')  # 获取验证码
time.sleep(3)
# pull captured + check sms/verify/sendcode endpoints
l = adb('cat', '/data/local/tmp/lsp_universal/logs/com.wuba.zhuanzhuan_captured.txt')
open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\captured_login.txt', 'w', encoding='utf-8').write(l)
print('captured bytes:', len(l))
for kw in ['sms', 'smscode', 'sendcode', 'verifycode', 'getcode', 'verify', 'login', 'phone', '13800138000', 'auth', 'tokenlogin']:
    print(f'{kw}: {l.count(kw)}')
# tail-end context around recent login-ish requests
tails = l[-6000:]
for m in re.finditer(r'\[NetCap\]\[CHAIN-FINAL\] (\w+) (https?://[^\s\]]+)', tails):
    print('FINAL:', m.group(1), m.group(2)[:130])
# new crash sources?
for kw in ['DUHelper', 'No implementation', 'FATAL']:
    print(f'{kw}: {l.count(kw)}')