#!/usr/bin/env python3
"""按 manifest 清单 stage 源码（flat 模式：源文件软链到单目录，外部 M= 可编）。"""
import csv, os, re, sys, shutil, collections
CONFIG_SET=set()
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sub=sys.argv[1]; stage=sys.argv[2]; flat='--flat' in sys.argv
SKIP_SRC=('legacy','pci_qcom') if False else ('legacy',)
os.makedirs(stage, exist_ok=True)
rows=list(csv.DictReader(open(os.path.join(ROOT,'docs/data/module-build-map.csv'),encoding='utf-8')))
subs={r['module']:r['subsystem'] for r in csv.DictReader(open(os.path.join(ROOT,'docs/data/modules.csv'),encoding='utf-8'))}
SKIP={'frpc-adsprpc','qcom_q6v5_pas'}
only=[a.split('=',1)[1] for a in sys.argv if a.startswith('--only=')]
if only: rows=[r for r in rows if r['module'] in only]
sel=[r for r in rows if r['status']=='mapped' and subs.get(r['module'])==sub and r['module'] not in SKIP]
CFG=set()
for bz in (os.path.join(ROOT,'trees/sm8850-modules/qcom/opensource/audio-kernel/build/canoe.bzl'),):
    if os.path.exists(bz):
        for m in re.finditer(r'CONFIG_[A-Z0-9_]+', open(bz,encoding='utf-8',errors='replace').read()): CFG.add(m.group(0))
def _eval(lines, ctx):
    stack=[]
    for ln in lines:
        st=ln.strip()
        m=re.match(r'ifdef\s+(\S+)', st)
        if m: stack.append(ctx.get(m.group(1),'')!=''); yield False, ln; continue
        m=re.match(r'ifndef\s+(\S+)', st)
        if m: stack.append(ctx.get(m.group(1),'')==''); yield False, ln; continue
        m=re.match(r'ifeq\s*\(\s*\$\(([A-Za-z0-9_.-]+)\)\s*,\s*([^)]*)\)', st)
        if m: stack.append(ctx.get(m.group(1),'')==m.group(2).strip()); yield False, ln; continue
        m=re.match(r'ifneq\s*\(\s*\$\(([A-Za-z0-9_.-]+)\)\s*,\s*([^)]*)\)', st)
        if m: stack.append(ctx.get(m.group(1),'')!=m.group(2).strip()); yield False, ln; continue
        if st=='else' and stack: stack[-1]=not stack[-1]; yield False, ln; continue
        m=re.match(r'else\s+(ifeq|ifneq)\s*\(\s*\$\(([A-Za-z0-9_.-]+)\)\s*,\s*([^)]*)\)', st)
        if m and stack:
            eq=(ctx.get(m.group(2),'')==m.group(3).strip()); stack[-1]=eq if m.group(1)=='ifeq' else (not eq); yield False, ln; continue
        if st=='endif' and stack: stack.pop(); yield False, ln; continue
        yield all(stack), ln
def objects_for(d,name):
    p=os.path.join(d,'Kbuild')
    if not os.path.exists(p): p=os.path.join(d,'Makefile')
    if not os.path.exists(p): return []
    ctx={s:'y' for s in CFG}; ctx['MODNAME']=''
    vars_=collections.defaultdict(list); objok=None
    _txt = open(p,encoding='utf-8',errors='replace').read().replace('\\\n',' ')
    for act, ln in _eval(_txt.splitlines(), ctx):
        if not act: continue
        m=re.match(r'\s*([A-Za-z0-9_.$()\\-]+)\s*(?::=|\+=|=)\s*(.*)', ln)
        if m and not m.group(1).startswith('obj-'):
            vars_[m.group(1)].append(m.group(2)); ctx[m.group(1)]=m.group(2).strip()
        m2=re.match(r'\s*obj-[^=]*=\s*(.*)', ln)
        if m2 and objok is None and name+'.o' in m2.group(1).split(): objok=True
    outs=[]
    for k, vs in vars_.items():
        if not (k in (name+'-y', name+'-objs', name+'-m')):
            if not (k.startswith(name+'-$(CONFIG_') and k.endswith(')')): continue
            if CONFIG_SET and k[len(name)+2:-1] not in CONFIG_SET: continue
        for v in vs:
            for seg in v.split():
                mm=re.fullmatch(r'\$\(([A-Za-z0-9_.-]+)\)', seg)
                if mm:
                    for vv in vars_.get(mm.group(1),[]): outs.extend(x for x in vv.split() if x.endswith('.o'))
                elif seg.endswith('.o'): outs.append(seg)
    seen=set(); return [o for o in outs if not (o in seen or seen.add(o))]
