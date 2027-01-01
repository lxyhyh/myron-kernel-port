#!/usr/bin/env python3
"""把清单模块的源码目录 stage 到一个扁平树，并生成可外部 M= 构建的 Kbuild。"""
import csv, os, re, sys, shutil, collections, glob
argv_orig=sys.argv[:]
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sub=sys.argv[1]; stage=sys.argv[2]
rows=list(csv.DictReader(open(os.path.join(ROOT,'docs/data/module-build-map.csv'),encoding='utf-8')))
subs={r['module']:r['subsystem'] for r in csv.DictReader(open(os.path.join(ROOT,'docs/data/modules.csv'),encoding='utf-8'))}
sel=[r for r in rows if r['status']=='mapped' and subs.get(r['module'])==sub]
os.makedirs(stage, exist_ok=True)
if '--symlink' in sys.argv:
    link=os.path.join(stage,'src')
    if not os.path.islink(link) and not os.path.exists(link):
        os.symlink(os.path.join(ROOT,'trees'), link)
    else:
        sys.argv=[a for a in sys.argv if a!='--symlink']

def objects_for(d, name):
    p=os.path.join(d,'Kbuild')
    if not os.path.exists(p): p=os.path.join(d,'Makefile')
    if not os.path.exists(p): return []
    s=open(p,encoding='utf-8',errors='replace').read()
    vars_=collections.defaultdict(list)
    for ln in s.splitlines():
        m=re.match(r'\s*([A-Za-z0-9_.-]+)\s*(?::=|\+=|=)\s*(.*)', ln)
        if m and not m.group(1).startswith('obj-'): vars_[m.group(1)].append(m.group(2))
    outs=[]
    for k in (name+'-y', name+'-objs', name+'-m'):
        for v in vars_.get(k,[]):
            for seg in v.split():
                mm=re.fullmatch(r'\$\(([A-Za-z0-9_.-]+)\)', seg)
                if mm:
                    for vv in vars_.get(mm.group(1),[]): outs.extend(x for x in vv.split() if x.endswith('.o'))
                elif seg.endswith('.o'): outs.append(seg)
    seen=set(); return [o for o in outs if not (o in seen or seen.add(o))]
lines=['# manifest build: %s' % sub]
missing=0
for r in sel:
    name=r['module']; d=os.path.join(ROOT,r['source_dir'])
    # 源根：取 trees/<repo> 这一级
    relroot=os.path.relpath(d, os.path.join(ROOT,'trees'))
    rel=os.path.join('src', relroot)
    dst=os.path.join(stage, rel)
    if '--symlink' not in argv_orig:
        os.makedirs(dst, exist_ok=True)
    for f in ([] if '--symlink' in argv_orig else os.listdir(d)):
        if f.endswith(('.c','.h')) or f in ('Kbuild','Makefile'):
            shutil.copy2(os.path.join(d,f), os.path.join(dst,f))
    objs=objects_for(d,name)
    src=os.path.join(d,name+'.c')
    if os.path.exists(src) and not objs:
        lines.append('obj-m += %s.o' % os.path.join(rel,name))
    elif objs:
        have=[o for o in objs if os.path.exists(os.path.join(d,o[:-2]+'.c'))]
        missing+=len(objs)-len(have)
        lines.append('obj-m += %s.o' % os.path.join(rel,name))
        lines.append('%s-y := %s' % (name, ' '.join(os.path.join(rel,o) for o in have)))
    else:
        lines.append('# MISSING %s' % name); missing+=1
open(os.path.join(stage,'Kbuild'),'w',encoding='utf-8').write('\n'.join(lines)+'\n')
print('staged modules:', len(sel), 'missing objs:', missing)