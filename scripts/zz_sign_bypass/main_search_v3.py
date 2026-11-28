#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""主 search v3: 客户端语义还原
1) 空参数全部省略 (addIfNotEmpty 过滤)
2) filterModuleServerParamsInput = 合法 JSON
3) pageIdParams = {"refpagequery":"","refpagetype":"","refsubpageid":""}
"""
import http.client, ssl, time, sys, hashlib, urllib.parse, re, json
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6")
from zz_sign_v2 import build_request, send, UA, HOST

def warmup():
    h0 = {'User-Agent': UA, 'Host': HOST, 'Connection': 'close'}
    st, rh, _ = send('GET', '/zz/transfer/getsearchrecordv2?search1114AB=0', h0)
    m = re.search(r'id58=[^;]+', rh.get('set-cookie', ''))
    return m.group(0) if m else None

id58 = warmup()
print('id58:', id58)

SID = 'V1008%s' % time.strftime('%y%m%d') + 'aB3c'
FM = json.dumps({
    'filterModuleParam': {},
    'searchScene': '1',
    'scene': '1',
    'clickItems': None,
    'tab': '',
    'keyword': u'手机'
}, ensure_ascii=False)
PIP = json.dumps({'refpagequery': '', 'refpagetype': '', 'refsubpageid': ''}, ensure_ascii=False)

def base(extra=None):
    f = {
        'keyword': u'手机', 'pagenum': '1', 'pagesize': '20',
        'searcfilterhmove2zzsearch': '1', 'searchfrom': '2',
        'usePgParam': '1', 'requestmark': str(int(time.time()*1000)),
        'search_9_0_0': 'B', 'searchAccurateFilterAB': '2',
        'recModelAB': '1', 'changeIntention': '0', 'b2cInfoCardAB': 'A',
        'searchStandardPropertiesAB': 'A',
        'pageIdParams': PIP,
        'filterModuleServerParamsInput': FM,
        'sessionStr': '{"sessionId":"%s"}' % SID,
    }
    if extra: f.update(extra)
    return f

def run(tag, params, cookie=None, devid=''):
    body = urllib.parse.urlencode(params)
    h, sp, sg = build_request('POST', '/zz/transfer/search', body_form=params, devid=devid, cookie=cookie)
    st, rh, data = send('POST', '/zz/transfer/search', h, body=body)
    print('== %s == devid=%r cookie=%s status=%s' % (tag, devid, bool(cookie), st))
    print('   resp:', data[:160])
    return data

# V1: 合法JSON + 删空参数
run('V1 客户端语义', base(), cookie=id58)
# V2: 带 devid
run('V2 客户端语义+devid', base(), cookie=id58, devid='not_get_imei')
# V3: filterModuleServerParamsInput 用真实 g() 含 clickItems {} 
run('V3 clickItems={}', base({'filterModuleServerParamsInput': json.dumps({
    'filterModuleParam': {}, 'searchScene': '1', 'scene': '1',
    'clickItems': {}, 'tab': '', 'keyword': u'手机'}, ensure_ascii=False)}), cookie=id58)
# V4: 全部参数全量(含空串) 但 JSON 合法
full = base()
for k in ['areaid','tabId','activitytype','extendParams','searchFullLifecycleParam',
          'keywordExtParam','init_from','fm','feedWord','pushcode','searchPageSource',
          'eventTrackExtMap','transparentParam','businessExtParam','filtrateType',
          'sortpolicy','pgSuggestCate','jumpUrlCateFilterParams']:
    full[k] = ''
run('V4 全量+JSON合法', full, cookie=id58)
# V5: 无 sessionStr
run('V5 无sessionStr', {k: v for k, v in base().items() if k != 'sessionStr'}, cookie=id58)
# V6: 无签名 + 客户端语义 (确认签名非必需)
body = urllib.parse.urlencode(base())
h_no = {'User-Agent': UA, 'Host': HOST, 'Connection': 'close',
        'Content-Type': 'application/x-www-form-urlencoded'}
if id58: h_no['Cookie'] = id58
st, rh, data = send('POST', '/zz/transfer/search', h_no, body=body)
print('== V6 无签名+客户端语义 == status=%s' % st)
print('   resp:', data[:160])