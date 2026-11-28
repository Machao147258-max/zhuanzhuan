import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
t = open(r'D:\汇总\lsp模块\test\src\com\lsp\universal\hooks\FrescoBypassHook.java', encoding='utf-8', errors='replace').read()
print('LEN', len(t))
print(t)