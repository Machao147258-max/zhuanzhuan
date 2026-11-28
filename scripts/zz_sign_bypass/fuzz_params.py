#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""主 search 参数名fuzz: 基础参数集 + 候选参数逐个加, 看 -1 是否变化"""
import http.client, ssl, time, sys, hashlib, urllib.parse
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6")
from zz_sign_v2 import build_request, send, UA, HOST

SID = 'V1008%s' % time.strftime('%y%m%d') + 'aB3c'

BASE = {
    'keyword': u'手机', 'pagenum': '1', 'pagesize': '20',
    'searcfilterhmove2zzsearch': '1', 'searchfrom': '2',
    'usePgParam': '1', 'requestmark': str(int(time.time()*1000)),
    'search_9_0_0': 'B', 'searchAccurateFilterAB': '2',
    'recModelAB': '1', 'changeIntention': '0', 'b2cInfoCardAB': 'A',
    'searchStandardPropertiesAB': 'A',
    'areaid': '', 'tabId': '', 'activitytype': '',
    'pageIdParams': '{}',
    'extendParams': '', 'searchFullLifecycleParam': '', 'keywordExtParam': '',
    'init_from': '', 'fm': '', 'feedWord': '', 'pushcode': '',
    'searchPageSource': '', 'eventTrackExtMap': '',
    'filterModuleServerParamsInput': '', 'transparentParam': '',
    'businessExtParam': '', 'filtrateType': '', 'sortpolicy': '',
    'pgSuggestCate': '', 'jumpUrlCateFilterParams': '',
    'sessionStr': '{"sessionId":"%s"}' % SID,
}

CANDIDATES = ['pageNo','page','pn','ps','limit','deviceId','imei','deviceid','id58',
    'devicetype','deviceType','uuid','requestId','seqid','seqId','version','appType',
    'clientIp','token','logId','reqUid','realUrl','logStr','lat','lon','headerMap',
    'cookieMap','canalId','channel','platform','os','osVersion','net','operator',
    'userId','uid','customerId','ctype','cateId','cid','id','from','abValue',
    'sessionId','sessiondata','sug','listType','dt','deviceToken','appid','appId']

def run(extra):
    params = dict(BASE); params.update(extra)
    body = urllib.parse.urlencode(params)
    h, sp, sg = build_request('POST', '/zz/transfer/search', body_form=params, devid='')
    st, rh, data = send('POST', '/zz/transfer/search', h, body=body)
    try:
        j = data.decode('utf-8', 'replace')
        import re
        m = re.search(r'"respCode":"?(-?\d+)"?', j)
        return m.group(1) if m else j[:60]
    except: return str(data[:60])

r0 = run({})
print('baseline:', r0)
found = []
for c in CANDIDATES:
    v = '1' if c in ('pageNo','page','pn','ps','limit','cateId','cid','id') else ('android' if c in ('platform','os') else ('12' if c in ('osVersion','version') else 'x'))
    r = run({c: v})
    if r != r0:
        found.append((c, r))
        print('CHANGED %-24s -> %s' % (c, r))
print('--- changed count:', len(found))