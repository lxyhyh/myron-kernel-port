#!/usr/bin/env python3
"""契约驱动：按设备 vendor_dlkm 实际模块清单，把每个 .ko 映射到厂商源码对象列表。"""
import os, re, glob, csv, sys, collections
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ko_dir=os.path.join(ROOT,'out/official/vendor_dlkm-extract/lib/modules')
src_dirs=[os.path.join(ROOT,'trees/sm8850-modules/qcom/opensource'), os.path.join(ROOT,'trees/kernel-sm8850'), os.path.join(ROOT,'trees/sm8850-socrepo')]
kos=sorted(f[:-3] for f in os.listdir(ko_dir) if f.endswith('.ko'))
# 建立 name -> (dir, objs) 映射
idx={}
def scan(p):
    d=os.path.dirname(p)
    s=open(p,encoding='utf-8',errors='replace').read()
    vars_=collections.defaultdict(list)
    for ln in s.splitlines():
        m=re.match(r'\s*([A-Za-z0-9_.-]+)\s*(?::=|\+=|=)\s*(.*)', ln)
        if m and not m.group(1).startswith('obj-'): vars_[m.group(1)].append(m.group(2))
    for ln in s.splitlines():
        m=re.match(r'\s*obj-[^=]*=\s*(.*)', ln)
        if not m: continue
        for it in m.group(1).split():
            if it.endswith('.o'):
                name=it[:-2]
                if name not in idx: idx[name]=(d, [])
    for k,v in vars_.items():
        if k.endswith('-y') or k.endswith('-objs'):
            name=k.rsplit('-',1)[0]
            objs=[]
            for val in v:
                for seg in val.split():
                    mm=re.fullmatch(r'\$\(([A-Za-z0-9_.-]+)\)', seg)
                    if mm:
                        for vv in vars_.get(mm.group(1),[]): objs.extend(x for x in vv.split() if x.endswith('.o'))
                    elif seg.endswith('.o'): objs.append(seg)
            if name in idx: idx[name]=(idx[name][0], objs)
for base in src_dirs:
    for p in glob.glob(base+'/**/Kbuild', recursive=True)+glob.glob(base+'/**/Makefile', recursive=True):
        scan(p)
rows=[]
for k in kos:
    if k in idx:
        d,objs=idx[k]
        miss=[o for o in objs if not os.path.exists(os.path.join(d,o[:-2]+'.c'))]
        st='mapped' if not miss else 'missing_objs'
        rows.append((k, os.path.relpath(d,ROOT), len(objs), st))
    else:
        rows.append((k,'',0,'no_source'))
os.makedirs(os.path.join(ROOT,'docs/data'),exist_ok=True)
with open(os.path.join(ROOT,'docs/data/module-build-map.csv'),'w',newline='') as fh:
    w=csv.writer(fh); w.writerow(['module','source_dir','objs','status']); w.writerows(rows)
c=collections.Counter(r[3] for r in rows)
print('total .ko:',len(rows)); [print(f'{v:4d}  {k}') for k,v in c.most_common()]
subs={}
for r in csv.DictReader(open(os.path.join(ROOT,'docs/data/modules.csv'),encoding='utf-8')):
    subs[r['module']]=r['subsystem']
agg=collections.defaultdict(collections.Counter)
for m,d,n,st in rows: agg[subs.get(m,'other')][st]+=1
print('== by subsystem (mapped/total)')
for sub,cnt in sorted(agg.items(), key=lambda kv:-sum(kv[1].values())):
    tot=sum(cnt.values()); print(f'{sub:14s} {cnt["mapped"]:3d}/{tot:3d}  missing_objs={cnt["missing_objs"]} no_source={cnt["no_source"]}')