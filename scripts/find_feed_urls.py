import re, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
p = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\captured_zz_feed.txt'
l = open(p, encoding='utf-8', errors='replace').read()
urls = set(re.findall(r'(https?://[^\s"\'<>]+)', l))
feed_urls = [u for u in urls if 'feed' in u.lower() or 'homepage' in u.lower() or 'simplepost' in u.lower() or 'recommend' in u.lower()]
print('feed-related urls:')
for u in sorted(feed_urls)[:30]:
    print(' ', u[:140])
# all unique hosts with counts
hosts = {}
for m in re.finditer(r'\[NetCap\]\[CHAIN-FINAL\] (\w+) (https?://[^/\s]+)', l):
    h = m.group(2)
    hosts[h] = hosts.get(h, 0)+1
print('\nhosts:', hosts)
# look at simplepost query params
sp = [u for u in urls if 'simplepost' in u]
print('\nsimplepost variants:', len(sp))
for u in sorted(sp)[:12]:
    print(' ', u[:160])