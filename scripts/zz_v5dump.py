# -*- coding: utf-8 -*-
"""dump summary of utp_v5_parsed.json"""
import io, sys, os, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
d = json.load(open(os.path.join(DL, 'utp_v5_parsed.json'), encoding='utf-8'))
print('=== strings (%d) ===' % len(d.get('strings', {})))
for k, v in list(d.get('strings', {}).items())[:60]:
    print('  %s = %s' % (k, v))
print()
print('=== sqls (%d) ===' % len(d.get('sqls', [])))
for s in d.get('sqls', [])[:60]:
    print('  SQL: %s' % s)
print()
print('=== dbs (%d) ===' % len(d.get('dbs', [])))
for x in d.get('dbs', [])[:30]:
    print('  DB: %s' % x)