#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 APK 内所有 classesN.dex 提取可打印字符串并分类（URL/域名/密钥/IP/路径）。"""
import os, re, sys, zipfile, collections

APK = r"F:\apk逆向,测试\转转\com.wuba.zhuanzhuan_12.13.0.apk"
OUT = r"F:\apk逆向,测试\转转\dexstrings"

RUN = re.compile(rb"[\x20-\x7e]{5,}")

def runs(blob):
    for m in RUN.finditer(blob):
        yield m.group().decode("ascii", "ignore")

def main():
    os.makedirs(OUT, exist_ok=True)
    z = zipfile.ZipFile(APK)
    dexs = sorted([n for n in z.namelist() if re.fullmatch(r"classes\d*\.dex", n)],
                  key=lambda s: (len(s), s))
    allstr = set()
    per = {}
    for name in dexs:
        data = z.read(name)
        s = set(runs(data))
        per[name] = s
        allstr |= s
        print(f"[+] {name}: {len(data)/1e6:.1f} MB, {len(s)} strings")
    with open(os.path.join(OUT, "all_strings.txt"), "w", encoding="utf-8") as f:
        for x in sorted(allstr):
            f.write(x + "\n")
    print(f"[=] total unique strings: {len(allstr)}")

    def dump(fn, pred, title):
        sel = sorted(x for x in allstr if pred(x))
        with open(os.path.join(OUT, fn), "w", encoding="utf-8") as f:
            f.write("\n".join(sel))
        print(f"[+] {title}: {len(sel)} -> {fn}")
        return sel

    urls = dump("urls.txt", lambda s: re.search(r"(https?|wss?)://", s), "URL")
    dump("domains.txt", lambda s: re.fullmatch(r"[a-z0-9][a-z0-9\-\.]{3,60}\.(com|cn|net|org|io|cc|tv|info|top|xyz|vip|me|co|so|app|link|site|online|shop)", s, re.I), "域名候选")
    dump("ips.txt", lambda s: re.fullmatch(r"(?:\d{1,3}\.){3}\d{1,3}(?::\d+)?", s), "IP")
    dump("secrets.txt", lambda s: re.search(r"(?i)(secret|passwd|password|apikey|api_key|access_?key|appkey|app_key|token|aes|des|md5|sha1|hmac|sign|private|BEGIN RSA|AKID|AKIA|LTAI)", s), "密钥/算法关键字")
    dump("paths.txt", lambda s: re.fullmatch(r"/[A-Za-z0-9_\-/\.{}\$:]{2,80}", s), "API/文件路径")
    # 中文/敏感业务词
    with open(os.path.join(OUT, "urls_by_host.txt"), "w", encoding="utf-8") as f:
        hosts = collections.Counter()
        for u in urls:
            m = re.search(r"https?://([^/\s:]+)", u)
            if m:
                hosts[m.group(1)] += 1
        for h, c in hosts.most_common():
            f.write(f"{c}\t{h}\n")
        print(f"[+] hosts: {len(hosts)}")

if __name__ == "__main__":
    main()
