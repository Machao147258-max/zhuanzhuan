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
adb('uiautomator', 'dump', '/data/local/tmp/z.xml')
subprocess.run([ADB, '-s', DEV, 'pull', '/data/local/tmp/z.xml', r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\z.xml'], capture_output=True)
xml = open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\z.xml', encoding='utf-8', errors='replace').read()
print('len', len(xml))
# print all nodes with bounds + clickable + class, full attr dump for bottom area (y>1400)
for m in re.finditer(r'<node[^>]*>', xml):
    s = m.group(0)
    b = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', s)
    if not b:
        continue
    x1, y1, x2, y2 = int(b.group(1)), int(b.group(2)), int(b.group(3)), int(b.group(4))
    if y1 < 400:
        continue
    txt = re.search(r'text="([^"]*)"', s)
    cls = re.search(r'class="([^"]*)"', s)
    clickable = 'clickable="true"' in s
    rid = re.search(r'resource-id="([^"]*)"', s)
    print(f'[{"C" if clickable else " "}] [{x1},{y1}][{x2},{y2}] {txt.group(1)[:40] if txt else ""} | {cls.group(1)[-20:] if cls else ""} | {rid.group(1) if rid else ""}')