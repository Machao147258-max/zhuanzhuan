# -*- coding: utf-8 -*-
"""检查 zz_official_1219.apk 的 ABI 与关键 native 库 + 下载解压 frida-server x86_64"""
import zipfile, collections, sys, urllib.request, lzma, os
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
APK = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6\zz_official_1219.apk"
WS = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"

z = zipfile.ZipFile(APK)
names = z.namelist()
so_abis = collections.Counter(n.split('/')[1] for n in names if n.startswith('lib/') and n.endswith('.so'))
print("APK size:", os.path.getsize(APK))
print("ABI counts:", dict(so_abis))
print("key libs:", [n for n in names if any(k in n.lower() for k in ('sign','encrypt','conceal'))])

# 检查是否存在 x86_64 lib
x64 = [n for n in names if n.startswith('lib/x86_64/') and '/lib' in n]
print("x86_64 libs count:", len(x64), x64[:10])

# 下载 frida-server x86_64 17.11.0
url = "https://github.com/frida/frida/releases/download/17.11.0/frida-server-17.11.0-android-x86_64.xz"
dst_xz = os.path.join(WS, "frida-server.xz")
dst = os.path.join(WS, "frida-server")
if os.path.exists(dst) and os.path.getsize(dst) > 1000000:
    print("frida-server exists", os.path.getsize(dst))
else:
    try:
        print("downloading", url)
        urllib.request.urlretrieve(url, dst_xz)
        data = lzma.open(dst_xz).read()
        open(dst, 'wb').write(data)
        print("frida-server decompressed:", len(data))
    except Exception as e:
        print("download fail:", type(e).__name__, e)

# 备选：也下载 arm64 fallback？不需要——模拟器 x86_64