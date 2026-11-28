import subprocess, os, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

WORK = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
UD = os.path.join(WORK, "unidbg")
CP_FILE = os.path.join(UD, "classpath.txt")
CLS = os.path.join(UD, "classes")
os.makedirs(CLS, exist_ok=True)

# read as UTF-8 first (paths contain Chinese), fallback GBK
for enc in ("utf-8-sig", "utf-8", "gbk"):
    try:
        with open(CP_FILE, "r", encoding=enc) as f:
            cp = f.read()
        # heuristic: correct decode will contain 逆向工具
        ok = False
        for probe in ("D:\\逆", "unidbg"):
            if probe in cp:
                ok = True
                break
        if ok:
            # verify no mojibake for target jars
            import re
            m = re.findall(r"D:\\[^;]+?unidbg[^;]+?\.jar", cp)
            good = sum(1 for p in m if os.path.exists(p))
            if good >= 3:
                print("enc ok:", enc, "jars found:", good, "/", len(m))
                break
            print("enc", enc, "jars found", good, "/", len(m), "- continue")
    except Exception as e:
        print("try", enc, "fail", e)

entries = [e.strip() for e in cp.replace(";", "\n").split("\n") if e.strip()]
CP = ";".join(entries)
print("CP entries:", len(entries))
missing = [e for e in entries if not os.path.exists(e)]
for e in missing:
    print("  MISSING:", e)
print("missing count:", len(missing))

JAVA = r"D:\JAVA\jdk22\bin"
src = os.path.join(UD, "KeyGenEmu.java")
out = os.path.join(CLS, "KeyGenEmu.class")
cmd_compile = [os.path.join(JAVA, "javac.exe"), "-encoding", "UTF-8", "-cp", CP, "-d", CLS, src]
print("COMPILE start")
r = subprocess.run(cmd_compile, capture_output=True)
err = r.stderr.decode("utf-8", "replace")
print(err[-3000:] if err else "no stderr")
print("compile exit:", r.returncode)

if r.returncode == 0 and os.path.exists(out):
    keylen = sys.argv[1] if len(sys.argv) > 1 else "32"
    trace = sys.argv[2] if len(sys.argv) > 2 else ""
    cmd_run = [os.path.join(JAVA, "java.exe"), "-Dfile.encoding=UTF-8", "-cp", CP + ";" + CLS, "KeyGenEmu", keylen] + ([trace] if trace else [])
    print("RUN keylen=", keylen)
    r2 = subprocess.run(cmd_run, capture_output=True, timeout=180)
    so = r2.stdout.decode("utf-8", "replace")
    se = r2.stderr.decode("utf-8", "replace")
    print(so[-6000:])
    print("STDERR tail:")
    print(se[-3000:] if se else "none")
    print("run exit:", r2.returncode)