import re, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
p = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\captured_zz_feed.txt'
l = open(p, encoding='utf-8', errors='replace').read()
# all RESP-BODY markers with first 120 chars
inds = [m.start() for m in re.finditer(r'\[NetCap\]\[RESP-BODY\]', l)]
print('total RESP-BODY:', len(inds))
for i in inds:
    seg = l[i:i+220]
    print('---', seg[:200].replace('\n', '\\n'))
# does any RESP-BODY contain goods list?
for i in inds:
    seg = l[i:i+3000]
    if 'goods' in seg or 'product' in seg or 'item' in seg or 'simplepost' in seg:
        print('\n=== GOODS-LIKE BODY ===')
        print(seg[:1500])
        break