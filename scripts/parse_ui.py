import sys, re, codecs
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
raw = sys.stdin.buffer.read()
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