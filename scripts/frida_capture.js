/*
 * frida_capture.js — 常驻抓包：hook OkHttp REQ+RESP，body 落盘 /data/local/tmp/frida_capture.log
 * 用法: frida -H 127.0.0.1:27042 -p <pid> -l frida_capture.js --no-pause
 * 不消费 RequestBody（只读字段），ResponseBody.string() 在业务已读后复制（after hook，无副作用）
 */
Java.perform(function () {
    var LOG = '/data/local/tmp/frida_capture.log';
    function ts() {
        var d = new Date();
        function p(n) { return (n < 10 ? '0' : '') + n; }
        return d.getFullYear() + '-' + p(d.getMonth() + 1) + '-' + p(d.getDate()) + ' ' +
               p(d.getHours()) + ':' + p(d.getMinutes()) + ':' + p(d.getSeconds()) + '.' + d.getMilliseconds();
    }
    function app(lock, s) {
        try {
            var fw = Java.use('java.io.FileWriter');
            var f = fw.$new(LOG, true);
            f.write('[' + ts() + '] [' + (lock || '?') + '] ' + s + '\n');
            f.close();
        } catch (e) { console.log('LOGFAIL ' + e); }
    }
    function headersToStr(h) {
        var sb = '';
        for (var i = 0; i < h.size(); i++) {
            sb += '    ' + h.name(i) + ': ' + h.value(i) + '\n';
        }
        return sb;
    }

    // 1) newCall: 记录请求 URL/Method/Headers（不读 body 流）
    try {
        var OkHttpClient = Java.use('okhttp3.OkHttpClient');
        OkHttpClient.newCall.overload('okhttp3.Request').implementation = function (req) {
            try {
                var url = req.url().toString();
                var m = req.method();
                app('REQ', url + '\n    method=' + m + '\n' + headersToStr(req.headers()));
            } catch (e) { app('REQ-ERR', String(e)); }
            return this.newCall(req);
        };
    } catch (e) { app('HOOK', 'OkHttpClient.newCall FAIL: ' + e); }

    // 2) RealInterceptorChain.proceed: CHAIN-FINAL 点 — 拿 response status/headers
    try {
        var Chain = Java.use('okhttp3.internal.http.RealInterceptorChain');
        Chain.proceed.overload('okhttp3.Request').implementation = function (req) {
            var resp = this.proceed(req);
            try {
                var url = req.url().toString();
                app('CHAIN-FINAL', url + ' -> ' + resp.code() + ' ' + resp.message() + '\n' + headersToStr(resp.headers()));
            } catch (e) { app('CHAIN-ERR', String(e)); }
            return resp;
        };
    } catch (e) { app('HOOK', 'RealInterceptorChain.proceed FAIL: ' + e); }

    // 3) ResponseBody.string(): 业务已读后复制 body（页面响应体）
    try {
        var RB = Java.use('okhttp3.ResponseBody');
        RB.string.implementation = function () {
            var s = this.string();
            try {
                app('RESP-BODY', 'len=' + s.length + '\n' + s.substring(0, 4000));
            } catch (e) { app('RESP-ERR', String(e)); }
            return s;
        };
    } catch (e) { app('HOOK', 'ResponseBody.string FAIL: ' + e); }

    // 4) ResponseBody.bytes(): 二进制响应转 hex 前 512 字节
    try {
        RB.bytes.implementation = function () {
            var b = this.bytes();
            try {
                var hex = '';
                for (var i = 0; i < b.length && i < 512; i++) {
                    var v = b[i] & 0xff;
                    hex += (v < 16 ? '0' : '') + v.toString(16);
                }
                app('RESP-BYTES', 'len=' + b.length + ' hex512=' + hex);
            } catch (e) { app('RESP-ERR', String(e)); }
            return b;
        };
    } catch (e) { app('HOOK', 'ResponseBody.bytes FAIL: ' + e); }

    app('HOOK', 'frida_capture started: OkHttp REQ + CHAIN-FINAL + RESP body @ ' + ts());
    console.log('[*] frida_capture loaded');
});