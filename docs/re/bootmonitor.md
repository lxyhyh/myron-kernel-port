# bootmonitor.ko 反汇编笔记

## 原始源码路径（来自 .rodata 调试信息）

- `../soc-repo/drivers/xiaomi/stability/bootmonitor/bm_device.c`
- `../soc-repo/drivers/xiaomi/stability/bootmonitor/boot_monitor.c`

## 依赖

- swinfo,boottime

## 模块参数

- blackbox

## 函数（按符号表）

```
add_timeout_header
boot_monitor_probe
bm_recv_nl
monitor_main_thread_body
exit_boot_monitor
boot_monitor_open
boot_monitor_show
boot_monitor_write
_partition_bm_write
get_bootmonitor_devices
write_blackbox_header
bootmonitor_get_kmsg
bootmonitor_get_pmsg
is_nlpid_valid
bm_send_nl
bm_netlink_init
bm_netlink_exit
init_module
cleanup_module
```

> 状态：静态反汇编笔记，未重写代码、未编译。