# hangdetect.ko 反汇编笔记

## 原始源码路径（来自 .rodata 调试信息）

- `../soc-repo/drivers/xiaomi/stability/hangdetect/hang_detect.c`

## 依赖

- minidump

## 函数（按符号表）

```
log_hang_info
hang_detect_thread
hang_detect_dump_thread
dump_last_thread
rcu_read_unlock
show_status
monitor_hang_read
monitor_hang_write
_inline_copy_from_user
monitor_hang_poll
monitor_hang_ioctl
compare_cmdline
monitor_hang_kick
watchdog_reboot_check
monitor_hang_open
monitor_hang_release
add_white_list
del_white_list
store_task_info
show_thread_info
hang_kernel_trace
wake_up_dump
hang_detect_init
from_dt_get_monitor_hang_boot_up_status
init_module
cleanup_module
hang_arch_vma_name
```

> 状态：静态反汇编笔记，未重写代码、未编译。

## 语义还原（增量）

- 卡死检测：`hang_detect_thread` 周期检查，`show_status`（5.9KB，最大的函数）打印任务状态/回溯，`monitor_hang_ioctl`（872B）给用户态开关，`compare_cmdline`/`store_task_info`/`add_white_list` 管理白名单。
- 依赖 `minidump` 模块（导出符号）与 mmap_lock tracepoint（`__tracepoint_mmap_lock_*`）。
- 原始源码：`soc-repo/drivers/xiaomi/stability/hangdetect/hang_detect.c`。
- 输出格式：`%lld.%06ld %d %lu %lu 0x%x 0x%lx %d`（时间戳 + 任务信息），白名单从 `/system`、`/system_ext` 读。

重写要点：主体是检测策略 + backtrace 打印，可用 `task_struct` 状态 + hung_task 机制重写；调试类，优先级低。