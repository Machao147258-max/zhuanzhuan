# -*- coding: utf-8 -*-
"""拟真 frida 注入：在 Qiling 拟真环境里复刻 Interceptor.attach(onEnter/onLeave) 语义
用法: 加载 qiling_sign_zz.Emulator, 在其上挂 frida 风格 hook
  emu_frida.attach(0x817C, onEnter_打印参数, onLeave_打印返回)
"""
import os, sys, importlib.util, struct

sys.path.insert(0, r'F:\apk逆向,测试\转转\scripts')
spec = importlib.util.spec_from_file_location('qzz', r'F:\apk逆向,测试\转转\scripts\qiling_sign_zz.py')
qzz = importlib.util.module_from_spec(spec)
spec.loader.exec_module(qzz)
Emu, SO, GETSIGN_OFF = qzz.Emu, qzz.SO, qzz.GETSIGN_OFF

# 类级 patch getMD5 桩：在 setup() 闭包创建前生效，打印 frida onLeave 等价输出
_ORIG_GETMD5 = qzz.Emu.h_getmd5


def _wrapped_getmd5(self):
    _ORIG_GETMD5(self)
    r0 = self.reg_read('r0')
    kind, val = self.objs.get(r0, ('?', b''))
    s = bytes(val).decode('utf-8', 'replace') if isinstance(val, (bytes, bytearray)) else repr(val)
    print('[+] (onLeave via getMD5) r0=0x%08x -> %r' % (r0, s))


qzz.Emu.h_getmd5 = _wrapped_getmd5


class EmuFrida:
    """frida Interceptor 拟真层"""

    def __init__(self):
        self.emu = Emu()
        self.emu.setup()
        qzz.fixup(self.emu)
        self.base = self.emu.base
        self.hooks = []          # (addr, fn)
        self._installed = False

    def attach(self, offset, on_enter=None, on_leave=None):
        """frida Interceptor.attach(module.base.add(offset), {onEnter, onLeave})"""
        addr = self.base + offset
        rec = {'off': offset, 'enter': on_enter, 'leave': on_leave,
               'enter_fired': 0, 'leave_fired': 0}
        self.hooks.append(rec)

    def _install(self):
        if self._installed:
            return
        import unicorn
        import unicorn.arm_const as ac

        def cb(uc, addr, size, user):
            a = addr & ~1          # 掩掉 Thumb bit0
            for rec in self.hooks:
                if a == (self.base + rec['off']):
                    rec['enter_fired'] += 1
                    if rec['enter']:
                        rec['enter'](self.emu, addr)
                if a == qzz.SENTINEL and rec['leave']:
                    rec['leave_fired'] += 1
                    rec['leave'](self.emu, addr)
        # 同时挂 0x817C(函数入口) 与 SENTINEL(返回点)
        self.emu.ql.uc.hook_add(unicorn.UC_HOOK_CODE, cb, None,
                                0, 0xFFFFFFFF)
        self._installed = True

    def call(self, payload, dev):
        self._install()
        return self.emu.call_getsign(payload, dev)


def arg_str(emu, handle):
    """解析 handle -> 字符串（拟真 JNI 对象表）"""
    kind, val = emu.objs.get(handle, ('?', b''))
    if isinstance(val, (bytes, bytearray)):
        return bytes(val).decode('utf-8', 'replace')
    return '%s(%r)' % (kind, val)


def main():
    fr = EmuFrida()
    print('[*] module base = 0x%x  (libsignLib.so)' % fr.base)
    print()

    # frida 风格 hook：Java_com_zhuanzhuan_sign_SignUtil_getSign 入口 0x817C
    def onEnter(emu, addr):
        env = emu.reg_read('r0')
        clz = emu.reg_read('r1')
        jstr = emu.reg_read('r2')
        ctx = emu.reg_read('r3')
        print('[*] Called: libsignLib!Java_com_zhuanzhuan_sign_SignUtil_getSign')
        print('        r0 env      = 0x%08x' % env)
        print('        r1 clazz    = 0x%08x' % clz)
        print('        r2 sortParams = 0x%08x -> %r' % (jstr, arg_str(emu, jstr)))
        print('        r3 context  = 0x%08x' % ctx)
        print('        Backtrace  : 0x%08x (调用方) -> 0x%08x' % (emu.reg_read('lr'), emu.reg_read('pc')))

    def onLeave(emu, addr):
        r0 = emu.reg_read('r0')
        kind, val = emu.objs.get(r0, ('?', b''))
        s = bytes(val).decode('utf-8', 'replace') if isinstance(val, (bytes, bytearray)) else repr(val)
        print('[+] Return (0x%08x): %r' % (r0, s))

    fr.attach(0x817C, on_enter=onEnter, on_leave=onLeave)

    # 第二个 frida 式 hook：变换循环 0x8224（每调用打印一次）
    last_x = [None]
    def onLoop(emu, addr):
        x = None
        print('     [insn] 0x8224 变换循环命中 r0=0x%x r1=0x%x (in/dev 指针)' % (
            emu.reg_read('r0'), emu.reg_read('r1')))
    # 挂到 0x8224（注意:变幻循环里反复命中,只看第一次）
    fr.hooks.append({'off': 0x8224, 'enter': lambda e, a: onLoop(e, a),
                     'leave': None, 'enter_fired': 0, 'leave_fired': 0})

    for payload, dev in [('a=1&b=2', 'testdeviceid0123456789'),
                         ('keyword=iphone&page=1', '0123456789abcdef0123456789abcdef')]:
        print('=' * 68)
        print('[*] frida -p 拟真注入, call getSign(%r, dev=%r)' % (payload, dev))
        got = fr.call(payload.encode(), dev.encode())
        print('[=] sign = %r' % (got.decode() if isinstance(got, (bytes, bytearray)) else got))
        print()


if __name__ == '__main__':
    main()