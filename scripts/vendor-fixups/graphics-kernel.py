#!/usr/bin/env python3
"""graphics-kernel (KGSL) 的 7.3 适配。"""
import os, sys, re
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
    s = re.sub(r'if \([^)]*->ops->fence_value_str\)\s*\{.*?\}', '', s, flags=re.S)
    s = re.sub(r'\bint len = scnprintf\(', 'int __maybe_unused len = scnprintf(', s)
    return s
def kgsl_sync_unused(s):
    for fn in ['kgsl_sync_timeline_value_str', 'kgsl_sync_fence_value_str', 'kgsl_syncsource_fence_value_str']:
        s = s.replace('static void %s(' % fn, 'static void __maybe_unused %s(' % fn)
    return s
rw('kgsl_sync.c', kgsl_sync)
rw('kgsl_sync.c', kgsl_sync_unused)

def kgsl_vbo(s):
    s = s.replace('&dma_fence_spinlock(fence)', '&fence->lock')
    s = s.replace('dma_fence_spinlock(fence)', 'dma_fence_spinlock(&fence->base)')
    return s
rw('kgsl_vbo.c', kgsl_vbo)

def kgsl_misc(s):
    if 'CONFIG_QCOM_ADRENO_DEFAULT_GOVERNOR' in s and '#ifndef CONFIG_QCOM_ADRENO_DEFAULT_GOVERNOR' not in s:
        s = '#ifndef CONFIG_QCOM_ADRENO_DEFAULT_GOVERNOR\n#define CONFIG_QCOM_ADRENO_DEFAULT_GOVERNOR "msm-adreno-tz"\n#endif\n' + s
    return s
rw('kgsl_pwrscale.c', kgsl_misc)

def sharedmem(s):
    s = s.replace('nth_page(p, i)', '(p + i)')
    s = s.replace('__dma_fence_is_later(fence->seqno, f->timeline->value,\n\t\tfence->ops)', '__dma_fence_is_later(fence, fence->seqno, f->timeline->value)')
    s = s.replace('dma_fence_context_alloc(1), 0, any)', 'dma_fence_context_alloc(1), 0)')
    return s
rw('kgsl_sharedmem.c', sharedmem)
rw('kgsl_timeline.c', sharedmem)

rw('kgsl_timeline.c', lambda s: s.replace('static void timeline_get_value_str(', 'static void __maybe_unused timeline_get_value_str('))

def snapshot(s):
    s = s.replace('struct bin_attribute *attr,', 'const struct bin_attribute *attr,')
    s = s.replace(', struct bin_attribute *attr', ', const struct bin_attribute *attr')
    return s
rw('kgsl_snapshot.c', snapshot)

def kgsl_core(s):
    s = s.replace('mm_get_unmapped_area(mm, file,', 'mm_get_unmapped_area(mm,')
    s = s.replace('nth_page(page, j)', '(page + j)')
    s = s.replace('device->dev->dma_coherent = true;', '/* 7.3: struct device.dma_coherent removed */')
    return s
rw('kgsl.c', kgsl_core)

def kgsl_bus(s):
    if 'QCOM_ICC_TAG_PERF_MODE' in s and '#define QCOM_ICC_TAG_PERF_MODE' not in s:
        s = '#ifndef QCOM_ICC_TAG_PERF_MODE\n#define QCOM_ICC_TAG_PERF_MODE (1 << 8)\n#endif\n' + s
    return s
rw('kgsl_bus.c', kgsl_bus)
print('graphics fixups done')