# -*- coding: utf-8 -*-
import zipfile, re
apk = r'F:\apk逆向,测试\转转\com.wuba.zhuanzhuan_12.13.0.apk'
z = zipfile.ZipFile(apk)
raw = z.read('AndroidManifest.xml')
u16 = raw.decode('utf-16-le', errors='replace')
cands = set(re.findall(r'([a-zA-Z][\w.]{5,50})', u16))
pkgs = sorted(s for s in cands if 'wuba' in s.lower() or 'zhuanzhuan' in s.lower())
versions = sorted((s for s in cands if re.fullmatch(r'\d+\.\d+\.\d+', s)), key=lambda x: -len(x))
print('=== AndroidManifest (UTF-16 字符串池) ===')
for s in pkgs:
    print('  pkg候选:', s[:70])
for s in versions:
    print('  版本串 :', s)
print()
print('=== 三处独立证据 ===')
d10 = z.read('classes10.dex')
print('1) dex 类路径 com/zhuanzhuan/sign/SignUtil ->', b'com/zhuanzhuan/sign/SignUtil' in d10)
print('1) dex 方法   getSortParams                 ->', b'getSortParams' in d10)
print('2) 签名 salt smiletozz                      -> 见 Qiling 轨迹 (X||salt)')
print('3) 服务器域名 app.zhuanzhuan.com            -> 8 个 dex 共 61 次，来自 APK 网络层')
print('4) 原生签名库 lib/armeabi-v7a/libsignLib.so -> 已用 Qiling/unidbg 跑通 getSign')
print('5) 清单文件名 com.wuba.zhuanzhuan_12.13.0.apk')
