#!/usr/bin/env python3
"""synx-kernel 的 ACK 7.3 兼容修（fence API + 头文件 + 原型）。"""
import os, re, sys

root = sys.argv[1]
changed = []

def walk_c():
    for dp, dn, fn in os.walk(root):
        for f in fn:
            if f.endswith('.c'):
                yield os.path.join(dp, f)

RE_KLOCK = re.compile(r'kfree\(fence->lock\);')
RE_FLOCK = re.compile(r'([A-Za-z_][A-Za-z0-9_\[\]\.>-]*)->fence->lock')
RE_BARE = re.compile(r'(?<![A-Za-z0-9_>])fence->lock')
RE_SIGL = re.compile(r'rc = dma_fence_signal_locked\(([^;]+)\);')
RE_SIG = re.compile(r'rc = dma_fence_signal\(([^;]+)\);')
RE_CAST = re.compile(r'\(\(struct dma_fence \*\)([^)]+)\)->lock')
RE_ARRAY = re.compile(r'dma_fence_array_create\(([^;()]*(?:\([^()]*\)[^;()]*)*),\s*(?:false|true)\s*\)')

STATIC_FUNCS = [
    'synx_get_child_status','synx_custom_get_status','synx_timer_handler',
    'synx_timer_cb','synx_ipc_handler','synx_internal_notify_recover',
    'synx_native_signal_core','synx_internal_signal_fence',
]

def fence_fix(s):
    s = RE_KLOCK.sub('kfree(dma_fence_spinlock(fence));', s)
    s = RE_FLOCK.sub(r'dma_fence_spinlock(\1->fence)', s)
    s = RE_BARE.sub('dma_fence_spinlock(fence)', s)
    s = s.replace('dma_fence_enable_sw_signaling', 'dma_fence_enable_signaling')
    s = RE_SIGL.sub(lambda m: 'dma_fence_signal_locked(%s); rc = 0;' % m.group(1), s)
    s = RE_SIG.sub(lambda m: 'dma_fence_signal(%s); rc = 0;' % m.group(1), s)
    s = RE_CAST.sub(lambda m: 'dma_fence_spinlock((struct dma_fence *)%s)' % m.group(1).strip(), s)
    s = RE_ARRAY.sub(lambda m: 'dma_fence_array_create(%s)' % m.group(1).rstrip().rstrip(','), s)
    s = re.sub(r'struct synx_entry_64 \*entry, \*curr;', 'struct synx_entry_64 *entry = NULL, *curr;', s)
    return s

for p in walk_c():
    s = open(p, encoding='utf-8', errors='replace').read()
    n = fence_fix(s)
    if n != s:
        open(p, 'w', encoding='utf-8').write(n)
        changed.append(os.path.relpath(p, root))

# synx.c: 显式 include of.h + 缺原型函数加 static
p = os.path.join(root, 'msm/synx/synx.c')
if os.path.exists(p):
    s = open(p, encoding='utf-8', errors='replace').read()
    orig = s
    if '#include <linux/of.h>' not in s:
        for anchor in ['#include "synx_private.h"', '#include "synx_util.h"']:
            if anchor in s:
                s = s.replace(anchor, '#include <linux/of.h>\n' + anchor, 1)
                break
    for fn in STATIC_FUNCS:
        s = re.sub(r'^(int|void|long|bool|u32|s32|struct [A-Za-z_]+ \*)\s+(%s\()' % re.escape(fn), r'static \1 \2', s, flags=re.M)
    if s != orig:
        open(p, 'w', encoding='utf-8').write(s)
        changed.append('msm/synx/synx.c (of.h/static)')

print('synx fixups applied:', ', '.join(changed) if changed else 'none')