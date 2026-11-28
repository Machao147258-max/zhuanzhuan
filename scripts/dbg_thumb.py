# -*- coding: utf-8 -*-
"""最小化：验证 Qiling 下 Thumb 执行 getSign 前几条指令是否解码正确"""
import struct, traceback
import unicorn, unicorn.arm_const as ac
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB

unicorn.Uc.enable_vfp = lambda self, *a, **k: None
import qiling.arch.arm as _qarm
for _n in dir(_qarm):
    _c = getattr(_qarm, _n)
    if isinstance(_c, type) and hasattr(_c, "enable_vfp"):
        _c.enable_vfp = lambda self: None

from qiling import Qiling
from qiling.const import QL_VERBOSE, QL_OS, QL_ARCH

W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
SO = W + r"\libsignLib.so"
ROOTFS = W + r"\rootfs"

ql = Qiling([SO], rootfs=ROOTFS, archtype=QL_ARCH.ARM, ostype=QL_OS.LINUX,
            verbose=QL_VERBOSE.DISABLED)
base = ql.loader.load_address
print("base = 0x%x" % base)
fn = base + 0x817c
code = bytes(ql.mem.read(fn, 32))
print("bytes:", code.hex())
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
for i in md.disasm(code, fn):
    print("  0x%x: %s %s" % (i.address, i.mnemonic, i.op_str))

# stack
stack = 0x2E000000
try:
    ql.mem.map(stack, 0x20000, perms=7)
    print("stack ok at 0x%x" % stack)
except Exception as e:
    stack = ql.mem.map_anywhere(0x20000)
    print("stack fallback 0x%x (%s)" % (stack, e))

sentinel = ql.mem.map_anywhere(0x1000)
ql.mem.write(sentinel, b"\xfe\xff\xff\xea" + b"\x00" * 12)  # b . (ARM) guard
ql.hook_address(lambda q: q.emu_stop(), sentinel)

n = [0]
def on_code(ql, addr, size, user=None):
    n[0] += 1
    if n[0] <= 12:
        ins = next(md.disasm(bytes(ql.mem.read(addr, 4)), addr), None)
        print("  [%02d] 0x%x  %s" % (n[0], addr, (ins.mnemonic + " " + ins.op_str) if ins else "??"))
    if n[0] > 400:
        ql.emu_stop()

ql.hook_code(on_code)

for r, v in (("r0", 0x40000000), ("r1", 0x7777), ("r2", 0x8888), ("r3", 0x9999),
             ("sp", stack + 0x1F000), ("lr", sentinel | 1), ("pc", fn)):
    ql.arch.regs.write(r, v)
cpsr = ql.uc.reg_read(ac.UC_ARM_REG_CPSR)
ql.uc.reg_write(ac.UC_ARM_REG_CPSR, (cpsr | 0x20) & 0xFFFFFFFF)
print("cpsr 0x%08x T=%d pc=0x%x" % (cpsr, ((cpsr | 0x20) >> 5) & 1, ql.arch.regs.pc))

try:
    ql.uc.emu_start(fn | 1, sentinel, count=60)
    print("done, executed", n[0], "insns; pc=0x%x lr=0x%x r0=0x%x"
          % (ql.arch.regs.pc, ql.arch.regs.lr, ql.arch.regs.r0))
except Exception as e:
    print("EXC:", type(e).__name__, e)
    print("pc=0x%x lr=0x%x" % (ql.arch.regs.pc, ql.arch.regs.lr))
    traceback.print_exc()
