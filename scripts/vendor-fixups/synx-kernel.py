#!/usr/bin/env python3
"""synx-kernel 的 7.3 兼容修：dma_fence->lock 移除、signal_locked 返回 void、-Wmissing-prototypes。"""
import os, re, sys

root = sys.argv[1]
changed = []

def rw(path, fn):
    p = os.path.join(root, path)
    if not os.path.exists(p):
        return
    s = open(p, encoding='utf-8', errors='replace').read()
    n = fn(s)
    if n != s:
        open(p, 'w', encoding='utf-8').write(n)
        changed.append(path)

LOCK = re.compile(r'kfree\(fence->lock\);')
FLOCK = re.compile(r'([A-Za-z_][A-Za-z0-9_\[\]\.>-]*)->fence->lock')
SIG = re.compile(r'rc = dma_fence_signal_locked\(([^;]+)\);')
NOFRAME = {'msm/synx/synx.c': ['synx_get_child_status','synx_custom_get_status','synx_timer_handler','synx_timer_cb','synx_ipc_handler','synx_internal_notify_recover']}

def fix(s):
    s = LOCK.sub('kfree(dma_fence_spinlock(fence));', s)
    s = FLOCK.sub(r'dma_fence_spinlock(\1->fence)', s)
    s = SIG.sub(lambda m: 'dma_fence_signal_locked(%s); rc = 0;' % m.group(1), s)
    return s

for f in ['msm/synx/synx.c','msm/synx/synx_util.c','msm/synx/synx_test_ioctl.c']:
    rw(f, fix)

# 给缺原型的函数加 static
p = os.path.join(root, 'msm/synx/synx.c')
if os.path.exists(p):
    s = open(p, encoding='utf-8', errors='replace').read()
    orig = s
    for fn in NOFRAME['msm/synx/synx.c']:
        s = re.sub(r'^(int|void|long|bool|u32|s32|struct [A-Za-z_]+ \*)\s+(%s\()' % re.escape(fn), r'static \1 \2', s, flags=re.M)
    if s != orig:
        open(p, 'w', encoding='utf-8').write(s)
        changed.append('msm/synx/synx.c (static)')

print('synx fixups applied:', ', '.join(changed) if changed else 'none')
