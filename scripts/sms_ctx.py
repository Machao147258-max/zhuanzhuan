import io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
l = open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\captured_login4.txt', encoding='utf-8', errors='replace').read()
# find all context of 13800138000
for m in re.finditer(r'13800138000', l):
    s = max(0, m.start()-1200)
    e = min(len(l), m.end()+800)
    seg = l[s:e]
    print('='*80)
    print(seg)
    print()
    # only first few
    if m.start() > 100000:
        break