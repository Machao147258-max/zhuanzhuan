import io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
base = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
sm = os.path.join(base, 'zz_apktool_smali')
print('smali exists:', os.path.exists(sm))
hits = []
for root, dirs, files in os.walk(sm):
    for f in files:
        if not f.endswith('.smali'):
            continue
        p = os.path.join(root, f)
        lf = f.lower()
        if 'publicpreferences' in lf or 'mmkv' in lf or 'coofee' in lf:
            hits.append(p)
print('classes:', len(hits))
for h in hits[:40]:
    print(' ', h)