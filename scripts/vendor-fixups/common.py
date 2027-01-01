#!/usr/bin/env python3
"""通用 ACK 7.3 兼容修（所有厂商模块共用）。"""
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
RE_GPIO = re.compile(r'devm_gpio_request\(([^,]+),([^,]+),([^)]+)\)')
RE_FMTINFO = re.compile(r'drm_get_format_info\(([^,]+),\s*mode_cmd\)')
RE_FBFILL = re.compile(r'drm_helper_mode_fill_fb_struct\(([^,]+),\s*([^,]+),\s*mode_cmd\)')
RE_FBRE = re.compile(r'drm_fb_helper_restore_fbdev_mode_unlocked\(([^,()]+)\)')
RE_COOL = re.compile(r'(?<!devm_)thermal_of_cooling_device_register\(([^,]+),')

def fix(s):
    s = s.replace('snd_soc_component_get_dapm(', 'snd_soc_component_to_dapm(')
    s = re.sub(r'snd_soc_component_get_bias_level\(([^)]+)\)', r'snd_soc_dapm_get_bias_level(snd_soc_component_to_dapm(\1))', s)
    s = s.replace('snd_soc_kcontrol_component(', 'snd_kcontrol_chip(')
    s = re.sub(r'\n\s*\.use_64bit_seqno\s*=\s*\w+,', '', s)
    s = re.sub(r'if \([^)]*->ops->fence_value_str\)\s*\{.*?\}', '', s, flags=re.S)
    s = re.sub(r'if \([^)]*->ops->timeline_value_str\)\s*\{.*?\}', '', s, flags=re.S)
    s = s.replace('of_node_to_fwnode(', 'of_fwnode_handle(')
    s = s.replace('in_irq(', 'in_hardirq(')
    s = s.replace('del_timer_sync(', 'timer_delete_sync(')
    s = s.replace('from_timer(', 'timer_container_of(')
    s = s.replace('del_timer(', 'timer_delete(')
    s = re.sub(r'drm_atomic_private_obj_init\(([^,]+),([^,]+),\s*(?:&[A-Za-z_][\w>.-]*|\(void \*\)[^,]+),\s*([^)]+)\)', r'drm_atomic_private_obj_init(\1,\2, \3)', s)
    if 'drm_bridge_funcs' in s:
        s = s.replace('.pre_enable', '.atomic_pre_enable').replace('.post_disable', '.atomic_post_disable')
        s = re.sub(r'\n\s*\.disable\s*=\s*(\w+),', r'\n\t.atomic_disable = \1,', s)
        s = re.sub(r'\n\s*\.enable\s*=\s*(\w+),', r'\n\t.atomic_enable = \1,', s)
        s = re.sub(r'(static\s+void\s+\w+)\(\s*struct drm_bridge \*(\w+)\s*\)', r'\1(struct drm_bridge *\2, struct drm_atomic_commit *state)', s)
        s = re.sub(r'(static\s+int\s+\w+)\(\s*struct drm_bridge \*(\w+),\s*enum drm_bridge_attach_flags (\w+)\s*\)', r'\1(struct drm_bridge *\2, struct drm_encoder *encoder, enum drm_bridge_attach_flags \3)', s)
    s = re.sub(r'if \(([^)]*)->ops->(?:fence|timeline)_value_str\)\s*\n\s*\1->ops->(?:fence|timeline)_value_str\([^;]*;', '', s)
    s = s.replace('drm_wait_one_vblank(', 'drm_crtc_wait_one_vblank(')
    s = re.sub(r'drm_crtc_wait_one_vblank\(([^()]*->dev)\)', r'drm_crtc_wait_one_vblank(\1->primary)', s)
    s = re.sub(r'drm_atomic_get_existing_(crtc|plane|connector)_state\(', r'drm_atomic_get_new_\1_state(', s)
    if 'of_node_to_fwnode' in s and 'linux/of.h' not in s:
        m = re.search(r'^#define pr_fmt[^\n]*\n', s, re.M)
        if m:
            s = s[:m.end()] + '#include <linux/of.h>\n' + s[m.end():]
        else:
            s = '#include <linux/of.h>\n' + s
    if '#include <linux/pm_wakeup.h>' in s and 'linux/device.h' not in s:
        s = s.replace('#include <linux/pm_wakeup.h>', '#include <linux/device.h>\n#include <linux/pm_wakeup.h>', 1)
    s = re.sub(r'\n\s*\.fence_value_str\s*=\s*\w+,', '', s)
    s = re.sub(r'\n\s*\.timeline_value_str\s*=\s*\w+,', '', s)
    s = re.sub(r'\n\s*\.wait_prepare\s*=\s*vb2_ops_wait_prepare,', '', s)
    s = re.sub(r'\n\s*\.wait_finish\s*=\s*vb2_ops_wait_finish,', '', s)
    s = s.replace('#include <linux/pfn_t.h>\n', '')
    s = re.sub(r'__pfn_to_pfn_t\(([^,]+),\s*[A-Za-z_]+\)', lambda m: m.group(1), s)
    s = s.replace('struct drm_atomic_state', 'struct drm_atomic_commit')
    s = s.replace('drm_atomic_state_alloc', 'drm_atomic_commit_alloc')
    s = s.replace('drm_atomic_state_put', 'drm_atomic_commit_put')
    s = re.sub(r'\bdrm_atomic_state_([a-z_]+)', r'drm_atomic_commit_\1', s)
    if 'drm_print.h' not in s and re.search(r'\bDRM_(ERROR|DEBUG|INFO|WARN)', s):
        m = re.search(r'^#include <drm/[^>]+>', s, re.M)
        if m:
            s = s[:m.end()] + '\n#include <drm/drm_print.h>' + s[m.end():]
    s = s.replace('strncpy(', 'strscpy(')
    s = RE_GPIO.sub(lambda m: 'devm_gpio_request_one(%s,%s, GPIOF_IN,%s)' % (m.group(1), m.group(2), m.group(3)), s)
    s = RE_FMTINFO.sub(lambda m: 'drm_get_format_info(%s, mode_cmd->pixel_format, mode_cmd->modifier[0])' % m.group(1), s)
    s = RE_FBFILL.sub(lambda m: 'drm_helper_mode_fill_fb_struct(%s, %s, info, mode_cmd)' % (m.group(1), m.group(2)), s)
    s = RE_FBRE.sub(lambda m: 'drm_fb_helper_restore_fbdev_mode_unlocked(%s, false)' % m.group(1), s)
    s = re.sub(r'WARN_ON\(!mutex_is_locked\(&[^;]*struct_mutex\)\);', '(void)0;', s)
    s = re.sub(r'mutex_lock\(&[^;]*struct_mutex\);', '(void)0;', s)
    s = s.replace('mutex_lock(&dev->struct_mutex);', '/* 7.3: struct_mutex removed */')
    s = re.sub(r'mutex_unlock\(&[^;]*struct_mutex\);', '(void)0;', s)
    s = re.sub(r'= mutex_lock_interruptible\(&dev->struct_mutex\);', '= 0;', s)
    s = RE_COOL.sub(lambda m: 'thermal_of_cooling_device_register(%s, 0,' % m.group(1), s)
    s = RE_KLOCK.sub('kfree(dma_fence_spinlock(fence));', s)
    s = RE_FLOCK.sub(r'dma_fence_spinlock(\1->fence)', s)
    s = RE_BARE.sub('dma_fence_spinlock(fence)', s)
    s = s.replace('dma_fence->lock', 'dma_fence_spinlock(dma_fence)')
    s = RE_CAST.sub(lambda m: 'dma_fence_spinlock((struct dma_fence *)%s)' % m.group(1).strip(), s)
    s = s.replace('dma_fence_enable_sw_signaling', 'dma_fence_enable_signaling')
    s = RE_SIGL.sub(lambda m: 'dma_fence_signal_locked(%s); rc = 0;' % m.group(1), s)
    s = RE_SIG.sub(lambda m: 'dma_fence_signal(%s); rc = 0;' % m.group(1), s)
    s = RE_ARRAY.sub(lambda m: 'dma_fence_array_create(%s)' % m.group(1).rstrip().rstrip(','), s)
    if re.search(r'\bof_(fwnode_handle|device_is_compatible|property_read|parse_phandle|find_node_by_path|node_put|find_compatible_node)\b', s) and 'linux/of.h' not in s:
        m = re.search(r'^#define pr_fmt[^\n]*\n', s, re.M)
        if m:
            s = s[:m.end()] + '#include <linux/of.h>\n' + s[m.end():]
        else:
            s = '#include <linux/of.h>\n' + s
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
print('common fixups applied:', len(changed), 'files')