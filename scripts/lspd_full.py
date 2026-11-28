import subprocess, sqlite3, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
DEV = '127.0.0.1:16480'
p = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\lspd_full.db'
subprocess.run([ADB, '-s', DEV, 'pull', '/data/adb/lspd/config/modules_config.db', p], capture_output=True)
con = sqlite3.connect(p)
cur = con.cursor()
cur.execute("SELECT name, sql FROM sqlite_master WHERE type='table'")
for name, sql in cur.fetchall():
    print(f'=== {name} ===')
    print(sql)
    cur.execute(f'SELECT * FROM {name}')
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    print('cols:', cols)
    for r in rows[:20]:
        print(r)
    print()
con.close()