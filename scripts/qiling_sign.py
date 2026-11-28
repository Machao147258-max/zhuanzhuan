#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Qiling 拟真执行 libsignLib.so 的 Java_com_zhuanzhuan_sign_SignUtil_getSign
与 unidbg 独立交叉验证（第三验证链）。

策略：只模拟 native 计算链路本身，用 Python 实现被调用的外部符号：
  PLT 0x73e8 get_app_sign_sha1 -> 返回固定 hex（使证书自校验通过）
  PLT 0x73f4 strcmp            -> 真实现
  PLT 0x7400 toBytes           -> 返回字节数组句柄
  PLT 0x740c getDevID          -> 返回 deviceId 字符串句柄
  PLT 0x7418 malloc            -> 自建 bump 分配器
  PLT 0x7424 __aeabi_idivmod   -> 商/余数
  PLT 0x7430 getMD5            -> 真算 MD5 并返回 hex 字符串句柄（同时记录被摘要的字节）
  PLT 0x743c free              -> no-op
JNIEnv 用假函数表（233 槽），每个槽指向唯一桩地址后 hook。
"""
import os
import sys
import struct
import hashlib
import traceback

from qiling import Qiling
from qiling.const import QL_VERBOSE

# Qiling 1.4.11 期望 unicorn>=2.1.2 的 enable_vfp(cpr_read) 签名；本机 2.1.0 不匹配 -> 降级为 no-op
try:
    import unicorn
    unicorn.Uc.enable_vfp = lambda self, *a, **k: None
except Exception:
    pass
try:
    import qiling.arch.arm as _qarm
    for _n in dir(_qarm):
        _c = getattr(_qarm, _n)
        if isinstance(_c, type) and hasattr(_c, "enable_vfp"):
            _c.enable_vfp = lambda self: None
except Exception:
    pass

SO = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\libsignLib.so"
ROOTFS = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\rootfs"
SALT = b"smiletozz"
EXPECT_SHA1 = b"57245B122E927B9DDD4B01CD67B9202B96C3ABED"

# ---- 布局 ----
JNI_ENV = 0x2F000000
JNI_TAB = 0x2F001000
STUB_BASE = 0x2F002000
STUB_STRIDE = 0x10
N_SLOT = 233
STACK_BASE = 0x2F100000
STACK_SIZE = 0x20000
HEAP_BASE = 0x2F200000
HEAP_SIZE = 0x100000
DATA_BASE = 0x2F400000
DATA_SIZE = 0x20000
SENTINEL = 0x2F600000

# PLT 桩偏移（来自 plt_map2 校准）
P_APPSIGN = 0x73E8
P_STRCMP = 0x73F4
P_TOBYTES = 0x7400
P_GETDEVID = 0x740C
P_MALLOC = 0x7418
P_IDIVMOD = 0x7424
P_GETMD5 = 0x7430
P_FREE = 0x743C

GETSIGN_OFF = 0x817C
GETSIGN_SIZE = 380


class Emu:
    def __init__(self):
        self.ql = None
        self.base = 0
        self.heap_ptr = HEAP_BASE
        self.data_ptr = DATA_BASE
        self.objs = {}          # handle -> (kind, value)
        self.next_handle = 0x1000
        self.jni_log = []
        self.md5_input = None
        self.sign_result = None
        self.device_id = b"testdeviceid0123456789"
        self.payload = b"a=1&b=2"

    # ---------- 内存工具 ----------
    def _ensure(self, p, n):
        """保证 [p, p+n) 所在页已映射"""
        pg0 = p & ~0xFFF
        pg1 = (p + n + 0xFFF) & ~0xFFF
        pg = pg0
        while pg < pg1:
            try:
                self.ql.mem.map(pg, 0x1000, perms=7)
            except Exception:
                pass
            pg += 0x1000

    def alloc(self, n, align=8):
        p = (self.heap_ptr + align - 1) & ~(align - 1)
        n = max(n, 1)
        self.heap_ptr = p + n
        if self.heap_ptr > HEAP_BASE + HEAP_SIZE:
            raise RuntimeError("heap exhausted")
        self._ensure(p, n)
        return p

    def put_bytes(self, b, zero=True):
        p = (self.data_ptr + 7) & ~7
        blob = b + (b"\x00" if zero else b"")
        self.data_ptr = p + len(blob)
        self._ensure(p, len(blob))
        self.ql.mem.write(p, blob)
        return p

    def new_obj(self, kind, value):
        h = self.next_handle
        self.next_handle += 4
        self.objs[h] = (kind, value)
        return h

    def reg_read(self, name):
        return self.ql.arch.regs.read(name)

    def reg_write(self, name, val):
        self.ql.arch.regs.write(name, val & 0xFFFFFFFF)

    # ---------- 搭台 ----------
    def setup(self):
        from qiling.const import QL_OS, QL_ARCH
        ql = Qiling([SO], rootfs=ROOTFS,
                    archtype=QL_ARCH.ARM, ostype=QL_OS.LINUX,
                    verbose=QL_VERBOSE.DISABLED)
        self.ql = ql
        # 库加载基址：优先 Qiling loader 记录
        self.base = ql.loader.load_address or 0
        print("[*] load_address = 0x%x" % self.base)

        self.stack_base = ql.mem.map_anywhere(STACK_SIZE)
        self.heap_base = ql.mem.map_anywhere(HEAP_SIZE)
        self.data_base = ql.mem.map_anywhere(DATA_SIZE)
        self.sentinel = ql.mem.map_anywhere(0x1000)
        self.jni_env = ql.mem.map_anywhere(0x1000)
        self.jni_tab = ql.mem.map_anywhere(0x4000)
        self.stub_base = ql.mem.map_anywhere(STUB_STRIDE * (N_SLOT + 2))
        globals().update(JNI_ENV=self.jni_env, JNI_TAB=self.jni_tab, STUB_BASE=self.stub_base,
                         SENTINEL=self.sentinel, HEAP_BASE=self.heap_base,
                         DATA_BASE=self.data_base, STACK_BASE=self.stack_base)
        self.heap_ptr = HEAP_BASE
        self.data_ptr = DATA_BASE

        # JNIEnv: [0]=&table
        ql.mem.write(JNI_ENV, struct.pack("<I", JNI_TAB))
        for i in range(N_SLOT):
            addr = STUB_BASE + i * STUB_STRIDE
            ql.mem.write(JNI_TAB + 4 * i, struct.pack("<I", addr))
            # 桩内容：无限循环（不会被真正执行，因为我们 hook 了）
            ql.mem.write(addr, struct.pack("<I", 0xE1A0E1A0)[:4])
            ql.hook_address(lambda q, idx=i: self.jni_dispatch(idx), addr)

        # 常量
        self.p_sha1 = self.put_bytes(EXPECT_SHA1 + b"\x00")
        self.p_salt = self.put_bytes(SALT + b"\x00")
        print("[*] const sha1 @0x%x, salt @0x%x" % (self.p_sha1, self.p_salt))

        # 外部符号 hook（PLT 桩）
        for off, fn in ((P_APPSIGN, self.h_appsign), (P_STRCMP, self.h_strcmp),
                        (P_TOBYTES, self.h_tobytes), (P_GETDEVID, self.h_getdevid),
                        (P_MALLOC, self.h_malloc), (P_IDIVMOD, self.h_idivmod),
                        (P_GETMD5, self.h_getmd5), (P_FREE, self.h_free)):
            ql.hook_address(lambda q, f=fn: f(), self.base + off)

        # 哨兵：函数返回后停住
        ql.hook_address(lambda q: q.emu_stop(), SENTINEL)

    # ---------- 返回辅助 ----------
    def _ret(self, val=0, extra=None):
        import os as _os
        if _os.environ.get("QDBG"):
            print("RET val=0x%x lr=0x%x" % (val, self.reg_read("lr")))
        lr = self.reg_read("lr")
        self.reg_write("r0", val)
        if extra:
            for r, v in extra.items():
                self.reg_write(r, v)
        self.reg_write("pc", lr & ~1)
        # 写 pc 可能清掉 T 位 -> 每次返回都强制 Thumb 态
        self._force_thumb()

    def _force_thumb(self):
        import unicorn.arm_const as ac
        c = self.ql.uc.reg_read(ac.UC_ARM_REG_CPSR)
        self.ql.uc.reg_write(ac.UC_ARM_REG_CPSR, (c | 0x20) & 0xFFFFFFFF)

    def _stack_arg(self, idx):
        """idx=4 表示第5个参数（r0..r3 之后的第1个栈参数）"""
        sp = self.reg_read("sp")
        off = (idx - 4) * 4
        return struct.unpack("<I", self.ql.mem.read(sp + off, 4))[0]

    # ---------- 外部符号实现 ----------
    def h_appsign(self):
        val = getattr(self, "app_sign_ptr", 0) or self.p_sha1
        if val < self.base:          # 记录的是镜像内 VA，需要绝对化
            val = self.base + val
        self.jni_log.append("get_app_sign_sha1() -> 0x%x" % val)
        self._ret(val)

    def _rdstr(self, addr):
        base = self.ql.loader.load_address
        for cand in (addr, base + addr):
            try:
                s = self.ql.mem.string(cand)
                if s:
                    return s, cand
            except Exception:
                pass
        return "", addr

    def h_strcmp(self):
        a = self.reg_read("r0")
        b = self.reg_read("r1")
        sa, aa = self._rdstr(a)
        sb, bb = self._rdstr(b)
        r = 0 if sa == sb else (1 if sa > sb else -1)
        self.jni_log.append("strcmp(0x%x=%r, 0x%x=%r)=%d" % (a, sa[:24], b, sb[:24], r))
        self._ret(r & 0xFFFFFFFF)

    def h_tobytes(self):
        js = self.reg_read("r1")
        kind, val = self.objs.get(js, ("?", b""))
        buf = val if isinstance(val, (bytes, bytearray)) else b""
        n = self.new_obj("bytes", bytearray(buf))
        self.jni_log.append("toBytes(handle=0x%x,%r) -> 0x%x" % (js, bytes(buf)[:24], n))
        self._ret(n)

    def h_getdevid(self):
        h = self.new_obj("str", self.device_id)
        self.jni_log.append("getDevID() -> 0x%x %r" % (h, self.device_id))
        self._ret(h)

    def h_malloc(self):
        n = self.reg_read("r0")
        p = self.alloc(max(n, 1) + 8)
        self.jni_log.append("malloc(%d)=0x%x" % (n, p))
        self._ret(p)

    def h_free(self):
        self.jni_log.append("free(0x%x)" % self.reg_read("r0"))
        self._ret(0)

    def h_idivmod(self):
        n = struct.unpack("<i", struct.pack("<I", self.reg_read("r0")))[0]
        d = struct.unpack("<i", struct.pack("<I", self.reg_read("r1")))[0]
        if d == 0:
            q, r = 0, 0
        else:
            q = abs(n) // abs(d)
            if (n < 0) != (d < 0):
                q = -q
            r = n - q * d
        self._ret(q & 0xFFFFFFFF, {"r1": r & 0xFFFFFFFF})

    def h_getmd5(self):
        arr = self.reg_read("r1")
        kind, val = self.objs.get(arr, ("?", bytearray()))
        data = bytes(val)
        self.md5_input = data
        dg = hashlib.md5(data).hexdigest()
        h = self.new_obj("str", dg.encode())
        self.jni_log.append("getMD5(len=%d, tail=%r) -> %s" % (len(data), data[-9:], dg))
        self._ret(h)

    # ---------- JNI 分发 ----------
    def jni_dispatch(self, idx):
        a1, a2, a3 = self.reg_read("r1"), self.reg_read("r2"), self.reg_read("r3")
        tag = "JNI[%d]" % idx
        if idx == 23:      # DeleteLocalRef
            self.jni_log.append("%s DeleteLocalRef(0x%x)" % (tag, a1))
            return self._ret(0)
        if idx == 171:     # 观测为 GetArrayLength/GetStringUTFLength
            kind, val = self.objs.get(a1, ("?", b""))
            n = len(val)
            self.jni_log.append("%s LEN(handle=0x%x)=%d" % (tag, a1, n))
            return self._ret(n)
        if idx == 184:     # 观测为 GetByteArrayElements/GetStringUTFChars
            kind, val = self.objs.get(a1, ("?", b""))
            buf = bytes(val)
            p = self.put_bytes(buf + b"\x00")
            self.jni_log.append("%s PTR(handle=0x%x,%r)=0x%x" % (tag, a1, buf[:12], p))
            return self._ret(p)
        if idx == 176:     # NewByteArray
            h = self.new_obj("bytes", bytearray(a1))
            self.jni_log.append("%s NewByteArray(%d)=0x%x" % (tag, a1, h))
            return self._ret(h)
        if idx == 208:     # SetByteArrayRegion(arr, start, len, buf)
            buf = self._stack_arg(4)
            kind, val = self.objs.get(a1, ("?", bytearray()))
            if kind == "bytes":
                data = bytes(self.ql.mem.read(buf, a3))
                start = a2
                need = start + a3
                if len(val) < need:
                    val.extend(b"\x00" * (need - len(val)))
                val[start:need] = data
                self.jni_log.append("%s SetByteArrayRegion(arr=0x%x,off=%d,len=%d,%r)"
                                    % (tag, a1, start, a3, data[:12]))
            return self._ret(0)
        if idx == 192:     # ReleaseByteArrayElements
            self.jni_log.append("%s ReleaseByteArrayElements(0x%x,0x%x,0x%x)" % (tag, a1, a2, a3))
            return self._ret(0)
        self.jni_log.append("%s UNKNOWN args=(0x%x,0x%x,0x%x)" % (tag, a1, a2, a3))
        return self._ret(0)

    # ---------- 调用 ----------
    def _trace(self, lo, hi):
        import unicorn
        import unicorn.arm_const as ac
        R = ac.UC_ARM_REG_R0

        def cb(uc, addr, size, user):
            print("TR 0x%04x r0=0x%08x r1=0x%08x r2=0x%08x r3=0x%08x lr=0x%08x"
                  % (addr, uc.reg_read(R), uc.reg_read(R + 1), uc.reg_read(R + 2),
                     uc.reg_read(R + 3), uc.reg_read(ac.UC_ARM_REG_LR)))
        self.ql.uc.hook_add(unicorn.UC_HOOK_CODE, cb, None, self.base + lo, self.base + hi)

    def call_getsign(self, payload, device_id, max_insn=200000):
        self.payload = payload if isinstance(payload, bytes) else payload.encode()
        self.device_id = device_id if isinstance(device_id, bytes) else device_id.encode()
        self.md5_input = None
        self.jni_log = []
        self.objs.clear()
        self.heap_ptr = HEAP_BASE
        self.data_ptr = DATA_BASE
        # 常量重建（避免被覆盖）
        self.p_sha1 = self.put_bytes(EXPECT_SHA1 + b"\x00")
        self.p_salt = self.put_bytes(SALT + b"\x00")

        ph = self.new_obj("str", bytearray(self.payload))
        fn = self.base + GETSIGN_OFF
        sp = STACK_BASE + STACK_SIZE - 0x100
        self.ql.mem.write(sp, b"\x00" * 0x100)
        for r, v in (("r0", JNI_ENV), ("r1", 0x7777), ("r2", ph), ("r3", 0x8888),
                     ("sp", sp), ("lr", SENTINEL | 1), ("pc", fn)):
            self.reg_write(r, v)
        # Thumb mode: write unicorn CPSR.T
        import unicorn.arm_const as ac
        import os
        if os.environ.get("QTRACE"):
            self._trace(0x8180, 0x8270)
        cpsr0 = self.ql.uc.reg_read(ac.UC_ARM_REG_CPSR)
        newc = (cpsr0 | 0x20) & 0xFFFFFFFF
        self.ql.uc.reg_write(ac.UC_ARM_REG_CPSR, newc)
        print("[*] cpsr 0x%08x -> 0x%08x T=%d" % (cpsr0, newc, (newc >> 5) & 1))
        # unicorn 规定：ARM 下 Thumb 需 begin 地址 bit0=1
        self.ql.uc.emu_start(fn | 1, SENTINEL, count=max_insn)
        r0 = self.reg_read("r0")
        kind, val = self.objs.get(r0, ("?", b""))
        self.sign_result = bytes(val) if kind == "str" else None
        return self.sign_result


def fixup(emu):
    """补做动态链接器该做的事：
       1) 应用 R_ARM_RELATIVE 重定位（Qiling 无 ld.so 时不做）
       2) 把「本库内定义」的导入符号填入 GOT（如数据符号 app_sing_str）
       3) 把 p_sha1 指向本库 .data 中真正的期望签名串
    """
    import struct
    from elftools.elf.elffile import ELFFile
    ql, base = emu.ql, emu.base
    e = ELFFile(open(SO, "rb"))
    dynsym = e.get_section_by_name(".dynsym")
    syms = list(dynsym.iter_symbols())

    def rd32(va):
        return struct.unpack("<I", ql.mem.read(base + va, 4))[0]

    def wr32(va, val):
        ql.mem.write(base + va, struct.pack("<I", val & 0xFFFFFFFF))

    n_rel = n_got = 0
    for sec in e.iter_sections():
        if sec.name not in (".rel.dyn", ".rela.dyn"):
            continue
        for r in sec.iter_relocations():
            off, typ = r["r_offset"], r["r_info_type"]
            if typ == 23:                       # R_ARM_RELATIVE
                old = rd32(off)
                if old == 0 or old >= base:
                    continue
                wr32(off, base + old)
                n_rel += 1
            elif typ in (21, 22) and r["r_info_sym"]:   # JUMP_SLOT / GLOB_DAT
                sy = syms[r["r_info_sym"]]
                if sy["st_shndx"] in ("SHN_UNDEF", "SHN_ABS"):
                    continue
                wr32(off, base + sy["st_value"])
                n_got += 1
    print("fixup: rel=%d got=%d base=0x%x" % (n_rel, n_got, base))

    # 期望签名串：app_sing_str 是一个 char*，指向 .rodata 中的 40 位 SHA1
    for sy in syms:
        if sy.name == "app_sing_str" and sy["st_shndx"] not in ("SHN_UNDEF", "SHN_ABS"):
            ptr = rd32(sy["st_value"])
            sval = ql.mem.string(ptr) or ""
            print("fixup: app_sing_str @0x%x -> 0x%x %r" % (sy["st_value"], ptr, sval[:44]))
            if sval:
                emu.p_sha1 = ptr
                emu.app_sign_ptr = ptr
            break


def main():
    emu = Emu()
    emu.setup()
    fixup(emu)
    cases = [
        (b"a=1&b=2", b"testdeviceid0123456789", "001f7714f7c833144c4f00f5d8c200ff"),
        (b"foo=bar&baz=qux", b"testdeviceid0123456789", "ed45e83b25e15e703298832edb6b0b9e"),
        (b"x=1&y=2&z=3&k=v", b"abcdef012345", "2865a478cb2ddfcb64c4bf8ed89587c1"),
    ]
    import os as _os
    if _os.environ.get("ZZ_INPUT"):
        cases.append((_os.environ["ZZ_INPUT"].encode(), _os.environ.get("ZZ_DEV", "testdeviceid0123456789").encode(), ""))
    ok = 0
    for payload, dev, want in cases:
        try:
            got = emu.call_getsign(payload, dev)
        except Exception as e:
            print("[!] %r 执行异常: %s" % (payload, e))
            traceback.print_exc()
            got = None
        print("\n=== payload=%r dev=%r" % (payload, dev))
        print("    jni:", " | ".join(emu.jni_log))
        print("    md5_input:", emu.md5_input.hex() if emu.md5_input else None)
        gs = got.decode("utf-8", "ignore") if isinstance(got, (bytes, bytearray)) else (got or "")
        match = gs.strip().lower() == str(want).strip().lower()
        print("    sign:", gs, "want:", want, "MATCH" if match else "MISMATCH")
        if match:
            ok += 1
    print("\n[=] Qiling 交叉验证: %d/%d 一致" % (ok, len(cases)))


if __name__ == "__main__":
    main()

