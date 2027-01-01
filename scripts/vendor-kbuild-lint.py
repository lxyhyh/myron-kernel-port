#!/usr/bin/env python3
"""厂商 Kbuild 静态预检（支持 ifdef/ifeq 条件）。"""
import os, re, sys, collections
root=sys.argv[1]
cfg=set()
if len(sys.argv)>2 and os.path.exists(sys.argv[2]):
    for ln in open(sys.argv[2],encoding='utf-8',errors='replace'):
        ln=ln.strip()
        if ln.startswith('CONFIG_'): cfg.add(ln.split('=')[0])
def ev(cond):
    m=re.fullmatch(r'\$\(([A-Za-z0-9_.-]+)\)', cond.strip())
    if m: return m.group(1) in cfg
    return False
problems=[]
mods=collections.defaultdict(list)
pat=re.compile(r'^(\s*)(obj-[^\s=]*\s*:?\+?=\s*)(.*)$')
for dp,dn,fn in os.walk(root):
    for f in fn:
        if f not in ('Kbuild','Makefile'): continue
        p=os.path.join(dp,f); rel=os.path.relpath(p,root)
        vars_=collections.defaultdict(list); objs=collections.defaultdict(list)
        stack=[]; active=True
        for ln in open(p,encoding='utf-8',errors='replace').read().splitlines():
            s=ln.strip()
            if s.startswith('ifdef '): stack.append(('.ifdef', s[6:].strip(), None)); active = active and stack[-1][1] in cfg; continue
            if s.startswith('ifndef '): stack.append(('.ifndef', s[7:].strip(), None)); active = active and stack[-1][1] not in cfg; continue
            m=re.match(r'ifeq \(\s*\$\(([A-Za-z0-9_.-]+)\)\s*,\s*([^)]*)\)', s)
            if m:
                var,val=m.group(1),m.group(2).strip()
                truth = (var in cfg) if val in ('y','1') else ((var not in cfg) if val=='' else False)
                stack.append(('ifeq', var, val)); active = active and truth; continue
            if s=='else' and stack:
                k=stack[-1]
                if k[0]=='.ifdef': active = k[1] not in cfg
                elif k[0]=='.ifndef': active = k[1] in cfg
                elif k[0]=='ifeq': active = not ((k[1] in cfg) if k[2] in ('y','1') else (k[1] not in cfg))
                continue
            if s=='endif' and stack:
                stack.pop(); active=True
                for k in stack:
                    if k[0]=='.ifdef': active = active and k[1] in cfg
                    elif k[0]=='.ifndef': active = active and k[1] not in cfg
                continue
            if not active: continue
            m=re.match(r'^\s*([A-Za-z0-9_.-]+)\s*(?::=|\+=|=)\s*(.*)$', ln)
            if m: vars_[m.group(1)].append(m.group(2))
            m2=pat.match(ln)
            if m2:
                    sel=re.search(r'obj-\$\(([A-Za-z0-9_]+)\)', ln)
                    if sel and sel.group(1) not in cfg: continue
                    for it in m2.group(3).split(): objs[it].append(m2.group(1).strip())
        def expand(v, depth=0):
            if depth>8: return []
            out=[]
            for seg in v.split():
                mm=re.fullmatch(r'\$\(([A-Za-z0-9_.-]+)\)', seg)
                if mm:
                    key=mm.group(1)
                    if key in vars_: out.extend(expand(' '.join(vars_[key]), depth+1))
                    elif key in cfg: out.append('y')
                else: out.append(seg)
            return out
        for name,kinds in objs.items():
            if len(kinds)>1: problems.append(f'{rel}: {name} 被多条 obj-* 添加 {kinds}')
            if name.endswith('/'):
                if not os.path.isdir(os.path.join(dp,name.rstrip('/'))): problems.append(f'{rel}: 目录不存在 {name}')
                continue
            if not name.endswith('.o'): continue
            base=name[:-2]
            src=os.path.join(dp,base+'.c')
            has=any(expand(' '.join(v)) for k,v in vars_.items() if k==base+'-y' or k==base+'-objs' or k==base+'-m' or k.startswith(base+'-'))
            if not os.path.exists(src) and not has:
                problems.append(f'{rel}: {name} 无法构建（无源码/对象列表为空）')
            mods[base].append(rel)
for m,paths in mods.items():
    if len(paths)>1: problems.append(f'模块名冲突: {m} {paths}')
print('== vendor Kbuild 预检 ==')
if problems:
    for p in problems[:50]: print('FAIL:', p)
    print(f'共 {len(problems)} 个问题'); sys.exit(1)
print('PASS')