# -*- coding: utf-8 -*-
"""pull zhuanzhuan base.apk, locate LoginActivity launch entry via strings scan"""
import subprocess, sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def p(cmd, t=40):
    r = subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

out = []
log = out.append

# find apk path dynamically
pk = p('pm path com.wuba.zhuanzhuan | sed "s/package://"').strip()
log('apk path: ' + pk)

apk = os.path.join(DL, 'zz_base.apk')
log('=== pulling base.apk ===')
r = subprocess.run([ADB, '-s', D, 'pull', pk, apk], capture_output=True, timeout=300)
log((r.stdout.decode('utf-8','replace') + r.stderr.decode('utf-8','replace')).strip())
if os.path.exists(apk):
    log('local size: %d' % os.path.getsize(apk))

# locate strings tool from build-tools
buildtools = r'D:\androidsdk\Sdk\build-tools'
strings_tool = None
for d in sorted(os.listdir(buildtools), reverse=True):
    cand = os.path.join(buildtools, d, 'strings.exe')
    if os.path.exists(cand):
        strings_tool = cand
        break
log('strings tool: %s' % strings_tool)

if strings_tool and os.path.exists(apk):
    r = subprocess.run([strings_tool, apk], capture_output=True, timeout=600)
    st = r.stdout.decode('utf-8', errors='replace')
    lines = st.splitlines()
    log('total strings: %d' % len(lines))
    hits = [l for l in lines if 'LoginActivity' in l]
    log('=== LoginActivity refs (%d) ===' % len(hits))
    log('\n'.join(hits[:60]) or '(none)')

with open(os.path.join(DL, 'test2_loginapk.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')