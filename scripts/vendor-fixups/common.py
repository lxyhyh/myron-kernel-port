#!/usr/bin/env python3
"""通用 7.3 兼容修：dma-fence 家族（display/camera/video/synx 共用）。"""
import os, re, sys

root = sys.argv[1]
changed = []
RE_KLOCK = re.compile(r'kfree\(fence->lock\);')
RE_FLOCK = re.compile(r'([A-Za-z_][A-Za-z0-9_\[\]\.>-]*)->fence->lock')
RE_BARE = re.compile(r'(?<![A-Za-z0-9_>])fence->lock')
RE_CAST = re.compile(r'\(\(struct dma_fence \*\)([^)]+)\)->lock')
RE_SIGL = re.compile(r'rc = dma_fence_signal_locked\(([^;]+)\);')
RE_SIG = re.compile(r'rc = dma_fence_signal\(([^;]+)\);')
RE_ARRAY = re.compile(r'dma_fence_array_create\(([^;()]*(?:\([^()]*\)[^;()]*)*),\s*(?:false|true)\s*\)')

RE_COOL = re.compile(r'(?<!devm_)thermal_of_cooling_device_register\\(([^,]+),')
RE_GPIO = re.compile(r'devm_gpio_request\(([^,]+),([^,]+),([^)]+)\)')

def fix(s):
    s = RE_COOL.sub(lambda m: 'thermal_of_cooling_device_register(%s, 0,' % m.group(1), s)
    s = s.replace('strncpy(', 'strscpy(')
    s = RE_GPIO.sub(lambda m: 'devm_gpio_request_one(%s,%s, GPIOF_IN,%s)' % (m.group(1), m.group(2), m.group(3)), s)
    s = RE_KLOCK.sub('kfree(dma_fence_spinlock(fence));', s)
    s = RE_FLOCK.sub(r'dma_fence_spinlock(\1->fence)', s)
    s = RE_BARE.sub('dma_fence_spinlock(fence)', s)
    s = RE_CAST.sub(lambda m: 'dma_fence_spinlock((struct dma_fence *)%s)' % m.group(1).strip(), s)
    s = s.replace('dma_fence_enable_sw_signaling', 'dma_fence_enable_signaling')
    s = RE_SIGL.sub(lambda m: 'dma_fence_signal_locked(%s); rc = 0;' % m.group(1), s)
    s = RE_SIG.sub(lambda m: 'dma_fence_signal(%s); rc = 0;' % m.group(1), s)
    s = RE_ARRAY.sub(lambda m: 'dma_fence_array_create(%s)' % m.group(1).rstrip().rstrip(','), s)
    return s

for dp, dn, fn in os.walk(root):
    for f in fn:
        if not f.endswith(('.c','.h')):
            continue
        p = os.path.join(dp, f)
        s = open(p, encoding='utf-8', errors='replace').read()
        n = fix(s)
        if n != s:
            open(p, 'w', encoding='utf-8').write(n)
            changed.append(os.path.relpath(p, root))
print('common fixups applied:', ', '.join(changed) if changed else 'none')