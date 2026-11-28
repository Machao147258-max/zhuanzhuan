# -*- coding: utf-8 -*-
import subprocess, sys, os
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ADB = r"D:\MuMuPlayer\nx_main\adb.exe"
DEV = "127.0.0.1:7555"

def sh(remote_cmd, timeout=40):
    try:
        p = subprocess.run([ADB, "-s", DEV, "shell", remote_cmd],
                           capture_output=True, text=True, timeout=timeout)
        return (p.stdout or "") + (p.stderr or "")
    except Exception as e:
        return "ERR: %s" % e

print("========== /data/adb/modules ==========")
print(sh("ls -la /data/adb/modules/"))
print("========== zygisk dirs ==========")
print(sh("ls -la /data/adb/"))
print("========== lspd dirs ==========")
print(sh("ls -la /data/adb/lspd/"))
print("========== lspd cli ver ==========")
print(sh("/data/adb/lspd/cli --version"))
print("========== db modules ==========")
print(sh('sqlite3 /data/adb/lspd/config/modules_config.db "SELECT * FROM modules;"'))
print("========== db scope ==========")
print(sh('sqlite3 /data/adb/lspd/config/modules_config.db "SELECT * FROM scope;"'))

print("\n\n========== ConfigLoader.java ==========")
src = r"D:\汇总\lsp模块\test\src\com\lsp\universal\ConfigLoader.java"
if os.path.exists(src):
    print(open(src, encoding='utf-8', errors='ignore').read()[:8000])