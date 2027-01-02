/* SPDX-License-Identifier: GPL-2.0 */
/* manifest 兼容宏：纯宏，避免 pr_fmt 冲突 */
#ifndef __VENDOR_MANIFEST_COMPAT_H
#define __VENDOR_MANIFEST_COMPAT_H
#define del_timer(t) timer_delete(t)
#define snd_soc_component_read32(c, reg) snd_soc_component_read((c), (reg))
#define snd_soc_kcontrol_component(k) snd_kcontrol_chip(k)
#define snd_soc_component_get_dapm(c) snd_soc_component_to_dapm(c)
#define snd_soc_component_get_bias_level(c) snd_soc_dapm_get_bias_level(snd_soc_component_to_dapm(c))
/* 厂商下行的 jack 位（上游 7.3 没有，值沿用高通 msm 内核） */
#ifndef SND_JACK_OC_HPHL
#define SND_JACK_OC_HPHL 0x0040
#define msm_cpuidle_get_deep_idle_latency() 0
#ifndef CLK_DONT_HOLD_STATE
#define CLK_DONT_HOLD_STATE 0
#include <linux/hrtimer.h>
static inline void vendor_hrtimer_init(struct hrtimer *t, clockid_t c, enum hrtimer_mode m)
{
	hrtimer_setup(t, NULL, c, m);
}
#define hrtimer_init vendor_hrtimer_init
#ifndef dev_cpu_latency_qos_update_request
#define dev_cpu_latency_qos_update_request(req, val) cpu_latency_qos_update_request((req), (val))
/* 厂商 qcom_scm 扩展：7.3 上游没有，编译期用桩，运行期返回 -ENODEV */
struct vendor_scm_stub_skip;
static inline int qcom_scm_get_tz_log_feat_id(u64 *v) { return -ENODEV; }
static inline int qcom_scm_get_tz_feat_id_version(u64 id, u64 *v) { return -ENODEV; }
static inline int qcom_scm_register_qsee_log_buf(phys_addr_t b, size_t l) { return -ENODEV; }
static inline int qcom_scm_query_encrypted_log_feature(u64 *e) { return -ENODEV; }
static inline int qcom_scm_request_encrypted_log(phys_addr_t b, size_t l, u32 id, bool a, bool c) { return -ENODEV; }
static inline int qcom_scm_query_log_status(u64 *s) { return -ENODEV; }
#undef MODULE_IMPORT_NS
#define MODULE_IMPORT_NS(x)
#define dev_cpu_latency_qos_remove_request(r) cpu_latency_qos_remove_request((r))
#ifndef CONFIG_MHI_BUF_LEN
#define CONFIG_MHI_BUF_LEN 0x4000
#endif
#endif
#ifndef PIN_CONFIG_OUTPUT
#define PIN_CONFIG_OUTPUT PIN_CONFIG_OUTPUT_ENABLE
#ifndef CONFIG_MHI_BUF_LEN
#define CONFIG_MHI_BUF_LEN 0x4000
#endif
#endif
#ifndef CONFIG_MHI_BUF_LEN
#define CONFIG_MHI_BUF_LEN 0x4000
#endif
#endif
#ifndef CONFIG_SCHED_WALT_NR_CPUS
#define CONFIG_SCHED_WALT_NR_CPUS 8
#ifndef CONFIG_MHI_BUF_LEN
#define CONFIG_MHI_BUF_LEN 0x4000
#endif
#endif
#ifndef CONFIG_MHI_BUF_LEN
#define CONFIG_MHI_BUF_LEN 0x4000
#endif
#endif
#ifndef SND_JACK_OC_HPHR
#define SND_JACK_OC_HPHR 0x0080
#ifndef CONFIG_MHI_BUF_LEN
#define CONFIG_MHI_BUF_LEN 0x4000
#endif
#endif
#ifndef SND_JACK_UNSUPPORTED
#define SND_JACK_UNSUPPORTED 0x0100
#ifndef CONFIG_MHI_BUF_LEN
#define CONFIG_MHI_BUF_LEN 0x4000
#endif
#endif
#ifndef CONFIG_MHI_BUF_LEN
#define CONFIG_MHI_BUF_LEN 0x4000
#endif
/* 下游 qcom iommu 故障回调 API（7.3 上游无） */
struct iommu_domain;
static inline int qcom_iommu_set_fault_handler_irq(struct iommu_domain *d, void *h, void *t) { (void)d; (void)h; (void)t; return 0; }
static inline int qcom_iommu_set_fault_handler(struct iommu_domain *d, void *h, void *t) { (void)d; (void)h; (void)t; return 0; }
static inline int qcom_iommu_register_device_fault_handler_irq(struct device *dev, void *h, void *t) { (void)dev; (void)h; (void)t; return 0; }
static inline int qcom_iommu_unregister_device_fault_handler_irq(struct device *dev) { (void)dev; return 0; }
#endif