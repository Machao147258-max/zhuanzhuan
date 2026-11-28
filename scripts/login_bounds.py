import re, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
xml = open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_login.xml', encoding='utf-8', errors='replace').read()
print('xml len:', len(xml))
# all nodes with text and bounds
for m in re.finditer(r'<node[^>]*text="([^"]*)"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
    t, x1, y1, x2, y2 = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5))
    if t.strip():
        print(f'[{x1},{y1}][{x2},{y2}] {t[:50]}')
# also classes for input fields
print('--- edittext/resource-id nodes ---')
for m in re.finditer(r'<node[^>]*class="([^"]*(?:EditText|Button|TextView)[^"]*)"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"[^>]*/?>', xml):
    c, x1, y1, x2, y2 = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5))
    print(f'[{x1},{y1}][{x2},{y2}] {c[-40:]}')