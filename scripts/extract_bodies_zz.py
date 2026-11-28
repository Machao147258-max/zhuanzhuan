import re, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
p = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\captured_zz_1908.txt'
l = open(p, encoding='utf-8', errors='replace').read()
# every RESP-BODY marker followed by content until next marker or blank-line group
segs = re.findall(r'\[NetCap\]\[RESP-BODY\]\s*(.*?)(?=\[NetCap\]\[|\Z)', l, re.S)
print('RESP-BODY segments:', len(segs))
maxseg = max(segs, key=len)
print('max seg len:', len(maxseg))
print('--- biggest body (600 chars) ---')
print(maxseg[:600])
# count JSON bodies with respData or data
j = sum(1 for s in segs if '{' in s)
print('json-like:', j)
# simplepost specifics
for s in segs:
    if 'simplepost' not in s and len(s) < 300 and ('privacyPolicy' in s or 'respCode' in s or 'respData' in s):
        print('--- short body ---')
        print(s[:200])
        print()