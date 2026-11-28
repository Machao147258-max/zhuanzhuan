# -*- coding: utf-8 -*-
import io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
p = r"C:\Users\20751\AppData\Local\Programs\Python\Python314\Lib\site-packages\frida_tools\repl_agent.js"
txt = open(p, encoding="utf-8", errors="replace").read()
print("[len]", len(txt))
for pat in ["java", "Java", "bridge", "import ", "require", "available", "perform", "Script.evaluate", "eval"]:
    for m in re.finditer(re.escape(pat), txt):
        i = m.start()
        print(f"{pat} L{txt.count(chr(10),0,i)+1}: {txt[max(0,i-60):i+80].replace(chr(10),' ')[:200]}")
        break  # first only
# print head
print("\n===== HEAD 3000 =====\n", txt[:3000])