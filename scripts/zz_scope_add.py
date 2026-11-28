# -*- coding: utf-8 -*-
"""insert zhitong into scope, force-stop & restart, check status"""
import subprocess, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'

def sh(cmd, t=40):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

DB = '/data/adb/lspd/config/modules_config.db'
print(sh('su -c "sqlite3 %s \\"INSERT OR IGNORE INTO scope(mid,app_pkg_name,user_id) VALUES(146,\'net.unitepower.zhitong\',0);\\""' % DB))
print('--- verify ---')
print(sh('su -c "sqlite3 %s \\"SELECT * FROM scope WHERE mid=146;\\""' % DB))
# force stop zhitong
print('--- force-stop ---')
print(sh('am force-stop net.unitepower.zhitong'))
time.sleep(2)
# restart app
print('--- start ---')
print(sh('monkey -p net.unitepower.zhitong -c android.intent.category.LAUNCHER 1'))
time.sleep(6)
print('--- status.txt ---')
print(sh('cat /data/local/tmp/lsp_universal/status.txt'))
print('--- ps ---')
print(sh('ps -A | grep -E "zhitong|lsp"'))