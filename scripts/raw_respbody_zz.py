import re, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
p = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\captured_zz_feed.txt'
l = open(p, encoding='utf-8', errors='replace').read()
# locate a RESP-BODY occurrence and print raw surroundings
rb = l.find('[NetCap][RESP-BODY]')
print('first RESP-BODY at', rb)
print('--- raw context (800 before / 1200 after) ---')
print(repr(l[rb-800:rb+1200]))
print()
# also find lines mentioning respData
cnt = l.count('respData')
print('respData count:', cnt)
# find getfeedflowinfo RESP
gf = [m.start() for m in re.finditer(r'\[NetCap\]\[RESP\] code=\d+ https?://\S*getfeedflowinfo', l)]
print('getfeedflowinfo RESP lines:', len(gf))
for g in gf[:3]:
    print('---')
    print(l[g:g+400])