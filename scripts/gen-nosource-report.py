import csv, os, glob
root='/root/workspace/内核'
rows=[r for r in csv.DictReader(open(root+'/docs/data/module-build-map.csv')) if r['status']=='no_source']
re_docs={os.path.basename(p)[:-3] for p in glob.glob(root+'/docs/re/*.md')}
closed=set()
for d in glob.glob(root+'/trees/dada-closed-modules/**/*', recursive=True):
    if os.path.isdir(d): closed.add(os.path.basename(d).lower())
lines=['# 54 个无源码模块的结论','', '| 模块 | 结论 | 依据 |','| --- | --- | --- |']
for r in rows:
    m=r['module']
    if m in re_docs:
        lines.append('| `%s` | 已反汇编，待重写 | docs/re/%s.md |' % (m,m))
    elif m.lower() in closed:
        lines.append('| `%s` | 社区已有替代/桩 | trees/dada-closed-modules |' % m)
    else:
        lines.append('| `%s` | 保留原厂 .ko 或找替代 | 仓库内无源码 |' % m)
lines += ['', '说明：无源码模块无法用源码重编；要么保留设备原厂 .ko（需与同版本内核匹配），要么重写/替代。']
open(root+'/docs/18-no-source-conclusions.md','w',encoding='utf-8').write('\n'.join(lines)+'\n')
print('rows',len(rows))