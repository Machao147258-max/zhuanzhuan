# -*- coding: utf-8 -*-
"""spawn 模式 Java.available 检测 + 最小 RESP body hook 可行性"""
import frida, sys, time, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
def log(s):
    print(s, flush=True)

JS = r'''
send('js entered');
Java.perform(function () {
    send('Java.perform OK, available=' + Java.available);
    try {
        var OkHttpClient = Java.use('okhttp3.OkHttpClient');
        send('OkHttpClient class OK: ' + OkHttpClient);
    } catch (e) {
        send('OkHttpClient FAIL: ' + e);
    }
});
'''

dev = frida.get_device_manager().add_remote_device('127.0.0.1:27042')
log('spawning com.wuba.zhuanzhuan ...')
try:
    pid = dev.spawn(['com.wuba.zhuanzhuan'])
    log('spawned pid=%d' % pid)
    session = dev.attach(pid)
    script = session.create_script(JS)
    script.on('message', lambda m, d: log('MSG: %s' % m))
    script.load()
    log('loaded, resume')
    dev.resume(pid)
    time.sleep(6)
    try:
        session.detach()
    except Exception:
        pass
except Exception as e:
    log('FAIL: %r' % e)
log('done')