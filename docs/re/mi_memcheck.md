# mi_memcheck.ko 反汇编笔记

## 原始源码路径（来自 .rodata 调试信息）

- `../soc-repo/drivers/xiaomi/stability/memcheck/memcheck_process_mem.c`
- `include/linux/fs.h`

## 依赖

- hypsys_netlink,debug_symbol,msm_sysstats

## 函数（按符号表）

```
memcheck_shrinker_count_objects
memcheck_shrinker_scan_objects
hook_meminfo_proc_show
hook_slab_alloc_node
memcheck_stats_show_func
memcheck_memstat_report_func
memcheck_page_slow_report_func
memcheck_ioctl
process_info_add
process_mem_show
process_mem_open
ashmem_info_show
ashmem_info_cb
ashmem_info_open
cma_report_cb
cma_area_cb
cma_info_show
cma_report_work_func
cma_info_open
fence_info_open
fence_info_show
fence_info_cb
pipe_info_open
pipe_info_show
pipe_info_cb
socket_info_open
socket_info_show
socket_info_cb
dmabuf_info_show
dmabuf_info_cb
```

> 状态：静态反汇编笔记，未重写代码、未编译。