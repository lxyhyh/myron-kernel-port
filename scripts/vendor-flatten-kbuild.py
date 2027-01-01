#!/usr/bin/env python3
"""把厂商目录式 Kbuild 扁平化成单个 Kbuild（含通用 make 变量求值）。"""
import os, re, sys, collections
root, cfgf, out = sys.argv[1], sys.argv[2], sys.argv[3]
cfgsyms=set()
for ln in open(cfgf,encoding='utf-8',errors='replace'):
    ln=ln.strip()
    if ln.startswith('CONFIG_'): cfgsyms.add(ln.split('=')[0])
class Ctx:
    def __init__(self): self.vars={'MODNAME':''}; self.vars.update({s:'y' for s in cfgsyms})
    def get(self,k): return self.vars.get(k,'')

def evaluate(lines, ctx):
    stack=[]
    for ln in lines:
        s=ln.strip()
        if s.startswith('#') or not s: yield True, ln; continue
        m=re.match(r'ifdef\s+(\S+)', s)
        if m:
            t=bool(ctx.get(m.group(1))); stack.append(t); yield False, ln; continue
        m=re.match(r'ifndef\s+(\S+)', s)
        if m:
            t=not ctx.get(m.group(1)); stack.append(t); yield False, ln; continue
        m=re.match(r'ifeq\s*\(\s*\$\(([A-Za-z0-9_.-]+)\)\s*,\s*([^)]*)\)', s)
        if m:
            t=(ctx.get(m.group(1))==m.group(2).strip()); stack.append(t); yield False, ln; continue
        m=re.match(r'ifeq\s*\(\s*([^,]+),\s*([^)]*)\)', s)
        if m:
            t=(m.group(1).strip()==m.group(2).strip()); stack.append(t); yield False, ln; continue
        m=re.match(r'ifneq\s*\(\s*\$\(([A-Za-z0-9_.-]+)\)\s*,\s*([^)]*)\)', s)
        if m:
            t=(ctx.get(m.group(1))!=m.group(2).strip()); stack.append(t); yield False, ln; continue
        if s=='else' and stack:
            stack[-1]=not stack[-1]; yield False, ln; continue
        m=re.match(r'else\s+(ifeq|ifneq)\s*\(\s*\$\(([A-Za-z0-9_.-]+)\)\s*,\s*([^)]*)\)', s)
        if m and stack:
            eq = (ctx.get(m.group(2))==m.group(3).strip())
            stack[-1] = eq if m.group(1)=='ifeq' else (not eq); yield False, ln; continue
        if s=='endif' and stack:
            stack.pop(); yield False, ln; continue
        if not all(stack): yield False, ln; continue
        yield True, ln

mods=collections.OrderedDict()
for dp,dn,fn in os.walk(root):
    for f in fn:
        if f not in ('Kbuild','Makefile'): continue
        rel=os.path.relpath(dp,root)
        ctx=Ctx(); vars_=collections.defaultdict(list); entries=[]
        for act, ln in evaluate(open(os.path.join(dp,f),encoding='utf-8',errors='replace').read().splitlines(), ctx):
            if not act: continue
            m=re.match(r'^\s*([A-Za-z0-9_.-]+)\s*(?::=|\+=|=)\s*(.*)$', ln)
            if m: vars_[m.group(1)].append(m.group(2)); ctx.vars[m.group(1)]=m.group(2).strip()
            m2=re.match(r'^\s*(obj-[^\s=]*\s*:?\+?=\s*)(.*)$', ln)
            if m2:
                sel=re.search(r'obj-\$\(([A-Za-z0-9_]+)\)', ln)
                if sel and sel.group(1) not in cfgsyms: continue
                for it in m2.group(2).split(): entries.append(it)
        def expand(v, depth=0):
            if depth>8: return []
            out=[]
            for seg in v.split():
                mm=re.fullmatch(r'\$\(([A-Za-z0-9_.-]+)\)', seg)
                if mm:
                    out.extend(expand(ctx.get(mm.group(1)), depth+1))
                else: out.append(seg)
            return out
        for it in entries:
            if not it.endswith('.o'): continue
            base=it[:-2]; srcs=[]
            for k in list(vars_.keys()):
                if k in (base+'-y', base+'-objs', base+'-m'): srcs.extend(expand(' '.join(vars_[k])))
            srcs=[s for s in srcs if s.endswith('.o')]
            seen=set(); srcs=[s for s in srcs if not (s in seen or seen.add(s))]
            mods.setdefault(rel+'/'+it, srcs)
with open(out,'w',encoding='utf-8') as fh:
    fh.write('# 自动扁平化生成\n')
    for obj, srcs in mods.items():
        fh.write('obj-m += %s\n' % obj)
        if srcs:
            base=os.path.basename(obj)[:-2]; pref=os.path.dirname(obj)
            fh.write('%s-y := %s\n' % (base, ' '.join((s if pref=='' else os.path.join(pref,s)) for s in srcs)))
print('flattened modules:', len(mods))
