import sqlite3, io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
p = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\lspd_16480.db'
con = sqlite3.connect(p)
cur = con.cursor()
cur.execute("SELECT name, sql FROM sqlite_master WHERE type='table'")
for name, sql in cur.fetchall():
    print(f'=== TABLE {name} ===')
    print(sql)
    print()
for t in ['modules', 'scope', 'configs', 'bridges', 'resources', 'deopt']:
    try:
        cur.execute(f'SELECT * FROM {t}')
        rows = cur.fetchall()
        cols = [d[0] for d in cur.description]
        print(f'--- {t} rows={len(rows)} cols={cols}')
        for r in rows[:15]:
            print(r)
    except Exception as e:
        print(f'--- {t}: {e}')
con.close()