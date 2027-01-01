#!/usr/bin/env python3
"""把厂商目录式 Kbuild 扁平化成单个 Kbuild（用于外部 M= 构建产出 .ko）。"""
import os, re, sys, collections
root=sys.argv[1]; cfgf=sys.argv[2]; out=sys.argv[3]
cfg=set()
for ln in open(cfgf,encoding='utf-8',errors='replace'):
    ln=ln.strip()
    if ln.startswith('CONFIG_'): cfg.add(ln.split('=')[0])
mods=collections.OrderedDict()
def active_iter(lines):
    stack=[]; active=True
    for ln in lines:
        s=ln.strip()
        if s.startswith('ifdef '): stack.append(('.ifdef', s[6:].strip(), None)); active = active and stack[-1][1] in cfg; yield (False, ln); continue
        if s.startswith('ifndef '): stack.append(('.ifndef', s[7:].strip(), None)); active = active and stack[-1][1] not in cfg; yield (False, ln); continue
        m=re.match(r'ifeq \(\s*\$\(([A-Za-z0-9_.-]+)\)\s*,\s*([^)]*)\)', s)
        if m:
            var,val=m.group(1),m.group(2).strip()
            truth=(var in cfg) if val in ('y','1') else ((var not in cfg) if val=='' else False)
            stack.append(('ifeq',var,val)); active=active and truth; yield (False, ln); continue
        if s=='else' and stack:
            k=stack[-1]
            if k[0]=='.ifdef': active = k[1] not in cfg
            elif k[0]=='.ifndef': active = k[1] in cfg
            elif k[0]=='ifeq': active = not ((k[1] in cfg) if k[2] in ('y','1') else (k[1] not in cfg))
            yield (False, ln); continue
        if s=='endif' and stack:
            stack.pop(); active=True
            for k in stack:
                if k[0]=='.ifdef': active = active and k[1] in cfg
                elif k[0]=='.ifndef': active = active and k[1] not in cfg
            yield (False, ln); continue
        yield (active, ln)
for dp,dn,fn in os.walk(root):
    for f in fn:
        if f not in ('Kbuild','Makefile'): continue
        p=os.path.join(dp,f); rel=os.path.relpath(dp,root)
        vars_=collections.defaultdict(list); entries=[]
        for act, ln in active_iter(open(p,encoding='utf-8',errors='replace').read().splitlines()):
            if not act: continue
            m=re.match(r'^\s*([A-Za-z0-9_.-]+)\s*(?::=|\+=|=)\s*(.*)$', ln)
            if m: vars_[m.group(1)].append(m.group(2))
            m2=re.match(r'^\s*(obj-[^\s=]*\s*:?\+?=\s*)(.*)$', ln)
            if m2:
                sel=re.search(r'obj-\$\(([A-Za-z0-9_]+)\)', ln)
                if sel and sel.group(1) not in cfg: continue
                for it in m2.group(2).split(): entries.append(it)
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
        for it in entries:
            if it.endswith('/'): continue
            if not it.endswith('.o'): continue
            base=it[:-2]
            srcs=[]
            for k in list(vars_.keys()):
                if k==base+'-y' or k==base+'-objs' or k==base+'-m':
                    srcs.extend(expand(' '.join(vars_[k])))
            srcs=[s for s in srcs if s.endswith('.o')]
            mods.setdefault(rel+'/'+it, srcs)
with open(out,'w',encoding='utf-8') as fh:
    fh.write('# 自动扁平化生成\n')
    for obj, srcs in mods.items():
        fh.write('obj-m += %s\n' % obj)
        if srcs:
            base=os.path.basename(obj)[:-2]
            pref=os.path.dirname(obj)
            items=[]
            for s in srcs:
                items.append(s if pref=='' else os.path.join(pref,s))
            fh.write('%s-y := %s\n' % (base, ' '.join(items)))
print('flattened modules:', len(mods))
