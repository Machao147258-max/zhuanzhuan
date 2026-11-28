# -*- coding: utf-8 -*-
import io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
p = r"C:\Users\20751\AppData\Local\Programs\Python\Python314\Lib\site-packages\frida_tools\repl.py"
txt = open(p, encoding="utf-8", errors="replace").read()
for pat in ["create_repl_script", "Global", "frida-java-bridge", "require(", "import ", "Java.perform", "Java.available", "bridge", "_create_agent", "agent_source", "runtime"]:
    idxs = [m.start() for m in re.finditer(re.escape(pat), txt)]
    print(f"### {pat} -> {len(idxs)} hits")
    for i in idxs[:8]:
        print(f"  L{ txt.count(chr(10), 0, i)+1 }: {txt[i-80:i+120].replace(chr(10),' ')[:200]}")