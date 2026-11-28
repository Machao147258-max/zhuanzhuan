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

# swipe up 3 times to trigger feed
for i in range(3):
    adb('input', 'swipe', '720', '1400', '720', '400', '300')
    time.sleep(4)
# screenshot
print(adb('screencap', '-p', '/data/local/tmp/zz_feed.png').strip()[:80])
import subprocess as sp
r = sp.run([ADB, '-s', DEV, 'pull', '/data/local/tmp/zz_feed.png', r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_feed.png'], capture_output=True)
print('pull:', r.stdout.decode('utf-8', errors='replace').strip(), r.stderr.decode('utf-8', errors='replace').strip()[:100])
# dump UI
print(adb('uiautomator', 'dump', '/data/local/tmp/zz_feed.xml').strip()[:80])
r2 = sp.run([ADB, '-s', DEV, 'pull', '/data/local/tmp/zz_feed.xml', r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_feed.xml'], capture_output=True)
print('pull xml:', r2.stdout.decode('utf-8', errors='replace').strip())
# fresh captured
l = adb('cat', '/data/local/tmp/lsp_universal/logs/com.wuba.zhuanzhuan_captured.txt')
with open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\captured_zz_feed.txt', 'w', encoding='utf-8') as f:
    f.write(l)
print('captured bytes now:', len(l))
import re
for kw in ['mycontinenthomepage', 'simplepost', 'infodetail', 'recommend', 'goods', 'feed', 'homepage', 'explosure']:
    print(f'{kw}: {len(re.findall(re.escape(kw), l))}')