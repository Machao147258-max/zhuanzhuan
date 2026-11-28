# -*- coding: utf-8 -*-
"""fill phone number, tap next, capture logcat for risk detection"""
import subprocess, sys, io, re, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'

def sh(args, t=60):
    r = subprocess.run([ADB, '-s', SER] + args, capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace')

# clear logcat
sh(['logcat', '-c'])
# focus on phone input
sh(['shell', 'input tap 720 800'])
time.sleep(1)
sh(['shell', 'input text 13800138000'])
time.sleep(1)
# tap 下一步 (btn_action_submit)
xml = sh(['shell', 'cat', '/sdcard/zz_ui2.xml'])
m = re.search(r'resource-id="[^"]*btn_action_submit"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml)
if m:
    x1, y1, x2, y2 = map(int, m.groups())
    cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
    print('tap next:', cx, cy)
    sh(['shell', 'input tap %d %d' % (cx, cy)])
else:
    print('btn not found; raw scan for 下一步')
    xml2 = xml
    for n in re.findall(r'<node[^>]*>', xml2):
        if '下一步' in n or 'btn_action_submit' in n:
            m2 = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', n)
            print(' node:', n[:200])
time.sleep(4)
# dump UI after next
sh(['shell', 'uiautomator dump /sdcard/zz_ui3.xml'])
xml3 = sh(['shell', 'cat', '/sdcard/zz_ui3.xml'])
open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_ui_after_next.xml', 'w', encoding='utf-8').write(xml3)
print('--- UI after next ---')
for n in re.findall(r'<node[^>]*>', xml3):
    t = re.search(r'text="([^"]*)"', n)
    d = re.search(r'content-desc="([^"]*)"', n)
    c = re.search(r'class="([^"]*)"', n)
    rsc = re.search(r'resource-id="([^"]*)"', n)
    cl = re.search(r'clickable="([^"]*)"', n)
    text = t.group(1) if t else ''
    desc = d.group(1) if d else ''
    cls = c.group(1).split('.')[-1] if c else ''
    rid = rsc.group(1).split('/')[-1] if rsc and '/' in rsc.group(1) else (rsc.group(1) if rsc else '')
    click = cl.group(1) if cl else ''
    if text or desc or rid:
        print('TXT=%r DESC=%r CLS=%s RES=%s CLICK=%s' % (text[:80], desc[:80], cls, rid, click))
print('\n--- top activity ---')
for line in sh(['shell', 'dumpsys activity activities | grep -E "topResumedActivity|ResumedActivity|mCurrentFocus"']).splitlines():
    print(line.strip()[:160])
print('\n--- logcat zhitong/risk ---')
logs = sh(['logcat', '-d'])
open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_zt_logcat.txt', 'w', encoding='utf-8').write(logs)
for line in logs.splitlines():
    if re.search(r'zhitong|risk|Risk|safe|Safe|emulator|Emulator|root|Root|proxy|Proxy|detect|风控|风险|兼容', line):
        print(line.strip()[:220])