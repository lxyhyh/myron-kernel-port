#!/usr/bin/env python3
"""去重 Kbuild 里的 obj-* 条目（同一对象被多条 obj-* 添加会产生模块名冲突）"""
import os, re, sys
root=sys.argv[1]
pat=re.compile(r'^(\s*)(obj-[^\s=]*\s*:?\+?=\s*)(.*)$')
for dp,dn,fn in os.walk(root):
    for f in fn:
        if f not in ('Kbuild','Makefile'): continue
        p=os.path.join(dp,f)
        try: lines=open(p,encoding='utf-8',errors='replace').read().splitlines()
        except OSError: continue
        seen=set(); out=[]; changed=False
        for ln in lines:
            m=pat.match(ln)
            if not m:
                out.append(ln); continue
            items=m.group(3).split()
            keep=[]
            for it in items:
                if it in seen:
                    changed=True; continue
                seen.add(it); keep.append(it)
            if keep:
                out.append(m.group(1)+m.group(2)+' '.join(keep))
            elif items:
                changed=True
        if changed:
            open(p,'w',encoding='utf-8').write('\n'.join(out)+'\n')
print('dedupe done')
