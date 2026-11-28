# -*- coding: utf-8 -*-
"""gating 诊断：打印所有 spawn-added 事件 + zygote 探测"""
import sys, time, subprocess
sys.stdout.reconfigure(encoding='utf-8')
import frida

PKG = 'com.wuba.zhuanzhuan'
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'

mgr = frida.get_device_manager()
dev = mgr.add_remote_device('127.0.0.1:27042')

events = []
def on_spawn(spawn):
    ident = spawn.identifier or ''
    events.append((spawn.pid, ident))
    print(f'[SPAWN-ADDED] pid={spawn.pid} ident={ident!r}', flush=True)
    # 目标进程先不 resume，等注入；其余直接放行
    if PKG in ident:
        print('[GATE] TARGET HIT!', flush=True)
        # 此处暂不注入，先观察
    else:
        try:
            dev.resume(spawn.pid)
        except Exception as e:
            print(f'[resume fail] {spawn.pid}: {e}', flush=True)

dev.on('spawn-added', on_spawn)
dev.enable_spawn_gating()
print('[GATE] gating enabled', flush=True)

# 触发转转启动
r = subprocess.run([ADB, '-s', '127.0.0.1:16416', 'shell', 'am', 'start', '-n',
                    'com.wuba.zhuanzhuan/.presentation.view.activity.LaunchActivity'],
                   capture_output=True, timeout=20, text=True, encoding='utf-8')
print('[am start rc]', r.returncode, (r.stdout or r.stderr)[:200], flush=True)

# 观察 25s
for i in range(25):
    time.sleep(1)
    if i % 5 == 0 and i > 0:
        print(f'[t+{i}s] total spawn events so far: {len(events)}', flush=True)

print('[GATE] STOP observing. total events =', len(events), flush=True)
try:
    dev.disable_spawn_gating()
except Exception as e:
    print('[disable gate]', e, flush=True)

# 枚举 zygote 相关进程
procs = dev.enumerate_processes()
z = [p for p in procs if 'zygote' in (p.name or '').lower() or p.pid < 2000]
print('[zygote procs]', [(p.pid, p.name) for p in z][:10], flush=True)