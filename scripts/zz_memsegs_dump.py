# -*- coding: utf-8 -*-
"""dump specific mem segments (conceal/cipher) to files on device, pull, offline analyze"""
import subprocess, sys, io, os, re, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
PID = '3724'

def adb(cmd, t=180):
    return subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t).stdout.decode('utf-8', errors='replace')

out = []
log = out.append

# segments from previous run: conceal 400020740000-400020776000, 400020786000-400020792000; cipher 400020933000-400020936000
segs = [
    (0x400020740000, 0x400020776000, 'conceal_a'),
    (0x400020786000, 0x400020792000, 'conceal_b'),
    (0x400020933000, 0x400020936000, 'cipher'),
]

os.makedirs(os.path.join(DL, 'memsegs'), exist_ok=True)
for s, e, name in segs:
    sz = e - s
    devpath = '/data/local/tmp/mem_%s.bin' % name
    # dd with bs=1024, skip = s//1024, count = sz//1024
    cmd = 'dd if=/proc/%s/mem bs=1024 skip=%d count=%d of=%s 2>/dev/null; ls -la %s' % (PID, s//1024, sz//1024+1, devpath, devpath)
    log('=== %s (%d KB) ===' % (name, sz//1024))
    log(adb(cmd, t=120)[:300])
    # pull
    r = subprocess.run([ADB, '-s', D, 'pull', devpath, os.path.join(DL, 'memsegs', name + '.bin')], capture_output=True, timeout=120)
    log('pull rc=%d' % r.returncode)
    lp = os.path.join(DL, 'memsegs', name + '.bin')
    if os.path.exists(lp):
        data = open(lp, 'rb').read()
        log('  local size: %d' % len(data))
        # scan for printable strings w/ key-ish patterns
        strings_found = []
        for m in re.finditer(rb'[\x20-\x7e]{6,}', data):
            s_ = m.group(0)
            if re.search(rb'(key|Key|iv|Iv|secret|pass|cipher|sql|PRAGMA|%s|KNQd|T7zI|conceal|salt|seed|@)', s_):
                strings_found.append(s_.decode('ascii','replace')[:120])
        for sf in strings_found[:40]:
            log('  STR: %s' % sf)
        log('  total key-ish strings: %d' % len(strings_found))

with open(os.path.join(DL, 'test29_memsegs.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')