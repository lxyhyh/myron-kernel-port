#!/usr/bin/env python3
import os, re, sys
root=sys.argv[1]
pats=[
    (re.compile(r'MODULE_IMPORT_NS\([^)]*\);?\s*$', re.M), ''),
    (re.compile(r'strncpy\('), 'strscpy('),
    (re.compile(r'\bhrtimer_init\('), 'vendor_hrtimer_init('),
    # 厂商 stub 写成 `...);` 后接 `{`，7.3 clang 视为非法
    (re.compile(r'(static\s+(?:inline\s+)?[^;{}()]+\([^;{}()]*\));\n\{'), r'\1\n{'),
]
n=0
for dp,dn,fn in os.walk(root):
    if '.git' in dn: dn.remove('.git')
    for f in fn:
        if not f.endswith(('.h','.c')): continue
        p=os.path.join(dp,f)
        try: s=open(p,encoding='utf-8',errors='replace').read()
        except OSError: continue
        o=s
        for pat,rep in pats: s=pat.sub(rep,s)
        if s!=o:
            open(p,'w',encoding='utf-8').write(s); n+=1
print('fixed headers/sources:', n)