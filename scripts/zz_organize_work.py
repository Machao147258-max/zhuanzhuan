# -*- coding: utf-8 -*-
"""Organize + move session workspace files into F:\apk逆向,测试\转转 (dry-run by default).
Usage: python zz_organize_work.py          # dry run
       python zz_organize_work.py --apply  # execute moves
Cross-drive move = copy+delete via shutil.move.
Target naming: FQ = F:\apk逆向,测试\转转
"""
import io, sys, os, shutil, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
APPLY = "--apply" in sys.argv

SRC = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
DST = r"F:\apk逆向,测试\转转"

SKIP_DIRS = {"__pycache__", "zz_apktool_smali", "zz_dex2", "zz_smali2",
             "zz_smali7", "zz_smali7b", "zz_dump2", "zz_dexstring",
             "zz_decode", "utp_decode", "zz_smali7a"}

# huge low-value binaries -> never move
SKIP_NAME_RE = [r"frida-server", r"\.xz$", r"\.idsig$", r"classes\d*_dump", r"classes\d*\.dex$"]

def classify(name, isdir, rel):
    """return target dir relative to DST ('' = keep in place / skip)."""
    ext = os.path.splitext(name)[1].lower()
    low = name.lower()
    # 1) subdirs handled separately below (caller gives rel path)
    if rel.startswith("dynharvest"):
        return "_analysis/dynharvest"
    if rel.startswith("reports"):
        return "report"
    if rel.startswith("scripts"):
        return "scripts"
    if rel.startswith("native"):
        return "native"
    if rel.startswith("so_dumps"):
        return "native/so_dumps"
    if rel.startswith("bins"):
        return "_analysis/bins"
    if rel.startswith("apks"):
        return "_analysis/apks_session"
    if rel.startswith("memsegs"):
        return "_analysis/memsegs"
    if rel.startswith("mod_build") or rel.startswith("mod_src"):
        return "_analysis/module_patches"
    if rel.startswith("rootfs"):
        return "_analysis/rootfs"
    if rel.startswith("tmp"):
        return "_analysis/tmp_session"
    if rel.startswith("zz_apktool_smali"):
        return "_analysis/apktool_smali"
    if rel.startswith("zz_dex2") or rel.startswith("zz_smali"):
        return "_analysis/smali_work"
    if rel.startswith("unidbg"):
        return "unidbg"
    if rel.startswith("zz_so") or rel.startswith("zz_smali7"):
        return "native"
    if rel.startswith("zz_smali7b"):
        return "_analysis/smali_work"
    if rel.startswith("zz_smali2"):
        return "_analysis/smali_work"

    # 2) files by ext
    if ext == ".py" or ext == ".js" or ext == ".cjs" or ext == ".mjs":
        return "scripts"
    if ext == ".md":
        return "report"
    if ext == ".apk":
        return "_analysis/apks_session"
    if ext == ".png":
        return "_analysis/ui"
    if ext in (".der", ".pem", ".rsa", ".keystore"):
        return "native"
    if ext == ".json":
        return "_analysis/configs"
    if ext == ".dex":
        return "dex"
    if ext in (".so", ".xz", ".bin", ".idsig"):
        return "native"
    if ext == ".xml":
        return "_analysis/ui"
    if ext == ".txt" or ext == ".log" or ext == ".err" or ext == ".out":
        if re.search(r"captur", low):
            return "_analysis/captures"
        if re.search(r"dis|asm|capstone|sign", low) and not re.search(r"sign_annot|signinter", low):
            return "_analysis/disasm"
        if re.search(r"_out|_result|stdout|resp", low):
            return "_analysis/outputs"
        return "_analysis/outputs"
    if ext == ".db":
        return "_analysis/db"
    if ext == ".html":
        return "_analysis/web"
    if ext == ".apk.idsig":
        return "_analysis/apks_session"
    return "_analysis/misc"

def backup_target(full_dst):
    """if exists, pick name with .dup1/.dup2 suffix"""
    if not os.path.exists(full_dst):
        return full_dst
    d, n = os.path.dirname(full_dst), os.path.basename(full_dst)
    stem, ext = os.path.splitext(n)
    i = 1
    while True:
        cand = os.path.join(d, f"{stem}.dup{i}{ext}")
        if not os.path.exists(cand):
            return cand
        i += 1

plan = []  # (src, dst)
skip = []

# walk SRC
for root, dirs, files in os.walk(SRC):
    dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
    for f in files:
        full_src = os.path.join(root, f)
        rel = os.path.relpath(full_src, SRC)
        # skip huge transient / intermediate binaries
        if any(re.search(p, f) for p in SKIP_NAME_RE):
            skip.append(rel)
            continue
        # rel for direct child: just filename; for deeper: dir/name
        target = classify(f, False, rel)
        if not target:
            skip.append(rel)
            continue
        # skip huge transient binaries to save time: frida-server*, *.xz (copy 1 archive is fine)
        if "frida-server" in f and len(f) < 40 and "xz" not in f:
            target = "_analysis/tools/frida"
        dst = os.path.join(DST, target, f)
        plan.append((full_src, dst))

print(f"[PLAN] {len(plan)} files, {len(skip)} skipped")
from collections import Counter
print("[by target]")
for t, c in Counter(os.path.dirname(os.path.relpath(d, DST)) for _, d in plan).most_common():
    print(f"   {c:5d}  {t}")

if not APPLY:
    print("\n[dry-run] pass --apply to execute")
    sys.exit(0)

moved, failed = 0, []
for src, dst in plan:
    try:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        dst = backup_target(dst)
        shutil.move(src, dst)
        moved += 1
    except Exception as e:
        failed.append((src, str(e)))
print(f"\n[moved] {moved} / {len(plan)}")
for s, e in failed[:20]:
    print("  ERR", s, "->", e)