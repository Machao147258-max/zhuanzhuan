# -*- coding: utf-8 -*-
"""search workspace for pulled prefs xml files"""
import io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
names = ['cl_jm_file.xml','ssoconfigs.xml','LoginInfo.xml','com.wuba.zhuanzhuan_prefs.xml','userInfoManager.xml',
         'uuid.xml','BUGLY_COMMON_VALUES.xml','CHITONE.xml','getui_sp.xml','sensorsdata.xml','sso_config_xf.xml']
count = 0
for dp, dn, fn in os.walk(DL):
    dpl = dp.replace('\\', '/')
    if '/res/' in dpl or '/smali' in dpl or '/assets/' in dpl or '/lib/' in dpl or '/original/' in dpl:
        continue
    for f in fn:
        if f in names or ('_prefs' in f and f.endswith('.xml')) or f.endswith('prefs.xml'):
            p = os.path.join(dp, f)
            print('%8d  %s' % (os.path.getsize(p), p.replace(DL, '.')))
            count += 1
print('total:', count)