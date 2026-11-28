import zipfile, os

APK = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz12185_base.apk"
OUT = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_so"
os.makedirs(OUT, exist_ok=True)
z = zipfile.ZipFile(APK)
targets = [n for n in z.namelist() if any(k in n for k in ["libconceal.so", "libencryptlog.so", "libsignLib.so"])]
print("targets:", targets)
for n in targets:
    data = z.read(n)
    fn = os.path.join(OUT, os.path.basename(n))
    open(fn, "wb").write(data)
    print("saved", fn, len(data))
# check ELF magic & arch
for fn in os.listdir(OUT):
    p = os.path.join(OUT, fn)
    with open(p, "rb") as f:
        h = f.read(20)
    print(fn, "magic", h[:4].hex(), "class", h[4], "data", h[5], "e_machine", int.from_bytes(h[18:20], "little"))