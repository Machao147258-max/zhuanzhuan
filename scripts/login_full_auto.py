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
    r = subprocess.run([ADB, '-s', DEV, 'pull', '/data/local/tmp/z.xml', r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\z.xml'], capture_output=True)
    if r.returncode != 0:
        return ''
    return open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\z.xml', encoding='utf-8', errors='replace').read()
def center_of(xml, text):
    m = re.search(r'text="' + re.escape(text) + r'"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml)
    if not m:
        return None
    return ((int(m.group(1))+int(m.group(3)))//2, (int(m.group(2))+int(m.group(4)))//2)
def tap(x, y):
    adb('input', 'tap', str(x), str(y))
    time.sleep(1.5)

print('step1: tap 立即登录')
xml = dump()
c = center_of(xml, '立即登录') or (1217, 2138)
tap(c[0], c[1])
time.sleep(2)
xml = dump()
print('  立即登录' in xml, '手机号' in xml)
print('step2: tap phone field + type')
c = center_of(xml, '输入手机号码')
if not c:
    # fallback known
    c = (960, 755)
tap(c[0], c[1])
time.sleep(0.8)
adb('input', 'text', '13800138000')
time.sleep(0.8)
print('step3: tap 获取验证码')
c = center_of(xml, '获取验证码')
if not c:
    m = re.search(r'text="输入短信验证码"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml)
    c = ((int(m.group(1))+int(m.group(3)))//2 + 170, (int(m.group(2))+int(m.group(4)))//2) if m else (1228, 975)
tap(c[0], c[1])
time.sleep(2.5)
# possibly agreement dialog
xml = dump()
agree = center_of(xml, '同意')
if agree:
    print('step4: agreement dialog -> tap 同意 at', agree)
    tap(agree[0], agree[1])
    time.sleep(2)
    xml = dump()
    agree = center_of(xml, '同意')
    if agree:
        print('  still there, tap again')
        tap(agree[0], agree[1])
        time.sleep(2)
else:
    print('step4: no agreement dialog (maybe already agreed / toast)')
# pull captured
print('step5: pull captured')
l = adb('cat', '/data/local/tmp/lsp_universal/logs/com.wuba.zhuanzhuan_captured.txt')
open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\captured_login3.txt', 'w', encoding='utf-8').write(l)
print('captured bytes:', len(l))
tails = l[-12000:]
cnt = 0
for m in re.finditer(r'\[NetCap\]\[CHAIN-FINAL\] (\w+) (https?://[^\s\]]+)', tails):
    cnt += 1
    print('FINAL:', m.group(1), m.group(2)[:150])
    if cnt > 20:
        break
for kw in ['sms', 'smscode', 'sendcode', 'getcode', 'verify', 'authcode', 'captcha', '13800138000']:
    print(f'{kw}: {l.count(kw)}')
# screenshot
adb('screencap', '-p', '/data/local/tmp/zz_final.png')
subprocess.run([ADB, '-s', DEV, 'pull', '/data/local/tmp/zz_final.png', r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_final.png'], capture_output=True)
print('png saved')