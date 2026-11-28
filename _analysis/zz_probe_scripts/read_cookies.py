# -*- coding: utf-8 -*-
"""读取 cookies 表 value 列明文。"""
import sys, os, sqlite3
sys.stdout.reconfigure(encoding='utf-8')
local = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6\zz_cookies.db'
con = sqlite3.connect(local)
cur = con.cursor()
cur.execute('PRAGMA table_info(cookies)')
cols = [c[1] for c in cur.fetchall()]
print('cols:', cols)
# 尝试多种列名
val_col = 'value' if 'value' in cols else 'encrypted_value'
cur.execute(f'SELECT host_key, name, {val_col}, path, expires_utc FROM cookies')
for row in cur.fetchall():
    host, name, val, path, exp = row
    if val is None:
        val = b''
    if isinstance(val, bytes):
        try:
            v = val.decode('utf-8', 'replace')
        except Exception:
            v = repr(val)
    else:
        v = str(val)
    print(f'{name:28s} | {host} | {v[:100]} | path={path} exp={exp}')
con.close()