def objects_for_naive(d,name):
    p=os.path.join(d,'Kbuild')
    if not os.path.exists(p): p=os.path.join(d,'Makefile')
    if not os.path.exists(p): return []
    vars_=collections.defaultdict(list)
    for ln in open(p,encoding='utf-8',errors='replace').read().replace('\\\n',' ').splitlines():
        m=re.match(r'\s*([A-Za-z0-9_.$()\\-]+)\s*(?::=|\+=|=)\s*(.*)', ln)
        if m and not m.group(1).startswith('obj-'): vars_[m.group(1)].append(m.group(2))
    outs=[]
    for k, vs in vars_.items():
        if not (k in (name+'-y', name+'-objs', name+'-m')):
            if not (k.startswith(name+'-$(CONFIG_') and k.endswith(')')): continue
            if CONFIG_SET and k[len(name)+2:-1] not in CONFIG_SET: continue
        for v in vs:
            for seg in v.split():
                mm=re.fullmatch(r'\$\(([A-Za-z0-9_.-]+)\)', seg)
                if mm:
                    for vv in vars_.get(mm.group(1),[]): outs.extend(x for x in vv.split() if x.endswith('.o'))
                elif seg.endswith('.o'): outs.append(seg)
    seen=set(); return [o for o in outs if not (o in seen or seen.add(o))]
lines=['# manifest build: %s' % sub]; incs=set(); MOD_DIRS=[]; missing=0; built=0
MODULE_SKIP={'cnss2':('pci_qcom','pci_qcom_ecam')}
for r in sel:
    name=r['module']; d=os.path.join(ROOT,r['source_dir'])
    CONFIG_SET.clear()
    import glob as _g4
    for _dc in _g4.glob(os.path.join(d,'*canoe*defconfig')):
        try: _dt=open(_dc,encoding='utf-8',errors='replace').read()
        except OSError: continue
        for _m in re.finditer(r'CONFIG_[A-Z0-9_]+=y', _dt): CONFIG_SET.add(_m.group(0).split('=')[0])
    objs=objects_for(d,name)
    naive=objects_for_naive(d,name)
    def _init_count(objs):
        n=0
        for o in objs:
            c=os.path.join(d,o[:-2]+'.c')
            if os.path.exists(c) and 'module_init(' in open(c,encoding='utf-8',errors='replace').read(): n+=1
        return n
    if objs and _init_count(objs)<=1 and _init_count(naive)>1:
        pass
    elif naive and (not objs or _init_count(naive)<=1):
        objs=naive
    src=os.path.join(d,name+'.c'); files=[]
    # 若 Kbuild 显式给出 name-y，按它分组；不要额外把 name.c 加进来（会导致重复 module_init）
    if not objs and os.path.exists(src): files=[(name+'.c', src)]
    if os.path.exists(src): files=[(name+'.c', src)]
    _skip=SKIP_SRC+MODULE_SKIP.get(name,())
    for i,o in enumerate(objs):
        if any(x in o for x in _skip): continue
        c=os.path.join(d,o[:-2]+'.c')
        if os.path.exists(c): files.append(('%s_%d.c' % (name,i), c))
    if not files: missing+=1; lines.append('# MISSING %s' % name); continue
    built+=1; incs.add(d); MOD_DIRS.append(d)
    for fn,f2 in files: incs.add(os.path.dirname(f2))
    for fn,f in files:
        dst=os.path.join(stage,fn)
        if os.path.lexists(dst): os.unlink(dst)
        shutil.copy2(f,dst)
        # 复制同目录头文件到 stage 并应用 fixup（quoted include 优先命中）
        # 原树头文件就地 fixup（子目录 include ../xxx.h 会绕过 stage 副本）
        for _h in __import__('glob').glob(os.path.join(d,'**','*.h'), recursive=True):
            try:
                import subprocess
                subprocess.run(['python3', os.path.join(ROOT,'scripts/vendor-manifest-fixups.py'), _h], check=False)
            except Exception: pass
        for hf in os.listdir(d):
            if not hf.endswith('.h'): continue
            hdst=os.path.join(stage,hf)
            if os.path.lexists(hdst): continue
            shutil.copy2(os.path.join(d,hf), hdst)
            try:
                import subprocess
                subprocess.run(['python3', os.path.join(ROOT,'scripts/vendor-manifest-fixups.py'), hdst], check=False)
            except Exception: pass
        try:
            import subprocess
            subprocess.run(['python3', os.path.join(ROOT,'scripts/vendor-manifest-fixups.py'), dst], check=False)
        except Exception: pass
    lines.append('obj-m += %s.o' % name)
    deps=[fn[:-2]+'.o' for fn,_ in files if fn != name+'.c']
    if deps:
        lines.append('%s-y := %s' % (name, ' '.join(deps)))
