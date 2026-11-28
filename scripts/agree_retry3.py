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
# hide keyboard
adb('input', 'keyevent', '111')  # ESC
time.sleep(1)
adb('input', 'keyevent', '4')    # BACK
time.sleep(1)
# re-dump to get current dialog pos
adb('uiautomator', 'dump', '/data/local/tmp/zz_l5.xml')
subprocess.run([ADB, '-s', DEV, 'pull', '/data/local/tmp/zz_l5.xml', r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_l5.xml'], capture_output=True)
xml = open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_l5.xml', encoding='utf-8', errors='replace').read()
for m in re.finditer(r'<node[^>]*text="([^"]*)"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
    t, x1, y1, x2, y2 = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5))
    if t.strip():
        print(f'[{x1},{y1}][{x2},{y2}] {t[:60]}')
# tap 同意 if present
if '同意' in xml:
    m = re.search(r'text="同意"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml)
    if m:
        cx = (int(m.group(1)) + int(m.group(3))) // 2
        cy = (int(m.group(2)) + int(m.group(4))) // 2
        print(f'tapping 同意 at ({cx},{cy})')
        adb('input', 'tap', str(cx), str(cy))
        time.sleep(3)
# dump again
adb('uiautomator', 'dump', '/data/local/tmp/zz_l6.xml')
subprocess.run([ADB, '-s', DEV, 'pull', '/data/local/tmp/zz_l6.xml', r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_l6.xml'], capture_output=True)
xml6 = open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_l6.xml', encoding='utf-8', errors='replace').read()
print('--- after agree tap ---')
for m in re.finditer(r'<node[^>]*text="([^"]*)"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml6):
    t, x1, y1, x2, y2 = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5))
    if t.strip():
        print(f'[{x1},{y1}][{x2},{y2}] {t[:60]}')