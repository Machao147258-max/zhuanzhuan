# -*- coding: utf-8 -*-
"""Pull zhuanzhuan captured log + analyze key patterns (SQL, prefs, sign, http)."""
import subprocess, io, sys, time, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ADB = r"D:\androidsdk\Sdk\platform-tools\adb.exe"
W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
def adb(a, t=120):
    try:
        r = subprocess.run([ADB, "-s", "127.0.0.1:16416"] + a, capture_output=True, timeout=t)
        return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
    except Exception:
        return -1, "", "exc"
adb(["connect", "127.0.0.1:16416"])
dst = os.path.join(W, "dynharvest", "zz_captured_live.txt")
r = subprocess.run([ADB, "-s", "127.0.0.1:16416", "pull", "/data/local/tmp/lsp_universal/logs/com.wuba.zhuanzhuan_captured.txt", dst], capture_output=True, timeout=180)
print("[pull]", r.returncode, dst)
if r.returncode != 0:
    print(r.stderr.decode("utf-8", "replace")[:300])
    sys.exit(0)
txt = open(dst, encoding="utf-8", errors="replace").read()
print("[lines]", len(txt.splitlines()))
# pattern analysis
pats = {
  "SQL": r'(CREATE TABLE|SELECT |INSERT INTO|UPDATE |DELETE FROM|select |insert into|drop table|ALTER TABLE|pragma |PRAGMA )',
  "PREF": r'(SharedPreferencesImpl\.getString|EditorImpl\.putString|getString\(|putString\()',
  "SIGN": r'(SignUtil|getSign|Signature\.toByteArray|sign=)',
  "HTTP": r'(okhttp|Request\.Builder|\.build\(\)|https?://)',
  "CLJM": r'(cl_jm|gdapi|a5b\.cc|SecuritySDK)',
  "TOKEN": r'(token|Token|TOKEN|session|Session|uuid|UUID|deviceId|DeviceId|device_id|mac|Mac)',
}
counts = {}
for k, p in pats.items():
    ms = re.findall(p, txt)
    counts[k] = len(ms)
print("[pattern counts]", counts)
# sample interesting lines
samples = {}
for k in ["SIGN", "SQL", "HTTP"]:
    found = []
    for line in txt.splitlines():
        if re.search(pats[k], line):
            found.append(line.strip())
            if len(found) >= 15:
                break
    samples[k] = found
for k, v in samples.items():
    print(f"\n===== {k} samples =====")
    for s in v:
        print("  ", s[:250])