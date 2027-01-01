#!/usr/bin/env python3
"""去重 Kbuild：同一对象/目录被多条 obj-* 添加会重复遍历或模块名冲突"""
import os, re, sys
root=sys.argv[1]
pat=re.compile(r'^(\s*)(obj-[^\s=]*\s*:?\+?=\s*)(.*)$')
for dp,dn,fn in os.walk(root):
    for f in fn:
        if f not in ('Kbuild','Makefile'): continue
        p=os.path.join(dp,f)
        try: lines=open(p,encoding='utf-8',errors='replace').read().splitlines()
        except OSError: continue
        # 收集全部目录项，用于剔除被父目录覆盖的子目录
        alldirs=[]
        for ln in lines:
            m=pat.match(ln)
            if m:
                for it in m.group(3).split():
                    if it.endswith('/'): alldirs.append(it.rstrip('/'))
        allset=set(alldirs)
        redundant=set()
        for d in allset:
            parts=d.split('/')
            for i in range(1,len(parts)):
                anc='/'.join(parts[:i])
                if anc in allset:
                    redundant.add(d); break
        seen=set(); out=[]; changed=False
        for ln in lines:
            m=pat.match(ln)
            if not m:
                out.append(ln); continue
            keep=[]
            for it in m.group(3).split():
                key=it.rstrip('/')
                if key in redundant or it in seen:
                    changed=True; continue
                seen.add(it); keep.append(it)
            if keep: out.append(m.group(1)+m.group(2)+' '.join(keep))
            elif m.group(3).split(): changed=True
        if changed:
            open(p,'w',encoding='utf-8').write('\n'.join(out)+'\n')
print('dedupe done')
