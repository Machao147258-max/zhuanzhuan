# -*- coding: utf-8 -*-
"""frida spawn zz 12.18.5, hook libsignLib getSign, capture args+ret before process dies"""
import frida, sys, io, time, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

HOOK_JS = r"""
'use strict';
function jstr(env, s) {
  try { return s ? Java.vm.tryGetEnv().getStringUtfChars(s, null).readCString() : null; }
  catch(e){ return '<<'+e+'>>'; }
}
var log = [];
function hexdump_ptr(p, n) {
  try {
    var b = p.readByteArray(n);
    var buf = Buffer.from(b);
    return buf.toString('hex');
  } catch(e){ return null; }
}

Java.perform(function () {
  try {
    var SignUtil = Java.use('com.zhuanzhuan.sign.SignUtil');
    var methods = SignUtil.class.getDeclaredMethods();
    log.push('SignUtil methods: ' + methods.length);
    for (var i=0;i<methods.length;i++){
      log.push('  ' + methods[i].toString());
    }
  } catch(e) {
    log.push('SignUtil class err: ' + e);
  }
});

// native hook: try export by several names
function tryHook(name) {
  var m = Process.findModuleByName('libsignLib.so');
  if (!m) return 'no module';
  var addr = m.findExportByName(name);
  if (!addr) return 'no export ' + name;
  var hook = Interceptor.attach(addr, {
    onEnter: function(args) {
      log.push('[getSign] enter via ' + name + ' x0=' + args[0] + ' x1=' + args[1] + ' x2=' + args[2] + ' x3=' + args[3]);
      this.a0 = args[0]; this.a1 = args[1]; this.a2 = args[2]; this.a3 = args[3];
    },
    onLeave: function(retval) {
      log.push('[getSign] leave ret=' + retval);
    }
  });
  return 'hooked ' + name + '@' + addr;
}

var results = [];
var m = Process.findModuleByName('libsignLib.so');
if (!m) {
  results.push('libsignLib NOT loaded yet; will retry after 2s');
} else {
  var names = ['Java_com_zhuanzhuan_sign_SignUtil_getSign',
               'Java_com_zhuanzhuan_sign_SignUtil_getSignNative',
               'Java_com_wuba_zhuanzhuan_sign_SignUtil_getSign',
               'getSign'];
  var exported = {};
  try { m.enumerateExports().forEach(function(e){ exported[e.name] = e.address; }); } catch(e){}
  results.push('libsignLib base=' + m.base + ' size=' + m.size + ' exports=' + Object.keys(exported).length);
  for (var n in exported) {
    if (/getSign|get_sign/i.test(n)) results.push('  export ' + n + ' ' + exported[n]);
  }
  for (var i=0;i<names.length;i++){
    try {
      var r = tryHook(names[i]);
      if (r && r.indexOf('hooked') === 0) results.push(r);
    } catch(e){ results.push('hook err ' + names[i] + ': ' + e); }
  }
}
rpc.exports = {
  pull: function(){ return log; },
  status: function(){ return results; },
  ping: function(){ return 'ok'; }
};
"""

host = '127.0.0.1:45681'
dev = frida.get_device_manager().add_remote_device(host)

# spawn zz
print('spawning com.wuba.zhuanzhuan ...')
pid = dev.spawn('com.wuba.zhuanzhuan')
print('spawned pid', pid)
session = dev.attach(pid)
script = session.create_script(HOOK_JS)
script.on('message', lambda msg, data: print('[msg]', msg))
script.load()
time.sleep(1)
print('status:', script.exports_sync.status())
dev.resume(pid)
print('resumed')

# wait and collect - process may die; hold as long as possible
deadline = time.time() + 20
collected = []
while time.time() < deadline:
    time.sleep(1.5)
    try:
        l = script.exports_sync.pull()
        if l:
            for x in l[len(collected):]:
                print('[log]', x)
            collected = list(l)
    except Exception as e:
        print('pull err (likely dead):', repr(e)[:120])
        break

# final: try detach/cleanup
try:
    script.unload(); session.detach()
except Exception:
    pass
print('done, total log lines:', len(collected))