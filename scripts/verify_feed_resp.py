import re, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
p = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\captured_zz_feed.txt'
l = open(p, encoding='utf-8', errors='replace').read()
# find CHAIN-FINAL for getfeedflowinfo & cbchomepage, then following RESP & RESP-BODY
for kw in ['getfeedflowinfo', 'cbchomepage', 'cbchomepagetabinfo']:
    print(f'======== {kw} ========')
    idxs = [m.start() for m in re.finditer(re.escape(kw), l)]
    print('occurrences:', len(idxs))
    if not idxs:
        continue
    i = idxs[0]
    print('--- context ---')
    print(l[max(0,i-1200):i+400][:900])
    print()
# print all RESP code lines for app.zhuanzhuan.com
print('===== app.zhuanzhuan.com RESP codes =====')
for m in re.finditer(r'\[NetCap\]\[RESP\] code=(\d+) (https?://app\.zhuanzhuan\.com[^\s]*)', l):
    print(m.group(1), m.group(2)[:110])