# mi_ntsync.ko 反汇编笔记

## 原始源码路径（来自 .rodata 调试信息）

- `../soc-repo/drivers/misc/ntsync.c`
- `include/linux/fs.h`

## 依赖

- debug_symbol

## 函数（按符号表）

```
ntsync_char_ioctl
setup_wait
ntsync_alloc_obj
ntsync_lock_obj
try_wake_all
try_wake_any_obj
ntsync_schedule
ntsync_char_open
ntsync_char_release
uaccess_ttbr0_enable
uaccess_ttbr0_disable
ntsync_obj_ioctl
ntsync_event_set
ntsync_obj_release
init_module
cleanup_module
```

> 状态：静态反汇编笔记，未重写代码、未编译。