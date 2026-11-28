# -*- coding: utf-8 -*-
"""转转接口批量探测：免签通道扫 155 个 /zz/ 接口的响应矩阵"""
import os, re, json, time, ssl, http.client
from concurrent.futures import ThreadPoolExecutor, as_completed

LIST = r'F:\apk逆向,测试\转转\report\接口全量清单_v2.md'
OUT = r'F:\apk逆向,测试\转转\report\接口响应矩阵.md'
HOST = 'app.zhuanzhuan.com'
ctx = ssl._create_unverified_context()
UA = 'Dalvik/2.1.0 (Linux; U; Android 13; zhuanzhuan 12.13.0)'

# 读接口清单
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
    t0 = time.time()
    try:
        c = http.client.HTTPSConnection(HOST, 443, timeout=8, context=ctx)
        c.request('POST', path, body='', headers={
            'zzReqT': str(int(time.time() * 1000)),
            'User-Agent': UA,
            'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
            'Connection': 'close'})
        r = c.getresponse()
        raw = r.read()
        hdrs = dict(r.getheaders())
        c.close()
        ms = int((time.time() - t0) * 1000)
        txt = raw.decode('utf-8', 'replace')
        try:
            j = json.loads(txt)
            rc = j.get('respCode')
            err = j.get('errMsg') or j.get('errorMsg') or ''
            data = j.get('respData')
            if data is not None and data != '' and data != {} and data != []:
                cls = 'DATA'
                detail = str(data)[:60]
            else:
                cls = 'EMPTY'
                detail = ''
        except Exception:
            rc, err, cls, detail = 'NONJSON', '', 'NONJSON', txt[:60]
        return (path, r.status, ms, rc, err, cls, detail)
    except Exception as e:
        return (path, -1, -1, 'ERR', str(e)[:40], 'ERR', '')


with ThreadPoolExecutor(max_workers=8) as ex:
    futs = [ex.submit(probe, p) for p in paths]
    results = [f.result() for f in as_completed(futs)]

from collections import Counter
stat = Counter(r[5] for r in results)
print()
print('=== 响应分类 ===')
for k, v in stat.most_common():
    print('  %-10s %4d' % (k, v))

data_apis = [r for r in results if r[5] == 'DATA']
print()
print('=== 有数据接口: %d 个 ===' % len(data_apis))
for r in sorted(data_apis, key=lambda x: -len(str(x[6]))):
    print('  %-58s respCode=%-6s %s' % (r[0], r[3], r[6][:70]))

param_apis = [r for r in results if r[5] == 'EMPTY' and ('参数' in r[4] or 'param' in r[4].lower())]
print()
print('=== 缺参数: %d ===' % len(param_apis))
for r in sorted(param_apis, key=lambda x: x[0])[:20]:
    print('  %-58s %s' % (r[0], r[4][:40]))

# 落盘
L = ['# 转转 接口响应矩阵（免签探测，155 接口）', '',
     '> 时间: %s · 方法: POST + zzReqT（免签通道，见联调验证报告）' % time.strftime('%Y-%m-%d %H:%M:%S'),
     '', '## 统计', '', '| 分类 | 数量 |', '|---|---|']
for k, v in stat.most_common():
    L.append('| %s | %d |' % (k, v))
L += ['', '## 有数据接口（%d）' % len(data_apis), '', '| path | respCode | 数据样本 |', '|---|---|---|']
for r in sorted(data_apis, key=lambda x: -len(str(x[6]))):
    L.append('| %s | %s | %s |' % (r[0], r[3], str(r[6])[:60].replace('|', '/')))
L += ['', '## 全部接口明细', '', '| path | HTTP | ms | respCode | errMsg | 分类 |', '|---|---|---|---|---|---|']
for r in sorted(results, key=lambda x: x[0]):
    L.append('| %s | %s | %s | %s | %s | %s |'
             % (r[0], r[1], r[2], r[3], (r[4] or '')[:30].replace('|', '/'), r[5]))
open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print()
print('落盘:', OUT)