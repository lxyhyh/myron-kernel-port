# kshrink_slabd.ko 反汇编笔记

- 大小：19,320 字节；6 个函数；导入 27 个符号。
- 没有 sysfs/dev 接口，是一个内核线程 + vendor hook 的小模块。

## 语义

1. 内核线程 kshrink_slabd_func（716 字节），kthread_create_on_node(..., node 0)，set_freezable()，按 cpu_scale 选 CPU。
2. 注册 tracepoint probe：android_vh_shrink_slab_bypass（导入符号 tracepoint_probe_register + __tracepoint_android_vh_shrink_slab_bypass）。
3. hook 触发时 wakeup_shrink_slabd() 唤醒等待队列 shrink_slabd_wait，线程调用 shrink_slab() 异步回收；should_shrink_async() 按时间/jiffies 限频。
4. 退出：停止线程 + tracepoint_probe_unregister，打印 shrink_async: shrink_async exit succeed!。

## 重写要点（约 150 行）

- register_trace_android_vh_shrink_slab_bypass()（ACK 有该 vendor hook）；
- kthread + waitqueue + shrink_slab()；
- set_cpus_allowed_ptr 与 cpu_scale 用于把线程绑到合适 CPU；
- 依赖只有主线 + Android vendor hook，不需要厂商私有符号。
