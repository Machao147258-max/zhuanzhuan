import io, sys, glob, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
t = open(r'D:\汇总\lsp模块\test\src\com\lsp\universal\MainHook.java', encoding='utf-8', errors='replace').read()
i = t.find('case "fres')
print('--switch region--')
print(t[i-300:i+2200] if i >= 0 else 'case fres not found; classes:')
if i < 0:
    import re
    for m in re.finditer(r'class\s+\w+', t):
        print(m.group(0))
print('--total len--', len(t))
# build_lsp.py 定位
for p in [r'D:\汇总\lsp模块\test\build_lsp.py',
          r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\build_lsp.py']:
    print(p, os.path.exists(p))