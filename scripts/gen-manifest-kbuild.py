#!/usr/bin/env python3
"""按 docs/data/module-build-map.csv 生成显式 Kbuild.manifest（契约驱动）。"""
import csv, os, re, sys, collections
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sub=sys.argv[1] if len(sys.argv)>1 else 'audio'
rows=list(csv.DictReader(open(os.path.join(ROOT,'docs/data/module-build-map.csv'),encoding='utf-8')))
subs={r['module']:r['subsystem'] for r in csv.DictReader(open(os.path.join(ROOT,'docs/data/modules.csv'),encoding='utf-8'))}
sel=[r for r in rows if r['status']=='mapped' and subs.get(r['module'])==sub]
assert sel, 'no modules'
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
lines=['# 自动生成: 子系统 %s, %d 个模块' % (sub, len(sel))]
missing=0
for r in sel:
    name=r['module']; d=os.path.join(ROOT,r['source_dir'])
    pre=os.path.relpath(d, os.path.join(ROOT,'trees/ack-7.3/vendor/qcom')) if False else r['source_dir']
    src=os.path.join(d,name+'.c')
    objs=objects_for(d,name)
    rel=os.path.relpath(d, ROOT)
    if os.path.exists(src) and not objs:
        lines.append('obj-m += %s/%s.o' % (rel,name))
    elif objs:
        have=[o for o in objs if os.path.exists(os.path.join(d,o[:-2]+'.c'))]
        miss=[o for o in objs if not os.path.exists(os.path.join(d,o[:-2]+'.c'))]
        missing+=len(miss)
        lines.append('obj-m += %s/%s.o' % (rel,name))
        lines.append('%s-y := %s' % (name, ' '.join(os.path.join(rel,o) for o in have)))
    else:
        lines.append('# MISSING %s (%s)' % (name,rel)); missing+=1
txt='\n'.join(lines)+'\n'
open(os.path.join(ROOT,'out/manifest-%s.kbuild' % sub),'w',encoding='utf-8').write(txt)
print(txt[:600]); print('modules:', len(sel), 'missing objs:', missing)