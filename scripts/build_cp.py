#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""收集 unidbg 运行 classpath；同名 artifact 只保留最高版本，避免旧版 commons-io 抢先。"""
import os, re

BASE = r"D:\逆向工具\unidbg"
M2 = os.path.join(os.environ["USERPROFILE"], ".m2", "repository")
OUT = r"F:\apk逆向,测试\转转\unidbg\classpath.txt"

PRIORITY = [
    os.path.join(BASE, "unidbg-api", "target", "unidbg-api-0.9.10-SNAPSHOT.jar"),
    os.path.join(BASE, "unidbg-android", "target", "unidbg-android-0.9.10-SNAPSHOT.jar"),
    os.path.join(BASE, "backend", "dynarmic", "target", "unidbg-dynarmic-0.9.10-SNAPSHOT.jar"),
    os.path.join(BASE, "backend", "unicorn2", "target", "unidbg-unicorn2-0.9.10-SNAPSHOT.jar"),
]


def vkey(v):
    return [int(x) if x.isdigit() else 0 for x in re.split(r"[.\-]", v)]


def main():
    best = {}
    for dp, dn, fn in os.walk(M2):
        for f in fn:
            if not f.endswith(".jar") or f.endswith(("-sources.jar", "-javadoc.jar")):
                continue
            p = os.path.join(dp, f)
            ver = os.path.basename(dp)
            art = os.path.basename(os.path.dirname(dp))
            k = (art, re.sub(r"-\d+.*$", "", f[:-4]))
            if k not in best or vkey(ver) > vkey(best[k][0]):
                best[k] = (ver, p)
    jars = sorted(v[1] for v in best.values())
    head = [p for p in PRIORITY if os.path.exists(p)]
    for p in PRIORITY:
        if p not in head:
            print("[!] missing", p)
    cp = ";".join(head + jars)
    with open(OUT, "w", encoding="utf-8") as fo:
        fo.write(cp)
    print("[=] jars:", len(head) + len(jars), "->", OUT)


if __name__ == "__main__":
    main()
