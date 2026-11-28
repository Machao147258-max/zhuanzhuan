# -*- coding: utf-8 -*-
"""接口 HTTP 状态码矩阵：逐个测 148 接口，按 200/403/404/500 分类"""
import os, re, json, time, ssl, http.client
from concurrent.futures import ThreadPoolExecutor, as_completed
from collections import Counter

LIST = r'F:\apk逆向,测试\转转\report\接口全量清单_v2.md'
OUT = r'F:\apk逆向,测试\转转\report\接口状态码矩阵.md'
HOST = 'app.zhuanzhuan.com'
ctx = ssl._create_unverified_context()
UA = 'Dalvik/2.1.0 (Linux; U; Android 13; zhuanzhuan 12.13.0)'

paths = []
for line in open(LIST, encoding='utf-8'):
    m = re.match(r'\|\s*[^|]+\s*\|\s*(/zz/\S+?)\s*\|', line)
    if m:
        p = m.group(1)
        if len(p) > 5 and not p.endswith('/'):
            paths.append(p)
paths = sorted(set(paths))
print('待测接口: %d' % len(paths))


def probe(path):
    try:
        c = http.client.HTTPSConnection(HOST, 443, timeout=8, context=ctx)
        c.request('POST', path, body='', headers={
            'zzReqT': str(int(time.time() * 1000)),
            'User-Agent': UA,
            'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
            'Connection': 'close'})
        r = c.getresponse()
        raw = r.read()
        c.close()
        txt = raw.decode('utf-8', 'replace')[:200]
        try:
            j = json.loads(txt)
            rc = j.get('respCode');
            data = j.get('respData')
            cls = 'DATA' if data not in (None, '', {}, []) else 'EMPTY'
            if rc in ('-1', -1):
                cls = 'rc-1: ' + (j.get('errMsg') or '')[:20]
        except Exception:
            cls = 'NONJSON: ' + txt[:30].replace('\n', '')
        return r.status, path, cls, len(raw)
    except Exception as e:
        return -1, path, 'ERR:' + str(e)[:30], 0


results = []
for i, p in enumerate(paths, 1):
    results.append(probe(p))
    if i % 25 == 0:
        print('  ... %d/%d' % (i, len(paths)))
    time.sleep(0.15)   # 单个慢慢测，间隔防触发降级

st = Counter(r[0] for r in results)
print()
print('=== HTTP 状态码分布 ===')
for k, v in sorted(st.items(), key=lambda x: -x[1]):
    print('  HTTP %-5s %4d 个' % (k, v))

groups = {}
for r in results:
    groups.setdefault(r[0], []).append(r)

print()
for code in sorted(groups):
    if code in (200, 403):
        print('=' * 72)
        print('HTTP %d —— %d 个接口' % (code, len(groups[code])))
        for _, p, cls, L in sorted(groups[code], key=lambda x: x[1]):
            print('  %-58s %6dB  %s' % (p, L, cls))

print()
print('=== 非 200/403 明细（404/500/其它）===')
for _, p, cls, L in sorted([r for r in results if r[0] not in (200, 403)], key=lambda x: x[1]):
    print('  HTTP %-4s %-58s %6dB %s' % (_, p, L, cls))

# 落盘
L = ['# 转转 接口 HTTP 状态码矩阵', '',
     '> 时间: %s · 148 接口逐个 POST 探测' % time.strftime('%Y-%m-%d %H:%M:%S'), '',
     '## 状态码分布', '', '| HTTP | 数量 |', '|---|---|']
for k, v in sorted(st.items(), key=lambda x: -x[1]):
    L.append('| %s | %d |' % (k, v))
L += ['', '## 全量明细', '', '| HTTP | path | size | 分类 |', '|---|---|---|---|']
for code, _, cls, L_ in sorted(results, key=lambda x: (x[0], x[1])):
    L.append('| %s | %s | %d | %s |' % (code, _, L_, cls))
open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print()
print('落盘:', OUT)