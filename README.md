# 逆向分析脚本集

 Android 应用静态测绘与动态观测用的分析脚本，按分析过程整理。脚本保留原样，未做脱敏处理，里面的包名、域名、路径都是当时的真实值。

## 内容

共 842 个脚本：

- 821 个 Python（`.py`）
- 12 个 Frida 脚本（`.js`）
- 8 个 PowerShell（`.ps1`）
- 1 个 Shell（`.sh`）

按目录分：

| 目录 | 数量 | 用途 |
|---|---|---|
| `scripts/` | 736 | 主分析脚本。拆包、签名复现、JNI 追链、日志解密、证书解析、WebView 桥、检测对抗、接口探测、真机操作 |
| `_analysis/` | 102 | 逆向分析阶段的辅助脚本与探针，含若干 zz_probe_scripts 子目录 |
| `dex/` | 3 | DEX 解析与类提取 |
| `unidbg/` | 1 | unidbg 签名拟真 |

主目录里的脚本按前缀大致分这些类：

- 拆包与静态：`cert_*`、`disasm_*`、`capstone_*`、`elf_*`、`dex_*`、`baksmali*`
- 签名复现：`sign*`、`verify_sign*`、`zz_sign*`、`build*`
- 拟真与追链：`blx_trace`、`dbg_*`、`annotate_plt`、`plt_map*`
- 日志与证书：`asset_decode*`、`cert_parse`、`cert_sha1`
- WebView 与组件：`check_*`、`confirm_*`、`continue_*`
- 接口探测：`api_*`、`attack_*`、`analyze_captured*`
- 检测对抗：`detect*`、`anti*`、`trace*`

## 说明

本仓库只收录分析脚本，不含反编译源码、样本文件、分析报告与观测文档。脚本按当时分析时的状态保留，部分脚本依赖本地路径和外部工具，未做可运行性整理。
