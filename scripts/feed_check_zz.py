import subprocess, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
DEV = '127.0.0.1:16480'
def adb(*args, timeout=60):
    try:
        r = subprocess.run([ADB, '-s', DEV, 'shell', *args], capture_output=True, text=False, timeout=timeout)
        return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')
    except Exception as e:
        return f'ERR {e}'

time.sleep(15)
# pull captured log for analysis of key endpoints
base = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
l = adb('cat', '/data/local/tmp/lsp_universal/logs/com.wuba.zhuanzhuan_captured.txt')
with open(base + r'\captured_zz_1908.txt', 'w', encoding='utf-8') as f:
    f.write(l)
print('captured bytes:', len(l))
import re
endpoints = {}
for m in re.finditer(r'\[NetCap\]\[(CHAIN-FINAL|RESP|RESP-BODY)\]\s*(?:code=\d+\s*)?(https?://[^\s]+)', l):
    ep = m.group(2)
    host = re.match(r'https?://([^/]+)', ep).group(1)
    endpoints[host] = endpoints.get(host, 0) + 1
print('endpoints:')
for k, v in sorted(endpoints.items(), key=lambda x: -x[1]):
    print(f'  {v:6d} {k}')
# specific: mycontinenthomepage / feed
for kw in ['mycontinenthomepage', 'cbchomepagetabinfo', 'explosuregoods', 'infodetail']:
    cnt = len(re.findall(re.escape(kw), l))
    print(f'{kw}: {cnt}')
# is RESP-BODY present for feed?
idx = l.find('mycontinenthomepage')
if idx >= 0:
    print('--- context around mycontinenthomepage ---')
    print(l[idx-200:idx+500])
# screenshot
print(adb('screencap', '-p', '/data/local/tmp/zz_now.png').strip()[:80])
print(adb('pull', '/data/local/tmp/zz_now.png', base.replace('\\','/') + '/zz_now.png').strip()[:60])