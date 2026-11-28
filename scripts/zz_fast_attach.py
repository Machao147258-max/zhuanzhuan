# -*- coding: utf-8 -*-
"""高速轮询 attach：frida enumerate_processes 高频找转转 pid -> attach -> load bypass -> 观察存活"""
import sys, time, subprocess, os
sys.stdout.reconfigure(encoding='utf-8')
import frida

ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
SERIAL = '127.0.0.1:16416'
PKG = 'com.wuba.zhuanzhuan'
HERE = os.path.dirname(os.path.abspath(__file__))
JS_PATH = os.path.join(HERE, 'zz_fresco_bypass.js')

def adb(args, timeout=15):
    r = subprocess.run([ADB, '-s', SERIAL] + args, capture_output=True, timeout=timeout, text=True, encoding='utf-8', errors='replace')
    return r.returncode, (r.stdout or '') + (r.stderr or '')

mgr = frida.get_device_manager()
dev = mgr.add_remote_device('127.0.0.1:27042')
js = open(JS_PATH, encoding='utf-8').read()

# 先启动一次（冷启动预热，让 zygote 预加载）
subprocess.run([ADB, '-s', SERIAL, 'shell', 'am', 'force-stop', PKG], capture_output=True, timeout=15)
time.sleep(1)

# 触发启动（后台）
subprocess.Popen([ADB, '-s', SERIAL, 'shell', 'am', 'start', '-n',
                  'com.wuba.zhuanzhuan/.presentation.view.activity.LaunchActivity'],
                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

t0 = time.time()
target_pid = None
attach_ok = False
deadline = t0 + 15
last_enum = 0

while time.time() < deadline:
    now = time.time()
    # frida 枚举进程（本地 API，快）
    try:
        procs = dev.enumerate_processes()
    except Exception as e:
        print('[-] enumerate fail:', e, flush=True)
        time.sleep(0.05)
        continue
    hit = [p for p in procs if p.name and PKG in p.name]
    if hit:
        target_pid = hit[0].pid
        print('[+] found target pid=%s at t=%.2fs' % (target_pid, time.time()-t0), flush=True)
        # 立即 attach + inject
        try:
            s = dev.attach(target_pid)
            script = s.create_script(js)
            script.on('message', lambda m, d: print('[zz-msg]', m, d, flush=True))
            script.load()
            print('[+] INJECTED pid=%s' % target_pid, flush=True)
            attach_ok = True
            break
        except Exception as e:
            print('[-] attach fail pid=%s: %s' % (target_pid, e), flush=True)
            # 进程可能还在 fork/初始化，稍等重试
            time.sleep(0.1)
    else:
        time.sleep(0.03)

print('[+] capture phase done. target_pid=%s attach_ok=%s' % (target_pid, attach_ok), flush=True)

# 观察进程存活 25s（若注入成功）
observe_until = time.time() + 25
last_alive = None
while time.time() < observe_until:
    time.sleep(2)
    rc, out = adb(['shell', 'pidof', PKG])
    pids = out.strip().split()
    if pids:
        last_alive = pids
        print('[alive] pids=%s' % pids, flush=True)
    else:
        print('[dead] target exited at t=%.1fs (last_alive=%s)' % (time.time()-t0, last_alive), flush=True)
        break

print('[+] DONE. attach_ok=%s' % attach_ok, flush=True)