# -*- coding: utf-8 -*-
"""检查 MuMu 测试-1 的 ARM 转译支持"""
import subprocess, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ADB = r"D:\MuMuPlayer\nx_main\adb.exe"
DEV = "127.0.0.1:16480"
def sh(cmd):
    r = subprocess.run([ADB, "-s", DEV, "shell", cmd], capture_output=True, timeout=30)
    return (r.stdout + r.stderr).decode('utf-8', errors='replace')
for cmd in [
  "getprop ro.dalvik.vm.native.bridge",
  "getprop ro.product.cpu.abilist",
  "ls /system/lib64/ndk_translation 2>&1 | head -3",
  "ls /system/lib/ndk_translation 2>&1 | head -3",
  "getprop ro.enable.native.bridge.exec",
  "ls /apex/com.android.art/ 2>&1 | head -5",
  "pm list features | grep -iE 'legacy|translation'",
]:
    print("== %s" % cmd)
    print(sh(cmd).strip()[:400])