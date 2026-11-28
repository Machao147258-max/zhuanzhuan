#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ELF triage for selected APK native libraries: arch / deps / JNI exports / fingerprints."""
import os, re, zipfile, io
from elftools.elf.elffile import ELFFile

APK = r"F:\apk逆向,测试\转转\com.wuba.zhuanzhuan_12.13.0.apk"
OUT = r"F:\apk逆向,测试\转转\native"

FOCUS = [
    "libzz-logic.so", "libsignLib.so", "libdexvmp.so", "libencryptlog.so",
    "libconceal.so", "libPatchLibrary.so", "libentryexpro.so", "libdu.so",
    "libmsaoaidsec.so", "libturingmfa.so", "libweconvert.so", "libhttpFileReader.so",
    "libwb_filter_sdk.so", "libneonuijni_public.so", "libCtaApiLib.so", "libengine.so",
]

PACKER = ["jiagu", "DexHelper", "libshell", "bangcle", "SecShell", "ijiami",
          "libexec.so", "libmobisec", "libDexProtect", "libapktoolplus", "libnqshield"]


def analyze(name, data):
    info = {"name": name, "size": len(data), "arch": "?", "needed": [], "java_syms": [],
            "soname": "", "jni_onload": False, "strs": set()}
    try:
        ef = ELFFile(io.BytesIO(data))
        info["arch"] = "%s %sbit" % (ef.header.e_machine, ef.elfclass)
        for sec in ef.iter_sections():
            if sec.name == ".dynamic":
                for tag in sec.iter_tags():
                    if tag.entry.d_tag == "DT_NEEDED":
                        info["needed"].append(tag.needed)
                    if tag.entry.d_tag == "DT_SONAME":
                        info["soname"] = tag.soname
        for secname in (".dynsym", ".symtab"):
            s = ef.get_section_by_name(secname)
            if not s:
                continue
            for sym in s.iter_symbols():
                n = sym.name
                if n.startswith("Java_"):
                    info["java_syms"].append(n)
                elif n == "JNI_OnLoad":
                    info["jni_onload"] = True
    except Exception as e:
        info["arch"] = "ERR %s" % e
    for m in re.finditer(rb"[\x20-\x7e]{6,}", data):
        info["strs"].add(m.group().decode("ascii", "ignore"))
    blobs = "\n".join(sorted(info["strs"]))
    info["packer"] = [p for p in PACKER if p.encode() in data]
    info["urls"] = sorted(set(re.findall(r"https?://[^\s\"'<>]{6,90}", blobs)))[:20]
    return info


def main():
    os.makedirs(OUT, exist_ok=True)
    z = zipfile.ZipFile(APK)
    libs = [n for n in z.namelist() if re.match(r"lib/[^/]+/[^/]+\.so$", n)]
    print("[=] %d .so in APK" % len(libs))
    lines = []
    for n in sorted(libs):
        base = os.path.basename(n)
        if base not in FOCUS:
            continue
        data = z.read(n)
        i = analyze(n, data)
        lines.append("=" * 100)
        lines.append("# %s  (%.0f KB)  arch=%s  soname=%s" % (i["name"], i["size"] / 1024, i["arch"], i["soname"]))
        lines.append("  JNI_OnLoad=%s  Java_syms=%d  packer_fp=%s" % (i["jni_onload"], len(i["java_syms"]), i["packer"]))
        lines.append("  NEEDED: %s" % ", ".join(i["needed"][:15]))
        for s in i["java_syms"][:80]:
            lines.append("  JNI  " + s)
        if len(i["java_syms"]) > 80:
            lines.append("  ... (+%d more)" % (len(i["java_syms"]) - 80))
        for u in i["urls"]:
            lines.append("  URL  " + u)
        with open(os.path.join(OUT, base), "wb") as f:
            f.write(data)
    txt = "\n".join(lines)
    with open(os.path.join(OUT, "native_triage.txt"), "w", encoding="utf-8") as f:
        f.write(txt)
    print(txt[:7000])


if __name__ == "__main__":
    main()
