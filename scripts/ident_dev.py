# -*- coding: utf-8 -*-
"""MuMu 实例列表 + 7555 设备身份确认"""
import subprocess, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ADB = r"D:\MuMuPlayer\nx_main\adb.exe"
MM = r"D:\MuMuPlayer\nx_main\MuMuManager.exe"

def run(args, timeout=30):
    r = subprocess.run(args, capture_output=True, timeout=timeout)
    return (r.stdout + r.stderr).decode('utf-8', errors='replace')

print("==== MuMuManager info ====")
print(run([MM, "info", "--vmindex", "all"])[:2500])
print("==== 7555 device props ====")
for cmd in ["getprop ro.product.manufacturer", "getprop ro.product.model", "getprop ro.kernel.qemu",
            "getprop ro.product.name", "getprop ro.build.fingerprint", "getprop ro.bootimage.build.fingerprint"]:
    out = run([ADB, "-s", "127.0.0.1:7555", "shell", cmd])
    print("  %-45s -> %s" % (cmd, out.strip()[:80]))
print("==== 7555 系统包特征 (是模拟器还是真机) ====")
out = run([ADB, "-s", "127.0.0.1:7555", "shell", "getprop ro.build.characteristics"])
print("  characteristics:", out.strip()[:120])
out = run([ADB, "-s", "127.0.0.1:7555", "shell", "getprop ro.hardware"])
print("  hardware:", out.strip()[:120])
