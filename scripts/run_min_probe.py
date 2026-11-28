# -*- coding: utf-8 -*-
"""attach（非 spawn）最小探针：先启动 App，再 attach 收集运行时信息"""
import frida, sys, time, os
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
WS = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
out_lines = []
def on_msg(msg, data):
    t = msg.get("type")
    if t == "send":
        out_lines.append(str(msg.get("payload")))
    elif t == "error":
        out_lines.append("[err] " + (msg.get("stack") or msg.get("description") or ""))
    else:
        out_lines.append("[msg] " + str(msg))

dev = frida.get_device_manager().add_remote_device("127.0.0.1:27042")
print("device:", dev.name)
# 枚举进程，找 zhuanzhuan
procs = dev.enumerate_processes()
zz = [p for p in procs if "zhuanzhuan" in (p.name or "").lower()]
print("procs found:", [ (p.pid, p.name) for p in zz ])
target = None
if zz:
    target = zz[0]
if target is None:
    print("NO zhuanzhuan process, abort")
    sys.exit(1)
sess = dev.attach(target.pid)
print("attached pid:", target.pid)
script = sess.create_script(open(os.path.join(WS, "zz_min_probe.cjs"), encoding="utf-8").read())
script.on("message", on_msg)
script.load()
print("script loaded, collecting 12s...")
time.sleep(12)
txt = "\n".join(out_lines)
print(txt)
open(os.path.join(WS, "zz_min_probe_out.txt"), "w", encoding="utf-8").write(txt)
try:
    sess.detach()
except Exception:
    pass
print("== saved ==")