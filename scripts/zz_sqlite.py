# -*- coding: utf-8 -*-
"""analyze all pulled sqlite dbs: list tables, row counts, sample key tables"""
import sqlite3, sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
PD = os.path.join(DL, 'dynharvest')

out = []
log = out.append
SENS = re.compile(r'(token|pass|pwd|key|secret|uid|cookie|session|phone|mobile|imei|account|auth|sign|iv|salt|device)', re.I)

def db_analyze(path, name):
    try:
        con = sqlite3.connect(path)
        cur = con.cursor()
        cur.execute("SELECT name, type FROM sqlite_master WHERE type IN ('table','view') ORDER BY name")
        tabs = cur.fetchall()
        log('=== %s (%d B, %d tables) ===' % (name, os.path.getsize(path), len(tabs)))
        tot = 0
        for t, tp in tabs:
            if tp == 'view' or t.startswith('sqlite_'):
                continue
            try:
                cur.execute('SELECT COUNT(*) FROM "%s"' % t.replace('"','""'))
                cnt = cur.fetchone()[0]
                tot += cnt
            except Exception:
                cnt = -1
            # column names
            try:
                cur.execute('PRAGMA table_info("%s")' % t.replace('"','""'))
                cols = [r[1] for r in cur.fetchall()]
                hit = [c for c in cols if SENS.search(c)]
                colstr = ','.join(cols[:14]) + ('...' if len(cols)>14 else '')
                log('  %-38s rows=%-7d cols=%s%s' % (t[:38], cnt, colstr[:150], '  <<SENS:' + ','.join(hit) if hit else ''))
            except Exception as e:
                log('  %-38s rows=%d colerr=%s' % (t[:38], cnt, e))
        log('  TOTAL rows=%d' % tot)
        con.close()
    except Exception as e:
        log('=== %s ERROR %s ===' % (name, e))

for f in sorted(os.listdir(PD)):
    p = os.path.join(PD, f)
    if not os.path.isfile(p) or not f.endswith('.db'):
        continue
    if '-journal' in f:
        continue
    db_analyze(p, f)

with open(os.path.join(DL, 'test4_sqlite.txt'), 'w', encoding='utf-8') as fp:
    fp.write('\n'.join(out))
print('WROTE')