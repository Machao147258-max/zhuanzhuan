import subprocess, sys, io, time, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
DEV = '127.0.0.1:16480'
def adb(*args, timeout=120):
    try:
        r = subprocess.run([ADB, '-s', DEV, 'shell', *args], capture_output=True, text=False, timeout=timeout)
        return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')
    except Exception as e:
        return f'ERR {e}'
# alive check
ps = adb('ps', '-A', '-o', 'PID,NAME')
zz = [x for x in ps.splitlines() if 'wuba.zhuanzhuan' in x]
print('zz procs:', zz)
# crash buffer
cr = adb('logcat', '-b', 'crash', '-d', '-t', '80')
open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\crash_final.txt', 'wb').write(cr.encode('utf-16-le'))
print('crash buffer len:', len(cr))
# final UI dump
adb('uiautomator', 'dump', '/data/local/tmp/zf.xml', timeout=60)
subprocess.run([ADB, '-s', DEV, 'pull', '/data/local/tmp/zf.xml', r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zf.xml'], capture_output=True)
xml = open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zf.xml', encoding='utf-8', errors='replace').read()
print('--- final UI ---')
for m in re.finditer(r'<node[^>]*text="([^"]*)"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
    t, x1, y1, x2, y2 = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5))
    if t.strip():
        print(f'[{x1},{y1}][{x2},{y2}] {t[:60]}')
# final screenshot
adb('screencap', '-p', '/data/local/tmp/zz_final3.png')
subprocess.run([ADB, '-s', DEV, 'pull', '/data/local/tmp/zz_final3.png', r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_final3.png'], capture_output=True)
print('png saved')