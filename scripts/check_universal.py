# -*- coding: utf-8 -*-
import subprocess, sys, os, glob
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ADB = r"D:\MuMuPlayer\nx_main\adb.exe"
DEV = "127.0.0.1:7555"
def sh(remote, timeout=90):
    p = subprocess.run([ADB, "-s", DEV, "shell", remote], capture_output=True, text=True, timeout=timeout)
    return (p.stdout or "") + (p.stderr or "")

print("=== /data/local/tmp/lsp_universal ===")
print(sh("ls -la /data/local/tmp/lsp_universal/ 2>&1"))
print("=== existing config.json ===")
print(sh("cat /data/local/tmp/lsp_universal/config.json 2>&1"))
print("=== status.txt tail ===")
print(sh("tail -n 30 /data/local/tmp/lsp_universal/status.txt 2>&1"))
print("=== logs dir ===")
print(sh("ls -la /data/local/tmp/lsp_universal/logs/ 2>&1 | head -30"))

# 本地查找 12.18.5 APK 与 jadx/baksmali
print("=== find zz12185 apk ===")
for pat in [r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\**\zz12185*.apk",
            r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\**\*1219*.apk",
            r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\**\*.apk"]:
    for p in glob.glob(pat, recursive=True):
        print(p, os.path.getsize(p))

print("=== find jadx/baksmali ===")
for pat in [r"C:\Users\20751\Desktop\cyberstrikeai\**\jadx*.bat", r"C:\Users\20751\Desktop\cyberstrikeai\**\jadx*.jar",
            r"C:\Users\20751\Desktop\cyberstrikeai\**\baksmali*.jar", r"C:\Users\20751\Desktop\cyberstrikeai\**\apktool*.jar"]:
    for p in glob.glob(pat, recursive=True):
        print(p)