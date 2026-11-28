#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""带 id58 Cookie + 完整签名的最终组合测试"""
import http.client, ssl, time, sys, hashlib, urllib.parse, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6")
from zz_sign_v2 import build_request, send, UA, HOST

# 1. warmup: getsearchrecordv2 拿 id58
h0 = {'User-Agent': UA, 'Host': HOST, 'Connection': 'close'}
st, rh, _ = send('GET', '/zz/transfer/getsearchrecordv2?search1114AB=0', h0)
cookie = rh.get('set-cookie', '')
m = re.search(r'id58=[^;]+', cookie)
id58 = m.group(0) if m else ''
print('warmup id58:', id58[:60])

SID = 'V1008%s' % time.strftime('%y%m%d') + 'aB3c'

def main_form():
    return {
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

def run(tag, params, cookie=None, devid='', method='POST', path='/zz/transfer/search'):
    if method == 'POST':
        body = urllib.parse.urlencode(params)
        h, sp, sg = build_request(method, path, body_form=params, devid=devid, cookie=cookie)
        st, rh, data = send(method, path, h, body=body)
    else:
        qs = urllib.parse.urlencode(params)
        h, sp, sg = build_request(method, path + '?' + qs, devid=devid, cookie=cookie)
        st, rh, data = send(method, path + '?' + qs, h)
    print('== %s == method=%s devid=%r cookie=%s' % (tag, method, devid, bool(cookie)))
    print('   resp:', data[:140])
    return data

# 组合测试
run('P1 签名+id58', main_form(), cookie=id58)
run('P2 签名+id58+devid', main_form(), cookie=id58, devid='not_get_imei')
run('P3 GET+id58', main_form(), cookie=id58, method='GET')
run('P4 GET+id58 精简', {'keyword': u'手机', 'pagenum': '1', 'pagesize': '20',
                        'sessionStr': '{"sessionId":"%s"}' % SID,
                        'requestmark': str(int(time.time()*1000))}, cookie=id58, method='GET')
# searchSuggest
run('P5 suggest POST+id58+签名', {'inputText': u'手机', 'sessionData': '{"sessionId":"%s"}' % SID},
    cookie=id58, path='/zz/transfer/searchSuggest')
# getguesssearch
run('P6 getguess POST+id58+签名', {'keyword': u'手机', 'sessionData': '{"sessionId":"%s"}' % SID},
    cookie=id58, path='/zz/v2/zzlogic/getguesssearch')