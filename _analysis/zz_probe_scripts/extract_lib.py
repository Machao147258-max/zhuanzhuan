import zipfile, os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
APK = r"F:\apk逆向,测试\转转\com.wuba.zhuanzhuan_12.13.0.apk"
OUT = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6"
z = zipfile.ZipFile(APK)
libs = [n for n in z.namelist() if n.startswith('lib/') and ('sign' in n.lower() or 'crypt' in n.lower() or 'sec' in n.lower())]
print('crypto libs:', libs)
for n in libs:
    data = z.read(n)
    fn = os.path.join(OUT, os.path.basename(n))
    open(fn, 'wb').write(data)
    print('saved', fn, len(data))
# 也列出全部 lib 看看
alllibs = set(n.split('/')[2] for n in z.namelist() if n.startswith('lib/armeabi-v7a/'))
print('total libs:', len(alllibs))
print(sorted(alllibs))