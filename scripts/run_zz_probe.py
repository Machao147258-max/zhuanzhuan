# -*- coding: utf-8 -*-
"""frida 远程注入：spawn 转转，加载 zz_hook_probe.js，收集输出"""
import frida, sys, time, os
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
WS = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"

JS = os.path.join(WS, "zz_hook_probe.cjs")
out_lines = []
def on_msg(msg, data):
    if msg.get("type") == "send":
        out_lines.append("[send] " + str(msg.get("payload")))
    elif msg.get("type") == "error":
        out_lines.append("[err] " + msg.get("stack") or msg.get("description"))
    else:
        out_lines.append("[msg] " + str(msg))

dev = frida.get_device_manager().add_remote_device("127.0.0.1:27042")
print("device:", dev.name)
try:
    dev.kill("com.wuba.zhuanzhuan")
except Exception:
    pass
print("spawning...")
pid = dev.spawn(["com.wuba.zhuanzhuan"])
print("pid:", pid)
sess = dev.attach(pid)
script = sess.create_script(open(JS, encoding="utf-8").read())
script.on("message", on_msg)
script.load()
dev.resume(pid)
print("resumed, collecting 30s...")
deadline = time.time() + 30
while time.time() < deadline:
    time.sleep(1)
    # 保持 alive
print("==== output ====")
txt = "\n".join(out_lines)
sys.stdout.write(txt[:6000])
open(os.path.join(WS, "zz_probe_out.txt"), "w", encoding="utf-8").write(txt)
try:
    sess.detach()
except Exception:
    pass
print("\n== saved zz_probe_out.txt ==")