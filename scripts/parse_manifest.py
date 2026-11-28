import zipfile, re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
p = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz.apk'
z = zipfile.ZipFile(p)
names = z.namelist()
print('entries:', len(names))
mf = z.read('AndroidManifest.xml')
# binary xml: dump printable strings
strs = re.findall(rb'[\x20-\x7e]{5,}', mf)
dec = [s.decode('ascii', 'replace') for s in strs]
cand = [s for s in dec if any(k in s for k in ('.wuba','.zhuan','com.','versionName','versionCode','package'))]
for s in cand[:60]:
    print(s)
print('=== top-level interesting ===')
for s in dec[:200]:
    if 'wuba' in s or 'zhuan' in s.lower() or 'zz' == s.lower() or '版本' in s:
        print(repr(s))