import re, io, sys, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
p = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\captured_zz_feed.txt'
l = open(p, encoding='utf-8', errors='replace').read()
# split log into segments per NetCap marker
segs = re.split(r'(?=\[\d{4}-\d{2}-\d{2} [\d:.]+] \[NetCap\]\[(?:CHAIN-FINAL|RESP|RESP-BODY|REQ)\])', l)
target = []
for s in segs:
    if 'getfeedflowinfo' in s[:1500]:
        target.append(s)
print('segments containing getfeedflowinfo:', len(target))
# extract first RESP-BODY after each CHAIN-FINAL
for i, s in enumerate(target[:3]):
    m = re.search(r'\[NetCap\]\[CHAIN-FINAL\] (\w+) (https?://\S+)', s)
    rb = re.search(r'\[NetCap\]\[RESP-BODY\]\s*(.*)', s, re.S)
    print(f'==== segment {i} ====')
    print('method:', m.group(1) if m else '?')
    print('url:', (m.group(2)[:150] if m else '?'))
    if rb:
        body = rb.group(1)
        print('body len:', len(body))
        print(body[:800])
    else:
        print('NO RESP-BODY in segment; tail:', s[-300:])
    print()