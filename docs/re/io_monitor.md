# io_monitor.ko 反汇编笔记

## 原始源码路径（来自 .rodata 调试信息）

- `../soc-repo/drivers/xiaomi/stability/io_monitor/block_monitor.c`
- `../soc-repo/drivers/xiaomi/stability/io_monitor/f2fs_monitor.c`
- `../soc-repo/drivers/xiaomi/stability/io_monitor/iologbuf.c`
- `../soc-repo/drivers/xiaomi/stability/io_monitor/iostat.c`
- `../soc-repo/drivers/xiaomi/stability/io_monitor/ufs_monitor.c`

## 模块参数

- block_monitor_enabled
- f2fs_monitor_enabled
- iostat_enabled
- proc_show_enabled
- ufs_monitor_enabled

## 函数（按符号表）

```
cb_block_bio_queue
cb_block_getrq
cb_block_rq_insert
cb_block_rq_issue
cb_block_rq_complete
block_monitor_proc_show
cb_filemap_read
cb_filemap_map_pages
lookup_tracepoints
mi_btag_uninstall_tracepoints
f2fs_monitor_proc_show
cb_f2fs_sync_file_enter
cb_f2fs_sync_file_exit
cb_f2fs_write_checkpoint
cb_f2fs_gc_begin
cb_f2fs_gc_end
ufs_monitor_proc_show
io_monitor_dev_read
io_monitor_dev_open
io_monitor_dev_release
io_monitor_dev_fasync
iostat_proc_show
io_monitor_main_show
io_monitor_main_write
block_register_tracepoints
io_monitor_global_info
io_monitor_injection
io_ns_to_ms
io_monitor_global_log
block_unregister_tracepoints
```

> 状态：静态反汇编笔记，未重写代码、未编译。