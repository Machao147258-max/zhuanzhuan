import io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
p = r'D:\汇总\lsp模块\test\src\com\lsp\universal\hooks\FrescoBypassHook.java'
l = open(p, encoding='utf-8', errors='replace').read()
print('file len:', len(l))
for kw in ['hookNativeArmBypass', 'hookGifDecode', 'hookMMKV', 'GifImage', 'internalDecode', 'decodeGif', 'MMKV', 'decodeWebp', 'AnimatedImageFactory', 'swallowByName', 'nullByName']:
    idxs = [i for i in range(len(l)) if l.startswith(kw, i)]
    print(f'{kw}: {len(idxs)}')
# print method boundaries
import re
for m in re.finditer(r'(private|public|protected).*?\b(\w+)\s*\(', l):
    print(f'  method: {m.group(0)[:80]}')
# check file end
print('--- last 4000 chars ---')
print(l[-4000:])