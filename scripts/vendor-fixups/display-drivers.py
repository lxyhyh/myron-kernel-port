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
    # 原文件完全没有包含 hfi_packet.h（HFI_TX_FLAGS_* 定义处）；把它插到
    # CONFIG_MDSS_HFI_ADAPTER guard 之前，确保枚举始终可见。
    if '#if IS_ENABLED(CONFIG_MDSS_HFI_ADAPTER)\n#include "hfi_packet.h"' in s:
        s = s.replace('#if IS_ENABLED(CONFIG_MDSS_HFI_ADAPTER)\n#include "hfi_packet.h"',
                      '#include "hfi_packet.h"\n#if IS_ENABLED(CONFIG_MDSS_HFI_ADAPTER)')
    elif '#include "hfi_packet.h"' not in s:
        s = s.replace('#if IS_ENABLED(CONFIG_MDSS_HFI_ADAPTER)',
                      '#include "hfi_packet.h"\n#if IS_ENABLED(CONFIG_MDSS_HFI_ADAPTER)', 1)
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

def mi_panel(s):
    # 7.3 外部模块不能使用内核内部 IRQ 头（irq_to_desc / irq_settings_is_level / desc->istate）
    s = s.replace('#include "kernel/irq/internals.h"\n', '')
    s = re.sub(r'\n\s*struct irq_desc \*desc;', '', s)
    s = re.sub(r'\n\s*desc = irq_to_desc\([^;]+\);\n\s*if \(!irq_settings_is_level\(desc\)\)\n\s*desc->istate &= ~IRQS_PENDING;', '', s)
    return s
rw('msm/mi_disp/mi_dsi_panel.c', mi_panel)
def vfs_ns(s):
    # 小米私有的 VFS 命名空间在 ACK 里不存在，删掉该 import
    return re.sub(r'\nMODULE_IMPORT_NS\(VFS_internal_I_am_really_a_filesystem_and_am_NOT_a_driver\);', '', s)
rw('msm/mi_disp/mi_dsi_panel.c', vfs_ns)


def dsi_drm(s):
    s = s.replace('.pre_enable   = dsi_bridge_pre_enable', '.atomic_pre_enable   = dsi_bridge_pre_enable')
    s = s.replace('.enable       = dsi_bridge_enable', '.atomic_enable       = dsi_bridge_enable')
    s = s.replace('.disable      = dsi_bridge_disable', '.atomic_disable      = dsi_bridge_disable')
    s = s.replace('.post_disable = dsi_bridge_post_disable', '.atomic_post_disable = dsi_bridge_post_disable')
    s = re.sub(r'static int dsi_bridge_attach\(struct drm_bridge \*bridge,\s*enum drm_bridge_attach_flags flags\)',
               'static int dsi_bridge_attach(struct drm_bridge *bridge, struct drm_encoder *encoder, enum drm_bridge_attach_flags flags)', s)
    s = re.sub(r'static void (dsi_bridge_(?:pre_)?enable|dsi_bridge_disable|dsi_bridge_post_disable)\(struct drm_bridge \*bridge\)',
               r'static void \1(struct drm_bridge *bridge, struct drm_atomic_commit *state)', s)
    return s
rw('msm/dsi/dsi_drm.c', dsi_drm)

def dsi_panel(s):
    if 'static void drm_panel_init(struct drm_panel *panel' in s:
        return s
    shim = ('\nstatic void drm_panel_init(struct drm_panel *panel, struct device *dev,\n'
            '\t\t\t   const struct drm_panel_funcs *funcs, int connector_type)\n'
            '{\n'
            '\tINIT_LIST_HEAD(&panel->list);\n'
            '\tINIT_LIST_HEAD(&panel->followers);\n'
            '\tmutex_init(&panel->follower_lock);\n'
            '\tpanel->dev = dev;\n'
            '\tpanel->funcs = funcs;\n'
            '\tpanel->connector_type = connector_type;\n'
            '}\n')
    anchor = None
    for pat in ['#include <drm/drm_panel.h>', '#include "dsi_panel.h"', '#include "dsi_drm.h"', '#include <linux/delay.h>']:
        if pat in s:
            anchor = pat
            break
    if anchor:
        s = s.replace(anchor, anchor + shim, 1)
    return s
rw('msm/dsi/dsi_panel.c', dsi_panel)

def clk_ops_adapter(s):
    fns = sorted(set(re.findall(r'\.round_rate\s*=\s*(\w+)\s*,', s)))
    if not fns:
        return s
    for fn in fns:
        s = re.sub(r'\.round_rate(\s*)=\s*%s\s*,' % re.escape(fn), '.determine_rate = %s_det,' % fn, s)
    extra = ''
    for fn in fns:
        extra += ('static int %s_det(struct clk_hw *hw, struct clk_rate_request *req)\n'
                  '{\n'
                  '\tlong r = %s(hw, req->rate, &req->best_parent_rate);\n\n'
                  '\tif (r < 0)\n\t\treturn (int)r;\n'
                  '\treq->rate = r;\n'
                  '\treturn 0;\n'
                  '}\n') % (fn, fn)
    m = re.search(r'static (?:const )?struct clk_ops', s)
    if m:
        s = s[:m.start()] + extra + '\n' + s[m.start():]
    else:
        s = s + '\n' + extra
    return s

