# -*- coding: utf-8 -*-
"""转转接口全集 v2：从 10 个 dex 字符串抓 /zz/ path 片段（拼接形态也算），按模块聚合"""
import os, re, collections, hashlib

DEXDIR = r'F:\apk逆向,测试\转转\dex'
OUT = r'F:\apk逆向,测试\转转\report\接口全量清单_v2.md'

strings = set()
for x in sorted(os.listdir(DEXDIR)):
    fp = os.path.join(DEXDIR, x)
    if not os.path.isfile(fp) or not x.startswith('classes'):
        continue
    d = open(fp, 'rb').read()
    # 提取 dex string_id 区域的字符串：用启发式（这里直接用全文件可打印串 + dex035 标准解析）
    # 简化：正则抓取可打印串（含 URL/path 特征）
    for m in re.finditer(rb'[\x20-\x7e]{6,220}', d):
        s = m.group(0).decode('latin1')
        if '/zz/' in s or 'zhuanzhuan.com' in s:
            strings.add(s)
print('含接口特征的字符串: %d' % len(strings))

# 模式 1: 完整 path（/zz/... 开头）
paths = set()
for s in strings:
    for m in re.finditer(r'(/zz/[A-Za-z0-9_\-\./]{3,150})', s):
        p = m.group(1)
        if not p.endswith(('.png', '.jpg', '.html', '.js', '.css')):
            paths.add(p)
print('完整 /zz/ path 片段: %d' % len(paths))

# 模式 2: 含 zz/ 的双斜杠/拼接（//zz/...）
paths2 = set()
for s in strings:
    for m in re.finditer(r'//(zz/[A-Za-z0-9_\-\./]{3,150})', s):
        p = '/' + m.group(1)
        paths2.add(p)
print('//zz/ 拼接片段: %d' % len(paths2))

allpaths = paths | paths2
# 模块归类：/zz/<module>/<sub>/<op> 或 /zz/v2/<module>/...
MOD = re.compile(r'^/zz/(?:v2/)?([A-Za-z0-9_]+)')
mods = collections.defaultdict(list)
for p in sorted(allpaths):
    m = MOD.match(p)
    mods[m.group(1) if m else '(other)'].append(p)

print('\n=== 模块分布 ===')
for k, v in sorted(mods.items(), key=lambda x: -len(x[1])):
    print('  %-34s %4d 个接口' % (k, len(v)))

# 落盘
L = ['# 转转 接口全集 v2（/zz/ path 全量，含拼接形态）', '',
     '> 来源: 10 个 classes*.dex 全量字符串，模式 = 完整 path + //zz/ 拼接', '',
     '## 统计', '', '| 项 | 数量 |', '|---|---|',
     '| 接口 path(去重) | %d |' % len(allpaths),
     '| 模块数 | %d |' % len(mods),
     '', '## 模块分布', '', '| 模块 | 数量 |', '|---|---|']
for k, v in sorted(mods.items(), key=lambda x: -len(x[1])):
    L.append('| %s | %d |' % (k, len(v)))
L += ['', '## 全量（%d）' % len(allpaths), '', '| 模块 | path |', '|---|---|']
for k, v in sorted(mods.items(), key=lambda x: -len(x[1])):
    for p in v:
        L.append('| %s | %s |' % (k, p))
open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n接口总数: %d  落盘: %s' % (len(allpaths), OUT))

# 控制台样本
print('\n=== 核心模块样本 ===')
for k in list(mods.keys())[:8]:
    print('  [%s]' % k)
    for p in mods[k][:10]:
        print('    ', p[:110])