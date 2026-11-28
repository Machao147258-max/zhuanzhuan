# -*- coding: utf-8 -*-
"""identify pid 36580 (8082) + 14928 (8081); bring zz fg; capture 60s of network activity + failures"""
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

log('=== host processes for 8082/8081 (tasklist) ===')
for pid in ('36580', '14928'):
    try:
        r = subprocess.run(['tasklist', '/FI', 'PID eq %s' % pid, '/FO', 'LIST'], capture_output=True, timeout=20)
        log('-- pid %s --' % pid)
        log(r.stdout.decode('gbk', errors='replace').strip() or '(none)')
    except Exception as e:
        log('tasklist fail %s: %s' % (pid, e))

log('=== device time vs host ===')
try:
    r = subprocess.run(['powershell', '-NoProfile', '-Command', 'Get-Date -Format "yyyy-MM-dd HH:mm:ss"'], capture_output=True, timeout=15)
    log('host: ' + r.stdout.decode('utf-8', errors='replace').strip())
except Exception as e:
    log('host time fail')
log('dev : ' + p('date "+%Y-%m-%d %H:%M:%S"'))

# bring zz to foreground
log('=== launch zhuanzhuan foreground ===')
p('monkey -p com.wuba.zhuanzhuan -c android.intent.category.LAUNCHER 1')
time.sleep(8)
log('focus: ' + p('dumpsys window 2>/dev/null | grep -iE "mCurrentFocus"'))
log('pid: ' + p('pidof com.wuba.zhuanzhuan'))

# capture 30s of LSP-U net + errors
log('=== capture 35s net/error stream ===')
logcat_proc = subprocess.Popen([ADB, '-s', D, 'logcat', '-v', 'time'],
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
buf = []
end = time.time() + 35
while time.time() < end:
    try:
        line = logcat_proc.stdout.readline().decode('utf-8', errors='replace')
    except Exception:
        break
    if not line:
        time.sleep(0.2)
        continue
    if re.search(r'6233|zhuanzhuan', line) and re.search(r'NetCap|okhttp|Socket|Connect|TLS|SSL|IOException|Timeout|UnknownHost|404|500|502|504|VectorLegacy|OkHttpClient not found', line):
        buf.append(line.rstrip())
    if re.search(r'VectorLegacyBridge.*(Exception|Timeout|failed)', line):
        buf.append('!! ' + line.rstrip())
try:
    logcat_proc.kill()
except Exception:
    pass
log('\n'.join(buf[-60:]) if buf else '(no matching lines captured)')

with open(os.path.join(DL, 'test2_proxy3.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')