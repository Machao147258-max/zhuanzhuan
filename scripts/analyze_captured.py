import sys, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
path = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\captured_full.txt'
d = open(path, 'rb').read().decode('utf-8', errors='replace')
lines = d.splitlines()

# 1) 所有 CHAIN-FINAL 请求 URL 去重计数
url_re = re.compile(r'\[NetCap\]\[CHAIN-FINAL\] ([A-Z]+) (https?://[^ \"]+)')
from collections import Counter
c = Counter()
for l in lines:
    m = url_re.search(l)
    if m:
        c[(m.group(1), m.group(2))] += 1
print('== CHAIN-FINAL 请求 Top 40 ==')
for (m, u), n in c.most_common(40):
    print('%5d  %s %s' % (n, m, u))

# 2) 首页/feed 相关 URL
print('\n== 含 home/feed/recommend/goods 的 URL ==')
for (m, u), n in sorted(c.items(), key=lambda x: -x[1]):
    if re.search(r'home|feed|recommend|good|item|market|tab|index', u, re.I):
        print('%5d  %s %s' % (n, m, u))

# 3) 是否有 zzReqSign / zzReqT 签名头出现
print('\n== 含签名头 zzReqSign/zzReqAllParam/zzReqT 的行(前5) ==')
cnt = 0
for l in lines:
    if 'zzReqSign' in l or 'zzReqAllParam' in l or 'zzReqT' in l:
        print(l[:250])
        cnt += 1
        if cnt >= 5:
            break
print('sign header 行数(样例):', cnt)

# 4) 看一条完整的 CHAIN-FINAL 记录格式
print('\n== 示例: mycontinenthomepage 或 cbchomepage 相关段落 ==')
for i, l in enumerate(lines):
    if 'mycontinenthomepage' in l or 'cbchomepage' in l:
        for j in range(max(0, i - 2), min(len(lines), i + 25)):
            print('%06d %s' % (j, lines[j][:200]))
        print('----')
        break