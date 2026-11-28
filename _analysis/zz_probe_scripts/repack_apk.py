import zipfile, shutil, os, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
SRC = r"F:\apk逆向,测试\转转\com.wuba.zhuanzhuan_12.13.0.apk"
TMP = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6\zz_arm64.apk"
OUT = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6\zz_arm64_signed.apk"
ZIPALIGN = r"D:\androidsdk\Sdk\build-tools\37.0.0\zipalign.exe"
APKSIGNER = r"D:\androidsdk\Sdk\build-tools\37.0.0\apksigner.bat"

with zipfile.ZipFile(SRC) as zin, zipfile.ZipFile(TMP, 'w', zipfile.ZIP_DEFLATED) as zout:
    for item in zin.infolist():
        data = zin.read(item.filename)
        name = item.filename
        if name.startswith('lib/armeabi-v7a/'):
            name = 'lib/arm64-v8a/' + name[len('lib/armeabi-v7a/'):]
        zi = zipfile.ZipInfo(name, date_time=item.date_time)
        zi.external_attr = item.external_attr
        zi.compress_type = zipfile.ZIP_DEFLATED
        zout.writestr(zi, data)
print('repacked:', os.path.getsize(TMP))

r = subprocess.run([ZIPALIGN, '-f', '4', TMP, 'zz_aligned.apk'], capture_output=True, cwd=r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6", encoding='utf-8', errors='replace')
print('zipalign rc=', r.returncode, r.stdout[-200:], r.stderr[-200:])
ALIGNED = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6\zz_aligned.apk"
# debug keystore: keytool -genkey ... or use apksigner --ks debug. Generate if missing
KS = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6\debug.keystore"
if not os.path.exists(KS):
    r = subprocess.run(['keytool', '-genkeypair', '-v', '-keystore', KS, '-alias', 'androiddebugkey',
                        '-keyalg', 'RSA', '-keysize', '2048', '-validity', '10000',
                        '-storepass', 'android', '-keypass', 'android', '-dname', 'CN=Android Debug,O=Android,C=US'],
                       capture_output=True, encoding='utf-8', errors='replace')
    print('keytool rc=', r.returncode, r.stdout[-100:], r.stderr[-200:])
r = subprocess.run([APKSIGNER, 'sign', '--ks', KS, '--ks-pass', 'pass:android', '--key-pass', 'pass:android',
                    '--out', OUT, ALIGNED], capture_output=True, encoding='utf-8', errors='replace')
print('apksigner rc=', r.returncode)
print((r.stdout or '')[-300:], (r.stderr or '')[-300:])
print('OUT size:', os.path.getsize(OUT) if os.path.exists(OUT) else 'MISSING')