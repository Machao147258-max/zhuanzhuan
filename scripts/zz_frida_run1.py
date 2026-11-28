# -*- coding: utf-8 -*-
"""frida Python API: spawn zhuanzhuan on mumu 16416, load zz_frida1.js, resume, capture output."""
import subprocess, io, sys, time, os, threading
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
import frida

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
outf = open("dynharvest/zz_frida1_out.txt", "w", encoding="utf-8", errors="replace")

dev = frida.get_device_manager().add_remote_device("127.0.0.1:27042")
print("[device]", dev)

pid = dev.spawn(["com.wuba.zhuanzhuan"])
print("[spawned pid]", pid)
session = dev.attach(pid)

with open("zz_frida1.js", "r", encoding="utf-8") as f:
    js = f.read()
script = session.create_script(js)

def on_msg(message, data):
    try:
        if message["type"] == "send":
            outf.write(str(message["payload"]) + "\n")
        elif message["type"] == "error":
            outf.write("[JS-ERR] " + str(message.get("stack", message)) + "\n")
        else:
            outf.write("[MSG] " + str(message) + "\n")
    except Exception:
        pass
    outf.flush()

script.on("message", on_msg)
script.load()
dev.resume(pid)
print("[resumed] collecting...")

deadline = time.time() + 110
while time.time() < deadline:
    time.sleep(5)
    try:
        dev.get_process(pid)
    except Exception:
        print("[process died at]", time.strftime("%H:%M:%S"))
        break
    print(f"[t+{int(time.time()%1000)} alive]")

try:
    session.detach()
except Exception:
    pass
outf.close()
print("[done] dynharvest/zz_frida1_out.txt")