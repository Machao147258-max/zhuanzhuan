// zz_agent_cjs.js - zhuanzhuan dynamic analysis (attach mode, CJS, global Java)
var T = "[ZZ]";
function log(m) { console.log(T + " " + m); }

function hookSQLite() {
  try {
    var DB = Java.use("android.database.sqlite.SQLiteDatabase");
    DB.rawQuery.overload("java.lang.String", "[Ljava.lang.String;").implementation = function (sql, args) {
      var c = this.rawQuery(sql, args);
      try {
        var cols = c.getColumnNames(), n = cols.length;
        var rows = [], cnt = 0, L = 120;
        while (c.moveToNext() && cnt < L) {
          var r = [];
          for (var i = 0; i < n; i++) {
            var v = "";
            try { v = c.getString(i); } catch (e2) { v = "<bin>"; }
            if (v && v.length > 120) v = v.substring(0, 120) + "...";
            r.push(cols[i] + "=" + v);
          }
          rows.push(r.join(" || ")); cnt++;
        }
        c.moveToPosition(-1);
        log("RAWQ[" + (sql || "").replace(/\s+/g, " ").substring(0, 160) + "] rows=" + cnt + (rows.length ? "\n  " + rows.join("\n  ") : ""));
      } catch (e) { log("RAWQ-ERR " + e); }
      return c;
    };
    log("hooked rawQuery");
    var es = Java.use("android.database.sqlite.SQLiteDatabase").execSQL.overload("java.lang.String");
    es.implementation = function (sql) { log("EXEC: " + sql); return es.call(this, sql); };
    log("hooked execSQL");
  } catch (e) { log("sqlite hook fail " + e); }
}

function hookNetwork() {
  try {
    var RB = Java.use("okhttp3.Request$Builder");
    RB.build.implementation = function () {
      var req = this.build();
      try {
        var u = req.url().toString();
        if (u.indexOf("zhuanzhuan") >= 0 || u.indexOf("zhuancdn") >= 0 || u.indexOf("a5b") >= 0 || u.indexOf("58") >= 0 || u.indexOf("api") >= 0 || u.indexOf("job") >= 0 || u.indexOf("wuba") >= 0) {
          var hdrs = req.headers().toString().replace(/\n/g, " | ").substring(0, 380);
          log("HTTP " + req.method() + " " + u.substring(0, 180) + "\n  HDR " + hdrs);
        }
      } catch (e) { }
      return req;
    };
    log("hooked okhttp3.Request$Builder.build");
  } catch (e) { log("okhttp hook fail " + e); }
}

function hookClJm() {
  try {
    Java.enumerateLoadedClasses({
      onMatch: function (cn) {
        if (cn.indexOf("cl_jm") >= 0 || cn.indexOf("ClJm") >= 0 || cn.indexOf("SecuritySDK") >= 0 || cn.indexOf("info.security") >= 0 || cn.indexOf("zhuanzhuan.information") >= 0) {
          log("CLS " + cn);
        }
      },
      onComplete: function () { log("cl_jm enum done"); }
    });
  } catch (e) { log("cljm enum fail " + e); }
}

function listLoginMethods() {
  var targets = ["com.zhuanzhuan.login.page.LoginActivity", "com.zhuanzhuan.login.LoginApi", "com.zhuanzhuan.login.LoginHelper", "com.wuba.zhuanzhuan.login.LoginApi"];
  targets.forEach(function (cn) {
    try {
      var C = Java.use(cn);
      C.class.getDeclaredMethods().forEach(function (m) {
        var n = m.getName();
        if (/login|Login|token|Token|auth|Auth|sign|Sign|device|Device|uuid|UUID/i.test(n)) {
          log("M " + cn.split(".").pop() + " " + m.getReturnType().getName() + " " + n + "(" + m.getParameterTypes().map(function (t) { return t.getName(); }).join(",") + ")");
        }
      });
    } catch (e) { }
  });
  log("login method list done");
}

Java.perform(function () {
  log("=== attached pid=" + Process.id + " uptime=" + Process.getCurrentTime() + " ===");
  hookSQLite();
  hookNetwork();
  hookClJm();
  listLoginMethods();
  log("=== agent ready ===");
});