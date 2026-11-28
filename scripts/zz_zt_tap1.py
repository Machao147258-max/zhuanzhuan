# -*- coding: utf-8 -*-
"""tap '我要找工作' login entry, then dump next screen"""
import subprocess, sys, io, re, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'

def sh(args, t=60):
    r = subprocess.run([ADB, '-s', SER] + args, capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace')

# find bounds of login_type_job_search
xml = sh(['shell', 'cat', '/sdcard/zz_ui.xml'])
m = re.search(r'resource-id="[^"]*login_type_job_search"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml)
if not m:
    # re-dump
    sh(['shell', 'uiautomator dump /sdcard/zz_ui.xml'])
    xml = sh(['shell', 'cat', '/sdcard/zz_ui.xml'])
    m = re.search(r'resource-id="[^"]*login_type_job_search"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml)
print('match:', m.groups() if m else 'NONE')
if m:
    x1, y1, x2, y2 = map(int, m.groups())
    cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
    print('tap', cx, cy)
    print(sh(['shell', 'input tap %d %d' % (cx, cy)]))
    time.sleep(3)
    sh(['shell', 'uiautomator dump /sdcard/zz_ui2.xml'])
    xml2 = sh(['shell', 'cat', '/sdcard/zz_ui2.xml'])
    open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_ui_after_tap.xml', 'w', encoding='utf-8').write(xml2)
    print('--- after tap nodes ---')
    nodes = re.findall(r'<node[^>]*>', xml2)
    for n in nodes:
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
            print('TXT=%r DESC=%r CLS=%s RES=%s CLICK=%s' % (text[:60], desc[:60], cls, rid, click))
    # top activity
    for line in sh(['shell', 'dumpsys activity activities | grep -E "topResumedActivity|ResumedActivity|mCurrentFocus"']).splitlines():
        print(line.strip()[:160])