# -*- coding: utf-8 -*-
"""转转 WAF 与响应姿势测试：指纹 / 载荷对比 / 突发限速 / 状态码分布"""
import json, time, ssl, http.client, sys
from concurrent.futures import ThreadPoolExecutor

HOST = 'app.zhuanzhuan.com'
ctx = ssl._create_unverified_context()
UA = 'Dalvik/2.1.0 (Linux; U; Android 13; zhuanzhuan 12.13.0)'


def req(method='POST', path='/zz/v2/zzlogic/getsearchword', body='', hdrs=None, host=HOST):
    t0 = time.time()
    h = {'zzReqT': str(int(time.time() * 1000)), 'User-Agent': UA,
         'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
         'Connection': 'close'}
    if hdrs:
        h.update(hdrs)
    try:
        c = http.client.HTTPSConnection(host, 443, timeout=10, context=ctx)
        c.request(method, path, body=body, headers=h)
        r = c.getresponse()
        raw = r.read()
        hd = dict(r.getheaders())
        c.close()
        return r.status, raw, hd, int((time.time() - t0) * 1000)
    except Exception as e:
        return -1, str(e).encode(), {}, 0


print('=' * 74)
print('① 响应姿势：状态码分布（6 个代表性接口 × 2 方法）')
print('=' * 74)
apis = ['/zz/v2/zzlogic/getsearchword', '/zz/v2/zzinfoshow/getchoicegoodsinfos',
        '/zz/transfer/search', '/zz/v2/zzlogic/tabredpoint', '/zz/transfer/tinyToLong',
        '/zz/v2/zzcorecyclelogic/securityTradeSourceView']
for p in apis:
    for m in ('POST', 'GET'):
        st, raw, hd, ms = req(m, p)
        print('  %-5s %-58s HTTP %-3s %5dB %4dms CT=%s'
              % (m, p, st, len(raw), ms, (hd.get('Content-Type') or '?')[:22]))
    print()

print('=' * 74)
print('② 响应头指纹（基线请求）')
print('=' * 74)
for host in ('app.zhuanzhuan.com', 'm.zhuanzhuan.com', 'act.zhuanzhuan.com', 'devc.zztfly.com'):
    p = '/zz/v2/zzlogic/getsearchword' if host == 'app.zhuanzhuan.com' else '/'
    st, raw, hd, ms = req('POST' if host.startswith('app') else 'GET', p, host=host)
    print('  [%s] HTTP %d  %dB' % (host, st, len(raw)))
    for k in ('Server', 'Via', 'X-Cache', 'X-Via', 'X-Forwarded', 'CDN', 'WAF', 'Edge',
              'Aliyun', 'Trace', 'Eagleeye', 'X-Request-Id', 'X-Tengine'):
        if k in hd:
            print('      %-16s %s' % (k, hd[k][:70]))
    print()

print('=' * 74)
print('③ 恶意载荷对比（同一接口）')
print('=' * 74)
P = '/zz/transfer/search'
base_st, base_raw, _, _ = req('POST', P)
print('  基线 POST search: HTTP %d %dB %r' % (base_st, len(base_raw), base_raw[:60]))
payloads = [
    ('SQLi单引号', "keyword=1' OR '1'='1&page=1"),
    ('SQLi注释',   'keyword=1%27%20AND%201=1--&page=1'),
    ('XSS',        'keyword=<script>alert(1)</script>'),
    ('路径穿越',   'keyword=../../../../etc/passwd'),
    ('超长参数',   'keyword=' + 'A' * 8000),
    ('畸形JSON',   '{'),
]
for name, body in payloads:
    st, raw, hd, ms = req('POST', P, body=body)
    print('  %-10s HTTP %-3s %5dB %4dms %r' % (name, st, len(raw), ms, raw[:60]))

print()
print('=' * 74)
print('④ 突发限速（20 并发）')
print('=' * 74)


def one(i):
    st, raw, hd, ms = req('POST', '/zz/v2/zzlogic/getsearchword')
    return st, len(raw)


with ThreadPoolExecutor(max_workers=20) as ex:
    out = list(ex.map(one, range(20)))
from collections import Counter
cs = Counter(x[0] for x in out)
print('  状态码分布: %s' % dict(cs))
print('  429/403/503 出现:', any(s in (429, 403, 503) for s in out))
print('  平均 body: %d B' % (sum(x[1] for x in out) // len(out)))

print()
print('=' * 74)
print('⑤ 姿势边界（异常请求）')
print('=' * 74)
weird = [
    ('无UA', {'User-Agent': ''}),
    ('curl UA', {'User-Agent': 'curl/8.0'}),
    ('超大UA', {'User-Agent': 'M' * 4096}),
    ('HTTP/1.0', None),
]
for name, hx in weird:
    st, raw, hd, ms = req('POST', '/zz/v2/zzlogic/getsearchword', hdrs=hx)
    print('  %-8s HTTP %-3s %5dB' % (name, st, len(raw)))