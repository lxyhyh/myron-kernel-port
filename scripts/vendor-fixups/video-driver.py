#!/usr/bin/env python3
"""video-driver 的 7.3 适配。"""
import os, sys, glob as g
root = sys.argv[1]
def rw(p, fn):
    s = open(p, encoding='utf-8', errors='replace').read()
    n = fn(s)
    if n != s: open(p, 'w', encoding='utf-8').write(n)

def fence(s):
    s = s.replace('&dma_fence_spinlock(fence)', '&fence->lock')
    s = s.replace('dma_fence_spinlock(fence)', 'dma_fence_spinlock(&fence->dma_fence)')
    return s
for p in g.glob(os.path.join(root, 'driver/vidc/src/msm_vidc_fence.c')):
    rw(p, fence)

def v4l2(s):
    s = s.replace('.vidioc_queryctrl               = msm_v4l2_queryctrl,\n', '')
    s = s.replace('v4l2_fh_add(&inst->fh);', 'v4l2_fh_add(&inst->fh, NULL); /* TODO 7.3: filp */')
    s = s.replace('v4l2_fh_del(&inst->fh);', 'v4l2_fh_del(&inst->fh, NULL); /* TODO 7.3: filp */')
    return s
for p in g.glob(os.path.join(root, 'driver/**/*.c'), recursive=True):
    rw(p, v4l2)
print('video fixups done')
