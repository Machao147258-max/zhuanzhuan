import re, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
p = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\captured_zz_1908.txt'
l = open(p, encoding='utf-8', errors='replace').read()
# list all URLs with paths
urls = {}
for m in re.finditer(r'\[NetCap\]\[(?:CHAIN-FINAL|RESP|RESP-BODY)\]\s*(?:code=\d+\s*)?(https?://[^\s]+)', l):
    u = m.group(1)
    urls[u] = urls.get(u, 0) + 1
paths = {}
for u in urls:
    m = re.match(r'https?://[^/]+(/[^?]*)', u)
    path = m.group(1) if m else '/'
    paths[path] = paths.get(path, 0) + urls[u]
for k, v in sorted(paths.items(), key=lambda x: -x[1])[:40]:
    print(f'{v:5d} {k}')
print('===== RESP-BODY samples (first 3, 300 chars) =====')
bodies = list(re.finditer(r'\[NetCap\]\[RESP-BODY\]\s*code=\d+\s*(https?://[^\s]+)\s*(.*)', l))
print('resp-body count:', len(bodies))
seen = set()
for m in bodies[:30]:
    url = m.group(1)
    body = m.group(2)[:220]
    key = url.split('?')[0]
    if key in seen:
        continue
    seen.add(key)
    print(f'--- {url[:90]}')
    print(body)
    print()