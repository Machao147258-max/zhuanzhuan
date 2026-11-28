# -*- coding: utf-8 -*-
"""启动 ns frida server @45681 + 启动转转 App，返回 PID。"""
import subprocess, sys, time
sys.stdout.reconfigure(encoding='utf-8')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'

def adb(*a):
    r = subprocess.run([ADB, '-s', '127.0.0.1:7555'] + list(a), capture_output=True, timeout=60)
    return r.stdout.decode('utf-8', 'replace')

# 检查 x 目录
print('=== ls /data/local/tmp/x ===')
print(adb('shell', 'su', '-c', 'ls -la /data/local/tmp/x/ 2>/dev/null'))

# 已有 ns 进程?
print('=== ns procs before ===')
print(adb('shell', 'su', '-c', 'ps -A | grep -E "x/ns|nsfull|nosuke"'))

# 启动 ns（无 start_ns.sh 则直接 nohup）
print('=== start ns ===')
print(adb('shell', 'su', '-c', '/data/local/tmp/x/ns -l 127.0.0.1:45681 &'))
time.sleep(2)
print(adb('shell', 'su', '-c', 'ps -A | grep -E "x/ns|nsfull|nosuke"'))

# 启动 App
print('=== start app ===')
print(adb('shell', 'am', 'start', '-n', 'com.wuba.zhuanzhuan/com.wuba.zhuanzhuan.activity.main.MainActivity'))
time.sleep(5)
print('=== app process ===')
print(adb('shell', 'ps', '-A'))