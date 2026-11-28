# -*- coding: utf-8 -*-
"""Check zhitong/zhuanzhuan on mumu 16416 + frida CLI options."""
import subprocess, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ADB = r"D:\androidsdk\Sdk\platform-tools\adb.exe"

def adb(a, t=45):
    try:
        r = subprocess.run([ADB, "-s", "127.0.0.1:16416"] + a, capture_output=True, timeout=t)
        return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
    except Exception:
        return -1, "", "exc"

rc, out, err = adb(["connect", "127.0.0.1:16416"])
print("[connect]", rc)
for cmd in [
    ["shell", "pidof", "com.wuba.zhuanzhuan"],
    ["shell", "dumpsys", "package", "com.wuba.zhuanzhuan"],
    ["shell", "ps", "-A"],
    ["shell", "pidof", "net.unitepower.zhitong"],
]:
    rc, out, err = adb(cmd)
    txt = out
    if "dumpsys" in cmd:
        import re
        m = re.findall(r"versionName=(\S+)|versionCode=(\d+)", txt)
        print(cmd[1], "->", m[:4])
    elif "ps" in cmd:
        lines = [l for l in txt.splitlines() if "zhuanzhuan" in l or "zhitong" in l or "frida" in l]
        print("[ps matches]")
        for l in lines[:20]:
            print(" ", l[:160])
    else:
        print(cmd, "->", repr(txt.strip()[:120]))

print("\n[frida help]")
r = subprocess.run(["frida", "--help"], capture_output=True, timeout=30)
o = (r.stdout or b"").decode("utf-8", "replace")
print(o[:2500])