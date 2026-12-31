// SPDX-License-Identifier: GPL-2.0
/*
 * powersave: 小米 soc-repo/drivers/mihw/powersave 的重写（未编译验证）
 *
 * 接口: /sys/kernel/powersave/{boost,limit_buf}
 * 语义（由原厂 .ko 反汇编推断）:
 *   - limit_buf: 32 项数组，格式 cpuN=value，默认 100，按 cpufreq policy 的
 *     related_cpus 传播到同簇 CPU；值越低限制越强（推断为百分比上限）。
 *   - boost: 0/1，开启时给所有 CPU 提高频率下限（性能优先）。
 *   - 使用 freq_qos 约束（FREQ_QOS_MAX / FREQ_QOS_MIN）。
 *
 * TODO: 原模块的 limit_buf 精确换算（百分比 -> kHz）尚未从反汇编中完全还原，
 *       先用 proportional 映射实现，标记 VERIFY。
 */
#include <linux/module.h>
#include <linux/kobject.h>
#include <linux/sysfs.h>
#include <linux/cpufreq.h>
#include <linux/pm_qos.h>
#include <linux/mutex.h>
#include <linux/slab.h>
#include <linux/cpumask.h>
#include <linux/string.h>

#define PS_MAX_ENTRIES 32
#define PS_DEFAULT_LIMIT 100

static int ps_limits[PS_MAX_ENTRIES];
static unsigned int ps_boost;
static DEFINE_MUTEX(ps_lock);
static struct kobject *ps_kobj;
static struct freq_qos_request *ps_req[NR_CPUS];

static void ps_apply_cpu(unsigned int cpu)
{
    struct cpufreq_policy *policy;
    struct freq_qos_request *req;
    unsigned int max_khz;
    int v;

    policy = cpufreq_cpu_get(cpu);
    if (!policy)
        return;

    req = ps_req[cpu];
    if (!req) {
        req = kzalloc(sizeof(*req), GFP_KERNEL);
        if (!req)
            goto out_put;
        if (freq_qos_add_request(&policy->constraints, req, FREQ_QOS_MAX,
                                 PM_QOS_MAX_FREQUENCY_DEFAULT_VALUE) < 0) {
            kfree(req);
            goto out_put;
        }
        ps_req[cpu] = req;
    }

    v = ps_limits[cpu % PS_MAX_ENTRIES];
    if (v <= 0 || v > 100)
        v = PS_DEFAULT_LIMIT;
    /* 百分比 -> kHz（上限约束） */
    max_khz = (policy->cpuinfo.max_freq / 100) * v;
    if (ps_boost)
        max_khz = policy->cpuinfo.max_freq;
    if (max_khz > policy->cpuinfo.max_freq)
        max_khz = policy->cpuinfo.max_freq;

    freq_qos_update_request(req, max_khz); /* VERIFY: 原实现可能用 MIN 约束做 boost */
out_put:
    cpufreq_cpu_put(policy);
}

static void ps_apply_all(void)
{
    unsigned int cpu;

    for_each_possible_cpu(cpu)
        ps_apply_cpu(cpu);
}

static ssize_t boost_show(struct kobject *k, struct kobj_attribute *a, char *buf)
{
    return sysfs_emit(buf, "%u\n", ps_boost);
}

static ssize_t boost_store(struct kobject *k, struct kobj_attribute *a,
                           const char *buf, size_t len)
{
    unsigned int val;
    int ret;

    ret = kstrtouint(buf, 10, &val);
    if (ret)
        return ret;
    mutex_lock(&ps_lock);
    ps_boost = !!val;
    ps_apply_all();
    mutex_unlock(&ps_lock);
    return len;
}

static ssize_t limit_buf_show(struct kobject *k, struct kobj_attribute *a, char *buf)
{
    int i, n = 0;

    for (i = 0; i < PS_MAX_ENTRIES && n < PAGE_SIZE; i++)
        n += sysfs_emit_at(buf, n, "cpu%d=%d\n", i, ps_limits[i]);
    return n;
}

static int ps_parse_limit(const char *buf, size_t len)
{
    int i;
    char *p, *copy, *tok;

    for (i = 0; i < PS_MAX_ENTRIES; i++)
        ps_limits[i] = PS_DEFAULT_LIMIT;

    copy = kstrndup(buf, len, GFP_KERNEL);
    if (!copy)
        return -ENOMEM;

    for (tok = strsep(&copy, ",") ; tok; tok = strsep(&copy, ",")) {
        unsigned int cpu, val;

        while (*tok == ' ' || *tok == '\n' || *tok == '\t')
            tok++;
        if (sscanf(tok, "cpu%u=%u", &cpu, &val) != 2)
            continue;
        if (cpu < PS_MAX_ENTRIES && val <= 100)
            ps_limits[cpu] = val;
    }
    kfree(copy);
    return 0;
}

static ssize_t limit_buf_store(struct kobject *k, struct kobj_attribute *a,
                               const char *buf, size_t len)
{
    mutex_lock(&ps_lock);
    if (ps_parse_limit(buf, len)) {
        mutex_unlock(&ps_lock);
        return -ENOMEM;
    }
    ps_apply_all();
    mutex_unlock(&ps_lock);
    return len;
}

static struct kobj_attribute ps_boost_attr = __ATTR_RW(boost);
static struct kobj_attribute ps_limit_attr = __ATTR_RW(limit_buf);

static struct attribute *ps_attrs[] = {
    &ps_boost_attr.attr,
    &ps_limit_attr.attr,
    NULL,
};
ATTRIBUTE_GROUPS(ps);

static int __init ps_init(void)
{
    int i;

    for (i = 0; i < PS_MAX_ENTRIES; i++)
        ps_limits[i] = PS_DEFAULT_LIMIT;

    ps_kobj = kobject_create_and_add("powersave", kernel_kobj);
    if (!ps_kobj)
        return -ENOMEM;
    if (sysfs_create_groups(ps_kobj, ps_groups)) {
        kobject_put(ps_kobj);
        return -ENOMEM;
    }

    ps_apply_all();
    pr_info("powersave: ready (rewritten, VERIFY against original)\n");
    return 0;
}

static void __exit ps_exit(void)
{
    unsigned int cpu;

    for_each_possible_cpu(cpu) {
        if (ps_req[cpu])
            freq_qos_remove_request(ps_req[cpu]);
    }
    sysfs_remove_groups(ps_kobj, ps_groups);
    kobject_put(ps_kobj);
}

module_init(ps_init);
module_exit(ps_exit);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("powersave rewrite (from Xiaomi powersave.ko, unverified)");
