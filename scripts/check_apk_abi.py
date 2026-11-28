# -*- coding: utf-8 -*-
import zipfile, collections, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
APK = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz12185_base.apk"
z = zipfile.ZipFile(APK)
names = z.namelist()
so = [n for n in names if n.endswith('.so')]
abidirs = sorted(set(n.split('/')[1] for n in names if n.startswith('lib/')))
print("ABI dirs:", abidirs)
c = collections.Counter(n.split('/')[1] for n in so)
print("so per abi:", dict(c))
print("total so:", len(so))
for key in ('signLib', 'encryptlog', 'imagepipeline'):
    hits = [n for n in so if key.lower() in n.lower()]
    print(key, "->", hits)
# 检查 lib/arm 下是否有 x86 替代
for d in abidirs:
    sub = [n for n in so if n.startswith('lib/' + d + '/')]
    print(d, "sample:", sub[:5])