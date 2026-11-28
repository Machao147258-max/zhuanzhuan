# -*- coding: utf-8 -*-
"""analyze dex10_dump.txt: LoginActivity class def + login page static entries + jumpToLogin targets"""
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
dump = os.path.join(DL, 'dex10_dump.txt')

out = []
log = out.append

lines = open(dump, encoding='utf-8', errors='replace').read().splitlines()
log('total lines: %d' % len(lines))

# 1) find all Class descriptor lines mentioning LoginActivity / login/page
for i, l in enumerate(lines):
    if 'Class descriptor' in l and ('login/page' in l or 'LoginActivity' in l):
        log('CD %d: %s' % (i, l.strip()))

# 2) find all method entries referencing 'login/page/LoginActivity' (startActivity targets)
log('=== refs to LoginActivity class ===')
for i, l in enumerate(lines):
    if 'login/page/LoginActivity' in l and ('invoke' in l or 'new-instance' in l or 'const-class' in l or 'type@' in l):
        log('%d: %s' % (i, l.strip()[:240]))

# 3) LoginHelper full class header - print all methods of LoginHelper
log('=== LoginHelper methods ===')
in_helper = False
started = False
for i, l in enumerate(lines):
    if 'Class descriptor' in l and 'Lcom/wuba/zhuanzhuan/utils/LoginHelper;' in l:
        in_helper = True
        started = True
        log('%d: %s' % (i, l.strip()))
        continue
    if started and in_helper:
        # stop at next class descriptor (not inner)
        if 'Class descriptor' in l and 'LoginHelper;' not in l:
            in_helper = False
            break
        if '[' in l and '|[' in l:
            log('%d: %s' % (i, l.strip()[:240]))

with open(os.path.join(DL, 'test2_logclass.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')