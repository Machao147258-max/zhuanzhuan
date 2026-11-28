# -*- coding: utf-8 -*-
"""search local files for RegisterLoginPresenter / onProcess402 class decl"""
import os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
D = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

hits = {}
for root, dirs, files in os.walk(D):
    for f in files:
        p = os.path.join(root, f)
        try:
            sz = os.path.getsize(p)
        except OSError:
            continue
        if sz > 15_000_000:
            continue
        if not any(f.endswith(e) for e in ('.txt', '.log', '.smali', '.java', '.json', '.md')):
            continue
        try:
            with open(p, 'r', encoding='utf-8', errors='replace') as fh:
                data = fh.read()
        except Exception:
            continue
        for key in ('RegisterLoginPresenter$1', 'onProcess402', 'RegisterLoginPresenter'):
            if key in data:
                hits.setdefault(p, set()).add(key)
for p, ks in hits.items():
    print('=== %s ===' % p)
    print('  keys: %s' % ', '.join(sorted(ks)))
    # print a few context lines around the first occurrence
    try:
        with open(p, 'r', encoding='utf-8', errors='replace') as fh:
            lines = fh.read().splitlines()
        for i, ln in enumerate(lines):
            if 'onProcess402' in ln or 'RegisterLoginPresenter$1' in ln:
                for j in range(max(0, i-3), min(len(lines), i+6)):
                    print('  %d: %s' % (j+1, lines[j][:200]))
                print('  ---')
    except Exception as e:
        print('  err', e)