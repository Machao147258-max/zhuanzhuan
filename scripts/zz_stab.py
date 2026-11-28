# -*- coding: utf-8 -*-
"""stability check: trigger refresh/tab switch, confirm no SSL errors over 25s, dialog mock still active"""
import subprocess, sys, io, os, time, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def p(cmd, t=40):
    r = subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

out = []
log = out.append

# trigger pull-refresh-ish: send back key won't help; tap search area then back, and scroll
log('=== trigger interactions ===')
p('input keyevent 4')  # back (cancels any overlay)
time.sleep(2)
# tap on "搜索" input region to open search suggest -> generates network calls
p('input tap 400 200')
time.sleep(5)
p('input keyevent 4')
time.sleep(2)

log('=== 25s stream: SSL/connect errors vs requests ===')
proc = subprocess.Popen([ADB, '-s', D, 'logcat', '-v', 'time'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
buf = []
end = time.time() + 25
while time.time() < end:
    try:
        line = proc.stdout.readline().decode('utf-8', errors='replace')
    except Exception:
        break
    if not line:
        time.sleep(0.2); continue
    if re.search(r'SSLHandshake|SocketTimeout|ConnectException|connection closed|EOFException|UnknownHost|failed to connect', line):
        buf.append('ERR ' + line.rstrip())
    if re.search(r'LSP-U.*\[NetCap\]\[(REQ|CHAIN-FINAL)\]', line):
        buf.append('NET ' + line.rstrip()[:180])
    if re.search(r'LSP-U.*\[MOCK\]', line):
        buf.append('MOCK ' + line.rstrip()[:180])
try:
    proc.kill()
except Exception:
    pass
log('\n'.join(buf[-50:]) if buf else '(no matching lines)')

nerr = sum(1 for b in buf if b.startswith('ERR'))
nnet = sum(1 for b in buf if b.startswith('NET'))
nmock = sum(1 for b in buf if b.startswith('MOCK'))
log('=== counts: err=%d net=%d mock=%d ===' % (nerr, nnet, nmock))

log('=== focus still zz? ===')
log(p('dumpsys window 2>/dev/null | grep -iE "mCurrentFocus"'))

with open(os.path.join(DL, 'test2_proxyfix2.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')