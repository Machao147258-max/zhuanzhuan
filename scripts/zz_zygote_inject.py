# -*- coding: utf-8 -*-
"""zygote child-gating 注入：attach zygote(649) -> 挂起 fork 子进程 -> 识别转转 -> 注入 bypass -> resume"""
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

def child_is_target(pid):
    rc, out = adb(['shell', 'cat', '/proc/%d/cmdline' % pid], timeout=8)
    name = out.split('\0')[0] if out else ''
    if PKG in name:
        return True, name
    rc, out2 = adb(['shell', 'cat', '/proc/%d/status' % pid], timeout=8)
    for line in (out2 or '').splitlines():
        if line.startswith('Uid:'):
            parts = line.split('\t')
            if len(parts) > 1 and parts[1].strip() == '10060':
                return True, name
    return False, name

mgr = frida.get_device_manager()
dev = mgr.add_remote_device('127.0.0.1:27042')

js = open(JS_PATH, encoding='utf-8').read()

sess = dev.attach(649)  # 32-bit zygote (转转 EM_386)
sess.enable_child_gating()
print('[+] child gating enabled on zygote(649)', flush=True)

injected = set()

def on_child_added(child):
    pid = child.pid
    ident = child.identifier or ''
    print('[child-added] pid=%s ident=%r' % (pid, ident), flush=True)
    if pid in injected:
        return
    try:
        is_tgt, name = child_is_target(pid)
    except Exception as e:
        is_tgt, name = False, ''
    if is_tgt:
        print('[!] TARGET fork detected pid=%s name=%s -> injecting bypass' % (pid, name), flush=True)
        try:
            s = dev.attach(pid)
            script = s.create_script(js)
            def on_msg(m, d):
                print('[zz-msg pid=%s]' % pid, m, d, flush=True)
            script.on('message', on_msg)
            script.load()
            print('[+] injected pid=%s' % pid, flush=True)
            injected.add(pid)
        except Exception as e:
            print('[-] inject fail pid=%s: %s' % (pid, e), flush=True)
        # resume 目标进程（注入已完成，放行执行）
        try:
            dev.resume(pid)
            print('[+] resumed target pid=%s' % pid, flush=True)
        except Exception as e:
            print('[-] resume target fail: %s' % e, flush=True)
    else:
        # 非目标立即放行，避免挂死系统
        try:
            dev.resume(pid)
        except Exception as e:
            print('[-] resume non-target %s fail: %s' % (pid, e), flush=True)

dev.on('child-added', on_child_added)
print('[+] child-added listener registered', flush=True)

# 触发转转启动
rc, out = adb(['shell', 'am', 'start', '-n', 'com.wuba.zhuanzhuan/.presentation.view.activity.LaunchActivity'])
print('[am start]', rc, out[:200], flush=True)

# 主线程观察 40s
t0 = time.time()
while time.time() - t0 < 40:
    time.sleep(2)
    # 检查转转进程是否存活 & 是否注入
    rc, out = adb(['shell', 'pidof', PKG])
    pids = out.strip().split()
    if pids and not injected:
        pid = int(pids[0])
        print('[poll] zhuanzhuan pid=%s (not yet injected via gating, trying direct attach)' % pid, flush=True)
        try:
            s = dev.attach(pid)
            script = s.create_script(js)
            script.on('message', lambda m, d, pid=pid: print('[zz-msg direct pid=%s]' % pid, m, d, flush=True))
            script.load()
            print('[+] DIRECT injected pid=%s' % pid, flush=True)
            injected.add(pid)
        except Exception as e:
            print('[-] direct attach fail: %s' % e, flush=True)
    elif pids:
        print('[poll] target alive pids=%s' % pids, flush=True)
    else:
        print('[poll] target not running (crashed?)', flush=True)

print('[+] done. injected pid set =', injected, flush=True)