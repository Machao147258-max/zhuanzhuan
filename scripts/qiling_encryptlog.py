# -*- coding: utf-8 -*-
"""Qiling 拟真 libencryptlog.so：注入真实 APK 签名串 -> 捕获 getCipherKey/createEntity/generateKey 输出
与纯 Python 期望值对拍（modified-UTF-8 偶数取样）。"""
import json, struct, re, hashlib
from qiling import Qiling
from qiling.const import QL_OS, QL_ARCH, QL_VERBOSE
from capstone import *
from elftools.elf.elffile import ELFFile

SO = r'F:\apk逆向,测试\转转\native\libencryptlog.so'
ROOTFS = r'F:\apk逆向,测试\转转\rootfs'  # 可空目录

EXPECT = json.load(open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\encryptlog_expected.json'))
MUTF8 = bytes.fromhex(EXPECT['mutf8'])
SAMPLED = bytes.fromhex(EXPECT['sampled'])
KEY32 = bytes.fromhex(EXPECT['key32'])

STACK_SIZE, HEAP_SIZE, DATA_SIZE = 0x4000, 0x4000, 0x2000
STUB_STRIDE, N_SLOT = 0x10, 240

class Enc:
    def __init__(self):
        self.captured = {}
        self.obj_store = {}
        self.next_obj = 0x5000

    def new_obj(self, val):
        h = self.next_obj; self.next_obj += 4
        self.obj_store[h] = val
        return h

    def reg(self, n): return self.ql.arch.regs.read(n)
    def wreg(self, n, v): self.ql.arch.regs.write(n, v & 0xFFFFFFFF)

    def setup(self):
        ql = Qiling([SO], rootfs=ROOTFS, archtype=QL_ARCH.ARM, ostype=QL_OS.LINUX, verbose=QL_VERBOSE.DISABLED)
        self.ql = ql
        self.base = ql.loader.load_address or 0
        print("[*] load_address = 0x%x" % self.base)

        self.stack_base = ql.mem.map_anywhere(STACK_SIZE)
        self.heap_base  = ql.mem.map_anywhere(HEAP_SIZE)
        self.jni_env    = ql.mem.map_anywhere(0x1000)
        self.jni_tab    = ql.mem.map_anywhere(0x400)
        self.stub_base  = ql.mem.map_anywhere(STUB_STRIDE * N_SLOT)
        self.sentinel   = ql.mem.map_anywhere(0x1000)
        self.heap_ptr   = self.heap_base

        # JNIEnv: [0] = &table
        ql.mem.write(self.jni_env, struct.pack("<I", self.jni_tab))
        for i in range(N_SLOT):
            addr = self.stub_base + i * STUB_STRIDE
            ql.mem.write(self.jni_tab + 4 * i, struct.pack("<I", addr))
            ql.mem.write(addr, b"\x00" * 4)
            ql.hook_address(lambda q, idx=i: self.jni_dispatch(idx), addr)

        # 外部导入 hook（0x858 strlen / 0x864 GetStringUTFLength / 0x870 malloc）
        ql.hook_address(lambda q: self.h_strlen(), self.base + 0x858)
        ql.hook_address(lambda q: self.h_gstrlen(), self.base + 0x864)
        ql.hook_address(lambda q: self.h_malloc(), self.base + 0x870)
        ql.hook_address(lambda q: q.emu_stop(), self.sentinel)

        # 全局串与 slot->cell->string 注入
        self.p_string = self.alloc(len(MUTF8) + 1)
        self.ql.mem.write(self.p_string, MUTF8 + b"\x00")
        print("[*] mutf8 string @0x%x len=%d" % (self.p_string, len(MUTF8)))
        slot_vars = self.scan_data_slots()
        for sv in slot_vars:
            cell = self.alloc(4)
            self.ql.mem.write(cell, struct.pack("<I", self.p_string))
            self.ql.mem.write(self.base + sv, struct.pack("<I", cell))
        print("[*] slot vars: %s" % [hex(s) for s in slot_vars])

    def alloc(self, n):
        p = self.heap_ptr; self.heap_ptr = p + ((n + 3) & ~3)
        if self.heap_ptr > self.heap_base + HEAP_SIZE - 8:
            raise RuntimeError("heap overflow")
        return p

    def scan_data_slots(self):
        """反汇编 4 个函数，收集 'ldr rX,[pc,#imm]; add rX,pc' 得到的目标地址（落在 .data 段内）"""
        e = ELFFile(open(SO, 'rb'))
        segs = [(s['p_vaddr'], s['p_filesz'], s['p_offset']) for s in e.iter_segments() if s['p_type'] == 'PT_LOAD']
        def rd(va, n):
            for v, sz, off in segs:
                if v <= va and va + n <= v + sz:
                    f = open(SO, 'rb'); f.seek(off + (va - v)); return f.read(n)
            return b'\x00' * n
        ds = e.get_section_by_name('.dynsym')
        targets = set()
        for sym in ds.iter_symbols():
            if not sym.name.startswith('Java_') and sym.name != 'checkSignature':
                continue
            st = sym['st_value'] & ~1
            code = rd(st, sym['st_size'])
            addrs = []
            for ins in Cs(CS_ARCH_ARM, CS_MODE_THUMB).disasm(code, st):
                if ins.mnemonic == 'ldr' and 'pc' in ins.op_str:
                    m = re.search(r'\[pc, #(0x[0-9a-f]+|\d+)\]', ins.op_str)
                    if m:
                        lit = ((ins.address + 4) & ~3) + int(m.group(1), 0)
                        addrs.append(lit)
                if ins.mnemonic.startswith('add') and 'pc' in ins.op_str and addrs:
                    lit_va = addrs[-1]
                    D = int.from_bytes(rd(lit_va, 4), 'little')
                    tgt = ((ins.address + 4) & ~3) + D
                    if 0x3e00 <= tgt <= 0x4080:
                        targets.add(tgt)
        # 手工补充已知槽（防止 pattern 漏检）
        for s in (0x3f9c, 0x3f9e, 0x3fa0, 0x3fa2, 0x3fa4):
            targets.add(s)
        return sorted(targets)

    def _ret(self, val=0):
        lr = self.reg('lr')
        self.wreg('r0', val)
        self.wreg('pc', lr & ~1)
        c = self.ql.uc.reg_read(6)  # UC_ARM_REG_CPSR
        self.ql.uc.reg_write(6, (c | 0x20) & 0xFFFFFFFF)

    # ---- 导入实现 ----
    def h_strlen(self):
        p = self.reg('r0'); s = self.ql.mem.string(p)
        self._ret(len(s))

    def h_gstrlen(self):
        # GetStringUTFLength(env, jstring) -> 返回非 0
        self._ret(8)

    def h_malloc(self):
        n = self.reg('r0'); self._ret(self.alloc(max(n, 1) + 8))

    # ---- JNI 分发 ----
    def jni_dispatch(self, idx):
        a1, a2, a3 = self.reg('r1'), self.reg('r2'), self.reg('r3')
        tag = "JNI[%d]" % idx
        if idx == 6:      # FindClass
            name = self.ql.mem.string(a1)
            self.log("%s FindClass(%r) -> 0x7777" % (tag, name[:40]))
            return self._ret(0x7777)
        if idx == 23:     # DeleteLocalRef
            return self._ret(0)
        if idx == 167:    # NewStringUTF(env, char*) -> capture!
            s = self.ql.mem.string(a1)
            self.captured.setdefault('newstring', []).append(s)
            self.log("%s NewStringUTF(%r) len=%d" % (tag, s[:24], len(s)))
            return self._ret(self.new_obj(s))
        if idx == 176:    # NewByteArray(len)
            h = self.new_obj(bytearray(a1))
            self.log("%s NewByteArray(%d)=0x%x" % (tag, a1, h))
            return self._ret(h)
        if idx == 208:    # SetByteArrayRegion(arr, off, len, buf[sp])
            buf = struct.unpack("<I", self.ql.mem.read(self.reg('sp'), 4))[0]
            data = bytes(self.ql.mem.read(buf, a3))
            self.captured.setdefault('setregion', []).append((a1, a2, a3, data))
            self.log("%s SetByteArrayRegion(arr=0x%x,off=%d,len=%d,%r)" % (tag, a1, a2, a3, data[:16]))
            return self._ret(0)
        if idx == 113:    # GetStaticMethodID
            self.log("%s GetStaticMethodID(%r,%r)" % (tag, self.ql.mem.string(a2)[:24], self.ql.mem.string(a3)[:32]))
            return self._ret(0x5555)
        if idx == 114:    # CallStaticObjectMethod
            self.log("%s CallStaticObjectMethod -> 0x6666" % tag)
            return self._ret(0x6666)
        if idx in (171, 184, 192):
            return self._ret(0)
        self.log("%s UNKNOWN (0x%x,0x%x,0x%x)" % (tag, a1, a2, a3))
        return self._ret(0)

    def log(self, s):
        self.logs.append(s)

    # ---- 调用 ----
    def call(self, sym, args):
        e = ELFFile(open(SO, 'rb'))
        ds = e.get_section_by_name('.dynsym')
        st = [s for s in ds.iter_symbols() if s.name == sym][0]['st_value'] & ~1
        sp = self.stack_base + 0x3000
        self.wreg('sp', sp)
        for i, v in enumerate(args[:4]):
            self.wreg('r%d' % i, v)
        self.wreg('lr', self.sentinel)
        self.logs = []
        self.ql.emu_start(self.base + st, self.sentinel)
        r0 = self.reg('r0')
        return r0

enc = Enc()
enc.setup()
print("=== createEntity(env,1,2) ===")
r = enc.call('Java_com_zhuanzhuan_locallog_ZLogConceal_createEntity', [enc.jni_env, 1, 2])
print("ret=0x%x" % r)
print("=== getCipherKey(env,1,2) ===")
r = enc.call('Java_com_zhuanzhuan_locallog_ZLogConceal_getCipherKey', [enc.jni_env, 1, 2])
print("ret=0x%x" % r)
print("=== generateKey(env,1,2,bound=32) ===")
r = enc.call('Java_com_zhuanzhuan_locallog_ZLogKeyChain_generateKey', [enc.jni_env, 1, 2, 32])
print("ret=0x%x" % r)

# 对拍
ns = enc.captured.get('newstring', [])
sr = enc.captured.get('setregion', [])
print("\n[对拍]")
ok = True
if ns:
    for i, s in enumerate(ns):
        b = s.encode('latin1') if all(ord(c) < 256 for c in s) else s.encode('utf-8')
        match = (b == SAMPLED)
        ok &= match
        print("NewStringUTF#%d 期望=%s 实际=%s %s" % (i, SAMPLED.hex()[:32], b.hex()[:32], "MATCH" if match else "MISMATCH"))
else:
    print("!! 未捕获 NewStringUTF")
if sr:
    arr, off, ln, data = sr[0]
    match = (data == KEY32)
    ok &= match
    print("SetByteArrayRegion len=%d 期望=%s 实际=%s %s" % (ln, KEY32.hex(), data.hex(), "MATCH" if match else "MISMATCH"))
print("\n总体:", "ALL MATCH" if ok else "FAIL")
