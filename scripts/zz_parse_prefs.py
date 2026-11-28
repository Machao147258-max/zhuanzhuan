# -*- coding: utf-8 -*-
"""parse utp_captured_v3.txt: extract all SharedPreferencesImpl.getString key->value pairs"""
import re, io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
p = os.path.join(DL, 'utp_captured_v3.txt')
data = open(p, encoding='utf-8', errors='replace').read()

out = []
log = out.append

# entries: === android.app.SharedPreferencesImpl.getString === | args: [key, def]
entries = re.findall(r'getString === \| args: \[([^\]]*)\](?:\r?\n.*?)?(?:Result: ([\s\S]*?))?(?=\r?\n\[|\r?\n=== |\Z)', data)
# simpler: split on 'getString === | args:' markers with following lines until next marker
parts = data.split('=== android.app.SharedPreferencesImpl.getString === | args:')[1:]
seen = {}
order = []
for part in parts:
    args = part.split('\n', 1)[0].strip().strip('[]')
    mres = re.search(r'Result: ([\s\S]*?)(?=\n\[20|\n=== |\Z)', part)
    res = mres.group(1).strip() if mres else '(no result captured)'
    key = args.split(',')[0].strip()
    if key not in seen:
        seen[key] = 0
        order.append(key)
    seen[key] += 1
    line = 'key=%s | val=%s' % (key, res[:200])
    if line not in log.__self__ if hasattr(log,'__self__') else False:
        pass

log('TOTAL getString calls: %d, unique keys: %d' % (len(parts), len(order)))
log('')
for k in order:
    log('  [%dx] %s' % (seen[k], k))

# print first occurrence value per key
log('')
log('=== first value per key ===')
for k in order:
    for part in parts:
        args = part.split('\n', 1)[0].strip().strip('[]')
        if args.startswith(k + ','):
            mres = re.search(r'Result: ([\s\S]*?)(?=\n\[20|\n=== |\Z)', part)
            res = mres.group(1).strip() if mres else '(none)'
            log('  %s = %s' % (k, res[:160]))
            break

# sensitive filter
log('')
log('=== sensitive keys (token/jm/ssoconfig/pwd/secret/authority/ab_info) ===')
for k in order:
    if re.search(r'(token|jm_[a-z0-9]|ssoconfig|pwd|pass|secret|authority|ab_info|device|uuid|imei|mac|phone|user)', k, re.I):
        for part in parts:
            args = part.split('\n', 1)[0].strip().strip('[]')
            if args.startswith(k + ','):
                mres = re.search(r'Result: ([\s\S]*?)(?=\n\[20|\n=== |\Z)', part)
                res = mres.group(1).strip() if mres else '(none)'
                log('  %s = %s' % (k, res[:300]))
                break

with open(os.path.join(DL, 'test20_prefs_plain.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')