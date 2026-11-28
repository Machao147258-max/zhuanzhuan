# -*- coding: utf-8 -*-
"""frida CLI spawn zhuanzhuan with zz_agent.mjs (ESM). stdin=DEVNULL -> auto resume. Capture output."""
import subprocess, io, sys, time, os, threading
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
os.chdir(W)
ADB = r"D:\androidsdk\Sdk\platform-tools\adb.exe"

def adb(a, t=30):
    try:
        r = subprocess.run([ADB, "-s", "127.0.0.1:16416"] + a, capture_output=True, timeout=t)
        return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
    except Exception:
        return -1, "", "exc"

adb(["connect", "127.0.0.1:16416"])
adb(["forward", "tcp:27042", "tcp:27042"], t=15)
rc, out, err = adb(["shell", "pidof", "net.unitepower.zhitong"])
print("[zhitong pid alive?]", out.strip())
adb(["shell", "am", "force-stop", "com.wuba.zhuanzhuan"], t=15)
time.sleep(1)

cmd = ["frida", "-H", "127.0.0.1:27042", "-f", "com.wuba.zhuanzhuan", "-l", "zz_agent.mjs", "--runtime=v8", "--no-pause"]
outf = open("dynharvest/zz_frida_cli_out.txt", "w", encoding="utf-8", errors="replace")
proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, cwd=W)

def reader():
    for line in iter(proc.stdout.readline, b""):
        try:
            s = line.decode("utf-8", "replace").rstrip()
        except Exception:
            s = str(line)
        outf.write(s + "\n"); outf.flush()
th = threading.Thread(target=reader, daemon=True)
th.start()

for i in range(12):
    time.sleep(10)
    if proc.poll() is not None:
        print("[proc exited]", proc.returncode); break
    print(f"[t+{(i+1)*10}s alive]")
proc.terminate()
time.sleep(2)
if proc.poll() is None:
    proc.kill()
outf.close()
print("[done]")