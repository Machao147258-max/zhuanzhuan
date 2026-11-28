# -*- coding: utf-8 -*-
"""adb 封装：读取模拟器上转转 App 的 SharedPreferences / databases，查找 deviceId 相关值。"""
import subprocess, sys, os
sys.stdout.reconfigure(encoding='utf-8')
ADB = r"D:\MuMuPlayer\nx_main\adb.exe"
SER = "127.0.0.1:7555"
OUT = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6\emu"

def adb(*args):
    r = subprocess.run([ADB, "-s", SER] + list(args), capture_output=True, timeout=60)
    return r.returncode, r.stdout.decode('utf-8', 'replace'), r.stderr.decode('utf-8', 'replace')

def adb_su(cmd):
    return adb("shell", "su", "-c", cmd)

os.makedirs(OUT, exist_ok=True)

# 1. prefs 列表
rc, out, err = adb_su("ls /data/data/com.wuba.zhuanzhuan/shared_prefs/")
print("=== shared_prefs ==="); print(out); 
open(os.path.join(OUT, "prefs_list.txt"), 'w', encoding='utf-8').write(out)

# 2. files 目录
rc, out, err = adb_su("ls -la /data/data/com.wuba.zhuanzhuan/files/")
print("=== files ==="); print(out[:3000])
open(os.path.join(OUT, "files_list.txt"), 'w', encoding='utf-8').write(out)

# 3. grep ZHUANZHUAN in prefs
rc, out, err = adb_su("grep -ri ZHUANZHUAN /data/data/com.wuba.zhuanzhuan/shared_prefs/ 2>/dev/null | head -50")
print("=== grep ZHUANZHUAN prefs ==="); print(out[:4000])

# 4. grep deviceId / Unique in prefs
rc, out, err = adb_su("grep -ri -e deviceId -e UNIQUE -e unique /data/data/com.wuba.zhuanzhuan/shared_prefs/ 2>/dev/null | head -80")
print("=== grep deviceId/unique prefs ==="); print(out[:5000])