# -*- coding: utf-8 -*-
"""race-attach to zz process as soon as it spawns, hook libsignLib getSign"""
import frida, subprocess, sys, io, time, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
S = 'emulator-5556'

def adb(args, timeout=30):
    p = subprocess.run([ADB, '-s', S] + args, capture_output=True, timeout=timeout)
    return (p.stdout or b'').decode('utf-8', 'ignore')

HOOK_JS = r"""
'use strict';
var log = [];
var done = false;

function hexs(p, n){
  try { var b = p.readByteArray(n); return Array.from(new Uint8Array(b)).map(function(x){return ('0'+x.toString(16)).slice(-2);}).join(''); }
  catch(e){ return null; }
}
function readArg(i, args){
  try {
    var p = args[i];
    if (p.isNull()) return null;
    var s = p.readCString();
    if (s !== null && s.length >= 2) return 'str:'+s;
    var h = hexs(p, 48);
    if (h) return 'hex:'+h;
    return 'ptr';
  } catch(e){ return '<err>'; }
}

function hookSignNow(){
  var m = Process.findModuleByName('libsignLib.so');
  if (!m) return 'NOMOD';
  log.push('MOD libsignLib base='+m.base+' size='+m.size);
  var ex = {};
  try { m.enumerateExports().forEach(function(e){ ex[e.name]=e.address; }); } catch(e){}
  var names = Object.keys(ex).filter(function(n){ return /getSign|get_sign/i.test(n); });
  log.push('EXPORTS sign*='+names.join(',')+' (total '+Object.keys(ex).length+')');
  names.forEach(function(n){
    try {
      Interceptor.attach(ex[n], {
        onEnter: function(args){
          log.push('>>> '+n+' enter');
          log.push('  a1='+readArg(1,args));
          log.push('  a2='+readArg(2,args));
          log.push('  a3='+readArg(3,args));
        },
        onLeave: function(rt){
          log.push('<<< '+n+' ret='+rt);
          var s;
          try { s = rt.readCString(); } catch(e){}
          if (s!==null && s!==undefined) log.push('  retstr="'+s+'"');
          else { var h = hexs(rt,32); if (h) log.push('  rethash='+h); }
        }
      });
      log.push('HOOKED '+n);
    } catch(e){ log.push('HOOKFAIL '+n+' '+e); }
  });
  done = true;
  return 'OK';
}

// poll for module (app loads libsignLib on startup)
var tries = 0;
var iv = setInterval(function(){
  tries++;
  if (done){ clearInterval(iv); return; }
  if (tries > 40){ clearInterval(iv); log.push('TIMEOUT module not loaded'); return; }
  var r = hookSignNow();
  if (r === 'OK') clearInterval(iv);
}, 300);

rpc.exports = { pull: function(){ return log.slice(); }, ready: function(){ return done; } };
"""

dev = None
for attempt in range(3):
    try:
        dev = frida.get_device_manager().add_remote_device('127.0.0.1:45681')
        _ = dev.enumerate_processes()
        break
    except Exception as e:
        print('dev err', repr(e)[:100]); time.sleep(2)

# launch app
adb(['shell', 'am force-stop com.wuba.zhuanzhuan'])
time.sleep(1)
adb(['shell', 'am start -n com.wuba.zhuanzhuan/.presentation.view.activity.LaunchActivity'])

# race: poll pidof, attach immediately
deadline = time.time() + 30
attached = False
script = None
session = None
while time.time() < deadline:
    pid = adb(['shell', 'pidof com.wuba.zhuanzhuan']).strip()
    if pid:
        pid = pid.split()[0]
        print('t+%.1f pid found: %s, attaching...' % (time.time()-(deadline-30), pid))
        try:
            session = dev.attach(int(pid))
            script = session.create_script(HOOK_JS)
            script.load()
            attached = True
            print('ATTACHED + hooked, waiting for calls...')
            break
        except Exception as e:
            print('attach fail:', repr(e)[:150])
            time.sleep(0.6)
    else:
        time.sleep(0.5)

if attached and script:
    t0 = time.time()
    last = 0
    while time.time()-t0 < 15:
        time.sleep(1)
        try:
            l = script.exports_sync.pull()
            for x in l[last:]:
                print('[log]', x)
            last = len(l)
        except Exception as e:
            print('pull err (dead?):', repr(e)[:120])
            break
    # final drain
    try:
        for x in script.exports_sync.pull()[last:]:
            print('[log]', x)
    except Exception:
        pass
    try: script.unload(); session.detach()
    except Exception: pass
print('done')