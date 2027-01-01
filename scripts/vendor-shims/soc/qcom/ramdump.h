/* SPDX-License-Identifier: GPL-2.0-only */
/* 厂商 7.3 缺失头 shim：上游没有 include/soc/qcom/ramdump.h，这里提供编译所需定义。
 * TODO: 运行时 ramdump 采集为 no-op，真机崩溃转储需要补真实实现。
 */
#ifndef __VENDOR_SOC_QCOM_RAMDUMP_H
#define __VENDOR_SOC_QCOM_RAMDUMP_H
#include <linux/types.h>
#include <linux/errno.h>
struct ramdump_segment {
	u64 address;
	void *v_address;
	size_t size;
};
static inline int do_ramdump(void *ramdump_dev, struct ramdump_segment *segments, int num_segments)
{
	return -ENODEV;
}
static inline void *create_ramdump_device(const char *dev_name, struct device *parent)
{
	return NULL;
}
static inline void destroy_ramdump_device(void *dev) {}
#endif
