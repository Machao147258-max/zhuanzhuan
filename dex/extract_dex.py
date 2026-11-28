import zipfile, os

apk = r"D:\dwonload\com.wuba.zhuanzhuan_12.13.0.apk"
out = r"F:\apk逆向,测试\转转\dex"
os.makedirs(out, exist_ok=True)

z = zipfile.ZipFile(apk)
picked = [n for n in z.namelist()
          if n.startswith("classes") and n.endswith(".dex")]
for n in picked:
    with z.open(n) as f, open(os.path.join(out, os.path.basename(n)), "wb") as o:
        o.write(f.read())
    print("extracted", n)

# raw binary manifest for later external parse
with z.open("AndroidManifest.xml") as f, open(r"F:\apk逆向,测试\转转\dex\AndroidManifest.bin", "wb") as o:
    o.write(f.read())
print("extracted AndroidManifest.bin")