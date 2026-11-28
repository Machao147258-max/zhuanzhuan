import zipfile, struct, sys
sys.stdout.reconfigure(encoding='utf-8')

def read_methods(class_data):
    # parse class file constant pool roughly to get method names
    import io
    data = class_data
    pos = 0
    magic = data[0:4]
    pos = 8  # skip magic + minor + major
    const_pool_count = struct.unpack('>H', data[pos:pos+2])[0]; pos += 2
    cp = {}  # index -> (tag, value)
    idx = 1
    while idx < const_pool_count:
        tag = data[pos]; pos += 1
        if tag == 1:  # Utf8
            ln = struct.unpack('>H', data[pos:pos+2])[0]; pos += 2
            s = data[pos:pos+ln].decode('utf-8', 'replace'); pos += ln
            cp[idx] = (tag, s)
        elif tag in (3, 4):  # Integer, Float
            pos += 4
        elif tag in (5, 6):  # Long, Double (2 slots)
            pos += 8; idx += 1
        elif tag in (7,):  # Class
            pos += 2
        elif tag == 8:  # String
            pos += 2
        elif tag in (9, 10, 11):  # refs
            pos += 4
        elif tag == 12:  # NameAndType
            pos += 4
        elif tag == 15:  # MethodHandle
            pos += 3
        elif tag == 16:  # MethodType
            pos += 2
        elif tag == 17:  # Dynamic
            pos += 4
        elif tag == 18:  # InvokeDynamic
            pos += 4
        elif tag == 19:  # Module
            pos += 2
        elif tag == 20:  # Package
            pos += 2
        else:
            raise Exception('unknown tag %d at %d' % (tag, pos))
        idx += 1
    # access_flags, this_class, super_class
    pos += 2 + 2 + 2
    ifaces_count = struct.unpack('>H', data[pos:pos+2])[0]; pos += 2
    pos += ifaces_count * 2
    fields_count = struct.unpack('>H', data[pos:pos+2])[0]; pos += 2
    for _ in range(fields_count):
        pos += 6
        attrs = struct.unpack('>H', data[pos:pos+2])[0]; pos += 2
        for _ in range(attrs):
            pos += 2
            ln = struct.unpack('>I', data[pos:pos+4])[0]; pos += 4 + ln
    methods_count = struct.unpack('>H', data[pos:pos+2])[0]; pos += 2
    print("=== Jni interface methods (%d) ===" % methods_count)
    for _ in range(methods_count):
        acc = struct.unpack('>H', data[pos:pos+2])[0]
        name_idx = struct.unpack('>H', data[pos+2:pos+4])[0]
        desc_idx = struct.unpack('>H', data[pos+4:pos+6])[0]
        pos += 6
        name = cp.get(name_idx, ('?','?%d'%name_idx))[1]
        desc = cp.get(desc_idx, ('?','?%d'%desc_idx))[1]
        print("  %s%s" % (name, desc))
        attrs = struct.unpack('>H', data[pos:pos+2])[0]; pos += 2
        for _ in range(attrs):
            pos += 2
            ln = struct.unpack('>I', data[pos:pos+4])[0]; pos += 4 + ln

z = zipfile.ZipFile(r'D:\逆向工具\unidbg\unidbg-android\target\unidbg-android-0.9.10-SNAPSHOT.jar')
read_methods(z.read('com/github/unidbg/linux/android/dvm/Jni.class'))