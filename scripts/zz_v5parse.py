# -*- coding: utf-8 -*-
"""parse utp_captured_v5.txt: extract getString key=value, getStringSet, SQL statements, db paths"""
import io, sys, os, re, json, base64
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

data = open(os.path.join(DL, 'utp_captured_v5.txt'), encoding='utf-8', errors='replace').read()
lines = data.splitlines()

strings = {}
sqls = []
dbs = []
stacks = []
cur = None
for i, ln in enumerate(lines):
    # getString lines: typical "[ts] key=value" or with args
    m = re.match(r'.*?(?:getString|String).*?[ ]([^ ="{]{2,64})=(.*)$', ln)
    # parse "=== SharedPreferencesImpl.getString === key=value" style
    if 'getString' in ln and '===' in ln and 'Stack' not in ln:
        cur = 'str'
        continue
    if 'getStringSet' in ln and '===' in ln:
        cur = 'set'
        continue
    if 'rawQuery' in ln and '===' in ln:
        cur = 'sql'
        continue
    if 'execSQL' in ln and '===' in ln:
        cur = 'sql'
        continue
    if 'getReadableDatabase' in ln and '===' in ln:
        cur = 'db'
        continue
    if 'getWritableDatabase' in ln and '===' in ln:
        cur = 'db'
        continue
    if ln.startswith('[') and ('===' in ln):
        cur = None
        continue
    if cur == 'str':
        # format: key=value or key = value
        mm = re.match(r'^([^= ]{1,80})[ ]*=[ ]*(.*)$', ln.strip())
        if mm and 'GenericHook' not in ln and 'Stack' not in ln:
            strings[mm.group(1).strip()] = mm.group(2).strip()[:400]
    elif cur == 'set':
        if ln.strip() and 'GenericHook' not in ln and 'Stack' not in ln and '===' not in ln:
            strings['SET:' + ln.strip()[:60]] = ln.strip()[:400]
    elif cur == 'sql':
        if ln.strip() and '(' not in ln[:5] and 'GenericHook' not in ln and 'Stack' not in ln and '===' not in ln and 'Vector' not in ln and not ln.strip().startswith('['):
            sqls.append(ln.strip()[:300])
    elif cur == 'db':
        if '/' in ln and 'GenericHook' not in ln and 'Stack' not in ln and '===' not in ln:
            dbs.append(ln.strip()[:200])
    if '--- Stack:' in ln:
        stacks.append(ln.strip())

print('=== unique getString keys (%d) ===' % len(strings))
for k, v in sorted(strings.items()):
    print('  %s = %s' % (k, v))
print()
print('=== SQLs (%d) ===' % len(sqls))
for s in sqls[:80]:
    print('  SQL: %s' % s)
print()
print('=== DB paths (%d) ===' % len(dbs))
for d in dbs[:40]:
    print('  DB: %s' % d)
print()
print('=== stacks sample ===')
for s in stacks[:20]:
    print('  %s' % s)

# save json
json.dump({'strings': strings, 'sqls': sqls, 'dbs': dbs}, open(os.path.join(DL, 'utp_v5_parsed.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('SAVED')