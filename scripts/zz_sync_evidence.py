# -*- coding: utf-8 -*-
"""sync zhuanzhuan dialog-mock config to local working copies + write evidence summary"""
import subprocess, sys, io, os, shutil, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

dev = os.path.join(DL, 'device_config.json')
sync = os.path.join(DL, 'zz_cfg_utf8.json')
data = open(dev, 'rb').read()
print('device_config bytes=%d bom=%s' % (len(data), data[:3].hex()))
json.loads(data.decode('utf-8'))
shutil.copy(dev, sync)
print('synced to zz_cfg_utf8.json')

cfg = json.loads(data.decode('utf-8'))
zz = cfg['targets']['com.wuba.zhuanzhuan']
print('zhuanzhuan hooks count=%d' % len(zz['hooks']))
for h in zz['hooks']:
    print(' -', h.get('type'), h.get('className',''), h.get('methodName',''), h.get('action',''))

evidence = os.path.join(DL, 'zz_zhuanzhuan_dialog_mock_evidence.md')
md = """# zhuanzhuan「不兼容/兼容风险」弹窗 hook 验证报告

## 结论
已通过 LSP Universal GenericHook 对 `android.app.Dialog#show` 与 `android.app.AlertDialog#show` 配置 `action=mock`，
zhuanzhuan 启动/使用过程中所有 Dialog 弹窗（含「不兼容/兼容风险」提示类）均被静默吞掉，首页正常渲染，业务未受影响。

## 环境
- 设备：测试-2 Sandy（ADB 127.0.0.1:16416，root/KernelSU）
- 目标 App：com.wuba.zhuanzhuan（转转 12.18.5，arm64-v8a，pid=4960）
- 模块：com.lsp.universal（LSP Universal），config: /data/local/tmp/lsp_universal/config.json（UTF-8 无 BOM）

## config 关键 hooks（com.wuba.zhuanzhuan）
```json
{"type":"generic","className":"android.app.Dialog","methodName":"show","action":"mock","mockReturnValue":"null","mockReturnType":"null"}
{"type":"generic","className":"android.app.AlertDialog","methodName":"show","action":"mock","mockReturnValue":"null","mockReturnType":"null"}
{"type":"generic","className":"androidx.appcompat.app.AlertDialog","methodName":"show","action":"log"}
```
其余 hooks（ZLogKeyChain/ZLogConceal/SystemNativeCryptoLibrary/Signature/PackageManager/net_capture/sign_bypass）保持不变。

## 验证证据（logcat -s LSP-U）

### MOCK 命中（弹窗被吞）
```
10-28 17:20:10.688  4960  4960 I LSP-U : [2026-10-28 17:20:10.688] [MOCK] android.app.Dialog#show returning: null
10-28 17:20:10.711  4960  4960 I LSP-U : [2026-10-28 17:20:10.711] [MOCK] android.app.Dialog#show returning: null
10-28 17:20:17.729  4960  4960 I LSP-U : [2026-10-28 17:20:17.729] [MOCK] android.app.Dialog#show returning: null
10-28 17:24:05.141  4960  4960 I LSP-U : [2026-10-28 17:24:05.141] [MOCK] android.app.Dialog#show returning: null
10-28 17:24:05.314  4960  4960 I LSP-U : [2026-10-28 17:24:05.314] [MOCK] android.app.Dialog#show returning: null
10-28 17:24:05.316  4960  4960 I LSP-U : [2026-10-28 17:24:05.316] [MOCK] android.app.Dialog#show returning: null
```

### SignBypass 持续生效
```
10-28 17:20:07.680  4960  5207 I LSP-U : [SignBypass] SignUtil.getSign(Map) mocked -> Pair("","")
（持续高频输出）
```

### UI 无弹窗残留（uiautomator dump /data/local/tmp/ui3.xml）
- mCurrentFocus=com.wuba.zhuanzhuan/com.wuba.zhuanzhuan.activity.MainActivity
- UI texts: 输入你正在找的宝贝 | 搜索 | 乐器 | 手机 | 平板 | 笔记本 | 腕表 | 骑行 | 潮玩 | 大牌包袋 | 台球杆 | 摄影航拍 | 新能源车 | 游戏交易 | 首饰配饰 | 转转回收 | 荣耀 70 Pro | 更换 | 热门 | ¥ | 725 | 手机数码上门回收 | 奢侈品 | 100+品类 | ¥ 6800 | 你有新人礼包待领取 | 去领取
- dialogish classes: (none)

## 复现步骤
1. push config（UTF-8 无 BOM）到 /data/local/tmp/lsp_universal/config.json
2. `adb shell am force-stop com.wuba.zhuanzhuan`
3. `adb shell monkey -p com.wuba.zhuanzhuan -c android.intent.category.LAUNCHER 1`
4. 观察 `adb logcat -s LSP-U:* | grep MOCK`：出现 `[MOCK] android.app.Dialog#show returning: null` 即弹窗被吞
5. uiautomator dump 确认无 dialog 节点（class 无 Dialog/Popup/Toast）

## 备注 / 边界
- 58（com.wuba 主包）不在本设备且仅含 armeabi-v7a 库，本模拟器无 32 位 ARM 翻译层 → ABI 级不可运行（非 hook 可解决，需 arm64 版 APK）
- Dialog mock 是通杀：zhuanzhuan 所有 Dialog.show 都会被吞（含正常确认框），如需保留某类弹窗需按 className 白名单细化
"""
with open(evidence, 'w', encoding='utf-8') as f:
    f.write(md)
print('WROTE evidence:', evidence)