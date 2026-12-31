# 缺失模块静态 ABI 盘点（14 个）

来源：官方包 vendor_dlkm 里的原厂 .ko（`out/official/vendor_dlkm-extract/lib/modules`）。

| 模块 | .text | imports | exports | 描述 |
| --- | ---: | ---: | --- | --- |
| bootmonitor | 7K | 71 | 2 | - |
| ftun | 3K | 103 | 0 | File Tunnel Support |
| hangdetect | 4K | 52 | 0 | - |
| io_monitor | 10K | 37 | 0 | io monitor |
| kshrink_slabd | 0K | 17 | 0 | - |
| mi_cam | 5K | 37 | 1 | mi cam sched driver |
| mi_dma_dio | 1K | 48 | 0 | - |
| mi_memcheck | 8K | 64 | 5 | MI Memcheck Module |
| mi_ntsync | 3K | 23 | 0 | Kernel driver for NT synchronization primitives |
| node_cache | 2K | 56 | 0 | node cache for f2fs |
| powersave | 0K | 25 | 0 | - |
| sc8531 | 6K | 32 | 0 | SC sc8531 Charge Pump Driver |
| task_attribute | 1K | 11 | 1 | MIUI Task Attribute Scheduler Module - Cluster Packing Optimizer |
| xm_usb_pri_interface | 2K | 37 | 0 | - |

## bootmonitor

```
text: 7616 bytes, imports: 71
exports: bm_send_nl, is_nlpid_valid
imports: _printk, _raw_spin_lock, _raw_spin_unlock, alt_cb_patch_nops, arm64_use_ng_mappings, balance_dirty_pages_ratelimited, bcmp, bdev_file_open_by_path, bdev_fput, bootprof_lock, boottime_ok, build_fingerprint, dump_stack, file_bdev, find_vpid
```

## ftun

```
text: 3776 bytes, imports: 103
imports: _printk, _raw_spin_lock, _raw_spin_unlock, _raw_write_lock_bh, _raw_write_unlock_bh, add_wait_queue, alloc_skb_with_frags, alloc_workqueue, alt_cb_patch_nops, cancel_delayed_work, cancel_delayed_work_sync, cancel_work_sync, complete, consume_skb, crypto_aead_decrypt
```

## hangdetect

```
text: 4116 bytes, imports: 52
imports: _printk, _raw_spin_lock, _raw_spin_unlock, access_process_vm, alt_cb_patch_nops, console_printk, d_path, down_read, find_get_pid, finish_wait, get_pid_task, get_task_mm, init_task, init_wait_entry, kfree
```

## io_monitor

```
text: 10360 bytes, imports: 37
imports: _printk, _raw_spin_lock, _raw_spin_lock_irqsave, _raw_spin_unlock, _raw_spin_unlock_irqrestore, alt_cb_patch_nops, down_read_killable, fasync_helper, for_each_kernel_tracepoint, init_task, kill_fasync, kstrtoull, ktime_get, ktime_get_real_seconds, kvfree
```

## kshrink_slabd

```
text: 372 bytes, imports: 17
imports: _printk, alt_cb_patch_nops, cpu_scale, finish_wait, init_wait_entry, jiffies, kthread_create_on_node, kthread_should_stop, preempt_schedule_notrace, prepare_to_wait_event, schedule, set_cpus_allowed_ptr, set_freezable, shrink_slab, tracepoint_probe_register
```

## mi_cam

```
text: 5240 bytes, imports: 37
exports: micam_amu_data
imports: _printk, _raw_read_trylock, _raw_read_unlock, _raw_write_lock, _raw_write_unlock, bpf_trace_run6, bpf_trace_run7, bpf_trace_run8, class_create, class_destroy, device_create, device_destroy, init_timer_key, jiffies, kstrtoint
```

## mi_dma_dio

```
text: 1796 bytes, imports: 48
imports: _printk, _raw_spin_lock, _raw_spin_unlock, alloc_chrdev_region, alt_cb_patch_nops, arm64_use_ng_mappings, cdev_add, cdev_del, cdev_init, class_create, class_destroy, debug_symbol_available, debug_symbol_lookup_name, device_create, device_destroy
```

## mi_memcheck

```
text: 8788 bytes, imports: 64
exports: memcheck_ashmem_info_show, memcheck_cma_info_show, memcheck_dmabuf_info_show, memcheck_slab_info_show, memcheck_vmalloc_info_show
imports: _printk, _raw_spin_lock, _raw_spin_lock_irq, _raw_spin_unlock, _raw_spin_unlock_irq, _totalram_pages, alt_cb_patch_nops, cma_for_each_area, cma_get_name, debug_symbol_lookup_name, dma_fence_array_ops, dma_fence_get_status, dump_stack, fput, get_dmabuf_debugfs_data
```

## mi_ntsync

```
text: 3076 bytes, imports: 23
imports: _printk, _raw_spin_lock, _raw_spin_unlock, alt_cb_patch_nops, anon_inode_getfile, compat_ptr_ioctl, debug_symbol_available, debug_symbol_lookup_name, fd_install, fget, fput, get_unused_fd_flags, kfree, kmalloc_caches, mem_alloc_profiling_key
```

## node_cache

```
text: 2396 bytes, imports: 56
imports: LZ4_compress_default, LZ4_decompress_safe, _printk, _raw_spin_lock, _raw_spin_trylock, _raw_spin_unlock, alt_cb_patch_nops, d_path, down_read_trylock, finish_wait, flush_work, free_percpu, init_wait_entry, kasan_flag_enabled, kern_path
```

## powersave

```
text: 852 bytes, imports: 25
imports: _printk, alloc_workqueue, cpufreq_cpu_get, cpufreq_cpu_put, destroy_workqueue, freq_qos_add_request, freq_qos_remove_request, freq_qos_update_request, kfree, kmalloc_caches, kobject_create_and_add, kobject_del, kstrtouint, mem_alloc_profiling_key, memset
```

## sc8531

```
text: 6612 bytes, imports: 32
imports: _printk, delayed_work_timer_fn, devm_gpio_request, devm_kmalloc, gpio_to_desc, gpiod_to_irq, i2c_del_driver, i2c_register_driver, i2c_smbus_read_byte_data, i2c_smbus_write_byte_data, init_timer_key, irq_set_irq_wake, kstrtoint, mca_charge_mievent_report, mca_debugfs_create_group
```

## task_attribute

```
text: 1740 bytes, imports: 11
exports: miui_power_enhance
paths: /proc/sys/task_attribute/
imports: _printk, miui_cluster_packing_callback, nr_cpu_ids, oem_corectl_cpu_busy, preempt_schedule, proc_douintvec_minmax, register_sysctl_sz, sched_clock, synchronize_rcu, sysctl_vals, unregister_sysctl_table
```

## xm_usb_pri_interface

```
text: 2444 bytes, imports: 37
imports: _dev_err, _printk, _raw_spin_lock_irqsave, _raw_spin_unlock_irqrestore, alt_cb_patch_nops, cancel_delayed_work_sync, cancel_work_sync, config_group_init_type_name, delayed_work_timer_fn, finish_wait, init_timer_key, init_wait_entry, kasprintf, kfree, kmalloc_caches
```
