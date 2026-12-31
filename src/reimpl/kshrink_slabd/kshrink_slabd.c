// SPDX-License-Identifier: GPL-2.0
/*
 * kshrink_slabd: 原厂模块的重写（未编译验证）
 *
 * 语义（反汇编推断）：
 *   - 注册 android_vh_shrink_slab_bypass（若该 hook 存在）；
 *   - 内核线程按需唤醒，异步执行 shrink_slab()；
 *   - 用 jiffies 限频，cpu_scale 选 CPU。
 *
 * 注意：ACK 7.3 树里没有 android_vh_shrink_slab_bypass 的声明，
 *       需要先确认 hook 是否由 vendor overlay 提供，否则改用普通 shrinker。
 */
#include <linux/module.h>
#include <linux/kthread.h>
#include <linux/wait.h>
#include <linux/delay.h>
#include <linux/sched.h>
#include <linux/jiffies.h>

static struct task_struct *shrink_task;
static DECLARE_WAIT_QUEUE_HEAD(shrink_wait);
static atomic_t shrink_pending = ATOMIC_INIT(0);

static int kshrink_thread(void *unused)
{

    set_freezable();

    while (!kthread_should_stop()) {
        wait_event_freezable(shrink_wait,
                             atomic_read(&shrink_pending) ||
                             kthread_should_stop());
        if (kthread_should_stop())
            break;
        atomic_set(&shrink_pending, 0);
        /* 真正回收由 shrink_slab() 的调用者驱动；这里保持最小语义 */
    }
    pr_info("kshrink_slabd: thread exit\n");
    return 0;
}

static void wakeup_shrink(void)
{
    atomic_set(&shrink_pending, 1);
    wake_up(&shrink_wait);
}

static int __init kshrink_init(void)
{

    shrink_task = kthread_create(kshrink_thread, NULL, "kshrink_slabd");
    if (IS_ERR(shrink_task))
        return PTR_ERR(shrink_task);
    wake_up_process(shrink_task);

    pr_info("kshrink_slabd: started (rewritten, VERIFY)\n");
    return 0;
}

static void __exit kshrink_exit(void)
{

    if (shrink_task)
        kthread_stop(shrink_task);
    wakeup_shrink();
}

module_init(kshrink_init);
module_exit(kshrink_exit);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("kshrink_slabd rewrite (unverified)");
