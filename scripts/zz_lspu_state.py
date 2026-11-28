# -*- coding: utf-8 -*-
"""Grab current LSP-U config + recent LSP-U logcat for zhuanzhuan, check what hooks fire."""
import subprocess, io, sys, time, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ADB = r"D:\androidsdk\Sdk\platform-tools\adb.exe"
W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
def adb(a, t=60):
    try:
        r = subprocess.run([ADB, "-s", "127.0.0.1:16416"] + a, capture_output=True, timeout=t)
        return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
    except Exception:
        return -1, "", "exc"
adb(["connect", "127.0.0.1:16416"])
rc, out, err = adb(["shell", "cat", "/data/local/tmp/lsp_universal/config.json"], t=20)
print("=== config.json ===")
print(out[:4000])
# list logs dir
rc, out, err = adb(["shell", "ls", "-la", "/data/local/tmp/lsp_universal/logs/"], t=20)
print("=== logs dir ===")
print(out[:2000])
# recent zhuanzhuan LSP-U log lines
rc, out, err = adb(["shell", "logcat", "-d", "-t", "3000", "-s", "LSP-U:I"], t=30)
print("=== LSP-U recent lines (count) ===", len(out.splitlines()))
with open(os.path.join(W, "dynharvest/lspu_live.txt"), "w", encoding="utf-8", errors="replace") as f:
    f.write(out)
for l in out.splitlines()[-40:]:
    print("[LSP-U]", l[:220])