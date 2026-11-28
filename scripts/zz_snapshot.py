# -*- coding: utf-8 -*-
"""snapshot: zhitong UI + status + config summary + recent logcat"""
import subprocess, sys, io, time, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'

def p(cmd, t=90):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

print('===== FOCUS =====')
print(p('dumpsys window | grep -E "mCurrentFocus|mFocusedApp"'))
print('===== UI DUMP =====')
p('rm -f /data/local/tmp/ui_s.xml')
p('uiautomator dump /data/local/tmp/ui_s.xml')
xml = p('cat /data/local/tmp/ui_s.xml')
for m in re.finditer(r'<node[^>]*/?>', xml):
    n = m.group(0)
    t = re.search(r'text="([^"]*)"', n); d = re.search(r'resource-id="([^"]*)"', n)
    b = re.search(r'bounds="([^"]*)"', n)
    txt = t.group(1) if t else ''; rid = d.group(1) if d else ''; bnd = b.group(1) if b else ''
    if txt or rid:
        print('text=%r id=%r bounds=%s' % (txt, rid, bnd))
print('===== STATUS TAIL =====')
print(p('tail -25 /data/local/tmp/lsp_universal/status.txt'))
print('===== CONFIG HOOKS (zhitong) =====')
out = p('cat /data/local/tmp/lsp_universal/config.json')
try:
    cfg = __import__('json').loads(out)
    for h in cfg.get('targets', {}).get('net.unitepower.zhitong', {}).get('hooks', []):
        print('type=%s cls=%s mth=%s act=%s mock=%s' % (
            h.get('type'), h.get('className',''), h.get('methodName',''),
            h.get('action',''), h.get('mockReturnType','')))
except Exception as e:
    print('config parse fail:', e)
print('===== RECENT LOGCAT (zhitong/dialog/mock) =====')
la = p('logcat -d -t 400 2>/dev/null')
for ln in la.splitlines():
    low = ln.lower()
    if any(k in low for k in ['zhitong', 'dialog', 'mock', 'lsp-u', 'onprocess402', '账号', '禁用', '弹窗', '提示']):
        print(ln[:320])