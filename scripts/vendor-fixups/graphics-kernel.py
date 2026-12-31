#!/usr/bin/env python3
"""graphics-kernel (KGSL) 的 7.3 适配。"""
import os, sys
root = sys.argv[1]
def rw(rel, fn):
    p = os.path.join(root, rel)
    if not os.path.exists(p): return
    s = open(p, encoding='utf-8', errors='replace').read()
    n = fn(s)
    if n != s: open(p, 'w', encoding='utf-8').write(n)

def adreno(s):
    if 'CONFIG_QCOM_KGSL_IDLE_TIMEOUT' in s and '#ifndef CONFIG_QCOM_KGSL_IDLE_TIMEOUT' not in s:
        s = '#ifndef CONFIG_QCOM_KGSL_IDLE_TIMEOUT\n#define CONFIG_QCOM_KGSL_IDLE_TIMEOUT 80\n#endif\n' + s
    return s
rw('adreno.c', adreno)

def kgsl_sync(s):
    block = ('\tif (f->ops->fence_value_str) {\n'
             '\t\tlen += scnprintf(name + len, max_size - len, ": ");\n'
             '\t\tf->ops->fence_value_str(f, name + len, max_size - len);\n'
             '\t}\n')
    s = s.replace(block, '')
    s = s.replace('\tlen += scnprintf(name + len, max_size - len, ": ");', '')
    if 'int len = scnprintf(name, max_size' in s:
        s = s.replace('\tif (f->ops->fence_value_str) {', '\t(void)len;\n\tif (0) {')
    return s
rw('kgsl_sync.c', kgsl_sync)
print('graphics fixups done')