# -*- coding: utf-8 -*-
"""MuMu 测试-1 (127.0.0.1:16480) 环境检查：root/ABI/frida-server/目标应用"""
import subprocess, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ADB = r"D:\MuMuPlayer\nx_main\adb.exe"
DEV = "127.0.0.1:16480"

def sh(cmd):
    r = subprocess.run([ADB, "-s", DEV, "shell", cmd], capture_output=True, timeout=30)
    return r.stdout.decode('utf-8', errors='replace'), r.stderr.decode('utf-8', errors='replace')

checks = [
    ("id/root", "id"),
    ("ABI+Android", "getprop ro.product.cpu.abi; getprop ro.build.version.release"),
    ("frida-server 进程", "ps -A | grep -i frida"),
    ("frida-server 端口", "ls -la /data/local/tmp/ | grep -i frida"),
    ("已装转转包", "pm list packages | grep -iE 'zhuanzhuan|wuba|zhuanshang'"),
    ("su 可用性", "ls -la /system/bin/su /sbin/su 2>&1; which su"),
    ("adb root 支持", "adb root 2>&1 | head -1"),
]
for name, cmd in checks:
    out, err = sh(cmd)
    print("==== %s ====" % name)
    print((out + err).strip()[:600])
