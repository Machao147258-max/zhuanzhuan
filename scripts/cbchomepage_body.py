import re, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
p = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\captured_zz_feed.txt'
l = open(p, encoding='utf-8', errors='replace').read()
print('---- cbchomepage occurrences ----')
for m in re.finditer(r'(cbchomepage\S*)', l):
    i = m.start()
    nxt = l[i:i+6000]
    resp = re.search(r'\[NetCap\]\[RESP\] code=(\d+) (https?://[^\s\]]+)', nxt)
    body = re.search(r'\[NetCap\]\[RESP-BODY\] (.*?)(?=\n\[|\Z)', nxt, re.S)
    print(f'--- at {i}: RESP={resp.group(1) if resp else "?"} url={resp.group(2)[:100] if resp else m.group(1)[:60]}')
    if body:
        b = body.group(1)
        print(f'    BODY({len(b)}): {b[:200]}')
    else:
        print('    NO BODY in next 6000')
    if i > 400000:
        break
# count RESP for app.zhuanzhuan.com again
print('\n---- app.zhuanzhuan.com RESP summary ----')
sec = l.split('[NetCap][RESP] code=')
print('RESP total:', len(sec)-1)
codes = {}
for s in sec[1:]:
    c = s[:3]
    codes[c] = codes.get(c,0)+1
    u = re.match(r'(\d+) (https?://[^\s\]]+)', s)
    if u:
        codes.setdefault(u.group(2)[:60], 0)  # skip mixed
print('code counts:', {k:v for k,v in codes.items() if k.isdigit()})