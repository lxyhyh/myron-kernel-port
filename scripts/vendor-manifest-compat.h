/* SPDX-License-Identifier: GPL-2.0 */
/* manifest 构建用的兼容宏：只做符号映射，不改厂商源码 */
#ifndef __VENDOR_MANIFEST_COMPAT_H
#define __VENDOR_MANIFEST_COMPAT_H
#include <linux/timer.h>
#include <sound/soc.h>
#ifndef del_timer
#define del_timer(t) timer_delete(t)
#endif
#ifndef snd_soc_component_read32
static inline unsigned int snd_soc_component_read32(struct snd_soc_component *c, unsigned int reg)
{
	return snd_soc_component_read(c, reg);
}
#endif
#ifndef snd_soc_kcontrol_component
#define snd_soc_kcontrol_component(k) snd_kcontrol_chip(k)
#endif
#ifndef snd_soc_component_get_dapm
#define snd_soc_component_get_dapm(c) snd_soc_component_to_dapm(c)
#endif
#endif
