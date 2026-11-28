import sys, time
sys.stdout.reconfigure(encoding='utf-8')
import frida

SCRIPT_PATH = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_fresco_bypass.js'
PKG = 'com.wuba.zhuanzhuan'

def on_message(msg, data):
    if msg.get('type') == 'send':
        print('[JS]', msg.get('payload'))
    elif msg.get('type') == 'error':
        print('[JS-ERR]', msg.get('stack') or msg.get('description'))
    else:
        print('[MSG]', msg)

mgr = frida.get_device_manager()
dev = mgr.add_remote_device('127.0.0.1:27042')
print('[*] spawning', PKG)
pid = dev.spawn([PKG])
print('[*] spawned pid', pid)
session = dev.attach(pid)
script = session.create_script(open(SCRIPT_PATH, 'r', encoding='utf-8').read())
script.on('message', on_message)
script.load()
print('[*] script loaded, resuming')
dev.resume(pid)
# 观察 15 秒：进程是否存活
alive = True
for i in range(15):
    time.sleep(1)
    try:
        p = dev.get_process(pid)
        print(f'[t+{i+1}s] pid {pid} alive: {p.name if p else "?"}')
    except Exception:
        print(f'[t+{i+1}s] pid {pid} DEAD/GONE')
        alive = False
        break
print('[*] FINAL alive =', alive)
try:
    session.detach()
except Exception:
    pass