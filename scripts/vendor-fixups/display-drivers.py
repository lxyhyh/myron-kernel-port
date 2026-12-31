#!/usr/bin/env python3
"""display-drivers 专属 7.3 适配（common.py 之后执行）。"""
import os, re, sys
root = sys.argv[1]
changed = []
def rw(rel, fn):
    p = os.path.join(root, rel)
    if not os.path.exists(p): return
    s = open(p, encoding='utf-8', errors='replace').read()
    n = fn(s)
    if n != s:
        open(p, 'w', encoding='utf-8').write(n); changed.append(rel)

def hfi(s):
    # hfi_packet.h 提供 HFI_TX_FLAGS_*；原文件仅在 CONFIG_MDSS_HFI_ADAPTER 下包含，
    # 这里把它移到 guard 外，保证枚举始终可见。
    guarded = '#if IS_ENABLED(CONFIG_MDSS_HFI_ADAPTER)\n#include "hfi_packet.h"'
    if guarded in s:
        s = s.replace(guarded, '#include "hfi_packet.h"\n#if IS_ENABLED(CONFIG_MDSS_HFI_ADAPTER)')
    elif '#include "hfi_packet.h"' not in s:
        m = re.search(r'^#include "[^"]+"', s, re.M)
        if m: s = s[:m.start()] + '#include "hfi_packet.h"\n' + s[m.start():]
    return s
rw('msm/hfi/hfi_adapter.h', hfi)

def drv(s):
    if 'msm_framebuffer_create_wrapper(struct drm_device' not in s:
        s = s.replace('.fb_create = msm_framebuffer_create,', '.fb_create = msm_framebuffer_create_wrapper,')
        fn = ('static struct drm_framebuffer *\n'
              'msm_framebuffer_create_wrapper(struct drm_device *dev, struct drm_file *file,\n'
              '\t\t\t\tconst struct drm_format_info *info,\n'
              '\t\t\t\tconst struct drm_mode_fb_cmd2 *mode_cmd)\n'
              '{\n\treturn msm_framebuffer_create(dev, file, mode_cmd);\n}\n\n')
        m = re.search(r'^static const struct drm_mode_config_funcs', s, re.M)
        if m: s = s[:m.start()] + fn + s[m.start():]
    if 'static inline int drm_fb_helper_restore_fbdev_mode_unlocked' not in s:
        stub = ('#if !IS_ENABLED(CONFIG_DRM_FBDEV_EMULATION)\n'
                'static inline int drm_fb_helper_restore_fbdev_mode_unlocked(void *h, bool f) { return 0; }\n'
                '#endif\n\n')
        m2 = re.search(r'^static struct drm_framebuffer \*\nmsm_framebuffer_create_wrapper', s, re.M)
        if m2: s = s[:m2.start()] + stub + s[m2.start():]
    return s
rw('msm/msm_drv.c', drv)
print('display fixups:', changed if changed else 'none')