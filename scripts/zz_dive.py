# -*- coding: utf-8 -*-
"""deep dive: cl_jm_device row, zhuanzhuan-db, wormhole, utp db file headers"""
import sqlite3, sys, io, os, binascii
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
PD = os.path.join(DL, 'dynharvest')

out = []
log = out.append

log('=== dynharvest files ===')
for f in sorted(os.listdir(PD)):
    p = os.path.join(PD, f)
    if os.path.isfile(p):
        log('%-28s %12d' % (f, os.path.getsize(p)))

def dump(path, name):
    try:
        con = sqlite3.connect(path)
        cur = con.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tabs = [r[0] for r in cur.fetchall() if not r[0].startswith('sqlite_')]
        log('=== %s tables=%s ===' % (name, tabs))
        for t in tabs:
            try:
                cur.execute('SELECT * FROM "%s" LIMIT 20' % t.replace('"','""'))
                rows = cur.fetchall()
                cur.execute('PRAGMA table_info("%s")' % t.replace('"','""'))
                cols = [r[1] for r in cur.fetchall()]
                log('  -- %s cols=%s' % (t, cols))
                for r in rows:
                    rr = []
                    for v in r:
                        if isinstance(v, bytes):
                            rr.append('<B:%s>' % binascii.hexlify(v[:32]).decode())
                        elif isinstance(v, str) and len(v) > 120:
                            rr.append(v[:120] + '...')
                        else:
                            rr.append(str(v)[:120])
                    log('     %s' % repr(rr)[:500])
            except Exception as e:
                log('  -- %s ERR %s' % (t, e))
        con.close()
    except Exception as e:
        log('=== %s ERR %s' % (name, e))

dump(os.path.join(PD, 'zz_cl_jm_database.db'), 'zz_cl_jm_database.db')
dump(os.path.join(PD, 'zz_wormhole.db'), 'zz_wormhole.db')
dump(os.path.join(PD, 'zz_zhuanzhuan-db'), 'zz_zhuanzhuan-db')
dump(os.path.join(PD, 'zz_privacy'), 'zz_privacy')
dump(os.path.join(PD, 'zz_web_local_storage'), 'zz_web_local_storage')
dump(os.path.join(PD, 'zz_10000-imdb'), 'zz_10000-imdb')
dump(os.path.join(PD, 'zz_elp_msg.db'), 'zz_elp_msg.db')

log('=== utp db file headers (encryption sample) ===')
for f in ['utp_cg.db', 'utp_zx.db', 'utp_sensorsdata', 'utp_cl_jm_database.db', 'utp_bugly_db_']:
    p = os.path.join(PD, f)
    if os.path.isfile(p):
        h = open(p, 'rb').read(48)
        log('%-22s hex=%s' % (f, binascii.hexlify(h[:32]).decode()))
        log('%-22s asc=%r' % (f, h[:32]))

with open(os.path.join(DL, 'test5_dive.txt'), 'w', encoding='utf-8') as fp:
    fp.write('\n'.join(out))
print('WROTE')