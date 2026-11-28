import io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
p = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\crash_check3.txt'
l = open(p, encoding='utf-16-le', errors='replace').read()
print('=== crash buffer (utf-16le) ===')
print(l[:4000])
print()
l2 = open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\captured_after_scroll.txt', encoding='utf-8', errors='replace').read()
print('=== captured stats (after fix + scroll) ===')
for kw in ['UnsatisfiedLinkError', 'libmmkv', 'GifImage', 'FATAL', 'FrescoDecode', 'nativeCreate']:
    print(f'{kw}: {l2.count(kw)}')
print('RESP 200:', len(re.findall(r'\[NetCap\]\[RESP\] code=200', l2)))
print('CHAIN-FINAL:', len(re.findall(r'\[NetCap\]\[CHAIN-FINAL\]', l2)))
print('RESP-BODY:', len(re.findall(r'\[NetCap\]\[RESP-BODY\]', l2)))
# hosts seen after fix
hosts = {}
for m in re.finditer(r'\[NetCap\]\[CHAIN-FINAL\] \w+ (https?://[^/\s]+)', l2):
    h = m.group(1)
    hosts[h] = hosts.get(h, 0) + 1
for h, c in sorted(hosts.items(), key=lambda x: -x[1]):
    print(f'  {c:5d} {h}')
# pic1 zhuanstatic loads
pics = len(re.findall(r'pic\d\.zhuanstatic\.com', l2))
print('pic CDN reqs:', pics)
print()
print('--- tail 1200 ---')
print(l2[-1200:])