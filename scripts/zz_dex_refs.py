# -*- coding: utf-8 -*-
"""parse classes6.dex to find which class/method references risk strings"""
import zipfile, struct, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

wd = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
z = zipfile.ZipFile(wd + r'\zz12185_base.apk')
d = z.read('classes6.dex')

def uleb(p):
    r = 0; s = 0
    while True:
        b = d[p]; p += 1
        r |= (b & 0x7f) << s
        if not (b & 0x80): break
        s += 7
    return r, p

# header
string_ids_size = struct.unpack_from('<I', d, 0x38)[0]
string_ids_off = struct.unpack_from('<I', d, 0x3c)[0]
type_ids_size = struct.unpack_from('<I', d, 0x40)[0]
type_ids_off = struct.unpack_from('<I', d, 0x44)[0]
proto_ids_size = struct.unpack_from('<I', d, 0x48)[0]
proto_ids_off = struct.unpack_from('<I', d, 0x4c)[0]
field_ids_size = struct.unpack_from('<I', d, 0x50)[0]
field_ids_off = struct.unpack_from('<I', d, 0x54)[0]
method_ids_size = struct.unpack_from('<I', d, 0x58)[0]
method_ids_off = struct.unpack_from('<I', d, 0x5c)[0]
class_defs_size = struct.unpack_from('<I', d, 0x60)[0]
class_defs_off = struct.unpack_from('<I', d, 0x64)[0]
print('strings', string_ids_size, 'types', type_ids_size, 'protos', proto_ids_size,
      'fields', field_ids_size, 'methods', method_ids_size, 'classes', class_defs_size)

# string table
def get_string(idx):
    off = struct.unpack_from('<I', d, string_ids_off + idx*4)[0]
    _, p = uleb(off)
    # mutf-8
    out = []
    while True:
        b = d[p]; p += 1
        if b == 0: break
        if b < 0x80: out.append(chr(b))
        elif (b & 0xe0) == 0xc0:
            b2 = d[p]; p += 1
            out.append(chr(((b & 0x1f) << 6) | (b2 & 0x3f)))
        elif (b & 0xf0) == 0xe0:
            b2 = d[p]; b3 = d[p+1]; p += 2
            out.append(chr(((b & 0x0f) << 12) | ((b2 & 0x3f) << 6) | (b3 & 0x3f)))
        else:
            b2 = d[p]; b3 = d[p+1]; b4 = d[p+2]; p += 3
            out.append(chr(((b & 0x07) << 18) | ((b2 & 0x3f) << 12) | ((b3 & 0x3f) << 6) | (b4 & 0x3f)))
    return ''.join(out)

def get_type(idx):
    if idx == 0xffffffff: return '<no>'
    desc_idx = struct.unpack_from('<I', d, type_ids_off + idx*4)[0]
    return get_string(desc_idx)

def get_proto(pidx):
    shorty, rtype, ptypes = struct.unpack_from('<III', d, proto_ids_off + pidx*12)
    cnt = struct.unpack_from('<I', d, shorty)[0]
    # ptypes is type_list offset (0 = empty)
    params = []
    if ptypes:
        size = struct.unpack_from('<I', d, ptypes)[0]
        for i in range(size):
            t = struct.unpack_from('<H', d, ptypes + 4 + i*2)[0]
            params.append(get_type(t))
    return '(types shorty=%d): %s' % (cnt, ','.join(params))

def get_method(midx):
    cls, proto, name = struct.unpack_from('<HHI', d, method_ids_off + midx*8)
    return get_type(cls), get_string(name), proto

def get_field(fidx):
    cls, typ, name = struct.unpack_from('<HHI', d, field_ids_off + fidx*8)
    return get_type(cls), get_string(name), typ

# find methods referencing target string idx (in code insns: const-string 0x1a (16bit), const-string/jumbo 0x1b (32bit), plus 32-bit refs in other opcodes)
targets = {58481: '兼容性风险', 58482: '安全风险'}

# walk class_defs -> class_data -> methods -> code_item
refs = {t: [] for t in targets}
def walk_code(code_off, cls, mname):
    if code_off == 0: return
    registers_size, ins_size, outs_size, tries_size, debug_off, insns_size = struct.unpack_from('<HHHHII', d, code_off)
    insns_off = code_off + 16
    insns = d[insns_off: insns_off + insns_size*2 + 2]  # +2 for padding word
    # scan for const-string (0x1a: op,AA,BBBB) and jumbo (0x1b: op,AA,BBBBBBBB)
    # simple linear scan with minimal decode
    i = 0
    while i < len(insns) - 1:
        op = insns[i]
        if op == 0x1a:  # const-string: op(1) AA(1) BBBB(2)
            sidx = struct.unpack_from('<H', insns, i+2)[0]
            if sidx in targets:
                refs[sidx].append((cls, mname, '1a@%x' % i))
            i += 4
        elif op == 0x1b:  # jumbo: op(1) AA(1) BBBBBBBB(4)
            sidx = struct.unpack_from('<I', insns, i+2)[0]
            if sidx in targets:
                refs[sidx].append((cls, mname, '1b@%x' % i))
            i += 6
        elif op == 0x3e:  # const/string? no. skip
            i += 2
        elif op in (0x21, 0x12, 0x13, 0x14, 0x11, 0x10, 0x0f, 0x0e, 0x0d, 0x0c):
            # various formats; conservative: advance by 16-bit word
            i += 2
        elif op == 0x00 or op == 0x01:
            i += 2
        else:
            # unknown: advance 1 byte (linear scan may misalign but const-string is 4/6-byte aligned enough)
            i += 2
    # NOTE: linear scan is best-effort; jumbo 32-bit may misalign. improve using actual format table below.

print('best-effort linear scan (may miss)')
for i in range(class_defs_size):
    class_def_off = class_defs_off + i*32
    c = struct.unpack_from('<I', d, class_def_off)[0]
    class_data_off = struct.unpack_from('<I', d, class_def_off + 24)[0]
    cls_name = get_type(c)
    if class_data_off == 0: continue
    p = class_data_off
    static_fields_size, p = uleb(p); instance_fields_size, p = uleb(p); direct_methods_size, p = uleb(p); virtual_methods_size, p = uleb(p)
    # skip fields
    for _ in range(static_fields_size + instance_fields_size):
        uleb(p); uleb(p)
    # direct + virtual methods
    for mi in range(direct_methods_size + virtual_methods_size):
        method_idx_diff, p = uleb(p)
        access, p = uleb(p)
        code_off, p = uleb(p)
        _, mname, proto = get_method(method_idx_diff)
        walk_code(code_off, cls_name, mname)

for sidx, name in targets.items():
    print()
    print('### refs to [%d] %s : %d' % (sidx, name, len(refs[sidx])))
    for r in refs[sidx][:30]:
        print('   ', r)