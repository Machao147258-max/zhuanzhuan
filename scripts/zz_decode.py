# -*- coding: utf-8 -*-
"""decode base64 prefs values, catalogue secrets; check apktool progress; check db pulls"""
import subprocess, sys, io, os, base64, re, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
PD = os.path.join(DL, 'dynharvest')

out = []
log = out.append

vals = {
 'B56...B37F(MD5-key)': 'MjU0ODMxODRDMDNDNDI0QzM5MkQ1N0IwMTM5QkE1RDMxNzkzMTU2MDYzNjI5',
 '9C61...F637': 'QzgxRTcyOEQ5RDRDMkY2MzZGMDY3Rjg5Q0MxNDg2MkMy',
 '2C92...92E3': 'M0M0OUEwRUYxOEI4MDIxQjI4NUQ4RDJCRjVEMjFDQjZEVUlIYmIxQVJ3TGpuTTh5VW1vS2NjODk1S3dkdVAxSzMyZzY=',
 'D010...4B08': 'Q0ZDRDIwODQ5NUQ1NjVFRjY2RTdERkY5Rjk4NzY0REEw',
 '5221...9E32': 'KsZMV8xNzkzMzE5MTM3Xw==',
 'F119...07AF': 'REQ0QjIxRTlFRjcxRTEyOTExODNBNDZCOTEzQUU2RjIwMDAwMDAwMA==',
 '20CE...97CA': 'RDJEREVBMThGMDA2NjVDRTg2MjNFMzZCRDRFM0M3QzU3Mw==',
 '6602...8CD': 'NDNFMDE4QURGMDg2MEI0RkQ5NDFFMERDMEE1NTQwRkYzYTFhY2NhNy02ZGM2LTQ4ZjYtODI5OS0xYmJiNTJkNzk4Y2Q=',
 'F80A...2753': 'RkQ3OTRBMDdEQkQ3NEE2MEE3NkM1MDg1NzVCRjEwMURGMDUxNjc3MTFDMEQ2RDdDMzgyQzdDNTU3RDY0NDcxMSwwLDAsMCwxODI=',
 'F13F...6339': 'MzNDQUI2MzM5',
}
for k, b in vals.items():
    try:
        d = base64.b64decode(b).decode('utf-8', 'replace')
        dtype = 'hex32' if re.fullmatch(r'[0-9A-Fa-f]{32}', d) else ('hex40+' if re.fullmatch(r'[0-9A-Fa-f]{40,}', d) else ('uuid' if re.fullmatch(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}', d) else 'other'))
        log('%-22s => %-42s [%s]' % (k, d, dtype))
    except Exception as e:
        log('%-22s => ERR %s' % (k, e))

log('')
log('=== known md5 check: C81E728D9D4C2F636F067F89CC14862C = md5("1") ===')
log('=== known md5 check: CFCD208495D565EF66E7DFF9F98764DA = md5("0") ===')

log('')
log('=== apktool progress ===')
lg = os.path.join(DL, 'apks', 'zz_apktool.log')
if os.path.exists(lg):
    log(open(lg, encoding='utf-8', errors='replace').read()[-1200:])
else:
    log('no log yet')
log('running java/apktool: ')
r = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq java.exe'], capture_output=True, timeout=30)
log(r.stdout.decode('gbk', 'replace')[:600])

log('')
log('=== local pulled dbs ===')
for dbf in sorted(os.listdir(PD)):
    p = os.path.join(PD, dbf)
    if os.path.isfile(p):
        head = open(p,'rb').read(16)
        log('%-26s %10d  %s' % (dbf, os.path.getsize(p), head[:6]))
    elif os.path.isdir(p):
        try:
            fs = os.listdir(p)[:10]
            log('%-26s DIR %s' % (dbf, fs))
        except Exception as e:
            log('%-26s DIR err %s' % (dbf, e))

with open(os.path.join(DL, 'test3_decode.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')