# 收集厂商仓库 include 目录
REPO_INC=set()
for d in list(incs):
    parts=d.split(os.sep)
    if 'trees' in parts:
        i=parts.index('trees'); rr=os.sep.join(parts[:i+2])
        for sub2 in ['include']:
            cand=os.path.join(rr,sub2)
            if os.path.isdir(cand): REPO_INC.add(cand)
        for root2,dirs,files2 in os.walk(rr):
            if os.path.basename(root2)=='include' and root2 not in REPO_INC: REPO_INC.add(root2)
            if depth_ok:=False: pass
incs |= REPO_INC
shim=os.path.join(stage,'shim','linux','slimbus')
os.makedirs(shim,exist_ok=True)
open(os.path.join(shim,'slimbus.h'),'w',encoding='utf-8').write('#include <linux/slimbus.h>\n')
flags=set()
for _s in CONFIG_SET:
    flags.add('-D'+_s)
for mk in ('Kbuild','Makefile'):
    mp=os.path.join(d,mk)
    if os.path.exists(mp):
        for mm in re.finditer(r'-D[A-Za-z0-9_]+', open(mp,encoding='utf-8',errors='replace').read()): flags.add(mm.group(0))
# 厂商平台配置文件（如 gki_canoetouchconf.h）通过 -include 注入
parts=d.split(os.sep)
if 'trees' in parts:
    import glob as _glob
    anc=d
    for _ in range(4):
        cand=_glob.glob(os.path.join(anc,'config','*.h'))
        hit=[c for c in cand if 'canoe' in os.path.basename(c).lower()]
        if hit:
            flags.add('-include '+hit[0]); break
        if os.path.basename(anc)=='trees': break
        anc=os.path.dirname(anc)
# 厂商平台 bzl（如 eva canoe.bzl）里的 CONFIG 宏
parts2=d.split(os.sep)
if 'trees' in parts2:
    rr2=os.sep.join(parts2[:parts2.index('trees')+2])
    import glob as _g2
    for bz in _g2.glob(os.path.join(rr2,'**','canoe.bzl'), recursive=True):
        try: bt=open(bz,encoding='utf-8',errors='replace').read()
        except OSError: continue
        for mm2 in re.finditer(r'CONFIG_[A-Z0-9_]+', bt): flags.add('-D'+mm2.group(0))
if name.startswith('cnss_plat_ipc'):
    flags.add('-DCONFIG_CNSS_PLAT_IPC_QMI_SVC=1')
    flags.add('-DCONFIG_CNSS_UTILS=1')
