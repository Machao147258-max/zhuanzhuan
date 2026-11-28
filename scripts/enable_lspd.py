# -*- coding: utf-8 -*-
import subprocess, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ADB = r"D:\MuMuPlayer\nx_main\adb.exe"
DEV = "127.0.0.1:7555"
def sh(remote, timeout=60):
    p = subprocess.run([ADB, "-s", DEV, "shell", remote], capture_output=True, text=True, timeout=timeout)
    return (p.stdout or "") + (p.stderr or "")

print("=== enable zygisk_vector ===")
print(sh("mv /data/adb/modules/zygisk_vector.disabled /data/adb/modules/zygisk_vector && ls -la /data/adb/modules/"))
print("=== lspd log tail ===")
print(sh("ls -la /data/adb/lspd/log/ && tail -n 40 /data/adb/lspd/log/*.log 2>/dev/null"))
print("=== zygisksu info ===")
print(sh("cat /data/adb/zygisksu/modules_info 2>/dev/null | head -50"))
print("=== kernelSU ===")
print(sh("cat /data/adb/ksu/modules.json 2>/dev/null | head -80"))