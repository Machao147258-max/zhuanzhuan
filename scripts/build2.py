import subprocess, os, sys, glob, shutil

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

def wprint(s):
    try:
        print(s)
    except Exception:
        pass

WORK = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
JDK = r"D:\JAVA\jdk22\bin"
BT = r"D:\androidsdk\Sdk\build-tools\37.0.0"
ANDROID_JAR = r"D:\androidsdk\Sdk\platforms\android-34\android.jar"
SRC = r"D:\汇总\lsp模块\test\src"
OUT = os.path.join(WORK, "mod_build2")

def run(cmd, label):
    wprint(f"=== {label} ===")
    try:
        r = subprocess.run(cmd, capture_output=True, timeout=300)
    except Exception as e:
        wprint(f"EXC: {e}")
        return -1
    out = r.stdout.decode("utf-8", "replace")
    err = r.stderr.decode("utf-8", "replace")
    wprint(out[-4000:])
    wprint(err[-3000:])
    wprint(f"exit={r.returncode}")
    return r.returncode

if os.path.exists(OUT):
    shutil.rmtree(OUT)
for d in ["classes", "stub_classes", "dex"]:
    os.makedirs(os.path.join(OUT, d), exist_ok=True)

stub_srcs = [
    os.path.join(SRC, "stubs", "de", "robv", "android", "xposed", "IXposedMod.java"),
    os.path.join(SRC, "stubs", "de", "robv", "android", "xposed", "IXposedHookLoadPackage.java"),
    os.path.join(SRC, "stubs", "de", "robv", "android", "xposed", "XC_MethodHook.java"),
    os.path.join(SRC, "stubs", "de", "robv", "android", "xposed", "XposedHelpers.java"),
    os.path.join(SRC, "stubs", "de", "robv", "android", "xposed", "callbacks", "XC_LoadPackage.java"),
]
for s in stub_srcs:
    wprint(("MISSING STUB: " + s) if not os.path.exists(s) else ("stub ok: " + s))

rc = run([os.path.join(JDK, "javac.exe"), "-encoding", "UTF-8", "-source", "8", "-target", "8",
          "-d", os.path.join(OUT, "stub_classes")] + stub_srcs, "1. JAVAC STUBS")
if rc != 0:
    wprint("STUB COMPILE FAILED, abort"); sys.exit(1)
stub_cls = glob.glob(os.path.join(OUT, "stub_classes", "**", "*.class"), recursive=True)
wprint(f"stub class count: {len(stub_cls)}")
for s in stub_cls: wprint("  " + s)

mod_files = []
for root, dirs, files in os.walk(os.path.join(SRC, "com")):
    for f in files:
        if f.endswith(".java"):
            mod_files.append(os.path.join(root, f))
mod_files.sort()
wprint(f"module java files: {len(mod_files)}")

cp = ANDROID_JAR + ";" + os.path.join(OUT, "stub_classes")
rc = run([os.path.join(JDK, "javac.exe"), "-encoding", "UTF-8", "-source", "8", "-target", "8",
          "-cp", cp, "-d", os.path.join(OUT, "classes")] + mod_files, "2. JAVAC MODULE")
if rc != 0:
    wprint("MODULE COMPILE FAILED, abort"); sys.exit(1)

de_dir = os.path.join(OUT, "classes", "de")
de_files = glob.glob(os.path.join(de_dir, "**", "*.class"), recursive=True) if os.path.exists(de_dir) else []
wprint(f"=== 3. de/robv classes in module output: {len(de_files)} ===")
for df in de_files: wprint("  !! " + df)

cls_files = glob.glob(os.path.join(OUT, "classes", "com", "lsp", "universal", "**", "*.class"), recursive=True)
wprint(f"module class files: {len(cls_files)}")
if not cls_files:
    wprint("NO CLASS FILES FOR D8"); sys.exit(1)
rc = run([os.path.join(BT, "d8.bat"), "--release", "--lib", ANDROID_JAR,
          "--output", os.path.join(OUT, "dex")] + cls_files, "4. D8")
if rc != 0:
    wprint("D8 FAILED"); sys.exit(1)

dex = os.path.join(OUT, "dex", "classes.dex")
wprint("=== 5. DEX OUTPUT ===")
wprint(dex + ("  size=" + str(os.path.getsize(dex)) if os.path.exists(dex) else "  MISSING"))
if os.path.exists(dex):
    with open(dex, "rb") as f:
        data = f.read()
    wprint("has 'de/robv' bytes: " + str(b"de/robv" in data))
    wprint("has 'IXposedMod' bytes: " + str(b"IXposedMod" in data))
wprint("BUILD OK")