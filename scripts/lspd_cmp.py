import sqlite3, io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
base = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
for f in ['lspd_16480.db', 'lspd_full.db', 'lspd_now.db']:
    p = os.path.join(base, f)
    if not os.path.exists(p):
        print(f'[missing] {f}')
        continue
    print(f'===== {f} =====')
    con = sqlite3.connect(p)
    cur = con.cursor()
    cur.execute("SELECT name, sql FROM sqlite_master WHERE type='table'")
    for name, sql in cur.fetchall():
        print(f'== table {name} ==')
        print(sql)
        cur.execute(f'SELECT * FROM {name}')
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
        print('cols:', cols)
        for r in rows:
            print(r)
    con.close()
    print()