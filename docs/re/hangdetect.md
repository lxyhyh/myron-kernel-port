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