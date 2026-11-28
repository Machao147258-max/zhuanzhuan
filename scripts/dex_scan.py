# -*- coding: utf-8 -*-
"""dex 字节码级扫描：sign 调用点 / crypto 调用归属 / API host 常量
手册要点：0x1a=2,0x1b=3（先定1a再1b）；invoke 参数个数在 u>>12；类名点分。
"""
import sys, struct, os

def uleb(p, d):
    r = 0; s = 0
    while True:
        b = d[p]; p += 1
        r |= (b & 0x7f) << s
        if not (b & 0x80): break
        s += 7
    return r, p

class Dex:
    def __init__(self, path):
        d = open(path, 'rb').read()
        self.d = d
        (magic,), = struct.unpack('<8s', d[0:8])
        self.string_ids_off, self.string_ids_size = struct.unpack('<II', d[56:64])
        self.type_ids_off, self.type_ids_size = struct.unpack('<II', d[64:72])
        self.method_ids_off, self.method_ids_size = struct.unpack('<II', d[88:96])
        self.class_defs_off, self.class_defs_size = struct.unpack('<II', d[96:104])
        self.load_strings(); self.load_types(); self.load_methods(); self.load_classes()

    def load_strings(self):
        self.strings = []
        for i in range(self.string_ids_size):
            off, = struct.unpack('<I', self.d[self.string_ids_off + i*4 : self.string_ids_off + i*4 + 4])
            l, p = uleb(off, self.d)
            self.strings.append(self.d[p:p+l].decode('utf-8', 'ignore'))

    def load_types(self):
        self.types = []
        for i in range(self.type_ids_size):
            idx, = struct.unpack('<I', self.d[self.type_ids_off + i*4 : self.type_ids_off + i*4 + 4])
            self.types.append(self.strings[idx])

    def load_methods(self):
        self.methods = []
        for i in range(self.method_ids_size):
            o = self.method_ids_off + i*8
            cls, proto, name = struct.unpack('<HHI', self.d[o:o+8])
            self.methods.append((self.types[cls], self.strings[name]))

    def load_classes(self):
        self.classes = []
        for i in range(self.class_defs_size):
            o = self.class_defs_off + i*32
            c = struct.unpack('<I', self.d[o:o+4])[0]
            self.classes.append(self.types[c])

    def scan_invoke(self, targets):
        """返回 list[(class_idx, method_name, target_method_idx)] 调用 target 的方法"""
        out = []
        for ci, c in enumerate(self.classes):
            # 遍历所有 class 的 code_items 太复杂；改为直接扫 method_idx 空间
            pass
        return out

def scan_all(dexdir):
    import glob
    for f in sorted(glob.glob(os.path.join(dexdir, 'classes*.dex'))):
        yield f, Dex(f)

if __name__ == '__main__':
    dexdir = sys.argv[1] if len(sys.argv) > 1 else r'F:\apk逆向,测试\转转\_analysis\dex'
    sign_target = 'Lcom/zhuanzhuan/sign/SignUtil;'
    crypto_prefs = ('Ljavax/crypto/', 'Ljava/security/', 'Landroid/util/Base64')
    for f, dx in scan_all(dexdir):
        # 找到目标 method_idx
        tgt_idx = [i for i, (c, n) in enumerate(dx.methods) if c == sign_target and 'getSign' in n]
        print(f.split('\\')[-1], 'classes=%d methods=%d strings=%d targetSignIdx=%s' %
              (len(dx.classes), len(dx.methods), len(dx.strings), tgt_idx))
