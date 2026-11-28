import io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
l2 = open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\captured_after_scroll.txt', encoding='utf-8', errors='replace').read()
# all RESP-BODY markers
inds = [m.start() for m in re.finditer(r'\[NetCap\]\[RESP-BODY\]', l2)]
print('total RESP-BODY:', len(inds))
# for each, get url from nearest preceding CHAIN-FINAL within 4000 chars and body snippet
for i in inds:
    # look back for last CHAIN-FINAL
    back = l2[max(0, i-4000):i]
    m = re.search(r'\[NetCap\]\[CHAIN-FINAL\] (\w+) (https?://[^\s\]]+)', back)
    seg = l2[i:i+150]
    print('URL:', (m.group(2)[:130] if m else '?'))
    # body length: find next marker or 500 chars
    nxt = l2.find('[NetCap][', i+15)
    if nxt == -1: nxt = i+3000
    body = l2[i+20:nxt]
    print('  body len:', len(body), '|', body[:100].replace('\n', ' '))
    print()