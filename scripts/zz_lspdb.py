# -*- coding: utf-8 -*-
"""analyze LSPosed-NS modules_config.db"""
import sqlite3, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
db = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\modules_config.db'
con = sqlite3.connect(db)
cur = con.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [r[0] for r in cur.fetchall()]
print('tables:', tables)
for t in tables:
    print('\n=== TABLE', t, '===')
    cur.execute("PRAGMA table_info(%s)" % t)
    cols = [c[1] for c in cur.fetchall()]
    print('cols:', cols)
    cur.execute("SELECT * FROM %s" % t)
    for row in cur.fetchall():
        print(row)
con.close()