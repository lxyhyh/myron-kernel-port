# 缺失模块反汇编规格（14 个）

基于原厂 `.ko` 的符号表、字符串、modinfo 静态分析（不编译、不运行）。

| 模块 | 依赖 | 函数 | 关键接口 |
| --- | --- | ---: | --- |
| bootmonitor | swinfo,boottime | 19 | blackbox |
| ftun | - | 40 | - |
| hangdetect | minidump | 27 | - |
| io_monitor | - | 40 | block_monitor_enabled, f2fs_monitor_enabled, iostat_enabled |
| kshrink_slabd | - | 6 | - |
| mi_cam | sched-walt | 30 | - |
| mi_dma_dio | debug_symbol,qcom_dma_heaps | 11 | gather_limit |
| mi_memcheck | hypsys_netlink,debug_symbol,msm_sysstats | 40 | - |
| mi_ntsync | debug_symbol | 16 | - |
| node_cache | zsmalloc | 29 | - |
| powersave | - | 19 | - |
| sc8531 | mca_log,mca_parse_dts,mca_sysfs,mca_charge_mievent,mca_event,mca_platform_cp_class | 40 | - |
| task_attribute | sched-walt | 8 | /proc/sys/task_attribute/ |
| xm_usb_pri_interface | - | 30 | - |

## bootmonitor

**依赖**: swinfo,boottime
**参数**: blackbox

**函数**:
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

## ftun

**依赖**: 无

**函数**:
```
tls_init_net
tls_exit_net
tls_init
ftun_setsockopt
ftun_getsockopt
tls_sk_proto_close
tls_sk_poll
tls_update
tls_get_info
tls_get_info_size
tls_write_space
ftun_statistics_seq_show
tls_strp_copyin
tls_strp_flush_anchor_copy
tls_strp_work
tls_get_rec
bpf_exec_tx_verdict
tls_push_record
tls_decrypt_sg
tls_decrypt_done
tls_rx_reader_acquire
tls_rx_rec_wait
tls_decrypt_sw
tls_data_ready
tx_work_handler
tls_sw_push_pending_record
tls_merge_open_record
tls_encrypt_done
update_sk_prot
wait_on_pending_writer
tls_push_sg
tls_process_cmsg
tls_push_partial_record
tls_free_partial_record
tls_ctx_free
tls_ctx_create
init_module
tls_strp_dev_init
cleanup_module
tls_strp_dev_exit
```

## hangdetect

**依赖**: minidump

**函数**:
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

## io_monitor

**依赖**: 无
**参数**: block_monitor_enabled, f2fs_monitor_enabled, iostat_enabled, proc_show_enabled, ufs_monitor_enabled

**函数**:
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
block_monitor_proc_write
block_monitor_proc_open
block_monitor_reset
block_monitor_init
block_monitor_exit
f2fs_read_info_output
f2fs_register_tracepoints
get_common_info
f2fs_unregister_tracepoints
f2fs_monitor_proc_write
```

## kshrink_slabd

**依赖**: 无

**函数**:
```
should_shrink_async
kshrink_slabd_func
wakeup_shrink_slabd
set_async_slabd_cpus
init_module
cleanup_module
```

## mi_cam

**依赖**: sched-walt

**函数**:
```
trace_event_raw_event_cam_set_next_freq
perf_trace_cam_set_next_freq
trace_event_raw_event_cam_freq_calibration
perf_trace_cam_freq_calibration
trace_event_raw_event_camsched_calibrate_cpu_cycles
perf_trace_camsched_calibrate_cpu_cycles
trace_event_raw_event_camsched_read_amu_counter
perf_trace_camsched_read_amu_counter
cam_set_next_freq
trace_raw_output_cam_set_next_freq
trace_raw_output_cam_freq_calibration
trace_raw_output_camsched_calibrate_cpu_cycles
trace_raw_output_camsched_read_amu_counter
micam_ioctl
micam_open
micam_release
cam_cpubg_ceil_freq_show
cam_cpubg_ceil_freq_store
cam_cpubg_nr_cpus_show
cam_cpubg_nr_cpus_store
cam_memstall_max_pct_show
cam_memstall_max_pct_store
cam_memstall_mult_show
cam_memstall_mult_store
micam_calibrate_cpu_cycles
micam_exception_process
micam_read
micam_write
init_module
cleanup_module
```

## mi_dma_dio

**依赖**: debug_symbol,qcom_dma_heaps
**参数**: gather_limit

**函数**:
```
dma_dio_file_work_thread
dma_dio_ioctl
dma_dio_open
dma_dio_release
dma_dio_declare_file_read
dma_dio_gather_file_page
dma_dio_cancel_file_read
dma_dio_end_file_read
dma_dio_alloc_size
init_module
cleanup_module
```

## mi_memcheck

**依赖**: hypsys_netlink,debug_symbol,msm_sysstats

**函数**:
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
account_dma_info
dmabuf_info_open
dmabuf_memtrack_open
dmabuf_memtrack_show
print_dma_info
gpumem_info_show
gpumem_info_open
slab_info_show
slab_report_work_func
slab_info_open
```

