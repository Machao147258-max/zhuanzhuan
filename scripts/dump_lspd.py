# -*- coding: utf-8 -*-
import subprocess, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ADB = r"D:\MuMuPlayer\nx_main\adb.exe"
DEV = "127.0.0.1:7555"
def sh(remote_cmd, timeout=30):
    p = subprocess.run([ADB, "-s", DEV, "shell", remote_cmd], capture_output=True, text=True, timeout=timeout)
    return (p.stdout or "") + (p.stderr or "")

print("=== cli ===")
print(sh("cat /data/adb/lspd/cli"))
print("=== db schema ===")
print(sh('sqlite3 /data/adb/lspd/config/modules_config.db ".schema"'))
print("=== db modules ===")
print(sh('sqlite3 /data/adb/lspd/config/modules_config.db "SELECT * FROM modules;"'))
print("=== db scopes ===")
print(sh('sqlite3 /data/adb/lspd/config/modules_config.db "SELECT * FROM scope;"'))