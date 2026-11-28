# -*- coding: utf-8 -*-
"""decode user_ids base64; try decrypting utp prefs file with candidate keys + fixed 16B header"""
import base64, io, sys, os, glob, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
out = []
log = out.append

# 1. user_ids b64 decode
b64 = 'eyIkaWRlbnRpdHlfYW5vbnltb3VzX2lkIjoiMWVjYjE0N2I4Y2YwYTVlMyIsIiRpZGVudGl0eV9hbmRyb2lkX2lkIjoiMWVjYjE0N2I4Y2YwYTVlMyJ9'
try:
    log('user_ids decoded: %s' % base64.b64decode(b64).decode('utf-8', 'replace'))
except Exception as e:
    log('user_ids err: %s' % e)

# 2. find utp prefs locally
prefs = glob.glob(os.path.join(DL, 'dynharvest', '*unitepower*prefs*')) or glob.glob(os.path.join(DL, 'dynharvest', '**/*.xml'), recursive=True)
hit = [p for p in glob.glob(os.path.join(DL, 'dynharvest', '**'), recursive=True) if 'pref' in p.lower() and ('zhitong' in p.lower() or 'unitepower' in p.lower())]
log('utp prefs candidates: %s' % [os.path.basename(x) for x in hit])
# also any xml in dynharvest
xmls = [p for p in glob.glob(os.path.join(DL, 'dynharvest', '**', '*'), recursive=True) if p.lower().endswith('.xml')]
log('all xmls in dynharvest: %s' % [os.path.basename(x) for x in xmls])

with open(os.path.join(DL, 'test21_dec.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')