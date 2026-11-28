# -*- coding: utf-8 -*-
"""fine-grain logcat harvest: getString values, sqlcipher, db paths, hook params"""
import subprocess, sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def adb(cmd, t=120):
    return subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t).stdout.decode('utf-8', errors='replace')

out = []
raw = adb('logcat -d 2>&1', t=180)
lines = raw.splitlines()
out.append('total logcat: %d' % len(lines))

# 1. which packages are configured in lsp module? check device config + lsp logs header
out.append('=== LSP-U registration / config lines ===')
reg = [l for l in lines if re.search(r'LSP-U|LSPosed|lsp_universal|Loaded|target|hook', l, re.I) and ('unitepower' in l.lower() or 'zhuanzhuan' in l.lower() or 'register' in l.lower() or 'config' in l.lower() or 'FAILED' in l.upper())]
out.extend(reg[:120])

# 2. getString hits with values
out.append('')
out.append('=== getString hook output (value lines) ===')
gs = [l for l in lines if 'getString' in l]
out.append('getString lines: %d' % len(gs))
out.extend(gs[:80])

# 3. SQLCipher / openOrCreateDatabase / database path
out.append('')
out.append('=== SQLCipher / db open ===')
db = [l for l in lines if re.search(r'sqlcipher|openOrCreateDatabase|openDatabase|SQLiteDatabase|sqlite3|keyword|password|key=', l, re.I) and 'LSP' in l]
out.append('db lines: %d' % len(db))
out.extend(db[:120])

# 4. mock_intent / Dialog mock still active for zz?
out.append('')
out.append('=== zz login block evidence ===')
mk = [l for l in lines if re.search(r'mock_intent|MOCK|blocked|LoginActivity|sign_bypass|Signature', l, re.I)]
out.append('mock lines: %d' % len(mk))
out.extend(mk[:60])

# 5. lsp file logs on device
out.append('')
out.append('=== lsp log files ===')
out.append(adb('ls -la /data/local/tmp/lsp_universal/logs/ 2>&1')[:600])
out.append(adb('ls -la /data/local/tmp/lsp_universal/ 2>&1')[:600])

with open(os.path.join(DL, 'test19_fine.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')