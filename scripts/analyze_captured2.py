import re, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
p = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\captured_latest.txt'
data = open(p, encoding='utf-8', errors='replace').read()
lines = data.splitlines()
print('total lines:', len(lines))

# 1) mycontinenthomepage 出现次数
hits = [l for l in lines if 'mycontinenthomepage' in l]
print('\n[mycontinenthomepage] hits:', len(hits))
for l in hits[:8]:
    print('  ', l[:220])

# 2) CHAIN-FINAL 接口 Top 统计（URL 路径提取）
url_re = re.compile(r'https?://([^/]+)(/[^\s?]*)')
from collections import Counter
c = Counter()
final_lines = [l for l in lines if 'CHAIN-FINAL' in l]
print('\n[CHAIN-FINAL] lines:', len(final_lines))
for l in final_lines:
    m = url_re.search(l)
    if m:
        c[m.group(1)+m.group(2)] += 1
print('Top 20 CHAIN-FINAL urls:')
for k, v in c.most_common(20):
    print('  %5d  %s' % (v, k))

# 3) 是否有 200 响应（OK）
ok = [l for l in lines if l.strip().startswith(('200', '[200', 'HTTP 200'))]
print('\n[200 lines]:', len(ok))

# 4) 签名头是否出现（zzReqSign）
sgn = [l for l in lines if 'zzReqSign' in l or 'zzht' in l]
print('[zzReqSign/zzht lines]:', len(sgn))

# 5) Error / failed / exception
err = [l for l in lines if re.search(r'error|fail|exception', l, re.I)]
print('[error lines]:', len(err))
for l in err[:10]:
    print('  ', l[:180])