# -*- coding: utf-8 -*-
"""持久抓包：spawn 转转 + 加载 frida_capture.js + 保持会话
用法: python run_capture.py   (Ctrl+C 退出；脚本会重启转转进程)
"""
import frida, sys, time, threading, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

DEVICE = '127.0.0.1:27042'
PKG = 'com.wuba.zhuanzhuan'
JS = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\frida_capture.js'

def on_message(msg, data):
    if msg.get('type') == 'send':
        print('[send]', msg.get('payload'))
    elif msg.get('type') == 'error':
        print('[error]', msg.get('stack') or msg.get('description'))
    else:
        print('[msg]', msg)

def main():
    mgr = frida.get_device_manager()
    try:
        dev = mgr.get_device(DEVICE, timeout=5)
    except Exception:
        dev = mgr.add_remote_device('127.0.0.1:27042')
    print('device:', dev)
    with open(JS, encoding='utf-8') as f:
        js = f.read()
    print('spawning', PKG, '...')
    pid = dev.spawn([PKG])
    print('spawned pid', pid)
    session = dev.attach(pid)
    script = session.create_script(js)
    script.on('message', on_message)
    script.load()
    print('script loaded, resuming...')
    dev.resume(pid)
    print('resumed. capture running. Ctrl+C to stop (keep this window open).')
    try:
        while True:
            time.sleep(5)
    except KeyboardInterrupt:
        print('stopping')
    finally:
        try:
            session.detach()
        except Exception:
            pass

if __name__ == '__main__':
    main()
