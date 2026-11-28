import zipfile, re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
p = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz.apk'
z = zipfile.ZipFile(p)
mf = z.read('AndroidManifest.xml')
# UTF-16LE decode search
u16 = mf.decode('utf-16-le', errors='replace')
hits16 = re.findall(r'[\x20-\x7e]{4,}', u16)
print('=== utf16 strings with wuba/zhuan ===')
seen = set()
for s in hits16:
    if ('wuba' in s.lower() or 'zhuan' in s.lower()) and s not in seen:
        seen.add(s)
        print(repr(s))
print('=== all package-ish utf16 (first 40) ===')
cnt = 0
for s in hits16:
    if ('com.' in s or 'version' in s.lower() or 'package' in s.lower()):
        print(repr(s))
        cnt += 1
        if cnt >= 40: break
print('=== utf8 top ===')
u8 = mf.decode('utf-8', errors='replace')
cnt = 0
for s in re.findall(r'[\x20-\x7e]{4,}', u8):
    if 'wuba' in s.lower() or 'zhuan' in s.lower():
        print(repr(s)); cnt += 1
        if cnt >= 30: break