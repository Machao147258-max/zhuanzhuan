import sqlite3, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
p = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\lspd_16480.db'
con = sqlite3.connect(p)
cur = con.cursor()
cur.execute("SELECT mid, module_pkg_name, enabled FROM modules")
print('modules:', cur.fetchall())
cur.execute("SELECT mid, app_pkg_name, user_id FROM scope")
print('scope before:', cur.fetchall())
try:
    cur.execute("INSERT OR IGNORE INTO scope (mid, app_pkg_name, user_id) VALUES (?,?,?)", (24, 'com.wuba.zhuanzhuan', 0))
    con.commit()
    print('insert ok')
except Exception as e:
    print('insert err:', e)
cur.execute("SELECT mid, app_pkg_name, user_id FROM scope")
print('scope after:', cur.fetchall())
con.close()