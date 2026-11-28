import re, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
p = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\captured_zz_1908.txt'
l = open(p, encoding='utf-8', errors='replace').read()
# extract RESP + following RESP-BODY pairs
pairs = re.findall(r'\[NetCap\]\[RESP\] code=(\d+) (https?://[^\s]+)\n\n(?:\[[^\]]+\] )?\[NetCap\]\[RESP-BODY\] (.*)', l)
print('pairs found:', len(pairs))
for code, url, body in pairs[:12]:
    print(f'--- {code} {url[:80]}')
    print(body[:260])
    print()
# count body sizes
sizes = [len(b) for _, _, b in pairs]
print('body sizes: min', min(sizes), 'max', max(sizes), 'avg', sum(sizes)//len(sizes) if sizes else 0)