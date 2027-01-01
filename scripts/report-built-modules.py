import glob, os, csv, collections
ok = set()
for log in glob.glob('/root/workspace/内核/out/*/intree-build.log'):
    for line in open(log, encoding='utf-8', errors='replace'):
        line=line.strip()
        if line.startswith('OK '): ok.add(line[3:])
subs={r['module']:r['subsystem'] for r in csv.DictReader(open('/root/workspace/内核/docs/data/modules.csv',encoding='utf-8'))}
agg=collections.defaultdict(list)
for m in sorted(ok): agg[subs.get(m,'other')].append(m)
lines=['# 已产出 7.3 .ko 的模块', '', '共 %d 个（按设备 402 个 .ko 契约映射后编译成功）' % len(ok), '']
for sub in sorted(agg):
    lines.append('## %s（%d）' % (sub, len(agg[sub])))
    for m in agg[sub]: lines.append('- `%s`' % m)
    lines.append('')
open('/root/workspace/内核/docs/data/modules-built.md','w',encoding='utf-8').write('\n'.join(lines))
print('total', len(ok))