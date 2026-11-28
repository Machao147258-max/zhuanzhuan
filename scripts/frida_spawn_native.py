# -*- coding: utf-8 -*-
"""frida spawn zz 12.18.5: pure native hook on libsignLib getSign exports"""
import frida, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

HOOK_JS = r"""
'use strict';
var log = [];
var hooked = [];

function safe(fn){ try { return fn(); } catch(e){ return 'ERR:'+e; } }

// Java layer (may not be ready at spawn; wrap all)
safe(function(){
  Java.perform(function(){
    log.push('java.ready');
    try {
      var SignUtil = Java.use('com.zhuanzhuan.sign.SignUtil');
      log.push('SignUtil found');
      var ms = SignUtil.class.getDeclaredMethods();
      for (var i=0;i<ms.length && i<12;i++) log.push('  m:'+ms[i].toString());
    } catch(e){ log.push('SignUtil err: '+e); }
  });
});

// Native hook with retry
function hookSign() {
  var m = Process.findModuleByName('libsignLib.so');
  if (!m) return 'libsignLib not loaded';
  log.push('libsignLib base='+m.base+' size='+m.size);
  var exports = {};
  try { m.enumerateExports().forEach(function(e){ exports[e.name]=e.address; }); } catch(e){}
  log.push('exports total='+Object.keys(exports).length+' sign*='+Object.keys(exports).filter(function(n){return /sign/i.test(n);}).join(','));
  var done = 0;
  Object.keys(exports).forEach(function(n){
    if (!/getSign|get_sign/i.test(n)) return;
    try {
      Interceptor.attach(exports[n], {
        onEnter: function(args){
          log.push('[>] '+n+' enter');
          for (var i=1;i<5;i++){
            try {
              var p = args[i];
              if (p.isNull()) { log.push('    a'+i+'=NULL'); continue; }
              // try read cstring
              var s = p.readCString();
              if (s !== null && /^[\x20-\x7e]{4,}$/.test(s)) { log.push('    a'+i+'="'+s+'"'); }
              else {
                var b = p.readByteArray(64);
                if (b) log.push('    a'+i+'=hex('+Array.from(new Uint8Array(b)).map(function(x){return ('0'+x.toString(16)).slice(-2);}).join('')+')');
              }
            } catch(e){ log.push('    a'+i+'=read-err'); }
          }
        },
        onLeave: function(rt){
          log.push('[<] '+n+' ret='+rt);
          try {
            var s = rt.readCString();
            if (s!==null && /^[\x20-\x7e]{2,}$/.test(s)) log.push('    retstr="'+s+'"');
          } catch(e){}
        }
      });
      hooked.push(n); done++;
    } catch(e){ log.push('hook fail '+n+': '+e); }
  });
  return 'hooked '+done;
}

var r0 = safe(function(){ return hookSign(); });
if (r0.indexOf('not loaded')>=0) {
  // retry after a moment (module loads at app init)
  setTimeout(function(){
    var r = safe(function(){ return hookSign(); });
    log.push('retry: '+r);
  }, 2500);
} else {
  log.push('first pass: '+r0);
}

rpc.exports = {
  pull: function(){ return log.slice(); },
  hooks: function(){ return hooked.slice(); },
};
"""

host = '127.0.0.1:45681'
dev = frida.get_device_manager().add_remote_device(host)

pid = dev.spawn('com.wuba.zhuanzhuan')
print('spawned pid', pid)
session = dev.attach(pid)
script = session.create_script(HOOK_JS)
script.on('message', lambda msg, data: print('[msg]', msg))
script.load()
time.sleep(1.2)
try:
    print('hooks:', script.exports_sync.hooks())
except Exception as e:
    print('hooks rpc err:', repr(e)[:120])
dev.resume(pid)
print('resumed')

t0 = time.time()
last = 0
while time.time()-t0 < 22:
    time.sleep(1.2)
    try:
        l = script.exports_sync.pull()
        for x in l[last:]:
            print('[log]', x)
        last = len(l)
    except Exception as e:
        print('pull err (dead?):', repr(e)[:100])
        break
print('--- final logs ---')
try:
    for x in script.exports_sync.pull():
        print('[log]', x)
except Exception:
    pass
try:
    script.unload(); session.detach()
except Exception:
    pass
print('done')