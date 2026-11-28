#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
转转签名请求构造器 v2 (SignInterceptor 100% 还原版)
map = headers(排除cookie,isLegal) + ZZTK + zzReqT + URL query + POST body
zzReqAllParam = keys 插入序 '|' 拼接 (p1 去尾)
sortParams = URLEncoder.encode( 排序后 key=value 无分隔拼接 )
zzReqSign  = native MD5( XOR(sortParams_bytes, devID_bytes) + b"smiletozz" )
"""
import http.client, ssl, time, sys, hashlib, urllib.parse, json

UA = 'Dalvik/2.1.0 (Linux; U; Android 12; zhuanzhuan/12.13.0)'
HOST = 'app.zhuanzhuan.com'

def urlencode_java(s: str) -> str:
    """近似 Java URLEncoder.encode (UTF-8): 字母数字._- 保留, 空格->+, 其它 %XX"""
    return urllib.parse.quote_plus(s, safe='._-')

def sign_interceptor_map(headers, query_params, body_params, zztk, zzreqt):
    """按 SignInterceptor 组装 LinkedHashMap (Python dict 保插入序)"""
    m = {}
    # headers 遍历: 排除 cookie
    for k, v in headers.items():
        kl = k.lower()
        if kl == 'cookie':
            continue
        # isLegal: 字符须为字母数字或下划线, 长度<=1024
        if all(ch.isalnum() or ch == '_' for ch in k) and 0 < len(k) <= 1024:
            m[k] = v
    m['ZZTK'] = zztk          # loadZZTK() 默认 ""
    m['zzReqT'] = zzreqt      # 时间戳
    for k, v in query_params.items():   # URL query (add2ParamMap)
        m[k] = v
    for k, v in body_params.items():    # POST body 参数 (add2ParamMap)
        m[k] = v
    return m

def get_generate_sign_param(m):
    """key 按插入序拼 'k|', p1 去尾 '|'"""
    sb = []
    for k in m.keys():
        if all(ch.isalnum() or ch == '_' for ch in k) and k:
            sb.append(k)
    return '|'.join(sb)

def get_sort_params(m):
    """key 排序, 'k=v' 无分隔拼接, URLEncoder.encode"""
    sb = []
    for k in sorted(m.keys()):
        v = m[k]
        if v is None:
            v = 'null'
        sb.append('%s=%s' % (k, v))
    return urlencode_java(''.join(sb))

def xor_md5(sort_params: str, devid: str) -> str:
    b1 = sort_params.encode('utf-8')
    b2 = devid.encode('utf-8') if devid else b'\x00'
    out = bytearray()
    len1, len2 = len(b1), len(b2)
    n = len1 * 2 - 1 if len1 else 0
    for i in range(0, n, 2):
        out.append(b1[(2*i) % len1] ^ b2[(2*i+1) % len2])
    out += b'smiletozz'
    return hashlib.md5(bytes(out)).hexdigest()

def build_request(method, path, query=None, body_form=None, body_json=None,
                  devid='', zztk='', extra_headers=None, cookie=None):
    """构造带完整签名的 httplib 请求; 返回 req headers dict"""
    headers = {'User-Agent': UA, 'Host': HOST, 'Connection': 'close'}
    if extra_headers:
        headers.update(extra_headers)
    if cookie:
        headers['Cookie'] = cookie
    if body_json is not None:
        headers['Content-Type'] = 'application/json; charset=UTF-8'
    elif body_form:
        headers['Content-Type'] = 'application/x-www-form-urlencoded'

    qparams = urllib.parse.parse_qs((query or '').lstrip('?'), keep_blank_values=True)
    qparams = {k: v[0] for k, v in qparams.items()}
    bparams = body_form or {}
    zzreqt = str(int(time.time() * 1000))
    m = sign_interceptor_map(headers, qparams, bparams, zztk, zzreqt)
    allparam = get_generate_sign_param(m)
    sortparams = get_sort_params(m)
    sign = xor_md5(sortparams, devid)
    headers['zzReqAllParam'] = allparam
    headers['zzReqSign'] = sign
    headers['zzReqT'] = zzreqt
    headers['zzht'] = 'a_15'
    return headers, sortparams, sign

def send(method, path, headers, body=None):
    ctx = ssl._create_unverified_context()
    c = http.client.HTTPSConnection(HOST, 443, timeout=15, context=ctx)
    c.request(method, path, body=body, headers=headers)
    r = c.getresponse()
    data = r.read()
    rh = {k.lower(): v for k, v in r.getheaders()}
    c.close()
    return r.status, rh, data

def dump(tag, st, rh, data, slen=200):
    print('== %s == status=%s' % (tag, st))
    for k in ('set-cookie', 'zztk', 'content-type'):
        if k in rh:
            print('  %s: %s' % (k, rh[k][:140]))
    print('  body[:%s]: %s' % (slen, data[:slen] if isinstance(data, bytes) else str(data)[:slen]))

if __name__ == '__main__':
    # ===== 探测1: 无签名头 vs 带完整签名头 (getsearchword 对照, 已知免签成功) =====
    form = 'abValue=&pageNo=1&from=&sessionData={"sessionId":"V1008250211aB3c"}'
    h1 = {'User-Agent': UA, 'Host': HOST, 'Connection': 'close',
          'Content-Type': 'application/x-www-form-urlencoded'}
    st, rh, data = send('POST', '/zz/transfer/getsearchword', h1, body=form)
    dump('对照: 无签名 getsearchword', st, rh, data, 100)

    for dev in ('', 'not_get_imei', '00000000-0000-0000-0000-000000000000'):
        h2, sp, sg = build_request('POST', '/zz/transfer/getsearchword',
                                   body_form={'abValue': '', 'pageNo': '1', 'from': '',
                                              'sessionData': '{"sessionId":"V1008250211aB3c"}'},
                                   devid=dev)
        st, rh, data = send('POST', '/zz/transfer/getsearchword', h2,
                            body='abValue=&pageNo=1&from=&sessionData={"sessionId":"V1008250211aB3c"}')
        dump('devid=%r' % dev, st, rh, data, 100)

    # ===== 探测2: 主 search 带签名 (已知: 无签名 -> -1 缺少参数) =====
    main_form = {
        'keyword': '手机', 'pagenum': '1', 'pagesize': '20',
        'sessionStr': '{"sessionId":"V1008250211aB3c"}',
        'usePgParam': '1', 'requestmark': str(int(time.time()*1000)),
        'searcfilterhmove2zzsearch': '1', 'searchfrom': '2',
        'search_9_0_0': 'B', 'searchAccurateFilterAB': '2',
        'recModelAB': '1', 'changeIntention': '0', 'b2cInfoCardAB': 'A',
        'init_from': '', 'fm': '', 'feedWord': '', 'pushcode': '',
        'searchPageSource': '', 'keywordExtParam': '', 'searchFullLifecycleParam': '',
        'searchExtendParams': '', 'searchStandardPropertiesAB': 'A',
        'eventTrackExtMap': '', 'pageIdParams': '{}',
        'areaId': '', 'activitytype': '', 'tabId': '', 'filtrateType': '',
        'filterModuleServerParamsInput': '', 'transparentParam': '', 'businessExtParam': '',
    }
    body = urllib.parse.urlencode(main_form)
    for dev in ('', 'not_get_imei', '00000000-0000-0000-0000-000000000000'):
        h3, sp, sg = build_request('POST', '/zz/transfer/search',
                                   body_form=main_form, devid=dev)
        st, rh, data = send('POST', '/zz/transfer/search', h3, body=body)
        print('  [main-search devid=%r] sortParams[:60]=%s sign=%s' % (dev, sp[:60], sg))
        dump('main-search', st, rh, data, 120)