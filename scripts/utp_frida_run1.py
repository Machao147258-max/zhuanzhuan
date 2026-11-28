# -*- coding: utf-8 -*-
"""Run frida spawn on zhitong with utp_frida1.js. Capture console output to file."""
import subprocess, io, sys, time, os, threading
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
os.chdir(W)

# ensure server up
ADB = r"D:\androidsdk\Sdk\platform-tools\adb.exe"
def adb(a, t=30):
    try:
        r = subprocess.run([ADB, "-s", "127.0.0.1:16416"] + a, capture_output=True, timeout=t)
        return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
    except Exception:
        return -1, "", "exc"
adb(["connect", "127.0.0.1:16416"])
adb(["forward", "tcp:27042", "tcp:27042"], t=15)
rc, out, err = adb(["shell", "pidof", "net.unitepower.zhitong"], t=15)
print("[current zhitong pid]", out.strip())

# spawn with frida (kill existing app first via force-stop)
adb(["shell", "am", "force-stop", "net.unitepower.zhitong"], t=15)
time.sleep(1)

cmd = ["frida", "-H", "127.0.0.1:27042", "-f", "net.unitepower.zhitong", "-l", "utp_frida1.js", "--no-pause"]
outfile = open("dynharvest/utp_frida1_out.txt", "w", encoding="utf-8", errors="replace")

proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, cwd=W)

def reader():
    for line in iter(proc.stdout.readline, b""):
        try:
            s = line.decode("utf-8", "replace").rstrip()
        except Exception:
            s = str(line)
        outfile.write(s + "\n")
        outfile.flush()

th = threading.Thread(target=reader, daemon=True)
th.start()

# let it run; app cold start + splash + login screen ~30-45s
for i in range(9):
    time.sleep(10)
    if proc.poll() is not None:
        print("[proc exited]", proc.returncode)
        break
    print(f"[t+{(i+1)*10}s alive]")

proc.terminate()
time.sleep(2)
if proc.poll() is None:
    proc.kill()
outfile.close()
print("[done] output saved dynharvest/utp_frida1_out.txt")