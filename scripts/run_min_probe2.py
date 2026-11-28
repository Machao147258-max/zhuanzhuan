# -*- coding: utf-8 -*-
"""attach（非 spawn）最小探针 v2：App 已运行后 attach 注入，确认 Java 桥"""
import frida, sys, time, os
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
WS = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
out_lines = []
def on_msg(msg, data):
    t = msg.get("type")
    if t == "send":
        out_lines.append("[send] " + str(msg.get("payload")))
    elif t == "error":
        out_lines.append("[err] " + (msg.get("stack") or msg.get("description") or ""))
    else:
        out_lines.append("[msg] " + str(msg))

dev = frida.get_device_manager().add_remote_device("127.0.0.1:27042")
print("device:", dev.name)
procs = dev.enumerate_processes()
zz = [p for p in procs if "zhuanzhuan" in (p.name or "").lower() or "wuba" in (p.name or "").lower()]
print("zz procs:", [(p.pid, p.name) for p in zz])
if not zz:
    print("NO process, try spawn instead")
    pid = dev.spawn(["com.wuba.zhuanzhuan"])
    print("spawned pid:", pid)
    dev.resume(pid)
    time.sleep(6)  # 等 ART 起来
    sess = dev.attach(pid)
else:
    sess = dev.attach(zz[0].pid)
    print("attached pid:", zz[0].pid)

JS = """
send("[probe] arch=" + Process.arch + " platform=" + Process.platform + " pid=" + Process.id);
try { send("[probe] Java.available=" + Java.available); } catch(e) { send("[probe] Java obj err: " + e); }
try {
    Java.perform(function(){
        send("[probe] Java.perform OK");
        try {
            var c = Java.use("com.zhuanzhuan.locallog.ZLogConceal");
            send("[probe] ZLogConceal loads OK methods=" + c.class.getDeclaredMethods().length);
        } catch(e2) {
            // 尝试枚举找类
            var found = Java.enumerateLoadedClassesSync().filter(function(n){ return n.toLowerCase().indexOf("zlog") >= 0 || n.toLowerCase().indexOf("conceal") >= 0; });
            send("[probe] no direct class, loaded candidates: " + JSON.stringify(found.slice(0,30)));
        }
    });
} catch(e) { send("[probe] Java.perform err: " + e); }
send("[probe] done");
"""
script = sess.create_script(JS)
script.on("message", on_msg)
script.load()
print("collecting 15s...")
time.sleep(15)
txt = "\n".join(out_lines)
print(txt)
open(os.path.join(WS, "zz_min_probe2_out.txt"), "w", encoding="utf-8").write(txt)
try: sess.detach()
except Exception: pass
print("== saved ==")