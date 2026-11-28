import sys, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
path = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\window_dump.xml'
raw = open(path, 'rb').read()
for enc in ('utf-16', 'utf-16-le', 'utf-8'):
    try:
        d = raw.decode(enc)
        if '<' in d and 'node' in d:
            break
    except Exception:
        continue
txts = re.findall(r'text="([^"]*)"', d)
descs = re.findall(r'content-desc="([^"]*)"', d)
print('TEXT NODES:', len(txts))
for t in txts:
    if t.strip():
        print('TEXT:', repr(t))
print('---DESC---')
for t in descs:
    if t.strip():
        print('DESC:', repr(t))