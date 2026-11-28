# -*- coding: utf-8 -*-
"""enumerate ALL MuMu instances via MuMuManager info -v (authoritative topology), find machine matching new targets"""
import subprocess, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

def sh(args, t=60):
    r = subprocess.run(args, capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

out = []
log = out.append

MU = r'D:\MuMuPlayer\nx_main\MuMuManager.exe'
# try several typical paths
if not os.path.exists(MU):
    for cand in [r'C:\Program Files\Netease\MuMuPlayer 12\nx_main\MuMuManager.exe',
                 r'D:\Program Files\Netease\MuMuPlayer 12\nx_main\MuMuManager.exe',
                 r'C:\Program Files\Netease\MuMuPlayer\nx_main\MuMuManager.exe']:
        if os.path.exists(cand):
            MU = cand
            break
log('MuMuManager: %s exists=%s' % (MU, os.path.exists(MU)))

# global instance list
log('=== MuMuManager info -v (no index) ===')
r = sh([MU, 'info', '-v'])
log(r[:4000])

# per-index detail
log('=== per-index ===')
for i in range(0, 10):
    rr = sh([MU, 'info', '-v', str(i)])
    if rr.strip():
        log('--- index %d ---' % i)
        log(rr[:1200])

open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\test2_mumu_topo.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('\n'.join(out))