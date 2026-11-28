# -*- coding: utf-8 -*-
"""Push v5 config, restart zhuanzhuan, run 75s, harvest captured log + logcat."""
import subprocess, io, sys, time, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ADB = r"D:\androidsdk\Sdk\platform-tools\adb.exe"
W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
def adb(a, t=90):
    try:
        r = subprocess.run([ADB, "-s", "127.0.0.1:16416"] + a, capture_output=True, timeout=t)
        return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
    except Exception:
        return -1, "", "exc"
adb(["connect", "127.0.0.1:16416"])
# push config
r = subprocess.run([ADB, "-s", "127.0.0.1:16416", "push", os.path.join(W, "zz_cfg_v5_zz.json"), "/data/local/tmp/lsp_universal/config.json"], capture_output=True, timeout=40)
print("[push]", r.returncode, r.stdout.decode("utf-8", "replace").strip(), r.stderr.decode("utf-8", "replace")[:200])
rc, out, err = adb(["shell", "cat", "/data/local/tmp/lsp_universal/config.json"], t=20)
print("[verify remote size/head]", len(out.strip()[:60]))
# clear old captured log + logcat
adb(["shell", "rm", "-f", "/data/local/tmp/lsp_universal/logs/com.wuba.zhuanzhuan_captured.txt"], t=20)
adb(["shell", "ls", "/data/local/tmp/lsp_universal/logs/", "|", "head", "-20"], t=20)
adb(["shell", "logcat", "-c"], t=20)
# restart
adb(["shell", "am", "force-stop", "com.wuba.zhuanzhuan"], t=20)
time.sleep(1)
rc, out, err = adb(["shell", "monkey", "-p", "com.wuba.zhuanzhuan", "-c", "android.intent.category.LAUNCHER", "1"], t=40)
print("[monkey]", out.strip()[-120:])
print("[running 70s...]")
time.sleep(70)
rc, out, err = adb(["shell", "pidof", "com.wuba.zhuanzhuan"], t=15)
print("[zz pid alive]", out.strip())
# harvest
dst = os.path.join(W, "dynharvest", "zz_v5_captured.txt")
r = subprocess.run([ADB, "-s", "127.0.0.1:16416", "pull", "/data/local/tmp/lsp_universal/logs/com.wuba.zhuanzhuan_captured.txt", dst], capture_output=True, timeout=120)
print("[pull v5]", r.returncode)
if os.path.exists(dst):
    t = open(dst, encoding="utf-8", errors="replace").read()
    print("[v5 lines]", len(t.splitlines()))
open(os.path.join(W, "dynharvest", "zz_v5_logcat.txt"), "w", encoding="utf-8", errors="replace").write(adb(["shell", "logcat", "-d", "-t", "4000", "-s", "LSP-U:I"], t=40)[1])
print("[logcat saved]")