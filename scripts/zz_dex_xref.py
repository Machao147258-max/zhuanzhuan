# -*- coding: utf-8 -*-
"""locate class containing compat-risk string in dex via string ref scan"""
import zipfile, re, struct, os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
wd = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
z = zipfile.ZipFile(wd + r'\zz12185_base.apk')

targets = ['检测到当前设备存在兼容性风险', '检测到当前设备存在安全风险', '您的手机存在安全风险', '安全检测-模拟器']
for n in [x for x in z.namelist() if x.endswith('.dex')]:
    d = z.read(n)
    print('==', n, len(d))
    for t in targets:
        tb = t.encode('utf-8')
        idx = d.find(tb)
        print('   %-20s offset=0x%x' % (t, idx) if idx >= 0 else '   %-20s NOT-FOUND' % t)
        if idx >= 0:
            # try to find string_id mapping: strings are uleb128-length prefixed in string_data, offset in string_ids
            # simpler: find xref candidates by searching 4-byte LE offsets pointing to string_data
            # string_data offset -> we search d for little-endian 4-byte value == (idx - leblen)  approx
            # Compute string_data start: back up over uleb128
            p = idx
            # forward uleb128 length: actually string data = uleb128_size + utf16 bytes (MUTF8, 2 bytes/char). 
            # Instead, scan string_ids region: first 4 bytes of dex = header size 0x70, string_ids_size at 0x38, off at 0x3c
            sid_size = struct.unpack_from('<I', d, 0x38)[0]
            sid_off = struct.unpack_from('<I', d, 0x3c)[0]
            # find first string_id whose data_off points near idx
            for i in range(sid_size):
                data_off = struct.unpack_from('<I', d, sid_off + i*4)[0]
                # data: uleb128 len then bytes; compute actual string bytes start
                q = data_off
                # skip uleb
                while d[q] & 0x80: q += 1
                q += 1  # length byte
                if q == idx:
                    print('      string_id idx =', i)
                    # find type_ids/class references: search method_ids that reference this string? heavy.
                    # quick: search for i as 4-byte LE in the file (string refs in code items use string_idx)
                    cnt = 0
                    for m in re.finditer(re.escape(struct.pack('<I', i)), d):
                        cnt += 1
                        if cnt > 30: break
                    print('      string_idx refs approx:', cnt)
                    break