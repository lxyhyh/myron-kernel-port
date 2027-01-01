#!/usr/bin/env python3
"""按 manifest 清单 stage 源码：--flat 把源文件软链到单目录（外部 M= 可编），否则保留目录结构。"""
import csv, os, re, sys, shutil, collections
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sub=sys.argv[1]; stage=sys.argv[2]
flat='--flat' in sys.argv
os.makedirs(stage, exist_ok=True)
rows=list(csv.DictReader(open(os.path.join(ROOT,'docs/data/module-build-map.csv'),encoding='utf-8')))
subs={r['module']:r['subsystem'] for r in csv.DictReader(open(os.path.join(ROOT,'docs/data/modules.csv'),encoding='utf-8'))}
SKIP={'frpc-adsprpc'}
sel=[r for r in rows if r['status']=='mapped' and subs.get(r['module'])==sub and r['module'] not in SKIP]
def objects_for(d,name):
    p=os.path.join(d,'Kbuild')
    if not os.path.exists(p): p=os.path.join(d,'Makefile')
    if not os.path.exists(p): return []
    s=open(p,encoding='utf-8',errors='replace').read()
    vars_=collections.defaultdict(list)
    for ln in s.splitlines():
        m=re.match(r'\s*([A-Za-z0-9_.-]+)\s*(?::=|\+=|=)\s*(.*)', ln)
        if m and not m.group(1).startswith('obj-'): vars_[m.group(1)].append(m.group(2))
    outs=[]
    for k in (name+'-y',name+'-objs',name+'-m'):
        for v in vars_.get(k,[]):
            for seg in v.split():
                mm=re.fullmatch(r'\$\(([A-Za-z0-9_.-]+)\)', seg)
                if mm:
                    for vv in vars_.get(mm.group(1),[]): outs.extend(x for x in vv.split() if x.endswith('.o'))
                elif seg.endswith('.o'): outs.append(seg)
    seen=set(); return [o for o in outs if not (o in seen or seen.add(o))]
lines=['# manifest build: %s' % sub]; incs=set(); missing=0; built=0
for r in sel:
    name=r['module']; d=os.path.join(ROOT,r['source_dir']); objs=objects_for(d,name)
    src=os.path.join(d,name+'.c')
    files=[]
    if os.path.exists(src): files=[(name+'.c', src)]
    for i,o in enumerate(objs):
        c=os.path.join(d,o[:-2]+'.c')
        if os.path.exists(c): files.append(('%s_%d.c' % (name,i), c))
    if not files: missing+=1; lines.append('# MISSING %s' % name); continue
    built+=1
    if flat:
        for fn,f in files:
            dst=os.path.join(stage,fn)
            if os.path.lexists(dst): os.unlink(dst)
            os.symlink(f,dst)
        lines.append('obj-m += %s.o' % name)
        if len(files)>1 or files[0][0] != name+'.c': lines.append('%s-y := %s' % (name, ' '.join(fn[:-2]+'.o' for fn,_ in files)))
    else:
        rel=os.path.join('src',os.path.relpath(d,os.path.join(ROOT,'trees')))
        os.makedirs(os.path.join(stage,rel),exist_ok=True)
        for fn,f in files: shutil.copy2(f,os.path.join(stage,rel,fn))
        lines.append('obj-m += %s.o' % os.path.join(rel,name[:-0] if False else name))
        if len(files)>1: lines.append('%s-y := %s' % (name,' '.join(os.path.join(rel,fn[:-2]+'.o') for fn,_ in files)))
    incs.add(d)
REPO_INC=set()
for d in incs:
    parts=d.split(os.sep)
    if 'trees' in parts:
        i=parts.index('trees')
        if i+1<len(parts):
            rr=os.sep.join(parts[:i+2])
            import subprocess
            for sub in subprocess.run(['find',rr,'-type','d','-name','include'],capture_output=True,text=True).stdout.split():
                REPO_INC.add(sub)
incs |= REPO_INC
defines=set()
scan_roots=[os.path.join(ROOT,'trees/sm8850-modules/qcom/opensource/audio-kernel'), os.path.join(ROOT,'trees/sm8850-modules/qcom/opensource/bt-kernel')]
for sr in scan_roots:
    for dp,dn,fn in os.walk(sr):
        for f2 in fn:
            if not f2.endswith(('.c','.h')): continue
            try: txt=open(os.path.join(dp,f2),encoding='utf-8',errors='replace').read()
            except OSError: continue
            for m in re.finditer(r'IS_ENABLED\(\s*(CONFIG_[A-Z0-9_]+)\s*\)', txt): defines.add(m.group(1))
open(os.path.join(stage,'defines.txt'),'w',encoding='utf-8').write(' '.join('-D%s=1' % d for d in sorted(defines)))
    try: txt=open(os.path.join(stage,fn),encoding='utf-8',errors='replace').read()
    except OSError: continue
    for m in re.finditer(r'IS_ENABLED\(\s*(CONFIG_[A-Z0-9_]+)\s*\)', txt): defines.add(m.group(1))
open(os.path.join(stage,'defines.txt'),'w').write(' '.join('-D%s=1' % d for d in sorted(defines)))
open(os.path.join(stage,'Kbuild'),'w',encoding='utf-8').write('\n'.join(lines)+'\n')
open(os.path.join(stage,'incs.txt'),'w',encoding='utf-8').write(' '.join('-I'+x for x in sorted(incs)))
print('staged',built,'of',len(sel),'missing',missing)