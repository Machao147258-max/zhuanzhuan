#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Parse aapt xmltree AndroidManifest into component summary."""
import sys, re, io

path = sys.argv[1]
raw = open(path, 'rb').read()
if raw[:2] in (b'\xff\xfe', b'\xfe\xff'):
    text = raw.decode('utf-16', 'replace')
elif raw[:3] == b'\xef\xbb\xbf':
    text = raw[3:].decode('utf-8', 'replace')
else:
    try:
        text = raw.decode('utf-8')
    except UnicodeDecodeError:
        text = raw.decode('utf-16', 'replace')

lines = text.splitlines()
node_re = re.compile(r'^(\s*)(E|A): (.*)$')
stack = []
comps = []
root_attrs = {}

for ln in lines:
    m = node_re.match(ln)
    if not m:
        continue
    indent, kind, body = len(m.group(1)), m.group(2), m.group(3)
    if kind == 'E':
        tag = body.split(' ')[0]
        node = {'tag': tag, 'attrs': {}, 'depth': indent, 'children': []}
        while stack and stack[-1]['depth'] >= indent:
            stack.pop()
        if stack:
            stack[-1]['children'].append(node)
        stack.append(node)
        if tag in ('activity', 'activity-alias', 'service', 'receiver', 'provider'):
            comps.append(node)
        if tag == 'application':
            root_attrs['application'] = node
    else:
        if not stack:
            continue
        mm = re.match(r'(\S+?)(?:\(0x[0-9a-fA-F]+\))?=(.*)$', body)
        if mm:
            stack[-1]['attrs'][mm.group(1)] = mm.group(2).strip()

def clean(v):
    v = re.sub(r'\s*\(Raw:.*\)$', '', v)
    if v.startswith('(type 0x12)') or v.startswith('(type 0x10)'):
        return v
    return v.strip('"')

def ifsum(n):
    out = []
    for c in n['children']:
        if c['tag'] == 'intent-filter':
            prio = ''
            for a, v in c['attrs'].items():
                if a.endswith(':priority') or a.endswith(':autoVerify'):
                    prio += ' %s=%s' % (a.split(':')[-1], clean(v))
            items = []
            for g in c['children']:
                if g['tag'] == 'action':
                    for a, v in g['attrs'].items():
                        items.append('ACTION=' + clean(v))
                elif g['tag'] == 'category':
                    for a, v in g['attrs'].items():
                        items.append('CAT=' + clean(v))
                elif g['tag'] == 'data':
                    for a, v in g['attrs'].items():
                        items.append('DATA:' + a.split(':')[-1] + '=' + clean(v))
            out.append('[' + prio.strip() + '] ' + ' '.join(items))
    return out

print('=== COMPONENTS: %d ===' % len(comps))
for n in comps:
    a = {k: clean(v) for k, v in n['attrs'].items()}
    name = a.get('android:name', '?')
    exp = a.get('android:exported', '(none)')
    perm = a.get('android:permission', a.get('android:readPermission', ''))
    extra = ''
    for k in ('android:authorities', 'android:process', 'android:targetActivity',
              'android:grantUriPermissions', 'android:enabled', 'android:directBootAware'):
        if k in a:
            extra += ' %s=%s' % (k.split(':')[1], a[k])
    print('[%s] exported=%s perm=%s :: %s%s' % (n['tag'], exp, perm if perm else '-', name, extra))
    for s in ifsum(n):
        print('      IF %s' % s)

app = root_attrs.get('application')
if app:
    print('=== APPLICATION ATTRS ===')
    for k, v in app['attrs'].items():
        print('  %s = %s' % (k, clean(v)))
