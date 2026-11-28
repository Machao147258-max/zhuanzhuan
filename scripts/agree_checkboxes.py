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
def dump():
    adb('uiautomator', 'dump', '/data/local/tmp/z.xml', timeout=60)
    subprocess.run([ADB, '-s', DEV, 'pull', '/data/local/tmp/z.xml', r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\z.xml'], capture_output=True)
    return open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\z.xml', encoding='utf-8', errors='replace').read()
def tap(x, y, wait=1.5):
    adb('input', 'tap', str(x), str(y))
    time.sleep(wait)

# checkbox1 center 149,1257-233,1341 -> (191,1299); checkbox2 -> (191,1454)
xml = dump()
if '温馨提示' in xml and '同意' in xml:
    tap(191, 1299)
    tap(191, 1454)
    xml = dump()
    print('after checkboxes: 同意 present?', '同意' in xml)
    tap(1040, 1766, wait=3)
    xml = dump()
    print('after agree: 同意 still?', '同意' in xml, '| 获取验证码 present?', '获取验证码' in xml or '验证码' in xml)
# if agreement closed, tap 获取验证码
if '同意' not in xml:
    m = re.search(r'获取验证码[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml)
    if not m:
        m = re.search(r'验证码[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml)
    if m:
        cx = (int(m.group(1))+int(m.group(3)))//2
        cy = (int(m.group(2))+int(m.group(4)))//2
        # get verify code btn is at right edge of code field
        print('tap 获取验证码 at', cx, cy)
        tap(cx, cy, wait=4)
    else:
        # fallback known pos of code area [1093,873][1363,1077]
        tap(1228, 975, wait=4)
    # pull captured
print('--- captured ---')
l = adb('cat', '/data/local/tmp/lsp_universal/logs/com.wuba.zhuanzhuan_captured.txt')
open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\captured_login4.txt', 'w', encoding='utf-8').write(l)
print('bytes:', len(l))
tails = l[-15000:]
cnt = 0
for m in re.finditer(r'\[NetCap\]\[CHAIN-FINAL\] (\w+) (https?://[^\s\]]+)', tails):
    cnt += 1
    print('FINAL:', m.group(1), m.group(2)[:150])
    if cnt > 25:
        break
for kw in ['sms', 'sendcode', 'getcode', 'verify', 'authcode', 'captcha', '13800138000', 'smscode']:
    print(f'{kw}: {l.count(kw)}')
adb('screencap', '-p', '/data/local/tmp/zz_final2.png')
subprocess.run([ADB, '-s', DEV, 'pull', '/data/local/tmp/zz_final2.png', r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_final2.png'], capture_output=True)
print('png saved')