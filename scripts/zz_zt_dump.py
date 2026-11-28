# -*- coding: utf-8 -*-
"""dump uiautomator via python subprocess, parse texts, check package info"""
import subprocess, sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'

def sh(args):
    r = subprocess.run([ADB, '-s', SER] + args, capture_output=True, timeout=60)
    return r.stdout.decode('utf-8', errors='replace')

# 1. dump ui
r = subprocess.run([ADB, '-s', SER, 'shell', 'uiautomator dump /sdcard/zz_ui.xml'],
                   capture_output=True, timeout=60)
print('dump:', r.stdout.decode('utf-8', errors='replace').strip())
xml = sh(['shell', 'cat', '/sdcard/zz_ui.xml'])
nodes = re.findall(r'<node[^>]*>', xml)
print('nodes:', len(nodes))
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
        print('TXT=%r DESC=%r CLS=%s RES=%s CLICK=%s' % (text[:50], desc[:50], cls, rid, click))

# 2. package info
print('\n--- package ---')
for line in sh(['shell', 'dumpsys package net.unitepower.zhitong']).splitlines():
    if re.search(r'versionName|versionCode|Package \[|pkgFlags|primaryCpuAbi', line):
        print(line.strip()[:120])
print('\n--- running? ---')
for line in sh(['shell', 'ps -A | grep zhitong']).splitlines():
    print(line.strip())