import io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
l2 = open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\captured_after_scroll.txt', encoding='utf-8', errors='replace').read()
# find every getfeedflowinfo occurrence and show +2500 chars context
inds = [m.start() for m in re.finditer(r'getfeedflowinfo', l2)]
print('occurrences:', len(inds))
shown = 0
for i in inds:
    ctx = l2[i:i+2500]
    resp = re.search(r'\[NetCap\]\[RESP\] code=(\d+)', ctx)
    body = re.search(r'\[NetCap\]\[RESP-BODY\]\s*(\{.*?)(?=\n\[|\Z)', ctx, re.S)
    print(f'--- at {i}: RESP={resp.group(1) if resp else "n/a"} | BODY={len(body.group(1)) if body else 0}')
    if body:
        print(body.group(1)[:300])
        print('...')
    else:
        # show 800 chars of context to understand
        print(ctx[:700].replace('\n', ' | '))
        print()
    shown += 1
    if shown > 5:
        break