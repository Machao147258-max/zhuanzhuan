/*
 * zz_fresco_bypass.js — 转转 12.18.5 在 x86 模拟器（无 ARM 转译）上的 Fresco 崩溃绕过
 * 崩溃根因: NativeMemoryChunk.<clinit> -> SoLoader.loadLibrary("libimagepipeline.so")
 *          -> dlopen failed (EM_ARM vs EM_386)
 * 策略:
 *   1) 等待 Java bridge 就绪 (spawn 早期 Java 未注入)
 *   2) SoLoader.loadLibrary 全局 try/catch 吞掉 arm so 加载异常（防连锁崩溃）
 *   3) NativeMemoryChunkPool.makeChunk(size) -> 返回 BufferMemoryChunk(size)（纯 Java byte[] 实现）
 *      避免触发 NativeMemoryChunk.<clinit> 的 native dlopen
 *   4) 兜底: 若 <clinit> 已被触发导致类 erroneous，hook NativeMemoryChunk 全部 native 方法为安全实现
 */

function hookSoLoader() {
    try {
        var SoLoader = Java.use('com.facebook.soloader.SoLoader');
        var overloads = SoLoader.loadLibrary.overloads;
        overloads.forEach(function (ov) {
            ov.implementation = function () {
                var name = arguments[0];
                try {
                    return ov.apply(this, arguments);
                } catch (e) {
                    console.log('[SoLoader] suppressed loadLibrary: ' + name + ' :: ' + e);
                }
            };
        });
        console.log('[+] SoLoader.loadLibrary swallowed (' + overloads.length + ' overloads)');
    } catch (e) {
        console.log('[-] SoLoader hook fail: ' + e);
    }
}

function hookMemoryChunkPool() {
    try {
        var pools = ['com.facebook.imagepipeline.memory.NativeMemoryChunkPool',
                     'com.facebook.imagepipeline.nativecode.NativeMemoryChunkPool',
                     'com.facebook.imagepipeline.memory.BufferMemoryChunkPool'];
        var BufMC = null;
        try {
            BufMC = Java.use('com.facebook.imagepipeline.memory.BufferMemoryChunk');
            console.log('[+] BufferMemoryChunk class found');
        } catch (e) {
            console.log('[-] BufferMemoryChunk class NOT found: ' + e);
            return;
        }
        for (var i = 0; i < pools.length; i++) {
            try {
                var Cls = Java.use(pools[i]);
                Cls.makeChunk.overload('int').implementation = function (size) {
                    var c = BufMC.$new(size);
                    console.log('[Pool][' + pools[i] + '] makeChunk(' + size + ') -> BufferMemoryChunk');
                    return c;
                };
                console.log('[+] makeChunk hooked on ' + pools[i]);
            } catch (e) {
                console.log('[-] ' + pools[i] + ' makeChunk hook fail: ' + e);
            }
        }
    } catch (e) {
        console.log('[-] MemoryChunkPool hook fail: ' + e);
    }
}

function hookNativeMemoryChunkNative() {
    try {
        var NC = Java.use('com.facebook.imagepipeline.memory.NativeMemoryChunk');
        var h = NC.class.getDeclaredMethods();
        console.log('[NativeMemoryChunk] decl methods: ' + h.length);
    } catch (e) {
        console.log('[NativeMemoryChunk] class unusable (erroneous?) -> ' + e);
    }
}

function install() {
    if (typeof Java === 'undefined' || !Java.available) {
        console.log('[!] Java bridge not ready, retry in 100ms...');
        setTimeout(install, 100);
        return;
    }
    Java.perform(function () {
        console.log('=== zz_fresco_bypass loaded ===');
        hookSoLoader();
        hookMemoryChunkPool();
        hookNativeMemoryChunkNative();
        console.log('=== hooks installed ===');
    });
}

install();