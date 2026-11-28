# -*- coding: utf-8 -*-
"""从 dex 全量字符串提取转转完整接口清单：完整 URL + path 片段双模式"""
import os, re, collections

APK = r'F:\apk逆向,测试\转转\dex\classes.dex'
DEXDIR = r'F:\apk逆向,测试\转转\dex'
OUT = r'F:\apk逆向,测试\转转\report\接口全量清单.md'
os.makedirs(os.path.dirname(OUT), exist_ok=True)

# 收集所有 dex 的字符串（用打包提取好的 all_strings.txt 已有,这里再按文件跑一遍更全）
allstr = set()
# 1) 现有 all_strings.txt
p = r'F:\apk逆向,测试\转转\dexstrings\all_strings.txt'
try:
    for l in open(p, encoding='utf-8', errors='replace'):
        s = l.rstrip('\n')
        if s.strip():
            allstr.add(s)
except FileNotFoundError:
    pass
print('字符串样本: %d' % len(allstr))

# 完整 URL 提取
full_urls = set()
for s in allstr:
    for m in re.finditer(r'https?://[A-Za-z0-9\-\._~:/?#\[\]@!$&\'()*+,;=%]{6,220}', s):
        u = m.group(0)
        if len(u) > 12:
            full_urls.add(u)
print('完整 URL: %d' % len(full_urls))

hosts = collections.Counter()
for u in full_urls:
    m = re.match(r'https?://([^/]+)', u)
    if m:
        hosts[m.group(1).lower()] += 1

print('\n=== 域名分布 (Top 25) ===')
for h, c in hosts.most_common(25):
    print('  %-42s %4d' % (h, c))

# 转转 API path（app.zhuanzhuan.com / devc.zztfly.com / zztfly 系列）
API_HOSTS = ['app.zhuanzhuan.com', 'devc.zztfly.com', 'cfgc.zztfly.com',
             'api.bangbang.58.com', 'apibangbang.58.com', 'app.zhuancorp.com']
api_entries = collections.defaultdict(set)   # host -> set(path)
TMPL = re.compile(r'^[A-Za-z0-9_\-\.\/%]{3,180}$')

for u in full_urls:
    m = re.match(r'https?://([^/]+)(/[^?#]*)', u)
    if not m:
        continue
    h = m.group(1).lower()
    if not any(h == x or h.endswith('.' + x) for x in API_HOSTS):
        continue
    path = m.group(2)
    if len(path) > 2 and '/zz/' in path or path.startswith('/zz/'):
        api_entries[h].add(path)

# 纯 path 片段（从 paths.txt 中匹配 /zz/ 形态）
for s in allstr:
    if '/zz/' in s and s.startswith('/'):
        clean = s.split('?')[0]
        if TMPL.match(clean) and len(clean) < 160 and not clean.endswith(('.png', '.jpg', '.html')):
            api_entries['app.zhuanzhuan.com'].add(clean)

# 汇总
L = ['# 转转 接口全量清单（离线提取）', '',
     '> 来源: classes*.dex 全量字符串 + paths.txt，双模式（完整 URL + /zz/ path 片段）', '',
     '## 总览', '', '| 项 | 数量 |', '|---|---|']
allapi = []
for h, ps in sorted(api_entries.items()):
    for pth in sorted(ps):
        allapi.append((h, pth))
L.append('| API 接口(去重) | %d |' % len(allapi))
L.append('| 域名 | %d |' % len(api_entries))
L += ['', '## 按域名', '', '| 域名 | 接口数 |', '|---|---|']
for h, ps in sorted(api_entries.items(), key=lambda x: -len(x[1])):
    L.append('| %s | %d |' % (h, len(ps)))
L += ['', '## 全量接口（%d）' % len(allapi), '', '| 域名 | path |', '|---|---|']
for h, pth in allapi:
    L.append('| %s | %s |' % (h, pth))

open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n接口总数: %d' % len(allapi))
print('落盘:', OUT)

# 控制台样本
print('\n=== app.zhuanzhuan.com 接口样本 (前 40) ===')
for h, pth in allapi:
    if h == 'app.zhuanzhuan.com':
        print('  ', pth[:110])
print('\n总行数:', len(L))