## mi_ntsync

**依赖**: debug_symbol

**函数**:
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

## node_cache

**依赖**: zsmalloc

**函数**:
```
node_cache_free_workfn
node_cache_shrink_count
node_cache_shrink_scan
vh_remove_mapping
vh_remove_mapping_failed
vh_filemap_get_folio_end
vh_do_new_mount_fc
vh_put_super
node_cache_attach_existing_f2fs
node_cache_put
node_cache_attach
node_cache_shrink_instance
stat_show
max_bytes_show
max_bytes_store
shrink_wmark_show
shrink_wmark_store
comp_ratio_show
comp_ratio_store
comp_enable_show
comp_enable_store
trace_enable_show
trace_enable_store
node_cache_try_enter
node_cache_compress_folio
node_cache_invalid
node_cache_lookup_locked
init_module
cleanup_module
```

## powersave

**依赖**: 无

**函数**:
```
on_policy_update
limit_buf_show
limit_buf_store
limit_buf_update
boost_show
boost_store
boost_update
init_ps_core
init_soc_policy_control
exit_ps_core
exit_soc_policy_control
init_module
cleanup_module
atoi
find_next_max
match_freq_index
msg_alloc_atomic
msg_free
parse_limit_buf
```

## sc8531

**依赖**: mca_log,mca_parse_dts,mca_sysfs,mca_charge_mievent,mca_event,mca_platform_cp_class

**函数**:
```
cp_debugfs_show
cp_debugfs_store
sc8531_probe
sc8531_irq_handler
sc8531_init_device
sc8531_int_isr
sc8531_register_platform
ops_cp_enable_vbus2out_ovp
ops_cp_enable_vbus2out_uvp
sc8531_remove
sc8531_update_bits
sc8531_shutdown
sc8531_enable_ovpgate
sc8531_dump_important_regs
sc8531_set_operation_mode
ops_cp_enable_charge
ops_cp_get_charge_enable
ops_cp_get_present
ops_cp_get_vbatt
ops_cp_get_ibatt
ops_cp_get_battery_temmperature
ops_cp_get_vbus
ops_cp_get_ibus
ops_cp_enable_ovpgate
ops_cp_enable_ovpgate_with_check
ops_cp_get_ovpgate_status
ops_cp_get_vusb
ops_cp_set_mode
ops_cp_get_mode
ops_cp_device_init
ops_cp_enable_adc
ops_cp_get_bypass_support
ops_cp_dump_register
ops_cp_get_chip_vendor
ops_enable_acdrv_manual
ops_cp_get_int_stat
ops_cp_get_errorhl_stat
ops_cp_enable_busucp
ops_cp_get_tdie
ops_cp_set_revchg
```

## task_attribute

**依赖**: sched-walt
**路径/接口**: /proc/sys/task_attribute/

**函数**:
```
find_best_packing_cpu_load_balanced
find_best_packing_cpu_adaptive
record_pack_to_cpu
is_cpu_suitable_for_packing
sys_miui_power_enhance_handler
miui_walt_cluster_packing_decision
init_module
cleanup_module
```

## xm_usb_pri_interface

**依赖**: 无

**函数**:
```
put_xm_dev
xm_complete_setup_noop
xm_complete_set_string
xm_uevent_work_fn
xm_read
uaccess_ttbr0_disable
xm_write
xm_ioctl
xm_open
xm_release
xmpriusbinterface_alloc_inst
xm_set_inst_name
xm_free_inst
xm_start_work
xm_getprotocol_work
xm_sendstring_work
xmpriusbinterface_alloc
xm_function_bind_configfs
xm_function_unbind
xm_free
xm_function_set_alt
xm_req_match
xm_function_disable
xm_setup
xm_attr_release
android_xm_disconnect
android_xm_req_match_composite
android_xm_setup_composite
init_module
cleanup_module
```
