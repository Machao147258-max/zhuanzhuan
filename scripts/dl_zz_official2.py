# -*- coding: utf-8 -*-
"""enumerate official zz download endpoints with proper UA/cookie; try huawei store"""
import re, ssl, urllib.request, io, sys, os, zipfile, gzip
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
wd = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def fetch(url, maxlen=3_000_000, timeout=90, ua=None, extra_hdrs=None):
    ua = ua or 'Mozilla/5.0 (Linux; Android 15; HONOR SDY-AN00 Build/HONORSDY-AN00; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/120.0.0.0 Mobile Safari/537.36 MicroMessenger/8.0.49'
    hdrs = {'User-Agent': ua}
    if extra_hdrs:
        hdrs.update(extra_hdrs)
    req = urllib.request.Request(url, headers=hdrs)
    r = urllib.request.urlopen(req, timeout=timeout, context=ctx)
    data = r.read(maxlen)
    return r.geturl(), data, dict(r.headers)

cookies = 'tk=A72EA6A41335D529078A7A2EBF342AD6; app_id=1; visit_id=27319b14e10d0'
urls = [
    'https://app.zhuanzhuan.com/zzopredirect/zzgbaselogic/download?channelId=99',
    'https://app.zhuanzhuan.com/zzopredirect/zzgbaselogic/download',
    'https://app.zhuanzhuan.com/zzopredirect/download?channelId=99',
    'https://app.zhuanzhuan.com/zzopredirect/zzbase/download?channelId=99',
    'http://app.zhuanzhuan.com/zzopredirect/zzgbaselogic/download?channelId=99',
    'https://app.zhuanzhuan.com/zzmerchant/redirect/download?channelId=923',
]
for u in urls:
    try:
        final, data, hdrs = fetch(u, 3_000_000, 60, extra_hdrs={'Cookie': cookies, 'X-Requested-With': 'XMLHttpRequest'})
        ct = hdrs.get('Content-Type', '')
        print('=====', u)
        print('  final:', final[:150])
        print('  len:', len(data), 'ctype:', ct[:60])
        if b'PK' in data[:4] or zipfile.is_zipfile(io.BytesIO(data)) if isinstance(data, bytes) else False:
            out = os.path.join(wd, 'zz_main_dl.apk')
            open(out, 'wb').write(data)
            print('  ZIP/APK saved', len(data))
            try:
                d = zipfile.ZipFile(out)
                libs = {}
                for n in d.namelist():
                    if n.startswith('lib/') and n.endswith('.so'):
                        abi = n.split('/')[1]
                        libs[abi] = libs.get(abi, 0) + 1
                print('  libs:', libs, '| libsignLib:', any('libsignLib' in n for n in d.namelist()))
            except Exception as e:
                print('  zip err', str(e)[:80])
        elif len(data) < 5000:
            print('  body:', data[:300])
    except Exception as e:
        print('=====', u)
        print('  ERR:', str(e)[:150])

print()
print('===== huawei appgallery app detail =====')
for u in [
    'https://web-dre-urldetect.hicloud.com/appmarket/getAppDetailByPackageName?packageName=com.wuba.zhuanzhuan&appType=0',
    'https://appgallery.huawei.com/app/C101234567',
]:
    try:
        final, data, hdrs = fetch(u, 400_000, 60, ua='Mozilla/5.0 (Linux; Android 15) AppleWebKit/537.36')
        txt = data.decode('utf-8', 'ignore')
        print('---', u, 'final', final[:100], 'len', len(data))
        for m in re.findall(r'https?://[^\s"\'<>]+', txt):
            if '.apk' in m.lower() or 'download' in m.lower():
                print('  link:', m[:180])
        for m in re.findall(r'"(?:versionName|version|downloadUrl)"\s*:\s*"([^"]+)"', txt)[:6]:
            print('  kv:', m[:180])
    except Exception as e:
        print('ERR', u, str(e)[:120])