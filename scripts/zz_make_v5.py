# -*- coding: utf-8 -*-
"""Build v5 config: zhuanzhuan keeps sign_bypass + login block, adds SignUtil.getSign(Map),
SharedPreferencesImpl.getString, SQLiteDatabase rawQuery/execSQL (object-param only)."""
import io, sys, os, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"

cfg = {
  "version": 1,
  "global": {"log_to_logcat": True, "log_to_file": True, "log_dir": "/data/local/tmp/lsp_universal/logs"},
  "targets": {
    "com.wuba.zhuanzhuan": {
      "enabled": True,
      "hooks": [
        {"type": "generic", "className": "android.app.Dialog", "methodName": "show", "params": [], "action": "mock"},
        {"type": "generic", "className": "android.app.Activity", "methodName": "startActivity", "params": ["android.content.Intent"], "action": "mock_intent", "fields": ["LoginActivity"]},
        {"type": "generic", "className": "android.content.ContextWrapper", "methodName": "startActivity", "params": ["android.content.Intent"], "action": "mock_intent", "fields": ["LoginActivity"]},
        {"type": "generic", "className": "com.zhuanzhuan.module.webview.abilityhelper.WebViewLoginHelper", "methodName": "jumpToLoginActivity", "params": ["java.lang.String"], "action": "mock"},
        {"type": "generic", "className": "com.zhuanzhuan.login.page.LoginActivity", "methodName": "onCreate", "params": ["android.os.Bundle"], "action": "log"},
        {"type": "generic", "className": "com.zhuanzhuan.login.page.LoginActivity", "methodName": "onResume", "params": [], "action": "log"},
        {"type": "generic", "className": "android.content.pm.Signature", "methodName": "toByteArray", "params": [], "action": "sign_bypass"},
        {"type": "generic", "className": "com.zhuanzhuan.locallog.ZLogKeyChain", "methodName": "getCipherKey", "params": [], "action": "mock"},
        {"type": "generic", "className": "com.zhuanzhuan.locallog.ZLogKeyChain", "methodName": "getMacKey", "params": [], "action": "mock"},
        {"type": "generic", "className": "com.zhuanzhuan.locallog.ZLogConceal", "methodName": "c", "params": [], "action": "mock"},
        {"type": "generic", "className": "com.zhuanzhuan.locallog.SystemNativeCryptoLibrary", "methodName": "a", "params": [], "action": "sign_bypass"},
        # NEW: sign input/output capture
        {"type": "generic", "className": "com.zhuanzhuan.sign.SignUtil", "methodName": "getSign", "params": ["java.util.Map"], "action": "log"},
        # NEW: prefs plaintext
        {"type": "generic", "className": "android.app.SharedPreferencesImpl", "methodName": "getString", "params": ["java.lang.String", "java.lang.String"], "action": "log"},
        # NEW: sql
        {"type": "generic", "className": "android.database.sqlite.SQLiteDatabase", "methodName": "rawQuery", "params": ["java.lang.String", "[Ljava.lang.String;"], "action": "log"},
        {"type": "generic", "className": "android.database.sqlite.SQLiteDatabase", "methodName": "execSQL", "params": ["java.lang.String"], "action": "log"}
      ]
    }
  }
}
out = os.path.join(W, "zz_cfg_v5_zz.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(cfg, f, ensure_ascii=False, separators=(",", ":"))
print("written", out, os.path.getsize(out), "bytes")
# verify no BOM
b = open(out, "rb").read(3)
print("BOM?", b == b"\xef\xbb\xbf", "head:", b)