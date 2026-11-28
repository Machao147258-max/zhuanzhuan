# -*- coding: utf-8 -*-
# Robocopy-based batch migration (multi-threaded). Each batch is standalone.
# Usage: python zz_robocopy_batches.py <batch_name>
# batches: scripts / reports / dunidbg / dynharvest / bins / native / so_dumps /
#          memsegs / mod / cfgfiles / outputs / captures / disasm / apksrc
import io, sys, os, subprocess, glob, re, shutil
try:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
except Exception:
    pass
SRC = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
DST = r"F:\apk逆向,测试\转转"
RCLOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "robocopy_batch.log")

def rb(src_path, dst_rel, pattern="*"):
    dst = os.path.join(DST, dst_rel)
    os.makedirs(dst, exist_ok=True)
    if not os.path.isdir(src_path):
        print("[skip] missing", src_path)
        return
    cmd = ["robocopy", src_path, dst, pattern, "/MOVE", "/MT:8", "/R:1", "/W:1",
           "/NJH", "/NJS", "/NP", "/XD", "__pycache__"]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=900)
        with open(RCLOG, "a", encoding="utf-8") as f:
            f.write("=== " + pattern + " -> " + dst_rel + " rc=" + str(r.returncode) + "\n" + r.stdout[-1500:] + "\n")
        print("[done]", dst_rel, "rc=", r.returncode)
    except Exception as e:
        print("[err]", dst_rel, e)

def move_globs(globs, dst_rel):
    os.makedirs(os.path.join(DST, dst_rel), exist_ok=True)
    moved = 0
    for g in globs:
        full = os.path.join(SRC, g)
        if not os.path.isfile(full):
            continue
        base = os.path.basename(full)
        tgt = os.path.join(DST, dst_rel, base)
        try:
            if os.path.exists(tgt):
                if os.path.getsize(tgt) == os.path.getsize(full):
                    os.remove(full)
                    continue
                os.remove(tgt)
            shutil.move(full, tgt)
            moved += 1
        except Exception as e:
            print("[err]", base, e)
    print("[moved]", dst_rel, moved)

def top_files(criterion):
    out = []
    for fp in os.listdir(SRC):
        full = os.path.join(SRC, fp)
        if os.path.isfile(full) and criterion(fp):
            out.append(fp)
    return out

def main():
    b = sys.argv[1] if len(sys.argv) > 1 else ""
    if b == "scripts":
        fs = top_files(lambda f: bool(re.search(r"\.(py|mjs|cjs|js)$", f)))
        move_globs(fs, "scripts")
    elif b == "reports":
        rb(os.path.join(SRC, "reports"), "report", "*")
        fs = top_files(lambda f: f.endswith(".md"))
        move_globs(fs, "report")
    elif b == "dunidbg":
        rb(os.path.join(SRC, "unidbg"), "unidbg", "*")
    elif b == "dynharvest":
        rb(os.path.join(SRC, "dynharvest"), "_analysis/dynharvest", "*")
    elif b == "bins":
        rb(os.path.join(SRC, "bins"), "native", "*")
    elif b == "native":
        rb(os.path.join(SRC, "native"), "native", "*")
    elif b == "so_dumps":
        rb(os.path.join(SRC, "so_dumps"), "native/so_dumps", "*")
    elif b == "memsegs":
        rb(os.path.join(SRC, "memsegs"), "_analysis/memsegs", "*")
    elif b == "mod":
        for d in ("mod_build", "mod_build2", "mod_src"):
            rb(os.path.join(SRC, d), "_analysis/module_patches", "*")
    elif b == "cfgfiles":
        fs = top_files(lambda f: f.endswith(".json") and "cfg" in f.lower())
        move_globs(fs, "_analysis/configs")
    elif b == "outputs":
        fs = top_files(lambda f: f.endswith((".txt", ".log", ".json")) and "captur" not in f.lower()
                       and not re.search(r"(disasm|capstone|signlib|getsign)", f.lower()))
        move_globs(fs, "_analysis/outputs")
    elif b == "captures":
        fs = top_files(lambda f: "captur" in f.lower() or f.lower().startswith(("resp", "utp_")))
        move_globs(fs, "_analysis/captures")
    elif b == "disasm":
        fs = top_files(lambda f: re.search(r"(disasm|capstone|signlib|getsign)", f.lower())
                       and f.endswith((".txt", ".log")))
        move_globs(fs, "_analysis/disasm")
    elif b == "apksrc":
        fs = top_files(lambda f: f.lower().endswith(".apk"))
        move_globs(fs, "_analysis/apks_session")
    else:
        print("unknown batch:", b)

if __name__ == "__main__":
    main()