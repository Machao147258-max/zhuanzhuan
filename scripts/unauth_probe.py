# -*- coding: utf-8 -*-
"""isp/itom 泄露 API 端点未授权 GET 探测（只读）"""
import httpx, sys, re, json
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/125.0"}

# (host, path, 说明)
probes = [
 ("isp.myoas.com", "/api/v1/srm/tenant/user/currentUser", "SRM 当前用户"),
 ("isp.myoas.com", "/api/v1/admin/user/upm", "ADMIN 用户列表"),
 ("isp.myoas.com", "/api/v1/admin/enum/child/", "ADMIN 枚举"),
 ("isp.myoas.com", "/api/v1/admin/log/excel", "ADMIN 日志导出"),
 ("isp.myoas.com", "/api/v1/admin/permission/link", "ADMIN 权限链接"),
 ("isp.myoas.com", "/api/v1/srm/tenant/user/tenantweb/currentUser", "SRM 租户用户"),
 ("isp.myoas.com", "/hfle/public/gsrm/v1/isp/register/files/", "注册文件接口"),
 ("isp.myoas.com", "/gsrm/ImportPage", "导入页"),
 ("isp.myoas.com", "/gsrm/personal", "个人"),
 ("isp.myoas.com", "/chat-query", "聊天查询"),
 ("isp.myoas.com", "/conversations", "会话列表"),
 ("isp.myoas.com", "/api/v1/", "API 根"),
 ("itom.myoas.com", "/gateway/sso/getToken", "SSO 取 token"),
 ("itom.myoas.com", "/gateway/sso/checkIdToken", "SSO 校验"),
 ("itom.myoas.com", "/gateway/checkLogin", "SSO 检查登录"),
 ("itom.myoas.com", "/itsm/tokenValid", "token 校验"),
 ("itom.myoas.com", "/itsm/api/v1/pluginSys/getConfigSignDebug", "插件配置签名调试"),
 ("itom.myoas.com", "/dokb/api/v1/home/search/knowledge", "知识库搜索"),
 ("itom.myoas.com", "/api/v1/dosm_web/menuPermission", "菜单权限"),
 ("itom.myoas.com", "/dosm", "dosm 根"),
]

with httpx.Client(verify=False, follow_redirects=False, timeout=12, trust_env=False, headers=HEAD) as c:
    for host, path, desc in probes:
        try:
            r = c.get("https://"+host+path)
            ct = r.headers.get("content-type","")
            loc = r.headers.get("location","")[:70]
            body = r.text[:160].replace("\n"," ")
            mark = ""
            if r.status_code == 200 and ("json" in ct or r.text.strip().startswith(("{","["))):
                mark = " <<< JSON200"
            print("[%-22s %-46s] %d ct=%-22s loc=%s body=%s%s" % (host.split('.')[0], path, r.status_code, ct[:22], loc, body, mark))
        except Exception as e:
            print("[%-22s %-46s] ERR %s" % (host.split('.')[0], path, type(e).__name__))