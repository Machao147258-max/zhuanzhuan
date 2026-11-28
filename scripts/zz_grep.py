# -*- coding: utf-8 -*-
"""static: so inventory + smali key grep + utp decode progress"""
import subprocess, sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
ZD = os.path.join(DL, 'apks', 'zz_decode')
UD = os.path.join(DL, 'apks', 'utp_decode')

out = []
log = out.append

# 1. so inventory
lib = os.path.join(ZD, 'lib')
log('=== zz lib arch inventory ===')
so_total = 0
if os.path.isdir(lib):
    for arch in sorted(os.listdir(lib)):
        ap = os.path.join(lib, arch)
        if not os.path.isdir(ap):
            continue
        sos = [f for f in os.listdir(ap) if f.endswith('.so')]
        so_total += len(sos)
        log('%-14s %d .so' % (arch, len(sos)))
        # top biggest so
        big = sorted([(os.path.getsize(os.path.join(ap,f)), f) for f in sos], reverse=True)[:20]
        for sz, f in big:
            log('    %10d  %s' % (sz, f))
log('TOTAL so=%d' % so_total)

# 2. smali grep for cl_jm / gdapi
log('=== grep gdapi.a5b.cc ===')
gr = subprocess.run(['grep', '-rl', 'gdapi', ZD], capture_output=True, timeout=300)
hits = gr.stdout.decode('utf-8', 'replace').splitlines()
log('files=%d' % len(hits))
for h in hits[:15]:
    log('  ' + h.replace(ZD + os.sep, ''))

log('=== grep cl_jm_file key names ===')
for pat in ['cl_jm_c9', 'cl_jm_b1', 'getCipherKey', 'ZLogKeyChain']:
    gr = subprocess.run(['grep', '-rl', pat, ZD], capture_output=True, timeout=300)
    hits = gr.stdout.decode('utf-8', 'replace').splitlines()
    log('  %-14s files=%d %s' % (pat, len(hits), [h.replace(ZD+os.sep,'') for h in hits[:5]]))

# 3. grep SecretKeySpec usage (AES init)
log('=== SecretKeySpec / AES refs (sample) ===')
gr = subprocess.run(['grep', '-rl', 'SecretKeySpec', ZD], capture_output=True, timeout=300)
hits = gr.stdout.decode('utf-8', 'replace').splitlines()
log('SecretKeySpec files=%d' % len(hits))
for h in hits[:15]:
    log('  ' + h.replace(ZD + os.sep, ''))

# 4. utp decode progress
log('=== utp apktool progress ===')
lg = os.path.join(DL, 'apks', 'utp_apktool.log')
if os.path.exists(lg):
    log(open(lg, encoding='utf-8', errors='replace').read()[-800:])
else:
    log('no log yet')
r = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq java.exe'], capture_output=True, timeout=30)
log(r.stdout.decode('gbk', 'replace')[:500])

with open(os.path.join(DL, 'test6_static.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')