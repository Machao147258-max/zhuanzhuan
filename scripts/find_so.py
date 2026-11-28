import zipfile, os, glob

WORK = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
cands = glob.glob(os.path.join(WORK, "*.apk"))
print("APKs:", cands)
for apk in cands:
    try:
        z = zipfile.ZipFile(apk)
        names = z.namelist()
        hits = [n for n in names if any(k in n.lower() for k in ["conceal", "encryptlog", "signlib"])]
        print(f"\n[{apk}] total={len(names)} hits:")
        for h in hits:
            print("  ", h)
    except Exception as e:
        print("ERR", apk, e)