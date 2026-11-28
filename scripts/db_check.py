# -*- coding: utf-8 -*-
import subprocess, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ADB = r"D:\MuMuPlayer\nx_main\adb.exe"
DEV = "127.0.0.1:7555"
def sh(remote, timeout=60):
    p = subprocess.run([ADB, "-s", DEV, "shell", remote], capture_output=True, text=True, timeout=timeout)
    return (p.stdout or "") + (p.stderr or "")

print("=== scope table schema ===")
print(sh('sqlite3 /data/adb/lspd/config/modules_config.db "PRAGMA table_info(scope);"'))
print("=== modules table schema ===")
print(sh('sqlite3 /data/adb/lspd/config/modules_config.db "PRAGMA table_info(modules);"'))
print("=== full modules ===")
print(sh('sqlite3 /data/adb/lspd/config/modules_config.db ".headers on" ".mode column" "SELECT * FROM modules;"'))
print("=== full scope ===")
print(sh('sqlite3 /data/adb/lspd/config/modules_config.db ".headers on" ".mode column" "SELECT * FROM scope;"'))
print("=== lspd cli list ===")
print(sh('ls -la /data/adb/lspd/ && cat /data/adb/lspd/cli | head -30'))