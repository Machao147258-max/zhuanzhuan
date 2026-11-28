# -*- coding: utf-8 -*-
"""relaunch zz, monitor pid stability, then frida attach + module dump"""
import frida, subprocess, os, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
S = 'emulator-5556'

def adb(args, timeout=60):
    p = subprocess.run([ADB, '-s', S, 'shell'] + args, capture_output=True, timeout=timeout)
    return p.returncode, (p.stdout or b'').decode('utf-8', 'ignore'), (p.stderr or b'').decode('utf-8', 'ignore')

# relaunch
adb(['am force-stop com.wuba.zhuanzhuan'])
adb(['logcat', '-c'])
rc, out, err = adb(['am start -n com.wuba.zhuanzhuan/.presentation.view.activity.LaunchActivity'])
print('start:', out.strip()[:160])

# monitor for 30s
st = time.time()
pid = None
history = []
while time.time() - st < 30:
    time.sleep(2.5)
    rc, out, err = adb(['pidof com.wuba.zhuanzhuan'])
    p = out.strip()
    history.append(p or '-')
    if p:
        pid = p
    print('t+%.0f pid: %s' % (time.time()-st, p or '(none)'))
print('history:', history)

if pid:
    # keep attach loop for 60s, attach at first success
    dev = frida.get_device_manager().add_remote_device('127.0.0.1:45681')
    t0 = time.time()
    while time.time() - t0 < 60:
        try:
            session = dev.attach(int(pid))
            print('ATTACH OK pid', pid)
            script = session.create_script("""
'use strict';
function dump() {
  var out = [];
  Process.enumerateModules().forEach(function(m){
    if (/sign|zhuanzhuan|wuba/i.test(m.name)) { out.push(m.name + ' base=' + m.base + ' size=' + m.size); }
  });
  return out;
}
rpc.exports = { dump: dump };
""")
            script.load()
            res = script.exports_sync.dump()
            print('modules:')
            for r in res:
                print(' ', r)
            m = script.exports_sync.dump  # noqa
            script2 = session.create_script("""
'use strict';
function findSign() {
  var m = Process.findModuleByName('libsignLib.so');
  if (!m) return 'NO MODULE libsignLib';
  var exp = m.findExportByName('Java_com_zhuanzhuan_sign_SignUtil_getSign');
  var all = {};
  try {
    var es = m.enumerateExports();
    var cnt=0;
    es.forEach(function(e){ if(/sign/i.test(e.name)){ all[e.name]=e.address.toString(); cnt++; } });
    all['__cnt']=cnt;
  } catch(e){ all['enumErr']=''+e; }
  return JSON.stringify({exp: exp?exp.toString():null, all: all});
}
rpc.exports = { findSign: findSign };
""")
            script2.load()
            print('sign exports:', script2.exports_sync.findSign())
            script2.unload(); script.unload(); session.detach()
            break
        except frida.ProcessNotFoundError:
            time.sleep(2)
        except Exception as e:
            print('attach err:', repr(e)[:200], 'retry in 2s')
            time.sleep(2)
else:
    # dump logcat for crash
    rc, out, err = adb(['logcat -d -t 400 | grep -iE "FATAL|AndroidRuntime|zhuanzhuan|wuba|am_proc|Exception" | tail -50'])
    print('logcat:')
    print(out.strip()[:3500])