import glob as _glob
for _f in _glob.glob(os.path.join(root, 'msm/dsi/dsi_pll_*.c')) + _glob.glob(os.path.join(root, 'msm/dp/edp_pll_*.c')) + _glob.glob(os.path.join(root, 'msm/dp/dp_pll_*.c')):
    _rel = os.path.relpath(_f, root)
    rw(_rel, clk_ops_adapter)
def sde_fence(s):
    s = s.replace('\tif (fence->ops->timeline_value_str)\n\t\tfence->ops->timeline_value_str(fence, timeline_str, TIMELINE_VAL_LENGTH);', "\ttimeline_str[0] = '\\0';")
    s = s.replace('\tif (fence->ops->timeline_value_str)\n\t\tfence->ops->timeline_value_str(fence,\n\t\ttimeline_str, TIMELINE_VAL_LENGTH);', "\ttimeline_str[0] = '\\0';")
    for fn in ['sde_fence_value_str', 'sde_fence_timeline_value_str']:
        s = s.replace('static void %s(' % fn, 'static void __maybe_unused %s(' % fn)
    return s
rw('msm/sde/sde_fence.c', sde_fence)


def hfi_error_inc(s):
    if 'HFI_ERROR' not in s or 'define HFI_ERROR' in s:
        return s
    return '#ifndef HFI_ERROR\n#define HFI_ERROR 1\n#endif\n' + s
for _rel in ['msm/sde/hfi/hfi_connector.h', 'msm/sde/hfi/hfi_crtc.h', 'msm/sde/hfi/hfi_plane.h']:
    rw(_rel, hfi_error_inc)

# qcom_clk_set_flags：ACK 的 clk/qcom.h 没有这个扩展，写一个本地 shim
def qcom_clk_shim(s):
    return s.replace('#include <linux/clk/qcom.h>', '#include "vendor_qcom_clk.h"')
for _rel in ['msm/sde_power_handle.c']:
    rw(_rel, qcom_clk_shim)
_shim = os.path.join(root, 'msm/vendor_qcom_clk.h')
if not os.path.exists(_shim):
    open(_shim, 'w', encoding='utf-8').write(
        '/* 7.3 移植 shim：ACK 的 clk/qcom.h 不含 Qualcomm 的 set_flags 扩展 */\n'
        '#include <linux/clk.h>\n'
        '#include <linux/device.h>\n'
        '#ifndef CLKFLAG_RETAIN_MEM\n'
        '#define CLKFLAG_RETAIN_MEM 0x1\n'
        '#define CLKFLAG_NORETAIN_MEM 0x0\n'
        '#endif\n'
        'int qcom_clk_set_flags(struct clk *clk, unsigned long flags);\n')

def sde_misc(s):
    s = re.sub(r'irq_domain_add_linear\(([^,]+),', r'irq_domain_create_linear(of_node_to_fwnode(\1),', s)
    s = s.replace('\tstruct sde_rm_pp_cfg *pp_cfg;', '\tstruct sde_rm_pp_cfg *pp_cfg = NULL;')
    if 'of_node_to_fwnode' in s and 'linux/of.h' not in s:
        m = re.search(r'^#define pr_fmt[^\n]*\n', s, re.M)
        if m:
            s = s[:m.end()] + '#include <linux/of.h>\n' + s[m.end():]
        else:
            s = '#include <linux/of.h>\n' + s
    return s
for _rel in ['msm/sde/sde_core_irq.c', 'msm/sde/sde_rm.c']:
    rw(_rel, sde_misc)
def sde_vblank(s):
    s = re.sub(r'drm_crtc_wait_one_vblank\(([^,()]+),[^)]*\)', r'drm_crtc_wait_one_vblank(\1)', s)
    s = s.replace('drm_crtc_wait_one_vblank(drm_enc->dev)', 'drm_crtc_wait_one_vblank(crtc)')
    return s
rw('msm/sde/sde_encoder.c', sde_vblank)

def sde_rm2(s):
    return s.replace('const struct sde_pingpong_cfg *pp_cfg;', 'const struct sde_pingpong_cfg *pp_cfg = NULL;')
rw('msm/sde/sde_rm.c', sde_rm2)


def dp_mst(s):
    s = s.replace('drm_crtc_wait_one_vblank(drm_enc->dev)', 'drm_crtc_wait_one_vblank(crtc)')
    s = s.replace('.pre_enable   = ', '.atomic_pre_enable   = ')
    s = s.replace('.post_disable = ', '.atomic_post_disable = ')
    s = re.sub(r'\n\s*\.disable\s*=\s*(\w+),', r'\n\t.atomic_disable = \1,', s)
    s = re.sub(r'\n\s*\.enable\s*=\s*(\w+),', r'\n\t.atomic_enable = \1,', s)
    s = re.sub(r'static void (\w+)\(\s*struct drm_bridge \*(\w+)\s*\)', r'static void \1(struct drm_bridge *\2, struct drm_atomic_commit *state)', s)
    s = re.sub(r'static int (\w+)\(\s*struct drm_bridge \*(\w+),\s*enum drm_bridge_attach_flags (\w+)\s*\)', r'static int \1(struct drm_bridge *\2, struct drm_encoder *encoder, enum drm_bridge_attach_flags \3)', s)
    s = s.replace('\t\t\t\t    &dp_mst_bridge_state_funcs);', '\t\t\t\t    );')
    return s
for _rel in ['msm/dp/dp_mst_drm.c']:
    rw(_rel, dp_mst)
print('display fixups:', changed if changed else 'none')