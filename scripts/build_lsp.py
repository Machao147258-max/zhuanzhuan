# -*- coding: utf-8 -*-
import subprocess, os, sys, shutil, zipfile, glob
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.stderr.reconfigure(encoding='utf-8', errors='replace')

ROOT = r'D:\汇总\lsp模块\test'
SRC  = os.path.join(ROOT, 'src')
STUB = os.path.join(ROOT, 'src', 'stubs')
OUT  = os.path.join(ROOT, 'build')
CLS  = os.path.join(OUT, 'classes')
DEXOUT = os.path.join(OUT, 'dex')
APK_IN = os.path.join(ROOT, 'module_new.apk')
APK_OUT = os.path.join(ROOT, 'module_new_fresco.apk')
ALIGNED = os.path.join(ROOT, 'module_new_fresco_aligned.apk')

JAVAC = r'D:\JAVA\jdk22\bin\javac.exe'
ANDROID_JAR = r'D:\AndroidSDK\Sdk\platforms\android-34\android.jar'
D8  = os.path.join(r'D:\AndroidSDK\Sdk\build-tools', '36.1.0', 'd8.bat')
ZIPALIGN = os.path.join(r'D:\AndroidSDK\Sdk\build-tools', '36.1.0', 'zipalign.exe')
APKSIGNER = os.path.join(r'D:\AndroidSDK\Sdk\build-tools', '36.1.0', 'apksigner.bat')
SIGNKEY_DIR = os.path.join(ROOT, 'signkey')
KEYSTORE = os.path.join(SIGNKEY_DIR, 'lsp.keystore')

def run(cmd, cwd=None):
    print('RUN:', ' '.join(cmd) if isinstance(cmd, list) else cmd)
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.stdout: print(r.stdout[-4000:])
    if r.stderr: print('STDERR:', r.stderr[-4000:])
    if r.returncode != 0:
        print('!! returncode', r.returncode)
    return r.returncode

# 1. 先编译 stubs 到独立目录（仅作编译 classpath，绝不打包进 dex）
STUBOUT = os.path.join(OUT, 'stub_classes')
if os.path.isdir(STUBOUT): shutil.rmtree(STUBOUT)
os.makedirs(STUBOUT, exist_ok=True)
stub_srcs = []
for root, _, files in os.walk(STUB):
    for f in files:
        if f.endswith('.java'):
            stub_srcs.append(os.path.join(root, f))
print('STUB count:', len(stub_srcs))
r = run([JAVAC, '-encoding', 'UTF-8', '-source', '8', '-target', '8',
         '-cp', ANDROID_JAR, '-d', STUBOUT] + stub_srcs)
if r != 0:
    sys.exit('STUB JAVAC FAILED')

# 2. 编译业务源码（classpath = android.jar + stub_classes；stubs 不进 dex）
srcs = []
for root, _, files in os.walk(SRC):
    # 排除 stubs 目录本身
    if os.path.abspath(root).startswith(os.path.abspath(STUB)):
        continue
    for f in files:
        if f.endswith('.java'):
            srcs.append(os.path.join(root, f))
print('SRC count:', len(srcs))
if os.path.isdir(CLS): shutil.rmtree(CLS)
os.makedirs(CLS, exist_ok=True)

cp = ANDROID_JAR + os.pathsep + STUBOUT
r = run([JAVAC, '-encoding', 'UTF-8', '-source', '8', '-target', '8',
         '-cp', cp, '-d', CLS] + srcs)
if r != 0:
    sys.exit('JAVAC FAILED')

# 2.5 防御性移除误入 classes 的 stub 类（双保险）
for root, _, files in os.walk(os.path.join(CLS, 'de')):
    for f in files:
        if f.endswith('.class'):
            fp = os.path.join(root, f)
            os.remove(fp)
            print('REMOVED stub class:', os.path.relpath(fp, CLS))

# 3. d8
if os.path.isdir(DEXOUT): shutil.rmtree(DEXOUT)
os.makedirs(DEXOUT, exist_ok=True)
cls_files = glob.glob(os.path.join(CLS, '**', '*.class'), recursive=True)
print('CLASS count:', len(cls_files))
r = run([D8, '--release', '--output', DEXOUT, '--lib', ANDROID_JAR] + cls_files)
if r != 0:
    sys.exit('D8 FAILED')

dex = os.path.join(DEXOUT, 'classes.dex')
print('DEX size:', os.path.getsize(dex))

# 3. 更新 APK: 用 module_new.apk 作为模板，替换 classes.dex
if os.path.exists(APK_OUT): os.remove(APK_OUT)
if os.path.exists(ALIGNED): os.remove(ALIGNED)
with zipfile.ZipFile(APK_IN, 'r') as zin, zipfile.ZipFile(APK_OUT, 'w', zipfile.ZIP_DEFLATED) as zout:
    for item in zin.infolist():
        data = zin.read(item.filename)
        if item.filename == 'classes.dex':
            data = open(dex, 'rb').read()
        zout.writestr(item, data)
        # 原 META-INF 签名文件移除（APK 内容变更需重签）
print('APK template OK')

# 4. zipalign
r = run([ZIPALIGN, '-f', '4', APK_OUT, ALIGNED])
if r != 0: sys.exit('ZIPALIGN FAILED')

# 5. 签名（本机 debug keystore）
KEYSTORE = os.path.join(os.path.expanduser('~'), '.android', 'debug.keystore')
if not os.path.exists(KEYSTORE):
    print('KEYSTORE missing:', KEYSTORE)
    sys.exit('NO KEYSTORE')
r = run([APKSIGNER, 'sign', '--ks', KEYSTORE, '--ks-key-alias', 'androiddebugkey',
         '--ks-pass', 'pass:android', '--key-pass', 'pass:android',
         '--out', os.path.join(ROOT, 'module_new_signed.apk'), ALIGNED])
if r != 0: sys.exit('SIGN FAILED')
print('DONE ->', os.path.join(ROOT, 'module_new_signed.apk'))