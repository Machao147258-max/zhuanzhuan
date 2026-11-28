// nosuke frida hook: 捕获 libsignLib.so getSign 的入参(sortParams)与返回值(签名)
// 同时监听 so 加载与常见签名相关导出
'use strict';

function log(x) { send('[hook] ' + x); }

// 尝试读取 jstring 内容
function readJString(ptr) {
    try {
        var env = Java.vm.getEnv();
        var c = env.getStringUtfChars(ptr);
        if (c) return c.readCString();
    } catch (e) { /* ignore */ }
    return null;
}

function tryHookGetSign(mod) {
    var exps = ['getSign', 'zzSign', 'sign'];
    var hooked = [];
    try {
        var exps_all = mod.enumerateExports();
        for (var i = 0; i < exps_all.length; i++) {
            var name = exps_all[i].name;
            if (name.toLowerCase().indexOf('sign') >= 0) {
                hooked.push(name);
            }
        }
    } catch (e) { log('enumerateExports err: ' + e); }
    log('module exports with sign: ' + JSON.stringify(hooked));

    // hook 主要导出
    for (var j = 0; j < exps.length; j++) {
        try {
            var addr = mod.findExportByName(exps[j]);
            if (addr && !addr.isNull()) {
                log('hooking ' + exps[j] + ' @ ' + addr);
                Interceptor.attach(addr, {
                    onEnter: function (args) {
                        try {
                            var s = readJString(args[0]);
                            send('[getSign IN] sortParams=' + s);
                        } catch (e) { send('[getSign IN err] ' + e); }
                    },
                    onLeave: function (retval) {
                        try {
                            var s = readJString(retval);
                            send('[getSign OUT] sign=' + s);
                        } catch (e) { send('[getSign OUT err] ' + e); }
                    }
                });
            }
        } catch (e) { log('hook ' + exps[j] + ' err: ' + e); }
    }
}

// 已加载则直接 hook
try {
    var mod = Process.findModuleByName('libsignLib.so');
    if (mod) {
        log('libsignLib loaded @ ' + mod.base);
        tryHookGetSign(mod);
    } else {
        log('libsignLib NOT loaded yet, hooking dlopen');
        // hook android_dlopen_ext 与 dlopen 监听加载
        ['android_dlopen_ext', 'dlopen'].forEach(function (fn) {
            var m = Process.findModuleByName('libdl.so');
            if (!m) m = Process.findModuleByName('libc.so');
            if (!m) return;
            try {
                var a = m.findExportByName(fn);
                if (a && !a.isNull()) {
                    Interceptor.attach(a, {
                        onEnter: function (args) {
                            try {
                                var p = Memory.readCString(args[0]);
                                if (p && p.indexOf('signLib') >= 0) {
                                    send('[dlopen] ' + p);
                                    this.pending = true;
                                }
                            } catch (e) {}
                        },
                        onLeave: function (retval) {
                            if (this.pending) {
                                send('[dlopen ret] ' + retval + ' for libsignLib; re-hook');
                                var mod2 = Process.findModuleByName('libsignLib.so');
                                if (mod2) tryHookGetSign(mod2);
                            }
                        }
                    });
                }
            } catch (e) {}
        });
    }
} catch (e) {
    log('init err: ' + e);
}

// 额外：列出 libsignLib 加载状态
setTimeout(function () {
    var mod = Process.findModuleByName('libsignLib.so');
    if (mod) log('[tick] libsignLib loaded @ ' + mod.base);
    else log('[tick] libsignLib still not loaded');
}, 8000);