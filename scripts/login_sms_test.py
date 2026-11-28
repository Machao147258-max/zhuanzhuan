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
adb('input', 'tap', '765', '755')
time.sleep(0.8)
adb('input', 'text', '13800138000')
time.sleep(0.8)
adb('input', 'tap', '1228', '975')  # 获取验证码
time.sleep(5)
# pull captured and analyze
l = adb('cat', '/data/local/tmp/lsp_universal/logs/com.wuba.zhuanzhuan_captured.txt')
open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\captured_login.txt', 'w', encoding='utf-8').write(l)
print('captured bytes:', len(l))
# last 15 CHAIN-FINAL entries
tails = l[-8000:]
for m in re.finditer(r'\[NetCap\]\[CHAIN-FINAL\] (\w+) (https?://[^\s\]]+)', tails):
    print('FINAL:', m.group(1), m.group(2)[:140])
# sms/login keywords
for kw in ['sms', 'smscode', 'sendcode', 'getcode', 'verify', '13800138000', 'phone', 'login', 'authcode']:
    print(f'{kw}: {l.count(kw)}')
# any new FATAL/ULE after login interaction
for kw in ['FATAL', 'UnsatisfiedLinkError', 'libmmkv', 'nativeCreate', 'DUHelper']:
    print(f'{kw}: {l.count(kw)}')
# screenshot current state
adb('screencap', '-p', '/data/local/tmp/zz_aftercode.png')
subprocess.run([ADB, '-s', DEV, 'pull', '/data/local/tmp/zz_aftercode.png', r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_aftercode.png'], capture_output=True)
print('png pulled')
# check app still alive
ps = adb('ps', '-A', '-o', 'PID,NAME')
zz = [x for x in ps.splitlines() if 'wuba.zhuanzhuan' in x]
print('zz procs:', zz)