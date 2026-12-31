#!/usr/bin/env python3
"""synx-kernel 的 ACK 7.3 兼容修（迭代版）。"""
import os, re, sys

root = sys.argv[1]
changed = []

def walk():
    for dp, dn, fn in os.walk(root):
        for f in fn:
            if f.endswith('.c'):
                yield os.path.join(dp, f)

RE_KLOCK = re.compile(r'kfree\(fence->lock\);')
RE_FLOCK = re.compile(r'([A-Za-z_][A-Za-z0-9_\[\]\.>-]*)->fence->lock')
RE_BARE = re.compile(r'(?<![A-Za-z0-9_>])fence->lock')
RE_SIGL = re.compile(r'rc = dma_fence_signal_locked\(([^;]+)\);')
RE_SIG = re.compile(r'rc = dma_fence_signal\(([^;]+)\);')
RE_ARRAY = re.compile(r'dma_fence_array_create\(([^;()]*(?:\([^()]*\)[^;()]*)*),\s*(?:false|true)\s*\)')

def fix(s):
    s = RE_KLOCK.sub('kfree(dma_fence_spinlock(fence));', s)
    s = RE_FLOCK.sub(r'dma_fence_spinlock(\1->fence)', s)
    s = RE_BARE.sub('dma_fence_spinlock(fence)', s)
    s = s.replace('dma_fence_enable_sw_signaling', 'dma_fence_enable_signaling')
    s = RE_SIGL.sub(lambda m: 'dma_fence_signal_locked(%s); rc = 0;' % m.group(1), s)
    s = RE_SIG.sub(lambda m: 'dma_fence_signal(%s); rc = 0;' % m.group(1), s)
    s = RE_ARRAY.sub(lambda m: 'dma_fence_array_create(%s)' % m.group(1).rstrip().rstrip(','), s)
    return s

for p in walk():
    s = open(p, encoding='utf-8', errors='replace').read()
    n = fix(s)
    if n != s:
        open(p, 'w', encoding='utf-8').write(n)
        changed.append(os.path.relpath(p, root))

print('synx fixups applied:', ', '.join(changed) if changed else 'none')
