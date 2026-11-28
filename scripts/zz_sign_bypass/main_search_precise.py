#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""主 search 精确参数名重测: areaid小写 + extendParams + 签名v2"""
import http.client, ssl, time, sys, hashlib, urllib.parse
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6")
from zz_sign_v2 import build_request, send, UA, HOST

SID = 'V1008%s' % time.strftime('%y%m%d') + 'aB3c'

def main_form(extra=None):
    f = {
        'keyword': u'手机', 'pagenum': '1', 'pagesize': '20',
        'searcfilterhmove2zzsearch': '1', 'searchfrom': '2',
        'usePgParam': '1', 'requestmark': str(int(time.time()*1000)),
        'search_9_0_0': 'B', 'searchAccurateFilterAB': '2',
        'recModelAB': '1', 'changeIntention': '0', 'b2cInfoCardAB': 'A',
        'searchStandardPropertiesAB': 'A',
        'areaid': '', 'tabId': '', 'activitytype': '',
        'pageIdParams': '{"refpagequery":"","refpagetype":"","refsubpageid":""}',
        'extendParams': '', 'searchFullLifecycleParam': '', 'keywordExtParam': '',
        'init_from': '', 'fm': '', 'feedWord': '', 'pushcode': '',
        'searchPageSource': '', 'eventTrackExtMap': '',
        'filterModuleServerParamsInput': '', 'transparentParam': '',
        'businessExtParam': '', 'filtrateType': '', 'sortpolicy': '',
        'pgSuggestCate': '', 'jumpUrlCateFilterParams': '',
        'sessionStr': '{"sessionId":"%s"}' % SID,
    }
    if extra: f.update(extra)
    return f

def run(tag, params, devid=''):
    body = urllib.parse.urlencode(params)
    h, sp, sg = build_request('POST', '/zz/transfer/search', body_form=params, devid=devid)
    st, rh, data = send('POST', '/zz/transfer/search', h, body=body)
    print('== %s == devid=%r status=%s' % (tag, devid, st))
    print('  resp:', data[:160])
    return data

# A: 精简(仿热词榜最小集)
run('A-最小集', {'keyword': u'手机', 'pagenum': '1', 'pagesize': '20',
                'searchfrom': '2', 'usePgParam': '1', 'requestmark': str(int(time.time()*1000)),
                'sessionStr': '{"sessionId":"%s"}' % SID})

# B: 带签名 全参数精确名
d1 = run('B-全参数', main_form())
d2 = run('B-全参数-devid', main_form(), devid='not_get_imei')
d3 = run('B-全参数-devid-uuid', main_form(), devid='00000000-0000-0000-0000-000000000000')

# C: areaid=1 (分类1)
d4 = run('C-areaid1', main_form({'areaid': '1'}))

# D: 不带 sessionStr (d.b=null 可能被过滤)
d5 = run('D-无sessionStr', {k: v for k, v in main_form().items() if k != 'sessionStr'})

print('\n--- results ---')
print('A:', d1[:80]); print('B:', d2[:80]); print('C:', d4[:80]); print('D:', d5[:80])