if name.startswith(('cnss','icnss')):
    _rp=os.path.join(ROOT,'trees/kernel-sm8850/include/linux/remoteproc/qcom_rproc.h')
    if os.path.exists(_rp): flags.add('-include '+_rp)
    flags.add('-DCONFIG_PCI_MSM=1')
if name.startswith('coresight'):
    flags.add('-DCONFIG_CORESIGHT_CSR=1')
    flags.add('-DCONFIG_CORESIGHT=1')
    _cs=os.path.join(ROOT,'trees/kernel-sm8850/include/linux/coresight.h')
    if os.path.exists(_cs): flags.add('-include '+_cs)
if name in ('wcd_core_dlkm','wcd9xxx_dlkm'):
    _sl=os.path.join(ROOT,'trees/kernel-sm8850/drivers/slimbus/slimbus.h')
    if os.path.exists(_sl): flags.add('-include '+_sl)
if name=='msm-eva':
    for cand in (os.path.join(d,'cvp_comm_def.h'), os.path.join(d,'eva','cvp_comm_def.h')):
        if os.path.exists(cand): flags.add('-include '+cand); break
flags={x for x in flags if x!='-DCONFIG_EVA_TVM'}
if name=='charger_partition': flags.add('-I'+os.path.join(ROOT,'trees/ack-7.3/drivers/scsi'))
if name=='qti_pmic_glink':
    flags.add('-DCONFIG_QTI_PMIC_GLINK=1')
    flags.add('-include linux/of.h')
if name=='qti_battery_charger': flags.add('-DCONFIG_QTI_BATTERY_CHARGER=1')
if name=='qti_thermal_vendor_hooks':
    flags.add('-DCONFIG_QTI_THERMAL_VENDOR_HOOK=1')
    flags.add('-DCONFIG_QTI_THERMAL_VENDOR_HOOK_MODULE=1')
open(os.path.join(stage,'flags.txt'),'w',encoding='utf-8').write(' '.join(sorted(flags)))
open(os.path.join(stage,'Kbuild'),'w',encoding='utf-8').write('\n'.join(lines)+'\n')
ordered=MOD_DIRS + [x for x in sorted(incs) if x not in MOD_DIRS]
open(os.path.join(stage,'incs.txt'),'w',encoding='utf-8').write(' '.join('-I'+x for x in ordered))
SKIP_DEFINES={'CONFIG_AUDIO_QGKI','CONFIG_EVA_TVM'}
defines=set()
scan_roots=[os.path.join(ROOT,'trees/sm8850-modules/qcom/opensource/audio-kernel'), os.path.join(ROOT,'trees/sm8850-modules/qcom/opensource/bt-kernel')]
for sr in scan_roots:
    for dp,dn,fn in os.walk(sr):
        for f2 in fn:
            if not f2.endswith(('.c','.h')): continue
            try: txt=open(os.path.join(dp,f2),encoding='utf-8',errors='replace').read()
            except OSError: continue
            for pat in (r'IS_ENABLED\(\s*(CONFIG_[A-Z0-9_]+)\s*\)', r'#\s*ifdef\s+(CONFIG_[A-Z0-9_]+)', r'#\s*if\s+defined\(\s*(CONFIG_[A-Z0-9_]+)\s*\)'):
                for m in re.finditer(pat, txt): defines.add(m.group(1))
bzl=os.path.join(ROOT,'trees/sm8850-modules/qcom/opensource/audio-kernel/build/canoe.bzl')
if os.path.exists(bzl):
    for m in re.finditer(r'CONFIG_[A-Z0-9_]+', open(bzl,encoding='utf-8',errors='replace').read()): defines.add(m.group(0))
open(os.path.join(stage,'defines.txt'),'w',encoding='utf-8').write(' '.join('-D%s=1' % d for d in sorted(defines-SKIP_DEFINES)))
print('staged',built,'of',len(sel),'missing',missing)
