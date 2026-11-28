# -*- coding: utf-8 -*-
"""analyze LSPosed-NS modules_config.db -> write to local file"""
import sqlite3, io, sys
out = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\lspdb_dump.txt'
db = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\modules_config.db'
con = sqlite3.connect(db)
cur = con.cursor()
lines = []
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [r[0] for r in cur.fetchall()]
lines.append('tables: %s' % tables)
for t in tables:
    lines.append('\n=== TABLE %s ===' % t)
    cur.execute("PRAGMA table_info(%s)" % t)
    cols = [c[1] for c in cur.fetchall()]
    lines.append('cols: %s' % cols)
    cur.execute("SELECT * FROM %s" % t)
    for row in cur.fetchall():
        lines.append(repr(row))
con.close()
with open(out, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))
print('written', out, 'lines', len(lines))