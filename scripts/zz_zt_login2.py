# -*- coding: utf-8 -*-
"""proper login flow: focus phone, input, check agreement, tap next"""
import subprocess, sys, io, re, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'

def sh(args, t=60):
    r = subprocess.run([ADB, '-s', SER] + args, capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace')

def get_bounds(xml, rid_sub):
    m = re.search(r'resource-id="[^"]*%s"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"' % re.escape(rid_sub), xml)
    if m:
        x1, y1, x2, y2 = map(int, m.groups())
        return (x1 + x2) // 2, (y1 + y2) // 2
    return None

xml = sh(['shell', 'cat', '/sdcard/zz_ui3.xml'])
if 'login_account' not in xml:
    sh(['shell', 'uiautomator dump /sdcard/zz_ui3.xml'])
    xml = sh(['shell', 'cat', '/sdcard/zz_ui3.xml'])

# 1. tap phone input
p = get_bounds(xml, 'login_account')
print('phone input at', p)
if p:
    sh(['shell', 'input tap %d %d' % p])
    time.sleep(1)
    sh(['shell', 'input text 13800138000'])
    time.sleep(1)

# 2. check agreement
p2 = get_bounds(xml, 'checkBox_agreement_registerLoginActivity')
print('checkbox at', p2)
if p2:
    sh(['shell', 'input tap %d %d' % p2])
    time.sleep(1)

# 3. tap next
xml = sh(['shell', 'cat', '/sdcard/zz_ui3.xml'])
p3 = get_bounds(xml, 'btn_action_submit')
print('next at', p3)
if p3:
    sh(['shell', 'input tap %d %d' % p3])
    time.sleep(5)

# dump result
sh(['shell', 'uiautomator dump /sdcard/zz_ui4.xml'])
xml4 = sh(['shell', 'cat', '/sdcard/zz_ui4.xml'])
open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_ui_after_login.xml', 'w', encoding='utf-8').write(xml4)
print('--- UI after login ---')
for n in re.findall(r'<node[^>]*>', xml4):
    t = re.search(r'text="([^"]*)"', n)
    d = re.search(r'content-desc="([^"]*)"', n)
    c = re.search(r'class="([^"]*)"', n)
    rsc = re.search(r'resource-id="([^"]*)"', n)
    text = t.group(1) if t else ''
    desc = d.group(1) if d else ''
    cls = c.group(1).split('.')[-1] if c else ''
    rid = rsc.group(1).split('/')[-1] if rsc and '/' in rsc.group(1) else (rsc.group(1) if rsc else '')
    if text or desc or rid:
        print('TXT=%r DESC=%r CLS=%s RES=%s' % (text[:80], desc[:80], cls, rid))
print('\n--- top activity ---')
for line in sh(['shell', 'dumpsys activity activities | grep -E "topResumedActivity|mCurrentFocus"']).splitlines():
    print(line.strip()[:160])
print('\n--- fresh logcat risk ---')
logs = sh(['logcat', '-d'])
for line in logs.splitlines():
    if re.search(r'zhitong|risk|Risk|emulator|Emulator|风控|风险|校验|verify|sms|SMS|captcha|safe', line):
        print(line.strip()[:220])