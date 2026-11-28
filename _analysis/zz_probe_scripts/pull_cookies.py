# -*- coding: utf-8 -*-
"""pull WebView Cookies 数据库并解析 id58。"""
import subprocess, sys, os, sqlite3, shutil
sys.stdout.reconfigure(encoding='utf-8')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
WORK = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6'

def adb(*a):
    r = subprocess.run([ADB, '-s', '127.0.0.1:7555'] + list(a), capture_output=True, timeout=90)
    return r.stdout.decode('utf-8', 'replace')

# 复制到 /sdcard 再 pull（root 权限 pull）
print(adb('shell', 'su', '-c', 'cp /data/data/com.wuba.zhuanzhuan/app_webview/Default/Cookies /sdcard/zz_cookies.db && chmod 644 /sdcard/zz_cookies.db'))
local = os.path.join(WORK, 'zz_cookies.db')
if os.path.exists(local):
    os.remove(local)
print(adb('pull', '/sdcard/zz_cookies.db', local))

if os.path.exists(local):
    # Chromium 加密 cookie？Android WebView 默认通常未加密(旧版)或已加密(新版 AEAD)
    con = sqlite3.connect(local)
    cur = con.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
    print('tables:', [r[0] for r in cur.fetchall()])
    try:
        cur.execute('SELECT host_key, name, length(value), hex(encrypted_value) FROM cookies')
        for row in cur.fetchall():
            print('COOKIE:', row[0], row[1], 'len', row[2], 'enc_hex_head', str(row[3])[:80])
    except Exception as e:
        print('err table columns:', e)
        cur.execute('PRAGMA table_info(cookies)')
        for c in cur.fetchall():
            print('col:', c)
    con.close()
print('pull done')