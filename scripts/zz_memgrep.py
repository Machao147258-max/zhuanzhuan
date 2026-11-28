# -*- coding: utf-8 -*-
"""dump /proc/3724/mem for heap + lib segments; search for 'SQLite format 3' magic, PRAGMA key, sqlite3_key strings
Also dump libcipherdb rw seg + libconceal rw seg raw for key analysis"""
import subprocess, sys, io, os, re, time, json, struct
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
PID = '3724'

def adb(cmd, t=180):
    return subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t).stdout.decode('utf-8', errors='replace')

out = []
log = out.append

# read maps file saved
maps = open(os.path.join(DL, 'maps_%s.txt' % PID), encoding='utf-8', errors='replace').read()

# build seg list: heap/anon rw (size<64MB), libcipherdb rw, libconceal rw
segs = []
for line in maps.splitlines():
    m = re.match(r'^([0-9a-f]+)-([0-9a-f]+)\s+(\S+)', line)
    if not m: continue
    start = int(m.group(1), 16); end = int(m.group(2), 16); perm = m.group(3)
    rest = line[len(m.group(0)):]
    is_heap = '[heap]' in rest
    is_anon = rest.strip() == ''
    is_cipher = 'libcipherdb.so' in rest and 'rw' in perm
    is_conceal = 'libconceal.so' in rest and 'rw' in perm
    if is_heap or (is_anon and 'rw' in perm and (end-start) < 33554432) or is_cipher or is_conceal:
        segs.append((start, end, 'heap' if is_heap else ('cipher' if is_cipher else ('conceal' if is_conceal else 'anon'))))

log('dump segs: %d' % len(segs))
for s in segs:
    log('  %012x-%012x %s (%d KB)' % (s[0], s[1], s[2], (s[1]-s[0])//1024))

# remote script: dd each seg, pipe through grep for magic & key strings
remote_script = r'''
PID=3724
rm -f /data/local/tmp/memgrep.txt /data/local/tmp/mem.bin
for seg in %s; do
  OLDIFS=$IFS; IFS='-' read S E <<< "$seg"; IFS=$OLDIFS
  # skip if E<=S
  if [ "$E" -le "$S" ]; then continue; fi
  SZ=$(( E - S ))
  # grep via dd|strings|grep
  dd if=/proc/$PID/mem bs=4096 skip=$(( S / 4096 )) count=$(( SZ / 4096 + 1 )) 2>/dev/null | \
    grep -a -o -E 'SQLite format 3|PRAGMA key|sqlite3_key|SQLCipher|key=[^ ]{4,64}|passphrase|password =[^ ]{4,64}' >> /data/local/tmp/memgrep.txt
done
sort -u /data/local/tmp/memgrep.txt > /data/local/tmp/memgrep_uniq.txt 2>&1
wc -l /data/local/tmp/memgrep_uniq.txt
'''
segstr = ' '.join('%x-%x' % (s[0], s[1]) for s in segs)
open(os.path.join(DL, 'memgrep_remote.sh'), 'w').write(remote_script % segstr)
# push script
r = subprocess.run([ADB, '-s', D, 'push', os.path.join(DL, 'memgrep_remote.sh'), '/data/local/tmp/memgrep.sh'], capture_output=True, timeout=60)
log('push rc=%d' % r.returncode)
log('run: ' + adb('sh /data/local/tmp/memgrep.sh 2>&1', t=600)[:500])
log('=== unique hits ===')
log(adb('cat /data/local/tmp/memgrep_uniq.txt 2>&1')[:3000])

with open(os.path.join(DL, 'test28_memgrep.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')