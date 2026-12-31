# kshrink_slabd.ko 反汇编笔记

## 原始源码路径（来自 .rodata 调试信息）


## 函数（按符号表）

```
should_shrink_async
kshrink_slabd_func
wakeup_shrink_slabd
set_async_slabd_cpus
init_module
cleanup_module
```

> 状态：静态反汇编笔记，未重写代码、未编译。

## 语义还原（增量）

- 内核线程 `kshrink_slabd_func`，`kthread_create_on_node(..., node 0)`，`set_freezable()`。
- 注册 tracepoint probe `android_vh_shrink_slab_bypass`；hook 触发时唤醒等待队列。
- 依赖仅主线 + Android vendor hook；**注意：ACK 7.3 树里 grep 不到该 hook 声明**，可能由 vendor overlay 提供，重写前需确认。

重写代码：`src/reimpl/kshrink_slabd/kshrink_slabd.c`（骨架，未编译验证）。
