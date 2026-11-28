import re, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
p = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\captured_zz_feed.txt'
l = open(p, encoding='utf-8', errors='replace').read()
# all getfeedflowinfo occurrences with broader context - check RESP status
print('---- getfeedflowinfo REQ followed by RESP ----')
for m in re.finditer(r'getfeedflowinfo\S*', l):
    i = m.start()
    # look forward up to 3000 chars for RESP-RESP-BODY
    nxt = l[i:i+4000]
    resp = re.search(r'\[NetCap\]\[RESP\] code=(\d+) (https?://[^\s\]]+)', nxt)
    body = re.search(r'\[NetCap\]\[RESP-BODY\] (.*?)(?=\n\[|\Z)', nxt, re.S)
    print(f'--- at {i}: RESP={resp.group(1) if resp else "?"} url={resp.group(2)[:90] if resp else m.group(0)[:60]}')
    if body:
        print(f'    BODY({len(body.group(1))}): {body.group(1)[:150]}')
    else:
        print('    NO BODY in next 4000')
    if i > 200000:
        break