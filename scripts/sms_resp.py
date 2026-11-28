import io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
l = open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\captured_login4.txt', encoding='utf-8', errors='replace').read()
i = l.find('getvalidationcode')
# show everything from REQ start to +4000
s = max(0, i-100)
seg = l[s:s+4000]
print(seg)
print()
# count unique getvalidationcode requests
print('getvalidationcode count:', l.count('getvalidationcode'))
# find RESP right after
m = re.search(r'\[NetCap\]\[RESP\] code=(\d+) https?://[^\s]*getvalidationcode', l[i:])
print('direct RESP match:', m.group(0)[:200] if m else 'none-in-range')