import sys, time, subprocess, threading
sys.stdout.reconfigure(encoding='utf-8')
import frida

SCRIPT_PATH = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_fresco_bypass.js'
PKG = 'com.wuba.zhuanzhuan'
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'

def on_message(msg, data):
    if msg.get('type') == 'send':
        print('[JS]', msg.get('payload'))
    elif msg.get('type') == 'error':
        print('[JS-ERR]', msg.get('stack') or msg.get('description'))

mgr = frida.get_device_manager()
dev = mgr.add_remote_device('127.0.0.1:27042')

seen = {}
def on_spawn(spawn):
    ident = spawn.identifier or ''
    pkg = ident if ident else '?'
    if PKG in pkg:
        print(f'[GATE] target spawn: pid={spawn.pid} ident={ident}')
        try:
            session = dev.attach(spawn.pid)
            script = session.create_script(open(SCRIPT_PATH, 'r', encoding='utf-8').read())
            script.on('message', on_message)
            script.load()
            print(f'[GATE] script injected to pid {spawn.pid}, resuming')
            seen[spawn.pid] = session
            dev.resume(spawn.pid)
        except Exception as e:
            print(f'[GATE] inject fail pid {spawn.pid}: {e}')
            dev.resume(spawn.pid)  # 注入失败也放行，避免卡死系统
    else:
        # 非目标进程直接放行
        try:
            dev.resume(spawn.pid)
        except Exception:
            pass

dev.on('spawn-added', on_spawn)
dev.enable_spawn_gating()
print('[GATE] spawn gating enabled')

# 用 adb 触发启动（frida 无法 spawn，改用 am start 触发 fork）
subprocess.run([ADB, '-s', '127.0.0.1:16416', 'shell', 'am', 'start', '-n',
                'com.wuba.zhuanzhuan/.presentation.view.activity.LaunchActivity'],
               capture_output=True, timeout=20)
print('[GATE] am start sent')

# 观察 30 秒：进程存活情况
dead = False
for i in range(30):
    time.sleep(1)
    alive_pids = [p.pid for p in dev.enumerate_processes() if p.name == PKG or PKG in (p.name or '')]
    if seen:
        for pid, sess in list(seen.items()):
            try:
                dev.get_process(pid)
                print(f'[t+{i+1}s] target pid {pid} ALIVE')
            except Exception:
                print(f'[t+{i+1}s] target pid {pid} DEAD/GONE')
                try:
                    sess.detach()
                except Exception:
                    pass
                del seen[pid]
    if not seen and i > 4:
        # 可能 spawn 事件没捕获到（identifier 空），检查全部进程
        procs = dev.enumerate_processes()
        zz = [p for p in procs if 'zhuan' in (p.name or '').lower()]
        if zz:
            print('[t+%d] found zhuan by name:' % (i+1), [(p.pid, p.name) for p in zz])
    if not seen and i > 20:
        print('[GATE] no target spawn captured in 20s, stopping gate')
        break

print('[GATE] FINAL seen =', list(seen.keys()))
try:
    dev.disable_spawn_gating()
except Exception:
    pass