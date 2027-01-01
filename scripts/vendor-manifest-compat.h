/* SPDX-License-Identifier: GPL-2.0 */
/* manifest 构建兼容宏：纯宏，不 include 任何头，避免 pr_fmt 冲突 */
#ifndef __VENDOR_MANIFEST_COMPAT_H
#define __VENDOR_MANIFEST_COMPAT_H
#define del_timer(t) timer_delete(t)
#define snd_soc_component_read32(c, reg) snd_soc_component_read((c), (reg))
#define snd_soc_kcontrol_component(k) snd_kcontrol_chip(k)
#define snd_soc_component_get_dapm(c) snd_soc_component_to_dapm(c)
#define snd_soc_component_get_bias_level(c) snd_soc_dapm_get_bias_level(snd_soc_component_to_dapm(c))
#endif
