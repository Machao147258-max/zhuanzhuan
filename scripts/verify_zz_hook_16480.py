import subprocess, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
DEV = '127.0.0.1:16480'
def adb(*args, timeout=90):
    try:
        r = subprocess.run([ADB, '-s', DEV, 'shell', *args], capture_output=True, text=False, timeout=timeout)
        return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')
    except Exception as e:
        return f'ERR {e}'

# 1. verify db scope via sqlite3 on device (if available) or re-pull
d = adb('which', 'sqlite3').strip()
print('device sqlite3:', d)
out = adb('cat', '/data/adb/lspd/config/modules_config.db') if d == '' else ''
if d != '':
    print(adb('sqlite3', '/data/adb/lspd/config/modules_config.db', "'SELECT mid,app_pkg_name,user_id FROM scope'"))
else:
    # re-pull and check locally
    subprocess.run([ADB, '-s', DEV, 'pull', '/data/adb/lspd/config/modules_config.db', r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\lspd_now.db'], capture_output=True)
    import sqlite3
    con = sqlite3.connect(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\lspd_now.db')
    cur = con.cursor()
    cur.execute('SELECT mid,app_pkg_name,user_id FROM scope')
    print('scope:', cur.fetchall())
    cur.execute('SELECT mid,module_pkg_name,enabled FROM modules')
    print('modules:', cur.fetchall())
    con.close()

# 2. force-stop + restart zhuanzhuan
print('--- restart zz ---')
print(adb('am', 'force-stop', 'com.wuba.zhuanzhuan').strip())
time.sleep(2)
print(adb('am', 'start', '-n', 'com.wuba.zhuanzhuan/.presentation.view.activity.LaunchActivity').strip())
time.sleep(20)
print('--- ps ---')
print(adb('ps', '-A', '-o', 'PID,NAME') and '')
import re
ps = adb('ps', '-A', '-o', 'PID,NAME')
print('\n'.join(l for l in ps.splitlines() if 'wuba' in l or 'zhuan' in l))
print('--- status tail ---')
print(adb('tail', '-15', '/data/local/tmp/lsp_universal/status.txt').strip())