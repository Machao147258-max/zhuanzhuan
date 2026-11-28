# -*- coding: utf-8 -*-
"""最小注入测试：attach 运行中的转转，测试 Java.perform + Java.use + 写文件"""
import frida, sys, time, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
def log(s):
    print(s, flush=True)

JS = r'''
Java.perform(function () {
    var fw = Java.use('java.io.FileWriter');
    var f = fw.$new('/data/local/tmp/frida_min_test.log', true);
    f.write('min_test_java_perform_ok\n');
    f.close();
    send('java perfrom OK');
});
'''

dev = frida.get_device_manager().add_remote_device('127.0.0.1:27042')
pid = int(sys.argv[1]) if len(sys.argv) > 1 else None
if not pid:
    # find zhuanzhuan pid
    for p in dev.enumerate_processes():
        if 'zhuanzhuan' in (p.name or ''):
            pid = p.pid
            break
log('target pid: %s' % pid)
try:
    session = dev.attach(pid)
    log('attached')
    script = session.create_script(JS)
    script.on('message', lambda m, d: log('MSG: %s' % m))
    script.load()
    log('script loaded, sleep 3')
    time.sleep(3)
    session.detach()
except Exception as e:
    log('FAIL: %r' % e)
log('done')