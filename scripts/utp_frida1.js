// utp_frida1.js - zhitong dynamic analysis via frida
// Targets:
//  1. SplashActivity.checkLogin - signature probe + return override (login bypass PoC)
//  2. SQLiteDatabase.rawQuery/execSQL - dump table data by consuming Cursor in JS
//  3. SharedPreferencesImpl.getString - confirm plaintext read path
var TAG = "[UTP]";
var dumpedTables = {};

function log(msg) {
    console.log(TAG + " " + msg);
}

function waitForClass(cn, cb, tries) {
    tries = tries || 0;
    if (tries > 100) { log("GIVEUP waiting " + cn); return; }
    try {
        Java.use(cn);
        log("CLASS READY: " + cn + " (try " + tries + ")");
        cb();
    } catch (e) {
        setTimeout(function () { waitForClass(cn, cb, tries + 1); }, 300);
    }
}

function hookSQLite() {
    var SQLiteDatabase = Java.use("android.database.sqlite.SQLiteDatabase");
    try {
        SQLiteDatabase.rawQuery.overload("java.lang.String", "[Ljava.lang.String;").implementation = function (sql, args) {
            var cursor = this.rawQuery(sql, args);
            try {
                var cols = cursor.getColumnNames();
                var n = cols.length;
                var rowbuf = [];
                var limit = 300;
                var cnt = 0;
                while (cursor.moveToNext() && cnt < limit) {
                    var row = [];
                    for (var i = 0; i < n; i++) {
                        var v = "";
                        try { v = cursor.getString(i); } catch (e2) { v = "<bin>"; }
                        if (v && v.length > 160) v = v.substring(0, 160) + "...";
                        row.push(cols[i] + "=" + v);
                    }
                    rowbuf.push(row.join(" || "));
                    cnt++;
                }
                cursor.moveToPosition(-1);
                log("RAWQUERY[" + (sql || "").replace(/\s+/g, " ").substring(0, 300) + "] rows=" + cnt + (rowbuf.length ? "\n" + rowbuf.join("\n") : ""));
            } catch (e) {
                log("RAWQUERY-ERR " + sql + " : " + e);
            }
            return cursor;
        };
        log("hooked rawQuery(String,String[])");
    } catch (e) { log("rawQuery hook fail: " + e); }

    try {
        SQLiteDatabase.execSQL.overload("java.lang.String").implementation = function (sql) {
            log("EXECSQL: " + sql);
            return this.execSQL(sql);
        };
        log("hooked execSQL(String)");
    } catch (e) { log("execSQL hook fail: " + e); }
}

function hookSplash() {
    var Splash = Java.use("net.unitepower.zhitong.login.SplashActivity");
    var methods = Splash.class.getDeclaredMethods();
    log("SplashActivity methods:");
    for (var i = 0; i < methods.length; i++) {
        var m = methods[i];
        log("  " + m.getReturnType().getName() + " " + m.getName() + "(" + m.getParameterTypes().map(function (t) { return t.getName(); }).join(",") + ")");
    }
    try {
        Splash.checkLogin.implementation = function () {
            var ret = this.checkLogin();
            log("checkLogin() => " + ret);
            // bypass: force true on boolean
            if (ret === false) { log("BYPASS: checkLogin -> true"); return true; }
            return ret;
        };
        log("hooked checkLogin");
    } catch (e) { log("checkLogin hook fail: " + e); }
}

function hookPrefs() {
    try {
        var SP = Java.use("android.app.SharedPreferencesImpl");
        SP.getString.overload("java.lang.String", "java.lang.String").implementation = function (k, d) {
            var v = this.getString(k, d);
            if (k && (k.toLowerCase().indexOf("token") >= 0 || k.indexOf("cipher") >= 0 || k.indexOf("KEY") >= 0 || k === "deviceId" || k === "uuid")) {
                log("PREF " + k + " => " + v);
            }
            return v;
        };
        log("hooked SharedPreferencesImpl.getString");
    } catch (e) { log("prefs hook fail: " + e); }
}

Java.perform(function () {
    log("=== frida attached, pid=" + Process.id + " ===");
    hookSQLite();
    hookPrefs();
    // SplashActivity is under Bangcle packer; wait for dex decrypt
    waitForClass("net.unitepower.zhitong.login.SplashActivity", function () {
        hookSplash();
    }, 0);
    // also wait for util classes
    waitForClass("net.unitepower.zhitong.util.SPUtils", function () {
        try {
            var SPUtils = Java.use("net.unitepower.zhitong.util.SPUtils");
            log("SPUtils found! methods: " + SPUtils.class.getDeclaredMethods().map(function (m) { return m.getName(); }).join(","));
        } catch (e) { log("SPUtils inspect err " + e); }
    }, 0);
    log("=== hooks installed ===");
});