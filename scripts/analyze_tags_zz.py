import re, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
p = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\captured_zz_1908.txt'
l = open(p, encoding='utf-8', errors='replace').read()
# find NetCap tags present
tags = set(re.findall(r'\[NetCap\]\[\w[\w-]*\]', l))
print('all NetCap tags:', tags)
# find RESP lines
resp_lines = [m.start() for m in re.finditer(r'\[NetCap\]\[RESP', l)]
print('RESP line count:', len(resp_lines))
for i in resp_lines[:5]:
    print('---')
    print(l[i:i+400])
# sample CHAIN-FINAL line
cf = [m.start() for m in re.finditer(r'\[NetCap\]\[CHAIN-FINAL\]', l)]
print('CHAIN-FINAL count:', len(cf))
if cf:
    print('--- CHAIN-FINAL sample ---')
    print(l[cf[0]:cf[0]+300])