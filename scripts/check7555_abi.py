# -*- coding: utf-8 -*-
"""7555 内核 ABI/转译细节 + frida-server 版本匹配"""
import subprocess, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ADB = r"D:\MuMuPlayer\nx_main\adb.exe"
DEV = "127.0.0.1:7555"
def sh(cmd):
    r = subprocess.run([ADB, "-s", DEV, "shell", cmd], capture_output=True, timeout=30)
    return (r.stdout + r.stderr).decode('utf-8', errors='replace')
for cmd in [
  "uname -m; uname -a",
  "getprop ro.product.cpu.abi; getprop ro.product.cpu.abilist",
  "getprop ro.dalvik.vm.native.bridge",
  "ls /system/lib64/ndk_translation 2>&1 | head -3",
  "ls /system/bin/*houdini* /system/bin/*ndk* 2>&1 | head -5",
  "getprop ro.product.brand; getprop ro.product.device",
]:
    print("== %s" % cmd)
    print(sh(cmd).strip()[:300])
print("== 已装关键包")
print(sh("pm list packages | grep -iE 'zhuan|wuba'")[:300])