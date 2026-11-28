# -*- coding: utf-8 -*-
"""检查 7555 设备的 ABI/ARM 兼容性"""
import subprocess, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ADB = r"D:\MuMuPlayer\nx_main\adb.exe"
DEV = "127.0.0.1:7555"
def sh(cmd):
    r = subprocess.run([ADB, "-s", DEV, "shell", cmd], capture_output=True, timeout=20)
    return (r.stdout + r.stderr).decode('utf-8', errors='replace')
print("== id")
print(sh("id").strip()[:200])
print("== abilist")
print(sh("getprop ro.product.cpu.abilist").strip()[:200])
print("== android ver")
print(sh("getprop ro.build.version.release").strip()[:100])
print("== model")
print(sh("getprop ro.product.model").strip()[:100])
print("== ndk_translation 存在?")
print(sh("ls /system/lib64/ndk_translation 2>&1 | head -2").strip()[:200])
