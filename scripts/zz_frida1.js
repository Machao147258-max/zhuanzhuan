// zz_frida1.js - zhuanzhuan dynamic analysis (no packer, multi-dex)
// 1) hook Splash/Login flow & cl_jm security SDK
// 2) SQLiteDatabase.rawQuery + cursor dump
// 3) network req capture via okhttp/HttpURLConnection
var T = "[ZZ]";
function log(m) { console.log(T + " " + m); }

function waitForClass(cn, cb, tries) {
    tries = tries || 0;
    if (tries > 200) { log("GIVEUP " + cn); return; }
    try { Java.use(cn); log("CLASS " + cn); cb(); }
    catch (e) { setTimeout(function () { waitForClass(cn, cb, tries + 1); }, 250); }
}

function hookSQLite() {
    try {
        var DB = Java.use("android.database.sqlite.SQLiteDatabase");
        DB.rawQuery.overload("java.lang.String", "[Ljava.lang.String;").implementation = function (sql, args) {
            var c = this.rawQuery(sql, args);
            try {
                var cols = c.getColumnNames(), n = cols.length, rows = [], cnt = 0, L = 200;
                while (c.moveToNext() && cnt < L) {
                    var r = [];
                    for (var i = 0; i < n; i++) { var v = ""; try { v = c.getString(i); } catch (e2) { v = "<bin>"; } if (v && v.length > 140) v = v.substring(0, 140) + "..."; r.push(cols[i] + "=" + v); }
                    rows.push(r.join(" || ")); cnt++;
                }
                c.moveToPosition(-1);
                log("RAWQ[" + (sql || "").replace(/\s+/g, " ").substring(0, 200) + "] rows=" + cnt + (rows.length ? "\n  " + rows.join("\n  ") : ""));
            } catch (e) { log("RAWQ-ERR " + e); }
            return c;
        };
        log("hooked rawQuery");
        DB.execSQL.overload("java.lang.String").implementation = function (sql) { log("EXEC: " + sql); return this.execSQL(sql); };
        log("hooked execSQL");
    } catch (e) { log("sqlite hook fail " + e); }
}

function hookClJm() {
    // cl_jm security SDK (58 family). Hook its crypto entry + device fingerprint
    // keys observed: cl_jm_c9 session key, cl_jm_c3 8-char short key, gdapi.a5b.cc intel domain
    waitForClass("com.zhuanzhuan.information.security.cl_jm", function () {
        var Cl = Java.use("com.zhuanzhuan.information.security.cl_jm");
        Cl.class.getDeclaredMethods().forEach(function (m) {
            log("cl_jm method: " + m.getReturnType().getName() + " " + m.getName());
        });
    });
    // generic: hook any cl_jm* class
    try {
        Java.enumerateLoadedClasses({
            onMatch: function (cn) {
                if (cn.indexOf("cl_jm") >= 0 || cn.indexOf("ClJm") >= 0 || cn.indexOf("SecuritySDK") >= 0) {
                    log("LOADED-CLS " + cn);
                }
            },
            onComplete: function () { log("enumerate done"); }
        });
    } catch (e) { }
}

function hookNetwork() {
    // okhttp3 Request.Builder.build - dump url/headers
    try {
        var RB = Java.use("okhttp3.Request$Builder");
        RB.build.implementation = function () {
            var req = this.build();
            try {
                var u = req.url().toString();
                if (u.indexOf("job5156") >= 0 || u.indexOf("zhuanzhuan") >= 0 || u.indexOf("58") >= 0 || u.indexOf("a5b") >= 0 || u.indexOf("api") >= 0) {
                    var hdrs = req.headers().toString().replace(/\n/g, " | ").substring(0, 400);
                    log("HTTP " + req.method() + " " + u + "\n  HDR " + hdrs);
                }
            } catch (e) { }
            return req;
        };
        log("hooked okhttp3.Request$Builder.build");
    } catch (e) { log("okhttp hook fail " + e); }
    // HttpURLConnection fallback via java.net.URL.openConnection
    try {
        var URL = Java.use("java.net.URL");
        URL.openConnection.overload().implementation = function () {
            var conn = this.openConnection();
            log("URL-CONN " + this.toString());
            return conn;
        };
        log("hooked URL.openConnection");
    } catch (e) { log("url hook fail " + e); }
}

Java.perform(function () {
    log("=== spawned pid=" + Process.id + " ===");
    hookSQLite();
    hookNetwork();
    hookClJm();
    // login-related classes under zhuanzhuan package
    ["com.zhuanzhuan.login.page.LoginActivity",
     "com.zhuanzhuan.login.page.LoginViewDelegate",
     "com.zhuanzhuan.login.LoginApi"].forEach(function (cn) {
        waitForClass(cn, function () {
            try {
                var C = Java.use(cn);
                C.class.getDeclaredMethods().forEach(function (m) {
                    var n = m.getName();
                    if (n.indexOf("login") >= 0 || n.indexOf("Login") >= 0 || n.indexOf("token") >= 0 || n.indexOf("Token") >= 0) {
                        log("LOGIN-M " + cn.split(".").pop() + "." + m.getReturnType().getName() + " " + n + "(" + m.getParameterTypes().map(function (t) { return t.getName(); }).join(",") + ")");
                    }
                });
            } catch (e) { log("login class inspect err " + e); }
        });
    });
    log("=== hooks installed ===");
});