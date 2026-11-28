#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""编译并运行 unidbg 测试类（正确处理中文路径与编码）。
用法: run_unidbg.py <JavaClassName> [args...]
"""
import os, subprocess, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

BASE = r"F:\apk逆向,测试\转转\unidbg"
CP = open(os.path.join(BASE, "classpath.txt"), encoding="utf-8").read().strip()
OUT = os.path.join(BASE, "classes")
os.makedirs(OUT, exist_ok=True)

EXTRA_OPTS = ["-Dfile.encoding=UTF-8", "-Xmx1500m"]


def run(cmd, **kw):
    env = dict(os.environ)
    env.pop("JAVA_TOOL_OPTIONS", None)
    p = subprocess.run(cmd, capture_output=True, env=env, **kw)
    return (p.returncode,
            p.stdout.decode("utf-8", "replace"),
            p.stderr.decode("utf-8", "replace"))


def main():
    cls = sys.argv[1]
    src = os.path.join(BASE, cls + ".java")
    rc, out, err = run(["javac.exe", "-encoding", "UTF-8", "-nowarn",
                        "-cp", CP, "-d", OUT, src])
    if rc != 0:
        print("[javac failed]\n" + err)
        return rc
    print("[javac ok]")
    rc, out, err = run(["java.exe"] + EXTRA_OPTS + ["-cp", OUT + ";" + CP, cls] + sys.argv[2:])
    print(out)
    if err.strip():
        print("[stderr]\n" + err[:8000])
    return rc


if __name__ == "__main__":
    sys.exit(main() or 0)
