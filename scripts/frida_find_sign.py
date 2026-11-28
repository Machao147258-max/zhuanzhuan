# -*- coding: utf-8 -*-
"""frida attach to zz 12.18.5 arm64, enumerate libsignLib module + exports"""
import frida, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

host = '127.0.0.1:45681'
target_pid = 7128

dev = frida.get_device_manager().add_remote_device(host)
info = dev.get_process(7128) if 7128 in [p.pid for p in dev.enumerate_processes()] else None
print('process 7128:', info)

session = dev.attach(7128)
script = session.create_script("""
'use strict';
function dump() {
  var out = [];
  Process.enumerateModules().forEach(function(m){
    if (/sign|zhuanzhuan|wuba/i.test(m.name)) {
      out.push(m.name + ' base=' + m.base + ' size=' + m.size);
    }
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

# find libsignLib export getSign via module.findExportByName
script2 = session.create_script("""
'use strict';
function findSign() {
  var m = Process.findModuleByName('libsignLib.so');
  if (!m) return 'NO MODULE';
  var exp = m.findExportByName('Java_com_zhuanzhuan_sign_SignUtil_getSign');
  var exp2 = m.findExportByName('getSign');
  var all = {};
  // enumerate exports if possible
  try {
    var es = m.enumerateExports();
    var cnt = 0;
    es.forEach(function(e){ if (/sign/i.test(e.name)){ all[e.name] = e.address.toString(); cnt++; } });
    all['__sign_export_count'] = cnt;
  } catch(e){ all['enumErr'] = ''+e; }
  return JSON.stringify({exp: exp?exp.toString():null, exp2: exp2?exp2.toString():null, all: all});
}
rpc.exports = { findSign: findSign };
""")
script2.load()
print('sign exports:', script2.exports_sync.findSign())
script2.unload()
script.unload()
session.detach()
print('detached')